from pathlib import Path
from decouple import config, Csv

BASE_DIR = Path(__file__).resolve().parent.parent

# ============================================================
# SEGURIDAD
# Ningún secreto va en el código: todo se lee desde el archivo .env
# (que NO se sube a GitHub). Ver .env.example como plantilla.
# ============================================================
SECRET_KEY = config('SECRET_KEY')
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1', cast=Csv())

# ============================================================
# APLICACIONES
# ============================================================
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'drf_yasg',          # Documentación Swagger / ReDoc
    'gestion',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'gestion.middleware.Custom404Middleware',
]

ROOT_URLCONF = 'drf.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'drf.wsgi.application'

# BASE DE DATOS (MySQL - WampServer)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': config('DB_NAME'),
        'USER': config('DB_USER'),
        'PASSWORD': config('DB_PASSWORD'),
        'HOST': config('DB_HOST'),
        'PORT': config('DB_PORT'),
        'OPTIONS': {
            'charset': 'utf8mb4',
            'init_command': "SET default_storage_engine=MyISAM;",
        },
    }
}

# ============================================================
# VALIDACIÓN DE CONTRASEÑAS
# ============================================================
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# ============================================================
# AUTENTICACIÓN Y SESIONES (Evaluación 4)
# ============================================================
# Rutas del flujo de login / logout (nombres definidos en drf/urls.py)
LOGIN_URL = 'login'
LOGIN_REDIRECT_URL = 'inicio'
LOGOUT_REDIRECT_URL = 'inicio'

# Sesiones guardadas en la base de datos (tabla django_session)
SESSION_ENGINE = 'django.contrib.sessions.backends.db'
SESSION_COOKIE_NAME = 'gestion_sessionid'
SESSION_COOKIE_AGE = 60 * 30            # la sesión dura 30 minutos...
SESSION_SAVE_EVERY_REQUEST = True       # ...de INACTIVIDAD (se renueva en cada petición)
SESSION_EXPIRE_AT_BROWSER_CLOSE = True  # se cierra al cerrar el navegador
SESSION_COOKIE_HTTPONLY = True          # JavaScript no puede leer la cookie
SESSION_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_SAMESITE = 'Lax'

# ============================================================
# API REST: autenticación por sesión + permisos de Django
# ============================================================
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'gestion.permissions.PermisosDeModelo',
    ],
}

# ============================================================
# DOCUMENTACIÓN: drf-yasg (Swagger / ReDoc)
# ============================================================
SWAGGER_SETTINGS = {
    'USE_SESSION_AUTH': True,                 # muestra Login/Logout en Swagger
    'LOGIN_URL': '/login/',
    'LOGOUT_URL': '/logout/',
    'DEFAULT_AUTO_SCHEMA_CLASS': 'gestion.swagger.EtiquetaPorRecurso',
    'SECURITY_DEFINITIONS': None,             # la sesión de Django se usa vía cookie
    'DOC_EXPANSION': 'list',
    'OPERATIONS_SORTER': 'alpha',
    'TAGS_SORTER': 'alpha',
}
REDOC_SETTINGS = {
    'EXPAND_RESPONSES': '200,201',
    'HIDE_HOSTNAME': False,
}

# ============================================================
# REGISTRO (LOGGING) -> visible en la consola de runserver
# ============================================================
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'simple': {'format': '[{asctime}] {levelname} {name}: {message}', 'style': '{'},
    },
    'handlers': {
        'consola': {'class': 'logging.StreamHandler', 'formatter': 'simple'},
    },
    'loggers': {
        'gestion.seguridad': {'handlers': ['consola'], 'level': 'INFO', 'propagate': False},
    },
}

# ============================================================
# INTERNACIONALIZACIÓN
# ============================================================
LANGUAGE_CODE = 'es-cl'
TIME_ZONE = 'America/Santiago'
USE_I18N = True
USE_TZ = False

STATIC_URL = 'static/'

MAILERS = {
    'default': {
        'BACKEND': 'django.core.mail.backends.console.EmailBackend',
    },
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
