"""Pack « Israël » v3 : fête bleu et blanc. Drapeau en tissu qui ondule (plis ombrés), rubans de soie bleu et blanc, branche de grenadier
en fruits et en fleurs, spectacle de drones lumineux qui dessinent un cœur, plage de la Méditerranée au coucher du soleil avec montgolfières.
Seulement le drapeau, ses couleurs et des paysages : aucune personne réelle, aucun symbole politique ou militaire. Écrit packs/israel.js.
Lancer : .venv/Scripts/python.exe tools/pack_israel.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_d import (FX_STYLE, an, blur, cloud, dd, f1, flag_on_pole, heart_pts, lg, line, raw_svg, rg, spark, star5, sv, twinkle, use, wave_flag, write)  # noqa: E402

BLUE, DBLUE, LBLUE = "#1f5fd6", "#0a2a6e", "#8fc0ff"
FW, FH = 44, 32


def il_flag(w, h):
    """Fond blanc, deux bandes bleues, étoile à six branches (deux triangles en contour) au centre."""
    sw, m = h * .15, h * .1
    cx, cy, r = w / 2, h / 2, h * .2
    tri = lambda a0: "M" + "L".join(f"{f1(cx + r * math.cos(math.radians(a0 + k * 120)))} {f1(cy + r * math.sin(math.radians(a0 + k * 120)))}" for k in range(3)) + "Z"
    return (f'<rect width="{w}" height="{h}" fill="#fbfdff"/><rect y="{f1(m)}" width="{w}" height="{f1(sw)}" fill="{BLUE}"/>'
            f'<rect y="{f1(h - m - sw)}" width="{w}" height="{f1(sw)}" fill="{BLUE}"/>'
            f'<path d="{tri(-90)}{tri(90)}" fill="none" stroke="{BLUE}" stroke-width="{f1(h * .045)}" stroke-linejoin="miter"/>')


DEFS = dd(
    f'<pattern id="ilp" patternUnits="userSpaceOnUse" width="{FW}" height="{FH}">{il_flag(FW, FH)}</pattern>',
    lg("pole", "#fff3c0", "#e2b04a", "#8a5a12", x1=0, y1=0, x2=1, y2=0),
    lg("rb", "#cfe4ff", "#3b82f6", "#1e4fb8", "#0a2a6e"), lg("rw", "#ffffff", "#eef4ff", "#b8c8e6"),
    rg("pg", "#ff8a7a", "#e0303a", "#9a1020", "#4a0610", cx=.38, cy=.35, r=.75),
    lg("lfg", "#9ad06a", "#4a9a3a", "#1e5a24"),
    lg("vei", ("#06102e", .7), ("#06102e", .3), ("#06102e", 0), x1=1, y1=0, x2=.1, y2=.9),
    rg("dot", "#ffffff", ("#9cc8ff", .8), ("#3b82f6", 0)), rg("dotw", "#ffffff", ("#ffffff", .7), ("#cfe4ff", 0)),
    lg("sky", "#1a2a6e", "#5a5aa8", "#e88a8a", "#ffc48a", "#ffe8b0"),
    lg("sea", "#f0a07a", "#3a6ab8", "#0e2a6a"), lg("sand", "#f2d2a0", "#c89a66"),
    rg("sun", "#fffbe6", ("#ffd27a", .85), ("#ff9a5a", 0)),
    lg("city", "#4a4a7a", "#2a2a54"),
    lg("bl1", "#ffffff", "#dfe9ff", "#9ab4e6", x1=0, y1=0, x2=1, y2=0), lg("bl2", "#7ab0ff", "#1f5fd6", "#0a2a6e", x1=0, y1=0, x2=1, y2=0),
    blur("b1", 1.2), blur("b3", 3), blur("b8", 8),
    # grenade : fruit rond, couronne, reflet
    '<g id="pm"><circle r="9" fill="url(#pg)" stroke="#5a0a14" stroke-width=".7"/><path d="M-3 -8L-4 -12L-1.5 -10L0 -13L1.5 -10L4 -12L3 -8Z" fill="#c8303a" stroke="#5a0a14" stroke-width=".6"/>'
    '<ellipse cx="-3.4" cy="-3.4" rx="2.6" ry="1.8" fill="#fff" opacity=".45"/><path d="M5 2A7 7 0 0 1 0 8" stroke="#ff9a8a" stroke-width="1" fill="none" opacity=".6"/></g>',
    '<g id="pfl"><path d="M0 0L-4 -9L0 -6L4 -9Z" fill="#ff5a3a" stroke="#8a1a10" stroke-width=".5"/><path d="M-3 -7C-6 -13 6 -13 3 -7" fill="#ff7a4a"/><circle cy="-1" r="1.6" fill="#a8301a"/></g>',
    '<g id="lv"><path d="M0 0C4 -3 11 -3 15 0C11 3 4 3 0 0Z" fill="url(#lfg)" stroke="#1a4a1e" stroke-width=".45"/><path d="M1 0H13" stroke="#1a4a1e" stroke-width=".35" opacity=".6"/></g>',
    '<g id="ilf">' + flag_on_pole("ilp", FW, FH, 50) + "</g>",
    '<g id="dr"><circle r="5" fill="url(#dot)"/><circle r="1.3" fill="#fff"/></g>',
    '<g id="drw"><circle r="5" fill="url(#dotw)"/><circle r="1.3" fill="#fff"/></g>',
    # montgolfière bleu et blanc
    '<g id="bal"><path d="M0 -24C14 -24 20 -12 18 -2C16 8 6 14 3 18H-3C-6 14 -16 8 -18 -2C-20 -12 -14 -24 0 -24Z" fill="url(#bl1)" stroke="#6a7aa8" stroke-width=".5"/>'
    '<path d="M0 -24C6 -24 8 -12 7 -2C6 8 2 14 1 18H-1C-2 14 -6 8 -7 -2C-8 -12 -6 -24 0 -24Z" fill="url(#bl2)"/>'
    '<path d="M-3 18L-2.4 23M3 18L2.4 23" stroke="#5a3a2a" stroke-width=".5"/><rect x="-2.6" y="23" width="5.2" height="3.6" rx=".6" fill="#8a5a3a"/></g>',
)
STYLE = FX_STYLE + ("@keyframes dr{from{transform:translate(var(--x),var(--y));opacity:0}to{transform:none;opacity:1}}"
                    "@keyframes scat{0%{transform:none;opacity:1}100%{transform:translate(var(--x),var(--y));opacity:0}}"
                    "@keyframes beat{0%,100%{transform:scale(1)}50%{transform:scale(1.06)}}"
                    "@keyframes rib{0%{transform:rotate(-4deg) translateY(0)}100%{transform:rotate(4deg) translateY(1px)}}"
                    "@keyframes float{0%{transform:translate(0,0)}100%{transform:translate(8px,-10px)}}")


def S(inner, vb, extra=""):
    return sv(inner, vb, DEFS, STYLE, extra)


def ribbon(d, w=4, col="url(#rb)", hi="#cfe4ff"):
    """Ruban de soie : trait épais dégradé + liseré clair (lumière de bord)."""
    return (f'<path d="{d}" fill="none" stroke="#0a1a4a" stroke-width="{f1(w + 1.2)}" stroke-linecap="round" opacity=".35" transform="translate(0 1.2)"/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{hi}" stroke-width="{f1(w * .25)}" stroke-linecap="round" opacity=".8" transform="translate(-.4 -{f1(w * .3)})"/>')


def ribbons(d1, d2, w=4, delay=0, origin="0 0"):
    return f'<g {an("rib", 3.4, -delay, origin, "infinite alternate")}>' + ribbon(d1, w) + ribbon(d2, w * .85, "url(#rw)", "#ffffff") + "</g>"


def pom_branch(x, y, rot, s, fruits, flowers, leaves=7):
    g = f'<g transform="translate({f1(x)} {f1(y)}) rotate({rot}) scale({s:.2f})">'
    g += '<path d="M0 0C20 -4 40 4 64 0" fill="none" stroke="#5a3a24" stroke-width="2.2" stroke-linecap="round"/>'
    g += "".join(use("lv", 6 + i * 8.5, (-1 if i % 2 else 1), .9 - i * .04, -38 if i % 2 else 36) for i in range(leaves))
    g += "".join(use("pm", fx, fy, fs) for fx, fy, fs in fruits)
    g += "".join(use("pfl", fx, fy, fs, fr) for fx, fy, fs, fr in flowers)
    return g + "</g>"


# ── Avatar : petit drapeau qui flotte sur un mât doré planté en haut à gauche, rubans bleu et blanc qui ondulent à droite
FRAME = (use("ilf", 2, 22, .95)
         + ribbons("M70 -10C96 -12 112 4 106 22S118 50 122 58", "M78 -4C100 0 108 14 102 30S110 54 112 64", 3.6, 0, "70px -10px")
         + use("pm", 112, 6, .65) + use("pfl", 96, -12, .7, 20)
         + twinkle(40, -14, 2.6, "#fff", 2.4) + twinkle(-12, 48, 2.2, LBLUE, 2.8, 1))
FRAME_CSS = "-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px #8fc0ff77) drop-shadow(0 2px 2px #06103088)"


# ── Cadre de profil : branche de grenadier chargée de fruits et de fleurs, rubans de soie qui s'y entrelacent, petit drapeau à droite
def top_svg():
    g = '<path d="M0 0H560V34Q420 60 280 42T0 40Z" fill="#06102e" opacity=".5" filter="url(#b3)"/>'

    g += ribbons("M-10 10C60 40 120 6 190 24S300 50 380 22S500 4 570 30", "M-10 20C70 46 130 18 200 34S310 56 390 32S510 14 570 42", 5, 0, "280px 20px")
    g += pom_branch(-6, 12, 8, 1.7, ((22, 10, 1.2), (52, 8, .8)), ((36, -4, 1, -20), (60, -2, .8, 30)))
    g += pom_branch(120, 18, -6, 1.5, ((30, 10, 1), (58, 6, 1.25)), ((12, -4, .9, -30), (46, -6, .8, 10)))
    g += pom_branch(250, 26, 12, 1.4, ((24, 12, .9),), ((40, -4, 1, 20), (10, 6, .7, 160)), 6)
    g += pom_branch(330, 20, -10, 1.6, ((34, 10, 1.3), (12, 12, .8)), ((54, -4, .9, 30),))
    g += pom_branch(566, 14, 186, 1.6, ((26, -10, 1.1), (52, -8, .85)), ((40, 4, .9, 200),))
    g += use("ilf", 470, 74, 1.05)
    g += "".join(twinkle(x, y, s, "#fff", 2.2 + i % 3 * .5, i * .4) for i, (x, y, s) in enumerate(((90, 70, 2.6), (220, 76, 2.2), (310, 84, 3), (420, 70, 2.4), (546, 80, 2.2))))
    return g


def side_svg():
    return (ribbons("M20 0C12 30 28 56 18 90S24 136 20 164", "M24 0C30 26 14 60 24 92S18 132 22 158", 3.4, 0, "20px 0px")
            + use("pfl", 18, 4, 1.1, 10))


def bottom_svg():
    half = ('<g transform="translate(58 46)"><path d="M-14 0A14 14 0 0 0 14 0Z" fill="url(#pg)" stroke="#5a0a14" stroke-width=".8"/>'
            '<ellipse rx="14" ry="4" fill="#f8e0d0" stroke="#5a0a14" stroke-width=".6"/>'
            + "".join(f'<ellipse cx="{f1(x)}" cy="{f1(y)}" rx="1.6" ry="1.2" fill="#d8202e"/><circle cx="{f1(x - .5)}" cy="{f1(y - .4)}" r=".4" fill="#fff"/>'
                      for x, y in ((-9, 0), (-5, -1.6), (-1, 1.2), (3, -1.4), (7, .6), (10, -1), (-6, 1.8), (1, -2.4), (5, 2)))
            + "</g>")
    return use("lv", 30, 50, 1.4, -160) + use("pm", 34, 34, 1.15) + half + twinkle(86, 18, 2.6, "#fff", 2.6) + twinkle(18, 16, 2, LBLUE, 3, 1)


# ── Effet de profil : la nuit tombe en haut à droite, une nuée de drones lumineux arrive de partout et dessine un cœur qui bat,
#    puis éclate en confettis bleu et blanc ; il reste un tout petit cœur de lumières dans le coin
def scene():
    rnd = random.Random(3)
    g = '<g style="animation:gone 4.8s ease-in forwards">'
    g += '<rect width="300" height="300" fill="url(#vei)" style="animation:inn 1s ease-out both"/>'
    pts = heart_pts(28, 3.6, 214, 86)
    g += f'<g {an("beat", .9, -1, "214px 86px", "infinite")}>'
    for k, (x, y) in enumerate(pts):
        a = rnd.uniform(0, 2 * math.pi)
        L = rnd.uniform(120, 220)
        sx, sy = (x - 214) * 1.6 + rnd.uniform(-20, 20), (y - 86) * 1.6 + rnd.uniform(-20, 20)
        g += (f'<g transform="translate({f1(x)} {f1(y)})"><g style="--x:{f1(sx)}px;--y:{f1(sy)}px;animation:scat 1s cubic-bezier(.2,.7,.3,1) {f1(3.1 + rnd.uniform(0, .2))}s both">'
              f'<g style="--x:{f1(L * math.cos(a))}px;--y:{f1(L * math.sin(a))}px;animation:dr 1.5s cubic-bezier(.3,.8,.25,1) {f1(.2 + k * .025)}s both">'
              + use("dr" if k % 3 else "drw") + "</g></g></g>")
    g += "</g>"
    for k in range(16):
        x, y = rnd.uniform(150, 290), rnd.uniform(30, 150)
        col = BLUE if k % 2 else "#ffffff"
        g += (f'<g transform="translate({f1(x)} {f1(y)})"><g style="--x:{f1(rnd.uniform(-30, 30))}px;--y:{f1(rnd.uniform(60, 130))}px;opacity:0;animation:scat 1.6s ease-in {f1(3.2 + rnd.uniform(0, .4))}s both">'
              f'<rect x="-2" y="-1" width="4" height="2.2" rx=".4" fill="{col}" transform="rotate({rnd.randint(0, 180)})" style="opacity:1"/></g></g>')
    g += "".join(f'<g transform="translate({x} {y})"><g style="opacity:0;animation:fwo 1.4s ease-out {f1(dl)}s both"><g style="animation:fws 1.4s ease-out {f1(dl)}s both">'
                 + "".join(spark(12 * math.cos(math.radians(a)), 12 * math.sin(math.radians(a)), 2.6, "#fff" if a % 90 else LBLUE) for a in range(0, 360, 45)) + "</g></g></g>"
                 for x, y, dl in ((214, 86, 3.05), (176, 60, 3.3), (256, 60, 3.4)))
    g += "</g>"
    small = "".join(use("dr" if k % 2 else "drw", x, y, .45) for k, (x, y) in enumerate(heart_pts(12, .9, 270, 30)))
    g += f'<g style="opacity:0;animation:calm 5.2s ease-out forwards"><g opacity=".3"><g {an("beat", 1.2, 0, "270px 30px")}>{small}</g></g></g>'
    return g


# ── Bandeau : plage de la Méditerranée au coucher du soleil, ville basse aux fenêtres allumées, montgolfières bleu et blanc,
#    grand drapeau qui flotte au centre sur la plage
def banner():
    rnd = random.Random(5)
    g = '<rect width="800" height="240" fill="url(#sky)"/>'
    g += f'<circle cx="560" cy="150" r="110" fill="url(#sun)" {an("glow", 6)}/><circle cx="560" cy="150" r="26" fill="#fff4d6"/>'
    g += '<g opacity=".55" filter="url(#b3)">' + cloud([(100, 50, 16), (130, 44, 20), (162, 52, 14), (650, 40, 14), (676, 34, 18), (706, 42, 12)], "#f0b0b8", "#ffe4c8", None, 1.4) + "</g>"
    city = ""
    x = 0
    while x < 330:
        w, h = rnd.uniform(12, 26), rnd.uniform(18, 52)
        city += f'<rect x="{f1(x)}" y="{f1(162 - h)}" width="{f1(w)}" height="{f1(h)}"/>'
        x += w + rnd.uniform(0, 3)
    win = "".join(f'<rect x="{f1(rnd.uniform(4, 320))}" y="{f1(rnd.uniform(118, 158))}" width="1.6" height="2" fill="#ffd88a" {an("glow", rnd.uniform(2, 4), -rnd.uniform(0, 3))}/>' for _ in range(40))
    g += f'<g fill="url(#city)" opacity=".9">{city}</g>{win}'
    g += '<rect y="160" width="800" height="50" fill="url(#sea)"/>'
    g += "".join(f'<path d="M{560 - w} {y}H{560 + w}" stroke="#ffe0b0" stroke-width="1.6" stroke-linecap="round" {an("glow", 2 + i * .4, -i * .3)}/>'
                 for i, (w, y) in enumerate(((44, 166), (34, 176), (56, 186), (26, 196))))
    g += '<path d="M0 206C140 196 300 200 420 204S680 198 800 202V240H0Z" fill="url(#sand)"/>'
    g += '<path d="M0 204C140 194 300 198 420 202S680 196 800 200" fill="none" stroke="#fff" stroke-width="1.6" opacity=".7" ' + an("glow", 3) + "/>"
    for x, y, s, dl in ((180, 70, 1.1, 0), (300, 40, .7, 2), (680, 84, .9, 1), (740, 50, .6, 3)):
        g += f'<g transform="translate({x} {y})"><g {an("float", 7 + dl, -dl, None, "infinite alternate")}>' + use("bal", 0, 0, s) + "</g></g>"
    g += f'<g transform="translate(400 224) scale(2.6)">' + use("ilf") + "</g>"
    palm = lambda x, y, s, fl: (f'<g transform="translate({x} {y}) scale({fl * s} {s})"><path d="M0 0C2 -20 -2 -40 4 -60" stroke="#1a1a2a" stroke-width="3.4" fill="none"/>'
                                + "".join(f'<path d="M4 -60C{f1(4 + 26 * math.cos(math.radians(a)))} {f1(-64 + 20 * math.sin(math.radians(a)))} {f1(4 + 34 * math.cos(math.radians(a)))} {f1(-56 + 26 * math.sin(math.radians(a)))} {f1(4 + 38 * math.cos(math.radians(a)))} {f1(-48 + 30 * math.sin(math.radians(a)))}" stroke="#1a1a2a" stroke-width="3" fill="none"/>' for a in (200, 230, 260, 290, 320, 345))
                                + "</g>")
    g += f'<g {an("sway", 5, 0, "60px 240px", "infinite alternate")}>' + palm(60, 240, 1.4, 1) + "</g>" + palm(130, 240, 1, -1) + f'<g {an("sway", 6, -2, "740px 240px", "infinite alternate")}>' + palm(740, 240, 1.5, -1) + "</g>"
    return g


def cursor():
    """Drapeau plissé sur mât doré, hotspot en haut du mât (en haut à gauche)."""
    return '<defs><linearGradient id="flp" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8a5a10"/><stop offset="0.4" stop-color="#ffe08a"/><stop offset="0.7" stop-color="#fff6d0"/><stop offset="1" stop-color="#b07a1a"/></linearGradient><linearGradient id="flf" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#000" stop-opacity="0.12"/><stop offset="0.22" stop-color="#fff" stop-opacity="0.22"/><stop offset="0.45" stop-color="#000" stop-opacity="0.2"/><stop offset="0.68" stop-color="#fff" stop-opacity="0.18"/><stop offset="0.86" stop-color="#000" stop-opacity="0.14"/><stop offset="1" stop-color="#000" stop-opacity="0.04"/></linearGradient></defs><path d="M5 3.6C10 2 15 5.6 20 4.1 22.6 3.3 24.6 3.1 26.6 3.6V16.6C24.6 16.1 22.6 16.3 20 17.1 15 18.6 10 15 5 16.6Z" fill="#000" opacity=".28" stroke="none" transform="translate(.7 .9)"/><rect x="2.8" y="2" width="2.4" height="25" rx="1.1" fill="url(#flp)" stroke="#5a3a0a" stroke-width=".6"/><path d="M5 3.6C10 2 15 5.6 20 4.1 22.6 3.3 24.6 3.1 26.6 3.6V16.6C24.6 16.1 22.6 16.3 20 17.1 15 18.6 10 15 5 16.6Z" fill="#f7f9ff" stroke="none"/><g fill="#1f4fc8" stroke="none"><path d="M5 5.4C10 3.8 15 7.4 20 5.9 22.6 5.1 24.6 4.9 26.6 5.4V7.4C24.6 6.9 22.6 7.1 20 7.9 15 9.4 10 5.8 5 7.4Z"/><path d="M5 12.8C10 11.2 15 14.8 20 13.3 22.6 12.5 24.6 12.3 26.6 12.8V14.8C24.6 14.3 22.6 14.5 20 15.3 15 16.8 10 13.2 5 14.8Z"/></g><path d="M15.6 8.1 17.8 11.8 13.4 11.8ZM15.6 13.1 13.4 9.3 17.8 9.3Z" fill="none" stroke="#1f4fc8" stroke-width=".8" stroke-linejoin="round"/><path d="M5 3.6C10 2 15 5.6 20 4.1 22.6 3.3 24.6 3.1 26.6 3.6V16.6C24.6 16.1 22.6 16.3 20 17.1 15 18.6 10 15 5 16.6Z" fill="url(#flf)" stroke="none"/><path d="M5 3.6C10 2 15 5.6 20 4.1 22.6 3.3 24.6 3.1 26.6 3.6V16.6C24.6 16.1 22.6 16.3 20 17.1 15 18.6 10 15 5 16.6Z" fill="none" stroke="#1a3a8a" stroke-width=".7"/><path d="M6 4.6C9.6 3.4 13 4.8 16.4 5" fill="none" stroke="#fff" stroke-opacity="0.7" stroke-width="0.6" stroke-linecap="round" stroke-linejoin="round"/><circle cx="4" cy="2.2" r="1.9" fill="url(#flp)" stroke="#5a3a0a" stroke-width=".6"/><circle cx="3.4" cy="1.6" r=".6" fill="#fff" stroke="none"/>'


def sprite(col, hi):
    """Morceau de ruban orienté vers la droite : les morceaux successifs forment un ruban continu."""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-12 -12 24 24">'
            f'<path d="M-12 0C-6 -5 0 -5 6 0S12 2 12 2" fill="none" stroke="{col}" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M-11 -1.4C-6 -5.4 0 -5.4 5 -1.6" fill="none" stroke="{hi}" stroke-width="1.2" stroke-linecap="round" opacity=".9"/></svg>')


# ── v4 : effet « Aube sur le cratère » : l'aube rougit, la crête du cratère Ramon monte du bas, le soleil se lève derrière, un
#    bouquetin de Nubie s'avance sur la crête et s'arrête, un vol de grues migratrices traverse le ciel ; tout s'apaise.
import random as _rnd
from v4kit_c import BAN_H, P as cP, L as cL, bez, blob, fade, noise, once, pcard_css, pfx_css, ridge, smooth, sv as csv, taper  # noqa: E402

IBEX = ('<path d="M2-6L-4-14L-10-12L-14-8L-14.6-5L-9-4.6L-8-2L-9.6 3.4L-5-1L2 4L2.6 18H4.8L6 8.4L10 9L10.8 18H13L14 9.4L28 9.4L29 18H31.2L32 9.2L35 8L36 18H38.2L38.6 2C38.6-3 36.6-4.4 34-4.6L40-7L35.6-5.6C24-7.4 14-7.4 8-5.4Z" fill="url(#xib)"/>'
        + cP(taper(bez((-5, -13), (0, -28), (17, -32), (22, -15), 10), 4.4, 1, 0), "url(#xib)")
        + "".join(cL(f"M{x:.1f} {y:.1f}l2.6-1.2", "#f7c27a", .7, .8) for x, y in bez((-4, -16), (0, -27), (14, -30), (19, -18), 8)[1:-1])
        + '<path d="M-1-13L3-17L3-12Z" fill="url(#xib)"/>'
        + cL("M-14-8L-10-12L-4-14L2-6C10-6 24-7 34-4.6", "#ffc77a", 1, .9))
CRANE_W = '<path d="M-2 0C2-9 10-14 18-16C12-8 7-3 4 0Z" fill="#1d1416"/>'
CRANE = (f'<g style="transform-origin:0 0;animation:flap .55s ease-in-out infinite alternate">{CRANE_W}</g>'
         '<path d="M-16 -1.4Q-8 -.6 0 0Q8 .8 20 2.6" fill="none" stroke="#1d1416" stroke-width="1.8" stroke-linecap="round"/><circle cx="-16" cy="-1.4" r="1.4" fill="#1d1416"/>'
         '<path d="M-17-1.4L-21-.8" stroke="#1d1416" stroke-width=".9"/><path d="M14 1.8L26 4" stroke="#1d1416" stroke-width=".7"/>')
FX_DEFS = dict(DEFS, **dd(
    rg("xdv", ("#3a0f14", .55), ("#7a2a1a", .35), ("#ff9a5a", 0), cx=.75, cy=.55, r=.75),
    rg("xsn", ("#fffbe6", 1), ("#ffd27a", .9), ("#ff8a3a", .5), ("#ff8a3a", 0)),
    lg("xrm", "#6a2a22", "#3a1614", "#1a0a0c"),
    lg("xib", "#3a1a12", "#1a0c0a"),
    lg("xry", ("#ffd9a0", .5), ("#ffd9a0", 0)),
))
EFX = ("@keyframes veil{0%{opacity:0}18%{opacity:1}78%{opacity:1}100%{opacity:0}}"
       "@keyframes rimup{0%{transform:translateY(80px)}100%{transform:none}}"
       "@keyframes sunup{0%{transform:translateY(46px);opacity:0}30%{opacity:1}100%{transform:none;opacity:1}}"
       "@keyframes rays{0%{opacity:0;transform:rotate(-8deg)}40%{opacity:1}100%{opacity:.7;transform:rotate(4deg)}}"
       "@keyframes walk{0%{transform:translateX(90px)}100%{transform:none}}"
       "@keyframes step{0%,100%{transform:translateY(0)}50%{transform:translateY(-1.4px)}}"
       "@keyframes fly{0%{transform:translate(0,0)}100%{transform:translate(-400px,-50px)}}"
       "@keyframes flap{0%{transform:scaleY(1)}100%{transform:scaleY(-.5)}}"
       "@keyframes gone{0%,74%{opacity:1}100%{opacity:0}}"
       "@keyframes last{from{opacity:0}to{opacity:.3}}"
       "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
rim_d = ridge(168, 330, 196, 10, 4, 14, 320)
fx = (f'<g {once("gone", 5, 0, "linear")}>'
      f'<rect width="300" height="300" fill="url(#xdv)" {once("veil", 5, 0, "linear")}/>'
      + f'<g transform="translate(246 190)"><g {once("rays", 2.6, .4)}>' + "".join(f'<path transform="rotate({a})" d="M-4 0L0-150L4 0Z" fill="url(#xry)"/>' for a in range(-80, 81, 16)) + "</g></g>"
      + f'<g {once("sunup", 1.6, .2, "cubic-bezier(.2,.8,.3,1)")}><circle cx="246" cy="188" r="46" fill="url(#xsn)"/><circle cx="246" cy="188" r="20" fill="#fff6d8"/></g>'
      + f'<g {once("rimup", 1, 0, "cubic-bezier(.2,.8,.3,1)")}><path d="{rim_d}" fill="url(#xrm)"/>'
      + cL(smooth([(x, 196 - _rr4.uniform(0, 10)) for _rr4 in [_rnd.Random(4)] for x in range(168, 345, 14)]), "#ffb36a", 1.4, .9)
      + '<path d="M176 212L210 204L240 214L270 206L310 214" stroke="#8a3a26" stroke-width="1" fill="none" opacity=".7"/>'
      + '<path d="M180 226L210 220L240 228L280 220" stroke="#8a3a26" stroke-width=".8" fill="none" opacity=".5"/>'
      + f'<g transform="translate(200 176) scale(1.15)"><g {once("walk", 1.6, 1.0, "cubic-bezier(.3,.6,.4,1)")}><g style="animation:step .4s ease-in-out 1s 4">{IBEX}</g></g></g></g>')
r = _rnd.Random(6)
for k, (dx, dy) in enumerate(((0, 0), (16, -9), (16, 9), (32, -18), (32, 18), (48, -27), (48, 27), (64, 36))):
    fx += (f'<g transform="translate({320 + dx} {70 + dy}) scale({.8 - k * .03:.2f})"><g style="animation:fly 2.6s linear {1.7 + k * .03:.2f}s both">'
           + CRANE.replace("animation:flap .55s ease-in-out infinite", f"animation:flap .55s ease-in-out {-k * .17:.2f}s infinite") + "</g></g>")
fx += "</g>"
fx += f'<g {once("last", 1, 4.7)}><g transform="translate(266 44) scale(.7)">{CRANE}</g></g>'
FX_SV = csv(fx, "0 0 300 300", FX_DEFS, EFX, "preserveAspectRatio='xMidYMid slice'", prec=0)

# ── v4 : carte de profil « Oliveraie de Galilée » : collines dorées en terrasses plantées d'oliviers, lac qui scintille au soleil
#    couchant, vieil olivier noueux au premier plan, anémones rouges dans l'herbe ; en bas, bois d'olivier veiné, bouquet d'anémones.
PC_DEFS = dd(
    lg("psk", "#2a4a7a", "#7aa0c8", "#f2c49a", "#ffdcae"),
    rg("psn", ("#fff6d8", .9), ("#ffd08a", .35), ("#ffd08a", 0)),
    lg("ph1", "#b9a98a", "#8f8a6c"), lg("ph2", "#9a9a5a", "#6e7a42"), lg("ph3", "#6f7a3a", "#4a5a2a"),
    lg("plk", "#9cc4e0", "#4a7aa8", "#2a5480"),
    lg("ptr", "#6a5a48", "#3a2e24", "#1e1812", x2=1, y2=0),
    rg("pol", ("#a9b89a", 1), ("#7a8f6a", 1), ("#4f6446", 1), cx=.4, cy=.35, r=.7),
    fade("pfd", .66, .98),
    noise("pgr", .9, .9, 2, 2, (.2, .15, .05), (-.1, .25)),
    '<g id="pan"><g fill="#d81f26" stroke="#7a0a10" stroke-width=".4">' + "".join(f'<ellipse cy="-3.2" rx="2.6" ry="3.4" transform="rotate({a})"/>' for a in range(0, 360, 60)) + '</g><circle r="1.8" fill="#1a1012"/><circle r="2.8" fill="none" stroke="#1a1012" stroke-width=".5" stroke-dasharray=".4 .8"/></g>',
)


def olive(x, y, s, seed):
    rr = _rnd.Random(seed)
    out = cP(f"M{x - 1.4 * s:.1f} {y}L{x - .6 * s:.1f} {y - 7 * s:.1f}L{x + .8 * s:.1f} {y - 7 * s:.1f}L{x + 1.6 * s:.1f} {y}Z", "#3a2e24")
    for k in range(4):
        out += f'<path d="{blob(x + rr.uniform(-5, 5) * s, y - (9 + rr.uniform(0, 4)) * s, (5 + rr.uniform(0, 2)) * s, seed * 7 + k, 9, .5)}" fill="url(#pol)"/>'
    return out


hills = ""
for k, (y, amp, fill, n, sc) in enumerate(((150, 26, "url(#ph1)", 0, 0), (176, 22, "url(#ph2)", 14, .7), (204, 20, "url(#ph3)", 12, 1))):
    hills += f'<path d="{ridge(-20, 460, y, amp, 30 + k, 40, 260)}" fill="{fill}"/>'
    hills += "".join(cL(f"M{x} {y + 6 + j * 8}q30-4 60 0", "#3a3a1a", .6, .35) for j in range(2) for x in range(-10 + k * 13, 440, 70))
    hills += "".join(olive(20 + i * 38 + (k * 11) % 20, y + 8 + (i % 3) * 4, sc, 100 + k * 20 + i) for i in range(n))
trunk = [(392, 244), (384, 200), (396, 168), (386, 130)]
OLD = (cP(taper(trunk, 34, 14, .5, 3), "url(#ptr)", "#120c08", .8) + cL(smooth([(p[0] - 8, p[1]) for p in trunk]), "#9a8a72", 1.4, .5)
       + cP(taper(bez((386, 136), (360, 118), (340, 112), (318, 96), 8), 9, 2, .4, 4), "url(#ptr)", "#120c08", .6)
       + cP(taper(bez((388, 132), (408, 110), (420, 100), (446, 92), 8), 9, 2, .4, 5), "url(#ptr)", "#120c08", .6)
       + "".join(f'<path d="{blob(x, y, rr_, 200 + i, 11, .45)}" fill="url(#pol)" stroke="#3a4a32" stroke-width=".5"/>'
                 for i, (x, y, rr_) in enumerate(((320, 92, 18), (346, 80, 22), (378, 70, 24), (410, 78, 22), (436, 88, 18), (360, 104, 16), (400, 100, 18), (300, 104, 12))))
       + "".join(f'<ellipse cx="{x}" cy="{y}" rx="2.4" ry="1.4" fill="#2a2a3a" transform="rotate({a} {x} {y})"/>' for x, y, a in ((330, 100, 30), (352, 92, -20), (392, 86, 40), (420, 94, -30), (372, 110, 10))))
PC_TOP = ('<rect width="440" height="240" fill="url(#psk)"/><circle cx="250" cy="118" r="90" fill="url(#psn)"/><circle cx="250" cy="122" r="16" fill="#fff4d6"/>'
          + "".join(cL(f"M{x} {y}q5-3 10 0q5-3 10 0", "#3a2a2a", 1.1, .7) for x, y in ((150, 54), (170, 66), (134, 70)))
          + f'<path d="{ridge(-20, 460, 134, 18, 21, 50, 260)}" fill="#9aa0b8" opacity=".75"/>'
          + '<path d="M-10 150Q120 136 250 140T460 146V170Q250 162 -10 172Z" fill="url(#plk)"/>'
          + '<path d="M200 146h100M214 152h72M228 158h44" stroke="#fff4d6" stroke-width="1.6" stroke-linecap="round" opacity=".75"/>'
          + hills + OLD
          + "".join(use("pan", x, y, s) for x, y, s in ((300, 226, 1.1), (322, 232, .9), (276, 234, .8), (346, 228, 1), (230, 236, .7), (360, 236, .8)))
          + "".join(cL(f"M{x} {y + 3}v8", "#3a5a2a", .8) for x, y in ((300, 226), (322, 232), (346, 228)))
          + '<rect width="440" height="240" filter="url(#pgr)"/>')
PC_TOP_SV = csv(f'<g mask="url(#pfd)">{PC_TOP}</g>', "0 0 440 240", PC_DEFS, "", "preserveAspectRatio='xMidYMax slice'", prec=0)
MAT_DEFS = dd(noise("pwd", .006, .09, 4, 12, (.55, .42, .28), (-.3, .42), "turbulence"), noise("pwn", .8, .8, 2, 3, (0, 0, 0), (0, .35)),
              rg("pmv", ("#000", 0), ("#000", .3), ("#000", .75)))
PC_MAT = ('<rect width="400" height="420" fill="#1c140e"/><rect width="400" height="420" filter="url(#pwd)"/>'
          + '<rect width="400" height="420" filter="url(#pwn)"/><rect width="400" height="420" fill="url(#pmv)"/>')
PC_MAT_SV = csv(PC_MAT, "0 0 400 420", MAT_DEFS, "", "preserveAspectRatio='xMidYMid slice'", prec=0)
SPRIG = (cL("M10 70C30 60 50 52 80 30", "#4a3a2a", 1.6)
         + "".join(f'<path d="M0 0C4-3 11-3 15 0C11 3 4 3 0 0Z" fill="url(#pol)" stroke="#3a4a32" stroke-width=".4" transform="translate({x} {y}) rotate({a})"/>'
                   for x, y, a in ((20, 64, -60), (24, 64, 30), (36, 56, -70), (40, 56, 20), (52, 48, -60), (56, 47, 30), (66, 40, -50), (70, 38, 10)))
         + "".join(f'<ellipse cx="{x}" cy="{y}" rx="2.6" ry="1.8" fill="#2a2a3a"/>' for x, y in ((30, 62), (46, 54), (62, 44)))
         + "".join(cL(f"M{x} {y}C{x + 2} {y + 14} {x - 4} {y + 26} {44} 80", "#3a5a2a", 1) for x, y in ((40, 36), (58, 28), (26, 44), (70, 50)))
         + use("pan", 40, 36, 2.6) + use("pan", 58, 28, 2.2) + use("pan", 26, 44, 1.9) + use("pan", 70, 50, 1.8)
         + '<path d="M36 74Q44 70 52 74L50 86H38Z" fill="#c9a06a" stroke="#6a4a2a" stroke-width=".8"/><path d="M38 78H50" stroke="#2f5fd6" stroke-width="1.4"/>')
PC_CORNER = csv(SPRIG, "4 14 84 76", PC_DEFS)
BIRDS = csv(''.join(cL(f"M{x} {y}q4-3 8 0q4-3 8 0", "#3a2a2a", 1.2, .8) for x, y in ((4, 8), (22, 4), (14, 14))), "0 0 44 20", {})
PC_CSS = pcard_css("il-defile", PC_TOP_SV, PC_MAT_SV, "#1c140e", PC_CORNER, "right 12px bottom 50px/80px auto", BIRDS,
                   "@keyframes il-birds{0%{transform:translate(0,0);opacity:0}10%{opacity:.85}90%{opacity:.85}100%{transform:translate(-340px,-14px);opacity:0}}",
                   f"top:calc(.18 * {BAN_H});left:auto;right:-50px;width:44px;height:20px;bottom:auto;", "il-birds 16s linear infinite")

SL = "preserveAspectRatio='xMidYMin slice'"
CSS = [PC_CSS,
    f'.av.fr-il-drapeau::before{{inset:-20%;border-radius:0;border:0;background:{S(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;{FRAME_CSS}}}.fr-il-drapeau::after{{content:none}}',
    '.pfr.pf-il-fanions{background:none;box-shadow:inset 0 0 0 1px #8fc0ff33,inset 0 0 30px #1f5fd61c}'
    f'.pfr.pf-il-fanions::before{{background:{S(top_svg(), "0 0 560 120", SL)} top center/100% 88px no-repeat;filter:drop-shadow(0 3px 3px #06102eaa)}}'
    f'.pfr.pf-il-fanions::after{{background:{S(side_svg(), "0 0 40 170")} top 66px right 0/30px 128px no-repeat,{S(bottom_svg(), "0 0 100 70")} bottom 2px right 4px/96px 67px no-repeat;'
    'filter:drop-shadow(0 2px 2px #06102eaa)}',
    pfx_css("il-feux", FX_SV),
    f'.banner.bn-il-defile{{background:{S(banner(), "0 0 800 240", "preserveAspectRatio=\'xMidYMid slice\'")} center/cover no-repeat}}',
    '.nf-il-eclat{color:#eaf3ff;text-shadow:0 0 3px #3b82f6,0 0 10px #3b82f6,0 0 20px #8fc0ffaa;animation:il-glow 3.4s ease-in-out infinite}'
    '@keyframes il-glow{0%,100%{opacity:1}50%{opacity:.85}}@media (prefers-reduced-motion:reduce){.nf-il-eclat{animation:none}}',
]
PACK = {
    "css": "\n".join(CSS),
    "curs": {"il-drapeau": [cursor(), 4, 1]},
    "trails": {"il-fete": {"sprites": [sprite("#2f6fe0", "#cfe4ff"), sprite("#ffffff", "#ffffff"), sprite("#2f6fe0", "#cfe4ff"), sprite("#ffffff", "#ffffff")],
                           "size": [9, 12], "vx": [-.05, .05], "vy": [-.05, .05], "life": [500, 800], "orient": True, "seq": True, "blend": "source-over", "shrink": 0, "alpha": .95}},
    "labels": {"frame": [["il-drapeau", "Drapeau et rubans"]], "pframe": [["il-fanions", "Grenadier en fête"]],
               "effect": [["il-feux", "Aube sur le cratère"]], "banner": [["il-defile", "Plage au coucher du soleil"]], "pcard": [["il-defile", "Oliveraie de Galilée"]],
               "name": [["il-eclat", "Bleu lumineux"]], "cur": [["il-drapeau", "Drapeau sur mât"]], "trail": [["il-fete", "Ruban bleu et blanc"]]},
    "packs": {"israel": ["Israël", "Drapeau qui flotte, rubans bleu et blanc, grenades et cœur de lumières."]},
    "hero": {"israel": ["bn-il-defile", "Nouveau"]},
    "en": {"Drapeau et rubans": "Flag and ribbons", "Grenadier en fête": "Festive pomegranate branch", "Aube sur le cratère": "Dawn over the crater", "Oliveraie de Galilée": "Galilee olive grove",
           "Plage au coucher du soleil": "Sunset beach", "Bleu lumineux": "Bright blue", "Drapeau sur mât": "Flag on a pole",
           "Ruban bleu et blanc": "Blue and white ribbon", "Israël": "Israel", "Nouveau": "New",
           "Drapeau qui flotte, rubans bleu et blanc, grenades et cœur de lumières.": "Waving flag, blue and white ribbons, pomegranates and a heart of lights."},
}

if __name__ == "__main__":
    write(PACK, "israel")
