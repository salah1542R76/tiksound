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



# ════════════════ v4 : carte « Acropole à l'heure dorée » et effet « Le temple de Zeus » ════════════════
import random  # noqa: E402
from v3kit_a import f as fa, lg as lg4, rg as rg4  # noqa: E402
from v4kit_d import blurf, fx_css, g, glint, kf, loop, noise, once, pcard_css, ridge  # noqa: E402

MARB = (lg4("mc", [(0, "#8a7458"), (.18, "#e8d8b8"), (.45, "#fff6e0"), (.7, "#e0caa0"), (1, "#7a6040")], 0, 0, 1, 0)
        + lg4("mf", [(0, "#fff4dc"), (.6, "#e8d2a8"), (1, "#a88a60")]) + lg4("mp", [(0, "#ffefd0"), (1, "#c8a878")]))


def temple_parts(x0, x1, yb, h, n=6, ruin=False):
    """Temple dorique de face : marches, colonnes cannelées ombrées (cylindre), chapiteaux, architrave à triglyphes,
    fronton avec bas-relief à peine esquissé. Renvoie (marches, [colonnes], entablement, fronton, ombre intérieure)."""
    w = x1 - x0
    st = h * .09
    steps = "".join(f'<rect x="{fa(x0 - k * st * .8)}" y="{fa(yb + k * st * .5)}" width="{fa(w + k * st * 1.6)}" height="{fa(st * .55)}" fill="url(#mf)" stroke="#7a5a3a" stroke-width=".5"/>'
                    for k in range(3))
    ch = h * .62
    cw = w / (n * 1.55)
    cols = []
    for i in range(n):
        cx = x0 + cw * .9 + i * (w - cw * 1.8) / (n - 1)
        top = yb - ch
        hh = ch * (.55 if ruin and i == n - 2 else 1)
        c = (f'<path d="M{fa(cx - cw / 2)} {fa(yb)}L{fa(cx - cw * .42)} {fa(yb - hh)}H{fa(cx + cw * .42)}L{fa(cx + cw / 2)} {fa(yb)}Z" fill="url(#mc)"/>'
             + "".join(f'<path d="M{fa(cx + k * cw * .2)} {fa(yb)}V{fa(yb - hh)}" stroke="#8a6a48" stroke-width="{fa(cw * .05)}" opacity=".45"/>' for k in (-2, -1, 0, 1, 2)))
        if hh < ch:
            c += f'<path d="M{fa(cx - cw * .44)} {fa(yb - hh)}l{fa(cw * .3)} -{fa(cw * .5)}l{fa(cw * .25)} {fa(cw * .4)}l{fa(cw * .33)} -{fa(cw * .3)}V{fa(yb - hh)}Z" fill="#e8d2a8"/>'
        else:
            c += (f'<path d="M{fa(cx - cw * .44)} {fa(top)}Q{fa(cx)} {fa(top + cw * .5)} {fa(cx + cw * .44)} {fa(top)}L{fa(cx + cw * .62)} {fa(top - cw * .3)}H{fa(cx - cw * .62)}Z" fill="url(#mp)" stroke="#7a5a3a" stroke-width=".4"/>'
                  f'<rect x="{fa(cx - cw * .68)}" y="{fa(top - cw * .55)}" width="{fa(cw * 1.36)}" height="{fa(cw * .26)}" fill="url(#mf)" stroke="#7a5a3a" stroke-width=".4"/>')
        cols.append((cx, c))
    ent_y = yb - ch - cw * .55
    eh = h * .14
    tri = "".join(f'<rect x="{fa(x0 + k * w / 12 + w / 48)}" y="{fa(ent_y - eh * .95)}" width="{fa(w / 36)}" height="{fa(eh * .5)}" fill="#a8885e"/>' for k in range(12))
    ent = (f'<rect x="{fa(x0 - cw * .2)}" y="{fa(ent_y - eh * .45)}" width="{fa(w + cw * .4)}" height="{fa(eh * .45)}" fill="url(#mf)" stroke="#7a5a3a" stroke-width=".5"/>'
           f'<rect x="{fa(x0 - cw * .3)}" y="{fa(ent_y - eh)}" width="{fa(w + cw * .6)}" height="{fa(eh * .55)}" fill="#e8d2a8" stroke="#7a5a3a" stroke-width=".5"/>{tri}')
    py = ent_y - eh
    ph = h * .2
    rcut = f'L{fa(x1 - w * .12)} {fa(py - ph * .25)}L{fa(x1 - w * .2)} {fa(py)}' if ruin else f"L{fa(x1 + cw * .4)} {fa(py)}"
    ped = (f'<path d="M{fa(x0 - cw * .4)} {fa(py)}L{fa((x0 + x1) / 2)} {fa(py - ph)}{rcut}Z" fill="url(#mf)" stroke="#7a5a3a" stroke-width=".6"/>'
           f'<path d="M{fa(x0 + w * .08)} {fa(py - ph * .1)}L{fa((x0 + x1) / 2)} {fa(py - ph * .78)}L{fa(x1 - w * .08)} {fa(py - ph * .1)}Z" fill="#b8966a" opacity=".55"/>'
           + "".join(f'<path d="M{fa(x0 + w * (.3 + k * .1))} {fa(py - ph * .12)}q{fa(w * .02)} -{fa(ph * .3)} {fa(w * .045)} -{fa(ph * .1 + k % 2 * ph * .12)}" stroke="#7a5a3a" stroke-width=".7" fill="none" opacity=".7"/>' for k in range(5)))
    inner = f'<rect x="{fa(x0)}" y="{fa(ent_y)}" width="{fa(w)}" height="{fa(yb - ent_y)}" fill="#3a2414" opacity=".8"/>'
    return steps, cols, ent, ped, inner


def cypress4(x, y, h):
    return (f'<path d="M{fa(x)} {fa(y)}C{fa(x - h * .15)} {fa(y - h * .4)} {fa(x - h * .08)} {fa(y - h * .82)} {fa(x)} {fa(y - h)}C{fa(x + h * .09)} {fa(y - h * .8)} {fa(x + h * .15)} {fa(y - h * .4)} {fa(x)} {fa(y)}Z" fill="#1c2414"/>'
            f'<path d="M{fa(x - h * .04)} {fa(y - h * .15)}C{fa(x - h * .08)} {fa(y - h * .5)} {fa(x - h * .04)} {fa(y - h * .8)} {fa(x)} {fa(y - h * .96)}" stroke="#6a6a3a" stroke-width="{fa(h * .03)}" fill="none" opacity=".6"/>')


def olive4(R, x, y, s):
    out = f'<path d="M{fa(x)} {fa(y)}c-2-{fa(8 * s)} 3-{fa(12 * s)} -1-{fa(20 * s)}" stroke="#2a2016" stroke-width="{fa(3 * s)}" fill="none"/>'
    for _ in range(9):
        out += f'<circle cx="{fa(x + R.gauss(0, 9 * s))}" cy="{fa(y - 22 * s + R.gauss(0, 5 * s))}" r="{fa(R.uniform(4, 7) * s)}" fill="{R.choice(("#4a5232", "#5a6240", "#3a4228"))}"/>'
    return out + f'<circle cx="{fa(x - 4 * s)}" cy="{fa(y - 26 * s)}" r="{fa(4 * s)}" fill="#9aa070" opacity=".5"/>'


def pc_top():
    """Acropole à l'heure dorée : ciel azur → or, soleil bas, mer Égée et îles, plateau rocheux à strates,
    temple dorique en partie ruiné, cyprès et oliviers, escalier taillé, hirondelles."""
    R = random.Random(14)
    d = (lg4("sk", [(0, "#14305a"), (.4, "#4a6a9a"), (.7, "#e8a870"), (.9, "#ffd08a"), (1, "#ffe6b0")])
         + rg4("su", [(0, "#fffbe8"), (.2, "#ffe6a8", .9), (1, "#ffb060", 0)]) + lg4("se", [(0, "#e8b07a"), (.2, "#3a6a9a"), (1, "#0e2a4a")])
         + lg4("cl", [(0, "#c8905a"), (.5, "#8a5a36"), (1, "#3a2414")], 0, 0, 1, 1) + MARB + blurf("b2", 2)
         + noise("rk", ".04 .14", 3, 8, "0 0 0 0 .2  0 0 0 0 .1  0 0 0 0 .05  -2.2 0 0 0 1.25")
         + noise("gr", .85, 2, 3, "0 0 0 0 1  0 0 0 0 .9  0 0 0 0 .7  0 0 0 .07 0"))
    out = f"<defs>{d}</defs><rect width='440' height='240' fill='url(#sk)'/>"
    out += '<circle cx="132" cy="150" r="90" fill="url(#su)"/><circle cx="132" cy="150" r="14" fill="#fff8e0"/>'
    for y, x0, w in ((54, 20, 180), (80, 200, 140), (100, 40, 120)):
        out += f'<path d="M{x0} {y}C{x0 + w * .3} {y - 7} {x0 + w * .7} {y - 7} {x0 + w} {y}C{x0 + w * .6} {y + 3} {x0 + w * .3} {y + 3} {x0} {y}Z" fill="#ffd6a0" opacity=".55"/>'
    out += f'<path d="{ridge(R, -10, 230, 150, 6, 12, 152, .5)}" fill="#8a7a9a" opacity=".55"/>'
    out += '<rect y="150" width="440" height="90" fill="url(#se)"/>'
    out += "".join(f'<path d="M{132 + R.gauss(0, 5 + k * 5) - 6:.0f} {153 + k * 3}h{8 + k * 2}" stroke="#fff0c0" stroke-width="1" stroke-linecap="round" opacity="{.9 - k * .06:.2f}"/>' for k in range(13))
    # plateau rocheux : falaise à strates éclairée à gauche
    cliff = "M190 240C196 214 206 196 220 184C226 170 238 160 252 156H440V240Z"
    out += f'<path d="{cliff}" fill="url(#cl)"/><path d="{cliff}" filter="url(#rk)" opacity=".5"/>'
    out += "".join(f'<path d="M{214 + k * 6} {200 + k * 9}C{260 + k * 4} {196 + k * 9} {330} {202 + k * 8} {440} {196 + k * 9}" stroke="#2a1608" stroke-width=".9" fill="none" opacity=".55"/>' for k in range(5))
    out += '<path d="M220 184C226 170 238 160 252 156H440" stroke="#ffd08a" stroke-width="1.6" fill="none" opacity=".8"/>'
    out += "".join(f'<path d="M{226 + k * 5} {222 - k * 7}h9" stroke="#e8c090" stroke-width="1.3" opacity=".7"/>' for k in range(9))
    steps, cols, ent, ped, inner = temple_parts(282, 410, 154, 92, 7, True)
    out += inner + steps + "".join(c for _, c in cols) + ent + ped
    out += '<path d="M282 154H410" stroke="#fff4d0" stroke-width=".8"/>'
    out += cypress4(266, 160, 40) + cypress4(424, 160, 46) + cypress4(434, 164, 30)
    out += olive4(R, 246, 176, .9) + olive4(R, 400, 196, 1.1) + olive4(R, 300, 206, 1.2)
    out += "".join(f'<path d="M{x - 4} {y}q2-2.6 4 0q2-2.6 4 0" stroke="#2a1a1a" stroke-width=".9" fill="none"/>' for x, y in ((220, 76), (236, 84), (250, 72)))
    out += "<rect width='440' height='240' filter='url(#gr)'/>"
    return out


def vein(i, fr, oc, seed, rgb, table):
    """Veines de marbre : courbes de niveau du bruit (pic étroit de la table d'alpha)."""
    return (f'<filter id="{i}" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency="{fr}" numOctaves="{oc}" seed="{seed}"/>'
            f'<feColorMatrix values="{rgb}  1 0 0 0 0"/><feComponentTransfer><feFuncA type="table" tableValues="{table}"/></feComponentTransfer></filter>')


def pc_tex():
    """Marbre noir veiné d'or (pierre de temple), poli : veines fines dorées, veines pâles plus rares, grain."""
    d = (lg4("bm", [(0, "#1a1612"), (.5, "#100e0c"), (1, "#080706")])
         + vein("v1", "8e-3 22e-3", 4, 21, "0 0 0 0 .95  0 0 0 0 .76  0 0 0 0 .32", "0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .35 1 .35 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0")
         + vein("v2", "14e-3 7e-3", 3, 4, "0 0 0 0 .92  0 0 0 0 .9  0 0 0 0 .84", "0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .8 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0")
         + noise("gn", .9, 2, 2, "0 0 0 0 .8  0 0 0 0 .7  0 0 0 0 .6  0 0 0 .06 0")
         + lg4("po", [(0, "#fff", 0), (.5, "#fff", .05), (1, "#fff", 0)], 0, 0, 1, 1))
    return (f"<defs>{d}</defs><rect width='440' height='400' fill='url(#bm)'/><rect width='440' height='400' filter='url(#v1)' opacity='.4'/>"
            "<rect width='440' height='400' filter='url(#v2)' opacity='.12'/><rect width='440' height='400' fill='url(#po)'/><rect width='440' height='400' filter='url(#gn)'/>")


def pc_detail():
    """Tambour de colonne renversé, chapiteau ionique brisé, chouette de bronze posée dessus, rameau d'olivier."""
    d = (MARB + lg4("bz", [(0, "#e8b878"), (.4, "#a8703a"), (.8, "#5a3416"), (1, "#2a160a")], 0, 0, 1, 1)
         + lg4("gd", [(0, "#2a2018"), (1, "#0c0a08")]))
    out = f"<defs>{d}</defs>"
    out += '<path d="M0 140C30 126 90 122 200 126V140Z" fill="url(#gd)"/>'
    drum = ('<rect x="-34" y="-20" width="68" height="40" rx="3" fill="url(#mc)" transform="rotate(90)"/>'
            '<ellipse cx="34" cy="0" rx="8" ry="20" fill="#e8d2a8" stroke="#7a5a3a" stroke-width=".6"/>'
            + "".join(f'<ellipse cx="34" cy="0" rx="{4 + k * 1.2}" ry="{10 + k * 3}" fill="none" stroke="#a88a60" stroke-width=".5" opacity=".6"/>' for k in range(3))
            + "".join(f'<path d="M-34 {y}H34" stroke="#8a6a48" stroke-width=".7" opacity=".5"/>' for y in (-14, -7, 0, 7, 14)))
    out += f'<g transform="translate(98 110)">{drum}</g>'
    cap = ('<path d="M-30 0H30V-8H-30Z" fill="url(#mf)" stroke="#7a5a3a" stroke-width=".6"/>'
           '<circle cx="-30" cy="-2" r="8" fill="url(#mp)" stroke="#7a5a3a" stroke-width=".6"/><path d="M-30-2m-5 0a5 5 0 1 0 5-5a3 3 0 1 0 3 3" fill="none" stroke="#7a5a3a" stroke-width=".7"/>'
           '<path d="M22-8L30 0L26-12Z" fill="#c8a878"/>')
    out += f'<g transform="translate(160 128) rotate(-6)">{cap}</g>'
    owl = ('<path d="M0 0C-9 0-12-10-11-20C-10-28-6-32 0-32C6-32 10-28 11-20C12-10 9 0 0 0Z" fill="url(#bz)" stroke="#2a160a" stroke-width=".7"/>'
           '<path d="M-9-28L-11-36L-5-31ZM9-28L11-36L5-31Z" fill="#7a4a22"/>'
           '<circle cx="-4.4" cy="-24" r="3.6" fill="#3a220e"/><circle cx="4.4" cy="-24" r="3.6" fill="#3a220e"/>'
           '<circle cx="-4.4" cy="-24" r="1.5" fill="#ffd27a"/><circle cx="4.4" cy="-24" r="1.5" fill="#ffd27a"/>'
           '<path d="M0-22l-1.4 3h2.8Z" fill="#2a160a"/>'
           + "".join(f'<path d="M{-6 + (k % 3) * 6} {-14 + (k // 3) * 4}q3 2 6 0" stroke="#2a160a" stroke-width=".5" fill="none" opacity=".6"/>' for k in range(6))
           + '<path d="M-7-30C-4-31 0-31 3-30" stroke="#ffe0b0" stroke-width=".8" fill="none" opacity=".7"/>')
    out += f'<g transform="translate(98 90) scale(1.25)">{owl}</g>'
    out += '<path d="M150 134C164 128 180 126 196 118" stroke="#3a4a22" stroke-width="1" fill="none"/>'
    out += "".join(f'<path d="M{160 + k * 9} {131 - k * 3}c4-4 10-5 14-3c-4 3-9 4-14 3Z" fill="{("#8aa05a", "#6a8a44")[k % 2]}"/>' for k in range(4))
    return out


def pc_over():
    R = random.Random(5)
    css = kf("gl", (0, "opacity:0"), (50, "opacity:.95"), (100, "opacity:0")) + kf("du", (0, "transform:translate(0,0);opacity:0"), (30, "opacity:.8"), (100, "transform:translate(30px,-40px);opacity:0"))
    out = f"<style>{css}</style>"
    out += "".join(f'<path d="M{132 + R.gauss(0, 6 + t * 26):.0f} {156 + t * 70:.0f}h{5 + t * 12:.0f}" stroke="#fff6dc" stroke-width="1.2" stroke-linecap="round" style="{loop("gl", R.uniform(1.6, 3), -R.uniform(0, 3))}"/>'
                   for t in [R.random() for _ in range(12)])
    out += "".join(f'<g style="{loop("du", R.uniform(5, 8), -R.uniform(0, 8), "linear")}"><circle cx="{R.uniform(280, 420):.0f}" cy="{R.uniform(110, 160):.0f}" r="1" fill="#ffe6a8"/></g>' for _ in range(6))
    return out


def fx_v4():
    """Acte 1 : le dallage d'un temple apparaît à droite, les colonnes se dressent une à une, l'entablement puis le fronton
    se posent (poussière). Acte 2 : l'orage roule depuis le haut, le ciel s'assombrit, l'éclair de Zeus frappe le fronton :
    éclat, le marbre s'embrase d'or, gerbe d'étincelles, second éclair. Acte 3 : les nuages se dissipent, le temple s'efface
    dans une poussière d'or ; reste un petit éclair doré en haut à droite."""
    R = random.Random(3)
    d = (MARB + lg4("st", [(0, "#4a5468"), (.6, "#262c3c"), (1, "#141824")]) + lg4("sl", [(0, "#c8d8f0", .9), (1, "#5a6a8c", 0)])
         + rg4("dk", [(0, "#0a0e1a", .7), (1, "#0a0e1a", .2)], .6, .2, .9) + rg4("fl", [(0, "#fff", .95), (.3, "#fff4c8", .6), (1, "#ffd45a", 0)])
         + lg4("bo", [(0, "#ffffff"), (1, "#fff0b0")]) + blurf("bb", 3) + blurf("b1", 1.2))
    steps, cols, ent, ped, inner = temple_parts(196, 334, 262, 150, 6)
    css = (kf("in", (0, "opacity:0"), (100, "opacity:1")) + kf("out", (0, "opacity:1"), (100, "opacity:0"))
           + kf("up", (0, "transform:scaleY(0)"), (80, "transform:scaleY(1.04)"), (100, "transform:scaleY(1)"))
           + kf("dr", (0, "transform:translateY(-60px);opacity:0"), (60, "transform:translateY(3px);opacity:1"), (100, "transform:translateY(0);opacity:1"))
           + kf("du", (0, "transform:scale(.3);opacity:0"), (25, "opacity:.8"), (100, "transform:scale(1.6);opacity:0"))
           + kf("cl", (0, "transform:translateY(-90px);opacity:0"), (100, "transform:translateY(0);opacity:1"))
           + kf("cg", (0, "transform:translateY(0);opacity:1"), (100, "transform:translateY(-70px);opacity:0"))
           + kf("bt", (0, "opacity:0"), (6, "opacity:1"), (16, "opacity:.25"), (26, "opacity:1"), (60, "opacity:.8"), (100, "opacity:0"))
           + kf("fx", (0, "opacity:0"), (8, "opacity:.6"), (20, "opacity:0"), (30, "opacity:.45"), (100, "opacity:0"))
           + kf("sp", (0, "transform:translate(0,0);opacity:1"), (100, "transform:translate(var(--dx),var(--dy));opacity:0"))
           + kf("sk", (0, "transform:translate(0,0);opacity:1"), (100, "transform:translate(0,30px);opacity:0"))
           + kf("rs", (0, "opacity:0"), (100, "opacity:.3")))
    out = f"<style>{css}</style><defs>{d}</defs>"
    out += g(g('<rect width="360" height="340" fill="url(#dk)"/>', once("out", 1, 3.9)), once("in", 1, 1.6))
    temple = g(inner, once("in", .6, .9)) + g(steps, once("in", .5, 0))
    for i, (cx, c) in enumerate(cols):
        temple += g(c, once("up", .55, .3 + i * .12, "cubic-bezier(.3,.8,.4,1)", f"{cx}px 262px"))
    temple += g(ent, once("dr", .45, 1.15, "ease-out")) + g(ped, once("dr", .45, 1.45, "ease-out"))
    # embrasement doré du marbre au moment de l'éclair
    glow = steps + "".join(c for _, c in cols) + ent + ped
    temple += g(f'<g style="filter:brightness(1.6) sepia(1) saturate(2.4)">{glow}</g>', once("fx", 1.4, 2.6))
    out += g(g(temple, once("sk", 1.2, 3.8, "ease-in")), "")
    out += "".join(g(f'<ellipse cx="{x}" cy="262" rx="40" ry="8" fill="#f0dcb4" opacity=".7" filter="url(#bb)"/>', once("du", 1, dl, "ease-out", f"{x}px 262px"))
                   for x, dl in ((230, 1.5), (300, 1.6)))
    # orage
    def cloud4(cx, cy, w, h, seed):
        Rc = random.Random(seed)
        blobs = "".join(f'<circle cx="{fa(cx - w / 2 + w * k / 8 + Rc.uniform(-6, 6))}" cy="{fa(cy + Rc.uniform(-h * .3, h * .2))}" r="{fa(h * Rc.uniform(.45, .8))}"/>' for k in range(9))
        rim = "".join(f'<circle cx="{fa(cx - w / 2 + w * k / 8)}" cy="{fa(cy + h * .5)}" r="{fa(h * .35)}"/>' for k in range(9))
        return f'<g fill="url(#st)">{blobs}</g><g fill="url(#sl)" opacity=".35">{rim}</g>'
    storm = cloud4(250, 26, 260, 40, 1) + cloud4(150, 12, 220, 30, 2) + cloud4(300, 62, 160, 24, 3)
    out += g(g(storm, once("cg", 1.2, 3.8, "ease-in")), once("cl", 1, 1.7, "cubic-bezier(.2,.7,.3,1)"))
    # l'éclair de Zeus : tracé brisé + ramifications, halo, éclat plein écran
    bolt = "M248 40L238 70L252 72L232 108L246 110L262 132"
    br = "M238 70L222 82L214 100M232 108L218 116M246 110L270 118"
    zap = (f'<path d="{bolt}" fill="none" stroke="#fff4c8" stroke-width="9" opacity=".35" filter="url(#bb)"/>'
           f'<path d="{bolt}" fill="none" stroke="url(#bo)" stroke-width="3.2" stroke-linejoin="bevel"/>'
           f'<path d="{br}" fill="none" stroke="#fff8e0" stroke-width="1.3"/>')
    out += g(zap, once("bt", .9, 2.6, "linear"))
    out += g('<rect width="360" height="340" fill="#fffdf0"/>', once("fx", .7, 2.6, "linear"))
    out += g('<circle cx="262" cy="132" r="60" fill="url(#fl)"/>', once("du", .9, 2.62, "ease-out", "262px 132px"))
    out += g(f'<path d="M300 50L292 76L304 77L294 100" fill="none" stroke="url(#bo)" stroke-width="2" filter="url(#b1)"/>', once("bt", .7, 3.05, "linear"))
    for i in range(22):
        a = R.uniform(math.pi * 1.05, math.pi * 1.95)
        dist = R.uniform(30, 90)
        out += (f'<g style="--dx:{math.cos(a) * dist:.0f}px;--dy:{math.sin(a) * dist * .8:.0f}px;{once("sp", R.uniform(.8, 1.3), 2.65 + R.uniform(0, .15), "cubic-bezier(.2,.7,.4,1)")}">'
                f'<circle cx="262" cy="132" r="{R.uniform(.8, 2):.1f}" fill="#ffe08a"/></g>')
    # poussière d'or qui s'élève quand le temple s'efface
    for i in range(18):
        x = R.uniform(196, 334)
        out += (f'<g style="--dx:{R.uniform(-10, 10):.0f}px;--dy:{-R.uniform(40, 90):.0f}px;{once("sp", R.uniform(1.4, 2), 3.9 + R.uniform(0, .5), "ease-out")}">'
                f'<circle cx="{x:.0f}" cy="{R.uniform(140, 262):.0f}" r="{R.uniform(.7, 1.6):.1f}" fill="#ffe6a8"/></g>')
    rest = '<path d="M4 0L-2 10H3L-3 22L9 7H3L8 0Z" fill="#ffe08a" stroke="#a8701a" stroke-width=".6"/>' + glint(12, 2, 2.4, "#fff8e0", 1, loop("rs", 2.4))
    out += g(g(rest, "", "translate(306 44)"), once("rs", 1, 4.8))
    return out


SL = "preserveAspectRatio='xMidYMin slice'"
CSS = [
    f'.av.fr-gr-laurier::before{{inset:-20%;border-radius:0;border:0;background:{S(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;{FRAME_CSS}}}.fr-gr-laurier::after{{content:none}}',
    '.pfr.pf-gr-temple{background:none;box-shadow:inset 0 0 0 1px #ffd45a33,inset 0 0 26px #f3ece014}'
    f'.pfr.pf-gr-temple::before{{background:{S(top_svg(), "0 0 560 120", SL)} top center/100% 88px no-repeat;filter:drop-shadow(0 3px 3px #1a1206aa)}}'
    f'.pfr.pf-gr-temple::after{{background:{S(side_svg(), "0 0 40 170")} top 66px right 0/30px 128px no-repeat,{S(bottom_svg(), "0 0 100 70")} bottom 2px right 4px/96px 67px no-repeat;'
    'filter:drop-shadow(0 2px 2px #1a1206aa)}',
    fx_css("gr-olympe", fx_v4()),
    pcard_css("gr-acropole", pc_top(), pc_tex(), pc_detail(), pc_over(), "#0c0a08", detail_size="auto 36%", banner=True),
    '.nf-gr-or{color:#ffe7a0;text-shadow:0 1px 0 #6b4310,0 0 7px #ffc94a,0 0 16px #ff9a3a88;animation:gr-glow 3.6s ease-in-out infinite}'
    '@keyframes gr-glow{0%,100%{opacity:1}50%{opacity:.86}}@media (prefers-reduced-motion:reduce){.nf-gr-or{animation:none}}',
]
PACK = {
    "css": "\n".join(CSS),
    "curs": {"gr-trident": [cursor(), 4, 3]},
    "trails": {"gr-olivier": {"sprites": [sprite(0), sprite(1), sprite(0), sprite(2)], "size": [9, 14], "vx": [-.15, .15], "vy": [-.1, .2], "life": [550, 950],
                              "orient": True, "seq": True, "blend": "source-over", "shrink": .2}},
    "labels": {"frame": [["gr-laurier", "Couronne de lauriers"]], "pframe": [["gr-temple", "Drapé et fibules d'or"]],
               "effect": [["gr-olympe", "Le temple de Zeus"]], "banner": [["gr-acropole", "Temple au couchant"]],
               "pcard": [["gr-acropole", "Acropole à l'heure dorée"]], "name": [["gr-or", "Or antique"]], "cur": [["gr-trident", "Trident doré"]], "trail": [["gr-olivier", "Rameau d'olivier"]]},
    "packs": {"ancient-greece": ["Grèce antique", "Lauriers d'or, drapé de lin, orage de l'Olympe et temple au couchant."]},
    "hero": {"grece": ["bn-gr-acropole", "Nouveau"]},
    "en": {"Couronne de lauriers": "Laurel crown", "Drapé et fibules d'or": "Drapery and gold brooches", "Le temple de Zeus": "The temple of Zeus", "Acropole à l'heure dorée": "Acropolis at golden hour",
           "Temple au couchant": "Temple at sunset", "Or antique": "Ancient gold", "Trident doré": "Golden trident", "Rameau d'olivier": "Olive branch",
           "Grèce antique": "Ancient Greece", "Nouveau": "New",
           "Lauriers d'or, drapé de lin, orage de l'Olympe et temple au couchant.": "Golden laurels, linen drapery, a storm on Olympus and a temple at sunset."},
}

if __name__ == "__main__":
    write(PACK, "ancient-greece")
