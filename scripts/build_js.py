#!/usr/bin/env python3
"""Baut schalti_ui/static/schalti_ui/js/schalti.js aus assets/js/schalti.js.

Nutzt automatisch `esbuild --minify` (falls im PATH oder via `npx` verfügbar),
sonst einen konservativen Python-Kommentar-/Whitespace-Stripper als Fallback.
"""

from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "js" / "schalti.js"
OUT = ROOT / "schalti_ui" / "static" / "schalti_ui" / "js" / "schalti.js"


def strip_js(code: str) -> str:
    lines: list[str] = []
    in_block = False
    for raw in code.splitlines():
        line = raw
        if in_block:
            if "*/" in line:
                line = line.split("*/", 1)[1]
                in_block = False
            else:
                continue
        if "/*" in line and "*/" in line:
            line = re.sub(r"/\*.*?\*/", "", line)
        elif "/*" in line:
            line = line.split("/*", 1)[0]
            in_block = True
        stripped = line.strip()
        if not stripped or stripped.startswith("//"):
            continue
        lines.append(stripped)
    out = "\n".join(lines)
    out = re.sub(r"[ \t]+", " ", out)
    out = re.sub(r"\n(?=[}\)])", "", out)
    return out + "\n"


def build_with_esbuild() -> bool:
    esbuild = shutil.which("esbuild")
    cmd = (
        [esbuild, "--minify", "--target=es2022", str(SRC), f"--outfile={OUT}"]
        if esbuild
        else None
    )
    if cmd is None:
        npx = shutil.which("npx")
        if npx:
            cmd = [npx, "--no-install", "esbuild", "--minify", "--target=es2022", str(SRC), f"--outfile={OUT}"]
    if cmd is None:
        return False
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    return res.returncode == 0


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if build_with_esbuild():
        mode = "esbuild --minify"
    else:
        OUT.write_text(strip_js(SRC.read_text(encoding="utf-8")), encoding="utf-8")
        mode = "python fallback"
    b = OUT.stat().st_size
    print(f"Generiert ({mode}): {OUT} ({b} Bytes / {b / 1024:.2f} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
