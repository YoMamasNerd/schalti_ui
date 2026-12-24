#!/usr/bin/env python3
"""Baut schalti_ui/static/schalti_ui/css/schalti.css deterministisch aus assets/css/*.css.

Zero-Node-Dependency Build: läuft mit reinem Python 3.11+ in CI und lokal.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "assets" / "css"
OUT_FILE = ROOT / "schalti_ui" / "static" / "schalti_ui" / "css" / "schalti.css"


def build() -> Path:
    parts = sorted(SRC_DIR.glob("*.css"))
    if not parts:
        raise RuntimeError(f"Keine CSS-Quelldateien in {SRC_DIR}")

    banner = (
        "/* Schalti UI v2.0.0 — generiert von scripts/build_css.py\n"
        " * Nicht direkt bearbeiten; Quellen liegen in assets/css/.\n"
        " */\n\n"
    )
    chunks = [banner]
    for path in parts:
        chunks.append(f"/* === {path.name} === */\n")
        chunks.append(path.read_text(encoding="utf-8").strip() + "\n\n")

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text("".join(chunks), encoding="utf-8")
    size_kb = OUT_FILE.stat().st_size / 1024
    print(f"Generiert: {OUT_FILE} ({len(parts)} Module, {size_kb:.1f} KB)")
    return OUT_FILE


if __name__ == "__main__":
    build()
