from decimal import Decimal

from django.template import Context, Template


def render_template(template_string, **context):
    return Template(template_string).render(Context(context))


class TestStatusPill:
    def test_success_category(self):
        html = render_template('{% load schalti_tags %}{% status_pill "bezahlt" %}')
        assert "status-pill success" in html
        assert "status-dot green" in html
        assert "bezahlt" in html

    def test_danger_category(self):
        html = render_template('{% load schalti_tags %}{% status_pill "offen" %}')
        assert "status-pill danger" in html
        assert "status-dot red" in html

    def test_warning_category(self):
        html = render_template('{% load schalti_tags %}{% status_pill "angezahlt" %}')
        assert "status-pill warning" in html
        assert "status-dot yellow" in html

    def test_unknown_status_is_neutral(self):
        html = render_template('{% load schalti_tags %}{% status_pill "ganz_neuer_status" %}')
        assert "status-pill neutral" in html
        assert "status-dot blue" in html
        assert "ganz_neuer_status" in html

    def test_none_value(self):
        html = render_template("{% load schalti_tags %}{% status_pill value %}", value=None)
        assert "status-pill neutral" in html
        assert "Unbekannt" in html

    def test_label_overrides_status_text(self):
        html = render_template(
            '{% load schalti_tags %}{% status_pill "offen" label="Rechnung offen" %}'
        )
        assert "Rechnung offen" in html
        assert "status-pill danger" in html

    def test_label_is_escaped(self):
        html = render_template(
            '{% load schalti_tags %}{% status_pill "offen" label=label %}',
            label='<script>alert("xss")</script>',
        )
        assert "<script>" not in html
        assert "&lt;script&gt;" in html

    def test_status_value_is_escaped(self):
        html = render_template(
            "{% load schalti_tags %}{% status_pill value %}",
            value="<img src=x onerror=alert(1)>",
        )
        assert "<img" not in html
        assert "&lt;img" in html


class TestCurrencyDe:
    def test_none(self):
        html = render_template("{% load schalti_tags %}{{ value|currency_de }}", value=None)
        assert html == "0,00 €"

    def test_empty_string(self):
        html = render_template("{% load schalti_tags %}{{ value|currency_de }}", value="")
        assert html == "0,00 €"

    def test_simple(self):
        html = render_template("{% load schalti_tags %}{{ value|currency_de }}", value=120.5)
        assert html == "120,50 €"

    def test_grouping(self):
        html = render_template("{% load schalti_tags %}{{ value|currency_de }}", value=1234567.891)
        assert html == "1.234.567,89 €"

    def test_decimal(self):
        html = render_template(
            "{% load schalti_tags %}{{ value|currency_de }}", value=Decimal("42.5")
        )
        assert html == "42,50 €"

    def test_invalid_input_passthrough(self):
        html = render_template("{% load schalti_tags %}{{ value|currency_de }}", value="kein_zahl")
        assert html == "kein_zahl €"


class TestIconTag:
    def test_renders_lucide_symbol(self):
        html = render_template('{% load schalti_tags %}{% icon "calendar" size=20 %}')
        assert "#icon-calendar" in html
        assert "--icon-size: 20px" in html
        assert 'aria-hidden="true"' in html

    def test_alias_mapping(self):
        html = render_template('{% load schalti_tags %}{% icon "trash3" %}')
        assert "#icon-trash-2" in html

    def test_with_accessible_label(self):
        html = render_template('{% load schalti_tags %}{% icon "trash-2" label="Löschen" %}')
        assert 'role="img"' in html
        assert 'aria-label="Löschen"' in html
        assert "aria-hidden" not in html

    def test_invalid_icon_name_falls_back_safely(self):
        html = render_template(
            "{% load schalti_tags %}{% icon name %}",
            name='"><script>alert(1)</script>',
        )
        assert "<script>" not in html
        assert "#icon-circle" in html

    def test_label_and_class_are_escaped(self):
        html = render_template(
            '{% load schalti_tags %}{% icon "info" css_class=cls label=lbl %}',
            cls='x"><svg onload=alert(1)>',
            lbl='<b>Hi</b>',
        )
        assert "<svg onload" not in html
        assert "<b>" not in html
        assert "&lt;b&gt;Hi&lt;/b&gt;" in html


class TestInclusionTags:
    def test_stat_card(self):
        html = render_template(
            '{% load schalti_tags %}{% stat_card label="Umsatz" value="1.234,00 €" '
            'icon_name="euro" tone="success" delta="+5%" %}'
        )
        assert "stat-card" in html
        assert "1.234,00 €" in html
        assert "is-success" in html
        assert "+5%" in html

    def test_empty_state(self):
        html = render_template(
            '{% load schalti_tags %}{% empty_state title="Leer" text="Nichts da" '
            'action_label="Neu" action_url="/neu/" %}'
        )
        assert "empty-state" in html
        assert "Leer" in html
        assert 'href="/neu/"' in html

    def test_schalti_alert(self):
        html = render_template(
            '{% load schalti_tags %}{% schalti_alert message="Achtung" variant="danger" '
            'title="Fehler" dismissible=True %}'
        )
        assert "alert danger" in html
        assert 'role="alert"' in html
        assert "alert-close" in html
