"""Rutas del frontend de autenticacion.

Cuatro flujos:
1. /register        : crear cuenta (captcha)
2. /login           : email + password (captcha)
3. /forgot + /reset : olvido de password (captcha + email)
4. /login/code/*    : login passwordless con codigo recibido por email (captcha)
"""
import logging

from flask import Blueprint, render_template, request, redirect, url_for, flash, session

from ..constants import PASSWORD_MIN_LEN, PASSWORD_MAX_LEN, LOGIN_CODE_LEN, RECAPTCHA_SITE_KEY
from ..services import api
from ..services import mailer
from ..utils import (
    guardar_sesion,
    limpiar_sesion,
    usuario_actual,
    token_actual,
    extraer_mensajes_error,
    codigos_error,
    requiere_login,
)

logger = logging.getLogger(__name__)

auth_bp = Blueprint('auth', __name__)


# ---------------------------------------------------------------
# Pagina raiz
# ---------------------------------------------------------------

@auth_bp.route('/')
def home():
    if usuario_actual():
        return redirect(url_for('auth.dashboard'))

    return redirect(url_for('auth.login'))


# ---------------------------------------------------------------
# Helper: captcha
# ---------------------------------------------------------------

def _captcha_token() -> str:
    """Lee el token del widget reCAPTCHA del form actual."""
    return request.form.get('g-recaptcha-response', '').strip()


def _flash_errores_api(resultado: dict) -> None:
    for mensaje in extraer_mensajes_error(resultado.get('error_response')):
        flash(mensaje, 'error')


# ---------------------------------------------------------------
# Login clasico
# ---------------------------------------------------------------

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if usuario_actual():
        return redirect(url_for('auth.dashboard'))

    if request.method == 'POST':
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        if not email or not password:
            flash('Completá email y password.', 'error')

            return redirect(url_for('auth.login'))

        resultado = api.login(email, password, recaptcha_token=_captcha_token())

        if resultado.get('ok'):
            guardar_sesion(resultado['token'], resultado['usuario'])
            flash(f"¡Bienvenido, {resultado['usuario']['nombre']}!", 'success')

            return redirect(url_for('auth.dashboard'))

        _flash_errores_api(resultado)

        return redirect(url_for('auth.login'))

    return render_template('login.html', recaptcha_site_key=RECAPTCHA_SITE_KEY)


# ---------------------------------------------------------------
# Registro
# ---------------------------------------------------------------

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if usuario_actual():
        return redirect(url_for('auth.dashboard'))

    if request.method == 'POST':
        email    = request.form.get('email', '').strip()
        nombre   = request.form.get('nombre', '').strip()
        password = request.form.get('password', '')

        errores = []

        if not email:
            errores.append('El email es obligatorio.')

        if not nombre:
            errores.append('El nombre es obligatorio.')

        if len(password) < PASSWORD_MIN_LEN or len(password) > PASSWORD_MAX_LEN:
            errores.append(f'El password debe tener entre {PASSWORD_MIN_LEN} y {PASSWORD_MAX_LEN} caracteres.')

        if errores:
            for e in errores:
                flash(e, 'error')

            return redirect(url_for('auth.register'))

        resultado = api.registrar(email, nombre, password, recaptcha_token=_captcha_token())

        if resultado.get('ok'):
            # Email de bienvenida: best-effort. Si falla, el usuario igual quedo
            # creado, asi que no abortamos el flujo; solo logueamos.
            try:
                mailer.enviar_bienvenida(usuario=resultado['usuario'])
            except Exception as e:
                logger.exception(f'Error enviando email de bienvenida: {e}')

            flash('Usuario creado con éxito. Ya podés iniciar sesión.', 'success')

            return redirect(url_for('auth.login'))

        _flash_errores_api(resultado)

        return redirect(url_for('auth.register'))

    return render_template(
        'register.html',
        recaptcha_site_key=RECAPTCHA_SITE_KEY,
        password_min=PASSWORD_MIN_LEN,
        password_max=PASSWORD_MAX_LEN,
    )


# ---------------------------------------------------------------
# Olvido de password (forgot + reset)
# ---------------------------------------------------------------

@auth_bp.route('/forgot', methods=['GET', 'POST'])
def forgot():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()

        if not email:
            flash('Ingresá tu email.', 'error')

            return redirect(url_for('auth.forgot'))

        resultado = api.solicitar_password_reset(email, recaptcha_token=_captcha_token())

        if resultado.get('ok'):
            try:
                mailer.enviar_password_reset(
                    usuario=resultado['usuario'],
                    token=resultado['token'],
                    expira_en=resultado.get('expira_en', ''),
                )
            except Exception as e:
                logger.exception(f'Error enviando email de password reset: {e}')
                flash('No se pudo enviar el email. Intentá de nuevo en un rato.', 'error')

                return redirect(url_for('auth.forgot'))

            flash('Si el email está registrado, te enviamos un link para restablecer la contraseña.', 'success')

            return redirect(url_for('auth.login'))

        # Para no filtrar la existencia de cuentas, traducimos un 404 de la API
        # a un mensaje neutro identico al de exito. El resto de los errores
        # (captcha, formato, etc.) los mostramos.
        if 'usuario.not.found' in codigos_error(resultado.get('error_response')):
            flash('Si el email está registrado, te enviamos un link para restablecer la contraseña.', 'success')

            return redirect(url_for('auth.login'))

        _flash_errores_api(resultado)

        return redirect(url_for('auth.forgot'))

    return render_template('forgot.html', recaptcha_site_key=RECAPTCHA_SITE_KEY)


@auth_bp.route('/reset/<token>', methods=['GET', 'POST'])
def reset(token):
    if request.method == 'POST':
        password  = request.form.get('password', '')
        password2 = request.form.get('password2', '')

        if password != password2:
            flash('Los passwords no coinciden.', 'error')

            return redirect(url_for('auth.reset', token=token))

        if len(password) < PASSWORD_MIN_LEN or len(password) > PASSWORD_MAX_LEN:
            flash(f'El password debe tener entre {PASSWORD_MIN_LEN} y {PASSWORD_MAX_LEN} caracteres.', 'error')

            return redirect(url_for('auth.reset', token=token))

        resultado = api.confirmar_password_reset(token, password)

        if resultado.get('ok'):
            # Aviso de cambio de password: best-effort. Si el mailer falla,
            # el password ya quedo actualizado en la base, asi que solo logueamos.
            try:
                mailer.enviar_password_cambiado(usuario=resultado['usuario'])
            except Exception as e:
                logger.exception(f'Error enviando email de password cambiado: {e}')

            flash('Contraseña actualizada. Ya podés iniciar sesión con la nueva.', 'success')

            return redirect(url_for('auth.login'))

        _flash_errores_api(resultado)

        return redirect(url_for('auth.reset', token=token))

    return render_template(
        'reset.html',
        token=token,
        password_min=PASSWORD_MIN_LEN,
        password_max=PASSWORD_MAX_LEN,
    )


# ---------------------------------------------------------------
# Login passwordless (codigo enviado por email)
# ---------------------------------------------------------------

@auth_bp.route('/login/code', methods=['GET', 'POST'])
def login_code_request():
    """Paso 1: el usuario ingresa su email y le mandamos un codigo."""
    if usuario_actual():
        return redirect(url_for('auth.dashboard'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()

        if not email:
            flash('Ingresá tu email.', 'error')

            return redirect(url_for('auth.login_code_request'))

        resultado = api.solicitar_login_code(email, recaptcha_token=_captcha_token())

        if resultado.get('ok'):
            try:
                mailer.enviar_login_code(
                    usuario=resultado['usuario'],
                    codigo=resultado['codigo'],
                    expira_en=resultado.get('expira_en', ''),
                )
            except Exception as e:
                logger.exception(f'Error enviando email con login code: {e}')
                flash('No se pudo enviar el email. Intentá de nuevo en un rato.', 'error')

                return redirect(url_for('auth.login_code_request'))

            # Pasamos el email al siguiente paso via sesion (no es secreto).
            session['login_code_email'] = email
            flash('Te enviamos un código a tu email. Ingresalo abajo para iniciar sesión.', 'success')

            return redirect(url_for('auth.login_code_verify'))

        if 'usuario.not.found' in codigos_error(resultado.get('error_response')):
            # No filtramos existencia: hacemos como si hubiera salido bien
            # pero llevamos al usuario igual al paso 2 (donde el codigo nunca
            # va a ser valido). Tambien podriamos quedarnos en la misma pagina;
            # elegimos esto para que el flujo siempre se vea identico.
            session['login_code_email'] = email
            flash('Si el email está registrado, te enviamos un código.', 'success')

            return redirect(url_for('auth.login_code_verify'))

        _flash_errores_api(resultado)

        return redirect(url_for('auth.login_code_request'))

    return render_template('login_code_request.html', recaptcha_site_key=RECAPTCHA_SITE_KEY)


@auth_bp.route('/login/code/verify', methods=['GET', 'POST'])
def login_code_verify():
    """Paso 2: el usuario ingresa el codigo recibido y le damos JWT."""
    if usuario_actual():
        return redirect(url_for('auth.dashboard'))

    email = session.get('login_code_email', '')

    if not email:
        flash('Primero pedinos un código.', 'error')

        return redirect(url_for('auth.login_code_request'))

    if request.method == 'POST':
        codigo = request.form.get('codigo', '').strip()

        if len(codigo) != LOGIN_CODE_LEN or not codigo.isdigit():
            flash(f'El código debe tener {LOGIN_CODE_LEN} dígitos numéricos.', 'error')

            return redirect(url_for('auth.login_code_verify'))

        resultado = api.verificar_login_code(email, codigo)

        if resultado.get('ok'):
            guardar_sesion(resultado['token'], resultado['usuario'])
            session.pop('login_code_email', None)
            flash(f"¡Bienvenido, {resultado['usuario']['nombre']}!", 'success')

            return redirect(url_for('auth.dashboard'))

        _flash_errores_api(resultado)

        return redirect(url_for('auth.login_code_verify'))

    return render_template(
        'login_code_verify.html',
        email=email,
        codigo_len=LOGIN_CODE_LEN,
    )


# ---------------------------------------------------------------
# Logout y dashboard
# ---------------------------------------------------------------

@auth_bp.route('/logout', methods=['POST'])
def logout():
    limpiar_sesion()
    flash('Cerraste sesión.', 'success')

    return redirect(url_for('auth.login'))


@auth_bp.route('/dashboard')
@requiere_login()
def dashboard():
    # Refrescamos los datos del usuario contra la API por si cambiaron.
    usuario = api.obtener_me(token_actual()) or usuario_actual()

    return render_template('dashboard.html', usuario=usuario)
