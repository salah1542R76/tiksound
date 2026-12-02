"""Pack « Pole Position » (v3) : Grand Prix de nuit. Drapeau à damier en tissu, portique des feux de départ qui s'allument
un à un puis s'éteignent, monoplace moderne, fumée de pneus, circuit urbain avec grande roue. Traînée = traces de pneus.
Créations originales. Écrit packs/pole-position.js. Lancer : .venv/Scripts/python.exe tools/pack_pole_position.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_b import (banner_css, blur, crm, f, frame_css, lg, mix, name_css, path, pfx_css, pframe_css, poly, rg, spark,  # noqa: E402
                     sprite, style, write)

OL = "#07080d"
RED, RED_D, WHITE, YEL = "#e8202e", "#7a0710", "#f4f6fb", "#ffd23a"
LAMP = "#ff2a1f"


# ── Drapeau à damier en tissu (3 images fondues pour l'ondulation) ──────────
def cloth(x0, y0, w, h, cols, rows, phase, amp, droop=0.0, slope=0.0):
    """Damier sur une grille déformée par une onde ; les creux sont ombrés. Renvoie le dessin d'une image."""
    def pt(i, j):
        u, v = i / cols, j / rows
        wave = math.sin(u * 5.2 - phase) * amp * u
        return (x0 + u * w, y0 + v * h + wave + droop * u * u + slope * u * v)

    g = ""
    for i in range(cols):
        for j in range(rows):
            q = [pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1)]
            shade = math.cos((i + .5) / cols * 5.2 - phase) * ((i + .5) / cols)
            base = "#f2f4fa" if (i + j) % 2 == 0 else "#15171f"
            c = mix(base, "#5a6070" if base != "#15171f" else "#000000", max(0, -shade) * .55) if shade < 0 else mix(base, "#ffffff", shade * .25)
            g += path(poly(q), c)
    top = "M" + "L".join(f"{f(pt(i, 0)[0])} {f(pt(i, 0)[1])}" for i in range(cols + 1))
    bot = "L" + "L".join(f"{f(pt(i, rows)[0])} {f(pt(i, rows)[1])}" for i in range(cols, -1, -1))
    g += path(top + bot + "Z", "none", OL, .9)
    g += path(top, stroke="#fff", w=.7, extra='opacity=".7"')
    return g


def flag_anim(x0, y0, w, h, cols, rows, amp, dur=1.2, **kw):
    frames = [cloth(x0, y0, w, h, cols, rows, ph, amp, **kw) for ph in (0, 2.1, 4.2)]
    n = len(frames)
    g = ""
    for k, fr in enumerate(frames):
        g += f'<g style="animation:cf {dur}s linear {-dur * k / n:.2f}s infinite">{fr}</g>'
    return g


CF = "@keyframes cf{0%,30%{opacity:1}33.4%,96.6%{opacity:0}100%{opacity:1}}"


def pole_(x1, y1, x2, y2, w=2.2):
    return (path(f"M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}", stroke=OL, w=w + 1.2) + path(f"M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}", stroke="#c9ced8", w=w)
            + path(f"M{f(x1 - .5)} {f(y1)}L{f(x2 - .5)} {f(y2)}", stroke="#fff", w=w * .3, extra='opacity=".8"')
            + f'<circle cx="{f(x2)}" cy="{f(y2)}" r="{f(w * 1.2)}" fill="{YEL}" stroke="{OL}" stroke-width=".7"/>')


# ── Feux de départ ──────────────────────────────────────────────────────────
def lamp_defs(p):
    return (rg(p + "on", [(0, "#fff3c8", 1), (.35, "#ff5a3a", 1), (1, "#b40a06", 1)], .4, .38, .6)
            + rg(p + "off", [(0, "#3a1012", 1), (1, "#120506", 1)], .4, .38, .6)
            + rg(p + "hal", [(0, LAMP, .7), (1, LAMP, 0)])
            + lg(p + "cb", [(0, "#3a3f4c"), (.45, "#1b1e26"), (1, "#0b0c10")]))


def pod(x, y, r, p, i, cycle, t0=.5, step=.55, out=3.6, two=True):
    """Boîtier noir à 1 ou 2 lampes ; la lampe s'allume au temps t0+i*step et s'éteint à out (boucle de `cycle` s)."""
    on = (t0 + i * step) / cycle * 100
    off = out / cycle * 100
    kf = f"l{i}{p}"
    st = f"@keyframes {kf}{{0%,{on:.1f}%{{opacity:0}}{on + .8:.1f}%,{off:.1f}%{{opacity:1}}{off + .8:.1f}%,100%{{opacity:0}}}}"
    hgt = r * (4.6 if two else 2.6)
    g = path(f"M{f(x - r * 1.35)} {f(y)}h{f(r * 2.7)}v{f(hgt)}q0 {f(r * .6)} {f(-r * .6)} {f(r * .6)}h{f(-r * 1.5)}q{f(-r * .6)} 0 {f(-r * .6)} {f(-r * .6)}Z", f"url(#{p}cb)", OL, .8)
    g += path(f"M{f(x - r * 1.2)} {f(y + .8)}V{f(y + hgt)}", stroke="#6a7286", w=.6, extra='opacity=".7"')
    lamps = ""
    for j in range(2 if two else 1):
        cy = y + r * 1.3 + j * r * 2.1
        g += f'<circle cx="{f(x)}" cy="{f(cy)}" r="{f(r * .82)}" fill="url(#{p}off)" stroke="{OL}" stroke-width=".6"/>'
        lamps += (f'<circle cx="{f(x)}" cy="{f(cy)}" r="{f(r * 2.4)}" fill="url(#{p}hal)"/><circle cx="{f(x)}" cy="{f(cy)}" r="{f(r * .82)}" fill="url(#{p}on)"/>'
                  f'<circle cx="{f(x - r * .25)}" cy="{f(cy - r * .3)}" r="{f(r * .22)}" fill="#fff"/>')
    g += f'<g style="animation:{kf} {cycle}s linear infinite">{lamps}</g>'
    return g, st


def truss(x0, x1, y, h, p):
    g = path(f"M{f(x0)} {f(y)}H{f(x1)}V{f(y + h)}H{f(x0)}Z", f"url(#{p}cb)", OL, .8)
    g += path(f"M{f(x0)} {f(y + 1)}H{f(x1)}", stroke="#8a93a8", w=.7, extra='opacity=".7"')
    lat = "".join(f"M{f(x)} {f(y + h - 1.5)}L{f(x + h - 3)} {f(y + 1.5)}L{f(x + 2 * h - 6)} {f(y + h - 1.5)}" for x in range(int(x0), int(x1), int(2 * h - 6)))
    g += path(lat, stroke="#4b5262", w=.9)
    return g + path(f"M{f(x0)} {f(y + h - .6)}H{f(x1)}", stroke=RED, w=1, extra='opacity=".75"')


# ── Monoplace (profil, nez à droite) ────────────────────────────────────────
def car_defs(p):
    return (lg(p + "bo", [(0, "#ff6a6f"), (.35, RED), (.8, "#a80d18"), (1, "#4a0309")])
            + lg(p + "cf", [(0, "#3a3e49"), (1, "#07080b")])
            + rg(p + "ty", [(0, "#2a2c33", 1), (.75, "#121318", 1), (1, "#050507", 1)]))


def wheel(cx, cy, r, p, spin=True):
    g = f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="url(#{p}ty)" stroke="{OL}" stroke-width=".9"/>'
    g += f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .74)}" fill="none" stroke="{RED}" stroke-width="{f(r * .1)}"/>'
    sp = "".join(f"M{f(cx)} {f(cy)}L{f(cx + r * .55 * math.cos(math.radians(a)))} {f(cy + r * .55 * math.sin(math.radians(a)))}" for a in range(0, 360, 72))
    rim = f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .58)}" fill="#1c1e25" stroke="#9aa1b2" stroke-width="{f(r * .07)}"/>' + path(sp, stroke="#c3c8d4", w=r * .1)
    if spin:
        rim = f'<g style="transform-origin:{f(cx)}px {f(cy)}px;transform-box:view-box;animation:spin .35s linear infinite">{rim}</g>'
    return g + rim + f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * .14)}" fill="{YEL}"/>' + path(f"M{f(cx - r * .7)} {f(cy - r * .55)}A{f(r)} {f(r)} 0 0 1 {f(cx + r * .2)} {f(cy - r * .9)}", stroke="#fff", w=r * .08, extra='opacity=".35"')


def car(p, spin=True):
    """Monoplace générique, 0..124 × 0..34, nez à droite."""
    body = crm([(18, 15), (30, 13), (44, 10.5), (52, 6), (59, 6), (63, 11), (74, 11.4), (92, 15), (112, 19.5), (117, 22), (110, 24), (66, 25.5), (30, 25.5), (17, 23)], True, 1 / 7)
    g = f'<ellipse cx="62" cy="32" rx="58" ry="3.4" fill="#000" opacity=".6"/>'
    g += path("M2 3H19V10H2Z", f"url(#{p}cf)", OL, .9) + path("M2 3H19", stroke="#fff", w=.6, extra='opacity=".5"') + path("M3 10L5 24H12L14 13", f"url(#{p}cf)", OL, .9)
    g += path("M3.5 6.4H18", stroke=RED, w=1.6)
    g += wheel(26, 22, 10, p, spin)
    g += path(body, f"url(#{p}bo)", OL, 1)
    g += path(crm([(36, 17), (58, 14.5), (72, 17), (76, 21), (40, 22.5)], True, 1 / 7), mix(RED, "#000000", .35), extra='opacity=".75"')
    g += path("M44 19.5C60 17.6 80 17 112 21.6", stroke=WHITE, w=1.6) + path("M50 21.4C66 20 86 20 110 23", stroke=YEL, w=.8)
    g += path("M30 13.4C44 10.2 50 6.6 58 6.2", stroke="#ffd6d8", w=.8, extra='opacity=".8"')
    g += path("M74 11.6L92 15.2L112 19.6", stroke="#ffd6d8", w=.7, extra='opacity=".7"')
    g += path("M60 11.6Q66 3.6 76 11.4", stroke="#1a1c22", w=2.2) + path("M60.8 10.8Q66 4.6 75 10.6", stroke="#8c94a6", w=.6)
    g += f'<circle cx="66.5" cy="9.6" r="2.9" fill="{YEL}" stroke="{OL}" stroke-width=".7"/>' + path("M64.6 9H68.6", stroke="#111", w=1.3)
    g += path("M30 25.5H104L108 28H24Z", f"url(#{p}cf)", OL, .8)
    g += wheel(98, 22.5, 9.6, p, spin)
    g += path("M100 25.4L124 24.6V28.8L102 29.4Z", f"url(#{p}cf)", OL, .8) + path("M106 26.4H123", stroke=RED, w=1.1)
    g += f'<circle cx="3.6" cy="16" r="1.5" fill="{LAMP}"/>'
    return g


# ── Avatar : drapeau à damier + arc de feux ─────────────────────────────────
def frame():
    p = "fd"
    st = style(CF + "@keyframes spin{to{transform:rotate(1turn)}}" + "".join(pod(0, 0, 1, p, i, 6)[1] for i in range(5)))
    d = "<defs>" + lamp_defs(p) + blur(p + "bs", .8) + "</defs>" + st
    g = pole_(-4, 70, 9, -12, 2.4)
    g += flag_anim(9, -12, 46, 26, 8, 4, 4.5, 1.1, droop=5, slope=4)
    # arc carbone avec 5 feux en haut à droite
    arc = "".join(f"{'M' if k == 0 else 'L'}{f(50 + 60 * math.cos(math.radians(a)))} {f(50 + 60 * math.sin(math.radians(a)))}" for k, a in enumerate(range(-72, 2, 4)))
    g += path(arc, stroke=OL, w=7.4) + path(arc, stroke=f"url(#{p}cb)", w=6) + path(arc, stroke="#6a7286", w=.7, extra='opacity=".8"')
    for i, a in enumerate((-64, -49, -34, -19, -4)):
        x, y = 50 + 60 * math.cos(math.radians(a)), 50 + 60 * math.sin(math.radians(a))
        pg, _ = pod(0, 0, 3.1, p, i, 6, two=False)
        g += f'<g transform="translate({f(x)} {f(y)}) rotate({a + 90}) translate(0 -1)">{pg}</g>'
    g += spark(112, 70, 3, "#fff3c4", 'style="animation:tw 2.4s ease-in-out infinite"')
    return d + g


# ── Cadre de profil : portique de départ ────────────────────────────────────
PKF = CF + "@keyframes drift{0%{transform:translateX(-14px)}100%{transform:translateX(14px)}}@keyframes fl{0%,100%{opacity:.55}50%{opacity:.9}}@keyframes spin{to{transform:rotate(1turn)}}"


def piece_center():
    p = "pc"
    kf, g = "", ""
    for i, (x, y, r) in enumerate(((30, 62, 22), (100, 70, 26), (180, 60, 20))):
        g += f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#{p}sm)" style="animation:drift {7 + i}s ease-in-out {-i * 2}s infinite alternate"/>'
    g += truss(0, 220, 6, 13, p)
    for i in range(5):
        pg, k = pod(46 + i * 32, 18, 5.6, p, i, 6)
        kf += k
        g += pg
    return "<defs>" + lamp_defs(p) + rg(p + "sm", [(0, "#c8ccd8", .22), (1, "#c8ccd8", 0)]) + "</defs>" + style(PKF + kf) + g, "0 0 220 84"


def tower(x, p):
    g = path(f"M{f(x - 6)} 0H{f(x + 6)}V84H{f(x - 6)}Z", f"url(#{p}cb)", OL, .8)
    g += path("".join(f"M{f(x - 6)} {y}L{f(x + 6)} {y + 12}M{f(x + 6)} {y}L{f(x - 6)} {y + 12}" for y in range(0, 84, 12)), stroke="#4b5262", w=.8)
    return g + path(f"M{f(x - 5.4)} 0V84", stroke="#8a93a8", w=.6, extra='opacity=".6"')


def piece_left():
    p = "pl"
    g = truss(14, 190, 6, 13, p) + tower(14, p)
    g += pole_(20, 26, 30, 20, 1.6)
    g += flag_anim(30, 20, 66, 38, 10, 5, 9, 1.2, droop=12, slope=8)
    return "<defs>" + lamp_defs(p) + "</defs>" + style(PKF) + g, "0 0 190 84"


def piece_right():
    p = "pr"
    d = "<defs>" + lamp_defs(p) + lg(p + "cone", [(0, ("#fffbe8", .55)), (1, ("#fffbe8", 0))]) + blur(p + "b3", 3) + "</defs>"
    g = truss(0, 176, 6, 13, p)
    g += f'<g style="animation:fl 3s ease-in-out infinite">' + path("M150 26L168 26L120 84L40 84Z", f"url(#{p}cone)", extra=f'filter="url(#{p}b3)"') + "</g>"
    g += tower(176, p)
    g += path("M146 18H172V30H146Z", "#262a34", OL, .8) + "".join(f'<circle cx="{x}" cy="24" r="3.2" fill="#fffbe8" stroke="{OL}" stroke-width=".5"/>' for x in (152, 159, 166))
    g += f'<ellipse cx="159" cy="24" rx="16" ry="8" fill="#fff" opacity=".3" filter="url(#{p}b3)"/>'
    return d + style(PKF) + g, "0 0 190 84"


def side_kerb(h, p, flip=False):
    d = "<defs>" + lg(p + "fd", [(0, ("#fff", 1)), (.8, ("#fff", 0))]) + "</defs>"
    g = f'<mask id="{p}m"><rect width="14" height="{h}" fill="url(#{p}fd)"/></mask><g mask="url(#{p}m)">'
    x = 4 if not flip else 10
    g += path(f"M{x} 0V{h}", stroke=WHITE, w=2.2) + path(f"M{x} 0V{h}", stroke=RED, w=2.2, extra='stroke-dasharray="9 9"')
    g += path(f"M{x + (3.5 if not flip else -3.5)} 10V{h * .6}", stroke="#1d1f26", w=1.4, extra='stroke-dasharray="2 3"')
    return d + g + "</g>"


def bottom_tyre():
    p = "bt"
    d = "<defs>" + car_defs(p) + rg(p + "sm", [(0, "#d8dbe4", .5), (1, "#d8dbe4", 0)]) + "</defs>" + style("@keyframes spin{to{transform:rotate(1turn)}}@keyframes puff{0%{transform:scale(.6);opacity:0}30%{opacity:.8}100%{transform:scale(1.4);opacity:0}}")
    g = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#{p}sm)" style="transform-origin:{x}px {y}px;transform-box:view-box;animation:puff {d_}s ease-out {-d_ * .5}s infinite"/>' for x, y, r, d_ in ((20, 44, 16, 3), (36, 34, 12, 3.6)))
    g += f'<g transform="rotate(-12 56 52)">' + f'<ellipse cx="56" cy="52" rx="10" ry="20" fill="url(#{p}ty)" stroke="{OL}" stroke-width=".9"/>' + "</g>"
    g += wheel(62, 50, 18, p, False)
    return d + g, "0 0 86 76"


# ── Effet : feux, extinction, la monoplace passe ────────────────────────────
def scene():
    p = "sc"
    kf = ("@keyframes zoom{0%{transform:translateX(-260px)}100%{transform:translateX(420px)}}"
          "@keyframes streak{0%{opacity:0;transform:scaleX(.2)}20%{opacity:1}100%{opacity:0;transform:scaleX(1)}}"
          "@keyframes smoke{0%{transform:scale(.3);opacity:0}25%{opacity:.75}100%{transform:scale(1.6) translateY(-12px);opacity:0}}"
          "@keyframes flash{0%{opacity:0}15%{opacity:.75}100%{opacity:0}}@keyframes out{0%,80%{opacity:1}100%{opacity:0}}"
          "@keyframes inr{0%{transform:translateY(-70px);opacity:0}100%{transform:none;opacity:1}}@keyframes late{0%{opacity:0}100%{opacity:.28}}"
          "@keyframes spark{0%{transform:translate(0,0);opacity:0}5%{opacity:1}100%{transform:translate(var(--x),var(--y));opacity:0}}@keyframes spin{to{transform:rotate(1turn)}}" + CF)
    pods, gk = "", ""
    for i in range(5):
        pg, k = pod(178 + i * 24, 52, 5, p, i, 99, t0=.35, step=.4, out=2.4)
        pods += pg
        gk += k
    d = "<defs>" + lamp_defs(p) + car_defs(p) + rg(p + "sm", [(0, "#e6e8ef", .7), (.6, "#b8bcc8", .3), (1, "#b8bcc8", 0)]) + blur(p + "b6", 6) + "</defs>" + style(kf + gk)
    tb = "transform-box:view-box;"
    g = '<g style="animation:out 4.8s ease-out forwards">'
    g += f'<g style="animation:inr .5s cubic-bezier(.2,.9,.3,1.2) both">{truss(160, 300, 40, 12, p)}{pods}</g>'
    g += f'<rect width="300" height="160" fill="#fff" filter="url(#{p}b6)" style="animation:flash .6s ease-out 2.4s both;opacity:0"/>'
    # la monoplace traverse au ras des feux
    lines = "".join(path(f"M{x} {y}h{l}", stroke=c, w=w_, extra='opacity=".8"') for x, y, l, c, w_ in ((-120, 106, 110, RED, 2), (-90, 118, 90, "#fff", 1.2), (-140, 124, 130, LAMP, 1.6), (-60, 100, 50, "#fff", .8)))
    g += f'<g style="animation:zoom .75s cubic-bezier(.6,0,.3,1) 2.45s both">{lines}<g transform="translate(-10 96) scale(.95)">{car(p)}</g></g>'
    # étincelles du fond plat et fumée de pneus
    R = random.Random(5)
    for i in range(12):
        x = 40 + i * 20
        g += (f'<g style="--x:{R.randint(-40, -10)}px;--y:{R.randint(-14, 8)}px;animation:spark .5s ease-out {2.5 + i * .045:.2f}s both;opacity:0">'
              + path(f"M{x} 127l-7 1", stroke="#ffd36e", w=1.4) + "</g>")
    for i, (x, y, r) in enumerate(((60, 112, 24), (120, 108, 30), (180, 114, 26), (240, 106, 34), (290, 112, 26))):
        g += f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#{p}sm)" style="transform-origin:{x}px {y}px;{tb}animation:smoke 1.8s ease-out {2.6 + i * .08:.2f}s both;opacity:0"/>'
    # drapeau à damier qui descend en haut à droite
    g += f'<g style="animation:inr .6s cubic-bezier(.2,.9,.3,1.2) 3s both">{pole_(206, 70, 214, 44, 1.8)}{flag_anim(214, 44, 64, 34, 9, 5, 6, 1, droop=8, slope=5)}</g>'
    g += "</g>"
    g += f'<g style="animation:late 1s ease-out 4.4s both">{flag_anim(262, 14, 28, 16, 6, 3, 2.5, 1.4, droop=3)}</g>'
    return d + g


# ── Bandeau : Grand Prix urbain de nuit ─────────────────────────────────────
def banner():
    p = "bn"
    kf = ("@keyframes wheel{to{transform:rotate(1turn)}}@keyframes tw2{0%,100%{opacity:.35}50%{opacity:1}}@keyframes spin{to{transform:rotate(1turn)}}"
          "@keyframes trail{0%,100%{opacity:.55}50%{opacity:1}}@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-.8px)}}")
    d = ("<defs>" + lg(p + "sky", [(0, "#050817"), (.55, "#14163a"), (.85, "#3a1f4a"), (1, "#7a3a3a")]) + car_defs(p)
         + lg(p + "rd", [(0, "#22252e"), (1, "#0b0c10")]) + lg(p + "sea", [(0, "#1a1530"), (1, "#05060c")])
         + rg(p + "pool", [(0, "#fff2c8", .55), (1, "#fff2c8", 0)]) + rg(p + "glow", [(0, "#ff7a3a", .45), (1, "#ff7a3a", 0)])
         + blur(p + "b3", 3) + "</defs>" + style(kf))
    g = f'<rect width="800" height="240" fill="url(#{p}sky)"/><ellipse cx="400" cy="150" rx="460" ry="70" fill="url(#{p}glow)"/>'
    R = random.Random(11)
    g += "".join(f'<circle cx="{R.randint(0, 800)}" cy="{R.randint(4, 70)}" r="{R.choice((.6, .8, 1.1))}" fill="#fff" opacity="{R.choice((.4, .6, .9))}"/>' for _ in range(26))
    # grande roue (tourne lentement)
    cx, cy, r = 150, 92, 64
    spokes = "".join(f"M{cx} {cy}L{f(cx + r * math.cos(math.radians(a)))} {f(cy + r * math.sin(math.radians(a)))}" for a in range(0, 360, 20))
    cabins = "".join(f'<circle cx="{f(cx + r * math.cos(math.radians(a)))}" cy="{f(cy + r * math.sin(math.radians(a)))}" r="3" fill="{("#ff5a8a", "#ffd36e", "#5ee0ff")[k % 3]}"/>' for k, a in enumerate(range(0, 360, 20)))
    g += path(f"M{cx - 30} 178L{cx} {cy}L{cx + 30} 178", stroke="#2a2a46", w=4)
    g += (f'<g style="transform-origin:{cx}px {cy}px;transform-box:view-box;animation:wheel 60s linear infinite">'
          + f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#5a4a8a" stroke-width="2"/>' + path(spokes, stroke="#3a3466", w=.9)
          + f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#ffd36e" stroke-width=".8" stroke-dasharray="1 5" opacity=".9"/>' + cabins + "</g>")
    g += f'<circle cx="{cx}" cy="{cy}" r="5" fill="#2a2a46" stroke="#ffd36e" stroke-width="1"/>'
    # gratte-ciel
    x = 230
    while x < 790:
        w, h = R.randint(22, 46), R.randint(40, 120)
        g += f'<rect x="{x}" y="{176 - h}" width="{w}" height="{h}" fill="#0f1127" stroke="#262a52" stroke-width=".8"/>'
        win = "".join(f"M{wx} {wy}h2.4" for wy in range(180 - h, 172, 7) for wx in range(x + 3, x + w - 3, 5) if R.random() < .28)
        g += path(win, stroke=R.choice(("#ffd98a", "#bfe8ff")), w=2.2, extra=f'opacity=".8" style="animation:tw2 {R.randint(3, 7)}s ease-in-out {-R.randint(0, 5)}s infinite"')
        x += w + R.randint(2, 10)
    g += f'<rect y="170" width="800" height="22" fill="url(#{p}sea)"/>' + path("M0 176H800", stroke="#ffb46a", w=.6, extra='opacity=".4" stroke-dasharray="14 10"')
    # tribune et lampadaires
    g += path("M0 168H800V180H0Z", "#121420", "#2c3046", .8)
    for lx in (40, 260, 540, 760):
        g += path(f"M{lx} 196V120H{lx + 14}", stroke="#2a2e3e", w=2.4) + f'<ellipse cx="{lx + 16}" cy="121" rx="5" ry="2.4" fill="#fff6d8"/>'
        g += f'<ellipse cx="{lx + 20}" cy="214" rx="70" ry="14" fill="url(#{p}pool)"/>'
    # piste + vibreurs
    g += path("M0 188H800V240H0Z", f"url(#{p}rd)")
    g += path("M0 189H800", stroke=WHITE, w=3.4) + path("M0 189H800", stroke=RED, w=3.4, extra='stroke-dasharray="18 18"')
    g += path("M0 234H800", stroke=WHITE, w=4) + path("M0 234H800", stroke=RED, w=4, extra='stroke-dasharray="22 22" stroke-dashoffset="11"')
    g += path("M0 212H800", stroke="#fff", w=1, extra='stroke-dasharray="30 26" opacity=".35"')
    # monoplace au centre + sillage lumineux
    g += f'<g style="animation:trail 1.6s ease-in-out infinite">' + path("M140 214H330", stroke=RED, w=3.2, extra=f'opacity=".7" filter="url(#{p}b3)"') + path("M200 214H330", stroke="#ffd6d8", w=1) + path("M120 202H326", stroke="#fff", w=.8, extra='opacity=".5"') + "</g>"
    g += f'<g style="animation:bob .25s ease-in-out infinite"><g transform="translate(316 166) scale(1.45)">{car(p)}</g></g>'
    g += path("M496 210L620 196L620 228Z", "#fff6d8", extra=f'opacity=".25" filter="url(#{p}b3)"')
    return d + g


def cursor_():
    """Monoplace vue de dessus, nez vers le haut à gauche (pointe = nez)."""
    p = "poc"
    o = "#2a0006"
    d = ("<defs>" + lg(p + "b", [(0, "#ffb0b4"), (.3, "#ff3a46"), (.7, RED), (1, "#6a0610")], 0, 0, 1, 0)
         + lg(p + "c", [(0, "#4a4f5c"), (.5, "#1a1c22"), (1, "#07080b")], 0, 0, 1, 0) + "</defs>")
    g = '<g transform="rotate(-45 14 14)">'
    g += path("M6.4 2.4H21.6V4.8H6.4Z", f"url(#{p}c)", o, .6) + path("M6.4 2.4H8V5.4H6.4ZM20 2.4H21.6V5.4H20Z", RED, o, .5)
    for x, y, h in ((5, 6.6, 6), (19.4, 6.6, 6), (4.4, 17.6, 6.8), (19.6, 17.6, 6.8)):
        g += f'<rect x="{x}" y="{y}" width="4" height="{h}" rx="1.3" fill="url(#{p}c)" stroke="{o}" stroke-width=".55"/>'
        g += path(f"M{x + .9} {y + 1}V{y + h - 1}", stroke="#8c93a8", w=.5, extra='opacity=".8"')
    g += path("M13.1 1.6H14.9L15.9 9.6H12.1Z", f"url(#{p}b)", o, .6)
    g += path("M12 9.4H16L19.2 13.4L19.4 19.4L17.2 23.8H10.8L8.6 19.4L8.8 13.4Z", f"url(#{p}b)", o, .7)
    g += path("M14 15.4V23.4", stroke=WHITE, w=1.1) + path("M9.6 14L10 19.2", stroke="#fff", w=.6, extra='opacity=".85"')
    g += f'<ellipse cx="14" cy="13.2" rx="2.4" ry="2.9" fill="#101116" stroke="{o}" stroke-width=".5"/><circle cx="14" cy="13" r="1.5" fill="{YEL}"/><circle cx="13.5" cy="12.5" r=".5" fill="#fff"/>'
    g += path("M7.8 24.2H20.2V26.8H7.8Z", f"url(#{p}c)", o, .6) + path("M8.4 25H19.6", stroke=RED, w=.8)
    g += path("M13.6 2.4L12.9 8.6", stroke="#fff", w=.45, extra='opacity=".9"')
    return f'<g stroke="none">{d}{g}</g></g>'

def tread(dark=True):
    """Trace de pneu orientée vers la droite : deux bandes de gomme à rainures en chevron (deux roues arrière)."""
    c, c2 = ("#141518", "#2e3036") if dark else ("#3a3c44", "#55575f")
    g = ""
    for y in (-6.5, 6.5):
        g += f'<rect x="-12" y="{y - 3.2}" width="24" height="6.4" rx="1.2" fill="{c}" opacity=".85"/>'
        g += path("".join(f"M{x} {y - 2.6}L{x + 2.4} {y}L{x} {y + 2.6}" for x in range(-11, 12, 4)), stroke=c2, w=1.1)
    return sprite(g)


def build():
    pl, pc, pr = piece_left(), piece_center(), piece_right()
    css = [
        frame_css("po-damier", frame(), glow="#ff2a1f66"),
        pframe_css("po-grille", [(pl[0], pl[1], "left", 190), (pr[0], pr[1], "right", 190), (pc[0], pc[1], "center", 220)], 84, 0,
                   sides=((side_kerb(220, "kl"), "0 0 14 220"), (side_kerb(160, "kr", True), "0 0 14 160"), 14, 220, 80), bot=(*bottom_tyre(), 86, 76), glow="#ff2a1f44"),
        pfx_css("po-depart", scene()),
        banner_css("po-circuit", banner()),
        name_css("po-pole", "#fff4d6", "0 1px 0 #3a0a00,0 0 3px #ffb03a,0 0 10px #ff3a1f,0 0 20px #ff2a1f77", "0%,90%,100%{opacity:1}92%{opacity:.6}94%{opacity:1}96%{opacity:.75}"),
    ]
    return {
        "css": "\n".join(css),
        "curs": {"po-monoplace": [cursor_(), 5, 5]},
        "trails": {"po-vitesse": {"sprites": [tread(), tread(False)], "size": [18, 20], "vx": [0, 0], "vy": [0, 0], "life": [1600, 2400],
                                  "orient": True, "seq": True, "blend": "source-over", "alpha": .85, "shrink": 0}},
        "labels": {"frame": [["po-damier", "Damier et feux de départ"]], "pframe": [["po-grille", "Portique de départ"]], "effect": [["po-depart", "Extinction des feux"]],
                   "banner": [["po-circuit", "Grand Prix de nuit"]], "name": [["po-pole", "Pole position"]], "cur": [["po-monoplace", "Monoplace"]], "trail": [["po-vitesse", "Traces de pneus"]]},
        "packs": {"pole-position": ["Pole Position", "Feux de départ, drapeau à damier, monoplace et traces de pneus."]},
        "hero": {"f1": ["bn-po-circuit", "Nouveau"]},
        "en": {"Damier et feux de départ": "Checkers and start lights", "Portique de départ": "Start gantry", "Extinction des feux": "Lights out",
               "Grand Prix de nuit": "Night Grand Prix", "Pole position": "Pole position", "Monoplace": "Race car", "Traces de pneus": "Tyre tracks", "Nouveau": "New",
               "Feux de départ, drapeau à damier, monoplace et traces de pneus.": "Start lights, chequered flag, race car and tyre tracks."},
    }


if __name__ == "__main__":
    write("pole-position", "pack_pole_position.py", build())
