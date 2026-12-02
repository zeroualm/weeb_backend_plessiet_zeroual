import logging
from pathlib import Path
from decouple import config
from datetime import timedelta

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config('DJANGO_SECRET_KEY')

# Application definition
INSTALLED_APPS = [
    'corsheaders',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'users',
    'contact',
    'article',
    'monitoring',
    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# CORS settings
CORS_ALLOWED_ORIGINS = config('CORS_ALLOWED_ORIGINS',).split(',')
CSRF_TRUSTED_ORIGINS = config('CSRF_TRUSTED_ORIGINS',).split(',')
CORS_ALLOW_CREDENTIALS = True

# Authentication settings
AUTH_USER_MODEL = "users.CustomUser"

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    )
}

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=1),
    'REFRESH_TOKEN_LIFETIME': timedelta(minutes=3),
    'AUTH_HEADER_TYPES': ('Bearer',),

    # IMPORTANT POUR LA ROTATION DU REFRESH TOKEN
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
}

# URL Configuration
ROOT_URLCONF = 'weeb_api.urls'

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

WSGI_APPLICATION = 'weeb_api.wsgi.application'

# Password validation
# https://docs.djangoproject.com/en/6.0/ref/settings/#auth-password-validators
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
# https://docs.djangoproject.com/en/6.0/topics/i18n/
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.0/howto/static-files/
STATIC_URL = 'static/'

# =============================================================================
# SENTRY — Monitoring des erreurs (https://docs.sentry.io/platforms/python/)
# =============================================================================
# Renseigner SENTRY_DSN dans le .env (ou dans les variables d'environnement en
# production) pour activer Sentry. Si le DSN est vide, le SDK n'est pas
# initialisé : le projet fonctionne normalement (dev local, CI, tests).

# Nettoyage : certaines plateformes (Render, Heroku...) renvoient parfois la
# valeur entourée de guillemets ou avec des espaces / retours à la ligne.
SENTRY_DSN = config('SENTRY_DSN', default='').strip().strip('"\'')
SENTRY_ENVIRONMENT = config(
    'SENTRY_ENVIRONMENT',
    default='development' if config('DJANGO_DEBUG', default=False, cast=bool) else 'production',
)
SENTRY_RELEASE = config('SENTRY_RELEASE', default=None)

# Performance monitoring : 0.0 = désactivé, 0.1 = 10 % des requêtes tracées.
SENTRY_TRACES_SAMPLE_RATE = config('SENTRY_TRACES_SAMPLE_RATE', default=0.0, cast=float)
SENTRY_PROFILES_SAMPLE_RATE = config('SENTRY_PROFILES_SAMPLE_RATE', default=0.0, cast=float)

# On n'envoie pas les données personnelles (emails, corps de requêtes, cookies).
SENTRY_SEND_DEFAULT_PII = config('SENTRY_SEND_DEFAULT_PII', default=False, cast=bool)

# Route de test /monitoring/sentry-error/ : génère volontairement une erreur 500.
# La passer à False en production une fois le test Sentry effectué.
SENTRY_TEST_ENABLED = config('SENTRY_TEST_ENABLED', default=True, cast=bool)

# Sentry ne doit jamais empêcher l'application de démarrer (build Render,
# collectstatic, migrate...) : un DSN malformé ou une dépendance manquante est
# signalé par un warning et Sentry est simplement désactivé.

if SENTRY_DSN:
    sentry_logger = logging.getLogger(__name__)
    try:
        import sentry_sdk
        from sentry_sdk.integrations.django import DjangoIntegration
        from sentry_sdk.integrations.logging import LoggingIntegration
        from sentry_sdk.utils import Dsn

        # Valide le format du DSN avant l'initialisation (lève BadDsn sinon).
        Dsn(SENTRY_DSN)

        sentry_sdk.init(
            dsn=SENTRY_DSN,
            integrations=[
                # Capture les exceptions non gérées des vues Django / DRF.
                DjangoIntegration(),
                # ERROR et au-dessus => événement Sentry, INFO+ => breadcrumb.
                LoggingIntegration(level=logging.INFO, event_level=logging.ERROR),
            ],
            environment=SENTRY_ENVIRONMENT,
            release=SENTRY_RELEASE or None,
            traces_sample_rate=SENTRY_TRACES_SAMPLE_RATE,
            profiles_sample_rate=SENTRY_PROFILES_SAMPLE_RATE,
            send_default_pii=SENTRY_SEND_DEFAULT_PII,
        )
    except ImportError as exc:
        sentry_logger.warning(
            "Sentry désactivé : le package sentry-sdk est introuvable (%s). Lancez "
            "« pip install -r requirements.txt ».",
            exc,
        )
    except Exception as exc:
        sentry_logger.warning(
            "Sentry désactivé : SENTRY_DSN invalide ou initialisation impossible "
            "(%s: %s). Format attendu : "
            "https://<cle_publique>@o<org>.ingest.sentry.io/<projet>",
            type(exc).__name__,
            exc,
        )
