import re
from decimal import Decimal, InvalidOperation

from django import template
from django.templatetags.static import static
from django.utils.formats import number_format
from django.utils.html import format_html

register = template.Library()

# Status-Werte je Kategorie. Nicht gelistete Werte fallen auf "neutral" zurück.
STATUS_CATEGORIES = {
    "success": {
        "bezahlt", "fsm_saldo_ok", "erfolgreich", "durchgefuehrt",
        "anwesend", "bereit", "fsm_registriert", "aktiv", "abgeschlossen",
    },
    "danger": {
        "offen", "fehler", "ausgefallen", "unentschuldigt",
        "nicht_bereit", "reserviert", "abgelehnt", "storniert",
    },
    "warning": {
        "teilweise", "angezahlt", "entschuldigt", "link_gesendet",
        "laeuft", "in_uebertragung", "ausstehend", "wartend",
    },
}

STATUS_DOTS = {"success": "green", "danger": "red", "warning": "yellow", "neutral": "blue"}

_ICON_NAME_RE = re.compile(r"^[a-z0-9-]+$")

# Praktisches Alias-Mapping für häufig genutzte Bootstrap-/Shoelace-Icon-Namen
ICON_ALIASES = {
    "trash3": "trash-2",
    "trash": "trash-2",
    "trash3-fill": "trash-2",
    "plus-lg": "plus",
    "x-lg": "x",
    "check-lg": "check",
    "check2": "check",
    "check2-all": "check-check",
    "check2-circle": "circle-check",
    "check-circle": "circle-check",
    "check-circle-fill": "circle-check",
    "x-circle": "circle-x",
    "x-circle-fill": "circle-x",
    "x-octagon-fill": "octagon-x",
    "info-circle": "info",
    "info-circle-fill": "info",
    "exclamation-triangle": "alert-triangle",
    "exclamation-triangle-fill": "alert-triangle",
    "exclamation-circle": "alert-circle",
    "exclamation-octagon": "octagon-alert",
    "exclamation-octagon-fill": "octagon-alert",
    "arrow-repeat": "refresh-cw",
    "arrow-clockwise": "rotate-cw",
    "arrow-counterclockwise": "rotate-ccw",
    "box-arrow-right": "log-out",
    "box-arrow-in-right": "log-in",
    "box-arrow-up-right": "external-link",
    "gear": "settings",
    "gear-fill": "settings",
    "sliders": "sliders-horizontal",
    "people": "users",
    "people-fill": "users",
    "person": "user",
    "person-circle": "user",
    "person-check": "user-check",
    "person-plus": "user-plus",
    "person-x": "user-x",
    "person-gear": "user-cog",
    "person-vcard": "id-card",
    "person-badge": "id-card",
    "house": "home",
    "calendar3": "calendar",
    "calendar-event": "calendar-days",
    "calendar2-range": "calendar-range",
    "clock-history": "history",
    "hourglass-split": "hourglass",
    "envelope": "mail",
    "envelope-check": "mail-check",
    "envelope-plus": "mail-plus",
    "envelope-exclamation": "mail-warning",
    "envelope-slash": "mail-x",
    "currency-euro": "euro",
    "wallet2": "wallet",
    "geo-alt": "map-pin",
    "building": "building-2",
    "speedometer2": "gauge",
    "bar-chart": "bar-chart-3",
    "mortarboard": "graduation-cap",
    "grid": "layout-grid",
    "grid-3x3-gap-fill": "grid-3x3",
    "three-dots-vertical": "more-vertical",
    "three-dots": "more-horizontal",
    "file-earmark-text": "file-text",
    "file-earmark-arrow-down": "file-down",
    "file-earmark": "file",
    "card-checklist": "clipboard-check",
    "list-task": "list-todo",
    "list-ol": "list-ordered",
    "lightning-charge": "zap",
    "magic": "sparkles",
    "key": "key-round",
    "link-45deg": "link",
    "cloud-arrow-up": "cloud-upload",
    "cloud-arrow-down": "cloud-download",
    "cloud-slash": "cloud-off",
    "shield-exclamation": "shield-alert",
    "shield-lock": "lock",
    "shield-slash": "shield-off",
    "slash-circle": "ban",
    "dash-circle": "circle-minus",
    "pencil-square": "square-pen",
    "journal-text": "book-open",
    "folder2-open": "folder-open",
    "hdd-network": "server",
    "sticky": "sticky-note",
    "ticket-perforated-fill": "ticket",
}


def _status_category(status_val):
    """Ordnet einem Status-Wert seine Kategorie (success/danger/warning/neutral) zu."""
    status_lower = str(status_val or "").lower()
    for category, values in STATUS_CATEGORIES.items():
        if status_lower in values:
            return category
    return "neutral"


def _resolve_icon_name(name: str) -> str:
    raw = str(name or "circle").strip().lower()
    resolved = ICON_ALIASES.get(raw, raw)
    if not _ICON_NAME_RE.match(resolved):
        return "circle"
    return resolved


@register.simple_tag
def status_pill(status_val, label=None):
    """Erzeugt eine passende Status-Pille (HTML-escaped via format_html)."""
    category = _status_category(status_val)
    lbl = label or status_val or "Unbekannt"
    return format_html(
        '<span class="status-pill {}"><span class="status-dot {}"></span>{}</span>',
        category,
        STATUS_DOTS[category],
        lbl,
    )


@register.simple_tag
def icon(name, size=16, css_class="", label=""):
    """Rendert ein Lucide-Icon aus dem gebündelten SVG-Sprite.

    Nutzung: {% icon "calendar" %} oder {% icon "trash-2" size=14 css_class="text-danger" label="Löschen" %}
    """
    icon_name = _resolve_icon_name(name)
    try:
        px = max(8, min(96, int(size)))
    except (TypeError, ValueError):
        px = 16
    sprite = static("schalti_ui/icons/lucide-sprite.svg")
    classes = f"schalti-icon {css_class}".strip()
    if label:
        return format_html(
            '<svg class="{}" style="--icon-size: {}px" role="img" aria-label="{}">'
            '<use href="{}#icon-{}"></use></svg>',
            classes,
            px,
            label,
            sprite,
            icon_name,
        )
    return format_html(
        '<svg class="{}" style="--icon-size: {}px" aria-hidden="true">'
        '<use href="{}#icon-{}"></use></svg>',
        classes,
        px,
        sprite,
        icon_name,
    )


@register.filter
def currency_de(value):
    """Formatiert Beträge deutsch (z.B. 1.234,56 €) über Djangos l10n-Maschinerie."""
    if value is None or value == "":
        return "0,00 €"
    try:
        return f"{number_format(Decimal(str(value)), decimal_pos=2, force_grouping=True)} €"
    except (InvalidOperation, ValueError, TypeError):
        return f"{value} €"


@register.inclusion_tag("schalti_ui/components/stat_card.html")
def stat_card(label, value, icon_name="", tone="primary", delta="", delta_dir="up", meta=""):
    """Rendert eine moderne KPI-/Statistik-Karte."""
    return {
        "label": label,
        "value": value,
        "icon_name": icon_name,
        "tone": tone if tone in {"primary", "success", "warning", "danger"} else "primary",
        "delta": delta,
        "delta_dir": "down" if delta_dir == "down" else "up",
        "meta": meta,
    }


@register.inclusion_tag("schalti_ui/components/empty_state.html")
def empty_state(title, text="", icon_name="folder-open", action_label="", action_url=""):
    """Rendert einen Empty-State für leere Listen/Tabellen."""
    return {
        "title": title,
        "text": text,
        "icon_name": icon_name,
        "action_label": action_label,
        "action_url": action_url,
    }


@register.inclusion_tag("schalti_ui/components/alert.html")
def schalti_alert(message, variant="info", title="", dismissible=False):
    """Rendert eine Alert-/Callout-Box."""
    v = variant if variant in {"info", "success", "warning", "danger", "neutral"} else "info"
    icon_map = {
        "info": "info",
        "neutral": "info",
        "success": "circle-check",
        "warning": "alert-triangle",
        "danger": "octagon-alert",
    }
    return {
        "message": message,
        "variant": v,
        "title": title,
        "icon_name": icon_map[v],
        "dismissible": bool(dismissible),
    }
