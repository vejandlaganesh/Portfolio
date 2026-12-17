import os
import sys
from pathlib import Path
import mimetypes

try:
    from dotenv import load_dotenv
    # Load .env relative to the project root, just in case
    env_path = Path(__file__).resolve().parent.parent / '.env'
    load_dotenv(dotenv_path=env_path)
except ImportError:
    pass


mimetypes.add_type("text/css", ".css", True)

BASE_DIR=Path(__file__).resolve().parent.parent

# DEBUG must be OFF in production - set DEBUG=False (or leave unset) in
# your Render/host environment. It only defaults to True for local runs.
# Render sets RENDER=true automatically, so a forgotten DEBUG variable there now means
# "off" instead of "on". Local runs (no RENDER variable) still default to on.
DEBUG = os.environ.get("DEBUG", "False" if os.environ.get("RENDER") else "True").lower() in ("1", "true", "yes")

# SECURITY WARNING: set a real SECRET_KEY env var in production. The
# fallback below is fine for local development only.
# Accept either name: DJANGO_SECRET_KEY (what this project always read) or
# SECRET_KEY (also accepted, for compatibility with older deploy notes).
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY") or os.environ.get("SECRET_KEY") or "portfolio-dev"

if not DEBUG and SECRET_KEY == "portfolio-dev":
    raise RuntimeError(
        "Set DJANGO_SECRET_KEY (or SECRET_KEY) in production."
    )

ALLOWED_HOSTS = [h.strip() for h in os.environ.get('ALLOWED_HOSTS', '*').split(',') if h.strip()]

# Needed for CSRF-protected POST requests (admin login, forms) once the
# site is served over HTTPS behind Render's proxy. Set to your real domain
# with the SAME scheme you actually serve over, e.g. "http://your-app.com"
# or "https://your-app.onrender.com" (comma-separated for multiple).
CSRF_TRUSTED_ORIGINS = [o.strip() for o in os.environ.get('CSRF_TRUSTED_ORIGINS', '').split(',') if o.strip()]
INSTALLED_APPS=['django.contrib.admin','django.contrib.auth','django.contrib.contenttypes','django.contrib.sessions','django.contrib.messages','django.contrib.staticfiles','portfolio']
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'portfolio.middleware.AnalyticsMiddleware',
]
ROOT_URLCONF = 'portfolio_project.urls'
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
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
WSGI_APPLICATION='portfolio_project.wsgi.application'

try:
    import MySQLdb  # noqa: F401
except ImportError:
    try:
        import pymysql
        pymysql.install_as_MySQLdb()
    except ImportError:
        pass

if os.environ.get('DB_HOST'):
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.mysql',
            'NAME': os.environ.get('DB_NAME', 'portfolio_db'),
            'USER': os.environ.get('DB_USER', 'root'),
            'PASSWORD': os.environ.get('DB_PASSWORD', ''),
            'HOST': os.environ.get('DB_HOST'),
            'PORT': os.environ.get('DB_PORT', '3306'),
            'OPTIONS': {
                'charset': 'utf8mb4',
                'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
            },
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': Path(os.environ.get('SQLITE_PATH', BASE_DIR / 'db.sqlite3')),
        }
    }
LANGUAGE_CODE='en-us';TIME_ZONE='Asia/Kolkata';USE_I18N=True;USE_TZ=True
STATIC_URL='/static/'
STATICFILES_DIRS=[BASE_DIR/'static']
STATIC_ROOT=BASE_DIR/'staticfiles'

# WhiteNoise: serve compressed, cache-busted static files in production.
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}

WHITENOISE_MANIFEST_STRICT = False

DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'

# SECURITY WARNING: change this via the PORTFOLIO_ADMIN_CODE env var before
# deploying - anyone who knows this code can reach /portfolio-admin/<code>/.
# The 'dundi' fallback below is a placeholder for local dev only.
PORTFOLIO_ADMIN_CODE = os.environ.get('PORTFOLIO_ADMIN_CODE', 'dundi')
if not DEBUG and PORTFOLIO_ADMIN_CODE == 'dundi':
    # 'dundi' is the public placeholder from the original repo; never ship it.
    raise RuntimeError("Set PORTFOLIO_ADMIN_CODE to a private value in production.")

MEDIA_URL = '/media/'
# On hosts with an ephemeral disk (e.g. Render free tier) uploads and the SQLite file are
# wiped on every deploy. Point these at a persistent disk to keep them, e.g.
#   SQLITE_PATH=/var/data/db.sqlite3   MEDIA_ROOT=/var/data/media
MEDIA_ROOT = Path(os.environ.get('MEDIA_ROOT', BASE_DIR / 'media'))

SECURE_SSL_REDIRECT = os.environ.get(
    "SECURE_SSL_REDIRECT",
    "False" if DEBUG else "True"
).lower() in ("1", "true", "yes")

SESSION_COOKIE_SECURE = os.environ.get(
    "SESSION_COOKIE_SECURE",
    "False" if DEBUG else "True"
).lower() in ("1", "true", "yes")

SESSION_EXPIRE_AT_BROWSER_CLOSE = True

CSRF_COOKIE_SECURE = os.environ.get(
    "CSRF_COOKIE_SECURE",
    "False" if DEBUG else "True"
).lower() in ("1", "true", "yes")

SECURE_HSTS_SECONDS = int(
    os.environ.get(
        "SECURE_HSTS_SECONDS",
        "0" if DEBUG else "31536000"
    )
)

SECURE_HSTS_INCLUDE_SUBDOMAINS = os.environ.get(
    "SECURE_HSTS_INCLUDE_SUBDOMAINS",
    "False" if DEBUG else "True"
).lower() in ("1", "true", "yes")

SECURE_HSTS_PRELOAD = os.environ.get(
    "SECURE_HSTS_PRELOAD",
    "False"
).lower() in ("1", "true", "yes")

# Behind Render's HTTPS proxy Django must trust X-Forwarded-Proto even when the SSL
# redirect is switched off; otherwise the admin login POST fails CSRF with a 403.
if SECURE_SSL_REDIRECT or not DEBUG:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')

# Email Configuration
RESEND_API_KEY = os.environ.get('RESEND_API_KEY')

if os.environ.get('EMAIL_HOST'):
    EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
    EMAIL_HOST = os.environ.get('EMAIL_HOST')
    EMAIL_PORT = int(os.environ.get('EMAIL_PORT', 587))
    EMAIL_USE_TLS = os.environ.get('EMAIL_USE_TLS', 'True').lower() in ('1', 'true', 'yes')
    EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER')
    EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD')
    EMAIL_TIMEOUT = 5
    DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', EMAIL_HOST_USER)
    CONTACT_EMAIL = os.environ.get('CONTACT_EMAIL', DEFAULT_FROM_EMAIL)
else:
    EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
    DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', 'webmaster@localhost')
    CONTACT_EMAIL = os.environ.get('CONTACT_EMAIL', 'contact@localhost')

# ---------------------------------------------------------------------------
# Local development with `manage.py runserver`
# runserver only speaks plain HTTP. Production HTTPS settings (SSL redirect,
# secure cookies, HSTS, a production ALLOWED_HOSTS list) often come from .env on
# the live site. Applied locally they redirect http://127.0.0.1:8000 to https://
# and the browser's TLS handshake then breaks the dev server. This block applies
# ONLY when the command is `runserver`; gunicorn/production never reaches it.
# ---------------------------------------------------------------------------
if 'runserver' in sys.argv or sys.argv[1:2] == ['test']:
    SECURE_SSL_REDIRECT = False
    SESSION_COOKIE_SECURE = False
    CSRF_COOKIE_SECURE = False
    SECURE_HSTS_SECONDS = 0
    SECURE_HSTS_INCLUDE_SUBDOMAINS = False
    SECURE_HSTS_PRELOAD = False
    SECURE_PROXY_SSL_HEADER = None
    STORAGES = {
        **STORAGES,
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
    WHITENOISE_USE_FINDERS = True
    WHITENOISE_AUTOREFRESH = True
    for _host in ('localhost', '127.0.0.1', '[::1]'):
        if _host not in ALLOWED_HOSTS and '*' not in ALLOWED_HOSTS:
            ALLOWED_HOSTS.append(_host)
    for _origin in ('http://localhost:8000', 'http://127.0.0.1:8000'):
        if _origin not in CSRF_TRUSTED_ORIGINS:
            CSRF_TRUSTED_ORIGINS.append(_origin)
