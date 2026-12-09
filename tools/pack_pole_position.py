"""Pack « Grand Prix de nuit » (v5, valeurs po-…) : karting de nuit. Drapeau à damier qui ondule (colonnes déphasées),
feux de départ qui s'allument un à un puis s'éteignent, kart détaillé (pneus slicks, jantes, ponton, pilote), projecteurs,
podium et trophée, traces de gomme. Effet = départ scénarisé (feux rouges un à un, extinction, kart qui jaillit en laissant
de la gomme et de la fumée, drapeau à damier qui tombe). Créations originales : aucune écurie, aucun logo, aucune personne
réelle. Écrit packs/pole-position.js.
Lancer : .venv/Scripts/python.exe tools/pack_pole_position.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4kit_a import (blur, crm, f, frame_css, lg, name_css, noise, path, pcard_css, pfx_css, pframe2, rg, scene_svg,  # noqa: E402
                     sprite, style, svg, write)

OL = "#07080b"
ORA, HOT, RED, LAMP, WH, GRN = "#ff7a1a", "#ffb347", "#c8161f", "#ff2a1f", "#f4f1ea", "#38ff7a"
INK = "#111216"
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
    return (lg(p + "st", [(0, "#eef0f2"), (.3, "#9aa0a7"), (.6, "#4d5259"), (1, "#a8adb4")])
            + lg(p + "sh", [(0, "#5a5f66"), (.25, "#dfe2e6"), (.55, "#7d828a"), (1, "#3a3e44")], 0, 0, 1, 0)
            + lg(p + "rd", [(0, "#ff6a55"), (.35, RED), (1, "#5a050a")], 0, 0, 1, 1)
            + lg(p + "or", [(0, "#ffd09a"), (.35, ORA), (1, "#7a2a00")], 0, 0, 0, 1)
            + lg(p + "go", [(0, "#fff3c4"), (.3, "#ffcf4a"), (.65, "#c47a0c"), (1, "#5a3002")], 0, 0, 1, 1)
            + lg(p + "ty", [(0, "#3a3c41"), (.4, "#18191c"), (1, "#060607")], 0, 0, 1, 1)
            + f'<pattern id="{p}cf" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
              f'<rect width="4" height="4" fill="#141518"/><rect width="2" height="2" fill="#272a2f"/><rect x="2" y="2" width="2" height="2" fill="#1d1f23"/></pattern>')


# ── Drapeau à damier qui ondule ──────────────────────────────────────────────
WAVE_KF = ("@keyframes fwv{from{transform:translateY(calc(var(--a)*-1))}to{transform:translateY(var(--a))}}"
           "@keyframes fws{from{opacity:0}to{opacity:.42}}")


def flag(x0, y0, cols, rows, sq, wave=2.4, droop=.5, amp=1.6, dur=.9, lag=.13, rot=0, hem=True):
    """Drapeau à damier : colonnes déphasées (onde qui part du mât). (x0, y0) = coin haut gauche contre le mât."""
    ys = [y0 + wave * math.sin(i * .95) + droop * i * i * .18 for i in range(cols + 1)]
    g = f'<g transform="rotate({rot} {f(x0)} {f(y0)})">' if rot else "<g>"
    h = rows * sq
    # ombre portée du tissu
    sh = "M" + " ".join(f"{f(x0 + i * sq + 1.4)} {f(ys[i] + 2)}" for i in range(cols + 1)) + " " + " ".join(f"{f(x0 + i * sq + 1.4)} {f(ys[i] + h + 2)}" for i in range(cols, -1, -1)) + "Z"
    g += f'<path d="{sh}" fill="#000" opacity=".45"/>'
    for i in range(cols):
        xa, xb = x0 + i * sq, x0 + (i + 1) * sq + .35
        ya, yb = ys[i], ys[i + 1]
        quad = lambda t0, t1: f"M{f(xa)} {f(ya + t0)}L{f(xb)} {f(yb + t0)}L{f(xb)} {f(yb + t1)}L{f(xa)} {f(ya + t1)}Z"  # noqa: E731
        dark = "".join(quad(j * sq, (j + 1) * sq) for j in range(rows) if (i + j) % 2)
        a = amp * (i + 1) / cols
        st = f"--a:{a:.2f}px;animation:fwv {dur}s ease-in-out {-(cols - i) * lag:.2f}s infinite alternate"
        sst = f"animation:fws {dur}s ease-in-out {-(cols - i) * lag - dur / 2:.2f}s infinite alternate"
        g += (f'<g style="{st}"><path d="{quad(0, h)}" fill="{WH}"/><path d="{dark}" fill="{INK}"/>'
              f'<path d="{quad(0, h)}" fill="#000" style="{sst}"/>'
              f'<path d="M{f(xa)} {f(ya)}L{f(xb)} {f(yb)}" stroke="#fff" stroke-width=".5" opacity=".7"/>'
              f'<path d="M{f(xa)} {f(ya + h)}L{f(xb)} {f(yb + h)}" stroke="#000" stroke-width=".7" opacity=".6"/></g>')
    if hem:
        g += f'<rect x="{f(x0 - .6)}" y="{f(ys[0] - .4)}" width="2.2" height="{f(h + .8)}" rx=".8" fill="#d9d4c8" stroke="#3a3326" stroke-width=".4"/>'
    return g + "</g>"


def pole(x0, y0, x1, y1, p, w=2.4):
    """Mât chromé avec pommeau doré (de (x0,y0) bas à (x1,y1) haut)."""
    g = path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=OL, w=w + 1.2)
    g += path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=f"url(#{p}sh)", w=w)
    g += path(f"M{f(x0 - .4)} {f(y0)}L{f(x1 - .4)} {f(y1)}", stroke="#fff", w=w * .25, extra='opacity=".6"')
    g += f'<circle cx="{f(x1)}" cy="{f(y1 - 1.6)}" r="{f(w * 1.15)}" fill="url(#{p}go)" stroke="#4a2802" stroke-width=".5"/>'
    g += f'<circle cx="{f(x1 - w * .4)}" cy="{f(y1 - 2.2)}" r="{f(w * .35)}" fill="#fff" opacity=".85"/>'
    return g


# ── Feux de départ ────────────────────────────────────────────────────────────
def lamp(x, y, r, col, style_on, p, base=True):
    g = ""
    if base:
        g += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r * 1.25)}" fill="#050506" stroke="#2c2e33" stroke-width=".5"/>'
        g += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#2a0707"/>'
        g += path(arc(x, y, r * .72, 200, 300), stroke="#fff", w=r * .2, extra='opacity=".18"')
    g += (f'<g style="{style_on}"><circle cx="{f(x)}" cy="{f(y)}" r="{f(r * 2.3)}" fill="{col}" opacity=".5" filter="url(#{p}b2)"/>'
          f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{col}"/><circle cx="{f(x)}" cy="{f(y)}" r="{f(r * .55)}" fill="#fff" opacity=".75"/>'
          f'<circle cx="{f(x - r * .35)}" cy="{f(y - r * .4)}" r="{f(r * .22)}" fill="#fff"/></g>')
    return g


def gantry(cx, y, p, w=1.0, lit=None, green=None):
    """Portique de 5 colonnes de 2 feux (carbone, visière, câbles)."""
    g = path(f"M{f(cx - 44 * w)} {f(y - 12 * w)}V{f(y)}M{f(cx + 44 * w)} {f(y - 12 * w)}V{f(y)}", stroke="#4d5259", w=1.6 * w)
    g += f'<rect x="{f(cx - 60 * w + 2)}" y="{f(y + 3)}" width="{f(120 * w)}" height="{f(34 * w)}" rx="{f(4 * w)}" fill="#000" opacity=".55" filter="url(#{p}b2)"/>'
    g += f'<rect x="{f(cx - 60 * w)}" y="{f(y)}" width="{f(120 * w)}" height="{f(34 * w)}" rx="{f(4 * w)}" fill="url(#{p}cf)" stroke="{OL}" stroke-width="1"/>'
    g += path(f"M{f(cx - 58 * w)} {f(y + 1.3)}H{f(cx + 58 * w)}", stroke="#8a9098", w=.7)
    g += f'<rect x="{f(cx - 60 * w)}" y="{f(y + 30 * w)}" width="{f(120 * w)}" height="{f(4 * w)}" rx="{f(1.5 * w)}" fill="url(#{p}or)"/>'
    for i in range(5):
        x = cx + (i - 2) * 22 * w
        g += f'<rect x="{f(x - 9 * w)}" y="{f(y + 2.5 * w)}" width="{f(18 * w)}" height="{f(27 * w)}" rx="{f(2.5 * w)}" fill="#0a0b0d" stroke="#25272c" stroke-width=".5"/>'
        for j in range(2):
            yy = y + (9.5 + j * 12) * w
            g += lamp(x, yy, 4.2 * w, LAMP, lit(i) if lit else "opacity:0", p)
        if green:
            g += lamp(x, y + 9.5 * w, 4.2 * w, GRN, green(i), p, False)
    return g


# ── Kart vu de profil ─────────────────────────────────────────────────────────
def wheel(cx, cy, r, p, spin="", blurred=False):
    g = f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="url(#{p}ty)" stroke="{OL}" stroke-width=".8"/>'
    g += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .84)}" fill="none" stroke="#2c2e33" stroke-width="{f(r * .08)}"/>'
    g += path(arc(cx, cy, r * .93, 195, 285), stroke="#fff", w=r * .07, extra='opacity=".4"')
    g += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .6)}" fill="url(#{p}st)" stroke="{OL}" stroke-width=".6"/>'
    if blurred:
        g += "".join(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * k)}" fill="none" stroke="{c}" stroke-width="{f(r * .07)}" opacity=".7"/>'
                     for k, c in ((.5, "#2f3237"), (.36, "#6b7078")))
    else:
        sp = "".join(f'<path d="M{f(ap(cx, cy, r * .2, a)[0])} {f(ap(cx, cy, r * .2, a)[1])}L{f(ap(cx, cy, r * .55, a + 8)[0])} {f(ap(cx, cy, r * .55, a + 8)[1])}" stroke="#2f3237" stroke-width="{f(r * .14)}"/>' for a in range(0, 360, 72))
        g += f'<g style="transform-origin:{f(cx)}px {f(cy)}px;{TB}{spin}">{sp}</g>'
    g += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .18)}" fill="url(#{p}or)" stroke="{OL}" stroke-width=".4"/>'
    return g


def kart(x, y, p, s=1, spin="", blurred=False, num="7"):
    """Kart de course vu de profil, vers la droite. (x, y) = coin haut gauche, ~150×62 à s=1."""
    g = f'<g transform="translate({f(x)} {f(y)}) scale({s})">'
    g += '<ellipse cx="78" cy="61.5" rx="74" ry="3.6" fill="#000" opacity=".6"/>'
    g += path("M5 40H22M7 34V46", stroke="#b9bec5", w=2.4) + path("M18 53H134", stroke=OL, w=3.6) + path("M18 53H134", stroke="#c9cdd2", w=1.8)
    ex = "M30 27C22 25 13 27 7 31"
    g += path(ex, stroke=OL, w=5.2) + path(ex, stroke=f"url(#{p}sh)", w=3.8)
    g += f'<ellipse cx="6.6" cy="31.4" rx="1.9" ry="2.7" fill="#1a0d06"/><ellipse cx="6.6" cy="31.4" rx="1.1" ry="1.7" fill="{HOT}" style="animation:ht .3s ease-in-out infinite alternate"/>'
    g += f'<rect x="21" y="19" width="23" height="19" rx="2" fill="url(#{p}st)" stroke="{OL}" stroke-width=".7"/>'
    g += path("".join(f"M23 {21 + k * 3}H42" for k in range(5)), stroke="#3a3e44", w=.8)
    g += wheel(30, 46, 15.5, p, spin, blurred)
    # ponton latéral : livrée orange / blanc avec chevron noir (création originale)
    pod = "M44 51C46 40 55 35 66 35H103C109 35 112 42 112 51Z"
    g += path(pod, f"url(#{p}or)", OL, .9)
    g += f'<clipPath id="{p}pc"><path d="{pod}"/></clipPath><g clip-path="url(#{p}pc)">'
    g += path("M70 35L82 51H92L80 35Z", INK) + path("M84 35L96 51H101L89 35Z", WH)
    g += path("M44 47H112", stroke="#3a1200", w=3, extra='opacity=".5"') + "</g>"
    g += path("M56 37.4H101", stroke="#fff", w=1, extra='opacity=".65"')
    g += f'<circle cx="60" cy="44" r="5" fill="{WH}" stroke="{OL}" stroke-width=".6"/>'
    g += f'<text x="60" y="46.9" font-family="Arial,Helvetica,sans-serif" font-weight="900" font-size="7.6" text-anchor="middle" fill="{INK}">{num}</text>'
    g += path("M55 39C54 27 57 19 63 17L69 19C65 25 65 33 67 39Z", "#18191c", OL, .7)
    # pilote
    g += path("M61 21C65 29 69 35 79 39L92 39L90 33L78 31C74 25 72 21 70 17Z", "#1c1e23", OL, .8)
    g += path("M63 25C69 33 75 36 88 37", stroke=ORA, w=1.5)
    g += path("M70 23L88 25L94 21", stroke=OL, w=4.6) + path("M70 23L88 25L94 21", stroke="#2a2c31", w=3.2)
    g += path("M100 39L94 21", stroke="#9aa0a7", w=1.6) + f'<rect x="91" y="14" width="5" height="13" rx="2.4" fill="#141518" stroke="{OL}" stroke-width=".7" transform="rotate(-18 93.5 20.5)"/>'
    g += f'<circle cx="66" cy="9" r="10.8" fill="url(#{p}hm)" stroke="{OL}" stroke-width=".8"/>'
    g += path("M58 9.4C61 4 70 3 76.6 6.2", stroke=INK, w=2.2)
    g += path("M64 6.2H76.8Q77.4 11.6 72.4 13H65Z", "#07090e", OL, .5) + path("M66.4 7.4H75.4", stroke="#ffb066", w=.9, extra='opacity=".8"')
    g += path("M59.4 3.6A9 9 0 0 1 68 -0.2", stroke="#fff", w=1.1, extra='opacity=".8"')
    # nez et plaque
    g += path("M106 41C112 37 124 37 138 41L147 45.5C148 50 145 52.5 140 52.5H108Z", f"url(#{p}or)", OL, .9)
    g += path("M118 39L124 52.5H130L124 38.6Z", INK, extra='opacity=".9"')
    g += path("M110 41.6C120 39 130 39 140 42", stroke="#fff", w=.9, extra='opacity=".7"')
    g += path("M138 47H148", stroke="#b9bec5", w=1.8)
    g += wheel(125, 50, 12, p, spin, blurred)
    return g + "</g>"


def helmet_def(p):
    return lg(p + "hm", [(0, "#ffffff"), (.4, "#eeebe4"), (.7, "#c9c4ba"), (1, "#6a6458")], 0, 0, 1, 1)


# ── Décoration d'avatar : drapeau à damier + feux de départ ──────────────────
def frame():
    p = "fd"
    kf = (WAVE_KF + "@keyframes ht{from{opacity:.4}to{opacity:1}}"
          # 4,2 s : rouge 1, 2, 3, extinction, vert, extinction
          + "".join(f"@keyframes r{i}{{0%,{6 + i * 13}%{{opacity:0}}{7 + i * 13}%,52%{{opacity:1}}53%,100%{{opacity:0}}}}" for i in range(3))
          + "@keyframes gr{0%,60%{opacity:0}61%,88%{opacity:1}92%,100%{opacity:0}}"
          + "@keyframes zip{0%{transform:rotate(-30deg);opacity:0}15%{opacity:1}60%{opacity:1}100%{transform:rotate(60deg);opacity:0}}")
    d = "<defs>" + mdefs(p) + blur(p + "b1", 1) + blur(p + "b2", 1.8) + lg(p + "sk", [(0, ("#fff", 0)), (1, (HOT, .95))], 1, 0, 0, 0) + "</defs>" + style(kf)
    g = ""
    # gomme : trace de pneu brûlée qui épouse le bas droit du cercle
    g += path(arc(50, 50, 57, 8, 96), stroke="#000", w=6.5, extra='opacity=".55"')
    g += path(arc(50, 50, 57, 10, 94), stroke="#3a3c42", w=4.6) + path(arc(50, 50, 57, 10, 94), stroke="#17181b", w=4.6, extra='stroke-dasharray=".9 1.4" opacity=".9"')
    g += path(arc(50, 50, 59.2, 14, 88), stroke="#8a8d94", w=.5, extra='opacity=".6"')
    # traits de vitesse qui glissent le long du cercle
    for k, (r, a0, a1, d0) in enumerate(((63.5, 20, 62, 0), (66, 32, 70, .5), (61.6, 70, 104, 1.1))):
        g += (f'<g style="transform-origin:50px 50px;{TB}animation:zip 1.8s cubic-bezier(.3,0,.4,1) {d0}s infinite">'
              + path(arc(50, 50, r, a0, a1), stroke=f"url(#{p}sk)", w=1.3 - k * .2) + "</g>")
    # mât + drapeau à damier qui flotte au-dessus de l'avatar
    g += pole(-5, 88, 11, -14, p, 2.8)
    g += flag(11.2, -14, 8, 4, 7, wave=2.6, droop=.4, amp=1.5, dur=.85, rot=-7)
    # nacelle de feux de départ accrochée à droite
    br = "M96 22L101 18M106 4V-1H116V4"
    g += path(br, stroke=OL, w=2.8) + path(br, stroke="#8a9098", w=1.4)
    g += f'<rect x="101" y="5" width="20" height="58" rx="5" fill="#000" opacity=".5" filter="url(#{p}b2)" transform="translate(1.5 2)"/>'
    g += f'<rect x="101" y="4" width="20" height="58" rx="5" fill="url(#{p}cf)" stroke="{OL}" stroke-width="1"/>'
    g += path("M103 6.2H119", stroke="#9aa0a7", w=.7) + f'<rect x="101" y="58" width="20" height="4" rx="2" fill="url(#{p}or)"/>'
    for i in range(3):
        g += lamp(111, 15 + i * 14, 4.6, LAMP, f"animation:r{i} 4.2s linear infinite", p)
    g += "".join(lamp(111, 15 + i * 14, 4.6, GRN, "animation:gr 4.2s linear infinite", p, False) for i in range(3))
    return d + g


# ── Cadre de profil : portique de la grille de départ ────────────────────────
def truss():
    p = "tr"
    g = ("<defs>" + mdefs(p) + lg(p + "w", [(0, (WH, .16)), (1, (WH, 0))])
         + f'<pattern id="{p}ck" width="8" height="4" patternUnits="userSpaceOnUse"><rect width="8" height="4" fill="{INK}"/><rect width="4" height="2" fill="{WH}"/><rect x="4" y="2" width="4" height="2" fill="{WH}"/></pattern></defs>')
    g += '<rect x="0" y="26" width="400" height="44" fill="url(#trw)"/>'
    g += '<rect x="0" y="4" width="400" height="22" fill="#0a0b0e" opacity=".85"/>'
    for y in (3, 23):
        g += f'<rect x="0" y="{y}" width="400" height="4" fill="url(#{p}st)" stroke="{OL}" stroke-width=".6"/>'
    z = "".join(f"M{x} 7L{x + 9} 23L{x + 18} 7" for x in range(-9, 400, 18))
    g += path(z, stroke=OL, w=2.4) + path(z, stroke="#8a9098", w=1.1)
    g += path("M0 3.7H400", stroke="#fff", w=.6, extra='opacity=".6"')
    # bandeau damier peint sur la poutre
    g += f'<rect x="0" y="27" width="400" height="4" fill="url(#{p}ck)"/>'
    # guirlande de diodes ambrées qui « court » sous la poutre (deux rangées en alternance)
    g += (f'<defs><pattern id="{p}da" width="12" height="3" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1.1" fill="{HOT}"/></pattern>'
          f'<pattern id="{p}db" width="12" height="3" patternUnits="userSpaceOnUse"><circle cx="7.5" cy="1.5" r="1.1" fill="{HOT}"/></pattern></defs>'
          + style("@keyframes ch{0%,100%{opacity:1}50%{opacity:.15}}")
          + f'<rect x="0" y="32" width="400" height="3" fill="url(#{p}da)" style="animation:ch 1.2s steps(1) infinite"/>'
          + f'<rect x="0" y="32" width="400" height="3" fill="url(#{p}db)" style="animation:ch 1.2s steps(1) -.6s infinite"/>')
    return g, "0 0 400 120"


def floodlight(x, y, ang, p, s=1):
    g = f'<g transform="translate({f(x)} {f(y)}) rotate({ang}) scale({s})">'
    g += f'<path d="M-6 8L-46 130H46L6 8Z" fill="url(#{p}cone)"/>'
    g += path("M0 -12V-2", stroke="#2a2c31", w=2.6) + path("M-17 -1Q0 -11 17 -1", stroke="#9aa0a7", w=1.7)
    g += f'<rect x="-16" y="-3" width="32" height="14" rx="2.4" fill="#17181c" stroke="{OL}" stroke-width=".8"/>'
    g += f'<rect x="-14" y="6" width="28" height="3.4" rx="1" fill="#fffaf0"/><rect x="-17" y="4" width="34" height="8" fill="#fff4dc" opacity=".55" filter="url(#{p}b2)"/>'
    g += "".join(f'<circle cx="{-10.5 + k * 4.2}" cy="7.7" r="1.15" fill="#fff"/>' for k in range(6))
    g += "".join(path(f"M{xx} -2V3.6", stroke="#33363c", w=.7) for xx in range(-13, 14, 3))
    return g + "</g>"


def piece_left():
    """Gauche : projecteur + drapeau à damier qui pend de la poutre et flotte."""
    p = "pl"
    g = ("<defs>" + mdefs(p) + blur(p + "b2", 2.2) + lg(p + "cone", [(0, ("#fff4dc", .32)), (1, ("#fff4dc", 0))]) + "</defs>"
         + style(WAVE_KF + "@keyframes fl{0%,100%{opacity:1}47%{opacity:1}48%{opacity:.7}50%{opacity:1}}"))
    g += f'<g style="animation:fl 6s linear infinite">{floodlight(112, 20, 26, p, .9)}</g>'
    g += pole(4, 118, 30, 12, p, 3)
    g += flag(30.4, 12.6, 7, 5, 8.4, wave=3, droop=.6, amp=2, dur=.95, rot=6)
    return g, "0 0 140 120"


def piece_center():
    """Centre : portique de 5 feux, séquence de départ en boucle (rouges un à un, extinction, vert)."""
    p = "pc"
    T = 6.0
    kf = ("".join(f"@keyframes c{i}{{0%,{6 + i * 9}%{{opacity:0}}{7 + i * 9}%,58%{{opacity:1}}59%,100%{{opacity:0}}}}" for i in range(5))
          + "@keyframes cg{0%,66%{opacity:0}67%,90%{opacity:1}94%,100%{opacity:0}}")
    g = "<defs>" + mdefs(p) + blur(p + "b2", 2) + "</defs>" + style(kf)
    g += gantry(80, 38, p, 1.24, lit=lambda i: f"animation:c{i} {T}s linear infinite", green=lambda i: f"animation:cg {T}s linear infinite")
    return g, "0 0 160 120"


def tire(x, y, p, rx=17, ry=5.6, h=9, paint=None):
    """Pneu posé à plat (pile de pneus du mur de protection)."""
    g = f'<path d="M{f(x - rx)} {f(y)}V{f(y + h)}A{rx} {ry} 0 0 0 {f(x + rx)} {f(y + h)}V{f(y)}Z" fill="url(#{p}tv)" stroke="{OL}" stroke-width=".8"/>'
    if paint:
        g += f'<path d="M{f(x - rx)} {f(y + h * .3)}V{f(y + h * .7)}A{rx} {ry} 0 0 0 {f(x + rx)} {f(y + h * .7)}V{f(y + h * .3)}A{rx} {ry} 0 0 1 {f(x - rx)} {f(y + h * .3)}Z" fill="{paint}" opacity=".9"/>'
    g += f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{rx}" ry="{ry}" fill="#1b1c1f" stroke="{OL}" stroke-width=".8"/><ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx * .55)}" ry="{f(ry * .55)}" fill="#030304"/>'
    g += path(f"M{f(x - rx + 2)} {f(y - 1.4)}A{rx} {ry} 0 0 1 {f(x + rx * .4)} {f(y - ry + .3)}", stroke="#6b6e74", w=.7, extra='opacity=".8"')
    return g


def tdefs(p):
    return lg(p + "tv", [(0, "#060607"), (.3, "#2a2c30"), (.5, "#3c3e43"), (.75, "#1a1b1e"), (1, "#060607")], 0, 0, 1, 0)


def piece_right():
    """Droite : panneau de stand qui se balance (P1 / dernier tour) + projecteur."""
    p = "pg"
    g = ("<defs>" + mdefs(p) + blur(p + "b1", 1) + blur(p + "b2", 2.2) + lg(p + "cone", [(0, ("#fff4dc", .3)), (1, ("#fff4dc", 0))]) + "</defs>"
         + style("@keyframes bl{0%,100%{opacity:1}50%{opacity:.5}}@keyframes sw{0%,100%{transform:rotate(-2.5deg)}50%{transform:rotate(2.5deg)}}"
                 "@keyframes fl{0%,100%{opacity:1}61%{opacity:1}62%{opacity:.7}64%{opacity:1}}"))
    g += f'<g style="animation:fl 7s linear infinite">{floodlight(118, 20, 24, p, .9)}</g>'
    b = path("M44 2L50 20M78 2L72 20", stroke="#9aa0a7", w=1.2)
    b += f'<rect x="32" y="20" width="58" height="40" rx="3" fill="#000" opacity=".5" filter="url(#{p}b2)" transform="translate(1.5 2.5)"/>'
    b += f'<rect x="32" y="20" width="58" height="40" rx="3" fill="url(#{p}cf)" stroke="{OL}" stroke-width="1"/><rect x="36" y="24" width="50" height="32" rx="1.5" fill="#040506"/>'
    b += path("M33 21.4H89", stroke="#8a9098", w=.7) + f'<rect x="32" y="56" width="58" height="4" rx="1.5" fill="url(#{p}or)"/>'
    t = '<text font-family="Consolas,Menlo,monospace" font-weight="700" fill="{c}" x="{x}" y="{y}" font-size="{s}" text-anchor="middle"{e}>{v}</text>'
    b += t.format(c=HOT, x=61, y=40, s=15, v="P1", e=f' filter="url(#{p}b1)" opacity=".8"')
    b += f'<g style="animation:bl 1.6s ease-in-out infinite">' + t.format(c="#ffe2b0", x=61, y=40, s=15, v="P1", e="") + "</g>"
    b += f'<rect x="40" y="44" width="42" height="8" rx="1" fill="{WH}"/>' + t.format(c=INK, x=61, y=50.6, s=6.4, v="LAST LAP", e="")
    g += f'<g transform="translate(6 10) scale(1.12)"><g style="transform-origin:61px 2px;{TB}animation:sw 4.6s ease-in-out infinite">{b}</g></g>'
    return g, "0 0 140 120"


def side_tape(h):
    """Rubalise rouge et blanche qui descend en se tordant et s'efface."""
    pts, y = [], 0.0
    while y < h:
        pts.append((8 + 3.4 * math.sin(y / 27) + 1.2 * math.sin(y / 8), y))
        y += 3
    d = crm(pts, False)
    m = lg("cf", [(0, ("#fff", 1)), (.55, ("#fff", .6)), (1, ("#fff", 0))])
    return (f"<defs>{m}<mask id='cm'><rect width='16' height='{h}' fill='url(#cf)'/></mask></defs><g mask='url(#cm)'>"
            + path(d, stroke=OL, w=3.6) + path(d, stroke=WH, w=2.6) + path(d, stroke=RED, w=2.6, extra="stroke-dasharray='7 7'")
            + path(d, stroke="#fff", w=.5, extra='opacity=".45"') + "</g>")


def bottom_tires():
    """Accent bas droit : mur de pneus peints (deux en bas, un dessus) et un cône."""
    p = "bw"
    g = "<defs>" + mdefs(p) + tdefs(p) + "</defs>"
    g += '<ellipse cx="54" cy="82" rx="44" ry="5" fill="#000" opacity=".6"/>'
    g += tire(36, 62, p, paint=WH) + tire(72, 64, p, paint=RED) + tire(54, 50, p, paint=RED)
    g += tire(54, 38, p, paint=WH)
    # cône de signalisation
    g += path("M12 80L18 56H22L28 80Z", f"url(#{p}or)", OL, .7) + path("M15.6 70H24.4M17 63H23", stroke=WH, w=2.2)
    g += f'<rect x="9" y="79" width="22" height="3" rx="1" fill="#1a1b1e" stroke="{OL}" stroke-width=".5"/>'
    return g, "0 0 100 88"


# ── Effet : extinction des feux ───────────────────────────────────────────────
def scene():
    p = "sc"
    R = random.Random(11)
    t_go = 3.0
    kf = ("@keyframes down{0%{transform:translateY(-110px)}100%{transform:none}}"
          "@keyframes on{0%{opacity:0}100%{opacity:1}}@keyframes off{0%{opacity:1}100%{opacity:0}}"
          "@keyframes drive{0%{transform:translateX(-260px)}100%{transform:translateX(420px)}}"
          "@keyframes streak{0%{opacity:0;transform:scaleX(.2)}20%{opacity:.9}100%{opacity:0;transform:scaleX(1.5)}}"
          "@keyframes spk{0%{opacity:0;transform:translate(0,0)}10%{opacity:1}100%{opacity:0;transform:translate(var(--x),var(--y))}}"
          "@keyframes puff{0%{opacity:0;transform:scale(.3)}25%{opacity:.7}100%{opacity:0;transform:scale(2.4) translate(-16px,-10px)}}"
          "@keyframes mark{0%{transform:scaleX(0)}100%{transform:scaleX(1)}}"
          "@keyframes ht{from{opacity:.4}to{opacity:1}}"
          "@keyframes out{0%{opacity:1}100%{opacity:0}}@keyframes late{0%{opacity:0}100%{opacity:.28}}"
          "@keyframes flash{0%{opacity:0}25%{opacity:.4}100%{opacity:0}}"
          "@keyframes swing{0%{transform:rotate(-75deg);opacity:0}25%{opacity:1}60%{transform:rotate(8deg)}80%{transform:rotate(-3deg)}100%{transform:rotate(0)}}"
          "@keyframes park{0%{transform:none;opacity:1}100%{transform:translate(-6px,36px) scale(.34);opacity:.3}}"
          + WAVE_KF + "@media (prefers-reduced-motion:reduce){.x{display:none}}")
    d = ("<defs>" + mdefs(p) + tdefs(p) + helmet_def(p) + blur(p + "b1", 1.2) + blur(p + "b2", 2.4) + blur(p + "b6", 6)
         + lg(p + "sk", [(0, (ORA, 0)), (.7, (HOT, .8)), (1, ("#fff", 1))], 0, 0, 1, 0)
         + lg(p + "ln", [(0, ("#fff", 0)), (1, ("#fff", .85))], 0, 0, 1, 0)
         + lg(p + "rb", [(0, ("#2c2d31", 0)), (.4, ("#2c2d31", .8)), (1, ("#55575d", .95))], 0, 0, 1, 0)
         + rg(p + "vg", [(0, "#000", 0), (.6, "#000", .35), (1, "#000", .75)], .5, .35, .75)
         + "</defs>" + style(kf))
    g = ""
    # acte 1 : la nuit tombe sur la grille, le portique descend, 5 colonnes rouges une à une
    g += f'<rect width="300" height="300" fill="url(#{p}vg)" style="animation:on .6s ease-out both,out .9s ease-in 4.2s forwards"/>'
    lit = lambda i: f"animation:on .06s linear {.9 + i * .42:.2f}s both,off .05s linear {t_go}s forwards"  # noqa: E731
    g += (f'<g style="animation:out .7s ease-in 4.3s both"><g style="animation:down .9s cubic-bezier(.2,.9,.3,1.12) .05s both">'
          + path("M98 0V60M202 0V60", stroke="#4d5259", w=2.4) + gantry(150, 60, p, 1.3, lit) + "</g></g>")
    g += f'<rect width="300" height="300" fill="{HOT}" style="animation:flash .5s ease-out {t_go}s both;opacity:0"/>'
    # acte 2 : extinction, le kart jaillit en laissant la gomme, la fumée et des étincelles
    ky = 150
    g += (f'<g style="animation:out 1.2s ease-in {t_go + 1.2:.1f}s both">'
          + "".join(f'<rect x="-10" y="{ky + yy}" width="330" height="2.4" rx="1.2" fill="url(#{p}rb)" style="transform-origin:-10px 0;{TB}animation:mark .9s cubic-bezier(.35,.1,.65,.9) {t_go:.1f}s both"/>'
                    for yy in (58.6, 62.4)) + "</g>")
    for k in range(11):
        yy = ky - 30 + R.uniform(0, 100)
        x0 = R.uniform(-20, 170)
        g += (f'<g style="transform-origin:{f(x0)}px {f(yy)}px;{TB}animation:streak .55s ease-out {t_go + .06 + k * .04:.2f}s both;opacity:0">'
              f'<rect x="{f(x0)}" y="{f(yy)}" width="{R.randint(70, 150)}" height="{R.choice((1, 1.4, 2))}" fill="url(#{p}ln)"/></g>')
    for x in range(0, 300, 20):
        t = t_go + (x + 160) / 680 * 1.0
        for _ in range(2):
            ang = math.radians(R.uniform(165, 215))
            L = R.uniform(16, 36)
            g += (f'<g style="--x:{f(L * math.cos(ang))}px;--y:{f(L * math.sin(ang) - 6)}px;animation:spk .5s ease-out {t:.2f}s both;opacity:0">'
                  f'<path d="M{x} {ky + 60}l{f(-6 * math.cos(ang))} {f(-6 * math.sin(ang))}" stroke="{HOT}" stroke-width="1.3"/></g>')
        if x % 40 == 0:
            g += (f'<g style="transform-origin:{x}px {ky + 56}px;{TB}animation:puff 1.7s ease-out {t + .05:.2f}s both;opacity:0">'
                  f'<circle cx="{x}" cy="{ky + 56}" r="12" fill="#cfd3d9" opacity=".35" filter="url(#{p}b6)"/><circle cx="{x + 10}" cy="{ky + 51}" r="8" fill="#eef0f2" opacity=".28" filter="url(#{p}b6)"/></g>')
    g += f'<defs><g id="{p}k">{kart(0, ky, p, 1.0, blurred=True)}</g></defs>'
    car = f'<use href="#{p}k"/>'
    ghost = f'<use href="#{p}k" opacity=".18" x="-34"/><use href="#{p}k" opacity=".08" x="-70"/>'
    g += (f'<g style="animation:drive 1s cubic-bezier(.4,.05,.6,.95) {t_go}s both">{ghost}{car}'
          f'<rect x="-110" y="{ky + 34}" width="112" height="10" fill="url(#{p}sk)" opacity=".55" filter="url(#{p}b2)"/></g>')
    # acte 3 : le drapeau à damier tombe d'en haut à droite, flotte, puis se range petit dans le coin
    fl = pole(178, 170, 196, 34, p, 3.2) + flag(196.4, 35, 8, 5, 8.6, wave=3.2, droop=.5, amp=2.4, dur=.8, rot=-4)
    g += (f'<g style="transform-origin:300px 0;{TB}animation:park 1s cubic-bezier(.5,0,.3,1) 5s both">'
          f'<g style="transform-origin:178px 170px;{TB}animation:swing 1.2s cubic-bezier(.3,.7,.3,1) 3.7s both">{fl}</g></g>')
    return d + f'<g class="x">{g}</g>'  # mouvement réduit : la scène ne peut pas se figer proprement, on la cache


# ── Carte de profil : grille de départ de nuit ───────────────────────────────
def tower(x, top, p, lamp_w=40):
    g = path(f"M{x - 6} 200L{x - 2} {top}M{x + 6} 200L{x + 2} {top}", stroke="#262930", w=1.6)
    g += path("".join(f"M{f(x - 6 + 4 * (200 - y) / (200 - top))} {y}L{f(x + 6 - 4 * (200 - y - 12) / (200 - top))} {y - 12}" for y in range(200, top + 12, -12)), stroke="#1f2228", w=.8)
    g += f'<rect x="{x - lamp_w / 2}" y="{top - 14}" width="{lamp_w}" height="12" rx="1.5" fill="#15161a" stroke="{OL}" stroke-width=".8"/>'
    g += "".join(f'<rect x="{f(x - lamp_w / 2 + 3 + k * (lamp_w - 6) / 4)}" y="{top - 12}" width="{f((lamp_w - 6) / 4 - 2)}" height="8" fill="#fffaf0"/>' for k in range(4))
    g += f'<ellipse cx="{x}" cy="{top - 8}" rx="{lamp_w * .9}" ry="16" fill="#fff6e0" opacity=".3" filter="url(#{p}b6)"/>'
    g += f'<path d="M{x - lamp_w / 2} {top - 2}L{x - 160} 240H{x + 160}L{x + lamp_w / 2} {top - 2}Z" fill="url(#{p}cone)"/>'
    return g


def track_scene():
    p = "ts"
    R = random.Random(5)
    d = ("<defs>" + mdefs(p) + tdefs(p) + helmet_def(p) + blur(p + "b1", 1.2) + blur(p + "b2", 2.4) + blur(p + "b6", 7)
         + lg(p + "sky", [(0, "#03050a"), (.6, "#0a1020"), (1, "#1b1716")])
         + lg(p + "cone", [(0, ("#fff4dc", .13)), (1, ("#fff4dc", 0))])
         + lg(p + "as", [(0, "#24272d"), (1, "#0c0d10")])
         + lg(p + "tl", [(0, (LAMP, 0)), (1, (LAMP, .9))], 0, 0, 1, 0)
         + lg(p + "fd", [(0, ("#0b0c0e", 0)), (1, ("#0b0c0e", 1))])
         + lg(p + "lt", [(0, ("#fff", 0)), (.8, (HOT, .7)), (1, ("#fff", .95))], 0, 0, 1, 0)
         + noise(p + "an", .9, .9, 2, 5, (.8, .8, .85), (0, .12))
         + "</defs>" + style("@keyframes ht{from{opacity:.4}to{opacity:1}}@keyframes pass{0%,62%{transform:translateX(-520px);opacity:0}64%{opacity:1}80%{opacity:1}84%,100%{transform:translateX(560px);opacity:0}}"
                             "@keyframes fl{0%,100%{opacity:1}47%{opacity:1}48%{opacity:.75}50%{opacity:1}}"))
    g = f'<rect width="800" height="240" fill="url(#{p}sky)"/>'
    g += path("".join(f"M{R.randint(0, 800)} {R.randint(4, 64)}h.8" for _ in range(36)), stroke="#cfd6e6", w=.9, extra='opacity=".45"')
    g += '<ellipse cx="400" cy="126" rx="470" ry="42" fill="#ff8a3a" opacity=".08" filter="url(#tsb6)"/>'
    trees = "M0 124" + "".join(f"Q{x + 10} {R.randint(94, 110)} {x + 20} {R.randint(114, 122)}" for x in range(0, 800, 20)) + "V140H0Z"
    g += path(trees, "#06080c")
    # tribune et foule (petites lumières de téléphones)
    g += '<path d="M440 132L462 98H690L708 132Z" fill="#0f1217" stroke="#1d2129" stroke-width="1"/>'
    g += path("M452 116H698M446 124H704M458 107H692", stroke="#1d2129", w=.8)
    g += "".join(f'<rect x="{x}" y="{y}" width="1.8" height="1.6" fill="{R.choice(("#ffd9a0", "#fff", "#9fd0ff"))}" opacity="{R.choice((.5, .8))}"/>' for x in range(466, 690, 6) for y in (103, 111, 119, 127) if R.random() > .4)
    g += f'<g style="animation:fl 6s linear infinite">' + tower(196, 44, p) + tower(566, 34, p, 46) + "</g>"
    # piste : ligne droite des stands en légère perspective
    tr = "M-20 240L-20 168C200 150 600 150 820 160V240Z"
    g += path(tr, f"url(#{p}as)") + path(tr, extra=f'filter="url(#{p}an)"')
    g += path("M-20 168C200 150 600 150 820 160", stroke="#d8d8d8", w=1.4, extra='opacity=".55"')
    # vibreur rouge / blanc au bord
    for i in range(40):
        x = -20 + i * 21
        y = 168 - 18 * math.sin(math.pi * (x + 20) / 840) + (x / 840) * 2
        g += f'<rect x="{f(x)}" y="{f(y - 5)}" width="21" height="5" fill="{RED if i % 2 else WH}" opacity=".85"/>'
    # ligne d'arrivée à damier en perspective
    for j in range(5):
        y0, y1 = 160 + j * 16, 160 + (j + 1) * 16
        w0, w1 = 5 + j * 1.2, 5 + (j + 1) * 1.2
        for k in range(2):
            xa = 300 + j * 4 + k * w0
            g += f'<path d="M{f(xa)} {y0}L{f(xa + w0)} {y0}L{f(xa + w0 + 4 + w1 - w0)} {y1}L{f(xa + 4 + k * (w1 - w0))} {y1}Z" fill="{WH if (j + k) % 2 else INK}" opacity=".85"/>'
    # tour de chronométrage : positions et numéros (diodes ambrées)
    g += f'<rect x="268" y="150" width="8" height="14" fill="#1a1c20"/><rect x="250" y="40" width="44" height="112" rx="3" fill="#000" opacity=".5" filter="url(#{p}b2)" transform="translate(2 3)"/>'
    g += f'<rect x="250" y="40" width="44" height="112" rx="3" fill="url(#{p}cf)" stroke="{OL}" stroke-width="1"/><rect x="254" y="44" width="36" height="104" fill="#040506"/>'
    g += f'<rect x="250" y="40" width="44" height="7" rx="2" fill="url(#{p}or)"/>' + "".join(f'<rect x="{254 + k * 6}" y="49" width="3" height="3" fill="{WH if k % 2 else INK}"/>' for k in range(6))
    for i, n in enumerate(("1", "7", "3", "12", "5", "9", "4")):
        y = 64 + i * 12.4
        c = HOT if i == 0 else "#ffcf8a"
        g += f'<text x="260" y="{f(y)}" font-family="Consolas,monospace" font-weight="700" font-size="9" fill="{c}" opacity="{.95 if i < 3 else .6}">{i + 1}</text>'
        g += f'<text x="286" y="{f(y)}" font-family="Consolas,monospace" font-weight="700" font-size="9" text-anchor="end" fill="{c}" opacity="{.95 if i < 3 else .6}">{n}</text>'
    g += f'<rect x="254" y="56" width="36" height="10" fill="{HOT}" opacity=".14"/>'
    # trait lumineux d'un kart qui passe (boucle de 9 s)
    g += f'<g style="animation:pass 9s linear infinite"><rect x="140" y="196" width="220" height="4" rx="2" fill="url(#{p}lt)" filter="url(#{p}b1)"/></g>'
    # reflet des projecteurs + kart de tête
    g += '<ellipse cx="380" cy="190" rx="140" ry="14" fill="#fff4dc" opacity=".08" filter="url(#tsb6)"/>'
    g += f'<path d="M190 214Q300 200 412 200L412 208Q300 208 190 222Z" fill="url(#{p}tl)" opacity=".7" filter="url(#{p}b2)"/>'
    g += kart(400, 150, p, .95, num="1")
    g += f'<rect x="0" y="206" width="800" height="34" fill="url(#{p}fd)"/>'
    return d + g


def carbon_mat():
    p = "cm"
    return (f"<defs>{mdefs(p)}{noise(p + 'n', .8, .8, 2, 2, (1, 1, 1), (0, .05))}"
            f"{rg(p + 'v', [(0, '#000', 0), (.7, '#000', .25), (1, '#000', .7)], .5, .4, .8)}</defs>"
            f"<rect width='400' height='400' fill='url(#{p}cf)'/><rect width='400' height='400' fill='#0b0c0e' opacity='.35'/>"
            f"<rect width='400' height='400' filter='url(#{p}n)'/><rect width='400' height='400' fill='url(#{p}v)'/>")


def corner_podium():
    """Coin : podium de nuit, trophée doré à anses sur la marche 1, confettis figés, damier sur la marche."""
    p = "cp"
    R = random.Random(4)
    g = "<defs>" + mdefs(p) + blur(p + "b2", 2.4) + blur(p + "b6", 6) + lg(p + "pd", [(0, "#5d626b"), (.25, "#33363d"), (1, "#121317")]) + "</defs>"
    g += '<ellipse cx="66" cy="96" rx="58" ry="40" fill="#ffcf4a" opacity=".1" filter="url(#cpb6)"/>'
    for x, y, w, n in ((14, 100, 34, "2"), (48, 82, 36, "1"), (84, 108, 34, "3")):
        c = "#ffcf4a" if n == "1" else "#d9dde2" if n == "2" else "#e09a5a"
        g += f'<rect x="{x}" y="{y}" width="{w}" height="{140 - y}" fill="url(#{p}pd)" stroke="{OL}" stroke-width=".8"/>'
        g += f'<rect x="{x}" y="{y}" width="{w}" height="4" fill="{c}" opacity=".85"/>' + path(f"M{x} {y + .5}H{x + w}", stroke="#fff", w=.7, extra='opacity=".8"')
        g += path(f"M{x + .6} {y + 4}V140", stroke="#fff", w=.6, extra='opacity=".25"')
        g += f'<text x="{x + w / 2}" y="{y + 24}" font-family="Arial,Helvetica,sans-serif" font-weight="900" font-size="16" text-anchor="middle" fill="{c}">{n}</text>'
    # trophée
    cx = 66
    g += f'<ellipse cx="{cx}" cy="82" rx="16" ry="2.6" fill="#000" opacity=".5"/>'
    g += f'<rect x="{cx - 11}" y="72" width="22" height="9" rx="1.2" fill="#1a1b1f" stroke="{OL}" stroke-width=".6"/><rect x="{cx - 8}" y="74.6" width="16" height="3.4" fill="url(#{p}go)" opacity=".9"/>'
    g += path(f"M{cx - 4} 72L{cx - 2.4} 60H{cx + 2.4}L{cx + 4} 72Z", f"url(#{p}go)", "#4a2802", .5)
    cup = f"M{cx - 15} 30H{cx + 15}C{cx + 15} 48 {cx + 8} 58 {cx} 60C{cx - 8} 58 {cx - 15} 48 {cx - 15} 30Z"
    g += path(f"M{cx - 14} 35C{cx - 26} 34 {cx - 25} 50 {cx - 9} 51", stroke="#4a2802", w=3.4) + path(f"M{cx - 14} 35C{cx - 26} 34 {cx - 25} 50 {cx - 9} 51", stroke=f"url(#{p}go)", w=2)
    g += path(f"M{cx + 14} 35C{cx + 26} 34 {cx + 25} 50 {cx + 9} 51", stroke="#4a2802", w=3.4) + path(f"M{cx + 14} 35C{cx + 26} 34 {cx + 25} 50 {cx + 9} 51", stroke=f"url(#{p}go)", w=2)
    g += path(cup, f"url(#{p}go)", "#4a2802", .7)
    g += f'<ellipse cx="{cx}" cy="30" rx="15" ry="3.2" fill="#7a4a06" stroke="#4a2802" stroke-width=".6"/>'
    g += path(f"M{cx - 9} 35C{cx - 9} 46 {cx - 5} 53 {cx - 1} 56", stroke="#fff", w=1.6, extra='opacity=".7"')
    g += "".join(f'<rect x="{cx - 6 + k * 3}" y="{40 + j * 3}" width="3" height="3" fill="{INK}" opacity=".8"/>' for k in range(4) for j in range(3) if (k + j) % 2)
    g += f'<path d="M{cx + 10} 18l1.4 3.6 3.6 1.4-3.6 1.4-1.4 3.6-1.4-3.6-3.6-1.4 3.6-1.4z" fill="#fff"/>'
    for _ in range(14):
        x, y = R.uniform(14, 124), R.uniform(8, 96)
        if abs(x - cx) < 20 and 26 < y < 84:
            continue
        g += f'<rect x="{f(x)}" y="{f(y)}" width="{R.choice((2.2, 3))}" height="{R.choice((1.2, 1.6))}" fill="{R.choice((HOT, WH, LAMP, "#ffcf4a"))}" transform="rotate({R.randint(0, 180)} {f(x)} {f(y)})" opacity=".85"/>'
    return g, "0 0 160 140"


# ── Curseur : kart vu de dessus ───────────────────────────────────────────────
def cursor_():
    """Kart vu de dessus, nez vers le haut à gauche (pointe ≈ 4,4). Chaque élément a son propre trait (curSVG en impose un)."""
    p = "kc"
    d = ("<defs>" + lg(p + "o", [(0, "#ffd09a"), (.45, ORA), (1, "#8a3200")], 0, 0, 1, 0) + lg(p + "t", [(0, "#45474d"), (.5, "#141518"), (1, "#050506")], 0, 0, 1, 0)
         + rg(p + "h", [(0, "#ffffff", 1), (.6, "#e6e2da", 1), (1, "#8a847a", 1)], .4, .35, .6) + "</defs>")
    g = '<g transform="rotate(-45 14 14)">'
    # pneus
    for x, y, w, h in ((5, 5.4, 4, 6), (19, 5.4, 4, 6), (3.4, 17.6, 5.2, 8.2), (19.4, 17.6, 5.2, 8.2)):
        g += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.3" fill="url(#{p}t)" stroke="{OL}" stroke-width=".8"/>'
        g += f'<path d="M{x + w * .3} {y + 1}V{y + h - 1}" stroke="#6b6e74" stroke-width=".5" fill="none"/>'
    g += f'<path d="M8.6 8.4H19.4M8.6 21.6H19.4" stroke="#c9cdd2" stroke-width="1.1" fill="none"/>'
    # nez pointu (la pointe est le point chaud)
    g += f'<path d="M14 .6L18.4 6.4L17.6 10H10.4L9.6 6.4Z" fill="url(#{p}o)" stroke="{OL}" stroke-width=".8"/>'
    g += f'<path d="M14 .6L15.2 9.6H12.8Z" fill="{INK}" stroke="none"/>'
    # coque et pontons
    g += f'<path d="M10 10.4H18L19.6 22.6Q14 24.4 8.4 22.6Z" fill="url(#{p}o)" stroke="{OL}" stroke-width=".8"/>'
    g += f'<path d="M10.6 12.6L8.9 21.4M17.4 12.6L19.1 21.4" stroke="{WH}" stroke-width="1" fill="none"/>'
    # casque
    g += f'<circle cx="14" cy="16.6" r="3.3" fill="url(#{p}h)" stroke="{OL}" stroke-width=".7"/><path d="M11.8 14.6Q14 13 16.2 14.6" stroke="{INK}" stroke-width="1.3" fill="none"/>'
    g += f'<rect x="10.6" y="24.6" width="6.8" height="1.8" rx=".8" fill="#b9bec5" stroke="{OL}" stroke-width=".5"/>'
    g += f'<path d="M13.4 2.4L11.4 7.6" stroke="#fff" stroke-width=".7" fill="none" opacity=".85"/>'
    return f"<g>{d}{g}</g></g>"


# ── Traînée : traces de gomme orientées ──────────────────────────────────────
def tire_mark(var=0):
    """Deux traces de pneus arrière, orientées vers la droite : gomme qui s'estompe vers l'arrière, bord clair (lisible sur fond sombre)."""
    g = ('<defs><linearGradient id="m" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3a3c41" stop-opacity="0"/>'
         '<stop offset=".45" stop-color="#55585e" stop-opacity=".75"/><stop offset="1" stop-color="#8a8d94" stop-opacity="1"/></linearGradient>'
         '<radialGradient id="s"><stop offset="0" stop-color="#d5d8de" stop-opacity=".55"/><stop offset="1" stop-color="#d5d8de" stop-opacity="0"/></radialGradient></defs>')
    off = (0, .5, -.4)[var]
    for y in (-6 + off, 3.4 - off):
        g += f'<rect x="-12" y="{y}" width="24" height="2.8" rx="1.2" fill="url(#m)"/>'
        g += f'<path d="M-4 {f(y + .5)}H11" stroke="#1d1e22" stroke-width=".7" opacity=".9"/>'
        g += f'<path d="M0 {f(y + 2.4)}H11.4" stroke="#c9ccd2" stroke-width=".35" opacity=".8"/>'
    if var == 2:
        g += '<circle cx="-4" cy="-1" r="7.5" fill="url(#s)"/>'
        g += f'<circle cx="10.6" cy="-4.8" r=".8" fill="{HOT}"/><circle cx="8" cy="7.2" r=".6" fill="{HOT}"/>'
    return sprite(g)


def build():
    tr, pl, pc, pg = truss(), piece_left(), piece_center(), piece_right()
    ts = track_scene()
    cp = corner_podium()
    glint = ("linear-gradient(100deg,#0000 45%,#ffb34710 49%,#ffffff18 50%,#ffb34710 51%,#0000 55%) 0 0/100% 100% no-repeat;"
             "left:-100%;right:-100%;transform:translateX(-35%)")
    css = [
        frame_css("po-damier", frame(), glow="#ff7a1a33"),
        pframe2("po-grille", [(pl[0], pl[1], "left", "128px"), (pc[0], pc[1], "center", "150px"), (pg[0], pg[1], "right", "128px"), (tr[0], tr[1], "center", "100%")],
                116, 12, sides=[(side_tape(230), "0 0 16 230", "right", 16, 230, 100)], bot=(*bottom_tires(), 82, 72), glow="#ff7a1a22"),
        pfx_css("po-depart", scene()),
        f":root{{--po-sc:{scene_svg(ts)}}}",
        pcard_css("po-circuit", "var(--po-sc)", svg(carbon_mat(), "0 0 400 400", "preserveAspectRatio='xMidYMid slice'"), "#0b0c0e",
                  corner=svg(cp[0], cp[1]), corner_size="124px auto", glint=glint,
                  glint_kf="@keyframes pcdpo{0%,70%{transform:translateX(-35%)}100%{transform:translateX(35%)}}", glint_run="pcdpo 8s cubic-bezier(.5,0,.3,1) infinite"),
        '.banner.bn-po-circuit{background:var(--po-sc) center/cover no-repeat}',
        name_css("po-pole", "#fff1dc", "0 1px 0 #5a1d00,0 0 4px #ffb347,0 0 12px #ff7a1acc,0 0 26px #ff2a1f66",
                 "0%,86%,100%{opacity:1}88%{opacity:.7}90%{opacity:1}92%{opacity:.8}"),
    ]
    return {
        "css": "\n".join(css),
        "curs": {"po-monoplace": [cursor_(), 4, 4]},
        "trails": {"po-vitesse": {"sprites": [tire_mark(0), tire_mark(1), tire_mark(2)], "size": [20, 26], "vx": [0, 0], "vy": [0, 0], "life": [1000, 1500],
                                  "orient": True, "seq": True, "blend": "source-over", "alpha": .85, "shrink": 0}},
        "labels": {"frame": [["po-damier", "Drapeau à damier"]], "pframe": [["po-grille", "Grille de départ"]], "effect": [["po-depart", "Extinction des feux"]],
                   "pcard": [["po-circuit", "Ligne droite des stands"]], "banner": [["po-circuit", "Circuit de nuit"]], "name": [["po-pole", "Feu de la pole"]],
                   "cur": [["po-monoplace", "Kart de course"]], "trail": [["po-vitesse", "Traces de gomme"]]},
        "packs": {"pole-position": ["Grand Prix de nuit", "Karting sous les projecteurs : drapeau à damier, feux de départ, kart, podium et traces de gomme."]},
        "hero": {"pole-position": ["bn-po-circuit", "Nouveau"]},
        "en": {"Drapeau à damier": "Chequered flag", "Grille de départ": "Starting grid", "Extinction des feux": "Lights out",
               "Ligne droite des stands": "Pit straight", "Circuit de nuit": "Night circuit", "Feu de la pole": "Pole glow",
               "Kart de course": "Racing kart", "Traces de gomme": "Rubber marks", "Nouveau": "New", "Grand Prix de nuit": "Night Grand Prix",
               "Karting sous les projecteurs : drapeau à damier, feux de départ, kart, podium et traces de gomme.":
                   "Karting under floodlights: chequered flag, start lights, kart, podium and rubber marks."},
    }


if __name__ == "__main__":
    write("pole-position", "pack_pole_position.py", build())
