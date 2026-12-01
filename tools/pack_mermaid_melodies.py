"""Pack « Mélodie des sirènes » (collection Sirènes) : perles arc-en-ciel, dauphins nacrés, bulles irisées, vagues, nageoire de sirène. Écrit packs/mermaid-melodies.js.

Créations originales. Lancer : .venv/Scripts/python.exe tools/pack_mermaid_melodies.py
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, star, svg  # noqa: E402

PINK, VIO, AQUA = "#ff9bd2", "#b48cff", "#5fe3e0"


def grad(i, stops, kind="linear", attrs='x1="0" y1="0" x2="0" y2="1"'):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a is not None else "") + "/>" for o, c, a in stops)
    return f'<{kind}Gradient id="{i}" {attrs}>{s}</{kind}Gradient>'


GRADS = (
    grad("pr", [(0, "#fff", None), (.35, "#ffd3ee", None), (.7, "#c9b3ff", None), (1, "#8fe6ee", None)], "radial", 'cx=".35" cy=".3" r=".8"')
    + grad("pa", [(0, "#fff", None), (.5, "#bff3f1", None), (1, "#7ed2e8", None)], "radial", 'cx=".35" cy=".3" r=".8"')
    + grad("pv", [(0, "#fff", None), (.5, "#e1d2ff", None), (1, "#a98bf0", None)], "radial", 'cx=".35" cy=".3" r=".8"')
    + grad("bb", [(0, "#8ff0ff", None), (.5, "#ffa6dc", None), (1, "#c3a2ff", None)], "linear", 'x1="0" y1="0" x2="1" y2="1"')
    + grad("dg", [(0, "#a9ecff", None), (.5, "#dccbff", None), (1, "#ffc9e8", None)], "linear", 'x1="0" y1="0" x2="1" y2="1"')
    + grad("fg", [(0, "#ff9bd2", None), (.5, "#c3a2ff", None), (1, "#5fe3e0", None)])
    + grad("w1", [(0, "#7fe8e6", .85), (1, "#7a6cf0", .85)])
    + grad("w2", [(0, "#ffb0dc", .8), (1, "#9a7cf5", .8)])
    + grad("sea", [(0, "#58d6e4", None), (.55, "#7d78f0", None), (1, "#2c2a86", None)])
    + grad("sky", [(0, "#6d63e8", None), (.55, "#f0a0d8", None), (1, "#ffe3f1", None)])
    + grad("glw", [(0, "#fff", .9), (.4, "#ffc2ea", .45), (1, "#ffc2ea", 0)], "radial", 'cx=".5" cy=".5" r=".5"')
    + grad("sh", [(0, "#ffd3ee", None), (1, "#b894f5", None)]))
STYLE = ('<style>@keyframes rise{from{transform:translateY(120px)}to{transform:none}}'
         '@keyframes calm{0%,62%{opacity:1}100%{opacity:.3}}'
         '@keyframes brise{0%{transform:translateY(0);opacity:0}12%{opacity:1}100%{transform:translateY(-250px);opacity:0}}'
         '@keyframes sweepx{from{transform:translateX(0)}to{transform:translateX(160px)}}'
         '@keyframes sweepn{from{transform:translateX(0)}to{transform:translateX(-150px)}}'
         '@keyframes arc{0%{transform:translateY(0) rotate(-60deg);opacity:0;animation-timing-function:cubic-bezier(.2,.7,.3,1)}8%{opacity:1}'
         '50%{transform:translateY(-110px) rotate(0);animation-timing-function:cubic-bezier(.7,0,.8,.3)}92%{opacity:1}100%{transform:translateY(0) rotate(60deg);opacity:0}}'
         '@keyframes sweepl{0%{transform:translateX(0)}34%,100%{transform:translateX(150px)}}'
         '@keyframes arcl{0%{transform:translateY(0) rotate(-60deg);opacity:0}3%{opacity:1}17%{transform:translateY(-95px) rotate(0)}31%{opacity:1}'
         '34%,100%{transform:translateY(0) rotate(60deg);opacity:0}}'
         '@keyframes slide{from{transform:translateX(-30px)}to{transform:translateX(30px)}}'
         '@keyframes lightson{from{opacity:0}to{opacity:1}}'
         '@keyframes ring{from{transform:scale(.2);opacity:.9}to{transform:scale(1.6);opacity:0}}'
         '@keyframes rays{0%,100%{opacity:.25}50%{opacity:.6}}</style>')
DEFS = "<defs>" + GRADS + "</defs>" + STYLE


def sv(inner, vb, extra=""):
    """svg() avec seulement les dégradés dont l'élément se sert (fichier plus léger)."""
    ids = set(re.findall(r"url\(#(\w+)\)", inner))
    g = "".join(m.group(0) for m in re.finditer(r'<(radial|linear)Gradient id="(\w+)".*?</\1Gradient>', GRADS, flags=re.S) if m.group(2) in ids)
    return svg(f"<defs>{g}</defs>" + STYLE + inner, vb, extra)


def pol(a, r, cx=50, cy=50):
    t = math.radians(a)
    return cx + r * math.sin(t), cy - r * math.cos(t)


def pearl(x, y, r, g="pr", d=0):
    return (f'<g {A("glow", 3 + d % 2, delay=d)}><circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 1.9:.1f}" fill="url(#glw)" opacity=".6"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="url(#{g})" stroke="#fff" stroke-width="{r * .12:.2f}" stroke-opacity=".7"/>'
            f'<ellipse cx="{x - r * .35:.1f}" cy="{y - r * .4:.1f}" rx="{r * .3:.1f}" ry="{r * .2:.1f}" fill="#fff" transform="rotate(-30 {x - r * .35:.1f} {y - r * .4:.1f})"/></g>')


def bubble(x, y, r, d=0, anim=True):
    b = (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#fff" fill-opacity=".1" stroke="url(#bb)" stroke-width="{max(.7, r * .13):.2f}"/>'
         f'<path d="M{x - r * .6:.1f} {y - r * .1:.1f}A{r * .65:.1f} {r * .65:.1f} 0 0 1 {x - r * .1:.1f} {y - r * .6:.1f}" fill="none" stroke="#fff" stroke-width="{max(.6, r * .13):.2f}" stroke-linecap="round" opacity=".9"/>'
         f'<circle cx="{x + r * .4:.1f}" cy="{y + r * .45:.1f}" r="{r * .1:.1f}" fill="#fff" opacity=".8"/>')
    return f'<g {A("bob", 2.6 + (d % 3) * .6, delay=d)}>{b}</g>' if anim else b


def dolphin(x=0, y=0, s=1, rot=0, flip=False):
    """Dauphin nacré en saut (profil, museau à droite) : dos irisé, ventre rose, nageoires, queue en deux lobes, reflet."""
    body = ('<path d="M2 9C-4 7-10 2-17 0C-16 6-12 9-8 11C-12 15-16 17-20 21C-12 21-5 17 1 13Z" fill="url(#dg)" stroke="#8b78e0" stroke-width=".9" stroke-linejoin="round"/>'
            '<path d="M26 -12C32 -22 40 -22 44 -19C38 -17 36 -13 34 -11Z" fill="url(#dg)" stroke="#8b78e0" stroke-width=".9" stroke-linejoin="round"/>'
            '<path d="M0 9C8 -6 26 -14 44 -10C52 -8 58 -3 63 0L72 2C72 5 68 6 64 6C58 8 54 13 46 16C30 22 10 20 0 9Z" fill="url(#dg)" stroke="#8b78e0" stroke-width="1" stroke-linejoin="round"/>'
            '<path d="M6 12C22 22 42 19 56 9C48 17 40 19 30 19C20 19 12 16 6 12Z" fill="#ffe1f2" opacity=".85"/>'
            '<path d="M44 14C42 23 36 27 29 26C33 22 35 18 36 14Z" fill="url(#dg)" stroke="#8b78e0" stroke-width=".9" stroke-linejoin="round"/>'
            '<path d="M12 2C22 -8 34 -11 45 -8" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".8"/>'
            '<path d="M65 4C61 6 58 5 56 3" fill="none" stroke="#8b78e0" stroke-width=".9" stroke-linecap="round"/>'
            '<circle cx="55" cy="-.5" r="1.8" fill="#4a2d7a"/><circle cx="54.4" cy="-1.1" r=".6" fill="#fff"/>')
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({-s if flip else s} {s}) translate(-34 -4)">{body}</g>'


def shell(x, y, s=1, rot=0):
    """Coquille Saint-Jacques nacrée."""
    ribs = "".join(f'<path d="M0 0L{22 * math.sin(math.radians(a)):.1f} {-24 * math.cos(math.radians(a)):.1f}" stroke="#d9a6ee" stroke-width=".8"/>' for a in range(-48, 49, 16))
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({s})"><path d="M0 0C-18 -4-24 -22-12 -29C-6 -32 6 -32 12 -29C24 -22 18 -4 0 0Z" fill="url(#sh)" stroke="#fff" stroke-width="1.2" stroke-linejoin="round"/>{ribs}'
            '<path d="M-6 -3L6 -3L4 2L-4 2Z" fill="#e8c8f7" stroke="#fff" stroke-width=".8"/><path d="M-10 -22C-6 -27 4 -28 8 -26" stroke="#fff" stroke-width="1.4" fill="none" stroke-linecap="round" opacity=".8"/></g>')


def tailfin(x, y, s=1, rot=0, d=0):
    """Nageoire de sirène : deux lobes en dégradé rose-violet-turquoise, écailles et rayons, qui ondule."""
    scales = "".join(f'<path d="M{-8 + i % 2 * 4 + k * 8} {10 + i * 7}q4 5 8 0" fill="none" stroke="#fff" stroke-width=".9" opacity=".7"/>' for i in range(3) for k in range(2 - (i == 2) * 1))
    g = ('<path d="M-4 0C-7 14-22 24-32 44C-20 38-9 40 0 54C9 40 20 38 32 44C22 24 7 14 4 0Z" fill="url(#fg)" stroke="#fff" stroke-width="1.5" stroke-linejoin="round"/>'
         '<path d="M0 6L-22 40M0 6L-10 44M0 6L10 44M0 6L22 40" stroke="#fff" stroke-width=".8" opacity=".55" fill="none"/>' + scales +
         '<path d="M-14 24C-10 20-6 16-4 8" stroke="#fff" stroke-width="2" stroke-linecap="round" fill="none" opacity=".7"/>')
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><g {A("wag", 2.6, "0px 0px", d, "infinite alternate")}>{g}</g></g>'


def wave(x0, x1, y, amp, wl, fill, crest="#fff", ph=0, fillit=True):
    pts = []
    x = x0
    while x <= x1 + wl:
        pts.append(x)
        x += wl / 2
    d = f"M{x0} {y}"
    for i, px in enumerate(pts[:-1]):
        up = -amp if (i + ph) % 2 == 0 else amp
        d += f"Q{px + wl / 4:.1f} {y + up:.1f} {px + wl / 2:.1f} {y}"
    top = d
    d += f"V{y + 400}H{x0}Z"
    return (f'<path d="{d}" fill="{fill}"/>' if fillit else "") + f'<path d="{top}" fill="none" stroke="{crest}" stroke-width="1.6" stroke-linecap="round" opacity=".85"/>'


# ── Décoration d'avatar : couronne de perles arc-en-ciel, dauphin qui saute à droite, nageoire à gauche, vague et bulles
ANG = list(range(-72, 73, 12))
PG = ["pr", "pa", "pv"]
CROWN = (f'<path d="M{pol(-76, 53)[0]:.1f} {pol(-76, 53)[1]:.1f}A53 53 0 0 1 {pol(76, 53)[0]:.1f} {pol(76, 53)[1]:.1f}" fill="none" stroke="#fff" stroke-width="1.2" opacity=".8"/>'
         + "".join(pearl(*pol(a, 53), 3.7 - abs(a) / 50, PG[i % 3], i * .45) for i, a in enumerate(ANG))
         + pearl(50, -7, 6.2, "pr", .2) + star(50, -18, 4, "#fff", .5) + star(22, -12, 2.6, "#ffd3ee", 1.2) + star(80, -12, 2.6, "#c9f6f5", .8))
FRAME = (CROWN
         + f'<g {A("bob", 3)}>' + dolphin(104, 58, .5, -72) + "</g>"
         + wave(24, 100, 108, 2.4, 14, "#5fe3e0", "#7fe8e6", 0, False) + wave(30, 96, 113, 2, 12, "#ff9bd2", "#ffb0dc", 1, False)
         + tailfin(20, 93, .4, 28, .4)
         + bubble(-8, 30, 4, .3) + bubble(-4, 14, 2.6, 1.2) + bubble(112, 18, 3, .8) + bubble(112, 96, 2.4, 1.7)
         + star(112, 38, 2.6, "#fff", .3) + star(-10, 60, 2.4, "#c9f6f5", 1))

# ── Cadre de profil : guirlande de perles + coquille en haut à gauche, dauphin qui saute en haut à droite, bas léger
TL = ('<path d="M-6 10C20 14 36 34 40 58" fill="none" stroke="#fff" stroke-width="1" opacity=".8"/>'
      + "".join(pearl(*p, r, PG[i % 3], i * .4) for i, (p, r) in enumerate(zip(((-2, 11), (8, 14), (18, 19), (26, 26), (32, 34), (36, 43), (38, 52)), (2.8, 3, 3.3, 3.6, 3.8, 3.4, 3.2))))
      + shell(24, 4, .85, 168) + pearl(0, 38, 4, "pv", .8)
      + bubble(52, 22, 4.4, .6) + bubble(62, 40, 2.8, 1.4) + bubble(4, 62, 3.2, 1.8)
      + star(54, 8, 3, "#fff", .2) + star(14, 58, 2.4, "#ffd3ee", .9))
TR = (wave(2, 120, 66, 2.6, 18, "url(#w1)") + f'<g {A("bob", 3.4)}>' + dolphin(66, 24, .72, -38) + "</g>"
      + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity=".85" {A("tw", 2, delay=i * .4)}/>' for i, (x, y, r) in enumerate(((36, 50, 1.6), (44, 56, 1.2), (30, 58, 1), (92, 40, 1.4))))
      + bubble(100, 12, 3.4, .5) + bubble(90, 28, 2.2, 1.3) + star(24, 14, 3, "#fff", .6) + star(104, 52, 2.4, "#c9f6f5", 1.1))

# ── Effet de profil : vague qui monte, bulles qui remontent, deux dauphins qui sautent en arc, puis quelques bulles calmes
def jump(x, y, delay, back=False, s=1.0):
    sw = "sweepn" if back else "sweepx"
    return (f'<g transform="translate({x} {y})"><g style="animation:{sw} 1.7s linear {delay}s both"><g style="animation:arc 1.7s linear {delay}s both">'
            + dolphin(0, 0, s, 0, back) + '</g></g>'
            + f'<g style="transform-box:fill-box;transform-origin:center;animation:ring .7s ease-out {delay}s both"><ellipse rx="22" ry="5" fill="none" stroke="#fff" stroke-width="1.5"/></g>'
            + '</g>')


RISE = [(40, 290, 7, .2), (86, 296, 4, .6), (130, 292, 9, 1.0), (176, 298, 5, 1.4), (214, 290, 7, 1.8), (258, 296, 4, .4), (240, 292, 8, 2.7), (66, 296, 5, 3.1)]
SCENE = ('<g style="animation:calm 6.4s ease-out forwards">'
         '<rect y="150" width="300" height="150" fill="url(#glw)" opacity=".5" style="animation:lightson 1.4s ease-out both"/>'
         + "".join(f'<g style="animation:rise {1.5 + i * .3}s cubic-bezier(.2,.8,.2,1) {i * .2}s both"><g opacity=".6" {A("slide", 5 + i * 1.5, delay=i * 1.2, extra="infinite alternate")}>'
                   + wave(-40, 340, y, 5 + i * 1.2, 36 + i * 8, f"url(#{g})", "#fff", i) + '</g></g>'
                   for i, (y, g) in enumerate(((232, "w2"), (250, "w1"), (270, "w2"))))
         + "".join(f'<g style="animation:brise 2.6s ease-out {d}s both"><g transform="translate(0 0)">{bubble(x, y, r, anim=False)}</g></g>' for x, y, r, d in RISE)
         + "".join(pearl(x, 296, 5, g, i) for i, (x, g) in enumerate(((36, "pr"), (232, "pa"), (270, "pv"))))
         + "".join(f'<g {A("bob", 3 + i, delay=i)}>{bubble(x, y, r, anim=False)}</g>' for i, (x, y, r) in enumerate(((60, 200, 5), (250, 180, 6), (150, 120, 3.4), (22, 120, 4), (276, 96, 3))))
         + '</g>'
         + jump(30, 236, 1.0, False) + jump(264, 236, 2.4, True, .85)
         + "".join(star(x, y, s, "#fff", i * .4) for i, (x, y, s) in enumerate(((60, 110, 4), (220, 70, 4), (130, 40, 3), (270, 150, 3)))))

# ── Bandeau : perle-soleil, mer irisée, dauphins sauteurs, sirène (queue) qui ondule, coquille à perle, bulles
def cyc(name, dur, delay):
    return f'style="animation:{name} {dur}s linear {-delay}s infinite"'


def loop_dolphin(x, y, delay, back=False, s=1):
    sw = "sweepl"
    return (f'<g transform="translate({x} {y}) scale({-1 if back else 1} 1)"><g {cyc(sw, 7, delay)}><g {cyc("arcl", 7, delay)}>' + dolphin(0, 0, s) + '</g></g></g>')


BANNER = ('<rect width="800" height="240" fill="url(#sky)"/>'
          + f'<g {A("glow", 5)}><circle cx="400" cy="112" r="100" fill="url(#glw)"/></g>'
          '<circle cx="400" cy="112" r="56" fill="url(#pr)" stroke="#fff" stroke-width="2.5"/><ellipse cx="380" cy="90" rx="16" ry="9" fill="#fff" opacity=".85" transform="rotate(-30 380 90)"/>'
          + "".join(f'<circle cx="400" cy="112" r="{r}" fill="none" stroke="#fff" stroke-width="1" opacity=".5"/>' for r in (68, 82))
          + "".join(star(x, y, s, "#fff", i * .45, 3) for i, (x, y, s) in enumerate(((60, 28, 3), (170, 60, 2.2), (250, 24, 2.6), (560, 30, 2.6), (660, 62, 2.2), (740, 26, 3), (330, 60, 2), (490, 52, 2))))
          + "".join(f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{h}" fill="#fff" opacity=".55"/>' for x, y, w, h in ((110, 74, 60, 11), (150, 66, 40, 10), (690, 88, 62, 11), (650, 80, 36, 9)))
          + '<rect y="112" width="800" height="128" fill="url(#sea)"/>'
          + '<path d="M340 112L300 240M400 112L400 240M460 112L500 240" stroke="#fff" stroke-width="30" opacity=".12" ' + A("rays", 5) + '/>'
          + "".join(f'<g {A("slide", 6 + i * 2, delay=i * 1.5, extra="infinite alternate")}>' + wave(-80, 880, 116 + i * 22, 3 + i, 40 + i * 14, f"url(#{g})", "#fff", i) + '</g>'
                    for i, g in enumerate(("w1", "w2", "w1"))).replace('stroke-width="1.6"', 'stroke-width="1.4"')
          + '<rect y="196" width="800" height="44" fill="#241e6e" opacity=".55"/>'
          + loop_dolphin(230, 130, 0, False, 1.3) + loop_dolphin(580, 130, 3.5, True, 1.1)
          + tailfin(318, 176, 1.25, 186, .2) + tailfin(486, 182, .8, 176, 1.1)
          + shell(400, 232, 2) + pearl(400, 208, 10, "pr", .3)
          + "".join(f'<g style="animation:brise {3 + i % 3}s ease-out {-i * .7}s infinite"><g>{bubble(x, 232, r, anim=False)}</g></g>' for i, (x, r) in enumerate(((60, 6), (140, 4), (210, 8), (300, 3.4), (500, 4), (590, 7), (740, 6), (440, 3))))
          + "".join(pearl(x, 232, r, g, i) for i, (x, r, g) in enumerate(((120, 5, "pa"), (178, 4, "pr"), (630, 5, "pv"), (700, 4, "pa")))))

SLICE = "preserveAspectRatio='xMidYMid slice'"
EXTRA = [("TL", "-8 -4 76 76", 450, 450), ("TR", "0 -2 120 76", 600, 380)]
CSS = [
    f'.av.fr-si-couronne::before{{inset:-20%;border-radius:0;border:0;background:{sv(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
    '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px #ff9bd299) drop-shadow(0 2px 3px #0007)}.fr-si-couronne::after{content:none}',
    '.pfr.pf-si-lagon{box-shadow:inset 0 0 0 2px #ff9bd2aa,inset 0 0 18px #5fe3e044;background:none}'
    f'.pfr.pf-si-lagon::before{{background:{sv(TL, "-8 -4 76 76")} top left/110px 110px no-repeat}}'
    f'.pfr.pf-si-lagon::after{{background:{sv(TR, "0 -2 120 76")} top right/150px 95px no-repeat}}',
    f'.pfx-si-dauphins::before{{background:{sv(SCENE, "0 0 300 300", "preserveAspectRatio=\'xMidYMax slice\'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-si-dauphins::after{{display:none}}',
    f'.banner.bn-si-recif{{background:{sv(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    f'.nf-si-perle{{color:#fff0fa;text-shadow:0 0 3px {PINK},0 0 10px {VIO},0 0 20px #5fe3e0aa;animation:si-shine 6s ease-in-out infinite}}'
    '@keyframes si-shine{0%,100%{filter:none}50%{filter:brightness(1.2)}}@media (prefers-reduced-motion:reduce){.nf-si-perle{animation:none}}',
]
CURSOR = ('<defs><linearGradient id="d" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#a9ecff"/><stop offset=".5" stop-color="#dccbff"/><stop offset="1" stop-color="#ffc9e8"/></linearGradient></defs>'
          '<g transform="translate(15 15) rotate(-135) scale(.27 -.27) translate(-34 -4)">'
          '<path d="M2 9C-4 7-10 2-17 0C-16 6-12 9-8 11C-12 15-16 17-20 21C-12 21-5 17 1 13Z" fill="url(#d)" stroke="#7a68d8" stroke-width="3"/>'
          '<path d="M26 -12C32 -22 40 -22 44 -19C38 -17 36 -13 34 -11Z" fill="url(#d)" stroke="#7a68d8" stroke-width="3"/>'
          '<path d="M0 9C8 -6 26 -14 44 -10C52 -8 58 -3 63 0L72 2C72 5 68 6 64 6C58 8 54 13 46 16C30 22 10 20 0 9Z" fill="url(#d)" stroke="#7a68d8" stroke-width="3.2" stroke-linejoin="round"/>'
          '<path d="M44 14C42 23 36 27 29 26C33 22 35 18 36 14Z" fill="url(#d)" stroke="#7a68d8" stroke-width="3"/><circle cx="55" cy="-.5" r="2.6" fill="#4a2d7a"/>'
          '<path d="M12 2C22 -8 34 -11 45 -8" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"/></g>')


def dot(col, ring=False):
    if ring:
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8ff0ff"/>'
                '<stop offset=".5" stop-color="#ffa6dc"/><stop offset="1" stop-color="#c3a2ff"/></linearGradient></defs><circle cx="10" cy="10" r="8" fill="#fff" fill-opacity=".15" stroke="url(#g)" stroke-width="1.8"/>'
                '<path d="M5 9A5 5 0 0 1 9 5" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/></svg>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><defs><radialGradient id="g" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fff"/>'
            f'<stop offset=".5" stop-color="{col}"/><stop offset="1" stop-color="#b48cff"/></radialGradient></defs><circle cx="10" cy="10" r="8" fill="url(#g)"/></svg>')


PACK = {
    "css": "\n".join(CSS),
    "curs": {"si-dauphin": [CURSOR, 4, 4]},
    "trails": {"si-bulles": {"sprites": [dot("", True), dot("#ffd3ee"), dot("", True), dot("#bff3f1")], "size": [6, 12], "vx": [-.15, .15], "vy": [-.35, -.1], "life": [600, 1000]}},
    "labels": {"frame": [["si-couronne", "Couronne de perles"]], "pframe": [["si-lagon", "Lagon scintillant"]],
               "effect": [["si-dauphins", "Dauphins sauteurs"]], "banner": [["si-recif", "Récif nacré"]],
               "name": [["si-perle", "Perle irisée"]], "cur": [["si-dauphin", "Dauphin nacré"]], "trail": [["si-bulles", "Bulles irisées"]]},
    "packs": {"mermaid-melodies": ["Mélodie des sirènes", "Perles arc-en-ciel, dauphins nacrés, bulles irisées et nageoire de sirène."]},
    "hero": {"sirenes": ["bn-si-recif", "Nouveau"]},
    "en": {"Couronne de perles": "Pearl crown", "Lagon scintillant": "Sparkling lagoon", "Dauphins sauteurs": "Leaping dolphins", "Récif nacré": "Pearly reef",
           "Perle irisée": "Iridescent pearl", "Dauphin nacré": "Pearly dolphin", "Bulles irisées": "Iridescent bubbles", "Nouveau": "New",
           "Perles arc-en-ciel, dauphins nacrés, bulles irisées et nageoire de sirène.": "Rainbow pearls, pearly dolphins, iridescent bubbles and a mermaid tail."},
}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "mermaid-melodies.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Généré par tools/pack_mermaid_melodies.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(PACK, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
