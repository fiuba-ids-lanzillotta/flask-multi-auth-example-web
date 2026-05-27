import logging
import os

from flask import Flask, render_template
from flask_mail import Mail

from flask_multi_auth_example_web.routes.auth import auth_bp
from flask_multi_auth_example_web.constants import (
    MAIL_SERVER,
    MAIL_PORT,
    MAIL_USE_TLS,
    MAIL_USE_SSL,
    MAIL_USERNAME,
    MAIL_PASSWORD,
    MAIL_DEFAULT_SENDER,
    MAIL_SUPPRESS_SEND,
)

logging.basicConfig(level=logging.DEBUG, format='%(levelname)s - %(name)s - %(message)s')

app = Flask(
    __name__,
    template_folder='templates',
    static_folder='static',
)
app.json.sort_keys = False
app.secret_key = os.getenv('SECRET_KEY', 'change-me-please-frontend')

# Configuracion de Flask-Mail (SMTP)
app.config['MAIL_SERVER']         = MAIL_SERVER
app.config['MAIL_PORT']           = MAIL_PORT
app.config['MAIL_USE_TLS']        = MAIL_USE_TLS
app.config['MAIL_USE_SSL']        = MAIL_USE_SSL
app.config['MAIL_USERNAME']       = MAIL_USERNAME
app.config['MAIL_PASSWORD']       = MAIL_PASSWORD
app.config['MAIL_DEFAULT_SENDER'] = MAIL_DEFAULT_SENDER
app.config['MAIL_SUPPRESS_SEND']  = MAIL_SUPPRESS_SEND

mail = Mail(app)

app.register_blueprint(auth_bp)


@app.errorhandler(404)
def page_not_found(error):
    return render_template('404.html', error=error), 404


if __name__ == '__main__':
    app.run(debug=True, port=5001)
