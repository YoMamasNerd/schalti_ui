#!/usr/bin/env python3
"""Lokaler Living-Styleguide & Showcase-Server für Schalti UI v2.0.

Aufruf:
    uv run --with django python docs/showcase/showcase_server.py --port 8765
"""

from __future__ import annotations

import argparse
import sys
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

import django
from django.conf import settings
from django.contrib.staticfiles.views import serve as static_serve
from django.core.management import execute_from_command_line
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import path, re_path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
SHOWCASE_TEMPLATES = Path(__file__).resolve().parent / "templates"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _configure_django() -> None:
    if settings.configured:
        return
    settings.configure(
        DEBUG=True,
        SECRET_KEY="schalti-ui-showcase-dev-only",
        ALLOWED_HOSTS=["*"],
        ROOT_URLCONF=__name__,
        INSTALLED_APPS=[
            "django.contrib.staticfiles",
            "schalti_ui",
        ],
        MIDDLEWARE=[
            "django.middleware.common.CommonMiddleware",
        ],
        TEMPLATES=[
            {
                "BACKEND": "django.template.backends.django.DjangoTemplates",
                "DIRS": [str(SHOWCASE_TEMPLATES)],
                "APP_DIRS": True,
                "OPTIONS": {
                    "context_processors": [
                        "django.template.context_processors.request",
                        "schalti_ui.context_processors.apps_registry",
                    ],
                },
            }
        ],
        STATIC_URL="/static/",
        LANGUAGE_CODE="de",
        USE_I18N=True,
        USE_TZ=True,
        SCHALTI_SITE_NAME="Schalti UI v2",
        SCHALTI_APPS_REGISTRY_URL="/api/apps.json",
    )
    django.setup()


MOCK_USER = SimpleNamespace(
    is_authenticated=True,
    is_staff=True,
    username="j.eisele",
    first_name="Jonas",
    get_full_name=lambda: "Jonas Eisele",
)

DEMO_INVOICES = [
    {"nr": "RE-2026-0412", "name": "Lena Hoffmann", "klasse": "B", "datum": "22.12.2026", "betrag": Decimal("485.00"), "status": "bezahlt", "label": "Bezahlt"},
    {"nr": "RE-2026-0411", "name": "Moritz Krüger", "klasse": "B197", "datum": "21.12.2026", "betrag": Decimal("1240.50"), "status": "offen", "label": "Offen"},
    {"nr": "RE-2026-0410", "name": "Aylin Demir", "klasse": "A2", "datum": "20.12.2026", "betrag": Decimal("320.00"), "status": "angezahlt", "label": "Angezahlt"},
    {"nr": "RE-2026-0409", "name": "Tobias Wagner", "klasse": "B", "datum": "19.12.2026", "betrag": Decimal("890.00"), "status": "bezahlt", "label": "Bezahlt"},
    {"nr": "RE-2026-0408", "name": "Sofia Becker", "klasse": "BE", "datum": "18.12.2026", "betrag": Decimal("640.00"), "status": "teilweise", "label": "Teilweise"},
    {"nr": "RE-2026-0407", "name": "Janik Schulz", "klasse": "B", "datum": "17.12.2026", "betrag": Decimal("155.00"), "status": "offen", "label": "Überfällig"},
    {"nr": "RE-2026-0406", "name": "Miriam Koch", "klasse": "B", "datum": "15.12.2026", "betrag": Decimal("2180.00"), "status": "bezahlt", "label": "Bezahlt"},
]

DEMO_COURSES = [
    {"code": "TK-2027-01", "titel": "Intensivkurs Januar", "zeitraum": "09.01. – 16.01.", "plaetze": 18, "belegt": 16, "status": "laeuft", "label": "Fast voll"},
    {"code": "TK-2027-02", "titel": "Intensivkurs Februar", "zeitraum": "06.02. – 13.02.", "plaetze": 18, "belegt": 11, "status": "bereit", "label": "Buchbar"},
    {"code": "TK-2027-03", "titel": "Abendkurs März", "zeitraum": "02.03. – 19.03.", "plaetze": 20, "belegt": 6, "status": "bereit", "label": "Buchbar"},
]


def view_dashboard(request):
    return render(
        request,
        "showcase/dashboard.html",
        {
            "user": MOCK_USER,
            "active_nav": "dashboard",
            "invoices": DEMO_INVOICES[:5],
            "courses": DEMO_COURSES,
        },
    )


def view_components(request):
    icon_samples = [
        "home", "layout-dashboard", "users", "calendar", "clock", "euro",
        "receipt", "credit-card", "file-text", "mail", "phone", "map-pin",
        "search", "plus", "pencil", "trash-2", "save", "copy", "download",
        "upload", "refresh-cw", "send", "printer", "settings", "shield-check",
        "lock", "circle-check", "alert-triangle", "octagon-alert", "info",
        "graduation-cap", "car", "sun", "moon", "monitor", "command",
    ]
    return render(
        request,
        "showcase/components.html",
        {"user": MOCK_USER, "active_nav": "components", "icon_samples": icon_samples},
    )


def view_table(request):
    q = (request.GET.get("q") or "").strip().lower()
    st = (request.GET.get("status") or "alle").strip().lower()
    rows = DEMO_INVOICES
    if st != "alle":
        rows = [r for r in rows if r["status"] == st]
    if q:
        rows = [r for r in rows if q in r["name"].lower() or q in r["nr"].lower()]
    return render(
        request,
        "showcase/table.html",
        {
            "user": MOCK_USER,
            "active_nav": "table",
            "rows": rows,
            "query": request.GET.get("q", ""),
            "active_status": st,
            "counts": {
                "alle": len(DEMO_INVOICES),
                "offen": sum(1 for r in DEMO_INVOICES if r["status"] == "offen"),
                "bezahlt": sum(1 for r in DEMO_INVOICES if r["status"] == "bezahlt"),
                "angezahlt": sum(1 for r in DEMO_INVOICES if r["status"] == "angezahlt"),
            },
        },
    )


def view_enrollment(request):
    return render(
        request,
        "showcase/enrollment.html",
        {"user": SimpleNamespace(is_authenticated=False), "courses": DEMO_COURSES},
    )


def view_apps_registry(request):
    return JsonResponse(
        [
            {"name": "Theoriekurs-Manager", "url": "https://theorie.arbeits-zimmer.de", "icon": "graduation-cap", "hint": "Kurse"},
            {"name": "Rechnungstool", "url": "https://inv.arbeits-zimmer.de", "icon": "receipt", "hint": "Finanzen"},
            {"name": "Prüfungen", "url": "https://pruf.arbeits-zimmer.de", "icon": "clipboard-check", "hint": "DEKRA/TÜV"},
            {"name": "Stundenzettel", "url": "https://stundenzettel.arbeits-zimmer.de", "icon": "clock", "hint": "Fahrlehrer"},
            {"name": "SumUp Gateway", "url": "https://sumup.arbeits-zimmer.de", "icon": "credit-card", "hint": "Zahlungen"},
            {"name": "Termine", "url": "https://termine.arbeits-zimmer.de", "icon": "calendar", "hint": "Buchung"},
        ],
        safe=False,
    )


def view_favicon(request):
    from django.http import HttpResponse
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        '<rect width="32" height="32" rx="8" fill="#2b5883"/>'
        '<circle cx="23" cy="23" r="5" fill="#c72e2e"/>'
        "</svg>"
    )
    return HttpResponse(svg, content_type="image/svg+xml")


urlpatterns = [
    path("", view_dashboard, name="dashboard"),
    path("komponenten/", view_components, name="components"),
    path("tabelle/", view_table, name="table"),
    path("anmeldung/", view_enrollment, name="enrollment"),
    path("api/apps.json", view_apps_registry, name="apps_registry"),
    path("favicon.ico", view_favicon),
    re_path(r"^static/(?P<path>.*)$", static_serve),
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    _configure_django()
    execute_from_command_line(["showcase_server.py", "runserver", f"127.0.0.1:{args.port}", "--noreload"])


if __name__ == "__main__":
    main()
