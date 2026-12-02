"""Pack « Mélodie des sirènes » (v3) : diadème de nacre, récif de corail avec coquille qui chante, dauphins qui sautent dans une vague, lagon au couchant.

Créations originales (dessins faits pour TikWave). Lancer : .venv/Scripts/python.exe tools/pack_mermaid_melodies.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_a import G, P, anim, banner_css, crm, f, frame_css, lg, name_css, pfx_css, pframe_css, pol, raw, rg, svg, unit, use, write  # noqa: E402

# ── Dauphin de profil (nez à droite, longueur 100)
DOLPHIN = ("M51 2.4C48 1.4 45 .6 42-.6C39-5 33-8.6 22-10C12-11-2-10-14-8C-26-6-36-3-43-1L-54-12C-53-6-50-2-47.6 0C-50 2-53 6-54 11L-43 2"
           "C-34 5-22 8-8 9C6 10 22 9.4 32 7C40 5.4 46 4 51 2.4Z")
DORSAL = "M8-10.4C5-15-1-21-6-23.6C-4.4-19-4-14-7.4-9.6Z"
FLIP = "M18 7.6C14 12 10 16 4.4 18.6C10 18.4 17 14 23 8.4Z"
BELLY = "M52 3C44 4.6 36 5.4 28 4.6C16 4 4 4.2-10 3.4C-24 2.6-36 1-46 .4V20H52Z"


def dolphin_defs(p):
    d = (lg(p + "db", [(0, "#4f6f9e"), (.4, "#7d9cc8"), (.75, "#c3d4ee"), (1, "#e6eefa")], 0, 0, 0, 1)
         + lg(p + "dn", [(0, "#ffd6ef", 0), (.5, "#ffd6ef", .55), (.75, "#c8f4ff", .5), (1, "#c8f4ff", 0)], 0, 0, 1, 0)
         + lg(p + "dv", [(0, "#fbfdff"), (1, "#d6e2f2")], 0, 0, 0, 1) + f'<clipPath id="{p}dc"><path d="{DOLPHIN}"/></clipPath>')
    g = (f'<path d="{DORSAL}" fill="#4a6a98" stroke="#22365c" stroke-width=".5"/>'
         f'<path d="{DOLPHIN}" fill="url(#{p}db)"/>'
         f'<g clip-path="url(#{p}dc)"><path d="{BELLY}" fill="url(#{p}dv)"/><path d="M48-2C30-12-10-11-40-3" fill="none" stroke="url(#{p}dn)" stroke-width="4"/>'
         '<path d="M44-2.4C34-9 10-10.6-30-5" fill="none" stroke="#fff" stroke-width=".9" opacity=".7"/></g>'
         f'<path d="{DOLPHIN}" fill="none" stroke="#22365c" stroke-width=".55" stroke-opacity=".8"/>'
         '<path d="M50.4 2.6C46 3.8 42 4.2 39 3.6" fill="none" stroke="#22365c" stroke-width=".55"/>'
         '<circle cx="36.4" cy="-1.4" r="1.1" fill="#101828"/><circle cx="36.7" cy="-1.8" r=".35" fill="#fff"/>'
         f'<path d="{FLIP}" fill="#5f7fae" stroke="#22365c" stroke-width=".45"/>')
    return d + f'<g id="{p}dolphin">{g}</g>'


NACRE = [(0, "#ffffff"), (.3, "#ffe0f2"), (.55, "#d8e6ff"), (.8, "#dafff0"), (1, "#c6a8e8")]


def pearl_defs(p):
    return (rg(p + "pe", [(0, "#ffffff"), (.35, "#fbeefa"), (.7, "#e2d4f2"), (1, "#9a86c4")], .35, .3, .75)
            + f'<g id="{p}pearl"><circle r="1" fill="url(#{p}pe)"/><circle cx="-.35" cy="-.38" r=".26" fill="#fff"/></g>')


def shell_defs(p):
    """Coquille Saint-Jacques nacrée (largeur 2, base en bas)."""
    ribs = "".join(f'<path d="M0 .78L{pol(a, 1.06, 0, .78)[0]:.3f} {pol(a, 1.06, 0, .78)[1]:.3f}" stroke="#b07ab8" stroke-width=".035" opacity=".55"/>' for a in range(-64, 65, 16))
    d = (lg(p + "sh", NACRE, 0, 0, 1, 1) + lg(p + "sh2", [(0, "#ffd0e8"), (1, "#b48ad8")], 0, 0, 0, 1))
    body = (f'<path d="M-1-.04C-.9-.6-.5-1-0-1.04C.5-1 .9-.6 1-.04C.7.3.3.64 0 .8C-.3.64-.7.3-1-.04Z" fill="url(#{p}sh)" stroke="#8a5aa8" stroke-width=".04"/>'
            + ribs + f'<path d="M-.3.62L-.44.94H.44L.3.62Z" fill="url(#{p}sh2)" stroke="#8a5aa8" stroke-width=".035"/>'
            '<path d="M-.66-.56C-.4-.84 0-.9.3-.84" fill="none" stroke="#fff" stroke-width=".08" stroke-linecap="round" opacity=".85"/>')
    return d + unit(f"{p}shell", body)


SHINE = "@keyframes shine{0%,70%{transform:translateX(-60px)}100%{transform:translateX(160px)}}@keyframes sw{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg)}}"


def note(x, y, s, col="#ffe6a8", kind=0):
    """Note de musique (croche ou double croche)."""
    if kind:
        g = ('<ellipse cx="-3" cy="6" rx="2.4" ry="1.7" transform="rotate(-20 -3 6)"/><ellipse cx="4" cy="4.4" rx="2.4" ry="1.7" transform="rotate(-20 4 4.4)"/>'
             '<path d="M-.8 5.6V-6L6.2-7.6V4" fill="none" stroke-width="1.1"/><path d="M-.8-6L6.2-7.6V-5.4L-.8-3.8Z"/>')
    else:
        g = '<ellipse cx="-1.6" cy="5.4" rx="2.6" ry="1.8" transform="rotate(-20 -1.6 5.4)"/><path d="M.6 5V-7Q4-5 5-1" fill="none" stroke-width="1.1"/>'
    return G(f'<g fill="{col}" stroke="{col}" stroke-linecap="round">{g}</g>', x, y, s)


# ── Décoration d'avatar : diadème de nacre (coquille au centre, perles qui pendent sur les côtés, étoile de mer), reflet qui passe
def frame():
    css = SHINE + "@keyframes drip{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}"
    d = (shell_defs("f") + pearl_defs("f") + lg("star", [(0, "#ffc0a0"), (1, "#e05a6a")], 0, 0, 1, 1)
         + lg("gl", [(0, "#fff", 0), (.5, "#fff", .85), (1, "#fff", 0)], 0, 0, 1, 0)
         + '<clipPath id="cr"><path d="M-6 30C10 4 30-8 50-8C70-8 90 4 106 30L100 34C84 12 68 4 50 4C32 4 16 12 0 34Z"/><circle cx="50" cy="-2" r="22"/></clipPath>')
    g = f"<style>{css}</style><defs>{d}</defs>"
    band = "M0 34C16 12 32 4 50 4C68 4 84 12 100 34"
    g += f'<path d="{band}" fill="none" stroke="#8a5aa8" stroke-width="3.4" stroke-linecap="round"/><path d="{band}" fill="none" stroke="#f6e6ff" stroke-width="1.6" stroke-linecap="round"/>'
    for i in range(-6, 7):
        if abs(i) < 2:
            continue
        t = (i + 6) / 12
        x, y = 50 + (t - .5) * 100, 4 + 30 * (2 * t - 1) ** 2
        g += use("fpearl", x, y - .4, 2.9 - abs(i) * .12)
    for side in (-1, 1):
        for k, (dx, ln) in enumerate(((24, 10), (32, 15), (40, 9))):
            x = 50 + side * dx
            y = 4 + 30 * (dx / 50) ** 2
            strand = "".join(use("fpearl", 0, j * 3.6, 1.9 - j * .15) for j in range(1, int(ln / 3) + 1))
            g += G(f'<g style="{anim("drip", 3 + k * .4, -k)}"><path d="M0 0V{ln}" stroke="#c8a8e0" stroke-width=".4"/>{strand}</g>', x, y + 1)
    g += use("fshell", 50, -6, 17)
    g += use("fpearl", 50, 2, 3.2)
    starp = "M0-7L1.8-2.2L7-2L3 1.2L4.4 6.4L0 3.4L-4.4 6.4L-3 1.2L-7-2L-1.8-2.2Z"
    g += G(f'<path d="{starp}" fill="url(#star)" stroke="#9a2a4a" stroke-width=".6" stroke-linejoin="round"/>'
           + "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r=".5" fill="#ffe8d8"/>' for x, y in ((0, -3.6), (2.6, -.8), (-2.6, -.8), (1.6, 2.6), (-1.6, 2.6))), 84, 10, 1.1, 20)
    g += f'<g clip-path="url(#cr)"><rect x="-30" y="-30" width="30" height="80" fill="url(#gl)" transform="rotate(20)" style="{anim("shine", 4.5, 0, timing="ease-in")}"/></g>'
    g += note(20, 2, .8, "#ffe6a8") + note(104, 14, .7, "#d8c6ff", 1)
    return g


# ── Cadre de profil : récif de corail en haut (gorgones, coraux, anémones, coquille ouverte qui chante des notes), fil de perles à droite
W, H = 440, 100


def coral(x, y, h, col, seed, w=6, hi="#ffe6f2"):
    """Corail branchu épais : corps, lumière de bord, bouts ronds plus clairs."""
    R = random.Random(seed)
    segs, tips = [], []

    def br(x0, y0, a, ln, ww, depth):
        x1, y1 = pol(a, ln, x0, y0)
        cx, cy = pol(a + R.uniform(-25, 25), ln * .5, x0, y0)
        segs.append((f"M{P(x0, y0)}Q{P(cx, cy)} {P(x1, y1)}", ww))
        if depth:
            for da in (-30, 28):
                br(x1, y1, a + da + R.uniform(-10, 10), ln * .72, ww * .72, depth - 1)
        else:
            tips.append((x1, y1, ww * .62))
    br(x, y, 180 + R.uniform(-15, 15), h * .42, w, 2)
    body = "".join(f'<path d="{d}" stroke-width="{f(ww)}"/>' for d, ww in segs)
    lite = "".join(f'<path d="{d}" stroke-width="{f(ww * .3)}" transform="translate(-{f(ww * .22)} 0)"/>' for d, ww in segs)
    return (f'<g fill="none" stroke-linecap="round"><g stroke="{col}">{body}</g><g stroke="{hi}" opacity=".55">{lite}</g></g>'
            + "".join(f'<circle cx="{f(a)}" cy="{f(b)}" r="{f(r)}" fill="{hi}" opacity=".9"/>' for a, b, r in tips))


def top_piece():
    R = random.Random(12)
    d = (shell_defs("t") + pearl_defs("t") + lg("tsea", [(0, "#4a2a7a", .9), (.5, "#6a3a9a", .45), (1, "#6a3a9a", 0)])
         + lg("tan", [(0, "#ff9ac8"), (1, "#ffd8ec")]) + rg("tglow", [(0, "#fff6d8", .8), (1, "#ffd6ef", 0)])
         + lg("tkelp", [(0, "#3aa88a"), (1, "#a8f0c8")]))
    css = (SHINE + "@keyframes up{0%{transform:translate(0,0) rotate(0);opacity:0}20%{opacity:1}100%{transform:translate(var(--dx),-46px) rotate(15deg);opacity:0}}"
           "@keyframes ten{0%,100%{transform:skewX(-8deg)}50%{transform:skewX(8deg)}}@keyframes open{0%,100%{transform:rotate(-26deg)}50%{transform:rotate(-34deg)}}")
    g = f"<style>{css}</style><defs>{d}</defs>"
    g += '<path d="M0 0H440V44Q400 62 350 50T250 60T150 48T60 62T0 52Z" fill="url(#tsea)"/>'
    # coraux arrière (sombres), coraux avant (vifs), gorgones en éventail
    back = "".join(coral(x, -4, R.uniform(50, 80), c, x, 5, '#b48ad8') for x, c in ((30, "#7a3a8a"), (150, "#6a3a8a"), (270, "#7a3a8a"), (380, "#6a3a8a")))
    g += f'<g style="filter:blur(.6px)" opacity=".7">{back}</g>'
    for x, sc, c in ((96, 1, "#ff7a9a"), (338, .9, "#ffa86a")):
        lat = "".join(f'<path d="M0 0L{P(*pol(a, 34, 0, 0))}"/>' for a in range(118, 243, 10))
        arcs = "".join(f'<path d="M{P(*pol(118, r_, 0, 0))}A{r_} {r_} 0 0 1 {P(*pol(242, r_, 0, 0))}"/>' for r_ in (12, 20, 28))
        g += G(f'<path d="M0 0L{P(*pol(118, 34, 0, 0))}A34 34 0 0 1 {P(*pol(242, 34, 0, 0))}Z" fill="{c}" opacity=".35"/>'
               f'<g fill="none" stroke="{c}" stroke-width="1.1">{lat}{arcs}</g>', x, -4, sc)
    for x, c in ((20, "#ff6f9e"), (66, "#ffb36a"), (128, "#ff8ab8"), (206, "#ff6f9e"), (300, "#f7a0ff"), (366, "#ff6f9e"), (420, "#ffb36a")):
        g += coral(x, -4, R.uniform(52, 76), c, x)
    # algues qui pendent
    for x, ln in ((44, 52), (176, 40), (408, 60)):
        g += (f'<path d="M{x} 0C{x - 6} {ln * .3:.0f} {x + 6} {ln * .6:.0f} {x - 2} {ln}C{x + 6} {ln * .6:.0f} {x + 2} {ln * .3:.0f} {x + 5} 0Z" fill="url(#tkelp)" '
              f'style="{anim("ten", 4 + x % 3, -(x % 4), origin=f"{x}px 0px")}"/>')
    # coquille ouverte qui « chante » : perle lumineuse, notes qui montent
    clam = (f'<ellipse cx="0" cy="6" rx="30" ry="22" fill="url(#tglow)"/>' + use("tshell", 0, 4, 14) + use("tpearl", 0, 14, 4.4))
    g += G(clam, 300, 16, 1.2)
    for i in range(5):
        g += (f'<g style="--dx:{R.uniform(-24, 24):.0f}px;{anim("up", R.uniform(3.4, 4.6), -i * .9, timing="ease-out")}">'
              + note(300 + R.uniform(-6, 6), 30, R.uniform(.7, 1), ("#ffe6a8", "#ffd6ef", "#c8f4ff")[i % 3], i % 2) + "</g>")
    for x, y, s in ((60, 30, 2.4), (156, 26, 2), (360, 34, 2.6), (420, 20, 2.2)):
        g += use("tpearl", x, y, s)
    return g


def side_pearls():
    d = pearl_defs("s")
    pts = [(34, 0), (28, 30), (33, 62), (25, 96), (29, 130)]
    path = crm(pts, False)
    out = f"<defs>{d}</defs>" + f'<path d="{path}" fill="none" stroke="#c8a8e0" stroke-width=".6"/>'
    for i in range(1, 34):
        t = i / 34
        seg = min(3, int(t * 4))
        u = t * 4 - seg
        x = pts[seg][0] + (pts[seg + 1][0] - pts[seg][0]) * u
        y = pts[seg][1] + (pts[seg + 1][1] - pts[seg][1]) * u
        out += use("spearl", x, y, 2.3 - t * 1.2)
    out += G(f'<g style="{anim("sw", 3)}"><path d="M0 0V8" stroke="#c8a8e0" stroke-width=".6"/>' + use("spearl", 0, 11, 3.4) + "</g>", 29, 130)
    return f"<style>{SHINE}</style>" + out


def bottom_piece():
    d = (lg("bco", NACRE, 0, 0, 1, 1) + lg("bst", [(0, "#ffc0a0"), (1, "#e05a6a")], 0, 0, 1, 1) + pearl_defs("b")
         + lg("bsand", [(0, "#f6dcc8"), (1, "#a87e9a")]))
    conch = ('<path d="M-22 4C-20-8-6-14 8-12C16-11 22-6 24 0C18 2 10 4 0 6C-8 7-16 7-22 4Z" fill="url(#bco)" stroke="#8a5aa8" stroke-width=".8"/>'
             '<path d="M8-12C10-16 14-18 18-17C16-14 14-12 12-11Z" fill="url(#bco)" stroke="#8a5aa8" stroke-width=".7"/>'
             '<path d="M-14 0C-8-6 4-8 14-5M-8 3C-2-1 8-2 18-1" fill="none" stroke="#b07ab8" stroke-width=".7" opacity=".7"/>'
             '<path d="M-16-2C-12-8-2-11 6-10" fill="none" stroke="#fff" stroke-width="1.4" stroke-linecap="round" opacity=".8"/>')
    star = ('<path d="M0-9L2.4-2.8L9-2.6L3.8 1.6L5.6 8.2L0 4.4L-5.6 8.2L-3.8 1.6L-9-2.6L-2.4-2.8Z" fill="url(#bst)" stroke="#9a2a4a" stroke-width=".7" stroke-linejoin="round"/>')
    return (f"<defs>{d}</defs>" + '<path d="M0 66Q30 52 64 54T120 58V66Z" fill="url(#bsand)"/>' + G(conch, 66, 50, 1, -8)
            + G(star, 30, 56, 1, 14) + use("bpearl", 98, 56, 3) + use("bpearl", 104, 59, 2))


# ── Effet : une vague roule en haut, deux dauphins sautent en arc dans des gerbes d'eau et de notes nacrées, puis calme
def scene():
    R = random.Random(14)
    d = (dolphin_defs("e") + pearl_defs("e") + lg("ewave", [(0, "#e8fcff"), (.3, "#9ae0f0"), (1, "#5a6ad0", 0)])
         + lg("ebow", [(0, "#ff9ac8", 0), (.2, "#ff9ac8", .5), (.4, "#ffe6a8", .5), (.6, "#a8f0c8", .5), (.8, "#a8c8ff", .5), (1, "#c8a8ff", 0)], 0, 0, 1, 0))
    css = ("@keyframes wave{0%{transform:translateX(320px);opacity:0}15%{opacity:1}85%{opacity:1}100%{transform:translateX(-330px);opacity:0}}"
           "@keyframes jump{0%{transform:translate(var(--x0),var(--y0)) rotate(-50deg);opacity:0}8%{opacity:1}50%{transform:translate(var(--x1),var(--y1)) rotate(0)}"
           "92%{opacity:1}100%{transform:translate(var(--x2),var(--y2)) rotate(50deg);opacity:0}}"
           "@keyframes splash{0%{transform:translate(0,0);opacity:0}10%{opacity:1}100%{transform:translate(var(--dx),var(--dy));opacity:0}}"
           "@keyframes bow{0%{opacity:0}30%{opacity:1}70%{opacity:.8}100%{opacity:0}}@keyframes corner{from{opacity:0}to{opacity:.3}}"
           "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}")
    g = f"<style>{css}</style><defs>{d}</defs>"
    g += f'<path d="M40 150A120 90 0 0 1 280 150" fill="none" stroke="url(#ebow)" stroke-width="16" style="{anim("bow", 3.4, .9, "1", "ease-in-out", more=" both")}"/>'
    crest = "M0 40" + "".join(f"Q{x + 25} {f(18 + 6 * math.sin(x))} {x + 50} 40" for x in range(0, 600, 50)) + "V70H0Z"
    curl = '<path d="M60 40C70 10 100 4 116 18C104 14 92 18 88 30Z" fill="#f4feff" opacity=".9"/>'
    g += f'<g style="{anim("wave", 3.4, .1, "1", "ease-in-out", more=" both")}"><g transform="translate(0 30)"><path d="{crest}" fill="url(#ewave)" opacity=".6"/>{curl}</g></g>'
    for k, (x0, y0, x1, y1, x2, y2, s, dl) in enumerate(((330, 170, 210, 60, 100, 170, 1.15, .9), (360, 200, 250, 96, 150, 200, .85, 1.4))):
        g += (f'<g style="--x0:{x0}px;--y0:{y0}px;--x1:{x1}px;--y1:{y1}px;--x2:{x2}px;--y2:{y2}px;{anim("jump", 2, dl, "1", "linear", more=" both")}">'
              f'<use href="#edolphin" transform="scale(-{s} {s})"/></g>')
        for i in range(14):
            sx, sy = (x0 - 20, y0 - 10) if i % 2 else (x2 + 10, y2 - 10)
            t0 = dl + (0 if i % 2 else 1.6)
            g += (f'<circle cx="{sx}" cy="{sy}" r="{R.uniform(1.2, 3):.1f}" fill="#f4feff" '
                  f'style="--dx:{R.uniform(-30, 30):.0f}px;--dy:{-R.uniform(20, 60):.0f}px;{anim("splash", R.uniform(.7, 1.1), t0, "1", "ease-out", more=" both")}"/>')
    for i in range(12):
        x, y = R.uniform(120, 300), R.uniform(70, 190)
        g += (f'<g style="--dx:{R.uniform(-30, 30):.0f}px;--dy:{-R.uniform(30, 70):.0f}px;{anim("splash", R.uniform(1.6, 2.4), 1.2 + R.uniform(0, 1.6), "1", "ease-out", more=" both")}">'
              + (note(x, y, R.uniform(.8, 1.2), ("#ffe6a8", "#ffd6ef", "#c8f4ff")[i % 3], i % 2) if i % 3 else use("epearl", x, y, R.uniform(2, 3.4))) + "</g>")
    g += (f'<g style="{anim("corner", 1, 4.4, "1", "ease-out", more=" both")}"><g style="{anim("bob", 3)}">'
          + note(266, 104, 1.1, "#ffe6a8") + use("epearl", 252, 116, 2.2) + "</g></g>")
    return g


# ── Bandeau : lagon au couchant pastel, falaises de nacre, dauphin qui jaillit au centre, éclats de lumière sur l'eau
def banner():
    R = random.Random(8)
    d = (dolphin_defs("n") + pearl_defs("n")
         + lg("sky", [(0, "#6a5ac8"), (.35, "#c88ad8"), (.7, "#ffb6c8"), (1, "#ffe0c0")])
         + lg("sea", [(0, "#b8a8f0"), (.3, "#7a8ae0"), (1, "#3a3a9a")]) + rg("sun", [(0, "#fffbe8", 1), (.2, "#fff0d0", .8), (1, "#ffb6c8", 0)])
         + lg("rock", [(0, "#d8b8e8"), (.6, "#8a6ab8"), (1, "#4a3a7a")], 0, 0, 1, 1)
         + lg("spl", [(0, "#ffffff"), (1, "#c8f4ff", .3)]))
    css = ("@keyframes leap{0%,100%{transform:translate(400px,148px) rotate(-26deg)}50%{transform:translate(404px,140px) rotate(-22deg)}}"
           "@keyframes glint{0%,100%{opacity:.15}50%{opacity:1}}@keyframes cl{from{transform:translateX(0)}to{transform:translateX(-80px)}}"
           "@keyframes drop{0%{transform:translate(0,0);opacity:1}100%{transform:translate(var(--dx),40px);opacity:0}}")
    g = f"<style>{css}</style><defs>{d}</defs>" + '<rect width="800" height="150" fill="url(#sky)"/>'
    g += '<circle cx="400" cy="134" r="200" fill="url(#sun)"/><circle cx="400" cy="138" r="30" fill="#fff8e8"/>'
    clouds = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#ffe8f4" opacity=".55"/>' for x, y, rx, ry in
                     ((120, 50, 70, 10), (180, 44, 40, 8), (620, 36, 80, 9), (690, 54, 50, 7), (900, 46, 70, 9)))
    g += f'<g style="{anim("cl", 30, 0, timing="linear")}">{clouds}</g>'
    g += '<rect y="140" width="800" height="100" fill="url(#sea)"/>'
    g += '<path d="M0 150L0 70Q20 50 40 64L60 40Q80 46 90 80L110 100L130 150Z" fill="url(#rock)"/><path d="M800 150V60Q770 44 750 70L730 56Q700 70 690 110L660 150Z" fill="url(#rock)"/>'
    g += '<path d="M0 150Q100 142 130 150M800 150Q700 142 660 150" fill="none" stroke="#fff" stroke-width="2" opacity=".6"/>'
    for i in range(30):
        x, y = 400 + R.uniform(-140, 140) * (1 + (R.random() * .5)), R.uniform(144, 230)
        w = R.uniform(6, 22) * (y - 130) / 60
        g += f'<path d="M{x - w:.0f} {y:.0f}h{2 * w:.0f}" stroke="#fff6e0" stroke-width="1.4" stroke-linecap="round" style="{anim("glint", R.uniform(1.6, 3.4), -R.uniform(0, 3))}"/>'
    g += '<ellipse cx="420" cy="196" rx="70" ry="10" fill="#fff" opacity=".5"/>'
    g += f'<g style="{anim("leap", 5)}"><g transform="scale(1.7)"><use href="#ndolphin"/></g></g>'
    spl = "M360 198Q370 170 380 196Q388 160 400 194Q410 172 420 196Q432 166 444 198Q456 180 466 200Z"
    g += f'<path d="{spl}" fill="url(#spl)"/>'
    for i in range(12):
        g += (f'<circle cx="{R.uniform(360, 470):.0f}" cy="{R.uniform(150, 190):.0f}" r="{R.uniform(1, 2.6):.1f}" fill="#fff" '
              f'style="--dx:{R.uniform(-20, 20):.0f}px;{anim("drop", R.uniform(1.2, 2), -R.uniform(0, 2), timing="ease-in")}"/>')
    g += "".join(use("npearl", x, y, s) for x, y, s in ((96, 92, 3), (104, 98, 2.2), (712, 104, 3)))
    return g


def cursor():
    """Vrai dauphin : rostre en pointe, melon, aileron dorsal courbe, nageoires, caudale ; dos bleu, flanc, ventre blanc, reflet nacré, contour fin."""
    d = dolphin_defs("sic")
    inner = (f'<path d="{DORSAL}" fill="#22365c" stroke="#16264a" stroke-width="3.2" stroke-linejoin="round"/>'
             f'<path d="{DOLPHIN}" fill="none" stroke="#16264a" stroke-width="3.6" stroke-linejoin="round"/>'
             f'<use href="#sicdolphin"/><path d="{DOLPHIN}" fill="none" stroke="#16264a" stroke-width="1.4"/>'
             '<path d="M42-1.6C34-8 10-10-28-4.4" fill="none" stroke="#ffffff" stroke-width="2" stroke-linecap="round" opacity=".75"/>')
    return f"<defs>{d}</defs>" + f'<g stroke="none" transform="translate(13.3 14.3) rotate(-135) scale(.3)">{inner}</g>'


def spr_pearl(c):
    return raw(f'<defs><radialGradient id="p" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="{c}"/>'
               '<stop offset="1" stop-color="#8a76b4"/></radialGradient></defs><circle cx="10" cy="10" r="8" fill="url(#p)"/><circle cx="7" cy="7" r="2.2" fill="#fff"/>', "0 0 20 20")


def spr_note(c):
    return raw(f'<g fill="{c}" stroke="{c}" stroke-linecap="round"><ellipse cx="7" cy="15" rx="4" ry="2.8" transform="rotate(-20 7 15)"/>'
               '<path d="M10.4 14.4V2Q15 4 16 9" fill="none" stroke-width="1.8"/></g>', "0 0 20 20")


def build():
    return {
        "css": "\n".join([
            frame_css("si-couronne", frame(), "#ffd6ef88"),
            pframe_css("si-lagon", top_piece(), f"0 0 {W} {H}",
                       f"{svg(side_pearls(), '0 0 46 150')} right 0 top 14%/10% auto,{svg(bottom_piece(), '0 0 120 66')} right 4px bottom 4px/28% auto",
                       "#ffb6e033", "#ffd6ef26"),
            pfx_css("si-dauphins", scene()),
            banner_css("si-recif", banner()),
            name_css("si-perle", "#fff2fa", [(3, "#ff9ad0"), (10, "#c8a8ffaa"), (20, "#8af0ff77")], True),
        ]),
        "curs": {"si-dauphin": [cursor(), 3, 3]},
        "trails": {"si-bulles": {"sprites": [spr_note("#ffe6a8"), spr_pearl("#ffe0f2"), spr_note("#c8f4ff"), spr_pearl("#d8e6ff"), spr_note("#ffd6ef")],
                                 "size": [8, 14], "vx": [-.2, .2], "vy": [-.4, -.1], "life": [650, 1100], "seq": True, "blend": "source-over", "shrink": .2}},
        "labels": {"frame": [["si-couronne", "Diadème de nacre"]], "pframe": [["si-lagon", "Récif qui chante"]],
                   "effect": [["si-dauphins", "Dauphins sauteurs"]], "banner": [["si-recif", "Lagon au couchant"]],
                   "name": [["si-perle", "Perle irisée"]], "cur": [["si-dauphin", "Dauphin nacré"]], "trail": [["si-bulles", "Notes et perles"]]},
        "packs": {"mermaid-melodies": ["Mélodie des sirènes", "Diadème de nacre, récif de corail qui chante, dauphins qui sautent et lagon au couchant."]},
        "hero": {"sirenes": ["bn-si-recif", "Nouveau"]},
        "en": {"Diadème de nacre": "Mother-of-pearl tiara", "Récif qui chante": "Singing reef", "Dauphins sauteurs": "Leaping dolphins",
               "Lagon au couchant": "Lagoon at sunset", "Perle irisée": "Iridescent pearl", "Dauphin nacré": "Pearly dolphin", "Notes et perles": "Notes and pearls",
               "Nouveau": "New",
               "Diadème de nacre, récif de corail qui chante, dauphins qui sautent et lagon au couchant.":
                   "A mother-of-pearl tiara, a singing coral reef, leaping dolphins and a lagoon at sunset."},
    }


if __name__ == "__main__":
    write("mermaid-melodies", "pack_mermaid_melodies.py", build())
