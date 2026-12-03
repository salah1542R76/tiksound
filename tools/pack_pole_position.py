"""Pack « Grand Prix de nuit » (v4, valeurs po-…) : karting et sport automobile de nuit. Kart détaillé (pneus slicks, jantes
magnésium, moteur, échappement, pilote), circuit éclairé par des projecteurs, fibre de carbone, disque de frein chauffé,
témoins de passage de rapport, compte-tours. Effet = départ scénarisé (feux un à un, extinction, kart qui traverse avec
étincelles et fumée de pneus). Créations originales. Écrit packs/pole-position.js.
Lancer : .venv/Scripts/python.exe tools/pack_pole_position.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4kit_a import (blur, crm, f, frame_css, lg, mix, name_css, noise, path, pcard_css, pfx_css, pframe2, rg, scene_svg,  # noqa: E402
                     sprite, style, svg, write)

OL = "#07080b"
ORA, HOT, RED, LAMP, WH = "#ff7a1a", "#ffb347", "#c8161f", "#ff2a1f", "#f6f2e8"
TB = "transform-box:view-box;"


def ap(cx, cy, r, a):
    t = math.radians(a)
    return cx + r * math.cos(t), cy + r * math.sin(t)


def band(cx, cy, r0, r1, a0, a1):
    (x0, y0), (x1, y1) = ap(cx, cy, r1, a0), ap(cx, cy, r1, a1)
    (x2, y2), (x3, y3) = ap(cx, cy, r0, a1), ap(cx, cy, r0, a0)
    big = 1 if a1 - a0 > 180 else 0
    return f"M{f(x0)} {f(y0)}A{r1} {r1} 0 {big} 1 {f(x1)} {f(y1)}L{f(x2)} {f(y2)}A{r0} {r0} 0 {big} 0 {f(x3)} {f(y3)}Z"


def arc(cx, cy, r, a0, a1):
    (x0, y0), (x1, y1) = ap(cx, cy, r, a0), ap(cx, cy, r, a1)
    return f"M{f(x0)} {f(y0)}A{r} {r} 0 {1 if abs(a1 - a0) > 180 else 0} 1 {f(x1)} {f(y1)}"


def mdefs(p):
    return (lg(p + "st", [(0, "#e9ecef"), (.3, "#9aa0a7"), (.6, "#4d5259"), (1, "#a8adb4")])
            + lg(p + "sh", [(0, "#5a5f66"), (.25, "#dfe2e6"), (.55, "#7d828a"), (1, "#3a3e44")], 0, 0, 1, 0)
            + lg(p + "rd", [(0, "#ff5a4a"), (.35, RED), (1, "#5a050a")], 0, 0, 1, 1)
            + lg(p + "or", [(0, "#ffc27a"), (.4, ORA), (1, "#8a3200")], 0, 0, 1, 1)
            + lg(p + "ty", [(0, "#3a3c41"), (.4, "#18191c"), (1, "#060607")], 0, 0, 1, 1)
            + f'<pattern id="{p}cf" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
              f'<rect width="4" height="4" fill="#141518"/><rect width="2" height="2" fill="#26282d"/><rect x="2" y="2" width="2" height="2" fill="#1d1f23"/></pattern>')


# ── Roue de kart (vue de côté) ──────────────────────────────────────────────
def wheel(cx, cy, r, p, spin=""):
    g = f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="url(#{p}ty)" stroke="{OL}" stroke-width=".8"/>'
    g += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .82)}" fill="none" stroke="#2c2e33" stroke-width="{f(r * .1)}"/>'
    g += path(arc(cx, cy, r * .93, 200, 290), stroke="#fff", w=r * .06, extra='opacity=".35"')
    g += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .58)}" fill="url(#{p}st)" stroke="{OL}" stroke-width=".6"/>'
    sp = "".join(f'<path d="M{f(cx)} {f(cy)}L{f(ap(cx, cy, r * .54, a)[0])} {f(ap(cx, cy, r * .54, a)[1])}" stroke="#2f3237" stroke-width="{f(r * .13)}"/>' for a in range(0, 360, 60))
    g += f'<g style="transform-origin:{f(cx)}px {f(cy)}px;{TB}{spin}">{sp}</g>'
    g += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .42)}" fill="none" stroke="#c9cdd2" stroke-width="{f(r * .05)}" opacity=".7"/>'
    g += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .17)}" fill="url(#{p}or)" stroke="{OL}" stroke-width=".4"/>'
    return g


def kart(x, y, p, s=1, spin=""):
    """Kart de course vu de profil, vers la droite. (x, y) = coin haut gauche, ~150×62 à s=1."""
    g = f'<g transform="translate({f(x)} {f(y)}) scale({s})">'
    g += '<ellipse cx="78" cy="61" rx="72" ry="3.4" fill="#000" opacity=".55"/>'
    # pare-chocs arrière, châssis, échappement
    g += path("M6 42H22M8 36V48", stroke="#b9bec5", w=2.2) + path("M20 52H132", stroke=OL, w=3.4) + path("M20 52H132", stroke="#c9cdd2", w=1.8)
    ex = "M30 28C22 26 14 28 8 32"
    g += path(ex, stroke=OL, w=5) + path(ex, stroke="url(#" + p + "sh)", w=3.6)
    g += f'<ellipse cx="7.6" cy="32.4" rx="1.8" ry="2.6" fill="#1a0d06"/><ellipse cx="7.6" cy="32.4" rx="1" ry="1.6" fill="{HOT}" style="animation:ht .3s ease-in-out infinite alternate"/>'
    # moteur
    g += f'<rect x="22" y="20" width="22" height="18" rx="2" fill="url(#{p}st)" stroke="{OL}" stroke-width=".7"/>'
    g += path("".join(f"M24 {22 + k * 3}H42" for k in range(5)), stroke="#3a3e44", w=.8) + f'<circle cx="33" cy="40" r="3.4" fill="#1a1b1e" stroke="{OL}" stroke-width=".6"/>'
    g += path("M36 40L52 46", stroke="#2a2c31", w=1.4)  # chaîne
    # roue arrière
    g += wheel(30, 46, 15, p, spin)
    # ponton latéral et siège
    g += path("M46 50C48 40 56 36 66 36H102C108 36 110 42 110 50Z", f"url(#{p}or)", OL, .9)
    g += path("M50 44H106", stroke="#1a0b02", w=2.4, extra='opacity=".55"') + path("M58 38H100", stroke="#fff", w=.9, extra='opacity=".55"')
    g += path("M56 40C55 28 58 20 64 18L70 20C66 26 66 34 68 40Z", "#18191c", OL, .7)
    # pilote : combinaison, bras, volant, casque
    g += path("M62 22C66 30 70 36 80 40L92 40L90 34L78 32C74 26 72 22 70 18Z", "#202227", OL, .8)
    g += path("M64 26C70 34 76 37 88 38", stroke=ORA, w=1.4)
    g += path("M70 24L88 26L94 22", stroke=OL, w=4.4) + path("M70 24L88 26L94 22", stroke="#2a2c31", w=3)
    g += path("M100 40L94 22", stroke="#9aa0a7", w=1.6) + f'<rect x="91" y="15" width="5" height="13" rx="2.4" fill="#141518" stroke="{OL}" stroke-width=".7" transform="rotate(-18 93.5 21.5)"/>'
    g += f'<circle cx="66" cy="10" r="10.6" fill="url(#{p}hm)" stroke="{OL}" stroke-width=".8"/>'
    g += path("M64 6.6H76.4Q77 12 72 13.4H65Z", "#0b0d12", OL, .5) + path("M66 7.6H75", stroke="#7fb4ff", w=.8, extra='opacity=".7"')
    g += path("M57 12C58 18 62 20 68 20", stroke=ORA, w=1.6) + path("M59.4 4.4A9 9 0 0 1 68 0.6", stroke="#fff", w=1, extra='opacity=".75"')
    # nez et plaque numéro
    g += path("M106 42C112 38 124 38 138 42L146 46C147 50 144 52 140 52H108Z", f"url(#{p}or)", OL, .9)
    g += f'<rect x="114" y="41" width="15" height="9" rx="2" fill="{WH}" stroke="{OL}" stroke-width=".5"/>'
    g += f'<text x="121.5" y="48.6" font-family="Arial,Helvetica,sans-serif" font-weight="900" font-size="8" text-anchor="middle" fill="{OL}">7</text>'
    g += path("M110 42.6C120 40 130 40 140 43", stroke="#fff", w=.8, extra='opacity=".6"')
    # roue avant
    g += wheel(124, 50, 11.5, p, spin)
    return g + "</g>"


def helmet_def(p):
    return lg(p + "hm", [(0, "#ffffff"), (.35, "#e9e6df"), (.62, ORA), (1, "#7a2a00")], 0, 0, 1, 1)


# ── Décoration d'avatar : disque de frein chauffé + témoins de rapport ─────
def frame():
    p = "fd"
    kf = ("@keyframes heat{0%,100%{opacity:.55}50%{opacity:1}}"
          + "".join(f"@keyframes l{i}{{0%,{8 + i * 6}%{{opacity:.12}}{9 + i * 6}%,66%{{opacity:1}}70%,74%{{opacity:.15}}72%,78%{{opacity:1}}80%,100%{{opacity:.12}}}}" for i in range(9)))
    d = ("<defs>" + mdefs(p) + blur(p + "b1", 1.2) + blur(p + "b2", 2.2)
         + lg(p + "dk", [(0, "#ff8a2a"), (.22, "#c9481a"), (.42, "#4b5566"), (.62, "#5d636c"), (1, "#2c3036")], 1, 0, 0, 1)
         + "</defs>" + style(kf))
    g = ""
    dp = band(50, 50, 52, 63, -78, 92)
    g += path(dp, "url(#fddk)", OL, .9)
    g += f'<clipPath id="{p}dc"><path d="{dp}"/></clipPath><g clip-path="url(#{p}dc)">'
    g += "".join(path(arc(50, 50, 52.6 + k * 1.1, -78, 92), stroke="#fff" if k % 2 else "#000", w=.25, extra='opacity=".18"') for k in range(10))
    # rainures courbes et perçages en quinconce
    for a in range(-74, 92, 14):
        (x0, y0), (x1, y1) = ap(50, 50, 53.4, a), ap(50, 50, 62, a + 9)
        g += path(f"M{f(x0)} {f(y0)}Q{f(ap(50, 50, 58, a + 2)[0])} {f(ap(50, 50, 58, a + 2)[1])} {f(x1)} {f(y1)}", stroke="#1b1c20", w=.9, extra='opacity=".8"')
    for i, a in enumerate(range(-70, 92, 7)):
        x, y = ap(50, 50, 55.6 if i % 2 else 59.6, a)
        g += f'<circle cx="{f(x)}" cy="{f(y)}" r="1.05" fill="#0b0c0e"/><circle cx="{f(x - .3)}" cy="{f(y - .3)}" r=".5" fill="#fff" opacity=".18"/>'
    g += f'<path d="{band(50, 50, 52, 63, -78, 10)}" fill="{ORA}" opacity=".45" filter="url(#{p}b2)" style="animation:heat 2.6s ease-in-out infinite"/>'
    g += "</g>" + path(arc(50, 50, 62.6, -60, 40), stroke="#ffd2a0", w=.6, extra='opacity=".6"')
    # étrier rouge
    cp = band(50, 50, 49.5, 66, -52, -16)
    g += path(cp, "#000", extra=f'opacity=".5" filter="url(#{p}b2)" transform="translate(1.5 2)"')
    g += path(cp, f"url(#{p}rd)", OL, 1)
    g += path(arc(50, 50, 64.6, -49, -19), stroke="#ff9c8f", w=.8, extra='opacity=".8"') + path(arc(50, 50, 57.7, -48, -20), stroke="#5a050a", w=1.6, extra='opacity=".7"')
    for a in (-45, -23):
        x, y = ap(50, 50, 61.6, a)
        g += f'<circle cx="{f(x)}" cy="{f(y)}" r="1.7" fill="url(#{p}st)" stroke="{OL}" stroke-width=".4"/>' + f'<path d="M{f(x - .9)} {f(y)}h1.8" stroke="#333" stroke-width=".4"/>'
    # témoins de passage de rapport (haut gauche)
    hp = band(50, 50, 55, 64.5, 196, 262)
    g += path(hp, f"url(#{p}cf)", OL, .9) + path(arc(50, 50, 64, 200, 258), stroke="#6b7078", w=.6, extra='opacity=".8"')
    cols = ["#3cff72"] * 3 + ["#ffb21a"] * 3 + [LAMP] * 3
    for i, c in enumerate(cols):
        x, y = ap(50, 50, 59.8, 201 + i * 7)
        g += f'<circle cx="{f(x)}" cy="{f(y)}" r="2.3" fill="#0a0b0d" stroke="#2c2e33" stroke-width=".5"/>'
        g += (f'<g style="animation:l{i} 3.2s linear infinite"><circle cx="{f(x)}" cy="{f(y)}" r="3.6" fill="{c}" opacity=".55" filter="url(#{p}b1)"/>'
              f'<circle cx="{f(x)}" cy="{f(y)}" r="1.8" fill="{c}"/><circle cx="{f(x - .5)}" cy="{f(y - .6)}" r=".6" fill="#fff" opacity=".8"/></g>')
    return d + g


# ── Cadre de profil : stand de nuit ─────────────────────────────────────────
def truss():
    p = "tr"
    g = "<defs>" + mdefs(p) + lg(p + "w", [(0, (WH, .14)), (1, (WH, 0))]) + "</defs>"
    g += '<rect x="0" y="22" width="400" height="40" fill="url(#trw)"/>'
    for y in (3, 19):
        g += f'<rect x="0" y="{y}" width="400" height="3.4" fill="url(#{p}st)" stroke="{OL}" stroke-width=".6"/>'
    g += path("".join(f"M{x} 6L{x + 8} 19L{x + 16} 6" for x in range(-8, 400, 16)), stroke=OL, w=2) + path("".join(f"M{x} 6L{x + 8} 19L{x + 16} 6" for x in range(-8, 400, 16)), stroke="#9aa0a7", w=1)
    g += path("M0 3.6H400", stroke="#fff", w=.5, extra='opacity=".55"')
    return g, "0 0 400 70"


def floodlight(x, y, ang, p, s=1):
    g = f'<g transform="translate({f(x)} {f(y)}) rotate({ang}) scale({s})">'
    g += f'<path d="M-2 4L-40 120H40Z" fill="url(#{p}cone)" opacity=".8"/>'
    g += path("M0 -10V-2", stroke="#2a2c31", w=2.4) + path("M-17 -2Q0 -10 17 -2", stroke="#9aa0a7", w=1.6)
    g += f'<rect x="-15" y="-3" width="30" height="13" rx="2" fill="#1a1b1f" stroke="{OL}" stroke-width=".8"/>'
    g += f'<rect x="-13" y="6.4" width="26" height="2.8" fill="{WH}"/><rect x="-15" y="5" width="30" height="7" fill="{WH}" opacity=".6" filter="url(#{p}b2)"/>'
    g += "".join(f'<circle cx="{-10.4 + k * 4.16}" cy="7.8" r="1" fill="#fff"/>' for k in range(6))
    g += path("M-13 -1.4H13", stroke="#6b7078", w=.6) + "".join(path(f"M{xx} -2V3", stroke="#2c2e33", w=.6) for xx in range(-12, 13, 3))
    return g + "</g>"


def piece_lights():
    p = "pl"
    g = ("<defs>" + mdefs(p) + blur(p + "b2", 2.2) + lg(p + "cone", [(0, (WH, .35)), (1, (WH, 0))]) + "</defs>"
         + style("@keyframes fl{0%,100%{opacity:1}48%{opacity:.85}50%{opacity:1}}"))
    g += f'<g style="animation:fl 5s linear infinite">{floodlight(34, 30, -22, p)}{floodlight(84, 34, -10, p, .85)}</g>'
    cab = "M10 22C14 50 6 66 12 90"
    g += path(cab, stroke=OL, w=2.4) + path(cab, stroke="#2a2c31", w=1.4)
    return g, "0 0 150 100"


def gantry(cx, y, p, w=1, lit=None):
    """Portique de 5 feux (2 lampes par colonne)."""
    g = path(f"M{cx - 50 * w} {y - 10}V{y}M{cx + 50 * w} {y - 10}V{y}", stroke="#5a5f66", w=1.6)
    g += f'<rect x="{f(cx - 58 * w)}" y="{y}" width="{f(116 * w)}" height="{f(30 * w)}" rx="3" fill="url(#{p}cf)" stroke="{OL}" stroke-width="1"/>'
    g += path(f"M{f(cx - 56 * w)} {y + 1.2}H{f(cx + 56 * w)}", stroke="#6b7078", w=.6)
    for i in range(5):
        x = cx + (i - 2) * 22 * w
        for j in range(2):
            yy = y + (8.5 + j * 13) * w
            g += f'<circle cx="{f(x)}" cy="{f(yy)}" r="{f(5.2 * w)}" fill="#1a0606" stroke="#000" stroke-width=".8"/>'
            g += f'<circle cx="{f(x)}" cy="{f(yy)}" r="{f(3.8 * w)}" fill="#3a0a0a"/><circle cx="{f(x - 1.4 * w)}" cy="{f(yy - 1.6 * w)}" r="{f(1.2 * w)}" fill="#fff" opacity=".22"/>'
            if lit:
                g += (f'<g style="{lit(i)}"><circle cx="{f(x)}" cy="{f(yy)}" r="{f(9 * w)}" fill="{LAMP}" opacity=".55" filter="url(#{p}b2)"/>'
                      f'<circle cx="{f(x)}" cy="{f(yy)}" r="{f(4 * w)}" fill="{LAMP}"/><circle cx="{f(x)}" cy="{f(yy)}" r="{f(2 * w)}" fill="#ffd0b0"/></g>')
    return g


def piece_board():
    """Panneau de stand suspendu : position et tour, chiffres ambrés."""
    p = "pg"
    g = "<defs>" + mdefs(p) + blur(p + "b1", 1.2) + "</defs>" + style("@keyframes bl{0%,100%{opacity:1}50%{opacity:.55}}@keyframes sw{0%,100%{transform:rotate(-1deg)}50%{transform:rotate(1deg)}}")
    b = path("M60 4L66 18M100 4L94 18", stroke="#9aa0a7", w=1.1)
    b += f'<rect x="50" y="18" width="60" height="34" rx="3" fill="url(#{p}cf)" stroke="{OL}" stroke-width="1"/><rect x="54" y="22" width="52" height="26" rx="1.5" fill="#050607"/>'
    b += path("M51 19.4H109", stroke="#6b7078", w=.6)
    t = '<text font-family="Consolas,Menlo,monospace" font-weight="700" fill="{c}" x="{x}" y="{y}" font-size="{s}" text-anchor="middle">{v}</text>'
    b += f'<g style="animation:bl 2.4s ease-in-out infinite">' + t.format(c=HOT, x=80, y=36, s=12, v="P1") + t.format(c=HOT, x=80, y=36, s=12, v="P1").replace("<text", f'<text filter="url(#{p}b1)" opacity=".7"') + "</g>"
    b += t.format(c="#e9e6df", x=80, y=45.6, s=7, v="LAP 7/12")
    g += f'<g style="transform-origin:80px 4px;{TB}animation:sw 5s ease-in-out infinite">{b}</g>'
    return g, "0 0 160 60"


def tire_stack(x, y, p, n=3, s=1):
    """Pile de pneus de kart posés à plat, sanglée d'orange."""
    g = f'<g transform="translate({f(x)} {f(y)}) scale({s})">'
    for k in range(n):
        yy = -k * 10
        g += f'<path d="M-22 {yy - 4}V{yy + 3}A22 7 0 0 0 22 {yy + 3}V{yy - 4}Z" fill="url(#{p}tv)" stroke="{OL}" stroke-width=".8"/>'
        g += path("".join(f"M{xx} {yy - 3}V{f(yy + 3 + 6.6 * math.sqrt(max(0, 1 - (xx / 22) ** 2)))}" for xx in range(-18, 19, 4)), stroke="#050506", w=.7, extra='opacity=".6"')
        g += path(f"M-21 {yy - 2.4}A22 7 0 0 0 21 {yy - 2.4}", stroke="#4a4d53", w=.6, extra='opacity=".8"')
    top = -(n - 1) * 10 - 4
    g += f'<ellipse cx="0" cy="{top}" rx="22" ry="7" fill="#1a1b1e" stroke="{OL}" stroke-width=".8"/><ellipse cx="0" cy="{top}" rx="12.5" ry="3.8" fill="#040405"/>'
    g += path(f"M-19 {top - 2}A22 7 0 0 1 10 {top - 6.6}", stroke="#6b6e74", w=.7, extra='opacity=".8"')
    g += f'<path d="M-3 {top + 6.8}V{3 + 7}h6V{top + 6.8}Z" fill="url(#{p}or)" stroke="{OL}" stroke-width=".5"/>'
    return g + "</g>"


def tdefs(p):
    return lg(p + "tv", [(0, "#060607"), (.3, "#2a2c30"), (.5, "#3a3c41"), (.75, "#1a1b1e"), (1, "#060607")], 0, 0, 1, 0)


def piece_tires():
    p = "pt"
    g = "<defs>" + mdefs(p) + tdefs(p) + "</defs>"
    g += tire_stack(100, 58, p, 4, 1) + tire_stack(54, 70, p, 2, .9)
    return g, "0 0 150 100"


def side_cable(h):
    pts, y = [], 0.0
    while y < h:
        pts.append((8 + 3 * math.sin(y / 31) + 1 * math.sin(y / 9), y))
        y += 3
    d = crm(pts, False)
    m = lg("cf", [(0, ("#fff", 1)), (.6, ("#fff", .5)), (1, ("#fff", 0))])
    return (f"<defs>{m}<mask id='cm'><rect width='16' height='{h}' fill='url(#cf)'/></mask></defs><g mask='url(#cm)'>"
            + path(d, stroke=OL, w=2.8) + path(d, stroke="#c45a10", w=1.8) + path(d, stroke="#ffb06a", w=.5, extra='opacity=".6"') + "</g>")


def bottom_wheel():
    p = "bw"
    g = "<defs>" + mdefs(p) + blur(p + "b2", 2) + "</defs>" + style("@keyframes sp{to{transform:rotate(360deg)}}")
    g += '<ellipse cx="46" cy="76" rx="30" ry="3.6" fill="#000" opacity=".6"/>'
    g += f'<g transform="rotate(-8 46 44)">{wheel(46, 44, 30, p)}</g>'
    # disque de frein visible dans la jante
    g += f'<circle cx="46" cy="44" r="12" fill="none" stroke="#7d828a" stroke-width="2.4" stroke-dasharray="1.6 1.2" opacity=".8"/>'
    return g, "0 0 92 84"


# ── Effet : départ de course ────────────────────────────────────────────────
def scene():
    p = "sc"
    R = random.Random(7)
    t_go = 3.0
    kf = ("@keyframes down{0%{transform:translateY(-90px)}100%{transform:none}}"
          "@keyframes on{0%{opacity:0}100%{opacity:1}}@keyframes off{0%{opacity:1}100%{opacity:0}}"
          "@keyframes drive{0%{transform:translateX(-200px)}100%{transform:translateX(400px)}}"
          "@keyframes streak{0%{opacity:0;transform:scaleX(.2)}20%{opacity:.9}100%{opacity:0;transform:scaleX(1.4)}}"
          "@keyframes spk{0%{opacity:0;transform:translate(0,0)}10%{opacity:1}100%{opacity:0;transform:translate(var(--x),var(--y))}}"
          "@keyframes puff{0%{opacity:0;transform:scale(.3)}25%{opacity:.55}100%{opacity:0;transform:scale(2.2) translate(-14px,-8px)}}"
          "@keyframes ht{from{opacity:.4}to{opacity:1}}@keyframes sp{to{transform:rotate(360deg)}}"
          "@keyframes out{0%{opacity:1}100%{opacity:0}}@keyframes late{0%{opacity:0}100%{opacity:.25}}"
          "@keyframes flash{0%{opacity:0}30%{opacity:.35}100%{opacity:0}}")
    d = ("<defs>" + mdefs(p) + tdefs(p) + helmet_def(p) + blur(p + "b1", 1.2) + blur(p + "b2", 2.4) + blur(p + "b6", 6)
         + lg(p + "sk", [(0, (ORA, 0)), (.7, (HOT, .8)), (1, ("#fff", 1))], 0, 0, 1, 0)
         + lg(p + "ln", [(0, ("#fff", 0)), (1, ("#fff", .8))], 0, 0, 1, 0)
         + "</defs>" + style(kf))
    g = ""
    # acte 1 : le portique descend, les feux s'allument un à un, puis s'éteignent tous
    lit = lambda i: f"animation:on .08s linear {1.0 + i * .45:.2f}s both,off .06s linear {t_go}s forwards"  # noqa: E731
    g += (f'<g style="animation:out .8s ease-in 4.3s both"><g style="animation:down .8s cubic-bezier(.2,.9,.3,1.1) .1s both">'
          + path("M110 0V44M230 0V44", stroke="#5a5f66", w=2) + gantry(170, 44, p, 1.25, lit) + "</g></g>")
    # flash léger à l'extinction
    g += f'<rect width="300" height="300" fill="{HOT}" style="animation:flash .5s ease-out {t_go}s both;opacity:0"/>'
    # acte 2 : le kart traverse, lignes de vitesse, étincelles, fumée
    ky = 80
    for k in range(9):
        yy = ky + 6 + R.uniform(0, 52)
        x0 = R.uniform(-20, 160)
        g += (f'<g style="transform-origin:{f(x0)}px {f(yy)}px;{TB}animation:streak .55s ease-out {t_go + .08 + k * .04:.2f}s both;opacity:0">'
              f'<rect x="{f(x0)}" y="{f(yy)}" width="{R.randint(60, 140)}" height="{R.choice((1, 1.4, 2))}" fill="url(#{p}ln)"/></g>')
    for x in range(10, 300, 22):
        t = t_go + (x + 120) / 600 * 1.1
        for _ in range(3):
            ang = math.radians(R.uniform(160, 215))
            L = R.uniform(18, 38)
            g += (f'<g style="--x:{f(L * math.cos(ang))}px;--y:{f(L * math.sin(ang) - 6)}px;animation:spk .5s ease-out {t:.2f}s both;opacity:0">'
                  f'<path d="M{x} {ky + 58}l{f(-6 * math.cos(ang))} {f(-6 * math.sin(ang))}" stroke="{HOT}" stroke-width="1.3" stroke-linecap="round"/></g>')
        if x % 44 == 10:
            g += (f'<g style="transform-origin:{x}px {ky + 52}px;{TB}animation:puff 1.6s ease-out {t + .05:.2f}s both;opacity:0">'
                  f'<circle cx="{x}" cy="{ky + 54}" r="12" fill="#d5d8dd" opacity=".55" filter="url(#{p}b6)"/><circle cx="{x + 9}" cy="{ky + 50}" r="8" fill="#eef0f2" opacity=".45" filter="url(#{p}b6)"/></g>')
    car = kart(0, ky + 14, p, .72, "animation:sp .12s linear infinite")
    blurcar = f'<g opacity=".2" transform="translate(-30 0)">{car}</g>'
    g += f'<g style="animation:drive 1.1s cubic-bezier(.35,.1,.65,.9) {t_go}s both">{blurcar}{car}<rect x="-90" y="{ky + 33}" width="96" height="10" fill="url(#{p}sk)" opacity=".5" filter="url(#{p}b2)"/></g>'
    # acte 3 : petit portique éteint, discret
    g += f'<g style="animation:late 1s ease-out 4.8s both">' + "".join(f'<circle cx="{246 + i * 10}" cy="18" r="3.4" fill="none" stroke="#e6e6e6" stroke-width="1"/>' for i in range(5)) + "</g>"
    return d + g


# ── Carte de profil : circuit de nuit ───────────────────────────────────────
def tower(x, top, p, lamp_w=40):
    g = path(f"M{x - 6} 200L{x - 2} {top}M{x + 6} 200L{x + 2} {top}", stroke="#2a2d33", w=1.6)
    g += path("".join(f"M{f(x - 6 + 4 * (200 - y) / (200 - top))} {y}L{f(x + 6 - 4 * (200 - y - 12) / (200 - top))} {y - 12}" for y in range(200, top + 12, -12)), stroke="#22252a", w=.8)
    g += f'<rect x="{x - lamp_w / 2}" y="{top - 14}" width="{lamp_w}" height="12" rx="1.5" fill="#15161a" stroke="{OL}" stroke-width=".8"/>'
    g += "".join(f'<rect x="{f(x - lamp_w / 2 + 3 + k * (lamp_w - 6) / 4)}" y="{top - 12}" width="{f((lamp_w - 6) / 4 - 2)}" height="8" fill="{WH}"/>' for k in range(4))
    g += f'<ellipse cx="{x}" cy="{top - 8}" rx="{lamp_w * .9}" ry="16" fill="#fff6e0" opacity=".28" filter="url(#{p}b6)"/>'
    g += f'<path d="M{x - lamp_w / 2} {top - 2}L{x - 150} 240H{x + 150}L{x + lamp_w / 2} {top - 2}Z" fill="url(#{p}cone)"/>'
    return g


def track_scene():
    p = "ts"
    R = random.Random(3)
    d = ("<defs>" + mdefs(p) + tdefs(p) + helmet_def(p) + blur(p + "b1", 1.2) + blur(p + "b2", 2.4) + blur(p + "b6", 7)
         + lg(p + "sky", [(0, "#04060a"), (.7, "#0b1220"), (1, "#1a1a20")])
         + lg(p + "cone", [(0, ("#fff4dc", .14)), (1, ("#fff4dc", 0))])
         + lg(p + "as", [(0, "#22252b"), (1, "#0e1013")])
         + lg(p + "tl", [(0, (LAMP, 0)), (1, (LAMP, .9))], 0, 0, 1, 0)
         + lg(p + "fd", [(0, ("#0b0c0e", 0)), (1, ("#0b0c0e", 1))])
         + noise(p + "an", .9, .9, 2, 5, (.8, .8, .85), (0, .12))
         + "</defs>" + style("@keyframes ht{from{opacity:.4}to{opacity:1}}@keyframes sp{to{transform:rotate(360deg)}}"))
    g = f'<rect width="800" height="240" fill="url(#{p}sky)"/>'
    g += path("".join(f"M{R.randint(0, 800)} {R.randint(4, 70)}h.8" for _ in range(40)), stroke="#cfd6e6", w=.9, extra='opacity=".5"')
    g += '<ellipse cx="400" cy="128" rx="460" ry="40" fill="#ff8a3a" opacity=".07" filter="url(#tsb6)"/>'
    # arbres et tribune au loin
    trees = "M0 128" + "".join(f"Q{x + 10} {R.randint(96, 112)} {x + 20} {R.randint(116, 124)}" for x in range(0, 800, 20)) + "V140H0Z"
    g += path(trees, "#07090d")
    g += '<path d="M520 132L540 104H700L716 132Z" fill="#101318" stroke="#1b1f26" stroke-width="1"/>'
    g += "".join(f'<rect x="{x}" y="{y}" width="2" height="1.6" fill="#ffd9a0" opacity=".7"/>' for x in range(546, 694, 7) for y in (112, 119, 126) if R.random() > .35)
    # tours d'éclairage
    g += tower(110, 46, p) + tower(330, 30, p, 46) + tower(640, 40, p)
    # piste en courbe, vibreurs, mur de pneus
    g += '<path d="M-20 240C80 170 260 140 420 142C560 144 700 160 820 150V240Z" fill="url(#tsas)"/>'
    g += '<path d="M-20 240C80 170 260 140 420 142C560 144 700 160 820 150V240Z" filter="url(#tsan)"/>'
    g += path("M-20 196C120 150 280 128 420 130C560 132 700 146 820 140", stroke="#d8d8d8", w=1.4, extra='opacity=".6"')
    for i in range(32):
        t0, t1 = i / 32, (i + 1) / 32
        def pt(t):  # courbe du bord intérieur (vibreur)
            u = 1 - t
            x = u ** 3 * -20 + 3 * u * u * t * 80 + 3 * u * t * t * 260 + t ** 3 * 420
            y = u ** 3 * 240 + 3 * u * u * t * 170 + 3 * u * t * t * 140 + t ** 3 * 142
            return x, y
        (x0, y0), (x1, y1) = pt(t0), pt(t1)
        w = 3 + 6 * (1 - t0)
        g += f'<path d="M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}L{f(x1)} {f(y1 + w)}L{f(x0)} {f(y0 + w)}Z" fill="{RED if i % 2 else WH}" opacity=".9"/>'
    for x in range(430, 820, 13):
        y = 128 + (x - 430) * .03
        g += f'<ellipse cx="{x}" cy="{f(y)}" rx="6.4" ry="4" fill="#141518" stroke="#000" stroke-width=".6"/><ellipse cx="{x}" cy="{f(y - 1)}" rx="3" ry="1.4" fill="#050506"/>'
    g += path("M430 132.6H820", stroke=ORA, w=1.4, extra='opacity=".8"')
    # reflets des projecteurs sur la piste
    g += '<ellipse cx="330" cy="168" rx="120" ry="14" fill="#fff4dc" opacity=".08" filter="url(#tsb6)"/>'
    # kart en pleine courbe avec traînée de feu arrière
    g += f'<path d="M120 196Q240 166 340 166L340 174Q240 176 120 204Z" fill="url(#{p}tl)" opacity=".75" filter="url(#{p}b2)"/>'
    g += kart(326, 116, p, .95)
    g += f'<rect x="0" y="176" width="800" height="64" fill="url(#{p}fd)"/>'
    return d + g


def carbon_mat():
    p = "cm"
    return (f"<defs>{mdefs(p)}{noise(p + 'n', .8, .8, 2, 2, (1, 1, 1), (0, .05))}"
            f"{rg(p + 'v', [(0, '#000', 0), (.7, '#000', .25), (1, '#000', .7)], .5, .4, .8)}</defs>"
            f"<rect width='400' height='400' fill='url(#{p}cf)'/><rect width='400' height='400' fill='#0b0c0e' opacity='.35'/>"
            f"<rect width='400' height='400' filter='url(#{p}n)'/><rect width='400' height='400' fill='url(#{p}v)'/>")


def corner_tacho():
    """Coin : compte-tours (cadran, zone rouge, aiguille, temps au tour)."""
    p = "ct"
    g = "<defs>" + mdefs(p) + blur(p + "b1", 1) + blur(p + "b2", 2.4) + rg(p + "dial", [(0, "#1b1d22", 1), (.8, "#0d0e11", 1), (1, "#050506", 1)]) + "</defs>"
    cx, cy, r = 98, 92, 46
    g += f'<circle cx="{cx + 2}" cy="{cy + 4}" r="{r + 4}" fill="#000" opacity=".6" filter="url(#{p}b2)"/>'
    g += f'<circle cx="{cx}" cy="{cy}" r="{r + 4}" fill="url(#{p}cf)" stroke="{OL}" stroke-width="1"/><circle cx="{cx}" cy="{cy}" r="{r + 1}" fill="none" stroke="url(#{p}sh)" stroke-width="2"/>'
    g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}dial)"/>'
    for i, a in enumerate(range(150, 391, 8)):
        big = i % 5 == 0
        col = LAMP if a > 340 else (ORA if a > 310 else "#e9e6df")
        (x0, y0), (x1, y1) = ap(cx, cy, r - (9 if big else 5), a), ap(cx, cy, r - 2, a)
        g += path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=col, w=1.4 if big else .7)
    g += f'<path d="{band(cx, cy, r - 13, r - 10, 340, 390)}" fill="{LAMP}" opacity=".8"/>'
    na = 318
    x1, y1 = ap(cx, cy, r - 6, na)
    g += path(f"M{cx} {cy}L{f(x1)} {f(y1)}", stroke=ORA, w=4, extra=f'opacity=".5" filter="url(#{p}b1)"') + path(f"M{cx} {cy}L{f(x1)} {f(y1)}", stroke=ORA, w=1.8)
    g += f'<circle cx="{cx}" cy="{cy}" r="5" fill="url(#{p}st)" stroke="{OL}" stroke-width=".6"/>'
    g += f'<rect x="{cx - 20}" y="{cy + 14}" width="40" height="12" rx="2" fill="#050607" stroke="#2a2c31" stroke-width=".6"/>'
    g += f'<text x="{cx}" y="{cy + 23.4}" font-family="Consolas,monospace" font-size="9" text-anchor="middle" fill="{HOT}">1:02.4</text>'
    g += path(f"M{cx - 38} {cy - 24}A{r} {r} 0 0 1 {cx + 10} {cy - 45}", stroke="#fff", w=1, extra='opacity=".18"')
    return g, "0 0 150 140"


def cursor_():
    """Kart vu de dessus, nez vers le haut à gauche (pointe ≈ 5,5)."""
    p = "kc"
    d = ("<defs>" + lg(p + "o", [(0, "#ffc27a"), (.5, ORA), (1, "#8a3200")], 0, 0, 1, 0) + lg(p + "t", [(0, "#3a3c41"), (.5, "#141518"), (1, "#050506")], 0, 0, 1, 0)
         + rg(p + "h", [(0, "#ffffff", 1), (.6, "#e9e6df", 1), (1, ORA, 1)], .4, .35, .6) + "</defs>")
    g = '<g transform="rotate(-45 14 14)">'
    g += path("M14 1L17.6 4.6V9H10.4V4.6Z", f"url(#{p}o)", OL, .7)
    for x, y, w, h in ((5.6, 6, 3.4, 5.4), (19, 6, 3.4, 5.4), (4, 18.4, 4.6, 7.4), (19.4, 18.4, 4.6, 7.4)):
        g += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.2" fill="url(#{p}t)" stroke="{OL}" stroke-width=".6"/>'
    g += path("M8.6 8.6H19.4M8.6 22H19.4M11 9V22M17 9V22", stroke="#c9cdd2", w=.9)
    g += path("M10.2 11.6H17.8L18.6 21H9.4Z", f"url(#{p}o)", OL, .7)
    g += f'<circle cx="14" cy="16.4" r="3" fill="url(#{p}h)" stroke="{OL}" stroke-width=".6"/>' + path("M12 13.4H16", stroke="#141518", w=1.2)
    g += path("M13 2.6L11.6 8.2", stroke="#fff", w=.6, extra='opacity=".8"')
    return f"<g>{d}{g}</g></g>"


def tire_mark(var=0):
    """Traces des deux pneus arrière, orientées vers la droite (gomme sombre qui s'estompe vers l'arrière)."""
    g = ('<defs><linearGradient id="m" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0a0a0b" stop-opacity="0"/>'
         '<stop offset=".35" stop-color="#5d6066" stop-opacity=".6"/><stop offset="1" stop-color="#7a7d83" stop-opacity=".9"/></linearGradient></defs>')
    for y in (-5.6, 3.4):
        yy = y + (var * .4 if y > 0 else 0)
        g += f'<rect x="-12" y="{yy}" width="23" height="2.4" rx="1" fill="url(#m)"/>'
        g += "".join(f'<path d="M{x} {yy + .3}l.9 1.8" stroke="#2a2b2f" stroke-width=".45" opacity=".9"/>' for x in range(-6, 11, 2))
    if var == 2:
        g += f'<circle cx="9" cy="-7.6" r=".7" fill="{HOT}"/><circle cx="6" cy="6.6" r=".5" fill="{HOT}" opacity=".8"/>'
    return sprite(g)


def build():
    tr, pl, pg, pt = truss(), piece_lights(), piece_board(), piece_tires()
    ts = track_scene()
    ct = corner_tacho()
    glint = ("linear-gradient(100deg,#0000 45%,#ffb34710 49%,#ffffff18 50%,#ffb34710 51%,#0000 55%) 0 0/100% 100% no-repeat;"
             "left:-100%;right:-100%;transform:translateX(-35%)")
    css = [
        frame_css("po-damier", frame(), glow="#ff7a1a33"),
        pframe2("po-grille", [(tr[0], tr[1], "center", "100%"), (pl[0], pl[1], "left", "150px"), (pg[0], pg[1], "center", "160px"), (pt[0], pt[1], "right", "150px")],
                100, 6, sides=[(side_cable(220), "0 0 16 220", "right", 16, 220, 96)], bot=(*bottom_wheel(), 92, 84), glow="#ff7a1a22"),
        pfx_css("po-depart", scene()),
        f":root{{--po-sc:{scene_svg(ts)}}}",
        pcard_css("po-circuit", "var(--po-sc)", svg(carbon_mat(), "0 0 400 400", "preserveAspectRatio='xMidYMid slice'"), "#0b0c0e",
                  corner=svg(ct[0], ct[1]), corner_size="118px auto", glint=glint,
                  glint_kf="@keyframes pcdpo{0%,70%{transform:translateX(-35%)}100%{transform:translateX(35%)}}", glint_run="pcdpo 8s cubic-bezier(.5,0,.3,1) infinite"),
        '.banner.bn-po-circuit{background:var(--po-sc) center/cover no-repeat}',
        name_css("po-pole", "#ffbe5c", "0 1px 0 #5a1d00,0 0 6px #ff7a1a99,0 0 16px #ff7a1a44", "0%,90%,94%,100%{opacity:1}92%{opacity:.75}"),
    ]
    return {
        "css": "\n".join(css),
        "curs": {"po-monoplace": [cursor_(), 5, 5]},
        "trails": {"po-vitesse": {"sprites": [tire_mark(0), tire_mark(1), tire_mark(2)], "size": [20, 26], "vx": [0, 0], "vy": [0, 0], "life": [900, 1400],
                                  "orient": True, "seq": True, "blend": "source-over", "alpha": .75, "shrink": 0}},
        "labels": {"frame": [["po-damier", "Disque de frein chauffé"]], "pframe": [["po-grille", "Stand de nuit"]], "effect": [["po-depart", "Départ de course"]],
                   "pcard": [["po-circuit", "Circuit de nuit"]], "banner": [["po-circuit", "Circuit de nuit"]], "name": [["po-pole", "Compte-tours"]],
                   "cur": [["po-monoplace", "Kart de course"]], "trail": [["po-vitesse", "Traces de pneus"]]},
        "packs": {"pole-position": ["Grand Prix de nuit", "Karting sous les projecteurs : kart détaillé, fibre de carbone, disque de frein et départ de course."]},
        "hero": {"pole-position": ["bn-po-circuit", "Nouveau"]},
        "en": {"Disque de frein chauffé": "Glowing brake disc", "Stand de nuit": "Night pit stand", "Départ de course": "Race start",
               "Circuit de nuit": "Night circuit", "Compte-tours": "Rev counter", "Kart de course": "Racing kart", "Traces de pneus": "Tyre marks",
               "Nouveau": "New", "Grand Prix de nuit": "Night Grand Prix",
               "Karting sous les projecteurs : kart détaillé, fibre de carbone, disque de frein et départ de course.":
                   "Karting under floodlights: detailed kart, carbon fibre, brake disc and a race start."},
    }


if __name__ == "__main__":
    write("pole-position", "pack_pole_position.py", build())
