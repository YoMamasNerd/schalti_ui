from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATIC = ROOT / "schalti_ui" / "static" / "schalti_ui"


class TestAssets:
    def test_shoelace_removed(self):
        assert not (STATIC / "shoelace").exists()
        assert not (STATIC / "js" / "shoelace-bundle.js").exists()

    def test_css_layers_and_oklch_tokens(self):
        css = (STATIC / "css" / "schalti.css").read_text(encoding="utf-8")
        assert "@layer reset, tokens, base, layout, components, compat, utilities;" in css
        assert "color-scheme: light dark;" in css
        assert "light-dark(" in css
        assert "oklch(" in css
        assert "@view-transition" in css
        assert "color-mix(in oklch" not in css

    def test_compat_bootstrap_uses_layer_and_v2_tokens(self):
        compat = (STATIC / "css" / "compat-bootstrap.css").read_text(encoding="utf-8")
        assert "@layer compat" in compat
        assert "var(--ui-" in compat
        assert "color-mix(in oklch" not in compat

    def test_js_size_and_no_inner_html(self):
        js_path = STATIC / "js" / "schalti.js"
        assert js_path.exists()
        assert js_path.stat().st_size < 10 * 1024, f"schalti.js zu groß: {js_path.stat().st_size} Bytes"
        js_text = js_path.read_text(encoding="utf-8")
        assert "innerHTML" not in js_text
        assert "outerHTML" not in js_text

    def test_fonts_and_icon_sprite_present(self):
        fonts = STATIC / "fonts"
        assert (fonts / "inter-latin-wght-normal.woff2").is_file()
        assert (fonts / "inter-latin-ext-wght-normal.woff2").is_file()
        assert (fonts / "jetbrains-mono-latin-wght-normal.woff2").is_file()
        sprite = STATIC / "icons" / "lucide-sprite.svg"
        assert sprite.is_file()
        assert sprite.stat().st_size < 50 * 1024
        text = sprite.read_text(encoding="utf-8")
        assert text.count('<symbol id="icon-') >= 100
