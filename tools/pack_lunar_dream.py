"""Pack « Lunar Dream » v2 (collection Céleste) : gros croissant doré endormi, nuages ourlés, étoile tombée, sphère lunaire lumineuse.
Écrit packs/lunar-dream.js, servi seulement après sa date de sortie. Créations originales.
Lancer : .venv/Scripts/python.exe tools/pack_lunar_dream.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2kit_p4 import A, P, dd, hi, lg, mir, rg, sv as _sv, use, write  # noqa: E402
from decorations import star  # noqa: E402

OL = "#32245f"


def spoly(R, r, n=5, rot=-90):
    pts = []
    for i in range(2 * n):
        a = math.radians(rot + i * 180 / n)
        rr = R if i % 2 == 0 else r
        pts.append(f"{rr*math.cos(a):.1f} {rr*math.sin(a):.1f}")
    return "M" + "L".join(pts) + "Z"


def pol(a, r, cx=50, cy=50):
    t = math.radians(a)
    return cx + r * math.sin(t), cy - r * math.cos(t)


def cloud_body():
    cs = ((-22, 6, 8), (-10, -3, 12), (6, -4, 13), (20, 3, 10), (30, 8, 7))
    ring = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{OL}" stroke="{OL}" stroke-width="5"/>' for x, y, r in cs) + f'<rect x="-28" y="4" width="64" height="10" rx="5" fill="{OL}" stroke="{OL}" stroke-width="5"/>'
    fill = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#cg)"/>' for x, y, r in cs) + '<rect x="-28" y="4" width="64" height="10" rx="5" fill="url(#cg)"/>'
    return ring + fill + hi("M-14-8Q-8-14 0-12", "#fff", 2.4) + '<path d="M-24 12H32" stroke="#bda9f0" stroke-width="2" stroke-linecap="round" opacity=".7"/>'


def crescent(cx, cy, R, a0, a1, rin, face=True, mid=None):
    A_, B_ = pol(a0, R, cx, cy), pol(a1, R, cx, cy)
    d = f"M{A_[0]:.1f} {A_[1]:.1f}A{R} {R} 0 0 1 {B_[0]:.1f} {B_[1]:.1f}A{rin} {rin} 0 0 0 {A_[0]:.1f} {A_[1]:.1f}Z"
    half = math.radians((a1 - a0) / 2)
    th = R * (1 - math.cos(half)) - (rin - math.sqrt(rin ** 2 - (R * math.sin(half)) ** 2))
    m = (a0 + a1) / 2 if mid is None else mid
    fx, fy = pol(m, R - th * .5, cx, cy)
    sh = f'<path d="{d}" fill="none" stroke="#c9801f" stroke-width="5" opacity=".55" clip-path="none" transform="translate({-math.sin(math.radians(m))*0:.0f} 0)"/>'
    out = P(d, "url(#mg)", OL, 3.4)
    # ombre : bande plus sombre du côté intérieur, reflet blanc du côté extérieur
    ia, ib = pol(a0 + 8, rin - 3, cx, cy), pol(a1 - 8, rin - 3, cx, cy)
    out += hi(f"M{pol(a0+10, R-3.5, cx, cy)[0]:.1f} {pol(a0+10, R-3.5, cx, cy)[1]:.1f}A{R-3.5} {R-3.5} 0 0 1 {pol(a1-30, R-3.5, cx, cy)[0]:.1f} {pol(a1-30, R-3.5, cx, cy)[1]:.1f}", "#fffbe0", 2.6, .9)
    if face:
        rot = m - 90 + (180 if 90 < m % 360 < 270 else 0)
        out += (f'<g transform="translate({fx:.1f} {fy:.1f}) rotate({m if m<90 or m>270 else m-180})"><path d="M-7 -1Q-4 2.5 -1 -1" fill="none" stroke="#7a4a10" stroke-width="2" stroke-linecap="round"/>'
                '<path d="M3 -1Q6 2.5 9 -1" fill="none" stroke="#7a4a10" stroke-width="2" stroke-linecap="round"/><ellipse cx="-6" cy="4" rx="2.6" ry="1.6" fill="#ff8fa8" opacity=".85"/>'
                '<ellipse cx="8" cy="4" rx="2.6" ry="1.6" fill="#ff8fa8" opacity=".85"/><path d="M0 5Q1.5 6.5 3 5" fill="none" stroke="#7a4a10" stroke-width="1.4" stroke-linecap="round"/></g>')
    return out


DEFS = dd(lg("mg", "#fff6c2", "#ffd45c", "#e8982c", x2=.6, y2=1), lg("cg", "#ffffff", "#d8ccff"), lg("skg", "#0a0f33", "#2a1f66", "#8a5aa8", "#ff9fb4"),
          lg("stg", "#fff9c4", "#ffc94d"), lg("trg", "#ffffff", "#ffe6a0", x1=1, y1=0, x2=0, y2=0),
          rg("ob", "#ffffff", "#fff2bd", "#ffd25c", cx=.38, cy=.34, r=.8), rg("ha", ("#fff2b8", .75), ("#ffd9f2", .3), ("#ffd9f2", 0)),
          '<g id="cld">' + cloud_body() + "</g>", '<g id="stp">' + P(spoly(12, 6), "url(#stg)", "#8a4a10", 2.6) + hi("M-5-4L-1-8", "#fff", 2) + "</g>",
          '<g id="shs"><path d="M0 0L120 -60L120 -54Z" fill="url(#trg)" opacity=".9"/>' + P(spoly(10, 5), "url(#stg)", "#8a4a10", 2.4) + "</g>")
STYLE = ('@keyframes gone{0%,55%{opacity:1}100%{opacity:0}}@keyframes rise{from{transform:translateY(120px)}to{transform:none}}@keyframes calm{0%,62%{opacity:1}100%{opacity:.3}}'
         '@keyframes lightson{from{opacity:0}to{opacity:1}}@keyframes sho{0%{transform:translate(0,0);opacity:0}8%{opacity:1}100%{transform:translate(-340px,190px);opacity:0}}'
         '@keyframes drift{0%{transform:translateX(-10px)}100%{transform:translateX(10px)}}@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.05)}}'
         '@keyframes drop{from{transform:translateY(-30px) rotate(0);opacity:0}15%{opacity:1}to{transform:translateY(340px) rotate(300deg);opacity:0}}@keyframes spin{to{transform:rotate(360deg)}}')


def sv(inner, vb, extra=""):
    return _sv(inner, vb, DEFS, STYLE, extra)


def sparkle(x, y, s, d):
    return star(x, y, s, "#fff6c9", d, 2.6)


# ── Avatar : gros croissant doré endormi qui épouse le haut et le côté droit, étoile suspendue, nuage en bas à gauche, étoile tombée
FRAME = (f'<g {A("pulse", 5, "50px 50px")}>' + crescent(50, 50, 64, -48, 98, 92) + "</g>"
         + f'<g {A("sway", 3, "88px 40px", 0, "infinite alternate")}><path d="M88 40V52" stroke="#fff6c9" stroke-width="2"/>' + use("stp", 88, 60, .8) + "</g>"
         + f'<g {A("drift", 6, None, 0, "infinite alternate")}>' + use("cld", 12, 100, .8) + use("cld", -4, 84, .45) + "</g>"
         + use("stp", -8, 24, .6, -14) + sparkle(18, -8, 4, .9) + sparkle(112, 80, 4, 1.6) + sparkle(-12, 58, 3, 2.2))
FRAME_CSS = '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 6px #fff1b4aa) drop-shadow(0 3px 3px #1a1050aa)'

# ── Cadre de profil : cordon de nuages ourlés sur tout le tour, croissant-hamac avec étoile en haut, étoile tombée et nuage en bas à droite
TILE = ("".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{OL}" stroke="{OL}" stroke-width="5"/>' for x, y, r in ((7, 9, 7), (22, 10, 8.5)))
        + f'<rect x="-6" y="-6" width="102" height="14" fill="{OL}"/>'
        + "".join(f'<circle cx="{x+30*k}" cy="{y}" r="{r}" fill="url(#cg)"/>' for k in range(-1, 3) for x, y, r in ((7, 9, 7), (22, 10, 8.5))) + '<rect x="-6" y="-6" width="102" height="16" fill="url(#cg)"/>'
        + '<path d="M0 13H90" stroke="#bda9f0" stroke-width="1.6" opacity=".6"/>')


def border_svg():
    return "".join(f'<g transform="rotate({r} 45 45)">{TILE}</g>' for r in (0, 90, 180, 270)) + "".join(use("stp", x, y, .55, r) for x, y, r in ((12, 12, 0), (78, 12, 20), (12, 78, -20), (78, 78, 10)))


BORDER = sv(border_svg(), "0 0 90 90", 'width="90" height="90"')
TOPMOON = (f'<g {A("bob", 4)}>' + crescent(0, -14, 46, 105, 255, 85, mid=180) + "</g>" + f'<g {A("sway", 3, "0px -18px", 0, "infinite alternate")}><path d="M0 14V26" stroke="#fff6c9" stroke-width="2"/>' + use("stp", 0, 34, 1) + "</g>"
           + use("cld", -52, 14, .7) + use("cld", 52, 12, .7) + sparkle(-30, -40, 4, .2) + sparkle(30, -42, 3.4, 1.2))
BOTTOM = (f'<g {A("drift", 5, None, 0, "infinite alternate")}>' + use("cld", 30, 60, 1.1) + "</g>" + f'<g {A("bob", 3)}><g transform="translate(78 12) rotate(-35)"><path d="M0 0L-46 0" stroke="#fff3b0" stroke-width="4" stroke-linecap="round" opacity=".85" transform="translate(-6 0)"/>' + use("stp", 0, 0, 1.4) + "</g></g>" + sparkle(10, 20, 4, .5))


# ── Effet de profil : la nuit tombe, un croissant monte, une pluie d'étoiles filantes traverse, puis ciel calme et discret
def shooters():
    out = ""
    for i, (x, y, d, s) in enumerate(((330, 20, .6, 1), (360, 90, 1.0, .8), (290, 150, 1.4, 1.1), (340, 50, 1.8, .7), (330, 130, 2.2, .9), (310, 10, 2.6, 1))):
        out += f'<g transform="translate({x} {y}) scale({s*-1} {s})"><g style="animation:sho 1.7s ease-in {d}s both"><g transform="scale(-1 1)">' + use("shs") + "</g></g></g>"
    return out


SCENE = ('<g style="animation:gone 4.2s ease-out forwards">'
         '<rect width="300" height="300" fill="url(#skg)" opacity=".5" style="animation:lightson 1.4s ease-out both"/>'
         + "".join(star(x, y, s, "#fff", i * .3, 2.6) for i, (x, y, s) in enumerate(((30, 40, 4), (90, 20, 3), (150, 60, 4), (210, 30, 3), (260, 80, 4), (60, 110, 3), (120, 130, 3), (230, 150, 3.4))))
         + '<g style="animation:rise 2s cubic-bezier(.2,.8,.2,1) both"><g transform="translate(210 70)"><g style="animation:pulse 5s ease-in-out infinite">' + crescent(0, 0, 50, -60, 120, 90) + "</g></g></g>"
         + '<g style="animation:drift 7s ease-in-out infinite alternate">' + use("cld", 50, 270, 1.8) + use("cld", 230, 285, 2) + "</g></g>"
         + shooters()
         + '<g opacity=".3">' + "".join(f'<g style="animation:drop {6+i%3}s linear -{i*1.3}s infinite"><g transform="translate({215+i*14} 0)">' + use("stp", 0, 0, .5 + i % 3 * .2, i * 20) + "</g></g>" for i in range(6)) + "</g>"
         + '<g style="animation:calm 4.2s ease-out forwards"><g transform="translate(262 34)">' + crescent(0, 0, 24, -60, 120, 40, False) + "</g>" + sparkle(220, 24, 3, 0) + sparkle(286, 80, 3, 1) + "</g>")

# ── Bandeau : ciel de nuit, grande sphère lunaire lumineuse au centre, anneau et croissants, nuages ourlés, étoile filante
BANNER = ('<rect width="800" height="240" fill="url(#skg)"/>'
          + "".join(star(x, y, s, "#fff", i * .37, 2.8) for i, (x, y, s) in enumerate(((40, 30, 3), (120, 70, 2), (190, 24, 2.5), (280, 56, 2), (350, 20, 3), (480, 30, 2.5), (740, 40, 3), (770, 110, 2), (90, 120, 2), (250, 120, 1.6), (560, 24, 2.4), (650, 80, 2))))
          + f'<g {A("glow", 5)}><circle cx="400" cy="100" r="140" fill="url(#ha)"/></g>'
          + f'<g {A("bob", 6)}><circle cx="400" cy="100" r="62" fill="url(#ob)" stroke="{OL}" stroke-width="4"/>'
          + '<circle cx="380" cy="86" r="11" fill="#f2c25a" opacity=".7"/><circle cx="420" cy="116" r="8" fill="#f2c25a" opacity=".7"/><circle cx="412" cy="78" r="5" fill="#f2c25a" opacity=".7"/>'
          + hi("M356 70Q368 52 388 46", "#fff", 4, .9)
          + '</g>'
          + use("stp", 520, 70, 1.3, 14) + f'<g {A("bob", 5, delay=1)}>' + crescent(110, 80, 46, -60, 120, 85) + "</g>" + f'<g {A("bob", 5, delay=2)}>' + crescent(700, 70, 30, -60, 120, 55, False) + "</g>"
          + f'<g {A("drift", 9, None, 0, "infinite alternate")}>' + use("cld", 130, 214, 2.4) + use("cld", 330, 228, 2.2) + use("cld", 530, 222, 2.5) + use("cld", 740, 216, 2.2) + "</g>")

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    f'.av.fr-lu-croissant::before{{inset:-20%;border-radius:0;border:0;background:{sv(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;{FRAME_CSS}}}.fr-lu-croissant::after{{content:none}}',
    '.pfr.pf-lu-nuit{background:none;box-shadow:inset 0 0 26px #b9a4ff22}'
    f'.pfr.pf-lu-nuit::before{{background:{sv(TOPMOON, "-70 -62 140 110")} 50% 0/180px 141px no-repeat;filter:drop-shadow(0 0 6px #fff1b4aa) drop-shadow(0 3px 3px #1a1050aa)}}'
    f'.pfr.pf-lu-nuit::after{{border:15px solid transparent;border-image:{BORDER} 30/15px round;'
    f'background:{sv(BOTTOM, "-20 -20 120 100")} bottom -6px right -6px/130px 108px no-repeat;filter:drop-shadow(0 0 4px #b9a4ff88)}}',
    f'.pfx-lu-etoiles::before{{background:{sv(SCENE, "0 0 300 300", "preserveAspectRatio=\'xMidYMax slice\'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-lu-etoiles::after{{display:none}}',
    f'.banner.bn-lu-ciel{{background:{sv(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    '.nf-lu-astral{color:#fff3c4;text-shadow:0 0 3px #ffd45c,0 0 10px #b9a4ff,0 0 22px #b9a4ffaa;animation:lu-glow 5s ease-in-out infinite}'
    '@keyframes lu-glow{0%,100%{filter:none}50%{filter:brightness(1.2)}}@media (prefers-reduced-motion:reduce){.nf-lu-astral{animation:none}}',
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
    write(PACK, "lunar-dream")
