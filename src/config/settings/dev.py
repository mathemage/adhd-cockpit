from .base import *
import os

DEBUG = True
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-prod-not-secure")
ALLOWED_HOSTS = ["*"]
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
