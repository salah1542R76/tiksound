"""Pack « UHQ Setup » (v5) : le setup de streamer haut de gamme, de nuit. Anthracite anodisé, alu brossé, cuir, et une
lumière RGB maîtrisée (cyan, magenta, ambre) qui circule : anneaux d'écouteurs, ruban LED, touches qui s'allument en vague.
Casque à micro perche, micro broadcast sur bras articulé, porte-clés en touches de clavier, macropad, clavier RGB.
Créations originales, aucun logo. Écrit packs/uhq.js. Lancer : .venv/Scripts/python.exe tools/pack_uhq.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4kit_a import (blur, crm, f, frame_css, lg, name_css, noise, path, pcard_css, pfx_css, pframe2, rg, scene_svg, sprite,  # noqa: E402
                     style, svg, write)

OL = "#05060a"
CY, MG, AM, LI = "#36e6ff", "#ff3fae", "#ffb640", "#7cff8a"
RGB = [CY, "#4f7dff", MG, "#ff7a45", AM, LI]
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


def st(name, dur, delay=0, origin=None, timing="ease-in-out", it="infinite", fill=""):
    o = f"transform-origin:{origin};{TB}" if origin else ""
    return f'style="{o}animation:{name} {dur}s {timing} {delay:.2f}s {it} {fill}"'.replace(' "', '"')


def mdefs(p):
    """Matières : alu brossé (vertical / horizontal), anodisé graphite, cuir, grille perforée, touches."""
    return (lg(p + "al", [(0, "#f3f5f8"), (.16, "#bcc1c9"), (.42, "#6a6f78"), (.6, "#a9aeb6"), (.8, "#e6e9ee"), (1, "#767b84")])
            + lg(p + "ah", [(0, "#6f747d"), (.2, "#e9ecf0"), (.45, "#9ba0a8"), (.7, "#5c6169"), (.9, "#c9cdd4"), (1, "#7d828a")], 0, 0, 1, 0)
            + lg(p + "an", [(0, "#4a5060"), (.3, "#262a35"), (.7, "#13151c"), (1, "#0a0b10")], 0, 0, 1, 1)
            + lg(p + "lt", [(0, "#34343c"), (.5, "#18181d"), (1, "#08080a")])
            + f'<pattern id="{p}pf" width="2" height="2" patternUnits="userSpaceOnUse"><rect width="2" height="2" fill="#0b0c10"/>'
              f'<circle cx="1" cy="1" r=".55" fill="#3a3f4a"/></pattern>')


def rgb_grad(i, x0, x1, extra=""):
    """Ruban arc-en-ciel répétable (userSpaceOnUse + repeat) pour un défilement sans couture."""
    cols = RGB + [RGB[0]]
    s = "".join(f'<stop offset="{k / (len(cols) - 1):.3f}" stop-color="{c}"/>' for k, c in enumerate(cols))
    return f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0" spreadMethod="repeat" {extra}>{s}</linearGradient>'


# ── Touches de clavier ──────────────────────────────────────────────────────
GLYPH = {
    "play": ("M-1.8 -5.4L2.6 -3L-1.8 -.6Z", None),
    "pause": ("M-2.2 -5.4h1.5v4.8h-1.5ZM.7 -5.4h1.5v4.8H.7Z", None),
    "note": ("M-.4 -6.2L2.4 -5.4V-4.4L.6 -4.9V-1.4A1.4 1.2 0 1 1 -.4 -2.4Z", None),
    "wave": (None, "M-3 -3Q-2.2 -5.6 -1.5 -3T0 -3T1.5 -3T3 -3"),
    "power": (None, "M-1.6 -5.2A2.6 2.6 0 1 0 1.6 -5.2M0 -6.4V-3.6"),
    "rec": ("M0 -5.6A2.4 2.4 0 1 1 0 -.8A2.4 2.4 0 1 1 0 -5.6Z", None),
}


def kdefs(p):
    return (lg(p + "ks", [(0, "#30353f"), (.55, "#1a1d24"), (1, "#0d0f13")])
            + lg(p + "kt", [(0, "#454b57"), (.5, "#2c3039"), (1, "#23262e")])
            + f'<g id="{p}k"><path d="M-9 -10.5H9Q10.2 -10.5 10.4 -9.2L11 6.6Q11 9 8.6 9H-8.6Q-11 9 -11 6.6L-10.4 -9.2Q-10.2 -10.5 -9 -10.5Z" fill="url(#{p}ks)" stroke="{OL}" stroke-width=".7"/>'
              f'<rect x="-7.6" y="-9.6" width="15.2" height="12.6" rx="2.6" fill="url(#{p}kt)"/>'
              f'<path d="M-6.2 -9.1H6.2" stroke="#fff" stroke-width=".5" opacity=".4"/><path d="M-10.6 6.8Q-10.2 8.4 -8.2 8.5H8.2Q10.2 8.4 10.6 6.8" fill="none" stroke="#000" stroke-width=".8" opacity=".5"/></g>')


def glyph(name, col, glow=True):
    fd, sd = GLYPH[name]
    g = ""
    if fd:
        g += (f'<path d="{fd}" fill="{col}" opacity=".55" transform="scale(1.35)" style="filter:blur(.8px)"/>' if glow else "") + f'<path d="{fd}" fill="{col}"/>'
        g += f'<path d="{fd}" fill="#fff" opacity=".55" transform="translate(0 -3) scale(.55) translate(0 3)"/>'
    if sd:
        g += (f'<path d="{sd}" fill="none" stroke="{col}" stroke-width="2.4" opacity=".45"/>' if glow else "") + f'<path d="{sd}" fill="none" stroke="{col}" stroke-width="1.1"/>'
        g += f'<path d="{sd}" fill="none" stroke="#fff" stroke-width=".4" opacity=".8"/>'
    return g


def keycap(p, col, gname, glow_op=.55):
    """Touche complète (autour de 0,0) : halo de rétroéclairage, jupe, dessus creusé, symbole qui transparaît, liseré coloré."""
    return (f'<ellipse cx="0" cy="3" rx="14" ry="10" fill="{col}" opacity="{glow_op}" filter="url(#{p}kb)"/>'
            f'<use href="#{p}k"/>' + glyph(gname, col)
            + f'<path d="M-10.2 7.4Q-9.4 8.4 -8 8.5H8Q9.4 8.4 10.2 7.4" fill="none" stroke="{col}" stroke-width=".9" opacity=".85"/>')


# ── Casque à micro perche ───────────────────────────────────────────────────
def rgb_ring(cx, cy, rx, ry, p, dur=6, phase=0, sw=1.7):
    """Anneau RGB : trois couleurs qui se relaient (opacité seulement) + glow statique."""
    g = ""
    for k, col in enumerate((CY, MG, AM)):
        d = phase - k * dur / 3
        g += (f'<g style="opacity:0;animation:rc {dur}s linear {d:.2f}s infinite">'
              f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{rx}" ry="{ry}" fill="none" stroke="{col}" stroke-width="{sw * 2.6:.1f}" opacity=".55" filter="url(#{p}b1)"/>'
              f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{rx}" ry="{ry}" fill="none" stroke="{col}" stroke-width="{sw}"/></g>')
    g += f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{rx}" ry="{ry}" fill="none" stroke="#fff" stroke-width=".35" opacity=".7"/>'
    return g


RC_KF = "@keyframes rc{0%{opacity:0}8%,33%{opacity:1}45%,100%{opacity:0}}"


def cup(cx, cy, p, side, ring=True, phase=0, lite=False):
    """Écouteur fermé : coussin en cuir, coque anodisée, anneau RGB, plaque alu ajourée, pastille centrale."""
    g = f'<ellipse cx="{f(cx - side * 7.5)}" cy="{cy}" rx="6" ry="17" fill="url(#{p}lt)" stroke="{OL}" stroke-width=".7"/>'
    g += "" if lite else "".join(path(f"M{f(cx - side * (6.5 + k * 1.6))} {cy - 13 + k}Q{f(cx - side * (8 + k * 1.6))} {cy} {f(cx - side * (6.5 + k * 1.6))} {cy + 13 - k}", stroke="#3e3e48", w=.5)
                 for k in range(3))
    g += f'<ellipse cx="{f(cx)}" cy="{cy}" rx="11.2" ry="18.6" fill="url(#{p}an)" stroke="{OL}" stroke-width=".9"/>'
    g += path(f"M{f(cx - 8)} {cy - 13}A11 18 0 0 1 {f(cx + 4)} {cy - 17.6}", stroke="#8b93a5", w=.7, extra='opacity=".8"')
    if ring:
        g += rgb_ring(cx, cy, 9.3, 16.4, p, 6, phase)
    g += f'<ellipse cx="{f(cx)}" cy="{cy}" rx="7.2" ry="13.4" fill="{"#111319" if lite else f"url(#{p}pf)"}" stroke="#000" stroke-width=".5"/>'
    g += "" if lite else f'<ellipse cx="{f(cx)}" cy="{cy}" rx="7.2" ry="13.4" fill="url(#{p}an)" opacity=".4"/>'
    g += f'<path d="M{f(cx)} {cy - 5}l3.6 2.1v4.2L{f(cx)} {cy + 3.4}l-3.6 -2.1v-4.2Z" fill="url(#{p}al)" stroke="{OL}" stroke-width=".5"/>'
    g += f'<circle cx="{f(cx)}" cy="{cy - .8}" r=".9" fill="{CY}"/>'
    g += path(f"M{f(cx - 5)} {cy - 9}Q{f(cx - 6.6)} {cy - 2} {f(cx - 5.4)} {cy + 5}", stroke="#fff", w=.6, extra='opacity=".45"')
    return g


def headset(p, ring=True, glint=True, boom=True, lite=False):
    # bandeau : cuir matelassé surpiqué dessous, arceau alu brossé dessus, plaque centrale
    g = path(band(50, 52, 50, 54.6, 202, 338), f"url(#{p}lt)", OL, .8)
    g += path(arc(50, 52, 52.3, 208, 332), stroke="#5a5a66", w=.4, extra='stroke-dasharray="1.2 1"')
    for a in ([] if lite else range(222, 330, 18)):
        x0, y0 = ap(50, 52, 50.4, a)
        x1, y1 = ap(50, 52, 54.2, a)
        g += path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#000", w=.5, extra='opacity=".6"')
    bp = band(50, 52, 54.6, 60.4, 198, 342)
    g += path(bp, f"url(#{p}al)", OL, .9)
    g += f'<clipPath id="{p}bc"><path d="{bp}"/></clipPath><g clip-path="url(#{p}bc)">'
    g += "".join(path(arc(50, 52, 55 + k * .55, 198, 342), stroke="#fff" if k % 2 else "#222", w=.22, extra=f'opacity="{.12 + .1 * (k % 3)}"') for k in range(3 if lite else 10))
    if glint:
        g += (f'<g {st("gl", 6, 0, "50px 52px")}>'
              f'<ellipse cx="50" cy="-6.5" rx="7" ry="6" fill="#fff" opacity=".9" filter="url(#{p}b1)"/></g>')
    g += "</g>" + path(arc(50, 52, 60, 212, 328), stroke="#fff", w=.6, extra='opacity=".75"')
    # plaque centrale anodisée avec fente lumineuse
    g += f'<rect x="41" y="-11" width="18" height="6.4" rx="3.2" fill="url(#{p}an)" stroke="{OL}" stroke-width=".7"/>'
    g += path("M42.6 -10.3H57.4", stroke="#9aa2b3", w=.4, extra='opacity=".8"')
    g += (f'<g {st("sl", 3.2)}><rect x="44" y="-8.6" width="12" height="1.6" rx=".8" fill="{CY}"/>'
          f'<rect x="43" y="-9.6" width="14" height="3.6" rx="1.8" fill="{CY}" opacity=".5" filter="url(#{p}b1)"/></g>')
    for side, a in ((-1, 199), (1, 341)):
        x, y = ap(50, 52, 57.5, a)
        cx = 50 + side * 56
        g += f'<rect x="{f(x - 1.9)}" y="{f(y - 1)}" width="3.8" height="{f(38 - y)}" rx="1" fill="url(#{p}ah)" stroke="{OL}" stroke-width=".6"/>'
        g += "".join(path(f"M{f(x - 1.3)} {f(y + 3 + k * 2.2)}h2.6", stroke="#363a44", w=.45) for k in range(0 if lite else 4))
        yoke = f"M{f(cx - 13)} 56Q{f(cx - 13)} 38 {f(cx)} 38Q{f(cx + 13)} 38 {f(cx + 13)} 56"
        g += path(yoke, stroke=OL, w=3.6) + path(yoke, stroke=f"url(#{p}ah)", w=2.1)
        g += "".join(f'<circle cx="{f(cx + s * 13)}" cy="57" r="1.5" fill="url(#{p}al)" stroke="{OL}" stroke-width=".4"/>' for s in (-1, 1))
        if boom and side == -1:
            # perche flexible gainée qui part sous l'écouteur gauche vers la bouche, capsule mousse et LED « en direct »
            bm = f"M{f(cx + 1)} 76C{f(cx - 2)} 92 {f(cx + 4)} 104 {f(cx + 18)} 107"
            g += path(bm, stroke=OL, w=3.6) + path(bm, stroke="#262a33", w=2.4) + path(bm, stroke="#8890a0", w=.5, extra='opacity=".7" transform="translate(-.5 -.5)"')
            g += f'<g transform="translate({f(cx + 21)} 106.2) rotate(-14)">'
            g += f'<rect x="-4" y="-3.6" width="11" height="7.2" rx="3.6" fill="#15171d" stroke="{OL}" stroke-width=".7"/>'
            g += "".join(f'<circle cx="{f(-1.6 + i * 1.6)}" cy="{f(-1.8 + j * 1.8)}" r=".42" fill="#3d424e"/>' for i in range(5) for j in range(3))
            g += path("M-2.6 -2.6H5", stroke="#fff", w=.5, extra='opacity=".35"') + "</g>"
            g += (f'<g {st("lv", 1.6)}><circle cx="{f(cx + 15.6)}" cy="106.6" r="1.3" fill="#ff3b5c"/>'
                  f'<circle cx="{f(cx + 15.6)}" cy="106.6" r="3.4" fill="#ff3b5c" opacity=".55" filter="url(#{p}b1)"/></g>')
        g += cup(cx, 62, p, side, ring, 0 if side < 0 else 1, lite)
    return g


HKF = ("@keyframes gl{0%{transform:rotate(-74deg);opacity:0}8%{opacity:1}42%{transform:rotate(74deg);opacity:0}100%{transform:rotate(74deg);opacity:0}}"
       "@keyframes sl{0%,100%{opacity:.45}50%{opacity:1}}@keyframes lv{0%,55%{opacity:1}70%,90%{opacity:.25}}" + RC_KF)


def frame():
    p = "fh"
    g = "<defs>" + mdefs(p) + blur(p + "b1", 1.4) + "</defs>" + style(HKF)
    g += headset(p)
    return g


# ── Cadre de profil ─────────────────────────────────────────────────────────
def rail():
    """Rail anodisé pleine largeur + ruban LED arc-en-ciel qui défile + halo qui retombe sur la carte."""
    p = "rl"
    g = ("<defs>" + rgb_grad(p + "g", 0, 200) + lg(p + "an", [(0, "#4a5060"), (.35, "#262a35"), (.75, "#14161d"), (1, "#0a0b10")])
         + lg(p + "f", [(0, ("#fff", .5)), (.35, ("#fff", .14)), (1, ("#fff", 0))])
         + f'<mask id="{p}m"><rect y="15" width="400" height="60" fill="url(#{p}f)"/></mask>' + blur(p + "b", 1.6) + "</defs>"
         + style("@keyframes fl{to{transform:translateX(200px)}}"))
    g += f'<rect x="0" y="1" width="400" height="14" fill="url(#{p}an)"/>'
    g += "".join(path(f"M0 {f(2.5 + k * 1.5)}H400", stroke="#fff" if k % 2 else "#000", w=.25, extra=f'opacity="{.06 + .05 * (k % 3)}"') for k in range(8))
    g += path("M0 1.4H400", stroke="#9aa2b3", w=.6, extra='opacity=".7"') + path("M0 14.6H400", stroke=OL, w=1.2)
    flow = f'<g {st("fl", 7, 0, None, "linear")}><rect x="-200" y="15" width="600" height="60" fill="url(#{p}g)"/></g>'
    g += f'<g mask="url(#{p}m)" opacity=".55">{flow}</g>'
    g += f'<g {st("fl", 7, 0, None, "linear")}><rect x="-200" y="14.8" width="600" height="2.4" fill="url(#{p}g)"/><rect x="-200" y="13.5" width="600" height="6" fill="url(#{p}g)" opacity=".6" filter="url(#{p}b)"/></g>'
    g += '<rect x="0" y="15.2" width="400" height=".7" fill="#fff" opacity=".55"/>'
    return g, "0 0 400 104"


def tube(pts, w=3.4):
    d = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts)
    return path(d, stroke=OL, w=w + 1.4) + path(d, stroke="#1d2027", w=w) + path(d, stroke="#7a8292", w=w * .22, extra='opacity=".8" transform="translate(0 -.9)"')


def joint(x, y, p, r=3.4):
    return (f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="url(#{p}al)" stroke="{OL}" stroke-width=".6"/>'
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r * .45)}" fill="#1a1b21"/>'
            + path(f"M{f(x - r * .7)} {f(y - r * .5)}A{r} {r} 0 0 1 {f(x + r * .5)} {f(y - r * .8)}", stroke="#fff", w=.5, extra='opacity=".7"'))


def spring(x0, y0, x1, y1, n=9, a=1.6):
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * a, dx / L * a
    pts = "".join(f"L{f(x0 + dx * k / n + (nx if k % 2 else -nx))} {f(y0 + dy * k / n + (ny if k % 2 else -ny))}" for k in range(1, n))
    return path(f"M{f(x0)} {f(y0)}{pts}L{f(x1)} {f(y1)}", stroke="#b8bec9", w=.55, extra='opacity=".85"')


def mic_defs(p):
    return lg(p + "mb", [(0, "#07080a"), (.25, "#3c404a"), (.5, "#1b1d23"), (.85, "#0b0c10"), (1, "#282b33")], 0, 0, 1, 0)


def broadcast_mic(cx, top, p, s=1, live=True):
    """Micro dynamique broadcast dans sa suspension élastique, grille alu vers le bas, bague LED « en direct »."""
    w = 8 * s
    gp = f"M{f(cx - w)} {f(top + 30 * s)}V{f(top + 42 * s)}A{f(w)} {f(w)} 0 0 0 {f(cx + w)} {f(top + 42 * s)}V{f(top + 30 * s)}Z"
    g = f'<clipPath id="{p}gc"><path d="{gp}"/></clipPath>'
    # suspension : anneau + cordons élastiques en X
    g += f'<ellipse cx="{f(cx)}" cy="{f(top + 16 * s)}" rx="{f(w + 7 * s)}" ry="{f(3.6 * s)}" fill="none" stroke="{OL}" stroke-width="{f(2.6 * s)}"/>'
    g += f'<ellipse cx="{f(cx)}" cy="{f(top + 16 * s)}" rx="{f(w + 7 * s)}" ry="{f(3.6 * s)}" fill="none" stroke="url(#{p}ah)" stroke-width="{f(1.4 * s)}"/>'
    for sx in (-1, 1):
        g += path(f"M{f(cx + sx * (w + 7 * s))} {f(top + 16 * s)}L{f(cx - sx * w * .6)} {f(top + 8 * s)}M{f(cx + sx * (w + 7 * s))} {f(top + 16 * s)}L{f(cx - sx * w * .6)} {f(top + 24 * s)}",
                  stroke=AM, w=.7 * s, extra='opacity=".85"')
    g += f'<rect x="{f(cx - w)}" y="{f(top)}" width="{f(2 * w)}" height="{f(32 * s)}" rx="{f(2.4 * s)}" fill="url(#{p}mb)" stroke="{OL}" stroke-width=".8"/>'
    g += path(f"M{f(cx - w * .5)} {f(top + 3 * s)}V{f(top + 27 * s)}", stroke="#fff", w=.8 * s, extra='opacity=".3"')
    g += "".join(path(f"M{f(cx - w)} {f(top + (6 + k * 4) * s)}h{f(2 * w)}", stroke="#000", w=.4 * s, extra='opacity=".5"') for k in range(5))
    if live:
        g += (f'<g {st("lv", 1.8)}><rect x="{f(cx - w - .4)}" y="{f(top + 27 * s)}" width="{f(2 * w + .8)}" height="{f(2 * s)}" fill="#ff3b5c"/>'
              f'<rect x="{f(cx - w - 2)}" y="{f(top + 25.6 * s)}" width="{f(2 * w + 4)}" height="{f(4.8 * s)}" fill="#ff3b5c" opacity=".5" filter="url(#{p}b1)"/></g>')
    g += f'<path d="{gp}" fill="#0e0f13" stroke="{OL}" stroke-width=".8"/>'
    mesh = "".join(f"M{f(cx - w + k * 1.5 * s)} {f(top + 29 * s)}l{f(9 * s)} {f(22 * s)}M{f(cx + w - k * 1.5 * s)} {f(top + 29 * s)}l{f(-9 * s)} {f(22 * s)}" for k in range(-6, 13))
    g += (f'<g clip-path="url(#{p}gc)">' + path(mesh, stroke="#8b93a3", w=.32 * s, extra='opacity=".8"')
          + f'<rect x="{f(cx - w)}" y="{f(top + 29 * s)}" width="{f(2 * w)}" height="{f(24 * s)}" fill="url(#{p}mb)" opacity=".5"/></g>')
    g += path(f"M{f(cx - w * .6)} {f(top + 33 * s)}Q{f(cx - w * .7)} {f(top + 42 * s)} {f(cx - w * .2)} {f(top + 47 * s)}", stroke="#fff", w=.6 * s, extra='opacity=".45"')
    g += f'<rect x="{f(cx - w - .5)}" y="{f(top + 29.2 * s)}" width="{f(2 * w + 1)}" height="{f(2.4 * s)}" rx=".8" fill="url(#{p}ah)" stroke="{OL}" stroke-width=".5"/>'
    return g


def coil(p0, p1, sag, n=64, turns=11, r=3.2, col="#22252d", hi="#9aa2b3"):
    """Câble spiralé (« coiled cable ») suspendu entre deux points : hélice autour d'une chaînette."""
    (x0, y0), (x1, y1) = p0, p1
    pts = []
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
        a = t * turns * 2 * math.pi
        pts.append((x + r * .55 * math.sin(a), y + r * math.cos(a)))
    return strokes(crm(pts, False), ((OL, 2.6, ""), (col, 1.7, ""), (hi, .45, 'opacity=".65" transform="translate(-.3 -.5)"')))


_ids = iter(range(1, 999))


def strokes(d, layers):
    """Même tracé dessiné plusieurs fois (contour, corps, reflet) : une seule copie des coordonnées, puis des <use>."""
    i = f"cp{next(_ids)}"
    return (f'<defs><path id="{i}" d="{d}" fill="none"/></defs>'
            + "".join(f'<use href="#{i}" stroke="{c}" stroke-width="{w}" {x}/>'.replace(" />", "/>") for c, w, x in layers))


def cluster():
    """Amas du haut : bras articulé + micro broadcast (gauche), câble spiralé, porte-clés en touches qui se balancent,
    casque suspendu à un crochet avec anneaux RGB (droite)."""
    p = "cl"
    kf = ("@keyframes sw{0%,100%{transform:rotate(-1.4deg)}50%{transform:rotate(1.4deg)}}"
          "@keyframes pd{0%,100%{transform:rotate(-7deg)}50%{transform:rotate(7deg)}}"
          "@keyframes lv{0%,55%{opacity:1}70%,90%{opacity:.25}}@keyframes sl{0%,100%{opacity:.5}50%{opacity:1}}"
          "@keyframes gl{0%{transform:rotate(-74deg);opacity:0}8%{opacity:1}42%{transform:rotate(74deg);opacity:0}100%{transform:rotate(74deg);opacity:0}}" + RC_KF)
    g = ("<defs>" + mdefs(p) + mic_defs(p) + kdefs(p) + blur(p + "b1", 1.3) + blur(p + "kb", 3) + blur(p + "b3", 3) + "</defs>" + style(kf))
    g += (f'<pattern id="{p}pm" width="1.7" height="1.7" patternUnits="userSpaceOnUse"><path d="M0 0L1.7 1.7M1.7 0L0 1.7" stroke="#aab2c2" stroke-width=".22"/></pattern>')
    # bras articulé à ressorts, fixé au rail par une pince
    g += f'<rect x="8" y="3" width="20" height="16" rx="2" fill="url(#{p}an)" stroke="{OL}" stroke-width=".8"/>' + path("M9 4H27", stroke="#9aa2b3", w=.5)
    g += f'<rect x="14" y="12" width="8" height="4" rx="1" fill="url(#{p}al)" stroke="{OL}" stroke-width=".5"/>'
    g += tube([(18, 16), (44, 60)], 3.8) + spring(21, 22, 41, 56, 8) + tube([(44, 60), (84, 24)], 3.4) + spring(47, 54, 80, 25, 8)
    # filtre anti-pop sur col de cygne (devant le micro)
    gn_ = "M44 60C66 76 92 82 106 76"
    g += path(gn_, stroke=OL, w=2.8) + path(gn_, stroke="#3a3f4b", w=1.8) + path(gn_, stroke="#9aa2b3", w=1, extra='stroke-dasharray=".8 1.2" opacity=".8"')
    g += f'<g {st("sw", 8, -2, "106px 76px")}>'
    g += f'<ellipse cx="121" cy="71" rx="13.5" ry="15.5" fill="#07080c" opacity=".55"/><ellipse cx="121" cy="71" rx="13.5" ry="15.5" fill="url(#{p}pm)" opacity=".75"/>'
    g += f'<ellipse cx="121" cy="71" rx="13.5" ry="15.5" fill="none" stroke="{OL}" stroke-width="3.2"/><ellipse cx="121" cy="71" rx="13.5" ry="15.5" fill="none" stroke="url(#{p}ah)" stroke-width="1.8"/>'
    g += path("M110.6 63A13.5 15.5 0 0 1 119 55.6", stroke="#fff", w=.8, extra='opacity=".8"') + path("M114 66Q117 60 123 60", stroke="#fff", w=1.6, extra='opacity=".12"') + "</g>"
    g += joint(18, 16, p, 4) + joint(44, 60, p, 3.8) + joint(84, 24, p, 3)
    g += f'<g {st("sw", 7, 0, "84px 24px")}>' + path("M84 24V30", stroke="#1d2027", w=2.8) + broadcast_mic(84, 32, p, 1.42) + "</g>"
    # câble spiralé entre le micro et le crochet du casque
    g += coil((98, 15), (206, 15), 24, 60, 14, 3, "#22252d")
    # porte-clés : touches suspendues par des chaînettes, qui se balancent (chacune son rythme)
    for x, ln, col, gn, dur, s in ((146, 30, AM, "play", 3.6, 1.2), (170, 46, CY, "note", 4.4, 1.32), (194, 24, MG, "wave", 3.9, 1.1)):
        ch = "".join(f'<ellipse cx="{x}" cy="{f(17 + k * 3.4)}" rx="1.1" ry="1.7" fill="none" stroke="url(#{p}al)" stroke-width=".8"/>' for k in range(int((ln - 6) / 3.4)))
        g += (f'<g {st("pd", dur, -dur * .3, f"{x}px 16px")}>{ch}'
              f'<circle cx="{x}" cy="{17 + ln - 6}" r="2.6" fill="none" stroke="url(#{p}al)" stroke-width="1.1"/>'
              f'<g transform="translate({x} {f(17 + ln + 9 * s)}) scale({s})">{keycap(p, col, gn)}</g></g>')
    # casque suspendu à un crochet du rail
    hx = 258
    hook = f"M{hx} 6V20Q{hx} 27 {hx - 6} 27"
    g += path(hook, stroke=OL, w=3.8) + path(hook, stroke=f"url(#{p}ah)", w=2.4)
    g += f'<g {st("sw", 6.5, -1, f"{hx}px 24px")}>'
    g += f'<g transform="translate({f(hx - 50 * .8)} {f(23 - 2 * .8)}) scale(.8)">{headset(p, True, True, False, True)}</g>'
    cab = f"M{hx - 45} 84C{hx - 50} 96 {hx - 34} 101 {hx - 18} 102"
    g += path(cab, stroke=OL, w=2.6) + path(cab, stroke="#262a33", w=1.6) + "</g>"
    return g, "0 0 330 104"


def side_cable(h):
    """Câble spiralé qui descend le long du bord droit en s'amenuisant (irrégulier)."""
    pts = []
    n = int(h / 4.6)
    for i in range(n + 1):
        y = i * 4.6
        a = y / 2.93
        r = 3.2 * (1 - .55 * y / h)
        pts.append((8 + 2.4 * math.sin(y / 31) + r * .6 * math.sin(a), y + r * .5 * math.cos(a)))
    m = lg("cf", [(0, ("#fff", 1)), (.55, ("#fff", .6)), (1, ("#fff", 0))])
    return (f"<defs>{m}<mask id='cm'><rect width='16' height='{h}' fill='url(#cf)'/></mask></defs><g mask='url(#cm)'>"
            + strokes(crm(pts, False), ((OL, 2.4, ""), ("#252830", 1.5, ""), ("#9aa2b3", .45, 'opacity=".6"'))) + "</g>")


def knob(cx, cy, r, p, ind=-40, anim="", acc=CY):
    """Molette usinée : flanc moleté, face à stries concentriques, index lumineux."""
    g = f'<ellipse cx="{f(cx + r * .1)}" cy="{f(cy + r * .22)}" rx="{f(r * 1.04)}" ry="{f(r * .98)}" fill="#000" opacity=".55" filter="url(#{p}b3)"/>'
    g += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="url(#{p}an)" stroke="{OL}" stroke-width=".8"/>'
    g += path("".join(f"M{f(ap(cx, cy, r * .86, a)[0])} {f(ap(cx, cy, r * .86, a)[1])}L{f(ap(cx, cy, r * .99, a)[0])} {f(ap(cx, cy, r * .99, a)[1])}" for a in range(0, 360, 8)),
              stroke="#8d939e", w=.45, extra='opacity=".65"')
    g += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .82)}" fill="url(#{p}al)" stroke="{OL}" stroke-width=".5"/>'
    g += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .72)}" fill="url(#{p}kf)"/>'
    g += "".join(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * k / 10)}" fill="none" stroke="{"#fff" if k % 2 else "#000"}" stroke-width=".25" opacity=".22"/>' for k in range(1, 7))
    g += path(f"M{f(cx - r * .55)} {f(cy - r * .45)}A{f(r * .72)} {f(r * .72)} 0 0 1 {f(cx + r * .3)} {f(cy - r * .66)}", stroke="#fff", w=r * .05, extra='opacity=".75"')
    (x0, y0), (x1, y1) = ap(cx, cy, r * .36, ind), ap(cx, cy, r * .64, ind)
    g += f'<g {anim}>' + path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=acc, w=r * .1) + path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=acc, w=r * .24, extra=f'opacity=".4" filter="url(#{p}b1)"') + "</g>"
    return g


def knob_defs(p):
    return rg(p + "kf", [(0, "#dfe2e7", 1), (.55, "#9aa0aa", 1), (.8, "#c7cbd2", 1), (1, "#7b818b", 1)], .42, .38, .62)


def macropad():
    """Accent bas droite : macropad alu, quatre touches RGB qui s'allument à tour de rôle et une molette."""
    p = "mp"
    kf = "@keyframes kp{0%,100%{opacity:.25}12%,30%{opacity:1}}"
    g = "<defs>" + mdefs(p) + kdefs(p) + knob_defs(p) + blur(p + "b1", 1) + blur(p + "b3", 2.4) + blur(p + "kb", 3) + "</defs>" + style(kf)
    g += '<g transform="rotate(-8 60 50)">'
    g += f'<rect x="14" y="20" width="92" height="58" rx="7" fill="#000" opacity=".55" filter="url(#{p}b3)" transform="translate(2 4)"/>'
    g += f'<rect x="12" y="18" width="92" height="58" rx="7" fill="url(#{p}an)" stroke="{OL}" stroke-width="1"/>'
    g += path("M19 18.6H97", stroke="#a6aebd", w=.6, extra='opacity=".8"') + f'<rect x="15" y="21" width="86" height="52" rx="5" fill="url(#{p}pf)" opacity=".5"/>'
    for i, (x, y, col, gn) in enumerate(((30, 36, CY, "play"), (52, 36, MG, "rec"), (30, 59, AM, "wave"), (52, 59, LI, "note"))):
        g += (f'<g transform="translate({x} {y}) scale(.92)"><g {st("kp", 4, i * 1, None, "ease-in-out")}><ellipse cx="0" cy="2" rx="13" ry="10" fill="{col}" opacity=".8" filter="url(#{p}kb)"/></g>'
              f'<use href="#{p}k"/>{glyph(gn, col)}</g>')
    g += knob(83, 47, 13, p, -50)
    g += "</g>"
    return g, "0 0 120 92"


# ── Effet : mise sous tension ───────────────────────────────────────────────
def scene():
    """Acte 1 : le bouton d'alimentation s'allume, le ruban LED court sur le haut. Acte 2 : les touches tombent une à une
    sur le clavier, une touche est frappée et une vague RGB (deux battements) traverse le clavier, des ondes sonores partent.
    Acte 3 : les touches s'envolent ; il ne reste qu'un petit voyant d'alimentation discret."""
    p = "sc"
    kf = ("@keyframes pin{0%{opacity:0;transform:scale(.3)}60%{opacity:1;transform:scale(1.12)}80%{transform:scale(.9)}100%{opacity:1;transform:scale(1)}}"
          "@keyframes ring{0%{opacity:0;transform:scale(.5)}8%{opacity:.95}100%{opacity:0;transform:scale(3.2)}}"
          "@keyframes line{0%{transform:scaleX(0)}100%{transform:scaleX(1)}}"
          "@keyframes head{0%{transform:translateX(0);opacity:0}10%,85%{opacity:1}100%{transform:translateX(-300px);opacity:0}}"
          "@keyframes drop{0%{opacity:0;transform:translateY(-22px)}60%{opacity:1;transform:translateY(2px)}80%{transform:translateY(-1px)}100%{opacity:1;transform:none}}"
          "@keyframes lift{0%{opacity:1;transform:none}100%{opacity:0;transform:translateY(-34px) rotate(var(--r,8deg))}}"
          "@keyframes wv{0%{opacity:0}12%{opacity:1}35%{opacity:.18}55%{opacity:1}80%,100%{opacity:.3}}"
          "@keyframes hit{0%,100%{transform:none}30%{transform:translateY(2.4px)}}"
          "@keyframes snd{0%{opacity:0;transform:scale(.4)}25%{opacity:.9}100%{opacity:0;transform:scale(1.6)}}"
          "@keyframes out{0%{opacity:1}100%{opacity:0}}@keyframes late{0%{opacity:0}100%{opacity:.26}}"
          "@keyframes fl{to{transform:translateX(150px)}}")
    d = ("<defs>" + mdefs(p) + kdefs(p) + rgb_grad(p + "g", 0, 150) + blur(p + "b1", 1.4) + blur(p + "b3", 3) + blur(p + "kb", 2.6)
         + lg(p + "pl", [(0, "#1d212a"), (.5, "#11141a"), (1, "#090a0e")])
         + rg(p + "hl", [(0, "#ffffff", .9), (.3, CY, .5), (1, CY, 0)])
         + "</defs>" + style(kf))
    g = ""
    # acte 1 : bouton d'alimentation (haut droite)
    bx, by = 258, 14
    g += f'<g style="animation:out .6s ease-in 4.2s both">'
    g += f'<g {st("ring", .9, .55, f"{bx}px {by}px", "ease-out", "1", "both")}><circle cx="{bx}" cy="{by}" r="8" fill="none" stroke="{CY}" stroke-width="1.6"/></g>'
    g += (f'<g {st("pin", .55, .05, f"{bx}px {by}px", "cubic-bezier(.3,1.4,.5,1)", "1", "both")}>'
          f'<circle cx="{bx}" cy="{by}" r="8.4" fill="url(#{p}an)" stroke="{OL}" stroke-width=".8"/><circle cx="{bx}" cy="{by}" r="6.6" fill="none" stroke="url(#{p}ah)" stroke-width=".9"/>'
          f'<circle cx="{bx}" cy="{by}" r="9" fill="{CY}" opacity=".35" filter="url(#{p}b3)"/>'
          f'<path d="M{bx - 2.4} {by - 2.6}A3.6 3.6 0 1 0 {bx + 2.4} {by - 2.6}M{bx} {by - 4.4}V{by - .6}" fill="none" stroke="{CY}" stroke-width="1.3"/></g>')
    # ruban LED qui court de droite à gauche sur le haut, puis reste allumé (défilement) jusqu'à l'acte 3
    g += (f'<g style="transform-origin:270px 0;{TB}animation:line .8s cubic-bezier(.6,0,.2,1) .55s both"><g {st("fl", 3, 0, None, "linear")}>'
          f'<rect x="-150" y="0" width="420" height="2.2" fill="url(#{p}g)"/><rect x="-150" y="-2" width="420" height="7" fill="url(#{p}g)" opacity=".5" filter="url(#{p}b1)"/></g></g>')
    g += (f'<g style="animation:head .8s cubic-bezier(.6,0,.2,1) .55s both"><circle cx="270" cy="1.2" r="2.2" fill="#fff"/>'
          f'<circle cx="270" cy="1.2" r="8" fill="url(#{p}hl)"/></g>')
    # acte 2 : plaque du clavier puis touches qui tombent rangée par rangée
    ox, oy, kw, kh = 140, 32, 21, 19
    cols, rows = 6, 4
    g += (f'<g style="opacity:0;animation:pin .5s ease-out .8s both;transform-origin:{ox + 63}px {oy + 38}px;{TB}">'
          f'<rect x="{ox - 6}" y="{oy - 8}" width="{cols * kw + 10}" height="{rows * kh + 12}" rx="7" fill="url(#{p}pl)" stroke="#2c313c" stroke-width="1"/>'
          + path(f"M{ox - 1} {oy - 7.4}H{ox + cols * kw - 1}", stroke="#a6aebd", w=.6, extra='opacity=".6"')
          + f'<rect x="{ox - 3}" y="{oy - 5}" width="{cols * kw + 4}" height="{rows * kh + 6}" rx="5" fill="url(#{p}pf)" opacity=".6"/></g>')
    names = list(GLYPH)
    hr, hc = 1, 2       # touche frappée
    for r in range(rows):
        for c in range(cols):
            x, y = ox + c * kw + kw / 2 - 2, oy + r * kh + kh / 2 - 2
            col = RGB[(c + r) % len(RGB)]
            t_in = .95 + r * .14 + c * .05
            dist = math.hypot(r - hr, c - hc)
            t_w = 1.95 + dist * .11
            t_out = 3.55 + c * .07 + (rows - r) * .04
            hit = f'{st("hit", .3, 1.85, None, "ease-out", "1")}' if (r, c) == (hr, hc) else ""
            gn = names[(r * 5 + c * 3) % len(names)] if (r * cols + c) % 3 == 0 else None
            key = f'<use href="#{p}k"/>'
            if gn:
                key += glyph(gn, col, False)
            wst = f'style="opacity:0;animation:wv 1.7s ease-in-out {t_w:.2f}s both"'
            glow = f'<g {wst}><ellipse cx="0" cy="2" rx="16" ry="12" fill="{col}" filter="url(#{p}kb)"/></g>'
            top = (f'<g {wst}><rect x="-7.6" y="-9.6" width="15.2" height="12.6" rx="2.6" fill="{col}" opacity=".6"/>'
                   f'<rect x="-5" y="-8" width="10" height="5" rx="2" fill="#fff" opacity=".35"/>'
                   f'<path d="M-10.2 7.4Q-9.4 8.4 -8 8.5H8Q9.4 8.4 10.2 7.4" fill="none" stroke="{col}" stroke-width="1.3"/></g>')
            rot = (-1) ** (r + c) * (6 + (r * 7 + c * 3) % 9)
            g += (f'<g transform="translate({f(x)} {f(y)}) scale(.86)"><g style="--r:{rot}deg;opacity:0;animation:drop .55s cubic-bezier(.3,.7,.4,1) {t_in:.2f}s both,'
                  f'lift .6s cubic-bezier(.5,0,.8,.4) {t_out:.2f}s forwards"><g {hit}>{glow}{key}{top}</g></g></g>')
    # onde de choc sous la touche frappée + ondes sonores qui partent vers la gauche
    hx, hy = ox + hc * kw + kw / 2 - 2, oy + hr * kh + kh / 2 - 2
    g += f'<g {st("ring", .8, 1.88, f"{f(hx)}px {f(hy)}px", "ease-out", "1", "both")}><ellipse cx="{f(hx)}" cy="{f(hy)}" rx="14" ry="10" fill="none" stroke="#fff" stroke-width="1.2"/></g>'
    for k, col in enumerate((CY, MG, AM)):
        g += (f'<g {st("snd", 1.4, 2.0 + k * .32, f"{ox - 4}px {oy + 38}px", "ease-out", "1", "both")}>'
              + path(arc(ox - 4, oy + 38, 16 + k * 3, 140, 220), stroke=col, w=4, extra=f'opacity=".4" filter="url(#{p}b1)"')
              + path(arc(ox - 4, oy + 38, 16 + k * 3, 140, 220), stroke=col, w=1.4) + "</g>")
    g += "</g>"
    # acte 3 : petit voyant d'alimentation, discret
    g += (f'<g style="animation:late 1s ease-out 4.7s both"><circle cx="{bx}" cy="{by}" r="5.5" fill="none" stroke="#c9cdd4" stroke-width=".9"/>'
          f'<path d="M{bx - 1.7} {by - 1.8}A2.5 2.5 0 1 0 {bx + 1.7} {by - 1.8}M{bx} {by - 3}V{by - .5}" fill="none" stroke="{CY}" stroke-width="1"/></g>')
    return d + g


# ── Carte de profil : studio de streamer, la nuit ───────────────────────────
def hexp(cx, cy, r):
    return "M" + "L".join(f"{f(cx + r * math.cos(math.radians(a)))} {f(cy + r * math.sin(math.radians(a)))}" for a in range(0, 360, 60)) + "Z"


def desk_scene():
    p = "ds"
    rnd_ = random.Random(7)
    kf = ("@keyframes ph{0%{transform:translateX(0)}100%{transform:translateX(150px)}}"
          "@keyframes lv{0%,55%{opacity:1}70%,90%{opacity:.3}}@keyframes br{0%,100%{opacity:.55}50%{opacity:1}}" + RC_KF)
    d = ("<defs>" + mdefs(p) + mic_defs(p) + knob_defs(p) + rgb_grad(p + "rg", 300, 520)
         + blur(p + "b1", 1.4) + blur(p + "b3", 3) + blur(p + "b6", 9) + blur(p + "b12", 22)
         + lg(p + "wall", [(0, "#0b0e16"), (1, "#06070b")])
         + lg(p + "hx", [(0, "#252a36"), (.5, "#161a23"), (1, "#0c0e14")])
         + rg(p + "vg", [(0, "#000", 0), (.6, "#000", .3), (1, "#000", .9)], .5, .25, .8)
         + lg(p + "cone", [(0, ("#fff2dc", .22)), (.7, ("#fff2dc", .04)), (1, ("#fff2dc", 0))])
         + lg(p + "scr", [(0, "#0f1420"), (1, "#070910")])
         + lg(p + "dk", [(0, "#221c17"), (.12, "#15110e"), (1, "#0a0807")])
         + lg(p + "fd", [(0, ("#0b0d12", 0)), (1, ("#0b0d12", 1))])
         + noise(p + "gr", .006, .3, 2, 7, (.6, .48, .38), (0, .14))
         + f'<g id="{p}h"><path d="{hexp(0, 0, 14.2)}"/><path d="M-7 -12.3H7" stroke="#4a5162" stroke-width=".8" opacity=".7"/></g>'
         + "</defs>" + style(kf))
    g = f'<rect width="800" height="240" fill="url(#{p}wall)"/>'
    # rétroéclairage derrière les panneaux acoustiques (cyan à gauche, magenta à droite, ambre au centre)
    g += f'<ellipse cx="240" cy="70" rx="120" ry="70" fill="{CY}" opacity=".45" filter="url(#{p}b12)"/>'
    g += f'<ellipse cx="600" cy="80" rx="130" ry="70" fill="{MG}" opacity=".42" filter="url(#{p}b12)"/>'
    g += f'<ellipse cx="430" cy="30" rx="90" ry="40" fill="{AM}" opacity=".12" filter="url(#{p}b12)"/>'
    # panneaux acoustiques hexagonaux (grappe irrégulière), la lumière passe entre eux
    hexes = ""
    for row in range(-1, 8):
        for col in range(-1, 33):
            cx = 120 + col * 25.5
            cy = row * 29.4 + (14.7 if col % 2 else 0)
            dx = (cx - 420) / 255
            dy = (cy - 60) / 110
            if dx * dx + dy * dy > 1 + rnd_.uniform(-.12, .12) or cy > 160:
                continue
            hexes += f'<use href="#{p}h" x="{f(cx)}" y="{f(cy)}"/>'
    g += f'<g stroke="#05060a" stroke-width="1.2" fill="url(#{p}hx)">{hexes}</g>'
    g += f'<rect width="800" height="186" fill="url(#{p}vg)"/>'
    # voyant « à l'antenne » (sans texte) au mur, au-dessus du micro
    g += f'<rect x="196" y="28" width="46" height="22" rx="4" fill="#160a0e" stroke="#3a1820" stroke-width="1"/>'
    g += (f'<g {st("br", 3)}><rect x="199" y="31" width="40" height="16" rx="2.5" fill="#ff3b5c" opacity=".25"/><rect x="190" y="22" width="58" height="34" rx="8" fill="#ff3b5c" opacity=".25" filter="url(#{p}b6)"/>'
          f'<circle cx="219" cy="39" r="2.6" fill="#ff6a80"/>' + path(arc(219, 39, 5.5, 200, 340) + arc(219, 39, 5.5, 20, 160) + arc(219, 39, 8.5, 210, 330) + arc(219, 39, 8.5, 30, 150), stroke="#ff8a9b", w=1.1) + "</g>")
    # barre lumineuse + cône
    g += f'<path d="M370 31H530L640 200H260Z" fill="url(#{p}cone)"/>'
    # écran large légèrement incurvé : session audio multipiste (clips colorés, tête de lecture qui avance)
    sx, sy, sw, sh = 318, 36, 264, 120
    g += f'<path d="M{sx} {sy}Q{sx + sw / 2} {sy - 5} {sx + sw} {sy}V{sy + sh}Q{sx + sw / 2} {sy + sh - 4} {sx} {sy + sh}Z" fill="#07080b" stroke="url(#{p}ah)" stroke-width="1.3"/>'
    g += f'<clipPath id="{p}sc"><path d="M{sx + 4} {sy + 4}Q{sx + sw / 2} {sy - 1} {sx + sw - 4} {sy + 4}V{sy + sh - 5}Q{sx + sw / 2} {sy + sh - 9} {sx + 4} {sy + sh - 5}Z"/></clipPath>'
    g += f'<g clip-path="url(#{p}sc)"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="url(#{p}scr)"/>'
    g += f'<rect x="{sx}" y="{sy}" width="44" height="{sh}" fill="#0c1018"/>'
    tracks = ((CY, [(52, 70), (130, 60)]), (MG, [(70, 90), (176, 50)]), (AM, [(52, 40), (100, 110)]), (LI, [(90, 64), (160, 70)]), ("#4f7dff", [(52, 150)]))
    for i, (col, clips) in enumerate(tracks):
        ty = sy + 12 + i * 20
        g += f'<rect x="{sx + 6}" y="{ty + 3}" width="30" height="3" rx="1.5" fill="#2a3242"/><circle cx="{sx + 39}" cy="{ty + 4.5}" r="1.6" fill="{col}"/>'
        g += path(f"M{sx + 44} {ty + 17}H{sx + sw}", stroke="#161c27", w=.6)
        for cx0, cw in clips:
            x0 = sx + cx0
            g += f'<rect x="{x0}" y="{ty}" width="{cw}" height="15" rx="2.5" fill="{col}" opacity=".22" stroke="{col}" stroke-width=".7" stroke-opacity=".8"/>'
            amp = [5.6 * (.25 + .75 * rnd_.random()) * (.35 + .65 * abs(math.sin(k * .16 + i * 2 + cx0))) + .4 for k in range(int((cw - 4) / 3))]
            top = [(x0 + 2 + k * 3, ty + 7.5 - a) for k, a in enumerate(amp)]
            bot = [(x, 2 * (ty + 7.5) - y) for x, y in reversed(top)]
            g += f'<path d="M{"L".join(f"{f(x)} {f(y)}" for x, y in top + bot)}Z" fill="{col}" opacity=".85"/>'
    g += (f'<g {st("ph", 9, 0, None, "linear")}><rect x="{sx + 92}" y="{sy}" width="1.4" height="{sh}" fill="#fff"/>'
          f'<path d="M{sx + 88.7} {sy + 4}h8l-4 4Z" fill="#fff"/><rect x="{sx + 89}" y="{sy}" width="8" height="{sh}" fill="#fff" opacity=".08"/></g>')
    g += f'<path d="M{sx} {sy}H{sx + 120}L{sx + 50} {sy + sh}H{sx}Z" fill="#fff" opacity=".03"/></g>'
    g += f'<rect x="{sx + sw / 2 - 72}" y="{sy - 9}" width="144" height="7" rx="3.5" fill="url(#{p}al)" stroke="{OL}" stroke-width=".7"/>'
    g += f'<rect x="{sx + sw / 2 - 66}" y="{sy - 2.6}" width="132" height="1.4" fill="#fff2dc"/><rect x="{sx + sw / 2 - 70}" y="{sy - 5}" width="140" height="6" fill="#fff2dc" opacity=".45" filter="url(#{p}b1)"/>'
    g += f'<rect x="442" y="{sy + sh - 4}" width="16" height="34" fill="url(#{p}ah)" stroke="{OL}" stroke-width=".7"/><path d="M414 188H486L480 183H420Z" fill="url(#{p}al)" stroke="{OL}" stroke-width=".6"/>'
    # bras articulé + micro broadcast devant l'écran, à gauche
    g += tube([(268, 0), (252, 52)], 4) + tube([(252, 52), (300, 70)], 3.4) + joint(252, 52, p, 4.2) + joint(300, 70, p, 3.2)
    g += spring(255, 6, 250, 48, 9) + spring(256, 56, 296, 68, 8)
    g += path("M300 70V78", stroke="#1d2027", w=2.8) + broadcast_mic(300, 80, p, 1.3)
    # support de casque + casque (anneaux RGB)
    g += f'<ellipse cx="660" cy="186" rx="24" ry="4.4" fill="url(#{p}al)" stroke="{OL}" stroke-width=".7"/><rect x="657" y="104" width="6" height="82" fill="url(#{p}ah)" stroke="{OL}" stroke-width=".5"/>'
    g += path("M644 104Q660 94 676 104", stroke=OL, w=4) + path("M644 104Q660 94 676 104", stroke=f"url(#{p}ah)", w=2.4)
    g += f'<g transform="translate({f(660 - 50 * .6)} {f(98 + 9 * .6)}) scale(.6)">{headset(p, True, False, False, True)}</g>'
    # interface audio (ambre/vert)
    g += f'<rect x="530" y="164" width="92" height="23" rx="2.5" fill="url(#{p}an)" stroke="{OL}" stroke-width=".8"/><rect x="530" y="164" width="92" height="7" fill="url(#{p}al)" opacity=".85"/>'
    g += f'<circle cx="548" cy="178" r="5.5" fill="url(#{p}al)" stroke="{OL}" stroke-width=".6"/><circle cx="566" cy="178" r="5.5" fill="url(#{p}al)" stroke="{OL}" stroke-width=".6"/>'
    g += "".join(f'<rect x="{580 + k * 4.4}" y="175" width="3.2" height="6" rx=".6" fill="{LI if k < 4 else (AM if k < 6 else "#ff3b5c")}" opacity="{.95 if k < 6 else .45}"/>' for k in range(7))
    # bureau en noyer sombre, liseré lumineux qui reflète le ruban LED
    g += f'<rect x="0" y="186" width="800" height="54" fill="url(#{p}dk)"/><rect x="0" y="186" width="800" height="54" filter="url(#{p}gr)"/>'
    g += f'<rect x="150" y="185.6" width="500" height="1.4" fill="url(#{p}rg)"/><rect x="150" y="183" width="500" height="10" fill="url(#{p}rg)" opacity=".35" filter="url(#{p}b3)"/>'
    # tapis de bureau + clavier RGB 65 % (touches colorées par colonne) + halo arc-en-ciel
    g += f'<rect x="250" y="190" width="350" height="48" rx="6" fill="#0e1015"/><rect x="254" y="194" width="342" height="40" rx="4" fill="none" stroke="#2a2d35" stroke-width=".7" stroke-dasharray="2 2"/>'
    g += f'<ellipse cx="410" cy="212" rx="110" ry="16" fill="url(#{p}rg)" opacity=".42" filter="url(#{p}b6)"/>'
    g += f'<rect x="318" y="196" width="184" height="30" rx="4" fill="url(#{p}an)" stroke="{OL}" stroke-width=".9"/>' + path("M322 196.6H498", stroke="#a6aebd", w=.6, extra='opacity=".8"')
    groups = {}
    for r in range(4):
        for c in range(15):
            x = 322 + c * 11.8 + (r % 2) * 2
            if x > 494:
                continue
            groups.setdefault(RGB[int((c + r * .5) / 2.6) % len(RGB)], []).append(f'<rect x="{f(x)}" y="{f(199 + r * 6.5)}" width="9.8" height="5.2" rx="1"/>')
    g += "".join(f'<g fill="#1a1d24" stroke="{col}" stroke-width=".6">{"".join(v)}</g>' for col, v in groups.items())
    g += f'<rect x="318" y="225.4" width="184" height="1.2" fill="url(#{p}rg)"/>'
    g += f'<ellipse cx="540" cy="212" rx="9" ry="13" fill="url(#{p}an)" stroke="{OL}" stroke-width=".7"/>' + path("M540 201V208", stroke=MG, w=1)
    g += f'<rect x="0" y="152" width="800" height="88" fill="url(#{p}fd)"/>'
    return d + g


def card_mat():
    """Bas de la carte : tissu de tapis de bureau (tissage fin) sur graphite."""
    p = "cm"
    return (f"<defs>{noise(p + 'n', .9, .9, 1, 3, (.85, .88, .95), (0, .06))}{lg(p + 'g', [(0, '#10131a'), (1, '#07080c')])}"
            f"<pattern id='{p}w' width='4' height='4' patternUnits='userSpaceOnUse'><path d='M0 1H4M1 0V4' stroke='#fff' stroke-width='.35' opacity='.035'/></pattern></defs>"
            f"<rect width='400' height='400' fill='url(#{p}g)'/><rect width='400' height='400' fill='url(#{p}w)'/><rect width='400' height='400' filter='url(#{p}n)'/>")


def corner_keys():
    """Coin : câble spiralé avec connecteur aviation alu, et une touche ambre « lecture » posée."""
    p = "cj"
    g = "<defs>" + mdefs(p) + kdefs(p) + blur(p + "b2", 2.4) + blur(p + "kb", 3) + "</defs>"
    g += coil((170, 52), (64, 112), -14, 50, 12, 4.2, "#22252d")
    g += '<g transform="translate(64 112) rotate(150)">'
    g += f'<rect x="-2" y="-5" width="16" height="10" rx="2.4" fill="url(#{p}al)" stroke="{OL}" stroke-width=".7"/>'
    g += "".join(path(f"M{x} -4.6V4.6", stroke="#3a3e48", w=.6) for x in (2, 4, 6, 8, 10))
    g += f'<rect x="14" y="-3.4" width="9" height="6.8" rx="1" fill="url(#{p}an)" stroke="{OL}" stroke-width=".6"/><rect x="23" y="-2" width="6" height="4" rx="1" fill="url(#{p}al)" stroke="{OL}" stroke-width=".5"/>'
    g += path("M0 -4H12", stroke="#fff", w=.6, extra='opacity=".7"') + "</g>"
    g += f'<ellipse cx="118" cy="104" rx="16" ry="5" fill="#000" opacity=".5" filter="url(#{p}b2)"/>'
    g += f'<g transform="translate(116 94) rotate(-12) scale(1.35)">{keycap(p, AM, "play", .7)}</g>'
    return g, "0 0 170 130"


def cursor_():
    """Micro « stylo » incliné : grille alu en pointe (point chaud 2,2), bague RGB, corps alu clair, LED rouge."""
    p = "uc"
    d = ("<defs>" + lg(p + "a", [(0, "#ffffff"), (.45, "#d3d8df"), (.8, "#8a909b"), (1, "#b5bac2")], 0, 0, 1, 1)
         + lg(p + "b", [(0, "#eef1f5"), (.45, "#a7adb7"), (1, "#5d636e")], 0, 1, 1, 0)
         + lg(p + "r", [(0, CY), (.5, MG), (1, AM)], 0, 1, 1, 0) + "</defs>")
    head = "M2 2L14.6 5.2Q17.8 10.6 14 14Q10.6 17.8 5.2 14.6Z"
    body = "M14.1 19.7L19.7 14.1L26 20.4A3.7 3.7 0 0 1 20.4 26Z"
    g = path(body, "#000", extra='opacity=".45" transform="translate(1 1.3)"') + path(head, "#000", extra='opacity=".45" transform="translate(1 1.3)"')
    g += path(body, f"url(#{p}b)", OL, 1.2)
    g += path("M18.2 16.6L24.6 23", stroke="#fff", w=.8, extra='opacity=".8"')
    g += path("M12.4 18.4L18.4 12.4L20.4 14.4L14.4 20.4Z", f"url(#{p}r)", OL, .8)
    g += path(head, f"url(#{p}a)", OL, 1.2)
    g += path("M5 5.4L13.6 7.6M5.6 8.4L14.6 10.6M7 11.4L13.2 13M4.8 5.8L6.6 12.6M7.6 5.6L9.6 14M10.6 6.6L11.8 14.6", stroke="#3d434e", w=.55, extra='opacity=".8"')
    g += path("M3.4 3.2L12.6 5.6", stroke="#fff", w=.9)
    g += '<circle cx="22.4" cy="22.4" r="1.1" fill="#ff3b5c" stroke="#5a0d1c" stroke-width=".4"/>'
    return f"<g>{d}{g}</g>"


def trail_key(col, gname):
    """Petite touche rétroéclairée (vue de face) : la traînée en sème derrière le curseur, couleur par couleur."""
    p = "t"
    g = ("<defs>" + lg(p + "ks", [(0, "#343a46"), (.55, "#1b1e25"), (1, "#0d0f13")]) + lg(p + "kt", [(0, "#4a505d"), (1, "#262a33")])
         + '<filter id="tb" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="2.2"/></filter></defs>')
    g += f'<ellipse cx="0" cy="2" rx="10" ry="8" fill="{col}" opacity=".8" filter="url(#tb)"/>'
    g += f'<path d="M-6.4 -7.6H6.4Q7.4 -7.6 7.6 -6.6L8 4.8Q8 6.6 6.2 6.6H-6.2Q-8 6.6 -8 4.8L-7.6 -6.6Q-7.4 -7.6 -6.4 -7.6Z" fill="url(#{p}ks)" stroke="#05060a" stroke-width=".6"/>'
    g += '<rect x="-5.5" y="-7" width="11" height="9.2" rx="2" fill="url(#tkt)"/>'
    fd, sd = GLYPH[gname]
    tr = 'transform="translate(0 .8) scale(.75)"'
    if fd:
        g += f'<path d="{fd}" fill="{col}" {tr}/>'
    if sd:
        g += f'<path d="{sd}" fill="none" stroke="{col}" stroke-width="1.3" {tr}/>'
    g += f'<path d="M-7.4 5.4Q-6.8 6.2 -5.8 6.3H5.8Q6.8 6.2 7.4 5.4" fill="none" stroke="{col}" stroke-width=".9"/>'
    g += '<path d="M-4.6 -6.6H4.6" stroke="#fff" stroke-width=".5" opacity=".45"/>'
    return sprite(g)


# Pseudo : blanc froid, halo qui passe du cyan au magenta puis à l'ambre (vague RGB lente)
_SH = "0 1px 0 #0008,0 0 6px {c}aa,0 0 14px {c}55"
NAME_CSS = name_css("uq-rgb", "#f4f7ff", _SH.format(c=CY),
                    "0%,100%{text-shadow:" + _SH.format(c=CY) + "}33%{text-shadow:" + _SH.format(c=MG) + "}66%{text-shadow:" + _SH.format(c=AM) + "}")


def build():
    ds = desk_scene()
    rl, cl, mp, cj = rail(), cluster(), macropad(), corner_keys()
    glint = (f"linear-gradient(100deg,#0000 40%,{CY}10 46%,{MG}16 50%,{AM}10 54%,#0000 60%) 0 0/100% 100% no-repeat;"
             "left:-100%;right:-100%;transform:translateX(-35%)")
    css = [
        frame_css("uq-casque", frame(), glow="#36e6ff33"),
        pframe2("uq-setup", [(rl[0], rl[1], "center", "100%"), (cl[0], cl[1], "center", "99.9%")], 104, 6,
                sides=[(side_cable(220), "0 0 16 220", "right", 16, 220, 92)], bot=(*mp, 104, 80), glow="#36e6ff22"),
        pfx_css("uq-allume", scene()),
        f":root{{--uq-sc:{scene_svg(ds)}}}",
        pcard_css("uq-bureau", "var(--uq-sc)", svg(card_mat(), "0 0 400 400", "preserveAspectRatio='none'"), "#0b0d12",
                  corner=svg(cj[0], cj[1]), corner_size="124px auto", glint=glint,
                  glint_kf="@keyframes pcduq{0%,55%{transform:translateX(-35%)}100%{transform:translateX(35%)}}", glint_run="pcduq 12s ease-in-out infinite"),
        '.banner.bn-uq-bureau{background:var(--uq-sc) center/cover no-repeat}',
        NAME_CSS,
    ]
    keys = [trail_key(CY, "play"), trail_key(MG, "note"), trail_key(AM, "wave"), trail_key(LI, "pause"), trail_key("#4f7dff", "rec")]
    return {
        "css": "\n".join(css),
        "curs": {"uq-micro": [cursor_(), 2, 2]},
        "trails": {"uq-touches": {"sprites": keys, "size": [20, 28], "vx": [-.35, .35], "vy": [-.9, -.3],
                                  "life": [520, 820], "seq": True, "blend": "source-over", "alpha": 1, "shrink": .25}},
        "labels": {"frame": [["uq-casque", "Casque de streamer RGB"]], "pframe": [["uq-setup", "Setup suspendu"]], "effect": [["uq-allume", "Mise sous tension"]],
                   "pcard": [["uq-bureau", "Studio de nuit"]], "banner": [["uq-bureau", "Bureau de nuit"]], "name": [["uq-rgb", "Vague RGB"]],
                   "cur": [["uq-micro", "Micro stylo"]], "trail": [["uq-touches", "Touches rétroéclairées"]]},
        "packs": {"uhq": ["UHQ Setup", "Le setup de streamer haut de gamme : casque à micro, bras articulé, touches rétroéclairées et lumière RGB qui circule."]},
        "hero": {"uhq": ["bn-uq-bureau", "Nouveau"]},
        "en": {"Casque de streamer RGB": "RGB streamer headset", "Setup suspendu": "Hanging setup", "Mise sous tension": "Power on",
               "Studio de nuit": "Studio at night", "Bureau de nuit": "Desk at night", "Vague RGB": "RGB wave", "Micro stylo": "Pen mic",
               "Touches rétroéclairées": "Backlit keys", "Nouveau": "New", "UHQ Setup": "UHQ Setup",
               "Le setup de streamer haut de gamme : casque à micro, bras articulé, touches rétroéclairées et lumière RGB qui circule.":
                   "The high-end streamer setup: mic headset, boom arm, backlit keys and flowing RGB light."},
    }


if __name__ == "__main__":
    write("uhq", "pack_uhq.py", build())
