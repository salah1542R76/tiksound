"""Pack « Feuillage d'automne » (v3) : couronne d'érables, voûte de feuillage et lanterne, coup de vent doré, forêt au couchant.

Créations originales (dessins faits pour TikWave). Lancer : .venv/Scripts/python.exe tools/pack_autumn_leaves.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_a import (G, P, REDUCE, acorn_defs, anim, banner_css, berries, berry_defs, branch, canopy, crm, f, frame_css,  # noqa: E402
                     leaf_defs, lg, name_css, pfx_css, pframe_css, pol, raw, rg, sparkle, svg, use, write)

PALS = ("rouge", "ambre", "or", "pourpre")
FLUTTER = ("@keyframes flut{0%,100%{transform:rotate(-14deg) scaleX(1)}50%{transform:rotate(16deg) scaleX(.45)}}"
           "@keyframes lsw{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(6deg)}}")


def st(css):
    return f"<style>{css}</style>"


def L(p, k, pal, x, y, s, r, extra=""):
    return use(f"{p}{k}_{pal}", x, y, s, r, extra=extra)


# ── Décoration d'avatar : branche torse d'érable sur le haut droit, petit bouquet en bas à gauche, une feuille qui tombe
def frame():
    R = random.Random(7)
    d = leaf_defs("f", ("m", "o"), PALS + ("brun",)) + acorn_defs("f") + berry_defs("f")
    css = (FLUTTER + "@keyframes drop{0%{transform:translate(0,0);opacity:0}10%{opacity:1}75%{opacity:1}100%{transform:translate(16px,74px);opacity:0}}"
           "@keyframes sway{0%,100%{transform:rotate(-1.6deg)}50%{transform:rotate(1.6deg)}}")
    arc = [pol(a, 57 + R.uniform(-2.5, 2.5), 50, 50) for a in range(-44, 92, 12)]
    br = branch(crm(arc, False), 3.6)
    br += branch(crm([pol(4, 57, 50, 50), pol(-2, 66, 50, 50), pol(6, 74, 50, 50)], False), 1.6, tex=False)
    br += branch(crm([pol(52, 57, 50, 50), pol(60, 67, 50, 50), pol(54, 73, 50, 50)], False), 1.4, tex=False)
    back = "".join(L("f", "m" if i % 3 else "o", PALS[i % 4], *pol(a, 61 + R.uniform(-3, 4), 50, 50), R.uniform(9, 12), a + R.uniform(-40, 40))
                   for i, a in enumerate(range(-40, 90, 11)))
    mid = ""
    for i, a in enumerate(range(-46, 92, 13)):
        x, y = pol(a + R.uniform(-4, 4), 63 + R.uniform(-2, 6), 50, 50)
        mid += L("f", "m", ("rouge", "ambre", "or", "rouge", "pourpre")[i % 5], x, y, R.uniform(11, 15), a + R.uniform(-35, 35))
    front = (G(L("f", "m", "rouge", 0, 0, 19, 0), *pol(-14, 66, 50, 50), 1, -18, style=anim("lsw", 4.6, 0, origin="0 12px"))
             + G(L("f", "m", "ambre", 0, 0, 21, 0), *pol(30, 68, 50, 50), 1, 30, style=anim("lsw", 5.2, -1.4, origin="0 12px"))
             + L("f", "m", "or", *pol(72, 66, 50, 50), 15, 80) + L("f", "o", "ambre", *pol(-40, 64, 50, 50), 13, -60))
    acorns = G(use("facorn", -3.2, 0, 5.4, 14) + use("facorn", 4, 1.5, 5, -18), *pol(2, 74, 50, 50))
    ber = G(berries("f", [(-4, 6, 2.5), (2, 8, 2.8), (6, 4, 2.3), (-1, 11, 2.2)]), *pol(56, 72, 50, 50))
    bl = (branch(crm([pol(196, 56, 50, 50), pol(214, 58, 50, 50), pol(236, 56, 50, 50)], False), 2.4)
          + L("f", "o", "brun", *pol(200, 62, 50, 50), 12, 170) + L("f", "m", "or", *pol(236, 62, 50, 50), 12, 250)
          + L("f", "m", "rouge", *pol(218, 64, 50, 50), 15, 205) + use("facorn", *pol(226, 58, 50, 50), 4.6, 40))
    fall = G(G(G(L("f", "m", "ambre", 0, 0, 9, 0), style=anim("flut", 1.3, 0, box=True, origin="center")),
               style=anim("drop", 5.5, 0, timing="linear")), *pol(96, 62, 50, 50))
    glints = sparkle(82, -2, 3.2, "#fff6d0", 0, 2.6) + sparkle(112, 34, 2.4, "#ffe9a8", 1.1, 3) + sparkle(-4, 92, 2.2, "#fff2c0", 1.8, 2.8)
    top = G(f'<g style="filter:brightness(.55)">{back}</g>' + br + mid + acorns + ber + front, style=anim("sway", 6, 0, origin="50px 50px"))
    return st(css) + f"<defs>{d}</defs>" + top + bl + fall + glints


# ── Cadre de profil : voûte de feuillage dense en haut (branche, champignons, lanterne), liane à droite, tas de feuilles en bas à droite
W, H = 440, 96


def top_piece():
    R = random.Random(11)
    d = (leaf_defs("t", ("m", "o"), PALS + ("brun",)) + acorn_defs("t") + berry_defs("t")
         + rg("tglow", [(0, "#ffd88a", .85), (.35, "#ffb04a", .35), (1, "#ff8a2a", 0)])
         + rg("tglass", [(0, "#fff6d0"), (.45, "#ffc45a"), (1, "#c8641a")], .5, .55, .6)
         + lg("tfun", [(0, "#fbe4b8"), (.5, "#d9a060"), (1, "#7a4418")]))
    css = (FLUTTER + "@keyframes swing{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(5deg)}}"
           "@keyframes flame{0%,100%{transform:scale(1,1);opacity:1}40%{transform:scale(.86,1.12);opacity:.85}70%{transform:scale(1.08,.92)}}"
           "@keyframes halo{0%,100%{opacity:.75}50%{opacity:1}}")
    bpts = [(-12, 16), (50, 25), (110, 14), (170, 23), (230, 13), (290, 21), (350, 13), (410, 22), (452, 15)]
    by = lambda x: next(y0 + (y1 - y0) * (x - x0) / (x1 - x0) for (x0, y0), (x1, y1) in zip(bpts, bpts[1:]) if x0 <= x <= x1)
    depth = lambda x: 30 + 30 * (max(0, 1 - x / 120) + max(0, (x - 330) / 110)) ** 1.2   # plus profond dans les coins
    back = ""
    for i in range(36):
        x = -10 + i * 13 + R.uniform(-4, 4)
        back += L("t", "mo"[i % 2], PALS[(i * 7) % 4], x, R.uniform(-4, 18), R.uniform(10, 15), R.uniform(-70, 70) + (180 if i % 2 else 0))
    mid = ""
    for i in range(40):
        x = -6 + i * 11.4 + R.uniform(-4, 4)
        y = by(min(450, max(-12, x))) + R.uniform(-6, depth(x) - 22)
        mid += L("t", "m" if i % 4 else "o", ("rouge", "ambre", "or", "rouge", "pourpre", "ambre")[i % 6], x, y, R.uniform(12, 18), 180 + R.uniform(-65, 65))
    br = branch(crm(bpts, False), 5.2)
    br += branch(crm([(48, 24), (36, 40), (20, 52), (8, 64)], False), 2.2, tex=False)
    br += branch(crm([(352, 14), (372, 30), (396, 44), (420, 58)], False), 2.2, tex=False)
    hang = ""
    for x, y, s, r, pal in ((6, 70, 17, 200, "rouge"), (24, 58, 15, 160, "or"), (-2, 50, 14, 230, "ambre"), (40, 44, 13, 190, "pourpre"),
                            (418, 64, 17, 170, "ambre"), (432, 50, 15, 200, "rouge"), (398, 52, 14, 150, "or"), (440, 76, 13, 185, "pourpre"),
                            (120, 36, 15, 175, "or"), (236, 32, 16, 190, "rouge"), (262, 30, 13, 160, "ambre"), (186, 36, 14, 200, "ambre")):
        hang += G(L("t", "m", pal, 0, 0, s, 0), x, y, 1, r, style=anim("lsw", 4 + (x % 5) * .5, -(x % 3), origin="0 -10px"))
    fungi = ""
    for dx, dy, rx, ry in ((0, 0, 13, 6), (-9, 9, 10, 5), (7, 15, 8, 4)):
        fungi += (f'<path d="M{P(-rx + dx, dy)}Q{P(dx, dy - ry * 1.8)} {P(rx + dx, dy)}Q{P(dx, dy + ry * .7)} {P(-rx + dx, dy)}Z" fill="url(#tfun)" stroke="#5a2e10" stroke-width=".9"/>'
                  f'<path d="M{P(-rx * .7 + dx, dy - ry * .3)}Q{P(dx, dy - ry * 1.3)} {P(rx * .7 + dx, dy - ry * .3)}" fill="none" stroke="#fff3d8" stroke-width="1" opacity=".7"/>'
                  f'<path d="M{P(-rx * .8 + dx, dy + 1)}Q{P(dx, dy + ry * .3)} {P(rx * .8 + dx, dy + 1)}" fill="none" stroke="#8a4a1e" stroke-width=".7" opacity=".7"/>')
    fungi = G(fungi, 150, 26)
    lantern = (f'<circle cx="0" cy="40" r="34" fill="url(#tglow)" style="{anim("halo", 2.6)}"/>'
               '<path d="M0 0V24" stroke="#2c1608" stroke-width="1.1"/><circle cy="24.5" r="1.8" fill="none" stroke="#3a2412" stroke-width="1"/>'
               '<path d="M-6 30L-4 26H4L6 30Z" fill="#3a2412" stroke="#1e1006" stroke-width=".6"/>'
               '<path d="M-7 30H7L6 50H-6Z" fill="url(#tglass)" stroke="#2a160a" stroke-width="1"/>'
               f'<path d="M0 46C-2.6 43-1.6 39.5 0 36.5C1.6 39.5 2.6 43 0 46Z" fill="#fff8e0" style="{anim("flame", 1.4, 0, origin="0 46px")}"/>'
               '<path d="M-7 30L-6 50M7 30L6 50M0 30V50" stroke="#2a160a" stroke-width=".9"/><path d="M-8 50H8L6 53H-6Z" fill="#3a2412" stroke="#1e1006" stroke-width=".6"/>'
               '<path d="M-5 32L-4.4 47" stroke="#fff" stroke-width="1" opacity=".55"/>')
    lantern = G(f'<g style="{anim("swing", 4.4, 0, origin="0 0")}">{lantern}</g>', 312, by(312) + 1)
    acorns = G(use("tacorn", 0, 0, 5.2, 12) + use("tacorn", 8, 2, 4.8, -16), 212, 30)
    ber = G(berries("t", [(-4, 6, 2.6), (2, 9, 3), (7, 5, 2.4), (-1, 13, 2.3)]), 74, 26) + G(berries("t", [(-3, 7, 2.6), (3, 10, 2.8), (8, 6, 2.2)]), 384, 22)
    glints = "".join(sparkle(x, y, s, "#fff3c8", d_, 2.8) for x, y, s, d_ in ((60, 10, 3, 0), (196, 8, 2.6, 1.2), (278, 14, 2.4, .6), (404, 8, 3, 1.8)))
    inner = (st(css) + f"<defs>{d}</defs>" + f'<g style="filter:brightness(.5) saturate(.9)">{back}</g>' + br + fungi + mid + lantern + acorns + ber + hang + glints)
    return inner


def side_twig():
    d = leaf_defs("s", ("m", "e"), ("rouge", "ambre", "or"), True)
    pts = [(40, 0), (31, 24), (35, 52), (26, 84), (29, 112), (21, 138)]
    tw = "".join(branch(crm(pts[i:i + 3], False), w, tex=False) for i, w in ((0, 2.6), (2, 1.8), (3, 1.2)))
    leaves = L("s", "e", "or", 33, 30, 9, 220) + L("s", "m", "ambre", 30, 70, 10, 140) + L("s", "e", "rouge", 27, 106, 8, 210)
    dangle = G('<path d="M0 0Q-1 9 1 16" fill="none" stroke="#c89a6a" stroke-width=".5" opacity=".8"/>' + L("s", "m", "rouge", 1, 26, 10, 180),
               21, 138, style=anim("lsw", 3.6, 0, origin="0 0"))
    return st(FLUTTER) + f"<defs>{d}</defs>" + tw + leaves + dangle


def bottom_piece():
    d = leaf_defs("b", ("m", "o"), ("rouge", "ambre", "or", "brun"), True) + acorn_defs("b") + lg("bcap", [(0, "#e8a464"), (.5, "#a8521e"), (1, "#5a2410")]) + lg("bstem", [(0, "#fff4e0"), (1, "#c8a47a")], 0, 0, 1, 0)

    def shroom(x, y, s, r=0):
        g = ('<path d="M-3 0C-3.4-7-2.4-12-1.8-14H1.8C2.4-12 3.4-7 3 0Z" fill="url(#bstem)" stroke="#7a5a3a" stroke-width=".6"/>'
             '<path d="M-10-12C-10-22 10-22 10-12C6-10.6-6-10.6-10-12Z" fill="url(#bcap)" stroke="#4a1e0a" stroke-width=".8"/>'
             '<path d="M-6.5-17Q-2-21 3-19.6" fill="none" stroke="#ffe0b0" stroke-width="1.2" stroke-linecap="round" opacity=".7"/>'
             '<path d="M-9-11.8Q0-10 9-11.8" fill="none" stroke="#f4dcb8" stroke-width=".8" opacity=".8"/>')
        return G(g, x, y, s, r)
    pile = (L("b", "o", "brun", 30, 52, 13, -70) + L("b", "m", "or", 58, 54, 12, 60) + L("b", "m", "rouge", 82, 50, 14, 100)
            + L("b", "m", "ambre", 46, 58, 13, -20) + L("b", "o", "ambre", 96, 58, 11, 80))
    return (f"<defs>{d}</defs>" + f'<ellipse cx="66" cy="60" rx="44" ry="5" fill="#000" opacity=".35"/>' + pile
            + shroom(64, 52, 1.25, -4) + shroom(80, 55, .8, 8) + use("bacorn", 40, 50, 4.6, 70) + sparkle(96, 26, 2.4, "#fff3c8", .4))


# ── Effet de profil : rayon doré, bourrasque de feuilles qui tourbillonnent, puis calme (petite branche en haut à droite)
def scene():
    R = random.Random(5)
    d = (leaf_defs("e", ("m", "o", "e"), PALS)
         + lg("ebeam", [(0, "#fff2c0", .55), (.6, "#ffcf6a", .16), (1, "#ffb040", 0)], 1, 0, 0, 1)
         + rg("ehaze", [(0, "#ffd27a", .55), (.5, "#ff9a3a", .18), (1, "#ff7a2a", 0)])
         + rg("emote", [(0, "#fff8dc"), (1, "#ffd27a", 0)]))
    css = (FLUTTER
           + "@keyframes beams{0%{opacity:0}18%{opacity:1}60%{opacity:.85}92%,100%{opacity:0}}"
           + "@keyframes shim{0%,100%{opacity:.6}50%{opacity:1}}"
           + "@keyframes flash{0%{transform:scale(.2);opacity:0}25%{opacity:1}100%{transform:scale(1.6);opacity:0}}"
           + "@keyframes gust{0%{transform:translate(var(--a));opacity:0}6%{opacity:1}20%{transform:translate(var(--b))}38%{transform:translate(var(--c))}"
           + "56%{transform:translate(var(--d))}74%{transform:translate(var(--e))}88%{opacity:1}100%{transform:translate(var(--g));opacity:0}}"
           + "@keyframes mote{0%{transform:translate(0,0);opacity:0}20%{opacity:1}80%{opacity:.8}100%{transform:translate(-30px,40px);opacity:0}}"
           + "@keyframes corner{from{opacity:0}to{opacity:.28}}"
           + ".u0,.u1,.u2{transform-box:fill-box;transform-origin:center;animation:flut .7s ease-in-out infinite}.u1{animation-duration:.95s;animation-delay:-.4s}"
           + ".u2{animation-duration:1.2s;animation-delay:-.8s}")
    g = st(css) + f"<defs>{d}</defs>"
    g += f'<circle cx="300" cy="40" r="260" fill="url(#ehaze)" style="{anim("beams", 4.8, 0, "1", "ease-out", more=" both")}"/>'
    beams = ""
    for i, (a, w, o) in enumerate(((208, 9, 1), (222, 6, .7), (236, 11, .9), (252, 5, .6), (264, 8, .8))):
        p1, p2 = pol(a - w / 2, 520, 330, -30), pol(a + w / 2, 520, 330, -30)
        beams += f'<path d="M330 -30L{P(*p1)}L{P(*p2)}Z" fill="url(#ebeam)" opacity="{o}" style="{anim("shim", 1.6 + i * .3, -i * .4)}"/>'
    g += f'<g style="{anim("beams", 4.8, .1, "1", "ease-out", more=" both")}">{beams}</g>'
    g += f'<circle cx="300" cy="20" r="90" fill="url(#ehaze)" style="{anim("flash", 1.4, .9, "1", "ease-out", origin="300px 20px", more=" both")}"/>'
    motes = ""
    for i in range(16):
        x, y = R.uniform(150, 300), R.uniform(60, 230)
        motes += (f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(R.uniform(1, 2.4))}" fill="url(#emote)" '
                  f'style="{anim("mote", R.uniform(2.4, 3.4), R.uniform(.3, 1.6), "1", "ease-in-out", more=" both")}"/>')
    g += motes
    leaves = ""
    for i in range(34):
        cx, cy, r = 175 + R.uniform(-25, 25), 150 + R.uniform(-30, 25), R.uniform(45, 95)
        y0 = cy + R.uniform(-70, 40)
        a0 = R.uniform(-20, 20)
        way = [(340 + R.uniform(0, 40), y0)] + [pol(90 + a0 - k * 62, r * (1 - k * .05), cx, cy) for k in (1, 2, 3, 4)]
        way.append((R.uniform(-60, 40), 330 + R.uniform(0, 40)) if i % 3 else (R.uniform(-80, -40), R.uniform(140, 240)))
        vars_ = ";".join(f"--{n}:{x:.0f}px,{y:.0f}px" for n, (x, y) in zip("abcdeg", way))
        dur, dl = R.uniform(2.5, 3.2), .5 + i * .035 + R.uniform(0, .4)
        k = "meo"[i % 3] if i % 5 else "o"
        s = R.uniform(7, 14) * (1.25 if i % 7 == 0 else 1)
        inner = G(L("e", k, PALS[i % 4], 0, 0, s, 0), extra=f'class="u{i % 3}"')
        blur = ";filter:blur(1.2px)" if i % 6 == 0 else ""
        leaves += f'<g style="{vars_};animation:gust {dur:.1f}s ease-in-out {dl:.2f}s both{blur}">{inner}</g>'
    g += leaves
    corner = (branch(crm([(300, 84), (280, 92), (262, 104), (248, 112)], False), 2, tex=False)
              + L("e", "m", "or", 266, 112, 11, 200) + L("e", "m", "rouge", 282, 104, 13, 160) + L("e", "e", "ambre", 252, 120, 8, 210))
    g += f'<g style="{anim("corner", 1, 4.2, "1", "ease-out", more=" both")}"><g style="{anim("lsw", 5, 0, origin="300px 84px")}">{corner}</g></g>'
    return g


# ── Bandeau : forêt d'automne au couchant, brume, sentier vers le soleil
def banner():
    R = random.Random(3)
    d = (leaf_defs("n", ("m",), ("rouge", "ambre", "or"))
         + lg("nsky", [(0, "#2a1640"), (.32, "#7a2a44"), (.6, "#d4562a"), (.82, "#f8a040"), (1, "#ffd98a")])
         + rg("nsun", [(0, "#fffbe6", 1), (.12, "#fff0b0", 1), (.3, "#ffc860", .55), (1, "#ff8a3a", 0)])
         + lg("nmist", [(0, "#ffd9a0", 0), (.5, "#ffe2b8", .55), (1, "#ffd9a0", 0)], 0, 0, 1, 0)
         + lg("npath", [(0, "#ffe0a0"), (.4, "#e89a52"), (1, "#7a3a1a")])
         + lg("nground", [(0, "#5a1e14"), (1, "#1e0a08")])
         + lg("ntrunk", [(0, "#140806"), (.7, "#2e140c"), (1, "#7a3a1a")], 0, 0, 1, 0)
         + lg("ntrunkr", [(0, "#7a3a1a"), (.3, "#2e140c"), (1, "#140806")], 0, 0, 1, 0)
         + rg("nmote", [(0, "#fff8dc"), (1, "#ffd27a", 0)]))
    css = ("@keyframes drift{0%,100%{transform:translateX(-18px)}50%{transform:translateX(18px)}}"
           "@keyframes pulse{0%,100%{opacity:.85}50%{opacity:1}}@keyframes spin2{to{transform:rotate(1turn)}}"
           "@keyframes fl{0%{transform:translate(0,-20px) rotate(0);opacity:0}10%{opacity:1}90%{opacity:1}100%{transform:translate(60px,250px) rotate(380deg);opacity:0}}"
           "@keyframes mote{0%,100%{opacity:.1}50%{opacity:1}}")
    g = st(css) + f"<defs>{d}</defs>" + '<rect width="800" height="240" fill="url(#nsky)"/>'
    rays = "".join(f'<path d="M400 150L{P(*pol(a - 3, 620, 400, 150))}L{P(*pol(a + 3, 620, 400, 150))}Z" fill="#ffe8b0" opacity=".1"/>' for a in range(0, 360, 24))
    g += f'<g style="transform-origin:400px 150px;{anim("spin2", 200, 0, timing="linear")}">{rays}</g>'
    g += f'<circle cx="400" cy="150" r="230" fill="url(#nsun)" style="{anim("pulse", 6)}"/><circle cx="400" cy="150" r="26" fill="#fffbe8"/>'
    # lointain : crête violette avec cimes
    far = "M0 150" + "".join(f"Q{P(x - 25, 140 + R.uniform(-10, 6))} {P(x, 146 + R.uniform(-8, 6))}" for x in range(50, 851, 50)) + "V240H0Z"
    g += f'<path d="{far}" fill="#7a3a58" opacity=".7"/>'
    g += canopy(400, 150, 420, 12, ("#6a2e4e", "#7e3a56", "#8e4a5e", "#b06a6a"), 26, 2, .3, .55)
    g += f'<rect x="-40" y="140" width="880" height="34" fill="url(#nmist)" style="{anim("drift", 18)}"/>'
    # plan moyen : rangée d'arbres roux éclairés par le soleil
    for cx, lx in ((170, 1), (630, -1)):
        g += canopy(cx, 176, 200, 22, ("#5e1a1c", "#9a2e1e", "#d0582a", "#ffb060"), 54, cx, .3, .5, light=(lx, -1))
    g += f'<rect x="-60" y="176" width="920" height="26" fill="url(#nmist)" opacity=".8" style="{anim("drift", 14, -5)}"/>'
    # sol et sentier lumineux vers le soleil
    g += '<path d="M0 196Q200 186 400 192T800 194V240H0Z" fill="url(#nground)"/>'
    g += '<path d="M386 192Q392 191 412 192Q440 206 520 240H290Q350 208 386 192Z" fill="url(#npath)" opacity=".95"/>'
    g += '<path d="M392 193Q398 192 408 193Q426 206 470 240H350Q380 210 392 193Z" fill="#fff0c0" opacity=".35"/>'
    for i in range(26):
        x = R.uniform(300, 520)
        y = R.uniform(198, 238)
        if abs(x - 400) < (y - 190) * 2.2:
            g += use(f"nm_{('rouge', 'ambre', 'or')[i % 3]}", x, y, 2 + (y - 190) * .09, R.uniform(0, 360), sy=(1 + (y - 190) * .09) * .55)
    # proche : grands troncs qui encadrent, houppiers en haut des coins
    g += '<path d="M60 240C70 170 72 90 64 0H118C112 90 112 170 126 240Z" fill="url(#ntrunk)"/>'
    g += '<path d="M118 0C112 90 112 170 126 240" fill="none" stroke="#ff9a4a" stroke-width="2" opacity=".55"/>'
    g += '<path d="M744 240C730 170 728 90 736 0H690C694 90 694 170 678 240Z" fill="url(#ntrunkr)"/>'
    g += '<path d="M690 0C694 90 694 170 678 240" fill="none" stroke="#ff9a4a" stroke-width="2" opacity=".55"/>'
    g += branch("M110 70Q170 56 230 30T300 8", 5, "#140806", "#2e140c", "#ff9a4a") + branch("M694 60Q630 50 580 26T500 6", 5, "#140806", "#2e140c", "#ff9a4a")
    g += canopy(110, 10, 170, 60, ("#4a0e10", "#8a1e18", "#c8401e", "#ffa050"), 34, 9, .16, .32, light=(1, .5))
    g += canopy(690, 8, 170, 56, ("#4a0e10", "#8a1e18", "#c8401e", "#ffa050"), 34, 13, .16, .32, light=(-1, .5))
    for i in range(18):
        x = R.uniform(-10, 300) if i % 2 else R.uniform(500, 810)
        g += use(f"nm_{('rouge', 'ambre', 'or')[i % 3]}", x, R.uniform(30, 74), R.uniform(10, 16), R.uniform(140, 220))
    g += '<path d="M0 240V214Q30 204 60 214T130 222L150 240Z" fill="#140806"/><path d="M800 240V210Q770 202 740 212T670 224L650 240Z" fill="#140806"/>'
    for i in range(8):
        x, y = R.uniform(320, 480), R.uniform(110, 190)
        g += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(R.uniform(1.2, 2.4))}" fill="url(#nmote)" style="{anim("mote", R.uniform(2, 4), -R.uniform(0, 3))}"/>'
    for i, (x, k, s, dl) in enumerate(((180, "rouge", 9, 0), (300, "or", 8, 4), (520, "ambre", 9, 2), (640, "rouge", 8, 6), (420, "or", 7, 8))):
        g += G(f'<g style="{anim("fl", 11 + i, -dl, timing="linear")}">{use("nm_" + k, 0, 0, s, 0)}</g>', x, 0)
    return g


def cursor():
    """Feuille d'érable : 3 tons (or → orange → rouge), lumière de bord en haut à gauche, nervures, contour fin brun-rouge, pointe = lobe du haut."""
    from v3kit_a import cur_tip, maple_d
    d = maple_d(3, 1.22, 10.4)
    defs = ('<defs><radialGradient id="aucg" gradientUnits="userSpaceOnUse" cx="0" cy="1" r="13"><stop offset="0" stop-color="#ffe27a"/>'
            '<stop offset=".45" stop-color="#f7861e"/><stop offset=".85" stop-color="#cf2f18"/><stop offset="1" stop-color="#8a1410"/></radialGradient>'
            f'<clipPath id="aucc"><path d="{d}"/></clipPath><linearGradient id="aucl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff6c8" stop-opacity=".55"/>'
            '<stop offset=".45" stop-color="#fff6c8" stop-opacity="0"/></linearGradient></defs>')
    leaf = (f'<path d="M0 1Q.6 6-1.4 11" fill="none" stroke="#4a1606" stroke-width="1.6" stroke-linecap="round"/>'
            f'<path d="{d}" fill="url(#aucg)" stroke="#4a0e06" stroke-width="1" stroke-linejoin="round"/>'
            f'<g clip-path="url(#aucc)"><path d="{d}" fill="url(#aucl)"/>'
            '<path d="M0 12H13V-13H0Z" fill="#5a0a00" opacity=".18"/>'
            '<path d="M0 1V-10.6M0 1L7.6-6.2M0 1L-7.6-6.2M0 1.6L6.4 2.6M0 1.6L-6.4 2.6" fill="none" stroke="#7a1a0a" stroke-width=".7" opacity=".7"/>'
            '<path d="M-.5 1V-10.6M-.5 1L-8-6.6" fill="none" stroke="#fff0c0" stroke-width=".45" opacity=".7"/></g>')
    return defs + f'<g stroke="none" transform="translate(11.5 11.5) rotate(-40)">{leaf}</g>'


def sprite(k, pal):
    return raw(f"<defs>{leaf_defs('p', (k,), (pal,), True)}</defs>" + use(f"p{k}_{pal}", 0, 0, 1, 0), "-1.1 -1.1 2.2 2.4")


def build():
    side = svg(side_twig(), "0 0 44 170")
    bot = svg(bottom_piece(), "0 0 116 66")
    css = [
        frame_css("au-renard", frame(), "#ffb04a55"),
        pframe_css("au-sous-bois", top_piece(), f"0 0 {W} {H}", f"{side} right -2px top 17%/12% auto,{bot} right 6px bottom 6px/27% auto",
                   "#ff9a3a33", "#ffb04a26"),
        pfx_css("au-rayon", scene()),
        banner_css("au-couchant", banner()),
        name_css("au-braise", "#ffc46a", [(3, "#ff7a1a"), (10, "#ff5a14aa"), (22, "#c2281a77")], True),
    ]
    return {
        "css": "\n".join(css),
        "curs": {"au-erable": [cursor(), 5, 4]},
        "trails": {"au-feuilles": {"sprites": [sprite("m", "rouge"), sprite("o", "ambre"), sprite("m", "or")],
                                   "size": [10, 17], "vx": [-.3, .3], "vy": [.1, .45], "life": [800, 1300], "blend": "source-over", "shrink": .15}},
        "labels": {"frame": [["au-renard", "Couronne d'érable"]], "pframe": [["au-sous-bois", "Voûte d'automne"]],
                   "effect": [["au-rayon", "Coup de vent doré"]], "banner": [["au-couchant", "Forêt au couchant"]],
                   "name": [["au-braise", "Braise d'automne"]], "cur": [["au-erable", "Feuille d'érable"]], "trail": [["au-feuilles", "Feuilles qui tombent"]]},
        "packs": {"autumn-leaves": ["Feuillage d'automne", "Érables flamboyants, glands, lanterne et coup de vent doré."]},
        "hero": {"automne": ["bn-au-couchant", "Nouveau"]},
        "en": {"Couronne d'érable": "Maple crown", "Voûte d'automne": "Autumn canopy", "Coup de vent doré": "Golden gust", "Forêt au couchant": "Forest at sunset",
               "Braise d'automne": "Autumn ember", "Feuille d'érable": "Maple leaf", "Feuilles qui tombent": "Falling leaves", "Nouveau": "New",
               "Érables flamboyants, glands, lanterne et coup de vent doré.": "Blazing maples, acorns, a lantern and a golden gust."},
    }


if __name__ == "__main__":
    write("autumn-leaves", "pack_autumn_leaves.py", build())
