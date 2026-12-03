"""Pack « UHQ Setup » (v4) : setup audio haut de gamme, sombre et sobre. Noir profond, anthracite, aluminium brossé,
acier anodisé, un seul liseré de lumière froide (aucun RGB). Casque alu, barre lumineuse, micro broadcast, molette usinée,
câble tressé. Créations originales. Écrit packs/uhq.js. Lancer : .venv/Scripts/python.exe tools/pack_uhq.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4kit_a import (blur, crm, f, frame_css, lg, name_css, noise, path, pcard_css, pfx_css, pframe2, rg, scene_svg, sprite,  # noqa: E402
                     style, svg, write)

OL = "#050608"
ACC = "#cfe6ff"   # l'unique lumière : blanc froid
TB = "transform-box:view-box;"


def ap(cx, cy, r, a):
    t = math.radians(a)
    return cx + r * math.cos(t), cy + r * math.sin(t)


def arc(cx, cy, r, a0, a1):
    (x0, y0), (x1, y1) = ap(cx, cy, r, a0), ap(cx, cy, r, a1)
    return f"M{f(x0)} {f(y0)}A{r} {r} 0 {1 if abs(a1 - a0) > 180 else 0} 1 {f(x1)} {f(y1)}"


def band(cx, cy, r0, r1, a0, a1):
    (x0, y0), (x1, y1) = ap(cx, cy, r1, a0), ap(cx, cy, r1, a1)
    (x2, y2), (x3, y3) = ap(cx, cy, r0, a1), ap(cx, cy, r0, a0)
    big = 1 if a1 - a0 > 180 else 0
    return f"M{f(x0)} {f(y0)}A{r1} {r1} 0 {big} 1 {f(x1)} {f(y1)}L{f(x2)} {f(y2)}A{r0} {r0} 0 {big} 0 {f(x3)} {f(y3)}Z"


def mdefs(p):
    """Matières : alu brossé (vertical / horizontal), acier anodisé, cuir, grille perforée."""
    return (lg(p + "al", [(0, "#f3f5f8"), (.16, "#bcc1c9"), (.42, "#6a6f78"), (.6, "#a9aeb6"), (.8, "#e6e9ee"), (1, "#767b84")])
            + lg(p + "ah", [(0, "#6f747d"), (.2, "#e9ecf0"), (.45, "#9ba0a8"), (.7, "#5c6169"), (.9, "#c9cdd4"), (1, "#7d828a")], 0, 0, 1, 0)
            + lg(p + "an", [(0, "#4b4f57"), (.3, "#2a2d33"), (.7, "#141518"), (1, "#0a0b0d")], 0, 0, 1, 1)
            + lg(p + "lt", [(0, "#2e2e33"), (.5, "#151518"), (1, "#070708")])
            + f'<pattern id="{p}pf" width="2" height="2" patternUnits="userSpaceOnUse"><rect width="2" height="2" fill="#0b0c0e"/>'
              f'<circle cx="1" cy="1" r=".55" fill="#3a3e45"/></pattern>')


def brush(x, y, w, h, n=7, op=.18):
    """Stries fines d'alu brossé (lignes horizontales d'opacité variable)."""
    return "".join(path(f"M{f(x)} {f(y + h * (k + .5) / n)}h{f(w)}", stroke="#fff" if k % 2 else "#000", w=.25,
                        extra=f'opacity="{op * (.5 + .5 * math.sin(k * 2.3) ** 2):.2f}"') for k in range(n))


# ── Casque ──────────────────────────────────────────────────────────────────
def cup(cx, cy, p, side):
    g = f'<ellipse cx="{f(cx - side * 7)}" cy="{cy}" rx="5.4" ry="16.4" fill="url(#{p}lt)" stroke="{OL}" stroke-width=".7"/>'
    g += path(f"M{f(cx - side * 9.6)} {cy - 11}Q{f(cx - side * 11)} {cy} {f(cx - side * 9.6)} {cy + 11}", stroke="#3c3c44", w=.6)
    g += f'<ellipse cx="{f(cx)}" cy="{cy}" rx="10.4" ry="17.4" fill="url(#{p}an)" stroke="{OL}" stroke-width=".8"/>'
    g += f'<ellipse cx="{f(cx)}" cy="{cy}" rx="9.3" ry="16.2" fill="none" stroke="url(#{p}ah)" stroke-width="1.5"/>'
    g += f'<ellipse cx="{f(cx)}" cy="{cy}" rx="7.4" ry="13.8" fill="url(#{p}pf)" stroke="#000" stroke-width=".5"/>'
    g += f'<ellipse cx="{f(cx)}" cy="{cy}" rx="7.4" ry="13.8" fill="url(#{p}an)" opacity=".45"/>'
    g += f'<ellipse cx="{f(cx)}" cy="{cy}" rx="2.6" ry="4.4" fill="url(#{p}al)" stroke="{OL}" stroke-width=".5"/>'
    g += path(f"M{f(cx - 5.6)} {cy - 9}Q{f(cx - 7.4)} {cy - 2} {f(cx - 6)} {cy + 5}", stroke="#fff", w=.7, extra='opacity=".55"')
    g += (f'<path d="M{f(cx + side * 8.6)} {cy - 6}Q{f(cx + side * 9.9)} {cy} {f(cx + side * 8.6)} {cy + 6}" fill="none" stroke="{ACC}" '
          f'stroke-width="1" stroke-linecap="round" style="animation:br 4s ease-in-out infinite"/>')
    return g


def headset(p, glint=True):
    g = path(band(50, 52, 50.5, 54.5, 200, 340), f"url(#{p}lt)", OL, .8)
    g += path(arc(50, 52, 52.5, 206, 334), stroke="#4a4a52", w=.4, extra='stroke-dasharray="1.2 1.1"')
    bp = band(50, 52, 54.5, 60.5, 198, 342)
    g += path(bp, f"url(#{p}al)", OL, .9)
    g += f'<clipPath id="{p}bc"><path d="{bp}"/></clipPath><g clip-path="url(#{p}bc)">'
    g += "".join(path(arc(50, 52, 55 + k * .55, 198, 342), stroke="#fff" if k % 2 else "#222", w=.22, extra=f'opacity="{.12 + .1 * (k % 3)}"') for k in range(10))
    if glint:
        g += (f'<g style="transform-origin:50px 52px;{TB}animation:gl 6s ease-in-out infinite">'
              f'<ellipse cx="50" cy="-6.5" rx="7" ry="6" fill="#fff" opacity=".85" filter="url(#{p}b1)"/></g>')
    g += "</g>" + path(arc(50, 52, 60, 212, 328), stroke="#fff", w=.6, extra='opacity=".7"')
    for side, a in ((-1, 199), (1, 341)):
        x, y = ap(50, 52, 57.5, a)
        cx = 50 + side * 55
        g += f'<rect x="{f(x - 1.8)}" y="{f(y - 1)}" width="3.6" height="{f(39 - y)}" rx="1" fill="url(#{p}ah)" stroke="{OL}" stroke-width=".6"/>'
        g += "".join(path(f"M{f(x - 1.2)} {f(y + 3 + k * 2)}h2.4", stroke="#3a3e45", w=.4) for k in range(3))
        g += path(f"M{f(cx - 12.5)} 54Q{f(cx - 12.5)} 39 {f(cx)} 39Q{f(cx + 12.5)} 39 {f(cx + 12.5)} 54", stroke=OL, w=3.4)
        g += path(f"M{f(cx - 12.5)} 54Q{f(cx - 12.5)} 39 {f(cx)} 39Q{f(cx + 12.5)} 39 {f(cx + 12.5)} 54", stroke=f"url(#{p}ah)", w=2)
        g += f'<circle cx="{f(cx - 12.5)}" cy="55" r="1.4" fill="url(#{p}al)" stroke="{OL}" stroke-width=".4"/><circle cx="{f(cx + 12.5)}" cy="55" r="1.4" fill="url(#{p}al)" stroke="{OL}" stroke-width=".4"/>'
        g += cup(cx, 60, p, side)
    return g


FKF = ("@keyframes gl{0%{transform:rotate(-74deg);opacity:0}8%{opacity:1}42%{transform:rotate(74deg);opacity:0}100%{transform:rotate(74deg);opacity:0}}"
       "@keyframes br{0%,100%{opacity:.3}50%{opacity:1}}")


def frame():
    p = "fh"
    g = "<defs>" + mdefs(p) + blur(p + "b1", 1.6) + blur(p + "b2", 2.4) + "</defs>" + style(FKF)
    # câble tressé qui part du bas de l'écouteur gauche
    cab = "M-5 77C-6 90 -12 98 -18 112"
    g += path(cab, stroke=OL, w=2.6) + path(cab, stroke="#2a2c31", w=1.6) + path(cab, stroke="#8b9099", w=.5, extra='stroke-dasharray="1 1.3" opacity=".7"')
    g += headset(p)
    return g


# ── Cadre de profil ─────────────────────────────────────────────────────────
def rail():
    p = "rl"
    g = "<defs>" + mdefs(p) + lg(p + "w", [(0, (ACC, .2)), (.5, (ACC, .06)), (1, (ACC, 0))]) + blur(p + "b", 1.4) + "</defs>"
    g += '<rect x="0" y="16" width="400" height="66" fill="url(#rlw)"/>'
    g += f'<rect x="0" y="2" width="400" height="13" fill="url(#{p}al)"/>' + brush(0, 3, 400, 11, 9, .22)
    g += path("M0 2.5H400", stroke="#fff", w=.6, extra='opacity=".6"') + path("M0 15H400", stroke=OL, w=1.2)
    g += f'<rect x="0" y="15.4" width="400" height="2.2" fill="{ACC}"/><rect x="0" y="14" width="400" height="6" fill="{ACC}" opacity=".5" filter="url(#{p}b)"/>'
    for x in (70, 330):
        g += f'<rect x="{x - 9}" y="0" width="18" height="15" rx="1.5" fill="#131417" stroke="{OL}" stroke-width=".8"/>' + path(f"M{x - 8} 1H{x + 8}", stroke="#5d6169", w=.5)
        g += f'<circle cx="{x}" cy="8" r="1.6" fill="url(#{p}al)" stroke="{OL}" stroke-width=".4"/>'
    return g, "0 0 400 90"


def tube(pts, w=3.2):
    d = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts)
    return path(d, stroke=OL, w=w + 1.3) + path(d, stroke="#1e2024", w=w) + path(d, stroke="#6b7078", w=w * .22, extra='opacity=".75" transform="translate(0 -.8)"')


def joint(x, y, p, r=3.4):
    return (f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="url(#{p}al)" stroke="{OL}" stroke-width=".6"/>'
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r * .45)}" fill="#1a1b1f"/>' + path(f"M{f(x - r * .7)} {f(y - r * .5)}A{r} {r} 0 0 1 {f(x + r * .5)} {f(y - r * .8)}", stroke="#fff", w=.5, extra='opacity=".7"'))


def broadcast_mic(cx, top, p, s=1):
    """Micro dynamique broadcast suspendu, grille vers le bas."""
    w = 8.5 * s
    g = f'<clipPath id="{p}gc"><path d="M{f(cx - w)} {f(top + 34 * s)}V{f(top + 46 * s)}A{f(w)} {f(w)} 0 0 0 {f(cx + w)} {f(top + 46 * s)}V{f(top + 34 * s)}Z"/></clipPath>'
    g += f'<rect x="{f(cx - w)}" y="{f(top)}" width="{f(2 * w)}" height="{f(36 * s)}" rx="{f(2.4 * s)}" fill="url(#{p}mb)" stroke="{OL}" stroke-width=".8"/>'
    g += path(f"M{f(cx - w * .55)} {f(top + 3 * s)}V{f(top + 31 * s)}", stroke="#fff", w=.8 * s, extra='opacity=".28"')
    g += f'<path d="M{f(cx - w)} {f(top + 34 * s)}V{f(top + 46 * s)}A{f(w)} {f(w)} 0 0 0 {f(cx + w)} {f(top + 46 * s)}V{f(top + 34 * s)}Z" fill="#0e0f12" stroke="{OL}" stroke-width=".8"/>'
    mesh = "".join(f"M{f(cx - w + k * 1.5 * s)} {f(top + 33 * s)}l{f(9 * s)} {f(22 * s)}M{f(cx + w - k * 1.5 * s)} {f(top + 33 * s)}l{f(-9 * s)} {f(22 * s)}" for k in range(-6, 13))
    g += f'<g clip-path="url(#{p}gc)">' + path(mesh, stroke="#5a5f67", w=.3 * s, extra='opacity=".8"') + f'<rect x="{f(cx - w)}" y="{f(top + 33 * s)}" width="{f(2 * w)}" height="{f(24 * s)}" fill="url(#{p}mb)" opacity=".55"/></g>'
    g += f'<rect x="{f(cx - w - .5)}" y="{f(top + 31.5 * s)}" width="{f(2 * w + 1)}" height="{f(3 * s)}" rx=".8" fill="url(#{p}ah)" stroke="{OL}" stroke-width=".5"/>'
    # étrier
    g += path(f"M{f(cx - w - 2.4 * s)} {f(top + 20 * s)}V{f(top - 3 * s)}H{f(cx + w + 2.4 * s)}V{f(top + 20 * s)}", stroke=OL, w=3 * s)
    g += path(f"M{f(cx - w - 2.4 * s)} {f(top + 20 * s)}V{f(top - 3 * s)}H{f(cx + w + 2.4 * s)}V{f(top + 20 * s)}", stroke="#2a2c31", w=1.8 * s)
    g += joint(cx - w - 2.4 * s, top + 18 * s, p, 2.4 * s) + joint(cx + w + 2.4 * s, top + 18 * s, p, 2.4 * s)
    return g


def mic_defs(p):
    return lg(p + "mb", [(0, "#060607"), (.28, "#3a3d43"), (.5, "#1a1c1f"), (.85, "#0b0c0e"), (1, "#26282c")], 0, 0, 1, 0)


def piece_mic():
    p = "pm"
    g = "<defs>" + mdefs(p) + mic_defs(p) + "</defs>" + style("@keyframes sw{0%,100%{transform:rotate(-1.2deg)}50%{transform:rotate(1.2deg)}}")
    g += tube([(22, 10), (66, 42), (112, 22)], 4.2) + joint(22, 10, p, 4) + joint(66, 42, p) + joint(112, 22, p, 3)
    g += f'<g style="transform-origin:112px 22px;{TB}animation:sw 7s ease-in-out infinite">' + path("M112 22V30", stroke="#1e2024", w=2.4) + broadcast_mic(112, 33, p, 1.25) + "</g>"
    return g, "0 0 150 100"


def piece_hanger():
    """Câble tressé enroulé sur un crochet alu : il continue en descendant le long du bord droit."""
    p = "ph"
    hx = 104
    g = "<defs>" + mdefs(p) + blur(p + "b2", 2) + "</defs>" + style("@keyframes sw{0%,100%{transform:rotate(-1.4deg)}50%{transform:rotate(1.4deg)}}")
    hook = f"M{hx} 4V18Q{hx} 26 {hx - 8} 26"
    g += path(hook, stroke=OL, w=4) + path(hook, stroke=f"url(#{p}ah)", w=2.6) + path(f"M{hx - .7} 5V17", stroke="#fff", w=.6, extra='opacity=".7"')
    loops = ""
    for k, (rx, ry, dx) in enumerate(((15, 22, -3), (14, 24, 0), (16, 23, 3), (15, 25, 5))):
        cx, cy = hx - 8 + dx * .6, 26 + ry
        dd = f"M{hx - 8} 26C{f(cx - rx * 1.4)} {f(cy - ry * .4)} {f(cx - rx)} {f(cy + ry * .9)} {f(cx + dx)} {f(cy + ry * .95)}C{f(cx + rx)} {f(cy + ry * .9)} {f(cx + rx * 1.3)} {f(cy - ry * .5)} {hx - 8} 26"
        loops += path(dd, stroke=OL, w=4.4) + path(dd, stroke="#2a2c31" if k % 2 else "#33363c", w=3.2) + path(dd, stroke="#9a9fa7", w=.8, extra='stroke-dasharray="1.1 1.2" opacity=".6"')
    tail = f"M{hx + 6} 70C{hx + 14} 78 {hx + 20} 84 {hx + 22} 96"
    loops += path(tail, stroke=OL, w=4.4) + path(tail, stroke="#2a2c31", w=3.2) + path(tail, stroke="#8b9099", w=.6, extra='stroke-dasharray="1.1 1.2" opacity=".6"')
    g += f'<g style="transform-origin:{hx - 8}px 26px;{TB}animation:sw 7s ease-in-out infinite">' + path(f"M{hx - 12} 28h8v6h-8Z", "#131417", OL, .6) + loops + "</g>"
    return g, "0 0 130 96"


def side_cable(h):
    pts, y = [], 0.0
    while y < h:
        pts.append((8 + 2.6 * math.sin(y / 23) + 1.2 * math.sin(y / 7.3), y))
        y += 3
    d = crm(pts, False)
    m = lg("cf", [(0, ("#fff", 1)), (.6, ("#fff", .55)), (1, ("#fff", 0))])
    return (f"<defs>{m}<mask id='cm'><rect width='16' height='{h}' fill='url(#cf)'/></mask></defs><g mask='url(#cm)'>"
            + path(d, stroke=OL, w=2.8) + path(d, stroke="#25272c", w=1.9) + path(d, stroke="#8b9099", w=.6, extra='stroke-dasharray="1.1 1.2" opacity=".65"') + "</g>")


def knob(cx, cy, r, p, ind=-40, anim=""):
    """Molette de volume usinée : flanc moleté, chanfrein, face à stries concentriques, index lumineux."""
    g = f'<ellipse cx="{f(cx + r * .1)}" cy="{f(cy + r * .22)}" rx="{f(r * 1.04)}" ry="{f(r * .98)}" fill="#000" opacity=".55" filter="url(#{p}b2)"/>'
    g += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="url(#{p}an)" stroke="{OL}" stroke-width=".8"/>'
    g += path("".join(f"M{f(ap(cx, cy, r * .86, a)[0])} {f(ap(cx, cy, r * .86, a)[1])}L{f(ap(cx, cy, r * .99, a)[0])} {f(ap(cx, cy, r * .99, a)[1])}" for a in range(0, 360, 6)),
              stroke="#8d929a", w=.45, extra='opacity=".65"')
    g += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .84)}" fill="url(#{p}al)" stroke="{OL}" stroke-width=".5"/>'
    g += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .74)}" fill="url(#{p}kf)"/>'
    g += "".join(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * k / 10)}" fill="none" stroke="{"#fff" if k % 2 else "#000"}" stroke-width=".25" opacity=".22"/>' for k in range(1, 8))
    g += path(f"M{f(cx - r * .55)} {f(cy - r * .45)}A{f(r * .72)} {f(r * .72)} 0 0 1 {f(cx + r * .3)} {f(cy - r * .66)}", stroke="#fff", w=r * .05, extra='opacity=".75"')
    (x0, y0), (x1, y1) = ap(cx, cy, r * .38, ind), ap(cx, cy, r * .66, ind)
    g += f'<g {anim}>' + path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=ACC, w=r * .09) + path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=ACC, w=r * .2, extra=f'opacity=".35" filter="url(#{p}b1)"') + "</g>"
    return g


def knob_defs(p):
    return rg(p + "kf", [(0, "#d9dce1", 1), (.55, "#9a9fa7", 1), (.8, "#c4c8ce", 1), (1, "#7b8088", 1)], .42, .38, .62)


def bottom_knob():
    p = "bk"
    g = "<defs>" + mdefs(p) + knob_defs(p) + blur(p + "b1", 1) + blur(p + "b2", 2.4) + "</defs>" + style("@keyframes br{0%,100%{opacity:.45}50%{opacity:1}}")
    g += path("".join(f"M{f(ap(46, 44, 25, a)[0])} {f(ap(46, 44, 25, a)[1])}L{f(ap(46, 44, 28 if a % 45 == 0 else 26.6, a)[0])} {f(ap(46, 44, 28 if a % 45 == 0 else 26.6, a)[1])}" for a in range(135, 406, 15)),
              stroke="#9aa0a8", w=.7, extra='opacity=".7"')
    g += knob(46, 44, 21, p, -60, 'style="animation:br 4s ease-in-out infinite"')
    return g, "0 0 86 80"


# ── Effet : mise sous tension ───────────────────────────────────────────────
def scene():
    p = "sc"
    kf = ("@keyframes line{0%{transform:scaleX(0);opacity:1}100%{transform:scaleX(1);opacity:1}}"
          "@keyframes head{0%{transform:translateX(0);opacity:0}10%{opacity:1}90%{opacity:1}100%{transform:translateX(-300px);opacity:0}}"
          "@keyframes kin{0%{opacity:0;transform:translateY(-10px) scale(.92)}100%{opacity:1;transform:none}}"
          "@keyframes turn{0%{transform:rotate(0)}100%{transform:rotate(250deg)}}"
          "@keyframes tick{0%{opacity:.12}100%{opacity:1}}"
          "@keyframes halo{0%{opacity:0;transform:scale(.6)}100%{opacity:.55;transform:scale(1)}}"
          "@keyframes wav{0%{transform:scaleX(0)}100%{transform:scaleX(1)}}"
          "@keyframes sweep{0%{transform:translateX(-120px) skewX(-20deg);opacity:0}20%{opacity:.7}100%{transform:translateX(320px) skewX(-20deg);opacity:0}}"
          "@keyframes out{0%{opacity:1}100%{opacity:0}}@keyframes late{0%{opacity:0}100%{opacity:.24}}")
    d = ("<defs>" + mdefs(p) + knob_defs(p) + blur(p + "b1", 1.4) + blur(p + "b2", 3) + blur(p + "b6", 7)
         + rg(p + "hl", [(0, ACC, .5), (.6, ACC, .1), (1, ACC, 0)])
         + lg(p + "wf", [(0, ("#fff", 0)), (.5, ("#fff", .5)), (1, ("#fff", 0))], 0, 0, 1, 0)
         + lg(p + "ln", [(0, (ACC, 0)), (.25, (ACC, .9)), (1, ("#ffffff", 1))], 0, 0, 1, 0)
         + lg(p + "pn", [(0, "#1b1d21"), (.5, "#0f1013"), (1, "#08090a")])
         + "</defs>" + style(kf))
    g = '<g style="animation:out .9s ease-in 4.3s both">'
    # acte 1 : le liseré de lumière court sur le haut, de droite à gauche
    g += (f'<g style="transform-origin:300px 0;{TB}animation:line .9s cubic-bezier(.6,0,.2,1) .1s both">'
          f'<rect x="0" y="16" width="300" height="1.6" fill="url(#{p}ln)"/><rect x="0" y="13" width="300" height="8" fill="url(#{p}ln)" opacity=".4" filter="url(#{p}b2)"/></g>')
    g += (f'<g style="animation:head .9s cubic-bezier(.6,0,.2,1) .1s both"><circle cx="300" cy="16.8" r="2.4" fill="#fff"/>'
          f'<circle cx="300" cy="16.8" r="9" fill="{ACC}" opacity=".6" filter="url(#{p}b2)"/></g>')
    # acte 2 : plaque d'alu, molette qui tourne, graduations qui s'allument, onde audio
    kx, ky, kr = 236, 82, 30
    plate = (f'<rect x="{kx - 48}" y="{ky - 48}" width="96" height="96" rx="14" fill="url(#{p}pn)" stroke="#2c2f35" stroke-width="1"/>'
             + path(f"M{kx - 41} {ky - 47.4}H{kx + 41}", stroke="#fff", w=.6, extra='opacity=".35"') + brush(kx - 48, ky - 46, 96, 92, 22, .08)
             + "".join(f'<circle cx="{x}" cy="{y}" r="1.5" fill="url(#{p}al)" stroke="{OL}" stroke-width=".4"/>' for x in (kx - 40, kx + 40) for y in (ky - 40, ky + 40)))
    ticks = ""
    for i, a in enumerate(range(135, 406, 15)):
        (x0, y0), (x1, y1) = ap(kx, ky, kr + 4, a), ap(kx, ky, kr + (9 if i % 3 == 0 else 7), a)
        ticks += path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=ACC if a <= 135 + 250 else "#6b7078", w=1.2,
                      extra=f'style="animation:tick .15s ease-out {1.25 + i * .105:.2f}s both"' if a <= 385 else 'opacity=".4"')
    g += (f'<g style="transform-origin:{kx}px {ky}px;{TB}animation:kin .7s cubic-bezier(.2,.8,.3,1) .7s both">'
          f'<circle cx="{kx}" cy="{ky}" r="46" fill="url(#{p}hl)" style="transform-origin:{kx}px {ky}px;{TB}animation:halo 2s ease-out 1.3s both"/>'
          + plate + ticks
          + f'<g style="transform-origin:{kx}px {ky}px;{TB}animation:turn 2.1s cubic-bezier(.45,0,.25,1) 1.2s both">{knob(kx, ky, kr, p, 135)}</g></g>')
    # deux vu-mètres à segments qui montent avec la molette puis retombent
    for c, x in enumerate((176, 182)):
        for k in range(14):
            y = ky + 40 - k * 6
            g += f'<rect x="{x}" y="{y}" width="4" height="4" rx=".8" fill="#1d1f24" style="animation:kin .4s 1s both"/>'
            g += (f'<rect x="{x}" y="{y}" width="4" height="4" rx=".8" fill="{ACC if k < 11 else "#ffffff"}" '
                  f'style="animation:tick .12s ease-out {1.4 + k * .11 + c * .05:.2f}s both,out .5s ease-in {3.2 - k * .03:.2f}s forwards"/>')
    # onde audio fine qui se dessine de gauche à droite
    pts = [(14 + i * 2.6, 58 + (14 * math.sin(i * .42) * math.sin(i * .09) + 3 * math.sin(i * 1.1)) * (0.3 + .7 * math.sin(i / 64 * math.pi))) for i in range(65)]
    wv = crm(pts, False)
    g += (f'<g style="transform-origin:14px 58px;{TB}animation:wav 1.8s cubic-bezier(.4,0,.2,1) 1.5s both">'
          + path(wv, stroke=ACC, w=3.2, extra=f'opacity=".35" filter="url(#{p}b1)"') + path(wv, stroke="#f4f8ff", w=1)
          + path("M14 58H183", stroke="#6b7078", w=.4, extra='opacity=".5" stroke-dasharray="1 3"') + "</g>")
    # reflet final qui balaie la plaque
    g += f'<g style="animation:sweep 1s ease-in-out 3.3s both"><rect x="150" y="28" width="26" height="110" fill="url(#{p}wf)"/></g>'
    g += "</g>"
    # acte 3 : il ne reste qu'un petit index de molette, discret
    g += (f'<g style="animation:late 1s ease-out 4.6s both"><circle cx="280" cy="22" r="8" fill="none" stroke="#c9cdd4" stroke-width="1"/>'
          f'<path d="M280 22L285 17.5" stroke="{ACC}" stroke-width="1.4" stroke-linecap="round"/></g>')
    return d + g


# ── Carte de profil : bureau de nuit ────────────────────────────────────────
def desk_scene():
    p = "ds"
    d = ("<defs>" + mdefs(p) + mic_defs(p) + knob_defs(p) + blur(p + "b1", 1.6) + blur(p + "b2", 2.4) + blur(p + "b4", 5)
         + lg(p + "sl", [(0, "#1a1b1e"), (1, "#0d0e10")], 0, 0, 1, 0)
         + rg(p + "vg", [(0, "#000", 0), (.55, "#000", .35), (1, "#000", .92)], .5, .2, .75)
         + lg(p + "cone", [(0, (ACC, .22)), (.7, (ACC, .05)), (1, (ACC, 0))])
         + lg(p + "scr", [(0, "#141a22"), (1, "#07090c")])
         + lg(p + "dk", [(0, "#1d1a17"), (.15, "#141210"), (1, "#0a0909")])
         + lg(p + "fd", [(0, ("#0c0d0f", 0)), (1, ("#0c0d0f", 1))])
         + lg(p + "spk", [(0, "#232529"), (.12, "#141518"), (1, "#08090a")], 0, 0, 1, 0)
         + noise(p + "gr", .004, .35, 2, 7, (.55, .45, .38), (0, .16))
         + "</defs>")
    g = '<rect width="800" height="240" fill="#090a0c"/>'
    # mur de lames acoustiques
    g += "".join(f'<rect x="{x}" y="0" width="12" height="186" fill="url(#{p}sl)"/>' + path(f"M{x + .5} 0V186", stroke="#33363c", w=.6, extra='opacity=".5"') for x in range(0, 800, 15))
    g += '<rect width="800" height="186" fill="url(#dsvg)"/>'
    # tableau minimal (gauche)
    g += f'<rect x="52" y="44" width="92" height="70" fill="#0c0d10" stroke="url(#{p}ah)" stroke-width="1.6"/>'
    g += '<rect x="60" y="52" width="76" height="54" fill="#121418"/>' + path("M60 88Q90 80 136 86", stroke="#3a3e45", w=.8) + '<circle cx="114" cy="70" r="7" fill="#24272c"/>'
    # cône de la barre lumineuse
    g += f'<path d="M336 33H464L590 200H210Z" fill="url(#{p}cone)"/>'
    # enceinte de monitoring (gauche)
    g += f'<rect x="168" y="88" width="78" height="98" rx="5" fill="url(#{p}spk)" stroke="{OL}" stroke-width="1.2"/>' + path("M245 92V182", stroke="#4a4e56", w=.8, extra='opacity=".8"')
    g += f'<circle cx="207" cy="112" r="11" fill="#08090a" stroke="#2a2d33" stroke-width="1.4"/><circle cx="207" cy="112" r="4" fill="url(#{p}al)" opacity=".8"/>'
    g += f'<circle cx="207" cy="153" r="25" fill="#0a0b0d" stroke="url(#{p}ah)" stroke-width="1.6"/><circle cx="207" cy="153" r="19" fill="#141519"/>'
    g += f'<circle cx="207" cy="153" r="7" fill="url(#{p}an)" stroke="#2a2d33" stroke-width=".8"/>' + path("M190 140A22 22 0 0 1 214 133", stroke="#fff", w=.8, extra='opacity=".25"')
    # écran
    g += f'<rect x="286" y="34" width="228" height="124" rx="4" fill="#0a0b0d" stroke="url(#{p}ah)" stroke-width="1.2"/><rect x="291" y="39" width="218" height="112" rx="1.5" fill="url(#{p}scr)"/>'
    g += '<rect x="306" y="56" width="58" height="58" rx="2" fill="#0d1014" stroke="#1d2229" stroke-width=".8"/><circle cx="335" cy="85" r="21" fill="#07080a"/>'
    g += "".join(f'<circle cx="335" cy="85" r="{r}" fill="none" stroke="#1c2027" stroke-width=".5"/>' for r in (8, 12, 16, 19)) + '<circle cx="335" cy="85" r="4" fill="#2a2f37"/>'
    g += '<rect x="378" y="60" width="78" height="5" rx="2.5" fill="#2a3038"/><rect x="378" y="71" width="52" height="4" rx="2" fill="#1c2128"/>'
    wv = "M378 98" + "".join(f"L{378 + k * 3} {f(98 + 8 * math.sin(k * .8) * math.sin(k * .17))}" for k in range(1, 40))
    g += path(wv, stroke=ACC, w=.9, extra='opacity=".7"') + '<rect x="306" y="132" width="188" height="2" rx="1" fill="#1c2128"/><rect x="306" y="132" width="76" height="2" rx="1" fill="#9fb4c8"/>'
    g += '<path d="M291 39H400L330 151H291Z" fill="#fff" opacity=".025"/>'
    # barre lumineuse sur l'écran
    g += f'<rect x="334" y="25" width="132" height="8" rx="4" fill="url(#{p}al)" stroke="{OL}" stroke-width=".7"/><rect x="340" y="32.6" width="120" height="1.6" fill="{ACC}"/>'
    g += f'<rect x="336" y="30" width="128" height="7" fill="{ACC}" opacity=".45" filter="url(#{p}b2)"/>'
    # pied d'écran
    g += f'<rect x="392" y="158" width="16" height="30" fill="url(#{p}ah)" stroke="{OL}" stroke-width=".7"/><path d="M366 188H434L428 183H372Z" fill="url(#{p}al)" stroke="{OL}" stroke-width=".6"/>'
    # support de casque + casque
    g += f'<ellipse cx="612" cy="186" rx="24" ry="4.4" fill="url(#{p}al)" stroke="{OL}" stroke-width=".7"/><rect x="609" y="98" width="6" height="88" fill="url(#{p}ah)" stroke="{OL}" stroke-width=".5"/>'
    g += path("M596 98Q612 88 628 98", stroke=OL, w=4) + path("M596 98Q612 88 628 98", stroke=f"url(#{p}ah)", w=2.4)
    g += f'<g transform="translate({f(612 - 50 * .62)} {f(92 + 9 * .62)}) scale(.62)">{headset(p, False)}</g>'
    # DAC / ampli
    g += f'<rect x="652" y="160" width="96" height="27" rx="2" fill="url(#{p}an)" stroke="{OL}" stroke-width=".8"/><rect x="652" y="160" width="96" height="9" fill="url(#{p}al)" opacity=".9"/>'
    g += f'<circle cx="728" cy="176" r="7" fill="url(#{p}al)" stroke="{OL}" stroke-width=".6"/><circle cx="664" cy="176" r="1.6" fill="{ACC}"/><circle cx="664" cy="176" r="5" fill="{ACC}" opacity=".35" filter="url(#{p}b1)"/>'
    # bureau en chêne noir, tapis cousu, clavier alu, souris
    g += f'<rect x="0" y="186" width="800" height="54" fill="url(#{p}dk)"/><rect x="0" y="186" width="800" height="54" filter="url(#{p}gr)"/>'
    g += path("M0 186.5H800", stroke="#4a443d", w=1, extra='opacity=".7"')
    g += f'<ellipse cx="400" cy="200" rx="190" ry="20" fill="{ACC}" opacity=".08" filter="url(#{p}b4)"/>'
    g += '<rect x="246" y="191" width="318" height="46" rx="6" fill="#111215"/><rect x="250" y="195" width="310" height="38" rx="4" fill="none" stroke="#2c2e33" stroke-width=".7" stroke-dasharray="2 2"/>'
    g += f'<rect x="318" y="198" width="164" height="22" rx="3" fill="url(#{p}al)" stroke="{OL}" stroke-width=".8"/>'
    g += "".join(f'<rect x="{f(322 + c * 12.4)}" y="{f(201 + r * 5.6)}" width="10.6" height="4.4" rx="1" fill="#17181b"/>' for r in range(3) for c in range(13))
    g += path("M319 198.6H481", stroke="#fff", w=.6, extra='opacity=".8"')
    g += f'<ellipse cx="524" cy="210" rx="8.5" ry="12" fill="url(#{p}an)" stroke="{OL}" stroke-width=".7"/>' + path("M524 199V206", stroke="#6b7078", w=.6)
    g += f'<rect x="0" y="150" width="800" height="90" fill="url(#{p}fd)"/>'
    return d + g


def card_mat():
    p = "cm"
    return (f"<defs>{noise(p + 'n', .002, .9, 2, 3, (.8, .82, .86), (0, .07))}{lg(p + 'g', [(0, '#111215'), (1, '#08090a')])}</defs>"
            f"<rect width='400' height='400' fill='url(#{p}g)'/><rect width='400' height='400' filter='url(#{p}n)'/>")


def corner_jack():
    """Coin : fiche jack alu et câble tressé qui s'enroule."""
    p = "cj"
    g = "<defs>" + mdefs(p) + blur(p + "b2", 2.4) + "</defs>"
    cab = "M150 64C120 60 96 76 100 96C104 116 132 116 130 98C128 82 100 84 84 100C70 114 60 112 46 104"
    g += path(cab, stroke="#000", w=6, extra=f'opacity=".5" filter="url(#{p}b2)" transform="translate(2 4)"')
    g += path(cab, stroke=OL, w=4.6) + path(cab, stroke="#24262b", w=3.4) + path(cab, stroke="#8b9099", w=1, extra='stroke-dasharray="1.4 1.6" opacity=".55"')
    g += '<g transform="translate(46 104) rotate(160)">'
    g += f'<rect x="0" y="-4.4" width="22" height="8.8" rx="2" fill="url(#{p}al)" stroke="{OL}" stroke-width=".7"/>'
    g += "".join(path(f"M{x} -4.2V4.2", stroke="#3a3e45", w=.5) for x in (4, 6, 8, 10))
    g += f'<rect x="22" y="-2.4" width="14" height="4.8" fill="url(#{p}al)" stroke="{OL}" stroke-width=".5"/>' + path("M28 -2.4V2.4M32.5 -2.4V2.4", stroke="#16171a", w=.8)
    g += f'<path d="M36 -2.4H39Q41 0 39 2.4H36Z" fill="url(#{p}al)" stroke="{OL}" stroke-width=".5"/>' + path("M1 -3H21", stroke="#fff", w=.6, extra='opacity=".7"') + "</g>"
    return g, "0 0 160 130"


def cursor_():
    """Flèche en aluminium usiné, chanfrein et liseré froid (pointe en 2,2)."""
    p = "uc"
    d = ("<defs>" + lg(p + "a", [(0, "#ffffff"), (.35, "#c4c9d0"), (.7, "#7a7f88"), (1, "#a9aeb6")], 0, 0, 1, 1)
         + lg(p + "b", [(0, "#4b4f57"), (1, "#16171a")], 0, 0, 1, 1) + "</defs>")
    outer = "M2 2L2 22.6L7.4 17.8L11.2 26L15 24.3L11.3 16.3H18.4Z"
    g = path(outer, "#000", extra='opacity=".45" transform="translate(1 1.2)"')
    g += path(outer, f"url(#{p}b)", OL, 1.1)
    g += path("M3.6 5.6L3.6 18.8L7.8 15.2L11.7 23.6L13 23L9.2 14.6H14.4Z", f"url(#{p}a)")
    g += path("M2.9 4.2V20.4", stroke=ACC, w=.7, extra='opacity=".9"')
    return f"<g>{d}{g}</g>"


def trail_sprite(length, w, dot=False):
    """Filament de lumière froide, orienté vers la droite."""
    g = (f'<defs><linearGradient id="t" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{ACC}" stop-opacity="0"/>'
         f'<stop offset=".7" stop-color="{ACC}" stop-opacity=".8"/><stop offset="1" stop-color="#fff"/></linearGradient>'
         f'<filter id="b" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.2"/></filter></defs>')
    g += f'<path d="M{-length} 0L8 {-w * 2.2}L11 0L8 {w * 2.2}Z" fill="url(#t)" opacity=".5" filter="url(#b)"/>'
    g += f'<path d="M{-length} 0L8 {-w}L11 0L8 {w}Z" fill="url(#t)"/><circle cx="9.6" cy="0" r="{w * 1.1}" fill="#fff"/>'
    if dot:
        g += '<path d="M-3 -4.5L-1.8 -3.3L-3 -2.1L-4.2 -3.3Z" fill="#dfe4ea" opacity=".9"/>'
    return sprite(g)


# Pseudo : argent brossé en couleur unie, liseré d'ombre usinée ; le reflet qui passe = halo froid qui s'allume un instant
NAME_CSS = name_css("uq-rgb", "#dfe3e8", "0 1px 0 #5d626a,0 2px 1px #000c,0 -1px 0 #ffffff40,0 0 8px #cfe6ff22",
                    "0%,62%,100%{text-shadow:0 1px 0 #5d626a,0 2px 1px #000c,0 -1px 0 #ffffff40,0 0 8px #cfe6ff22}"
                    "72%{text-shadow:0 1px 0 #5d626a,0 2px 1px #000c,0 -1px 0 #ffffff99,0 0 14px #cfe6ff77}")


def build():
    ds = desk_scene()
    rl, pm, ph, cj, bk = rail(), piece_mic(), piece_hanger(), corner_jack(), bottom_knob()
    glint = ("linear-gradient(105deg,#0000 44%,#cfe6ff0c 49%,#ffffff14 50%,#cfe6ff0c 51%,#0000 56%) 0 0/100% 100% no-repeat;"
             "left:-100%;right:-100%;transform:translateX(-35%)")
    css = [
        frame_css("uq-casque", frame(), glow="#cfe6ff22"),
        pframe2("uq-setup", [(rl[0], rl[1], "center", "100%"), (pm[0], pm[1], "left", "150px"), (ph[0], ph[1], "right", "130px")], 96, 4,
                sides=[(side_cable(230), "0 0 16 230", "right", 16, 230, 88)], bot=(*bottom_knob(), 86, 80), glow="#cfe6ff1a"),
        pfx_css("uq-allume", scene()),
        f":root{{--uq-sc:{scene_svg(ds)}}}",
        pcard_css("uq-bureau", "var(--uq-sc)", svg(card_mat(), "0 0 400 400", "preserveAspectRatio='none'"), "#0b0c0e",
                  corner=svg(cj[0], cj[1]), corner_size="118px auto", glint=glint,
                  glint_kf="@keyframes pcduq{0%,60%{transform:translateX(-35%)}100%{transform:translateX(35%)}}", glint_run="pcduq 11s ease-in-out infinite"),
        '.banner.bn-uq-bureau{background:var(--uq-sc) center/cover no-repeat}',
        NAME_CSS,
    ]
    return {
        "css": "\n".join(css),
        "curs": {"uq-micro": [cursor_(), 2, 2]},
        "trails": {"uq-touches": {"sprites": [trail_sprite(16, 1.3), trail_sprite(11, 1, True), trail_sprite(20, 1.6)], "size": [24, 32], "vx": [-.1, .1], "vy": [-.1, .1],
                                  "life": [380, 640], "orient": True, "seq": True, "alpha": .9, "shrink": .2}},
        "labels": {"frame": [["uq-casque", "Casque alu brossé"]], "pframe": [["uq-setup", "Barre lumineuse"]], "effect": [["uq-allume", "Mise sous tension"]],
                   "pcard": [["uq-bureau", "Bureau de nuit"]], "banner": [["uq-bureau", "Bureau de nuit"]], "name": [["uq-rgb", "Argent brossé"]],
                   "cur": [["uq-micro", "Flèche alu usinée"]], "trail": [["uq-touches", "Filament de lumière"]]},
        "packs": {"uhq": ["UHQ Setup", "Setup audio haut de gamme : aluminium brossé, acier anodisé et un seul liseré de lumière froide."]},
        "hero": {"uhq": ["bn-uq-bureau", "Nouveau"]},
        "en": {"Casque alu brossé": "Brushed aluminium headphones", "Barre lumineuse": "Light bar", "Mise sous tension": "Power on",
               "Bureau de nuit": "Desk at night", "Argent brossé": "Brushed silver", "Flèche alu usinée": "Machined aluminium arrow",
               "Filament de lumière": "Light filament", "Nouveau": "New", "UHQ Setup": "UHQ Setup",
               "Setup audio haut de gamme : aluminium brossé, acier anodisé et un seul liseré de lumière froide.":
                   "High-end audio setup: brushed aluminium, anodized steel and a single line of cold light."},
    }


if __name__ == "__main__":
    write("uhq", "pack_uhq.py", build())
