# Schalti UI v2.0

Modernes, framework-agnostisches Design-System für alle Fahrschule-Schaltwerk-Apps (Django & Go) — **Zero Shadow DOM**, **OKLCH + `light-dark()`**, **native Web-APIs** (`<dialog>`, Popover API, `<details>`, View Transitions), **self-hosted Variable Fonts & Lucide SVG-Sprite** und **HTMX**.

Consumer-Apps benötigen **keinen eigenen Node.js- oder Frontend-Build-Step**.

Für den Umstieg von v1.x (Shoelace) siehe **[MIGRATION.md](./MIGRATION.md)**.

---

## Features & Architektur

- **Kein Shoelace mehr:** ~93 % kleineres Paket, kein Shadow-DOM-Styling-Kampf.
- **Moderne Farbsprache:** Neutrale Zinc/Slate-Skala in OKLCH + `light-dark()`, Schaltwerk-Blau (`#2b5883`) und Schaltwerk-Rot (`#c72e2e`) als gezielte Marken-Akzente.
- **Self-hosted Typografie (DSGVO-konform):** `Inter Variable` (latin + latin-ext) & `JetBrains Mono Variable` mit `tabular-nums` für Beträge, KPIs und Tabellen.
- **Lucide SVG-Sprite:** 144 kuratierte Icons in einer Datei (`lucide-sprite.svg`, 28,8 KB) + Django-Tag `{% icon "name" %}` inkl. Alias-Mapping für Bootstrap-/Shoelace-Namen.
- **App-Shells:**
  - **Sidebar-Layout** (`.schalti-shell--sidebar`): Desktop klappbare Sidebar/Icon-Rail + mobiles `<dialog>`-Drawer.
  - **Topbar-only-Layout** (`.schalti-shell--topbar`): kompakt für öffentliche Formulare und schlichte Tools.
- **Native Interaktivität (`schalti.js`, 9,4 KB minified / 3,9 KB gzip, Zero Dependencies):**
  - Theme-Manager (`system` / `light` / `dark`) ohne FOUC, Cross-Tab-Sync.
  - `<dialog>`-Helpers + Top-Layer-Exit-Fallback + `closedby="any"`-Fallback.
  - Popover-Dropdowns mit CSS Anchor Positioning + JS-Positions-Fallback.
  - **`Cmd/Ctrl+K` Command-Palette** & Registry-App-Switcher (live filterbar, Tastatur-navigierbar).
  - XSS-sicheres Toast-System (`schaltiToast` ohne `innerHTML`) + `#schalti-flash-container` für HTMX-OOB-Messages.
  - CSRF-Wrapper `schaltiFetch()`, Tabs mit Pfeiltasten, HTMX-Bridge (`data-close-on-success`).
- **Bootstrap-Compat:** Optionales, schlankes `compat-bootstrap.css` in `@layer compat` auf v2-Tokens abgebildet.

---

## Installation (Django)

```bash
pip install "git+https://github.com/YoMamasNerd/schalti_ui.git@v2.0.0"
# oder lokal:
pip install -e /home/jonas/Workspace/schalti_ui
```

```python
INSTALLED_APPS = [
    ...,
    "schalti_ui",
]

TEMPLATES = [
    {
        "OPTIONS": {
            "context_processors": [
                ...,
                "schalti_ui.context_processors.apps_registry",
            ],
        },
    },
]
```

### Optionale Settings

| Setting | Default | Zweck |
| :--- | :--- | :--- |
| `SCHALTI_APPS_REGISTRY_URL` | `""` | JSON-Registry-URL für den App-Switcher in der `Cmd/Ctrl+K` Command-Palette |
| `SCHALTI_ADMIN_URL` | `"/admin/"` | Ziel des „Django Admin“-Eintrags im User-Menü |
| `SCHALTI_LOGOUT_URL` | `"/accounts/logout/"` | Ziel des „Abmelden“-Eintrags im User-Menü |
| `SCHALTI_SITE_NAME` | `SITE_NAME` | App-Name für Titel, Brand und Footer |
| `SCHALTI_SHOW_THEME_TOGGLE` | `True` | Zeigt den Theme-Toggle-Button in der Topbar an |

### Verwendung in Django-Templates

```html
{% extends "schalti_ui/base.html" %}
{% load schalti_tags %}

{% block content %}
  {% stat_card label="Umsatz" value="18.420,50 €" icon_name="euro" tone="primary" delta="+12,4 %" %}

  <div class="card">
    <div class="card-header">
      <h2 class="card-title">Kurs-Übersicht</h2>
      {% status_pill "offen" label="Offen" %}
    </div>
    <div class="card-body">
      <button type="button" class="btn btn-primary" data-dialog-open="kurs-dialog">
        {% icon "plus" size=15 %} Neuer Kurs
      </button>
    </div>
  </div>
{% endblock %}
```

### Verwendung in Go (`html/template`)

Die Dateien unter `schalti_ui/static/schalti_ui/` (`css/`, `fonts/`, `icons/`, `htmx/`, `js/`) sind framework-agnostisch und direkt per `embed.FS` einbindbar. Komplettes Beispiel siehe **[MIGRATION.md](./MIGRATION.md#6-einbindung-in-go-schalti_stundenzettel_go)**.

---

## Living Styleguide (Showcase)

```bash
uv run --with django python docs/showcase/showcase_server.py --port 8765
```

Enthält 4 Ansichten:
- `/` — Dashboard (Sidebar-Layout, KPIs, Alerts, Tabelle, Kurse, Dialog)
- `/komponenten/` — Kitchen Sink aller Komponenten & Lucide-Icons
- `/tabelle/` — Datentabelle mit Suche, Filter-Pills, Zeilen-Popovers & Pagination
- `/anmeldung/` — Topbar-only-Layout für öffentliche Formulare

---

## Entwicklung, Builds & Tests

```bash
# Assets neu generieren (CSS/JS ohne Node-Pflicht; esbuild wird optional für JS-Minifying genutzt)
python3 scripts/build_css.py
python3 scripts/build_js.py
# Icons neu bauen (benötigt lucide-static Icons-Verzeichnis):
python3 scripts/build_icons.py /pfad/zu/lucide-static/icons

# Tests & Lint
pytest -v
ruff check .
```

**Browser-Support:** Chrome/Edge ≥ 123, Firefox ≥ 125 (Popovers/light-dark; `closedby`/Anchor-Positioning/Top-Layer-Exit mit sauberem JS-Fallback), Safari ≥ 17.5.
