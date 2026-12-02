"""Pack « UHQ Setup » (v3) : studio de son de nuit. Casque audio alu et cuir à anneaux RGB, micro à condensateur sur bras,
spectre d'égaliseur, enceintes de monitoring, câble spiralé. Traînée = touches mécaniques arc-en-ciel dans l'ordre.
Créations originales. Écrit packs/uhq.js. Lancer : .venv/Scripts/python.exe tools/pack_uhq.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_b import (banner_css, blur, crm, f, frame_css, lg, mix, name_css, path, pfx_css, pframe_css, poly, rg, spark,  # noqa: E402
                     sprite, style, write)

OL = "#07081a"
HUES = ["#ff3b5c", "#ff9a2e", "#ffe83a", "#3dff8a", "#2ee6ff", "#5a6bff", "#c43bff"]
CY, MG, VI = "#2ee6ff", "#ff3bd0", "#8a5bff"


def ap(cx, cy, r, a):
    t = math.radians(a)
    return cx + r * math.cos(t), cy + r * math.sin(t)


def arc(cx, cy, r, a0, a1, sweep=1):
    (x0, y0), (x1, y1) = ap(cx, cy, r, a0), ap(cx, cy, r, a1)
    return f"M{f(x0)} {f(y0)}A{r} {r} 0 {1 if abs(a1 - a0) > 180 else 0} {sweep} {f(x1)} {f(y1)}"


def band(cx, cy, r0, r1, a0, a1):
    (x0, y0), (x1, y1) = ap(cx, cy, r1, a0), ap(cx, cy, r1, a1)
    (x2, y2), (x3, y3) = ap(cx, cy, r0, a1), ap(cx, cy, r0, a0)
    big = 1 if a1 - a0 > 180 else 0
    return f"M{f(x0)} {f(y0)}A{r1} {r1} 0 {big} 1 {f(x1)} {f(y1)}L{f(x2)} {f(y2)}A{r0} {r0} 0 {big} 0 {f(x3)} {f(y3)}Z"


def defs(p):
    return (lg(p + "al", [(0, "#f4f6fb"), (.25, "#a9b0c2"), (.5, "#5d6478"), (.75, "#c9cfdd"), (1, "#4a5064")])
            + lg(p + "alh", [(0, "#eef1f8"), (.3, "#9aa2b6"), (.55, "#565d70"), (.8, "#c3c9d8"), (1, "#3c4152")], 0, 0, 1, 0)
            + lg(p + "lt", [(0, "#3a3550"), (.5, "#1c1a2a"), (1, "#0a0912")])
            + lg(p + "cup", [(0, "#4a4f66"), (.4, "#24273a"), (1, "#0c0d16")], 0, 0, 1, 1)
            + rg(p + "gl", [(0, "#ffffff", .9), (.3, CY, .5), (1, CY, 0)]))


def rgb_ring(cx, cy, rx, ry, w, dur=4.2, rot=0):
    """Anneau lumineux dont la teinte tourne (fondu entre 7 couleurs)."""
    n = len(HUES)
    g = ""
    for k, c in enumerate(HUES):
        tf = f' transform="rotate({rot} {f(cx)} {f(cy)})"' if rot else ""
        g += (f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(rx)}" ry="{f(ry)}" fill="none" stroke="{c}" stroke-width="{w}"{tf} '
              f'style="animation:hue {dur}s linear {-dur * k / n:.2f}s infinite"/>')
    return g


HUEKF = "@keyframes hue{0%,20%{opacity:1}28.6%,91.4%{opacity:0}100%{opacity:1}}"


# ── Casque ──────────────────────────────────────────────────────────────────
def cup(cx, cy, p, side):
    """Écouteur vu de profil (side=-1 gauche, 1 droite)."""
    g = path(crm([(cx - 9, cy - 16), (cx + 9, cy - 16), (cx + 11, cy), (cx + 9, cy + 16), (cx - 9, cy + 16), (cx - 11, cy)], True, 1 / 5), f"url(#{p}cup)", OL, 1)
    cush = cx - side * 9
    g += path(crm([(cush - 3, cy - 15), (cush + 3, cy - 15), (cush + 4, cy), (cush + 3, cy + 15), (cush - 3, cy + 15), (cush - 4, cy)], True, 1 / 5), f"url(#{p}lt)", OL, .8)
    g += path(f"M{f(cush - side * 1.4)} {f(cy - 12)}V{f(cy + 12)}", stroke="#5b5476", w=.5, extra='stroke-dasharray="1.4 1.4"')
    pl = cx + side * 2
    g += f'<ellipse cx="{f(pl)}" cy="{f(cy)}" rx="7.4" ry="12.4" fill="#0b0c14" stroke="#7a8196" stroke-width=".8"/>'
    g += f'<ellipse cx="{f(pl)}" cy="{f(cy)}" rx="5.6" ry="10" fill="url(#{p}alh)" opacity=".9"/>'
    g += path("".join(f"M{f(pl - 5)} {f(cy + y)}h10" for y in range(-8, 9, 2)), stroke="#2a2e3c", w=.35, extra='opacity=".7"')
    g += rgb_ring(pl, cy, 6.6, 11.2, 1.6)
    g += path(f"M{f(cx - 7)} {f(cy - 13)}Q{f(cx)} {f(cy - 17)} {f(cx + 7)} {f(cy - 13)}", stroke="#c9cfdd", w=.7, extra='opacity=".8"')
    return g


def headset(p):
    g = path(band(50, 52, 50, 55, 198, 342), f"url(#{p}lt)", OL, .9)
    g += path(arc(50, 52, 52.5, 204, 336), stroke="#5b5476", w=.5, extra='stroke-dasharray="1.6 1.4"')
    g += path(band(50, 52, 55, 61, 194, 346), f"url(#{p}al)", OL, 1)
    g += path(arc(50, 52, 59.6, 214, 326), stroke="#ffffff", w=.8, extra='opacity=".75"')
    g += path(arc(50, 52, 56.2, 222, 318), stroke="#3a4052", w=.5)
    for side, a in ((-1, 194), (1, 346)):
        x, y = ap(50, 52, 58, a)
        cx = 50 + side * 56
        g += path(f"M{f(x - 2.2)} {f(y)}L{f(cx - 2)} {f(48)}H{f(cx + 2)}L{f(x + 2.2)} {f(y)}Z", f"url(#{p}alh)", OL, .8)
        g += path(f"M{f(cx - 3.6)} 36h7.2v5h-7.2Z", "#1a1c28", OL, .7)
        g += cup(cx, 60, p, side)
    # micro perche (gauche)
    g += path("M-2 72C2 86 10 94 22 94", stroke=OL, w=3.4) + path("M-2 72C2 86 10 94 22 94", stroke="#2b2e3e", w=2) + path("M-1.6 73C2.4 85 9 92 20 93", stroke="#8c93a8", w=.5)
    g += f'<ellipse cx="25" cy="94" rx="4.4" ry="3.4" fill="#16171f" stroke="{OL}" stroke-width=".8"/><circle cx="25" cy="94" r="1.2" fill="{MG}" style="animation:hue 1.6s linear infinite"/>'
    return g


def waves(cx, cy, p, side=1):
    g = ""
    for i in range(3):
        g += (f'<g style="transform-origin:{f(cx)}px {f(cy)}px;transform-box:view-box;animation:wave 2.4s ease-out {-i * .8:.1f}s infinite">'
              + path(arc(cx, cy, 8, -40 if side > 0 else 140, 40 if side > 0 else 220), stroke=CY, w=1.4) + "</g>")
    return g


def frame():
    p = "fh"
    kf = HUEKF + "@keyframes wave{0%{transform:scale(1);opacity:0}20%{opacity:.9}100%{transform:scale(2.6);opacity:0}}"
    g = "<defs>" + defs(p) + "</defs>" + style(kf)
    g += waves(118, 60, p)
    g += headset(p)
    g += spark(96, -4, 2.8, "#fff", 'style="animation:tw 2.2s ease-in-out infinite"') + spark(6, 0, 2.2, CY, 'style="animation:tw 3s ease-in-out -1s infinite"')
    return g


# ── Micro à condensateur ────────────────────────────────────────────────────
def mic(cx, cy, s, p):
    """Micro de studio vertical (capsule chromée, bague dorée, suspension élastique), centre (cx, cy), hauteur ~ 44*s."""
    w, h = 9 * s, 21 * s
    g = f'<clipPath id="{p}mc"><rect x="{f(cx - w)}" y="{f(cy - h)}" width="{f(2 * w)}" height="{f(h * 1.15)}" rx="{f(w)}"/></clipPath>'
    g += f'<rect x="{f(cx - w)}" y="{f(cy - h)}" width="{f(2 * w)}" height="{f(h * 1.15)}" rx="{f(w)}" fill="url(#{p}alh)" stroke="{OL}" stroke-width="{f(.9 * s)}"/>'
    mesh = "".join(f"M{f(cx - w)} {f(cy - h + k * 1.6 * s)}h{f(2 * w)}" for k in range(1, 14)) + "".join(f"M{f(cx + x * s)} {f(cy - h)}v{f(h * .75)}" for x in range(-8, 9, 2))
    g += f'<g clip-path="url(#{p}mc)">' + path(mesh, stroke="#2a2f3e", w=.35 * s, extra='opacity=".75"') + "</g>"
    g += f'<rect x="{f(cx - w - .6 * s)}" y="{f(cy - h * .2)}" width="{f(2 * w + 1.2 * s)}" height="{f(3.4 * s)}" rx="{f(1.2 * s)}" fill="#e2b04a" stroke="{OL}" stroke-width="{f(.6 * s)}"/>'
    g += path(f"M{f(cx - w - .4 * s)} {f(cy - h * .2 + .8 * s)}h{f(2 * w + .8 * s)}", stroke="#fff4c8", w=.6 * s)
    g += f'<rect x="{f(cx - w * .9)}" y="{f(cy - h * .2 + 3.4 * s)}" width="{f(2 * w * .9)}" height="{f(h * .45)}" rx="{f(2 * s)}" fill="url(#{p}al)" stroke="{OL}" stroke-width="{f(.7 * s)}"/>'
    g += f'<circle cx="{f(cx)}" cy="{f(cy + h * .08)}" r="{f(1.3 * s)}" fill="{MG}" style="animation:hue 2s linear infinite"/>'
    g += path(f"M{f(cx - w * .55)} {f(cy - h + 2 * s)}Q{f(cx - w * .75)} {f(cy - h * .4)} {f(cx - w * .55)} {f(cy - h * .25)}", stroke="#fff", w=1.1 * s, extra='opacity=".8"')
    # suspension
    g += f'<ellipse cx="{f(cx)}" cy="{f(cy + h * .2)}" rx="{f(w * 1.7)}" ry="{f(w * .55)}" fill="none" stroke="#1b1d28" stroke-width="{f(1.8 * s)}"/>'
    g += f'<ellipse cx="{f(cx)}" cy="{f(cy + h * .2)}" rx="{f(w * 1.7)}" ry="{f(w * .55)}" fill="none" stroke="#6e7488" stroke-width="{f(.4 * s)}"/>'
    g += path("".join(f"M{f(cx + sx * w * 1.6)} {f(cy + h * .2)}L{f(cx + sx * w)} {f(cy + h * .1 + dy * s)}" for sx in (-1, 1) for dy in (-3, 3)), stroke=mix(MG, "#000000", .3), w=.6 * s)
    return g


def arm(pts, p, w=2.6):
    d = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts)
    g = path(d, stroke=OL, w=w + 1.4) + path(d, stroke="#2a2d3a", w=w) + path(d, stroke="#8c93a8", w=w * .25, extra='opacity=".8"')
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        g += f'<g transform="translate({f(mx)} {f(my)}) rotate({f(ang)})">' + path("".join(f"M{x} -2.6l1.2 5.2" for x in range(-6, 7, 2)), stroke="#c3c8d4", w=.6) + "</g>"
    for x, y in pts[1:-1]:
        g += f'<circle cx="{f(x)}" cy="{f(y)}" r="2.6" fill="#1b1d28" stroke="#8c93a8" stroke-width=".7"/>'
    return g


# ── Cadre de profil : studio ────────────────────────────────────────────────
PKF = (HUEKF + "@keyframes eq{0%,100%{transform:scaleY(.35)}50%{transform:scaleY(1)}}@keyframes sw{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(2deg)}}"
       "@keyframes fl{0%,100%{opacity:.4}50%{opacity:.9}}")


def foam(x0, y0, w, h, p, cols=6, rows=2):
    """Mousse acoustique en pyramides, dans l'ombre."""
    g = ""
    cw, rh = w / cols, h / rows
    for i in range(cols):
        for j in range(rows):
            x, y = x0 + i * cw, y0 + j * rh
            c = (x + cw / 2, y + rh / 2)
            g += path(poly([(x, y), (x + cw, y), c]), "#2a2440") + path(poly([(x + cw, y), (x + cw, y + rh), c]), "#16132a")
            g += path(poly([(x, y + rh), (x + cw, y + rh), c]), "#0e0c1c") + path(poly([(x, y), (x, y + rh), c]), "#211c36")
    return g


def eq_bars(x0, y0, n, bw, gap, hmax, R):
    g = ""
    for i in range(n):
        x = x0 + i * (bw + gap)
        h = hmax * (.45 + .55 * abs(math.sin(i * .7 + 1)))
        c = HUES[int(i / n * len(HUES))]
        segs = "".join(f'<rect x="{f(x)}" y="{f(y0 - k * 4.2 - 3)}" width="{f(bw)}" height="3" rx=".8" fill="{c if k < h / 4.2 - 1 else "#fff"}"/>' for k in range(int(h / 4.2)))
        g += f'<g style="transform-origin:{f(x)}px {f(y0)}px;transform-box:view-box;animation:eq {R.uniform(.7, 1.4):.2f}s ease-in-out {-R.uniform(0, 1):.2f}s infinite">{segs}</g>'
    return g


def piece_left():
    p = "pl"
    g = "<defs>" + defs(p) + "</defs>" + style(PKF)
    g += f'<g opacity=".8">{foam(0, 0, 190, 34, p, 8, 2)}</g>'
    g += path("M0 34H190", stroke=VI, w=1.2, extra='opacity=".7"')
    g += arm([(-4, 4), (40, 22), (82, 6)], p)
    g += f'<g style="transform-origin:86px 4px;transform-box:view-box;animation:sw 5s ease-in-out infinite">{path("M82 6L86 18", stroke="#2a2d3a", w=2.4)}{mic(86, 44, 1.25, p)}</g>'
    g += f'<circle cx="124" cy="44" r="15" fill="#0b0b14" fill-opacity=".55" stroke="#2a2d3a" stroke-width="2"/><circle cx="124" cy="44" r="13" fill="none" stroke="#8c93a8" stroke-width=".4" stroke-dasharray="1 1.2"/>'
    g += path("M124 59L118 70", stroke="#2a2d3a", w=1.6)
    return g, "0 0 190 84"


def piece_center():
    p = "pc"
    R = random.Random(4)
    g = "<defs>" + defs(p) + rg(p + "gw", [(0, VI, .45), (1, VI, 0)]) + "</defs>" + style(PKF)
    g += f'<ellipse cx="110" cy="30" rx="110" ry="34" fill="url(#{p}gw)"/>'
    g += f'<g opacity=".8">{foam(0, 0, 220, 34, p, 9, 2)}</g>' + path("M0 34H220", stroke=VI, w=1.2, extra='opacity=".7"')
    g += path("M20 36H200V56H20Z", "url(#pccup)", OL, .9) + path("M21 37H199", stroke="#8c93a8", w=.6, extra='opacity=".7"')
    g += f'<rect x="30" y="39" width="160" height="14" rx="2" fill="#05060d" stroke="#2a2d3a" stroke-width=".8"/>'
    g += eq_bars(34, 52, 26, 4.4, 1.6, 12, R)
    for x in (24, 196):
        g += f'<circle cx="{x}" cy="46" r="2.6" fill="url(#pcal)" stroke="{OL}" stroke-width=".6"/>'
    return g, "0 0 220 84"


def coil(x, y0, y1, amp, p):
    pts = []
    y = y0
    k = 0
    while y < y1:
        pts.append((x + amp * math.sin(k * 1.9), y))
        y += 2.4
        k += 1
    d = "M" + "L".join(f"{f(a)} {f(b)}" for a, b in pts)
    return path(d, stroke=OL, w=2.4) + path(d, stroke="#2a2d3a", w=1.4) + path(d, stroke="#8c93a8", w=.4)


def piece_right():
    p = "pr"
    g = "<defs>" + defs(p) + "</defs>" + style(PKF)
    g += f'<g opacity=".8">{foam(0, 0, 190, 34, p, 8, 2)}</g>' + path("M0 34H190", stroke=VI, w=1.2, extra='opacity=".7"')
    # crochet + casque suspendu
    g += path("M150 0V14Q150 20 156 20", stroke=OL, w=3.4) + path("M150 0V14Q150 20 156 20", stroke="#c3c8d4", w=1.8)
    g += f'<g style="transform-origin:153px 18px;transform-box:view-box;animation:sw 4s ease-in-out infinite"><g transform="translate(103 4) scale(.5)">{headset(p)}</g></g>'
    g += f'<g opacity=".9">{coil(176, 52, 84, 3.2, p)}</g>'
    return "<defs></defs>" + g, "0 0 190 84"


def side_cable(h):
    pts, y = [], 0
    while y < h:
        pts.append((7 + 3 * math.sin(y / 4) * (1 - y / h), y))
        y += 2.2
    d = "M" + "L".join(f"{f(a)} {f(b)}" for a, b in pts)
    m = lg("cf", [(0, ("#fff", 1)), (.75, ("#fff", .3)), (1, ("#fff", 0))])
    return (f"<defs>{m}<mask id='cm'><rect width='14' height='{h}' fill='url(%23cf)'/></mask></defs>".replace("%23", "#")
            + f'<g mask="url(#cm)">' + path(d, stroke=OL, w=2.2) + path(d, stroke="#2a2d3a", w=1.3) + path(d, stroke="#8c93a8", w=.4) + "</g>")


def side_led(h):
    d = "<defs>" + lg("lf", [(0, (CY, 1)), (.3, (MG, .8)), (.7, (VI, .4)), (1, (VI, 0))]) + "</defs>"
    return d + path(f"M5 0V{h}", stroke="url(#lf)", w=1.6) + path(f"M5 0V{h * .5}", stroke="#fff", w=.5, extra='opacity=".6"')


def keycap(x, y, w, col, rot, p):
    g = f'<g transform="translate({f(x)} {f(y)}) rotate({rot})">'
    g += f'<ellipse cx="0" cy="{f(w * .55)}" rx="{f(w * .9)}" ry="{f(w * .35)}" fill="{col}" opacity=".45"/>'
    g += path(f"M{f(-w / 2)} {f(-w * .2)}L{f(w / 2)} {f(-w * .2)}L{f(w * .58)} {f(w * .5)}L{f(-w * .58)} {f(w * .5)}Z", mix(col, "#10121c", .7), OL, .8)
    g += f'<rect x="{f(-w * .38)}" y="{f(-w * .45)}" width="{f(w * .76)}" height="{f(w * .6)}" rx="{f(w * .12)}" fill="url(#{p}cup)" stroke="{OL}" stroke-width=".8"/>'
    g += path(f"M{f(-w * .3)} {f(-w * .38)}h{f(w * .5)}", stroke="#fff", w=.7, extra='opacity=".5"')
    return g + path(f"M{f(-w * .58)} {f(w * .5)}H{f(w * .58)}", stroke=col, w=1.2) + "</g>"


def bottom_keys():
    p = "bk"
    g = "<defs>" + defs(p) + "</defs>" + style(HUEKF + "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-2px)}}")
    g += f'<g style="animation:bob 3s ease-in-out infinite">{keycap(50, 40, 20, MG, -10, p)}</g>' + keycap(28, 52, 16, CY, 8, p) + keycap(64, 58, 13, VI, 16, p)
    return g, "0 0 86 76"


# ── Effet : le setup s'allume ───────────────────────────────────────────────
def scene():
    p = "sc"
    R = random.Random(9)
    kf = (HUEKF + "@keyframes pwr{0%{opacity:0;transform:scale(.6)}20%{opacity:1;transform:scale(1)}60%{opacity:1}100%{opacity:0;transform:scale(1.5)}}"
          "@keyframes wipe{0%{transform:translateX(360px)}100%{transform:translateX(-420px)}}@keyframes eq{0%,100%{transform:scaleY(.3)}50%{transform:scaleY(1)}}"
          "@keyframes rise{0%{transform:scaleY(0)}100%{transform:scaleY(1)}}@keyframes ring{0%{transform:scale(.3);opacity:.9}100%{transform:scale(3.2);opacity:0}}"
          "@keyframes out{0%,80%{opacity:1}100%{opacity:0}}@keyframes late{0%{opacity:0}100%{opacity:.28}}@keyframes fade{0%{opacity:0}100%{opacity:1}}"
          "@keyframes note{0%{transform:translate(0,0);opacity:0}15%{opacity:1}100%{transform:translate(var(--x),-90px);opacity:0}}")
    rb = lg(p + "rb", [(i / 6, c) for i, c in enumerate(HUES)], 0, 0, 1, 0)
    d = "<defs>" + defs(p) + rb + lg(p + "wf", [(0, ("#fff", 0)), (.5, ("#fff", .55)), (1, ("#fff", 0))], 0, 0, 1, 0) + blur(p + "b4", 4) + "</defs>" + style(kf)
    tb = "transform-box:view-box;"
    g = '<g style="animation:out 4.8s ease-out forwards">'
    # bouton d'alimentation qui s'allume en haut à droite
    pw = (f'<circle cx="250" cy="52" r="18" fill="#0b0c16" stroke="{CY}" stroke-width="2.4"/>' + path(arc(250, 53, 8.4, -60, 240), stroke=CY, w=2.6) + path("M250 40V52", stroke=CY, w=2.6)
          + f'<circle cx="250" cy="52" r="26" fill="{CY}" opacity=".25" filter="url(#{p}b4)"/>')
    g += f'<g style="transform-origin:250px 52px;{tb}animation:pwr 1.6s ease-out .2s both">{pw}</g>'
    # balayage arc-en-ciel en diagonale
    g += f'<g style="animation:wipe 1.6s cubic-bezier(.5,0,.4,1) 1.1s both"><g transform="rotate(-20 150 150)"><rect x="0" y="-80" width="70" height="460" fill="url(#{p}rb)" opacity=".5" filter="url(#{p}b4)"/><rect x="26" y="-80" width="18" height="460" fill="url(#{p}wf)"/></g></g>'
    # spectre qui monte le long du haut
    bars = ""
    for i in range(22):
        x = 80 + i * 10
        h = 20 + 50 * abs(math.sin(i * .55 + .4))
        bars += (f'<g style="transform-origin:{x}px 0px;{tb}animation:rise .5s cubic-bezier(.2,.9,.3,1.3) {1.3 + i * .03:.2f}s both">'
                 f'<g style="transform-origin:{x}px 0px;{tb}animation:eq {R.uniform(.5, .9):.2f}s ease-in-out {1.8 + R.uniform(0, .4):.2f}s infinite">'
                 f'<rect x="{x}" y="0" width="7" height="{f(h)}" rx="2" fill="{HUES[i * 7 // 22]}" opacity=".85"/><rect x="{x}" y="{f(h - 3)}" width="7" height="3" rx="1" fill="#fff"/></g></g>')
    g += f'<g style="animation:fade .3s 1.3s both">{bars}</g>'
    # ondes depuis la droite
    for i in range(4):
        g += f'<circle cx="270" cy="120" r="20" fill="none" stroke="{HUES[(i * 2) % 7]}" stroke-width="2.4" style="transform-origin:270px 120px;{tb}animation:ring 1.4s ease-out {1.6 + i * .35:.2f}s both;opacity:0"/>'
    # notes de musique (croches) qui montent
    note = path("M0 0V-14L9-17V-3", stroke="#fff", w=1.6) + '<ellipse cx="-2.4" cy="0" rx="3.2" ry="2.4" fill="#fff"/><ellipse cx="6.6" cy="-3" rx="3.2" ry="2.4" fill="#fff"/>'
    for i in range(7):
        x, y = R.uniform(150, 290), R.uniform(120, 170)
        g += f'<g style="--x:{R.randint(-30, 20)}px;animation:note 1.8s ease-out {2 + i * .18:.2f}s both;opacity:0"><g transform="translate({f(x)} {f(y)}) scale({R.uniform(.7, 1.2):.2f})" fill="{HUES[i % 7]}">{note.replace("#fff", HUES[i % 7])}</g></g>'
    g += "</g>"
    calm = "".join(f'<rect x="{258 + k * 5}" y="{f(24 - h / 2)}" width="3" height="{h}" rx="1.5" fill="{HUES[k + 2]}"/>' for k, h in enumerate((6, 12, 18, 10, 14)))
    g += f'<g style="animation:late 1s ease-out 4.4s both">{calm}</g>'
    return d + g


# ── Bandeau : studio de nuit ────────────────────────────────────────────────
def speaker(x, y, w, h, p):
    g = path(f"M{x} {y}h{w}v{h}h{-w}Z", f"url(#{p}cup)", OL, 1.2) + path(f"M{x + 1} {y + 1}h{w - 2}", stroke="#8c93a8", w=.8, extra='opacity=".6"')
    cx = x + w / 2
    g += f'<circle cx="{f(cx)}" cy="{f(y + h * .26)}" r="{f(w * .16)}" fill="#0a0b12" stroke="#5d6478" stroke-width="1"/><circle cx="{f(cx)}" cy="{f(y + h * .26)}" r="{f(w * .06)}" fill="url(#{p}al)"/>'
    wy = y + h * .66
    g += f'<circle cx="{f(cx)}" cy="{f(wy)}" r="{f(w * .38)}" fill="#0a0b12" stroke="#5d6478" stroke-width="1.4"/>'
    g += (f'<g style="transform-origin:{f(cx)}px {f(wy)}px;transform-box:view-box;animation:thump .45s ease-in-out infinite">'
          f'<circle cx="{f(cx)}" cy="{f(wy)}" r="{f(w * .3)}" fill="#1c1e2a" stroke="#2c2f3e" stroke-width="2"/><circle cx="{f(cx)}" cy="{f(wy)}" r="{f(w * .1)}" fill="url(#{p}al)"/></g>')
    g += rgb_ring(cx, wy, w * .4, w * .4, 1.4, 5)
    return g


def banner():
    p = "bn"
    R = random.Random(2)
    kf = (HUEKF + "@keyframes thump{0%,100%{transform:scale(1)}50%{transform:scale(1.06)}}@keyframes eq{0%,100%{transform:scaleY(.3)}50%{transform:scaleY(1)}}"
          "@keyframes rain{0%{transform:translateY(-30px)}100%{transform:translateY(120px)}}@keyframes tw2{0%,100%{opacity:.4}50%{opacity:1}}@keyframes sw{0%,100%{transform:rotate(-1deg)}50%{transform:rotate(1deg)}}")
    d = ("<defs>" + defs(p) + lg(p + "wall", [(0, "#0b0a1c"), (1, "#1a1238")]) + lg(p + "desk", [(0, "#2a2438"), (1, "#0a0912")])
         + lg(p + "scr", [(0, "#120c3a"), (1, "#05030f")]) + lg(p + "rb", [(i / 6, c) for i, c in enumerate(HUES)], 0, 0, 1, 0)
         + rg(p + "glow", [(0, VI, .55), (1, VI, 0)]) + blur(p + "b3", 3) + "</defs>" + style(kf))
    g = f'<rect width="800" height="240" fill="url(#{p}wall)"/>'
    # fenêtre avec ville sous la pluie (gauche)
    g += path("M40 20H220V150H40Z", "#070a1c", "#2a2440", 3)
    g += "".join(f'<rect x="{x}" y="{150 - h}" width="{w}" height="{h}" fill="#10142e"/>' for x, w, h in ((44, 30, 70), (78, 22, 96), (104, 36, 54), (144, 26, 88), (174, 42, 66)))
    g += path("".join(f"M{R.randint(48, 210)} {R.randint(60, 140)}h2" for _ in range(40)), stroke="#ffd98a", w=2, extra='opacity=".7"')
    rain = path("".join(f"M{R.randint(42, 218)} {R.randint(10, 140)}l-2 9" for _ in range(30)), stroke="#9ab8ff", w=.6, extra='opacity=".5"')
    g += f'<clipPath id="{p}wc"><rect x="40" y="20" width="180" height="130"/></clipPath><g clip-path="url(#{p}wc)"><g style="animation:rain 1.2s linear infinite">{rain}</g></g>'
    g += path("M130 20V150M40 85H220", stroke="#2a2440", w=3)
    # mousse acoustique (droite)
    g += f'<g opacity=".9">{foam(600, 20, 170, 100, p, 7, 4)}</g>'
    # bande LED derrière le bureau
    g += f'<rect x="0" y="150" width="800" height="4" fill="url(#{p}rb)"/><rect x="0" y="146" width="800" height="12" fill="url(#{p}rb)" opacity=".5" filter="url(#{p}b3)"/>'
    g += f'<ellipse cx="400" cy="110" rx="260" ry="90" fill="url(#{p}glow)"/>'
    # écran géant au centre avec visualiseur
    g += path("M290 30H510V150H290Z", "#0b0c16", OL, 2) + f'<rect x="296" y="36" width="208" height="108" fill="url(#{p}scr)"/>'
    bars = "".join(f'<rect x="{304 + i * 8}" y="{f(140 - h)}" width="5" height="{f(h)}" rx="1.5" fill="{HUES[i * 7 // 25]}" style="transform-origin:{304 + i * 8}px 140px;transform-box:view-box;animation:eq {R.uniform(.5, 1.1):.2f}s ease-in-out {-R.uniform(0, 1):.2f}s infinite"/>'
                   for i, h in enumerate(30 + 60 * abs(math.sin(k * .45 + .3)) for k in range(25)))
    g += bars + path("M300 90" + "".join(f"L{300 + k * 8} {f(90 + 18 * math.sin(k * .9) * math.sin(k * .2))}" for k in range(1, 26)), stroke="#fff", w=1.2, extra='opacity=".7"')
    g += path("M384 150L376 172H424L416 150Z", "#16171f", OL, 1.2)
    # enceintes de monitoring
    g += speaker(214, 70, 54, 100, p) + speaker(532, 70, 54, 100, p)
    # bureau + clavier RGB
    g += path("M0 172H800V240H0Z", f"url(#{p}desk)") + path("M0 172H800", stroke="#5a4f7a", w=1.4)
    g += path("M300 186H500L508 206H292Z", "#14151f", OL, 1.2)
    keys = "".join(f'<rect x="{f(298 + c * 13.4 + r * 1.6)}" y="{189 + r * 5.4}" width="11" height="4" rx="1" fill="#22243a"/>' for r in range(3) for c in range(15))
    g += keys + f'<rect x="294" y="205" width="212" height="2" fill="url(#{p}rb)"/><rect x="294" y="203" width="212" height="8" fill="url(#{p}rb)" opacity=".45" filter="url(#{p}b3)"/>'
    # micro sur bras (droite du centre)
    g += arm([(800, 70), (720, 40), (650, 60)], p, 3.4)
    g += f'<g style="transform-origin:650px 60px;transform-box:view-box;animation:sw 6s ease-in-out infinite">{path("M650 60L652 76", stroke="#2a2d3a", w=3)}{mic(652, 112, 1.8, p)}</g>'
    # casque posé
    g += f'<g transform="translate(110 150) scale(.42)">{headset(p)}</g>'
    return d + g


def cursor_():
    """Micro de studio, grille chromée vers le haut à gauche (pointe = sommet de la grille)."""
    p = "uqc"
    o = "#0b0d1e"
    d = ("<defs>" + lg(p + "c", [(0, "#ffffff"), (.22, "#c3c9d8"), (.5, "#5d6478"), (.75, "#e3e7f0"), (1, "#3c4152")], 0, 0, 1, 0)
         + lg(p + "k", [(0, "#4a4f66"), (.5, "#22253a"), (1, "#0b0c16")], 0, 0, 1, 0) + "</defs>")
    g = '<g transform="rotate(-45 14 14)">'
    g += f'<rect x="8.6" y="1.4" width="10.8" height="14.6" rx="5.4" fill="{MG}" opacity=".35"/>'
    g += f'<rect x="9.4" y="1.6" width="9.2" height="13.6" rx="4.6" fill="url(#{p}c)" stroke="{o}" stroke-width=".7"/>'
    g += path("M9.8 5.2H18.2M9.6 7.6H18.4M9.6 10H18.4M9.8 12.4H18.2M12 2.2V14.6M14 1.8V15M16 2.2V14.6", stroke="#2a2f3e", w=.32, extra='opacity=".8"')
    g += f'<rect x="8.9" y="13" width="10.2" height="2.2" rx=".8" fill="#e2b04a" stroke="{o}" stroke-width=".5"/>' + path("M9.4 13.6H18.6", stroke="#fff4c8", w=.5)
    g += path("M9.8 15.2H18.2L17.4 21.6H10.6Z", f"url(#{p}k)", o, .6) + f'<circle cx="14" cy="17.8" r="1" fill="{MG}"/><circle cx="14" cy="17.8" r="2.2" fill="{MG}" opacity=".3"/>'
    g += path("M12.6 21.6H15.4V26.6H12.6Z", f"url(#{p}c)", o, .5) + path("M12.6 23.4H15.4M12.6 25H15.4", stroke="#2a2f3e", w=.35)
    g += path("M10.9 3.6Q10.2 7.6 10.6 12", stroke="#fff", w=.8, extra='opacity=".95"')
    return f'<g stroke="none">{d}{g}</g></g>'

def key_sprite(col):
    g = f'<ellipse cx="0" cy="6" rx="11" ry="4.4" fill="{col}" opacity=".5"/>'
    g += path("M-8-4H8L9.6 6.4H-9.6Z", mix(col, "#10121c", .6), OL, .9)
    g += f'<rect x="-6.6" y="-8" width="13.2" height="10" rx="2.2" fill="#262a40" stroke="{OL}" stroke-width=".9"/>'
    g += path("M-5-6.4H3", stroke="#fff", w=.9, extra='opacity=".55"') + path("M-9.6 6.4H9.6", stroke=col, w=1.6)
    return sprite(g)


def build():
    pl, pc, pr = piece_left(), piece_center(), piece_right()
    css = [
        frame_css("uq-casque", frame(), glow="#8a5bff77"),
        pframe_css("uq-setup", [(pl[0], pl[1], "left", 190), (pr[0], pr[1], "right", 190), (pc[0], pc[1], "center", 220)], 84, 0,
                   sides=((side_led(200), "0 0 14 200"), (side_cable(190), "0 0 14 190"), 14, 200, 80), bot=(*bottom_keys(), 86, 76), glow="#8a5bff55"),
        pfx_css("uq-allume", scene()),
        banner_css("uq-bureau", banner()),
        name_css("uq-rgb", "#f2f6ff", f"-1px 0 {MG},1px 0 {CY},0 0 8px #8a5bffcc,0 0 18px #8a5bff77", "0%,93%,97%,100%{opacity:1}95%{opacity:.6}"),
    ]
    return {
        "css": "\n".join(css),
        "curs": {"uq-micro": [cursor_(), 5, 5]},
        "trails": {"uq-touches": {"sprites": [key_sprite(c) for c in HUES], "size": [10, 14], "vx": [-.2, .2], "vy": [-.3, -.05], "life": [500, 850],
                                  "seq": True, "blend": "source-over", "shrink": .3}},
        "labels": {"frame": [["uq-casque", "Casque de studio RGB"]], "pframe": [["uq-setup", "Studio de nuit"]], "effect": [["uq-allume", "Setup allumé"]],
                   "banner": [["uq-bureau", "Studio RGB"]], "name": [["uq-rgb", "Pseudo RGB"]], "cur": [["uq-micro", "Micro de studio"]], "trail": [["uq-touches", "Touches arc-en-ciel"]]},
        "packs": {"uhq": ["UHQ Setup", "Casque de studio, micro à condensateur, égaliseur et touches RGB."]},
        "hero": {"uhq": ["bn-uq-bureau", "Nouveau"]},
        "en": {"Casque de studio RGB": "RGB studio headphones", "Studio de nuit": "Night studio", "Setup allumé": "Setup powering on", "Studio RGB": "RGB studio",
               "Pseudo RGB": "RGB name", "Micro de studio": "Studio microphone", "Touches arc-en-ciel": "Rainbow keys", "Nouveau": "New", "UHQ Setup": "UHQ Setup",
               "Casque de studio, micro à condensateur, égaliseur et touches RGB.": "Studio headphones, condenser mic, equalizer and RGB keys."},
    }


if __name__ == "__main__":
    write("uhq", "pack_uhq.py", build())
