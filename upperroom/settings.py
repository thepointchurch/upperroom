# pylint: disable=invalid-name

from pathlib import Path

import environ
from django.utils.csp import CSP

env = environ.Env(
    AWS_DEFAULT_REGION=(str, None),
    CACHE_TIMEOUT=(int, 300),
    CACHE_URL=(str, "dummycache://"),
    CACHEOPS_ENABLED=(bool, False),
    DEBUG=(bool, False),
    DEBUG_TOOLBAR=(bool, False),
    EMAIL_URL=(str, "consolemail://"),
    EMAIL_BACKEND=(str, None),
    MEDIAFILES_BUCKET=(str, None),
    SITE_ID=(int, 1),
    STATIC_URL=(str, "/static/"),
    STATICFILES_BUCKET=(str, None),
    VHOST=(str, "*"),
    SAFE_CHURCH_DOMAIN=(str, None),
    SAFE_CHURCH_API_KEY=(str, None),
)
environ.Env.read_env(".env")


BASE_DIR = Path(__file__).resolve(strict=True).parent

SECRET_KEY = env("SECRET_KEY")

DEBUG = env("DEBUG")

MAILERS = {
    "default": {
        "BACKEND": env.email(backend=env("EMAIL_BACKEND"))["EMAIL_BACKEND"],
    },
    "console": {
        "BACKEND": "django.core.mail.backends.console.EmailBackend",
    },
}

ALLOWED_HOSTS = env("VHOST").split()

SITE_ID = env("SITE_ID")

CSRF_COOKIE_SECURE = env("CSRF_COOKIE_SECURE", default=not DEBUG)
SESSION_COOKIE_SECURE = env("SESSION_COOKIE_SECURE", default=not DEBUG)
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

INSTALLED_APPS = [
    "upperroom.directory.apps.DirectoryConfig",
    "upperroom.extendedsites.apps.ExtendedSitesConfig",
    "upperroom.library.apps.LibraryConfig",
    "upperroom.members.apps.MembersConfig",
    "upperroom.newsletter.apps.NewsletterConfig",
    "upperroom.resources.apps.ResourcesConfig",
    "upperroom.weblog.apps.WeblogConfig",
    "robots",
    "upperroom.roster.apps.RosterConfig",
    "upperroom.search.apps.SearchConfig",
    "upperroom.splash.apps.SplashConfig",
    "upperroom.utils.apps.UtilsConfig",
    "markdownify",
    "django.contrib.admin.apps.AdminConfig",
    "django.contrib.auth.apps.AuthConfig",
    "django.contrib.contenttypes.apps.ContentTypesConfig",
    "django.contrib.flatpages.apps.FlatPagesConfig",
    "django.contrib.redirects.apps.RedirectsConfig",
    "django.contrib.sessions.apps.SessionsConfig",
    "django.contrib.sites.apps.SitesConfig",
    "django.contrib.messages.apps.MessagesConfig",
    "django.contrib.sitemaps.apps.SiteMapsConfig",
    "django.contrib.staticfiles.apps.StaticFilesConfig",
]

MIDDLEWARE = [
    "django.middleware.cache.UpdateCacheMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.redirects.middleware.RedirectFallbackMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.flatpages.middleware.FlatpageFallbackMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django.middleware.csp.ContentSecurityPolicyMiddleware",
    "upperroom.members.middleware.UsernameHeaderMiddleware",
    "upperroom.resources.middleware.ResourceFallbackMiddleware",
    "django.middleware.cache.FetchFromCacheMiddleware",
]

ROOT_URLCONF = "upperroom.urls"
WSGI_APPLICATION = "upperroom.wsgi.application"

DATABASES = {
    "default": env.db(),
}

USE_I18N = True
USE_TZ = True

WEBMASTER_EMAIL = None

LOGIN_URL = "/members/login"
LOGIN_REDIRECT_URL = "/members/"

DATA_ROOT = Path(".") / "data"

MEDIA_ROOT = DATA_ROOT / "media"

STATIC_URL = env("STATIC_URL")
STATIC_ROOT = DATA_ROOT / "static"
STATICFILES_FINDERS = (
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
)
STATICFILES_DIRS = (BASE_DIR / "static",)

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.contrib.auth.context_processors.auth",
                "django.template.context_processors.debug",
                "django.template.context_processors.i18n",
                "django.template.context_processors.media",
                "django.template.context_processors.static",
                "django.template.context_processors.request",
                "django.template.context_processors.tz",
                "django.contrib.messages.context_processors.messages",
                "upperroom.extendedsites.context_processors.site",
                "upperroom.resources.context_processors.featured_tags",
                "upperroom.splash.context_processors.splashes",
            ],
        },
    },
]

TASKS = {
    "default": {"BACKEND": "django.tasks.backends.immediate.ImmediateBackend"},
    "immediate": {"BACKEND": "django.tasks.backends.immediate.ImmediateBackend"},
}

MARKDOWNIFY = {
    "default": {
        "BLEACH": False,
        "MARKDOWN_EXTENSIONS": ["markdown.extensions.smarty"],
    },
    "extra": {
        "BLEACH": False,
        "MARKDOWN_EXTENSIONS": ["markdown.extensions.smarty", "markdown.extensions.extra"],
    },
    "full": {
        "BLEACH": False,
        "MARKDOWN_EXTENSIONS": [
            "markdown.extensions.smarty",
            "markdown.extensions.extra",
            "markdown.extensions.toc",
            "yafg",
            "upperroom.utils.md.media",
            "upperroom.utils.md.yt",
        ],
    },
}

PASSWORD_HASHERS = (
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
    "django.contrib.auth.hashers.BCryptSHA256PasswordHasher",
)

ROBOTS_CACHE_TIMEOUT = 60 * 60 * 24


CACHES = {
    "default": env.cache(),
}
CACHES["default"]["TIMEOUT"] = env("CACHE_TIMEOUT")

if "dummy" not in CACHES["default"]["BACKEND"]:
    SESSION_ENGINE = "django.contrib.sessions.backends.cache"
    SESSION_CACHE_ALIAS = "default"

CACHEOPS_DEFAULTS = {
    "timeout": CACHES["default"].get("TIMEOUT", 60 * 60 * 24),
}

CACHEOPS = {
    "auth.user": {"ops": "get", "timeout": 60 * 15},
    "auth.*": {"ops": ("fetch", "get")},
    "auth.permission": {"ops": "all"},
    "directory.*": {"ops": "all"},
    "extendedsites.*": {"ops": "all"},
    "library.*": {"ops": "all"},
    "newsletter.*": {"ops": "all"},
    "resources.*": {"ops": "all"},
    "roster.*": {"ops": "all"},
    "splash.*": {"ops": "all"},
    "weblog.*": {"ops": "all"},
    "flatpages.*": {"ops": "all"},
    "redirects.*": {"ops": "all"},
    "robots.*": {"ops": "all"},
    "sites.*": {"ops": "all"},
}

if "redis" in CACHES["default"].get("LOCATION", ""):
    CACHEOPS_REDIS = CACHES["default"]["LOCATION"]
    CACHEOPS_ENABLED = env("CACHEOPS_ENABLED")
else:
    CACHEOPS_ENABLED = False
if CACHEOPS_ENABLED:
    INSTALLED_APPS.append("cacheops")
CACHEOPS_DEGRADE_ON_FAILURE = True
DJANGO_REDIS_IGNORE_EXCEPTIONS = True
DJANGO_REDIS_LOG_IGNORED_EXCEPTIONS = True

CACHE_MIDDLEWARE_ALIAS = "default"
CACHE_MIDDLEWARE_KEY_PREFIX = ""


SECURE_CSP = {
    "default-src": [CSP.SELF],
    "font-src": [CSP.SELF, "fonts.gstatic.com"],
    "img-src": [CSP.SELF, "data:"],
    "media-src": [CSP.SELF, "data:"],
    "object-src": [CSP.NONE],
    "script-src": [CSP.SELF, "cdnjs.cloudflare.com"],
    "style-src": [CSP.SELF, CSP.UNSAFE_INLINE, "fonts.googleapis.com"],
}


if env("STATICFILES_BUCKET") or env("MEDIAFILES_BUCKET"):
    INSTALLED_APPS += ("storages",)

    AWS_DEFAULT_ACL = None

    AWS_S3_OBJECT_PARAMETERS = {
        "CacheControl": "max-age=86400",
    }

    AWS_S3_SIGNATURE_VERSION = "s3v4"

    STORAGES = {}

    if env("MEDIAFILES_BUCKET"):
        MEDIAFILES_BUCKET = env("MEDIAFILES_BUCKET")
        STORAGES["default"] = {
            "BACKEND": "storages.backends.s3.S3Storage",
            "OPTIONS": {
                "bucket_name": env("MEDIAFILES_BUCKET"),
            },
        }
        # requires https://github.com/jschneier/django-storages/issues/165
        if "." in MEDIAFILES_BUCKET:
            STORAGES["default"]["OPTIONS"]["custom_domain"] = env("MEDIAFILES_BUCKET")
            SECURE_CSP["img-src"].append(MEDIAFILES_BUCKET)
            SECURE_CSP["media-src"].append(MEDIAFILES_BUCKET)
        else:
            if env("AWS_USE_DUALSTACK_ENDPOINT"):
                _S3_DOMAIN = f".s3.dualstack.{env('AWS_DEFAULT_REGION')}.amazonaws.com"
            else:
                _S3_DOMAIN = ".s3.amazonaws.com"
            SECURE_CSP["img-src"].append(MEDIAFILES_BUCKET + _S3_DOMAIN)
            SECURE_CSP["media-src"].append(MEDIAFILES_BUCKET + _S3_DOMAIN)

    if env("STATICFILES_BUCKET"):
        STATICFILES_BUCKET = env("STATICFILES_BUCKET")
        STORAGES["staticfiles"] = {
            "BACKEND": "storages.backends.s3.S3StaticStorage",
            "OPTIONS": {
                "bucket_name": env("STATICFILES_BUCKET"),
            },
        }
        if "." in STATICFILES_BUCKET:
            STORAGES["staticfiles"]["OPTIONS"]["custom_domain"] = env("STATICFILES_BUCKET")
        SECURE_CSP["img-src"].append(STATICFILES_BUCKET)
        SECURE_CSP["media-src"].append(STATICFILES_BUCKET)
        SECURE_CSP["font-src"].append(STATICFILES_BUCKET)
        SECURE_CSP["script-src"].append(STATICFILES_BUCKET)
        SECURE_CSP["style-src"].append(STATICFILES_BUCKET)


AWS_DEFAULT_REGION = env("AWS_DEFAULT_REGION")

AWS_SES_REGION_ENDPOINT = f"email.{AWS_DEFAULT_REGION}.api.aws"
USE_SES_V2 = True

SAFE_CHURCH_DOMAIN = env("SAFE_CHURCH_DOMAIN")
SAFE_CHURCH_API_KEY = env("SAFE_CHURCH_API_KEY")


if DEBUG and env("DEBUG_TOOLBAR"):
    INSTALLED_APPS.append("debug_toolbar")
    MIDDLEWARE.insert(0, "debug_toolbar.middleware.DebugToolbarMiddleware")
    INTERNAL_IPS = ["127.0.0.1"]
    DEBUG_TOOLBAR = True
else:
    DEBUG_TOOLBAR = False


LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"standard": {"format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s"}},
    "handlers": {
        "default": {"class": "logging.StreamHandler", "formatter": "standard"},
        "null": {"class": "logging.NullHandler"},
    },
    "loggers": {
        "django": {"handlers": ["default"], "level": "DEBUG" if DEBUG else "INFO", "propagate": False},
        "django.db": {"handlers": ["null"], "propagate": False},
    },
}
