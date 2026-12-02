"""Pack « Encre et acier » (v2) : kabuto, masque oni, katana, cerisiers, encre de Chine. Écrit packs/ink-steel.js.

Créations originales (dessins faits pour TikWave). Lancer : .venv/Scripts/python.exe tools/pack_ink_steel.py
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


INK, PAPER, RED, DRED, PINK, GOLD = "#1a1416", "#f4efe6", "#d7263d", "#9e1428", "#ffb3c6", "#f0c24a"
OL = "#1a1416"


def ell(cx, cy, rx, ry):
    return f"M{f(cx - rx)} {f(cy)}A{f(rx)} {f(ry)} 0 1 0 {f(cx + rx)} {f(cy)}A{f(rx)} {f(ry)} 0 1 0 {f(cx - rx)} {f(cy)}Z"


def petal_d(n=5):
    out = ""
    for k in range(n):
        a = math.radians(k * 360 / n)
        c, s = math.cos(a), math.sin(a)
        pts = [(0, 0), (-5, -3), (-6.5, -9), (-2.6, -11.5), (0, -9.2), (2.6, -11.5), (6.5, -9), (5, -3)]
        q = [(x * c - y * s, x * s + y * c) for x, y in pts]
        out += (f"M{f(q[0][0])} {f(q[0][1])}C{f(q[1][0])} {f(q[1][1])} {f(q[2][0])} {f(q[2][1])} {f(q[3][0])} {f(q[3][1])}"
                f"L{f(q[4][0])} {f(q[4][1])}L{f(q[5][0])} {f(q[5][1])}C{f(q[6][0])} {f(q[6][1])} {f(q[7][0])} {f(q[7][1])} {f(q[0][0])} {f(q[0][1])}Z")
    return out


PETALS = petal_d()


def sakura(cv, x, y, s, rot=0, base=PINK):
    g = (cv.shape(PETALS, base, 1.5, "#7a2a40", -1, -1)
         + f'<circle r="2.2" fill="#ffd45e" stroke="#7a2a40" stroke-width="1"/>'
         + "".join(f'<circle cx="{f(3.6 * math.sin(math.radians(a)))}" cy="{f(-3.6 * math.cos(math.radians(a)))}" r=".7" fill="#c93a5a"/>' for a in range(0, 360, 72)))
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({f(s)})">{g}</g>'


def kabuto(cv):
    out = ""
    for m in (0, 1):
        lx = -1 if m else 1
        g = ""
        for i in range(4):
            xi, xo, y = 20 - 2.5 * i, 6 - 5 * i, 17 + 8 * i
            g += cv.shape(poly([(xi, y), (xo, y + 4), (xo - 1, y + 11), (xi, y + 9)]), RED if i % 2 == 0 else "#e23a4e", 2.6, OL, -2.4 * lx, -2.4)
            g += ln(f"M{f(xi - 3)} {f(y + 2)}L{f(xo + 3)} {f(y + 6)}", "#fff4e6", 1.3, 'opacity=".85"')
        out += (f'<g transform="translate(100 0) scale(-1 1)">{g}</g>' if m else g)
    bowl = "M13 28C12 6 30-6 50-6C70-6 88 6 87 28Q50 23 13 28Z"
    out += cv.shape(bowl, RED, 3.2, OL)
    out += "".join(ln(f"M50-5Q{f(50 + k * .8)} 8 {f(50 + k)} 26", GOLD, 1.3, 'opacity=".9"') for k in (-30, -16, 16, 30))
    out += hi("M24 14Q30 2 44-2", "#fff", 2.4, .55)
    out += cv.shape("M8 27Q50 35 92 27L88 19Q50 26 12 19Z", DRED, 3, OL) + ln("M12 22Q50 29 88 22", GOLD, 1.4)
    out += cv.shape("M50 4C38 5 27-5 29-19C33-9 41-5 50-3C59-5 67-9 71-19C73-5 62 5 50 4Z", GOLD, 3, OL)
    out += cv.shape(ell(50, 5, 5.4, 5.4), RED, 2.4, OL) + hi("M47 3Q48 1.5 50 1.5", "#fff", 1.2, .8)
    cord = "M8 40Q4 80 50 99Q96 80 92 40"
    out += ln(cord, OL, 6) + ln(cord, GOLD, 3) + hi("M10 50Q8 70 28 88", "#fff6c0", 1, .6)
    out += "".join(ln(f"M{50 + k} 100L{50 + k * 1.6} 114", OL, 4.6) + ln(f"M{50 + k} 100L{50 + k * 1.6} 113", RED, 2.4) for k in (-5, 0, 5))
    out += cv.shape(ell(50, 99, 7, 5.5), GOLD, 2.6, OL) + hi("M46 97Q50 94 54 97", "#fff", 1.2, .8)
    return out


def frame():
    cv = Cv("fr", OL)
    inner = kabuto(cv) + sakura(cv, 84, 90, 1.1, 20) + sakura(cv, 96, 76, .8, -30) + star(110, 24, 4, "#fff3d0", .4) + star(-8, 70, 3, "#ffe0e6", 1.2)
    return cv.out(inner, "-20 -20 140 140")


def oni(cv):
    g = ""
    for m in (0, 1):
        lx = -1 if m else 1
        h = cv.shape(crm([(36, 30), (26, 22), (20, 10), (24, 0), (29, 8), (38, 16), (44, 26)], True, 1 / 7), GOLD, 3, OL, -2.4 * lx, -2.4)
        h += ln("M24 10Q30 16 37 20M22 5Q28 11 33 14", "#8a5a00", 1, 'opacity=".6"')
        g += (f'<g transform="translate(120 0) scale(-1 1)">{h}</g>' if m else h)
    face = crm(sym([(60, 6), (45, 9), (32, 17), (24, 30), (24, 44), (30, 55), (40, 63), (52, 68)], 60))
    g += cv.shape(face, RED, 3.2, OL)
    for m in (0, 1):
        k = -1 if m else 1
        x = lambda v: 60 + k * (60 - v) * -1 if False else (v if not m else 120 - v)
        g += ln(f"M{x(30)} 28Q{x(42)} 29 {x(55)} 40", OL, 5) + ln(f"M{x(30)} 28Q{x(42)} 29 {x(55)} 40", DRED, 2.6)
        g += cv.shape(crm([(x(34), 36), (x(42), 33), (x(50), 38), (x(42), 42)], True, 1 / 6), GOLD, 2, OL) + f'<circle cx="{x(43)}" cy="37.5" r="1.8" fill="{INK}"/>'
    g += cv.shape("M60 38L66 52Q60 55 54 52Z", DRED, 2.2, OL)
    g += f'<path d="M32 52Q60 62 88 52Q90 64 60 69Q30 64 32 52Z" fill="#2a0a12" stroke="{OL}" stroke-width="2.6" stroke-linejoin="round"/>'
    g += "".join(f'<path d="M{x} 54.5L{x + 3.4} 62L{x + 6.8} 55Z" fill="#fff" stroke="{OL}" stroke-width="1.4" stroke-linejoin="round"/>' for x in (40, 47, 67, 74))
    g += (cv.shape("M31 51Q26 57 33 66Q35 60 38 57Z", "#fff6e6", 2.2, OL) + cv.shape("M89 51Q94 57 87 66Q85 60 82 57Z", "#fff6e6", 2.2, OL))
    g += hi("M34 20Q40 13 50 11", "#fff", 2, .5)
    return g


def katana(cv, x, y, rot, s=1):
    blade = poly([(-46, 1.2), (-40, -2.2), (8, -2.2), (8, 2.6), (-30, 2.6)])
    g = (cv.shape(blade, "#eef2f8", 2.6, OL) + ln("M-38 .2H6", "#9aa4b4", .8) + ln("M-40 -1.2H4", "#fff", .8)
         + cv.shape(ell(10, 0, 2.4, 5.2), GOLD, 2.2, OL)
         + cv.shape(poly([(12, -2.6), (32, -2.6), (32, 2.6), (12, 2.6)]), RED, 2.4, OL)
         + ln("M16-2.6L19 2.6M22-2.6L25 2.6M28-2.6L31 2.6", "#fff", 1, 'opacity=".7"')
         + cv.shape(ell(33, 0, 2, 3.2), GOLD, 2, OL))
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({f(s)})">{g}</g>'


def border_img():
    cv = Cv("bd", OL)
    edge = "M-5-3L95-3L95 15Q88 19 78 16Q70 12 60 16Q54 20 45 16Q38 13 30 16Q22 19 14 15Q6 12-5 15Z"
    strip = (f'<path d="{edge}" fill="{INK}" stroke="{PAPER}" stroke-width="1.6" stroke-linejoin="round"/>'
             + ln("M0 4H95M10 9H80", "#fff", 1, 'opacity=".3"') + ln("M-5 12H95", RED, 1.8, 'opacity=".9"'))
    cv.sym("st", strip)
    corner = (f'<path d="M-3-3L34-3Q36 8 28 14Q20 14 14 22Q14 32 6 36L-3 36Z" fill="{INK}" stroke="{PAPER}" stroke-width="1.6" stroke-linejoin="round"/>'
              + sakura(cv, 14, 14, 1.15, 15) + sakura(cv, 23, 6, .7, -20) + sakura(cv, 6, 23, .7, 40))
    cv.sym("co", corner)
    body = "".join(f'<use href="#bd{n}" transform="rotate({r} 45 45)"/>' for r in (0, 90, 180, 270) for n in ("st", "co"))
    return cv.out(body, "0 0 90 90", "width='90' height='90'")


def top_piece():
    cv = Cv("tp", OL)
    return cv.out(f'<path d="M14 66Q60 78 106 66" fill="none"/>' + oni(cv), "0 0 120 72")


def bottom_piece():
    cv = Cv("bp", OL)
    i = katana(cv, 44, 36, 38, .72) + katana(cv, 40, 36, -38, .72) + sakura(cv, 38, 36, 1.5, 10) + sakura(cv, 62, 52, 1, -25) + sakura(cv, 14, 54, .9, 30)
    return cv.out(i, "0 0 76 66")


SCENE_KF = ("<style>@keyframes calm{0%,55%{opacity:1}100%{opacity:0}}@keyframes fadein{from{opacity:0}to{opacity:1}}@keyframes sunr{from{transform:scale(.2);opacity:0}to{transform:none;opacity:1}}"
            "@keyframes slash{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}@keyframes gone{0%,55%{opacity:1}100%{opacity:0}}@keyframes flash{0%,100%{opacity:0}40%{opacity:.75}}"
            "@keyframes burst{0%{transform:translate(0,0) rotate(0) scale(.3);opacity:0}15%{opacity:1}100%{transform:translate(var(--dx),var(--dy)) rotate(300deg) scale(1);opacity:1}}"
            "@keyframes drift{0%,100%{transform:translate(0,0) rotate(0)}50%{transform:translate(6px,10px) rotate(25deg)}}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")


def scene():
    cv = Cv("sc", OL)
    cv.defs += ('<linearGradient id="mist" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4efe6" stop-opacity=".45"/><stop offset=".55" stop-color="#f4efe6" stop-opacity=".15"/><stop offset="1" stop-color="#f4efe6" stop-opacity="0"/></linearGradient>')
    g = SCENE_KF + '<g style="animation:calm 4.8s ease-out forwards">'
    g += '<rect width="300" height="300" fill="url(#mist)" style="animation:fadein 1.2s both"/>'
    g += (f'<path d="M0 220Q40 170 90 200T170 176T240 196T300 168V300H0Z" fill="#6b6460" opacity=".3"/>'
          f'<path d="M0 250Q60 214 120 238T220 222T300 236V300H0Z" fill="#3a3432" opacity=".35"/>')
    g += (f'<g style="transform-origin:222px 84px;animation:sunr 1.4s cubic-bezier(.2,1.2,.4,1) .2s both"><circle cx="222" cy="84" r="46" fill="#fff" opacity=".35"/>'
          f'<circle cx="222" cy="84" r="34" fill="{RED}" stroke="{OL}" stroke-width="3"/><path d="M204 70Q214 58 230 58" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".6"/></g>')
    # torii à droite
    g += (f'<g style="animation:fadein 1.2s ease-out 1s both" stroke="{PAPER}" stroke-width="2" stroke-linejoin="round"><path d="M226 232V160H234V232ZM266 232V160H274V232Z" fill="{INK}"/>'
          f'<path d="M218 150Q250 140 282 150L280 160Q250 152 220 160Z" fill="{RED}" stroke="{INK}" stroke-width="2.6"/><path d="M228 172H272V180H228Z" fill="{INK}"/></g>')
    sl = "M-10 270Q120 170 312 24"
    g += (f'<g style="animation:gone 5s ease-in forwards"><path d="{sl}" pathLength="1" fill="none" stroke="{INK}" stroke-width="12" stroke-dasharray="1" stroke-linecap="round" style="animation:slash .5s cubic-bezier(.6,0,.2,1) 1.6s both"/>'
          f'<path d="{sl}" pathLength="1" fill="none" stroke="#fff" stroke-width="2.4" stroke-dasharray="1" stroke-linecap="round" style="animation:slash .5s cubic-bezier(.6,0,.2,1) 1.65s both"/></g>')
    g += f'<rect width="300" height="300" fill="#fff" style="animation:flash .6s ease-out 2s both"/>'
    sp = [(-60, -50, 0), (70, -70, 1), (-110, 20, 2), (50, 70, 3), (-30, 95, 4), (120, 10, 5)]
    for i, (dx, dy, k) in enumerate(sp):
        g += (f'<g transform="translate({150 + (i * 17) % 40 - 20} {130 + (i * 23) % 40 - 20})"><g style="--dx:{dx}px;--dy:{dy}px;animation:burst 1.4s ease-out {2 + i * .08:.2f}s both">'
              f'{sakura(cv, 0, 0, 1.5 + (i % 3) * .3, i * 40)}</g></g>')
    fin = [(28, 120, 1.4), (14, 160, 1.1), (284, 250, 1.5), (262, 276, 1.1), (40, 26, 1.5), (280, 30, 1.2)]
    for j, (x, y, s) in enumerate(fin):
        g += f'<g style="animation:fadein .8s ease-out {3.4 + j * .15:.2f}s both"><g style="animation:drift {5 + j}s ease-in-out infinite">{sakura(cv, x, y, s, j * 50)}</g></g>'
    g += "</g>" + '<g style="animation:fadein 1s ease-out 3.6s both" opacity=".3">' + sakura(cv, 272, 112, 1.5, 20) + "</g>"
    return cv.out(g, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")


def cursor():
    cv = Cv("cu", OL)
    return f"<defs>{cv.defs}</defs>" + katana(cv, 0, 0, 0, 0) if False else cursor_()


def cursor_():
    cv = Cv("cu", OL)
    inner = katana(cv, 5, 5, 45, .6)
    return f"<defs>{cv.defs}</defs>" + inner


def sprite(base, wh=False):
    cv = Cv("sp", OL)
    inner = f'<g transform="scale(1.05)">{sakura(cv, 0, 0, 1, 0, base)}</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-13 -14 26 28"><defs>{cv.defs}</defs>{inner}</svg>'


def banner():
    cv = Cv("bn", OL)
    cv.defs += ('<linearGradient id="pp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f8f3e8"/><stop offset="1" stop-color="#d8cdb6"/></linearGradient>'
                '<radialGradient id="hz" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#d7263d" stop-opacity=".35"/><stop offset="1" stop-color="#d7263d" stop-opacity="0"/></radialGradient>')
    g = ("<style>@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.05)}}@keyframes fl{0%{transform:translate(0,-30px) rotate(0);opacity:0}10%{opacity:1}90%{opacity:1}100%{transform:translate(-60px,270px) rotate(380deg);opacity:0}}"
         "@keyframes scarf{0%{transform:rotate(-6deg) skewX(-4deg)}100%{transform:rotate(7deg) skewX(6deg)}}@keyframes mist{0%{transform:translateX(-30px)}100%{transform:translateX(30px)}}"
         "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
    g += '<rect width="800" height="240" fill="url(#pp)"/>'
    g += (f'<path d="M0 150Q80 100 160 140T300 120T420 150T560 110T700 140T800 120V240H0Z" fill="#8c8782" opacity=".35"/>'
          f'<path d="M0 170Q120 130 240 165T480 150T700 170T800 155V240H0Z" fill="#5d5753" opacity=".45"/>')
    g += f'<g style="transform-origin:420px 110px;animation:pulse 7s ease-in-out infinite"><circle cx="420" cy="110" r="92" fill="url(#hz)"/><circle cx="420" cy="110" r="62" fill="{RED}" stroke="{OL}" stroke-width="3.4"/><path d="M382 92Q394 66 424 62" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".55"/></g>'
    # torii au centre gauche
    g += (f'<g stroke="{PAPER}" stroke-width="2.4" stroke-linejoin="round"><path d="M296 214V120H308V214ZM372 214V120H384V214Z" fill="{INK}"/>'
          f'<path d="M282 108Q340 92 398 108L394 122Q340 108 286 122Z" fill="{RED}" stroke="{INK}" stroke-width="3.4"/><path d="M300 138H380V148H300Z" fill="{INK}"/></g>')
    g += f'<path d="M0 214Q150 190 330 212T640 206T800 200V240H0Z" fill="{INK}" opacity=".9"/><path d="M0 214Q150 190 330 212T640 206T800 200" fill="none" stroke="#fff" stroke-width="1.6" opacity=".5"/>'
    # samouraï à droite : silhouette à l'encre, kasa, katana levé, écharpe rouge
    sam = (f'<g transform="translate(520 214)">'
           f'<path d="M-30 0L-18-54Q0-62 18-54L30 0Z" fill="{INK}" stroke="{PAPER}" stroke-width="2" stroke-linejoin="round"/>'
           f'<path d="M-16-50Q0-56 16-50L22-30Q0-24-22-30Z" fill="{INK}" stroke="{PAPER}" stroke-width="2" stroke-linejoin="round"/>'
           f'<circle cx="0" cy="-66" r="9" fill="{INK}" stroke="{PAPER}" stroke-width="2"/>'
           f'<path d="M-30-72L0-96L30-72Q0-66-30-72Z" fill="#d9c27a" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
           f'<g style="transform-origin:-10px -54px;animation:scarf 1.6s ease-in-out infinite alternate"><path d="M-10-56Q-40-60-62-46Q-44-44-34-38Q-48-36-58-26Q-30-30-12-44Z" fill="{RED}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/></g>'
           + katana(cv, 14, -50, -52, 1.5).replace('stroke="#1a1416"', 'stroke="#1a1416"') + "</g>")
    g += sam
    # branche de cerisier en haut à droite, pin d'encre en haut à gauche
    g += (f'<path d="M830 -4Q720 20 640 74Q600 96 560 90" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
          f'<path d="M830 -4Q720 20 640 74" fill="none" stroke="{PAPER}" stroke-width="1.4" opacity=".5"/>'
          + "".join(sakura(cv, x, y, s, r) for x, y, s, r in ((690, 40, 2.4, 10), (640, 72, 2.2, 40), (730, 22, 1.8, 70), (590, 92, 1.8, -20), (760, 58, 1.8, 20), (672, 22, 1.4, 50)))
          + f'<path d="M-10 0Q60 20 120 70M30 14Q70 6 110 22M60 30Q96 24 140 40" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/>'
          + "".join(f'<path d="M{x} {y}l10-14M{x} {y}l16-4M{x} {y}l12 8" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>' for x, y in ((100, 60), (118, 70), (84, 46), (62, 30))))
    for i, (x, s, d) in enumerate(((120, 1.4, 0), (240, 1.8, 4), (460, 1.4, 8), (640, 1.8, 2), (730, 1.4, 6))):
        g += f'<g transform="translate({x} 0)"><g style="animation:fl {9 + i}s linear {-d}s infinite">{sakura(cv, 0, 0, s, i * 40)}</g></g>'
    return cv.out(g, "0 0 800 240", "preserveAspectRatio='xMidYMid slice'")


def build():
    SL = "preserveAspectRatio='xMidYMid slice'"
    B = border_img()
    css = [
        f'.av.fr-sa-kabuto::before{{inset:-20%;border-radius:0;border:0;background:{frame()} center/100% 100% no-repeat;'
        '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px #d7263d66) drop-shadow(0 2px 3px #0008)}.fr-sa-kabuto::after{content:none}',
        f'.pfr.pf-sa-oni{{background:none;box-shadow:none;border:20px solid transparent;border-image:{B} 30 round;filter:drop-shadow(0 2px 2px #0006)}}'
        f'.pfr.pf-sa-oni::before{{inset:-20px;background:{top_piece()} top center/150px 90px no-repeat}}'
        f'.pfr.pf-sa-oni::after{{inset:-20px;background:{bottom_piece()} bottom right/92px 80px no-repeat}}',
        f'.pfx-sa-eclair::before{{background:{scene()} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-sa-eclair::after{{display:none}}',
        f'.banner.bn-sa-encre{{background:{banner()} center/cover no-repeat}}',
        f'.nf-sa-lame{{color:#fff;text-shadow:0 0 2px {RED},0 0 9px {RED},0 0 18px #d7263d99}}',
    ]
    return {
        "css": "\n".join(css),
        "curs": {"sa-katana": [cursor_(), 2, 2]},
        "trails": {"sa-petales": {"sprites": [sprite(c) for c in (PINK, "#ffffff", "#ff8fab")], "size": [9, 15], "vx": [-.25, .25], "vy": [.05, .3], "life": [650, 1100]}},
        "labels": {"frame": [["sa-kabuto", "Kabuto"]], "pframe": [["sa-oni", "Masque oni"]],
                   "effect": [["sa-eclair", "Éclair de lame"]], "banner": [["sa-encre", "Soleil d'encre"]],
                   "name": [["sa-lame", "Lame rouge"]], "cur": [["sa-katana", "Katana"]], "trail": [["sa-petales", "Pétales de cerisier"]]},
        "packs": {"ink-steel": ["Encre et acier", "Encre de Chine, kabuto, masque oni, katana et cerisiers."]},
        "hero": {"samourai": ["bn-sa-encre", "Nouveau"]},
        "en": {"Kabuto": "Kabuto", "Masque oni": "Oni mask", "Éclair de lame": "Blade flash", "Soleil d'encre": "Ink sun", "Lame rouge": "Red blade",
               "Katana": "Katana", "Pétales de cerisier": "Cherry petals", "Nouveau": "New",
               "Encre de Chine, kabuto, masque oni, katana et cerisiers.": "India ink, kabuto helmet, oni mask, katana and cherry blossoms."},
    }


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "ink-steel.js")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("// Généré par tools/pack_ink_steel.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(build(), ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
