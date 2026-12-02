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
            '<ellipse cx="-11" cy="-13.4" rx="2.2" ry="1.2" fill="#ff8aa8" opacity=".55"/><ellipse cx="11" cy="-13.4" rx="2.2" ry="1.2" fill="#ff8aa8" opacity=".55"/>'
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


def build():
    return {
        "css": "\n".join([
            frame_css("gn-nenuphar", frame(), "#a8ff4a44"),
            pframe_css("gn-mare", top_piece(), f"0 0 {W} {H}",
                       f"{svg(side_vine(), '0 0 50 190')} right 0 top 16%/10% auto,{svg(bottom_piece(), '0 0 120 66')} right 4px bottom 4px/28% auto",
                       "#a8ff4a26", "#8ad89a26"),
            pfx_css("gn-lucioles", scene()),
            banner_css("gn-etang", banner()),
            name_css("gn-menthe", "#c8ffe0", [(3, "#3ad89a"), (10, "#2ab07aaa"), (20, "#a8ff4a55")], True),
        ]),
        "curs": {"gn-grenouille": [cursor(), 3, 3]},
        "trails": {"gn-lucioles": {"sprites": [spr_fly("#eaff7a"), spr_fly("#a8ff4a"), spr_fly("#ffe88a")], "size": [8, 15],
                                   "vx": [-.25, .25], "vy": [-.3, .1], "life": [700, 1300], "shrink": .1}},
        "labels": {"frame": [["gn-nenuphar", "Grenouille sur nénuphar"]], "pframe": [["gn-mare", "Mare aux lotus"]],
                   "effect": [["gn-lucioles", "Danse des lucioles"]], "banner": [["gn-etang", "Étang au crépuscule"]],
                   "name": [["gn-menthe", "Menthe de l'étang"]], "cur": [["gn-grenouille", "Petite grenouille"]], "trail": [["gn-lucioles", "Lucioles"]]},
        "packs": {"frog-pond": ["Mare enchantée", "Grenouilles, nénuphars, lotus, libellule et lucioles au crépuscule."]},
        "hero": {"mare": ["bn-gn-etang", "Nouveau"]},
        "en": {"Grenouille sur nénuphar": "Frog on a lily pad", "Mare aux lotus": "Lotus pond", "Danse des lucioles": "Firefly dance",
               "Étang au crépuscule": "Pond at dusk", "Menthe de l'étang": "Pond mint", "Petite grenouille": "Little frog", "Lucioles": "Fireflies",
               "Nouveau": "New", "Grenouilles, nénuphars, lotus, libellule et lucioles au crépuscule.": "Frogs, lily pads, lotus flowers, a dragonfly and fireflies at dusk."},
    }


if __name__ == "__main__":
    write("frog-pond", "pack_frog_pond.py", build())
