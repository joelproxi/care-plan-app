# ruff: noqa: F403, F405
# ruff: noqa: F403, F405
from .base import *

DEBUG = True

ALLOWED_HOSTS = ["*"]

# CORS (To be configured if using django-cors-headers, omitted for now but good practice for DEV)
CORS_ALLOW_ALL_ORIGINS = True

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
