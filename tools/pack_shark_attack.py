"""Pack « Requin » (v3) : grand requin blanc qui tourne autour de l'avatar, surface vue d'en dessous, attaque dans un nuage de bulles, grand bleu.

Créations originales (dessins faits pour TikWave). Lancer : .venv/Scripts/python.exe tools/pack_shark_attack.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_a import G, P, anim, banner_css, f, frame_css, lg, name_css, pfx_css, pframe_css, pol, raw, rg, svg, use, write  # noqa: E402

# ── Le requin (de profil, nez vers la droite, longueur 100 : x -58..50) ─────
BODY = ("M50 1C48-4 38-9 20-10.5C5-11.6-15-10-30-6C-38-4-43-2.6-46-1.6L-59-22C-56-13-53-5-50 0C-53 4-55 9-57 13L-46 2.6"
        "C-40 5-30 8-15 9.6C0 10.6 20 10 34 7C42 5 48 3.6 50 1Z")
DORSAL = "M13-10.6C9-18 3-26-3-30.5C-3.6-24-4-16-8.5-10.4Z"
PEC = "M24 7C18 13 10 20 2 25.5C8 24 17 17 28 8Z"
PEC2 = "M20 8C16 12 12 16 8 18C12 17 18 13 23 9Z"
PELV = "M-20 9.4C-24 12-27 14-30 15.4C-26 15-21 13-17 10Z"
DORS2 = "M-34-5.4C-35-7.6-36.6-9-38-9.6C-37.6-7.6-37.4-6-37.6-4.4Z"
BELLY = ("M51 1.6C45 2.6 40 3.4 34 3.6L30 2.6L27 4.4L22 3.6L18 5.4C8 5.4-6 4.4-20 3.4L-24 1.6L-28 3C-36 2.4-42 1.6-47 .6L-48 24H51Z")
GILLS = "".join(f"M{x} -4.4Q{x - 1.6} 0 {x - .6} 4.4" for x in (30, 27.6, 25.2, 22.8, 20.4))


def _bez(P, t):
    u = 1 - t
    return tuple(u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d for a, b, c, d in zip(*P))


def _teeth(P, ts, side, h0, h1, w0, w1, fill, op=1):
    """Dents triangulaires posées le long d'un bord de mâchoire (courbe de Bézier P) ; side = côté de l'intérieur de la gueule."""
    out = ""
    n = len(ts)
    for i, t in enumerate(ts):
        x, y = _bez(P, t)
        x2, y2 = _bez(P, min(1, t + .01))
        tx, ty = x2 - x, y2 - y
        L = math.hypot(tx, ty) or 1
        tx, ty = tx / L, ty / L
        nx, ny = -ty * side, tx * side
        k = i / max(1, n - 1)
        h, w = h0 + (h1 - h0) * k, w0 + (w1 - w0) * k
        bx0, by0, bx1, by1 = x - tx * w / 2, y - ty * w / 2, x + tx * w / 2, y + ty * w / 2
        px, py = x + nx * h + tx * w * .12, y + ny * h + ty * w * .12
        out += (f'<path d="M{bx0:.2f} {by0:.2f}Q{x + nx * h * .5 - tx * w * .3:.2f} {y + ny * h * .5 - ty * w * .3:.2f} {px:.2f} {py:.2f}'
                f'Q{x + nx * h * .45 + tx * w * .34:.2f} {y + ny * h * .45 + ty * w * .34:.2f} {bx1:.2f} {by1:.2f}Z" fill="{fill}" stroke="#7c766a" stroke-width=".18"{f' opacity="{op}"' if op != 1 else ""}/>')
    return out


UPPER = ((48.6, 3), (44, 4.6), (37, 5.8), (30, 6.4))
LOWER = ((30.4, 7), (35, 10.4), (41, 13.8), (46, 15.4))


def open_jaw(p):
    """Gueule ouverte de grand blanc, sans caricature : intérieur sombre, gencives rose-gris, dents triangulaires larges en haut
    (une seconde rangée derrière), plus fines en bas, mâchoire inférieure claire avec ses plis, pores et narine sur le museau."""
    d = (rg(p + "mi", [(0, "#14050a"), (.6, "#3a0e16"), (1, "#6a2a32")], .3, .45, .7)
         + lg(p + "tt", [(0, "#fffdf4"), (1, "#d9d0bc")], 0, 0, 0, 1))
    up = " ".join(f"{x} {y}" for x, y in UPPER[1:])
    lo = " ".join(f"{x} {y}" for x, y in LOWER[1:])
    mouth = f"M48.6 3C{up}L30.4 7C{lo}C48.6 11 49.6 6 48.6 3Z"
    out = f'<defs>{d}</defs><path d="{mouth}" fill="url(#{p}mi)"/>'
    out += '<path d="M44 9.4C40 9 36 8.4 33 7.6" stroke="#8a3a44" stroke-width="1.6" fill="none" opacity=".5" stroke-linecap="round"/>'   # langue
    out += _teeth(UPPER, [.08 + i * .105 for i in range(8)], -1, 1.5, 1, 1.6, 1.1, "#cfc6b0", .85)                   # 2e rangée, derrière
    out += f'<path d="M48.6 3C{up}" stroke="#b7737a" stroke-width="1.5" fill="none" stroke-linecap="round"/>'          # gencive du haut
    out += _teeth(UPPER, [.03 + i * .107 for i in range(9)], -1, 3.5, 1.4, 2.6, 1.3, f"url(#{p}tt)")
    out += f'<path d="M30.4 7C{lo}" stroke="#a8646c" stroke-width="1.3" fill="none" stroke-linecap="round"/>'           # gencive du bas
    out += _teeth(LOWER, [.12 + i * .11 for i in range(8)], -1, 1.4, 2.6, 1.1, 1.6, f"url(#{p}tt)")
    # mâchoire inférieure : peau claire, pli de la commissure, plis sous la gorge
    out += (f'<path d="M30.4 7C35 10.4 41 13.8 46 15.4C47.6 15.9 48 17 46.8 17.8C38 18.6 28 14.4 20 10.2L24 9.6C27 8.8 29 7.8 30.4 7Z" fill="url(#{p}sv)"/>'
            '<path d="M46 15.4C47.6 15.9 48 17 46.8 17.8C38 18.6 28 14.4 20 10.2" stroke="#0e1c28" stroke-width=".55" fill="none" stroke-opacity=".85"/>'
            '<path d="M31 9.6C35 12.6 40 15 45.4 16.6M27 10.6C31 13.2 35 15 39 16.2" stroke="#8ea2b0" stroke-width=".35" fill="none" opacity=".7"/>'
            '<path d="M30.4 6.6C29 6.4 27.8 6.8 27.2 7.6" stroke="#1a2c3a" stroke-width=".5" fill="none"/>')
    # museau : narine, ampoules de Lorenzini, lèvre
    out += ('<path d="M46.2-.2Q47.2-.9 48.2-.3" stroke="#0e1c28" stroke-width=".45" fill="none"/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r=".22" fill="#14222e" opacity=".7"/>' for x, y in ((44.6, -1.4), (45.6, .6), (43.4, .2), (47, 1.4), (42.6, -1.6), (44.2, 1.6))))
    return out


def shark_defs(p, mouth=False):
    """Requin ombré : dégradé dos sombre → flanc clair, ventre blanc à bord irrégulier, lumière de bord, contour fin teinté."""
    d = (lg(p + "sb", [(0, "#22384c"), (.35, "#46637a"), (.62, "#7d97aa"), (1, "#a9bdcb")], 0, 0, 0, 1)
         + lg(p + "sv", [(0, "#f6fafc"), (1, "#b9cad6")], 0, 0, 0, 1)
         + lg(p + "sf", [(0, "#1c3042"), (1, "#5a7890")], 0, 0, 0, 1)
         + f'<clipPath id="{p}sc"><path d="{BODY}"/></clipPath>')
    jaw = ""
    if mouth:
        jaw = open_jaw(p)
    body = (f'<path d="{PEC2}" fill="#1e3244"/>'
            f'<path d="{DORSAL}" fill="url(#{p}sf)" stroke="#0e1c28" stroke-width=".5"/><path d="M11-11C7-17 2-24-2.4-29" fill="none" stroke="#a9c4d6" stroke-width=".7" opacity=".7"/>'
            f'<path d="{DORS2}" fill="#2a4256"/>'
            f'<path d="{BODY}" fill="url(#{p}sb)"/>'
            f'<g clip-path="url(#{p}sc)"><path d="{BELLY}" fill="url(#{p}sv)"/>'
            '<path d="M50-1C40-8 10-11-30-5.6" fill="none" stroke="#d4e8f4" stroke-width="1.4" opacity=".55" transform="translate(0 -1.4)"/>'
            '<path d="M-30-3Q0-6 40-3" fill="none" stroke="#9fb6c6" stroke-width="2.6" opacity=".25"/>'
            f'<path d="{GILLS}" fill="none" stroke="#1a2c3a" stroke-width=".55" opacity=".7"/></g>'
            + (jaw if mouth else '<path d="M47.6 3.6C44 5 39 5.6 33.6 5.4" fill="none" stroke="#1a2c3a" stroke-width=".7" stroke-linecap="round"/>')
            + f'<path d="{BODY}" fill="none" stroke="#0e1c28" stroke-width=".6" stroke-opacity=".85"/>'
            '<circle cx="40.4" cy="-2.6" r="1.3" fill="#2a3a46"/><circle cx="40.4" cy="-2.6" r="1.05" fill="#05090c"/><circle cx="40.8" cy="-3" r=".25" fill="#cfe0ea"/>'
            f'<path d="{PELV}" fill="#4a6478" stroke="#0e1c28" stroke-width=".4"/>'
            f'<path d="{PEC}" fill="url(#{p}sf)" stroke="#0e1c28" stroke-width=".5"/><path d="M22 8.6C17 13.6 10 19.6 4 24" fill="none" stroke="#b9d2e2" stroke-width=".6" opacity=".6"/>')
    return d + f'<g id="{p}{"sharkO" if mouth else "shark"}">{body}</g>'


def bubbles(R, n, x0, x1, y0, y1, rmin=1, rmax=3, rise=60, dur=(3, 6), cls="", delay=(0, 6)):
    out = ""
    for i in range(n):
        x, y, r = R.uniform(x0, x1), R.uniform(y0, y1), R.uniform(rmin, rmax)
        out += (f'<g style="--r:-{rise:.0f}px;{anim("rise", R.uniform(*dur), -R.uniform(*delay), timing="ease-in")}">'
                f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="url(#bub)" stroke="#dff8ff" stroke-width="{f(max(.3, r * .14))}" stroke-opacity=".7"/>'
                f'<circle cx="{f(x - r * .35)}" cy="{f(y - r * .35)}" r="{f(r * .28)}" fill="#fff" opacity=".8"/></g>')
    return out


BUB = rg("bub", [(0, "#bff4ff", .05), (.7, "#9fe6ff", .18), (1, "#e8fcff", .6)])
RISE = "@keyframes rise{0%{transform:translate(0,0);opacity:0}15%{opacity:1}85%{opacity:.9}100%{transform:translate(4px,var(--r));opacity:0}}"


# ── Décoration d'avatar : un grand blanc tourne autour (passe derrière l'avatar en haut, devant en bas)
def frame():
    """Grand blanc cambré au-dessus de l'avatar : tête gueule ouverte à droite, queue à gauche, aileron qui dépasse en haut.
    Le corps est coupé en deux au milieu (avant et arrière inclinés vers le bas) pour suivre le tour de l'avatar ; la queue ondule."""
    R = random.Random(2)
    css = ("@keyframes tail{0%,100%{transform:rotate(-15deg)}50%{transform:rotate(-23deg)}}"
           "@keyframes head{0%,100%{transform:rotate(15deg)}50%{transform:rotate(18deg)}}"
           "@keyframes bob{0%,100%{transform:translate(56px,8px)}50%{transform:translate(56px,5px)}}" + RISE)
    d = (shark_defs("f", True) + BUB + '<clipPath id="fr"><rect x="-13.2" y="-40" width="72" height="80"/></clipPath>'
         '<clipPath id="bk"><rect x="-70" y="-40" width="59.2" height="80"/></clipPath>')
    sh = '<use href="#fsharkO"/>'
    body = (f'<g style="{anim("tail", 2.6, 0, origin="-12px 0")}"><g clip-path="url(#bk)">{sh}</g></g>'
            f'<g style="{anim("head", 2.6, -1.3, origin="-12px 0")}"><g clip-path="url(#fr)">{sh}</g></g>')
    g = f"<style>{css}</style><defs>{d}</defs>"
    g += f'<g style="{anim("bob", 3.2)}"><g transform="scale(1.12)">{body}</g></g>'
    g += bubbles(R, 8, 108, 120, 30, 50, .9, 2.4, 30, (2.2, 3.6))
    g += bubbles(R, 5, -18, 8, 30, 60, .8, 2, 30, (2.6, 4))
    return g


# ── Cadre de profil : surface vue d'en dessous (caustiques, rayons), aileron qui fend la surface, silhouette qui rôde
W, H = 440, 100


def top_piece():
    R = random.Random(4)
    d = (lg("tw", [(0, "#e8fdff", .95), (.12, "#8fe6ff", .8), (.4, "#2a9ad0", .45), (1, "#0a3a66", 0)])
         + lg("tr", [(0, "#dff8ff", .5), (1, "#9fe6ff", 0)]) + BUB + shark_defs("t")
         + lg("tsil", [(0, "#0a2236"), (1, "#123a58")]))
    css = ("@keyframes cau{from{transform:translateX(0)}to{transform:translateX(-120px)}}@keyframes cau2{from{transform:translateX(-120px)}to{transform:translateX(0)}}"
           "@keyframes shim{0%,100%{opacity:.45}50%{opacity:1}}@keyframes prowl{from{transform:translateX(560px)}to{transform:translateX(-160px)}}"
           "@keyframes rip{0%{transform:scale(.2);opacity:.9}100%{transform:scale(1.4);opacity:0}}@keyframes fin{0%,100%{transform:translateX(0)}50%{transform:translateX(-14px)}}" + RISE)
    surf = "M0 0H440V8" + "".join(f"Q{x - 10} {f(12 + R.uniform(-2, 2))} {x - 20} {f(8 + R.uniform(-1.5, 1.5))}" for x in range(440, 0, -20)) + "Z"
    g = f"<style>{css}</style><defs>{d}</defs>"
    g += '<path d="M0 0H440V54Q400 70 360 60T280 66T200 56T120 68T40 58T0 64Z" fill="url(#tw)"/>'
    rays = "".join(f'<path d="M{x} 0L{x + w} 0L{x + w + 40} 96L{x + 40 - w} 96Z" fill="url(#tr)" style="{anim("shim", 3 + i * .7, -i)}"/>'
                   for i, (x, w) in enumerate(((30, 18), (110, 10), (190, 22), (270, 12), (350, 18), (410, 8))))
    g += f'<g opacity=".6">{rays}</g>'
    net = ""
    for row in range(3):
        y = 10 + row * 9
        pts = "M-20 " + f(y) + "".join(f"Q{x - 15} {f(y + R.uniform(-6, 6))} {x} {f(y + R.uniform(-3, 3))}" for x in range(10, 600, 30))
        net += f'<path d="{pts}" fill="none" stroke="#e8fdff" stroke-width="{1.4 - row * .3:.1f}" opacity="{.8 - row * .2:.1f}"/>'
    g += f'<g style="{anim("cau", 7, 0, timing="linear")}">{net}</g><g style="{anim("cau2", 9, 0, timing="linear")}" transform="translate(0 4)" opacity=".6">{net}</g>'
    g += f'<path d="{surf}" fill="#f4feff" opacity=".9"/><path d="{surf}" fill="none" stroke="#fff" stroke-width="1.2" transform="translate(0 2)" opacity=".5"/>'
    # le requin qui rôde juste sous la surface : son aileron perce la ligne d'eau, remous et écume le suivent
    foam = (f'<g style="{anim("rip", 2.2, 0, timing="ease-out", origin="3px 9px")}"><ellipse cx="3" cy="9" rx="22" ry="3.4" fill="none" stroke="#fff" stroke-width="1.1"/></g>'
            f'<g style="{anim("rip", 2.2, -1.1, timing="ease-out", origin="3px 9px")}"><ellipse cx="3" cy="9" rx="22" ry="3.4" fill="none" stroke="#fff" stroke-width=".9"/></g>'
            '<path d="M-8 9Q0 5 6 8Q14 6 30 10Q12 12-8 10Z" fill="#fff" opacity=".9"/>')
    g += (f'<g style="{anim("prowl", 24, -9, timing="linear")}"><g transform="translate(0 28) scale(-.7 .7)" style="filter:brightness(.36) saturate(.7) blur(1.2px)">'
          f'<use href="#tshark"/></g>{foam}</g>')
    g += bubbles(R, 14, 10, 430, 40, 96, 1, 3.4, 60, (3, 6))
    return g


def side_stream():
    R = random.Random(9)
    d = BUB
    out = f"<style>{RISE}</style><defs>{d}</defs>"
    for i in range(16):
        x = 26 + 8 * math.sin(i * .9) + R.uniform(-3, 3)
        y = 30 + i * 12
        r = 1 + (i % 4) * .6
        out += bubbles(random.Random(i), 1, x, x, y, y, r, r, 70, (3.2, 5.4))
    return out


def bottom_piece():
    d = (lg("bs", [(0, "#d8c49a"), (1, "#6a5a3a")]) + lg("bt", [(0, "#fffaf0"), (.6, "#e8dcc0"), (1, "#a89670")], 0, 0, 1, 1)
         + lg("bk", [(0, "#2a8a5a"), (1, "#0e3a2a")], 0, 0, 1, 0) + BUB)
    css = "@keyframes kelp{0%,100%{transform:skewX(-6deg)}50%{transform:skewX(6deg)}}" + RISE
    kelp = "".join(f'<path d="M{x} 70C{x - 6} 50 {x + 8} 34 {x - 2} {y}C{x + 6} 30 {x + 2} 50 {x + 5} 70Z" fill="url(#bk)" style="{anim("kelp", 4 + i, -i, origin=f"{x}px 70px")}"/>'
                   for i, (x, y) in enumerate(((84, 6), (96, 18))))
    tooth = ('<path d="M-9 4C-6-2-3-12 0-20C3-12 6-2 9 4C4 2-4 2-9 4Z" fill="url(#bt)" stroke="#6a5a3a" stroke-width=".8"/>'
             '<path d="M-5 0C-3-6-1-12 0-17" fill="none" stroke="#fff" stroke-width="1.2" opacity=".8"/>'
             + "".join(f'<path d="M{P(-6 + i * 1.6, -2 - i * 2.4)}l1.2-.8" stroke="#8a7a5a" stroke-width=".5"/>' for i in range(4)))
    return (f"<style>{css}</style><defs>{d}</defs>" + kelp + '<path d="M0 70Q30 50 60 56T120 62V70Z" fill="url(#bs)"/>'
            + '<ellipse cx="40" cy="64" rx="10" ry="4" fill="#4a3e28" opacity=".6"/>' + G(tooth, 54, 58, 1, 18)
            + '<circle cx="24" cy="62" r="3" fill="#e8b8c8" opacity=".8"/><circle cx="104" cy="64" r="2.4" fill="#f4e4c8" opacity=".9"/>'
            + bubbles(random.Random(3), 4, 70, 100, 30, 60, 1, 2.4, 40, (3, 5)))


# ── Effet : l'ombre monte des profondeurs, le requin traverse gueule ouverte dans un nuage de bulles, puis calme
def scene():
    R = random.Random(8)
    d = (shark_defs("e", True) + BUB + rg("edark", [(0, "#021424", .75), (1, "#021424", 0)])
         + lg("eray", [(0, "#cff6ff", .5), (1, "#7fd6ff", 0)]) + rg("eflash", [(0, "#e8fdff", .9), (1, "#7fe0ff", 0)]))
    css = ("@keyframes tint{0%{opacity:0}20%{opacity:1}75%{opacity:.8}100%{opacity:0}}"
           "@keyframes deep{0%{transform:translate(250px,280px) scale(.15);opacity:0}30%{opacity:.8}100%{transform:translate(210px,200px) scale(.6);opacity:0}}"
           "@keyframes strike{0%{transform:translate(420px,210px) rotate(-14deg) scale(-2.4,2.4);opacity:0}12%{opacity:1}"
           "100%{transform:translate(-190px,50px) rotate(-14deg) scale(-2.4,2.4);opacity:1}}"
           "@keyframes burst{0%{transform:translate(0,0) scale(.3);opacity:0}15%{opacity:1}100%{transform:translate(var(--dx),var(--dy)) scale(1);opacity:0}}"
           "@keyframes streak{0%{transform:translateX(120px);opacity:0}30%{opacity:.8}100%{transform:translateX(-200px);opacity:0}}"
           "@keyframes shim{0%,100%{opacity:.5}50%{opacity:1}}@keyframes corner{from{opacity:0}to{opacity:.26}}"
           "@keyframes circ{from{transform:rotate(0)}to{transform:rotate(1turn)}}")
    g = f"<style>{css}</style><defs>{d}</defs>"
    g += f'<rect width="300" height="300" fill="url(#edark)" style="{anim("tint", 4.8, 0, "1", "ease-out", more=" both")}"/>'
    rays = "".join(f'<path d="M{x} -10L{x + w} -10L{x + w + 70} 240L{x + 70 - w} 240Z" fill="url(#eray)" style="{anim("shim", 1.8 + i * .4, -i * .3)}"/>'
                   for i, (x, w) in enumerate(((120, 16), (180, 9), (230, 20), (285, 12))))
    g += f'<g style="{anim("tint", 4.8, .1, "1", "ease-out", more=" both")}">{rays}</g>'
    g += (f'<g style="{anim("deep", 1.4, 0, "1", "ease-in", more=" both")}"><use href="#esharkO" transform="scale(-1 1)" '
          f'style="filter:brightness(0) blur(3px)" opacity=".7"/></g>')
    g += f'<g style="{anim("strike", 2.1, 1.25, "1", "cubic-bezier(.3,.1,.5,1)", more=" both")}"><use href="#esharkO"/></g>'
    g += f'<circle cx="210" cy="110" r="80" fill="url(#eflash)" style="{anim("tint", 1.2, 1.8, "1", "ease-out", more=" both")}" opacity=".22"/>'
    bub = ""
    for i in range(64):
        t = R.uniform(0, 1)
        x, y = 360 - 480 * t + R.uniform(-20, 20), 190 - 150 * t + R.uniform(-30, 30)
        r = R.uniform(1.6, 7)
        bub += (f'<g style="transform-box:fill-box;transform-origin:center;--dx:{R.uniform(-30, 30):.0f}px;--dy:{-R.uniform(40, 120):.0f}px;{anim("burst", R.uniform(1.6, 2.6), 1.35 + t * 1.6, "1", "ease-out", more=" both")}">'
                f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="url(#bub)" stroke="#e8fcff" stroke-width=".6" stroke-opacity=".8"/>'
                f'<circle cx="{x - r * .35:.1f}" cy="{y - r * .35:.1f}" r="{r * .3:.1f}" fill="#fff" opacity=".8"/></g>')
    g += bub
    fin = ('<path d="M-12 0C-8-4-5-12-2-18C0-11 3-4 8 0Z" fill="#cfe8f6"/><path d="M-22 1Q0-3 22 1" fill="none" stroke="#fff" stroke-width="1.2"/>'
           '<path d="M-30 4Q0 0 30 4" fill="none" stroke="#fff" stroke-width=".8" opacity=".6"/>')
    g += (f'<g style="{anim("corner", 1, 4.3, "1", "ease-out", more=" both")}"><g transform="translate(250 112)">'
          f'<ellipse rx="34" ry="8" fill="none" stroke="#dff8ff" stroke-width=".8" stroke-dasharray="6 8"/>'
          f'<g style="{anim("circ", 9, 0, timing="linear")}"><g transform="translate(30 0) scale(.8)">{fin}</g></g></g></g>')
    return g


# ── Bandeau : le grand bleu, rayons depuis la surface, requin héros au centre, silhouettes lointaines, neige marine
def banner():
    R = random.Random(6)
    d = (shark_defs("n") + BUB
         + lg("nsea", [(0, "#4ad0f0"), (.25, "#1a86c4"), (.6, "#0a4a86"), (1, "#031a3a")])
         + lg("nray", [(0, "#e8fdff", .55), (1, "#9fe6ff", 0)]) + rg("nglow", [(0, "#bff4ff", .55), (1, "#4ad0f0", 0)])
         + lg("nsand", [(0, "#2a4a6a"), (1, "#0a1a30")]))
    css = ("@keyframes shim{0%,100%{opacity:.4}50%{opacity:1}}@keyframes cau{from{transform:translateX(0)}to{transform:translateX(-100px)}}"
           "@keyframes bob{0%,100%{transform:translate(400px,124px) rotate(-3deg)}50%{transform:translate(408px,116px) rotate(-1deg)}}"
           "@keyframes far{from{transform:translateX(900px)}to{transform:translateX(-200px)}}"
           "@keyframes snow{0%{transform:translate(0,0);opacity:0}20%{opacity:.8}100%{transform:translate(-20px,60px);opacity:0}}" + RISE)
    g = f"<style>{css}</style><defs>{d}</defs>" + '<rect width="800" height="240" fill="url(#nsea)"/>'
    g += '<ellipse cx="400" cy="0" rx="420" ry="120" fill="url(#nglow)"/>'
    rays = "".join(f'<path d="M{x} 0L{x + w} 0L{x + w + k} 240L{x + k - w * 1.6} 240Z" fill="url(#nray)" style="{anim("shim", 3 + i * .6, -i)}"/>'
                   for i, (x, w, k) in enumerate(((120, 24, 60), (240, 12, 40), (330, 30, 30), (430, 16, -10), (520, 26, -40), (650, 14, -70))))
    g += f'<g opacity=".7">{rays}</g>'
    net = "".join(f'<path d="M-20 {y}' + "".join(f"Q{x - 20} {y + R.uniform(-7, 7):.0f} {x} {y + R.uniform(-3, 3):.0f}" for x in range(20, 940, 40))
                  + f'" fill="none" stroke="#e8fdff" stroke-width="{w}" opacity="{o}"/>' for y, w, o in ((6, 1.6, .8), (16, 1.1, .5), (26, .8, .35)))
    g += f'<g style="{anim("cau", 8, 0, timing="linear")}">{net}</g>'
    g += '<path d="M0 220Q120 200 260 214T520 210T800 216V240H0Z" fill="url(#nsand)"/>'
    for i, (y, s, dur, dl) in enumerate(((70, .55, 40, 0), (96, .4, 52, 20), (54, .32, 60, 34))):
        g += (f'<g style="{anim("far", dur, -dl, timing="linear")}"><g transform="translate(0 {y}) scale(-{s} {s})" opacity="{.5 - i * .1:.1f}" '
              f'style="filter:brightness(.25) saturate(.5) blur({1 + i}px)"><use href="#nshark"/></g></g>')
    g += f'<g style="{anim("bob", 7)}"><g transform="scale(2.5)"><use href="#nshark"/></g></g>'
    g += bubbles(R, 12, 520, 560, 110, 150, 1, 3, 90, (3, 5))
    for i in range(30):
        g += (f'<circle cx="{R.uniform(0, 800):.0f}" cy="{R.uniform(20, 200):.0f}" r="{R.uniform(.6, 1.6):.1f}" fill="#dff8ff" '
              f'style="{anim("snow", R.uniform(5, 9), -R.uniform(0, 9), timing="linear")}"/>')
    return g


def cursor():
    """Aileron qui fend une petite vague : aileron en 3 tons, lumière de bord sur le bord d'attaque, vague bleue à crête d'écume, embruns."""
    return ('<defs><linearGradient id="rqcf" x1="0" y1="0" x2="1" y2=".4"><stop offset="0" stop-color="#16263a"/><stop offset=".55" stop-color="#3c5a76"/>'
            '<stop offset="1" stop-color="#8eaac0"/></linearGradient><linearGradient id="rqcw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5fd0f4"/>'
            '<stop offset=".5" stop-color="#1f86c8"/><stop offset="1" stop-color="#0c3f7a"/></linearGradient></defs>'
            '<g stroke="none">'
            '<path d="M2.5 2.5C10 5.6 19 11.4 24.4 20.4L8.4 20.4C9.6 14.6 7.8 8.4 2.5 2.5Z" fill="url(#rqcf)" stroke="#0a1622" stroke-width="1.1" stroke-linejoin="round"/>'
            '<path d="M4.6 3.8C11 7.2 18.4 12.4 22.6 19.4" fill="none" stroke="#d6ecf8" stroke-width="1.2" stroke-linecap="round" opacity=".9"/>'
            '<path d="M5 5.4C8 9.4 9.4 14 9.2 19" fill="none" stroke="#0a1622" stroke-width=".8" opacity=".5"/>'
            '<path d="M.8 22.2C4 20 7.4 20.6 10.4 19.6C14.6 18.2 19.6 18.4 23.4 19.4C25.4 17.6 27.4 18.4 27.4 20.6C27.4 24.6 22 27 14 27C7 27 1 25.6.8 22.2Z" '
            'fill="url(#rqcw)" stroke="#06223e" stroke-width="1"/>'
            '<path d="M2.2 21.8C5.4 20.6 8.4 21 11 20.2C15 19 19.6 19.2 23.6 20.4C24.8 19.2 26.2 19.4 26.4 20.6" fill="none" stroke="#f2fdff" stroke-width="1.4" stroke-linecap="round"/>'
            '<circle cx="26" cy="15.6" r=".9" fill="#f2fdff"/><circle cx="24.4" cy="14.2" r=".6" fill="#f2fdff"/><circle cx="27" cy="13" r=".5" fill="#bff4ff"/>'
            '<path d="M5 24.4Q10 23 15 24.2" fill="none" stroke="#9fe6ff" stroke-width=".8" stroke-linecap="round" opacity=".8"/></g>')


def wake(k):
    """Sillage orienté vers la droite : vague d'étrave en V, écume, petites bulles."""
    a = .9 if k else .7
    return raw(f'<path d="M30 12Q18 4 2 1M30 12Q18 20 2 23" fill="none" stroke="#e8fcff" stroke-width="2.4" stroke-linecap="round" opacity="{a}"/>'
               '<path d="M24 12Q14 7 4 6M24 12Q14 17 4 18" fill="none" stroke="#7fd6ff" stroke-width="1.6" stroke-linecap="round" opacity=".8"/>'
               + ('<circle cx="10" cy="12" r="1.6" fill="none" stroke="#dff8ff" stroke-width=".8"/><circle cx="16" cy="10" r="1" fill="#dff8ff"/>' if k else
                  '<circle cx="14" cy="13.4" r="1.3" fill="none" stroke="#dff8ff" stroke-width=".8"/><circle cx="7" cy="11" r=".9" fill="#dff8ff"/>'),
               "0 0 32 24")


# ════════════════ v4 : carte de profil « Le grand bleu » et effet « L'aileron » ════════════════
from v4kit_d import DROP_KF, blurf, drops, fx_css, g, kf, loop, noise, once, pcard_css, puff, ridge, wave_line  # noqa: E402

HAZE = '<filter id="hz"><feColorMatrix values=".62 0 0 0 0  0 .66 0 0 .08  0 0 .66 0 .17  0 0 0 1 0"/><feGaussianBlur stdDeviation=".5"/></filter>'
SIL = f'<g id="sil" fill="#082236"><path d="{BODY}"/><path d="{DORSAL}"/><path d="{PEC}"/><path d="{PELV}"/><path d="{DORS2}"/></g>'


def fish(x, y, s, a, c="#cfe2ee"):
    return (f'<g transform="translate({f(x)} {f(y)}) rotate({f(a)}) scale({f(s)})"><path d="M-6 0C-3-2.4 3-2.6 6 0C3 2.4-3 2.4-6 0Z" fill="{c}"/>'
            f'<path d="M-5.4 0L-9-2.6L-8.2 0L-9 2.6Z" fill="{c}"/><path d="M-4-.6C0-1.4 3-1.2 5.4-.2" stroke="#fff" stroke-width=".6" fill="none" opacity=".8"/></g>')


def pc_top():
    """Le grand bleu vu à 10 m : plafond d'eau, rayons, banc de sardines en boule à gauche,
    grand blanc qui le guette (voilé par la profondeur), récifs en silhouettes, neige marine."""
    R = random.Random(41)
    d = (lg("ps", [(0, "#bff3ff"), (.1, "#3fb4e2"), (.38, "#0f6ea8"), (.75, "#073a66"), (1, "#041d36")])
         + lg("pr", [(0, "#e8fdff", .5), (1, "#9fe6ff", 0)]) + rg("pw", [(0, "#f4feff", .95), (.5, "#9fe6ff", .4), (1, "#3fb4e2", 0)])
         + HAZE + shark_defs("p") + blurf("b1", 1.4) + blurf("b3", 3)
         + noise("gr", .9, 2, 4, "0 0 0 0 .8  0 0 0 0 .95  0 0 0 0 1  0 0 0 .09 0"))
    out = f"<defs>{d}</defs><rect width='440' height='240' fill='url(#ps)'/>"
    out += '<ellipse cx="250" cy="-6" rx="200" ry="42" fill="url(#pw)"/>'
    for row, (y, w, o) in enumerate(((5, 1.5, .85), (12, 1.1, .6), (20, .8, .45), (29, .6, .3))):
        dd = f"M-10 {y}" + "".join(f"Q{x - 9} {y + R.uniform(-4, 4) * (1 - row * .2):.1f} {x} {y + R.uniform(-2, 2):.1f}" for x in range(8, 470, 18))
        out += f'<path d="{dd}" fill="none" stroke="#effdff" stroke-width="{w}" opacity="{o}"/>'
    out += "".join(f'<path d="M{x} 0h{w}l{k + w} 240h-{w * 2.2}Z" fill="url(#pr)" opacity="{o}"/>'
                   for x, w, k, o in ((150, 16, 30, .5), (205, 8, 20, .35), (250, 26, 6, .55), (310, 10, -16, .35), (352, 18, -36, .4)))
    out += f'<path d="{ridge(R, -10, 160, 196, 16, 14, 260)}" fill="#0a3558" opacity=".7" filter="url(#b3)"/>'
    out += f'<path d="{ridge(R, 300, 450, 184, 22, 12, 260)}" fill="#0a3558" opacity=".75" filter="url(#b3)"/>'
    ball = ""
    for i in range(64):
        a = R.uniform(0, 6.28)
        rr = 10 + 34 * math.sqrt(R.random())
        x, y = 96 + rr * math.cos(a) * 1.3, 80 + rr * math.sin(a) * .75
        far = rr > 30
        ball += fish(x, y, R.uniform(.9, 1.35) * (.8 if far else 1), math.degrees(a) + 90 + R.uniform(-15, 15), R.choice(("#5a7a92", "#46667e")) if far else R.choice(("#c8dcea", "#e6f2f8", "#a6c0d2")))
    out += f'<ellipse cx="96" cy="80" rx="60" ry="36" fill="#063a62" opacity=".35" filter="url(#b3)"/><g>{ball}</g>'
    out += (f'<g filter="url(#hz)"><g transform="translate(300 128) scale(-1.55 1.55) rotate(6)"><use href="#pshark"/></g></g>'
            '<ellipse cx="300" cy="186" rx="80" ry="7" fill="#021428" opacity=".25" filter="url(#b3)"/>')
    rock = ('<path d="M330 240C334 214 344 200 362 196C372 186 392 184 404 192C420 190 436 200 446 214V240Z" fill="#06223a"/>'
            '<path d="M346 206C360 200 380 198 398 202M356 220C372 214 396 214 420 220" stroke="#1d5478" stroke-width="1.4" fill="none" opacity=".7"/>'
            '<path d="M392 194C390 176 380 166 372 160M392 194C396 178 406 170 414 166M386 182C380 178 376 172 370 172M402 180C410 176 414 170 420 170" '
            'stroke="#c4566a" stroke-width="1.6" fill="none" stroke-linecap="round" opacity=".8"/>')
    out += rock
    out += "".join(f'<circle cx="{R.uniform(0, 440):.0f}" cy="{R.uniform(30, 230):.0f}" r="{R.uniform(.4, 1.3):.1f}" fill="#e8fcff" opacity="{R.uniform(.3, .8):.2f}"/>' for _ in range(70))
    out += "<rect width='440' height='240' filter='url(#gr)'/>"
    return out


def pc_tex():
    """Bas de carte : eau profonde, voile de caustiques à peine visible, grain."""
    d = (noise("ca", ".011 .028", 2, 7, "0 0 0 0 .6  0 0 0 0 .9  0 0 0 0 1  -5 0 0 0 .55", "turbulence")
         + noise("gn", .8, 2, 2, "0 0 0 0 .5  0 0 0 0 .8  0 0 0 0 1  0 0 0 .07 0")
         + lg("dp", [(0, "#0a2d4c"), (.45, "#061a2e"), (1, "#030c18")]) + lg("mk", [(0, "#fff", .9), (.6, "#fff", .2), (1, "#fff", 0)])
         + '<mask id="m"><rect width="440" height="400" fill="url(#mk)"/></mask>')
    return (f"<defs>{d}</defs><rect width='440' height='400' fill='url(#dp)'/>"
            "<g mask='url(#m)' opacity='.35'><rect width='440' height='400' filter='url(#ca)'/></g><rect width='440' height='400' filter='url(#gn)'/>")


def pc_detail():
    """Ancre ancienne couchée dans le sable, chaîne, anatifes, dent de requin, algue."""
    d = (lg("rs", [(0, "#8a5a3a"), (.5, "#4a2c1c"), (1, "#24140c")], 0, 0, 1, 1) + lg("sd", [(0, "#3a4a58"), (1, "#141c26")])
         + lg("kl", [(0, "#3a7a5a"), (1, "#0e2a22")]) + lg("tt", [(0, "#f4ecd8"), (1, "#9a8a68")]))
    out = f"<defs>{d}</defs>"
    out += '<path d="M150 18C142 44 156 64 146 92C142 104 148 118 146 140" stroke="url(#kl)" stroke-width="5" fill="none" stroke-linecap="round"/>'
    out += '<path d="M162 40C156 62 170 84 160 108C156 118 160 130 158 140" stroke="url(#kl)" stroke-width="3.6" fill="none" stroke-linecap="round" opacity=".8"/>'
    out += '<path d="M0 140C30 116 80 110 120 116C150 120 180 112 200 118V140Z" fill="url(#sd)"/>'
    anc = ('<path d="M-3-52h6v62h-6Z" fill="url(#rs)"/><rect x="-22" y="-46" width="44" height="6" rx="3" fill="#3a2214"/><rect x="-22" y="-46" width="44" height="2" rx="1" fill="#9a6a44" opacity=".7"/>'
           '<circle cy="-60" r="8" fill="none" stroke="#5a3824" stroke-width="3.4"/><circle cy="-60" r="8" fill="none" stroke="#a87650" stroke-width="1" stroke-dasharray="6 10" opacity=".7"/>'
           '<path d="M-32 0C-30 16-16 24 0 24C16 24 30 16 32 0" fill="none" stroke="url(#rs)" stroke-width="6" stroke-linecap="round"/>'
           '<path d="M-38-6L-30 4L-24-4ZM38-6L30 4L24-4Z" fill="#4a2c1c" stroke="#24140c" stroke-width=".8"/>'
           '<path d="M-26 6C-20 16-10 20 0 20" fill="none" stroke="#b07a52" stroke-width="1.2" opacity=".6"/>'
           + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#d8d0c0" stroke="#6a6050" stroke-width=".4"/>' for x, y, r in ((2, -20, 1.6), (-1, -14, 1.2), (24, 10, 1.4), (-22, 14, 1.3), (1, -30, 1))))
    out += f'<g transform="translate(92 112) rotate(-62)">{anc}</g>'
    out += "".join(f'<ellipse cx="{f(30 + i * 6.4)}" cy="{f(122 - i * 1.6 + (i % 2) * 2)}" rx="3.6" ry="2.2" fill="none" stroke="#5a3a26" stroke-width="1.6"/>' for i in range(8))
    out += '<g transform="translate(176 126) rotate(14)"><path d="M-6 4C-4-2-2-9 0-14C2-9 4-2 6 4C2 2.6-2 2.6-6 4Z" fill="url(#tt)" stroke="#5a4a30" stroke-width=".5"/><path d="M-2.6 0L-.6-10" stroke="#fff" stroke-width=".8" opacity=".8"/></g>'
    out += '<path d="M0 140C30 126 80 122 120 126C150 128 180 124 200 128V140Z" fill="#0c141e" opacity=".8"/>'
    return out


def pc_over():
    """Voile animé : caustiques qui glissent sur le haut, rares bulles."""
    R = random.Random(13)
    css = (kf("c1", (0, "transform:translateX(0)"), (100, "transform:translateX(-90px)")) + kf("c2", (0, "transform:translateX(-90px)"), (100, "transform:translateX(0)"))
           + kf("bu", (0, "transform:translateY(0);opacity:0"), (12, "opacity:.8"), (100, "transform:translateY(-200px);opacity:0")))
    net = ""
    for y in range(20, 200, 34):
        net += f'<path d="M-20 {y}' + "".join(f"Q{x - 15} {y + R.uniform(-12, 12):.0f} {x} {y + R.uniform(-5, 5):.0f}" for x in range(10, 580, 30)) + '" fill="none" stroke="#dffaff" stroke-width="1.2"/>'
    bub = "".join(f'<g style="{loop("bu", R.uniform(6, 9), -R.uniform(0, 9), "linear")}"><circle cx="{R.uniform(180, 420):.0f}" cy="{R.uniform(180, 240):.0f}" r="{R.uniform(1, 2.4):.1f}" fill="none" stroke="#dffaff" stroke-width=".7"/></g>' for _ in range(6))
    return (f"<style>{css}</style><g opacity='.08' style='{loop('c1', 14, 0, 'linear')}'>{net}</g>"
            f"<g opacity='.06' transform='translate(0 14)'><g style='{loop('c2', 19, 0, 'linear')}'>{net}</g></g>{bub}")


def fx_v4():
    """Acte 1 : la ligne d'eau se tend, l'eau se teinte. Acte 2 : l'aileron sort à droite, fend la surface vers la gauche
    (sillage en V, embruns), le corps sombre passe dessous ; il plonge, la queue claque, gerbe d'eau.
    Acte 3 : ronds dans l'eau, l'eau se referme et s'efface ; reste un petit aileron qui tourne en haut à droite."""
    R = random.Random(5)
    SY = 118
    d = (shark_defs("e") + SIL + blurf("bl", 2.4)
         + lg("wb", [(0, "#4ac4ee", .55), (.3, "#0e6aa4", .45), (1, "#04294a", 0)])
         + lg("wr", [(0, "#dffaff", .35), (1, "#9fe6ff", 0)]) + lg("cw", [(0, "#ffffff"), (.6, "#dffaff", .9), (1, "#7fd6ff", .5)]) + lg("fo", [(0, "#fff", .95), (.5, "#e8fcff", .6), (1, "#bff3ff", 0)], 0, 0, 1, 0)
         + f'<clipPath id="ab"><rect x="-50" y="-50" width="460" height="{SY + 51}"/></clipPath>'
         + f'<clipPath id="bw"><rect x="-50" y="{SY + 1}" width="460" height="300"/></clipPath>')
    css = (kf("wi", (0, "opacity:0"), (100, "opacity:1")) + kf("wo", (0, "opacity:1"), (100, "opacity:0"))
           + kf("sl", (0, "transform:scaleX(0);opacity:0"), (100, "transform:scaleX(1);opacity:1"))
           + kf("sw", (0, "transform:translate(330px,46px)"), (14, "transform:translate(296px,0)"), (68, "transform:translate(118px,0)"),
                (84, "transform:translate(84px,26px)"), (100, "transform:translate(56px,96px)"))
           + kf("dv", (0, "transform:rotate(0)"), (68, "transform:rotate(0)"), (100, "transform:rotate(-30deg)"))
           + kf("tl", (0, "transform:translate(0,40px) rotate(18deg);opacity:0"), (20, "opacity:1"), (55, "transform:translate(0,0) rotate(-10deg)"),
                (80, "transform:translate(0,4px) rotate(10deg);opacity:1"), (100, "transform:translate(0,46px) rotate(30deg);opacity:0"))
           + kf("rp", (0, "transform:scale(.15);opacity:0"), (15, "opacity:.9"), (100, "transform:scale(1.6);opacity:0"))
           + kf("sp", (0, "transform:translateY(0);opacity:1"), (100, "transform:translateY(-8px);opacity:0"))
           + kf("cr", (0, "transform:scale(.4,0);opacity:0"), (12, "opacity:1"), (40, "transform:scale(1,1);opacity:1"), (100, "transform:scale(1.25,.5);opacity:0"))
           + kf("cn", (0, "opacity:0"), (100, "opacity:.28")) + kf("ci", (0, "transform:rotate(0)"), (100, "transform:rotate(1turn)"))
           + DROP_KF)
    out = f"<style>{css}</style><defs>{d}</defs>"
    water = (f'<rect x="-10" y="{SY}" width="380" height="150" fill="url(#wb)"/>'
             + "".join(f'<path d="M{x} {SY}h{w}l{k} 130h-{w * 2}Z" fill="url(#wr)"/>' for x, w, k in ((60, 10, 30), (150, 18, 20), (240, 8, 14), (300, 16, -10))))
    out += g(g(water, once("wo", 1, 4.1)), once("wi", .8, 0))
    surf = (f'<path d="{wave_line(-10, 370, SY, 1.6, 22)}" fill="none" stroke="#f4feff" stroke-width="1.6"/>'
            f'<path d="{wave_line(-10, 370, SY + 3, 1.2, 30)}" fill="none" stroke="#bff3ff" stroke-width=".8" opacity=".7"/>')
    out += g(g(surf, once("wo", 1, 4.4)), once("sl", .9, .1, "cubic-bezier(.3,.7,.3,1)", "360px 118px"))
    sh = g(g('<use href="#eshark"/>', "", "scale(-1.6 1.6)"), once("dv", 3.3, .7, "linear", "0px 0px"))
    shd = g(g('<use href="#sil" filter="url(#bl)" opacity=".75"/>', "", "scale(-1.6 1.6)"), once("dv", 3.3, .7, "linear", "0px 0px"))
    wake = ('<path d="M-12 0C-6-6 6-7 14-3C30-5 52-4 70-1C52 2 30 4 14 3C4 5-6 4-12 0Z" fill="url(#fo)"/>'
            '<path d="M10-2C28-5 46-9 64-14" fill="none" stroke="url(#fo)" stroke-width="1.6" stroke-linecap="round"/>'
            '<path d="M10 2C30 4 50 7 70 11" fill="none" stroke="url(#fo)" stroke-width="1.4" stroke-linecap="round"/>'
            '<path d="M-12 0C-10-4-6-7-2-8C-4-5-6-3-6 0Z" fill="#fff"/>'
            + "".join(f'<circle cx="{14 + i * 7}" cy="{(-1) ** i * 1.4:.1f}" r="{1.6 - i * .15:.1f}" fill="#fff" opacity="{.9 - i * .1:.1f}"/>' for i in range(8)))
    spray = "".join(f'<g style="{loop("sp", R.uniform(.4, .7), -R.uniform(0, .7), "ease-out")}"><circle cx="{R.uniform(-4, 22):.0f}" cy="{R.uniform(-9, -2):.0f}" r="{R.uniform(.7, 1.6):.1f}" fill="#fff"/></g>' for _ in range(9))
    mv = once("sw", 3.3, .7, "cubic-bezier(.45,.1,.6,1)")
    out += f'<g clip-path="url(#bw)">{g(g(shd, "", f"translate(0 {SY + 14})"), mv)}</g>'
    out += f'<g clip-path="url(#ab)">{g(g(sh, "", f"translate(0 {SY + 14})"), mv)}</g>'
    out += g(g(g(wake + spray, "", f"translate(-8 {SY})"), once("wo", .5, 3.0)), mv)
    crown = ""
    for i in range(11):
        t = i / 10
        x = 140 + (t - .5) * 50
        h = 16 + 30 * math.sin(math.pi * t) * R.uniform(.7, 1.1)
        lean = (t - .5) * 22
        crown += (f'<path d="M{P(x - 3.4, SY)}C{P(x - 2, SY - h * .5)} {P(x + lean - 1.2, SY - h * .8)} {P(x + lean, SY - h)}'
                  f'C{P(x + lean + 1.2, SY - h * .8)} {P(x + 2, SY - h * .5)} {P(x + 3.4, SY)}Z" fill="url(#cw)"/>'
                  f'<circle cx="{f(x + lean * 1.15)}" cy="{f(SY - h - 3)}" r="{f(R.uniform(1.2, 2))}" fill="#f4feff"/>')
    crown += f'<ellipse cx="140" cy="{SY}" rx="30" ry="4" fill="#fff" opacity=".9"/>'
    out += g(crown, once("cr", 1, 3.6, "ease-out", f"140px {SY}px"))
    out += drops(R, 18, 140, SY - 10, 50, 50, .8, 2.2, "#f4feff", 1.1, 3.75)
    out += "".join(g(f'<ellipse cx="140" cy="{SY}" rx="44" ry="7" fill="none" stroke="#f4feff" stroke-width="{1.4 - i * .3:.1f}"/>', once("rp", 1.4, 3.9 + i * .3, "ease-out", f"140px {SY}px")) for i in range(3))
    fin = ('<path d="M-8 0C-5-3-3-9-1-13C1-8 3-3 6 0Z" fill="#cfe8f6"/><path d="M-14 1Q0-2 14 1" fill="none" stroke="#fff" stroke-width="1"/>')
    rest = (f'<ellipse rx="22" ry="5" fill="none" stroke="#dff8ff" stroke-width=".8" stroke-dasharray="5 6"/>'
            + g(g(fin, "", "translate(20 0)"), loop("ci", 9, 0, "linear", "0px 0px")))
    out += g(g(rest, "", "translate(302 54)"), once("cn", 1, 4.8))
    return out


def build():
    return {
        "css": "\n".join([
            frame_css("rq-machoire", frame(), "#4ad0f066", 26),
            pframe_css("rq-dents", top_piece(), f"0 0 {W} {H}",
                       f"{svg(side_stream(), '0 0 50 230')} right 2px top 18%/11% auto,{svg(bottom_piece(), '0 0 120 70')} right 4px bottom 4px/30% auto",
                       "#4ad0f033", "#4ad0f022"),
            fx_css("rq-aileron", fx_v4()),
            pcard_css("rq-abysses", pc_top(), pc_tex(), pc_detail(), pc_over(), "#04121f", detail_size="auto 34%"),
            banner_css("rq-abysses", banner()),
            name_css("rq-abyssal", "#9feaff", [(3, "#1b9ad6"), (10, "#1b78c0bb"), (22, "#0a4a86aa")]),
        ]),
        "curs": {"rq-aileron": [cursor(), 3, 3]},
        "trails": {"rq-bulles": {"sprites": [wake(1), wake(0)], "size": [12, 18], "vx": [0, 0], "vy": [0, 0], "life": [450, 700],
                                 "orient": True, "seq": True, "shrink": 0, "alpha": .85}},
        "labels": {"frame": [["rq-machoire", "Grand blanc en orbite"]], "pframe": [["rq-dents", "Sous la surface"]],
                   "effect": [["rq-aileron", "L'aileron"]], "banner": [["rq-abysses", "Le grand bleu"]],
                   "pcard": [["rq-abysses", "Le grand bleu"]], "name": [["rq-abyssal", "Bleu abyssal"]], "cur": [["rq-aileron", "Aileron"]], "trail": [["rq-bulles", "Sillage d'aileron"]]},
        "packs": {"shark-attack": ["Requin", "Un grand blanc qui rôde, la surface vue d'en dessous et une attaque dans un nuage de bulles."]},
        "hero": {"requin": ["bn-rq-abysses", "Nouveau"]},
        "en": {"Grand blanc en orbite": "Orbiting great white", "Sous la surface": "Beneath the surface", "L'aileron": "The fin",
               "Le grand bleu": "The deep blue", "Bleu abyssal": "Abyssal blue", "Aileron": "Shark fin", "Sillage d'aileron": "Fin wake", "Nouveau": "New",
               "Un grand blanc qui rôde, la surface vue d'en dessous et une attaque dans un nuage de bulles.":
                   "A prowling great white, the surface seen from below and a strike in a cloud of bubbles."},
    }


if __name__ == "__main__":
    write("shark-attack", "pack_shark_attack.py", build())
