"""Pack « Raies mantas de minuit » (collection mantas) : océan nocturne bleu nuit et or, mantas dorées, étoile tombée, sphère d'eau, vagues de lumière.
Écrit packs/midnight-mantas.js. Créations originales. Lancer : .venv/Scripts/python.exe tools/pack_midnight_mantas.py
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, star, svg  # noqa: E402

NIGHT, SEA, GOLD, PALE = "#07123a", "#2a6fb8", "#ffc94d", "#fff2c4"
KF2 = ("<style>@keyframes glide{0%,100%{transform:scale(1,1) translateY(0)}50%{transform:scale(.92,1) translateY(-3px)}}"
       "@keyframes lap{0%,100%{transform:translateX(0)}50%{transform:translateX(-14px)}}</style>")
DEFS = ('<defs><linearGradient id="mg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0b8"/><stop offset=".5" stop-color="#ffc94d"/><stop offset="1" stop-color="#d98a1c"/></linearGradient>'
        '<radialGradient id="sph" cx=".38" cy=".3" r=".85"><stop offset="0" stop-color="#e6f6ff"/><stop offset=".4" stop-color="#5fb4f0"/><stop offset="1" stop-color="#143c86"/></radialGradient>'
        '<clipPath id="sc"><circle r="12"/></clipPath></defs>' + KF2)


def manta(x, y, s=1, rot=0, d=0, glow=True):
    """Raie manta dorée vue de dessus : ailes en croissant, cornes de tête, queue fine, stries lumineuses."""
    body = "M-6 -4L6 -4C10 -4 12 -2 14 0C28 4 48 8 68 22C52 22 38 26 26 34C18 40 10 44 5 46L1 48L.5 90L-.5 90L-1 48L-5 46C-10 44 -18 40 -26 34C-38 26 -52 22 -68 22C-48 8 -28 4 -14 0C-12 -2 -10 -4 -6 -4Z"
    g = f'<g transform="translate({x} {y}) rotate({rot}) scale({s * .72})">'
    if glow:
        g += f'<path d="{body}" fill="none" stroke="{GOLD}" stroke-width="5" opacity=".3" stroke-linejoin="round" {A("glow", 3, delay=d)}/>'
    g += (f'<g {A("glide", 3.4, "0px 0px", d)}><path d="{body}" fill="url(#mg)" stroke="#8a5410" stroke-width="1.4" stroke-linejoin="round"/>'
          f'<path d="M0 -3C7 -3 11 4 11 20C10 32 7 40 4 44L0 46L-4 44C-7 40 -10 32 -11 20C-11 4 -7 -3 0 -3Z" fill="#fff6d0" opacity=".55"/>'
          f'<path d="M-6 -4C-11 -10 -12 -17 -8 -19C-6 -14 -4 -9 -2.5 -4ZM6 -4C11 -10 12 -17 8 -19C6 -14 4 -9 2.5 -4Z" fill="url(#mg)" stroke="#8a5410" stroke-width="1.2" stroke-linejoin="round"/>'
          f'<path d="M-16 3C-32 7 -48 13 -62 21M16 3C32 7 48 13 62 21M-14 12C-26 16 -36 20 -46 24M14 12C26 16 36 20 46 24M-13 22C-19 25 -24 28 -28 31M13 22C19 25 24 28 28 31" fill="none" stroke="#fff6d0" stroke-width="1.5" stroke-linecap="round" opacity=".9"/>'
          f'<circle cx="-7" cy="1" r="1.6" fill="#2a1a00"/><circle cx="7" cy="1" r="1.6" fill="#2a1a00"/></g></g>')
    return g


def fallen_star(x, y, s=1, rot=-30, d=0):
    """Étoile tombée du ciel : étoile à cinq branches dorée avec longue traînée."""
    pts = []
    for i in range(10):
        r = 9 if i % 2 == 0 else 4
        a = math.radians(-90 + i * 36)
        pts.append(f"{r * math.cos(a):.1f} {r * math.sin(a):.1f}")
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><path d="M-4 -6Q-2 -30 0 -52Q2 -30 4 -6Z" fill="{PALE}" opacity=".55"/>'
            f'<circle r="15" fill="{GOLD}" opacity=".35" {A("glow", 1.6, delay=d)}/>'
            f'<path d="M{"L".join(pts)}Z" fill="#fff6c8" stroke="{GOLD}" stroke-width="1.6" stroke-linejoin="round"/></g>')


def sphere(x, y, s=1, d=0):
    """Sphère d'eau flottante : bille bleue, vague dorée à l'intérieur, reflet."""
    return (f'<g transform="translate({x} {y}) scale({s})"><g {A("bob", 3, delay=d)}><circle r="17" fill="{SEA}" opacity=".3"/>'
            f'<circle r="12" fill="url(#sph)" stroke="#d6f0ff" stroke-width="1"/><g clip-path="url(#sc)"><g {A("lap", 2.4, delay=d)}>'
            f'<path d="M-24 2Q-18 -3 -12 2T0 2T12 2T24 2V14H-24Z" fill="#0d2d6e" opacity=".8"/><path d="M-24 2Q-18 -3 -12 2T0 2T12 2T24 2" fill="none" stroke="{GOLD}" stroke-width="1.2"/></g></g>'
            f'<path d="M-8 -6Q-6 -10 -2 -11" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>{star(5, -4, 2, PALE, d)}</g></g>')


def swell(w, y, amp, n, color=GOLD, sw=1.6, op=.8):
    seg = w / n
    d = f"M0 {y}" + "".join(f"Q{seg * (i + .5):.0f} {y + (-amp if i % 2 == 0 else amp)} {seg * (i + 1):.0f} {y}" for i in range(n))
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" opacity="{op}"/>'


def sky(w, h, n, seed=5):
    out, k = "", seed
    for i in range(n):
        k = (k * 53 + 17) % 211
        out += star((k * 37) % w, (k * 19 + i * 11) % h, 1.4 + (k % 3) * .6, "#fff", i * .37, 2.6 + k % 3)
    return out


# ── Décoration d'avatar : anneau de vagues d'or, deux mantas en orbite, étoile tombée et sphère d'eau
wring = "M" + "L".join(f"{50 + (57 + 2.6 * math.sin(14 * t / 60 * math.pi * 2 / 2)) * math.cos(math.radians(t * 6)):.1f} {50 + (57 + 2.6 * math.sin(14 * t / 60 * math.pi * 2 / 2)) * math.sin(math.radians(t * 6)):.1f}" for t in range(61)) + "Z"
FRAME = (DEFS + f'<g {A("spin", 40, "50px 50px", 0, "infinite reverse", "linear")}><path d="{wring}" fill="none" stroke="{GOLD}" stroke-width="5" opacity=".25"/>'
         f'<path d="{wring}" fill="none" stroke="{PALE}" stroke-width="1.5" stroke-linejoin="round"/></g>'
         + f'<g {A("spin", 22, "50px 50px", 0, "infinite", "linear")}>{manta(50, -14, .36, 90)}{manta(50, 114, .3, -90, 1)}</g>'
         + fallen_star(98, 6, .8, 40) + sphere(102, 98, .85) + star(-8, 84, 3.4, PALE, .5) + star(8, -10, 2.6, "#cfe6ff", 1.2))

# ── Cadre de profil : manta et étoiles en haut à gauche, étoile tombée et sphère en haut à droite, vagues de lumière en bas
LEFT = DEFS + manta(50, 30, .8, -15) + star(14, 12, 3, PALE, .2) + star(88, 20, 2.4, "#cfe6ff", .9) + star(70, 66, 2, PALE, 1.4)
RIGHT = DEFS + fallen_star(70, 24, 1.1, 38) + sphere(24, 52, 1.2) + star(100, 66, 2.6, PALE, .6) + star(12, 14, 2.2, "#cfe6ff", 1.1)
WAVES = DEFS + swell(120, 10, 4, 4, GOLD, 1.8, .8) + swell(120, 22, 4, 4, "#8fc4ff", 1.6, .55)

# ── Effet de profil : une étoile tombe dans l'eau, ondes lumineuses, une manta traverse en planant, puis reflets discrets
SCENE_KF = ("<style>@keyframes dive{0%{transform:translate(90px,-200px);opacity:0}15%{opacity:1}100%{transform:translate(0,0);opacity:1}}"
            "@keyframes splash{0%{transform:scale(.2);opacity:0}8%{opacity:.95}100%{transform:scale(1.9);opacity:0}}"
            "@keyframes flash{0%,100%{opacity:0}30%{opacity:.9}}"
            "@keyframes fly{0%{transform:translate(360px,10px);opacity:0}10%{opacity:1}90%{opacity:1}100%{transform:translate(-120px,60px);opacity:0}}"
            "@keyframes night{from{opacity:0}to{opacity:1}}"
            "@keyframes calm{0%,52%{opacity:1}100%{opacity:.3}}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
SCENE = (DEFS + SCENE_KF + '<defs><linearGradient id="nt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#07123a" stop-opacity=".55"/><stop offset="1" stop-color="#14326e" stop-opacity=".15"/></linearGradient></defs>'
         + '<g style="animation:calm 5.6s ease-out forwards">'
         + '<rect width="300" height="300" fill="url(#nt)" style="animation:night 1s ease-out both"/>' + sky(300, 130, 16)
         + '<g style="animation:dive 1s cubic-bezier(.5,0,.9,.6) .7s both">' + fallen_star(150, 160, 1.5, 25) + '</g>'
         + f'<ellipse cx="150" cy="170" rx="30" ry="8" fill="{PALE}" style="animation:flash 1s ease-out 1.65s both"/>'
         + "".join(f'<ellipse cx="150" cy="172" rx="40" ry="10" fill="none" stroke="{c}" stroke-width="{w}" style="transform-origin:150px 172px;animation:splash 2.2s ease-out {t}s both"/>'
                   for t, c, w in ((1.7, PALE, 2.6), (2.1, GOLD, 2), (2.6, "#8fc4ff", 1.6)))
         + '<g style="animation:fly 3.4s ease-in-out 2.5s both">' + manta(0, 150, 1.5, -80) + '</g>'
         + swell(300, 232, 4, 6, GOLD, 2, .8) + swell(300, 250, 4, 6, "#8fc4ff", 1.8, .6) + swell(300, 268, 3, 6, GOLD, 1.4, .5)
         + "</g>")

# ── Bandeau : ciel étoilé, étoile filante, mantas qui planent à différentes profondeurs, sphère d'eau, vagues dorées
BANNER_KF = ("<style>@keyframes cross{0%{transform:translateX(-160px)}100%{transform:translateX(960px)}}"
             "@keyframes cross2{0%{transform:translateX(960px)}100%{transform:translateX(-160px)}}"
             "@keyframes shoot{0%,60%{transform:translate(0,0);opacity:0}64%{opacity:1}100%{transform:translate(-260px,140px);opacity:0}}"
             "@keyframes shim{0%,100%{opacity:.3}50%{opacity:.9}}</style>")
BANNER = (DEFS + BANNER_KF + '<defs><linearGradient id="bn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050a28"/><stop offset=".45" stop-color="#0d2459"/><stop offset="1" stop-color="#143e86"/></linearGradient></defs>'
          + '<rect width="800" height="240" fill="url(#bn)"/>' + sky(800, 110, 40, 9)
          + '<g style="animation:shoot 7s linear infinite">' + fallen_star(640, 20, .8, 60) + '</g>'
          + f'<rect x="352" y="110" width="96" height="130" fill="{GOLD}" opacity=".12"/>'
          + '<g style="animation:cross 30s linear infinite" opacity=".7">' + manta(0, 190, .5, 90) + '</g>'
          + '<g style="animation:cross2 22s linear -8s infinite" opacity=".85">' + manta(0, 100, .6, -90, 1) + '</g>'
          + f'<g {A("bob", 5)}>' + manta(400, 118, 1.35, 0, 0.5) + '</g>'
          + sphere(640, 150, 2, .6) + sphere(160, 140, 1.5, 1.4)
          + "".join(f'<g style="animation:shim {2.4 + i * .5}s ease-in-out {-i * .6}s infinite">' + swell(800, 128 + i * 16, 4, 16, GOLD if i % 2 == 0 else "#8fc4ff", 1.6, .9) + '</g>' for i in range(7))
          + '<rect y="128" width="800" height="112" fill="#07123a" opacity=".18"/>')

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    f'.av.fr-rm-manta::before{{inset:-20%;border-radius:0;border:0;background:{svg(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
    '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 5px #ffc94d88) drop-shadow(0 2px 3px #0008)}.fr-rm-manta::after{content:none}',
    f'.pfr.pf-rm-maree{{box-shadow:inset 0 0 0 2px {GOLD}aa,inset 0 0 18px #2a6fb855;background:none}}'
    f'.pfr.pf-rm-maree::before{{background:{svg(LEFT, "0 0 100 90")} top 4px left 4px/100px 90px no-repeat,{svg(RIGHT, "0 0 110 80")} top 4px right 4px/110px 80px no-repeat}}'
    f'.pfr.pf-rm-maree::after{{background:{svg(WAVES, "0 0 120 32")} bottom left/120px 32px repeat-x;opacity:.55}}',
    f'.pfx-rm-etoile::before{{background:{svg(SCENE, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-rm-etoile::after{{display:none}}',
    f'.banner.bn-rm-nocturne{{background:{svg(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    f'.nf-rm-dore{{color:#fff1c4;text-shadow:0 0 4px {GOLD},0 0 12px {GOLD},0 0 22px #2a6fb8cc}}',
]
MANTA_CUR = ('<g transform="rotate(-20 14 14)"><path d="M14 6Q9 6 5 9Q1 12 -1 16Q6 15 10 17Q12 19 13 22L14 27L15 22Q16 19 18 17Q22 15 29 16Q27 12 23 9Q19 6 14 6Z" fill="#ffc94d" stroke="#8a5410" stroke-width="1.2" stroke-linejoin="round" transform="translate(0 -1)"/>'
             '<path d="M12 8Q8 12 4 15M16 8Q20 12 24 15" fill="none" stroke="#fff6d0" stroke-width=".9" stroke-linecap="round"/><circle cx="12" cy="9.5" r=".8" fill="#2a1a00"/><circle cx="16" cy="9.5" r=".8" fill="#2a1a00"/></g>')
STAR_SPR = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><defs><radialGradient id="g"><stop offset="0" stop-color="COL" stop-opacity=".7"/><stop offset="1" stop-color="COL" stop-opacity="0"/></radialGradient></defs>'
            '<circle cx="10" cy="10" r="10" fill="url(#g)"/><path d="M10 1L12.4 7.6 19 10 12.4 12.4 10 19 7.6 12.4 1 10 7.6 7.6Z" fill="#fff6c8" stroke="COL" stroke-width=".8" stroke-linejoin="round"/></svg>')
PACK = {
    "css": "\n".join(CSS),
    "curs": {"rm-manta": [MANTA_CUR, 14, 4]},
    "trails": {"rm-etoiles": {"sprites": [STAR_SPR.replace("COL", c) for c in (GOLD, "#8fc4ff", "#ffe08a")],
                              "size": [6, 12], "vx": [-.2, .2], "vy": [-.1, .2], "life": [450, 800]}},
    "labels": {"frame": [["rm-manta", "Manta dorée"]], "pframe": [["rm-maree", "Marée étoilée"]],
               "effect": [["rm-etoile", "Étoile tombée à la mer"]], "banner": [["rm-nocturne", "Océan de minuit"]],
               "name": [["rm-dore", "Or de minuit"]], "cur": [["rm-manta", "Raie manta"]], "trail": [["rm-etoiles", "Poussière d'étoiles"]]},
    "packs": {"midnight-mantas": ["Raies mantas de minuit", "Océan nocturne, mantas dorées, étoile tombée et vagues de lumière."]},
    "hero": {"mantas": ["bn-rm-nocturne", "Nouveau"]},
    "en": {"Manta dorée": "Golden manta", "Marée étoilée": "Starry tide", "Étoile tombée à la mer": "Star fallen into the sea", "Océan de minuit": "Midnight ocean",
           "Or de minuit": "Midnight gold", "Raie manta": "Manta ray", "Poussière d'étoiles": "Stardust", "Nouveau": "New",
           "Océan nocturne, mantas dorées, étoile tombée et vagues de lumière.": "Night ocean, golden manta rays, a fallen star and waves of light."},
}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "midnight-mantas.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Généré par tools/pack_midnight_mantas.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(PACK, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
