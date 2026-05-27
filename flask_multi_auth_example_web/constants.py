import os
from dotenv import load_dotenv

load_dotenv()


def _bool(valor: str, default: bool = False) -> bool:
    return str(valor or '').strip().lower() == 'true' if valor is not None else default


# URL base de la API backend (flask-multi-auth-example-api)
API_BASE_URL = os.getenv('API_BASE_URL', 'http://localhost:5000/flask_multi_auth_example_api')

# URL publica del frontend (usada para armar links en los emails)
PUBLIC_URL = os.getenv('PUBLIC_URL', 'http://localhost:5001')

# Timeout para las requests al backend (segundos)
REQUEST_TIMEOUT = int(os.getenv('REQUEST_TIMEOUT', '10'))

# Reglas de dominio sobre el password (espejadas con la API)
PASSWORD_MIN_LEN = 8
PASSWORD_MAX_LEN = 64

# Longitud del codigo de login enviado por email
LOGIN_CODE_LEN = 6

# ---------------------------------------------------------------
# reCAPTCHA v2
# ---------------------------------------------------------------
# Site key publica que se renderiza en el widget del HTML.
RECAPTCHA_SITE_KEY = os.getenv(
    'RECAPTCHA_SITE_KEY',
    '6LeIxAcTAAAAAJcZVRqyHh71UMIEGNQ_MXjiZKhI'  # test key de Google (siempre valida)
)

# ---------------------------------------------------------------
# SMTP (Flask-Mail)
# ---------------------------------------------------------------
MAIL_SERVER         = os.getenv('MAIL_SERVER', 'localhost')
MAIL_PORT           = int(os.getenv('MAIL_PORT', '25'))
MAIL_USE_TLS        = _bool(os.getenv('MAIL_USE_TLS'), False)
MAIL_USE_SSL        = _bool(os.getenv('MAIL_USE_SSL'), False)
MAIL_USERNAME       = os.getenv('MAIL_USERNAME') or None
MAIL_PASSWORD       = os.getenv('MAIL_PASSWORD') or None
MAIL_DEFAULT_SENDER = os.getenv('MAIL_DEFAULT_SENDER', 'no-reply@multi-auth-example.local')
MAIL_SUPPRESS_SEND  = _bool(os.getenv('MAIL_SUPPRESS_SEND'), False)
