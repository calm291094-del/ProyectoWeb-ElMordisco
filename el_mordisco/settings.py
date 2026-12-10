"""
Configuración global del proyecto «El Mordisco».

Cada bloque explica QUÉ hace y QUÉ requisito del trabajo cubre
(RF = requisito funcional, RNF = requisito no funcional).
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# ADVERTENCIA: en desarrollo la clave es fija para simplificar.
# En producción debe leerse de una variable de entorno y mantenerse secreta.
SECRET_KEY = 'django-insecure-el-mordisco-trabajo-final-cambiar-en-produccion'

DEBUG = True   # en producción real: False (aquí True para que el servidor sirva /static/ y /media/)

ALLOWED_HOSTS = ['*']

# Despliegue detrás de un proxy con HTTPS (ver sección de despliegue del manual):
# le dice a Django que la conexión del navegador es https aunque internamente sea http.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Orígenes de confianza para el token CSRF; se llena desde el entorno al desplegar:
#   export CSRF_ORIGINS=https://tu-dominio.example.com
CSRF_TRUSTED_ORIGINS = [o for o in os.environ.get('CSRF_ORIGINS', '').split(',') if o]

# ---------------------------------------------------------------------------
# Aplicaciones instaladas
# ---------------------------------------------------------------------------
INSTALLED_APPS = [
    'django.contrib.admin',          # panel general de Django (respaldo)
    'django.contrib.auth',           # utilidades de contraseñas (hash)
    'django.contrib.contenttypes',
    'django.contrib.sessions',       # guarda el carrito y la sesión del cliente
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'tienda',                        # nuestra aplicación principal
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',   # protección CSRF (glosario)
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'el_mordisco.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                # pasa el usuario conectado y el tamaño del carrito a TODAS las páginas
                'tienda.context.usuario_en_sesion',
            ],
        },
    },
]

WSGI_APPLICATION = 'el_mordisco.wsgi.application'

# ---------------------------------------------------------------------------
# Base de datos (RNF10: SQLite en desarrollo, PostgreSQL en producción)
# ---------------------------------------------------------------------------
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.environ.get('DB_PATH', str(BASE_DIR / 'db.sqlite3')),
        # Para producción con PostgreSQL (RNF10) bastaría cambiar a:
        # 'ENGINE': 'django.db.backends.postgresql',
        # 'NAME': 'elmordisco', 'USER': '...', 'PASSWORD': '...',
        # 'HOST': 'localhost', 'PORT': '5432',
    }
}

# ---------------------------------------------------------------------------
# Contraseñas (RNF1: hash bcrypt, nunca texto plano)
# BCryptSHA256 es el algoritmo preferido; PBKDF2 queda como respaldo.
# ---------------------------------------------------------------------------
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.BCryptSHA256PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2PasswordHasher',
    'django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher',
]

AUTH_PASSWORD_VALIDATORS = []   # la política de fortaleza la valida nuestra app (RF03)

LANGUAGE_CODE = 'es'
TIME_ZONE = 'America/Havana'    # horario de la cafetería (RNF6)
USE_I18N = True
USE_TZ = True

# ---------------------------------------------------------------------------
# Archivos estáticos (CSS/JS/IMG) y archivos subidos (fotos de productos)
# ---------------------------------------------------------------------------
STATIC_URL = 'static/'
MEDIA_URL = 'media/'
MEDIA_ROOT = os.environ.get('MEDIA_PATH', str(BASE_DIR / 'media'))

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# ---------------------------------------------------------------------------
# Seguridad para producción (RNF7: HTTPS/TLS)
# En desarrollo se dejan desactivadas para poder probar en localhost.
# Al desplegar con dominio propio, descomentar:
# ---------------------------------------------------------------------------
# SECURE_SSL_REDIRECT = True          # redirige http:// hacia https://
# SESSION_COOKIE_SECURE = True        # la cookie de sesión solo viaja cifrada
# CSRF_COOKIE_SECURE = True
# SECURE_HSTS_SECONDS = 31536000      # fuerza HTTPS durante un año
