from .settings import *

import os
from django.core.exceptions import ImproperlyConfigured


# Caktivizimi i DEBUG ne production
DEBUG = False


# Celesi privat nga ambienti
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")

if len(SECRET_KEY) < 50:
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY mungon ose eshte shume i shkurter."
    )

SECRET_KEY_FALLBACKS = []


# Domain-et e lejuara
ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get(
        "DJANGO_ALLOWED_HOSTS", ""
    ).split(",")
    if host.strip()
]

if not ALLOWED_HOSTS or "*" in ALLOWED_HOSTS:
    raise ImproperlyConfigured(
        "Konfiguro DJANGO_ALLOWED_HOSTS."
    )


# Mbrojtja e lidhjeve dhe cookies
SECURE_SSL_REDIRECT = True

SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True

CSRF_COOKIE_SECURE = True

SECURE_CONTENT_TYPE_NOSNIFF = True

X_FRAME_OPTIONS = "DENY"


# HSTS aktivizohet pas verifikimit te HTTPS
SECURE_HSTS_SECONDS = int(
    os.environ.get("DJANGO_HSTS_SECONDS", "0")
)

SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False
# Static files per production
STATIC_ROOT = BASE_DIR / "staticfiles"
