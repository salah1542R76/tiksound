"""Pack « Rétrofuturisme » (Retro Future) : science-fiction des années 50–60. Casque de pilote spatial chromé (bulle de verre,
col riveté, antennes à ampoules), tableau de bord de cockpit (cadrans, écran cathodique, réservoir, radar), saut en hyperespace,
station orbitale en anneau. Traînée = flammes de propulsion orientées. Créations originales.
Écrit packs/retro-future.js. Lancer : .venv/Scripts/python.exe tools/pack_retro_future.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_b import (banner_css, blur, crm, f, frame_css, lg, mix, name_css, path, pfx_css, pframe_css, poly, rg, spark,  # noqa: E402
                     sprite, style, write)

OL = "#0c1418"
TEAL, TEAL_D, CREAM, ORA, CRT, BULB, HOLO = "#36b5ad", "#145a5a", "#f3e7c9", "#ff7a3a", "#7dffb0", "#ff4a3a", "#7ff3ff"


def cdefs(p):
    return (lg(p + "ch", [(0, "#ffffff"), (.18, "#c9d3dc"), (.4, "#5d6b78"), (.55, "#e6edf2"), (.8, "#7d8a96"), (1, "#3a4550")])
            + lg(p + "cv", [(0, "#ffffff"), (.2, "#c9d3dc"), (.45, "#5d6b78"), (.6, "#e6edf2"), (.85, "#7d8a96"), (1, "#3a4550")], 0, 0, 1, 0)
            + lg(p + "te", [(0, "#7fe0d6"), (.4, TEAL), (1, TEAL_D)])
            + lg(p + "cr", [(0, "#fffaf0"), (.5, CREAM), (1, "#c9b78e")])
            + rg(p + "bu", [(0, "#fff4d0", 1), (.35, BULB, 1), (1, "#6a0a06", 1)], .4, .35, .6)
            + rg(p + "bh", [(0, BULB, .6), (1, BULB, 0)])
            + rg(p + "crt", [(0, "#1f5a3a", 1), (.7, "#0b2a1c", 1), (1, "#04120c", 1)], .5, .45, .6)
            + blur(p + "b1", 1.2))


def rivets(pts, r=.9):
    return "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="#e6edf2" stroke="{OL}" stroke-width=".35"/>' for x, y in pts)


def bulb(x, y, r, p, dur=1.6, delay=0):
    return (f'<g style="animation:blink {dur}s ease-in-out {delay}s infinite"><circle cx="{f(x)}" cy="{f(y)}" r="{f(r * 3)}" fill="url(#{p}bh)"/></g>'
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="url(#{p}bu)" stroke="{OL}" stroke-width=".5"/><circle cx="{f(x - r * .35)}" cy="{f(y - r * .35)}" r="{f(r * .28)}" fill="#fff"/>')


KF0 = ("@keyframes blink{0%,100%{opacity:.2}50%{opacity:1}}@keyframes shine{0%{transform:translateX(-60px)}60%,100%{transform:translateX(80px)}}"
       "@keyframes needle{0%,100%{transform:rotate(-30deg)}40%{transform:rotate(25deg)}70%{transform:rotate(5deg)}}@keyframes spin{to{transform:rotate(1turn)}}")


# ── Avatar : casque bulle ───────────────────────────────────────────────────
def frame():
    p = "fc"
    g = "<defs>" + cdefs(p) + lg(p + "gl", [(0, ("#ffffff", 0)), (.5, ("#ffffff", .55)), (1, ("#ffffff", 0))], 0, 0, 1, 0) + "</defs>" + style(KF0)
    # verre de la bulle : reflets fins (n'occulte pas le visage)
    g += f'<circle cx="50" cy="50" r="55" fill="none" stroke="{HOLO}" stroke-width="1" opacity=".55"/>'
    g += path("M12 30A44 44 0 0 1 40 8", stroke="#fff", w=3, extra='opacity=".7"') + path("M8 44A44 44 0 0 1 10 36", stroke="#fff", w=2, extra='opacity=".6"')
    g += path("M86 74A44 44 0 0 1 72 88", stroke="#fff", w=1.4, extra='opacity=".35"')
    g += (f'<clipPath id="{p}gc"><circle cx="50" cy="50" r="55"/></clipPath><g clip-path="url(#{p}gc)" opacity=".5">'
          f'<g style="animation:shine 5s ease-in-out infinite"><rect x="0" y="-20" width="16" height="140" fill="url(#{p}gl)" transform="rotate(25 50 50)"/></g></g>')
    # antennes chromées à ampoule
    for side in (-1, 1):
        bx, by = 50 + side * 46, 22
        tx, ty = 50 + side * 62, -10
        g += path(f"M{bx} {by}L{tx} {ty}", stroke=OL, w=3) + path(f"M{bx} {by}L{tx} {ty}", stroke=f"url(#{p}cv)", w=1.8)
        g += path(f"M{f(bx - 6)} {f(by + 2)}h12v7h-12Z", f"url(#{p}ch)", OL, .7) + path(f"M{f(bx - 5)} {f(by + 4)}h10", stroke=TEAL, w=1.2)
        g += bulb(tx, ty, 3.6, p, 1.4 + (side > 0) * .5, -side * .3)
    # col riveté (bas, ~1/3 du tour)
    g += path(crm([(6, 78), (22, 98), (50, 106), (78, 98), (94, 78), (100, 86), (82, 110), (50, 120), (18, 110), (0, 86)], True, 1 / 6), f"url(#{p}ch)", OL, 1.1)
    g += path(crm([(4, 84), (22, 103), (50, 112), (78, 103), (96, 84)], False), stroke=f"url(#{p}te)", w=4.6)
    g += path(crm([(4, 84), (22, 103), (50, 112), (78, 103), (96, 84)], False), stroke="#bff2ec", w=.6, extra='opacity=".8"')
    g += rivets([(14, 96), (30, 106), (50, 110.5), (70, 106), (86, 96)], 1.1)
    g += path(crm([(8, 80), (24, 99), (50, 107), (76, 99), (92, 80)], False), stroke="#fff", w=.8, extra='opacity=".8"')
    # petite plaque avec voyants
    g += path("M40 112h20v7H40Z", "#1a2228", OL, .7) + bulb(45, 115.5, 1.4, p, 1, 0) + f'<circle cx="51" cy="115.5" r="1.4" fill="{CRT}"/><circle cx="56" cy="115.5" r="1.4" fill="{ORA}"/>'
    g += spark(104, 36, 2.6, "#fff", 'style="animation:tw 2.4s ease-in-out infinite"') + spark(-6, 50, 2, HOLO, 'style="animation:tw 3s ease-in-out -1s infinite"')
    return g


# ── Cadre de profil : tableau de bord ──────────────────────────────────────
def console_band(w, p):
    g = path(f"M0 4H{w}V30H0Z", f"url(#{p}te)", OL, .9) + path(f"M0 5H{w}", stroke="#bff2ec", w=.8, extra='opacity=".8"')
    g += path(f"M0 30H{w}V36H0Z", f"url(#{p}ch)", OL, .8)
    g += rivets([(x, 33) for x in range(6, w, 14)], .8)
    return g


def gauge(cx, cy, r, p, dur=3, delay=0):
    g = f'<circle cx="{cx}" cy="{cy}" r="{f(r + 2)}" fill="url(#{p}ch)" stroke="{OL}" stroke-width=".8"/>'
    g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}cr)" stroke="{OL}" stroke-width=".6"/>'
    ticks = "".join(f"M{f(cx + r * .78 * math.cos(math.radians(a)))} {f(cy + r * .78 * math.sin(math.radians(a)))}L{f(cx + r * .92 * math.cos(math.radians(a)))} {f(cy + r * .92 * math.sin(math.radians(a)))}" for a in range(-210, 31, 30))
    g += path(ticks, stroke="#3a3020", w=.6) + path(f"M{f(cx + r * .8 * math.cos(math.radians(-30)))} {f(cy + r * .8 * math.sin(math.radians(-30)))}A{f(r * .8)} {f(r * .8)} 0 0 1 {f(cx + r * .8)} {f(cy + r * .5 * .8)}", stroke=BULB, w=1.2)
    g += (f'<g style="transform-origin:{cx}px {cy}px;transform-box:view-box;animation:needle {dur}s ease-in-out {delay}s infinite">'
          + path(f"M{cx} {f(cy + r * .15)}L{cx} {f(cy - r * .78)}", stroke=ORA, w=1.1) + "</g>")
    g += f'<circle cx="{cx}" cy="{cy}" r="1.4" fill="#2a2a2a"/>' + path(f"M{f(cx - r * .6)} {f(cy - r * .55)}A{r} {r} 0 0 1 {f(cx + r * .2)} {f(cy - r * .8)}", stroke="#fff", w=1, extra='opacity=".7"')
    return g


def crt(x, y, w, h, p):
    g = path(f"M{x - 3} {y - 3}h{w + 6}v{h + 6}h{-(w + 6)}Z", f"url(#{p}ch)", OL, .9)
    g += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="url(#{p}crt)" stroke="{OL}" stroke-width=".7"/>'
    grid = "".join(f"M{x + k * w / 6} {y + 2}v{h - 4}" for k in range(1, 6)) + "".join(f"M{x + 2} {y + k * h / 4}h{w - 4}" for k in range(1, 4))
    g += path(grid, stroke=CRT, w=.3, extra='opacity=".35"')
    wave = "M" + "L".join(f"{f(x + 2 + i * (w - 4) / 40)} {f(y + h / 2 + h * .32 * math.sin(i * .62) * math.sin(i * .11 + .4))}" for i in range(41))
    g += f'<clipPath id="{p}cc"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5"/></clipPath><g clip-path="url(#{p}cc)">'
    g += f'<g style="animation:scan 2.4s linear infinite">{path(wave, stroke=CRT, w=1.2)}</g>'
    g += f'<rect x="{x}" y="{y}" width="{w}" height="3" fill="{CRT}" opacity=".18" style="animation:sweep 3s linear infinite"/></g>'
    g += path(f"M{x + 3} {y + 4}Q{x + w * .3} {y + 1.6} {x + w * .6} {y + 3}", stroke="#fff", w=1, extra='opacity=".4"')
    return g


def toggles(x, y, n, p):
    g = ""
    for i in range(n):
        cx = x + i * 7
        up = i % 3 != 1
        g += f'<rect x="{cx - 2.4}" y="{y}" width="4.8" height="6" rx="1" fill="#1a2228" stroke="{OL}" stroke-width=".5"/>'
        g += path(f"M{cx} {y + 3}L{cx + (0 if up else 0)} {y - 3 if up else y + 9}", stroke=f"url(#{p}cv)", w=1.6) + f'<circle cx="{cx}" cy="{y - 3 if up else y + 9}" r="1.3" fill="{CREAM}" stroke="{OL}" stroke-width=".4"/>'
    return g


PKF = KF0 + "@keyframes scan{0%{transform:translateX(0)}100%{transform:translateX(-8px)}}@keyframes sweep{0%{transform:translateY(0)}100%{transform:translateY(40px)}}"


def piece_center():
    p = "pc"
    g = "<defs>" + cdefs(p) + "</defs>" + style(PKF)
    g += path("M58 4H162V54Q162 62 154 62H66Q58 62 58 54Z", f"url(#{p}te)", OL, 1) + path("M58 30H162V36H58Z", f"url(#{p}ch)", OL, .6) + path("M60 31H160", stroke="#bff2ec", w=.6, extra='opacity=".7"')
    g += crt(76, 10, 68, 40, p)
    g += toggles(66, 54, 4, p) + toggles(134, 54, 4, p)
    g += bulb(110, 56, 2.2, p, 1.2) + rivets([(62, 34), (158, 34), (62, 58), (158, 58)])
    return g, "0 0 220 84"


def piece_left():
    p = "pl"
    g = "<defs>" + cdefs(p) + "</defs>" + style(PKF)
    g += console_band(190, p)
    # réservoir cylindrique horizontal (comme un caisson à oxygène)
    g += path("M10 8H110Q118 8 118 22Q118 36 110 36H10Q2 36 2 22Q2 8 10 8Z", f"url(#{p}ch)", OL, 1)
    g += path("M20 8V36M100 8V36", stroke="#3a4550", w=1.6) + path("M10 12H110", stroke="#fff", w=1.2, extra='opacity=".8"')
    g += path("M34 14H86V30H34Z", "#14202a", OL, .7) + path("M38 22" + "".join(f"L{38 + i * 3} {22 + (3 if i % 2 else -3)}" for i in range(1, 16)), stroke=CRT, w=.8, extra='style="animation:blink 2s linear infinite"')
    g += rivets([(14, 12), (14, 32), (106, 12), (106, 32)])
    # tuyaux et volant de vanne
    g += path("M118 22H136Q144 22 144 30V60", stroke=OL, w=6) + path("M118 22H136Q144 22 144 30V60", stroke=f"url(#{p}cv)", w=4.4)
    g += (f'<g style="transform-origin:144px 50px;transform-box:view-box;animation:spin 12s linear infinite">'
          f'<circle cx="144" cy="50" r="8" fill="none" stroke="{BULB}" stroke-width="2.4"/>' + path("M136 50H152M144 42V58", stroke=BULB, w=1.6) + "</g>")
    g += f'<circle cx="144" cy="50" r="2" fill="url(#{p}ch)" stroke="{OL}" stroke-width=".5"/>'
    g += gauge(172, 20, 10, p, 4, -2)
    return g, "0 0 190 84"


def piece_right():
    p = "pr"
    g = "<defs>" + cdefs(p) + "</defs>" + style(PKF + "@keyframes dish{0%,100%{transform:rotate(-18deg)}50%{transform:rotate(18deg)}}")
    g += console_band(190, p)
    # radar parabolique qui balaie
    g += path("M150 36V54", stroke=OL, w=4) + path("M150 36V54", stroke=f"url(#{p}cv)", w=2.6) + path("M140 56H160L156 50H144Z", f"url(#{p}ch)", OL, .7)
    dish = (path("M132 8Q150 34 168 8Q150 18 132 8Z", f"url(#{p}cr)", OL, .9) + path("M150 16V2", stroke="#3a4550", w=1) + bulb(150, 2, 1.8, p, 1)
            + path("M136 10Q150 26 164 10", stroke="#fff", w=.6, extra='opacity=".6"'))
    g += f'<g style="transform-origin:150px 30px;transform-box:view-box;animation:dish 5s ease-in-out infinite">{dish}</g>'
    g += gauge(30, 20, 10, p, 2.8, -.5) + gauge(60, 20, 7, p, 2.2, -1.4)
    g += toggles(86, 14, 5, p) + bulb(124, 18, 2, p, 1.7, -.6) + bulb(176, 18, 2, p, 1.1, -.2)
    return g, "0 0 190 84"


def side_pipe(h, p):
    d = "<defs>" + cdefs(p) + lg(p + "fd", [(0, ("#fff", 1)), (.75, ("#fff", .4)), (1, ("#fff", 0))]) + "</defs>"
    g = f'<mask id="{p}m"><rect width="14" height="{h}" fill="url(#{p}fd)"/></mask><g mask="url(#{p}m)">'
    g += path(f"M7 0V{h * .35}Q7 {h * .4} 4 {h * .43}V{h}", stroke=OL, w=4) + path(f"M7 0V{h * .35}Q7 {h * .4} 4 {h * .43}V{h}", stroke=f"url(#{p}cv)", w=2.8)
    for y in (h * .12, h * .3, h * .6):
        g += path(f"M2 {f(y)}h10v4h-10Z", f"url(#{p}ch)", OL, .5)
    return d + g + "</g>"


def side_wire(h, p):
    d = "<defs>" + cdefs(p) + "</defs>" + style(KF0)
    g = path(f"M8 0C4 {h * .2} 11 {h * .35} 7 {h * .55}", stroke="#2a3238", w=1.2)
    return d + g + bulb(7, h * .55 + 3, 2.2, p, 1.3)


def bottom_gauge():
    p = "bg"
    g = "<defs>" + cdefs(p) + "</defs>" + style(KF0)
    g += path("M20 76V60Q20 52 28 52H44", stroke=OL, w=6) + path("M20 76V60Q20 52 28 52H44", stroke=f"url(#bgcv)", w=4.4)
    g += gauge(52, 40, 15, p, 3.4) + bulb(70, 62, 2.2, p, 1.5)
    return g, "0 0 86 76"


# ── Effet : saut en hyperespace ─────────────────────────────────────────────
def scene():
    p = "sc"
    R = random.Random(12)
    vx, vy = 222, 74
    kf = ("@keyframes appear{0%{opacity:0}100%{opacity:1}}@keyframes warp{0%{transform:scale(.05);opacity:0}15%{opacity:1}100%{transform:scale(1);opacity:0}}"
          "@keyframes ring{0%{transform:scale(.1);opacity:0}20%{opacity:.8}100%{transform:scale(2.6);opacity:0}}@keyframes flash{0%{opacity:0}20%{opacity:.85}100%{opacity:0}}"
          "@keyframes shake{0%,100%{transform:translate(0,0)}25%{transform:translate(1.5px,-1px)}50%{transform:translate(-1px,1.5px)}75%{transform:translate(1px,1px)}}"
          "@keyframes out{0%,80%{opacity:1}100%{opacity:0}}@keyframes late{0%{opacity:0}100%{opacity:.28}}@keyframes orbit{to{transform:rotate(1turn)}}")
    d = ("<defs>" + lg(p + "st", [(0, ("#ffffff", 0)), (.7, (HOLO, .7)), (1, ("#ffffff", 1))], 0, 0, 1, 0) + rg(p + "core", [(0, "#ffffff", 1), (.3, HOLO, .7), (1, "#3a5aff", 0)])
         + rg(p + "pl", [(0, "#ffd9a0", 1), (.7, ORA, 1), (1, "#7a2a10", 1)], .35, .35, .7) + blur(p + "b4", 4) + "</defs>" + style(kf))
    tb = "transform-box:view-box;"
    g = '<g style="animation:out 4.8s ease-out forwards">'
    # étoiles qui apparaissent
    stars = "".join(f'<circle cx="{R.randint(100, 300)}" cy="{R.randint(0, 150)}" r="{R.choice((.8, 1.1, 1.5))}" fill="#fff"/>' for _ in range(26))
    g += f'<g style="animation:appear 1s ease-out both">{stars}</g>'
    # traits d'étoiles qui s'étirent depuis le point de fuite
    for i in range(40):
        a = R.uniform(0, 360)
        r0, r1 = R.uniform(10, 40), R.uniform(150, 260)
        x0, y0 = vx + r0 * math.cos(math.radians(a)), vy + r0 * math.sin(math.radians(a))
        x1, y1 = vx + r1 * math.cos(math.radians(a)), vy + r1 * math.sin(math.radians(a))
        if y1 > 170 and x1 < 170:
            continue
        col = (HOLO, "#ffffff", "#b8a8ff")[i % 3]
        g += (f'<g style="transform-origin:{vx}px {vy}px;{tb}animation:warp {R.uniform(.7, 1.1):.2f}s ease-in {1 + R.uniform(0, 1.6):.2f}s both">'
              f'<path d="M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}" stroke="{col}" stroke-width="{R.choice((1, 1.4, 2))}" opacity=".9"/></g>')
    # anneaux du tunnel
    for i in range(5):
        g += f'<ellipse cx="{vx}" cy="{vy}" rx="40" ry="30" fill="none" stroke="{HOLO}" stroke-width="2" style="transform-origin:{vx}px {vy}px;{tb}animation:ring 1.2s ease-in {1.4 + i * .35:.2f}s both;opacity:0"/>'
    g += f'<circle cx="{vx}" cy="{vy}" r="40" fill="url(#{p}core)" style="animation:appear .6s ease-out 1s both"/>'
    g += f'<rect width="300" height="180" fill="#dff8ff" filter="url(#{p}b4)" style="animation:flash .7s ease-out 3.1s both;opacity:0"/>'
    g += "</g>"
    planet = (f'<circle cx="272" cy="26" r="10" fill="url(#{p}pl)"/>' + f'<ellipse cx="272" cy="26" rx="18" ry="4.4" fill="none" stroke="{CREAM}" stroke-width="1.4" transform="rotate(-18 272 26)"/>')
    g += f'<g style="animation:late 1s ease-out 4.4s both">{planet}</g>'
    return d + g


# ── Bandeau : station orbitale ──────────────────────────────────────────────
def banner():
    p = "bn"
    R = random.Random(5)
    kf = (KF0 + "@keyframes tw2{0%,100%{opacity:.3}50%{opacity:1}}@keyframes ship{0%{transform:translate(0,0)}100%{transform:translate(-150px,24px)}}"
          "@keyframes ringrot{to{transform:rotate(1turn)}}@keyframes glow{0%,100%{opacity:.6}50%{opacity:1}}")
    d = ("<defs>" + cdefs(p) + lg(p + "sky", [(0, "#03060f"), (.6, "#0b1430"), (1, "#1a2348")])
         + rg(p + "pla", [(0, "#ffcf8a", 1), (.45, ORA, 1), (.8, "#7a2a20", 1), (1, "#2a0a10", 1)], .35, .3, .75)
         + rg(p + "atm", [(0, HOLO, 0), (.86, HOLO, 0), (.93, HOLO, .45), (1, HOLO, 0)]) + rg(p + "neb", [(0, "#6a3aff", .35), (1, "#6a3aff", 0)])
         + blur(p + "b3", 3) + "</defs>" + style(kf))
    g = f'<rect width="800" height="240" fill="url(#{p}sky)"/><ellipse cx="620" cy="60" rx="220" ry="90" fill="url(#{p}neb)"/>'
    g += "".join(f'<circle cx="{R.randint(0, 800)}" cy="{R.randint(0, 240)}" r="{R.choice((.5, .8, 1.2))}" fill="#fff" opacity="{R.choice((.4, .7, 1))}"'
                 + (f' style="animation:tw2 {R.randint(2, 5)}s ease-in-out {-R.randint(0, 4)}s infinite"' if R.random() < .3 else "") + "/>" for _ in range(90))
    # planète géante en bas à gauche, anneaux
    g += f'<circle cx="130" cy="300" r="180" fill="url(#{p}pla)"/><circle cx="130" cy="300" r="194" fill="url(#{p}atm)"/>'
    g += path("M-60 200Q130 150 340 230", stroke=CREAM, w=3, extra='opacity=".55"') + path("M-60 210Q130 166 340 240", stroke=CREAM, w=1.2, extra='opacity=".35"')
    g += path("M20 180Q90 150 180 160", stroke="#fff", w=3, extra='opacity=".25"')
    # station : axe central + roue
    cx, cy = 430, 112
    g += path(f"M{cx} 20V210", stroke=OL, w=10) + path(f"M{cx} 20V210", stroke=f"url(#{p}cv)", w=7.6)
    g += f'<ellipse cx="{cx}" cy="{cy}" rx="170" ry="52" fill="none" stroke="{OL}" stroke-width="20"/>'
    g += f'<ellipse cx="{cx}" cy="{cy}" rx="170" ry="52" fill="none" stroke="url(#{p}ch)" stroke-width="17"/>'
    g += f'<ellipse cx="{cx}" cy="{cy}" rx="170" ry="52" fill="none" stroke="{TEAL}" stroke-width="3" stroke-dasharray="20 8"/>'
    win = "".join(f'<circle cx="{f(cx + 170 * math.cos(math.radians(a)))}" cy="{f(cy + 52 * math.sin(math.radians(a)))}" r="2" fill="#ffe7a0"/>' for a in range(0, 360, 12) if math.sin(math.radians(a)) > -.2)
    g += f'<g style="animation:glow 3s ease-in-out infinite">{win}</g>'
    g += path("".join(f"M{cx} {cy}L{f(cx + 166 * math.cos(math.radians(a)))} {f(cy + 50 * math.sin(math.radians(a)))}" for a in (20, 160, 270)), stroke="#5d6b78", w=3)
    # moyeu
    g += f'<ellipse cx="{cx}" cy="{cy}" rx="34" ry="34" fill="url(#{p}ch)" stroke="{OL}" stroke-width="2"/>'
    g += f'<ellipse cx="{cx}" cy="{cy}" rx="24" ry="24" fill="url(#{p}te)" stroke="{OL}" stroke-width="1.2"/>'
    g += "".join(f'<circle cx="{f(cx + 15 * math.cos(math.radians(a)))}" cy="{f(cy + 15 * math.sin(math.radians(a)))}" r="3" fill="#bff8ff" stroke="{OL}" stroke-width=".6"/>' for a in range(0, 360, 60))
    g += path(f"M{cx - 20} {cy - 22}A30 30 0 0 1 {cx + 10} {cy - 30}", stroke="#fff", w=2, extra='opacity=".7"')
    # avant de la roue (passe devant l'axe)
    g += path(f"M{cx - 170} {cy}A170 52 0 0 0 {cx + 170} {cy}", stroke=OL, w=20) + path(f"M{cx - 170} {cy}A170 52 0 0 0 {cx + 170} {cy}", stroke=f"url(#{p}ch)", w=17)
    g += path(f"M{cx - 170} {cy}A170 52 0 0 0 {cx + 170} {cy}", stroke=TEAL, w=3, extra='stroke-dasharray="20 8"')
    g += f'<g style="animation:glow 2.6s ease-in-out infinite">' + "".join(f'<circle cx="{f(cx + 170 * math.cos(math.radians(a)))}" cy="{f(cy + 52 * math.sin(math.radians(a)))}" r="2.2" fill="#ffe7a0"/>' for a in range(6, 180, 12)) + "</g>"
    for x, y in ((cx, 18), (cx, 212)):
        g += bulb(x, y, 3.4, p, 1.4)
    # navette qui approche avec flamme
    ship = (path("M0 0L22-6L30 0L22 6Z", f"url(#{p}cr)", OL, 1) + path("M8-3L4-9L12-4M8 3L4 9L12 4", f"url(#{p}te)", OL, .8)
            + f'<circle cx="21" cy="0" r="2" fill="{HOLO}" stroke="{OL}" stroke-width=".5"/>' + path("M0 0L-14-2.4L-20 0L-14 2.4Z", ORA, extra='opacity=".9"') + path("M0 0L-8 0", stroke="#fff6c8", w=2))
    g += f'<g style="animation:ship 18s linear infinite alternate"><g transform="translate(740 60) scale(-1.4 1.4)">{ship}</g></g>'
    return d + g


def cursor_():
    """Fusée rétro à ailerons et hublot, nez vers le haut à gauche (pointe = nez)."""
    p = "rfc"
    o = "#2a1408"
    d = ("<defs>" + lg(p + "b", [(0, "#ffffff"), (.35, CREAM), (.75, "#c9b78e"), (1, "#7a6644")], 0, 0, 1, 0)
         + lg(p + "r", [(0, "#ffb0a0"), (.4, BULB), (1, "#7a0a06")], 0, 0, 1, 0)
         + lg(p + "f", [(0, ("#fff6c8", 1)), (.4, (ORA, 1)), (1, (BULB, 0))]) + "</defs>")
    g = '<g transform="rotate(-45 14 14)">'
    g += path("M11 19.4Q14 28.4 17 19.4Z", f"url(#{p}f)") + path("M12.6 19.4Q14 24 15.4 19.4Z", "#fff")
    g += path("M9.2 12.4L4.8 19.6L5.2 22.6L9.4 19.6ZM18.8 12.4L23.2 19.6L22.8 22.6L18.6 19.6Z", f"url(#{p}r)", o, .6)
    g += path("M14 1C18.4 4.6 19.4 10 19 17.4H9C8.6 10 9.6 4.6 14 1Z", f"url(#{p}b)", o, .7)
    g += path("M14 1C16.4 2.9 17.6 4.6 18.1 6.4H9.9C10.4 4.6 11.6 2.9 14 1Z", f"url(#{p}r)", o, .6)
    g += path("M14 16V23.4", stroke=BULB, w=1.6) + path("M10.4 17.4H17.6L16.8 19.8H11.2Z", "#5d6b78", o, .5)
    g += f'<circle cx="14" cy="10.6" r="2.9" fill="#e6edf2" stroke="{o}" stroke-width=".5"/><circle cx="14" cy="10.6" r="2" fill="{TEAL}"/><circle cx="13.3" cy="9.9" r=".7" fill="#fff"/>'
    g += path("M10.6 6.6Q9.8 10.6 10 16.4", stroke="#fff", w=.8, extra='opacity=".95"')
    return f'<g stroke="none">{d}{g}</g></g>'

def flame(c1, c2):
    d = lg("fl", [(0, (c2, 0)), (.5, (c2, .8)), (1, (c1, 1))], 0, 0, 1, 0)
    return sprite(f"<defs>{d}</defs>" + f'<path d="M10 0C6-5 0-6-12 0C0 6 6 5 10 0Z" fill="url(#fl)"/><path d="M10 0C8-2.4 4-2.6-3 0C4 2.6 8 2.4 10 0Z" fill="#fff" opacity=".85"/>')


def build():
    pl, pc, pr = piece_left(), piece_center(), piece_right()
    css = [
        frame_css("rf-casque", frame(), glow="#7ff3ff66"),
        pframe_css("rf-cockpit", [(pc[0], pc[1], "center", 220), (pl[0], pl[1], "left", 190), (pr[0], pr[1], "right", 190)], 84, 0,
                   sides=((side_pipe(220, "sp"), "0 0 14 220"), (side_wire(120, "sw"), "0 0 14 120"), 14, 220, 80), bot=(*bottom_gauge(), 86, 76), glow="#36b5ad55"),
        pfx_css("rf-hyperespace", scene()),
        banner_css("rf-station", banner()),
        name_css("rf-holo", "#c8fbff", f"0 0 2px #fff,0 0 7px {HOLO},0 0 16px #36b5adaa,0 2px 0 #0b3a44", "0%,100%{opacity:.95}46%{opacity:.95}48%{opacity:.6}50%{opacity:1}52%{opacity:.75}54%{opacity:.95}"),
    ]
    return {
        "css": "\n".join(css),
        "curs": {"rf-fusee": [cursor_(), 5, 5]},
        "trails": {"rf-propulsion": {"sprites": [flame("#fff3c4", ORA), flame("#e6fbff", "#4a8aff")], "size": [14, 20], "vx": [0, 0], "vy": [0, 0], "life": [380, 620],
                                     "orient": True, "seq": True, "shrink": .5}},
        "labels": {"frame": [["rf-casque", "Casque de pilote spatial"]], "pframe": [["rf-cockpit", "Tableau de bord"]], "effect": [["rf-hyperespace", "Saut en hyperespace"]],
                   "banner": [["rf-station", "Station orbitale"]], "name": [["rf-holo", "Hologramme"]], "cur": [["rf-fusee", "Fusée rétro"]], "trail": [["rf-propulsion", "Propulsion"]]},
        "packs": {"retro-future": ["Rétrofuturisme", "Casque spatial chromé, cockpit à cadrans, hyperespace et station orbitale."]},
        "hero": {"retro": ["bn-rf-station", "Nouveau"]},
        "en": {"Rétrofuturisme": "Retro Future", "Casque de pilote spatial": "Space pilot helmet", "Tableau de bord": "Cockpit console", "Saut en hyperespace": "Hyperspace jump",
               "Station orbitale": "Orbital station", "Hologramme": "Hologram", "Fusée rétro": "Retro rocket", "Propulsion": "Thrusters", "Nouveau": "New",
               "Casque spatial chromé, cockpit à cadrans, hyperespace et station orbitale.": "Chrome space helmet, dial-packed cockpit, hyperspace and orbital station."},
    }


if __name__ == "__main__":
    write("retro-future", "pack_retro_future.py", build())
