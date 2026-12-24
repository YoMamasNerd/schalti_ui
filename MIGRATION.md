# Migration: Schalti UI v1.x (Shoelace) → v2.0 (Native Web APIs)

Schalti UI **v2.0.0** entfernt **Shoelace / Shadow DOM** vollständig und ersetzt es durch semantisches, leichtgewichtiges CSS (`@layer` + OKLCH + `light-dark()`), native HTML-APIs (`<dialog>`, Popover API, `<details>`), ein lokales Lucide-SVG-Sprite (144 Icons, 28,8 KB), self-hosted Variable Fonts (`Inter Variable` + `JetBrains Mono Variable`), vendored HTMX und ein Zero-Dependency `schalti.js` (**9,4 KB minified / 3,9 KB gzip**).

> **Wichtig:** Die Version wurde auf `2.0.0` angehoben, damit Renovate keinen Breaking Change unbemerkt in bestehende Consumer-Apps zieht.

---

## 1. 1:1-Mapping aller 27 genutzten `<sl-*>`-Komponenten

Sortiert nach realer Nutzungshäufigkeit in den 6 Django-Apps (`schalti_theorie`, `django_rechn`, `schalti_pruf`, `schalti_termine`, `schalti_stundenzettel`, `schalti_sumup`):

| Shoelace v1 | Häufigkeit | Schalti UI v2.0 Äquivalent |
| :--- | ---: | :--- |
| `<sl-icon name="...">` | 744 | `{% icon "name" size=16 %}` (Django) oder `<svg class="schalti-icon" aria-hidden="true"><use href="/static/schalti_ui/icons/lucide-sprite.svg#icon-name"></use></svg>` (Go/HTML) |
| `<sl-button variant="...">` | 313 | `<button class="btn btn-primary\|btn-secondary\|btn-outline\|btn-ghost\|btn-danger\|btn-success">` (Größen: `.btn-sm`, `.btn-lg`, `.btn-pill`, Loading: `.is-loading`) |
| `<sl-card>` | 86 | `<div class="card"><div class="card-header"><h2 class="card-title">…</h2></div><div class="card-body">…</div><div class="card-footer">…</div></div>` |
| `<sl-badge variant="...">` | 78 | `<span class="badge badge-neutral\|badge-primary\|badge-success\|badge-warning\|badge-danger\|badge-outline">` (oder `{% status_pill status label=... %}`) |
| `<sl-input>` | 72 | `<div class="field"><label class="label">…</label><input class="input" type="text"></div>` (mit Icon: `.input-group` + `.input-icon`) |
| `<sl-menu-item>` | 70 | `<button class="dropdown-item">` oder `<a class="dropdown-item" href="...">` (Danger: `.dropdown-item-danger`) |
| `<sl-option>` | 60 | `<option value="...">` innerhalb von `<select class="select">` |
| `<sl-tooltip content="...">` | 52 | `data-tooltip="..."` Attribut am Element (oder WCAG-1.4.13-konformes `popover="hint"` + `.tooltip`) |
| `<sl-divider>` | 26 | `<hr class="divider">` (in Menüs: `<div class="dropdown-separator"></div>`) |
| `<sl-dialog id="..." label="...">` | 23 | `<dialog id="..." class="dialog" closedby="any" aria-labelledby="...-title">…</dialog>` mit `.dialog-header`, `.dialog-body`, `.dialog-footer` |
| `<sl-select>` | 21 | `<select class="select">…</select>` |
| `<sl-dropdown>` | 19 | Trigger `<button popovertarget="menu-id">` + `<div id="menu-id" class="dropdown-menu" popover="auto">…</div>` (rechtsbündig: `.dropdown-menu--end`) |
| `<sl-menu>` | 18 | `<div class="dropdown-menu" popover="auto">…</div>` |
| `<sl-spinner>` | 14 | `<span class="schalti-spinner" aria-label="Lädt"></span>` |
| `<sl-switch>` | 13 | `<label class="check-label"><input type="checkbox" role="switch" class="switch"><span>Label</span></label>` |
| `<sl-alert variant="...">` | 13 | `{% schalti_alert message="..." variant="info\|success\|warning\|danger" dismissible=True %}` oder `<div class="alert ...">` |
| `<sl-tab>` | 11 | `<button type="button" class="tab" role="tab" id="t-1" aria-selected="true" aria-controls="p-1">` |
| `<sl-tab-panel>` | 11 | `<div id="p-1" role="tabpanel" aria-labelledby="t-1" class="tab-panel" hidden>` |
| `<sl-skeleton>` | 11 | `<div class="skeleton" style="height:1rem;width:65%;"></div>` |
| `<sl-icon-button>` | 9 | `<button type="button" class="btn btn-ghost btn-icon btn-sm" aria-label="…">{% icon "…" size=16 %}</button>` |
| `<sl-checkbox>` | 9 | `<label class="check-label"><input type="checkbox" class="checkbox"><span>Label</span></label>` |
| `<sl-progress-bar value="...">` | 5 | `<div class="progress"><div class="progress-bar" style="width: 68%"></div></div>` (Varianten: `.is-success`, `.is-warning`, `.is-danger`) |
| `<sl-tab-group>` | 3 | `<div class="tabs"><div class="tab-list" role="tablist">…</div>…</div>` (Underline-Stil: `.tab-list--underline`) |
| `<sl-textarea>` | 3 | `<textarea class="textarea" rows="3"></textarea>` |
| `<sl-details summary="...">` | 2 | `<div class="accordion"><details><summary>…</summary><div class="accordion-body">…</div></details></div>` |
| `<sl-button-group>` | 2 | `<div class="btn-group"><button class="btn btn-outline btn-sm">…</button></div>` |
| `<sl-menu-label>` | 2 | `<div class="dropdown-label">…</div>` |

---

## 2. Icons: Bootstrap Icons (Shoelace) → Lucide

`{% icon "name" %}` enthält ein automatisches `ICON_ALIASES`-Mapping für alle häufigen Alt-Namen aus den 6 Consumer-Apps. Für neue Templates direkt Lucide-Namen nutzen:

| Alt (Shoelace / Bootstrap Icons) | Neu (Lucide) |
| :--- | :--- |
| `trash3`, `trash`, `trash3-fill` | `trash-2` |
| `plus-lg` | `plus` |
| `x-lg` | `x` |
| `check-lg`, `check2` | `check` |
| `check2-circle`, `check-circle`, `check-circle-fill` | `circle-check` |
| `x-circle`, `x-circle-fill` | `circle-x` |
| `info-circle`, `info-circle-fill` | `info` |
| `exclamation-triangle`, `exclamation-triangle-fill` | `alert-triangle` |
| `exclamation-octagon`, `exclamation-octagon-fill` | `octagon-alert` |
| `arrow-repeat` | `refresh-cw` |
| `arrow-clockwise` / `arrow-counterclockwise` | `rotate-cw` / `rotate-ccw` |
| `box-arrow-right` / `box-arrow-in-right` | `log-out` / `log-in` |
| `box-arrow-up-right` | `external-link` |
| `gear`, `gear-fill` | `settings` |
| `people`, `people-fill` | `users` |
| `person`, `person-circle` | `user` |
| `person-vcard`, `person-badge` | `id-card` |
| `calendar3`, `calendar-event` | `calendar`, `calendar-days` |
| `clock-history` | `history` |
| `hourglass-split` | `hourglass` |
| `envelope`, `envelope-check`, `envelope-plus` | `mail`, `mail-check`, `mail-plus` |
| `currency-euro`, `wallet2` | `euro`, `wallet` |
| `geo-alt`, `building` | `map-pin`, `building-2` |
| `speedometer2`, `bar-chart` | `gauge`, `bar-chart-3` |
| `mortarboard` | `graduation-cap` |
| `three-dots-vertical` | `more-vertical` |
| `grid-3x3-gap-fill` | `grid-3x3` |
| `card-checklist` | `clipboard-check` |
| `lightning-charge`, `magic` | `zap`, `sparkles` |

---

## 3. JavaScript-Helper

Alle globalen `window.schalti*`-Funktionen bleiben verfügbar (viele doppelte Implementierungen in den Consumer-Apps können gelöscht werden!):

| Helper | Verhalten in v2.0 |
| :--- | :--- |
| `schaltiOpenDialog(id)` / `schaltiCloseDialog(id)` | Öffnet/schließt natives `<dialog>` per `.showModal()` / `.close()` inkl. Top-Layer-Exit-Fallback und `closedby="any"`-Fallback. Deklarativ auch via `data-dialog-open="id"` / `data-dialog-close`. |
| `schaltiToast(msg, variant, icon, duration)` | **100 % XSS-sicher** (reine DOM-API, kein `innerHTML`). Rendert in `#schalti-flash-container` (auch Ziel für HTMX `hx-swap-oob="beforeend:#schalti-flash-container"`). App-eigene `schaltiToast`-Overrides können entfernt werden. |
| `schaltiToggleTheme()` / `schaltiSetTheme(mode)` | Synchronisiert `<meta name="color-scheme">`, `data-theme`, `data-theme-state`, `localStorage["color-scheme"]` und Cross-Tab-`storage`-Events (`mode`: `"system" \| "light" \| "dark"`). App-eigene `schaltiToggleTheme`-Duplikate können entfernt werden. |
| `schaltiApplyShoelaceTheme()` | Leerer No-op-Shim für Abwärtskompatibilität. |
| `schaltiOpenCommandPalette()` | Öffnet die `Cmd/Ctrl+K` Command-Palette mit App-Switcher (`data-registry`). Eigene Einträge über `schaltiRegisterCommands([{title, icon, href \| run}])`. |
| `schaltiFetch(url, options)` | Unverändert — fügt `X-CSRFToken` automatisch bei `POST`/`PUT`/`PATCH`/`DELETE` hinzu. |
| `schaltiGetChecked(root, selector)` / `schaltiSetAllChecked(...)` | Default-Selektor wurde von `sl-switch, sl-checkbox` auf `input[type="checkbox"]` geändert. |

---

## 4. `compat-bootstrap.css` (`django_rechn` & `schalti_pruf`)

`schalti_ui/static/schalti_ui/css/compat-bootstrap.css` bleibt erhalten, ist jetzt in `@layer compat` gekapselt und mappt komplett auf die neuen OKLCH-Tokens (`--ui-*`). Bestehende Bootstrap-Klassen (`.row`, `.col-md-*`, `.d-flex`, `.gap-*`, `.form-control`, `.form-select`, `.alert-*`, `.list-group*`, `.text-muted`, `.bg-body-tertiary`, …) bekommen dadurch automatisch den modernen v2-Look und funktionieren nahtlos im Light & Dark Mode.

---

## 5. Empfohlene Migrations-Reihenfolge (Django-Apps)

1. **`schalti_sumup`** (11 `<sl-*>`, 4 Icons) — schnellster Pilot, danach sofort produktiv testen.
2. **`schalti_stundenzettel`** (19 `<sl-*>`, 6 Icons) — überschaubar, gute Vorbereitung auf Go-Portierung.
3. **`schalti_termine`** (54 `<sl-*>`, 31 Icons) — nutzt jetzt direkt `#schalti-flash-container` für HTMX-OOB-Messages.
4. **`schalti_pruf`** (332 `<sl-*>`, 85 Icons) — `compat-bootstrap.css` fängt Layout/Formulare ab; `schaltiToggleTheme()`-Duplikat entfernen.
5. **`django_rechn`** (421 `<sl-*>`, 94 Icons) — identisches `compat-bootstrap.css`-Muster; `schaltiToggleTheme()`-Duplikat entfernen.
6. **`schalti_theorie`** (853 `<sl-*>`, 98 Icons, 45 Dialog-Calls, 79 Toast-Calls) — größter Umfang; zuerst `base.html` + Dialoge + Toasts umstellen, dann schrittweise Templates.

**Pro App vorgehen:**
1. `schalti_ui` in `requirements.txt` auf den v2.0.0-Commit pinnen.
2. In `base.html` eigene `schaltiToggleTheme`-/Toast-Overrides entfernen und optional auf `schalti-shell--sidebar` wechseln.
3. `<sl-*>` laut Tabelle oben ersetzen (Icons automatisch über `{% icon %}` + `ICON_ALIASES`).
4. Nach der Migration `compat-bootstrap.css` (falls noch eingebunden) schrittweise abbauen.

---

## 6. Einbindung in Go (`schalti_stundenzettel_go`)

Die Dateien unter `schalti_ui/static/schalti_ui/` sind **100 % framework-agnostisch** (kein Django nötig). Kopiere `css/`, `fonts/`, `icons/`, `htmx/` und `js/` (z. B. per `cp -r` oder Sync-Skript) nach `internal/web/static/schalti_ui/` und binde sie per `embed.FS` ein:

```go
package web

import (
    "embed"
    "io/fs"
    "net/http"
)

//go:embed static/*
var staticFS embed.FS

func StaticHandler() http.Handler {
    sub, _ := fs.Sub(staticFS, "static")
    return http.FileServer(http.FS(sub))
}
```

Minimales Go-`html/template` (`templates/base.html`):

```html
<!DOCTYPE html>
<html lang="de" data-icon-sprite="/static/schalti_ui/icons/lucide-sprite.svg">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <script>
    (function(){try{var s=localStorage.getItem("color-scheme"),r=document.documentElement;if(s==="light"||s==="dark"){document.querySelector('meta[name="color-scheme"]').content=s;r.setAttribute("data-theme",s);r.setAttribute("data-theme-state",s)}else{r.setAttribute("data-theme-state","system")}}catch(e){}})();
  </script>
  <title>{{ .Title }} — Stundenzettel</title>
  <link rel="stylesheet" href="/static/schalti_ui/css/schalti.css">
  <script defer src="/static/schalti_ui/htmx/htmx.min.js"></script>
  <script defer src="/static/schalti_ui/js/schalti.js"></script>
</head>
<body>
  <div class="schalti-shell schalti-shell--topbar">
    <header class="schalti-header">
      <div class="schalti-nav-container">
        <a href="/" class="schalti-brand">
          <span class="schalti-brand-mark" aria-hidden="true">
            <svg class="schalti-icon" style="--icon-size:15px"><use href="/static/schalti_ui/icons/lucide-sprite.svg#icon-clock"></use></svg>
          </span>
          <span class="schalti-brand-text">Stundenzettel</span>
        </a>
        <div class="schalti-topbar-right">
          <button type="button" class="btn btn-ghost btn-icon btn-sm" data-theme-toggle aria-label="Farbschema wechseln">
            <svg class="schalti-icon theme-icon-light"><use href="/static/schalti_ui/icons/lucide-sprite.svg#icon-sun"></use></svg>
            <svg class="schalti-icon theme-icon-dark"><use href="/static/schalti_ui/icons/lucide-sprite.svg#icon-moon"></use></svg>
            <svg class="schalti-icon theme-icon-system"><use href="/static/schalti_ui/icons/lucide-sprite.svg#icon-monitor"></use></svg>
          </button>
        </div>
      </div>
    </header>
    <main class="schalti-main">{{ template "content" . }}</main>
  </div>
  <div id="schalti-flash-container" class="schalti-flash-container" aria-live="polite"></div>
</body>
</html>
```
