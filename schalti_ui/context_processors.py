from django.conf import settings
from django.templatetags.static import static


def apps_registry(request):
    """Zentrale Context-Werte für schalti_ui-Templates (base.html, app_switcher).

    Ohne SCHALTI_APPS_REGISTRY_URL zeigt die Command-Palette nur Navigation/Theme.
    Der Funktionsname bleibt bewusst stabil, da Consumer-Apps ihn in
    TEMPLATES OPTIONS referenzieren.
    """
    return {
        "SCHALTI_APPS_REGISTRY_URL": getattr(settings, "SCHALTI_APPS_REGISTRY_URL", ""),
        "SCHALTI_ADMIN_URL": getattr(settings, "SCHALTI_ADMIN_URL", "/admin/"),
        "SCHALTI_LOGOUT_URL": getattr(settings, "SCHALTI_LOGOUT_URL", "/accounts/logout/"),
        "SCHALTI_SITE_NAME": getattr(settings, "SCHALTI_SITE_NAME", None)
        or getattr(settings, "SITE_NAME", None),
        "SCHALTI_SHOW_THEME_TOGGLE": getattr(settings, "SCHALTI_SHOW_THEME_TOGGLE", True),
        "SCHALTI_ICON_SPRITE_URL": static("schalti_ui/icons/lucide-sprite.svg"),
    }
