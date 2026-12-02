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


SL = "preserveAspectRatio='xMidYMin slice'"
CSS = [
    f'.av.fr-il-drapeau::before{{inset:-20%;border-radius:0;border:0;background:{S(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;{FRAME_CSS}}}.fr-il-drapeau::after{{content:none}}',
    '.pfr.pf-il-fanions{background:none;box-shadow:inset 0 0 0 1px #8fc0ff33,inset 0 0 30px #1f5fd61c}'
    f'.pfr.pf-il-fanions::before{{background:{S(top_svg(), "0 0 560 120", SL)} top center/100% 88px no-repeat;filter:drop-shadow(0 3px 3px #06102eaa)}}'
    f'.pfr.pf-il-fanions::after{{background:{S(side_svg(), "0 0 40 170")} top 66px right 0/30px 128px no-repeat,{S(bottom_svg(), "0 0 100 70")} bottom 2px right 4px/96px 67px no-repeat;'
    'filter:drop-shadow(0 2px 2px #06102eaa)}',
    f'.pfx-il-feux::before{{background:{S(scene(), "0 0 300 300", "preserveAspectRatio=\'xMaxYMin slice\'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-il-feux::after{{display:none}}',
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
               "effect": [["il-feux", "Cœur de lumières"]], "banner": [["il-defile", "Plage au coucher du soleil"]],
               "name": [["il-eclat", "Bleu lumineux"]], "cur": [["il-drapeau", "Drapeau sur mât"]], "trail": [["il-fete", "Ruban bleu et blanc"]]},
    "packs": {"israel": ["Israël", "Drapeau qui flotte, rubans bleu et blanc, grenades et cœur de lumières."]},
    "hero": {"israel": ["bn-il-defile", "Nouveau"]},
    "en": {"Drapeau et rubans": "Flag and ribbons", "Grenadier en fête": "Festive pomegranate branch", "Cœur de lumières": "Heart of lights",
           "Plage au coucher du soleil": "Sunset beach", "Bleu lumineux": "Bright blue", "Drapeau sur mât": "Flag on a pole",
           "Ruban bleu et blanc": "Blue and white ribbon", "Israël": "Israel", "Nouveau": "New",
           "Drapeau qui flotte, rubans bleu et blanc, grenades et cœur de lumières.": "Waving flag, blue and white ribbons, pomegranates and a heart of lights."},
}

if __name__ == "__main__":
    write(PACK, "israel")
