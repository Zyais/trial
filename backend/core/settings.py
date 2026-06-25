"""
Django settings for the Employee Automation app.
Intermediate-level: keep it readable, no fancy abstractions.
"""

import os
from pathlib import Path
import mongoengine

import os

os.environ["CREWAI_DISABLE_TELEMETRY"] = "true"

BASE_DIR = Path(__file__).resolve().parent.parent

# --- Core ---
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "dev-secret-key-change-me-in-production")
DEBUG = True
ALLOWED_HOSTS = ["*"]

# --- Apps ---
INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "django.contrib.staticfiles",

    # Third party
    "rest_framework",
    "corsheaders",

    # Local apps
    "apps.authentication",
    "apps.employees",
    "apps.attendance",
    "apps.leave",
    "apps.ghd",
    "apps.documents",
    "apps.location_access",
    "apps.agents",
    "apps.uploads",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.security.SecurityMiddleware",
]

ROOT_URLCONF = "core.urls"
WSGI_APPLICATION = "core.wsgi.application"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {"context_processors": []},
    },
]

# SQLite is just the dummy default DB that Django requires.
# All real data lives in MongoDB via mongoengine.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "dummy.sqlite3",
    }
}

# --- MongoDB ---
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "employee_automation")
MONGO_HOST = os.getenv("MONGO_HOST", "localhost")
MONGO_PORT = int(os.getenv("MONGO_PORT", 27017))

mongoengine.connect(
    db=MONGO_DB_NAME,
    host=MONGO_HOST,
    port=MONGO_PORT,
    alias="default",
)

# --- DRF + JWT ---
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "apps.authentication.auth_backend.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions.AllowAny",
    ),
}

JWT_SECRET = os.getenv("JWT_SECRET", "jwt-dev-secret-change-me")
JWT_ALGORITHM = "HS256"
JWT_EXP_MINUTES = 60 * 24  # 24h

# --- CORS ---
CORS_ALLOW_ALL_ORIGINS = True
CORS_ALLOW_CREDENTIALS = True

# --- Static ---
STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Ollama / CrewAI ---
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")

# --- Documents storage (sample PDFs for the documents agent) ---
DOCUMENTS_DIR = os.getenv("DOCUMENTS_DIR", str(BASE_DIR / "sample_pdfs"))

# --- Global Documents storage ---
# Drop org-wide documents (policy updates, hierarchy changes, announcements)
# into this folder and run `python seed_global_documents.py` to ingest them.
GLOBAL_DOCUMENTS_DIR = os.getenv("GLOBAL_DOCUMENTS_DIR", str(BASE_DIR / "global_documents"))

# --- User uploads (leave attachments, ghd attachments, etc.) ---
MEDIA_ROOT = os.getenv("MEDIA_ROOT", str(BASE_DIR / "media"))
MEDIA_URL = "/media/"
