"""Pack « Lunar Dream » v3 (collection Céleste) : croissant de lune doré sans visage, mer de nuages éclairés par la lune,
étoiles suspendues à des fils, orbes lumineux, pluie d'étoiles filantes. Écrit packs/lunar-dream.js. Créations originales.
Lancer : .venv/Scripts/python.exe tools/pack_lunar_dream.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_d import (FX_STYLE, an, blur, cloud, dd, mass, f1, lg, line, raw_svg, rg, spark, star5, sv, twinkle, use, write)  # noqa: E402
from v4kit_b import fx_css, pcard_css, svg as svg4  # noqa: E402

OL = "#7a4214"          # contour teinté du croissant (brun doré)


def crescent_d(R, ox, oy, r, n=26):
    """Croissant : cercle (0,0,R) moins cercle (ox,oy,r), échantillonné en polygone."""
    d = math.hypot(ox, oy)
    a = (R * R - r * r + d * d) / (2 * d)
    h = math.sqrt(max(R * R - a * a, 0))
    ux, uy = ox / d, oy / d
    p1 = (a * ux - h * uy, a * uy + h * ux)
    p2 = (a * ux + h * uy, a * uy - h * ux)
    away = math.atan2(-uy, -ux)
    t1, t2 = math.atan2(p1[1], p1[0]), math.atan2(p2[1], p2[0])
    # arc extérieur de p1 à p2 en passant par le côté opposé au décalage
    def span(t0, t1_, through):
        dt = (t1_ - t0) % (2 * math.pi)
        mid = (through - t0) % (2 * math.pi)
        return dt if mid < dt else dt - 2 * math.pi
    s = span(t1, t2, away)
    pts = [(R * math.cos(t1 + s * i / n), R * math.sin(t1 + s * i / n)) for i in range(n + 1)]
    u1, u2 = math.atan2(p2[1] - oy, p2[0] - ox), math.atan2(p1[1] - oy, p1[0] - ox)
    s2 = span(u1, u2, away)
    pts += [(ox + r * math.cos(u1 + s2 * i / n), oy + r * math.sin(u1 + s2 * i / n)) for i in range(1, n)]
    return "M" + "L".join(f"{f1(x)} {f1(y)}" for x, y in pts) + "Z"


MOON = crescent_d(30, 13, 8, 27)       # ouvert vers le bas à droite

DEFS = dd(
    rg("mg", "#fffdf0", "#ffe9a6", "#f5b54a", "#b8661c", cx=.28, cy=.3, r=.85),
    rg("mh", ("#fff3c0", .55), ("#ffd9a0", .18), ("#ffd9a0", 0)),
    rg("orb", "#ffffff", "#fff0b8", "#ffc45a", ("#ff9a3c", .0), cx=.4, cy=.38, r=.6),
    rg("org", ("#ffe9a8", .7), ("#ffe9a8", 0)),
    lg("cb", "#f4efff", "#c9bdf2", "#8f80cf"), lg("cbd", "#6d5fb4", "#3b2f7a", "#251c55"),
    lg("thr", ("#fff6d0", .9), ("#fff6d0", .1)),
    lg("sky", "#070a26", "#1b1650", "#4a2f78", "#b2638a", "#f3a27e"),
    lg("sea", "#e9e2ff", "#a99bdc", "#4b3f8a"),
    lg("mtn", "#2a2160", "#171240"), lg("mtn2", "#3e3378", "#2a2160"),
    lg("vei", ("#0b0d33", .8), ("#0b0d33", .35), ("#05061c", 0), x1=1, y1=0, x2=.1, y2=.9),
    lg("met", ("#fff5d6", .95), ("#ffffff", 0), x1=0, y1=0, x2=1, y2=0),
    lg("shb", ("#fff", 0), ("#fff", .75), ("#fff", 0), x1=0, y1=0, x2=1, y2=0),
    blur("b1", 1.4), blur("b2", 3), blur("b6", 8),
    '<clipPath id="mc"><path d="' + MOON + '"/></clipPath>',
    # croissant complet : halo, corps, cratères, reflet de bord, éclat qui passe
    '<circle id="mhalo" r="46" fill="url(#mh)"/>', '<g id="moon">'
    f'<path d="{MOON}" fill="url(#mg)" stroke="{OL}" stroke-width="1.1" stroke-linejoin="round"/>'
    '<g clip-path="url(#mc)" fill="#c7782a" opacity=".32"><ellipse cx="-17" cy="-9" rx="4.5" ry="3.4"/><ellipse cx="-11" cy="11" rx="3" ry="2.4"/>'
    '<ellipse cx="-4" cy="-21" rx="2.6" ry="2"/><ellipse cx="-22" cy="4" rx="2" ry="1.6"/></g>'
    '<path d="M-26 6A27 27 0 0 1 8 -26" fill="none" stroke="#fffbe8" stroke-width="1.6" stroke-linecap="round" opacity=".85"/>'
    '<g clip-path="url(#mc)"><rect x="-20" y="-40" width="12" height="80" fill="url(#shb)" transform="rotate(25)" '
    'style="animation:shine 5s ease-in-out infinite"/></g></g>',
    '<g id="st"><path d="' + star5(6, 2.7) + '" fill="#ffe08a" stroke="#a5611c" stroke-width=".8" stroke-linejoin="round"/>'
    '<path d="' + star5(3.2, 1.4) + '" fill="#fffbe8" opacity=".8" transform="translate(-.6 -.8)"/></g>',
    '<g id="ob"><circle r="9" fill="url(#org)"/><circle r="3.6" fill="url(#orb)"/></g>',
    '<g id="shs"><path d="M0 -1.2L110 -58L111 -54L0 1.2Z" fill="url(#met)"/><circle r="1.8" fill="#fff"/></g>',
)
STYLE = FX_STYLE + ("@keyframes rise{from{transform:translateY(70px);opacity:0}to{transform:none;opacity:1}}"
                    "@keyframes sho{0%{transform:translate(0,0);opacity:0}10%{opacity:1}100%{transform:translate(-260px,135px);opacity:0}}"
                    "@keyframes rays{0%{opacity:0;transform:rotate(-8deg) scale(.7)}40%{opacity:.8}100%{opacity:0;transform:rotate(8deg) scale(1.1)}}"
                    "@keyframes pop{from{opacity:0;transform:scale(.2)}to{opacity:1;transform:none}}"
                    "@keyframes hang{0%{transform:rotate(-5deg)}100%{transform:rotate(5deg)}}"
                    "@keyframes orbit{0%{transform:translate(0,0)}50%{transform:translate(3px,-3px)}100%{transform:translate(0,0)}}")


def S(inner, vb, extra=""):
    return sv(inner, vb, DEFS, STYLE, extra)


def hanging(x, y, L, s, d, dim=False):
    """Étoile suspendue à un fil fin, qui se balance."""
    g = (f'<g transform="translate({f1(x)} {f1(y)})"><g {an("hang", 3.2 + d % 1.4, -d, "0 0", "infinite alternate")}>'
         f'<path d="M0 0V{f1(L)}" stroke="#fff1c4" stroke-opacity=".7" stroke-width=".9"/>' + use("st", 0, L + 7 * s, s * 1.45) + "</g></g>")
    return f'<g opacity=".55" filter="url(#b1)">{g}</g>' if dim else g


# ── Avatar : croissant posé sur le haut gauche, une étoile pend à sa pointe, orbes qui flottent à droite
FRAME = (use("moon", 13, 12, .95, -12)
         + hanging(-10, 30, 12, .7, 0)
         + f'<g {an("orbit", 4.6)}>' + use("ob", 88, 0, .9) + "</g>" + f'<g {an("orbit", 5.4, -2)}>' + use("ob", 106, 22, .6) + "</g>"
         + f'<g {an("orbit", 6, -1)}>' + use("ob", 70, -12, .45) + "</g>"
         + twinkle(-12, 62, 3.4, "#fff6d6", 2.4) + twinkle(54, -14, 2.6, "#fff6d6", 2.9, 1) + twinkle(114, 4, 2.2, "#fff", 2.2, .5))
FRAME_CSS = "-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 5px #ffd98a88) drop-shadow(0 2px 2px #1a105088)"


# ── Cadre de profil : mer de nuages éclairée en haut (lointain flou + proche net), croissant niché, étoiles à des fils de longueurs différentes
def top_svg():
    g = '<path d="M0 0H560V40Q420 70 280 48T0 46Z" fill="#120c3a" opacity=".6" filter="url(#b2)"/>'
    g += '<g opacity=".85" filter="url(#b1)">' + cloud(mass(-20, 580, 30, 22, 40, 1), "url(#cbd)", "#9a8ce0", None, 1.6) + "</g>"
    g += hanging(250, 20, 52, .7, 2.4, True) + hanging(470, 24, 60, .6, 1.4, True)
    g += f'<g {an("drift", 9, 0, None, "infinite alternate")}>' + cloud(mass(-40, 210, 50, 20, 46, 2, 3), "url(#cb)", "#fffaf0", "#5b4ea6", 2) + "</g>"
    g += hanging(86, 48, 22, .9, .3) + hanging(150, 44, 40, .7, 1.7) + hanging(196, 40, 18, .55, .9)
    g += f'<g {an("drift", 11, -3, None, "infinite alternate")}>' + cloud(mass(226, 336, 40, 12, 24, 3), "url(#cb)", "#fffaf0", "#5b4ea6", 1.6) + "</g>"
    g += hanging(300, 40, 30, .75, .6)
    g += use("mhalo", 372, 40, 1.6) + f'<g {an("bob", 6)}>' + use("moon", 372, 40, 1.35, -14) + "</g>"
    g += f'<g {an("drift", 10, -5, None, "infinite alternate")}>' + cloud(mass(400, 610, 52, 18, 44, 4, 3), "url(#cb)", "#fffaf0", "#5b4ea6", 2) + "</g>"
    g += hanging(430, 56, 14, .7, 1.3) + hanging(508, 58, 34, .95, .1) + hanging(548, 56, 18, .55, 2)
    g += f'<g {an("drift", 8, -2, None, "infinite alternate")}>' + cloud(mass(20, 110, 62, 8, 13, 5, 1), "url(#cb)", "#fffaf0", "#5b4ea6", 1.4) + "</g>"
    g += (f'<g {an("orbit", 5)}>' + use("ob", 176, 78, .9) + "</g>" + f'<g {an("orbit", 6, -2)}>' + use("ob", 340, 74, .7) + "</g>"
          + f'<g {an("orbit", 4.4, -1)}>' + use("ob", 456, 88, .55) + "</g>")
    g += "".join(twinkle(x, y, s, "#fff6d6", 2 + i % 3 * .6, i * .4) for i, (x, y, s) in enumerate(((116, 82, 3.4), (240, 70, 2.4), (282, 92, 3.2), (420, 84, 2.6), (540, 96, 3), (40, 86, 2.4), (330, 104, 2))))
    return g


def side_svg():
    """Filet d'étoiles qui descend en s'amenuisant le long du bord droit (irrégulier)."""
    g = line("M30 0C24 30 34 60 27 96S31 150 29 190", "url(#thr)", .8)
    g += use("st", 26, 58, .55) + use("st", 31, 112, .4) + spark(28, 152, 2.6, "#fff6d6") + '<circle cx="29" cy="178" r="1" fill="#fff6d6" opacity=".6"/>'
    g += twinkle(20, 84, 2.2, "#fff", 2.4) + twinkle(34, 136, 1.8, "#fff", 3, 1)
    return g


def bottom_svg():
    g = f'<g {an("drift", 7, 0, None, "infinite alternate")}>' + cloud([(30, 50, 12), (50, 42, 15), (72, 48, 13), (90, 54, 9), (58, 56, 10)], "url(#cb)", "#fffaf0", "#5b4ea6", 1.2) + "</g>"
    g += f'<g {an("orbit", 5)}>' + use("ob", 84, 22, .7) + "</g>" + twinkle(22, 26, 3, "#fff6d6", 2.6)
    return g


# ── Effet de profil : la nuit tombe en haut à droite, la lune se lève derrière ses rayons, pluie d'étoiles filantes,
#    puis tout s'efface sauf un petit croissant discret dans le coin
def scene():
    g = '<g style="animation:gone 4.6s ease-in forwards">'
    g += '<rect width="300" height="300" fill="url(#vei)" style="animation:inn 1s ease-out both"/>'
    g += "".join(f'<g style="opacity:0;animation:inn .6s ease-out {f1(.2 + i * .09)}s both">' + twinkle(x, y, s, "#fff", 2.2 + i % 3 * .5, i * .3) + "</g>"
                 for i, (x, y, s) in enumerate(((150, 20, 2.6), (196, 52, 2), (236, 14, 3), (282, 40, 2.4), (262, 96, 2), (176, 92, 1.8), (220, 128, 2.2), (290, 150, 1.8), (120, 46, 1.6))))
    # constellation qui se dessine (étoiles qui s'allument puis traits qui les relient) : un lièvre de lune stylisé
    pts = ((150, 60), (176, 38), (204, 50), (232, 30), (262, 46), (250, 84), (214, 98), (184, 120), (226, 136), (270, 122))
    seg = ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 2), (6, 7), (6, 8), (8, 9), (5, 9))
    g += '<g style="opacity:0;animation:inn .5s ease-out 1.1s both">' + "".join(
        f'<path d="M{pts[i][0]} {pts[i][1]}L{pts[j][0]} {pts[j][1]}" stroke="#ffe9b0" stroke-width=".9" stroke-dasharray="3 2" opacity=".75" '
        f'style="opacity:0;animation:inn .35s ease-out {f1(1.1 + k * .14)}s both"/>' for k, (i, j) in enumerate(seg)) + "</g>"
    g += "".join(f'<g transform="translate({x} {y})"><g style="opacity:0;animation:pop .6s cubic-bezier(.2,1.6,.4,1) {f1(.5 + k * .08)}s both">'
                 f'<circle r="7" fill="url(#org)"/>' + spark(0, 0, 5 if k % 3 == 0 else 3.4, "#fffbe8") + "</g></g>" for k, (x, y) in enumerate(pts))
    for i, (x, y, dl, s) in enumerate(((300, 6, 1.6, 1.5), (300, 52, 1.9, 1.1), (260, -10, 2.2, 1.3), (300, 96, 2.5, 1.2), (300, 24, 2.8, 1.6), (280, 70, 3.1, 1))):
        g += f'<g transform="translate({x} {y}) scale({s})"><g style="opacity:0;animation:sho 1.3s ease-in {f1(dl)}s both">' + use("shs") + "</g></g>"
    g += "".join(f'<g transform="translate({x} {y})"><g style="opacity:0;animation:fwo 1.4s ease-out {f1(dl)}s both"><g style="animation:fws 1.4s ease-out {f1(dl)}s both">'
                 + "".join(spark(10 * math.cos(math.radians(a)), 10 * math.sin(math.radians(a)), 2.4, "#fff6d6") for a in range(0, 360, 45)) + "</g></g></g>"
                 for x, y, dl in ((190, 40, 1.5), (268, 120, 2.1), (150, 84, 2.7)))
    g += "</g>"
    # état calme : petit croissant et deux étoiles dans le coin haut droit
    g += ('<g style="opacity:0;animation:calm 5s ease-out forwards"><g opacity=".3">' + f'<g {an("bob", 6)}>' + use("moon", 270, 26, .42, -10) + "</g>"
          + twinkle(246, 18, 2.4, "#fff", 3) + twinkle(288, 52, 2, "#fff", 2.6, 1) + "</g></g>")
    return g


# ── Bandeau : ciel de nuit, montagnes lointaines dans la brume, mer de nuages éclairée, grande lune au centre et son chemin de lumière
def banner():
    g = '<rect width="800" height="240" fill="url(#sky)"/>'
    g += "".join(twinkle(x, y, s, "#fff", 2.4 + i % 4 * .5, i * .37) for i, (x, y, s) in enumerate(
        ((40, 30, 2.4), (110, 64, 1.6), (190, 22, 2), (262, 50, 1.4), (330, 18, 2.2), (480, 26, 2), (560, 60, 1.4), (640, 20, 2.4), (720, 46, 1.8), (770, 90, 1.4), (84, 110, 1.4), (700, 110, 1.4))))
    g += '<circle cx="400" cy="96" r="150" fill="url(#mh)" filter="url(#b6)" ' + an("glow", 6) + "/>"
    g += '<g transform="translate(400 96)"><g ' + an("bob", 8) + ">"
    g += '<circle r="62" fill="url(#mg)" stroke="' + OL + '" stroke-width="1.2"/>'
    g += '<g fill="#c7782a" opacity=".25"><ellipse cx="-20" cy="-14" rx="12" ry="9"/><ellipse cx="18" cy="16" rx="9" ry="7"/><ellipse cx="10" cy="-26" rx="5" ry="4"/><ellipse cx="-30" cy="22" rx="6" ry="4"/><ellipse cx="34" cy="-8" rx="4" ry="3"/></g>'
    g += '<path d="M-50 -20A54 54 0 0 1 -10 -54" fill="none" stroke="#fffbe8" stroke-width="3" stroke-linecap="round" opacity=".8"/></g></g>'
    g += '<path d="M0 168L60 140L120 150L190 118L250 140L300 128L340 146L400 150L470 134L530 146L600 112L670 138L740 124L800 142V240H0Z" fill="url(#mtn2)" opacity=".75" filter="url(#b1)"/>'
    g += '<path d="M0 182L80 160L150 172L220 150L300 176L380 170L460 178L540 156L620 172L700 150L800 168V240H0Z" fill="url(#mtn)"/>'
    g += '<rect y="174" width="800" height="66" fill="url(#sea)" opacity=".35"/>'
    g += '<path d="M370 190L430 190L470 240L330 240Z" fill="#fff3c8" opacity=".35" filter="url(#b2)"/>'
    g += f'<g {an("drift", 12, 0, None, "infinite alternate")} opacity=".9">' + cloud([(30, 196, 22), (80, 186, 26), (130, 200, 20), (180, 192, 24), (230, 204, 18), (40, 222, 20), (120, 226, 22), (200, 228, 20)], "url(#cb)", "#fffaf0", "#3b2f7a", 2) + "</g>"
    g += f'<g {an("drift", 14, -4, None, "infinite alternate")} opacity=".9">' + cloud([(580, 200, 20), (630, 188, 26), (690, 198, 24), (740, 186, 26), (790, 198, 22), (600, 226, 20), (680, 228, 22), (760, 224, 20)], "url(#cb)", "#fffaf0", "#3b2f7a", 2) + "</g>"
    g += hanging(250, 0, 46, 1, .5) + hanging(560, 0, 30, .8, 1.6) + hanging(620, 0, 58, 1.1, .2) + hanging(160, 0, 26, .7, 1.1)
    g += '<g transform="translate(720 40) scale(1.2)"><g style="animation:sho2 7s ease-in 2s infinite;opacity:0">' + use("shs") + "</g></g>"
    return g


BSTYLE = "@keyframes sho2{0%{transform:none;opacity:0}3%{opacity:1}14%{transform:translate(-300px,155px);opacity:0}100%{opacity:0;transform:translate(-300px,155px)}}"


# ── v4 : effet scénarisé « le mobile de la nuit » ─────────────────────────────
#    Deux rideaux de nuages s'écartent, la lune descend au bout de son fil, les étoiles descendent une à une à des fils de
#    longueurs différentes et s'allument en se balançant, une étoile filante passe, puis tout remonte dans les cintres.
V4KF = ("@keyframes curl{0%{transform:none}100%{transform:translateX(-150px)}}@keyframes curr{0%{transform:none}100%{transform:translateX(160px)}}"
        "@keyframes dn{0%{transform:translateY(-200px)}70%{transform:translateY(5px)}100%{transform:none}}"
        "@keyframes upx{0%{transform:none}100%{transform:translateY(-260px)}}"
        "@keyframes lit{0%{opacity:.25}60%{opacity:1}100%{opacity:1}}"
        "@keyframes swg{0%{transform:rotate(-7deg)}100%{transform:rotate(7deg)}}"
        "@keyframes sh3{0%{transform:translate(0,0);opacity:0}10%{opacity:1}100%{transform:translate(-230px,120px);opacity:0}}"
        "@keyframes calm2{0%{opacity:0}100%{opacity:.28}}")


def mobile_piece(x, y, L, inner, dl, sw, up):
    """Objet suspendu : descend (dn) au bout de son fil, se balance, remonte (upx) à la fin."""
    return (f'<g transform="translate({f1(x)} 0)"><g style="animation:dn 1.1s cubic-bezier(.3,.7,.4,1) {f1(dl)}s both, upx .9s ease-in {f1(up)}s forwards">'
            f'<g style="transform-origin:0px 0px;animation:swg {f1(sw)}s ease-in-out {f1(-dl)}s infinite alternate">'
            f'<path d="M0 0V{f1(y + L)}" stroke="#fff1c4" stroke-opacity=".75" stroke-width=".9"/><g transform="translate(0 {f1(y + L)})">{inner}</g></g></g></g>')


def scene4():
    g = '<g style="animation:fxout 1s ease-in 4.8s both">'
    g += '<rect width="300" height="300" fill="url(#vei)" style="animation:inn 1s ease-out both"/>'
    g += "".join(f'<g style="opacity:0;animation:inn .6s ease-out {f1(.6 + i * .07)}s both">' + twinkle(x, y, s, "#fff", 2.2 + i % 3 * .5, i * .3) + "</g>"
                 for i, (x, y, s) in enumerate(((140, 60, 2), (270, 150, 1.8), (180, 170, 1.6), (120, 130, 1.4), (250, 200, 2), (210, 120, 1.6))))
    g += mobile_piece(226, 40, 88, use("mhalo", 0, 0, 1.8) + use("moon", 0, 0, 1.6, -14), .9, 4.2, 4.1)
    for k, (x, L, s) in enumerate(((150, 70, 1.1), (180, 130, .9), (276, 96, 1.15), (204, 176, .8), (292, 160, .85), (126, 120, .8))):
        star = f'<g style="opacity:.25;animation:lit .6s ease-out {f1(1.9 + k * .22)}s both"><circle r="11" fill="url(#org)"/>' + use("st", 0, 0, s * 1.6) + "</g>"
        g += mobile_piece(x, 40, L, star, 1.3 + k * .22, 2.6 + k % 3 * .5, 4 + k * .05)
    g += '<g transform="translate(300 64) scale(1.3)"><g style="opacity:0;animation:sh3 1.2s ease-in 3.2s both">' + use("shs") + "</g></g>"
    g += f'<g style="animation:curl 1.4s cubic-bezier(.6,0,.3,1) .4s both">' + cloud(mass(80, 210, 112, 26, 44, 7, 3), "url(#cb)", "#fffaf0", "#5b4ea6", 2) + "</g>"
    g += f'<g style="animation:curr 1.4s cubic-bezier(.6,0,.3,1) .4s both">' + cloud(mass(190, 330, 106, 26, 46, 8, 3), "url(#cb)", "#fffaf0", "#5b4ea6", 2) + "</g>"
    g += "</g>"
    g += ('<g style="opacity:0;animation:calm2 1.2s ease-out 5.2s both">' + f'<g {an("bob", 6)}>' + use("moon", 268, 74, .42, -10) + "</g>"
          + twinkle(246, 64, 2.4, "#fff", 3) + "</g>")
    return g


def pcard_bottom():
    R = __import__("random").Random(6)
    return "".join(f'<circle cx="{R.randint(0, 260)}" cy="{R.randint(0, 260)}" r="{R.choice((.4, .6, .8))}" fill="#fff" opacity="{R.choice((.2, .35, .5))}"/>' for _ in range(26))


def pcard_corner():
    """Bas droite : constellation du lièvre de lune en fil d'or, deux étoiles suspendues."""
    pts = ((20, 120), (44, 98), (72, 104), (92, 80), (122, 86), (112, 116), (86, 128), (140, 60))
    seg = ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 2), (4, 7))
    g = "".join(f'<path d="M{pts[i][0]} {pts[i][1]}L{pts[j][0]} {pts[j][1]}" stroke="#e9c87a" stroke-width=".8" stroke-dasharray="2.4 1.6" opacity=".7"/>' for i, j in seg)
    g += "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="url(#org)"/>' + spark(x, y, 3.4 if k % 3 else 4.6, "#fff6d6") for k, (x, y) in enumerate(pts))
    g += hanging(150, 0, 28, .9, .4) + hanging(126, 0, 12, .6, 1.2)
    return g


CSS = [
    f'.av.fr-lu-croissant::before{{inset:-20%;border-radius:0;border:0;background:{S(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;{FRAME_CSS}}}.fr-lu-croissant::after{{content:none}}',
    '.pfr.pf-lu-nuit{background:none;box-shadow:inset 0 0 0 1px #c9bdf233,inset 0 0 30px #8f80cf22}'
    f'.pfr.pf-lu-nuit::before{{background:{S(top_svg(), "0 0 560 120", "preserveAspectRatio=\'xMidYMin slice\'")} top center/100% 88px no-repeat;'
    'filter:drop-shadow(0 0 5px #ffe9a866) drop-shadow(0 3px 3px #0d083088)}'
    f'.pfr.pf-lu-nuit::after{{background:{S(side_svg(), "0 0 40 200")} top 70px right 2px/30px 150px no-repeat,{S(bottom_svg(), "0 0 110 70")} bottom 2px right 4px/104px 66px no-repeat;'
    'filter:drop-shadow(0 0 4px #ffe9a866)}',
    fx_css("lu-etoiles", raw_svg(scene4(), "0 0 300 300", DEFS, STYLE + V4KF), "0 0 300 300", "xMaxYMid slice"),
    pcard_css("lu-ciel",
              f"{svg4(raw_svg(pcard_corner(), '0 0 170 140', DEFS, STYLE), '0 0 170 140')} right 4px bottom 2px/170px 140px no-repeat,"
              f"{svg4(pcard_bottom(), '0 0 260 260')} 0 0/260px 260px,radial-gradient(80% 60% at 85% 100%,#2a1f5c,#0000 70%),linear-gradient(#120e30,#0a0820)",
              raw_svg(banner(), "0 0 800 240", DEFS, STYLE + BSTYLE), "0 0 800 240", top_par="xMidYMid slice",
              after="background:radial-gradient(30% 22% at 50% 30%,#ffe9a81c,#0000 70%)", after_anim="lupulse 6s ease-in-out infinite alternate",
              kf="@keyframes lupulse{from{opacity:.5}to{opacity:1}}"),
    f'.banner.bn-lu-ciel{{background:{sv(banner(), "0 0 800 240", DEFS, STYLE + BSTYLE, "preserveAspectRatio=\'xMidYMid slice\'")} center/cover no-repeat}}',
    '.nf-lu-astral{color:#fff4cf;text-shadow:0 0 2px #ffd36a,0 0 9px #c4a8ff,0 0 20px #8f6bffaa;animation:lu-glow 4s ease-in-out infinite}'
    '@keyframes lu-glow{0%,100%{opacity:1}50%{opacity:.86}}@media (prefers-reduced-motion:reduce){.nf-lu-astral{animation:none}}',
]
PACK = {
    "css": "\n".join(CSS),
    "labels": {"frame": [["lu-croissant", "Croissant de lune"]], "pframe": [["lu-nuit", "Mer de nuages"]],
               "effect": [["lu-etoiles", "Le mobile de la nuit"]], "banner": [["lu-ciel", "Lever de lune"]], "pcard": [["lu-ciel", "Lever de lune"]],
               "name": [["lu-astral", "Astral"]]},
    "packs": {"lunar-dream": ["Lunar Dream", "Croissant doré, mer de nuages et étoiles suspendues."]},
    "hero": {"celeste": ["bn-lu-ciel", "Toute l'année"]},
    "en": {"Le mobile de la nuit": "Night mobile", "Croissant de lune": "Crescent moon", "Mer de nuages": "Sea of clouds", "Pluie d'étoiles": "Star shower",
           "Lever de lune": "Moonrise", "Astral": "Astral",
           "Croissant doré, mer de nuages et étoiles suspendues.": "Golden crescent, sea of clouds and hanging stars."},
}

if __name__ == "__main__":
    write(PACK, "lunar-dream")
