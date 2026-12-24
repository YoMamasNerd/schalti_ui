import django
from django.conf import settings


def pytest_configure():
    """Minimales Django-Setup für schalti_ui-Tests (ohne pytest-django)."""
    if settings.configured:
        return
    settings.configure(
        DEBUG=True,
        SECRET_KEY="test-secret-key",
        DATABASES={},
        INSTALLED_APPS=[
            "django.contrib.staticfiles",
            "schalti_ui",
        ],
        TEMPLATES=[
            {
                "BACKEND": "django.template.backends.django.DjangoTemplates",
                "DIRS": [],
                "APP_DIRS": True,
                "OPTIONS": {
                    "context_processors": [
                        "schalti_ui.context_processors.apps_registry",
                    ],
                },
            }
        ],
        STATIC_URL="/static/",
        LANGUAGE_CODE="de",
        USE_I18N=True,
        USE_TZ=True,
    )
    django.setup()
