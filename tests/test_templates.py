from types import SimpleNamespace

from django.contrib.messages import constants as msg_const
from django.template import Context, Template
from django.template.loader import render_to_string


def _anon():
    return SimpleNamespace(is_authenticated=False)


def _auth():
    return SimpleNamespace(
        is_authenticated=True,
        is_staff=True,
        username="jonas",
        first_name="Jonas",
        get_full_name=lambda: "Jonas Eisele",
    )


class TestBaseTemplate:
    def test_no_shoelace_references(self):
        html = render_to_string("schalti_ui/base.html", {"user": _auth()})
        assert "<sl-" not in html
        assert "shoelace" not in html.lower()

    def test_contains_core_v2_elements(self):
        html = render_to_string("schalti_ui/base.html", {"user": _auth()})
        assert 'name="color-scheme"' in html
        assert 'id="schalti-flash-container"' in html
        assert 'id="schalti-command-palette"' in html
        assert "schalti.css" in html
        assert "schalti.js" in html
        assert "htmx.min.js" in html

    def test_messages_rendered_and_escaped(self):
        class _Msg:
            def __init__(self, tags, level, text):
                self.tags = tags
                self.level = level
                self._text = text

            def __str__(self):
                return self._text

        msgs = [
            _Msg("error", msg_const.ERROR, "<script>bad</script>"),
            _Msg("success", msg_const.SUCCESS, "Gespeichert"),
        ]
        html = render_to_string("schalti_ui/base.html", {"user": _anon(), "messages": msgs})
        assert "<script>bad</script>" not in html
        assert "&lt;script&gt;bad&lt;/script&gt;" in html
        assert "Gespeichert" in html
        assert "alert danger" in html
        assert "alert success" in html

    def test_theme_attr_propagated(self):
        html = render_to_string("schalti_ui/base.html", {"user": _anon(), "theme_attr": "dark"})
        assert 'data-theme="dark"' in html
        assert 'meta name="color-scheme" content="dark"' in html

    def test_sidebar_mode_via_child_template(self):
        tpl = Template(
            '{% extends "schalti_ui/base.html" %}'
            '{% block shell_class %}schalti-shell--sidebar{% endblock %}'
            '{% block sidebar %}<aside class="schalti-sidebar">NAV</aside>{% endblock %}'
            '{% block content %}<p>Hallo</p>{% endblock %}'
        )
        html = tpl.render(Context({"user": _auth()}))
        assert "schalti-shell--sidebar" in html
        assert '<aside class="schalti-sidebar">NAV</aside>' in html
        assert "<p>Hallo</p>" in html

    def test_component_partials_render(self):
        dlg = render_to_string(
            "schalti_ui/components/confirm_dialog.html",
            {"dialog_id": "del-1", "title": "Löschen", "message": "Sicher?"},
        )
        assert '<dialog id="del-1"' in dlg
        assert 'closedby="any"' in dlg

        hdr = render_to_string(
            "schalti_ui/components/page_header.html",
            {"title": "Kurse", "subtitle": "Übersicht", "breadcrumb_items": [{"label": "Start", "url": "/"}, {"label": "Kurse"}]},
        )
        assert "<h1>Kurse</h1>" in hdr
        assert "schalti-breadcrumb" in hdr
