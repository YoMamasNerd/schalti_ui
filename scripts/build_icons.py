#!/usr/bin/env python3
"""Baut ein kompaktes SVG-Sprite aus lucide-static Icons.

Aufruf:
    python3 scripts/build_icons.py /pfad/zu/node_modules/lucide-static/icons
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_FILE = ROOT / "schalti_ui" / "static" / "schalti_ui" / "icons" / "lucide-sprite.svg"

# Kuratierte Lucide-Icons, abgeleitet aus dem Scan aller 6 Consumer-Apps
# (plus Shell/Theme/Navigation Icons für Schalti UI v2).
ICONS = [
    # Navigation & Shell
    "home",
    "layout-dashboard",
    "layout-grid",
    "grid-3x3",
    "menu",
    "panel-left",
    "panel-left-close",
    "panel-left-open",
    "arrow-left",
    "arrow-right",
    "arrow-up",
    "arrow-down",
    "arrow-up-right",
    "arrow-down-left",
    "chevron-left",
    "chevron-right",
    "chevron-up",
    "chevron-down",
    "chevrons-up-down",
    "external-link",
    "command",
    "compass",
    "more-horizontal",
    "more-vertical",
    "log-in",
    "log-out",
    "settings",
    "sliders-horizontal",
    "filter",
    "funnel",
    # Suche & Aktionen
    "search",
    "plus",
    "plus-circle",
    "minus",
    "pencil",
    "square-pen",
    "trash-2",
    "save",
    "copy",
    "download",
    "upload",
    "cloud-download",
    "cloud-upload",
    "cloud-off",
    "cloud-check",
    "refresh-cw",
    "rotate-ccw",
    "rotate-cw",
    "send",
    "printer",
    "link",
    "sparkles",
    "zap",
    "play",
    "pause",
    "fast-forward",
    # Status & Feedback
    "check",
    "check-check",
    "circle-check",
    "x",
    "circle-x",
    "octagon-x",
    "info",
    "alert-triangle",
    "alert-circle",
    "octagon-alert",
    "shield",
    "shield-check",
    "shield-alert",
    "shield-off",
    "lock",
    "key-round",
    "hourglass",
    "ban",
    "circle",
    "circle-minus",
    "flag",
    "bell",
    "loader-circle",
    # Personen & Kommunikation
    "user",
    "user-check",
    "user-plus",
    "user-x",
    "user-cog",
    "users",
    "contact",
    "id-card",
    "mail",
    "mail-check",
    "mail-plus",
    "mail-warning",
    "mail-x",
    "message-circle",
    "phone",
    # Kalender & Zeit
    "calendar",
    "calendar-check",
    "calendar-days",
    "calendar-range",
    "calendar-plus",
    "calendar-x",
    "clock",
    "history",
    # Finanzen & Dokumente
    "euro",
    "wallet",
    "receipt",
    "credit-card",
    "banknote",
    "file-text",
    "file-down",
    "file-spreadsheet",
    "file",
    "folder-open",
    "clipboard-check",
    "clipboard-list",
    "book-open",
    "bookmark",
    "sticky-note",
    "list-checks",
    "list-ordered",
    "list-todo",
    "layers",
    "tag",
    "tags",
    "ticket",
    "hash",
    "braces",
    # Domäne Fahrschule & System
    "car",
    "graduation-cap",
    "award",
    "map-pin",
    "building-2",
    "gauge",
    "bar-chart-3",
    "git-branch",
    "cpu",
    "server",
    "database",
    "thermometer",
    "umbrella",
    "eye",
    "eye-off",
    # Theme
    "sun",
    "moon",
    "monitor",
]

INNER_RE = re.compile(r"<svg\b[^>]*>(.*?)</svg>", re.DOTALL | re.IGNORECASE)
COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)


def extract_inner(svg_text: str) -> str:
    svg_text = COMMENT_RE.sub("", svg_text)
    match = INNER_RE.search(svg_text)
    if not match:
        raise ValueError("Kein gültiges <svg>...</svg> gefunden")
    inner = match.group(1)
    inner = re.sub(r">\s+<", "><", inner.strip())
    inner = re.sub(r"\s{2,}", " ", inner)
    return inner


def main() -> int:
    if len(sys.argv) != 2:
        print("Verwendung: python3 scripts/build_icons.py <lucide-icons-dir>", file=sys.stderr)
        return 1

    src_dir = Path(sys.argv[1])
    if not src_dir.is_dir():
        print(f"Verzeichnis existiert nicht: {src_dir}", file=sys.stderr)
        return 1

    symbols: list[str] = []
    missing: list[str] = []
    seen: set[str] = set()

    for name in ICONS:
        if name in seen:
            continue
        seen.add(name)
        icon_path = src_dir / f"{name}.svg"
        if not icon_path.is_file():
            missing.append(name)
            continue
        inner = extract_inner(icon_path.read_text(encoding="utf-8"))
        symbols.append(f'<symbol id="icon-{name}" viewBox="0 0 24 24">{inner}</symbol>')

    if missing:
        print(f"WARNUNG: Fehlende Lucide-Icons: {', '.join(missing)}", file=sys.stderr)

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    sprite = (
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'fill="none" stroke="currentColor" stroke-width="1.75" '
        'stroke-linecap="round" stroke-linejoin="round" '
        'style="display:none">\n'
        + "\n".join(symbols)
        + "\n</svg>\n"
    )
    OUT_FILE.write_text(sprite, encoding="utf-8")
    size_kb = OUT_FILE.stat().st_size / 1024
    print(f"Generiert: {OUT_FILE} ({len(symbols)} Icons, {size_kb:.1f} KB)")
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
