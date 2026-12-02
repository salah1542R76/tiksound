"""Pack « RL DROP » : caisses de récompense futuristes à facettes (Import rouge, Exotique or, Marché noir magenta),
arène de foot-voiture nocturne. Créations originales (aucun logo, nom, voiture ou caisse d'un jeu existant).
Écrit packs/rl-drop.js. Lancer : .venv/Scripts/python.exe tools/pack_rl_drop.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_b import (banner_css, blur, f, frame_css, lg, mix, name_css, path, pfx_css, pframe_css, poly, rg, spark,  # noqa: E402
                     sprite, style, write)

RED, GOLD, MAG = "#ff3346", "#ffc23a", "#ff2bd0"
RAR = {"r": RED, "g": GOLD, "m": MAG}
OL = "#06070b"
C30, S30 = .866, .5


# ── Caisse isométrique à facettes ─────────────────────────────────────────────
def octo(a, c):
    return [(a, -a + c), (a, a - c), (a - c, a), (-a + c, a), (-a, a - c), (-a, -a + c), (-a + c, -a), (a - c, -a)]


def proj(cx, cy, s):
    return lambda x, y, z: (cx + (x - y) * C30 * s, cy + (x + y) * S30 * s - z * s)


def metal_defs(p):
    return (lg(p + "T", [(0, "#6a758b"), (.45, "#3c4453"), (1, "#20242e")], 0, 0, 1, 1)
            + lg(p + "L", [(0, "#465063"), (.5, "#2a303c"), (1, "#14171e")])
            + lg(p + "R", [(0, "#232731"), (.6, "#13161c"), (1, "#0a0b0f")])
            + lg(p + "F", [(0, "#a3adc2"), (.35, "#5a6377"), (1, "#252a35")])
            + blur(p + "bl", 2.2) + blur(p + "bs", .9))


def rar_defs(p, k):
    col = RAR[k]
    return (lg(f"{p}{k}b", [(0, (col, 0)), (.5, (col, .32)), (.85, (mix(col, "#ffffff", .4), .75)), (1, ("#ffffff", .95))])
            + rg(f"{p}{k}g", [(0, col, .75), (.45, col, .25), (1, col, 0)])
            + rg(f"{p}{k}i", [(0, "#ffffff", 1), (.35, mix(col, "#ffffff", .45), 1), (1, mix(col, "#000000", .35), 1)]))


def prism(P, a, c, z0, z1, fills, w):
    o = octo(a, c)
    g = ""
    for i, key in ((0, "R"), (1, "F"), (2, "L")):
        (x0, y0), (x1, y1) = o[i], o[i + 1]
        g += path(poly([P(x0, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y0, z1)]), fills[key], OL, w)
    if fills.get("T"):
        g += path(poly([P(x, y, z1) for x, y in o]), fills["T"], OL, w)
    return g


def crate(cx, cy, s, k, p, state="closed", lid_wrap=None, glow=True):
    """state : closed (joint lumineux), ajar (couvercle soulevé + rayons), open (dessus béant + lumière ; couvercle à dessiner à part)."""
    P = proj(cx, cy, s)
    col = RAR[k]
    w = max(.5, s * .06)
    M = {"T": f"url(#{p}T)", "L": f"url(#{p}L)", "R": f"url(#{p}R)", "F": f"url(#{p}F)"}
    H = 1.1
    g = ""
    if glow:
        gx, gy = P(0, 0, .5)
        g += f'<ellipse cx="{f(gx)}" cy="{f(gy)}" rx="{f(3 * s)}" ry="{f(2.4 * s)}" fill="url(#{p}{k}g)"/>'
    sx, sy = P(0, 0, -.15)
    g += f'<ellipse cx="{f(sx)}" cy="{f(sy + .2 * s)}" rx="{f(2.1 * s)}" ry="{f(.75 * s)}" fill="#000" opacity=".55" filter="url(#{p}bs)"/>'
    g += prism(P, 1.07, .38, -.16, 0, {"R": "#0b0c10", "F": "#3a4150", "L": "#1a1d25"}, w)
    g += prism(P, 1, .34, 0, H, M, w)
    # flanc gauche : emblème hexagonal lumineux
    hexa = [P(.3 * math.cos(math.radians(a)), 1, .55 + .3 * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    hexb = [P(.15 * math.cos(math.radians(a)), 1, .55 + .15 * math.sin(math.radians(a))) for a in range(30, 390, 60)]
    g += path(poly(hexa), "#0b0d12", col, w * 1.3) + path(poly(hexb), col)
    g += path(poly([P(.12 * math.cos(math.radians(a)) - .03, 1, .6 + .1 * math.sin(math.radians(a))) for a in (150, 210, 270)]), "#fff", extra='opacity=".7"')
    # flanc droit : ouïes + diode
    for z in (.32, .52, .72):
        a0, a1 = P(1, -.45, z), P(1, .45, z)
        g += path(f"M{f(a0[0])} {f(a0[1])}L{f(a1[0])} {f(a1[1])}", stroke="#030405", w=w * 1.6) + path(f"M{f(a0[0])} {f(a0[1] + w * .9)}L{f(a1[0])} {f(a1[1] + w * .9)}", stroke="#3a4252", w=w * .6)
    d = P(1, .5, .9)
    g += f'<circle cx="{f(d[0])}" cy="{f(d[1])}" r="{f(w * 1.1)}" fill="{col}"/>'
    # arête avant : bande néon
    n0, n1 = P(.83, .83, .14), P(.83, .83, .96)
    g += path(f"M{f(n0[0])} {f(n0[1])}V{f(n1[1])}", stroke=col, w=w * 2.2) + path(f"M{f(n0[0])} {f(n0[1] - w)}V{f(n1[1] + w)}", stroke="#fff", w=w * .7, extra='opacity=".85"')
    # lumière de bord (haut des flancs, arêtes)
    o = octo(1, .34)
    rim = "M" + "L".join(f"{f(P(x, y, H)[0])} {f(P(x, y, H)[1])}" for x, y in (o[0], o[1], o[2], o[3]))
    g += path(rim, stroke="#c9d2e4", w=w * .6, extra='opacity=".7"')
    for x, y in (o[1], o[2]):
        a0, a1 = P(x, y, .05), P(x, y, H - .05)
        g += path(f"M{f(a0[0])} {f(a0[1])}L{f(a1[0])} {f(a1[1])}", stroke="#8e98ad", w=w * .5, extra='opacity=".6"')
    if state == "closed":
        g += f'<g filter="url(#{p}bl)" opacity=".9">' + prism(P, 1.02, .35, H, H + .09, {"R": col, "F": col, "L": col}, 0) + "</g>"
        g += prism(P, 1.0, .34, H, H + .09, {"R": col, "F": "#fff", "L": mix(col, "#ffffff", .35)}, w * .5)
        g += lid(P, H + .09, k, p, w)
    else:
        g += path(poly([P(x, y, H) for x, y in octo(.92, .3)]), f"url(#{p}{k}i)", OL, w)
        if state == "ajar":
            lid_g = lid(P, H + .5, k, p, w, dx=-.18)
            for i, (x, y) in enumerate(((1, -.4), (1, .4), (.6, .9), (-.2, 1), (-.8, .7))):
                b0 = P(x * .9, y * .9, H + .05)
                tip = (b0[0] + (b0[0] - cx) * 1.6, b0[1] - 2.6 * s)
                g += path(poly([(b0[0] - .25 * s, b0[1]), (b0[0] + .25 * s, b0[1]), tip]), col,
                          extra=f'opacity=".5" style="animation:tw {1.6 + i * .3}s ease-in-out {-i * .4}s infinite"')
            g += (lid_wrap or (lambda x: x))(lid_g)
    return g


def lid(P, z, k, p, w, dx=0.0):
    col = RAR[k]
    Q = lambda x, y, zz: P(x + dx, y + dx, zz)  # noqa: E731
    g = prism(Q, 1.05, .37, z, z + .3, {"T": f"url(#{p}T)", "L": f"url(#{p}L)", "R": f"url(#{p}R)", "F": f"url(#{p}F)"}, w)
    inner = [Q(x, y, z + .3) for x, y in octo(.62, .22)]
    g += path(poly(inner), "#151821", col, w * 1.2)
    g += path(poly([Q(x, y, z + .3) for x, y in ((.0, -.42), (.42, 0), (0, .42), (-.42, 0))]), mix(col, "#000000", .2), mix(col, "#ffffff", .5), w * .6)
    o = octo(1.05, .37)
    g += path("M" + "L".join(f"{f(Q(x, y, z + .3)[0])} {f(Q(x, y, z + .3)[1])}" for x, y in (o[5], o[6], o[7], o[0], o[1])), stroke="#d6deee", w=w * .6, extra='opacity=".75"')
    return g


def beam(cx, top_y, wb, wt, h, k, p, core=True):
    g = path(poly([(cx - wb, top_y), (cx + wb, top_y), (cx + wt, top_y - h), (cx - wt, top_y - h)]), f"url(#{p}{k}b)", extra=f'filter="url(#{p}bl)"')
    if core:
        g += path(poly([(cx - wb * .35, top_y), (cx + wb * .35, top_y), (cx + wt * .25, top_y - h * .9), (cx - wt * .25, top_y - h * .9)]), f"url(#{p}{k}b)")
    return g


def shard(x, y, s, rot, k, extra=""):
    col = RAR[k]
    pts_l = [(0, -s), (-s * .42, -s * .1), (0, s * .95)]
    pts_r = [(0, -s), (s * .42, -s * .1), (0, s * .95)]
    return (f'<g transform="translate({f(x)} {f(y)}) rotate({rot})" {extra}>' + path(poly(pts_l), mix(col, "#ffffff", .55)) + path(poly(pts_r), mix(col, "#000000", .15))
            + path(poly([(0, -s), (s * .42, -s * .1), (0, s * .95), (-s * .42, -s * .1)]), "none", mix(col, "#000000", .55), max(.3, s * .09)) + "</g>")


def chip(x, y, r, k, extra=""):
    """Petite plaque hexagonale lumineuse."""
    col = RAR[k]
    pts = [(x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a))) for a in range(30, 390, 60)]
    return path(poly(pts), "#10131a", col, max(.4, r * .22), extra) if not extra else f'<g {extra}>{path(poly(pts), "#10131a", col, max(.4, r * .22))}</g>'


# ── Décorations d'avatar (avatar = cercle 0..100) ─────────────────────────────
def arcp(cx, cy, r, a0, a1):
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    return f"M{f(x0)} {f(y0)}A{r} {r} 0 {1 if a1 - a0 > 180 else 0} 1 {f(x1)} {f(y1)}"


FKF = ("@keyframes rise{0%{transform:translateY(0);opacity:0}15%{opacity:1}100%{transform:translateY(-34px);opacity:0}}"
       "@keyframes pulse{0%,100%{opacity:.45}50%{opacity:1}}@keyframes scan{0%{transform:rotate(-38deg)}100%{transform:rotate(38deg)}}"
       "@keyframes hover{0%,100%{transform:translateY(0)}50%{transform:translateY(-3.5px)}}@keyframes fl{0%,100%{opacity:.55}40%{opacity:1}60%{opacity:.7}}"
       "@keyframes orb{0%{transform:rotate(-14deg)}100%{transform:rotate(14deg)}}@keyframes zap{0%,82%,100%{opacity:0}84%,90%{opacity:1}87%{opacity:.3}}"
       "@keyframes spinl{0%{transform:rotate(-8deg) translateY(0)}50%{transform:rotate(8deg) translateY(-3px)}100%{transform:rotate(-8deg) translateY(0)}}")


def halo_arcs(a0, a1, col, p, extra_r=0):
    g = f'<g style="animation:pulse 2.8s ease-in-out infinite">' + path(arcp(50, 50, 54 + extra_r, a0, a1), stroke=col, w=1.6, extra=f'opacity=".9" filter="url(#{p}bs)"')
    g += path(arcp(50, 50, 54 + extra_r, a0, a1), stroke=mix(col, "#ffffff", .6), w=.7) + "</g>"
    g += path(arcp(50, 50, 58.5 + extra_r, a0 + 12, a1 - 18), stroke=col, w=.8, extra='stroke-dasharray="1.5 3" opacity=".7"')
    m = (a0 + a1) / 2
    g += (f'<g style="transform-origin:50px 50px;animation:scan 3.4s ease-in-out infinite alternate"><g transform="rotate({m} 50 50)">'
          f'<circle cx="{f(104 + extra_r)}" cy="50" r="1.6" fill="#fff"/><circle cx="{f(104 + extra_r)}" cy="50" r="4" fill="{col}" opacity=".5" filter="url(#{p}bs)"/></g></g>')
    return g


def frame_import():
    p = "fi"
    d = "<defs>" + metal_defs(p) + rar_defs(p, "r") + "</defs>" + style(FKF)
    g = halo_arcs(-10, 110, RED, p)
    g += crate(90, 92, 13.5, "r", p, "closed")
    for i, (x, rot, s) in enumerate(((70, 20, 3.2), (104, -25, 2.6), (82, 10, 2), (96, 35, 3))):
        g += f'<g style="animation:rise {2.6 + i * .5}s ease-out {-i * .8}s infinite">{shard(x, 70 - i * 3, s, rot, "r")}</g>'
    g += spark(110, 54, 3.4, "#ffd0d4", 'style="animation:tw 2.2s ease-in-out infinite"') + spark(64, 108, 2.4, "#fff", 'style="animation:tw 3s ease-in-out -1s infinite"')
    return d + g


def frame_exotique():
    p = "fe"
    d = "<defs>" + metal_defs(p) + rar_defs(p, "g") + "</defs>" + style(FKF)
    g = halo_arcs(-120, -5, GOLD, p)
    lw = lambda x: f'<g style="animation:hover 2.4s ease-in-out infinite">{x}</g>'  # noqa: E731
    g += f'<g style="animation:hover 3.2s ease-in-out infinite">{crate(92, 20, 12.5, "g", p, "ajar", lw)}</g>'
    for i, (x, y, s) in enumerate(((74, -6, 3.6), (108, 2, 2.6), (62, 2, 2.2), (100, -14, 2.8), (116, 30, 2))):
        g += spark(x, y, s, "#fff3c4" if i % 2 else GOLD, f'style="animation:tw {1.8 + i * .4}s ease-in-out {-i * .5}s infinite"')
    g += f'<g style="animation:rise 3.4s ease-out -1s infinite">{shard(78, 30, 2.6, -20, "g")}</g><g style="animation:rise 3s ease-out -2.2s infinite">{shard(106, 34, 2.2, 25, "g")}</g>'
    return d + g


def frame_marche_noir():
    p = "fm"
    d = ("<defs>" + metal_defs(p) + rar_defs(p, "m") + rg(p + "smk", [(0, "#2a0430", .9), (.6, "#14021a", .5), (1, "#000", 0)]) + "</defs>" + style(FKF))
    g = f'<ellipse cx="16" cy="92" rx="34" ry="26" fill="url(#{p}smk)"/>'
    g += halo_arcs(110, 250, MAG, p)
    # faisceau qui monte le long du bord gauche
    g += f'<g style="animation:fl 2.2s ease-in-out infinite">{beam(14, 84, 12, 22, 104, "m", p)}</g>'
    g += crate(14, 98, 13.5, "m", p, "open")
    # couvercle qui flotte dans le faisceau
    P = proj(-4, 44, 7.5)
    g += f'<g style="transform-origin:-4px 36px;transform-box:view-box;animation:spinl 3s ease-in-out infinite"><g transform="rotate(-24 -4 36)">{lid(P, 0, "m", p, .5)}</g></g>'
    # éclats en orbite (arc gauche) + éclairs
    sh = "".join(shard(50 + 61 * math.cos(math.radians(a)), 50 + 61 * math.sin(math.radians(a)), s, a + 90, "m") for a, s in ((150, 3.4), (178, 2.4), (205, 3), (232, 2.2), (122, 2)))
    g += f'<g style="transform-origin:50px 50px;transform-box:view-box;animation:orb 4s ease-in-out infinite alternate">{sh}</g>'
    g += f'<g style="animation:zap 3.1s linear infinite">' + path("M2 60L-6 50L-1 48L-9 36", stroke="#ffd6f6", w=1, extra=f'filter="url(#{p}bs)"') + path("M2 60L-6 50L-1 48L-9 36", stroke="#fff", w=.5) + "</g>"
    g += f'<g style="animation:zap 3.7s linear -1.6s infinite">' + path("M30 112L36 104L32 101L40 94", stroke="#fff", w=.6) + "</g>"
    for i, (x, y, s) in enumerate(((-8, 18, 3.4), (30, -6, 2.6), (2, 4, 2), (-12, 70, 2.4), (40, 118, 2.2))):
        g += spark(x, y, s, "#ffd2f5" if i % 2 else MAG, f'style="animation:tw {1.6 + i * .35}s ease-in-out {-i * .45}s infinite"')
    return d + g


# ── Cadre de profil : vitrine de drops en haut ───────────────────────────────
def shelf(w, p):
    return (path(f"M0 33H{w}V40H0Z", f"url(#{p}T)", OL, .6) + path(f"M0 40H{w}", stroke="#ff4fd8", w=1.3, extra='opacity=".85"')
            + path(f"M0 33.6H{w}", stroke="#b9c3d6", w=.6, extra='opacity=".6"'))


PKF = ("@keyframes fl{0%,100%{opacity:.6}45%{opacity:1}70%{opacity:.75}}@keyframes hover{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}"
       "@keyframes rise{0%{transform:translateY(0);opacity:0}15%{opacity:1}100%{transform:translateY(-30px);opacity:0}}@keyframes pulse{0%,100%{opacity:.4}50%{opacity:1}}")


def hexring(cx, cy, r, col, p, rot=0):
    pts = [(cx + r * math.cos(math.radians(a + rot)), cy + r * .62 * math.sin(math.radians(a + rot))) for a in range(30, 390, 60)]
    g = path(poly(pts), "none", col, 3, f'filter="url(#{p}bs)" opacity=".8"') + path(poly(pts), "none", mix(col, "#ffffff", .55), 1)
    pts2 = [(cx + (r + 5) * math.cos(math.radians(a + rot)), cy + (r + 5) * .62 * math.sin(math.radians(a + rot))) for a in range(30, 390, 60)]
    return g + path(poly(pts2), "none", col, .8, 'stroke-dasharray="6 4 1 4" opacity=".6"')


def pedestal(cx, cy, r, col, p):
    g = path(f"M{f(cx - r)} {f(cy)}a{r} {f(r * .32)} 0 0 0 {2 * r} 0v5a{r} {f(r * .32)} 0 0 1 {-2 * r} 0Z", f"url(#{p}L)", OL, .6)
    g += f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{r}" ry="{f(r * .32)}" fill="url(#{p}T)" stroke="{OL}" stroke-width=".6"/>'
    g += f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(r - 2)}" ry="{f(r * .32 - 1)}" fill="none" stroke="{col}" stroke-width="1.2"/>'
    return g + path(f"M{f(cx - r)} {f(cy + 5)}a{r} {f(r * .32)} 0 0 0 {2 * r} 0", stroke=col, w=1, extra='opacity=".7"')


def piece(k, x, s, state, back, extras, p, w=190):
    col = RAR[k]
    d = "<defs>" + metal_defs(p) + rar_defs(p, k) + "</defs>" + style(PKF)
    g = ""
    for bk, bx, by, bs in back:
        P = proj(bx, by, bs)
        g += (f'<g opacity=".55" filter="url(#{p}bs)">' + prism(P, 1, .34, 0, 1.45, {"R": "#0c0e13", "F": "#2a303c", "L": "#181b23", "T": "#2a303c"}, .5)
              + prism(P, 1.01, .34, 1.1, 1.17, {"R": RAR[bk], "F": RAR[bk], "L": RAR[bk]}, 0) + "</g>")
    g += f'<ellipse cx="{x}" cy="38" rx="{f(s * 3.6)}" ry="{f(s * 2.8)}" fill="url(#{p}{k}g)"/>'
    g += f'<g style="animation:pulse 3s ease-in-out infinite">{hexring(x, 40, s * 2.5, col, p)}</g>'
    if state != "closed":
        g += f'<g style="animation:fl 2.4s ease-in-out infinite">{beam(x, 44, s * 1.3, s * 2.4, 48, k, p)}</g>'
    g += pedestal(x, 74, s * 2.1, col, p)
    if state == "ajar":
        g += f'<g style="animation:hover 3s ease-in-out infinite">{crate(x, 70, s, k, p, "ajar")}</g>'
    else:
        g += crate(x, 70, s, k, p, state)
    return d + g + extras, f"0 0 {w} 100"


def piece_left():
    p = "pl"
    ex = shard(100, 52, 3.4, 30, "r") + shard(16, 60, 2.4, 60, "r") + shard(150, 70, 2.6, -40, "r")
    ex += f'<g style="animation:rise 3s ease-out infinite">{shard(70, 30, 2.6, 15, "r")}</g><g style="animation:rise 3.6s ease-out -1.4s infinite">{shard(40, 36, 2.2, -15, "r")}</g>'
    ex += spark(104, 26, 3.2, "#ffd1d6", 'style="animation:tw 2.4s ease-in-out infinite"') + spark(178, 40, 2.2, "#fff", 'style="animation:tw 3s ease-in-out -1s infinite"')
    return piece("r", 56, 16, "closed", [("m", 150, 52, 10), ("g", 186, 40, 7)], ex, p)


def piece_center():
    p = "pc"
    P = proj(100, 10, 8)
    ex = f'<g style="animation:hover 2.6s ease-in-out infinite"><g transform="rotate(-14 100 6)">{lid(P, 0, "m", p, .5)}</g></g>'
    for i, (x, y, s, r) in enumerate(((62, 24, 3.6, -30), (138, 20, 3.2, 35), (76, 8, 2.4, 10), (128, 44, 2.6, -50), (56, 50, 2.2, 70), (150, 56, 2.4, 20))):
        ex += f'<g style="animation:hover {2.2 + i * .3}s ease-in-out {-i * .4}s infinite">{shard(x, y, s, r, "m")}</g>'
    ex += spark(156, 12, 3.6, "#ffd6f6", 'style="animation:tw 2s ease-in-out infinite"') + spark(44, 14, 2.8, "#fff", 'style="animation:tw 2.6s ease-in-out -1s infinite"')
    return piece("m", 100, 18, "open", [], ex, p, 200)


def piece_right():
    p = "pr"
    ex = shard(88, 56, 2.8, -30, "g") + shard(176, 62, 2.4, 40, "g") + shard(30, 66, 2, 20, "g")
    ex += spark(98, 18, 3.2, "#fff2c2", 'style="animation:tw 2.2s ease-in-out infinite"') + spark(170, 16, 2.4, GOLD, 'style="animation:tw 2.8s ease-in-out -1.2s infinite"')
    return piece("g", 134, 16, "ajar", [("r", 40, 50, 9), ("m", 6, 40, 7)], ex, p)


def side_trace(col, pts, h, p):
    d = "<defs>" + lg(p + "fd", [(0, (col, 1)), (.7, (col, .5)), (1, (col, 0))], 0, 0, 0, 1, "userSpaceOnUse").replace('y2="1"', f'y2="{h}"') + "</defs>"
    dd = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts)
    g = path(dd, stroke=f"url(#{p}fd)", w=1.2)
    for x, y in pts[1:-1:2]:
        if y < h * .6:
            g += f'<circle cx="{f(x)}" cy="{f(y)}" r="1.6" fill="#0b0d12" stroke="{col}" stroke-width=".8"/>'
    return d + g


def bottom_accent():
    p = "ba"
    d = "<defs>" + rar_defs(p, "m") + blur(p + "bs", .9) + "</defs>" + style(PKF)
    g = f'<ellipse cx="44" cy="44" rx="22" ry="12" fill="url(#{p}mg)"/>'
    g += shard(46, 38, 6, 25, "m") + shard(30, 46, 3.6, -40, "m") + shard(56, 50, 2.6, 70, "m")
    g += f'<g style="animation:pulse 2.4s ease-in-out infinite">{chip(18, 30, 3.4, "m")}</g>' + spark(60, 22, 3, "#ffd6f6", 'style="animation:tw 2.2s ease-in-out infinite"')
    return d + g, "0 0 70 60"


# ── Effet : la caisse tombe, tremble, s'ouvre ────────────────────────────────
EKF = ("@keyframes drop{0%{transform:translateY(-230px)}100%{transform:translateY(0)}}"
       "@keyframes squash{0%,100%{transform:scale(1,1)}30%{transform:scale(1.12,.84)}65%{transform:scale(.96,1.05)}}"
       "@keyframes shake{0%,100%{transform:rotate(0)}10%{transform:rotate(-4deg)}20%{transform:rotate(4deg)}30%{transform:rotate(-5deg)}40%{transform:rotate(5deg)}50%{transform:rotate(-3deg)}60%{transform:rotate(4deg)}70%{transform:rotate(-2deg)}80%{transform:rotate(2deg)}}"
       "@keyframes ring{0%{transform:scale(.2);opacity:.9}100%{transform:scale(1.8);opacity:0}}"
       "@keyframes seam{0%{opacity:0}100%{opacity:1}}"
       "@keyframes lidoff{0%{transform:translate(0,0) rotate(0);opacity:1}100%{transform:translate(70px,-150px) rotate(70deg);opacity:0}}"
       "@keyframes beamup{0%{transform:scaleY(0);opacity:0}25%{opacity:1}100%{transform:scaleY(1);opacity:1}}"
       "@keyframes flash{0%{opacity:0;transform:scale(.3)}20%{opacity:1}100%{opacity:0;transform:scale(2.2)}}"
       "@keyframes rays{0%{transform:rotate(0);opacity:0}15%{opacity:1}100%{transform:rotate(40deg);opacity:.7}}"
       "@keyframes burst{0%{transform:translate(0,0) rotate(0) scale(.4);opacity:0}10%{opacity:1}80%{opacity:1}100%{transform:translate(var(--x),var(--y)) rotate(var(--r)) scale(1);opacity:0}}"
       "@keyframes rain{0%{transform:translateY(-40px);opacity:0}20%{opacity:1}100%{transform:translateY(120px);opacity:0}}"
       "@keyframes out{0%,80%{opacity:1}100%{opacity:0}}@keyframes late{0%{opacity:0}100%{opacity:.28}}@keyframes pulse{0%,100%{opacity:.6}50%{opacity:1}}"
       "@keyframes streak{0%{opacity:0}30%{opacity:.9}100%{opacity:0}}")


def scene():
    p = "sc"
    d = "<defs>" + metal_defs(p) + rar_defs(p, "m") + blur(p + "bb", 6) + "</defs>" + style(EKF)
    cx, cy, s = 212, 128, 21
    P = proj(cx, cy, s)
    tb = "transform-box:view-box;"
    g = '<g style="animation:out 4.8s ease-out forwards">'
    # voile violet qui s'installe en haut à droite
    g += f'<ellipse cx="230" cy="70" rx="150" ry="120" fill="url(#{p}mg)" opacity=".55" style="animation:seam 1.2s ease-out both"/>'
    # rayons tournants derrière (après l'ouverture)
    rays = "".join(path(poly([(cx, cy - 24), (cx + 240 * math.cos(math.radians(a - 3)), cy - 24 + 240 * math.sin(math.radians(a - 3))),
                               (cx + 240 * math.cos(math.radians(a + 3)), cy - 24 + 240 * math.sin(math.radians(a + 3)))]), MAG, extra='opacity=".22"') for a in range(-172, -4, 14))
    g += f'<g style="transform-origin:{cx}px {cy - 24}px;{tb}animation:rays 2.6s ease-out 1.9s both">{rays}</g>'
    # faisceau
    g += f'<g style="transform-origin:{cx}px {cy - 22}px;{tb}animation:beamup .8s cubic-bezier(.2,.9,.3,1) 1.9s both">{beam(cx, cy - 22, 26, 58, 170, "m", p) + beam(cx, cy - 22, 30, 70, 190, "m", p, False)}</g>'
    # traînée de chute
    g += f'<g style="animation:streak .8s ease-out both">' + "".join(path(f"M{x} {cy - 160}V{cy - 40}", stroke=MAG, w=w_, extra='opacity=".6"') for x, w_ in ((cx - 18, 2), (cx + 4, 3), (cx + 22, 1.5))) + "</g>"
    # onde d'impact
    g += f'<ellipse cx="{cx}" cy="{cy + 6}" rx="44" ry="13" fill="none" stroke="{MAG}" stroke-width="3" style="transform-origin:{cx}px {cy + 6}px;{tb}animation:ring .7s ease-out .7s both;opacity:0"/>'
    # caisse : chute, écrasement, tremblement ; couvercle qui s'envole
    lidg = lid(P, 1.1, "m", p, 1.2)
    seam = f'<g style="animation:seam 1s ease-in .9s both">' + f'<g filter="url(#{p}bl)">' + prism(P, 1.03, .35, 1.1, 1.18, {"R": MAG, "F": MAG, "L": MAG}, 0) + "</g></g>"
    body = crate(cx, cy, s, "m", p, "open")
    g += (f'<g style="animation:drop .7s cubic-bezier(.55,0,1,.6) both"><g style="transform-origin:{cx}px {cy + 10}px;{tb}animation:squash .35s ease-out .7s both">'
          f'<g style="transform-origin:{cx}px {cy + 10}px;{tb}animation:shake .9s linear 1s both">{body}{seam}'
          f'<g style="transform-origin:{cx}px {cy - 30}px;{tb}animation:lidoff .9s cubic-bezier(.2,.7,.4,1) 1.9s both">{lidg}</g></g></g></g>')
    # éclair blanc
    g += f'<circle cx="{cx}" cy="{cy - 26}" r="40" fill="#fff" filter="url(#{p}bb)" style="transform-origin:{cx}px {cy - 26}px;{tb}animation:flash .7s ease-out 1.9s both;opacity:0"/>'
    # pluie d'éclats projetés
    import random
    R = random.Random(7)
    for i in range(16):
        a = math.radians(-160 + i * 9.5 + R.uniform(-4, 4))
        dist = R.uniform(70, 150)
        dx, dy = dist * math.cos(a), dist * math.sin(a) * .9
        k = "m" if i % 4 else ("g" if i % 8 else "r")
        g += (f'<g style="--x:{f(dx)}px;--y:{f(dy)}px;--r:{R.randint(-220, 220)}deg;transform-origin:{cx}px {cy - 30}px;{tb}animation:burst {R.uniform(1.2, 1.8):.2f}s cubic-bezier(.1,.8,.3,1) {1.95 + R.uniform(0, .25):.2f}s both">'
              f'{shard(cx, cy - 30, R.uniform(3, 7), R.randint(0, 180), k)}</g>')
    for i in range(10):
        x, y = R.uniform(90, 300), R.uniform(0, 120)
        g += f'<g style="animation:rain {R.uniform(1.8, 2.6):.2f}s ease-in {2.2 + R.uniform(0, 1.2):.2f}s both">{spark(x, y, R.uniform(2, 4.5), "#ffd6f6" if i % 2 else "#fff")}</g>'
    g += "</g>"
    # état calme : petite plaque hexagonale en haut à droite
    g += f'<g style="animation:late 1s ease-out 4.4s both"><g style="animation:pulse 3s ease-in-out infinite">{chip(276, 22, 7, "m")}{spark(262, 38, 3, "#ffd6f6")}</g></g>'
    return d + g


# ── Bandeau : arène nocturne ─────────────────────────────────────────────────
BKF = ("@keyframes beam{0%,100%{opacity:.5}50%{opacity:.85}}@keyframes ballb{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}"
       "@keyframes glint{0%,100%{opacity:.25}50%{opacity:.9}}@keyframes boost{0%{transform:translateX(0);opacity:0}20%{opacity:1}100%{transform:translateX(-60px);opacity:0}}")


def ball(cx, cy, r, p):
    """Ballon géant à panneaux hexagonaux (générique)."""
    g = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}ball)" stroke="#0a1220" stroke-width="2"/>'
    g += f'<clipPath id="{p}bc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath><g clip-path="url(#{p}bc)">'
    hr = r * .34
    for q in range(-3, 4):
        for rr in range(-3, 4):
            hx = cx + hr * 1.73 * (q + rr / 2) - r * .12
            hy = cy + hr * 1.5 * rr - r * .1
            dd = math.hypot(hx - cx, hy - cy) / r
            if dd > 1.15:
                continue
            k = max(.25, 1 - dd * dd * .7)
            pts = [(hx + hr * k * math.cos(math.radians(a)) * .92, hy + hr * k * math.sin(math.radians(a)) * .92) for a in range(30, 390, 60)]
            on = (q + rr * 2) % 3 == 0
            g += path(poly(pts), "#16243a" if on else "none", "#5ef0ff" if on else "#0a1220", 1.6 if on else 1.2, 'opacity=".9"')
    g += "</g>"
    g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}bsh)"/>'
    g += path(arcp(cx, cy, r - 2, 200, 290), stroke="#fff", w=3, extra='opacity=".55"')
    g += path(arcp(cx, cy, r - 1, 20, 110), stroke="#ff4fd8", w=2.4, extra='opacity=".8"')
    return g


def banner():
    p = "bn"
    d = ("<defs>" + lg(p + "sky", [(0, "#05030f"), (.5, "#1a0b3a"), (.8, "#3a0f55"), (1, "#5a1a6a")])
         + lg(p + "turf", [(0, "#0e3a4a"), (1, "#03121a")])
         + lg(p + "cone", [(0, ("#ffffff", .55)), (1, ("#b8e9ff", 0))])
         + rg(p + "ball", [(0, "#f4f8ff", 1), (.6, "#bcc8dc", 1), (1, "#5b6880", 1)], .38, .32, .75)
         + rg(p + "bsh", [(0, "#000", 0), (.7, "#000", 0), (1, "#05030f", .55)], .4, .35, .7)
         + rg(p + "hz", [(0, "#ff4fd8", .55), (1, "#ff4fd8", 0)])
         + blur(p + "b4", 4) + blur(p + "b1", 1.2) + "</defs>" + style(BKF))
    g = f'<rect width="800" height="240" fill="url(#{p}sky)"/>'
    g += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity="{o}"/>' for x, y, r, o in ((60, 20, 1, .6), (180, 36, .8, .5), (300, 14, 1.1, .7), (520, 24, .9, .6), (640, 40, 1, .5), (750, 16, 1.2, .7), (420, 10, .7, .5)))
    # tribunes lointaines (arc) avec foule de points lumineux
    g += path("M-20 150Q400 40 820 150V170H-20Z", "#120a26", "#3b2a6a", 1.4)
    g += path("M-20 168Q400 76 820 168V182H-20Z", "#0c071c", "#5a2f8a", 1)
    import random
    R = random.Random(3)
    dots = ""
    for i in range(110):
        x = R.uniform(0, 800)
        t = (x - 400) / 420
        y = 150 - 110 * (1 - t * t) + R.uniform(8, 26)
        dots += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(R.uniform(.7, 1.5))}" fill="{R.choice(("#ff4fd8", "#5ef0ff", "#ffd36e", "#ffffff"))}" opacity="{f(R.uniform(.3, .8))}"/>'
    g += dots
    # pylônes et projecteurs
    for x, h, side in ((70, 150, 1), (250, 118, 1), (550, 118, -1), (730, 150, -1)):
        top = 170 - h
        g += f'<g style="animation:beam {3 + (x % 3)}s ease-in-out {-(x % 5)}s infinite">' + path(poly([(x - 10, top), (x + 10, top), (x + side * 240 + 60, 240), (x + side * 240 - 60, 240)]), f"url(#{p}cone)", extra=f'filter="url(#{p}b4)" opacity=".5"') + "</g>"
        g += path(f"M{x - 2} {top + 8}L{x - 5} 172H{x + 5}L{x + 2} {top + 8}Z", "#1a1430", "#4a3a7a", .8)
        g += path(f"M{x - 13} {top - 4}H{x + 13}V{top + 8}H{x - 13}Z", "#2a2440", "#7a6aa8", .8)
        g += "".join(f'<circle cx="{x + dx}" cy="{top + 2}" r="2.4" fill="#fffbe8"/>' for dx in (-8, 0, 8))
        g += f'<ellipse cx="{x}" cy="{top + 2}" rx="20" ry="10" fill="#fff" opacity=".35" filter="url(#{p}b4)"/>'
    # terrain en perspective
    g += path("M-40 240L120 172H680L840 240Z", f"url(#{p}turf)")
    g += path("M120 172H680", stroke="#5ef0ff", w=1.6, extra='opacity=".8"')
    g += path("M400 172V240", stroke="#5ef0ff", w=1.2, extra='opacity=".5"')
    g += f'<ellipse cx="400" cy="206" rx="120" ry="22" fill="none" stroke="#5ef0ff" stroke-width="1.4" opacity=".5"/>'
    g += path("M40 210L130 172", stroke="#ff4fd8", w=1.2, extra='opacity=".6"') + path("M760 210L670 172", stroke="#ffb02e", w=1.2, extra='opacity=".6"')
    # buts néon
    g += path("M122 150L150 146V172L122 178Z", "#ff4fd822", "#ff4fd8", 2) + path("M678 150L650 146V172L678 178Z", "#ffb02e22", "#ffb02e", 2)
    g += f'<ellipse cx="400" cy="200" rx="160" ry="30" fill="url(#{p}hz)"/>'
    # ballon géant au centre
    g += f'<ellipse cx="400" cy="214" rx="64" ry="10" fill="#000" opacity=".6" filter="url(#{p}b4)"/>'
    g += f'<g style="animation:ballb 3.6s ease-in-out infinite">{ball(400, 128, 70, p)}</g>'
    # traînées de boost (sans véhicule)
    for y, col, dl in ((196, "#ff4fd8", 0), (186, "#5ef0ff", 1.3), (222, "#ffb02e", 2.1)):
        x0 = 560 if y != 186 else 200
        g += f'<g style="animation:boost 2.6s ease-out {-dl}s infinite">' + path(f"M{x0} {y}h70", stroke=col, w=2.4, extra='opacity=".8"') + path(f"M{x0 + 30} {y}h40", stroke="#fff", w=1) + "</g>"
    for i, (x, y) in enumerate(((330, 60), (480, 76), (300, 120), (520, 40))):
        g += spark(x, y, 4, "#fff", f'style="animation:glint {2 + i * .5}s ease-in-out {-i * .7}s infinite"')
    return d + g


def cursor_():
    """Éclat de caisse taillé en flèche (facettes magenta, lumière de bord, étincelle dorée). Pointe en (2, 2)."""
    p = "rlc"
    o = "#3a0634"
    arrow = "M2 2L2 23L7.6 18.2L11.4 26L15 24.4L11.4 16.8L19 16.4Z"
    g = path(arrow, "none", MAG, 3, 'opacity=".35"')
    g += path("M2 2L2 23L7.6 18.2L8.6 14Z", "#ffc2f1") + path("M2 2L8.6 14L19 16.4Z", MAG) + path("M7.6 18.2L11.4 26L15 24.4L11.4 16.8L8.6 14Z", "#9a0d80")
    g += path("M2 2L8.6 14L7.6 18.2M8.6 14L11.4 16.8", "none", "#ffe6fa", .45, 'opacity=".8"')
    g += path(arrow, "none", o, .8)
    g += path("M2.9 4.2V20.6", stroke="#fff", w=.8, extra='opacity=".9"')
    g += path("M4.2 4.6L15.6 15.4", stroke="#fff", w=.5, extra='opacity=".55"')
    hx = [(8.4 + 2.4 * math.cos(math.radians(a)), 13.4 + 2.4 * math.sin(math.radians(a))) for a in range(30, 390, 60)]
    g += path(poly(hx), "#3a0634", "#fff", .55) + path(poly([(8.4 + 1.1 * math.cos(math.radians(a)), 13.4 + 1.1 * math.sin(math.radians(a))) for a in range(0, 360, 60)]), GOLD)
    g += spark(21.5, 7, 3.6, GOLD) + spark(21.5, 7, 1.6, "#fff")
    return f'<g stroke="none">{g}</g>'

def build():
    pl, pc, pr = piece_left(), piece_center(), piece_right()
    trace_l = side_trace("#ff4fd8", [(10, 0), (10, 30), (5, 40), (5, 92), (12, 102), (12, 150), (8, 160), (8, 200)], 200, "tl")
    trace_r = side_trace(GOLD, [(10, 0), (10, 22), (15, 30), (15, 70), (9, 78), (9, 130)], 130, "tr")
    css = [
        frame_css("rl-import", frame_import(), glow="#ff334688"),
        frame_css("rl-exotique", frame_exotique(), glow="#ffc23a88"),
        frame_css("rl-marche-noir", frame_marche_noir(), glow="#ff2bd099"),
        pframe_css("rl-drop", [(pl[0], pl[1], "left", 190), (pr[0], pr[1], "right", 190), (pc[0], pc[1], "center", 200)], 100, 0,
                   sides=((trace_l, "0 0 20 200"), (trace_r, "0 0 20 130"), 20, 200, 70), bot=(*bottom_accent(), 70, 60), glow="#ff2bd066"),
        pfx_css("rl-ouverture", scene()),
        banner_css("rl-arene", banner()),
        name_css("rl-exotique", "#ffe7a3", "0 1px 0 #3a2600,0 0 3px #ffd36e,0 0 10px #ffb000,0 0 22px #ff9d0077", "0%,100%{opacity:1}48%{opacity:1}50%{opacity:.82}53%{opacity:1}"),
    ]
    sp = [sprite(f'<circle r="9" fill="{MAG}" opacity=".25"/>' + shard(0, 0, 7, 20, "m")),
          sprite(f'<circle r="8" fill="{GOLD}" opacity=".3"/>' + spark(0, 0, 9, "#fff6d0") + spark(0, 0, 5, GOLD)),
          sprite(f'<circle r="9" fill="{RED}" opacity=".25"/>' + shard(0, 0, 6.5, -25, "r"))]
    return {
        "css": "\n".join(css),
        "curs": {"rl-caisse": [cursor_(), 2, 2]},
        "trails": {"rl-etincelles": {"sprites": sp, "size": [6, 12], "vx": [-.3, .3], "vy": [-.35, .1], "life": [420, 760], "seq": True}},
        "labels": {"frame": [["rl-import", "Caisse Import"], ["rl-exotique", "Caisse Exotique"], ["rl-marche-noir", "Caisse Marché noir"]],
                   "pframe": [["rl-drop", "Vitrine de drops"]], "effect": [["rl-ouverture", "Ouverture de caisse"]],
                   "banner": [["rl-arene", "Arène de nuit"]], "name": [["rl-exotique", "Or exotique"]],
                   "cur": [["rl-caisse", "Caisse"]], "trail": [["rl-etincelles", "Éclats de drop"]]},
        "packs": {"rl-drop": ["RL DROP", "Caisses de récompense à facettes : Import, Exotique et Marché noir."]},
        "hero": {"rldrop": ["bn-rl-arene", "Nouveau"]},
        "en": {"Caisse Import": "Import crate", "Caisse Exotique": "Exotic crate", "Caisse Marché noir": "Black Market crate",
               "Vitrine de drops": "Drop showcase", "Ouverture de caisse": "Crate opening", "Arène de nuit": "Night arena",
               "Or exotique": "Exotic gold", "Caisse": "Crate", "Éclats de drop": "Drop shards", "Nouveau": "New",
               "Caisses de récompense à facettes : Import, Exotique et Marché noir.": "Faceted reward crates: Import, Exotic and Black Market."},
    }


if __name__ == "__main__":
    write("rl-drop", "pack_rl_drop.py", build())
