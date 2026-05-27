"""Cliente HTTP a la API backend.

Todas las funciones devuelven un dict con la forma:
  - {'ok': True, ...datos}                     si la API respondio 2xx
  - {'ok': False, 'status': int, 'error_response': {...}}   si la API respondio error
  - {'ok': False, 'status': 0, 'error_response': {...}}      si fallo la conexion
"""
import logging

import requests

from ..constants import API_BASE_URL, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)


def _error_conexion() -> dict:
    return {
        'ok':             False,
        'status':         0,
        'error_response': {'errors': [{'description': 'No se pudo conectar con la API. Verificá que esté corriendo.'}]},
    }


def _respuesta_error(response) -> dict:
    try:
        cuerpo = response.json()
    except Exception:
        cuerpo = {'errors': [{'description': f'Error del servidor: HTTP {response.status_code}'}]}

    return {'ok': False, 'status': response.status_code, 'error_response': cuerpo}


def _post(path: str, body: dict) -> dict:
    try:
        return requests.post(f'{API_BASE_URL}{path}', json=body, timeout=REQUEST_TIMEOUT)
    except requests.exceptions.ConnectionError:
        logger.error(f'No se pudo conectar con la API en {API_BASE_URL}')

        return None


def _get(path: str, token: str = '') -> dict:
    headers = {'Authorization': f'Bearer {token}'} if token else {}

    try:
        return requests.get(f'{API_BASE_URL}{path}', headers=headers, timeout=REQUEST_TIMEOUT)
    except requests.exceptions.ConnectionError:
        logger.error(f'No se pudo conectar con la API en {API_BASE_URL}')

        return None


# ---------------------------------------------------------------
# Endpoints publicos
# ---------------------------------------------------------------

def registrar(email: str, nombre: str, password: str, recaptcha_token: str) -> dict:
    response = _post('/register', {
        'email':           email,
        'nombre':          nombre,
        'password':        password,
        'recaptcha_token': recaptcha_token,
    })

    if response is None:
        return _error_conexion()

    if response.status_code == 201:
        return {'ok': True, 'usuario': response.json()}

    return _respuesta_error(response)


def login(email: str, password: str, recaptcha_token: str) -> dict:
    response = _post('/login', {
        'email':           email,
        'password':        password,
        'recaptcha_token': recaptcha_token,
    })

    if response is None:
        return _error_conexion()

    if response.status_code == 200:
        data = response.json()

        return {'ok': True, 'token': data['token'], 'usuario': data['usuario']}

    return _respuesta_error(response)


def solicitar_password_reset(email: str, recaptcha_token: str) -> dict:
    """Pide a la API que genere un token de reset. Devuelve el token crudo + usuario."""
    response = _post('/password-reset/request', {
        'email':           email,
        'recaptcha_token': recaptcha_token,
    })

    if response is None:
        return _error_conexion()

    if response.status_code == 200:
        return {'ok': True, **response.json()}

    return _respuesta_error(response)


def confirmar_password_reset(token: str, password: str) -> dict:
    response = _post('/password-reset/confirm', {
        'token':    token,
        'password': password,
    })

    if response is None:
        return _error_conexion()

    if response.status_code == 200:
        return {'ok': True, **response.json()}

    return _respuesta_error(response)


def solicitar_login_code(email: str, recaptcha_token: str) -> dict:
    """Pide a la API que genere un codigo de login. Devuelve el codigo crudo + usuario."""
    response = _post('/login-code/request', {
        'email':           email,
        'recaptcha_token': recaptcha_token,
    })

    if response is None:
        return _error_conexion()

    if response.status_code == 200:
        return {'ok': True, **response.json()}

    return _respuesta_error(response)


def verificar_login_code(email: str, codigo: str) -> dict:
    response = _post('/login-code/verify', {'email': email, 'codigo': codigo})

    if response is None:
        return _error_conexion()

    if response.status_code == 200:
        data = response.json()

        return {'ok': True, 'token': data['token'], 'usuario': data['usuario']}

    return _respuesta_error(response)


# ---------------------------------------------------------------
# Endpoints autenticados
# ---------------------------------------------------------------

def obtener_me(token: str) -> dict:
    response = _get('/me', token=token)

    if response is None:
        return {}

    if response.status_code == 200:
        return response.json()

    return {}
