"""
Настройки Django-проекта «Трекер привычек».
Django settings for the Habit Tracker project.
"""

import os
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

# ============================================
# Базовая директория проекта
# Base directory of the project
# ============================================
BASE_DIR = Path(__file__).resolve().parent.parent

# ============================================
# Загрузка переменных окружения из .env
# Load environment variables from .env
# ============================================
load_dotenv(BASE_DIR / ".env", override=True)

# ============================================
# Безопасность: секретный ключ, режим отладки, хосты
# Security: secret key, debug mode, allowed hosts
# ============================================
SECRET_KEY = os.getenv("SECRET_KEY", "unsafe-dev-key")
DEBUG = os.getenv("DEBUG", "False") == "True"
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1,testserver").split(",")

# ============================================
# Приложения
# Applications
# ============================================
INSTALLED_APPS = [
    # ============================================
    # Стандартные приложения Django
    # Built-in Django applications
    # ============================================
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # ============================================
    # Сторонние приложения
    # Third-party applications
    # ============================================
    "rest_framework",
    "rest_framework_simplejwt",
    "django_filters",
    "corsheaders",
    "drf_yasg",
    # ============================================
    # Наши приложения
    # Our applications
    # ============================================
    "users",
    "habits",
    "notifications",
]

# ============================================
# Промежуточное ПО
# Middleware
# ============================================
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

# ============================================
# Шаблоны
# Templates
# ============================================
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# ============================================
# База данных PostgreSQL
# PostgreSQL database
# ============================================
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.getenv("NAME", "habits_tracker_db"),
        "USER": os.getenv("DB_USER", "postgres"),
        "PASSWORD": os.getenv("PASSWORD", ""),
        "HOST": os.getenv("HOST", "localhost"),
        "PORT": os.getenv("PORT", "5432"),
    }
}

# ============================================
# Кастомная модель пользователя
# Custom user model
# ============================================
AUTH_USER_MODEL = "users.User"

# ============================================
# Валидаторы паролей
# Password validators
# ============================================
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ============================================
# DRF: JWT-аутентификация, права по умолчанию, фильтры
# DRF: JWT authentication, default permissions, filters
# ============================================
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ("rest_framework_simplejwt.authentication.JWTAuthentication",),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_FILTER_BACKENDS": ("django_filters.rest_framework.DjangoFilterBackend",),
}

# ============================================
# Настройки SimpleJWT
# SimpleJWT settings
# ============================================
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=60),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    "AUTH_HEADER_TYPES": ("Bearer",),
}

# ============================================
# Кэш через локальный Redis (база /1)
# Cache via local Redis (database /1)
# ============================================
CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": "redis://127.0.0.1:6379/1",
    }
}

# ============================================
# Celery: брокер и бэкенд результатов через Redis
# Celery: broker and result backend via Redis
# ============================================
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://127.0.0.1:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://127.0.0.1:6379/0")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_BROKER_CONNECTION_RETRY_ON_STARTUP = True

# ============================================
# Telegram: токен бота для рассылки напоминаний
# Telegram: bot token used for reminder delivery
# ============================================
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")

# ============================================
# CORS: разрешённые домены фронтенда
# CORS: allowed frontend origins
# ============================================
CORS_ALLOWED_ORIGINS = os.getenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")
CORS_ALLOW_CREDENTIALS = True

# ============================================
# Почта (Mail.ru, SMTP через SSL)
# Email (Mail.ru, SMTP over SSL)
# ============================================
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = "smtp.mail.ru"
EMAIL_PORT = 465
EMAIL_USE_SSL = True
EMAIL_USE_TLS = False
EMAIL_HOST_USER = os.getenv("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = os.getenv("EMAIL_HOST_PASSWORD", "")
DEFAULT_FROM_EMAIL = os.getenv("DEFAULT_FROM_EMAIL", EMAIL_HOST_USER)

# ============================================
# Интернационализация и часовой пояс
# Internationalization and time zone
# ============================================
LANGUAGE_CODE = "ru-ru"
TIME_ZONE = "Europe/Moscow"
USE_I18N = True
USE_TZ = True
CELERY_TIMEZONE = TIME_ZONE

# ============================================
# Статика и медиа
# Static and media files
# ============================================
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

# ============================================
# Первичный ключ по умолчанию
# Default primary key field type
# ============================================
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
