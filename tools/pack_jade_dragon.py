"""Pack « Dragon de jade » (v3) : dragon oriental serpentin aux écailles de jade et d'or, nuages stylisés, perle de feu.

Créations originales (dessins faits pour TikWave). Lancer : .venv/Scripts/python.exe tools/pack_jade_dragon.py
"""
import math
import re
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_e import banner_css, crm, f, frame_css, frames, lg, mix, pfx_css, poly, rg, sample, sparkle, sprite, svg, tube, write  # noqa: E402

# Jade (sombre → reflet), or, nuages, perle
J0, J1, J2, J3, J4 = "#04241b", "#0b4a37", "#178a5e", "#4cc88d", "#c4f7da"
G0, G1, G2, G3, G4 = "#4a2c04", "#9a640c", "#dba229", "#ffdc7e", "#fff5cf"
EMB = "#ff8a3a"


class D:
    """Définitions d'un dessin (identifiants préfixés : un SVG = un préfixe)."""

    def __init__(s, p):
        s.p, s.defs, s.n = p, "", 0

    def id(s, k):
        return f"{s.p}{k}"

    def add(s, x):
        s.defs += x

    def out(s, g):
        """<defs> réduits à ce que le dessin utilise vraiment (poids du fichier)."""
        pending = [i for i in re.split(r'(?=<(?:linearGradient|radialGradient|pattern|filter|clipPath|path id=))', s.defs) if i]
        keep, text, changed = [], g, True
        while changed:
            changed = False
            for it in pending[:]:
                m = re.search(r'id="([^"]+)"', it)
                if m and ("#" + m.group(1) + ")" in text or "#" + m.group(1) + '"' in text):
                    keep.append(it)
                    text += it
                    pending.remove(it)
                    changed = True
        return "<defs>" + "".join(keep) + "</defs>" + g

    def base(s):
        p = s.p
        s.add(lg(p + "gold", [(0, G4), (.35, G3), (.7, G2), (1, G1)], 0, 0, .3, 1)
              + lg(p + "fin", [(0, G3), (.5, G2), (1, "#b8561a")], 0, 0, 0, 1)
              + lg(p + "head", [(0, J4), (.3, J3), (.65, J2), (1, J1)], .2, 0, .5, 1)
              + lg(p + "horn", [(0, G4), (.5, "#e8d39a"), (1, "#8a6a2a")], 0, 0, 1, 1)
              + lg(p + "mane", [(0, G4), (.4, G3), (1, "#c2661a")], 0, 0, 1, .4)
              + rg(p + "eye", [(0, "#fffbe0"), (.45, "#ffc23a"), (1, "#c2400c")])
              + rg(p + "pearl", [(0, "#ffffff"), (.35, "#fff3c8"), (.75, "#ffc45a"), (1, "#d8741a")], .4, .38, .62)
              + rg(p + "pglow", [(0, "#ffe7a0", .9), (.45, "#ffc45a", .35), (1, "#ff9a3a", 0)])
              + rg(p + "cl", [(0, "#ffffff"), (.55, "#e2fbef"), (1, "#8fd4bb")], .45, .3, .75)
              + rg(p + "clb", [(0, "#8ec9b6"), (1, "#3d7f6c")], .45, .3, .75)
              + f'<pattern id="{p}sc" width="5" height="3.6" patternUnits="userSpaceOnUse">'
              f'<path d="M0 3.6A2.5 2.5 0 0 1 5 3.6M-2.5 1.8A2.5 2.5 0 0 1 2.5 1.8M2.5 1.8A2.5 2.5 0 0 1 7.5 1.8" fill="none" stroke="{J0}" stroke-width=".55" opacity=".7"/>'
              f'<path d="M.8 3.1A1.8 1.8 0 0 1 2.4 2.2M3.3 1.3A1.8 1.8 0 0 1 4.9 .4" fill="none" stroke="{J4}" stroke-width=".4" opacity=".55"/></pattern>'
              + lg(p + "sheen", [(0, "#fff", 0), (.5, "#fff", .55), (1, "#fff", 0)], 0, 0, 1, 0))
        return s


# ── Tête vue de profil, tournée vers la gauche, cou à l'origine (dessin original)
def strand(base, ang, L, w, bend, n=4):
    """Mèche effilée en S (crinière, flammes) : contour d'un petit tube."""
    a = math.radians(ang)
    dx, dy, px, py = math.cos(a), math.sin(a), -math.sin(a), math.cos(a)
    pts = [(base[0] + dx * L * t + px * math.sin(math.pi * t * 1.3) * bend, base[1] + dy * L * t + py * math.sin(math.pi * t * 1.3) * bend) for t in [i / (n - 1) for i in range(n)]]
    return tube(pts, [w * (1 - i / (n - 1)) ** .8 + .25 for i in range(n)], 1)[0]


def head(d, sc=1.0):
    """Tête de profil tournée vers la gauche, cou à l'origine. Pas de visage « mignon » : œil fendu, museau long, bois d'ivoire."""
    p = d.p
    back = "".join(strand((4 + 3 * math.cos(math.radians(a)), 5 * math.sin(math.radians(a))), a * .45 + 8, L, 4.2, b)
                   for a, L, b in ((-80, 30, 4), (-40, 36, -5), (0, 34, 5), (40, 28, -4), (75, 22, 3)))
    front = "".join(strand((2 + 3 * math.cos(math.radians(a)), 4 * math.sin(math.radians(a))), a * .5 + 4, L, 3.6, b)
                    for a, L, b in ((-100, 26, -4), (-60, 31, 5), (-20, 30, -5), (20, 27, 4), (60, 22, -3), (95, 16, 3)))
    horn = (f'<path d="M-5-11C1-19 12-26 31-34C26-30 21-27 18-24C21-28 22-33 20-38C25-33 25-28 22-22C18-17 12-13 6-10C3-8.5-1-8-5-8Z" '
            f'fill="url(#{p}horn)" stroke="#5a4012" stroke-width=".8" stroke-linejoin="round"/>'
            f'<path d="M-1-12.4C6-18 14-23 27-31M18-24.5C20-28 20.5-32 20-36" fill="none" stroke="#fffbe8" stroke-width=".7" stroke-linecap="round" opacity=".85"/>'
            f'<path d="M2-13.6 4-12M7-16.6 9-15M12-19.6 14-18" stroke="#6a4c18" stroke-width=".6" opacity=".7"/>')
    skull = ("M8-10C2-14-6-15.5-12-15C-16-14.6-19-12.2-22-10.8C-27-10.2-32-10.6-36-10.8C-40-11-43.4-8.6-43.4-5.2"
             "C-43.4-3.2-42-1.8-40.2-1.6L-27-.6-15 .8-4 4C1 7 5 8.5 9 8Z")
    jaw = "M-4 4-15 3.4-27 3.2-35.4 4C-37.8 4.6-37.8 7.4-35.6 8.2C-29 9.6-18 9.8-9 9C-5 8.6-1 7.6-4 4Z"
    g = f'<g transform="scale({f(sc)})">'
    g += f'<g style="transform-origin:4px 0;animation:mw 4.6s ease-in-out infinite alternate"><path d="{back}" fill="{J2}" stroke="{J0}" stroke-width=".6"/></g>'
    g += f'<g transform="translate(6 -3) rotate(-10)" opacity=".7">{horn}</g>' + horn
    g += f'<path d="M-40.2-1.6-27-.6-15 .8-4 4-15 3.4-27 3.2-35.4 4Z" fill="#4a0e0c"/><path d="M-38-1.4-37 1.2-36-1.2ZM-31-.9-30 1.6-29-.8ZM-33 3.6-32 1.4-31 3.4Z" fill="{G4}"/>'
    g += f'<path d="{jaw}" fill="url(#{p}head)" stroke="{J0}" stroke-width=".8" stroke-linejoin="round"/>'
    g += f'<path d="M-34.6 7.6C-28 9-18 9.2-9 8.4" fill="none" stroke="{G2}" stroke-width="1.3" stroke-linecap="round"/>'
    g += f'<path d="{skull}" fill="url(#{p}head)" stroke="{J0}" stroke-width=".9" stroke-linejoin="round"/>'
    g += f'<path d="{skull}" fill="url(#{p}sc)" opacity=".45"/>'
    g += f'<path d="M-5-13C-10-14-15-13.2-20-10.6C-15-11.2-10-11-6-10Z" fill="{G2}" stroke="{G0}" stroke-width=".5"/>'
    g += f'<path d="M-39.4-7.8C-38-10-35.2-9.6-35.4-7.4C-35.6-6-37.4-6-37.2-7.4" fill="none" stroke="{J0}" stroke-width=".8" stroke-linecap="round"/>'
    g += f'<path d="M-42-5.6C-38-9.4-30-9.8-23-10.2" fill="none" stroke="{J4}" stroke-width=".9" stroke-linecap="round" opacity=".85"/>'
    g += f'<path d="M-2 2.6C3 6 7 11 13 13.6L8 9.8 14 9.6 7 6.8 12 4.4 4 3.8Z" fill="url(#{p}fin)" stroke="{G0}" stroke-width=".6" stroke-linejoin="round"/>'
    g += f'<g style="transform-origin:4px 0;animation:mw 3.8s ease-in-out -1.2s infinite alternate"><path d="{front}" fill="url(#{p}mane)" stroke="{G0}" stroke-width=".6"/></g>'
    g += f'<circle cx="-17.6" cy="-8.6" r="3.6" fill="#ffb03a" opacity=".4" style="animation:glow 2.6s ease-in-out infinite"/>'
    g += f'<path d="M-20.6-8.4C-19-10.2-16.2-10.4-14.6-8.8C-16.2-7.4-19-7.2-20.6-8.4Z" fill="url(#{p}eye)" stroke="{J0}" stroke-width=".5"/>'
    g += f'<path d="M-17.4-9.9V-7.5" stroke="#1a0802" stroke-width=".9" stroke-linecap="round"/>'
    wk = "M-42.6-4C-48 1-48 9-40 13C-33 16.5-30 23-34 30"
    g += (f'<g style="transform-origin:-42px -4px;animation:wk 3.2s ease-in-out infinite alternate"><path d="{wk}" fill="none" stroke="{G1}" stroke-width="1.5" stroke-linecap="round"/>'
          f'<path d="{wk}" fill="none" stroke="{G4}" stroke-width=".5" stroke-linecap="round"/></g>')
    g += (f'<g style="transform-origin:-38px 0;animation:wk 3.8s ease-in-out -1s infinite alternate"><path d="M-38-1C-42 5-38 11-30 12C-24 13-21 17-23 22" fill="none" stroke="{G1}" stroke-width="1.1" stroke-linecap="round"/></g>')
    return g + "</g>"


def place_head(pt, T, sc):
    if T[0] < 0:
        return f'translate({f(pt[0])} {f(pt[1])}) scale(-1 1) rotate({f(math.degrees(math.atan2(T[1], -T[0])))})'
    return f'translate({f(pt[0])} {f(pt[1])}) rotate({f(math.degrees(math.atan2(T[1], T[0])))})'


def claw(d, x, y, rot, sc=1):
    """Patte avant repliée : bras écailleux, touffe dorée au coude, quatre griffes d'ivoire tendues vers l'avant (-x)."""
    p = d.p
    arm = tube(sample([(0, 0), (-1, 7), (-6, 12), (-13, 13)], 7), [4.2, 3.8, 3.4, 3, 2.7, 2.5, 2.4], 1, tip=False)[0]
    g = f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({f(sc)})">'
    g += f'<path d="{strand((-1, 9), 40, 9, 2.6, 2)}{strand((0, 7), 15, 8, 2.2, -2)}" fill="url(#{p}mane)" stroke="{G0}" stroke-width=".5"/>'
    g += f'<path d="{arm}" fill="url(#{p}head)" stroke="{J0}" stroke-width=".7"/><path d="{arm}" fill="url(#{p}sc)" opacity=".5"/>'
    for a, L in ((150, 5.6), (175, 6.4), (200, 6), (235, 4.6)):
        r = math.radians(a)
        bx, by = -13 + 2 * math.cos(r), 13 + 2 * math.sin(r)
        ex, ey = bx + L * math.cos(r - .35), by + L * math.sin(r - .35)
        g += f'<path d="M{f(bx)} {f(by - .9)}Q{f(ex + .6)} {f(ey - 1.6)} {f(ex)} {f(ey)}Q{f(ex + .2)} {f(ey + .3)} {f(bx)} {f(by + .9)}Z" fill="#fff4d8" stroke="#6a4c18" stroke-width=".5"/>'
    return g + "</g>"


def body(d, ctrl, wmax, n=30, side=1, wtail=1.6, neck=.75, fins=True, sheen=True, tail=True, rnd=7):
    """Corps serpentin : nageoires dorsales, jade ombré en 3 tons, écailles, ventre doré, reflet qui passe."""
    p = d.p
    pts = sample(ctrl, n)
    W = []
    for i in range(n):
        t = i / (n - 1)
        prof = (neck + (1 - neck) * min(1, t / .14)) * (1 - t) ** .75
        W.append(max(wtail, wmax * prof))
    outline, up, lo, T, N = tube(pts, W, side)
    d.n += 1
    bid = f"{p}b{d.n}"
    d.add(f'<path id="{bid}" d="{outline}"/><clipPath id="{bid}c"><use href="#{bid}"/></clipPath>')
    g = ""
    if fins:
        fn = ""
        k = rnd
        for i in range(3, n - 3, 2):
            k = (k * 29 + 13) % 31
            h = W[i] * (.8 + (k % 7) * .09) + 1.4
            a, b, c = up[i - 1], up[i + 1], up[i]
            tx = c[0] + N[i][0] * h + T[i][0] * h * .75
            ty = c[1] + N[i][1] * h + T[i][1] * h * .75
            mx, my = c[0] + N[i][0] * h * .55 - T[i][0] * h * .1, c[1] + N[i][1] * h * .55 - T[i][1] * h * .1
            fn += f"M{f(a[0])} {f(a[1])}Q{f(mx)} {f(my)} {f(tx)} {f(ty)}Q{f(c[0] + T[i][0] * h * .4)} {f(c[1] + T[i][1] * h * .4)} {f(b[0])} {f(b[1])}Z"
        g += f'<path d="{fn}" fill="url(#{p}fin)" stroke="{G0}" stroke-width=".7" stroke-linejoin="round"/>'
    if tail:
        e, t_ = pts[-1], T[-1]
        nn = N[-1]
        tf = ""
        for s_, L in ((-1, 14), (-.4, 18), (.3, 16), (1, 12)):
            tx, ty = e[0] + t_[0] * L + nn[0] * s_ * 8, e[1] + t_[1] * L + nn[1] * s_ * 8
            tf += f"M{f(e[0])} {f(e[1])}Q{f(e[0] + t_[0] * L * .5 + nn[0] * s_ * 7)} {f(e[1] + t_[1] * L * .5 + nn[1] * s_ * 7)} {f(tx)} {f(ty)}Q{f(e[0] + t_[0] * L * .6)} {f(e[1] + t_[1] * L * .6)} {f(e[0])} {f(e[1])}Z"
        g += f'<path d="{tf}" fill="url(#{p}mane)" stroke="{G0}" stroke-width=".6"/>'
    # jade : base sombre, puis bandes plus claires décalées vers le dos (volume de tube)
    g += f'<use href="#{bid}" fill="{J1}"/><g clip-path="url(#{bid}c)">'
    o1 = [w * .3 for w in W]
    g += f'<path d="{tube(pts, [w * .78 for w in W], side, o1)[0]}" fill="{J2}"/>'
    g += f'<path d="{tube(pts, [w * .4 for w in W], side, [w * .42 for w in W])[0]}" fill="{J3}"/>'
    g += f'<use href="#{bid}" fill="url(#{p}sc)"/>'
    hl = [(q[0] + nn[0] * w * .68, q[1] + nn[1] * w * .68) for q, nn, w in zip(pts, N, W)]
    g += f'<path d="{crm(hl[2:-3], False)}" fill="none" stroke="{J4}" stroke-width="{f(wmax * .12)}" stroke-linecap="round" opacity=".75"/>'
    # ventre : plaques dorées
    inner = [(q[0] - nn[0] * w * .42, q[1] - nn[1] * w * .42) for q, nn, w in zip(pts, N, W)]
    m = n - 2
    g += f'<path d="{crm(lo[:m] + inner[:m][::-1])}" fill="url(#{p}gold)"/>'
    mid = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(lo[1:m], inner[1:m])]
    # plaques du ventre : tirets très courts et aussi larges que la bande = traits en travers
    g += f'<path d="{crm(mid, False)}" fill="none" stroke="{G0}" stroke-width="{f(wmax * .6)}" stroke-dasharray=".55 {f(wmax * .26)}" opacity=".7"/>'
    if sheen:
        xs = [q[0] for q in pts]
        ys = [q[1] for q in pts]
        x0, y0, x1, y1 = min(xs) - 20, min(ys) - 20, max(xs) + 20, max(ys) + 20
        g += (f'<rect x="{f(x0 - 40)}" y="{f(y0)}" width="40" height="{f(y1 - y0)}" fill="url(#{p}sheen)" transform="skewX(-20)" '
              f'style="animation:sheen 5s ease-in-out infinite;--sx:{f(x1 - x0 + 80)}px"/>')
    g += "</g>"
    g += f'<use href="#{bid}" fill="none" stroke="{J0}" stroke-width=".9" stroke-linejoin="round"/>'
    return g, pts, T, N, W


def cloud(d, x, y, s=1, back=False, flip=False, tail=1):
    """Nuage porte-bonheur : trois lobes enroulés en volutes et une longue traîne effilée."""
    p = d.p
    fill = f"url(#{p}clb)" if back else f"url(#{p}cl)"
    olc = "#2a6656" if back else "#b98a2e"
    tr = f'translate({f(x)} {f(y)}) scale({f(-s if flip else s)} {f(s)})'
    body = ("M-14 6C-20 6-21-2-15-3C-15-10-6-12-2-7C0-15 13-16 16-8C20-12 28-9 27-3C34-4 36 4 31 6"
            + (f"C44 6 54 4 {f(64 * tail)} 0C56 6 46 10 30 10" if tail else "C30 9 28 10 26 10") + "L-12 10C-17 10-18 6-14 6Z")
    g = f'<g transform="{tr}"><path d="{body}" fill="{fill}" stroke="{olc}" stroke-width="1.2" stroke-linejoin="round"/>'
    if not back:
        g += (f'<path d="M-8 5C-12 3-11-2-7-2C-4-2-4 2-6 2M8 3C4-1 6-8 11-7C15-6 14-1 11-1M22 5C20 2 22-2 25-1" fill="none" stroke="#c9a14a" stroke-width="1" stroke-linecap="round"/>'
              f'<path d="M-14-1C-12-6-6-9-2-7M2-10C6-14 12-13 15-9" fill="none" stroke="#fff" stroke-width="1.2" stroke-linecap="round" opacity=".9"/>')
    return g + "</g>"


def pearl(d, x, y, r, flames=True):
    p = d.p
    g = f'<g transform="translate({f(x)} {f(y)})">'
    g += f'<circle r="{f(r * 3)}" fill="url(#{p}pglow)" style="animation:pp 2.8s ease-in-out infinite"/>'
    if flames:
        fl = ""
        for i, a in enumerate((-90, -40, -140, 10, -190, 50)):
            L = r * (2.3 if i < 1 else 1.9 if i < 3 else 1.5)
            ra = math.radians(a)
            tx, ty = math.cos(ra) * L, math.sin(ra) * L - r * .3
            fl += (f'<path d="M{f(math.cos(ra - .7) * r * .8)} {f(math.sin(ra - .7) * r * .8)}Q{f(tx * .8 + math.cos(ra + 1.2) * r * .6)} {f(ty * .8 + math.sin(ra + 1.2) * r * .6)} {f(tx)} {f(ty)}'
                   f'Q{f(tx * .5)} {f(ty * .55)} {f(math.cos(ra + .7) * r * .8)} {f(math.sin(ra + .7) * r * .8)}Z" style="transform-origin:0 0;animation:fl {1.4 + i * .23:.2f}s ease-in-out {-i * .3:.1f}s infinite alternate"/>')
        g += f'<g fill="{EMB}" opacity=".9">{fl}</g><g fill="{G3}" transform="scale(.66)">{fl}</g>'
    g += f'<circle r="{f(r)}" fill="url(#{p}pearl)" stroke="#b25a12" stroke-width="{f(r * .08)}"/>'
    g += f'<path d="M{f(-r * .55)} {f(-r * .2)}A{f(r * .6)} {f(r * .6)} 0 0 1 {f(r * .1)} {f(-r * .62)}" fill="none" stroke="#fff" stroke-width="{f(r * .2)}" stroke-linecap="round" opacity=".9"/>'
    g += f'<path d="M{f(-r * .5)} {f(r * .45)}A{f(r * .7)} {f(r * .7)} 0 0 0 {f(r * .55)} {f(r * .35)}" fill="none" stroke="#ffe2a0" stroke-width="{f(r * .12)}" stroke-linecap="round" opacity=".7"/>'
    return g + "</g>"


KFS = ("<style>@keyframes mw{0%{transform:rotate(-3deg)}100%{transform:rotate(4deg)}}@keyframes wk{0%{transform:rotate(-6deg)}100%{transform:rotate(7deg)}}"
       "@keyframes pp{0%,100%{opacity:.7;transform:scale(.92)}50%{opacity:1;transform:scale(1.08)}}"
       "@keyframes fl{0%{transform:scale(.85) rotate(-6deg)}100%{transform:scale(1.1) rotate(6deg)}}"
       "@keyframes sheen{0%,55%{transform:skewX(-20deg) translateX(0)}100%{transform:skewX(-20deg) translateX(var(--sx))}}"
       "@keyframes mist{0%{transform:translateX(-30px)}100%{transform:translateX(30px)}}</style>")


def dragon(d, ctrl, wmax, head_sc, side=1, legs=(), n=30, **kw):
    """Corps + tête + pattes. legs = [(indice du point, angle, taille)]."""
    g, pts, T, N, W = body(d, ctrl, wmax, n, side, **kw)
    lg_ = ""
    for i, rot, sc in legs:
        q = (pts[i][0] - N[i][0] * W[i] * .6, pts[i][1] - N[i][1] * W[i] * .6)
        lg_ += claw(d, q[0], q[1], rot, sc)
    return lg_ + g + f'<g transform="{place_head(pts[0], T[0], 1)}">{head(d, head_sc)}</g>', pts


# ── Cadre de profil : le dragon court le long du haut et redescend à droite (coordonnées : coin haut droit de la carte = 0,0)
PF_W, PF_H = 520, 330
SPINE = [(-178, 44), (-154, 36), (-128, 46), (-102, 36), (-78, 24), (-56, 32), (-38, 50), (-25, 70), (-20, 94), (-24, 118), (-17, 144), (-20, 168),
         (-25, 190), (-18, 212), (-16, 232)]


def pframe_art():
    d = D("t").base()
    d.add('<filter id="tblur" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="1.4"/></filter>')
    g = KFS
    g += f'<g filter="url(#tblur)" opacity=".75">{cloud(d, -430, 26, .9, back=True)}{cloud(d, -330, 16, .8, back=True, flip=True)}{cloud(d, -150, 18, 1.1, back=True)}{cloud(d, -56, 16, .9, back=True, flip=True)}</g>'
    dr, pts = dragon(d, SPINE, 16, 1.5, legs=((4, -10, 1.3),), n=26)
    g += dr
    g += cloud(d, -104, 22, .85) + cloud(d, -34, 32, .8, flip=True) + cloud(d, -2, 150, .7, flip=True) + cloud(d, -300, 30, .75) + cloud(d, -392, 20, .7, flip=True)
    g += pearl(d, -262, 54, 8)
    g += sparkle(-226, 10, 4, G4, 0) + sparkle(-276, 50, 3, "#fff", 1.1) + sparkle(-60, 12, 3.4, G4, .6) + sparkle(-150, 76, 2.6, J4, 1.6) + sparkle(-350, 10, 3, G4, 2)
    return d, g


def bottom_art():
    d = D("q").base()
    g = cloud(d, 18, 12, .5, tail=0) + cloud(d, 64, 28, .9, flip=True, tail=.8) + sparkle(36, 8, 3, G4, .4) + sparkle(80, 10, 2.4, "#fff", 1.4)
    return d.out(g)


def pframe_css():
    d, g = pframe_art()
    art = svg(KFS + d.out(g), f"-{PF_W} 0 {PF_W} {PF_H}")
    bot = svg(bottom_art(), "0 0 86 46")
    v = "dj-nuages"
    return (f'.pfr.pf-{v}{{box-shadow:inset 0 0 0 1px #d8b45a26;background:none;filter:drop-shadow(0 2px 3px #000b)}}'
            f'.pfr.pf-{v}::before{{z-index:2;background:{art} right top/{PF_W}px {PF_H}px no-repeat}}'
            f'.pfr.pf-{v}::after{{background:{bot} right 6px bottom 4px/86px 46px no-repeat}}')


# ── Décoration d'avatar : petit dragon lové sur le haut et la droite, tête en haut à gauche qui guette sa perle
def frame_art():
    d = D("f").base()
    ctrl = [(50 + r * math.cos(math.radians(a)), 50 + r * math.sin(math.radians(a))) for a, r in
            ((-142, 58), (-122, 61), (-100, 57), (-78, 61), (-56, 58), (-34, 62), (-14, 58), (4, 61), (18, 58))]
    g = KFS + cloud(d, 112, 96, .5, back=True, flip=True, tail=.6)
    dr, pts = dragon(d, ctrl, 8.6, .78, n=20, rnd=3)
    g += dr
    g += cloud(d, 98, 6, .48, tail=.5)
    g += pearl(d, -10, 44, 6.5)
    g += sparkle(112, 30, 3.4, G4, 0) + sparkle(-14, 20, 2.6, "#fff", 1.2) + sparkle(70, -18, 2.8, G4, .7) + sparkle(-6, 76, 2.2, J4, 1.8)
    return d.out(g)


# ── Effet de profil : nuages qui roulent, le dragon traverse la carte en chassant sa perle, gerbe d'écailles d'or
def scene_art():
    d = D("e").base()
    d.add(rg("eray", [(0, "#fff2b8", .85), (.4, "#ffd36a", .3), (1, "#ffb03a", 0)]))
    kf = ("<style>@keyframes calm{0%,72%{opacity:1}100%{opacity:0}}@keyframes in{from{opacity:0}to{opacity:1}}"
          "@keyframes roll{from{transform:translateX(150px);opacity:0}to{transform:none;opacity:1}}"
          "@keyframes fly{0%{transform:translate(330px,20px) rotate(-6deg)}100%{transform:translate(-340px,-70px) rotate(5deg)}}"
          "@keyframes undul{0%{transform:scaleY(.9) skewX(-4deg)}100%{transform:scaleY(1.08) skewX(4deg)}}"
          "@keyframes rays{from{transform:rotate(0)}to{transform:rotate(40deg)}}"
          "@keyframes burst{0%{transform:translate(0,0) scale(.3);opacity:0}15%{opacity:1}100%{transform:translate(var(--x),var(--y)) scale(1) rotate(200deg);opacity:0}}"
          "@keyframes flare{0%{transform:scale(0);opacity:0}30%{transform:scale(1.2);opacity:1}100%{transform:scale(2.2);opacity:0}}"
          "@keyframes end{from{opacity:0}to{opacity:.28}}@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}</style>")
    g = KFS + kf + '<g style="animation:calm 4.6s ease-in forwards">'
    # lueur et rayons derrière
    rays = "".join(f'<path d="M0 0L{f(130 * math.cos(math.radians(a - 4)))} {f(130 * math.sin(math.radians(a - 4)))}L{f(130 * math.cos(math.radians(a + 4)))} {f(130 * math.sin(math.radians(a + 4)))}Z"/>' for a in range(0, 360, 30))
    g += (f'<g transform="translate(222 112)" style="animation:in 1.2s ease-out both"><circle r="120" fill="url(#eray)"/>'
          f'<g fill="#ffe7a0" opacity=".16" style="animation:rays 5s linear both">{rays}</g></g>')
    # nuages : loin (flous, lents) puis proches (rapides) = parallaxe
    g += f'<g style="animation:roll 1.4s cubic-bezier(.2,.8,.2,1) both" opacity=".6">{cloud(d, 170, 96, 1.5, back=True)}{cloud(d, 250, 160, 1.3, back=True, flip=True)}</g>'
    # le dragon (corps en S, tête à gauche) et sa perle devant
    ctrl = [(0, 0), (26, -10), (54, 4), (82, 18), (110, 6), (138, -10), (166, -2), (192, 12), (214, 6)]
    dr, pts = dragon(d, ctrl, 13, 1.25, n=20, sheen=False)
    g += (f'<g style="animation:fly 2.7s cubic-bezier(.45,.1,.55,.9) .8s both"><g transform="translate(150 112)">'
          f'<g style="transform-origin:100px 0;animation:undul .7s ease-in-out infinite alternate">{dr}</g>{pearl(d, -66, 6, 8)}</g></g>')
    g += f'<g style="animation:roll 1.1s cubic-bezier(.2,.8,.2,1) .25s both">{cloud(d, 214, 118, 1.2, flip=True)}{cloud(d, 236, 196, 1)}</g>'
    # éclair de la perle et gerbe d'écailles d'or (2,3 s)
    sh = ""
    for i in range(14):
        a = math.radians(i * 360 / 14 + 7)
        L = 70 + (i * 37) % 50
        piece = (f'<path d="M0-5C4-5 6-1 6 2C3 4-3 4-6 2C-6-1-4-5 0-5Z" fill="{G3 if i % 2 else J3}" stroke="{G0 if i % 2 else J0}" stroke-width=".8"/>'
                 if i % 3 else sparkle(0, 0, 6, G4))
        sh += f'<g style="--x:{f(L * math.cos(a))}px;--y:{f(L * math.sin(a))}px;animation:burst 1.3s cubic-bezier(.1,.7,.3,1) {2.2 + (i % 4) * .05:.2f}s both">{piece}</g>'
    g += f'<g transform="translate(218 112)"><circle r="40" fill="url(#eray)" style="animation:flare 1.2s ease-out 2.1s both"/>{sh}</g>'
    g += "".join(sparkle(x, y, s_, G4, i * .5, 1.8) for i, (x, y, s_) in enumerate(((250, 96, 5), (190, 92, 3.5), (276, 160, 4), (150, 190, 3))))
    g += "</g>"
    # état calme : une petite perle discrète en haut à droite
    g += f'<g style="animation:end 1s ease-out 4.4s both"><g style="animation:bob 4s ease-in-out infinite">{pearl(d, 262, 96, 5, flames=False)}</g></g>'
    return d.out(g)


# ── Bandeau : pics de karst dans la brume à l'aube, le dragon serpente entre les nuages au centre
def peaks(x0, base, seed, n, hmin, hmax, fill, stroke, w=60):
    out, x, k = "", x0, seed
    for _ in range(n):
        k = (k * 37 + 11) % 97
        bw, bh = w * .6 + k % 30, hmin + (k * 3) % (hmax - hmin)
        out += f"M{f(x - bw * .2)} {base}C{f(x)} {f(base - bh * .5)} {f(x + bw * .12)} {f(base - bh)} {f(x + bw * .4)} {f(base - bh)}C{f(x + bw * .7)} {f(base - bh)} {f(x + bw * .75)} {f(base - bh * .45)} {f(x + bw * 1.1)} {base}Z"
        x += bw * .75
    return f'<path d="{out}" fill="{fill}" stroke="{stroke}" stroke-width="1"/>'


def banner_art():
    d = D("n").base()
    d.add(lg("nsky", [(0, "#0c3b3a"), (.45, "#2f7a66"), (.78, "#cfb86e"), (1, "#ffe2a0")]) + rg("nsun", [(0, "#fff7d6"), (.3, "#ffe08a", .9), (1, "#ffb03a", 0)])
          + lg("nmist", [(0, "#e8fff4", 0), (.5, "#e8fff4", .5), (1, "#e8fff4", 0)]))
    g = KFS + '<rect width="800" height="240" fill="url(#nsky)"/><circle cx="400" cy="120" r="150" fill="url(#nsun)"/><circle cx="400" cy="120" r="46" fill="#fff4cc" opacity=".9"/>'
    g += peaks(-20, 210, 5, 18, 70, 140, "#7fb8a4", "#6aa592")
    g += f'<rect x="-40" y="140" width="880" height="60" fill="url(#nmist)" style="animation:mist 14s ease-in-out infinite alternate"/>'
    g += peaks(-40, 228, 11, 14, 60, 120, "#2f6f5c", "#1e5446", 80)
    g += f'<g filter="url(#nblur)">{cloud(d, 120, 120, 2, back=True)}{cloud(d, 620, 100, 2.2, back=True, flip=True)}</g>'
    d.add('<filter id="nblur"><feGaussianBlur stdDeviation="2"/></filter>')
    ctrl = [(340, 112), (378, 96), (420, 112), (460, 134), (502, 120), (540, 96), (580, 102), (612, 126), (640, 140)]
    dr, pts = dragon(d, ctrl, 16, 1.6, legs=((4, -10, 1.3), (11, -10, 1.1)), n=22)
    g += cloud(d, 510, 92, 1.3, back=True) + dr
    g += cloud(d, 460, 150, 1.6) + cloud(d, 600, 72, 1.1, flip=True) + pearl(d, 262, 104, 13)
    g += f'<rect x="-40" y="190" width="880" height="44" fill="url(#nmist)" style="animation:mist 10s ease-in-out -4s infinite alternate"/>'
    g += peaks(-60, 248, 23, 10, 40, 90, "#0f3a30", "#071f19", 110)
    g += cloud(d, 60, 206, 1.6) + cloud(d, 740, 214, 1.5, flip=True)
    g += "".join(sparkle(x, y, s_, G4, i * .6) for i, (x, y, s_) in enumerate(((250, 70, 4), (180, 132, 3), (650, 60, 3.5), (330, 40, 3))))
    return d.out(g)


# ── Curseur : perle de feu (lisible à 28 px)
CURSOR = '<defs><radialGradient id="djp" cx="0.38" cy="0.34" r="0.7"><stop offset="0" stop-color="#ffffff"/><stop offset="0.3" stop-color="#fff6d8"/><stop offset="0.7" stop-color="#ffc45a"/><stop offset="1" stop-color="#c8600e"/></radialGradient><linearGradient id="djf" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff3a0"/><stop offset="0.45" stop-color="#ff9a2a"/><stop offset="1" stop-color="#e0361a"/></linearGradient></defs><path d="M14 2.4C15.6 5.4 19.6 6 20.6 9.6 22 8.4 23.6 9.2 23.4 12.4 22.4 10.8 21 11.4 21.2 13.6L6.8 13.6C6.6 11.4 5.2 10.8 4.6 12.4 4.4 9.6 6 8.4 7.4 9.6 8.4 6.6 11 6.6 11.2 4.2 12.4 5.4 13 6.4 12.8 8 13.8 6.2 14.4 4.6 14 2.4Z" fill="url(#djf)" stroke="#8a2a06" stroke-width=".8"/><path d="M14 6.4C15 8.4 17.4 9 17.8 11.6L10.2 11.6C10.6 9.8 12.6 9.2 14 6.4Z" fill="#fff3a0" opacity=".85" stroke="none"/><circle cx="14.7" cy="17" r="7.2" fill="#000" opacity=".3" stroke="none"/><circle cx="14" cy="16" r="7.2" fill="url(#djp)" stroke="#7a3a0a" stroke-width=".9"/><path d="M9.6 14.6A4.8 4.8 0 0 1 13.6 10.8" fill="none" stroke="#fff" stroke-opacity="0.95" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M18 21.2A6 6 0 0 0 20.6 17" fill="none" stroke="#fff3c8" stroke-opacity="0.45" stroke-width="0.8" stroke-linecap="round" stroke-linejoin="round"/><path d="M20.6 11.7L21 12.6 21.9 13 21 13.4 20.6 14.3 20.2 13.4 19.3 13 20.2 12.6Z" fill="#fff" stroke="none"/>'


def scale_seg(c1, c2, c3, fin=True):
    """Tronçon de corps orienté vers la droite : écailles, ventre doré, nageoire — la traînée devient un ruban de dragon."""
    g = (f'<defs>{lg("sg", [(0, c3), (.5, c2), (1, c1)])}</defs>'
         + (f'<path d="M4 7Q9 0 15 1Q12 4 14 7Z" fill="{G2}" stroke="{G0}" stroke-width=".7"/>' if fin else "")
         + '<path d="M0 6H20V15H0Z" fill="url(#sg)"/>'
         + f'<path d="M0 10A3 3 0 0 1 6 10A3 3 0 0 1 12 10A3 3 0 0 1 18 10M3 7A3 3 0 0 1 9 7A3 3 0 0 1 15 7A3 3 0 0 1 21 7" fill="none" stroke="{J0}" stroke-width=".7" opacity=".7"/>'
         + f'<path d="M0 13H20V15.6H0Z" fill="{G3}"/><path d="M3 13V15.6M8 13V15.6M13 13V15.6M18 13V15.6" stroke="{G0}" stroke-width=".6"/>'
         + f'<path d="M0 7.6H20" stroke="{c3}" stroke-width=".9" opacity=".9"/>')
    return sprite(g, "0 0 20 20")



# ═══════════════════════ v4 : carte de profil, effet scénarisé ═══════════════════════
import random  # noqa: E402

from v4kit_e import CARD_H, CARD_W, blur as kblur, full, glow as kglow, noise, path_anim, pcard_css, pfx_css as pfx4, raster, relief, svg as svg4  # noqa: E402

PID = "jade-dragon"


def tower(x, base, w, h, seed, lean=0):
    """Pic karstique : tour irrégulière (épaules, corniches, sommet penché), jamais deux pareilles."""
    r = random.Random(seed)
    j = lambda k: r.uniform(-k, k)
    top = r.uniform(.12, .3)
    L = [(x - w * .52, base), (x - w * (.44 + j(.06)), base - h * (.3 + j(.08))), (x - w * (.36 + j(.08)) + lean * .4, base - h * (.55 + j(.06))),
         (x - w * (.42 + j(.05)) + lean * .5, base - h * (.62 + j(.05))), (x - w * (.26 + j(.06)) + lean * .8, base - h * (.84 + j(.04))),
         (x - w * top + lean, base - h), (x + w * (.08 + j(.06)) + lean * 1.1, base - h * (.97 + j(.03))), (x + w * (.26 + j(.06)) + lean, base - h * (.8 + j(.05))),
         (x + w * (.36 + j(.05)) + lean * .6, base - h * (.6 + j(.08))), (x + w * (.3 + j(.05)) + lean * .5, base - h * (.5 + j(.05))),
         (x + w * (.46 + j(.05)), base - h * (.26 + j(.08))), (x + w * .52, base)]
    return crm(L, False, k=1 / 7) + "Z"


def range_(x0, x1, base, wmin, wmax, hmin, hmax, seed, lean=4, cols=("#0e2a21", "#24503f", "#5a8a74"), ink=.5, sun=302):
    """Rangée de pics : chaque tour ombrée (côté soleil clair), fissures verticales à l'encre."""
    r = random.Random(seed)
    out, x, k = "", x0, 0
    while x < x1:
        w = r.uniform(wmin, wmax)
        h = r.uniform(hmin, hmax)
        ln = r.uniform(-lean, lean)
        k += 1
        gid = f"tw{seed}_{k}"
        lit = (1, 0) if x < sun else (0, 1)
        out += (f'<linearGradient id="{gid}" x1="{lit[1]}" y1="0" x2="{lit[0]}" y2="0"><stop offset="0" stop-color="{cols[0]}"/>'
                f'<stop offset=".6" stop-color="{cols[1]}"/><stop offset="1" stop-color="{cols[2]}"/></linearGradient>')
        out += f'<path d="{tower(x, base, w, h, seed * 31 + k, ln)}" fill="url(#{gid})"/>'
        for j in range(r.randint(2, 4)):
            cx = x + r.uniform(-w * .3, w * .3)
            top = base - h * r.uniform(.5, .9)
            out += (f'<path d="M{cx:.1f} {top:.1f}q{r.uniform(-3, 3):.1f} {h * .2:.1f} {r.uniform(-2, 2):.1f} {h * .45:.1f}" stroke="{cols[0]}" '
                    f'stroke-width="{r.uniform(.6, 1.4):.1f}" fill="none" opacity="{ink}"/>')
        x += w * r.uniform(.5, .85)
    return out


def pine(x, y, s, flip=1, col="#0b241b", hi="#5a9a76"):
    """Pin accroché à la falaise : tronc tordu, coussins d'aiguilles en éventail (traits fins), pointes claires."""
    r = random.Random(int(x * 7 + y))
    g = f'<g transform="translate({x} {y}) scale({s * flip} {s})">'
    g += '<path d="M0 0C4-10 2-20 10-30C16-38 26-40 34-46" stroke="#1e140c" stroke-width="3.6" fill="none" stroke-linecap="round"/>'
    g += '<path d="M10-30C6-36 0-38-6-44M22-40C26-48 30-50 38-56" stroke="#1e140c" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
    g += '<path d="M2-8C4-16 6-22 11-29" stroke="#8a6a4a" stroke-width=".7" fill="none" opacity=".6"/>'
    for cx, cy, rx in ((36, -48, 15), (-5, -46, 11), (40, -58, 10), (14, -37, 9), (24, -45, 8)):
        nd = ""
        for i in range(int(rx * 2.4)):
            a = math.radians(r.uniform(195, 345))
            L = rx * r.uniform(.5, 1)
            ox = cx + r.uniform(-rx * .4, rx * .4)
            nd += f"M{ox:.1f} {cy + 2:.1f}l{math.cos(a) * L:.1f} {math.sin(a) * L * .5:.1f}"
        g += f'<ellipse cx="{cx}" cy="{cy}" rx="{rx * .9}" ry="{rx * .3}" fill="{col}"/>'
        g += f'<path d="{nd}" stroke="{col}" stroke-width="1.1" stroke-linecap="round"/>'
        g += f'<path d="{nd}" stroke="{hi}" stroke-width=".4" stroke-linecap="round" opacity=".55" transform="translate(0 -.6)"/>'
    return g + "</g>"


def crane(x, y, s, a=0):
    return (f'<g transform="translate({x} {y}) rotate({a}) scale({s})" fill="#1c2a24">'
            '<path d="M-14-6C-8-2-3-1 0 0C3-1 8-3 15-8C10-2 5 2 0 2C-5 2-10-1-14-6Z"/>'
            '<path d="M0 1L-12 2.4M0 1L10 3" stroke="#1c2a24" stroke-width=".8"/><circle cx="11" cy="3" r=".9" fill="#b0302a"/></g>')


def card_art():
    R = random.Random(8)
    W, H = CARD_W, CARD_H
    d = D("c").base()
    d.add(lg("csky", [(0, "#0b2f30"), (.35, "#2d6a5c"), (.7, "#c9b77a"), (1, "#fbe3a6")])
          + rg("csun", [(0, "#fff7dc"), (.18, "#ffe6a4", .9), (.5, "#ffc870", .25), (1, "#ffb050", 0)])
          + lg("cfog", [(0, "#f2f6e8", 0), (.5, "#f2f6e8", .75), (1, "#f2f6e8", 0)])
          + lg("cp3", [(0, "#4a7c6c"), (1, "#7aa898")]) + lg("cp2", [(0, "#24503f"), (1, "#5a8a74")]) + lg("cp1", [(0, "#0e2a21"), (.6, "#1e4536"), (1, "#3a6a56")])
          + lg("cfade", [(0, "#061712", 0), (1, "#061712", 1)]) + lg("clac", [(0, "#061712"), (.5, "#04110d"), (1, "#020806")])
          + noise("cmist", .012, .03, 3, 5, "0 0 0 0 .96  0 0 0 0 .97  0 0 0 0 .92  0 0 0 1.5 -.55")
          + noise("cink", .05, .25, 3, 2, "0 0 0 0 .02  0 0 0 0 .08  0 0 0 0 .06  0 0 0 1.4 -.6")
          + noise("cweave", 1.6, .03, 1, 4, "0 0 0 0 .5  0 0 0 0 .8  0 0 0 0 .6  0 0 0 .5 -.12")
          + noise("cweft", .03, 1.6, 1, 6, "0 0 0 0 .4  0 0 0 0 .7  0 0 0 0 .5  0 0 0 .4 -.1")
          + kblur("cb1", 1.2) + kblur("cb3", 3) + kblur("cb6", 7))
    g = f'<rect width="{W}" height="180" fill="url(#csky)"/>'
    g += '<circle cx="302" cy="96" r="130" fill="url(#csun)"/><circle cx="302" cy="98" r="19" fill="#fff6d6"/>'
    g += "".join(f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="2.2" fill="#fff0c8" opacity="{o}" filter="url(#cb3)"/>' for x, y, w, o in ((120, 46, 110, .25), (330, 62, 130, .3), (230, 80, 160, .25)))
    # quatre plans de pics, brume entre chaque (texture de brouillard), pavillon sur un pic lointain
    g += f'<g opacity=".7" filter="url(#cb1)">{range_(-20, 470, 150, 18, 34, 40, 92, 3, cols=("#8fb4a2", "#a9c9b4", "#e4e2b8"), ink=.2)}</g>'
    g += '<g transform="translate(206 70)" fill="#6a8a7c" opacity=".9"><path d="M-9 0Q0-6 9 0L7 0Q0-3-7 0Z"/><rect x="-5" y="0" width="10" height="5"/><path d="M-7 5Q0 1 7 5Z"/></g>'
    g += '<rect y="104" width="440" height="40" fill="#fff" filter="url(#cmist)" opacity=".7"/>'
    g += range_(-30, 470, 172, 20, 40, 44, 104, 9, cols=("#3c6a5c", "#5e8e7c", "#cfd6a8"), ink=.35)
    g += '<rect y="126" width="440" height="42" fill="url(#cfog)" opacity=".8"/>'
    g += range_(-30, 470, 200, 24, 46, 46, 112, 21, 8, cols=("#163a2e", "#2c5c48", "#a8b88a"), ink=.5)
    g += '<rect y="150" width="440" height="40" fill="#fff" filter="url(#cmist)" opacity=".6"/>'
    # falaise proche à droite avec pins, et rive à gauche
    g += f'<path d="M300 200C306 160 312 130 330 108C342 92 360 86 372 70C390 50 412 44 450 40V200Z" fill="url(#cp1)"/>'
    g += f'<path d="M300 200C306 160 312 130 330 108C342 92 360 86 372 70C390 50 412 44 450 40V200Z" fill="#fff" filter="url(#cink)" opacity=".6"/>'
    g += '<path d="M330 108C342 92 360 86 372 70C390 50 412 44 450 40" stroke="#ffe0a0" stroke-width="1.2" fill="none" opacity=".45"/>'
    g += pine(368, 74, .95, -1) + pine(420, 46, .7) + pine(338, 104, .55, -1, "#123428")
    g += f'<path d="M-10 200V150C20 140 50 150 80 160C110 170 130 186 150 200Z" fill="url(#cp1)"/>'
    g += crane(150, 54, .7, -8) + crane(176, 46, .55, -4) + crane(196, 58, .45, -10)
    g += '<rect y="168" width="440" height="36" fill="url(#cfog)" opacity=".55"/>'
    # bas : laque de jade profonde, soie tissée, motif de nuages en or à peine visible
    g += f'<rect y="196" width="{W}" height="{H - 196}" fill="url(#clac)"/>'
    # lac au pied des pics : reflet flou qui se fond dans la laque
    g += (f'<clipPath id="crf"><rect y="196" width="{W}" height="60"/></clipPath><g clip-path="url(#crf)" opacity=".35" filter="url(#cb3)">'
          f'<g transform="translate(0 396) scale(1 -1)">{range_(-30, 470, 200, 24, 46, 46, 112, 21, 8, cols=("#163a2e", "#2c5c48", "#a8b88a"), ink=0)}</g></g>')
    g += '<rect y="196" width="440" height="70" fill="url(#cfade)"/>'
    g += "".join(f'<path d="M{x} {y}h{w}" stroke="#e8e0b0" stroke-width=".6" opacity="{o}"/>' for x, y, w, o in ((280, 202, 40, .4), (300, 208, 26, .3), (120, 206, 50, .15), (330, 214, 18, .25), (60, 212, 30, .12)))
    g += f'<rect y="180" width="{W}" height="40" fill="url(#cfog)" opacity=".18"/>'
    g += f'<rect y="196" width="{W}" height="{H - 196}" filter="url(#cweave)" opacity=".22"/><rect y="196" width="{W}" height="{H - 196}" filter="url(#cweft)" opacity=".18"/>'
    return full(d.out(g), W, H)


def card_detail():
    d = D("q").base()
    g = cloud(d, 52, 112, 1.5, tail=.0) + cloud(d, 92, 132, 1.25, flip=True, tail=.9) + pearl(d, 104, 70, 13)
    g += sparkle(70, 50, 4, G4, 0) + sparkle(134, 96, 3, "#fff", 1)
    return full(d.out(KFS + g), 150, 150)


def card_layers():
    """Calques animés (même cadrage que l'image) : deux bancs de brume qui glissent en sens contraires entre les pics."""
    vb, par = f"0 0 {CARD_W} {CARD_H}", "xMaxYMin slice"
    fog = lambda y, h, o: (f'<rect x="-40" y="{y}" width="520" height="{h}" fill="url(#m)" opacity="{o}"/>')
    dm = '<defs><linearGradient id="m" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4f8ec" stop-opacity="0"/><stop offset=".5" stop-color="#f4f8ec" stop-opacity=".7"/><stop offset="1" stop-color="#f4f8ec" stop-opacity="0"/></linearGradient></defs>'
    bg = lambda inner: f'background:{svg4(dm + inner, vb, par)} right top/cover no-repeat'
    kf = ("@keyframes dj-f1{0%,100%{transform:translateX(-14px);opacity:.5}50%{transform:translateX(14px);opacity:1}}"
          "@keyframes dj-f2{0%,100%{transform:translateX(12px);opacity:.9}50%{transform:translateX(-12px);opacity:.4}}")
    return (bg(fog(116, 26, .55) + fog(176, 22, .4)) + ";animation:dj-f1 14s ease-in-out infinite",
            bg(fog(144, 30, .5)) + ";animation:dj-f2 18s ease-in-out infinite", kf)



# ── Effet v4 « Le dragon traverse les nuages » : des nuages porte-bonheur roulent, le dragon surgit de la droite et ondule
#    à travers la carte entre les plans de nuages (le corps suit vraiment le tracé, anneau par anneau), en chassant sa perle ;
#    les nuages se dissipent, il reste une petite perle en haut à droite.
def blen(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def cubic_pts(p0, p1, p2, p3, n=40):
    return [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * e for a, b, c, e in zip(p0, p1, p2, p3)) for t in [i / n for i in range(n + 1)]]


def dragon_scene():
    d = D("x").base()
    segs = [((470, 168), (410, 40), (350, 210), (282, 112)), ((282, 112), (226, 32), (176, 70), (118, 30)), ((118, 30), (90, 10), (60, -20), (20, -70))]
    dpath = f"M{segs[0][0][0]} {segs[0][0][1]}" + "".join(f"C{s[1][0]} {s[1][1]} {s[2][0]} {s[2][1]} {s[3][0]} {s[3][1]}" for s in segs)
    L = sum(blen(cubic_pts(*s)) for s in segs)
    DUR, T0, N, GAP = 3.2, 1.0, 40, 4.4
    lag = GAP / (L / DUR)
    d.add(lg("xsg", [(0, J0), (.18, J1), (.42, J2), (.6, J3), (.7, J4), (.74, G3), (1, G1)], 0, 0, 0, 1)
          + rg("xglow", [(0, "#fff3c8", .6), (1, "#ffd36a", 0)]) + '<filter id="xbl" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.2"/></filter>')
    kf = ("@keyframes go{from{offset-distance:0%}to{offset-distance:100%}}"
          "@keyframes roll{0%{transform:translateX(90px);opacity:0}100%{transform:none;opacity:1}}"
          "@keyframes rollb{0%{transform:translateX(-60px);opacity:0}100%{transform:none;opacity:1}}"
          "@keyframes away{0%{opacity:1;transform:none}100%{opacity:0;transform:translateX(-40px)}}"
          "@keyframes awayr{0%{opacity:1;transform:none}100%{opacity:0;transform:translateX(50px)}}"
          "@keyframes wav{0%,100%{transform:translateY(-2px)}50%{transform:translateY(2px)}}"
          "@keyframes halo{0%{opacity:0}30%{opacity:1}100%{opacity:0}}"
          "@keyframes end{from{opacity:0}to{opacity:.3}}@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}"
          "@keyframes mw{0%{transform:rotate(-3deg)}100%{transform:rotate(4deg)}}@keyframes wk{0%{transform:rotate(-6deg)}100%{transform:rotate(7deg)}}"
          "@keyframes pp{0%,100%{opacity:.7;transform:scale(.92)}50%{opacity:1;transform:scale(1.08)}}"
          "@keyframes fl{0%{transform:scale(.85) rotate(-6deg)}100%{transform:scale(1.1) rotate(6deg)}}@keyframes glow{0%,100%{opacity:.75}50%{opacity:1}}")

    def mover(inner, i, extra_delay=0):
        return (f'<g style="offset-path:path(&quot;{dpath}&quot;);offset-rotate:auto;offset-distance:0%;'
                f'animation:go {DUR}s cubic-bezier(.35,.1,.6,.9) {T0 + i * lag + extra_delay:.3f}s 1 both"><g transform="scale(-1 -1)">{inner}</g></g>')

    def seg(w, i):
        """Anneau du corps vu de profil (dos en haut, ventre doré en bas), écailles, nageoire dorsale un anneau sur deux."""
        g = ""
        if i % 2 == 0 and i < N - 3:
            h = w * .9 + 2
            g += f'<path d="M-4 {-w * .8:.1f}Q-1 {-w - h * .6:.1f} 5 {-w - h:.1f}Q2 {-w - h * .3:.1f} 4 {-w * .8:.1f}Z" fill="url(#xfin)" stroke="{G0}" stroke-width=".5"/>'
        g += f'<rect x="-5.2" y="{-w:.1f}" width="10.4" height="{2 * w:.1f}" rx="{min(4, w):.1f}" fill="url(#xsg)"/>'
        g += f'<path d="M-3.6 {-w * .45:.1f}A3 3 0 0 1 2.4 {-w * .45:.1f}M-2 {-w * .05:.1f}A3 3 0 0 1 4 {-w * .05:.1f}" stroke="{J0}" stroke-width=".5" fill="none" opacity=".6"/>'
        g += f'<path d="M-3.4 {w * .62:.1f}H3.4" stroke="{G0}" stroke-width=".6" opacity=".7"/>'
        return g
    body = ""
    for i in range(N - 1, 0, -1):
        t = i / (N - 1)
        w = max(2.2, 12 * min(1, (t + .1) / .3) * (1 - t) ** .6 + 1.5)
        inner = seg(w, i)
        if i in (6, 21):
            inner = claw(d, 0, w * .6, -10, 1.1) + inner
        if i == N - 1:
            inner += f'<path d="M0 0Q14-10 22-4Q14 0 22 6Q12 8 0 2Z" fill="url(#xmane)" stroke="{G0}" stroke-width=".6"/>'
        body += mover(inner, i)
    d.add(lg("xfin", [(0, G3), (.5, G2), (1, "#b8561a")], 0, 0, 0, 1))
    body += mover(f'<g transform="scale(-1 1)">{head(d, 1.15)}</g>', 0)
    pearl_ = mover(pearl(d, 0, 0, 8), 0, -.32)
    # nuages : fond (flous), moyen, devant (le dragon passe derrière)
    back = (f'<g filter="url(#xbl)" opacity=".75" style="animation:rollb 1.2s cubic-bezier(.2,.8,.2,1) both">'
            + cloud(d, 240, 70, 1.4, back=True) + cloud(d, 350, 150, 1.6, back=True, flip=True) + cloud(d, 170, 150, 1.1, back=True) + "</g>")
    mid = f'<g style="animation:roll 1.1s cubic-bezier(.2,.8,.2,1) .15s both">{cloud(d, 300, 120, 1.25, flip=True)}{cloud(d, 380, 60, 1)}</g>'
    front = f'<g style="animation:roll 1s cubic-bezier(.2,.8,.2,1) .35s both"><g style="animation:wav 3s ease-in-out infinite">{cloud(d, 236, 108, 1.15)}{cloud(d, 360, 156, 1.2, flip=True)}</g></g>'
    halo = f'<circle cx="300" cy="110" r="120" fill="url(#xglow)" style="animation:halo 4.2s ease-out .4s both"/>'
    g = (f'<g style="animation:away 1s ease-in 4.4s both">{halo}{back}{mid}</g>'
         f'{pearl_}{body}'
         f'<g style="animation:awayr 1s ease-in 4.3s both">{front}</g>')
    g += (f'<g style="animation:end 1s ease-out 5s both"><g transform="translate(372 40)"><g style="animation:bob 4s ease-in-out infinite">'
          f'{cloud(d, 4, 10, .45, tail=.5)}{pearl(d, -6, 0, 5, flames=False)}</g></g></g>')
    return d.out(g), kf

def card_images():
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", PID)
    raster(card_art(), os.path.join(out, "pcd-dj-montagnes.webp"), CARD_W, CARD_H)
    raster(card_detail(), os.path.join(out, "pcd-dj-montagnes-d.webp"), 150, 150, alpha=True)

def build():
    v = "dj"
    css = [
        frame_css(f"{v}-dragon", frame_art(), "-26 -26 152 152", "#5fe0a0aa"),
        pframe_css(),
        pfx4(f"{v}-envol", *dragon_scene(), vb="100 0 300 260"),
        banner_css(f"{v}-montagnes", banner_art()),
        pcard_css(f"{v}-montagnes", PID, *card_layers()),
        f'.nf-{v}-jade{{color:#c4f7da;text-shadow:0 1px 0 #0008,0 0 3px #1fae78,0 0 10px #2bd08f,0 0 18px #e0b04a66;animation:dj-jade 4s ease-in-out infinite}}'
        f'@keyframes dj-jade{{0%,100%{{opacity:1}}50%{{opacity:.86}}}}@media (prefers-reduced-motion:reduce){{.nf-{v}-jade{{animation:none}}}}',
    ]
    return {
        "css": "\n".join(css),
        "curs": {f"{v}-perle": [CURSOR, 14, 16]},
        "trails": {f"{v}-ecailles": {"sprites": [scale_seg(J1, J2, J4), scale_seg(J1, J3, J4, False), scale_seg("#0e5a40", J2, "#e8fff2", False)],
                                     "size": [8, 11], "vx": [-.05, .05], "vy": [-.05, .05], "life": [520, 820],
                                     "orient": True, "seq": True, "blend": "source-over", "alpha": .95, "shrink": .7}},
        "labels": {"frame": [[f"{v}-dragon", "Dragon lové"]], "pframe": [[f"{v}-nuages", "Mer de nuages"]],
                   "effect": [[f"{v}-envol", "Envol du dragon"]], "banner": [[f"{v}-montagnes", "Montagnes de brume"]], "pcard": [[f"{v}-montagnes", "Pics de jade à l'aube"]],
                   "name": [[f"{v}-jade", "Jade lumineux"]], "cur": [[f"{v}-perle", "Perle de feu"]], "trail": [[f"{v}-ecailles", "Ruban d'écailles"]]},
        "packs": {"jade-dragon": ["Dragon de jade", "Dragon de jade et d'or, mer de nuages, perle de feu et montagnes de brume."]},
        "hero": {"jade": [f"bn-{v}-montagnes", "Nouveau"]},
        "en": {"Dragon de jade": "Jade Dragon", "Dragon lové": "Coiled dragon", "Mer de nuages": "Sea of clouds", "Envol du dragon": "Dragon takes flight",
               "Montagnes de brume": "Misty mountains", "Pics de jade à l'aube": "Jade peaks at dawn", "Jade lumineux": "Glowing jade", "Perle de feu": "Flaming pearl",
               "Ruban d'écailles": "Scale ribbon", "Nouveau": "New",
               "Dragon de jade et d'or, mer de nuages, perle de feu et montagnes de brume.": "A jade and gold dragon, a sea of clouds, a flaming pearl and misty mountains."},
    }


if __name__ == "__main__":
    if "--no-img" not in sys.argv:
        card_images()
    write("jade-dragon", "pack_jade_dragon.py", build())
