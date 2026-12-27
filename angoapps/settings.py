"""Configuração do AngoApps.

Os segredos e as ligações vêm de variáveis de ambiente, nunca do repositório.
Variáveis:
  ANGOAPPS_AMBIENTE: desenvolvimento (por omissão), teste ou producao.
  DJANGO_SECRET_KEY: obrigatória em produção.
  ANGOAPPS_HOSTS: lista separada por vírgulas.
  ANGOAPPS_DB_NAME, ANGOAPPS_DB_USER, ANGOAPPS_DB_PASSWORD, ANGOAPPS_DB_HOST, ANGOAPPS_DB_PORT.
  ANGOAPPS_REDIS_URL: se definida, a cache usa Redis; caso contrário, memória local.
"""

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

from angoapps.marca import MARCA

BASE_DIR = Path(__file__).resolve().parent.parent

AMBIENTE = os.environ.get("ANGOAPPS_AMBIENTE", "desenvolvimento")
if AMBIENTE not in {"desenvolvimento", "teste", "producao"}:
    raise ImproperlyConfigured(f"ANGOAPPS_AMBIENTE inválido: {AMBIENTE!r}.")
PRODUCAO = AMBIENTE == "producao"

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY:
    if PRODUCAO:
        raise ImproperlyConfigured("Defina DJANGO_SECRET_KEY em produção.")
    SECRET_KEY = "desenvolvimento-apenas-nao-usar-em-producao"

DEBUG = not PRODUCAO
ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get("ANGOAPPS_HOSTS", "localhost,127.0.0.1").split(",")
    if host.strip()
]

INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "django.contrib.sessions",
    "django.contrib.staticfiles",
    "rest_framework",
    "django_otp",
    "django_otp.plugins.otp_totp",
    "contas",
    "auditoria",
    "publicacao",
    "catalogo",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django_otp.middleware.OTPMiddleware",
]

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
            ],
        },
    },
]

# Ficheiros estáticos do portal: CSS compilado e HTMX. Em produção, o Nginx serve esta pasta (fase 7).
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

ROOT_URLCONF = "angoapps.urls"
WSGI_APPLICATION = "angoapps.wsgi.application"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_USER_MODEL = "contas.Utilizador"

_senha_db = os.environ.get("ANGOAPPS_DB_PASSWORD", "")
if not _senha_db:
    raise ImproperlyConfigured("Defina ANGOAPPS_DB_PASSWORD.")

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("ANGOAPPS_DB_NAME", "angoapps_dev"),
        "USER": os.environ.get("ANGOAPPS_DB_USER", "angoapps"),
        "PASSWORD": _senha_db,
        "HOST": os.environ.get("ANGOAPPS_DB_HOST", "localhost"),
        "PORT": os.environ.get("ANGOAPPS_DB_PORT", "5432"),
    }
}

_redis_url = os.environ.get("ANGOAPPS_REDIS_URL", "")
if _redis_url:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.redis.RedisCache",
            "LOCATION": _redis_url,
        }
    }
else:
    CACHES = {
        "default": {
            "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 10},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

if AMBIENTE == "teste":
    PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

LANGUAGE_CODE = "pt"
TIME_ZONE = MARCA["fuso_horario"]
USE_I18N = True
USE_TZ = True

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ("rest_framework.authentication.SessionAuthentication",),
    "DEFAULT_PERMISSION_CLASSES": ("rest_framework.permissions.IsAuthenticated",),
    "DEFAULT_PARSER_CLASSES": ("rest_framework.parsers.JSONParser",),
    "DEFAULT_RENDERER_CLASSES": ("rest_framework.renderers.JSONRenderer",),
}

OTP_TOTP_ISSUER = MARCA["nome"]

X_FRAME_OPTIONS = "DENY"

SESSION_COOKIE_SECURE = PRODUCAO
CSRF_COOKIE_SECURE = PRODUCAO

# A redirecção de HTTP para HTTPS e o cabeçalho X-Forwarded-Proto ficam no Nginx (fase 7).
# O HSTS começa com uma hora. Aumentar só depois de o HTTPS estar testado em produção.
SECURE_HSTS_SECONDS = 3600 if PRODUCAO else 0

# Publicação e análise de APK (fase 3).
ANGOAPPS_ARMAZENAMENTO = os.environ.get("ANGOAPPS_ARMAZENAMENTO", str(BASE_DIR / "armazenamento_privado"))
# Ícones e capturas de ecrã são públicos, porque o catálogo os mostra a qualquer visitante (fase 4).
ANGOAPPS_ARMAZENAMENTO_PUBLICO = os.environ.get(
    "ANGOAPPS_ARMAZENAMENTO_PUBLICO", str(BASE_DIR / "armazenamento_publico")
)
ANGOAPPS_LIMITE_APK_MB = int(os.environ.get("ANGOAPPS_LIMITE_APK_MB", "200"))
ANGOAPPS_FERRAMENTA_AAPT = os.environ.get("ANGOAPPS_FERRAMENTA_AAPT", "aapt2")
ANGOAPPS_FERRAMENTA_APKSIGNER = os.environ.get("ANGOAPPS_FERRAMENTA_APKSIGNER", "apksigner")
ANGOAPPS_FERRAMENTA_CLAMSCAN = os.environ.get("ANGOAPPS_FERRAMENTA_CLAMSCAN", "clamscan")
ANGOAPPS_CLAMAV_BD = os.environ.get("ANGOAPPS_CLAMAV_BD", "")
ANGOAPPS_TEMPO_LIMITE_FERRAMENTA_S = int(os.environ.get("ANGOAPPS_TEMPO_LIMITE_FERRAMENTA_S", "120"))
# Chave da Android Developer ID Status API. Vazia significa que a consulta não está configurada.
ANGOAPPS_GOOGLE_API_CHAVE = os.environ.get("ANGOAPPS_GOOGLE_API_CHAVE", "")

# Fila de tarefas. Em produção, a análise corre num worker Celery ligado ao Redis.
# Nos outros ambientes, a tarefa corre na própria requisição, sem Redis.
if PRODUCAO and not _redis_url:
    raise ImproperlyConfigured("Defina ANGOAPPS_REDIS_URL em produção: a análise de APK corre na fila.")
CELERY_BROKER_URL = _redis_url or "memory://"
CELERY_TASK_ALWAYS_EAGER = not PRODUCAO
CELERY_TASK_EAGER_PROPAGATES = True
CELERY_TASK_SERIALIZER = "json"
CELERY_ACCEPT_CONTENT = ["json"]
