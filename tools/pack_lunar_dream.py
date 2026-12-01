"""Pack « Lunar Dream » (collection Céleste) : écrit packs/lunar-dream.js, servi seulement après sa date de sortie.

Lancer : .venv/Scripts/python.exe tools/pack_lunar_dream.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, star, svg  # noqa: E402

GOLD = '<radialGradient id="mg" cx=".35" cy=".35" r=".8"><stop offset="0" stop-color="#fffbe0"/><stop offset=".6" stop-color="#ffe08a"/><stop offset="1" stop-color="#f5b942"/></radialGradient>'
SHOOT = "<style>@keyframes shoot{0%,78%{transform:translate(0,0);opacity:0}80%{opacity:1}92%{opacity:1}100%{transform:translate(-260px,110px);opacity:0}}</style>"


def moon(cx, cy, r, face=True, mid="m"):
    """Croissant doré (disque moins un disque décalé), avec un petit visage endormi."""
    cut = f'<mask id="{mid}"><circle cx="{cx}" cy="{cy}" r="{r}" fill="#fff"/><circle cx="{cx + r * .5:.1f}" cy="{cy - r * .32:.1f}" r="{r * .86:.1f}" fill="#000"/></mask>'
    body = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#mg)" mask="url(#{mid})"/>'
    rim = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#c98a1a" stroke-width="{r * .06:.1f}" mask="url(#{mid})"/>'
    eye = (f'<path d="M{cx - r * .62:.1f} {cy + r * .05:.1f}q{r * .14:.1f} {r * .14:.1f} {r * .28:.1f} 0" fill="none" stroke="#8a5a12" '
           f'stroke-width="{r * .07:.1f}" stroke-linecap="round"/><ellipse cx="{cx - r * .5:.1f}" cy="{cy + r * .3:.1f}" rx="{r * .12:.1f}" '
           f'ry="{r * .07:.1f}" fill="#ff9fb4" opacity=".8"/>') if face else ""
    return cut + body + rim + eye


def cloud(x, y, s, fill="#f4efff", edge="#c9b8ff"):
    return (f'<g transform="translate({x} {y}) scale({s})" fill="{fill}" stroke="{edge}" stroke-width="2.2">'
            '<path d="M-26 8a12 12 0 0 1 6-20a16 16 0 0 1 28-6a13 13 0 0 1 22 8a10 10 0 0 1-2 18Z"/></g>')


def sparkle(x, y, s, d):
    return star(x, y, s, "#fff6c9", d, 2.6)


# Décoration d'avatar : croissant endormi en haut à droite, étoile suspendue, nuage en bas à gauche
FRAME = ("<defs>" + GOLD + "</defs>"
         + f'<g {A("bob", 3.6)}>' + moon(84, 4, 30) + "</g>"
         + f'<g {A("sway", 3, "70px 30px", 0, "infinite alternate")}><path d="M70 30V50" stroke="#fff6c9" stroke-width="1.2" opacity=".8"/>'
         + '<path d="M70 46l2.6 5.4 5.9.9-4.3 4.1 1 5.9-5.2-2.8-5.2 2.8 1-5.9-4.3-4.1 5.9-.9Z" fill="#ffe08a" stroke="#c98a1a" stroke-width=".8"/></g>'
         + f'<g {A("drift", 6, None, 0, "infinite alternate")}>' + cloud(14, 104, 1.05) + cloud(-6, 88, .62, "#e9e2ff") + "</g>"
         + sparkle(-6, 30, 6, 0) + sparkle(16, -8, 4, .9) + sparkle(108, 70, 5, 1.6) + sparkle(54, -14, 3, 2.2))

# Cadre de profil : lune et nuages dans les coins, étoiles filantes douces sur la carte
CORNER = ("<defs>" + GOLD + "</defs>" + moon(30, 30, 20, mid="c") + cloud(62, 46, .9) + cloud(30, 58, .6, "#e9e2ff")
          + sparkle(70, 14, 5, 0) + sparkle(96, 30, 3, 1.1) + sparkle(8, 70, 3, 1.8))
BOTTOM = (cloud(30, 40, 1) + cloud(66, 46, .8, "#e9e2ff") + cloud(100, 38, 1.1)
          + sparkle(20, 12, 4, .3) + sparkle(84, 8, 5, 1.4))


def starfall(w, h, items):
    one = '<path d="M0-6Q0 0 6 0Q0 0 0 6Q0 0-6 0Q0 0 0-6Z" fill="#fff3c4"/>'
    return svg("".join(f'<g transform="translate({x} 0)"><g style="--h:{h + 30}px;animation:fall {t}s linear {-o}s infinite">'
                       f'<g transform="scale({s})">{one}</g></g></g>' for x, s, t, o in items), f"0 0 {w} {h}")


# Bandeau : ciel de nuit violet, grand croissant, nuages qui glissent, étoile filante
BANNER = ('<defs><linearGradient id="ns" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1033"/><stop offset=".6" stop-color="#2a1f5c"/>'
          '<stop offset="1" stop-color="#6a4a9e"/></linearGradient><radialGradient id="halo"><stop offset="0" stop-color="#fff2b8" stop-opacity=".55"/>'
          '<stop offset="1" stop-color="#fff2b8" stop-opacity="0"/></radialGradient>' + GOLD + "</defs>" + SHOOT
          + '<rect width="800" height="240" fill="url(#ns)"/>'
          + "".join(star(x, y, s, "#fff", i * .37, 2.8) for i, (x, y, s) in enumerate(
              ((40, 30, 3), (120, 70, 2), (190, 24, 2.5), (280, 56, 2), (350, 20, 3), (430, 64, 2), (480, 30, 2.5),
               (740, 40, 3), (770, 110, 2), (90, 120, 2), (250, 120, 1.6), (520, 110, 1.6))))
          + f'<circle {A("glow", 5)} cx="430" cy="84" r="96" fill="url(#halo)"/>'
          + f'<g {A("bob", 5)}>' + moon(430, 84, 44, mid="b") + "</g>"
          + '<g style="animation:shoot 7s ease-in 0s infinite"><path d="M330 30l60-26" stroke="#fff6c9" stroke-width="2.4" stroke-linecap="round" opacity=".9"/>'
          + '<circle cx="330" cy="30" r="3" fill="#fff"/></g>'
          + f'<g {A("drift", 9, None, 0, "infinite alternate")} opacity=".95">' + cloud(110, 200, 2.4) + cloud(300, 214, 2.1, "#e9e2ff") + "</g>"
          + f'<g {A("drift", 7, None, 2, "infinite alternate")} opacity=".9">' + cloud(520, 210, 2.4) + cloud(760, 196, 2, "#e9e2ff") + "</g>")

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    f'.av.fr-lu-croissant::before{{inset:-20%;border-radius:0;border:0;background:{svg(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
    '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 6px #fff1b499) drop-shadow(0 2px 4px #0007)}.fr-lu-croissant::after{content:none}',
    f'.pfr.pf-lu-nuit{{box-shadow:inset 0 0 0 2px #b9a4ffaa;background:{starfall(170, 420, ((30, .9, 10, 0), (100, .6, 12, 4), (150, 1, 11, 8)))} top left/170px 420px repeat-x}}'
    f'.pfr.pf-lu-nuit::before{{background:{svg(CORNER, "0 0 110 80")} top left/138px 100px no-repeat}}'
    f'.pfr.pf-lu-nuit::after{{background:{svg(BOTTOM, "0 0 130 70")} bottom right/130px 70px no-repeat}}',
    f'.pfx-lu-etoiles::before{{background:{starfall(170, 300, ((20, 1, 8, 0), (75, .7, 10, 3), (125, 1.2, 9, 6), (155, .8, 11, 2)))} 0 0/170px 300px repeat;'
    'animation:none;top:0;bottom:0}.pfx-lu-etoiles::after{display:none}',
    f'.banner.bn-lu-ciel{{background:{svg(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    '.nf-lu-astral{background:linear-gradient(90deg,#e0e7ff,#c4b5fd,#ffe08a,#e0e7ff);background-size:300% 100%;-webkit-background-clip:text;'
    'background-clip:text;color:transparent;animation:nf-shine 6s linear infinite}@media (prefers-reduced-motion:reduce){.nf-lu-astral{animation:none}}',
]
PACK = {
    "css": "\n".join(CSS),
    "labels": {"frame": [["lu-croissant", "Croissant de lune"]], "pframe": [["lu-nuit", "Nuit étoilée"]],
               "effect": [["lu-etoiles", "Pluie d'étoiles"]], "banner": [["lu-ciel", "Ciel de lune"]],
               "name": [["lu-astral", "Astral"]]},
    "packs": {"lunar-dream": ["Lunar Dream", "Croissant de lune, nuages lumineux et étoiles."]},
    "hero": {"celeste": ["bn-lu-ciel", "Toute l'année"]},
    "en": {"Croissant de lune": "Crescent moon", "Nuit étoilée": "Starry night", "Pluie d'étoiles": "Star shower",
           "Ciel de lune": "Moonlit sky", "Astral": "Astral",
           "Croissant de lune, nuages lumineux et étoiles.": "Crescent moon, glowing clouds and stars."},
}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "lunar-dream.js")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Généré par tools/pack_lunar_dream.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(PACK, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
