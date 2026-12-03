"""Pack « Mare enchantée » (v3, nouveau) : grenouilles, nénuphars, lotus, libellule et lucioles. Écrit packs/frog-pond.js.

Créations originales (dessins faits pour TikWave, inspirés de l'ambiance « étang » sans copier de modèle).
Lancer : .venv/Scripts/python.exe tools/pack_frog_pond.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_a import G, P, anim, banner_css, f, frame_css, lg, name_css, pfx_css, pframe_css, pol, raw, rg, svg, use, write  # noqa: E402

CSS_BASE = ("@keyframes blink{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}"
            "@keyframes croak{0%,60%,100%{transform:scale(1)}70%{transform:scale(1.7,1.5)}80%{transform:scale(1.1)}88%{transform:scale(1.6,1.4)}}"
            "@keyframes fly{0%,100%{opacity:.35;transform:translate(0,0)}50%{opacity:1;transform:translate(3px,-4px)}}"
            "@keyframes buzz{0%,100%{transform:scaleY(1)}50%{transform:scaleY(.35)}}@keyframes sway{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}")


def defs(p):
    """Grenouille assise (base y 0, largeur ~40), nénuphar (rayon 1), lotus (rayon ~1), luciole."""
    d = (lg(p + "fg", [(0, "#c4f27e"), (.45, "#6cc444"), (1, "#2f7a2e")], 0, 0, 0, 1)
         + lg(p + "fb", [(0, "#fbffe0"), (1, "#cfe89a")], 0, 0, 0, 1)
         + rg(p + "fe", [(0, "#ffffff"), (.7, "#f4ffe0"), (1, "#c8dca0")], .4, .35, .7)
         + rg(p + "pg", [(0, "#9ee070"), (.6, "#4aa83e"), (1, "#24642c")], .45, .4, .7)
         + lg(p + "pet", [(0, "#ff7ab0"), (.55, "#ffc4dc"), (1, "#fff6fa")], 0, 0, 0, 1)
         + rg(p + "ff", [(0, "#fffbd0"), (.25, "#eaff7a", .9), (1, "#a8ff4a", 0)]))
    eye = lambda x: (f'<circle cx="{x}" cy="-21" r="6.2" fill="url(#{p}fg)"/>'
                     f'<g style="transform-origin:{x}px -21px;{anim("blink", 5.2, -abs(x) * .1)}"><circle cx="{x}" cy="-21.4" r="4.4" fill="url(#{p}fe)" stroke="#2a5a24" stroke-width=".5"/>'
                     f'<circle cx="{x + (1 if x > 0 else -1) * .3}" cy="-21.2" r="2.7" fill="#14200e"/><circle cx="{x - 1}" cy="-22.6" r="1.1" fill="#fff"/>'
                     f'<circle cx="{x + 1}" cy="-20.2" r=".45" fill="#fff"/></g>')
    frog = ('<ellipse cx="-15" cy="-3.6" rx="7.4" ry="4.6" fill="#4a9a38" stroke="#24502a" stroke-width=".6" transform="rotate(-18 -15 -3.6)"/>'
            '<ellipse cx="15" cy="-3.6" rx="7.4" ry="4.6" fill="#4a9a38" stroke="#24502a" stroke-width=".6" transform="rotate(18 15 -3.6)"/>'
            f'<path d="M-16 0C-20-6-18.4-16-12-20C-6-23.4 6-23.4 12-20C18.4-16 20-6 16 0Z" fill="url(#{p}fg)" stroke="#24502a" stroke-width=".7"/>'
            f'<ellipse cx="0" cy="-5.6" rx="9.4" ry="5.8" fill="url(#{p}fb)"/>'
            f'<g style="transform-origin:0 -9px;{anim("croak", 4.6)}"><ellipse cx="0" cy="-9" rx="4" ry="2.6" fill="#f4ffc8" opacity=".85"/></g>'
            '<path d="M-12-17C-8-20.4 8-20.4 12-17" fill="none" stroke="#e8ffb0" stroke-width="1.1" stroke-linecap="round" opacity=".55"/>'
            + eye(-8.8) + eye(8.8)
            + '<path d="M-6.4-13.4Q0-10.6 6.4-13.4" fill="none" stroke="#1e3e1a" stroke-width=".8" stroke-linecap="round"/>'
            '<path d="M-9 0Q-7-3-4.4 0M4.4 0Q7-3 9 0" fill="#5aa840" stroke="#24502a" stroke-width=".6"/>')
    notch = "M0 0L-.08-1L.2-.98Z"
    veins = "".join(f'<path d="M0 0L{pol(a, .9)[0]:.2f} {pol(a, .9)[1]:.2f}"/>' for a in range(30, 360, 30))
    rim = "L".join(f"{math.sin(math.radians(a)) * (1 + .03 * math.sin(a / 7)):.3f} {-math.cos(math.radians(a)) * (1 + .03 * math.sin(a / 7)):.3f}" for a in range(12, 352, 12))
    pad = (f'<path d="M0 .05L{rim}Z" fill="url(#{p}pg)" stroke="#1e5228" stroke-width=".035" stroke-linejoin="round"/>'
           f'<g stroke="#c8f4a0" stroke-width=".022" opacity=".55">{veins}</g>'
           '<path d="M-.7-.5Q-.4-.84.1-.86" fill="none" stroke="#eaffc8" stroke-width=".05" stroke-linecap="round" opacity=".7"/>'
           '<circle cx=".42" cy=".3" r=".07" fill="#fff" opacity=".8"/><circle cx=".38" cy=".26" r=".025" fill="#fff"/>')
    petal = "M0 0C-.28-.3-.26-.8 0-1.06C.26-.8.28-.3 0 0Z"
    lotus = "".join(f'<path d="{petal}" transform="rotate({a}) scale({s})" fill="url(#{p}pet)" stroke="#c84a84" stroke-width=".02"/>'
                    for a, s in ((-80, .8), (80, .8), (-56, .92), (56, .92), (-30, 1), (30, 1), (-12, .96), (12, .96), (0, 1.02)))
    lotus += '<ellipse cx="0" cy="-.16" rx=".22" ry=".1" fill="#ffd84a"/><path d="M-.16-.2L-.12-.32M0-.22V-.34M.16-.2L.12-.32" stroke="#ffe88a" stroke-width=".03"/>'
    from v3kit_a import unit
    d += f'<g id="{p}frog">{frog}</g>' + unit(p + "pad", pad) + unit(p + "lotus", lotus)
    d += f'<g id="{p}fly"><circle r="5" fill="url(#{p}ff)"/><circle r="1" fill="#fffbe0"/></g>'
    return d


def pad(p, x, y, s, r=0, sq=.42):
    """Nénuphar posé à plat sur l'eau : tourné puis écrasé (perspective)."""
    return f'<use href="#{p}pad" transform="translate({P(x, y)}) scale({f(s)} {f(s * sq)}) rotate({r:.0f})"/>'


def flies(R, p, n, x0, x1, y0, y1, s=(.5, 1)):
    return "".join(G(f'<g style="{anim("fly", R.uniform(2, 4), -R.uniform(0, 4))}"><use href="#{p}fly"/></g>', R.uniform(x0, x1), R.uniform(y0, y1), R.uniform(*s))
                   for _ in range(n))


def dragonfly(x, y, s, r=0):
    wing = lambda a: (f'<g style="transform-origin:0 0;{anim("buzz", .18, -a / 900)}"><ellipse cx="{f(7 * math.cos(math.radians(a)))}" cy="{f(7 * math.sin(math.radians(a)))}" '
                      f'rx="7" ry="1.8" transform="rotate({a} {f(7 * math.cos(math.radians(a)))} {f(7 * math.sin(math.radians(a)))})" fill="#d8f6ff" opacity=".6" stroke="#8ad0e8" stroke-width=".3"/></g>')
    body = ('<path d="M0-3L.9 0L.5 14L0 15L-.5 14L-.9 0Z" fill="#2ab0c8"/><circle cy="-3.6" r="1.8" fill="#1a6a8a"/>'
            '<circle cx="-.7" cy="-4" r=".5" fill="#fff"/><circle cx=".7" cy="-4" r=".5" fill="#fff"/>')
    return G("".join(wing(a) for a in (-20, 20, 160, 200)) + body, x, y, s, r)


# ── Décoration d'avatar : nénuphars sur le haut, grenouille qui gonfle sa gorge, lotus, libellule et lucioles
def frame():
    R = random.Random(4)
    css = CSS_BASE + "@keyframes hover{0%,100%{transform:translate(0,0)}50%{transform:translate(-3px,2px)}}"
    g = f"<style>{css}</style><defs>{defs('f')}</defs>"
    g += pad("f", 22, 6, 17, -20, .5) + pad("f", 74, 2, 20, 30, .46)
    g += G(f'<g style="{anim("sway", 4, 0, origin="0 0")}"><use href="#flotus" transform="scale(13)"/></g>', 18, 4)
    g += use("flotus", 34, 0, 7, 25)
    g += '<path d="M2 -4Q-6 6-10 14" fill="none" stroke="#3a8a3a" stroke-width="1.4"/>' + pad("f", -6, 22, 9, 40, .5)
    g += use("ffrog", 76, 2, .78)
    g += G(f'<g style="{anim("hover", 3)}">{dragonfly(0, 0, .9, -60)}</g>', 104, 30)
    g += flies(R, "f", 5, -14, 114, 30, 110, (.6, 1))
    return g


# ── Cadre de profil : rangée de nénuphars, lotus et boutons, deux grenouilles, roseaux derrière, liane à droite, lotus en bas
W, H = 440, 100


def top_piece():
    R = random.Random(8)
    css = CSS_BASE + "@keyframes peek{0%,40%,100%{transform:translateY(5px)}55%,85%{transform:translateY(0)}}@keyframes rip{0%{transform:scale(.3);opacity:.8}100%{transform:scale(1.4);opacity:0}}"
    d = defs("t") + lg("twat", [(0, "#1e5a5a", .9), (.6, "#2a7a6a", .5), (1, "#2a7a6a", 0)]) + lg("reed", [(0, "#8a5a2a"), (1, "#4a2e14")])
    g = f"<style>{css}</style><defs>{d}</defs>"
    g += '<path d="M0 0H440V46Q400 64 340 54T230 62T120 50T40 62T0 54Z" fill="url(#twat)"/>'
    for x in range(14, 440, 38):
        h = R.uniform(26, 46)
        g += (f'<g style="{anim("sway", R.uniform(3, 5), -R.uniform(0, 3), origin=f"{x}px 0px")}" opacity=".75"><path d="M{x} -2V{h:.0f}" stroke="#3a7a3a" stroke-width="1.4"/>'
              + (f'<rect x="{x - 2.2}" y="{h * .55:.0f}" width="4.4" height="{h * .32:.0f}" rx="2.2" fill="url(#reed)"/>' if x % 3 else "") + "</g>")
    pads = [(18, 18, 26, -10), (64, 30, 20, 40), (118, 14, 30, 10), (170, 30, 22, -30), (214, 32, 28, 60), (270, 28, 22, 0), (318, 14, 30, -50),
            (366, 30, 22, 20), (412, 18, 28, 80), (440, 34, 18, 10)]
    for x, y, s, r in pads:
        g += pad("t", x, y, s, r, .42)
    g += G(f'<g style="{anim("sway", 4.4, 0, origin="0 0")}"><use href="#tlotus" transform="scale(17)"/></g>', 92, 22)
    g += use("tlotus", 248, 24, 13, -10) + use("tlotus", 392, 22, 15, 8)
    for x, y, a in ((150, 20, -12), (346, 18, 14)):
        g += f'<path d="M{x} {y + 14}Q{x + 2} {y + 6} {x} {y}" stroke="#3a8a3a" stroke-width="1.3" fill="none"/>' + use("tlotus", x, y, 7, a, sy=10)
    g += use("tfrog", 214, 31, .95)
    # grenouille qui sort la tête de l'eau à côté d'un nénuphar
    g += (f'<g transform="translate(330 40)"><ellipse rx="16" ry="3.4" fill="none" stroke="#c8f4e0" stroke-width=".8" style="{anim("rip", 3, 0, timing="ease-out", origin="0 0")}"/>'
          f'<clipPath id="tcl"><rect x="-30" y="-40" width="60" height="40"/></clipPath><g clip-path="url(#tcl)"><g style="{anim("peek", 6)}">'
          f'<use href="#tfrog" transform="translate(0 16) scale(.8)"/></g></g></g>')
    g += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity=".7"/>' for x, y, r in ((128, 12, 1.2), (300, 18, 1), (60, 26, .9)))
    g += flies(R, "t", 9, 10, 430, 20, 70, (.6, 1.1))
    return g


def side_vine():
    R = random.Random(3)
    leaf = "M0 0C-3-2-4-6-1-8C0-6 1-6 2-8C4-6 3-2 0 0Z"
    out = f"<style>{CSS_BASE}</style><defs>{defs('s')}</defs>"
    pts = [(34 + 8 * math.sin(i * .6), i * 8) for i in range(22)]
    out += f'<path d="M{" ".join(P(x, y) for x, y in pts)}" fill="none" stroke="#3a7a2a" stroke-width="1.6" stroke-linecap="round"/>'
    for i, (x, y) in enumerate(pts[1:-2]):
        if i % 2 == 0:
            s_ = 1.3 - i * .04
            out += f'<path d="{leaf}" transform="translate({f(x)} {f(y)}) rotate({100 if i % 4 else -100}) scale({f(s_)})" fill="#6cc444" stroke="#24502a" stroke-width=".4"/>'
    out += G(f'<g style="{anim("fly", 2.6)}"><use href="#sfly"/></g>', pts[-1][0], pts[-1][1] + 6, 1.1)
    return out


def bottom_piece():
    css = CSS_BASE + "@keyframes rip{0%{transform:scale(.3);opacity:.8}100%{transform:scale(1.5);opacity:0}}"
    g = f"<style>{css}</style><defs>{defs('b')}</defs>"
    g += "".join(f'<ellipse cx="60" cy="52" rx="34" ry="6" fill="none" stroke="#a8e8d0" stroke-width=".8" style="{anim("rip", 3.6, -k * 1.2, timing="ease-out", origin="60px 52px")}"/>' for k in range(3))
    g += pad("b", 40, 52, 22, -20, .4) + pad("b", 84, 56, 16, 50, .4)
    g += use("blotus", 44, 48, 16) + G(f'<g style="{anim("fly", 3)}"><use href="#bfly"/></g>', 96, 30, 1.2)
    return g


# ── Effet : le crépuscule tombe, les lucioles s'allument et tournoient, une grenouille bondit et en attrape une, puis calme
def scene():
    R = random.Random(11)
    d = defs("e") + rg("edusk", [(0, "#0a2a3a", .7), (1, "#0a2a3a", 0)], .7, .3, .8) + rg("eflash", [(0, "#fffbd0", 1), (1, "#eaff7a", 0)])
    css = (CSS_BASE + "@keyframes dusk{0%{opacity:0}20%{opacity:1}80%{opacity:.85}100%{opacity:0}}"
           "@keyframes swarm{0%{transform:rotate(0) translate(var(--r)) rotate(0);opacity:0}15%{opacity:1}80%{opacity:1}100%{transform:rotate(var(--a)) translate(var(--r2)) rotate(0);opacity:0}}"
           "@keyframes leap{0%{transform:translate(330px,300px) rotate(-30deg) scale(1.6);opacity:1}50%{transform:translate(200px,120px) rotate(-10deg) scale(1.9)}"
           "90%{opacity:1}100%{transform:translate(70px,330px) rotate(20deg) scale(1.6);opacity:0}}"
           "@keyframes tongue{0%,40%{transform:scaleX(0)}48%{transform:scaleX(1)}58%,100%{transform:scaleX(0)}}"
           "@keyframes pop{0%,44%{opacity:0;transform:scale(.2)}50%{opacity:1;transform:scale(1)}70%,100%{opacity:0;transform:scale(1.6)}}"
           "@keyframes corner{from{opacity:0}to{opacity:.3}}")
    g = f"<style>{css}</style><defs>{d}</defs>"
    g += f'<rect width="300" height="300" fill="url(#edusk)" style="{anim("dusk", 4.8, 0, "1", "ease-out", more=" both")}"/>'
    for i in range(30):
        r0, r1 = R.uniform(10, 40), R.uniform(70, 150)
        g += (f'<g transform="translate({R.uniform(190, 240):.0f} {R.uniform(90, 140):.0f})"><g style="--r:{r0:.0f}px;--r2:{r1:.0f}px;--a:{R.choice((-1, 1)) * R.uniform(200, 420):.0f}deg;'
              f'{anim("swarm", R.uniform(3, 3.8), R.uniform(.2, .9), "1", "ease-in-out", more=" both")}">'
              f'<g style="{anim("fly", R.uniform(.8, 1.6), -R.uniform(0, 1))}"><use href="#efly" transform="scale({R.uniform(.7, 1.4):.1f})"/></g></g></g>')
    frog = ('<g transform="translate(0 -16)"><path d="M0 -1H46" stroke="#ff7a9a" stroke-width="2.6" stroke-linecap="round" '
            f'style="transform-origin:0 0;{anim("tongue", 1.7, 0, "1", "linear", more=" both")}"/></g><use href="#efrog"/>')
    g += f'<g style="{anim("leap", 1.7, 1.4, "1", "linear", more=" both")}"><g transform="rotate(-30)">{frog}</g></g>'
    g += f'<circle cx="236" cy="108" r="26" fill="url(#eflash)" style="transform-box:fill-box;transform-origin:center;{anim("pop", 1.7, 1.4, "1", "linear", more=" both")}"/>'
    g += (f'<g style="{anim("corner", 1, 4.4, "1", "ease-out", more=" both")}">'
          + G(f'<g style="{anim("fly", 3)}"><use href="#efly"/></g>', 262, 104, 1.1) + G(f'<g style="{anim("fly", 2.4, -1)}"><use href="#efly"/></g>', 278, 118, .8) + "</g>")
    return g


# ── Bandeau : étang au crépuscule, saule qui retombe, nénuphars en perspective, grenouille sur un grand nénuphar au centre, lucioles
def banner():
    R = random.Random(5)
    d = (defs("n") + lg("sky", [(0, "#2a3a6a"), (.45, "#a86a9a"), (.8, "#ffb48a"), (1, "#ffd8a0")])
         + lg("wat", [(0, "#ffc8a0"), (.15, "#7aa8a8"), (.6, "#2a5a5a"), (1, "#0e2a2e")])
         + lg("hill", [(0, "#3a5a5a"), (1, "#1e3a3a")]) + lg("wil", [(0, "#4a8a4a", 0), (.3, "#6cb050"), (1, "#a8e070")]))
    css = (CSS_BASE + "@keyframes rip{0%{transform:scale(.3);opacity:.7}100%{transform:scale(1.6);opacity:0}}"
           "@keyframes wil{0%,100%{transform:skewX(-3deg)}50%{transform:skewX(3deg)}}")
    g = f"<style>{css}</style><defs>{d}</defs>" + '<rect width="800" height="110" fill="url(#sky)"/>'
    g += '<circle cx="400" cy="104" r="40" fill="#ffe8c0" opacity=".9"/><circle cx="400" cy="104" r="110" fill="#ffd8a0" opacity=".25"/>'
    g += '<path d="M0 110Q80 84 180 98T380 96T560 92T800 100V120H0Z" fill="url(#hill)"/>'
    g += '<rect y="106" width="800" height="134" fill="url(#wat)"/>'
    g += '<path d="M380 108H420L440 240H360Z" fill="#ffe8c0" opacity=".18"/>'
    for i in range(16):
        x, y = R.uniform(20, 780), R.uniform(130, 236)
        if abs(x - 400) < 80 and y < 200:
            continue
        s = 6 + (y - 110) * .32
        g += pad("n", x, y, s, R.uniform(0, 360), .3 + (y - 110) * .0012)
        if i % 4 == 0:
            g += use("nlotus", x, y - s * .1, s * .5)
    g += "".join(f'<ellipse cx="400" cy="206" rx="70" ry="10" fill="none" stroke="#c8f0e0" stroke-width="1" style="{anim("rip", 4, -k * 1.3, timing="ease-out", origin="400px 206px")}"/>' for k in range(3))
    g += pad("n", 400, 204, 66, 20, .3) + use("nfrog", 404, 202, 2.3) + use("nlotus", 352, 196, 20, -14) + use("nlotus", 456, 202, 14, 18)
    # saule à gauche et roseaux à droite
    fronds = "".join(f'<path d="M{x} 0C{x - 4} 40 {x + 4} 80 {x - 2} {h}" fill="none" stroke="url(#wil)" stroke-width="3" stroke-linecap="round"/>'
                     for x, h in ((10, 120), (26, 150), (42, 130), (58, 160), (74, 120), (90, 140), (106, 100), (122, 120), (138, 86), (154, 70)))
    g += f'<g style="{anim("wil", 6, 0, origin="80px 0px")}">{fronds}</g>'
    for x in range(660, 800, 12):
        h = R.uniform(60, 120)
        g += f'<path d="M{x} 240Q{x - 4} {240 - h / 2:.0f} {x + R.uniform(-8, 8):.0f} {240 - h:.0f}" stroke="#1e3a24" stroke-width="2.2" fill="none"/>'
        if x % 36 == 0:
            g += f'<rect x="{x - 3}" y="{240 - h * .8:.0f}" width="6" height="{h * .22:.0f}" rx="3" fill="#4a2e14"/>'
    g += flies(R, "n", 26, 0, 800, 60, 230, (.7, 1.4))
    return g


def cursor():
    """Grenouille vue de dessus en plein bond, museau en pointe : vert en 3 tons, ligne dorsale claire, yeux saillants, pattes palmées, contour vert foncé."""
    from v3kit_a import cur_tip
    leg = ('<path d="M5.6 4.4C10 3 12.6 5 11.4 8.6C10.8 10.4 9.6 11.6 9 12.6" fill="none" stroke="#163a14" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/>'
           '<path d="M5.6 4.4C10 3 12.6 5 11.4 8.6C10.8 10.4 9.6 11.6 9 12.6" fill="none" stroke="#4aa83a" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
           '<path d="M9 12.6L7.4 14.6M9 12.6L9.6 15M9 12.6L11.4 14" stroke="#163a14" stroke-width="1.5" stroke-linecap="round"/>'
           '<path d="M5.4-4.6L9-8.4M9-8.4L8.6-10.4M9-8.4L10.8-9.2" fill="none" stroke="#163a14" stroke-width="2.4" stroke-linecap="round"/>'
           '<path d="M5.4-4.6L9-8.4" stroke="#5ab83c" stroke-width="1.1" stroke-linecap="round"/>')
    mir = lambda g: f'<g transform="scale(-1 1)">{g}</g>'
    eye = lambda x: (f'<circle cx="{x}" cy="-8.4" r="3.1" fill="url(#gncg)" stroke="#163a14" stroke-width=".8"/><circle cx="{x}" cy="-8.8" r="1.9" fill="#f6ffe0"/>'
                     f'<circle cx="{x}" cy="-8.8" r="1.1" fill="#0e1a0a"/><circle cx="{x - .5}" cy="-9.4" r=".45" fill="#fff"/>')
    body = (leg + mir(leg)
            + '<path d="M0-12.6C4.4-12.6 7.4-9.4 7.4-3.6C7.4 3.4 4.6 7.6 0 7.6C-4.6 7.6-7.4 3.4-7.4-3.6C-7.4-9.4-4.4-12.6 0-12.6Z" fill="url(#gncg)" stroke="#163a14" stroke-width="1"/>'
            '<path d="M-5.6-6C-5.4-9.6-3-11.6 0-11.8" fill="none" stroke="#efffc0" stroke-width="1" stroke-linecap="round" opacity=".85"/>'
            '<path d="M0-9V5" stroke="#e2ff9a" stroke-width="1.3" stroke-linecap="round" opacity=".7"/>'
            '<circle cx="-3.4" cy="1.6" r=".9" fill="#2f7a2e" opacity=".7"/><circle cx="3.6" cy="-.6" r=".8" fill="#2f7a2e" opacity=".7"/><circle cx="2.4" cy="3.6" r=".6" fill="#2f7a2e" opacity=".7"/>'
            + eye(-4.2) + eye(4.2))
    return ('<defs><linearGradient id="gncg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d4f88c"/><stop offset=".5" stop-color="#5ab83c"/>'
            '<stop offset="1" stop-color="#256a24"/></linearGradient></defs>' + cur_tip(f'<g transform="scale(.82)">{body}</g>', 12.6 * .82, 2.6))


def spr_fly(c, core="#fffbe0"):
    return raw(f'<defs><radialGradient id="g"><stop offset="0" stop-color="{core}"/><stop offset=".3" stop-color="{c}" stop-opacity=".9"/>'
               f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient></defs><circle cx="10" cy="10" r="10" fill="url(#g)"/><circle cx="10" cy="10" r="1.8" fill="#fff"/>', "0 0 20 20")



# ═══════════════════════ v4 : carte de profil, effet scénarisé ═══════════════════════
from v4kit_e import (CARD_H, CARD_W, blur as kblur, full, glow as kglow, noise, path_anim, pcard_css, pfx_css as pfx4,  # noqa: E402
                     raster, svg as svg4)

PACK = "frog-pond"


def dusk_pad(p):
    """Nénuphar au crépuscule (rayon 1) : vert profond, nervures, bord éclairé par le couchant, encoche."""
    rim = " ".join(f"{math.sin(math.radians(a)) * (1 + .025 * math.sin(a * .21)):.3f},{-math.cos(math.radians(a)) * (1 + .025 * math.sin(a * .21)):.3f}" for a in range(14, 348, 6))
    veins = "".join(f'M0 0L{math.sin(math.radians(a)) * .92:.2f} {-math.cos(math.radians(a)) * .92:.2f}' for a in range(34, 340, 24))
    return (lg(p + "pd", [(0, "#5e8a48"), (.5, "#2c5233"), (1, "#14301f")], 0, 0, .2, 1)
            + f'<g id="{p}pad"><path d="M0 .04L{rim}Z" fill="url(#{p}pd)" stroke="#0a1a12" stroke-width=".03"/>'
            f'<path d="{veins}" stroke="#9cc07a" stroke-width=".018" opacity=".35" fill="none"/>'
            f'<path d="M-.86-.42Q-.4-.98.3-.95Q.7-.86.9-.5" fill="none" stroke="#ffc49a" stroke-width=".045" stroke-linecap="round" opacity=".7"/>'
            f'<path d="M-.9.3Q0 1.08.9.3" fill="none" stroke="#050d09" stroke-width=".06" opacity=".5"/></g>')


def dusk_lotus(p):
    petal = "M0 0C-.3-.3-.28-.82 0-1.08C.28-.82.3-.3 0 0Z"
    s = lg(p + "lp", [(0, "#ff86b4"), (.6, "#ffc8d8"), (1, "#fff1e6")], 0, 1, 0, 0)
    g = "".join(f'<path d="{petal}" transform="rotate({a}) scale({k})" fill="url(#{p}lp)" stroke="#a83a6a" stroke-width=".022" opacity="{o}"/>'
                for a, k, o in ((-78, .78, .8), (78, .78, .8), (-52, .9, .9), (52, .9, .9), (-26, 1, 1), (26, 1, 1), (-10, .98, 1), (10, .98, 1), (0, 1.04, 1)))
    g += '<ellipse cy="-.2" rx=".2" ry=".09" fill="#ffd24a"/><path d="M-.5-.6Q0-1.2.5-.6" fill="none" stroke="#fff" stroke-width=".03" opacity=".5"/>'
    return s + f'<g id="{p}lotus">{g}</g>'


def cattail(x, y, h, lean, w=2.2, head=True, col="#0e1a14", rim="#ffb98a"):
    tx, ty = x + lean, y - h
    g = f'<path d="M{f(x)} {f(y)}Q{f(x + lean * .2)} {f(y - h * .6)} {f(tx)} {f(ty)}" stroke="{col}" stroke-width="{f(w)}" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M{f(x + .6)} {f(y)}Q{f(x + lean * .2 + .6)} {f(y - h * .6)} {f(tx + .5)} {f(ty)}" stroke="{rim}" stroke-width=".5" fill="none" opacity=".45"/>'
    if head:
        hx, hy = x + lean * .86, y - h * .8
        g += (f'<rect x="{f(hx - w * 1.5)}" y="{f(hy - h * .1)}" width="{f(w * 3)}" height="{f(h * .2)}" rx="{f(w * 1.5)}" fill="#2a170c" transform="rotate({f(lean * .6)} {f(hx)} {f(hy)})"/>'
              f'<rect x="{f(hx + w * .5)}" y="{f(hy - h * .08)}" width="{f(w * .7)}" height="{f(h * .16)}" rx="{f(w * .35)}" fill="{rim}" opacity=".5" transform="rotate({f(lean * .6)} {f(hx)} {f(hy)})"/>')
    return g


def blade(x, y, h, bend, w, col, rim="#ffb98a"):
    tip = (x + bend, y - h)
    return (f'<path d="M{f(x - w)} {f(y)}Q{f(x - w * .4 + bend * .3)} {f(y - h * .55)} {f(tip[0])} {f(tip[1])}Q{f(x + w * .5 + bend * .3)} {f(y - h * .5)} {f(x + w)} {f(y)}Z" fill="{col}"/>'
            f'<path d="M{f(x + w * .6)} {f(y)}Q{f(x + w * .3 + bend * .3)} {f(y - h * .5)} {f(tip[0])} {f(tip[1])}" stroke="{rim}" stroke-width=".5" fill="none" opacity=".4"/>')


def willow(R, x0, x1, n, col, leaf, rimc, lmin, lmax, op=1, flt=""):
    out = ""
    for _ in range(n):
        x = R.uniform(x0, x1)
        L = R.uniform(lmin, lmax)
        sw = R.uniform(-8, 6)
        d = f"M{f(x)} -4C{f(x + sw * .3)} {f(L * .35)} {f(x + sw)} {f(L * .7)} {f(x + sw * 1.1)} {f(L)}"
        out += f'<path d="{d}" stroke="{col}" stroke-width=".7" fill="none"/>'
        for k in range(2, int(L / 3.2)):
            t = k * 3.2 / L
            px = x + sw * (t ** 1.4) * 1.05
            py = t * L
            s = 1 - t * .45
            a = R.choice((-1, 1)) * R.uniform(15, 35)
            out += f'<ellipse cx="{f(px)}" cy="{f(py)}" rx="{f(1.1 * s)}" ry="{f(3.6 * s)}" transform="rotate({f(a)} {f(px)} {f(py)})" fill="{leaf if R.random() > .25 else rimc}"/>'
    return f'<g opacity="{op}" {flt}>{out}</g>'


def card_art():
    R = random.Random(21)
    W, H, HZ = CARD_W, CARD_H, 116
    d = (lg("ksky", [(0, "#0f2140"), (.38, "#34456e"), (.66, "#a4688a"), (.86, "#f09a7a"), (1, "#ffd398")])
         + lg("kwat", [(0, "#f0a882"), (.05, "#8a7088"), (.16, "#2f4656"), (.34, "#11232a"), (.6, "#081317"), (1, "#05090b")])
         + rg("ksun", [(0, "#fff4d0"), (.12, "#ffd9a0", .9), (.4, "#ff9f7a", .35), (1, "#ff8a6a", 0)])
         + noise("kstreak", .002, .11, 3, 7, "0 0 0 0 1  0 0 0 0 .86  0 0 0 0 .74  0 0 0 2.2 -1.25")
         + noise("kgrain", .7, .7, 2, 3, "0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .5 -.12")
         + noise("kcaus", .012, .045, 2, 11, "0 0 0 0 .5  0 0 0 0 .8  0 0 0 0 .78  0 0 0 1.6 -.92")
         + kblur("kb1", 1.2) + kblur("kb2", 2.6) + kblur("kb5", 6) + kglow("kgl", 2)
         + lg("kvig", [(0, "#000", 0), (.5, "#000", .15), (1, "#000", .7)])
         + rg("kfly", [(0, "#fffbd0"), (.25, "#eaff7a", .8), (1, "#b8ff4a", 0)])
         + dusk_pad("k") + dusk_lotus("k"))
    g = f"<defs>{d}</defs>"
    g += f'<rect width="{W}" height="{HZ + 2}" fill="url(#ksky)"/>'
    g += f'<circle cx="300" cy="{HZ - 6}" r="150" fill="url(#ksun)"/><circle cx="300" cy="{HZ - 4}" r="15" fill="#fff3d2"/>'
    # nuages étirés éclairés par dessous
    for x, y, w, c, o in ((40, 30, 170, "#5a557a", .6), (230, 44, 220, "#c27a8e", .55), (120, 66, 260, "#f2a284", .5), (330, 80, 160, "#ffc08e", .55), (0, 88, 150, "#e08e86", .4)):
        g += f'<ellipse cx="{x + w / 2}" cy="{y}" rx="{w / 2}" ry="{R.uniform(2.4, 4.2):.1f}" fill="{c}" opacity="{o}" filter="url(#kb2)"/>'
        g += f'<ellipse cx="{x + w / 2 + 8}" cy="{y + 2}" rx="{w * .32}" ry="1.1" fill="#ffe0bc" opacity="{o * .7}"/>'

    def ridge(y0, amp, seed, step):
        rr = random.Random(seed)
        pts = [(x, y0 - amp * (.5 + .5 * math.sin(x * .03 + seed)) - rr.uniform(0, amp * .7)) for x in range(-10, W + 20, step)]
        return "M-10 " + str(HZ + 2) + "L" + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + f"L{W + 20} {HZ + 2}Z"
    # premières étoiles et oiseaux lointains
    for _ in range(26):
        x, y = R.uniform(0, 260), R.uniform(2, 50)
        g += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(R.uniform(.3, .9))}" fill="#fff" opacity="{f(R.uniform(.3, .9) * (1 - y / 70))}"/>'
    for x, y, s_ in ((170, 58, 3.4), (184, 52, 2.6), (196, 60, 2.2)):
        g += f'<path d="M{x - s_} {y}q{s_ * .5} {-s_ * .5} {s_} 0q{s_ * .5} {-s_ * .5} {s_} 0" stroke="#1e2238" stroke-width=".8" fill="none"/>'
    # lisières d'arbres lointaines (deux plans dans la brume)
    g += f'<path d="{ridge(HZ - 6, 9, 3, 7)}" fill="#5a5878" opacity=".75" filter="url(#kb1)"/>'
    g += f'<path d="{ridge(HZ - 1, 7, 8, 5)}" fill="#2a2f48"/>'
    g += f'<rect y="{HZ - 12}" width="{W}" height="14" fill="#f3b392" opacity=".18" filter="url(#kb2)"/>'
    # eau : ciel reflété, reflets des arbres, colonne de soleil cassée, stries
    g += f'<rect y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#kwat)"/>'
    g += f'<path d="{ridge(HZ - 1, 7, 8, 5)}" fill="#1b2034" opacity=".55" transform="translate(0 {2 * HZ + 2}) scale(1 -1)" filter="url(#kb1)"/>'
    for i in range(34):
        y = HZ + 2 + i ** 1.45 * .55
        w = (26 - i * .5) * R.uniform(.5, 1.3)
        if w < 2:
            break
        g += f'<rect x="{f(300 - w / 2 + R.uniform(-4, 4))}" y="{f(y)}" width="{f(w)}" height="{f(.9 + i * .04)}" rx=".5" fill="#ffe4b8" opacity="{f(max(.08, .9 - i * .028))}"/>'
    g += f'<rect y="{HZ}" width="{W}" height="140" fill="#fff" filter="url(#kstreak)" opacity=".22"/>'
    for i in range(46):
        y = HZ + 3 + (i / 46) ** 1.8 * 120
        x = R.uniform(-40, W)
        g += f'<path d="M{f(x)} {f(y)}h{f(R.uniform(18, 70) * (1 + y / 200))}" stroke="#ffd8b8" stroke-width="{f(.4 + y / 400)}" opacity="{f(R.uniform(.08, .3) * (1.4 - (y - HZ) / 130))}"/>'
    g += f'<rect y="{HZ + 60}" width="{W}" height="{H - HZ - 60}" fill="#9ee8d8" filter="url(#kcaus)" opacity=".1"/>'
    # brume du soir posée sur l'eau
    g += f'<ellipse cx="200" cy="{HZ + 4}" rx="240" ry="7" fill="#f6c6b0" opacity=".22" filter="url(#kb5)"/>'
    # saule à droite : rideaux de branches retombantes (fond flou, puis net)
    g += willow(R, 230, 450, 30, "#1a2b28", "#1f3a30", "#2a4436", 50, 125, .85, 'filter="url(#kb1)"')
    # masse du feuillage en haut à droite (sombre, bord éclairé côté couchant)
    for _ in range(260):
        x = R.uniform(270, 450)
        y = R.uniform(-6, 26 - (450 - x) * .06) + R.gauss(0, 3)
        a = R.uniform(-60, 60)
        c = R.choice(("#10201a", "#16301f", "#1d3a26", "#244a2c")) if R.random() > .12 else "#b98266"
        g += f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="1.4" ry="4.2" transform="rotate({f(a)} {f(x)} {f(y)})" fill="{c}"/>'
    g += willow(R, 280, 450, 24, "#14241c", "#28472f", "#c98a6a", 40, 108)
    # nénuphars en perspective sur la bande d'eau éclairée
    pads = [(60, 132, 14, 20, .3), (120, 126, 9, -40, .28), (190, 138, 16, 60, .3), (250, 130, 10, 10, .28), (372, 136, 14, -20, .3),
            (420, 128, 9, 50, .28), (150, 158, 24, 200, .34), (318, 166, 28, -70, .34), (40, 178, 30, 110, .36), (404, 196, 34, 30, .38)]
    for x, y, s, r, sq in pads:
        g += f'<ellipse cx="{x}" cy="{y + s * sq * .9}" rx="{s * 1.1}" ry="{s * sq * .4}" fill="#000" opacity=".35" filter="url(#kb1)"/>'
        g += f'<use href="#kpad" transform="translate({x} {y}) scale({s} {s * sq}) rotate({r})"/>'
    for x, y, s in ((150, 152, 15), (330, 160, 13), (412, 190, 11), (186, 134, 8)):
        g += f'<ellipse cx="{x}" cy="{y + 3}" rx="{s * .9}" ry="{s * .2}" fill="#ffb0c8" opacity=".25" filter="url(#kb1)"/>'
        g += f'<use href="#klotus" transform="translate({x} {y}) scale({s})"/>'
    # roseaux et massettes en contre-jour à gauche, au-dessus de l'avatar
    for i in range(9):
        x = 8 + i * 9 + R.uniform(-3, 3)
        g += blade(x, 150, R.uniform(40, 90), R.uniform(-14, 10), R.uniform(1.6, 2.6), "#0c1712")
    for x, h, lean in ((22, 108, -6), (44, 92, 8), (70, 120, 4), (90, 76, 12)):
        g += cattail(x, 152, h, lean)
    g += f'<rect y="146" width="110" height="10" fill="#081114" opacity=".8" filter="url(#kb2)"/>'
    # lucioles fixes (les animées sont dans les calques CSS)
    for _ in range(12):
        x, y = R.uniform(150, 430), R.uniform(70, 175)
        g += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(R.uniform(2, 4.4))}" fill="url(#kfly)" opacity="{f(R.uniform(.3, .8))}"/>'
    # bas : eau profonde presque noire, grain, vignette (texte blanc lisible)
    g += f'<rect y="200" width="{W}" height="{H - 200}" fill="url(#kvig)"/>'
    g += f'<rect width="{W}" height="{H}" filter="url(#kgrain)" opacity=".5"/>'
    for cx, cy, rx in ((330, 300, 90), (120, 360, 70), (380, 380, 50)):
        g += (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{rx * .16}" fill="none" stroke="#9ed8c8" stroke-width=".6" opacity=".09"/>'
              f'<ellipse cx="{cx}" cy="{cy}" rx="{rx * .6}" ry="{rx * .1}" fill="none" stroke="#9ed8c8" stroke-width=".5" opacity=".07"/>')
    return full(g, W, H)


def card_detail():
    """Détail détouré du bas droite : massettes, nénuphar et bouton de lotus, libellule posée."""
    R = random.Random(5)
    W, H = 150, 170
    d = dusk_pad("q") + dusk_lotus("q") + kblur("qb", 2) + lg("qbud", [(0, "#ff7aaa"), (1, "#ffd2e0")], 0, 1, 0, 0) + kglow("qg", 1.4)
    g = f"<defs>{d}</defs>"
    g += '<ellipse cx="88" cy="158" rx="62" ry="9" fill="#000" opacity=".6" filter="url(#qb)"/>'
    for i in range(7):
        g += blade(70 + i * 11 + R.uniform(-4, 4), 166, R.uniform(60, 130), R.uniform(-22, 14), R.uniform(2, 3.2), "#0f2018", "#6fa070")
    for x, h, lean in ((96, 150, -10), (124, 128, 6), (140, 110, -4)):
        g += cattail(x, 168, h, lean, 2.6, col="#11241a", rim="#9cc888")
    g += '<use href="#qpad" transform="translate(70 152) scale(40 13) rotate(30)"/><use href="#qpad" transform="translate(126 160) scale(24 8) rotate(-60)"/>'
    g += '<use href="#qlotus" transform="translate(64 146) scale(19)"/>'
    g += ('<g transform="translate(112 154)"><path d="M0 0C-5-6-4-16 0-22C4-16 5-6 0 0Z" fill="url(#qbud)" stroke="#a83a6a" stroke-width=".5"/>'
          '<path d="M0 0C-2-7-1-15 0-22" stroke="#fff" stroke-width=".5" opacity=".5" fill="none"/></g>')
    # libellule posée sur la massette du milieu (ailes nervurées, translucides)
    tip = (96 - 10 * .86, 168 - 150 * .8 - 16)

    def wing(a, L):
        return (f'<path d="M0 0C{f(L * .3)} -3 {f(L * .8)} -3.4 {f(L)} -1.2C{f(L * .8)} 1 {f(L * .3)} 1.4 0 0Z" transform="rotate({a})" fill="#d8f4ff" fill-opacity=".35" stroke="#a8e0f0" stroke-width=".35"/>'
                f'<path d="M1 -.4L{f(L * .9)} -1.4" transform="rotate({a})" stroke="#e8fbff" stroke-width=".25" opacity=".7"/>')
    g += (f'<g transform="translate({f(tip[0])} {f(tip[1])}) rotate(-70)" filter="url(#qg)">' + wing(-14, 17) + wing(14, 17) + wing(-160, 15) + wing(160, 15)
          + '<path d="M-2 0L18 -.6L19 0L18 .6Z" fill="#27b4c8"/><path d="M-2 0L18 -.4" stroke="#bff6ff" stroke-width=".3"/>'
          '<circle cx="-3.4" r="2.2" fill="#1a6a8a"/><circle cx="-4" cy="-1" r=".6" fill="#e8ffff"/></g>')
    return full(g, W, H)


def card_layers():
    """Calques animés, même cadrage que l'image : ::before = reflet qui ondule sur l'eau, ::after = lucioles qui s'allument."""
    R = random.Random(9)
    shim = "".join(f'<rect x="{f(300 - w / 2 + R.uniform(-8, 8))}" y="{f(118 + i * 3.2)}" width="{f(w)}" height="1" rx=".5" fill="#fff0c8" opacity="{f(.75 - i * .05)}"/>'
                   for i, w in enumerate([R.uniform(6, 24) for _ in range(14)]))
    shim += "".join(f'<path d="M{f(R.uniform(0, 420))} {f(120 + R.uniform(0, 50))}h{f(R.uniform(20, 50))}" stroke="#ffe0c0" stroke-width=".6" opacity=".35"/>' for _ in range(10))

    def fl(n, seed):
        rr = random.Random(seed)
        out = ""
        for _ in range(n):
            x, y, r = rr.uniform(170, 430), rr.uniform(50, 180), rr.uniform(4, 7)
            out += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="url(#f)"/><circle cx="{f(x)}" cy="{f(y)}" r="{f(r * .18)}" fill="#fff"/>'
        return out
    gd = '<defs><radialGradient id="f"><stop offset="0" stop-color="#fffbd0"/><stop offset=".3" stop-color="#eaff7a" stop-opacity=".8"/><stop offset="1" stop-color="#b8ff4a" stop-opacity="0"/></radialGradient></defs>'
    vb, par = f"0 0 {CARD_W} {CARD_H}", "xMaxYMin slice"

    def bg(inner):
        return f'background:{svg4(gd + inner, vb, par)} right top/cover no-repeat'
    kf = ("@keyframes gn-shim{0%,100%{opacity:.35;transform:translateX(-3px)}50%{opacity:1;transform:translateX(3px)}}"
          "@keyframes gn-fly{0%,100%{opacity:0;transform:translate(0,0)}40%,60%{opacity:1}50%{transform:translate(4px,-6px)}}")
    return (bg(shim + fl(4, 3)) + ";animation:gn-shim 5s ease-in-out infinite",
            bg(fl(5, 17)) + ";animation:gn-fly 6.5s ease-in-out infinite", kf)



# ── Effet v4 « Bond de nénuphar en nénuphar » : un coin d'étang apparaît, une grenouille saute de nénuphar en nénuphar
#    (chaque atterrissage fait plonger la feuille et dessine des ronds dans l'eau), puis plonge : gerbe d'eau, cercles, calme.
def qlen(p0, p1, p2, n=40):
    pts = [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


FROG_SIT = (
    # cuisse repliée, pied palmé sous le corps
    '<path d="M-17-2C-21-10-14-17-5-15C1-13 2-6-2-2C-6 1-14 2-17-2Z" fill="url(#xfd)" stroke="#0f2a18" stroke-width=".7"/>'
    '<path d="M-14-3C-10-.5-2-.4 6 .4L10 1.6 7 2 9 3 5 2.6 6 3.8 1 2C-5 2.4-12 1.6-15-1Z" fill="#3c7a3a" stroke="#0f2a18" stroke-width=".6"/>'
    # corps et tête
    '<path d="M-16-5C-17-12-10-19 0-21C6-23 11-25 15-22C19-19 22-14 21-10C20-7 16-5 12-4C6-1-6 0-12-1C-15-2-16-3-16-5Z" fill="url(#xfg)" stroke="#0f2a18" stroke-width=".8"/>'
    '<path d="M-11-2C-4-1 6-2 12-4C14-5 16-6 17-7C14-3 6 0-3 0C-7 0-10-1-11-2Z" fill="url(#xfb)"/>'
    '<path d="M-13-10C-8-17 0-20 9-23" fill="none" stroke="#d6f5a0" stroke-width="1" stroke-linecap="round" opacity=".75"/>'
    '<path d="M21-10.4C18-9.6 15-9.4 11-9.8" fill="none" stroke="#0f2a18" stroke-width=".7" stroke-linecap="round"/>'
    '<g fill="#25562c" opacity=".8"><ellipse cx="-8" cy="-12" rx="2" ry="1.3"/><ellipse cx="-2" cy="-16" rx="1.6" ry="1"/><ellipse cx="-11" cy="-7" rx="1.4" ry="1"/><ellipse cx="3" cy="-11" rx="1.2" ry=".8"/></g>'
    '<circle cx="6.4" cy="-14" r="2.6" fill="#3f7a3c" stroke="#1d4426" stroke-width=".5"/>'
    # œil saillant : iris doré, pupille horizontale, reflet
    '<circle cx="12" cy="-21" r="4.4" fill="url(#xfg)" stroke="#0f2a18" stroke-width=".7"/>'
    '<circle cx="12.4" cy="-21.4" r="3.2" fill="url(#xfe)"/><ellipse cx="12.6" cy="-21.4" rx="2" ry=".9" fill="#120c04"/>'
    '<circle cx="11.4" cy="-22.6" r=".8" fill="#fff"/>'
    # patte avant
    '<path d="M9-6C10-3 11-1 12 0" fill="none" stroke="#0f2a18" stroke-width="2.6" stroke-linecap="round"/>'
    '<path d="M9-6C10-3 11-1 12 0" fill="none" stroke="#5aa648" stroke-width="1.4" stroke-linecap="round"/>'
    '<path d="M12 0L14.6 .4M12 0L13.6 1.4M12 0L10.6 1" stroke="#0f2a18" stroke-width=".9" stroke-linecap="round"/>')

FROG_LEAP = (
    # pattes arrière tendues loin derrière, palmes ouvertes
    '<path d="M-10-2C-18 0-26 2-34 6" fill="none" stroke="#0f2a18" stroke-width="4.4" stroke-linecap="round"/>'
    '<path d="M-10-2C-18 0-26 2-34 6" fill="none" stroke="#4a8e40" stroke-width="3" stroke-linecap="round"/>'
    '<path d="M-34 6L-41 4.6-39 7.4-42 9-37.6 9.2-38 11.6Z" fill="#3c7a3a" stroke="#0f2a18" stroke-width=".6" stroke-linejoin="round"/>'
    '<path d="M-10-6C-18-8-26-9-33-12" fill="none" stroke="#0f2a18" stroke-width="4" stroke-linecap="round" opacity=".9"/>'
    '<path d="M-10-6C-18-8-26-9-33-12" fill="none" stroke="#3c7a3a" stroke-width="2.6" stroke-linecap="round"/>'
    '<path d="M-33-12L-40-15-37.4-12-41-11-36.6-10Z" fill="#2f6a32" stroke="#0f2a18" stroke-width=".6"/>'
    # corps allongé
    '<path d="M-13-4C-12-10-4-14 6-14C12-14 18-13 21-10C23-8 22-5 19-4C12-1 0 0-8 0C-11 0-13-2-13-4Z" fill="url(#xfg)" stroke="#0f2a18" stroke-width=".8"/>'
    '<path d="M-9-1C0 0 10-1 18-4C14 0 4 1-4 1Z" fill="url(#xfb)"/>'
    '<path d="M-10-8C-4-12 4-13 12-13" fill="none" stroke="#d6f5a0" stroke-width="1" stroke-linecap="round" opacity=".75"/>'
    '<g fill="#25562c" opacity=".8"><ellipse cx="-5" cy="-8" rx="2" ry="1.2"/><ellipse cx="2" cy="-10" rx="1.5" ry=".9"/></g>'
    '<circle cx="14" cy="-14" r="3.8" fill="url(#xfg)" stroke="#0f2a18" stroke-width=".7"/>'
    '<circle cx="14.4" cy="-14.4" r="2.7" fill="url(#xfe)"/><ellipse cx="14.6" cy="-14.4" rx="1.7" ry=".8" fill="#120c04"/><circle cx="13.6" cy="-15.4" r=".7" fill="#fff"/>'
    # pattes avant tendues vers l'avant
    '<path d="M12-3C16-1 20 0 25 0" fill="none" stroke="#0f2a18" stroke-width="2.6" stroke-linecap="round"/>'
    '<path d="M12-3C16-1 20 0 25 0" fill="none" stroke="#5aa648" stroke-width="1.4" stroke-linecap="round"/>'
    '<path d="M25 0L28-1.4M25 0L28.4 1M25 0L27 2.4" stroke="#0f2a18" stroke-width=".9" stroke-linecap="round"/>')


def frog_scene():
    R = random.Random(3)
    P1, P2, P3, SPL = (256, 130), (318, 92), (376, 128), (344, 178)
    arcs = [(P1, (282, 24), P2), (P2, (346, 18), P3), (P3, (376, 100), SPL)]
    L = [qlen(*a) for a in arcs]
    T = sum(L)
    c1, c2 = L[0] / T * 100, (L[0] + L[1]) / T * 100
    dpath = f"M{P1[0]} {P1[1]}" + "".join(f"Q{a[1][0]} {a[1][1]} {a[2][0]} {a[2][1]}" for a in arcs)
    # trajet : saut 1 (0–26 %), pose (–39 %), saut 2 (–65 %), pose (–78 %), plongeon (–100 %)
    kf = (f"@keyframes hop{{0%{{offset-distance:0%}}26%,39%{{offset-distance:{c1:.1f}%}}65%,78%{{offset-distance:{c2:.1f}%}}100%{{offset-distance:100%}}}}"
          "@keyframes sit{0%,1%{opacity:1}3%,25%{opacity:0}27%,40%{opacity:1}42%,64%{opacity:0}66%,79%{opacity:1}81%,100%{opacity:0}}"
          "@keyframes leap{0%,1%{opacity:0;transform:rotate(-30deg)}3%{opacity:1}13%{transform:rotate(-8deg)}25%{opacity:1;transform:rotate(26deg)}27%,40%{opacity:0;transform:rotate(-30deg)}"
          "42%{opacity:1}52%{transform:rotate(-6deg)}64%{opacity:1;transform:rotate(28deg)}66%,79%{opacity:0;transform:rotate(-20deg)}81%{opacity:1;transform:rotate(30deg)}100%{opacity:1;transform:rotate(80deg)}}"
          "@keyframes gone{0%,99%{opacity:1}100%{opacity:0}}"
          "@keyframes pond{0%{opacity:0;transform:scale(.6,.2)}100%{opacity:1;transform:none}}"
          "@keyframes pad{0%{opacity:0;transform:scale(.2)}100%{opacity:1;transform:none}}"
          "@keyframes dip{0%,100%{transform:none}25%{transform:translateY(3.4px) scale(1.04,.94)}60%{transform:translateY(-1px)}}"
          "@keyframes rip{0%{opacity:0;transform:scale(.2)}4%{opacity:.9}100%{opacity:0;transform:scale(1.7)}}"
          "@keyframes drop{0%{opacity:0;transform:translate(0,0) scale(.6)}8%{opacity:1}55%{transform:translate(var(--x),var(--y)) scale(1)}100%{opacity:0;transform:translate(calc(var(--x)*1.35),calc(var(--y)*-.2 + 26px)) scale(.7)}}"
          "@keyframes crown{0%{opacity:0;transform:scale(.2,.1)}20%{opacity:1}60%{transform:scale(1,1)}100%{opacity:0;transform:scale(1.15,.6)}}"
          "@keyframes calm{0%{opacity:1}100%{opacity:0}}@keyframes end{from{opacity:0}to{opacity:.28}}"
          "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}"
          "@keyframes shim{0%,100%{opacity:.25}50%{opacity:.7}}")
    d = (lg("xfg", [(0, "#b8e47a"), (.45, "#5ea84a"), (1, "#24552c")], 0, 0, .3, 1)
         + lg("xfd", [(0, "#78b858"), (1, "#24502a")], 0, 0, 0, 1) + lg("xfb", [(0, "#f4f8d0"), (1, "#c8d890")], 0, 0, 0, 1)
         + rg("xfe", [(0, "#fff2b0"), (.6, "#e8b23a"), (1, "#8a5a10")], .4, .4, .7)
         + rg("xpo", [(0, "#16343a", .95), (.6, "#10282e", .8), (1, "#0a1c20", 0)])
         + dusk_pad("x") + dusk_lotus("x") + kblur("xb", 1.4) + kblur("xb3", 3))
    g = f"<defs>{d}</defs>"

    def at(t, dur, name, tf="ease-out", it="1", fill="both"):
        return f"animation:{name} {dur}s {tf} {t}s {it} {fill}"
    ripple = lambda x, y, rx, t, n=3, sq=.28: "".join(
        f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{f(rx * sq)}" fill="none" stroke="#d8fff0" stroke-width="{1.4 - k * .3:.1f}" '
        f'style="transform-box:fill-box;transform-origin:center;{at(t + k * .22, 1.4, "rip")}"/>' for k in range(n))
    scene = ""
    # acte 1 : coin d'étang qui s'ouvre (eau sombre, reflets), trois nénuphars qui se posent
    scene += (f'<g style="transform-origin:300px 140px;{at(0, .9, "pond", "cubic-bezier(.2,.8,.2,1)")}">'
              f'<ellipse cx="300" cy="140" rx="140" ry="64" fill="url(#xpo)" opacity=".7"/>'
              + "".join(f'<path d="M{f(R.uniform(180, 390))} {f(R.uniform(100, 186))}h{f(R.uniform(14, 40))}" stroke="#bfe8dc" stroke-width=".7" '
                        f'style="{at(R.uniform(0, 2), 2.4, "shim", "ease-in-out", "infinite", "none")}" opacity=".4"/>' for _ in range(18)) + "</g>")
    for k, ((x, y), s, r) in enumerate(((P1, 24, 20), (P2, 21, -40), (P3, 23, 70))):
        land = (1.0 + 2.3 * .26) if k == 1 else (1.0 + 2.3 * .65) if k == 2 else None
        inner = (f'<ellipse cx="0" cy="3" rx="{s * 1.1}" ry="{s * .3}" fill="#000" opacity=".4" filter="url(#xb)"/>'
                 f'<use href="#xpad" transform="scale({s} {s * .34}) rotate({r})"/>')
        if land:
            inner = f'<g style="{at(land, .5, "dip", "ease-out")}">{inner}</g>'
        scene += f'<g transform="translate({x} {y + 2})"><g style="transform-origin:0 0;{at(.2 + k * .15, .5, "pad", "cubic-bezier(.3,1.5,.5,1)")}">{inner}</g></g>'
    scene += f'<use href="#xlotus" transform="translate(262 160) scale(9)" style="{at(.5, .5, "pad")}"/>'
    scene += f'<use href="#xlotus" transform="translate(392 112) scale(7)" style="{at(.6, .5, "pad")}"/>'
    # acte 2 : ronds dans l'eau à l'envol et à chaque atterrissage
    scene += ripple(P1[0], P1[1] + 4, 30, 1.0, 2) + ripple(P2[0], P2[1] + 4, 28, 1.6) + ripple(P3[0], P3[1] + 4, 30, 1.0 + 2.3 * .65)
    # la grenouille (pose assise / pose en vol) qui suit le trajet
    frog = (f'<g style="{at(1.0, 2.3, "sit", "linear")}">{FROG_SIT}</g>'
            f'<g style="transform-origin:0 -8px;{at(1.0, 2.3, "leap", "linear")}">{FROG_LEAP}</g>')
    scene += (f'<g style="{at(0, 3.3, "gone", "linear")}"><g style="{path_anim("hop", dpath, 2.3, 1.0, rot="0deg", tf="cubic-bezier(.45,.05,.55,.95)")}">'
              f'<g style="{at(.2, .5, "pad")}"><g transform="scale(1.25)">{frog}</g></g></g></g>')
    # acte 3 : plongeon — couronne d'eau, gouttes, grands cercles
    ts = 3.3
    crown = ('<path d="M-22 0C-20-6-18-14-15-20C-13-12-11-8-8-6C-7-14-4-24-1-30C1-22 2-12 4-7C6-11 9-18 12-22C13-14 14-8 16-4C18-8 20-12 23-14C22-7 22-3 22 0Z" '
             'fill="#e6fff6" fill-opacity=".85" stroke="#9edcd0" stroke-width=".6"/>')
    scene += f'<g transform="translate({SPL[0]} {SPL[1]})"><g style="transform-origin:0 0;{at(ts, .9, "crown")}">{crown}</g>'
    for i in range(14):
        a = math.radians(-160 + i * 140 / 13)
        Lr = R.uniform(24, 46)
        scene += (f'<circle r="{f(R.uniform(1.3, 2.6))}" fill="#eafffa" style="--x:{f(math.cos(a) * Lr)}px;--y:{f(math.sin(a) * Lr - 10)}px;'
                  f'{at(ts + R.uniform(0, .08), 1.1, "drop", "cubic-bezier(.2,.7,.4,1)")}"/>')
    scene += "</g>" + ripple(SPL[0], SPL[1] + 2, 44, ts, 4, .26)
    g += f'<g style="{at(4.3, .9, "calm", "ease-in")}">{scene}</g>'
    # fin calme : un petit lotus discret qui flotte en haut à droite
    g += (f'<g style="{at(4.9, 1, "end")}"><g transform="translate(366 42)"><g style="animation:bob 4s ease-in-out infinite">'
          f'<use href="#xpad" transform="scale(16 5.4) rotate(30)"/><use href="#xlotus" transform="translate(-2 -2) scale(10)"/></g></g></g>')
    return g, kf

def card_images():
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", PACK)
    raster(card_art(), os.path.join(out, "pcd-gn-etang.webp"), CARD_W, CARD_H)
    raster(card_detail(), os.path.join(out, "pcd-gn-etang-d.webp"), 150, 170, alpha=True)

def build():
    return {
        "css": "\n".join([
            frame_css("gn-nenuphar", frame(), "#a8ff4a44"),
            pframe_css("gn-mare", top_piece(), f"0 0 {W} {H}",
                       f"{svg(side_vine(), '0 0 50 190')} right 0 top 16%/10% auto,{svg(bottom_piece(), '0 0 120 66')} right 4px bottom 4px/28% auto",
                       "#a8ff4a26", "#8ad89a26"),
            pfx4("gn-lucioles", *frog_scene(), vb="120 0 285 250"),
            banner_css("gn-etang", banner()),
            pcard_css("gn-etang", PACK, *card_layers()),
            name_css("gn-menthe", "#c8ffe0", [(3, "#3ad89a"), (10, "#2ab07aaa"), (20, "#a8ff4a55")], True),
        ]),
        "curs": {"gn-grenouille": [cursor(), 3, 3]},
        "trails": {"gn-lucioles": {"sprites": [spr_fly("#eaff7a"), spr_fly("#a8ff4a"), spr_fly("#ffe88a")], "size": [8, 15],
                                   "vx": [-.25, .25], "vy": [-.3, .1], "life": [700, 1300], "shrink": .1}},
        "labels": {"frame": [["gn-nenuphar", "Grenouille sur nénuphar"]], "pframe": [["gn-mare", "Mare aux lotus"]],
                   "effect": [["gn-lucioles", "Bond sur les nénuphars"]], "banner": [["gn-etang", "Étang au crépuscule"]], "pcard": [["gn-etang", "Mare au couchant"]],
                   "name": [["gn-menthe", "Menthe de l'étang"]], "cur": [["gn-grenouille", "Petite grenouille"]], "trail": [["gn-lucioles", "Lucioles"]]},
        "packs": {"frog-pond": ["Mare enchantée", "Grenouilles, nénuphars, lotus, libellule et lucioles au crépuscule."]},
        "hero": {"mare": ["bn-gn-etang", "Nouveau"]},
        "en": {"Grenouille sur nénuphar": "Frog on a lily pad", "Mare aux lotus": "Lotus pond", "Bond sur les nénuphars": "Lily pad leap",
               "Étang au crépuscule": "Pond at dusk", "Menthe de l'étang": "Pond mint", "Petite grenouille": "Little frog", "Lucioles": "Fireflies", "Mare au couchant": "Sunset pond",
               "Nouveau": "New", "Grenouilles, nénuphars, lotus, libellule et lucioles au crépuscule.": "Frogs, lily pads, lotus flowers, a dragonfly and fireflies at dusk."},
    }


if __name__ == "__main__":
    if "--no-img" not in sys.argv:
        card_images()
    write("frog-pond", "pack_frog_pond.py", build())
