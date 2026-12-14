"""Local development settings independent of production environment variables."""

from .settings import *  # noqa: F401, F403

DEBUG = True

SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_HSTS_SECONDS = 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False
SECURE_PROXY_SSL_HEADER = None

ALLOWED_HOSTS = list(ALLOWED_HOSTS)
for _host in ('localhost', '127.0.0.1', '[::1]'):
    if _host not in ALLOWED_HOSTS and '*' not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(_host)

CSRF_TRUSTED_ORIGINS = list(CSRF_TRUSTED_ORIGINS)
for _origin in ('http://localhost:8000', 'http://127.0.0.1:8000'):
    if _origin not in CSRF_TRUSTED_ORIGINS:
        CSRF_TRUSTED_ORIGINS.append(_origin)
