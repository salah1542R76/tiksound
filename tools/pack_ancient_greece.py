"""Pack « Grèce antique » v3 : couronne de lauriers en or ciselé (reflets qui courent), drapé de lin blanc retenu par des fibules d'or,
rameaux d'olivier, chapiteau ionique, amphore ; orage de l'Olympe ; temple sur la colline au couchant sur la mer Égée.
Écrit packs/ancient-greece.js. Créations originales. Ne touche pas au thème d'appli « grece » (index.html, theme-shop.css).
Lancer : .venv/Scripts/python.exe tools/pack_ancient_greece.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_d import (FX_STYLE, an, blur, cloud, dd, f1, lg, line, mass, raw_svg, rg, spark, sv, twinkle, use, write)  # noqa: E402

GOL = "#6b4310"
LEAF = "M0 0C4 -3.6 11 -3.8 16 0C11 3.8 4 3.6 0 0Z"
OLV = "M0 0C5 -2.4 13 -2.6 19 0C13 2.6 5 2.4 0 0Z"

DEFS = dd(
    lg("au", "#fff6c8", "#ffd45a", "#d89a22", "#8a5a12", x1=0, y1=0, x2=.4, y2=1),
    lg("au2", "#ffe9a0", "#c98a1c", "#6b4310"),
    lg("ol", "#c9d6a0", "#8aa05a", "#4f6a2c"), lg("olb", "#9aa88a", "#5a6c48"),
    rg("olv", "#7a5a8a", "#3a2240", "#1a0e22", cx=.35, cy=.35, r=.7),
    lg("lin", "#ffffff", "#f3ece0", "#d8ccb4", "#b8a888"),
    lg("mar", "#fffdf6", "#efe6d2", "#cbbd9c"),
    lg("amp", "#e48a4a", "#b85a26", "#7a3612", x1=0, y1=0, x2=1, y2=0),
    lg("sto", "#4a5468", "#262c3c", "#141824"), lg("stl", "#9fb4d8", "#5a6a8c"),
    lg("vei", ("#0e1424", .75), ("#0e1424", .3), ("#0e1424", 0), x1=1, y1=0, x2=.1, y2=.9),
    lg("bolt", "#ffffff", "#fff4b8", "#ffd45a"),
    lg("sky", "#2b1e4e", "#7a3a6a", "#e2725a", "#ffc070", "#ffe3a0"),
    lg("sea", "#e9906a", "#5a4a7a", "#1e2448"),
    lg("hill", "#5a3a3a", "#2a1a24"), lg("isl", "#9a5a6a", "#6a3a5a"),
    lg("tmp", "#ffe9c0", "#f0b878", "#b87850"),
    rg("sun", "#fffbe6", ("#ffd27a", .8), ("#ff9a4a", 0)),
    rg("ray", ("#fff0b8", .6), ("#fff0b8", 0)),
    blur("b1", 1.2), blur("b3", 3), blur("b8", 8),
    # feuille de laurier en or : dégradé, nervure, reflet qui scintille
    '<g id="lf"><path d="' + LEAF + '" fill="url(#au)" stroke="' + GOL + '" stroke-width=".55"/><path d="M1 0H14" stroke="#8a5a12" stroke-width=".45" opacity=".7"/>'
    '<path d="M3 -1.4C7 -2.8 10 -2.8 13 -1.4" stroke="#fffbe8" stroke-width=".7" fill="none" stroke-linecap="round" opacity=".8"/></g>',
    '<g id="ov"><path d="' + OLV + '" fill="url(#ol)" stroke="#3a4a22" stroke-width=".45"/><path d="M1 0H17" stroke="#3a4a22" stroke-width=".35" opacity=".6"/>'
    '<path d="M3 -.9C8 -1.8 12 -1.8 16 -.8" stroke="#eef4d8" stroke-width=".55" fill="none" opacity=".6"/></g>',
    '<g id="ovb"><path d="' + OLV + '" fill="url(#olb)"/></g>',
    '<g id="ob"><ellipse rx="3.4" ry="4.4" fill="url(#olv)" stroke="#12081a" stroke-width=".4"/><ellipse cx="-1" cy="-1.6" rx=".9" ry="1.3" fill="#fff" opacity=".55"/></g>',
    # fibule d'or (broche ronde avec pierre bleue)
    '<g id="fb"><circle r="8" fill="url(#au)" stroke="' + GOL + '" stroke-width=".8"/><circle r="5.2" fill="none" stroke="#8a5a12" stroke-width=".7"/>'
    '<circle r="3" fill="#2a6ab8" stroke="#0a2a5a" stroke-width=".5"/><circle cx="-1" cy="-1" r="1" fill="#cfe6ff"/>'
    '<path d="M-6 -3A7 7 0 0 1 -2 -6.6" stroke="#fffbe8" fill="none" stroke-width="1" stroke-linecap="round"/></g>',
    # éclair
    '<g id="bt"><path d="M0 0L-10 34L-2 32L-12 70L14 22L4 25L14 0Z" fill="url(#bolt)" stroke="#ffd45a" stroke-width=".8" stroke-linejoin="round"/></g>',
)
STYLE = FX_STYLE + ("@keyframes glint{0%,70%,100%{opacity:0}80%{opacity:1}}"
                    "@keyframes roll{from{transform:translateX(160px);opacity:0}to{transform:none;opacity:1}}"
                    "@keyframes flash{0%,100%{opacity:0}10%{opacity:1}20%{opacity:.2}30%{opacity:.9}60%{opacity:0}}"
                    "@keyframes fl{0%{transform:translate(0,0) rotate(0);opacity:0}15%{opacity:1}100%{transform:translate(-60px,120px) rotate(300deg);opacity:0}}"
                    "@keyframes rayr{from{opacity:0;transform:rotate(-6deg)}50%{opacity:.7}to{opacity:0;transform:rotate(6deg)}}")


def S(inner, vb, extra=""):
    return sv(inner, vb, DEFS, STYLE, extra)


def laurel(cx, cy, R, a0, a1, n, s0, s1, lid="lf", glint=True):
    """Rameau le long d'un arc (a0 → a1, degrés) : tige fine et feuilles alternées qui rapetissent vers la pointe, reflets qui courent."""
    out, stem = "", []
    for i in range(n + 1):
        t = i / n
        a = math.radians(a0 + (a1 - a0) * t)
        stem.append((cx + R * math.cos(a), cy + R * math.sin(a)))
    out += line("M" + "L".join(f"{f1(x)} {f1(y)}" for x, y in stem), "#8a5a12", 1.1)
    sgn = 1 if a1 > a0 else -1
    for i in range(n):
        t = i / n
        x, y = stem[i]
        a = a0 + (a1 - a0) * t
        sc = s0 + (s1 - s0) * t
        tan = a + 90 * sgn
        for side in (-1, 1):
            rot = tan + side * 40
            out += use(lid, x, y, sc * (1 if side > 0 else .9), rot)
            if glint and lid == "lf":
                out += (f'<g transform="translate({f1(x)} {f1(y)}) rotate({f1(rot)}) scale({sc:.2f})">'
                        f'<path d="M3 -1.4C7 -2.8 10 -2.8 13 -1.4" stroke="#fff" stroke-width="1.4" fill="none" stroke-linecap="round" '
                        f'style="opacity:0;animation:glint 3.2s linear {f1(t * 1.2 + (side > 0) * .2)}s infinite"/></g>')
    x, y = stem[-1]
    out += use(lid, x, y, s1 * 1.1, a1 + 90 * sgn)
    return out


def olive_sprig(x, y, rot, s, n=5, berries=2):
    g = f'<g transform="translate({f1(x)} {f1(y)}) rotate({rot}) scale({s:.2f})">' + line(f"M0 0L{n * 8} 0", "#5a4a2a", 1)
    for i in range(n):
        g += use("ov", i * 8 + 3, 0, .9 - i * .06, -32 if i % 2 else 34)
    for k in range(berries):
        g += use("ob", 10 + k * 13, 5 + k % 2 * 2, .9)
    return g + use("ov", n * 8, 0, .8, 0) + "</g>"


# ── Avatar : couronne de lauriers d'or posée sur le haut de la tête, ouverte devant, reflets qui courent sur les feuilles
FRAME = (laurel(50, 50, 57, 200, 266, 7, 1, .55) + laurel(50, 50, 57, 340, 274, 7, 1, .55)
         + use("fb", 50, -6, .55) + twinkle(14, -6, 3, "#fff6c8", 2.6) + twinkle(94, -4, 2.4, "#fff6c8", 3, 1.2) + twinkle(112, 30, 2, "#fff", 2.2, .6))
FRAME_CSS = "-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px #ffd45a77) drop-shadow(0 2px 2px #3a2208aa)"


# ── Cadre de profil : drapé de lin retenu par trois fibules d'or, rameaux d'olivier et de laurier, chapiteau ionique en coin
def swag(x0, x1, y, sag):
    xm = (x0 + x1) / 2
    d = f"M{x0} {y}Q{f1(xm)} {f1(y + sag * 2)} {x1} {y}L{x1} {y - 10}Q{f1(xm)} {f1(y + sag * 1.05)} {x0} {y - 10}Z"
    g = f'<path d="{d}" fill="url(#lin)" stroke="#9a8a6a" stroke-width=".7"/>'
    for k in range(1, 5):
        t = k / 5
        g += line(f"M{f1(x0 + (x1 - x0) * t * .5)} {f1(y - 3)}Q{f1(xm)} {f1(y + sag * (1.3 + t * .6))} {f1(x1 - (x1 - x0) * t * .5)} {f1(y - 3)}", "#a8987a", .8, .5)
    g += line(f"M{x0} {y}Q{f1(xm)} {f1(y + sag * 2)} {x1} {y}", "url(#au2)", 2.4)
    g += line(f"M{x0} {f1(y - 4)}Q{f1(xm)} {f1(y + sag * 1.25 - 2)} {x1} {f1(y - 4)}", "#fff", 1.2, .8)
    return g


def ionic(x, y, s):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            '<path d="M-40 -6H40V4H-40Z" fill="url(#mar)" stroke="#8a7a5a" stroke-width=".8"/>'
            '<path d="M-34 4C-50 4 -50 26 -34 26C-24 26 -24 12 -32 12C-37 12 -37 19 -33 19" fill="url(#mar)" stroke="#8a7a5a" stroke-width="1"/>'
            '<path d="M34 4C50 4 50 26 34 26C24 26 24 12 32 12C37 12 37 19 33 19" fill="url(#mar)" stroke="#8a7a5a" stroke-width="1"/>'
            '<path d="M-26 4H26V12H-26Z" fill="url(#mar)" stroke="#8a7a5a" stroke-width=".8"/>'
            + "".join(f'<ellipse cx="{x_}" cy="8" rx="2.4" ry="3" fill="#d8ccb0"/>' for x_ in (-16, -8, 0, 8, 16))
            + '<path d="M-22 12H22V60H-22Z" fill="url(#mar)" stroke="#8a7a5a" stroke-width=".8"/>'
            + "".join(f'<path d="M{x_} 14V60" stroke="#b8aa88" stroke-width="1.4"/>' for x_ in (-14, -7, 0, 7, 14)) + "</g>")


def top_svg():
    g = '<path d="M0 0H560V40Q420 70 280 50T0 46Z" fill="#1a1206" opacity=".5" filter="url(#b3)"/>'
    g += '<g opacity=".55" filter="url(#b1)">' + swag(-60, 160, 10, 26) + swag(400, 620, 10, 26) + "</g>"
    g += '<g opacity=".75" filter="url(#b1)">' + olive_sprig(110, 6, 18, 1.5, 6, 1) + olive_sprig(450, 4, 162, 1.4, 6, 1) + "</g>"
    g += swag(30, 280, 20, 34) + swag(280, 540, 20, 30)
    g += laurel(155, 168, 150, 236, 290, 9, 1.35, .7) + laurel(405, 176, 156, 304, 250, 9, 1.3, .65)
    g += f'<g {an("sway", 5, 0, "280px 20px", "infinite alternate")}>' + olive_sprig(280, 22, 100, 1.6, 6, 3) + "</g>"
    g += f'<g {an("sway", 6, -2, "30px 20px", "infinite alternate")}>' + olive_sprig(30, 20, 70, 1.4, 6, 2) + "</g>"
    g += f'<g {an("sway", 5.5, -1, "540px 20px", "infinite alternate")}>' + olive_sprig(540, 20, 112, 1.4, 6, 2) + "</g>"
    g += olive_sprig(296, 16, -14, 1.3, 5, 1) + olive_sprig(262, 16, -168, 1.2, 5, 1) + olive_sprig(54, 14, -6, 1.1, 5, 1) + olive_sprig(516, 12, -176, 1.1, 5, 1)
    g += ionic(-2, 22, 1.15)
    g += use("fb", 30, 20, 1.3) + use("fb", 280, 20, 1.6) + use("fb", 540, 20, 1.3)
    g += "".join(twinkle(x, y, s, "#fff6c8", 2.4 + i % 3 * .5, i * .5) for i, (x, y, s) in enumerate(((160, 74, 2.8), (318, 86, 3), (420, 72, 2.6), (510, 84, 2.2), (220, 60, 2))))
    return g


def side_svg():
    g = line("M20 0C14 26 26 52 18 84S22 130 20 160", "#5a4a2a", 1.1)
    for k, (y, rot, s) in enumerate(((14, 30, 1), (30, 150, .95), (48, 40, .85), (66, 140, .8), (86, 30, .7), (104, 150, .6), (126, 40, .5), (146, 150, .4))):
        x = 20 + 3 * math.sin(k * 1.4)
        g += use("ov", x, y, s * 1.2, rot)
    g += use("ob", 24, 40, .9) + use("ob", 16, 94, .7)
    return f'<g {an("sway", 4.4, 0, "20px 0px", "infinite alternate")}>{g}</g>'


def bottom_svg():
    a = ('<g transform="translate(60 36)"><path d="M-6 -30H6V-26C6 -22 16 -18 16 0C16 18 8 26 0 28C-8 26 -16 18 -16 0C-16 -18 -6 -22 -6 -26Z" fill="url(#amp)" stroke="#4a1e08" stroke-width=".9"/>'
         '<path d="M-6 -24C-16 -24 -16 -12 -12 -10M6 -24C16 -24 16 -12 12 -10" fill="none" stroke="#4a1e08" stroke-width="1.8"/>'
         '<path d="M-15 -4H15V6H-15Z" fill="#1a0e08" opacity=".85"/>'
         '<path d="M-13 1H-9V-2H-5V4H-1V-2H3V4H7V-2H11V1" fill="none" stroke="#e48a4a" stroke-width=".8"/>'
         '<path d="M-10 -16C-12 -6 -12 10 -8 18" stroke="#ffc08a" stroke-width="1.4" fill="none" opacity=".6" stroke-linecap="round"/>'
         '<rect x="-8" y="27" width="16" height="3" fill="#7a3612"/></g>')
    return olive_sprig(14, 62, -20, 1, 4, 2) + a + twinkle(86, 16, 2.6, "#fff6c8", 2.8)


# ── Effet de profil : nuages d'orage qui roulent sur le haut droit, trois éclairs qui frappent avec un flash,
#    puis l'or perce (rayons) et des feuilles de laurier volent ; reste un petit éclair discret
def scene():
    g = '<g style="animation:gone 4.6s ease-in forwards">'
    g += '<rect width="300" height="300" fill="url(#vei)" style="animation:inn 1s ease-out both"/>'
    g += ('<g transform="translate(230 70)"><g style="opacity:0;animation:rayr 2.6s ease-out 2.2s both">' + "".join(
        f'<path d="M0 0L{f1(150 * math.cos(math.radians(a - 5)))} {f1(150 * math.sin(math.radians(a - 5)))}L{f1(150 * math.cos(math.radians(a + 5)))} {f1(150 * math.sin(math.radians(a + 5)))}Z" fill="url(#ray)"/>'
        for a in range(60, 200, 20)) + "</g></g>")
    for k, (x, y, dl, s) in enumerate(((210, 60, 1.0, 1.1), (262, 80, 1.5, .8), (160, 50, 2.0, .7))):
        g += (f'<g transform="translate({x} {y}) scale({s})"><g style="opacity:0;animation:flash .7s linear {f1(dl)}s both">'
              f'<circle cy="30" r="40" fill="#cfe0ff" opacity=".35" filter="url(#b8)"/>' + use("bt") + "</g></g>")
    g += '<rect width="300" height="160" fill="#eaf2ff" style="opacity:0;animation:flash .5s linear 1s both" opacity=".25"/>'
    g += '<g style="animation:roll 1.2s cubic-bezier(.2,.8,.2,1) both">' + cloud(mass(110, 320, 22, 18, 40, 7, 3), "url(#sto)", "url(#stl)", "#0a0c14", 2.2) + "</g>"
    g += '<g style="animation:roll 1s cubic-bezier(.2,.8,.2,1) .2s both">' + cloud(mass(170, 330, 54, 12, 26, 8), "url(#sto)", "url(#stl)", "#0a0c14", 2) + "</g>"
    g += "".join(f'<g transform="translate({x} {y})"><g style="opacity:0;animation:fl 2s ease-in {f1(dl)}s both">' + use("lf", 0, 0, 1.2, k * 50) + "</g></g>"
                 for k, (x, y, dl) in enumerate(((250, 90, 2.4), (200, 70, 2.6), (280, 120, 2.8), (180, 110, 3), (230, 60, 3.1), (290, 80, 2.5))))
    g += "</g>"
    g += ('<g style="opacity:0;animation:calm 5s ease-out forwards"><g opacity=".3">' + f'<g {an("bob", 5)}>' + use("bt", 272, 22, .45) + "</g>"
          + twinkle(250, 24, 2.2, "#fff6c8", 3) + "</g></g>")
    return g


# ── Bandeau : coucher de soleil sur la mer Égée, îles lointaines, temple sur la colline au centre, oliviers et cyprès devant
def temple(x, y, s):
    g = f'<g transform="translate({x} {y}) scale({s})">'
    g += '<path d="M-70 0H70V6H-70ZM-64 -6H64V0H-64Z" fill="url(#tmp)" stroke="#7a4a3a" stroke-width=".6"/>'
    for i in range(8):
        cx = -56 + i * 16
        g += f'<rect x="{cx - 3.6}" y="-46" width="7.2" height="40" fill="url(#tmp)"/><path d="M{cx - 1.5} -46V-6" stroke="#c88a5a" stroke-width="1" opacity=".6"/>'
    g += '<path d="M-66 -46H66V-54H-66Z" fill="url(#tmp)" stroke="#7a4a3a" stroke-width=".6"/><path d="M-68 -54H68L0 -76Z" fill="url(#tmp)" stroke="#7a4a3a" stroke-width=".6"/>'
    g += '<path d="M-52 -57H52L0 -72Z" fill="#c88a5a" opacity=".45"/></g>'
    return g


def cypress(x, y, h):
    return f'<path d="M{x} {y}C{x - h * .14} {y - h * .4} {x - h * .08} {y - h * .8} {x} {y - h}C{x + h * .08} {y - h * .8} {x + h * .14} {y - h * .4} {x} {y}Z" fill="#1a1a1e"/>'


def olive_tree(x, y, s):
    g = f'<g transform="translate({x} {y}) scale({s})"><path d="M0 0C-2 -10 4 -18 -2 -30M0 -18C6 -24 10 -26 14 -34" stroke="#1e1610" stroke-width="4" fill="none" stroke-linecap="round"/>'
    g += cloud([(-14, -36, 12), (0, -44, 15), (16, -38, 12), (6, -30, 10), (-6, -28, 9)], "#2a2a22", "#6a5a3a", None, 1.2) + "</g>"
    return g


def banner():
    g = '<rect width="800" height="240" fill="url(#sky)"/>'
    g += f'<circle cx="400" cy="150" r="120" fill="url(#sun)" {an("glow", 6)}/><circle cx="400" cy="150" r="30" fill="#fff6dc"/>'
    g += '<g opacity=".55" filter="url(#b3)">' + cloud([(120, 60, 18), (150, 54, 22), (186, 60, 16), (600, 44, 16), (630, 38, 20), (664, 46, 14)], "#e8a0a0", "#ffe0b8", None, 1.4) + "</g>"
    g += '<path d="M0 160L60 150L110 156L170 146L230 160Z" fill="url(#isl)" opacity=".8"/><path d="M560 160L620 144L680 152L740 142L800 156V160Z" fill="url(#isl)" opacity=".8"/>'
    g += '<rect y="160" width="800" height="80" fill="url(#sea)"/>'
    g += "".join(f'<path d="M{400 - w} {y}H{400 + w}" stroke="#ffe9b8" stroke-width="1.6" stroke-linecap="round" {an("glow", 2 + i * .4, -i * .3)}/>'
                 for i, (w, y) in enumerate(((50, 168), (40, 178), (64, 190), (30, 202), (54, 214), (20, 226))))
    g += '<path d="M240 240C280 196 330 170 400 166S540 200 580 240Z" fill="url(#hill)"/>'
    g += temple(400, 168, 1.05)
    g += cypress(330, 200, 70) + cypress(470, 206, 60) + cypress(486, 210, 44)
    g += '<path d="M0 240V214C60 200 120 210 180 222S260 240 260 240ZM800 240V210C740 198 680 206 620 220S560 240 560 240Z" fill="#1a1216"/>'
    g += olive_tree(80, 220, 1.4) + olive_tree(170, 230, 1) + olive_tree(720, 216, 1.5) + olive_tree(640, 230, .9) + cypress(30, 230, 90) + cypress(770, 226, 96)
    g += "".join(f'<g transform="translate({x} {y})"><g {an("drift", 6 + i, -i, None, "infinite alternate")}><path d="M-5 0Q-2.5 -3 0 0Q2.5 -3 5 0" fill="none" stroke="#2a1a2a" stroke-width="1"/></g></g>'
                 for i, (x, y) in enumerate(((300, 80), (316, 90), (520, 70))))
    return g


def cursor():
    """Trident d'or clair, pointe centrale en haut à gauche au hotspot."""
    return '<defs><linearGradient id="grs" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#a8660a"/><stop offset="0.35" stop-color="#ffcf3a"/><stop offset="0.7" stop-color="#fff6c8"/><stop offset="1" stop-color="#e6a92a"/></linearGradient><linearGradient id="grc" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#a8660a"/><stop offset="0.35" stop-color="#ffcf3a"/><stop offset="0.7" stop-color="#fff6c8"/><stop offset="1" stop-color="#e6a92a"/></linearGradient><linearGradient id="grl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#a8660a"/><stop offset="0.6" stop-color="#ffcf3a"/><stop offset="1" stop-color="#ffe48a"/></linearGradient><linearGradient id="grr" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffd54a"/><stop offset="0.5" stop-color="#fff6c8"/><stop offset="1" stop-color="#e0a02a"/></linearGradient><radialGradient id="grp" cx="0.35" cy="0.35" r="0.7"><stop offset="0" stop-color="#fff8d8"/><stop offset="0.5" stop-color="#ffcf3a"/><stop offset="1" stop-color="#a8660a"/></radialGradient></defs><g transform="translate(4 3) rotate(-45)" stroke="#7a4a08" stroke-width=".7" stroke-linejoin="round"><rect x="-1.15" y="5" width="2.3" height="26" rx="1" fill="url(#grs)"/><rect x="-1.7" y="15.4" width="3.4" height="2.4" rx=".6" fill="#2f78d0" stroke="#0e2e5e" stroke-width=".5"/><circle cy="31.2" r="1.7" fill="url(#grp)"/><path d="M-1.4 10.2C-5 10.2-6 8.6-6 6.6V3.2L-7.4 4.4-6.2 0-3.8 3.8-4.2 3.6V6.4C-4.2 7.6-3 8-1.4 8Z" fill="url(#grl)"/><path d="M1.4 10.2C5 10.2 6 8.6 6 6.6V3.2L7.4 4.4 6.2 0 3.8 3.8 4.2 3.6V6.4C4.2 7.6 3 8 1.4 8Z" fill="url(#grr)"/><path d="M0 0 2.2 5.4 1.2 5V9.6H-1.2V5L-2.2 5.4Z" fill="url(#grc)"/><rect x="-2.6" y="8" width="5.2" height="2.6" rx="1" fill="url(#grp)"/><path d="M.5 11V30M.4 2.4 1 4.6" stroke="#fffbe0" stroke-width=".55" stroke-linecap="round"/></g><path d="M5.2 .1L5.7 1.3 6.9 1.8 5.7 2.3 5.2 3.5 4.7 2.3 3.5 1.8 4.7 1.3Z" fill="#fff" stroke="none"/><path d="M23 17.6L23.3 18.3 24 18.6 23.3 18.9 23 19.6 22.7 18.9 22 18.6 22.7 18.3Z" fill="#fff6c8" stroke="none" opacity="0.9"/>'


def sprite(kind):
    if kind == 0:
        inner = '<g transform="translate(-9 0)">' + DEFS["ov"].replace('<g id="ov">', "<g>") + "</g>"
    elif kind == 1:
        inner = '<g transform="translate(-9 0) scale(.95)">' + DEFS["lf"].replace('<g id="lf">', "<g>").replace(LEAF, LEAF) + "</g>"
    else:
        inner = '<g transform="rotate(90)">' + DEFS["ob"].replace('<g id="ob">', "<g>") + "</g>"
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-11 -11 22 22">' + raw_svg(inner, "", DEFS) + "</svg>"


SL = "preserveAspectRatio='xMidYMin slice'"
CSS = [
    f'.av.fr-gr-laurier::before{{inset:-20%;border-radius:0;border:0;background:{S(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;{FRAME_CSS}}}.fr-gr-laurier::after{{content:none}}',
    '.pfr.pf-gr-temple{background:none;box-shadow:inset 0 0 0 1px #ffd45a33,inset 0 0 26px #f3ece014}'
    f'.pfr.pf-gr-temple::before{{background:{S(top_svg(), "0 0 560 120", SL)} top center/100% 88px no-repeat;filter:drop-shadow(0 3px 3px #1a1206aa)}}'
    f'.pfr.pf-gr-temple::after{{background:{S(side_svg(), "0 0 40 170")} top 66px right 0/30px 128px no-repeat,{S(bottom_svg(), "0 0 100 70")} bottom 2px right 4px/96px 67px no-repeat;'
    'filter:drop-shadow(0 2px 2px #1a1206aa)}',
    f'.pfx-gr-olympe::before{{background:{S(scene(), "0 0 300 300", "preserveAspectRatio=\'xMaxYMin slice\'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-gr-olympe::after{{display:none}}',
    f'.banner.bn-gr-acropole{{background:{S(banner(), "0 0 800 240", "preserveAspectRatio=\'xMidYMid slice\'")} center/cover no-repeat}}',
    '.nf-gr-or{color:#ffe7a0;text-shadow:0 1px 0 #6b4310,0 0 7px #ffc94a,0 0 16px #ff9a3a88;animation:gr-glow 3.6s ease-in-out infinite}'
    '@keyframes gr-glow{0%,100%{opacity:1}50%{opacity:.86}}@media (prefers-reduced-motion:reduce){.nf-gr-or{animation:none}}',
]
PACK = {
    "css": "\n".join(CSS),
    "curs": {"gr-trident": [cursor(), 4, 3]},
    "trails": {"gr-olivier": {"sprites": [sprite(0), sprite(1), sprite(0), sprite(2)], "size": [9, 14], "vx": [-.15, .15], "vy": [-.1, .2], "life": [550, 950],
                              "orient": True, "seq": True, "blend": "source-over", "shrink": .2}},
    "labels": {"frame": [["gr-laurier", "Couronne de lauriers"]], "pframe": [["gr-temple", "Drapé et fibules d'or"]],
               "effect": [["gr-olympe", "Colère de l'Olympe"]], "banner": [["gr-acropole", "Temple au couchant"]],
               "name": [["gr-or", "Or antique"]], "cur": [["gr-trident", "Trident doré"]], "trail": [["gr-olivier", "Rameau d'olivier"]]},
    "packs": {"ancient-greece": ["Grèce antique", "Lauriers d'or, drapé de lin, orage de l'Olympe et temple au couchant."]},
    "hero": {"grece": ["bn-gr-acropole", "Nouveau"]},
    "en": {"Couronne de lauriers": "Laurel crown", "Drapé et fibules d'or": "Drapery and gold brooches", "Colère de l'Olympe": "Wrath of Olympus",
           "Temple au couchant": "Temple at sunset", "Or antique": "Ancient gold", "Trident doré": "Golden trident", "Rameau d'olivier": "Olive branch",
           "Grèce antique": "Ancient Greece", "Nouveau": "New",
           "Lauriers d'or, drapé de lin, orage de l'Olympe et temple au couchant.": "Golden laurels, linen drapery, a storm on Olympus and a temple at sunset."},
}

if __name__ == "__main__":
    write(PACK, "ancient-greece")
