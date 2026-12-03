"""Pack « Rétrofuturisme » (v4, valeurs rf-…) : le futur vu depuis les années 70–80. Ordinateurs centraux, écrans cathodiques
à phosphore vert (lignes de balayage, verre bombé), cadrans à aiguille, interrupteurs à levier, bandes magnétiques, ruban
perforé, métal peint crème et orange brûlé, bakélite, rivets. Effet = terminal qui s'allume (point → ligne → image), texte qui
défile, radar, extinction douce. Créations originales. Écrit packs/retro-future.js.
Lancer : .venv/Scripts/python.exe tools/pack_retro_future.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4kit_a import (blur, crm, f, frame_css, lg, name_css, noise, path, pcard_css, pfx_css, pframe2, rg, scene_svg,  # noqa: E402
                     sprite, style, svg, write)

OL = "#16100b"
CREAM, CREAM_D, ORA, BAKE, PHOS, AMB, RLAMP = "#e8dcc0", "#a8996f", "#c8561e", "#2a1c14", "#7dff9a", "#ffb000", "#ff4a2a"
TB = "transform-box:view-box;"
MONO = "Consolas,Courier New,monospace"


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
    return (lg(p + "cr", [(0, "#fbf3df"), (.35, CREAM), (.8, "#c9b98f"), (1, "#8f7f58")])
            + lg(p + "or", [(0, "#ec8a4a"), (.45, ORA), (1, "#6a2508")])
            + lg(p + "bk", [(0, "#5a4030"), (.3, "#33231a"), (1, "#120c08")], 0, 0, 1, 1)
            + lg(p + "ch", [(0, "#ffffff"), (.3, "#c4c8c6"), (.6, "#5e6462"), (1, "#b9bdbb")], 0, 0, 1, 0)
            + rg(p + "lamp", [(0, "#fff3c0", 1), (.4, AMB, 1), (1, "#5a2a00", 1)], .4, .35, .6)
            + rg(p + "scr", [(0, "#123a22", 1), (.75, "#06180d", 1), (1, "#020804", 1)], .5, .45, .62)
            + rg(p + "dial", [(0, "#fff8e4", 1), (.8, "#eadcb6", 1), (1, "#b9a77c", 1)], .45, .4, .6)
            + f'<pattern id="{p}sl" width="4" height="2.2" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".35"/></pattern>')


def rivets(pts, p, r=.9):
    return "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="url(#{p}ch)" stroke="{OL}" stroke-width=".3"/>' for x, y in pts)


def gauge(cx, cy, r, p, a0=-150, a1=-30, needle=-70, anim="", amber=False):
    """Cadran à aiguille (lunette en bakélite, fond crème ou ambré, graduations, aiguille orange)."""
    g = f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="url(#{p}bk)" stroke="{OL}" stroke-width=".7"/>'
    g += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .8)}" fill="{"url(#" + p + "amb)" if amber else "url(#" + p + "dial)"}" stroke="#000" stroke-width=".4"/>'
    for i, a in enumerate(range(a0, a1 + 1, (a1 - a0) // 10)):
        (x0, y0), (x1, y1) = ap(cx, cy, r * (.56 if i % 5 == 0 else .64), a), ap(cx, cy, r * .74, a)
        g += path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=RLAMP if i > 8 else "#2a1c14", w=r * (.07 if i % 5 == 0 else .04))
    (x1, y1) = ap(cx, cy, r * .7, needle)
    g += f'<g style="transform-origin:{f(cx)}px {f(cy)}px;{TB}{anim}">' + path(f"M{f(cx)} {f(cy)}L{f(x1)} {f(y1)}", stroke=ORA, w=r * .08) + "</g>"
    g += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .12)}" fill="#1a120c"/>'
    g += path(f"M{f(cx - r * .62)} {f(cy - r * .3)}A{f(r * .7)} {f(r * .7)} 0 0 1 {f(cx + r * .1)} {f(cy - r * .68)}", stroke="#fff", w=r * .08, extra='opacity=".55"')
    return g


def toggle(x, y, p, up=True, s=1):
    g = f'<rect x="{f(x - 2.6 * s)}" y="{f(y - 2.6 * s)}" width="{f(5.2 * s)}" height="{f(5.2 * s)}" rx="{f(1 * s)}" fill="url(#{p}ch)" stroke="{OL}" stroke-width=".4"/>'
    g += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(1.5 * s)}" fill="#2a2522"/>'
    ty = y - 6 * s if up else y + 6 * s
    g += path(f"M{f(x)} {f(y)}L{f(x + .8 * s)} {f(ty)}", stroke="#4a4f4d", w=1.6 * s) + path(f"M{f(x)} {f(y)}L{f(x + .8 * s)} {f(ty)}", stroke="#e6e9e8", w=.7 * s)
    g += f'<circle cx="{f(x + .8 * s)}" cy="{f(ty)}" r="{f(1.2 * s)}" fill="url(#{p}ch)" stroke="{OL}" stroke-width=".3"/>'
    return g


def lamp(x, y, r, p, col=AMB, anim=""):
    g = f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r * 1.35)}" fill="url(#{p}ch)" stroke="{OL}" stroke-width=".4"/>'
    g += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#3a1a08"/>'
    g += (f'<g style="{anim}"><circle cx="{f(x)}" cy="{f(y)}" r="{f(r * 2.4)}" fill="{col}" opacity=".35" filter="url(#{p}b1)"/>'
          f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{col}"/><circle cx="{f(x - r * .35)}" cy="{f(y - r * .35)}" r="{f(r * .35)}" fill="#fff" opacity=".8"/></g>')
    return g


def reel(cx, cy, r, p, spin=""):
    """Bobine de bande magnétique (flasque alu ajourée, bande brune enroulée)."""
    g = f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .72)}" fill="#3a2414"/>'
    g += "".join(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * k)}" fill="none" stroke="#5a3a20" stroke-width=".3"/>' for k in (.45, .55, .65))
    fl = f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="none" stroke="url(#{p}ch)" stroke-width="{f(r * .08)}"/>'
    for a in (0, 120, 240):
        (x0, y0), (x1, y1), (x2, y2) = ap(cx, cy, r * .3, a - 28), ap(cx, cy, r * .88, a - 22), ap(cx, cy, r * .88, a + 22)
        (x3, y3) = ap(cx, cy, r * .3, a + 28)
        fl += f'<path d="M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}A{f(r * .88)} {f(r * .88)} 0 0 1 {f(x2)} {f(y2)}L{f(x3)} {f(y3)}Z" fill="#0d0907" opacity=".55"/>'
    fl += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .2)}" fill="url(#{p}ch)" stroke="{OL}" stroke-width=".4"/>'
    fl += "".join(path(f"M{f(cx)} {f(cy)}L{f(ap(cx, cy, r * .16, a)[0])} {f(ap(cx, cy, r * .16, a)[1])}", stroke="#333", w=.6) for a in (0, 120, 240))
    g += f'<g style="transform-origin:{f(cx)}px {f(cy)}px;{TB}{spin}">{fl}</g>'
    return g


# ── Décoration d'avatar : arceau de pupitre à cadrans ───────────────────────
def frame():
    p = "fr"
    kf = ("@keyframes nd{0%,100%{transform:rotate(-18deg)}40%{transform:rotate(14deg)}60%{transform:rotate(6deg)}}"
          "@keyframes nd2{0%,100%{transform:rotate(10deg)}50%{transform:rotate(-22deg)}}"
          "@keyframes bl{0%,45%{opacity:1}50%,95%{opacity:.15}100%{opacity:1}}@keyframes bl2{0%,30%{opacity:.15}35%,80%{opacity:1}85%,100%{opacity:.15}}"
          "@keyframes sp{to{transform:rotate(360deg)}}")
    d = "<defs>" + mdefs(p) + blur(p + "b1", 1.1) + blur(p + "b2", 2) + "</defs>" + style(kf)
    g = ""
    bp = band(50, 52, 54, 67, 198, 342)
    g += path(bp, "#000", extra=f'opacity=".45" filter="url(#{p}b2)" transform="translate(0 2)"')
    g += path(bp, f"url(#{p}cr)", OL, 1)
    g += path(band(50, 52, 54, 57, 198, 342), f"url(#{p}or)")
    g += path(arc(50, 52, 66.3, 204, 336), stroke="#fff", w=.7, extra='opacity=".7"') + path(arc(50, 52, 57.3, 198, 342), stroke=OL, w=.5)
    for a in (238, 302):
        x0, y0 = ap(50, 52, 57.4, a)
        x1, y1 = ap(50, 52, 67, a)
        g += path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke="#8f7f58", w=.6)
    g += rivets([ap(50, 52, 64.8, a) for a in range(204, 340, 12) if a not in (228, 312, 264, 276)], p, .7)
    g += gauge(*ap(50, 52, 61.4, 222), 7.6, p, anim="animation:nd 3.4s ease-in-out infinite")
    g += gauge(*ap(50, 52, 61.4, 318), 7.6, p, needle=-90, anim="animation:nd2 4.2s ease-in-out infinite")
    for i, a in enumerate((258, 270, 282)):
        x, y = ap(50, 52, 61.6, a)
        g += toggle(x, y + 1.4, p, i != 1, .8)
    g += lamp(*ap(50, 52, 61.6, 245), 1.6, p, AMB, "animation:bl 1.8s steps(1) infinite") + lamp(*ap(50, 52, 61.6, 295), 1.6, p, RLAMP, "animation:bl2 2.6s steps(1) infinite")
    # bobine accrochée sur le côté droit
    g += path(band(50, 52, 56, 63, 340, 356), f"url(#{p}cr)", OL, .7)
    g += path("M113 50L108 60", stroke="url(#" + p + "ch)", w=2)
    g += reel(107, 68, 9.5, p, "animation:sp 6s linear infinite")
    return d + g


# ── Cadre de profil : pupitre de contrôle ───────────────────────────────────
def strip():
    p = "st"
    g = "<defs>" + mdefs(p) + lg(p + "sh", [(0, ("#000", .55)), (1, ("#000", 0))]) + "</defs>"
    g += '<rect x="0" y="24" width="400" height="14" fill="url(#stsh)"/>'
    g += f'<rect x="0" y="0" width="400" height="19" fill="url(#{p}cr)"/><rect x="0" y="19" width="400" height="5" fill="url(#{p}or)"/>'
    g += path("M0 .6H400", stroke="#fff", w=.6, extra='opacity=".7"') + path("M0 19H400M0 24H400", stroke=OL, w=.6)
    g += path("".join(f"M{x} 1V18.4" for x in range(50, 400, 100)), stroke="#8f7f58", w=.7)
    g += rivets([(x, y) for x in range(8, 400, 16) for y in (4.5, 14.5)], p, .8)
    return g, "0 0 400 40"


def piece_tape():
    p = "pt"
    g = "<defs>" + mdefs(p) + "</defs>" + style("@keyframes sp{to{transform:rotate(360deg)}}")
    g += f'<rect x="8" y="10" width="150" height="66" rx="3" fill="url(#{p}cr)" stroke="{OL}" stroke-width=".9"/>'
    g += f'<rect x="14" y="16" width="138" height="54" rx="2" fill="#1a130e" stroke="#0a0705" stroke-width=".8"/>'
    g += reel(46, 42, 22, p, "animation:sp 5s linear infinite") + reel(120, 42, 22, p, "animation:sp 3.6s linear infinite")
    g += path("M46 64L70 66H96L120 64", stroke="#5a3a20", w=1.4)
    g += f'<rect x="76" y="61" width="14" height="8" rx="1" fill="url(#{p}ch)" stroke="{OL}" stroke-width=".4"/>'
    g += rivets([(12, 14), (154, 14), (12, 72), (154, 72)], p, 1)
    g += path("M9 10.8H157", stroke="#fff", w=.6, extra='opacity=".6"')
    return g, "0 0 170 86"


def crt_screen(x, y, w, h, p, lines, anim_cur=True):
    """Écran cathodique bombé (phosphore vert, lignes de balayage, reflet)."""
    g = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{f(h * .18)}" fill="url(#{p}scr)"/>'
    for i, (txt, sz) in enumerate(lines):
        g += f'<text x="{x + 5}" y="{y + 9 + i * (sz + 2.6)}" font-family="{MONO}" font-size="{sz}" fill="{PHOS}" opacity=".9">{txt}</text>'
    if anim_cur:
        g += f'<rect x="{x + 5}" y="{y + 4 + len(lines) * (lines[0][1] + 2.6)}" width="4" height="{lines[0][1] - 1}" fill="{PHOS}" style="animation:cur 1s steps(1) infinite"/>'
    g += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{f(h * .18)}" fill="url(#{p}sl)"/>'
    g += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{f(h * .18)}" fill="url(#{p}glass)"/>'
    return g


def glass_def(p):
    return rg(p + "glass", [(0, "#ffffff", .1), (.5, "#ffffff", 0), (.9, "#000", .25), (1, "#000", .55)], .35, .3, .8)


def piece_crt():
    p = "pc"
    g = "<defs>" + mdefs(p) + glass_def(p) + blur(p + "b1", 1) + "</defs>" + style("@keyframes cur{0%,50%{opacity:1}51%,100%{opacity:0}}@keyframes sw{0%,100%{transform:rotate(-1deg)}50%{transform:rotate(1deg)}}")
    b = path("M58 0V14M102 0V14", stroke="#4a3a2a", w=1.6)
    b += f'<rect x="34" y="14" width="92" height="66" rx="8" fill="url(#{p}bk)" stroke="{OL}" stroke-width="1"/>' + path("M40 15.4H120", stroke="#8a6a50", w=.7)
    b += crt_screen(42, 20, 76, 48, p, [("READY.", 7), ("&gt;RUN TKW", 7), ("1983 OK", 7)])
    b += f'<rect x="42" y="71" width="76" height="5" rx="1" fill="#1a120c"/>' + lamp(110, 73.6, 1.3, p, PHOS) + "".join(f'<rect x="{46 + k * 6}" y="72.4" width="4" height="2.4" fill="#5a4030"/>' for k in range(6))
    g += f'<g style="transform-origin:80px 0;{TB}animation:sw 8s ease-in-out infinite">{b}</g>'
    return g, "0 0 160 86"


def piece_panel():
    p = "pp"
    g = "<defs>" + mdefs(p) + blur(p + "b1", 1) + rg(p + "amb", [(0, "#fff0c0", 1), (.7, "#ffc860", 1), (1, "#b07a20", 1)], .45, .4, .6) + "</defs>"
    g += style("@keyframes vu{0%,100%{transform:rotate(-8deg)}20%{transform:rotate(26deg)}35%{transform:rotate(10deg)}55%{transform:rotate(34deg)}75%{transform:rotate(4deg)}}"
               "@keyframes b1{0%,49%{opacity:1}50%,100%{opacity:.12}}@keyframes b2{0%,30%{opacity:.12}31%,90%{opacity:1}91%,100%{opacity:.12}}")
    g += f'<path d="M10 10H134V60Q134 70 124 70H20Q10 70 10 60Z" fill="url(#{p}or)" stroke="{OL}" stroke-width=".9"/>' + path("M11 11H133", stroke="#ffb07a", w=.6, extra='opacity=".7"')
    g += f'<rect x="18" y="16" width="56" height="40" rx="3" fill="url(#{p}bk)" stroke="{OL}" stroke-width=".7"/><rect x="22" y="20" width="48" height="30" rx="2" fill="url(#{p}amb)"/>'
    g += path(arc(46, 62, 30, 228, 312), stroke="#2a1c14", w=.8) + "".join(path(f"M{f(ap(46, 62, 30, a)[0])} {f(ap(46, 62, 30, a)[1])}L{f(ap(46, 62, 34 if a % 20 == 8 else 32, a)[0])} {f(ap(46, 62, 34 if a % 20 == 8 else 32, a)[1])}", stroke=RLAMP if a > 292 else "#2a1c14", w=.8) for a in range(228, 313, 6))
    g += f'<text x="46" y="47" font-family="{MONO}" font-size="5" text-anchor="middle" fill="#5a3a10">VU</text>'
    g += f'<g style="transform-origin:46px 62px;{TB}animation:vu 2.6s ease-in-out infinite">' + path("M46 62L46 24", stroke="#1a120c", w=.9) + "</g>"
    g += f'<rect x="22" y="20" width="48" height="12" fill="#fff" opacity=".18"/>'
    for i, (col, an) in enumerate(((AMB, "animation:b1 1.4s steps(1) infinite"), (RLAMP, "animation:b2 2.2s steps(1) infinite"), (PHOS, ""), (AMB, "animation:b2 3s steps(1) -1s infinite"))):
        g += lamp(86 + (i % 2) * 14, 22 + (i // 2) * 12, 2.2, p, col, an)
    g += toggle(88, 52, p, True) + toggle(100, 52, p, False) + toggle(112, 52, p, True) + toggle(124, 52, p, True)
    g += rivets([(14, 14), (130, 14), (14, 64), (130, 64)], p, 1)
    return g, "0 0 144 80"


def punched_tape(h):
    """Ruban perforé crème qui descend en ondulant le long du bord, et s'efface."""
    R = random.Random(5)
    pts, y = [], 0.0
    while y <= h:
        pts.append((9 + 2.4 * math.sin(y / 40) + .8 * math.sin(y / 13), y))
        y += 4
    g = "<defs>" + lg("tf", [(0, ("#fff", 1)), (.6, ("#fff", .55)), (1, ("#fff", 0))]) + f"<mask id='tm'><rect width='20' height='{h}' fill='url(#tf)'/></mask></defs><g mask='url(#tm)'>"
    left = [(x - 5, yy) for x, yy in pts]
    right = [(x + 5, yy) for x, yy in reversed(pts)]
    g += path(crm(left, False) + "L" + crm(right, False)[1:] + "Z", "#e9dfc6", OL, .5)
    holes = ""
    for x, yy in pts[1:-1]:
        for k in range(-2, 3):
            if R.random() > .45:
                holes += f'<circle cx="{f(x + k * 1.8)}" cy="{f(yy)}" r=".55" fill="#1a120c"/>'
        holes += f'<circle cx="{f(x + .9)}" cy="{f(yy + 2)}" r=".3" fill="#5a4a30"/>'
    g += holes + path(crm([(x + 4.2, yy) for x, yy in pts], False), stroke="#b8aa86", w=.5) + "</g>"
    return g


def bottom_knob():
    p = "bk"
    g = "<defs>" + mdefs(p) + blur(p + "b2", 2.2) + "</defs>"
    cx, cy = 46, 44
    g += f'<circle cx="{cx + 2}" cy="{cy + 4}" r="26" fill="#000" opacity=".55" filter="url(#{p}b2)"/>'
    g += "".join(path(f"M{f(ap(cx, cy, 27, a)[0])} {f(ap(cx, cy, 27, a)[1])}L{f(ap(cx, cy, 31 if a % 30 == 0 else 29.4, a)[0])} {f(ap(cx, cy, 31 if a % 30 == 0 else 29.4, a)[1])}", stroke=CREAM, w=.9, extra='opacity=".8"') for a in range(135, 406, 15))
    g += f'<circle cx="{cx}" cy="{cy}" r="24" fill="url(#{p}ch)" stroke="{OL}" stroke-width=".8"/>'
    fl = "".join(f'<path d="M{f(ap(cx, cy, 16, a)[0])} {f(ap(cx, cy, 16, a)[1])}A3 3 0 0 1 {f(ap(cx, cy, 16, a + 24)[0])} {f(ap(cx, cy, 16, a + 24)[1])}" fill="#4a3022" stroke="#1a100a" stroke-width=".4"/>' for a in range(0, 360, 30))
    g += f'<circle cx="{cx}" cy="{cy}" r="18" fill="url(#{p}bk)" stroke="{OL}" stroke-width=".7"/>' + fl
    g += f'<circle cx="{cx}" cy="{cy}" r="13" fill="url(#{p}bk)"/>' + path(f"M{cx} {cy - 12}V{cy - 5}", stroke=CREAM, w=1.6)
    g += path(f"M{cx - 11} {cy - 8}A13 13 0 0 1 {cx + 2} {cy - 13}", stroke="#fff", w=.9, extra='opacity=".45"')
    return g, "0 0 86 80"


# ── Effet : le terminal s'allume ────────────────────────────────────────────
def scene():
    p = "sc"
    sx, sy, sw, sh = 108, 40, 176, 112          # écran
    cx, cy = sx + sw / 2, sy + sh / 2
    kf = ("@keyframes hin{0%{opacity:0;transform:translateY(-12px) scale(.96)}100%{opacity:1;transform:none}}"
          "@keyframes dot{0%{opacity:0;transform:scale(0)}40%{opacity:1;transform:scale(1)}100%{opacity:1;transform:scale(1)}}"
          "@keyframes lin{0%{transform:scaleX(.02) scaleY(.02)}50%{transform:scaleX(1) scaleY(.02)}100%{transform:scaleX(1) scaleY(1)}}"
          "@keyframes off{0%{transform:scaleX(1) scaleY(1);opacity:1}45%{transform:scaleX(1) scaleY(.015);opacity:1}80%{transform:scaleX(.01) scaleY(.015);opacity:1}100%{transform:scaleX(0) scaleY(0);opacity:0}}"
          "@keyframes type{0%{transform:scaleX(0)}100%{transform:scaleX(1)}}"
          "@keyframes sweep{to{transform:rotate(360deg)}}@keyframes blip{0%,100%{opacity:0}10%{opacity:1}60%{opacity:.2}}"
          "@keyframes cur{0%,50%{opacity:1}51%,100%{opacity:0}}@keyframes fl{0%,100%{opacity:.06}50%{opacity:.12}}"
          "@keyframes out{0%{opacity:1}100%{opacity:0}}@keyframes late{0%{opacity:0}100%{opacity:.26}}")
    d = ("<defs>" + mdefs(p) + glass_def(p) + blur(p + "b1", 1.2) + blur(p + "b3", 3) + blur(p + "b8", 8)
         + rg(p + "rad", [(0, PHOS, .0), (.85, PHOS, .0), (1, PHOS, .5)])
         + f'<linearGradient id="{p}sw" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{PHOS}" stop-opacity="0"/><stop offset="1" stop-color="{PHOS}" stop-opacity=".55"/></linearGradient>'
         + f'<clipPath id="{p}sc"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="18"/></clipPath>'
         + "</defs>" + style(kf))
    g = '<g style="animation:out .6s ease-in 4.6s both">'
    # boîtier en bakélite et métal crème (apparition)
    hx, hy, hw, hh = sx - 14, sy - 12, sw + 28, sh + 40
    house = (f'<rect x="{hx + 4}" y="{hy + 6}" width="{hw}" height="{hh}" rx="16" fill="#000" opacity=".5" filter="url(#{p}b8)"/>'
             f'<rect x="{hx}" y="{hy}" width="{hw}" height="{hh}" rx="16" fill="url(#{p}cr)" stroke="{OL}" stroke-width="1.2"/>'
             f'<rect x="{sx - 6}" y="{sy - 6}" width="{sw + 12}" height="{sh + 12}" rx="22" fill="url(#{p}bk)" stroke="{OL}" stroke-width="1"/>'
             + path(f"M{hx + 10} {hy + 1.4}H{hx + hw - 10}", stroke="#fff", w=.8, extra='opacity=".7"')
             + f'<rect x="{hx}" y="{hy + hh - 20}" width="{hw}" height="20" rx="0" fill="url(#{p}or)"/>' + path(f"M{hx} {hy + hh - 20}H{hx + hw}", stroke=OL, w=.7)
             + "".join(f'<rect x="{hx + 14 + k * 7}" y="{hy + hh - 14}" width="4.6" height="8" rx="1" fill="#3a1606" opacity=".7"/>' for k in range(9))
             + lamp(hx + hw - 40, hy + hh - 10, 2.4, p, AMB) + toggle(hx + hw - 24, hy + hh - 9, p, True)
             + rivets([(hx + 7, hy + 7), (hx + hw - 7, hy + 7), (hx + 7, hy + hh - 27), (hx + hw - 7, hy + hh - 27)], p, 1.3))
    g += f'<g style="transform-origin:{cx}px {cy}px;{TB}animation:hin .7s cubic-bezier(.2,.8,.3,1) both">{house}</g>'
    g += f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="18" fill="#020604" style="animation:hin .7s both"/>'
    # point blanc → ligne → image
    g += (f'<g style="transform-origin:{cx}px {cy}px;{TB}animation:dot .45s ease-out .75s both,out .2s 1.25s forwards">'
          f'<circle cx="{cx}" cy="{cy}" r="10" fill="{PHOS}" opacity=".5" filter="url(#{p}b3)"/><circle cx="{cx}" cy="{cy}" r="2.6" fill="#fff"/></g>')
    img = f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="18" fill="url(#{p}scr)"/>'
    lines = ["READY.", "&gt; LOAD &quot;TIKWAVE&quot;,8", "SEARCHING...", "LOADING [########]", "SIGNAL 98.6 MHZ  OK", "&gt; RUN"]
    for i, t in enumerate(lines):
        yy = sy + 18 + i * 13
        n = len(t.replace("&gt;", ">").replace("&quot;", '"'))
        g_line = f'<text x="{sx + 12}" y="{yy}" font-family="{MONO}" font-size="9.6" fill="{PHOS}">{t}</text>'
        img += (f'<g style="transform-origin:{sx + 12}px 0;{TB}animation:type {.08 * n:.2f}s steps({n}) {1.75 + i * .32:.2f}s both">'
                f'<g opacity=".55" filter="url(#{p}b1)">{g_line}</g>{g_line}</g>')
    img += f'<rect x="{sx + 50}" y="{sy + 18 + 5 * 13 - 8}" width="6" height="9" fill="{PHOS}" style="animation:cur .8s steps(1) 3.7s infinite;opacity:0"/>'
    # radar / oscilloscope dans le coin de l'écran
    rx, ry, rr = sx + sw - 34, sy + 34, 24
    rad = (f'<circle cx="{rx}" cy="{ry}" r="{rr}" fill="#03140a" stroke="{PHOS}" stroke-width=".8" opacity=".9"/>'
           + "".join(f'<circle cx="{rx}" cy="{ry}" r="{rr * k}" fill="none" stroke="{PHOS}" stroke-width=".4" opacity=".5"/>' for k in (.33, .66))
           + path(f"M{rx - rr} {ry}H{rx + rr}M{rx} {ry - rr}V{ry + rr}", stroke=PHOS, w=.4, extra='opacity=".45"')
           + f'<g style="transform-origin:{rx}px {ry}px;{TB}animation:sweep 1.6s linear 2.2s infinite"><path d="M{rx} {ry}L{rx + rr} {ry}A{rr} {rr} 0 0 0 {f(ap(rx, ry, rr, -40)[0])} {f(ap(rx, ry, rr, -40)[1])}Z" fill="url(#{p}sw)"/>'
           + path(f"M{rx} {ry}L{rx + rr} {ry}", stroke="#d8ffe0", w=.9) + "</g>"
           + "".join(f'<circle cx="{f(rx + dx)}" cy="{f(ry + dy)}" r="1.6" fill="#d8ffe0" style="animation:blip 1.6s ease-out {2.2 + dl:.2f}s infinite;opacity:0"/>' for dx, dy, dl in ((10, -12, .2), (-14, 6, .9), (6, 15, 1.2))))
    img += f'<g style="animation:hin .4s 2.1s both">{rad}</g>'
    # onde d'oscilloscope en bas de l'écran
    osc = "M" + " L".join(f"{f(sx + 12 + k * 2.6)} {f(sy + sh - 14 + 6 * math.sin(k * .55) * math.sin(k * .07 + .4))}" for k in range(60))
    img += f'<g style="transform-origin:{sx + 12}px 0;{TB}animation:type 1.2s linear 2.6s both">' + path(osc, stroke=PHOS, w=2.4, extra=f'opacity=".4" filter="url(#{p}b1)"') + path(osc, stroke="#c8ffd4", w=.8) + "</g>"
    img += f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="18" fill="url(#{p}sl)"/><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="18" fill="{PHOS}" style="animation:fl .12s steps(2) infinite"/>'
    img += f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="18" fill="url(#{p}glass)"/>'
    g += (f'<g clip-path="url(#{p}sc)"><g style="transform-origin:{cx}px {cy}px;{TB}animation:off .6s ease-in 4.05s forwards">'
          f'<g style="transform-origin:{cx}px {cy}px;{TB}animation:lin .5s cubic-bezier(.5,0,.3,1) 1.2s both">{img}</g></g></g>')
    # point final de l'extinction
    g += (f'<g style="transform-origin:{cx}px {cy}px;{TB}animation:dot .2s 4.55s both,out .5s 4.75s forwards;opacity:0">'
          f'<circle cx="{cx}" cy="{cy}" r="8" fill="{PHOS}" opacity=".5" filter="url(#{p}b3)"/><circle cx="{cx}" cy="{cy}" r="2" fill="#fff"/></g>')
    g += "</g>"
    g += f'<g style="animation:late 1s ease-out 5s both">{lamp(282, 18, 3, p, AMB)}</g>'
    return d + g


# ── Carte de profil : salle des ordinateurs ─────────────────────────────────
def room_scene():
    p = "rs"
    R = random.Random(11)
    d = ("<defs>" + mdefs(p) + glass_def(p) + blur(p + "b1", 1) + blur(p + "b3", 3) + blur(p + "b8", 9)
         + lg(p + "wall", [(0, "#14130f"), (1, "#24221b")])
         + lg(p + "fl", [(0, "#1c1a15"), (1, "#0d0c0a")])
         + lg(p + "fd", [(0, ("#110d0a", 0)), (1, ("#110d0a", 1))])
         + rg(p + "amb", [(0, "#fff0c0", 1), (.7, "#ffc860", 1), (1, "#b07a20", 1)], .45, .4, .6)
         + noise(p + "n", .7, .7, 2, 4, (.9, .85, .7), (0, .08))
         + "</defs>")
    g = f'<rect width="800" height="240" fill="url(#{p}wall)"/>'
    g += path("".join(f"M{x} 0V196" for x in range(0, 800, 80)), stroke="#0a0907", w=1.2) + path("M0 34H800", stroke="#0a0907", w=1)
    g += '<rect width="800" height="240" filter="url(#rsn)"/>'
    # tubes fluorescents au plafond
    for x in (150, 400, 650):
        g += f'<rect x="{x - 60}" y="4" width="120" height="6" rx="3" fill="#f2f6e6"/><ellipse cx="{x}" cy="10" rx="120" ry="22" fill="#e8f0d0" opacity=".12" filter="url(#{p}b8)"/>'
    # armoires à bandes magnétiques (gauche)
    for x in (24, 112):
        g += f'<rect x="{x}" y="40" width="80" height="156" rx="3" fill="url(#{p}cr)" stroke="{OL}" stroke-width="1"/>' + path(f"M{x + 2} 41.4H{x + 78}", stroke="#fff", w=.8, extra='opacity=".6"')
        g += f'<rect x="{x + 8}" y="50" width="64" height="84" rx="3" fill="#120d0a" stroke="#000" stroke-width="1"/>'
        g += reel(x + 40, 72, 17, p) + reel(x + 40, 112, 17, p) + path(f"M{x + 23} 72V112M{x + 57} 72V112", stroke="#4a2e18", w=1)
        g += f'<rect x="{x + 8}" y="50" width="64" height="84" rx="3" fill="url(#{p}glass)"/>'
        g += f'<rect x="{x}" y="142" width="80" height="12" fill="url(#{p}or)"/>' + "".join(lamp(x + 12 + k * 11, 166, 2, p, (AMB, PHOS, RLAMP)[(k + x) % 3]) for k in range(6))
        g += "".join(toggle(x + 14 + k * 13, 184, p, k % 2 == 0, .9) for k in range(5))
    # console centrale + grand écran cathodique
    g += f'<path d="M232 196L250 150H550L568 196Z" fill="url(#{p}or)" stroke="{OL}" stroke-width="1"/>' + path("M252 151.4H548", stroke="#ffb07a", w=.8, extra='opacity=".7"')
    g += "".join(f'<rect x="{f(262 + c * 13.4 + r * 3)}" y="{160 + r * 9}" width="11" height="7" rx="1.4" fill="{CREAM if (c + r) % 7 else "#d07a40"}" stroke="#3a2a1a" stroke-width=".5"/>' for r in range(3) for c in range(20))
    g += f'<rect x="300" y="30" width="200" height="124" rx="18" fill="url(#{p}cr)" stroke="{OL}" stroke-width="1.2"/>' + path("M314 31.4H486", stroke="#fff", w=.8, extra='opacity=".6"')
    g += f'<rect x="312" y="40" width="176" height="104" rx="20" fill="url(#{p}bk)"/>'
    g += f'<rect x="318" y="46" width="164" height="92" rx="18" fill="url(#{p}scr)"/>'
    g += f'<rect x="318" y="46" width="164" height="92" rx="18" fill="{PHOS}" opacity=".08" filter="url(#{p}b8)"/>'
    for i, t in enumerate(("TKW-OS  V8.3", "&gt; MOUNT TAPE 02", "PLAYLIST.DAT  1983", "&gt; PLAY_")):
        g += f'<text x="330" y="{64 + i * 12}" font-family="{MONO}" font-size="9" fill="{PHOS}" opacity=".9">{t}</text>'
    osc = "M330 124" + "".join(f"L{f(330 + k * 2.4)} {f(124 + 7 * math.sin(k * .5) * math.sin(k * .08 + .3))}" for k in range(1, 60))
    g += path(osc, stroke=PHOS, w=2.2, extra=f'opacity=".35" filter="url(#{p}b1)"') + path(osc, stroke="#c8ffd4", w=.7)
    g += f'<rect x="318" y="46" width="164" height="92" rx="18" fill="url(#{p}sl)"/><rect x="318" y="46" width="164" height="92" rx="18" fill="url(#{p}glass)"/>'
    # panneau de voyants + oscilloscope + cadrans (droite)
    g += f'<rect x="590" y="44" width="190" height="152" rx="3" fill="url(#{p}cr)" stroke="{OL}" stroke-width="1"/>' + path("M592 45.4H778", stroke="#fff", w=.8, extra='opacity=".6"')
    for r in range(4):
        for c in range(9):
            col = R.choice((AMB, AMB, RLAMP, PHOS, None))
            x, y = 606 + c * 13, 58 + r * 11
            g += f'<circle cx="{x}" cy="{y}" r="3.2" fill="url(#{p}ch)"/><circle cx="{x}" cy="{y}" r="2.2" fill="{col or "#3a2414"}"/>'
            if col:
                g += f'<circle cx="{x}" cy="{y}" r="5" fill="{col}" opacity=".25" filter="url(#{p}b1)"/>'
    g += f'<rect x="600" y="106" width="74" height="54" rx="6" fill="url(#{p}bk)" stroke="{OL}" stroke-width=".8"/><rect x="606" y="112" width="62" height="42" rx="6" fill="url(#{p}scr)"/>'
    g += path("M606 133" + "".join(f"L{f(606 + k * 1.6)} {f(133 + 12 * math.sin(k * .35))}" for k in range(1, 39)), stroke="#c8ffd4", w=.8)
    g += path("".join(f"M{606 + k * 10.3} 112V154" for k in range(1, 6)) + "".join(f"M606 {112 + k * 10.5}H668" for k in range(1, 4)), stroke=PHOS, w=.3, extra='opacity=".35"')
    g += f'<rect x="606" y="112" width="62" height="42" rx="6" fill="url(#{p}glass)"/>'
    g += gauge(706, 128, 20, p, needle=-60, amber=True) + gauge(752, 128, 20, p, needle=-110, amber=True)
    g += f'<rect x="590" y="166" width="190" height="12" fill="url(#{p}or)"/>' + "".join(toggle(606 + k * 17, 188, p, k % 3 != 1, .9) for k in range(10))
    # sol
    g += f'<rect x="0" y="196" width="800" height="44" fill="url(#{p}fl)"/>' + path("".join(f"M{x} 196L{f(400 + (x - 400) * 1.6)} 240" for x in range(0, 801, 50)) + "M0 212H800M0 228H800", stroke="#2a261e", w=.6)
    g += f'<rect x="0" y="150" width="800" height="90" fill="url(#{p}fd)"/>'
    return d + g


def bakelite_mat():
    p = "bm"
    return (f"<defs>{noise(p + 'n', .9, .9, 3, 8, (.85, .7, .55), (0, .09))}{noise(p + 'w', .006, .03, 2, 2, (.5, .35, .25), (0, .12))}"
            f"{lg(p + 'g', [(0, '#1c1511'), (1, '#0e0a08')])}{rg(p + 'v', [(0, '#000', 0), (.7, '#000', .25), (1, '#000', .7)], .5, .4, .8)}</defs>"
            f"<rect width='400' height='400' fill='url(#{p}g)'/><rect width='400' height='400' filter='url(#{p}w)'/><rect width='400' height='400' filter='url(#{p}n)'/>"
            f"<rect width='400' height='400' fill='url(#{p}v)'/>")


def corner_panel():
    """Coin : plaque crème rivetée, interrupteurs à levier, voyant ambré, petit cadran."""
    p = "cp"
    g = "<defs>" + mdefs(p) + blur(p + "b1", 1) + blur(p + "b2", 2.4) + "</defs>"
    g += '<path d="M40 130V60Q40 40 60 40H160V130Z" fill="#000" opacity=".55" filter="url(#cpb2)" transform="translate(-3 -3)"/>'
    g += f'<path d="M40 130V60Q40 40 60 40H160V130Z" fill="url(#{p}cr)" stroke="{OL}" stroke-width="1"/>' + path("M58 41.4H160", stroke="#fff", w=.8, extra='opacity=".7"')
    g += f'<path d="M40 112H160V130H40Z" fill="url(#{p}or)"/>' + path("M40 112H160", stroke=OL, w=.6)
    g += rivets([(48, 50), (150, 50), (48, 104), (150, 104)], p, 1.4)
    g += gauge(72, 76, 18, p, needle=-70)
    g += toggle(108, 80, p, True, 1.3) + toggle(126, 80, p, False, 1.3) + toggle(144, 80, p, True, 1.3)
    g += lamp(126, 56, 3, p, AMB)
    g += f'<rect x="96" y="96" width="52" height="9" rx="1" fill="#2a1c14"/><text x="122" y="103" font-family="{MONO}" font-size="6.4" text-anchor="middle" fill="{CREAM}">TKW-83</text>'
    return g, "0 0 160 130"


def cursor_():
    """Crayon optique des années 80 (pointe lumineuse verte en haut à gauche, ≈ 5,5)."""
    p = "lc"
    d = ("<defs>" + lg(p + "b", [(0, "#fbf3df"), (.45, CREAM), (1, "#8f7f58")], 0, 0, 1, 0)
         + lg(p + "g", [(0, "#5a4030"), (.4, "#2a1c14"), (1, "#0e0806")], 0, 0, 1, 0) + "</defs>")
    g = '<g transform="rotate(-45 14 14)">'
    g += path("M14 28C14.6 30 18 31 21 30", stroke="#2a1c14", w=1.6)
    g += path("M12.6 6.4H15.4L14.6 1.8H13.4Z", "#c4c8c6", OL, .5)
    g += f'<circle cx="14" cy="1.8" r="2.2" fill="{PHOS}" opacity=".6"/><circle cx="14" cy="1.8" r="1" fill="#eaffef"/>'
    g += f'<rect x="11.4" y="6" width="5.2" height="9" rx="1.2" fill="url(#{p}g)" stroke="{OL}" stroke-width=".6"/>' + path("M11.6 8.4H16.4M11.6 10.4H16.4M11.6 12.4H16.4", stroke="#000", w=.4, extra='opacity=".6"')
    g += f'<rect x="11" y="14.6" width="6" height="13.6" rx="2" fill="url(#{p}b)" stroke="{OL}" stroke-width=".6"/>'
    g += f'<rect x="12.6" y="17" width="2.8" height="3.4" rx=".6" fill="{ORA}" stroke="{OL}" stroke-width=".4"/>' + path("M12.2 16V27", stroke="#fff", w=.6, extra='opacity=".7"')
    return f"<g>{d}{g}</g></g>"


def trace_sprite(kind):
    """Trace d'oscilloscope (phosphore vert) orientée vers la droite : sinus, carré, dent de scie."""
    if kind == 0:
        pts = [(x, 3.6 * math.sin(x * .55)) for x in [i * .5 - 11 for i in range(45)]]
    elif kind == 1:
        pts = [(-11, 3), (-7, 3), (-7, -3), (-1, -3), (-1, 3), (5, 3), (5, -3), (10, -3)]
    else:
        pts = [(-11, 3), (-4, -3), (-4, 3), (3, -3), (3, 3), (10, -3)]
    dd = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts)
    g = (f'<defs><linearGradient id="t" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{PHOS}" stop-opacity="0"/>'
         f'<stop offset=".6" stop-color="{PHOS}" stop-opacity=".8"/><stop offset="1" stop-color="#eaffef"/></linearGradient>'
         f'<filter id="b" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.1"/></filter></defs>')
    g += path(dd, stroke="url(#t)", w=2.6, extra='opacity=".55" filter="url(#b)" stroke-linejoin="round"') + path(dd, stroke="url(#t)", w=1, extra='stroke-linejoin="round"')
    g += f'<circle cx="{f(pts[-1][0])}" cy="{f(pts[-1][1])}" r="1.3" fill="#fff"/>'
    return sprite(g)


def build():
    st, pt, pc, pp = strip(), piece_tape(), piece_crt(), piece_panel()
    rs = room_scene()
    cp = corner_panel()
    glint = ("linear-gradient(180deg,#0000 0%,#7dff9a00 46%,#7dff9a0d 49%,#ffffff12 50%,#7dff9a0d 51%,#7dff9a00 54%,#0000 100%) 0 0/100% 100% no-repeat;"
             "top:-100%;bottom:-100%;transform:translateY(-35%)")
    css = [
        frame_css("rf-casque", frame(), glow="#ffb00022"),
        pframe2("rf-cockpit", [(st[0], st[1], "center", "100%"), (pt[0], pt[1], "left", "170px"), (pc[0], pc[1], "center", "160px"), (pp[0], pp[1], "right", "144px")],
                92, 4, sides=[(punched_tape(240), "0 0 20 240", "right", 20, 240, 84)], bot=(*bottom_knob(), 86, 80), glow="#00000000"),
        pfx_css("rf-hyperespace", scene()),
        f":root{{--rf-sc:{scene_svg(rs)}}}",
        pcard_css("rf-station", "var(--rf-sc)", svg(bakelite_mat(), "0 0 400 400", "preserveAspectRatio='none'"), "#110d0a",
                  corner=svg(cp[0], cp[1]), corner_size="84px auto", glint=glint,
                  glint_kf="@keyframes pcdrf{0%{transform:translateY(-35%)}100%{transform:translateY(35%)}}", glint_run="pcdrf 9s linear infinite"),
        '.banner.bn-rf-station{background:var(--rf-sc) center/cover no-repeat}',
        name_css("rf-holo", "#a6ffbd", "0 0 2px #3dff7a,0 0 9px #3dff7a99,0 0 20px #3dff7a44", "0%,86%,90%,100%{opacity:1}88%{opacity:.7}95%{opacity:.92}"),
    ]
    return {
        "css": "\n".join(css),
        "curs": {"rf-fusee": [cursor_(), 5, 5]},
        "trails": {"rf-propulsion": {"sprites": [trace_sprite(0), trace_sprite(1), trace_sprite(2)], "size": [20, 26], "vx": [-.05, .05], "vy": [-.05, .05],
                                     "life": [450, 750], "orient": True, "seq": True, "alpha": .95, "shrink": .2}},
        "labels": {"frame": [["rf-casque", "Arceau à cadrans"]], "pframe": [["rf-cockpit", "Pupitre de contrôle"]], "effect": [["rf-hyperespace", "Terminal cathodique"]],
                   "pcard": [["rf-station", "Salle des ordinateurs"]], "banner": [["rf-station", "Salle des ordinateurs"]], "name": [["rf-holo", "Phosphore vert"]],
                   "cur": [["rf-fusee", "Crayon optique"]], "trail": [["rf-propulsion", "Trace d'oscilloscope"]]},
        "packs": {"retro-future": ["Rétrofuturisme", "Le futur vu depuis 1983 : écrans cathodiques, bandes magnétiques, cadrans et métal peint."]},
        "hero": {"retro-future": ["bn-rf-station", "Nouveau"]},
        "en": {"Arceau à cadrans": "Gauge arch", "Pupitre de contrôle": "Control desk", "Terminal cathodique": "CRT terminal",
               "Salle des ordinateurs": "Computer room", "Phosphore vert": "Green phosphor", "Crayon optique": "Light pen",
               "Trace d'oscilloscope": "Oscilloscope trace", "Nouveau": "New", "Rétrofuturisme": "Retro Future",
               "Le futur vu depuis 1983 : écrans cathodiques, bandes magnétiques, cadrans et métal peint.":
                   "The future as seen from 1983: CRT screens, magnetic tape, gauges and painted metal."},
    }


if __name__ == "__main__":
    write("retro-future", "pack_retro_future.py", build())
