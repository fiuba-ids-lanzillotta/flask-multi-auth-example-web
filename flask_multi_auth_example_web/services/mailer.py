"""Envio de emails usando Flask-Mail + templates Jinja2.

Cada email tiene dos templates en `templates/emails/`:
  - <nombre>.html  : version HTML, hereda de _base.html (layout con estilos inline)
  - <nombre>.txt   : version texto plano (fallback para clientes que no muestran HTML)

Las funciones publicas componen ambos cuerpos, los meten en un Message y los disparan.
"""
import logging

from flask import render_template, current_app
from flask_mail import Mail, Message

from ..constants import PUBLIC_URL

logger = logging.getLogger(__name__)


def _enviar(asunto: str, destinatario: str, template_base: str, contexto: dict) -> None:
    """Renderiza la version HTML y la TXT del template y envia el email."""
    cuerpo_html = render_template(f'emails/{template_base}.html', **contexto)
    cuerpo_txt  = render_template(f'emails/{template_base}.txt',  **contexto)

    mensaje = Message(
        subject=asunto,
        recipients=[destinatario],
        body=cuerpo_txt,
        html=cuerpo_html,
    )

    mail = Mail(current_app)
    mail.send(mensaje)

    logger.info(f"Email '{asunto}' enviado a {destinatario} (template: {template_base})")


# ---------------------------------------------------------------
# Emails de cada flujo
# ---------------------------------------------------------------

def enviar_password_reset(usuario: dict, token: str, expira_en: str) -> None:
    """Manda el email con el link para resetear el password."""
    link = f"{PUBLIC_URL}/reset/{token}"

    _enviar(
        asunto='Restablecé tu contraseña',
        destinatario=usuario['email'],
        template_base='password_reset',
        contexto={
            'usuario':   usuario,
            'link':      link,
            'expira_en': expira_en,
        },
    )


def enviar_bienvenida(usuario: dict) -> None:
    """Manda el email de bienvenida tras un registro exitoso."""
    _enviar(
        asunto='¡Bienvenido a Multi Auth!',
        destinatario=usuario['email'],
        template_base='welcome',
        contexto={
            'usuario':   usuario,
            'login_url': f"{PUBLIC_URL}/login",
        },
    )


def enviar_password_cambiado(usuario: dict) -> None:
    """Manda el aviso de que el password fue cambiado con exito."""
    _enviar(
        asunto='Tu contraseña fue actualizada',
        destinatario=usuario['email'],
        template_base='password_changed',
        contexto={
            'usuario':   usuario,
            'login_url': f"{PUBLIC_URL}/login",
        },
    )


def enviar_login_code(usuario: dict, codigo: str, expira_en: str) -> None:
    """Manda el email con el codigo numerico de un solo uso."""
    _enviar(
        asunto='Tu código de acceso',
        destinatario=usuario['email'],
        template_base='login_code',
        contexto={
            'usuario':   usuario,
            'codigo':    codigo,
            'expira_en': expira_en,
        },
    )
