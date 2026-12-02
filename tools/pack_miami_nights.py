"""Pack « Miami Nights » (v2) : palmiers, hibiscus, voiture de sport, coucher de soleil rétro. Écrit packs/miami-nights.js.

Créations originales (dessins faits pour TikWave). Lancer : .venv/Scripts/python.exe tools/pack_miami_nights.py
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

PINK, CYAN, PUR, GREEN, SUN1 = "#ff4fb8", "#3ef2ff", "#2a0b3e", "#22b87c", "#ffe66d"


def ell(cx, cy, rx, ry):
    return f"M{f(cx - rx)} {f(cy)}A{f(rx)} {f(ry)} 0 1 0 {f(cx + rx)} {f(cy)}A{f(rx)} {f(ry)} 0 1 0 {f(cx - rx)} {f(cy)}Z"


def frond_d(N=9):
    up, lo = [], []
    for i in range(N + 1):
        t = i / N
        px, py = t, -.38 * math.sin(math.pi * t * .85) + .28 * t * t
        dx, dy = 1, -.38 * math.pi * .85 * math.cos(math.pi * t * .85) + .56 * t
        n = math.hypot(dx, dy)
        nx, ny = -dy / n, dx / n
        w = .21 * math.sin(math.pi * (t * .92 + .04)) ** .75
        up.append((px + nx * w * (1 if i % 2 else .55), py + ny * w * (1 if i % 2 else .55)))
        lo.append((px - nx * w * (.55 if i % 2 else 1), py - ny * w * (.55 if i % 2 else 1)))
    tip = (px + dx / n * .07, py + dy / n * .07)
    return poly(up + [tip] + lo[::-1]), "M0 0" + "".join(f"L{f(.01 * round(100 * (t / 9)))} {f(.01 * round(100 * (-.38 * math.sin(math.pi * (t / 9) * .85) + .28 * (t / 9) ** 2)))}" for t in range(1, 10))


def frond(cv, col=GREEN):
    d, spine = frond_d()
    return cv.shape(d, col, .06, PUR, -.03, -.03) + ln(spine, mix(col, "#ffffff", .5), .035, 'opacity=".7"')


def hibiscus(cv):
    pet = ""
    for k in range(5):
        a = math.radians(k * 72)
        c, s = math.cos(a), math.sin(a)
        pts = [(0, 0), (-6, -4), (-9, -12), (-4, -17), (3, -16), (8, -11), (6, -4)]
        q = [(x * c - y * s, x * s + y * c) for x, y in pts]
        pet += crm(q, True, 1 / 6)
    g = cv.shape(pet, "#ff5aa8", 2.6, "#5a0b3a", -2, -2)
    g += f'<circle r="4.4" fill="#c4147a"/>' + ln("M0 0L9-10", "#ffd45e", 1.8) + "".join(f'<circle cx="{9 + k * .8}" cy="{-10 - k * .4}" r="1.3" fill="#ffb02e"/>' for k in (0, 1))
    g += hi("M-8-12Q-5-16-1-16", "#fff", 1.6, .7)
    return g


def car_g(cv):
    body = "M0 14L2 8Q10 6.5 19 5L29-1.5Q42-5 52 1.5L60 6Q67 8 67 14Z"
    g = f'<ellipse cx="33" cy="19" rx="38" ry="3.6" fill="{CYAN}" opacity=".6"/>'
    g += cv.shape(body, PINK, 2.8, PUR)
    g += cv.shape("M28 5L33-.2Q42-2.6 49 2.2L52 5Z", "#8fe9ff", 2, PUR) + hi("M34 .6Q40-1 46 1", "#fff", 1.2, .8)
    g += ln("M4 11H64", "#ffd1ef", 1.2, 'opacity=".8"') + cv.shape("M58 7L66 9L66 12L58 11Z", "#fff6c2", 1.8, PUR)
    g += cv.shape(poly([(0, 6), (-3, 4), (-3, 6.4), (2, 9)]), "#c4147a", 1.8, PUR)
    for x in (14, 51):
        g += f'<circle cx="{x}" cy="14.5" r="6" fill="#140616" stroke="{PUR}" stroke-width="2.4"/><circle cx="{x}" cy="14.5" r="3" fill="#d6d6e6"/><circle cx="{x}" cy="14.5" r="1.1" fill="#140616"/>'
    return g


def retro_sun(cv, cx, cy, r, bands=5, ol=True):
    cv.n += 1
    mid = f"{cv.p}m{cv.n}"
    cuts = "".join(f'<rect x="{cx - r - 2}" y="{cy + r * (i / bands) * .9:.1f}" width="{2 * r + 4}" height="{r * .05 * (i + 1):.1f}" fill="#000"/>' for i in range(1, bands + 1))
    if "sun" not in cv.defs:
        cv.defs += (f'<linearGradient id="{cv.p}sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SUN1}"/><stop offset=".5" stop-color="#ff8a5c"/><stop offset="1" stop-color="#ff3d9a"/></linearGradient>')
    cv.defs += f'<mask id="{mid}"><rect x="{cx - r - 3}" y="{cy - r - 3}" width="{2 * r + 6}" height="{2 * r + 6}" fill="#fff"/>{cuts}</mask>'
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{cv.p}sun)" mask="url(#{mid})"/>' + ln(f"M{cx - r * .6:.0f} {cy - r * .62:.0f}Q{cx - r * .3:.0f} {cy - r * .9:.0f} {cx + r * .1:.0f} {cy - r * .95:.0f}", "#fff", max(2, r * .05), 'opacity=".55"')


def frame():
    cv = Cv("fr", PUR)
    cv.sym("fr", frond(cv))
    cv.sym("hb", hibiscus(cv))
    cv.sym("car", car_g(cv))
    g = ""
    for a, ln_, m in ((-60, 54, 0), (-25, 58, 0), (14, 52, 0), (-120, 54, 1), (-155, 58, 1), (166, 52, 1)):
        pass
    for a, L_ in ((-40, 50), (8, 56), (52, 48)):
        g += f'<use href="#frfr" transform="translate(50 4) rotate({a}) scale({L_})"/>'
        g += f'<use href="#frfr" transform="translate(50 4) scale(-1 1) rotate({a}) scale({L_})"/>'
    g += cv.shape(ell(46, 4, 5, 5), "#7a4220", 2.4, PUR) + cv.shape(ell(54, 6, 5, 5), "#8f5228", 2.4, PUR)
    g += f'<use href="#frhb" transform="translate(14 22) scale(1.05) rotate(-20)"/><use href="#frhb" transform="translate(30 8) scale(.7) rotate(30)"/>'
    g += f'<g transform="translate(19 92) scale(.95)"><use href="#frcar"/></g>'
    g += star(108, 70, 4, "#c8fbff", .4) + star(-6, 74, 3, "#fff3fb", 1.2)
    return cv.out(g, "-20 -20 140 140")


def border_img():
    cv = Cv("bd", PUR)
    cv.sym("hb", hibiscus(cv))
    wave = "M-5 4H95V9Q88 15 80 9T66 9T52 9T38 9T24 9T10 9T-5 9Z"
    strip = (f'<path d="{wave}" fill="#27b6d8" stroke="{PUR}" stroke-width="2.4" stroke-linejoin="round"/><path d="M-5 -3H95V6H-5Z" fill="#ff8a5c" stroke="{PUR}" stroke-width="2.4"/>'
             + ln("M-5 5H95", "#fff", 2.2, 'opacity=".85"') + ln("M-5 2H95", "#ffe66d", 1.4, 'opacity=".7"') + ln("M3 12Q9 8 15 12T27 12T39 12T51 12T63 12", "#bff4ff", 1.2, 'opacity=".8"'))
    cv.sym("st", strip)
    corner = (f'<path d="M-3-3H30V4Q20 4 14 12Q10 22 4 30H-3Z" fill="#27b6d8" stroke="{PUR}" stroke-width="2.4" stroke-linejoin="round"/>'
              f'<g transform="translate(13 13) scale(.78)"><use href="#bdhb"/></g>')
    cv.sym("co", corner)
    body = "".join(f'<use href="#bd{n}" transform="rotate({r} 45 45)"/>' for r in (0, 90, 180, 270) for n in ("st", "co"))
    return cv.out(body, "0 0 90 90", "width='90' height='90'")


def top_piece():
    cv = Cv("tp", PUR)
    cv.sym("fr", frond(cv))
    cv.sym("hb", hibiscus(cv))
    g = retro_sun(cv, 60, 40, 30, 4) + ln("M30 40H90", PUR, 0)
    g = f'<circle cx="60" cy="40" r="32" fill="{PINK}" opacity=".35"/>' + retro_sun(cv, 60, 40, 28, 4) + f'<circle cx="60" cy="40" r="28" fill="none" stroke="{PUR}" stroke-width="2.6" stroke-dasharray="0"/>'
    for a, L_ in ((-48, 40), (-2, 44), (42, 36)):
        g += f'<use href="#tpfr" transform="translate(60 36) rotate({a}) scale({L_})"/><use href="#tpfr" transform="translate(60 36) scale(-1 1) rotate({a}) scale({L_})"/>'
    g += f'<use href="#tphb" transform="translate(36 46) scale(.95) rotate(-20)"/><use href="#tphb" transform="translate(86 44) scale(.8) rotate(25)"/><use href="#tphb" transform="translate(60 52) scale(.7)"/>'
    return cv.out(g, "0 -10 120 78")


def bottom_piece():
    cv = Cv("bp", PUR)
    cv.sym("hb", hibiscus(cv))
    board = cv.shape(crm([(0, -30), (8, -20), (10, 0), (8, 22), (0, 30), (-8, 22), (-10, 0), (-8, -20)], True, 1 / 6), "#fff6e6", 2.6, PUR)
    board += f'<path d="M-3-24Q0-14 0 28" stroke="{PINK}" stroke-width="3" fill="none" stroke-linecap="round"/><path d="M-9-6H9" stroke="{CYAN}" stroke-width="3" opacity=".9"/>'
    wave = cv.shape("M0 40Q10 24 26 28Q22 34 30 36Q16 42 12 52H0Z", "#27b6d8", 2.6, PUR) + hi("M4 38Q10 30 20 30", "#fff", 2, .8)
    g = f'<g transform="translate(46 30) rotate(24) scale(.8)">{board}</g>' + f'<g transform="translate(30 20) scale(1.1)">{wave}</g>' + f'<use href="#bphb" transform="translate(24 40) scale(.9)"/>'
    return cv.out(g, "0 0 76 66")


SCENE_KF = ("<style>@keyframes calm{0%,55%{opacity:1}100%{opacity:0}}@keyframes fadein{from{opacity:0}to{opacity:1}}@keyframes rise{from{transform:translateY(160px)}to{transform:none}}"
            "@keyframes grow{from{transform:scale(0)}to{transform:scale(1)}}@keyframes drive{0%{transform:translateX(-130px);opacity:0}8%{opacity:1}92%{opacity:1}100%{transform:translateX(430px);opacity:0}}"
            "@keyframes sway{0%{transform:rotate(-2.5deg)}100%{transform:rotate(2.5deg)}}@keyframes tw{0%,100%{opacity:.3}50%{opacity:1}}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")


def palm(cv, x, y, h, lean, s=1.0, sway=0):
    k = h / 100
    tr = crm([(x - 5 * k, y), (x + lean * .3 - 3 * k, y - h * .55), (x + lean - 2.6 * k, y - h), (x + lean + 2.6 * k, y - h), (x + lean * .3 + 4 * k, y - h * .55), (x + 5.5 * k, y)], True, 1 / 7)
    g = cv.shape(tr, "#8a5230", 3, PUR) + "".join(ln(f"M{f(x + lean * q * q - 3.4 * k)} {f(y - h * q)}h{f(6.4 * k)}", PUR, 1, 'opacity=".5"') for q in (.2, .4, .6, .8))
    cr = "".join(f'<use href="#{cv.p}fr" transform="rotate({a}) scale({sg * 1} 1) scale({L_})"/>' for a, L_, sg in ())
    crown = ""
    for a, L_ in ((-80, 34), (-40, 40), (0, 38), (35, 32)):
        crown += f'<use href="#{cv.p}fr" transform="rotate({a}) scale({f(L_ * s)})"/><use href="#{cv.p}fr" transform="scale(-1 1) rotate({a}) scale({f(L_ * s)})"/>'
    crown += cv.shape(ell(-3, 3, 3.6, 3.6), "#7a4220", 2, PUR) + cv.shape(ell(3, 4, 3.6, 3.6), "#8f5228", 2, PUR)
    return g + f'<g transform="translate({f(x + lean)} {f(y - h)})"><g style="transform-origin:0 0;animation:sway {3 + sway}s ease-in-out {-sway}s infinite alternate">{crown}</g></g>'


def skyline(x0, base, w, seed, fill="#1b0a36", lit="#ffd36e", n=11, rim=PINK):
    out, x, k = "", x0, seed
    for _ in range(n):
        k = (k * 37 + 11) % 97
        bw, bh = 14 + k % 12, 26 + (k * 3) % 54
        out += f'<rect x="{x}" y="{base - bh}" width="{bw}" height="{bh}" fill="{fill}" stroke="{rim}" stroke-width="1.2" opacity=".95"/>'
        for wy in range(base - bh + 5, base - 4, 8):
            for wx in (x + 3, x + bw - 6):
                if (wx * 7 + wy * 3 + k) % 5 < 2:
                    out += f'<rect x="{wx}" y="{wy}" width="2.6" height="3.4" fill="{lit}"/>'
        x += bw + 2
        if x > x0 + w:
            break
    return out


def scene():
    cv = Cv("sc", PUR)
    cv.sym("fr", frond(cv))
    cv.sym("car", car_g(cv))
    cv.defs += '<radialGradient id="dusk" cx=".5" cy="1" r=".9"><stop offset="0" stop-color="#ff7a59" stop-opacity=".8"/><stop offset=".45" stop-color="#d63384" stop-opacity=".4"/><stop offset="1" stop-color="#2a0b4a" stop-opacity="0"/></radialGradient>'
    g = SCENE_KF + '<g style="animation:calm 4.6s ease-out forwards"><rect width="300" height="300" fill="url(#dusk)" style="animation:fadein 1.2s both"/>'
    g += f'<g style="animation:rise 1.8s cubic-bezier(.2,.8,.2,1) both">{retro_sun(cv, 150, 300, 60, 5)}<circle cx="150" cy="300" r="60" fill="none" stroke="{PUR}" stroke-width="3"/></g>'
    g += f'<g style="animation:fadein 1s ease-out 1.2s both" transform="translate(0 300) scale(1 .55) translate(0 -300)">{skyline(0, 300, 300, 3, n=18)}</g>'
    g += f'<g style="transform-origin:0 300px;animation:grow 1.1s cubic-bezier(.2,1.4,.4,1) .5s both">{palm(cv, 20, 308, 170, 18, 1.1)}</g>'
    g += f'<g style="transform-origin:300px 300px;animation:grow 1.1s cubic-bezier(.2,1.4,.4,1) .75s both">{palm(cv, 286, 308, 130, -16, .95, 1)}</g></g>'
    g += (f'<g style="animation:drive 2.6s cubic-bezier(.5,0,.5,1) 1.4s both"><path d="M-110 276H-4" stroke="{PINK}" stroke-width="5" stroke-linecap="round" opacity=".7"/><path d="M-80 268H-4" stroke="{CYAN}" stroke-width="3" stroke-linecap="round" opacity=".7"/>'
          f'<g transform="translate(0 244) scale(1.5)"><use href="#sccar"/></g></g>')
    g += f'<rect x="3" y="3" width="294" height="294" rx="18" fill="none" stroke="{PINK}" stroke-width="3" opacity=".0"/>'
    for j, (x, y) in enumerate(((50, 30), (250, 50), (150, 18))):
        g += f'<g style="animation:tw {2 + j * .5}s ease-in-out {j * .4}s infinite">{star(x, y, 5, "#fff3fb")}</g>'
    g += '<g style="animation:fadein 1s ease-out 3.6s both" opacity=".3">' + star(268, 104, 6, "#fff3fb") + star(246, 128, 4, "#c8fbff") + "</g>"
    return cv.out(g, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")


def banner():
    cv = Cv("bn", PUR)
    cv.sym("fr", frond(cv))
    cv.sym("car", car_g(cv))
    cv.defs += ('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a0b5e"/><stop offset=".45" stop-color="#8a2a8a"/><stop offset=".75" stop-color="#ff5a8a"/><stop offset="1" stop-color="#ffa05a"/></linearGradient>'
                '<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5a1a7a"/><stop offset="1" stop-color="#1a0833"/></linearGradient>')
    g = ("<style>@keyframes cruise{0%{transform:translateX(-170px)}100%{transform:translateX(980px)}}@keyframes shimmer{0%,100%{opacity:.25}50%{opacity:.85}}@keyframes sway{0%{transform:rotate(-2.5deg)}100%{transform:rotate(2.5deg)}}"
         "@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.03)}}@keyframes tw{0%,100%{opacity:.3}50%{opacity:1}}@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
    g += '<rect width="800" height="240" fill="url(#sky)"/>'
    g += "".join(f'<g style="animation:tw {2.5 + i * .3}s ease-in-out {-i * .4}s infinite">{star(x, y, s, "#fff")}</g>' for i, (x, y, s) in enumerate(((60, 26, 3), (170, 46, 2), (260, 18, 2.6), (540, 30, 2.8), (650, 52, 2), (740, 22, 3))))
    g += f'<g style="transform-origin:400px 160px;animation:pulse 8s ease-in-out infinite"><circle cx="400" cy="160" r="112" fill="{PINK}" opacity=".25"/>{retro_sun(cv, 400, 160, 92, 6)}<circle cx="400" cy="160" r="92" fill="none" stroke="{PUR}" stroke-width="3.4"/></g>'
    g += skyline(60, 176, 220, 5, n=12) + skyline(530, 176, 230, 9, n=12)
    g += f'<rect y="172" width="800" height="68" fill="url(#sea)"/><path d="M0 172H800" stroke="{PINK}" stroke-width="2.4"/>'
    g += "".join(f'<rect x="{400 - w / 2}" y="{180 + i * 8}" width="{w}" height="2.6" rx="1.3" fill="#ffb0d0" style="animation:shimmer {2.2 + i * .4}s ease-in-out {-i * .5}s infinite"/>' for i, w in enumerate((170, 134, 104, 76, 50, 28)))
    g += f'<rect y="214" width="800" height="26" fill="#0d0418"/><path d="M0 214H800" stroke="{CYAN}" stroke-width="2.4"/><path d="M0 228H800" stroke="{PINK}" stroke-width="1.6" stroke-dasharray="24 18" opacity=".7"/>'
    g += f'<g style="animation:cruise 9s linear infinite"><path d="M-90 226h86" stroke="{PINK}" stroke-width="4" stroke-linecap="round" opacity=".7"/><g transform="translate(0 196) scale(1.3)"><use href="#bncar"/></g></g>'
    g += palm(cv, 46, 250, 180, 26, 1.3) + palm(cv, 120, 252, 120, 16, .95, 1) + palm(cv, 758, 250, 170, -24, 1.25, .5) + palm(cv, 688, 252, 112, -12, .95, 1.4)
    return cv.out(g, "0 0 800 240", "preserveAspectRatio='xMidYMid slice'")


def cursor_():
    cv = Cv("cu", PUR)
    cv.sym("car", car_g(cv))
    return f"<defs>{cv.defs}</defs>" + '<g transform="rotate(-35 14 14)"><g transform="translate(0 6) scale(.38)"><use href="#cucar"/></g></g>'


def sprite(col, kind):
    cv = Cv("sp", PUR)
    if kind == 0:
        inner = f'<circle r="11" fill="{col}" opacity=".35"/>' + cv.shape(ell(0, 0, 7, 7), col, 1.6, PUR) + f'<circle cx="-2" cy="-2.4" r="2" fill="#fff" opacity=".8"/>'
    else:
        inner = f'<circle r="12" fill="{col}" opacity=".3"/>' + cv.shape("M0-10Q1.8-1.8 10 0Q1.8 1.8 0 10Q-1.8 1.8-10 0Q-1.8-1.8 0-10Z", col, 1.6, PUR)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-13 -14 26 28"><defs>{cv.defs}</defs>{inner}</svg>'


def build():
    B = border_img()
    css = [
        f'.av.fr-mn-palmier::before{{inset:-20%;border-radius:0;border:0;background:{frame()} center/100% 100% no-repeat;'
        '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 5px #ff4fb877) drop-shadow(0 2px 3px #0008)}.fr-mn-palmier::after{content:none}',
        f'.pfr.pf-mn-ocean{{background:none;box-shadow:none;border:20px solid transparent;border-image:{B} 30 round;filter:drop-shadow(0 2px 2px #0006)}}'
        f'.pfr.pf-mn-ocean::before{{inset:-20px;background:{top_piece()} top center/160px 104px no-repeat}}'
        f'.pfr.pf-mn-ocean::after{{inset:-20px;background:{bottom_piece()} bottom right/92px 80px no-repeat}}',
        f'.pfx-mn-coucher::before{{background:{scene()} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-mn-coucher::after{{display:none}}',
        f'.banner.bn-mn-skyline{{background:{banner()} center/cover no-repeat}}',
        f'.nf-mn-neon{{color:#ffe3f5;text-shadow:0 0 4px {PINK},0 0 12px {PINK},0 0 22px #ff4fb888;animation:mn-flicker 6s linear infinite}}'
        '@keyframes mn-flicker{0%,92%,96%,100%{opacity:1}94%{opacity:.55}}@media (prefers-reduced-motion:reduce){.nf-mn-neon{animation:none}}',
    ]
    return {
        "css": "\n".join(css),
        "curs": {"mn-voiture": [cursor_(), 24, 6]},
        "trails": {"mn-neon": {"sprites": [sprite(PINK, 0), sprite(CYAN, 1), sprite("#b46bff", 0)], "size": [6, 11], "vx": [-.2, .2], "vy": [-.15, .15], "life": [420, 700]}},
        "labels": {"frame": [["mn-palmier", "Palmiers au néon"]], "pframe": [["mn-ocean", "Ocean Drive"]],
                   "effect": [["mn-coucher", "Coucher de soleil"]], "banner": [["mn-skyline", "Miami au crépuscule"]],
                   "name": [["mn-neon", "Néon rose"]], "cur": [["mn-voiture", "Voiture de sport"]], "trail": [["mn-neon", "Traînée néon"]]},
        "packs": {"miami-nights": ["Miami Nights", "Palmiers, néons, coucher de soleil et voiture de sport."]},
        "hero": {"miami": ["bn-mn-skyline", "Nouveau"]},
        "en": {"Palmiers au néon": "Neon palms", "Ocean Drive": "Ocean Drive", "Coucher de soleil": "Sunset", "Miami au crépuscule": "Miami at dusk",
               "Néon rose": "Pink neon", "Voiture de sport": "Sports car", "Traînée néon": "Neon trail", "Nouveau": "New",
               "Palmiers, néons, coucher de soleil et voiture de sport.": "Palm trees, neon lights, sunset and a sports car."},
    }


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "miami-nights.js")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("// Généré par tools/pack_miami_nights.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(build(), ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
