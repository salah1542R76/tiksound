"""Pack « Miami Nights » (v3) : synthwave. Palmiers en tubes néon, palmes au contre-jour du couchant, soleil rétro à bandes,
flamant rose en néon, hôtels Art déco d'Ocean Drive. Traînée = sillage lumineux orienté. Créations originales.
Écrit packs/miami-nights.js. Lancer : .venv/Scripts/python.exe tools/pack_miami_nights.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_b import (banner_css, blur, crm, f, frame_css, lg, mix, name_css, path, pfx_css, pframe_css, poly, rg, spark,  # noqa: E402
                     sprite, style, svg, write)
from v4kit_b import fx_css, pcard_css  # noqa: E402

PINK, CYAN, PUR, ORA, SUN = "#ff3fae", "#35f0ff", "#2a0b3e", "#ff8a3d", "#ffe36b"
OL = "#14051f"


def neon(d, col, w, p, extra=""):
    """Tube néon : halo flou, tube de couleur, cœur blanc."""
    return (f'<g {extra}>' + path(d, stroke=col, w=w * 3.2, extra=f'opacity=".45" filter="url(#{p}nb)"') + path(d, stroke=col, w=w)
            + path(d, stroke="#fff", w=w * .32, extra='opacity=".9"') + "</g>")


def ndefs(p, sd=1.6):
    return blur(p + "nb", sd)


FLICK = "@keyframes flick{0%,86%,90%,94%,100%{opacity:1}88%,92%{opacity:.25}}@keyframes sway{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(2deg)}}"


# ── Palme réaliste (folioles) ───────────────────────────────────────────────
def frond(x, y, L, ang, bend, p, fill, rim, n=16, width=.32):
    """Palme : nervure courbe de (x, y) sur une longueur L, angle ang (degrés), courbure bend ; folioles fines alternées."""
    a = math.radians(ang)
    pts = []
    for i in range(n + 1):
        t = i / n
        dx, dy = t * L, bend * L * t * t
        pts.append((x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a)))
    d, dr = "", ""
    for i in range(1, n):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i + 1]
        tx, ty = x1 - x0, y1 - y0
        m = math.hypot(tx, ty) or 1
        tx, ty = tx / m, ty / m
        nx, ny = -ty, tx
        t = i / n
        ln_ = L * width * math.sin(math.pi * (t * .85 + .1)) ** .8
        px, py = pts[i]
        for s in (1, -1):
            ex, ey = px + (nx * s * .85 + tx * .55) * ln_, py + (ny * s * .85 + ty * .55) * ln_ + ln_ * .25
            bx, by = px + tx * L / n * .9, py + ty * L / n * .9
            leaf = f"M{f(px)} {f(py)}Q{f((px + ex) / 2 + nx * s * 1.2)} {f((py + ey) / 2 + ny * s * 1.2)} {f(ex)} {f(ey)}Q{f((bx + ex) / 2)} {f((by + ey) / 2)} {f(bx)} {f(by)}Z"
            if s == 1:
                d += leaf
            else:
                dr += leaf
    spine = "M" + "L".join(f"{f(px)} {f(py)}" for px, py in pts)
    return path(dr, mix(fill, "#000000", .35)) + path(d, fill) + path(d, "none", rim, .5, 'opacity=".8"') + path(spine, stroke=mix(fill, "#000000", .5), w=L * .018 + .4)


# ── Avatar : palmier en tubes néon ──────────────────────────────────────────
def frame():
    p = "fp"
    g = "<defs>" + ndefs(p, 1.4) + "</defs>" + style(FLICK)
    trunk = crm([(-6, 104), (-2, 76), (2, 46), (10, 18), (20, 0)], False)
    g += neon(trunk, PINK, 2.2, p)
    g += path("".join(f"M{x - 3} {y}l6 -1.4" for x, y in ((-3, 90), (-1, 74), (1, 58), (4, 42), (8, 28))), stroke=PINK, w=1.1, extra='opacity=".9"')
    fr = ""
    for ang, L, bend in ((-170, 30, -.25), (-120, 34, -.2), (-70, 40, .18), (-20, 44, .32), (20, 34, .45)):
        a = math.radians(ang)
        pts = [(20 + t / 6 * L * math.cos(a) - bend * L * (t / 6) ** 2 * math.sin(a), 0 + t / 6 * L * math.sin(a) + bend * L * (t / 6) ** 2 * math.cos(a)) for t in range(7)]
        fr += neon(crm(pts, False), CYAN, 1.8, p)
        for k in (2, 4):
            (px, py), (qx, qy) = pts[k], pts[k + 1]
            nx, ny = -(qy - py), qx - px
            m = math.hypot(nx, ny) or 1
            fr += path(f"M{f(px)} {f(py)}l{f(nx / m * 5 + (qx - px) * .6)} {f(ny / m * 5 + (qy - py) * .6 + 3)}", stroke=CYAN, w=1, extra='opacity=".85"')
    g += f'<g style="transform-origin:20px 0px;transform-box:view-box;animation:sway 5s ease-in-out infinite">{fr}</g>'
    g += f'<circle cx="17" cy="4" r="3" fill="none" stroke="{SUN}" stroke-width="1.4"/><circle cx="23" cy="5" r="3" fill="none" stroke="{SUN}" stroke-width="1.4"/>'
    # hibiscus néon en bas à droite (clignote)
    g += neon("".join(f"M96 92Q{f(96 + 13 * math.cos(math.radians(a - 28)))} {f(92 + 13 * math.sin(math.radians(a - 28)))} {f(96 + 12 * math.cos(math.radians(a)))} {f(92 + 12 * math.sin(math.radians(a)))}"
                      f"Q{f(96 + 13 * math.cos(math.radians(a + 28)))} {f(92 + 13 * math.sin(math.radians(a + 28)))} 96 92" for a in range(-90, 270, 72)), PINK, 1.5, p, 'style="animation:flick 4s linear infinite"')
    g += path("M96 92L104 84", stroke=SUN, w=1.2) + f'<circle cx="104.5" cy="83.5" r="1.4" fill="{SUN}"/>'
    g += spark(48, -10, 2.6, "#fff", 'style="animation:tw 2.4s ease-in-out infinite"') + spark(112, 54, 2.2, CYAN, 'style="animation:tw 3s ease-in-out -1s infinite"')
    return g


# ── Cadre de profil : palmes au contre-jour + soleil néon ───────────────────
def retro_sun(cx, cy, r, p, bands=5):
    g = f'<mask id="{p}sm"><rect x="{cx - r - 2}" y="{cy - r - 2}" width="{2 * r + 4}" height="{2 * r + 4}" fill="#fff"/>'
    g += "".join(f'<rect x="{cx - r - 2}" y="{f(cy + r * (k / bands) * .95 - r * .05)}" width="{2 * r + 4}" height="{f(r * .045 * (k + 1))}" fill="#000"/>' for k in range(1, bands + 1)) + "</mask>"
    g += f'<circle cx="{cx}" cy="{cy}" r="{f(r * 1.35)}" fill="url(#{p}sh)"/>'
    return g + f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}sg)" mask="url(#{p}sm)"/>'


def sdefs(p):
    return (lg(p + "sg", [(0, SUN), (.45, ORA), (1, PINK)]) + rg(p + "sh", [(0, PINK, .55), (.7, PINK, .15), (1, PINK, 0)]))


def canopy(side, p, w=190):
    """Palmes qui pendent d'un coin (side=1 gauche, -1 droite)."""
    x0 = 0 if side == 1 else w
    g = ""
    R = random.Random(3 if side == 1 else 8)
    for ang, L, bend, fill, rim in ((10, 120, .3, "#0b2a3a", PINK), (35, 100, .45, "#0f3446", ORA), (-8, 92, .2, "#082230", PINK), (58, 80, .5, "#12384a", PINK), (22, 70, .55, "#0d2e40", CYAN)):
        a = ang if side == 1 else 180 - ang
        g += frond(x0 + side * R.uniform(-4, 8), R.uniform(-8, 2), L, a, bend * side, p, fill, rim, 13)
    return g


PKF = FLICK + "@keyframes sw2{0%,100%{transform:rotate(-1.5deg)}50%{transform:rotate(1.5deg)}}@keyframes glow{0%,100%{opacity:.75}50%{opacity:1}}"


def piece_side(side):
    p = "pl" if side == 1 else "pr"
    g = "<defs>" + ndefs(p) + "</defs>" + style(PKF)
    ox = 0 if side == 1 else 190
    g += f'<g style="transform-origin:{ox}px 0px;transform-box:view-box;animation:sw2 6s ease-in-out infinite">{canopy(side, p)}</g>'
    # noix de coco + fleur
    cx = 26 if side == 1 else 164
    g += "".join(f'<circle cx="{cx + dx}" cy="{6 + dy}" r="5" fill="#5a2a1a" stroke="{OL}" stroke-width=".8"/><circle cx="{cx + dx - 1.6}" cy="{4.4 + dy}" r="1.4" fill="#c87a4a" opacity=".8"/>' for dx, dy in ((0, 0), (8, 3), (3, 8)))
    return g, "0 0 190 84"


def piece_center():
    p = "pc"
    g = "<defs>" + ndefs(p) + sdefs(p) + "</defs>" + style(PKF)
    # guirlande d'ampoules en chaînette + vague en néon
    pts = [(t, 8 + 26 * (1 - ((t - 110) / 110) ** 2)) for t in range(0, 221, 10)]
    g += path("M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts), stroke="#1a0626", w=1.2)
    for k, (x, y) in enumerate(pts[1:-1]):
        c = (SUN, PINK, CYAN)[k % 3]
        g += (f'<path d="M{f(x)} {f(y)}v3" stroke="#1a0626" stroke-width="1"/><circle cx="{f(x)}" cy="{f(y + 6)}" r="5" fill="{c}" opacity=".35" filter="url(#{p}nb)"/>'
              f'<circle cx="{f(x)}" cy="{f(y + 6)}" r="2.4" fill="{c}" style="animation:glow {2 + k % 3 * .7:.1f}s ease-in-out {-k * .3:.1f}s infinite"/><circle cx="{f(x - .7)}" cy="{f(y + 5.2)}" r=".7" fill="#fff"/>')
    wave = "M76 58C86 44 102 40 112 48C104 46 98 52 104 58C112 64 128 60 138 52"
    g += neon(wave, CYAN, 1.6, p) + neon("M70 64H146", PINK, 1.2, p, 'style="animation:flick 5s linear -2s infinite"')
    return g, "0 0 220 84"


def side_neon(h, col, p):
    d = "<defs>" + ndefs(p, 1.2) + lg(p + "fd", [(0, ("#fff", 1)), (.8, ("#fff", 0))]) + "</defs>"
    pts = [(7, 0), (7, h * .18), (5, h * .26), (5, h * .62), (8, h * .7), (8, h)]
    return d + f'<mask id="{p}m"><rect width="14" height="{h}" fill="url(#{p}fd)"/></mask><g mask="url(#{p}m)">' + neon("M" + "L".join(f"{f(a)} {f(b)}" for a, b in pts), col, 1, p) + "</g>"


def flamingo_d():
    """Flamant rose sur une patte (silhouette en un trait, sans visage)."""
    return ("M38 64V44M38 52L44 47M38 44C30 44 22 40 24 32C26 24 40 22 46 28C50 32 48 38 42 40"
            "M46 28C50 18 48 10 42 8C36 6 34 12 38 14C40 15 42 13 41 11M38 14L33 18")


def bottom_flamingo():
    p = "bf"
    g = "<defs>" + ndefs(p, 1.3) + "</defs>" + style(FLICK)
    g += neon(flamingo_d(), PINK, 1.6, p, 'style="animation:flick 6s linear -1s infinite"')
    g += neon("M14 66H66", CYAN, 1.2, p)
    return g, "0 0 76 72"


# ── Effet : le soleil se couche sur la grille ───────────────────────────────
def scene():
    p = "sc"
    kf = ("@keyframes rise{0%{transform:translateY(120px)}100%{transform:none}}@keyframes fade{0%{opacity:0}100%{opacity:1}}"
          "@keyframes grid{0%{transform:translateY(0)}100%{transform:translateY(16px)}}@keyframes sweep{0%{transform:translateX(-160px)}100%{transform:translateX(360px)}}"
          "@keyframes fly{0%{transform:translate(0,0)}100%{transform:translate(-260px,30px)}}@keyframes grow{0%{transform:scale(0)}100%{transform:scale(1)}}"
          "@keyframes out{0%,80%{opacity:1}100%{opacity:0}}@keyframes late{0%{opacity:0}100%{opacity:.28}}" + FLICK)
    d = ("<defs>" + ndefs(p) + sdefs(p) + lg(p + "dusk", [(0, ("#2a0b4a", 0)), (.5, ("#8a1f7a", .45)), (1, ("#ff6a4a", .6))])
         + lg(p + "gf", [(0, ("#fff", 0)), (.45, ("#fff", 0)), (.75, ("#fff", 1))], 0, 0, 1, 0) + lg(p + "rf", [(0, ("#ffd36b", 0)), (.5, ("#ffd36b", .8)), (1, ("#ffd36b", 0))], 0, 0, 1, 0) + "</defs>" + style(kf))
    tb = "transform-box:view-box;"
    hz = 120
    g = '<g style="animation:out 4.8s ease-out forwards">'
    g += f'<rect width="300" height="{hz}" fill="url(#{p}dusk)" style="animation:fade 1s ease-out both"/>'
    g += f'<clipPath id="{p}hc"><rect width="300" height="{hz}"/></clipPath><g clip-path="url(#{p}hc)"><g style="animation:rise 1.6s cubic-bezier(.2,.8,.3,1) .2s both">{retro_sun(210, hz - 4, 52, p, 6)}</g></g>'
    # grille synthwave sous l'horizon (haut de la carte seulement)
    lines = "".join(f"M{f(210 + (x - 210) * .25)} {hz}L{f(x)} {hz + 60}" for x in range(-90, 520, 40))
    rows = "".join(f"M0 {f(hz + 4 + k * k * 3.2)}H300" for k in range(1, 5))
    g += f'<mask id="{p}gm"><rect width="300" height="300" fill="url(#{p}gf)"/></mask>'
    g += (f'<g mask="url(#{p}gm)"><g style="animation:fade .8s ease-out 1s both"><rect y="{hz}" width="300" height="60" fill="#1a0630" opacity=".45"/>' + path(lines, stroke=PINK, w=1.1, extra='opacity=".8"')
          + '<g style="animation:grid .6s linear infinite">' + path(rows, stroke=PINK, w=1.1, extra='opacity=".7"') + "</g></g></g>")
    g += path(f"M0 {hz}H300", stroke=CYAN, w=1.6)
    # reflet doré qui balaie
    g += f'<g style="animation:sweep 1.4s ease-in-out 1.8s both"><rect x="0" y="{hz - 70}" width="60" height="130" fill="url(#{p}rf)" transform="skewX(-20)"/></g>'
    # silhouettes de palmiers qui poussent
    for x, h, s, dl in ((120, 90, 1, .9), (288, 110, -1, 1.1)):
        pd = crm([(x, hz + 2), (x + s * 4, hz - h * .5), (x + s * 12, hz - h)], False)
        fr = "".join(path(crm([(x + s * 12, hz - h), (x + s * 12 + 18 * math.cos(math.radians(a)), hz - h + 18 * math.sin(math.radians(a)) - 4), (x + s * 12 + 34 * math.cos(math.radians(a)), hz - h + 34 * math.sin(math.radians(a)) + 8)], False), stroke="#12041e", w=4) for a in (-170, -130, -60, -20, 15, 160))
        g += f'<g style="transform-origin:{x}px {hz}px;{tb}animation:grow .9s cubic-bezier(.2,1.3,.4,1) {dl}s both">{path(pd, stroke="#12041e", w=5)}{fr}</g>'
    # vol de flamants (silhouettes)
    birds = "".join(path(f"M{x} {y}q5-5 10 0q5-5 10 0", stroke="#ffd0ea", w=1.6) for x, y in ((300, 40), (322, 52), (340, 34), (360, 60)))
    g += f'<g style="animation:fly 2.6s linear 1.6s both">{birds}</g>'
    g += f'<g style="transform-origin:150px 60px;{tb}animation:grow .5s ease-out 2.4s both">{neon("M140 30H180", CYAN, 1.2, p)}</g>'
    g += "</g>"
    g += f'<g style="animation:late 1s ease-out 4.4s both">{retro_sun(274, 24, 12, "sc", 3)}</g>'
    return d + g


# ── Bandeau : Ocean Drive au crépuscule ─────────────────────────────────────
def deco_hotel(x, w, h, col, R):
    base = 186
    g = path(f"M{x} {base}V{base - h}H{x + w}V{base}Z", "#1c0a33", OL, 1)
    g += path(f"M{x + w * .3} {base - h}V{base - h - 14}H{x + w * .7}V{base - h}", "#22103e", OL, 1)
    g += path(f"M{x - 2} {base - h}H{x + w + 2}", stroke=col, w=1.6) + path(f"M{x + w * .3} {base - h - 14}H{x + w * .7}", stroke=col, w=1.4)
    g += path(f"M{x + w / 2} {base - h + 6}V{base - 8}", stroke=col, w=1.2, extra='opacity=".85"')
    win = "".join(f"M{wx} {wy}h3" for wy in range(int(base - h + 10), base - 12, 9) for wx in (x + 5, x + w - 8) if R.random() < .7)
    return g + path(win, stroke="#ffd98a", w=3, extra='opacity=".75"')


def banner():
    p = "bn"
    R = random.Random(7)
    kf = ("@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.025)}}@keyframes shim{0%,100%{opacity:.3}50%{opacity:.9}}"
          "@keyframes sway{0%,100%{transform:rotate(-1.5deg)}50%{transform:rotate(1.5deg)}}@keyframes drift{0%{transform:translateX(0)}100%{transform:translateX(-40px)}}" + FLICK)
    d = ("<defs>" + ndefs(p) + sdefs(p) + lg(p + "sky", [(0, "#14052e"), (.4, "#4a1268"), (.72, "#c2306e"), (1, "#ff8a4a")])
         + lg(p + "sea", [(0, "#4a1a6a"), (1, "#0e0420")]) + "</defs>" + style(kf))
    g = f'<rect width="800" height="240" fill="url(#{p}sky)"/>'
    g += "".join(f'<circle cx="{R.randint(0, 800)}" cy="{R.randint(4, 60)}" r="{R.choice((.6, .9, 1.2))}" fill="#fff" opacity="{R.choice((.4, .7))}"/>' for _ in range(24))
    g += f'<g style="transform-origin:400px 160px;transform-box:view-box;animation:pulse 8s ease-in-out infinite">{retro_sun(400, 160, 96, p, 7)}</g>'
    g += f'<g style="animation:drift 30s linear infinite alternate" opacity=".6">' + path("M520 70q30-14 60-4q24-10 50 2q-60 10-110 2Z", "#ff9ac8") + path("M150 90q20-10 46-2q18-8 40 2q-50 8-86 0Z", "#ffb07a") + "</g>"
    # hôtels Art déco
    x = 20
    for w, h, col in ((56, 70, CYAN), (44, 96, PINK), (70, 60, SUN), (48, 84, CYAN), (60, 52, PINK)):
        g += deco_hotel(x, w, h, col, R)
        x += w + 8
    x = 790
    for w, h, col in ((56, 66, PINK), (46, 92, CYAN), (66, 58, PINK), (50, 80, SUN), (58, 50, CYAN)):
        x -= w
        g += deco_hotel(x, w, h, col, R)
        x -= 8
    # mer + reflet
    g += f'<rect y="186" width="800" height="54" fill="url(#{p}sea)"/>' + neon("M0 186H800", PINK, 1.2, p)
    g += "".join(f'<rect x="{400 - w / 2}" y="{192 + k * 7}" width="{w}" height="2.6" rx="1.3" fill="#ffc07a" style="animation:shim {2 + k * .4}s ease-in-out {-k * .5}s infinite"/>' for k, w in enumerate((180, 140, 104, 74, 46, 24)))
    # palmiers au premier plan
    for x0, side, L in ((206, 1, .9), (262, 1, .62), (594, -1, .9), (540, -1, .66)):
        top = (x0 + side * 26 * L, 60 + (1 - L) * 60)
        g += path(crm([(x0, 250), (x0 + side * 10 * L, 150), top], False), stroke="#12041e", w=10 * L)
        fr = "".join(frond(top[0], top[1], 70 * L, a, .35 * (1 if math.cos(math.radians(a)) > 0 else -1), p, "#14061f", PINK, 9) for a in (-160, -120, -60, -20, 20, 160))
        g += f'<g style="transform-origin:{f(top[0])}px {f(top[1])}px;transform-box:view-box;animation:sway {5 + L}s ease-in-out infinite">{fr}</g>'
    g += neon("M330 40H470", CYAN, 1.2, p, 'style="animation:flick 6s linear infinite" opacity="0"')
    return d + g


def cursor_():
    """Voiture de sport rétro vue de dessus, phares escamotables, néon dessous ; capot vers le haut à gauche."""
    p = "mnc"
    o = "#2a0420"
    d = ("<defs>" + lg(p + "b", [(0, "#ffd6ef"), (.3, "#ff6cc4"), (.7, PINK), (1, "#7a0a4e")], 0, 0, 1, 0)
         + lg(p + "w", [(0, "#c8fbff"), (1, "#1a6a8a")]) + "</defs>")
    g = '<g transform="rotate(-45 14 14)">'
    g += f'<rect x="6.6" y="4" width="14.8" height="22" rx="5" fill="{CYAN}" opacity=".35"/>'
    for x, y in ((6.8, 5.6), (19.2, 5.6), (6.8, 18.6), (19.2, 18.6)):
        g += f'<rect x="{x}" y="{y}" width="2" height="4.6" rx=".8" fill="#14051f"/>'
    body = "M14 1.4C17.2 1.6 19.6 3.6 19.9 7L20.3 22.2Q20.3 26.4 17 26.6H11Q7.7 26.4 7.7 22.2L8.1 7C8.4 3.6 10.8 1.6 14 1.4Z"
    g += path(body, f"url(#{p}b)", o, .7)
    g += path("M10 9.2H18L17.2 13.6H10.8Z", f"url(#{p}w)", o, .5) + path("M10.8 13.6H17.2L17 18.6H11Z", "#3a0a30", o, .4) + path("M11 18.6H17L17.6 21.4H10.4Z", "#1a6a8a", o, .4)
    g += path("M10 3.6H12.4M15.6 3.6H18", stroke="#fff6c8", w=1.1) + path("M10.4 25.4H17.6", stroke=CYAN, w=.9)
    g += path("M8.9 7.4L8.6 21", stroke="#fff", w=.6, extra='opacity=".9"') + path("M11.2 10L10.9 12.6", stroke="#fff", w=.5)
    return f'<g stroke="none">{d}{g}</g></g>'

def streak(col):
    d = lg("s", [(0, (col, 0)), (.7, (col, .7)), (1, ("#ffffff", 1))], 0, 0, 1, 0)
    return sprite(f"<defs>{d}</defs>" + f'<path d="M-12 0L8-2.6Q12 0 8 2.6Z" fill="url(#s)"/><circle cx="8" cy="0" r="2.2" fill="#fff"/>')



# ── v4 : effet « De l'heure dorée aux néons » ───────────────────────────────
#    Le soleil (sans bandes) plonge dans l'océan, le ciel passe de l'or au rose puis à la nuit, un vol de pélicans passe
#    devant, puis les néons d'Ocean Drive s'allument en grésillant (flamant, vague, promenade) ; il reste une petite vague néon.
def tube(dd, col, w, dl, p, dur=.9):
    """Tube néon qui se dessine puis grésille en s'allumant."""
    a = f'pathLength="1" fill="none" class="dw" style="animation-duration:{dur}s;animation-delay:{dl}s"'
    return (f'<g style="animation:buzz 1.2s linear {dl + dur:.1f}s both">'
            f'<path d="{dd}" {a} stroke="{col}" stroke-width="{f(w * 3.2)}" opacity=".45" filter="url(#{p}nb)"/>'
            f'<path d="{dd}" {a} stroke="{col}" stroke-width="{f(w)}"/><path d="{dd}" {a} stroke="#fff" stroke-width="{f(w * .32)}"/></g>')


def scene4():
    p = "s4"
    hz = 196
    kf = ("@keyframes fade{0%{opacity:0}100%{opacity:1}}@keyframes out{0%{opacity:1}100%{opacity:0}}"
          "@keyframes sink{0%{transform:translateY(-40px)}100%{transform:translateY(46px)}}"
          "@keyframes col{0%{transform:scaleY(1);opacity:.9}100%{transform:scaleY(.2);opacity:0}}"
          "@keyframes fly{0%{transform:translate(0,0)}100%{transform:translate(-300px,-26px)}}"
          "@keyframes flap{0%,100%{transform:scaleY(1)}50%{transform:scaleY(-.6)}}"
          "@keyframes drw{0%{stroke-dashoffset:1.05;opacity:0}2%{opacity:1}100%{stroke-dashoffset:0;opacity:1}}"
          "@keyframes buzz{0%,100%{opacity:1}10%{opacity:.2}14%{opacity:1}40%{opacity:.6}44%{opacity:1}}"
          "@keyframes late{0%{opacity:0}100%{opacity:.28}}@keyframes sw{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(2.5deg)}}"
          ".dw{stroke-dasharray:1 1.1;animation:drw 1s ease-out both}")
    d = ("<defs>" + ndefs(p, 1.8) + lg(p + "gold", [(0, ("#ffb35a", 0)), (.5, ("#ff8a4a", .55)), (1, ("#ffcf7a", .85))])
         + lg(p + "pink", [(0, ("#3a0f5a", 0)), (.5, ("#c2306e", .6)), (1, ("#ff6a7a", .8))])
         + lg(p + "night", [(0, ("#0a0420", .85)), (.7, ("#1a0838", .6)), (1, ("#2a0b4a", .3))])
         + rg(p + "sun", [(0, "#fffbe6", 1), (.5, "#ffd76a", 1), (1, "#ff8a3d", 1)])
         + rg(p + "sh", [(0, "#ffb35a", .6), (1, "#ffb35a", 0)])
         + lg(p + "sea", [(0, "#4a1a5a"), (1, "#12051f")]) + rg(p + "mg", [(0, "#fff", 1), (.55, "#fff", .85), (1, "#fff", 0)], cx=.86, cy=.4, r=.5)
         + f'<mask id="{p}m"><rect width="300" height="300" fill="url(#{p}mg)"/></mask>' + "</defs>" + style(kf))
    tb = "transform-box:view-box;"
    g = f'<g style="animation:out 1.1s ease-in 4.7s both"><g mask="url(#{p}m)">'
    g += f'<rect width="300" height="{hz}" fill="url(#{p}gold)" style="animation:fade .8s ease-out both"/>'
    g += f'<rect width="300" height="{hz}" fill="url(#{p}pink)" style="opacity:0;animation:fade 1.2s ease-in-out 1.2s both"/>'
    g += f'<clipPath id="{p}c"><rect width="300" height="{hz}"/></clipPath>'
    g += f'<g clip-path="url(#{p}c)"><g style="animation:sink 3s cubic-bezier(.4,0,.6,1) .2s both"><circle cx="214" cy="170" r="70" fill="url(#{p}sh)"/><circle cx="214" cy="170" r="30" fill="url(#{p}sun)"/></g></g>'
    g += f'<rect width="300" height="{hz}" fill="url(#{p}night)" style="opacity:0;animation:fade 1.2s ease-in 2.4s both"/>'
    g += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" style="opacity:0;animation:fade .5s ease-out {2.8 + i * .08:.1f}s both"/>'
                 for i, (x, y, r) in enumerate(((130, 70, .9), (170, 50, 1.2), (220, 80, .8), (260, 46, 1), (290, 96, .8), (190, 112, .7), (150, 120, .8))))
    g += f'<rect y="{hz}" width="300" height="110" fill="url(#{p}sea)" style="animation:fade .6s ease-out both"/>'
    g += (f'<g style="transform-origin:214px {hz}px;{tb}animation:col 3s ease-in .4s both">'
          + "".join(f'<rect x="{214 - w / 2}" y="{hz + 4 + k * 8}" width="{w}" height="3" rx="1.5" fill="#ffc07a"/>' for k, w in enumerate((70, 56, 42, 30, 20, 12))) + "</g>")
    g += path(f"M0 {hz}H300", stroke="#ffb0c8", w=.8, extra='opacity=".7"') + "</g>"
    for k, (x, y, s) in enumerate(((320, 110, 1), (340, 124, .8), (360, 102, .9), (382, 118, .7))):
        bird = (f'<g transform="translate({x} {y}) scale({s})"><g style="animation:flap .7s ease-in-out {-k * .2:.1f}s infinite">'
                + path("M-10 0Q-5 -5 0 0Q5 -5 10 0", stroke="#1a0626", w=1.8) + "</g>" + path("M-1 0h3l2 1", stroke="#1a0626", w=1.2) + "</g>")
        g += f'<g style="animation:fly 3s linear {1 + k * .12:.1f}s both">{bird}</g>'
    trunk = crm([(286, 310), (282, 250), (272, 196), (258, 150)], False)
    fr = "".join(frond(258, 150, L, a, b, p, "#14061f", "#ff7aa8", 12) for a, L, b in ((-170, 60, -.3), (-130, 64, -.25), (-80, 50, .1), (-30, 62, .3), (10, 58, .4), (150, 52, -.35)))
    g += path(trunk, stroke="#12041e", w=8) + path(trunk, stroke="#ff6aa0", w=1, extra='opacity=".5" transform="translate(-3 0)"')
    g += f'<g style="transform-origin:258px 150px;{tb}animation:sw 4s ease-in-out infinite">{fr}</g>'
    g += f'<g transform="translate(150 96) scale(1.5)">{tube(flamingo_d(), PINK, 1.5, 2.9, p)}</g>'
    g += tube("M120 214H300", CYAN, 1.4, 3.1, p, .6)
    g += tube("M136 206C152 196 168 196 176 204C168 202 164 208 170 212C178 216 192 212 200 206", CYAN, 1.3, 3.3, p, .7)
    g += "</g>"
    g += f'<g style="opacity:0;animation:late 1s ease-out 5s both">{neon("M246 74C256 64 270 62 278 70C270 68 266 74 272 78C280 82 292 78 298 72", CYAN, 1.4, p)}</g>'
    return d + g


def pcard_corner():
    """Bas droite : enseigne néon du flamant et son reflet sur le trottoir mouillé."""
    g, vb = bottom_flamingo()
    head, body = g.split("</style>", 1)
    return head + "</style>" + body + f'<g transform="translate(0 140) scale(1 -1)" opacity=".12">{body}</g>'


def asphalt():
    """Asphalte mouillé : grain fin."""
    g = ('<defs><filter id="ag" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/>'
         '<feColorMatrix values="0 0 0 0 1 0 0 0 0 1 0 0 0 0 1 0 0 0 .25 -.08"/></filter></defs>')
    return svg(g + '<rect width="200" height="200" filter="url(#ag)"/>', "0 0 200 200")


def build():
    pl, pc, pr = piece_side(1), piece_center(), piece_side(-1)
    css = [
        frame_css("mn-palmier", frame(), glow="#ff3fae88"),
        pframe_css("mn-ocean", [(pc[0], pc[1], "center", 220), (pl[0], pl[1], "left", 190), (pr[0], pr[1], "right", 190)], 84, 0,
                   sides=((side_neon(200, PINK, "sl"), "0 0 14 200"), (side_neon(150, CYAN, "sr"), "0 0 14 150"), 14, 200, 78), bot=(*bottom_flamingo(), 76, 72), glow="#ff3fae55"),
        fx_css("mn-coucher", scene4(), "0 0 300 300", "xMaxYMid slice"),
        pcard_css("mn-skyline",
                  f"{svg(pcard_corner(), '0 0 76 144')} right 6px bottom -4px/84px 160px no-repeat,"
                  "linear-gradient(90deg,#0000 30%,#ff3fae14 55%,#0000 62%,#35f0ff10 80%,#0000),"
                  f"{asphalt()} 0 0/200px 200px,radial-gradient(70% 50% at 50% 0,#3a0d4a,#0000 70%),linear-gradient(#170926,#0b0612)",
                  "", "0 0 800 240", top_url="var(--mnsky)",
                  after="inset:auto 0 0 0;height:45%;background:repeating-linear-gradient(90deg,#0000 0 22px,#ff3fae0d 22px 24px,#0000 24px 60px,#35f0ff0b 60px 61px)",
                  after_anim="mnwet 7s ease-in-out infinite alternate",
                  kf="@keyframes mnwet{from{transform:translateX(-12px);opacity:.6}to{transform:translateX(12px);opacity:1}}"),
        ":root{--mnsky:" + svg(banner(), "0 0 800 240", "preserveAspectRatio='xMidYMid slice'") + "}.banner.bn-mn-skyline{background:var(--mnsky) center/cover no-repeat}",
        name_css("mn-neon", "#ffe3f5", f"0 0 2px #fff,0 0 6px {PINK},0 0 14px {PINK},0 0 26px #ff3fae88", "0%,92%,96%,100%{opacity:1}94%{opacity:.55}"),
    ]
    return {
        "css": "\n".join(css),
        "curs": {"mn-voiture": [cursor_(), 5, 5]},
        "trails": {"mn-neon": {"sprites": [streak(PINK), streak(CYAN)], "size": [16, 20], "vx": [0, 0], "vy": [0, 0], "life": [420, 700],
                               "orient": True, "seq": True, "shrink": .2}},
        "labels": {"frame": [["mn-palmier", "Palmier néon"]], "pframe": [["mn-ocean", "Ocean Drive"]],
                   "effect": [["mn-coucher", "De l'heure dorée aux néons"]], "banner": [["mn-skyline", "Miami au crépuscule"]], "pcard": [["mn-skyline", "Ocean Drive la nuit"]],
                   "name": [["mn-neon", "Néon rose"]], "cur": [["mn-voiture", "Voiture rétro"]], "trail": [["mn-neon", "Sillage néon"]]},
        "packs": {"miami-nights": ["Miami Nights", "Palmiers néon, soleil rétro, flamant rose et Ocean Drive au crépuscule."]},
        "hero": {"miami": ["bn-mn-skyline", "Nouveau"]},
        "en": {"Palmier néon": "Neon palm", "Ocean Drive": "Ocean Drive", "De l'heure dorée aux néons": "Golden hour to neon", "Ocean Drive la nuit": "Ocean Drive at night", "Miami au crépuscule": "Miami at dusk",
               "Néon rose": "Pink neon", "Voiture rétro": "Retro car", "Sillage néon": "Neon streak", "Nouveau": "New",
               "Palmiers néon, soleil rétro, flamant rose et Ocean Drive au crépuscule.": "Neon palms, retro sun, pink flamingo and Ocean Drive at dusk."},
    }


if __name__ == "__main__":
    write("miami-nights", "pack_miami_nights.py", build())
