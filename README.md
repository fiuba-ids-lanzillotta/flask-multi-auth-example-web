# Flask Multi Auth Example - Web

> **Aviso:** este proyecto es **codigo de ejemplo** con fines didacticos. Puede contener errores, simplificaciones o decisiones de diseno discutibles. Si se usa como base para un trabajo practico u otro entregable, **debe adaptarse a las buenas practicas y consignas especificas de la materia/catedra** (estilo de codigo, manejo de errores, validaciones, tests, estructura, etc.).

## Motivacion

Este proyecto es el **frontend** del ejemplo integrador `flask-multi-auth-example`. Muestra como armar las pantallas de autenticacion de una aplicacion **con multiples flujos**:

1. **Registro** con email + password.
2. **Login clasico** con email + password.
3. **Olvido de password**: el usuario pide un link, lo recibe por email y elige una contrasena nueva.
4. **Login passwordless**: en lugar de password el usuario pide un **codigo numerico** que recibe por email y lo ingresa.

El frontend ademas:

- Renderiza el **widget reCAPTCHA v2** en cada formulario sensible.
- **Envia los emails** (la API solo genera tokens/codigos; el web tiene los templates Jinja y dispara el SMTP via Flask-Mail).
- Maneja la sesion del usuario (JWT recibido de la API guardado en `flask.session`).

## Arquitectura

```
  Browser
     |
     v
  Flask Web (este proyecto, puerto 5001)
     |
     |  POST con email/password/codigo + g-recaptcha-response
     v
  Flask API (flask-multi-auth-example-api, puerto 5000)
     |
     +--> verifica reCAPTCHA contra Google
     +--> persiste en MySQL (usuarios, password_reset_tokens, login_codes)
     |
     v
  Devuelve token/codigo crudo al Web
     |
     v
  Web renderiza template Jinja del email y lo envia via Flask-Mail (SMTP)
```

## Estructura del proyecto

```
flask-multi-auth-example-web/
├── app.py                              # Entry point Flask (puerto 5001)
├── requirements.txt                    # Dependencias Python
├── .env.example                        # Variables de entorno de ejemplo
├── flask_multi_auth_example_web/
│   ├── constants.py                    # URLs, claves recaptcha, config SMTP
│   ├── utils.py                        # Sesion + decoradores + helpers
│   ├── routes/
│   │   └── auth.py                     # Login, register, forgot, reset, login/code
│   └── services/
│       ├── api.py                      # Cliente HTTP a la API backend
│       └── mailer.py                   # Envio de emails con Flask-Mail
├── templates/
│   ├── base.html                       # Layout principal
│   ├── 404.html
│   ├── components/
│   │   ├── flash_messages.html         # Mensajes flash (success / error)
│   │   └── recaptcha.html              # Widget reCAPTCHA v2
│   ├── login.html
│   ├── login_code_request.html         # Paso 1: pedir codigo
│   ├── login_code_verify.html          # Paso 2: ingresar codigo
│   ├── register.html
│   ├── forgot.html                     # Solicitar reseteo de password
│   ├── reset.html                      # Elegir nueva password con token
│   ├── dashboard.html
│   └── emails/
│       ├── _base.html                  # Layout HTML de emails (CSS inline)
│       ├── welcome.html                # Bienvenida tras registro
│       ├── welcome.txt
│       ├── password_reset.html         # Link para resetear el password
│       ├── password_reset.txt
│       ├── password_changed.html       # Aviso tras cambio efectivo de password
│       ├── password_changed.txt
│       ├── login_code.html             # Codigo OTP para login passwordless
│       └── login_code.txt
└── static/
    └── css/styles.css                  # Estilos del sitio
```

## Requisitos previos

- Python 3.10+
- La API (`flask-multi-auth-example-api`) corriendo en el puerto 5000
- Una **site key publica de reCAPTCHA v2** (la **secret** la usa la API)
- Credenciales SMTP de algun proveedor para mandar emails. Recomendado para desarrollo: [Mailtrap](https://mailtrap.io/) (captura los emails sin entregarlos a un destinatario real).

## Instalacion y ejecucion

1. **Configurar variables de entorno:** copiar `.env.example` a `.env` y editar al menos `RECAPTCHA_SITE_KEY`, `MAIL_USERNAME` y `MAIL_PASSWORD` (ver [Variables de entorno](#variables-de-entorno)).

2. **Levantar la API primero** (ver README de `flask-multi-auth-example-api`).

3. **Levantar el web.** El proyecto incluye scripts de setup que crean el entorno virtual, instalan las dependencias y arrancan la app.

   **Con virtualenv:**

   ```bash
   # Windows
   setup_virtualenv.bat

   # Linux / macOS
   chmod +x setup_virtualenv.sh
   ./setup_virtualenv.sh
   ```

   **Con pipenv:**

   ```bash
   # Windows
   setup_pipenv.bat

   # Linux / macOS
   chmod +x setup_pipenv.sh
   ./setup_pipenv.sh
   ```

Una vez iniciada, el web estara disponible en `http://localhost:5001/`.

## Variables de entorno

| Variable               | Default                                                  | Descripcion                                                            |
|------------------------|----------------------------------------------------------|------------------------------------------------------------------------|
| `SECRET_KEY`           | `change-me-please-frontend`                              | Clave con la que Flask firma las cookies de sesion                     |
| `API_BASE_URL`         | `http://localhost:5000/flask_multi_auth_example_api`     | URL base de la API backend                                             |
| `PUBLIC_URL`           | `http://localhost:5001`                                  | URL publica del frontend (usada para armar los links de los emails)    |
| `REQUEST_TIMEOUT`      | `10`                                                     | Timeout en segundos para las requests al backend                       |
| `RECAPTCHA_SITE_KEY`   | (clave de test de Google)                                | Site key publica que se renderiza en el widget reCAPTCHA v2            |
| `MAIL_SERVER`          | `sandbox.smtp.mailtrap.io`                               | Host SMTP                                                              |
| `MAIL_PORT`            | `2525`                                                   | Puerto SMTP                                                            |
| `MAIL_USE_TLS`         | `true`                                                   | Usar STARTTLS                                                          |
| `MAIL_USE_SSL`         | `false`                                                  | Usar SSL desde el principio (excluyente con TLS)                       |
| `MAIL_USERNAME`        | -                                                        | Usuario SMTP                                                           |
| `MAIL_PASSWORD`        | -                                                        | Password SMTP (en Gmail con 2FA: usar **app password** de 16 chars)    |
| `MAIL_DEFAULT_SENDER`  | `no-reply@multi-auth-example.local`                      | Direccion `From` de los emails enviados                                |
| `MAIL_SUPPRESS_SEND`   | `false`                                                  | Si es `true`, Flask-Mail renderiza pero no envia los emails            |

En produccion definir siempre un `SECRET_KEY` propio y secreto. La `RECAPTCHA_SITE_KEY` de test de Google solo es valida en localhost y siempre resuelve el captcha como exitoso.

## Paginas

| Ruta                          | Metodo   | Acceso       | Descripcion                                                       |
|-------------------------------|----------|--------------|-------------------------------------------------------------------|
| `/`                           | GET      | -            | Redirige al dashboard o al login segun haya sesion                |
| `/login`                      | GET/POST | Publico      | Login con email + password (captcha)                              |
| `/login/code`                 | GET/POST | Publico      | Paso 1 del login passwordless: ingresar email (captcha)           |
| `/login/code/verify`          | GET/POST | Publico      | Paso 2 del login passwordless: ingresar codigo recibido por mail  |
| `/register`                   | GET/POST | Publico      | Registro de usuario (captcha)                                     |
| `/forgot`                     | GET/POST | Publico      | Solicitar el link de reseteo de password (captcha)                |
| `/reset/<token>`              | GET/POST | Publico      | Elegir una nueva password usando el token del email               |
| `/dashboard`                  | GET      | Autenticado  | Pagina autenticada con los datos del usuario                      |
| `/logout`                     | POST     | Autenticado  | Cierra sesion                                                     |

## Flujo principal

Cada uno de los cuatro flujos termina en `/dashboard` (con sesion activa) o vuelve al `/login`.

### Login clasico

1. El usuario entra a `/login`, completa email y password y resuelve el captcha.
2. El web hace `POST /login` a la API con `recaptcha_token` en el body.
3. La API valida el captcha contra Google, verifica las credenciales y devuelve `{token, usuario}`.
4. El web guarda **ambos en `flask.session`** y redirige a `/dashboard`.

### Registro

1. El usuario entra a `/register`, completa email + nombre + password y resuelve el captcha.
2. El web hace `POST /register` a la API.
3. Si la API devuelve `201`, el web manda al usuario a `/login`.

### Olvido de password (forgot + reset)

1. El usuario entra a `/forgot`, ingresa su email y resuelve el captcha.
2. El web hace `POST /password-reset/request` a la API.
3. Si el email existe, la API genera un token, guarda su hash y devuelve el token crudo al web.
4. El web renderiza el template `emails/password_reset.html` con el link `PUBLIC_URL/reset/<token>` y lo envia con Flask-Mail.
5. El usuario hace click en el link, ingresa un password nuevo y lo confirma. El web hace `POST /password-reset/confirm`.
6. La API valida el token, lo marca como usado y actualiza el hash del password.

> Si el email **no esta registrado**, el web traduce el 404 de la API a un mensaje neutro identico al de exito ("si el email esta registrado te llegara un mail") para no permitir enumerar cuentas.

### Login passwordless con codigo

1. El usuario entra a `/login/code`, ingresa su email y resuelve el captcha.
2. El web hace `POST /login-code/request` a la API.
3. Si el email existe, la API genera un codigo de 6 digitos, guarda su hash y devuelve el codigo crudo al web.
4. El web renderiza el template `emails/login_code.html` con el codigo y lo envia con Flask-Mail.
5. El web guarda el email en `session['login_code_email']` y redirige a `/login/code/verify`.
6. El usuario ingresa el codigo. El web hace `POST /login-code/verify`.
7. La API valida el codigo (existente, vigente, no usado), lo marca como usado y devuelve `{token, usuario}`.
8. El web guarda la sesion y redirige a `/dashboard`.

## reCAPTCHA

Cada formulario sensible incluye el parcial `templates/components/recaptcha.html`, que renderiza el widget de Google con `data-sitekey="{{ recaptcha_site_key }}"`. El script de Google se inyecta via `{% block extra_js %}` en el template padre.

Cuando el usuario submitea el form, el browser agrega el campo oculto `g-recaptcha-response` con el token resuelto. El web lo lee desde `request.form` y lo reenvia a la API en el body JSON como `recaptcha_token`. **Es la API la que verifica el token contra Google**: el web solo lo transporta.

Esta separacion tiene un motivo: los tokens de reCAPTCHA son **de un solo uso**. Si los validara primero el web y luego la API, el segundo intento fallaria.

## Envio de emails

El proyecto usa **Flask-Mail** con SMTP configurado por variables de entorno. Cada email tiene **dos templates**:

- `templates/emails/<nombre>.html` — version HTML, hereda de `_base.html` que define el layout con **CSS inline** (cabecera con gradiente, tarjeta, footer) compatible con Gmail, Outlook, etc.
- `templates/emails/<nombre>.txt` — version texto plano para clientes que no muestran HTML.

`services/mailer.py` renderiza ambos templates con `render_template`, los mete en un `Message` de Flask-Mail y envia. Hoy hay cuatro emails:

| Email                | Trigger                                | Templates                                  |
|----------------------|----------------------------------------|--------------------------------------------|
| Bienvenida           | POST `/register` exitoso               | `emails/welcome.html` + `.txt`             |
| Reset de password    | POST `/forgot` exitoso                 | `emails/password_reset.html` + `.txt`      |
| Password cambiado    | POST `/reset/<token>` exitoso          | `emails/password_changed.html` + `.txt`    |
| Codigo de login      | POST `/login/code` exitoso             | `emails/login_code.html` + `.txt`          |

> Los emails de **bienvenida** y **password cambiado** se envian con un patron *best-effort*: si el mailer falla, el flujo de negocio (usuario creado / password actualizado) ya se completo, asi que solo se loguea la excepcion y el usuario igual ve el mensaje de exito. En cambio los emails de **reset** y **login code** son criticos para el flujo: si fallan, se devuelve un error al usuario para que pueda reintentar.

Para **desarrollo sin SMTP**, se puede setear `MAIL_SUPPRESS_SEND=true` en el `.env`: Flask-Mail va a renderizar los emails y loguearlos pero no los entrega.

### Por que el web manda los emails (y no la API)

La API es un servicio JSON puro: **no tiene templates** ni configuracion SMTP. Quien tiene Jinja2 a mano para renderizar HTML lindo es el web. Por eso la API genera el token o codigo, lo guarda hasheado en la base, y devuelve el valor crudo al web (en la response del request). El web arma el link / muestra el codigo en el template Jinja correspondiente y dispara `mail.send(...)`.

> **Trade-off didactico:** en un sistema "puro" la generacion del secreto y el envio del mensaje deberian vivir juntos (en el backend) para que el secreto nunca cruce la red dos veces. Aqui se prioriza la claridad pedagogica: el web es el unico responsable del UI/UX (templates) y la API el unico responsable de los datos.

## Por que el JWT vive en `flask.session` y no en el browser

Una opcion tradicional para SPAs es guardar el JWT en `localStorage` o en una cookie accesible desde JavaScript. En este ejemplo se opto por **mantener el token completamente del lado del servidor**, dentro de la sesion de Flask:

- El navegador solo ve la **cookie de sesion firmada** de Flask (`session`), nunca el JWT en si.
- El frontend (Flask) es quien lee el token de la sesion y lo envia a la API como `Authorization: Bearer ...`.
- Esto evita exponer el JWT al JavaScript del cliente y, en consecuencia, **reduce la superficie de ataque** ante XSS.

Es una decision coherente con el patron del proyecto (renderizado del lado del servidor, mismo estilo que `flask-auth-roles-example-web` y `student-grades-example-web`). En una arquitectura cliente-servidor pura (SPA + API), esta separacion no aplicaria y la decision de donde guardar el token tendria otros trade-offs.

## Manejo de errores

El frontend define un **error handler 404** centralizado en `app.py` que renderiza `templates/404.html`. Para todos los errores que vienen de la API (credenciales invalidas, captcha rechazado, token expirado, etc.), el web extrae las `description` del body de error y las muestra al usuario como mensajes flash.

Para no filtrar la existencia de cuentas en las pantallas publicas (`/forgot`, `/login/code`), el web detecta el `code: usuario.not.found` que devuelve la API y lo traduce a un mensaje neutro identico al de exito.

## Glosario de terminos

- **Flask**: micro framework web de Python. Renderiza HTML via Jinja2 (SSR).
- **Jinja2**: motor de templates que usa Flask para generar HTML dinamico.
- **Template base (`base.html`)**: plantilla con la estructura comun (header, footer, flash) de la que heredan las paginas via `{% extends %}`.
- **`{% block %}`**: zona del template padre que un template hijo puede sobreescribir.
- **`{% include %}`**: directiva Jinja que inserta un parcial reutilizable (componentes como `recaptcha.html` o `flash_messages.html`).
- **Blueprint (Flask)**: mecanismo para agrupar rutas relacionadas en modulos (`routes/auth.py`).
- **Service**: capa con la logica de invocacion a recursos externos. En este proyecto hay dos: `services/api.py` (HTTP a la API) y `services/mailer.py` (SMTP).
- **`session` (Flask)**: cookie firmada que vive en el browser y guarda datos del usuario logueado (token, info basica). Requiere `app.secret_key` para firmarse.
- **Flash message**: mensaje temporal de una sola lectura que Flask muestra al usuario tras una accion (exito o error).
- **JWT (JSON Web Token)**: token firmado que la API entrega tras un login exitoso y que el web reenvia en `Authorization: Bearer ...`.
- **Flask-Mail**: extension de Flask para enviar emails con SMTP. Acepta `body` (texto) y `html` en el mismo `Message`.
- **CSS inline**: estilos escritos directamente en el atributo `style` de cada elemento. Es la unica forma confiable de estilar emails HTML porque muchos clientes (Gmail) descartan los `<style>`.
- **SMTP**: protocolo estandar para enviar emails. Cada proveedor expone host, puerto, usuario, password.
- **Mailtrap**: servicio que captura los emails enviados en desarrollo, en una bandeja de prueba, sin entregarlos al destinatario real.
- **App password (Gmail)**: clave especifica que Gmail genera para apps externas cuando hay 2FA habilitado; reemplaza el password normal en el SMTP.
- **reCAPTCHA v2**: widget de Google con la opcion "No soy un robot". Genera un token que el browser manda al servidor; el servidor lo valida contra `https://www.google.com/recaptcha/api/siteverify`.
- **Site key / Secret key**: par de claves de reCAPTCHA. La **site key** es publica (la usa el widget en el HTML); la **secret** es privada y solo la conoce el backend que valida contra Google.
- **`g-recaptcha-response`**: nombre del campo oculto que el widget de Google agrega al form con el token resuelto.
- **Passwordless / OTP**: estrategia de autenticacion sin password. El usuario recibe un codigo de un solo uso (OTP - One-Time Password) por un canal verificado (email/SMS/app) y lo ingresa para iniciar sesion.
- **Magic link**: variante de passwordless donde en vez de un codigo se manda un link que loguea al usuario al hacer clic. En este ejemplo el reset de password usa una idea similar (link con token), pero requiere elegir una contrasena nueva en lugar de loguear.
- **`requests`**: libreria de Python que el frontend usa para hacer llamadas HTTP a la API.
- **SSR (Server-Side Rendering)**: renderizado del HTML en el servidor (con Jinja2) antes de enviarlo al navegador. Es el enfoque usado en este frontend.
- **SPA (Single Page Application)**: alternativa al SSR donde el frontend corre como JavaScript en el navegador y consume la API directamente. **No** es lo que hace este proyecto.
- **Decorador (`@requiere_login`)**: funcion de Python que envuelve a otra para agregarle comportamiento. Aca se usa para exigir sesion activa en las vistas autenticadas.
- **Entorno virtual**: directorio aislado con la version de Python y las dependencias del proyecto.
- **virtualenv / pipenv**: herramientas para crear entornos virtuales de Python.
