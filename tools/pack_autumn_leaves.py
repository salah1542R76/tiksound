"""Pack « Feuillage d'automne » (v2) : renard, érables, glands, citrouille. Écrit packs/autumn-leaves.js.

Créations originales (dessins faits pour TikWave). Lancer : .venv/Scripts/python.exe tools/pack_autumn_leaves.py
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


ORANGE, RUST, GOLD, BROWN, CREAM, RED = "#ee7d1c", "#a8321a", "#f4b32c", "#6b3414", "#fff1d6", "#d23a1e"
OL = "#4a1a0c"


def maple_d():
    lobes = [(0, 1.0), (58, .9), (122, .64), (-122, .64), (-58, .9)]
    pts = []
    def pol(a, r):
        t = math.radians(a)
        return (r * math.sin(t), -r * math.cos(t))
    seq = []
    order = sorted(lobes, key=lambda l: l[0] if l[0] >= 0 else l[0] + 360)
    # parcours horaire depuis le haut : 0, 58, 122, 238(-122), 302(-58)
    angs = [(0, 1.0), (58, .9), (122, .64), (238, .64), (302, .9)]
    notch = [(31, .56), (90, .5), (180, .3), (270, .5), (329, .56)]
    for i, (a, r) in enumerate(angs):
        seq.append(pol(a - 17, r * .74))
        seq.append(pol(a, r))
        seq.append(pol(a + 17, r * .74))
        seq.append(pol(*notch[i]))
    return poly(seq)


MAPLE = maple_d()


def oak_d():
    half = []
    n = 13
    for i in range(n):
        u = i / (n - 1)
        y = -1 + 1.95 * u
        w = .5 * math.sin(math.pi * (.04 + .92 * u)) ** .75 * (1.0 if i % 2 else .66)
        half.append((-w, y))
    right = [(-x, y) for x, y in reversed(half[1:-1])]
    return crm([(0, -1.04)] + half[1:-1] + [(0, .98)] + right)


OAK = oak_d()


def leaf(cv, kind, base, ol=OL):
    d = MAPLE if kind == "m" else OAK
    body = ln("M0 .1V1.25", BROWN, .16) if False else ""
    veins = ("M0 .2L0 -.78M0 .1L.5-.45M0 .1L-.5-.45M0 .25L.55 .15M0 .25L-.55 .15" if kind == "m" else "M0 .9V-.8M0 .4L.3 .2M0 .4L-.3 .2M0 -.1L.3-.3M0 -.1L-.3-.3")
    return (ln("M0 .2V.9", ol, .2) + ln("M0 .2V.9", BROWN, .09)
            + cv.shape(d, base, sw=.14 * 1, ol=ol, dx=-.07, dy=-.07)
            + ln(veins, mix(base, ol, .55), .05, 'opacity=".75"'))


def acorn(cv, x, y, s, rot=0):
    nut = "M-6 -3C-7 7-2 14 0 16C2 14 7 7 6 -3Z"
    cap = "M-8 -2C-9-10-3-12 0-12C3-12 9-10 8-2C4 0-4 0-8-2Z"
    g = (cv.shape(nut, "#d99a3c", 3, OL) + cv.shape(cap, "#7a4018", 3, OL)
         + ln("M-5-6L-1-2M0-8L4-3M-5-2L-3 0", "#4a1a0c", 1.1, 'opacity=".6"') + ln("M0-12V-16", OL, 3.2) + ln("M0-12V-15.5", BROWN, 1.4)
         + hi("M-3 5Q-3 9-1 12", "#fff0c0", 1.4, .7))
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({f(s)})">{g}</g>'


def L(cv, x, y, R, rot, base, kind="m"):
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({f(R)})">{leaf(cv, kind, base)}</g>'


def fox(cv):
    head_half = [(50, 1), (36, 2), (22, 7), (11, 16), (4, 28), (1, 38), (1, 38), (9, 35), (16, 39), (16, 39), (22, 31), (31, 26), (40, 24.5), (50, 25)]
    head = crm(sym(head_half))
    ear = lambda s: (f'<g transform="translate(100 0) scale(-1 1)">' if s else "<g>")
    out = ""
    for m in (0, 1):
        e = ear(m)
        e += cv.shape(crm([(11, 22), (12, 6), (15, -17), (15, -17), (25, -9), (42, 5), (42, 5), (30, 14)], True, 1 / 8), ORANGE, 3, OL)
        e += cv.shape(crm([(19, 14), (19.5, 1), (20, -8), (20, -8), (27, -1), (34, 7), (34, 7), (27, 12)], True, 1 / 8), "#7a2418", 0.1, "#7a2418", -1, -1)
        e += cv.shape(crm([(15, -17), (15, -17), (16.5, -9), (22, -10)], True, 1 / 8), "#2a0f08", .1, "#2a0f08", 0, 0)
        out += e + "</g>"
    out += cv.shape(head, ORANGE, 3.2, OL)
    hid = cv.last
    out += (f'<g clip-path="url(#c{hid})">'
            + f'<path d="M-5 27C15 21 31 32 50 29C69 32 85 21 105 27V48H-5Z" fill="#fff6e6"/>'
            + f'<path d="M-5 31C12 27 28 36 50 33C72 36 88 27 105 31V48H-5Z" fill="#f1dfc8" opacity=".9"/>'
            + f'<path d="M30 4Q50 -2 70 4Q60 9 50 8Q40 9 30 4Z" fill="#ffa447" opacity=".9"/></g>')
    out += (ln(head, OL, 3.2) .replace('fill="none"', 'fill="none"'))
    out += ln("M29 14Q34 7 40 14", OL, 2.8) + ln("M60 14Q66 7 71 14", OL, 2.8)
    out += f'<ellipse cx="26" cy="19" rx="4" ry="2.6" fill="#ff7a6a" opacity=".55"/><ellipse cx="74" cy="19" rx="4" ry="2.6" fill="#ff7a6a" opacity=".55"/>'
    out += cv.shape("M44 19.5C44 17.5 56 17.5 56 19.5C56 22.5 52 25 50 25C48 25 44 22.5 44 19.5Z", "#3a1a14", 2, OL) + hi("M47 19.3H51", "#fff", 1.4, .7)
    out += hi("M20 8Q27 3 34 3", "#fff", 2.2, .6)
    return out


def frame():
    cv = Cv("fr", OL)
    inner = fox(cv)
    inner += (L(cv, 6, 96, 19, -75, ORANGE, "o") + L(cv, 20, 84, 23, -28, RED) + L(cv, 42, 98, 19, 28, GOLD)
              + L(cv, 30, 73, 14, -52, ORANGE) + acorn(cv, 52, 93, .8, 30)
              + L(cv, 92, 92, 17, 38, ORANGE) + acorn(cv, 72, 101, .7, -25)
              + star(112, 28, 4, "#fff3d0", .5) + star(-10, 50, 3, "#ffe8b0", 1.4))
    return cv.out(inner, "-20 -20 140 140")


def ell(cx, cy, rx, ry):
    return f"M{f(cx - rx)} {f(cy)}A{f(rx)} {f(ry)} 0 1 0 {f(cx + rx)} {f(cy)}A{f(rx)} {f(ry)} 0 1 0 {f(cx - rx)} {f(cy)}Z"


def blob(cx, cy, r, n=9, seed=0, sq=.92):
    return crm([(cx + r * (1 + .13 * math.sin(i * 2.3 + seed)) * math.cos(2 * math.pi * i / n),
                 cy + r * (sq + .12 * math.cos(i * 1.7 + seed)) * math.sin(2 * math.pi * i / n)) for i in range(n)])


def tree(cv, x, y, h, r, col, seed=0, ol=OL, sw=3):
    k = h / 60
    t = crm([(x - 6 * k, y), (x - 3.2 * k, y - h * .5), (x - 3 * k, y - h), (x + 3 * k, y - h), (x + 3.4 * k, y - h * .5), (x + 6 * k, y)], True, 1 / 7)
    out = cv.shape(t, "#7a4220", sw, ol)
    cy = y - h - r * .25
    for dx, dy, rr, sh in ((-.8, .25, .62, 1), (.82, .3, .6, 1), (0, -.05, 1, 0)):
        c = mix(col, "#2a0a04", .16) if sh else col
        out += cv.shape(blob(x + dx * r, cy + dy * r, r * rr, 9, seed + dx), c, sw, ol)
    return out


def pumpkin(cv, x, y, s=1, rot=0):
    g = ""
    for dx, rx, c in ((-10, 9, "#d9631a"), (10, 9, "#d9631a"), (-5.5, 9.5, "#ee7d1c"), (5.5, 9.5, "#ee7d1c"), (0, 9.5, "#f59a2c")):
        g += cv.shape(ell(dx, 0, rx, 12), c, 2.6, OL)
    g += (hi("M-14-5Q-14 0-12 5", "#fff", 1.5, .6) + cv.shape("M-3-12Q-4-19-1-21L3-21Q4-18 3-12Z", "#6b8f2a", 2.4, OL)
          + ln("M3-20Q9-22 9-17Q7-15 5-17", "#3f6a1a", 1.6))
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({f(s)})">{g}</g>'


# ── Cadre de profil : bordure de sous-bois (vigne + feuilles) en 9 tranches, grappe en haut, citrouille en bas à droite
def border_img():
    cv = Cv("bd", OL)
    cv.sym("mr", leaf(cv, "m", RED))
    cv.sym("mg", leaf(cv, "m", GOLD))
    cv.sym("oo", leaf(cv, "o", ORANGE))
    vp = "M-5 9Q10 5 22 10T50 9T80 10T96 8"
    vine = ln(vp, OL, 9.4) + ln(vp, "#8a4a22", 6.4) + ln("M-5 7Q10 3 22 8T50 7T80 8T96 6", "#c47a3e", 1.6, 'opacity=".8"')
    strip = vine + cv.use("mg", 45, 19, 8.5, 160)
    cv.sym("strip", strip)
    corner = (cv.use("oo", 21, 22, 13, 150) + cv.use("mr", 15, 14, 17, 120) + cv.use("mg", 25, 10, 9, 90))
    cv.sym("corner", corner)
    body = "".join(f'<use href="#bd{n}" transform="rotate({r} 45 45)"/>' for r in (0, 90, 180, 270) for n in ("strip", "corner"))
    return cv.out(body, "0 0 90 90", 'width="90" height="90"')


def top_piece():
    cv = Cv("tp", OL)
    i = ln("M4 40Q60 22 116 40", OL, 6) + ln("M4 40Q60 22 116 40", "#8a4a22", 3.6)
    i += (L(cv, 22, 34, 17, -70, ORANGE, "o") + L(cv, 98, 34, 17, 70, GOLD, "o") + L(cv, 36, 30, 21, -34, GOLD) + L(cv, 84, 30, 21, 34, ORANGE)
          + L(cv, 60, 26, 25, 0, RED) + acorn(cv, 44, 44, .8, 12) + acorn(cv, 76, 45, .8, -12) + L(cv, 60, 40, 13, 180, GOLD)
          + star(60, 4, 3.5, "#fff3d0", .2))
    return cv.out(i, "0 0 120 62")


def bottom_piece():
    cv = Cv("bp", OL)
    i = (L(cv, 20, 40, 18, -60, GOLD) + L(cv, 56, 36, 16, 60, RED) + pumpkin(cv, 40, 44, 1.2) + L(cv, 26, 50, 12, -110, ORANGE) + acorn(cv, 62, 52, .85, 20)
         + L(cv, 52, 56, 12, 100, GOLD, "o"))
    return cv.out(i, "0 0 76 66")


# ── Effet de profil : bourrasque de feuilles qui se posent
SCENE_KF = ("<style>@keyframes calm{0%,55%{opacity:1}100%{opacity:0}}@keyframes glowin{from{opacity:0}to{opacity:1}}"
            "@keyframes spin2{to{transform:rotate(1turn)}}"
            "@keyframes gust{0%{transform:translate(var(--x0),var(--y0)) rotate(0);opacity:0}8%{opacity:1}"
            "45%{transform:translate(var(--x1),var(--y1)) rotate(260deg);opacity:1}100%{transform:translate(var(--x2),var(--y2)) rotate(560deg);opacity:0}}"
            "@keyframes land{0%{transform:translateY(-40px) scale(.4);opacity:0}100%{transform:none;opacity:1}}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")


def scene():
    cv = Cv("sc", OL)
    for k, c in (("R", RED), ("G", GOLD), ("O", ORANGE)):
        cv.sym("m" + k, leaf(cv, "m", c))
    cv.sym("oO", leaf(cv, "o", ORANGE))
    cv.sym("oG", leaf(cv, "o", GOLD))
    cv.sym("oR", leaf(cv, "o", RED))
    rays = "".join(f'<path d="M150 150L{150 + 400 * math.sin(math.radians(a - 7)):.0f} {150 - 400 * math.cos(math.radians(a - 7)):.0f}L{150 + 400 * math.sin(math.radians(a + 7)):.0f} {150 - 400 * math.cos(math.radians(a + 7)):.0f}Z" fill="url(#rg)"/>'
                   for a in range(0, 360, 60))
    cv.defs += '<radialGradient id="rg" gradientUnits="userSpaceOnUse" cx="150" cy="150" r="320"><stop offset="0" stop-color="#ffe9a8" stop-opacity=".28"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></radialGradient>'
    cv.defs += '<radialGradient id="wg" cx=".5" cy=".3" r=".8"><stop offset="0" stop-color="#ffb347" stop-opacity=".55"/><stop offset="1" stop-color="#b8321e" stop-opacity="0"/></radialGradient>'
    g = SCENE_KF + '<g style="animation:calm 4.8s ease-out forwards">'
    g += '<rect width="300" height="300" fill="url(#wg)" style="animation:glowin 1.2s ease-out both"/>'
    g += f'<g style="transform-origin:150px 150px;animation:spin2 90s linear infinite"><g style="animation:glowin 2s ease-out both">{rays}</g></g>'
    gust = [("mR", 26), ("mG", 22), ("oO", 24), ("mO", 20), ("oR", 22), ("mG", 26), ("oG", 20), ("mR", 22), ("mO", 24)]
    for i, (nm, R) in enumerate(gust):
        y0 = 40 + (i * 53) % 190
        st = (f"--x0:340px;--y0:{y0}px;--x1:{150 - (i % 3) * 50}px;--y1:{y0 + 40 - (i * 37) % 90}px;--x2:-60px;--y2:{y0 + 80 + (i * 29) % 60}px;"
              f"animation:gust {3.2 + (i % 3) * .5}s ease-in-out {.5 + i * .22}s both")
        g += f'<g style="{st}">{cv.use(nm, 0, 0, R, 0)}</g>'
    fin = [("mR", 276, 272, 30, -20), ("oO", 244, 284, 26, 60), ("mG", 280, 236, 24, 40), ("mO", 256, 262, 22, 110),
           ("mG", 14, 118, 22, 30), ("oR", 8, 146, 20, -50), ("mO", 292, 150, 22, -30), ("mR", 290, 190, 20, 70),
           ("mO", 16, 22, 26, 20), ("mR", 40, 8, 22, 70), ("mG", 284, 18, 24, -40)]
    for j, (nm, x, y, R, r) in enumerate(fin):
        g += f'<g style="animation:land .9s cubic-bezier(.2,1.3,.4,1) {3.6 + j * .14:.2f}s both">{cv.use(nm, x, y, R, r)}</g>'
    g += "</g>" + '<g style="animation:glowin 1s ease-out 3.6s both" opacity=".3">' + cv.use("mG", 272, 112, 22, -30) + "</g>"
    return cv.out(g, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")


def cursor():
    cv = Cv("cu", OL)
    inner = f'<g transform="translate(14.5 14.8) rotate(-40) scale(11.6)">{leaf(cv, "m", ORANGE)}</g>'
    return f"<defs>{cv.defs}</defs>" + inner


def sprite(base, kind):
    cv = Cv("sp", OL)
    inner = f'<g transform="scale(11)">{leaf(cv, kind, base)}</g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-13 -14 26 28"><defs>{cv.defs}</defs>{inner}</svg>'


def fox_full(cv):
    """Renard assis de face, plancher en y=0, centré en x=0 (hauteur ~72)."""
    cv.sym("fh", fox(cv))
    tail = crm([(12, -6), (32, -10), (50, -28), (50, -50), (42, -60), (36, -44), (30, -28), (16, -16)], True, 1 / 7)
    out = cv.shape(tail, ORANGE, 3, OL) + cv.shape(crm([(50, -50), (42, -60), (36, -46), (46, -42)], True, 1 / 7), "#fff6e6", 2.4, OL)
    out += cv.shape(crm([(-16, -6), (-22, -26), (-14, -48), (0, -54), (14, -48), (22, -26), (16, -6), (0, -1)], True, 1 / 7), ORANGE, 3, OL)
    out += cv.shape(crm([(-9, -8), (-11, -28), (0, -46), (11, -28), (9, -8), (0, -4)], True, 1 / 7), "#fff1dc", 2, OL)
    out += cv.shape(ell(-9, -3, 8, 4.6), "#3a1a14", 2.4, OL) + cv.shape(ell(9, -3, 8, 4.6), "#3a1a14", 2.4, OL)
    out += '<g transform="translate(-25 -62.5) scale(.5)">' + cv.use("fh") + "</g>"
    return out


def banner():
    cv = Cv("bn", OL)
    cv.sym("mR", leaf(cv, "m", RED)); cv.sym("mG", leaf(cv, "m", GOLD)); cv.sym("mO", leaf(cv, "m", ORANGE)); cv.sym("oO", leaf(cv, "o", ORANGE)); cv.sym("oR", leaf(cv, "o", RED))
    cv.defs += ('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c8501f"/><stop offset=".5" stop-color="#f59a3c"/><stop offset="1" stop-color="#ffd27a"/></linearGradient>'
                '<radialGradient id="sg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff6c8"/><stop offset=".5" stop-color="#ffe08a" stop-opacity=".6"/><stop offset="1" stop-color="#ffd27a" stop-opacity="0"/></radialGradient>'
                '<linearGradient id="gr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a3a16"/><stop offset="1" stop-color="#3f1a0a"/></linearGradient>')
    g = ("<style>@keyframes spin2{to{transform:rotate(1turn)}}@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.06)}}"
         "@keyframes fl{0%{transform:translate(0,-30px) rotate(0);opacity:0}10%{opacity:1}90%{opacity:1}100%{transform:translate(40px,260px) rotate(400deg);opacity:0}}"
         "@keyframes tw2{0%{transform:rotate(-5deg)}100%{transform:rotate(6deg)}}@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
    g += '<rect width="800" height="240" fill="url(#sky)"/>'
    rays = "".join(f'<path d="M400 120L{400 + 700 * math.sin(math.radians(a - 5)):.0f} {120 - 700 * math.cos(math.radians(a - 5)):.0f}L{400 + 700 * math.sin(math.radians(a + 5)):.0f} {120 - 700 * math.cos(math.radians(a + 5)):.0f}Z" fill="#fff3c0" opacity=".16"/>' for a in range(0, 360, 40))
    g += f'<g style="transform-origin:400px 120px;animation:spin2 160s linear infinite">{rays}</g>'
    g += '<g style="transform-origin:400px 120px;animation:pulse 6s ease-in-out infinite"><circle cx="400" cy="120" r="96" fill="url(#sg)"/><circle cx="400" cy="120" r="46" fill="#fff0b0" stroke="#ffd06a" stroke-width="3"/></g>'
    # collines lointaines
    far = "#b4532a"
    g += f'<path d="M0 150Q100 112 220 142T440 138T640 144T800 128V240H0Z" fill="{far}" opacity=".75"/>'
    for x, h, r, c in ((60, 30, 24, "#c8602a"), (740, 28, 22, "#d27a2e")):
        g += tree(cv, x, 150, h, r, c, x, mix(OL, "#d9892f", .4), 2)
    g += f'<path d="M0 176Q140 140 300 172T560 166T800 160V240H0Z" fill="#7b3716" stroke="{OL}" stroke-width="3"/>'
    g += tree(cv, 110, 190, 46, 44, "#e0561d", 1) + tree(cv, 700, 192, 48, 46, "#d8452a", 2)
    # héros : grand érable à gauche, renard assis à droite
    g += tree(cv, 318, 214, 92, 64, "#e8501f", 3, OL, 3.4)
    g += '<g transform="translate(470 218) scale(1.75)">' + fox_full(cv) + "</g>"
    g += f'<path d="M0 206Q200 190 420 208T800 200V240H0Z" fill="url(#gr)" stroke="{OL}" stroke-width="3"/>'
    for x, y, nm, R, r in ((60, 224, "mR", 22, 20), (180, 226, "mG", 20, 70), (760, 230, "mR", 24, 30), (520, 236, "mO", 18, 130)):
        g += cv.use(nm, x, y, R, r)
    g += pumpkin(cv, 566, 214, 1.1) 
    for i, (x, nm, R, d) in enumerate(((90, "mR", 12, 0), (250, "mG", 14, 5), (520, "mO", 13, 3), (730, "mG", 14, 1))):
        g += f'<g transform="translate({x} 0)"><g style="animation:fl {10 + i}s linear {-d}s infinite">{cv.use(nm, 0, 0, R, 0)}</g></g>'
    return cv.out(g, "0 0 800 240", "preserveAspectRatio='xMidYMid slice'")


CSS_PARTS = None


def build():
    import urllib.parse as up
    SL = "preserveAspectRatio='xMidYMid slice'"
    B = border_img()
    css = [
        f'.av.fr-au-renard::before{{inset:-20%;border-radius:0;border:0;background:{frame()} center/100% 100% no-repeat;'
        '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px #f2b13466) drop-shadow(0 2px 3px #0008)}.fr-au-renard::after{content:none}',
        f'.pfr.pf-au-sous-bois{{background:none;box-shadow:none;border:20px solid transparent;border-image:{B} 30 round;filter:drop-shadow(0 2px 2px #0006)}}'
        f'.pfr.pf-au-sous-bois::before{{inset:-20px;background:{top_piece()} top center/176px 91px no-repeat}}'
        f'.pfr.pf-au-sous-bois::after{{inset:-20px;background:{bottom_piece()} bottom right/92px 80px no-repeat}}',
        f'.pfx-au-rayon::before{{background:{scene()} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-au-rayon::after{{display:none}}',
        f'.banner.bn-au-couchant{{background:{banner()} center/cover no-repeat}}',
        '.nf-au-braise{color:#ffc777;text-shadow:0 0 3px #e8731a,0 0 10px #e8731acc,0 0 20px #b8321e88}',
    ]
    spr = [sprite(RED, "m"), sprite(GOLD, "o"), sprite(ORANGE, "m")]
    return {
        "css": "\n".join(css),
        "curs": {"au-erable": [cursor(), 6, 5]},
        "trails": {"au-feuilles": {"sprites": spr, "size": [10, 17], "vx": [-.25, .25], "vy": [.05, .3], "life": [650, 1100]}},
        "labels": {"frame": [["au-renard", "Chapeau renard"]], "pframe": [["au-sous-bois", "Sous-bois doré"]],
                   "effect": [["au-rayon", "Rayon d'automne"]], "banner": [["au-couchant", "Forêt au couchant"]],
                   "name": [["au-braise", "Braise d'automne"]], "cur": [["au-erable", "Feuille d'érable"]], "trail": [["au-feuilles", "Feuilles qui tombent"]]},
        "packs": {"autumn-leaves": ["Feuillage d'automne", "Feuilles d'érable et de chêne, glands, renard et lumière dorée."]},
        "hero": {"automne": ["bn-au-couchant", "Nouveau"]},
        "en": {"Chapeau renard": "Fox hat", "Sous-bois doré": "Golden woods", "Rayon d'automne": "Autumn sunbeam", "Forêt au couchant": "Forest at sunset",
               "Braise d'automne": "Autumn ember", "Feuille d'érable": "Maple leaf", "Feuilles qui tombent": "Falling leaves", "Nouveau": "New",
               "Feuilles d'érable et de chêne, glands, renard et lumière dorée.": "Maple and oak leaves, acorns, a fox and golden light."},
    }


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "autumn-leaves.js")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("// Généré par tools/pack_autumn_leaves.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(build(), ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
