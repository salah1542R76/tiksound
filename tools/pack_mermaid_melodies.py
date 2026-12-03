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


NACRE = [(0, "#ffffff"), (.3, "#fff0e2"), (.55, "#e2f6f4"), (.8, "#bfe6e0"), (1, "#86bcc0")]


def pearl_defs(p):
    return (rg(p + "pe", [(0, "#ffffff"), (.35, "#fbeefa"), (.7, "#e6e2d6"), (1, "#a09884")], .35, .3, .75)
            + f'<g id="{p}pearl"><circle r="1" fill="url(#{p}pe)"/><circle cx="-.35" cy="-.38" r=".26" fill="#fff"/></g>')


def shell_defs(p):
    """Coquille Saint-Jacques nacrée (largeur 2, base en bas)."""
    ribs = "".join(f'<path d="M0 .78L{pol(a, 1.06, 0, .78)[0]:.3f} {pol(a, 1.06, 0, .78)[1]:.3f}" stroke="#7aa8ac" stroke-width=".035" opacity=".55"/>' for a in range(-64, 65, 16))
    d = (lg(p + "sh", NACRE, 0, 0, 1, 1) + lg(p + "sh2", [(0, "#ffdcc4"), (1, "#d08a66")], 0, 0, 0, 1))
    body = (f'<path d="M-1-.04C-.9-.6-.5-1-0-1.04C.5-1 .9-.6 1-.04C.7.3.3.64 0 .8C-.3.64-.7.3-1-.04Z" fill="url(#{p}sh)" stroke="#3e6a72" stroke-width=".04"/>'
            + ribs + f'<path d="M-.3.62L-.44.94H.44L.3.62Z" fill="url(#{p}sh2)" stroke="#3e6a72" stroke-width=".035"/>'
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
    g += f'<path d="{band}" fill="none" stroke="#7a5418" stroke-width="3.4" stroke-linecap="round"/><path d="{band}" fill="none" stroke="#ffe6a8" stroke-width="1.6" stroke-linecap="round"/>'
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
            g += G(f'<g style="{anim("drip", 3 + k * .4, -k)}"><path d="M0 0V{ln}" stroke="#e8d2a0" stroke-width=".4"/>{strand}</g>', x, y + 1)
    # brins de corail qui montent derrière la coquille (corail rouge-orangé et doré)
    g += G(coral(0, 0, 30, "#ff7a5a", 7, 2.6, "#ffd8c0"), 38, 6, 1, 160) + G(coral(0, 0, 26, "#ffb04a", 9, 2.2, "#fff0c8"), 62, 6, 1, 200)
    g += use("fshell", 50, -6, 17)
    g += use("fpearl", 50, 2, 3.2)
    starp = "M0-7L1.8-2.2L7-2L3 1.2L4.4 6.4L0 3.4L-4.4 6.4L-3 1.2L-7-2L-1.8-2.2Z"
    g += G(f'<path d="{starp}" fill="url(#star)" stroke="#9a2a4a" stroke-width=".6" stroke-linejoin="round"/>'
           + "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r=".5" fill="#ffe8d8"/>' for x, y in ((0, -3.6), (2.6, -.8), (-2.6, -.8), (1.6, 2.6), (-1.6, 2.6))), 84, 10, 1.1, 20)
    g += f'<g clip-path="url(#cr)"><rect x="-30" y="-30" width="30" height="80" fill="url(#gl)" transform="rotate(20)" style="{anim("shine", 4.5, 0, timing="ease-in")}"/></g>'
    g += note(20, 2, .8, "#ffe6a8") + note(104, 14, .7, "#c8f4ff", 1)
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
    d = (shell_defs("t") + pearl_defs("t") + lg("tsea", [(0, "#0c3442", .9), (.5, "#145a66", .45), (1, "#145a66", 0)])
         + lg("tan", [(0, "#ff9ac8"), (1, "#ffd8ec")]) + rg("tglow", [(0, "#fff6d8", .8), (1, "#ffd6ef", 0)])
         + lg("tkelp", [(0, "#3aa88a"), (1, "#a8f0c8")]))
    css = (SHINE + "@keyframes up{0%{transform:translate(0,0) rotate(0);opacity:0}20%{opacity:1}100%{transform:translate(var(--dx),-46px) rotate(15deg);opacity:0}}"
           "@keyframes ten{0%,100%{transform:skewX(-8deg)}50%{transform:skewX(8deg)}}@keyframes open{0%,100%{transform:rotate(-26deg)}50%{transform:rotate(-34deg)}}")
    g = f"<style>{css}</style><defs>{d}</defs>"
    g += '<path d="M0 0H440V44Q400 62 350 50T250 60T150 48T60 62T0 52Z" fill="url(#tsea)"/>'
    # coraux arrière (sombres), coraux avant (vifs), gorgones en éventail
    back = "".join(coral(x, -4, R.uniform(50, 80), c, x, 5, '#7ab8b8') for x, c in ((30, "#2a5e6a"), (150, "#22505e"), (270, "#2a5e6a"), (380, "#22505e")))
    g += f'<g style="filter:blur(.6px)" opacity=".7">{back}</g>'
    for x, sc, c in ((96, 1, "#ff7a9a"), (338, .9, "#ffa86a")):
        lat = "".join(f'<path d="M0 0L{P(*pol(a, 34, 0, 0))}"/>' for a in range(118, 243, 10))
        arcs = "".join(f'<path d="M{P(*pol(118, r_, 0, 0))}A{r_} {r_} 0 0 1 {P(*pol(242, r_, 0, 0))}"/>' for r_ in (12, 20, 28))
        g += G(f'<path d="M0 0L{P(*pol(118, 34, 0, 0))}A34 34 0 0 1 {P(*pol(242, 34, 0, 0))}Z" fill="{c}" opacity=".35"/>'
               f'<g fill="none" stroke="{c}" stroke-width="1.1">{lat}{arcs}</g>', x, -4, sc)
    for x, c in ((20, "#ff6f9e"), (66, "#ffb36a"), (128, "#ff8ab8"), (206, "#ff6f9e"), (300, "#ffd27a"), (366, "#ff6f9e"), (420, "#ffb36a")):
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
    out = f"<defs>{d}</defs>" + f'<path d="{path}" fill="none" stroke="#e8d2a0" stroke-width=".6"/>'
    for i in range(1, 34):
        t = i / 34
        seg = min(3, int(t * 4))
        u = t * 4 - seg
        x = pts[seg][0] + (pts[seg + 1][0] - pts[seg][0]) * u
        y = pts[seg][1] + (pts[seg + 1][1] - pts[seg][1]) * u
        out += use("spearl", x, y, 2.3 - t * 1.2)
    out += G(f'<g style="{anim("sw", 3)}"><path d="M0 0V8" stroke="#e8d2a0" stroke-width=".6"/>' + use("spearl", 0, 11, 3.4) + "</g>", 29, 130)
    return f"<style>{SHINE}</style>" + out


def bottom_piece():
    d = (lg("bco", NACRE, 0, 0, 1, 1) + lg("bst", [(0, "#ffc0a0"), (1, "#e05a6a")], 0, 0, 1, 1) + pearl_defs("b")
         + lg("bsand", [(0, "#f6dcc8"), (1, "#a87e9a")]))
    conch = ('<path d="M-22 4C-20-8-6-14 8-12C16-11 22-6 24 0C18 2 10 4 0 6C-8 7-16 7-22 4Z" fill="url(#bco)" stroke="#3e6a72" stroke-width=".8"/>'
             '<path d="M8-12C10-16 14-18 18-17C16-14 14-12 12-11Z" fill="url(#bco)" stroke="#3e6a72" stroke-width=".7"/>'
             '<path d="M-14 0C-8-6 4-8 14-5M-8 3C-2-1 8-2 18-1" fill="none" stroke="#7aa8ac" stroke-width=".7" opacity=".7"/>'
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


# ════════════════ v4 : carte « Lagon au couchant » (la sirène vient de plonger) et effet « La vague de la sirène » ════════════════
from v4kit_d import DROP_KF, blurf, drops, fx_css, g, glint, kf, loop, noise, once, pcard_css, puff, ridge, wave_line  # noqa: E402


def tail_defs(p):
    """Queue de sirène dressée (base en 0,0, nageoire en haut vers y -96) : écailles nacrées en motif, nageoire à rayons translucides."""
    d = (lg(p + "tg", [(0, "#0e4a5a"), (.35, "#1f8a92"), (.6, "#5ac8c0"), (.85, "#e6a8d0"), (1, "#ffe0ee")], 0, 1, 0, 0)
         + lg(p + "fg", [(0, "#7fe0d8", .95), (.5, "#c8b8f0", .85), (1, "#ffd6ea", .55)], 0, 1, 0, 0)
         + f'<pattern id="{p}sc" width="6" height="5" patternUnits="userSpaceOnUse"><path d="M0 5A3 3 0 0 1 6 5" fill="none" stroke="#fff" stroke-width=".5" opacity=".55"/>'
           f'<path d="M-3 2.5A3 3 0 0 1 3 2.5M3 2.5A3 3 0 0 1 9 2.5" fill="none" stroke="#062a36" stroke-width=".45" opacity=".5"/></pattern>')
    stem = "M-11 0C-12-24-8-48-3-70C-1-76 1-76 3-70C8-48 12-24 11 0Z"
    fluke = ("M0-72C-6-80-16-86-30-90C-38-92-44-98-46-106C-36-100-24-100-14-96C-8-94-3-88 0-82"
             "C3-88 8-94 14-96C24-100 36-100 46-106C44-98 38-92 30-90C16-86 6-80 0-72Z")
    ribs = "".join(f'<path d="M0-76Q{s * (8 + k * 6)} {-84 - k * 2} {s * (16 + k * 7.4)} {-92 - k * 2.2}" fill="none" stroke="#fff" stroke-width=".6" opacity=".55"/>'
                   for s in (1, -1) for k in range(4))
    art = (f'<path d="{fluke}" fill="url(#{p}fg)" stroke="#1a5a6a" stroke-width=".8"/>{ribs}'
           f'<path d="M-44-104C-34-98-22-98-12-94M44-104C34-98 22-98 12-94" fill="none" stroke="#fff" stroke-width="1" opacity=".75"/>'
           f'<path d="{stem}" fill="url(#{p}tg)"/><path d="{stem}" fill="url(#{p}sc)"/>'
           '<path d="M-7-6C-8-28-5-50-1-68" fill="none" stroke="#fff" stroke-width="1.6" opacity=".55" stroke-linecap="round"/>'
           '<path d="M-14-6C-6-14 6-16 14-8M-12-22C-6-28 6-30 12-24" fill="none" stroke="#ffe0ee" stroke-width="1.2" opacity=".7"/>'
           f'<path d="{stem}" fill="none" stroke="#0a3a48" stroke-width=".8"/>')
    return d, f'<g id="{p}tail">{art}</g>'


def pc_top():
    """Couchant sur le lagon : arche de roche, soleil qui se couche, la queue nacrée qui replonge à côté de l'arche,
    rocher où brillent un peigne de coquillage et un rang de perles, mouettes lointaines."""
    R = random.Random(17)
    td, ta = tail_defs("p")
    H0 = 150
    d = (lg("sk", [(0, "#163650"), (.35, "#5a6a8a"), (.62, "#e88a7a"), (.85, "#ffc08a"), (1, "#ffe0a8")])
         + lg("se", [(0, "#f4b08a"), (.15, "#7a7a94"), (.5, "#24485e"), (1, "#0c2232")]) + rg("su", [(0, "#fffbe8"), (.25, "#ffe6a8", .9), (1, "#ff9a6a", 0)])
         + lg("rk", [(0, "#3a2a3a"), (1, "#100c16")], 0, 0, 1, 1) + td + blurf("b2", 2) + blurf("b5", 5)
         + noise("gr", .85, 2, 3, "0 0 0 0 1  0 0 0 0 .9  0 0 0 0 .9  0 0 0 .07 0")
         + noise("rt", ".06 .2", 3, 5, "0 0 0 0 .1  0 0 0 0 .05  0 0 0 0 .1  -2 0 0 0 1.1"))
    out = f"<defs>{d}</defs><rect width='440' height='240' fill='url(#sk)'/>"
    # nuages en bandes éclairées par-dessous
    for y, x0, w, c in ((40, 40, 170, "#8a7a98"), (62, 220, 200, "#c88a8a"), (88, 0, 140, "#e6a088"), (104, 270, 150, "#f4b490")):
        out += (f'<path d="M{x0} {y}C{x0 + w * .2} {y - 8} {x0 + w * .6} {y - 9} {x0 + w} {y - 2}C{x0 + w * .7} {y + 3} {x0 + w * .3} {y + 4} {x0} {y}Z" fill="{c}" opacity=".75"/>'
                f'<path d="M{x0 + w * .1} {y + 1}C{x0 + w * .4} {y + 3} {x0 + w * .7} {y + 2} {x0 + w * .95} {y - 1}" stroke="#ffe0b0" stroke-width="1.2" fill="none" opacity=".8"/>')
    out += f'<circle cx="214" cy="{H0}" r="70" fill="url(#su)"/><circle cx="214" cy="{H0}" r="15" fill="#fff6d8"/>'
    # aiguilles rocheuses lointaines
    out += f'<path d="M20 {H0}L28 128L34 122L40 134L48 {H0}ZM96 {H0}L102 136L110 132L116 {H0}Z" fill="#6a5a78" opacity=".75"/>'
    out += f'<rect y="{H0}" width="440" height="90" fill="url(#se)"/>'
    for i in range(40):
        t = R.random() ** 1.5
        y = H0 + 2 + t * 80
        w = 3 + t * 30
        out += f'<path d="M{f(214 + R.gauss(0, 4 + t * 26) - w / 2)} {f(y)}h{f(w)}" stroke="#ffe6b8" stroke-width="{f(.6 + t)}" stroke-linecap="round" opacity="{R.uniform(.4, .95):.2f}"/>'
    out += "".join(f'<path d="{wave_line(0, 440, H0 + 14 + k * 16, 1.2, 14 + k * 4)}" fill="none" stroke="#ffd6b0" stroke-width=".6" opacity="{.4 - k * .08:.2f}"/>' for k in range(4))
    # arche de roche à droite : masse, strates, lumière de bord chaude, reflets
    arch = ("M300 240C302 200 306 160 316 120C322 92 334 70 352 62C372 54 396 58 412 70C428 84 436 104 440 120V240H420"
            "C418 210 412 184 400 168C392 158 380 156 372 164C362 176 356 200 354 240Z")
    out += f'<path d="{arch}" fill="url(#rk)"/><path d="{arch}" filter="url(#rt)" opacity=".35"/>'
    out += ('<path d="M318 120C324 92 336 70 354 62C374 54 396 58 412 70" fill="none" stroke="#ffb88a" stroke-width="2" opacity=".75"/>'
            '<path d="M326 140C340 132 356 132 366 140M314 176C330 168 344 168 356 176M408 110C418 112 428 118 436 128" stroke="#5a3e4e" stroke-width="1.2" fill="none" opacity=".8"/>')
    out += f'<path d="M354 {H0}C362 {H0 + 30} 398 {H0 + 30} 420 {H0}" fill="#0c1a26" opacity=".5"/>'
    # rocher bas : peigne de coquillage et rang de perles
    out += '<path d="M240 240C244 214 258 200 280 198C296 196 308 206 312 222L316 240Z" fill="url(#rk)"/>'
    out += '<path d="M252 206C262 200 276 198 290 200" stroke="#ffb88a" stroke-width="1.4" fill="none" opacity=".7"/>'
    out += "".join(f'<circle cx="{f(258 + i * 4.2)}" cy="{f(208 + math.sin(i * .5) * 3)}" r="1.7" fill="#fff4f8" stroke="#c8a0c0" stroke-width=".3"/>' for i in range(10))
    # la queue qui replonge près de l'arche : gouttes, ronds dans l'eau
    out += f'<g transform="translate(330 {H0 + 8}) rotate(-14) scale(.62)">{ta}</g>'
    out += f'<rect x="300" y="{H0 + 7}" width="70" height="20" fill="#3a5a6e" opacity=".6"/>'
    out += "".join(f'<ellipse cx="331" cy="{H0 + 8}" rx="{12 + k * 10}" ry="{2 + k * 1.6:.1f}" fill="none" stroke="#ffe6c8" stroke-width="{1 - k * .25:.2f}" opacity="{.8 - k * .2:.1f}"/>' for k in range(3))
    out += "".join(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="#fff4e8"/>' for x, y, r in ((300, 116, 1.4), (296, 128, 1), (306, 104, 1.1), (290, 140, .9), (360, 98, 1.2), (366, 112, .9)))
    out += "".join(f'<path d="M{x - 4} {y}q2-2.4 4 0q2-2.4 4 0" stroke="#3a2a3a" stroke-width=".9" fill="none"/>' for x, y in ((150, 70), (166, 62), (178, 74)))
    out += "<rect width='440' height='240' filter='url(#gr)'/>"
    return out


def pc_tex():
    """Écailles nacrées : motif d'écailles sombres, reflet irisé qui balaie en diagonale, grain."""
    d = ('<pattern id="sc" width="22" height="16" patternUnits="userSpaceOnUse">'
         '<path d="M0 16A11 11 0 0 1 22 16" fill="#0e2630" stroke="#3a6a74" stroke-width=".8"/><path d="M3 15A8 8 0 0 1 19 15" fill="none" stroke="#ffffff" stroke-width=".5" opacity=".18"/>'
         '<path d="M-11 8A11 11 0 0 1 11 8M11 8A11 11 0 0 1 33 8" fill="#0b1f28" stroke="#3a6a74" stroke-width=".8"/>'
         '<path d="M-8 7A8 8 0 0 1 8 7M14 7A8 8 0 0 1 30 7" fill="none" stroke="#fff" stroke-width=".5" opacity=".18"/></pattern>'
         + lg("ir", [(0, "#7fe0d8", 0), (.35, "#7fe0d8", .22), (.5, "#e6a8d0", .26), (.65, "#c8b8f0", .2), (1, "#c8b8f0", 0)], 0, 0, 1, 1)
         + lg("sh", [(0, "#06121a", .2), (.5, "#06121a", .45), (1, "#04090e", .75)])
         + noise("gn", .8, 2, 2, "0 0 0 0 .6  0 0 0 0 .8  0 0 0 0 .9  0 0 0 .06 0"))
    return (f"<defs>{d}</defs><rect width='440' height='400' fill='url(#sc)'/><rect width='440' height='400' fill='url(#ir)'/>"
            "<rect width='440' height='400' fill='url(#sh)'/><rect width='440' height='400' filter='url(#gn)'/>")


def pc_detail():
    """Conque spiralée (le chant de la sirène) posée dans le sable, rang de perles qui s'en échappe, petite étoile de mer."""
    d = (lg("cq", [(0, "#fff0e6"), (.4, "#f4c4b0"), (.8, "#c47a7a"), (1, "#6a3040")], 0, 0, 1, 1) + rg("cin", [(0, "#ffd6e0"), (.6, "#e88aa0"), (1, "#7a2a44")], .3, .5, .7)
         + lg("sd", [(0, "#4a4048"), (1, "#16141a")]) + rg("pe", [(0, "#ffffff"), (.5, "#fbeefa"), (1, "#a890c8")], .35, .3, .75))
    out = f"<defs>{d}</defs>"
    out += '<path d="M0 140C30 120 70 114 110 118C140 120 170 112 200 116V140Z" fill="url(#sd)"/>'
    conch = ('<path d="M-46 4C-40-18-20-34 6-36C26-38 42-30 52-18C58-10 56 0 48 6C30 18 0 22-22 18C-34 16-44 12-46 4Z" fill="url(#cq)" stroke="#5a2a3a" stroke-width=".9"/>'
             '<path d="M20-30C30-30 38-24 40-16C42-8 36-2 28-2C20-2 16-8 18-14C20-20 26-20 28-16" fill="none" stroke="#7a3a4a" stroke-width="1.2"/>'
             + "".join(f'<path d="M{x}-{h}l3-7l3 7" fill="#f8dccc" stroke="#7a3a4a" stroke-width=".6"/>' for x, h in ((-6, 30), (6, 34), (18, 34), (32, 30)))
             + '<path d="M-46 4C-36 8-26 8-16 4C-24 14-38 14-46 4Z" fill="url(#cin)"/>'
             '<path d="M-30-12C-18-24 0-30 20-30" fill="none" stroke="#fff" stroke-width="1.6" opacity=".7" stroke-linecap="round"/>'
             '<path d="M-38 0C-20-6 10-8 40-2M-30 10C-10 6 16 6 40 6" fill="none" stroke="#9a4a5a" stroke-width=".7" opacity=".6"/>')
    out += f'<g transform="translate(118 100) rotate(-8)">{conch}</g>'
    out += "".join(f'<circle cx="{f(70 - i * 6)}" cy="{f(112 + math.sin(i * .9) * 4 + i * .8)}" r="{f(2.6 - i * .1)}" fill="url(#pe)"/>' for i in range(10))
    star = "".join(f'<path d="M0 0L{math.cos(math.radians(a - 10)) * 4:.1f} {math.sin(math.radians(a - 10)) * 4:.1f}L{math.cos(math.radians(a)) * 13:.1f} {math.sin(math.radians(a)) * 13:.1f}L{math.cos(math.radians(a + 10)) * 4:.1f} {math.sin(math.radians(a + 10)) * 4:.1f}Z" fill="#e8705a" stroke="#7a2a20" stroke-width=".6"/>' for a in range(-90, 270, 72))
    out += f'<g transform="translate(178 124) rotate(12)">{star}<circle r="3" fill="#f48a6a"/></g>'
    return out


def pc_over():
    R = random.Random(2)
    css = kf("gl", (0, "opacity:0"), (50, "opacity:.95"), (100, "opacity:0"))
    out = f"<style>{css}</style>"
    for i in range(14):
        t = R.random()
        out += f'<path d="M{214 + R.gauss(0, 5 + t * 24):.0f} {156 + t * 70:.0f}h{4 + t * 12:.0f}" stroke="#fff6e0" stroke-width="1.3" stroke-linecap="round" style="{loop("gl", R.uniform(1.4, 2.6), -R.uniform(0, 3))}"/>'
    for x, y in ((318, 112), (342, 96), (268, 206)):
        out += glint(x, y, 3.4, "#fff", 1, loop("gl", R.uniform(2.4, 3.6), -R.uniform(0, 3)))
    return out


def fx_v4():
    """Acte 1 : une vague monte du côté droit, se creuse, sa crête s'enroule. Acte 2 : dans le creux de la vague,
    la queue nacrée de la sirène jaillit, se cambre et claque ; la lèvre déferle en écume, gerbe de perles.
    Acte 3 : l'écume retombe et s'efface ; reste une petite coquille nacrée qui brille en haut à droite."""
    R = random.Random(12)
    td, ta = tail_defs("e")
    d = (td + lg("wv", [(0, "#d8fff6", .85), (.2, "#5ad0c8", .7), (.55, "#17809a", .6), (1, "#0a3a52", 0)]) + lg("ho", [(0, "#063040", .7), (1, "#063040", 0)], 0, 0, 0, 1) + blurf("mi", 5)
         + lg("wl", [(0, "#ffffff"), (1, "#dffaf4", .7)]) + blurf("bl", 1.6)
         + rg("pe", [(0, "#ffffff"), (.5, "#fbeefa"), (1, "#a890c8")], .35, .3, .75)
         + '<clipPath id="wc"><path d="M150 340C160 260 190 180 240 126C268 96 300 84 330 86C346 88 356 96 362 104V340Z"/></clipPath>')
    css = (kf("wu", (0, "transform:translate(160px,60px) scale(.3,.2);opacity:0"), (25, "opacity:1"), (100, "transform:translate(0,0) scale(1,1);opacity:1"))
           + kf("wd", (0, "transform:translate(0,0) scale(1,1);opacity:1"), (100, "transform:translate(40px,80px) scale(1.1,.4);opacity:0"))
           + kf("lp", (0, "transform:rotate(30deg) scale(.4);opacity:0"), (30, "opacity:1"), (75, "transform:rotate(-8deg) scale(1)"), (100, "transform:translate(-24px,46px) rotate(-22deg) scale(1.1);opacity:0"))
           + kf("lo", (0, "opacity:1"), (100, "opacity:0"))
           + kf("tu", (0, "transform:translate(0,90px) rotate(20deg)"), (45, "transform:translate(0,0) rotate(-6deg)"), (70, "transform:translate(-6px,-4px) rotate(-18deg)"),
                (85, "opacity:1"), (100, "transform:translate(-14px,80px) rotate(-40deg);opacity:0"))
           + kf("fm", (0, "transform:scale(.2);opacity:0"), (20, "opacity:1"), (100, "transform:scale(1.4);opacity:0"))
           + kf("sh", (0, "opacity:0"), (100, "opacity:.3")) + kf("tw2", (0, "opacity:.4"), (50, "opacity:1"), (100, "opacity:.4"))
           + DROP_KF)
    out = f"<style>{css}</style><defs>{d}</defs>"
    body = ('<path d="M150 340C160 260 190 180 240 126C268 96 300 84 330 86C346 88 356 96 362 104V340Z" fill="url(#wv)"/>'
            + "".join(f'<path d="M{170 + k * 22} 330C{180 + k * 20} {270 - k * 8} {206 + k * 16} {200 - k * 10} {246 + k * 12} {150 - k * 8}" fill="none" stroke="#e8fffa" stroke-width="{1.4 - k * .2:.1f}" opacity="{.55 - k * .08:.2f}"/>' for k in range(5))
            + '<path d="M232 140C262 120 300 116 362 126V200C320 180 270 170 232 140Z" fill="url(#ho)"/>'
            + "".join(f'<path d="M{250 + k * 18} {120 - k * 4}c6 6 14 8 22 6" stroke="#fff" stroke-width=".9" fill="none" opacity=".6"/>' for k in range(5))
            + '<path d="M240 126C268 96 300 84 330 86C346 88 356 96 362 104" fill="none" stroke="#fff" stroke-width="3" opacity=".9"/>')
    # queue qui jaillit DANS la vague (coupée par la forme de la vague)
    tail = g(g(g(ta, "", "scale(.95)"), once("tu", 1.9, 1.4, "cubic-bezier(.3,.1,.5,1)", "0px 0px")), "", "translate(276 230)")
    collar = g(g('<ellipse cx="270" cy="236" rx="26" ry="5" fill="#fff" opacity=".8" filter="url(#bl)"/>', once("lo", .8, 3.0)), once("fm", .6, 1.6, "ease-out", "270px 236px"))
    wave = body + tail + collar
    out += g(g(wave, once("wd", 1.4, 3.3, "ease-in")), once("wu", 1.4, 0, "cubic-bezier(.2,.7,.3,1)", "362px 340px"))
    # lèvre qui s'enroule puis déferle
    lip = ('<path d="M0 0C-20-16-50-18-72-4C-84 4-88 16-80 24C-74 14-62 8-50 10C-36 12-22 8 0 0Z" fill="url(#wl)" stroke="#9ae8e0" stroke-width=".8"/>'
           '<path d="M-6-4C-24-14-48-14-66-4" fill="none" stroke="#bff6ee" stroke-width="1.4" opacity=".8"/>'
           + "".join(f'<circle cx="{-80 + R.uniform(-6, 30):.0f}" cy="{R.uniform(-14, 22):.0f}" r="{R.uniform(.8, 2):.1f}" fill="#fff"/>' for _ in range(10)))
    out += g(g(g(lip, "", "translate(330 90) scale(1.5)"), once("lo", .6, 3.3)), once("lp", 2.6, .6, "cubic-bezier(.4,0,.6,1)", "328px 88px"))
    # déferlement : écume, gerbe de gouttes et de perles
    foam = ('<ellipse cx="236" cy="118" rx="70" ry="22" fill="#fff" opacity=".75" filter="url(#mi)"/>'
            '<path d="M170 128C196 112 230 108 262 112C290 116 310 112 330 104" stroke="#fff" stroke-width="2.4" fill="none" stroke-linecap="round"/>')
    out += g(foam, once("fm", 1.4, 2.9, "ease-out", "236px 118px"))
    out += drops(R, 44, 236, 104, 110, 80, .8, 2.4, "#f4fffc", 1.3, 2.85)
    for i in range(12):
        a = R.uniform(-1, 1)
        out += (f'<g style="--dx:{a * 80:.0f}px;--dy:{-R.uniform(40, 80):.0f}px;{once("drop", R.uniform(1.1, 1.5), 2.9 + R.uniform(0, .2), "cubic-bezier(.2,.6,.4,1)")}">'
                f'<circle cx="236" cy="104" r="{R.uniform(2, 3.4):.1f}" fill="url(#pe)"/></g>')
    # reste : petite coquille nacrée en haut à droite
    shell = ('<path d="M-10 0C-9-6-5-10 0-10C5-10 9-6 10 0C7 3 3 6 0 8C-3 6-7 3-10 0Z" fill="#fbeefa" stroke="#c8a0c0" stroke-width=".6"/>'
             + "".join(f'<path d="M0 7L{math.cos(math.radians(a)) * 10:.1f} {-math.sin(math.radians(a)) * 9:.1f}" stroke="#c8a0c0" stroke-width=".5"/>' for a in range(30, 160, 25))
             + glint(7, -9, 3, "#fff", 1, loop("tw2", 2.6)))
    out += g(g(shell, "", "translate(308 50) rotate(12)"), once("sh", 1, 4.7))
    return out


def build():
    return {
        "css": "\n".join([
            frame_css("si-couronne", frame(), "#ffd6ef88"),
            pframe_css("si-lagon", top_piece(), f"0 0 {W} {H}",
                       f"{svg(side_pearls(), '0 0 46 150')} right 0 top 14%/10% auto,{svg(bottom_piece(), '0 0 120 66')} right 4px bottom 4px/28% auto",
                       "#ffb6e033", "#ffd6ef26"),
            fx_css("si-dauphins", fx_v4()),
            pcard_css("si-recif", pc_top(), pc_tex(), pc_detail(), pc_over(), "#081820", detail_size="auto 34%"),
            banner_css("si-recif", banner()),
            name_css("si-perle", "#f6fffc", [(3, "#7ff0e0"), (10, "#4ad0caaa"), (20, "#ffe6c866")], True),
        ]),
        "curs": {"si-dauphin": [cursor(), 3, 3]},
        "trails": {"si-bulles": {"sprites": [spr_note("#ffe6a8"), spr_pearl("#ffe0f2"), spr_note("#c8f4ff"), spr_pearl("#d8e6ff"), spr_note("#ffd6ef")],
                                 "size": [8, 14], "vx": [-.2, .2], "vy": [-.4, -.1], "life": [650, 1100], "seq": True, "blend": "source-over", "shrink": .2}},
        "labels": {"frame": [["si-couronne", "Diadème de nacre"]], "pframe": [["si-lagon", "Récif qui chante"]],
                   "effect": [["si-dauphins", "La vague de la sirène"]], "banner": [["si-recif", "Lagon au couchant"]],
                   "pcard": [["si-recif", "Lagon au couchant"]], "name": [["si-perle", "Perle irisée"]], "cur": [["si-dauphin", "Dauphin nacré"]], "trail": [["si-bulles", "Notes et perles"]]},
        "packs": {"mermaid-melodies": ["Mélodie des sirènes", "Diadème de nacre, récif de corail qui chante, dauphins qui sautent et lagon au couchant."]},
        "hero": {"sirenes": ["bn-si-recif", "Nouveau"]},
        "en": {"Diadème de nacre": "Mother-of-pearl tiara", "Récif qui chante": "Singing reef", "La vague de la sirène": "The mermaid's wave",
               "Lagon au couchant": "Lagoon at sunset", "Perle irisée": "Iridescent pearl", "Dauphin nacré": "Pearly dolphin", "Notes et perles": "Notes and pearls",
               "Nouveau": "New",
               "Diadème de nacre, récif de corail qui chante, dauphins qui sautent et lagon au couchant.":
                   "A mother-of-pearl tiara, a singing coral reef, leaping dolphins and a lagoon at sunset."},
    }


if __name__ == "__main__":
    write("mermaid-melodies", "pack_mermaid_melodies.py", build())
