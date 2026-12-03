"""Pack « Christmas Magic » v4 : carte de profil (fenêtre en bois sur un village sous la neige, guirlande de sapin,
boules en verre soufflé, tricot torsadé) et effet scénarisé (une boule de verre descend sur son ruban, un reflet la traverse,
elle libère des flocons de papier découpé qui se déplient). Les autres objets restent dans index.html.
Écrit packs/christmas-magic.js. Lancer : .venv/Scripts/python.exe tools/pack_christmas_magic.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4kit_b import DRW, OUT, at, blur, crm, f, fx_css, grain, lg, path, pcard_css, rg, style, svg, use, write  # noqa: E402

GOLD = "#e9b949"


def bauble_defs(p, base=("#ff7a66", "#c8102e", "#4e0410")):
    d = rg(p + "bg", [(0, base[0], 1), (.45, base[1], 1), (1, base[2], 1)], cx=.36, cy=.32, r=.78)
    d += lg(p + "gm", [(0, "#fff2b8"), (.35, "#e9b949"), (.7, "#9a6a14"), (1, "#f7d77a")], 0, 0, 1, 0)
    d += lg(p + "rb", [(0, "#ff5a5a"), (.5, "#b3122a"), (1, "#7a0818")], 0, 0, 1, 0)
    d += f'<clipPath id="{p}bc"><circle r="22"/></clipPath>'
    paint = (f'<g clip-path="url(#{p}bc)" fill="none" stroke="{GOLD}" stroke-width=".9" opacity=".9">'
             '<path d="M-24 -2C-16 -8 -8 4 0 -2S16 -8 24 -2"/><path d="M-24 4C-16 -2 -8 10 0 4S16 -2 24 4"/>'
             + "".join(f'<circle cx="{x}" cy="1" r="1.1" fill="{GOLD}" stroke="none"/>' for x in (-16, -8, 0, 8, 16))
             + '<path d="M-6 -14l2 -3l2 3l-2 3Z M10 12l2 -3l2 3l-2 3Z M-14 12l2 -3l2 3l-2 3Z" fill="#fff4cf" stroke="none"/></g>')
    d += (f'<g id="{p}ba"><circle r="22" fill="url(#{p}bg)"/>{paint}'
          f'<circle r="22" fill="none" stroke="#3a020a" stroke-width=".9"/>'
          f'<path d="M-15 -9C-12 -16 -5 -19 1 -19C-6 -15 -10 -10 -12 -3Z" fill="#fff" opacity=".75"/>'
          f'<ellipse cx="9" cy="14" rx="7" ry="3" fill="#ffb09a" opacity=".35" transform="rotate(-30 9 14)"/>'
          f'<path d="M14 -14A20 20 0 0 1 18 8" fill="none" stroke="#ffd0c4" stroke-width="1" opacity=".5"/>'
          f'<rect x="-6" y="-27" width="12" height="7" rx="1.4" fill="url(#{p}gm)" stroke="#6a4a0a" stroke-width=".6"/>'
          + "".join(f'<path d="M{x} -26.4V-20.6" stroke="#8a5f12" stroke-width=".5"/>' for x in (-3.6, -1.2, 1.2, 3.6))
          + f'<path d="M-2.4 -27C-2.4 -32 2.4 -32 2.4 -27" fill="none" stroke="#c99a2e" stroke-width="1.1"/></g>')
    return d


def paper_flake(p, seed):
    """Flocon de papier découpé : 6 bras avec encoches et branches, plis visibles, petites découpes."""
    R = random.Random(seed)
    arm = []
    L = R.uniform(13, 15)
    arm.append(f"M-1.4 0L-1.4 {f(-L)}L0 {f(-L - 2.4)}L1.4 {f(-L)}L1.4 0Z")
    for t, s in ((.45, R.uniform(4, 6)), (.72, R.uniform(3, 4.5))):
        y = -L * t
        arm.append(f"M0 {f(y)}L{f(-s)} {f(y - s * 1.1)}L{f(-s + 1.4)} {f(y - s * 1.1 - 1.2)}L0 {f(y - 2.6)}L{f(s - 1.4)} {f(y - s * 1.1 - 1.2)}L{f(s)} {f(y - s * 1.1)}Z")
    arm.append(f"M0 -4L-3 -7L0 -9.6L3 -7Z")
    one = "".join(arm)
    body = "".join(f'<path d="{one}" transform="rotate({a})"/>' for a in range(0, 360, 60))
    hexa = "M0 -5L4.3 -2.5L4.3 2.5L0 5L-4.3 2.5L-4.3 -2.5Z"
    holes = "".join(f'<circle cx="0" cy="{f(-L * .45 + 1.6)}" r=".7" transform="rotate({a})"/>' for a in range(30, 390, 60))
    return (f'<g id="{p}{seed}"><g fill="url(#{p}pp)" stroke="#cbbfb2" stroke-width=".35">{body}<path d="{hexa}"/></g>'
            f'<g fill="#7a6f68" opacity=".5">{holes}<circle r="1.5"/></g>'
            + "".join(f'<path d="M0 0L0 {f(-L - 1.6)}" transform="rotate({a})" stroke="#d8cec4" stroke-width=".3"/>' for a in range(0, 360, 30))
            + "</g>")


# ── Effet : la boule de verre et les flocons de papier ──────────────────────
def scene():
    p = "e"
    kf = (DRW + OUT
          + "@keyframes dsc{0%{transform:translateY(-170px)}70%{transform:translateY(6px)}100%{transform:none}}"
          "@keyframes sw{0%{transform:rotate(7deg)}25%{transform:rotate(-5deg)}50%{transform:rotate(3deg)}75%{transform:rotate(-1.5deg)}100%{transform:rotate(0)}}"
          "@keyframes gl{0%{transform:translateX(-40px) rotate(25deg)}100%{transform:translateX(40px) rotate(25deg)}}"
          "@keyframes away{to{transform:translateY(-190px)}}"
          "@keyframes unf{0%{transform:scale(.2,0) rotate(-30deg);opacity:0}30%{opacity:1}60%{transform:scale(1,.15) rotate(0)}100%{transform:none;opacity:1}}"
          "@keyframes fly{0%{transform:translate(0,0)}100%{transform:translate(var(--x),var(--y))}}"
          "@keyframes spn{to{transform:rotate(var(--r))}}@keyframes calm{0%{opacity:0}100%{opacity:.26}}"
          "@keyframes halo{0%{opacity:0;transform:scale(.6)}50%{opacity:1}100%{opacity:0;transform:scale(1.5)}}")
    d = ("<defs>" + bauble_defs(p) + lg(p + "pp", [(0, "#ffffff"), (1, "#f1e8dc")]) + "".join(paper_flake(p, s) for s in (1, 2, 3))
         + rg("wm", [(0, "#ffd9a0", .55), (1, "#ffd9a0", 0)]) + lg("sh", [(0, ("#fff", 0)), (.5, ("#fff", .85)), (1, ("#fff", 0))], 0, 0, 1, 0)
         + blur("b1", 1.4) + "</defs>" + style(kf))
    bx, by = 226, 112
    g = '<g style="animation:fxout 1s ease-in 4.7s both">'
    # chaleur dorée derrière la boule
    g += f'<circle cx="{bx}" cy="{by}" r="80" fill="url(#wm)" style="animation:fxin 1.2s ease-out .5s both"/>'
    # ruban de satin qui descend avec la boule ; boule qui se balance ; reflet qui la traverse
    rib = (path(f"M-1.6 -{by + 40}V-30", stroke="url(#" + p + "rb)", w=3.2) + path(f"M-2.2 -{by + 40}V-30", stroke="#ff9a9a", w=.7, extra='opacity=".8"')
           + path("M0 -31C-8 -40 -14 -34 -8 -30C-5 -28 -2 -29 0 -31C2 -29 5 -28 8 -30C14 -34 8 -40 0 -31Z", f"url(#{p}rb)", "#5a0410", .6)
           + path("M0 -31L-5 -22M0 -31L4 -21", stroke="#b3122a", w=2.4))
    glint = f'<g clip-path="url(#{p}bc)"><rect x="-6" y="-40" width="10" height="80" fill="url(#sh)" style="animation:gl 1s ease-in-out 1.5s both"/></g>'
    g += (f'<g transform="translate({bx} {by})"><g style="animation:dsc 1.1s cubic-bezier(.3,.7,.3,1) .1s both, away 1s ease-in 4.2s forwards">'
          f'<g style="transform-origin:0px -{by}px;animation:sw 2.6s ease-in-out 1s both">{rib}{use(p + "ba")}{glint}</g></g></g>')
    # éclat de lumière quand la boule libère les flocons
    g += f'<circle cx="{bx}" cy="{by}" r="34" fill="none" stroke="#fff3d6" stroke-width="1.2" style="transform-origin:{bx}px {by}px;transform-box:view-box;animation:halo .9s ease-out 1.9s both"/>'
    # flocons de papier : sortent pliés de derrière la boule, se déplient en s'écartant, puis tombent doucement
    R = random.Random(4)
    for k in range(10):
        a = math.radians(-160 + k * 34 + R.uniform(-8, 8))
        dist = R.uniform(48, 92)
        dx, dy = dist * math.cos(a), dist * math.sin(a) * .8 + R.uniform(30, 70)
        s = R.uniform(.6, 1.05)
        dl = 2 + k * .07
        g += (f'<g transform="translate({bx} {by})"><g style="--x:{f(dx)}px;--y:{f(dy)}px;animation:fly 2.6s cubic-bezier(.2,.7,.5,1) {f(dl)}s both">'
              f'<g style="--r:{R.choice((-1, 1)) * R.randint(60, 140)}deg;animation:spn 2.6s ease-out {f(dl)}s both">'
              f'<g style="animation:unf .9s cubic-bezier(.3,1.3,.5,1) {f(dl)}s both">{use(p + str(1 + k % 3), 0, 0, s)}</g></g></g></g>')
    g += "</g>"
    g += f'<g style="opacity:0;animation:calm 1.2s ease-out 5s both">{use(p + "2", 268, 74, .7)}</g>'
    return d + g


# ── Carte de profil : fenêtre sur le village, guirlande, verre soufflé ──────
def house(x, y, w, h, R):
    g = path(f"M{x} {y}V{y - h}L{x + w / 2} {y - h - w * .45}L{x + w} {y - h}V{y}Z", "#1c2440")
    g += path(f"M{x - 2} {y - h + 1}L{x + w / 2} {y - h - w * .45 - 2}L{x + w + 2} {y - h + 1}", stroke="#eef3ff", w=3)
    for wx in (x + w * .22, x + w * .6):
        if R.random() < .8:
            g += f'<rect x="{f(wx)}" y="{f(y - h * .7)}" width="{f(w * .18)}" height="{f(w * .2)}" fill="#ffc46a"/>'
    return g


def top_scene():
    p = "c"
    R = random.Random(3)
    d = ("<defs>" + bauble_defs(p) + bauble_defs("g", ("#9fe0b0", "#1f7a4a", "#06301c")) + bauble_defs("u", ("#bfe0ff", "#2a5fae", "#0a1f4a"))
         + lg("ns", [(0, "#0b1430"), (.6, "#1d2f5c"), (1, "#3a4f80")]) + lg("wd", [(0, "#8a5530"), (.5, "#6b3e20"), (1, "#4a2812")])
         + lg("wd2", [(0, "#a06a3e"), (1, "#5a3218")], 0, 0, 1, 0) + lg("wl", [(0, "#4a1820"), (1, "#2a0c12")])
         + rg("cg", [(0, "#ffd58a", .8), (1, "#ffb04a", 0)]) + blur("c2", 2) + blur("c5", 5)
         + grain("wg", ".02 .6", 2, .22, (.2, .1, .05), 7)
         + "</defs>" + style("@keyframes sn{0%{transform:translateY(-60px)}100%{transform:translateY(60px)}}"
                             "@keyframes fl{0%,100%{transform:scale(1,1)}30%{transform:scale(.92,1.08)}60%{transform:scale(1.05,.95)}}"
                             "@keyframes tw{0%,100%{opacity:.55}50%{opacity:1}}@keyframes sb{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}"))
    g = '<rect width="440" height="240" fill="url(#wl)"/>'
    # papier peint : petits motifs de sapin brodés, très discrets
    g += '<g fill="#5a2028" opacity=".5">' + "".join(f'<path d="M{x} {y}l3 6h-6Z"/>' for y in range(14, 240, 26) for x in range((y // 26 % 2) * 13 + 6, 440, 26)) + "</g>"
    # fenêtre (vue sur le village enneigé)
    wx, wy, ww, wh = 170, 40, 210, 172
    g += f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="url(#ns)"/>'
    g += "".join(f'<circle cx="{R.randint(wx, wx + ww)}" cy="{R.randint(wy, wy + 80)}" r="{R.choice((.5, .8))}" fill="#fff" opacity=".7"/>' for _ in range(16))
    g += path(f"M{wx} {wy + 130}C{wx + 40} {wy + 112} {wx + 90} {wy + 126} {wx + 130} {wy + 116}C{wx + 160} {wy + 110} {wx + 190} {wy + 118} {wx + ww} {wy + 112}V{wy + wh}H{wx}Z", "#c9d6ee")
    for k, (hx, hw, hh) in enumerate(((wx + 14, 34, 26), (wx + 56, 28, 34), (wx + 96, 40, 24), (wx + 150, 30, 30))):
        g += house(hx, wy + 140 + (k % 2) * 4, hw, hh, R)
    g += "".join(path(f"M{x} {wy + 146}l-9 0l9 -16l9 16Z", "#16362a") + path(f"M{x} {wy + 136}l-7 0l7 -13l7 13Z", "#1d4434") for x in (wx + 140, wx + 196, wx + 8))
    g += path(f"M{wx} {wy + 150}C{wx + 60} {wy + 140} {wx + 140} {wy + 156} {wx + ww} {wy + 146}V{wy + wh}H{wx}Z", "#e6eefb")
    snow = "".join(f'<circle cx="{R.randint(wx, wx + ww)}" cy="{R.randint(wy - 60, wy + wh)}" r="{R.choice((.8, 1.1, 1.5))}" fill="#fff" opacity=".85"/>' for _ in range(40))
    g += f'<clipPath id="wc"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}"/></clipPath><g clip-path="url(#wc)"><g style="animation:sn 9s linear infinite">{snow}</g></g>'
    # buée et givre aux coins du carreau
    g += f'<g clip-path="url(#wc)" opacity=".5"><ellipse cx="{wx}" cy="{wy + wh}" rx="60" ry="40" fill="#fff" filter="url(#c5)"/><ellipse cx="{wx + ww}" cy="{wy + wh}" rx="50" ry="30" fill="#fff" filter="url(#c5)"/></g>'
    # cadre en bois (veinures), croisillons
    fr = (f"M{wx - 10} {wy - 10}H{wx + ww + 10}V{wy + wh + 10}H{wx - 10}Z M{wx} {wy}V{wy + wh}H{wx + ww}V{wy}Z")
    g += f'<path d="{fr}" fill="url(#wd)" fill-rule="evenodd"/><path d="{fr}" fill-rule="evenodd" filter="url(#wg)"/>'
    g += f'<rect x="{wx + ww / 2 - 3}" y="{wy}" width="6" height="{wh}" fill="url(#wd2)"/><rect x="{wx}" y="{wy + 72}" width="{ww}" height="6" fill="url(#wd)"/>'
    g += path(f"M{wx - 10} {wy - 10}H{wx + ww + 10}", stroke="#c08a58", w=1, extra='opacity=".7"')
    # rebord : bougie qui vacille, pomme de pin, petit sapin en bois
    sy = wy + wh + 10
    g += f'<rect x="{wx - 22}" y="{sy}" width="{ww + 44}" height="10" rx="2" fill="url(#wd)"/><rect x="{wx - 22}" y="{sy}" width="{ww + 44}" height="2" fill="#c08a58" opacity=".7"/>'
    cx = wx + 40
    g += f'<circle cx="{cx}" cy="{sy - 30}" r="26" fill="url(#cg)"/>'
    g += f'<rect x="{cx - 6}" y="{sy - 22}" width="12" height="22" rx="2" fill="#f4ead8"/><rect x="{cx - 6}" y="{sy - 22}" width="4" height="22" fill="#fff" opacity=".6"/>'
    g += path(f"M{cx - 6} {sy - 20}q3 4 0 8", stroke="#e2d4ba", w=1.4)
    g += (f'<g style="transform-origin:{cx}px {sy - 24}px;transform-box:view-box;animation:fl 1.4s ease-in-out infinite">'
          + path(f"M{cx} {sy - 36}C{cx + 5} {sy - 30} {cx + 4} {sy - 24} {cx} {sy - 24}C{cx - 4} {sy - 24} {cx - 5} {sy - 30} {cx} {sy - 36}Z", "#ffb347")
          + path(f"M{cx} {sy - 32}C{cx + 2.4} {sy - 28} {cx + 2} {sy - 25} {cx} {sy - 25}C{cx - 2} {sy - 25} {cx - 2.4} {sy - 28} {cx} {sy - 32}Z", "#fff4c8") + "</g>")
    tx = wx + ww - 30
    g += path(f"M{tx} {sy}V{sy - 6}", stroke="#5a3218", w=3) + path(f"M{tx - 14} {sy - 6}L{tx} {sy - 40}L{tx + 14} {sy - 6}Z", "url(#wd2)", "#3a1e0a", .8)
    g += path(f"M{tx - 8} {sy - 18}H{tx + 8}M{tx - 5} {sy - 28}H{tx + 5}", stroke="#e9b949", w=1) + f'<circle cx="{tx}" cy="{sy - 41}" r="2" fill="{GOLD}"/>'
    # guirlande de sapin en haut avec boules de verre soufflé et étoiles de papier
    garl = [(-10, 18), (60, 34), (140, 24), (220, 38), (300, 26), (380, 36), (450, 20)]
    gd = crm(garl, False)
    g += path(gd, stroke="#0f2a1c", w=16) + path(gd, stroke="#1d4a30", w=11)
    for i in range(140):
        t = i / 139
        k = min(int(t * 6), 5)
        u = t * 6 - k
        (x0, y0), (x1, y1) = garl[k], garl[k + 1]
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + 3 * math.sin(u * math.pi)
        a = R.uniform(0, 360)
        g += f'<path d="M0 0L{f(R.uniform(6, 10))} 0" stroke="{R.choice(("#2f6b44", "#3d7d52", "#245a38", "#163d27"))}" stroke-width="1.6" transform="translate({f(x)} {f(y + R.uniform(-5, 5))}) rotate({f(a)})"/>'
    lights = "".join(f'<circle cx="{x}" cy="{y}" r="2.2" fill="#ffd27a" style="animation:tw {2 + (x % 3) * .6:.1f}s ease-in-out {-(x % 5) * .4:.1f}s infinite"/><circle cx="{x}" cy="{y}" r="5" fill="#ffd27a" opacity=".25"/>'
                     for x, y in ((20, 26), (92, 32), (170, 30), (250, 34), (330, 30), (410, 30)))
    g += lights
    for x, y, b, s in ((48, 46, "c", .55), (118, 44, "g", .48), (196, 50, "u", .5), (276, 46, "c", .44), (352, 50, "g", .52), (424, 40, "u", .42)):
        g += f'<g transform="translate({x} {y - 12})"><g style="transform-origin:0 0;animation:sb {4 + x % 3}s ease-in-out infinite">' + path("M0 0V8", stroke=GOLD, w=.6) + use(b + "ba", 0, 22 * s + 8, s) + "</g></g>"
    for x, y in ((84, 52), (236, 56), (392, 52)):
        st = "M0 -7L1.8 -2.3L6.7 -2.2L2.9 1L4.2 5.7L0 3L-4.2 5.7L-2.9 1L-6.7 -2.2L-1.8 -2.3Z"
        g += path(f"M{x} {y - 14}V{y - 7}", stroke="#c9b48a", w=.5) + f'<path d="{st}" transform="translate({x} {y})" fill="#f3e3c3" stroke="#a88a5a" stroke-width=".5"/><path d="M0 -7L0 3M-6.7 -2.2L4.2 5.7M6.7 -2.2L-4.2 5.7" transform="translate({x} {y})" stroke="#c9ac7a" stroke-width=".35"/>'
    return d + g


def cable_knit():
    """Tricot torsadé rouge sombre (torsade + côtes), en tuile."""
    g = '<rect width="40" height="40" fill="#2c0b10"/>'
    for x in (2, 6, 34, 38):
        g += "".join(f'<path d="M{x - 1.6} {y}q1.6 2 1.6 4.6M{x + 1.6} {y}q-1.6 2 -1.6 4.6" stroke="#3a1018" stroke-width="1.6" fill="none"/>' for y in range(0, 40, 5))
    g += '<path d="M14 0C14 10 26 10 26 20C26 30 14 30 14 40" stroke="#16050a" stroke-width="7" fill="none"/><path d="M14 0C14 10 26 10 26 20C26 30 14 30 14 40" stroke="#45141c" stroke-width="5" fill="none"/>'
    g += '<path d="M26 0C26 10 14 10 14 20" stroke="#16050a" stroke-width="7" fill="none"/><path d="M26 0C26 10 14 10 14 20" stroke="#4f1822" stroke-width="5" fill="none"/>'
    g += '<path d="M14 20C14 30 26 30 26 40" stroke="#16050a" stroke-width="7" fill="none"/><path d="M14 20C14 30 26 30 26 40" stroke="#4f1822" stroke-width="5" fill="none"/>'
    g += '<path d="M24.6 2C24 6 20 8 17 11M15.4 22C16 26 20 28 23 31" stroke="#6a2a36" stroke-width="1" fill="none" opacity=".7"/>'
    return svg(g, "0 0 40 40")


def corner_detail():
    """Bas droite : paquet en papier kraft, ficelle, brin de houx, étiquette."""
    g = "<defs>" + lg("kr", [(0, "#c99a62"), (1, "#8a6034")]) + lg("kr2", [(0, "#a87a46"), (1, "#6a4626")]) + grain("kg", ".9", 2, .2, (.3, .2, .1), 3) + "</defs>"
    g += path("M30 120L30 70L100 62L132 72L132 122Z", "#00000055")
    g += path("M26 116V66L96 58V110Z", "url(#kr)", "#4a2e12", .8) + path("M96 58L128 68V118L96 110Z", "url(#kr2)", "#4a2e12", .8)
    g += path("M26 66L58 50L128 68L96 58Z", "#d9b07a", "#4a2e12", .8)
    g += '<path d="M26 116V66L96 58V110Z" filter="url(#kg)"/>'
    g += path("M61 62V114M112 63V114M44 58L112 64", stroke="#f2ead8", w=1.6) + path("M61 62V114", stroke="#b8a888", w=.5)
    g += path("M80 56C70 44 58 46 62 54C64 58 72 58 80 56C88 44 100 44 98 52C96 58 88 58 80 56Z", "none", "#f2ead8", 1.6)
    for a, x, y in ((-30, 74, 52), (20, 88, 50)):
        g += f'<path d="M0 0C4 -3 8 -2 12 0C10 2 11 5 8 6C6 4 4 6 2 4C2 2 0 2 0 0Z" fill="#1f5a34" stroke="#0e3018" stroke-width=".6" transform="translate({x} {y}) rotate({a})"/>'
    g += "".join(f'<circle cx="{x}" cy="{y}" r="2.4" fill="#c8102e" stroke="#5a0410" stroke-width=".5"/><circle cx="{x - .7}" cy="{y - .8}" r=".7" fill="#fff" opacity=".8"/>' for x, y in ((80, 54), (83.5, 56.5), (78, 57.5)))
    g += path("M112 90L132 98L130 110L110 102Z", "#f4ead8", "#8a7a5a", .6) + '<circle cx="113.5" cy="94" r="1.2" fill="#8a7a5a"/>' + path("M112 94C106 92 104 86 112 80", stroke="#f2ead8", w=.8)
    return svg(g, "0 0 140 128")


def build():
    css = [
        fx_css("xm-flocons", scene(), "0 0 300 300", "xMaxYMid slice"),
        pcard_css("xm-magic",
                  f"{corner_detail()} right 2px bottom 0/124px 113px no-repeat,radial-gradient(80% 50% at 90% 100%,#5a1a10aa,#0000 70%),linear-gradient(#0000,#14040888),{cable_knit()} 0 0/26px 26px",
                  top_scene(), "0 0 440 240", top_par="xMidYMid slice",
                  after="background:radial-gradient(40% 30% at 30% 0,#ffcf8a22,#0000 70%);transform-origin:30% 0",
                  after_anim="xmwarm 3.2s ease-in-out infinite alternate",
                  kf="@keyframes xmwarm{from{opacity:.6}to{opacity:1}}"),
    ]
    return {
        "css": "\n".join(css),
        "labels": {"pcard": [["xm-magic", "Veillée de Noël"]], "effect": [["xm-flocons", "Boule et flocons de papier"]]},
        "en": {"Veillée de Noël": "Christmas Eve", "Boule et flocons de papier": "Glass bauble and paper snowflakes"},
    }


if __name__ == "__main__":
    write("christmas-magic", "pack_christmas_magic.py", build())
