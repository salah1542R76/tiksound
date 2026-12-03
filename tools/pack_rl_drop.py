"""Pack « RL DROP » v4 : vraies caisses 3D (Import rouge industriel, Exotique carbone et or, Marché noir obsidienne et
énergie magenta), modélisées et rendues dans Blender (tools/blender/rl_crates.py → tools/blender/rl_strips.py → packs/rl-drop/*.webp).
Créations originales (aucun logo, nom, voiture ou caisse d'un jeu existant).
Écrit packs/rl-drop.js. Lancer : .venv/Scripts/python.exe tools/pack_rl_drop.py
"""
import base64
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_b import blur, f, lg, mix, path, poly, rg, spark, sprite, style, svg, write  # noqa: E402
from v3kit_b import banner_css, name_css  # noqa: E402

RED, GOLD, MAG = "#ff3346", "#ffc23a", "#ff2bd0"
RAR = {"r": RED, "g": GOLD, "m": MAG}
OL = "#06070b"

# ── Petits dessins SVG gardés de la v3 (éclats, bandeau) ─────────────────────────────────────────────

def rar_defs(p, k):
    col = RAR[k]
    return (lg(f"{p}{k}b", [(0, (col, 0)), (.5, (col, .32)), (.85, (mix(col, "#ffffff", .4), .75)), (1, ("#ffffff", .95))])
            + rg(f"{p}{k}g", [(0, col, .75), (.45, col, .25), (1, col, 0)])
            + rg(f"{p}{k}i", [(0, "#ffffff", 1), (.35, mix(col, "#ffffff", .45), 1), (1, mix(col, "#000000", .35), 1)]))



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


PKF = ("@keyframes fl{0%,100%{opacity:.6}45%{opacity:1}70%{opacity:.75}}@keyframes hover{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}"
       "@keyframes rise{0%{transform:translateY(0);opacity:0}15%{opacity:1}100%{transform:translateY(-30px);opacity:0}}@keyframes pulse{0%,100%{opacity:.4}50%{opacity:1}}")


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


# ── Images 3D (rendues par tools/blender/rl_crates.py, assemblées par tools/blender/rl_strips.py) ───────────
IMG = "/packs/rl-drop/"
SPIN = {"r": "import-spin.webp", "g": "exotique-spin.webp", "m": "marche-noir-spin.webp"}
STOP = ("@media (prefers-reduced-motion:reduce){{{0}{{animation:none!important}}}}"
        "html[data-motion=off] {1}{{animation:none!important}}")
CSSKF = ("@keyframes rlspin{from{background-position:0 0}to{background-position:100% 0}}"
         "@keyframes rlhov{from{transform:translateY(0)}to{transform:translateY(-6%)}}")


def spin_bg(k):
    return f"url({IMG}{SPIN[k]}) 0 0/2400% 100% no-repeat"


# ── Décorations d'avatar : la caisse 3D flotte au-dessus de l'avatar sur un socle de lumière ────────────
FKF = ("@keyframes pulse{0%,100%{opacity:.45}50%{opacity:1}}@keyframes rise{0%{transform:translateY(0);opacity:0}20%{opacity:1}100%{transform:translateY(-26px);opacity:0}}"
       "@keyframes zap{0%,80%,100%{opacity:0}83%,90%{opacity:1}86%{opacity:.25}}@keyframes sweep{0%{transform:rotate(-30deg)}100%{transform:rotate(30deg)}}")


def pad(col, p):
    """Socle holographique en perspective juste au-dessus de la tête (la caisse 3D se pose dessus)."""
    g = f'<ellipse cx="50" cy="5" rx="30" ry="9" fill="url(#{p}pg)"/>'
    g += f'<g style="animation:pulse 2.6s ease-in-out infinite"><ellipse cx="50" cy="5" rx="21" ry="5.2" fill="none" stroke="{col}" stroke-width="1.6" filter="url(#{p}bs)"/>'
    g += f'<ellipse cx="50" cy="5" rx="21" ry="5.2" fill="none" stroke="{mix(col, "#ffffff", .6)}" stroke-width=".55"/></g>'
    g += f'<ellipse cx="50" cy="5" rx="26" ry="6.6" fill="none" stroke="{col}" stroke-width=".6" stroke-dasharray="2 3 7 3" opacity=".7"/>'
    return g


def fdefs(p, col):
    return ("<defs>" + rg(p + "pg", [(0, col, .55), (.5, col, .18), (1, col, 0)]) + blur(p + "bs", .9) + blur(p + "bl", 2.4)
            + lg(p + "met", [(0, "#d9dee8"), (.45, "#6b7282"), (1, "#22252d")]) + "</defs>" + style(FKF))


def frame_import():
    """Import : deux pinces d'acier boulonnées tiennent un arc rouge, comme un berceau de levage."""
    p, col = "fi", RED
    g = pad(col, p)
    g += path(arcp(50, 50, 55, 200, 340), stroke=col, w=2.2, extra=f'filter="url(#{p}bs)" opacity=".75"') + path(arcp(50, 50, 55, 200, 340), stroke="#ffb3ba", w=.6)
    for a in (205, 335):
        x, y = 50 + 55 * math.cos(math.radians(a)), 50 + 55 * math.sin(math.radians(a))
        g += (f'<g transform="translate({f(x)} {f(y)}) rotate({a + 90})">' + path("M-5 -3.5H5L6.5 0L5 3.5H-5L-6.5 0Z", f"url(#{p}met)", "#15171c", .6)
              + path("M-4 -1.2H4", stroke="#fff", w=.5, extra='opacity=".6"') + '<circle cx="-3" cy="1.4" r=".9" fill="#2a2d35"/><circle cx="3" cy="1.4" r=".9" fill="#2a2d35"/></g>')
    for i, a in enumerate(range(222, 330, 9)):
        x0, y0 = 50 + 58.5 * math.cos(math.radians(a)), 50 + 58.5 * math.sin(math.radians(a))
        x1, y1 = 50 + 61 * math.cos(math.radians(a)), 50 + 61 * math.sin(math.radians(a))
        g += path(f"M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}", stroke=col if i % 3 else "#ffd0d4", w=.9, extra='opacity=".8"')
    g += spark(84, 2, 3, "#ffd0d4", 'style="animation:tw 2.2s ease-in-out infinite"')
    return fdefs(p, col) + g


def frame_exotique():
    """Exotique : couronne de facettes dorées taillées en chevrons, poussière d'or qui monte."""
    p, col = "fe", GOLD
    g = pad(col, p)
    for i, a in enumerate(range(200, 345, 12)):
        r0 = 53 + (2.4 if i % 2 else 0)
        pts = [(50 + r0 * math.cos(math.radians(a - 4.5)), 50 + r0 * math.sin(math.radians(a - 4.5))),
               (50 + (r0 + 5.5) * math.cos(math.radians(a)), 50 + (r0 + 5.5) * math.sin(math.radians(a))),
               (50 + r0 * math.cos(math.radians(a + 4.5)), 50 + r0 * math.sin(math.radians(a + 4.5))),
               (50 + (r0 - 1.4) * math.cos(math.radians(a)), 50 + (r0 - 1.4) * math.sin(math.radians(a)))]
        g += path(poly(pts), "#fff1bf" if i % 3 == 1 else ("#ffc23a" if i % 2 else "#b77a14"), "#4a2e05", .4)
    g += path(arcp(50, 50, 52, 198, 342), stroke="#ffe08a", w=.7, extra='opacity=".9"')
    for i, (x, y) in enumerate(((20, 12), (78, 8), (32, -2), (68, -6), (88, 22))):
        g += f'<g style="animation:rise {2.6 + i * .4}s ease-out {-i * .7}s infinite">' + spark(x, y, 2.2 + (i % 2), "#fff3c4" if i % 2 else col) + "</g>"
    return fdefs(p, col) + g


def frame_marche_noir():
    """Marché noir : arc brisé en segments, arcs électriques magenta et fumée qui s'échappe à gauche."""
    p, col = "fm", MAG
    d = fdefs(p, col).replace("</defs>", rg(p + "smk", [(0, "#3a0638", .7), (.6, "#1a0220", .35), (1, "#000", 0)]) + "</defs>")
    g = f'<ellipse cx="10" cy="20" rx="24" ry="30" fill="url(#{p}smk)"/>' + pad(col, p)
    for a0 in (196, 226, 262, 300, 322):
        g += path(arcp(50, 50, 55, a0, a0 + 20), stroke=col, w=2.2, extra=f'filter="url(#{p}bs)" opacity=".8"') + path(arcp(50, 50, 55, a0, a0 + 20), stroke="#ffd6f6", w=.6)
    g += f'<g style="animation:zap 2.9s linear infinite">' + path("M14 18L9 10L13 9L8 0", stroke="#ffd6f6", w=.9, extra=f'filter="url(#{p}bs)"') + path("M14 18L9 10L13 9L8 0", stroke="#fff", w=.4) + "</g>"
    g += f'<g style="animation:zap 3.6s linear -1.4s infinite">' + path("M86 14L92 7L88 5L94 -3", stroke="#fff", w=.5) + "</g>"
    return d + g


def frame_css3d(v, k, art, glow):
    """Le SVG (lueur, socle, arc) sur ::before ; la caisse 3D qui tourne sur ::after (bande WebP, 24 vues)."""
    sel = f".av.fr-{v}::after"
    return (f'.av.fr-{v}::before{{inset:-20%;border-radius:0;border:0;background:{svg(art, "-20 -20 140 140")} center/100% 100% no-repeat;'
            f'-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 3px {glow})}}'
            f'{sel}{{content:"";left:22%;top:-42%;width:56%;height:56%;right:auto;bottom:auto;background:{spin_bg(k)};'
            f'filter:drop-shadow(0 3px 2px #000c) drop-shadow(0 0 4px {glow});animation:rlspin 4.8s steps(24,jump-none) infinite,rlhov 2.6s ease-in-out infinite alternate}}'
            + STOP.format(sel, sel))


# ── Cadre de profil : les trois caisses 3D sur une poutre de vitrine ─────────────────────────────────────
def truss():
    """Poutre treillis d'acier sous les caisses, bande de LED tricolore."""
    p = "tr"
    d = "<defs>" + lg(p + "m", [(0, "#8b93a3"), (.4, "#3a404c"), (1, "#14161b")]) + blur(p + "b", 1.4) + "</defs>"
    g = path("M0 6H400V11H0Z", f"url(#{p}m)", "#07080b", .6) + path("M0 22H400V26H0Z", f"url(#{p}m)", "#07080b", .6)
    g += "".join(path(f"M{x} 11L{x + 10} 22M{x + 20} 11L{x + 10} 22", stroke="#4a515e", w=1.6) for x in range(0, 400, 20))
    g += "".join(f'<circle cx="{x}" cy="8.5" r=".9" fill="#c9cfda"/>' for x in range(10, 400, 20))
    for x0, x1, c in ((0, 133, RED), (133, 267, MAG), (267, 400, GOLD)):
        g += path(f"M{x0 + 6} 11.6H{x1 - 6}", stroke=c, w=2.4, extra=f'filter="url(#{p}b)" style="animation:fl 3s ease-in-out infinite"') + path(f"M{x0 + 6} 11.6H{x1 - 6}", stroke=mix(c, "#ffffff", .5), w=.6)
    return d + style(PKF) + g, "0 0 400 28"


def pframe_css3d(sides, bot):
    ts, tvb = truss()
    (ls, lvb), (rs, rvb), sw, sh, st = sides
    bs, bvb, bw, bh = bot
    return ('.pfr.pf-rl-drop{box-shadow:none;background:none;border:0;filter:drop-shadow(0 3px 3px #000a)}'
            f'.pfr.pf-rl-drop::before{{inset:-6px -10px auto -10px;height:96px;border-radius:0;z-index:2;'
            f'background:url({IMG}vitrine.webp) center top/auto 76px no-repeat,{svg(ts, tvb, "preserveAspectRatio=" + chr(39) + "none" + chr(39))} center 62px/100% 14px no-repeat}}'
            f'.pfr.pf-rl-drop::after{{inset:0;border-radius:inherit;border:0;background:{svg(ls, lvb)} left -4px top {st}px/{sw}px {sh}px no-repeat,'
            f'{svg(rs, rvb)} right -4px top {st}px/{sw}px {sh}px no-repeat,{svg(bs, bvb)} right -6px bottom -6px/{bw}px {bh}px no-repeat}}')


# ── Carte de profil : arène de foot-voiture la nuit + vitrine de la caisse Marché noir ───────────────────
AKF = ("@keyframes lamp{0%,100%{opacity:.55}50%{opacity:.8}}@keyframes haze{0%{transform:translateX(-30px)}100%{transform:translateX(30px)}}"
       "@keyframes flash{0%,93%,100%{opacity:0}95%{opacity:1}}")


def arena():
    """Stade nocturne : ciel bleu nuit, anneau de toit éclairé, gradins à rangées, 4 mâts en treillis, pelouse tondue en bandes."""
    import random
    R = random.Random(7)
    p = "ar"
    d = ("<defs>" + lg(p + "sky", [(0, "#020409"), (.55, "#07101c"), (1, "#14263a")])
         + lg(p + "cone", [(0, ("#fff6dc", .5)), (.6, ("#cfe6ff", .12)), (1, ("#cfe6ff", 0))])
         + lg(p + "fade", [(0, ("#0b0c10", 0)), (1, ("#0b0c10", 1))])
         + lg(p + "turf", [(0, "#0c2a22"), (1, "#123d30")])
         + rg(p + "mist", [(0, "#bfe0ff", .22), (1, "#bfe0ff", 0)])
         + '<pattern id="arseat" width="6" height="4" patternUnits="userSpaceOnUse"><rect width="6" height="4" fill="#0a111c"/><rect x=".6" y=".8" width="4.4" height="1.6" rx=".5" fill="#152338"/></pattern>'
         + blur(p + "b6", 6) + blur(p + "b2", 1.6) + "</defs>" + style(AKF))
    g = f'<rect width="800" height="300" fill="url(#{p}sky)"/>'
    # toit annulaire + rampe de lumière
    g += path("M-20 70Q400 0 820 70V84Q400 16 -20 84Z", "#0d1522", "#25364d", 1)
    g += "".join(f'<rect x="{f(x - 3)}" y="{f(78 - 62 * (1 - ((x - 400) / 420) ** 2) + 2)}" width="6" height="2" fill="#fff4d6" opacity=".9"/>' for x in range(20, 800, 26))
    # gradins (3 étages) avec rangées de sièges et foule clairsemée
    for i, (top, bot, col) in enumerate(((96, 132, "#0b1320"), (134, 168, "#0a111c"), (170, 196, "#090f18"))):
        k = 1 - i * .12
        g += path(f"M-20 {bot}Q400 {bot - 92 * k} 820 {bot}V{bot + 4}Q400 {bot - 88 * k} -20 {bot + 4}Z", "#1d2b40")
        g += path(f"M-20 {top}Q400 {top - 92 * k} 820 {top}V{bot}Q400 {bot - 92 * k} -20 {bot}Z", "url(#arseat)", "#22324a", .8)
    dots = ""
    for _ in range(140):
        x = R.uniform(0, 800)
        t = (x - 400) / 420
        y = R.uniform(100, 192) - 80 * (1 - t * t)
        dots += f'<rect x="{f(x)}" y="{f(y)}" width="1.6" height="1.6" fill="{R.choice(("#ffe9b8", "#cfe0ff", "#ffffff"))}" opacity="{f(R.uniform(.15, .55))}"/>'
    g += dots
    # mâts d'éclairage en treillis + cônes de lumière
    for x, top, side in ((60, 26, 1), (250, 44, 1), (550, 44, -1), (740, 26, -1)):
        g += f'<g style="animation:lamp {4 + x % 3}s ease-in-out {-(x % 5)}s infinite">' + path(poly([(x - 16, top + 6), (x + 16, top + 6), (x + side * 260 + 90, 300), (x + side * 260 - 90, 300)]), f"url(#{p}cone)", extra=f'filter="url(#{p}b6)"') + "</g>"
        g += path(f"M{x - 4} {top + 14}L{x - 8} 200M{x + 4} {top + 14}L{x + 8} 200", stroke="#2b3a52", w=1.4)
        g += "".join(path(f"M{f(x - 4 - 4 * (yy - top) / 186)} {yy}L{f(x + 4 + 4 * (yy + 12 - top) / 186)} {yy + 12}", stroke="#2b3a52", w=.8) for yy in range(top + 16, 196, 12))
        g += path(f"M{x - 17} {top - 6}H{x + 17}V{top + 10}H{x - 17}Z", "#1a2434", "#3d4e68", .8)
        g += "".join(f'<rect x="{x - 15 + c * 7.5}" y="{top - 4 + r * 7}" width="6" height="5.4" rx="1" fill="#fffbea"/>' for c in range(4) for r in range(2))
        g += f'<ellipse cx="{x}" cy="{top + 2}" rx="30" ry="15" fill="#fff6dc" opacity=".35" filter="url(#{p}b6)"/>'
    g += f'<g style="animation:flash 7s linear infinite"><circle cx="318" cy="128" r="2" fill="#fff"/><circle cx="318" cy="128" r="7" fill="#fff" opacity=".4" filter="url(#{p}b2)"/></g>'
    g += f'<g style="animation:flash 9s linear -4s infinite"><circle cx="612" cy="140" r="1.8" fill="#fff"/><circle cx="612" cy="140" r="6" fill="#fff" opacity=".4" filter="url(#{p}b2)"/></g>'
    # pelouse en perspective, bandes de tonte, lignes, buts
    g += path("M-80 300L130 204H670L880 300Z", f"url(#{p}turf)")
    for i in range(10):
        if i % 2:
            xa, xb = 130 + i * 54, 130 + (i + 1) * 54
            g += path(f"M{xa} 204L{xb} 204L{f(-80 + (xb - 130) * 960 / 540)} 300L{f(-80 + (xa - 130) * 960 / 540)} 300Z", "#0f3529", extra='opacity=".8"')
    g += path("M130 204H670M400 204V300M-80 300L130 204M880 300L670 204", stroke="#d8efe6", w=1.4, extra='opacity=".55"')
    g += f'<ellipse cx="400" cy="244" rx="120" ry="20" fill="none" stroke="#d8efe6" stroke-width="1.3" opacity=".5"/>'
    for x, s in ((150, 1), (650, -1)):
        g += path(f"M{x} 204V176H{x + s * 34}V200", stroke="#e8eef5", w=2) + "".join(path(f"M{x + s * c} 178V203", stroke="#9fb0c4", w=.4, extra='opacity=".6"') for c in range(4, 34, 5))
    g += f'<g style="animation:haze 14s ease-in-out infinite alternate"><ellipse cx="400" cy="212" rx="380" ry="26" fill="url(#{p}mist)"/></g>'
    g += f'<rect y="210" width="800" height="90" fill="url(#{p}fade)"/>'
    return d + g


def carbon_tile():
    """Fibre de carbone tissée (sergé 2×2), tuile de 12 px."""
    return ('<defs><linearGradient id="c1" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0c0d11"/><stop offset=".5" stop-color="#1a1c22"/><stop offset="1" stop-color="#0c0d11"/></linearGradient>'
            '<linearGradient id="c2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a0b0e"/><stop offset=".5" stop-color="#15171c"/><stop offset="1" stop-color="#0a0b0e"/></linearGradient></defs>'
            '<rect width="12" height="12" fill="#0b0c0f"/><rect width="6" height="6" fill="url(#c1)"/><rect x="6" y="6" width="6" height="6" fill="url(#c1)"/>'
            '<rect x="6" width="6" height="6" fill="url(#c2)"/><rect y="6" width="6" height="6" fill="url(#c2)"/>')


def plate():
    """Plaque d'acier vissée en bas à droite : emblème octogonal gravé, trois diodes de rareté, bande de danger."""
    p = "pt"
    d = ("<defs>" + lg(p + "m", [(0, "#4b525f"), (.3, "#2a2f38"), (.7, "#1b1f26"), (1, "#30353f")], 0, 0, 1, 1)
         + blur(p + "b", 1.2) + '<pattern id="pthz" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#14140f"/><rect width="4" height="8" fill="#c9900f"/></pattern>'
         + "</defs>" + style("@keyframes led{0%,100%{opacity:.5}50%{opacity:1}}"))
    g = path("M10 8H118V82H10L4 76V14Z", f"url(#{p}m)", "#07080a", .8) + path("M11 9.5H116", stroke="#8a93a3", w=.6, extra='opacity=".7"')
    for x, y in ((14, 14), (110, 14), (14, 74), (110, 74)):
        g += f'<circle cx="{x}" cy="{y}" r="2.6" fill="#1a1d23" stroke="#5b6372" stroke-width=".6"/>' + path(f"M{x - 1.6} {y + .8}L{x + 1.6} {y - .8}", stroke="#0a0b0d", w=.7)
    oc = [(48 + 17 * math.cos(math.radians(a)), 40 + 17 * math.sin(math.radians(a))) for a in range(22, 382, 45)]
    g += path(poly(oc), "#14171c", "#06070a", 1.2) + path(poly(oc), "none", "#7d8696", .5, 'transform="translate(.6 .8)" opacity=".6"')
    oc2 = [(48 + 8 * math.cos(math.radians(a)), 40 + 8 * math.sin(math.radians(a))) for a in range(22, 382, 45)]
    g += path(poly(oc2), "none", "#6c7586", .9)
    for i, c in enumerate((RED, GOLD, MAG)):
        y = 26 + i * 11
        g += f'<g style="animation:led {2.4 + i * .7}s ease-in-out {-i * .6}s infinite"><circle cx="86" cy="{y}" r="5" fill="{c}" opacity=".45" filter="url(#{p}b)"/><circle cx="86" cy="{y}" r="2.2" fill="{mix(c, "#ffffff", .45)}"/></g>'
        g += path(f"M94 {y}H108", stroke="#4a5160", w=1.4)
    g += path("M10 66H118V76H10Z", "url(#pthz)", extra='opacity=".85"')
    return d + g, "0 0 122 86"


def pedestal():
    """Socle de vitrine sous la caisse : disque d'acier biseauté, anneau lumineux, colonne de lumière."""
    p = "pd"
    d = ("<defs>" + lg(p + "col", [(0, (MAG, 0)), (.6, (MAG, .22)), (1, (MAG, .5))]) + lg(p + "t", [(0, "#4d5462"), (1, "#1a1d24")])
         + lg(p + "s", [(0, "#22262e"), (.5, "#0f1115"), (1, "#22262e")], 0, 0, 1, 0) + blur(p + "b", 1.6) + "</defs>"
         + style("@keyframes col{0%,100%{opacity:.6}50%{opacity:1}}"))
    g = f'<path d="M22 86L34 20H66L78 86Z" fill="url(#{p}col)" style="animation:col 3s ease-in-out infinite" filter="url(#{p}b)"/>'
    g += path("M12 88a38 9 0 0 0 76 0v6a38 9 0 0 1 -76 0Z", f"url(#{p}s)", "#06070a", .6)
    g += f'<ellipse cx="50" cy="88" rx="38" ry="9" fill="url(#{p}t)" stroke="#06070a" stroke-width=".6"/>'
    g += f'<ellipse cx="50" cy="88" rx="31" ry="6.6" fill="none" stroke="{MAG}" stroke-width="2" filter="url(#{p}b)"/><ellipse cx="50" cy="88" rx="31" ry="6.6" fill="none" stroke="#ffc6f2" stroke-width=".6"/>'
    return d + g, "0 0 100 100"


def pcard_css():
    ps, pvb = pedestal()
    pl, plvb = plate()
    box = "left:auto;right:5%;top:8px;bottom:auto;width:min(31%,136px);height:auto;aspect-ratio:1"
    sel = ".pcd-rl-arene::after"
    return (f'.pcd-rl-arene{{background:{svg(arena(), "0 0 800 300", "preserveAspectRatio=" + chr(39) + "xMidYMax slice" + chr(39))} center top/100% 44% no-repeat,'
            f'{svg(pl, plvb)} right 10px bottom 10px/104px 74px no-repeat,'
            f'linear-gradient(180deg,#0b0c1000 40%,#0b0c10b0 60%,#07080be0 100%),'
            f'{svg(carbon_tile(), "0 0 12 12")} 0 0/12px 12px repeat,#0b0c10}}'
            f'.pcd-rl-arene::before{{{box};background:{svg(ps, pvb)} center/100% 100% no-repeat;transform:translateY(14%)}}'
            f'{sel}{{{box};background:{spin_bg("m")};filter:drop-shadow(0 4px 3px #000d) drop-shadow(0 0 6px #ff2bd055);'
            f'animation:rlspin 6s steps(24,jump-none) infinite}}' + STOP.format(sel, sel))


# ── Effet : chute de la caisse Exotique, rebond, ouverture, faisceau, jante révélée ──────────────────────
# Bande ouverture.webp : 32 images 256×256 jouées en 2,4 s à partir de 0,3 s, dans le carré haut droit (56 % du carré de la scène,
# carré calé à droite, 380 px au plus : le SVG et la bande restent alignés quelle que soit la largeur de la carte).
LAND = (.5, .86)      # point d'impact (fraction de l'image 256), mesuré sur les rendus
TOPF = (.47, .6)      # haut de la caisse ouverte (source du faisceau)
EKF = ("@keyframes a{0%{opacity:0}100%{opacity:1}}@keyframes z{0%{opacity:1}100%{opacity:0}}"
       "@keyframes ring{0%{transform:scale(.15);opacity:1}100%{transform:scale(2.4);opacity:0}}"
       "@keyframes reti{0%{transform:scale(1.8) rotate(-60deg);opacity:0}30%{opacity:1}100%{transform:scale(.9) rotate(0);opacity:1}}"
       "@keyframes fall{0%{transform:translateY(-60px);opacity:0}30%{opacity:.9}100%{transform:translateY(40px);opacity:0}}"
       "@keyframes puff{0%{transform:translate(0,0) scale(.3);opacity:.8}100%{transform:translate(var(--x),-6px) scale(1.6);opacity:0}}"
       "@keyframes spk{0%{transform:translate(0,0);opacity:1}100%{transform:translate(var(--x),var(--y));opacity:0}}"
       "@keyframes rays{0%{transform:rotate(-12deg) scale(.2);opacity:0}25%{opacity:1}100%{transform:rotate(14deg) scale(1);opacity:.9}}"
       "@keyframes flare{0%{transform:scale(.2);opacity:0}25%{transform:scale(1.2);opacity:1}100%{transform:scale(.8);opacity:.0}}"
       "@keyframes up{0%{transform:translate(0,0) rotate(0);opacity:0}15%{opacity:1}100%{transform:translate(var(--x),-120px) rotate(200deg);opacity:0}}"
       "@keyframes halo{0%{transform:scale(.3);opacity:0}30%{opacity:1}100%{transform:scale(1.5);opacity:0}}"
       "@keyframes late{0%{opacity:0}100%{opacity:.26}}@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-2px)}}")


def at_(name, dur, delay, tm="ease-out", origin=None, more=""):
    o = f"transform-origin:{origin};transform-box:view-box;" if origin else ""
    return f'style="{o}animation:{name} {dur}s {tm} {delay}s 1 both{more}"'


def scene():
    p = "ef"
    gx, gy = 132 + LAND[0] * 168, LAND[1] * 168
    tx, ty = 132 + TOPF[0] * 168, TOPF[1] * 168
    d = ("<defs>" + lg(p + "spot", [(0, ("#fff4d0", .0)), (.25, ("#fff4d0", .28)), (1, ("#ffd27a", .5))])
         + lg(p + "ray", [(0, ("#fff6d6", .95)), (.4, ("#ffc23a", .45)), (1, ("#ffc23a", 0))], 0, 1, 0, 0)
         + rg(p + "fl", [(0, "#ffffff", 1), (.25, "#fff1c0", .9), (.6, "#ffc23a", .35), (1, "#ffc23a", 0)])
         + rg(p + "dust", [(0, "#cdbfa8", .55), (1, "#cdbfa8", 0)])
         + blur(p + "b3", 3) + blur(p + "b1", 1) + "</defs>" + style(EKF))
    # acte 1 : un projecteur cherche le point d'impact, la cible se verrouille
    g = (f'<g {at_("z", .8, 3.2)}><path d="M{f(gx - 10)} -10L{f(gx + 10)} -10L{f(gx + 46)} {f(gy + 4)}L{f(gx - 46)} {f(gy + 4)}Z" fill="url(#{p}spot)" '
          f'filter="url(#{p}b3)" {at_("a", .6, .1)}/></g>')
    oc = poly([(gx + 34 * math.cos(math.radians(a)), gy + 9 * math.sin(math.radians(a))) for a in range(22, 382, 45)])
    g += (f'<g {at_("z", .2, 1.05)}><g {at_("reti", .9, .1, origin=f"{f(gx)}px {f(gy)}px")}>' + path(oc, "none", GOLD, 1.4, 'stroke-dasharray="10 6"')
          + path(f"M{f(gx - 44)} {f(gy)}h8M{f(gx + 36)} {f(gy)}h8", stroke="#fff3c4", w=1.2) + "</g></g>")
    for i, x in enumerate((gx - 18, gx + 4, gx + 22, gx - 6)):  # traits de vitesse pendant la chute
        g += f'<g {at_("fall", .45, .45 + i * .08, "linear")}>' + path(f"M{f(x)} {f(gy - 120)}v{40 + i * 8}", stroke="#fff3c4", w=1, extra='opacity=".7"') + "</g>"
    # acte 2 : impact (onde, poussière, étincelles), puis ouverture : rayons, éclair, éclats d'or, halo autour de la jante
    T = 1.05
    g += f'<ellipse cx="{f(gx)}" cy="{f(gy)}" rx="40" ry="10" fill="none" stroke="#fff1c0" stroke-width="2.4" {at_("ring", .6, T, origin=f"{f(gx)}px {f(gy)}px")}/>'
    g += f'<ellipse cx="{f(gx)}" cy="{f(gy)}" rx="30" ry="7" fill="none" stroke="{GOLD}" stroke-width="1.2" {at_("ring", .8, T + .08, origin=f"{f(gx)}px {f(gy)}px")}/>'
    for i, (dx, s) in enumerate(((-52, 16), (-34, 12), (36, 13), (56, 17), (-14, 10), (18, 9))):
        g += f'<ellipse cx="{f(gx + dx * .3)}" cy="{f(gy - 2)}" rx="{s}" ry="{f(s * .5)}" fill="url(#{p}dust)" style="--x:{dx}px;transform-box:fill-box;transform-origin:center;animation:puff {.9 + i * .1}s ease-out {T}s 1 both"/>'
    for i, (dx, dy) in enumerate(((-60, -30), (-40, -52), (48, -44), (66, -22), (-22, -60), (26, -58), (-72, -8), (76, -6))):
        g += f'<g style="--x:{dx}px;--y:{dy}px;animation:spk .55s cubic-bezier(.2,.7,.4,1) {T + i * .02}s 1 both">' + path(f"M{f(gx)} {f(gy - 4)}l{f(dx * .06)} {f(dy * .06)}", stroke="#fff6d6", w=1.4) + "</g>"
    O = 1.65
    rays = ""
    for i in range(14):
        a = -90 + (i - 6.5) * 13 + (3 if i % 2 else -3)
        L = 150 if i % 3 else 210
        w = 7 if i % 2 else 12
        rays += f'<path d="M{f(tx - 2)} {f(ty)}L{f(tx - w)} {f(ty - L)}L{f(tx + w)} {f(ty - L)}L{f(tx + 2)} {f(ty)}Z" fill="url(#{p}ray)" transform="rotate({f(a + 90)} {f(tx)} {f(ty)})"/>'
    g += f'<g {at_("z", .9, 3.4)}><g {at_("rays", 1.8, O, "cubic-bezier(.2,.8,.3,1)", f"{f(tx)}px {f(ty)}px")}>{rays}</g></g>'
    g += f'<circle cx="{f(tx)}" cy="{f(ty)}" r="46" fill="url(#{p}fl)" {at_("flare", 1.1, O - .05, origin=f"{f(tx)}px {f(ty)}px")}/>'
    for i, (dx, s, dl) in enumerate(((-40, 3.4, 0), (-18, 2.6, .15), (8, 3.8, .05), (30, 2.8, .25), (52, 3.2, .1), (-58, 2.4, .35), (20, 2.2, .45), (-6, 3, .55))):
        sh = path(f"M{f(tx)} {f(ty - s)}L{f(tx + s * .6)} {f(ty)}L{f(tx)} {f(ty + s)}L{f(tx - s * .6)} {f(ty)}Z", "#ffe08a" if i % 2 else "#fff6d6", "#8a5a08", .3)
        g += f'<g style="--x:{dx}px;transform-box:fill-box;transform-origin:center;animation:up {1.7 + (i % 3) * .3}s cubic-bezier(.2,.6,.4,1) {O + .1 + dl}s 1 both">{sh}</g>'
    hy = ty - 64
    g += f'<ellipse cx="{f(tx)}" cy="{f(hy)}" rx="40" ry="11" fill="none" stroke="#fff1c0" stroke-width="1.6" filter="url(#{p}b1)" {at_("halo", 1.2, 2.35, origin=f"{f(tx)}px {f(hy)}px")}/>'
    # acte 3 : tout s'efface ; il reste un petit octogone doré en haut à droite (opacité 0,26)
    em = poly([(282 + 8 * math.cos(math.radians(a)), 16 + 8 * math.sin(math.radians(a))) for a in range(22, 382, 45)])
    g += f'<g {at_("late", 1, 4.4)}><g style="animation:bob 4s ease-in-out 5.4s infinite">' + path(em, "none", GOLD, 1.2) + spark(282, 16, 3.4, "#fff3c4") + "</g></g>"
    return d + g


def pfx_css3d():
    sel = ".pfx-rl-ouverture::after"
    return (f'.pfx-rl-ouverture::before{{background:{svg(scene(), "0 0 300 300")} center top/100% 100% no-repeat;animation:none;top:0;bottom:auto;left:auto;right:0;width:min(100%,380px);height:auto;aspect-ratio:1}}'
            f'{sel}{{display:block;left:auto;right:0;top:0;bottom:auto;width:min(56%,213px);height:auto;aspect-ratio:1;background:url({IMG}ouverture.webp) 0 0/3200% 100% no-repeat;'
            f'filter:drop-shadow(0 0 8px #ffb00055);animation:rlopen 2.4s steps(32,jump-none) .3s 1 both,rlgone .7s ease-in 3.6s 1 forwards}}'
            '@keyframes rlopen{from{background-position:0 0}to{background-position:100% 0}}@keyframes rlgone{to{opacity:0}}'
            '.pzfx .pfx-rl-ouverture::after{display:none}'
            '@media (prefers-reduced-motion:reduce){.pfx-rl-ouverture::after{display:none}}')


# ── Curseur et traînée ────────────────────────────────────────────────────────────────────────────────────
def cursor_():
    """Flèche d'acier chanfreinée (pointe en 2,2) + petite caisse 3D Marché noir rendue par Blender en bas à droite."""
    png = base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "blender", "rl_cursor.png"), "rb").read()).decode()
    arrow = "M2 2L2 21L6.6 17L9.6 23.4L12.6 22L9.8 15.8L16 15.4Z"
    g = path(arrow, "#2a2f39", "#06070a", 1.1) + path("M2 2L2 21L6.6 17L7.4 13Z", "#c9d0dc") + path("M2 2L7.4 13L16 15.4Z", "#8a93a4")
    g += path("M2.9 4V18.6", stroke="#fff", w=.7) + path("M4 4.3L13.6 14.2", stroke=MAG, w=.6)
    return f'<g stroke="none">{g}</g><image href="data:image/png;base64,{png}" x="11" y="11" width="17" height="17"/>'


def trail_sprites():
    """Étincelles de meuleuse orientées dans le sens de la souris : noyau blanc, queue de la couleur de rareté."""
    out = []
    for col in (GOLD, RED, MAG, "#fff1c0"):
        g = (f'<defs><linearGradient id="t" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{col}" stop-opacity="0"/>'
             f'<stop offset=".7" stop-color="{col}" stop-opacity=".8"/><stop offset="1" stop-color="#fff"/></linearGradient></defs>'
             f'<path d="M-11 0L8 -1.4L11 0L8 1.4Z" fill="url(#t)"/><circle cx="8.6" cy="0" r="1.5" fill="#fff"/>'
             f'<path d="M-4 2.6L3 1.6" stroke="{col}" stroke-width=".6" opacity=".7"/>')
        out.append(sprite(g))
    return out


def build():
    trace_l = side_trace("#ff4fd8", [(10, 0), (10, 30), (5, 40), (5, 92), (12, 102), (12, 150), (8, 160), (8, 200)], 200, "tl")
    trace_r = side_trace(GOLD, [(10, 0), (10, 22), (15, 30), (15, 70), (9, 78), (9, 130)], 130, "tr")
    css = [
        CSSKF,
        frame_css3d("rl-import", "r", frame_import(), "#ff334688"),
        frame_css3d("rl-exotique", "g", frame_exotique(), "#ffc23a88"),
        frame_css3d("rl-marche-noir", "m", frame_marche_noir(), "#ff2bd099"),
        pframe_css3d(((trace_l, "0 0 20 200"), (trace_r, "0 0 20 130"), 20, 200, 70), (*bottom_accent(), 70, 60)),
        pfx_css3d(),
        pcard_css(),
        banner_css("rl-arene", banner()),       # ancien bandeau : gardé pour ceux qui l'ont acheté
        name_css("rl-exotique", "#ffe7a3", "0 1px 0 #3a2600,0 0 3px #ffd36e,0 0 10px #ffb000,0 0 22px #ff9d0077", "0%,100%{opacity:1}48%{opacity:1}50%{opacity:.82}53%{opacity:1}"),
    ]
    return {
        "css": "\n".join(css),
        "curs": {"rl-caisse": [cursor_(), 2, 2]},
        "trails": {"rl-etincelles": {"sprites": trail_sprites(), "size": [9, 16], "vx": [-.2, .2], "vy": [-.2, .2], "life": [260, 480],
                                     "orient": True, "seq": True, "shrink": .2}},
        "labels": {"frame": [["rl-import", "Caisse Import"], ["rl-exotique", "Caisse Exotique"], ["rl-marche-noir", "Caisse Marché noir"]],
                   "pframe": [["rl-drop", "Vitrine des trois caisses"]], "effect": [["rl-ouverture", "Ouverture de caisse"]],
                   "pcard": [["rl-arene", "Arène de nuit"]], "banner": [["rl-arene", "Arène de nuit"]], "name": [["rl-exotique", "Or exotique"]],
                   "cur": [["rl-caisse", "Caisse"]], "trail": [["rl-etincelles", "Étincelles de meuleuse"]]},
        "packs": {"rl-drop": ["RL DROP", "Vraies caisses 3D : Import, Exotique et Marché noir, ouverture spectaculaire."]},
        "hero": {"rldrop": ["bn-rl-arene", "Nouveau"]},
        "en": {"Caisse Import": "Import crate", "Caisse Exotique": "Exotic crate", "Caisse Marché noir": "Black Market crate",
               "Vitrine des trois caisses": "Three-crate showcase", "Ouverture de caisse": "Crate opening", "Arène de nuit": "Night arena",
               "Or exotique": "Exotic gold", "Caisse": "Crate", "Étincelles de meuleuse": "Grinder sparks", "Nouveau": "New",
               "Vraies caisses 3D : Import, Exotique et Marché noir, ouverture spectaculaire.": "Real 3D crates: Import, Exotic and Black Market, with a spectacular opening."},
    }


if __name__ == "__main__":
    write("rl-drop", "pack_rl_drop.py", build())
