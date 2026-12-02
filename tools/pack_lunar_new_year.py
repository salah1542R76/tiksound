"""Pack « Nouvel An lunaire » (v2) : lanternes, serpent, koï, lotus, enveloppes rouges. Écrit packs/lunar-new-year.js.

Créations originales (dessins faits pour TikWave). Lancer : .venv/Scripts/python.exe tools/pack_lunar_new_year.py
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, star, svg  # noqa: E402

# ── Boîte à outils « illustration » : contour sombre épais, ombre en aplat, lumière en dégradé (dessins originaux)
def _h(c):
    c = c.lstrip("#")
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def mix(a, b, t):
    return "#%02x%02x%02x" % tuple(round(p + (q - p) * t) for p, q in zip(_h(a), _h(b)))


def f(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


def crm(pts, closed=True, k=1 / 6):
    """Courbe lisse passant par les points (Catmull-Rom → Bézier). Un point doublé donne un angle vif."""
    n = len(pts)
    P = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
    d = f"M{f(pts[0][0])} {f(pts[0][1])}"
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = P(i - 1), P(i), P(i + 1), P(i + 2)
        d += (f"C{f(p1[0] + (p2[0] - p0[0]) * k)} {f(p1[1] + (p2[1] - p0[1]) * k)} "
              f"{f(p2[0] - (p3[0] - p1[0]) * k)} {f(p2[1] - (p3[1] - p1[1]) * k)} {f(p2[0])} {f(p2[1])}")
    return d + ("Z" if closed else "")


def poly(pts):
    return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + "Z"


def sym(half, cx=50):
    """Contour symétrique : moitié gauche (de haut en bas) + son miroir."""
    return half + [(2 * cx - x, y) for x, y in reversed(half)]


class Cv:
    """Un dessin SVG : les formes ombrées partagent leurs dégradés et leurs tracés (<use>) pour rester légères."""

    def __init__(s, p="a", ol="#2a0f08"):
        s.p, s.n, s.defs, s.ol, s.gr = p, 0, "", ol, {}

    def grad(s, base):
        if base not in s.gr:
            s.gr[base] = f"{s.p}g{len(s.gr)}"
            s.defs += (f'<linearGradient id="{s.gr[base]}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{mix(base, "#ffffff", .42)}"/>'
                       f'<stop offset=".62" stop-color="{base}"/></linearGradient>')
        return s.gr[base]

    def shape(s, d, base, sw=3, ol=None, dx=-2.4, dy=-2.4, extra=""):
        s.n += 1
        i = f"{s.p}{s.n}"
        s.last = i
        ol = ol or s.ol
        s.defs += f'<path id="p{i}" d="{d}"/><clipPath id="c{i}"><use href="#p{i}"/></clipPath>'
        return (f'<use href="#p{i}" fill="{mix(base, ol, .5)}" stroke="{ol}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'
                f'<g clip-path="url(#c{i})"><use href="#p{i}" transform="translate({dx} {dy})" fill="url(#{s.grad(base)})" stroke="none"/></g>')

    def sym(s, name, inner):
        s.defs += f'<g id="{s.p}{name}">{inner}</g>'

    def use(s, name, x=0, y=0, sc=1, rot=0, extra=""):
        return f'<use href="#{s.p}{name}" transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({f(sc)})" {extra}/>'

    def out(s, inner, vb, extra=""):
        return svg((f"<defs>{s.defs}</defs>" + inner).replace('"', "'"), vb, extra)


def hi(d, c="#fff", w=1.6, o=.8):
    """Reflet : trait blanc arrondi."""
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" opacity="{o}"/>'


def ln(d, c, w, extra=""):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


import math, json, os

RED, DRED, GOLD, OL = "#e0272d", "#a3141c", "#f7c948", "#4a0a10"


def ell(cx, cy, rx, ry):
    return f"M{f(cx - rx)} {f(cy)}A{f(rx)} {f(ry)} 0 1 0 {f(cx + rx)} {f(cy)}A{f(rx)} {f(ry)} 0 1 0 {f(cx - rx)} {f(cy)}Z"


def rrect(x, y, w, h, r):
    return f"M{f(x + r)} {f(y)}H{f(x + w - r)}Q{f(x + w)} {f(y)} {f(x + w)} {f(y + r)}V{f(y + h - r)}Q{f(x + w)} {f(y + h)} {f(x + w - r)} {f(y + h)}H{f(x + r)}Q{f(x)} {f(y + h)} {f(x)} {f(y + h - r)}V{f(y + r)}Q{f(x)} {f(y)} {f(x + r)} {f(y)}Z"


def lantern_g(cv, tassel=True):
    """Lanterne rouge et or, centrée sur (0,0), hauteur ~46 + houppe."""
    g = ln("M0-30V-23", OL, 3.4) + ln("M0-30V-23", GOLD, 1.4)
    g += cv.shape(ell(0, 0, 17, 20), RED, 3, OL)
    g += "".join(ln(f"M{f(k * .35)} -19Q{f(k)} 0 {f(k * .35)} 19", DRED, 1.3, 'opacity=".7"') for k in (-12, -6, 6, 12))
    g += hi("M-11-10Q-14 0-10 10", "#fff", 2, .45)
    g += cv.shape(rrect(-9, -26, 18, 8, 2.6), GOLD, 2.6, OL) + cv.shape(rrect(-9, 18, 18, 7, 2.6), GOLD, 2.6, OL)
    g += cv.shape(ell(0, 0, 6, 6), GOLD, 2.2, OL) + f'<path d="M-2.2-2.2H2.2V2.2H-2.2Z" fill="{DRED}" stroke="{OL}" stroke-width="1"/>'
    if tassel:
        g += "".join(ln(f"M{k} 25L{k * 1.5} 42", OL, 4) + ln(f"M{k} 25L{k * 1.5} 41", RED, 2.2) for k in (-4, 0, 4))
        g += cv.shape(ell(0, 28, 3.2, 3.2), GOLD, 2, OL)
    return g


def L(cv, x, y, s=1, rot=0, anim=""):
    g = f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({f(s)})">{cv.use("lan")}</g>'
    return g


def snake(cv):
    body = "M3 36C-6 84 30 108 54 104C82 100 100 78 96 52"
    body2 = "M8 66C26 98 74 110 94 70"
    g = ""
    for p, w in ((body2, 12.5), (body, 13.5)):
        g += ln(p, OL, w + 5) + ln(p, RED, w) + ln(p, "#ff6b57", w * .3, 'transform="translate(-1 -2.6)" opacity=".8"')
        g += ln(p, "#7a0f18", w * .8, 'stroke-dasharray="1.6 5.4" opacity=".55"')
        g += ln(p, GOLD, 2, 'transform="translate(1.6 4.4)" opacity=".9" stroke-dasharray="4 3.6"')
    h = cv.shape(crm([(86, 40), (92, 24), (106, 20), (116, 30), (112, 44), (98, 52)], True, 1 / 6), RED, 3, OL)
    h += (cv.shape(ell(100, 33, 5.2, 5.2), "#fff5d6", 1.8, OL) + f'<ellipse cx="101.6" cy="33.4" rx="1.6" ry="3.6" fill="{OL}"/>'
          + ln("M113 37Q120 38 124 34M121 36L125 39M121 36L125 32", "#ff3b4d", 1.8) + hi("M92 32Q96 24 104 23", "#fff", 1.8, .6))
    h += cv.shape(poly([(94, 22), (96, 14), (102, 21)]), GOLD, 2, OL)
    return g + h


def frame():
    cv = Cv("fr", OL)
    cv.sym("lan", lantern_g(cv))
    i = snake(cv) + L(cv, 14, 14, 1.1, -6) + L(cv, 90, -2, .6, 8) + star(112, 14, 4, "#fff3d0", .5) + star(8, 70, 3, "#ffe8b0", 1.3)
    return cv.out(i, "-20 -20 140 140")


def fret(x0=-30, x1=125):
    d = "".join(f"M{x}7H{x + 7}V2.6H{x + 15}V11.4H{x + 23}V7H{x + 30}" for x in range(x0, x1, 30))
    return d


def border_img():
    cv = Cv("bd", OL)
    strip = (f'<rect x="-5" y="-3" width="100" height="19" fill="{RED}" stroke="{OL}" stroke-width="2"/><rect x="-5" y="-3" width="100" height="4" fill="#ff6b57" opacity=".7"/>'
             + ln(fret(), OL, 4.2) + ln(fret(), GOLD, 2.2) + ln("M-5 14H95", GOLD, 1.6))
    cv.sym("st", strip)
    corner = (cv.shape(rrect(-3, -3, 31, 31, 3), DRED, 2.4, OL)
              + cv.shape(ell(13, 13, 9, 9), GOLD, 2.4, OL) + cv.shape(ell(13, 13, 4.6, 4.6), RED, 2, OL) + hi("M7 10Q9 6 13 5", "#fff", 1.6, .7)
              + ln("M3 3L8 8M23 3L18 8M3 23L8 18M23 23L18 18", GOLD, 1.8))
    cv.sym("co", corner)
    body = "".join(f'<use href="#bd{n}" transform="rotate({r} 45 45)"/>' for r in (0, 90, 180, 270) for n in ("st", "co"))
    return cv.out(body, "0 0 90 90", "width='90' height='90'")


def top_piece():
    cv = Cv("tp", OL)
    cv.sym("lan", lantern_g(cv))
    roof = cv.shape("M4 16Q60 -2 116 16L108 24H12Z", "#2c63c4", 3, OL) + ln("M14 22Q60 6 106 22", "#9fd0ff", 1.4, 'opacity=".8"')
    roof += "".join(ln(f"M{x} 8Q{x} 16 {x - 4} 22", "#1a3f8a", 1.4, 'opacity=".8"') for x in (30, 45, 60, 75, 90))
    roof += cv.shape(rrect(8, 22, 104, 5, 2), GOLD, 2.4, OL)
    ls = L(cv, 30, 54, .8, 0) + L(cv, 90, 54, .8, 0) + L(cv, 60, 58, 1.05, 0)
    return cv.out(ln("M30 28V36M60 28V36M90 28V36", OL, 2) + ls + roof, "0 0 120 110")


def envelope(cv, x, y, s, rot):
    g = (cv.shape(rrect(-10, -14, 20, 28, 2.4), RED, 2.8, OL) + cv.shape("M-10-14H10L0 -2Z", "#ff5a45", 2.2, OL)
         + cv.shape(ell(0, 0, 4.6, 4.6), GOLD, 2, OL) + hi("M-7 -10V10", "#fff", 1.4, .35))
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({f(s)})">{g}</g>'


def coin(cv, x, y, s):
    g = cv.shape(ell(0, 0, 8, 8), GOLD, 2.4, OL) + f'<path d="M-2.6-2.6H2.6V2.6H-2.6Z" fill="#b88a10" stroke="{OL}" stroke-width="1.2"/>' + hi("M-5 -3Q-3 -6 0 -6.5", "#fff", 1.4, .8)
    return f'<g transform="translate({f(x)} {f(y)}) scale({f(s)})">{g}</g>'


def bottom_piece():
    cv = Cv("bp", OL)
    i = envelope(cv, 22, 36, 1.05, -14) + envelope(cv, 44, 38, 1.05, 10) + coin(cv, 62, 52, 1.2) + coin(cv, 30, 56, 1) + coin(cv, 52, 56, .9)
    return cv.out(i, "0 0 76 66")


SCENE_KF = ("<style>@keyframes calm{0%,55%{opacity:1}100%{opacity:0}}@keyframes fadein{from{opacity:0}to{opacity:1}}"
            "@keyframes boom{0%{transform:scale(.1);opacity:0}15%{opacity:1}100%{transform:scale(1.15);opacity:0}}"
            "@keyframes rise{0%{transform:translateY(60px);opacity:0}100%{transform:none;opacity:1}}@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}"
            "@keyframes tw{0%,100%{opacity:.3}50%{opacity:1}}@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")


def burst(cx, cy, r, c1, c2, delay, dur=1.6):
    rays = "".join(f'<path d="M{f(cx + r * .25 * math.sin(a))} {f(cy - r * .25 * math.cos(a))}L{f(cx + r * math.sin(a))} {f(cy - r * math.cos(a))}" stroke="{c1 if k % 2 else c2}" stroke-width="{5 if k % 2 else 3.4}" stroke-linecap="round"/>'
                   + f'<circle cx="{f(cx + r * 1.12 * math.sin(a))}" cy="{f(cy - r * 1.12 * math.cos(a))}" r="3.4" fill="{c2}"/>'
                   for k, a in enumerate(math.radians(i * 22.5) for i in range(16)))
    return f'<g style="transform-origin:{cx}px {cy}px;animation:boom {dur}s ease-out {delay}s both">{rays}</g>'


def scene():
    cv = Cv("sc", OL)
    cv.sym("lan", lantern_g(cv))
    cv.defs += '<radialGradient id="gl" cx=".5" cy=".4" r=".7"><stop offset="0" stop-color="#ff6b3a" stop-opacity=".5"/><stop offset="1" stop-color="#7a0a14" stop-opacity="0"/></radialGradient>'
    g = SCENE_KF + '<g style="animation:calm 4.8s ease-out forwards"><rect width="300" height="300" fill="url(#gl)" style="animation:fadein 1s both"/>'
    g += burst(80, 90, 60, GOLD, "#ff5a3a", .5) + burst(220, 70, 70, "#ffe58a", "#ff3b4d", 1.1) + burst(150, 120, 54, "#ff5a3a", GOLD, 1.7) + burst(250, 150, 40, GOLD, "#fff", 2.3)
    fin = [(26, 128, 1.0), (276, 138, 1.1), (270, 232, .9), (30, 40, .8)]
    for j, (x, y, s) in enumerate(fin):
        g += f'<g style="animation:rise 1.4s cubic-bezier(.2,1,.3,1) {1 + j * .25:.2f}s both"><g style="animation:bob {4 + j}s ease-in-out infinite">{L(cv, x, y, s)}</g></g>'
    for j, (x, y) in enumerate(((60, 20), (240, 12), (150, 40), (286, 94), (12, 210))):
        g += f'<g style="animation:tw {2 + j * .4}s ease-in-out {j * .3}s infinite">{star(x, y, 5, "#ffe58a")}</g>'
    g += "</g>" + '<g style="animation:fadein 1s ease-out 3.6s both" opacity=".3">' + L(cv, 272, 120, .7) + "</g>"
    return cv.out(g, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")


def lotus(cv, x, y, s=1):
    g = ""
    for row, (angs, col, sc) in enumerate((([-62, -31, 0, 31, 62], "#e8789a", 1.0), ([-46, -15, 15, 46], "#ff9fba", .9), ([-26, 0, 26], "#ffd0de", .78))):
        for a in angs:
            g += f'<g transform="rotate({a}) scale({sc})">' + cv.shape(crm([(0, 0), (-8, -9), (-8, -22), (0, -32), (8, -22), (8, -9)], True, 1 / 6), col, 2.8, "#6a1a34") + hi("M-3 -10Q-4 -18 -1 -25", "#fff", 1.5, .6) + "</g>"
    return f'<g transform="translate({f(x)} {f(y)}) scale({f(s)})">{g}</g>'


def pad(cv, x, y, s, rot=0):
    g = cv.shape(ell(0, 0, 22, 9), "#2e9b5a", 2.6, "#0f3d2a") + f'<path d="M0 0L22-2L20 3Z" fill="#1d5f78"/>' + ln("M0 0L-14-3M0 0L-8 6M0 0L10 6", "#7fe0a0", 1, 'opacity=".6"')
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({f(s)})">{g}</g>'


def koi_g(cv):
    g = cv.shape(crm([(-18, 0), (-30, -10), (-26, 0), (-30, 10)], True, 1 / 6), "#ff9a52", 2.4, "#6a2a10")
    g += cv.shape(crm([(-6, -6), (0, -15), (8, -7)], True, 1 / 6), "#ff7a3a", 2.2, "#6a2a10") + cv.shape(crm([(0, 6), (6, 14), (12, 6)], True, 1 / 6), "#ff7a3a", 2.2, "#6a2a10")
    g += cv.shape(crm([(-20, 0), (-12, -6.5), (2, -8), (14, -5.5), (23, 0), (14, 5.5), (2, 8), (-12, 6.5)], True, 1 / 6), "#fff4e4", 2.8, "#6a2a10")
    g += (f'<ellipse cx="-4" cy="-2" rx="6" ry="3.6" fill="#ff5a2f"/><ellipse cx="9" cy="2.4" rx="4.4" ry="2.8" fill="#ff7a3a"/>'
          f'<circle cx="17" cy="-1.6" r="1.8" fill="#222"/>' + hi("M-12-4Q0-7 10-5", "#fff", 1.2, .7))
    return g


def koi(cv, x, y, s, rot, dur, d, swing=14):
    return (f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)})"><g style="animation:swim {dur}s ease-in-out {-d}s infinite alternate">'
            f'<g transform="scale({f(s)})">{cv.use("koi")}</g></g></g>')


def banner():
    cv = Cv("bn", OL)
    cv.sym("lan", lantern_g(cv))
    cv.sym("koi", koi_g(cv))
    cv.defs += ('<linearGradient id="wt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a8a96"/><stop offset=".6" stop-color="#1c5f7a"/><stop offset="1" stop-color="#123a5a"/></linearGradient>'
                '<radialGradient id="hl" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffd9a0" stop-opacity=".5"/><stop offset="1" stop-color="#ffd9a0" stop-opacity="0"/></radialGradient>')
    g = ("<style>@keyframes swim{0%{transform:translate(-26px,-5px) rotate(-5deg)}100%{transform:translate(26px,6px) rotate(6deg)}}@keyframes sw{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}"
         "@keyframes rip{0%{transform:scale(.4);opacity:.7}100%{transform:scale(1.4);opacity:0}}@keyframes fl{0%{transform:translate(0,-30px) rotate(0);opacity:0}10%{opacity:1}90%{opacity:1}100%{transform:translate(30px,260px) rotate(320deg);opacity:0}}"
         "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
    g += '<rect width="800" height="240" fill="url(#wt)"/><ellipse cx="400" cy="150" rx="300" ry="90" fill="url(#hl)"/>'
    for i, (x, y, r) in enumerate(((150, 170, 40), (620, 180, 46), (440, 200, 36))):
        g += f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .3:.0f}" fill="none" stroke="#bfeaf0" stroke-width="2" style="transform-origin:{x}px {y}px;animation:rip {4 + i}s ease-out {-i * 1.3}s infinite"/>'
    g += koi(cv, 200, 150, 1.5, 12, 6, 0) + koi(cv, 600, 190, 1.8, 176, 7, 2) + koi(cv, 480, 120, 1.1, -30, 5, 1)
    for x, y, s, r in ((70, 70, 1.5, 10), (300, 200, 1.7, -10), (720, 90, 1.6, 20), (560, 214, 1.5, 5), (110, 210, 1.4, 0), (330, 90, 1.1, 15), (80, 150, 1.0, 0), (730, 170, 1.2, 0)):
        g += pad(cv, x, y, s, r)
    g += pad(cv, 400, 204, 2.0, 0) + lotus(cv, 400, 196, 2.1) + pad(cv, 340, 214, 1.3, 8) + lotus(cv, 262, 160, .9) + lotus(cv, 540, 168, 1.0)
    for x, s, d in ((40, 1.0, 0), (130, .8, .7), (672, .85, .4), (760, 1.05, .2)):
        g += f'<g transform="translate({x} -6)"><g style="transform-origin:0 -6px;animation:sw {4 + d}s ease-in-out {-d * 3}s infinite">{cv.use("lan", 0, 36, s)}</g></g>'
    for i, (x, d) in enumerate(((120, 0), (300, 4), (500, 8), (700, 2))):
        g += f'<g transform="translate({x} 0)"><g style="animation:fl {10 + i}s linear {-d}s infinite">{star(0, 0, 5, "#ffe58a")}</g></g>'
    return cv.out(g, "0 0 800 240", "preserveAspectRatio='xMidYMid slice'")


def cursor_():
    cv = Cv("cu", OL)
    cv.sym("lan", lantern_g(cv, False))
    return f"<defs>{cv.defs}</defs>" + f'<g transform="translate(14 13) rotate(-14) scale(.4)">{cv.use("lan")}</g>'


def sprite(kind):
    cv = Cv("sp", OL)
    if kind == "star":
        inner = cv.shape("M0-10Q1.5-1.5 10 0Q1.5 1.5 0 10Q-1.5 1.5-10 0Q-1.5-1.5 0-10Z", GOLD, 1.4, OL)
    elif kind == "spark":
        inner = cv.shape("M0-10Q1.5-1.5 10 0Q1.5 1.5 0 10Q-1.5 1.5-10 0Q-1.5-1.5 0-10Z", "#ff5a3a", 1.4, OL)
    else:
        inner = cv.shape(crm([(0, 10), (-6, 2), (-5, -6), (0, -11), (5, -6), (6, 2)], True, 1 / 6), "#ff9fba", 1.4, "#6a1a34")
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-13 -14 26 28"><defs>{cv.defs}</defs>{inner}</svg>'


def build():
    B = border_img()
    css = [
        f'.av.fr-nl-lanterne::before{{inset:-20%;border-radius:0;border:0;background:{frame()} center/100% 100% no-repeat;'
        '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 5px #ffb34777) drop-shadow(0 2px 3px #0008)}.fr-nl-lanterne::after{content:none}',
        f'.pfr.pf-nl-fete{{background:none;box-shadow:none;border:20px solid transparent;border-image:{B} 30 round;filter:drop-shadow(0 2px 2px #0006)}}'
        f'.pfr.pf-nl-fete::before{{inset:-20px;background:{top_piece()} top center/150px 138px no-repeat}}'
        f'.pfr.pf-nl-fete::after{{inset:-20px;background:{bottom_piece()} bottom right/92px 80px no-repeat}}',
        f'.pfx-nl-veillee::before{{background:{scene()} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-nl-veillee::after{{display:none}}',
        f'.banner.bn-nl-etang{{background:{banner()} center/cover no-repeat}}',
        '.nf-nl-or{color:#ffe58a;text-shadow:0 0 3px #d7191f,0 0 10px #d7191f,0 0 20px #f7c94888}',
    ]
    return {
        "css": "\n".join(css),
        "curs": {"nl-lanterne": [cursor_(), 14, 2]},
        "trails": {"nl-etincelles": {"sprites": [sprite("star"), sprite("spark"), sprite("petal")], "size": [9, 16], "vx": [-.25, .25], "vy": [-.1, .25], "life": [550, 1000]}},
        "labels": {"frame": [["nl-lanterne", "Lanternes et koï"]], "pframe": [["nl-fete", "Guirlande de fête"]],
                   "effect": [["nl-veillee", "Veillée des lanternes"]], "banner": [["nl-etang", "Étang aux lotus"]],
                   "name": [["nl-or", "Or du Nouvel An"]], "cur": [["nl-lanterne", "Lanterne rouge"]], "trail": [["nl-etincelles", "Étincelles de fête"]]},
        "packs": {"lunar-new-year": ["Nouvel An lunaire", "Lanternes rouges et or, pétards, carpes koï, enveloppes rouges et lotus."]},
        "hero": {"lunaire": ["bn-nl-etang", "Nouveau"]},
        "en": {"Lanternes et koï": "Lanterns and koi", "Guirlande de fête": "Festival garland", "Veillée des lanternes": "Lantern night", "Étang aux lotus": "Lotus pond",
               "Or du Nouvel An": "New Year gold", "Lanterne rouge": "Red lantern", "Étincelles de fête": "Festival sparks", "Nouveau": "New",
               "Lanternes rouges et or, pétards, carpes koï, enveloppes rouges et lotus.": "Red and gold lanterns, firecrackers, koi carp, red envelopes and lotus flowers."},
    }


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "lunar-new-year.js")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("// Généré par tools/pack_lunar_new_year.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(build(), ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
