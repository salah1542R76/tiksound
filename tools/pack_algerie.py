"""Pack « Algérie » v3 : fête au désert. Drapeau en tissu qui ondule (plis ombrés), palmiers-dattiers et grappes de dattes,
jasmin blanc, roses des sables, coup de vent de sable doré qui révèle un ciel du Sahara où s'allume un croissant d'étoiles,
dunes au couchant avec arche de roche et caravane. Traînée : empreintes de pas dans le sable.
Seulement le drapeau, ses couleurs et des paysages : aucune personne réelle, aucun symbole politique ou militaire. Écrit packs/algerie.js.
Lancer : .venv/Scripts/python.exe tools/pack_algerie.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_d import (FX_STYLE, an, blur, dd, f1, flag_on_pole, lg, line, raw_svg, rg, spark, star5, sv, twinkle, use, write)  # noqa: E402

GREEN, RED = "#006233", "#d21034"
FW, FH = 42, 28


def dz_flag(w, h):
    """Moitié verte, moitié blanche, croissant et étoile rouges au centre."""
    cx, cy, r = w / 2, h / 2, h * .3
    pts = "L".join(f"{f1(cx + .4 * r + (.46 if i % 2 == 0 else .18) * r * math.cos(math.radians(-90 + 18 + i * 36)))} "
                   f"{f1(cy + (.46 if i % 2 == 0 else .18) * r * math.sin(math.radians(-90 + 18 + i * 36)))}" for i in range(10))
    return (f'<rect width="{f1(w / 2)}" height="{h}" fill="{GREEN}"/><rect x="{f1(w / 2)}" width="{f1(w / 2)}" height="{h}" fill="#fbfbf6"/>'
            f'<mask id="dzm"><rect width="{w}" height="{h}" fill="#fff"/><circle cx="{f1(cx + .3 * r)}" cy="{f1(cy)}" r="{f1(.8 * r)}" fill="#000"/></mask>'
            f'<circle cx="{f1(cx)}" cy="{f1(cy)}" r="{f1(r)}" fill="{RED}" mask="url(#dzm)"/><path d="M{pts}Z" fill="{RED}"/>')


DEFS = dd(
    f'<pattern id="dzp" patternUnits="userSpaceOnUse" width="{FW}" height="{FH}">{dz_flag(FW, FH)}</pattern>',
    lg("pole", "#fff3c0", "#e2b04a", "#8a5a12", x1=0, y1=0, x2=1, y2=0),
    lg("frd", "#a8d86a", "#3f9a3a", "#14522a"), lg("frb", "#3a6a3a", "#1a3a24"),
    lg("trk", "#a87a4a", "#5a3a1e", x1=0, y1=0, x2=1, y2=0),
    rg("dt", "#f0a050", "#a8501a", "#4a1e08", cx=.35, cy=.3, r=.8),
    lg("ros", "#ffe6c8", "#e8b48a", "#b8784a", "#7a4a2a"),
    lg("vei", ("#100a1e", .7), ("#100a1e", .3), ("#100a1e", 0), x1=1, y1=0, x2=.1, y2=.9),
    rg("sd", ("#ffe2a0", .95), ("#ffb84a", 0)),
    rg("lg", "#ffffff", ("#ffffff", .6), ("#d8ffe6", 0)), rg("lr", "#ffffff", ("#ffb0b8", .7), ("#d21034", 0)),
    lg("sky", "#1a1a4a", "#6a3a6a", "#e2725a", "#ffb060", "#ffe0a0"),
    lg("dn1", "#e8a868", "#b86a3a"), lg("dn2", "#d88a4a", "#9a4a24"), lg("dn3", "#a85a2a", "#5a2a14"),
    rg("sun", "#fffbe6", ("#ffd27a", .85), ("#ff8a3a", 0)),
    blur("b1", 1.2), blur("b3", 3), blur("b8", 8),
    # palme de dattier : rachis courbe et folioles
    '<g id="frd"><path d="M0 0C14 -6 30 -6 46 2" fill="none" stroke="#2a5a24" stroke-width="1.6" stroke-linecap="round"/>'
    + "".join(f'<path d="M{f1(x)} {f1(-.004 * (x - 23) ** 2 - 2)}l{f1(5 - x * .05)} {f1(s * (9 - x * .14))}" stroke="{"#4aa040" if s > 0 else "#2f7a32"}" stroke-width="2.2" stroke-linecap="round"/>'
              for x in range(4, 46, 4) for s in (-1, 1)) + "</g>",
    '<g id="dtc"><path d="M0 0C-2 6 -1 12 0 16" stroke="#c8903a" stroke-width="1" fill="none"/>'
    + "".join(f'<ellipse cx="{f1(x)}" cy="{f1(y)}" rx="2" ry="2.8" fill="url(#dt)" stroke="#3a1606" stroke-width=".3"/>'
              for x, y in ((-3, 6), (2, 7), (-1, 10), (3, 12), (-4, 12), (0, 15), (-2, 18), (2, 18), (5, 9))) + "</g>",
    # fleur de jasmin (étoile à cinq pétales blancs)
    '<g id="js"><g fill="#fffdf6" stroke="#c8c0a8" stroke-width=".35">'
    + "".join(f'<path d="M0 0C-2 -3 -1.6 -6 0 -7C1.6 -6 2 -3 0 0Z" transform="rotate({a})"/>' for a in range(0, 360, 72))
    + '</g><circle r="1" fill="#f0d070"/></g>',
    '<g id="jb"><path d="M0 0C-1 -3 -1 -6 0 -7C1 -6 1 -3 0 0Z" fill="#ffe6ee" stroke="#c8a0a8" stroke-width=".35"/></g>',
    # rose des sables : lames cristallines en couronne
    '<g id="rs">' + "".join(f'<ellipse cx="{f1(x)}" cy="{f1(y)}" rx="{f1(rx)}" ry="{f1(ry)}" transform="rotate({r} {f1(x)} {f1(y)})" fill="url(#ros)" stroke="#6a3a1a" stroke-width=".5"/>'
                            f'<path d="M{f1(x - rx * .7)} {f1(y - ry * .3)}Q{f1(x)} {f1(y - ry)} {f1(x + rx * .6)} {f1(y - ry * .4)}" stroke="#fff4e0" stroke-width=".6" fill="none" transform="rotate({r} {f1(x)} {f1(y)})"/>'
                            for x, y, rx, ry, r in ((-9, 2, 6, 2, -20), (9, 2, 6, 2, 20), (-5, -3, 6.5, 1.9, -62), (5, -3, 6.5, 1.9, 62), (0, -5, 6.5, 2, 90), (-2, 3, 7, 2.2, -8), (3, 1, 6, 2, 35))) + "</g>",
    '<g id="dzf">' + flag_on_pole("dzp", FW, FH, 46) + "</g>",
    '<g id="lgd"><circle r="4.6" fill="url(#lg)"/><circle r="1.2" fill="#fff"/></g>',
    '<g id="lrd"><circle r="4.6" fill="url(#lr)"/><circle r="1.2" fill="#fff"/></g>',
)
STYLE = FX_STYLE + ("@keyframes gust{0%{transform:translateX(0);opacity:0}15%{opacity:1}85%{opacity:1}100%{transform:translateX(-360px);opacity:0}}"
                    "@keyframes pop{from{opacity:0;transform:scale(.2)}to{opacity:1;transform:none}}"
                    "@keyframes walk{0%{transform:translateX(0)}100%{transform:translateX(-40px)}}"
                    "@keyframes fsway{0%{transform:rotate(-3deg)}100%{transform:rotate(3deg)}}")


def S(inner, vb, extra=""):
    return sv(inner, vb, DEFS, STYLE, extra)


def palm_crown(x, y, s, rots, dur=4, delay=0):
    g = f'<g transform="translate({f1(x)} {f1(y)}) scale({s:.2f})"><g {an("fsway", dur, -delay, "0 0", "infinite alternate")}>'
    g += "".join(use("frd", 0, 0, 1, r) for r in rots)
    return g + "</g></g>"


def jasmine(x, y, rot, s, n=5):
    g = f'<g transform="translate({f1(x)} {f1(y)}) rotate({rot}) scale({s:.2f})">' + line(f"M0 0C10 -3 20 2 {n * 7} 0", "#3a5a2a", .9)
    for i in range(n):
        g += f'<path d="M{i * 7 + 3} 0c2 -3 5 -3 6 -2c-1 2 -3 3 -6 2z" fill="#3f8a3a"/>'
        g += use("js" if i % 2 == 0 else "jb", i * 7 + 4, -4 if i % 2 == 0 else 4, .9, i * 30)
    return g + use("js", n * 7, 0, 1.1) + "</g>"


# ── Avatar : petit drapeau qui flotte en haut à gauche, rameau de jasmin en fleurs qui retombe en haut à droite
FRAME = (use("dzf", 2, 24, .95)
         + f'<g {an("fsway", 4, 0, "64px -6px", "infinite alternate")}>' + jasmine(64, -6, 24, 1.25, 6) + jasmine(88, 10, 70, .9, 4) + "</g>"
         + twinkle(44, -14, 2.6, "#fff", 2.4) + twinkle(118, 60, 2.2, "#d8ffe6", 2.8, 1) + twinkle(-12, 52, 2, "#ffd27a", 3, .5))
FRAME_CSS = "-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px #d8ffe666) drop-shadow(0 2px 2px #10200a88)"


# ── Cadre de profil : couronnes de palmes de dattiers aux deux coins, grappes de dattes, jasmin, roses des sables, petit drapeau
def top_svg():
    g = '<path d="M0 0H560V34Q420 58 280 40T0 40Z" fill="#100a06" opacity=".5" filter="url(#b3)"/>'
    g += '<g opacity=".55" filter="url(#b1)">' + palm_crown(210, -6, 1.3, (20, 60, 120, 160), 5, 1) + palm_crown(380, -8, 1.2, (30, 70, 110, 150), 6, 2) + "</g>"
    g += palm_crown(30, -4, 1.9, (-10, 20, 50, 80, 110), 4.5) + palm_crown(530, -6, 1.9, (70, 100, 130, 160, 190), 5, 1.5)
    g += use("dtc", 46, 14, 1.4) + use("dtc", 74, 10, 1.1) + use("dtc", 506, 12, 1.4) + use("dtc", 484, 8, 1.05)
    g += jasmine(110, 10, 18, 1.6, 7) + jasmine(450, 6, 162, 1.6, 7) + jasmine(250, 4, 10, 1.3, 6) + jasmine(330, 8, 170, 1.2, 5)
    g += use("rs", 290, 24, 1.3)
    g += use("dzf", 400, 74, 1.05)
    g += "".join(twinkle(x, y, s, "#fff", 2.2 + i % 3 * .5, i * .4) for i, (x, y, s) in enumerate(((96, 64, 2.6), (210, 56, 2.2), (318, 62, 3), (440, 62, 2.4), (548, 74, 2.2))))
    return g


def side_svg():
    g = line("M20 0C14 30 26 56 18 90S24 136 20 164", "#3a5a2a", 1)
    for k, (y, s) in enumerate(((10, 1.1), (30, 1), (52, .9), (74, .8), (98, .7), (122, .55), (146, .45))):
        x = 20 + 3 * math.sin(k * 1.5)
        g += f'<path d="M{f1(x)} {y}c{3 * (1 if k % 2 else -1)} -3 {6 * (1 if k % 2 else -1)} -3 {7 * (1 if k % 2 else -1)} -1" stroke="#3f8a3a" stroke-width="2" fill="none" stroke-linecap="round"/>'
        g += use("js" if k % 2 == 0 else "jb", x + (5 if k % 2 else -5), y + 3, s, k * 40)
    return f'<g {an("fsway", 4.4, 0, "20px 0px", "infinite alternate")}>{g}</g>'


def bottom_svg():
    return ('<path d="M10 62C30 52 60 52 96 60V70H10Z" fill="#c8884a" opacity=".55" filter="url(#b1)"/>'
            + use("rs", 58, 50, 1.9) + use("rs", 30, 56, 1.1) + use("dtc", 82, 30, 1.2, -20) + twinkle(84, 12, 2.6, "#fff", 2.6))


# ── Effet de profil : coup de vent de sable doré qui traverse le haut, le ciel du Sahara apparaît, un croissant et une étoile
#    se dessinent en points de lumière vert, blanc et rouge, puis s'éteignent ; reste une petite étoile
def scene():
    rnd = random.Random(7)
    g = '<g style="animation:gone 4.8s ease-in forwards">'
    g += '<rect width="300" height="300" fill="url(#vei)" style="animation:inn 1s ease-out .4s both"/>'
    for k in range(34):
        y = rnd.uniform(10, 170)
        x = rnd.uniform(300, 400)
        L = rnd.uniform(10, 40)
        g += (f'<g transform="translate({f1(x)} {f1(y)})"><g style="opacity:0;animation:gust {f1(rnd.uniform(1.1, 1.7))}s cubic-bezier(.4,.1,.6,.9) {f1(rnd.uniform(0, .9))}s both">'
              f'<path d="M0 0H{f1(L)}" stroke="#ffd48a" opacity=".8" stroke-width="{f1(rnd.uniform(1, 2.6))}" stroke-linecap="round"/><circle r="{f1(rnd.uniform(.8, 1.8))}" fill="#ffe2a0"/></g></g>')
    g += "".join(f'<g style="opacity:0;animation:inn .6s ease-out {f1(1.1 + i * .08)}s both">' + twinkle(x, y, s, "#fff", 2 + i % 3 * .5, i * .3) + "</g>"
                 for i, (x, y, s) in enumerate(((150, 26, 2.4), (290, 30, 2), (276, 150, 2.2), (140, 120, 1.8), (180, 160, 2), (120, 60, 1.6), (296, 96, 1.8))))
    cx, cy, R = 214, 88, 44
    pts = [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in range(40, 330, 18)]
    pts += [(cx + 14 + 32 * math.cos(math.radians(a)), cy + 32 * math.sin(math.radians(a))) for a in range(-110, 120, 22)][::-1]
    for k, (x, y) in enumerate(pts):
        g += f'<g transform="translate({f1(x)} {f1(y)})"><g style="opacity:0;animation:pop .5s cubic-bezier(.2,1.6,.4,1) {f1(1.5 + k * .04)}s both">' + use("lgd" if k % 3 else "lrd") + "</g></g>"
    st = [(cx + 34 + 16 * math.cos(math.radians(-90 + i * 72)), cy + 16 * math.sin(math.radians(-90 + i * 72))) for i in range(5)]
    for k in range(5):
        a, b = st[k], st[(k + 2) % 5]
        g += (f'<path d="M{f1(a[0])} {f1(a[1])}L{f1(b[0])} {f1(b[1])}" stroke="#ff4a62" stroke-width="2.2" stroke-linecap="round" '
              f'style="opacity:0;animation:inn .3s ease-out {f1(2.5 + k * .1)}s both"/>')
    g += f'<circle cx="{cx + 10}" cy="{cy}" r="70" fill="url(#lg)" opacity=".25" style="opacity:0;animation:fwo 1.6s ease-out 2.6s both"/>'
    g += "</g>"
    g += ('<g style="opacity:0;animation:calm 5.2s ease-out forwards"><g opacity=".3">' + f'<g {an("bob", 5)}>'
          f'<path d="{star5(7, 2.8, 5, -90, 270, 28)}" fill="#fff"/></g>' + twinkle(246, 18, 2.2, "#fff", 3) + "</g></g>")
    return g


# ── Bandeau : dunes du Sahara au couchant (trois plans, crêtes éclairées), arche de roche à gauche, oasis à droite,
#    caravane sur la crête, grand drapeau qui flotte au centre sur la dune
def banner():
    g = '<rect width="800" height="240" fill="url(#sky)"/>'
    g += f'<circle cx="250" cy="150" r="110" fill="url(#sun)" {an("glow", 6)}/><circle cx="250" cy="150" r="28" fill="#fff4d6"/>'
    g += '<path d="M0 150C120 130 220 140 320 146S520 126 640 136S760 150 800 144V240H0Z" fill="url(#dn1)" opacity=".8" filter="url(#b1)"/>'
    g += '<path d="M40 170C40 120 60 92 84 92S124 120 124 170H108C108 132 98 112 84 112S60 132 60 170Z" fill="#7a3a24"/><path d="M60 100C70 92 90 90 104 100" stroke="#ffb07a" stroke-width="2" fill="none" opacity=".7"/>'
    g += '<path d="M0 180C100 158 220 166 330 176S520 150 640 160S760 176 800 172V240H0Z" fill="url(#dn2)"/>'
    g += '<path d="M330 176C420 160 520 150 640 160" fill="none" stroke="#ffd09a" stroke-width="1.6" opacity=".8"/>'
    camel = '<path d="M0 0V-7C-1 -10 2 -14 6 -14C8 -18 12 -18 14 -14C16 -15 18 -14 19 -12L22 -17L25 -17L25 -15L23 -15L21 -9C20 -7 19 -7 19 -7V0H17.5V-6H8V0H6.5V-6.5C5 -6 3 -6 2 -7V0Z" fill="#3a1a10"/>'
    g += f'<g {an("walk", 30, 0, None, "infinite alternate")}>' + "".join(f'<g transform="translate({x} {y})">{camel}</g>' for x, y in ((560, 156), (588, 154), (616, 156))) + "</g>"
    g += '<path d="M0 206C120 186 260 196 400 200S640 182 800 196V240H0Z" fill="url(#dn3)"/>'
    g += '<path d="M0 206C120 186 260 196 400 200S640 182 800 196" fill="none" stroke="#ffb07a" stroke-width="1.4" opacity=".7"/>'
    for x, y, s, d in ((700, 214, 1.5, 0), (740, 220, 1.1, 1), (660, 222, .9, 2)):
        g += (f'<path d="M{x} {y}C{x + 2} {y - 20 * s} {x - 2} {y - 40 * s} {x + 3} {y - 56 * s}" stroke="url(#trk)" stroke-width="{f1(3 * s)}" fill="none"/>'
              + palm_crown(x + 3, y - 56 * s, s * .9, (150, 190, 230, 280, 320, 0, 30), 5, d))
    g += '<ellipse cx="700" cy="226" rx="50" ry="5" fill="#5ab0c8" opacity=".6"/>'
    g += f'<g transform="translate(400 206) scale(2.6)">' + use("dzf") + "</g>"
    g += "".join(twinkle(x, y, s, "#fff", 2.6 + i * .3, i * .5) for i, (x, y, s) in enumerate(((520, 30, 2), (620, 50, 1.6), (700, 24, 2.2), (760, 70, 1.4))))
    return g


def cursor():
    """Drapeau plissé sur mât doré, hotspot en haut du mât (en haut à gauche)."""
    return '<defs><linearGradient id="flp" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8a5a10"/><stop offset="0.4" stop-color="#ffe08a"/><stop offset="0.7" stop-color="#fff6d0"/><stop offset="1" stop-color="#b07a1a"/></linearGradient><linearGradient id="flf" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity="0.12"/><stop offset="0.22" stop-color="#fff" stop-opacity="0.22"/><stop offset="0.45" stop-color="#000" stop-opacity="0.2"/><stop offset="0.68" stop-color="#fff" stop-opacity="0.18"/><stop offset="0.86" stop-color="#000" stop-opacity="0.14"/><stop offset="1" stop-color="#000" stop-opacity="0.04"/></linearGradient><clipPath id="dzc"><rect x="4" y="0" width="11.8" height="20"/></clipPath></defs><path d="M5 3.6C10 2 15 5.6 20 4.1 22.6 3.3 24.6 3.1 26.6 3.6V16.6C24.6 16.1 22.6 16.3 20 17.1 15 18.6 10 15 5 16.6Z" fill="#000" opacity=".28" stroke="none" transform="translate(.7 .9)"/><rect x="2.8" y="2" width="2.4" height="25" rx="1.1" fill="url(#flp)" stroke="#5a3a0a" stroke-width=".6"/><path d="M5 3.6C10 2 15 5.6 20 4.1 22.6 3.3 24.6 3.1 26.6 3.6V16.6C24.6 16.1 22.6 16.3 20 17.1 15 18.6 10 15 5 16.6Z" fill="#f7f9ff" stroke="none"/><path d="M5 3.6C10 2 15 5.6 20 4.1 22.6 3.3 24.6 3.1 26.6 3.6V16.6C24.6 16.1 22.6 16.3 20 17.1 15 18.6 10 15 5 16.6Z" fill="#0f8a3e" stroke="none" clip-path="url(#dzc)"/><path d="M17.9 6.9A3.9 3.9 0 1 0 17.9 14.3 3.1 3.1 0 1 1 17.9 6.9Z" fill="#d81e34" stroke="none"/><path d="M20.2 10 19.2 10.8 19.5 12.1 18.4 11.4 17.3 12.1 17.6 10.8 16.6 10 17.9 10 18.4 8.7 18.9 10Z" fill="#d81e34" stroke="none"/><path d="M5 3.6C10 2 15 5.6 20 4.1 22.6 3.3 24.6 3.1 26.6 3.6V16.6C24.6 16.1 22.6 16.3 20 17.1 15 18.6 10 15 5 16.6Z" fill="url(#flf)" stroke="none"/><path d="M5 3.6C10 2 15 5.6 20 4.1 22.6 3.3 24.6 3.1 26.6 3.6V16.6C24.6 16.1 22.6 16.3 20 17.1 15 18.6 10 15 5 16.6Z" fill="none" stroke="#0a3a1a" stroke-width=".7"/><path d="M6 4.6C9.6 3.4 13 4.8 16.4 5" fill="none" stroke="#fff" stroke-opacity="0.7" stroke-width="0.6" stroke-linecap="round" stroke-linejoin="round"/><circle cx="4" cy="2.2" r="1.9" fill="url(#flp)" stroke="#5a3a0a" stroke-width=".6"/><circle cx="3.4" cy="1.6" r=".6" fill="#fff" stroke="none"/>'


def sprite(left):
    """Empreinte de pied nu dans le sable, orientée vers la droite (gauche / droite en alternance)."""
    sy = -1 if left else 1
    toes = "".join(f'<ellipse cx="{f1(x)}" cy="{f1(y * sy)}" rx="1.3" ry="1.1"/>' for x, y in ((7.6, 3.2), (8.2, 1), (8, -1.2), (7.2, -3), (6, -4.4)))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-12 -12 24 24"><g fill="#b8844a" opacity=".85">'
            f'<path d="M-8 {f1(1 * sy)}C-8 {f1(-3 * sy)} -2 {f1(-4 * sy)} 3 {f1(-3 * sy)}C6 {f1(-2 * sy)} 6 {f1(3 * sy)} 2 {f1(3.6 * sy)}C-2 {f1(4 * sy)} -8 {f1(4.4 * sy)} -8 {f1(1 * sy)}Z" transform="translate(0 {f1(3 * sy)})"/>'
            f'{toes}</g></svg>')


# ── v4 : effet « Les fresques du Tassili » : une paroi de grès ocre sort de l'ombre, une lueur de torche la balaie, des peintures
#    rupestres apparaissent sur son passage (girafe, bœufs, antilope, spirales, mains), s'animent et marchent, puis le vent de sable
#    efface la paroi ; il reste une petite girafe ocre.
import random as _rnd
from v4kit_c import BAN_H, P as cP, L as cL, bez, blob, fade, noise, once, pcard_css, pfx_css, ridge, smooth, sv as csv, taper  # noqa: E402

OCH, OCW = "#a8401e", "#f2e2c4"
GIRAFE = ('<path d="M0 0L2-4L14-4L18-2L19 10H17.6L16.4 2L14 3L13 10H11.6L11 3L4 2L3.4 10H2L1.6 2L-1 1Z" fill="{c}"/>'
          '<path d="M14-4L22-30L25-31L27-29L24-28L18-3Z" fill="{c}"/><path d="M23-31L22-34M25-31L25.4-34" stroke="{c}" stroke-width=".9"/>'
          '<path d="M0 0L-4 6" stroke="{c}" stroke-width=".9"/>')
BOEUF = ('<path d="M0 0C4-4 18-5 24-2L28-6L32-5L30-1L28 2L26 10H24.6L23.6 4L20 5L19 10H17.6L17 5L7 5L6 10H4.6L4 5L2 5L1 10H-.4L-.6 3Z" fill="{c}"/>'
         '<path d="M28-6C30-11 34-12 36-10M30-6C33-9 37-8 38-6" fill="none" stroke="{c}" stroke-width="1.1"/><path d="M0 0L-3 8" stroke="{c}" stroke-width=".8"/>'
         '<path d="M8-2C10 0 14 0 16-2" fill="none" stroke="#f2e2c4" stroke-width="1.2" opacity=".8"/>')
ANTI = ('<path d="M0 0C4-3 12-3 16-1L20-5L22-4L20 0L19 8H18L17 2L14 3L13 8H12L12 3L5 3L4 8H3L3 2L1 2L0 8H-1L-1 1Z" fill="{c}"/>'
        '<path d="M20-5L18-12M21-5L20-12" stroke="{c}" stroke-width=".8"/>')
HAND = '<path d="M0 0C-3-2-4-6-3-9L-3-15C-3-16-1-16-1-15L-1-10L0-17C0-18 2-18 2-17L2-10L3-16C3-17 5-17 5-16L5-9L6-14C6-15 8-15 8-14L7-6C7-2 4 1 0 0Z" fill="{c}"/>'
FX_DEFS = dict(DEFS, **dd(
    '<clipPath id="xcw"><path d="' + 'M128 0H310V178C290 184 268 176 246 182C222 188 196 178 172 184L160 150C150 132 152 116 140 100C132 86 136 64 126 48C120 30 126 14 128 0Z' + '"/></clipPath>',
    lg("xwl", "#d89a62", "#c07a44", "#9a5a30", "#6a3a1e", x2=.3, y2=1), lg("xov", ("#2a1206", 0), ("#2a1206", .75)), lg("xlt", ("#ffe2b0", .35), ("#ffe2b0", 0), x2=1, y2=.4),
    rg("xtc", ("#ffe2a0", .7), ("#ffb35a", .3), ("#ffb35a", 0)),
    rg("xsh", ("#1a0a04", .7), ("#1a0a04", .3), ("#1a0a04", 0), cx=.7, cy=.4, r=.7),
    noise("xgn", .03, .35, 4, 5, (.22, .09, .03), (-.35, .6), "turbulence"), noise("xgf", .9, .9, 2, 8, (.15, .06, .02), (-.1, .45)),
))
EFX = ("@keyframes dark{0%{opacity:0}15%{opacity:1}80%{opacity:1}100%{opacity:0}}"
       "@keyframes wall{0%{transform:scale(.9);opacity:0}100%{transform:none;opacity:1}}"
       "@keyframes torch{0%{transform:translate(-120px,30px);opacity:0}15%{opacity:1}85%{opacity:1}100%{transform:translate(120px,-10px);opacity:0}}"
       "@keyframes paint{0%{opacity:0}100%{opacity:.92}}"
       "@keyframes walk{0%{transform:none}100%{transform:translateX(var(--w))}}"
       "@keyframes step{0%,100%{transform:translateY(0)}50%{transform:translateY(-1.2px)}}"
       "@keyframes sand{0%{transform:none;opacity:1}100%{transform:translate(-160px,-24px) skewX(-20deg);opacity:0}}"
       "@keyframes grain{0%{transform:none;opacity:0}20%{opacity:.9}100%{transform:translate(var(--x),var(--y));opacity:0}}"
       "@keyframes last{from{opacity:0}to{opacity:.3}}"
       "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
WALL_D = "M128 0H310V178C290 184 268 176 246 182C222 188 196 178 172 184L160 150C150 132 152 116 140 100C132 86 136 64 126 48C120 30 126 14 128 0Z"
STRATA = "".join(cL(smooth([(x, y + (x * k) % 5) for x in range(120, 320, 24)]), c, w, o) for k, (y, c, w, o) in enumerate(((22, "#6a3a1e", 1.6, .5), (40, "#f0c08a", 1, .5), (62, "#6a3a1e", 2.4, .45), (96, "#f0c08a", 1, .4), (118, "#5a2a14", 1.8, .5), (150, "#5a2a14", 2.6, .5), (166, "#f0c08a", .8, .4))))
LEDGE = '<path d="M160 150C200 142 260 148 310 140V182C268 176 222 188 172 184Z" fill="url(#xov)"/>'
r = _rnd.Random(41)
cracks = "".join(cL(smooth([(x, y), (x + r.uniform(-8, 8), y + 14), (x + r.uniform(-12, 12), y + 30)]), "#3a1a0a", r.uniform(.8, 1.6), .55)
                 for x, y in ((150, 10), (214, 0), (292, 60), (186, 104), (258, 100), (300, 130), (144, 70)))
FIGS = [  # (gabarit, x, y, échelle, apparition, marche)
    (GIRAFE, 168, 92, 1.5, 1.2, 20), (BOEUF, 196, 132, 1.2, 1.5, 18), (BOEUF, 246, 140, 1, 1.75, 12),
    (ANTI, 236, 84, 1.2, 1.95, 20), (GIRAFE, 276, 110, 1, 2.15, 8),
]
figs = ""
for k, (tpl, x, y, s, t0, w) in enumerate(FIGS):
    c = OCH if k % 2 == 0 else "#7a2a10"
    figs += (f'<g transform="translate({x} {y}) scale({s})"><g {once("paint", .5, t0, "ease-out")}><g style="--w:{w / s:.0f}px;animation:walk 1.4s ease-in-out 2.7s both">'
             f'<g style="animation:step .35s ease-in-out 2.7s 4">' + tpl.format(c=c) + "</g></g></g></g>")
figs += "".join(f'<g transform="translate({x} {y}) rotate({a})"><g {once("paint", .4, t0, "ease-out")}>' + HAND.format(c=c) + "</g></g>"
                for x, y, a, t0, c in ((158, 46, -10, 1.0, OCW), (292, 40, 14, 2.3, OCH), (298, 166, -6, 2.0, OCW)))
figs += "".join(f'<g {once("paint", .4, t0, "ease-out")}>' + cL(f"M{x} {y}m-1 0a1 1 0 1 1 2 0a3 3 0 1 1-5 0a5 5 0 1 1 8 0a7 7 0 1 1-11 0", c, 1.4) + "</g>"
                for x, y, t0, c in ((210, 34, 1.4, OCW), (300, 86, 2.4, OCH)))
figs += "".join(f'<g {once("paint", .3, 1.6 + k * .1, "ease-out")}><circle cx="{x}" cy="{y}" r="1.6" fill="{OCW}"/></g>' for k, (x, y) in enumerate(((180, 70), (186, 74), (192, 70), (250, 64), (256, 60))))
grains = "".join(f'<circle cx="{r.uniform(120, 320):.0f}" cy="{r.uniform(10, 220):.0f}" r="{r.uniform(.6, 1.8):.1f}" fill="#e8b878" '
                 f'style="--x:{r.uniform(-200, -80):.0f}px;--y:{r.uniform(-40, 10):.0f}px;animation:grain {r.uniform(1, 1.6):.1f}s ease-out {3.9 + r.uniform(0, .5):.2f}s both"/>' for _ in range(40))
fx = (f'<rect width="300" height="300" fill="url(#xsh)" {once("dark", 5.2, 0, "linear")}/>'
      + f'<g {once("sand", 1.2, 3.9, "cubic-bezier(.5,0,.8,.4)")}><g {once("wall", .8, .1, "ease-out", box=True)}>'
      + f'<path d="{WALL_D}" fill="url(#xwl)" stroke="#3a1a0a" stroke-width="1.6"/><g clip-path="url(#xcw)"><rect width="320" height="200" filter="url(#xgn)"/><rect width="320" height="200" filter="url(#xgf)"/>' + STRATA + LEDGE + f'<path d="{WALL_D}" fill="url(#xlt)"/></g>' + cracks
      + figs + f'<circle cx="200" cy="110" r="70" fill="url(#xtc)" {once("torch", 2.4, .7, "ease-in-out")}/></g></g>' + grains
      + f'<g {once("last", 1, 4.8)}><g transform="translate(256 52) scale(.9)">' + GIRAFE.format(c=OCH) + "</g></g>")
FX_SV = csv(fx, "0 0 300 300", FX_DEFS, EFX, "preserveAspectRatio='xMidYMid slice'", prec=0)

# ── v4 : carte de profil « La Casbah au couchant » : maisons blanches en cascade jusqu'à la baie, terrasses, portes en arc,
#    volets bleus, palmier, golfe et cap au loin ; en bas, zellige sombre aux étoiles à huit branches, cruche kabyle et jasmin.
PC_DEFS = dd(
    lg("psk", "#3a4e7a", "#9a8aa0", "#f0a878", "#ffd69a"),
    rg("psn", ("#fff2c8", .9), ("#ffc070", .3), ("#ffc070", 0)),
    lg("psea", "#7fa8c8", "#3a6a98", "#1e4470"),
    lg("pw1", "#fff8ec", "#f4e6d0", "#e2cfb2"),
    lg("pw2", "#b8b4c8", "#8a88a4"),
    lg("phl", "#8a7a6a", "#5a4a3e"),
    fade("pfd", .66, .98),
    noise("pgr", .9, .9, 2, 6, (.3, .2, .1), (-.1, .22)),
)


def house(x, y, w, h, seed):
    rr = _rnd.Random(seed)
    sd = w * .3
    out = (f'<path d="M{x + w} {y}l{sd:.0f} -{sd * .5:.0f}v{h}l-{sd:.0f} {sd * .5:.0f}Z" fill="#9c98b0"/>'
           f'<path d="M{x} {y + h}V{y}l{sd:.0f} -{sd * .5:.0f}h{w}l-{sd:.0f} {sd * .5:.0f}V{y + h}Z" fill="#f5e9d6"/>'
           f'<path d="M{x} {y}h{w}" stroke="#fffaf0"/>')
    if rr.random() < .55:
        dx = x + rr.uniform(.2, .6) * w
        out += f'<path d="M{dx:.0f} {y + h}v-{h * .4:.0f}a{w * .1:.1f} {w * .1:.1f} 0 0 1 {w * .2:.1f} 0v{h * .4:.0f}Z" fill="#3a2a24"/>'
    for _ in range(rr.randint(1, 2)):
        wx, wy = x + rr.uniform(.1, .7) * w, y + rr.uniform(.15, .4) * h
        out += f'<rect x="{wx:.0f}" y="{wy:.0f}" width="{w * .14:.1f}" height="{h * .2:.1f}" fill="{rr.choice(("#2f6fa8", "#1e4a7a", "#3a2a24", "#2f6fa8"))}"/>'
    return out


rows = ""
for row in range(7):
    y = 70 + row * 22
    x0 = 300 - row * 26
    rr = _rnd.Random(row)
    x = x0
    while x < 470:
        w = rr.uniform(16, 26) + row * 2.2
        h = rr.uniform(12, 20) + row * 1.6
        rows += house(round(x), round(y - rr.uniform(0, 6)), round(w), round(h), row * 31 + int(x))
        x += w * rr.uniform(.8, 1.05)
PALM = (cP(taper(bez((0, 0), (-4, -30), (4, -56), (-2, -84), 8), 5, 3, .3, 2), "#5a3a1e")
        + "".join(cP(f"M-2-84C{10 * c:.0f} {-96 + s * 4:.0f} {24 * c:.0f} {-90 + s * 10:.0f} {34 * c:.0f} {-74 + s * 12:.0f}C{22 * c:.0f} {-84 + s * 6:.0f} {10 * c:.0f} {-86 + s:.0f} -2 -84Z", "#2f5a2a", "#1a3a1a", .5)
                  for c, s in ((1, 0), (-1, 0), (1, 2), (-1, 2), (.6, -2), (-.6, -2))))
PC_TOP = ('<rect width="440" height="240" fill="url(#psk)"/><circle cx="150" cy="122" r="96" fill="url(#psn)"/><circle cx="150" cy="128" r="18" fill="#fff4d6"/>'
          + '<path d="M-10 128Q60 118 120 124T260 126V134H-10Z" fill="#8a7aa0" opacity=".8"/>'
          + '<rect y="132" width="440" height="108" fill="url(#psea)"/><path d="M110 140h80M124 148h52M136 156h28" stroke="#fff2c8" stroke-width="1.6" stroke-linecap="round" opacity=".75"/>'
          + "".join(f'<path d="M{x} {y}l12 0l-3 3h-7Z" fill="#3a2a24"/><path d="M{x + 6} {y}v-8l5 7Z" fill="#fff8ec"/>' for x, y in ((60, 170), (210, 190), (120, 210)))
          + f'<path d="{ridge(240, 460, 92, 10, 3, 30, 260)}" fill="url(#phl)"/>'
          + rows + f'<g transform="translate(262 236)">{PALM}</g>'
          + '<path d="M222 240L246 224H470V240Z" fill="#c4b49a"/>'
          + "".join(cL(smooth([(x, y), (x + 6, y - 8), (x + 14, y - 10)]), "#c0355a", 2.6, .9) for x, y in ((330, 232), (346, 236), (390, 230)))
          + '<rect width="440" height="240" filter="url(#pgr)"/>')
PC_TOP_SV = csv(f'<g mask="url(#pfd)">{PC_TOP}</g>', "0 0 440 240", PC_DEFS, "", "preserveAspectRatio='xMidYMax slice'", prec=0)
star8 = "M0-14L4-6L13-5L7 1L9 10L0 6L-9 10L-7 1L-13-5L-4-6Z"
STAR8 = "M0-15L5.5-5.5L15 0L5.5 5.5L0 15L-5.5 5.5L-15 0L-5.5-5.5Z"
tile = '<rect width="400" height="420" fill="url(#pzt)"/>'
MAT_DEFS = dd('<pattern id="pzt" patternUnits="userSpaceOnUse" width="80" height="80">' + "".join(f'<path d="{STAR8}" transform="translate({x} {y})" fill="{c}" stroke="#b8933a" stroke-width=".9"/><rect x="{x - 7}" y="{y - 7}" width="14" height="14" transform="rotate(45 {x} {y})" fill="none" stroke="#b8933a" stroke-width=".6"/>' for x, y, c in ((0, 0, "#0f3a30"), (80, 0, "#0f3a30"), (0, 80, "#0f3a30"), (80, 80, "#0f3a30"), (40, 40, "#12304a"), (40, 0, "#2a1a14"), (0, 40, "#2a1a14"), (80, 40, "#2a1a14"), (40, 80, "#2a1a14"))) + "</pattern>", noise("pzn", .7, .7, 2, 4, (0, 0, 0), (0, .45)), rg("pmv", ("#000", .1), ("#000", .4), ("#000", .8)))
PC_MAT = ('<rect width="400" height="420" fill="#0d1a18"/>' + f'<g opacity=".55">{tile}</g>'
          + '<rect width="400" height="420" filter="url(#pzn)"/><rect width="400" height="420" fill="url(#pmv)"/>')
PC_MAT_SV = csv(PC_MAT, "0 0 400 420", MAT_DEFS, "", "preserveAspectRatio='xMidYMid slice'", prec=0)
JUG = ('<ellipse cx="46" cy="92" rx="30" ry="4" fill="#000" opacity=".45"/>'
       '<path d="M38 20H54L52 30C66 36 72 52 70 66C68 80 60 90 46 92C32 90 24 80 22 66C20 52 26 36 40 30Z" fill="#efe0c4" stroke="#6a3a1a" stroke-width="1.2"/>'
       '<path d="M54 34C66 30 72 40 66 50" fill="none" stroke="#6a3a1a" stroke-width="3"/><path d="M54 34C66 30 72 40 66 50" fill="none" stroke="#efe0c4" stroke-width="1.6"/>'
       '<path d="M25 52H67M23 70H69" stroke="#1a1010" stroke-width="1.6"/>'
       + "".join(f'<path d="M{x} 52l5 9l5-9Z" fill="#b8401e"/><path d="M{x + 1} 70l4-7l4 7" fill="none" stroke="#1a1010" stroke-width="1"/>' for x in range(26, 66, 10))
       + '<path d="M30 76l4 6l4-6l4 6l4-6l4 6l4-6l4 6" fill="none" stroke="#b8401e" stroke-width="1.2"/><path d="M40 30H52" stroke="#b8401e" stroke-width="2"/>'
       + '<path d="M30 42C32 36 36 33 40 32" stroke="#fffaf0" stroke-width="2" fill="none" opacity=".7"/>'
       + cL("M70 30C80 22 88 20 96 22", "#2a5a24", 1.2) + use("js", 84, 22, 1.4) + use("js", 94, 26, 1.1) + use("jb", 76, 24, 1.3) + use("js", 72, 14, 1))
PC_CORNER = csv(JUG, "16 4 88 92", DEFS)
SWEEP = csv('<rect width="60" height="10" fill="url(#g)"/>', "0 0 60 10", dd(lg("g", ("#fff2c8", 0), ("#fff2c8", .5), ("#fff2c8", 0), x2=1, y2=0)), "", "preserveAspectRatio='none'")
PC_CSS = pcard_css("dz-defile", PC_TOP_SV, PC_MAT_SV, "#0d1a18", PC_CORNER, "right 14px bottom 48px/64px auto", SWEEP,
                   "@keyframes dz-sweep{0%,30%{transform:translateX(-60%) skewX(-25deg);opacity:0}45%{opacity:.8}75%{transform:translateX(140%) skewX(-25deg);opacity:0}100%{opacity:0}}",
                   f"top:0;height:calc(.8 * {BAN_H});left:30%;right:auto;width:40%;bottom:auto;", "dz-sweep 10s ease-in-out infinite")

SL = "preserveAspectRatio='xMidYMin slice'"
CSS = [PC_CSS,
    f'.av.fr-dz-drapeau::before{{inset:-20%;border-radius:0;border:0;background:{S(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;{FRAME_CSS}}}.fr-dz-drapeau::after{{content:none}}',
    '.pfr.pf-dz-fanions{background:none;box-shadow:inset 0 0 0 1px #ffd27a33,inset 0 0 30px #00623322}'
    f'.pfr.pf-dz-fanions::before{{background:{S(top_svg(), "0 0 560 120", SL)} top center/100% 88px no-repeat;filter:drop-shadow(0 3px 3px #100a06aa)}}'
    f'.pfr.pf-dz-fanions::after{{background:{S(side_svg(), "0 0 40 170")} top 66px right 0/30px 128px no-repeat,{S(bottom_svg(), "0 0 100 70")} bottom 2px right 4px/96px 67px no-repeat;'
    'filter:drop-shadow(0 2px 2px #100a06aa)}',
    pfx_css("dz-feux", FX_SV),
    f'.banner.bn-dz-defile{{background:{S(banner(), "0 0 800 240", "preserveAspectRatio=\'xMidYMid slice\'")} center/cover no-repeat}}',
    '.nf-dz-eclat{color:#effff5;text-shadow:0 0 3px #12b45a,0 0 10px #12b45a,0 0 20px #d2103466;animation:dz-glow 3.4s ease-in-out infinite}'
    '@keyframes dz-glow{0%,100%{opacity:1}50%{opacity:.85}}@media (prefers-reduced-motion:reduce){.nf-dz-eclat{animation:none}}',
]


def build():
    return {
        "css": "\n".join(CSS),
        "curs": {"dz-drapeau": [cursor(), 4, 1]},
        "trails": {"dz-fete": {"sprites": [sprite(True), sprite(False)], "size": [8, 10], "vx": [0, 0], "vy": [0, 0], "life": [900, 1300],
                               "orient": True, "seq": True, "blend": "source-over", "shrink": 0, "alpha": .9}},
        "labels": {"frame": [["dz-drapeau", "Drapeau et jasmin"]], "pframe": [["dz-fanions", "Oasis en fête"]],
                   "effect": [["dz-feux", "Les fresques du Tassili"]], "banner": [["dz-defile", "Dunes au couchant"]], "pcard": [["dz-defile", "La Casbah au couchant"]],
                   "name": [["dz-eclat", "Vert éclatant"]], "cur": [["dz-drapeau", "Drapeau sur mât"]], "trail": [["dz-fete", "Pas dans le sable"]]},
        "packs": {"algerie": ["Algérie", "Drapeau qui flotte, palmiers-dattiers, jasmin, roses des sables et dunes du Sahara."]},
        "hero": {"algerie": ["bn-dz-defile", "Nouveau"]},
        "en": {"Drapeau et jasmin": "Flag and jasmine", "Oasis en fête": "Festive oasis", "Les fresques du Tassili": "The Tassili rock paintings", "La Casbah au couchant": "The Casbah at sunset",
               "Dunes au couchant": "Dunes at sunset", "Vert éclatant": "Bright green", "Drapeau sur mât": "Flag on a pole",
               "Pas dans le sable": "Footprints in the sand", "Algérie": "Algeria", "Nouveau": "New",
               "Drapeau qui flotte, palmiers-dattiers, jasmin, roses des sables et dunes du Sahara.": "Waving flag, date palms, jasmine, desert roses and Sahara dunes."},
    }


if __name__ == "__main__":
    write(build(), "algerie")
