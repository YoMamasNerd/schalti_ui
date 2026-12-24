from django.test import RequestFactory, override_settings

from schalti_ui.context_processors import apps_registry


class TestAppsRegistryContextProcessor:
    def test_defaults(self):
        req = RequestFactory().get("/")
        ctx = apps_registry(req)
        assert ctx["SCHALTI_APPS_REGISTRY_URL"] == ""
        assert ctx["SCHALTI_ADMIN_URL"] == "/admin/"
        assert ctx["SCHALTI_LOGOUT_URL"] == "/accounts/logout/"
        assert ctx["SCHALTI_SHOW_THEME_TOGGLE"] is True
        assert "lucide-sprite.svg" in ctx["SCHALTI_ICON_SPRITE_URL"]

    @override_settings(
        SCHALTI_APPS_REGISTRY_URL="https://apps.example.de/registry.json",
        SCHALTI_ADMIN_URL="/backend/",
        SCHALTI_LOGOUT_URL="/logout/",
        SCHALTI_SITE_NAME="Test App",
        SCHALTI_SHOW_THEME_TOGGLE=False,
    )
    def test_overrides(self):
        req = RequestFactory().get("/")
        ctx = apps_registry(req)
        assert ctx["SCHALTI_APPS_REGISTRY_URL"] == "https://apps.example.de/registry.json"
        assert ctx["SCHALTI_ADMIN_URL"] == "/backend/"
        assert ctx["SCHALTI_LOGOUT_URL"] == "/logout/"
        assert ctx["SCHALTI_SITE_NAME"] == "Test App"
        assert ctx["SCHALTI_SHOW_THEME_TOGGLE"] is False

    @override_settings(SITE_NAME="Fallback Site")
    def test_site_name_fallback(self):
        req = RequestFactory().get("/")
        ctx = apps_registry(req)
        assert ctx["SCHALTI_SITE_NAME"] == "Fallback Site"
