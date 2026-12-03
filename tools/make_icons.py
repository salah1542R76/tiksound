"""Logo TikWave (3 barres de son qui deviennent une vague) : génère favicon.svg, favicon.ico, les PNG et l'icône maskable.

Lancer depuis la racine du projet : .venv/Scripts/python.exe tools/make_icons.py
Rendu des PNG par Chromium (Playwright) ; CHROME_BIN peut pointer vers un Chrome installé.
"""
import base64, io, os, pathlib
from PIL import Image
from playwright.sync_api import sync_playwright

BG, LIGHT, DARK = "#0a0a0b", "#ececf0", "#7a7c87"


def mark(scale=1.0):
    """Le dessin seul, centré sur 512×512 ; scale < 1 pour la zone sûre des icônes maskable."""
    st = f'stroke="{LIGHT}" stroke-width="32" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    bars = "".join(f'<rect x="{x - 15}" y="{y}" width="30" height="{352 - y}" rx="15" fill="{c}"/>'
                   for x, y, c in ((112, 300, DARK), (160, 262, LIGHT), (208, 222, DARK)))
    wave = (f'<path d="M256 337 C256 240 296 162 360 162 C404 162 428 194 428 228 '
            f'C428 256 408 274 384 274 C364 274 350 260 350 242" {st}/>')
    # le dessin va de x 97 à 444 et de y 146 à 367 : on le recentre puis on l'agrandit un peu
    return f'<g transform="translate(256 256) scale({1.18 * scale}) translate(-270 -256)">{bars}{wave}</g>'


def svg(rounded=True, scale=1.0):
    rx = ' rx="112"' if rounded else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
            f'<rect width="512" height="512"{rx} fill="{BG}"/>{mark(scale)}</svg>')


def render(page, s, n):
    page.set_viewport_size({"width": n, "height": n})
    page.set_content(f'<html><body style="margin:0;background:transparent">'
                     f'<img src="data:image/svg+xml;base64,{base64.b64encode(s.encode()).decode()}" width="{n}" height="{n}" style="display:block"></body></html>')
    page.wait_for_load_state("load")
    return Image.open(io.BytesIO(page.screenshot(omit_background=True))).convert("RGBA")


def main():
    root = pathlib.Path(__file__).resolve().parent.parent
    (root / "favicon.svg").write_text(svg(), encoding="utf-8")
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.environ.get("CHROME_BIN") or None)
        p = b.new_page()
        for name, n in (("favicon-16.png", 16), ("favicon-32.png", 32), ("icon-192.png", 192), ("icon-512.png", 512)):
            render(p, svg(), n).save(root / name, optimize=True)
        render(p, svg(rounded=False), 180).convert("RGB").save(root / "apple-touch-icon.png", optimize=True)   # iOS veut une image opaque, il arrondit lui-même
        render(p, svg(rounded=False, scale=0.78), 512).convert("RGB").save(root / "icon-maskable-512.png", optimize=True)  # dessin dans la zone sûre (cercle de 80 %)
        ico = [render(p, svg(), n) for n in (16, 32, 48)]
        ico[2].save(root / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)], append_images=ico[:2])
        b.close()
    print("icônes écrites dans", root)


if __name__ == "__main__":
    main()
