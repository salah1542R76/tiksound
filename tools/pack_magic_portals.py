"""Pack « Portails et champilunes » v3 : anneaux de runes qui tournent autour de l'avatar et champilunes, arche de pierre à
clé runique envahie de champignons lumineux, ouverture d'un vortex, forêt du grand portail. Traînée : comètes orientées.
Créations originales. Écrit packs/magic-portals.js. Lancer : .venv/Scripts/python.exe tools/pack_magic_portals.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_c import (L, P, an, banner_css, bez, blur, dd, frame_css, g, lg, mir, name_css, offset, once, pfx_css,  # noqa: E402
                     pframe_css, pol, rg, smooth, spark, sprite, sv, taper, use, write, cursor)

PINK, VIO, CYAN, GOLD = "#ff6fd8", "#9b5cff", "#5ce1ff", "#ffd27a"

GLYPHS = ["M0-2A2 2 0 1 1-.1-2ZM0-.4V.4", "M0-2.2L1.9 1.2H-1.9ZM0-.6V.6", "M0-2.2L1.6 0L0 2.2L-1.6 0ZM-2.4 0H2.4", "M-1.4-2A2.2 2.2 0 1 0-1.4 2A1.6 1.6 0 1 1-1.4-2",
          "M-2 0H-1.2M-.4 0H.4M1.2 0H2", "M0-2V2M-1.4-1.4L1.4 1.4M1.4-1.4L-1.4 1.4", "M-1.8 1.6Q0-3 1.8 1.6M0-.2V1.8", "M0-2.2A2.2 2.2 0 1 1-.1-2.2ZM-1.6-1.6L1.6 1.6"]


def runes(r, a0, a1, n, col, w=.7, cx=50, cy=50):
    d = ""
    for i in range(n):
        a = a0 + (a1 - a0) * (i + .5) / n
        x, y = pol(a, r, cx, cy)
        gl = GLYPHS[i % len(GLYPHS)]
        d += f'<path transform="translate({x:.1f} {y:.1f}) rotate({a:.0f})" d="{gl}"/>'
    return f'<g fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{d}</g>'


def arc(r, a0, a1, cx=50, cy=50):
    (x0, y0), (x1, y1) = pol(a0, r, cx, cy), pol(a1, r, cx, cy)
    return f"M{x0:.1f} {y0:.1f}A{r} {r} 0 {1 if a1 - a0 > 180 else 0} 1 {x1:.1f} {y1:.1f}"


DEFS = dd(
    lg("pcp", "#ffe3f7", "#ff8fe0", "#d63fb4", "#6a1470"),
    lg("pcb", "#e3fbff", "#7fe6ff", "#2f8fe0", "#1d2a7a"),
    lg("pcv", "#f1e6ff", "#c09bff", "#7a3fe0", "#2e1470"),
    lg("pst", "#fbf3ff", "#d8c8ec", "#8a78a8"),
    lg("pgd", "#fff6d6", "#ffd27a", "#c08a2a", "#6a4410", x2=.5, y2=1),
    lg("pso", "#8f86a8", "#5c5476", "#2e2842", "#17132a"),
    lg("pmo", "#4f9a72", "#245a46", "#132e2c", "#1a1438"),
    rg("ppg", (PINK, .6), (PINK, .2), (PINK, 0)), rg("pbg", (CYAN, .6), (CYAN, .2), (CYAN, 0)), rg("pvg", ("#c9a6ff", .7), (VIO, .25), (VIO, 0)),
    rg("pvx", ("#ffffff", 1), ("#ffd2f4", .9), ("#b46bff", .7), ("#3a1a8a", .5), ("#1a0b33", 0)),
    lg("psk", "#0c0620", "#22104a", "#4a1f6e", "#7a3a7e"),
    lg("pfg", ("#d9b8ff", 0), ("#d9b8ff", .35), ("#d9b8ff", 0), x2=1, y2=0),
    blur("pbl", 1),
)


def _shroom(cap, glow, k):
    h = 10
    return (f'<g id="sh{k}"><circle cy="{-h}" r="15" fill="url(#{glow})"/>'
            + P(f"M-1.8 0C-1.2-{h * .4:.1f}-2.4-{h * .7:.1f}-1-{h:.1f}H1.6C2.6-{h * .7:.1f} 1.4-{h * .4:.1f} 2 0Z", "url(#pst)", "#4a3a66", .5)
            + P(f"M-8.4-{h - 1:.1f}C-8.6-{h + 9:.1f} 8.6-{h + 9:.1f} 8.4-{h - 1:.1f}C4-{h + 1:.1f}-4-{h + 1:.1f}-8.4-{h - 1:.1f}Z", f"url(#{cap})", "#2a0f3a", .6)
            + L(f"M-6-{h - .4:.1f}L-4.4-{h - 1.6:.1f}M-2.6-{h - .1:.1f}L-1.6-{h - 1.4:.1f}M2.6-{h - .1:.1f}L1.6-{h - 1.4:.1f}M6-{h - .4:.1f}L4.4-{h - 1.6:.1f}", "#2a0f3a", .4, .6)
            + L(f"M-5.6-{h + 3:.1f}C-4-{h + 6.4:.1f}-1-{h + 7:.1f} 1.6-{h + 6.8:.1f}", "#fff", .9, .8)
            + "".join(f'<circle cx="{cx}" cy="{-h - cy:.1f}" r="{r}" fill="#fff" {an("tw", 2.4, j * .6)}/>' for j, (cx, cy, r) in enumerate(((3.6, 4.6, 1), (-2, 5.6, .7), (5.6, 2, .6), (-5, 2.6, .55))))
            + "</g>")


def shroom(x, y, s, cap="pcp", glow="", rot=0, d=0, tall=1):
    """Champilune : pied pâle courbé, chapeau bombé à 4 tons, lamelles, points lumineux, halo."""
    k = {"pcp": "p", "pcb": "b", "pcv": "v"}[cap]
    return use("sh" + k, x, y, s, rot, s * tall if tall != 1 else None)


DEFS.update(dd(_shroom("pcp", "ppg", "p"), _shroom("pcb", "pbg", "b"), _shroom("pcv", "pvg", "v")))


def sprite_dot(x, y, r, col, d=0):
    return f'<g {an("bob2", 3 + d % 1, d)}><circle cx="{x}" cy="{y}" r="{r * 3}" fill="url(#{col})"/><circle cx="{x}" cy="{y}" r="{r * .6}" fill="#fff"/></g>'


# ── Avatar : deux arcs de runes d'or qui tournent en sens contraire (haut droite, bas gauche), grappe de champilunes à gauche,
#    un farfadet qui fait le tour
RING_A = (L(arc(57, -20, 70), "url(#pgd)", 2.4) + L(arc(57, -20, 70), "#6a4410", .4) + L(arc(53, -10, 60), PINK, .6, .7)
          + runes(61.5, -14, 64, 9, CYAN, .8) + "".join(f'<circle cx="{pol(a, 57)[0]:.1f}" cy="{pol(a, 57)[1]:.1f}" r="2" fill="url(#pgd)" stroke="#6a4410" stroke-width=".4"/>' for a in (-20, 25, 70))
          + "".join(f'<circle cx="{pol(a, 57)[0]:.1f}" cy="{pol(a, 57)[1]:.1f}" r=".9" fill="{PINK}" {an("tw", 1.8, k * .5)}/>' for k, a in enumerate((-20, 25, 70))))
RING_B = (L(arc(58, 150, 220), "url(#pgd)", 2) + runes(62, 154, 216, 6, PINK, .8) + L(arc(54, 160, 210), CYAN, .6, .7)
          + "".join(f'<circle cx="{pol(a, 58)[0]:.1f}" cy="{pol(a, 58)[1]:.1f}" r="1.7" fill="url(#pgd)" stroke="#6a4410" stroke-width=".4"/>' for a in (150, 220)))
FRAME = (f'<g {an("spin", 24, 0, tf="linear", origin="50px 50px")}>{RING_A}</g>' + f'<g {an("rspin", 30, 0, tf="linear", origin="50px 50px")}>{RING_B}</g>'
         + P(taper(bez((-16, 78), (-6, 66), (0, 60), (8, 58), 6), 7, 2, .4, 3), "url(#pmo)", "#0e3a2a", .5)
         + shroom(-4, 70, 1.25, "pcp", "ppg", -14, 0, 1.4) + shroom(8, 66, .9, "pcv", "pvg", 10, 1, 1.1) + shroom(-14, 78, .7, "pcb", "pbg", -30, 2)
         + shroom(16, 70, .55, "pcb", "pbg", 22, .5)
         + f'<g {an("spin", 6, 0, tf="linear", origin="50px 50px")}>' + sprite_dot(50, -12, 1.6, "pbg") + "</g>"
         + spark(106, 2, 3, "#fff", .3) + spark(-12, 30, 2, "#ffd2f4", 1.2) + spark(30, 114, 2, "#d9f9ff", 2))

# ── Cadre de profil : arche de pierre en haut (clé de voûte à cercle de runes qui tourne), grappes de champilunes aux coins,
#    liane lumineuse à gauche, petit cercle de runes en bas à droite
def stones(pts, h, seed):
    """Lintel de pierres taillées le long d'une courbe : blocs de tailles inégales, arête claire, fissures, mousse."""
    rr = random.Random(seed)
    out, mossd = "", ""
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        hh = h * rr.uniform(.85, 1.1)
        out += P(f"M{x0:.1f} {y0 - hh / 2:.1f}L{x1:.1f} {y1 - hh / 2:.1f}L{x1 - .6:.1f} {y1 + hh / 2:.1f}L{x0 + .6:.1f} {y0 + hh / 2:.1f}Z", "url(#pso)", "#120e20", .7)
        out += L(f"M{x0 + 1:.1f} {y0 - hh / 2 + 1:.1f}L{x1 - 1:.1f} {y1 - hh / 2 + 1:.1f}", "#c8bfe0", .7, .55)
        if rr.random() < .5:
            mx = x0 + (x1 - x0) * rr.uniform(.3, .7)
            out += L(f"M{mx:.1f} {y0 - 2:.1f}l{rr.uniform(-2, 2):.1f} 3l{rr.uniform(-2, 2):.1f} 3", "#120e20", .5, .7)
        mossd += f"M{x0:.1f} {y0 + hh / 2 - 1:.1f}q{(x1 - x0) / 2:.1f} {rr.uniform(2, 6):.1f} {x1 - x0:.1f} 0"
    return out + f'<path d="{mossd}" fill="none" stroke="url(#pmo)" stroke-width="2.6" stroke-linecap="round"/>'


def vine(pts, seed, bells=()):
    rr = random.Random(seed)
    out = L(smooth(pts), "#1a5a46", 1.4) + L(smooth(pts), CYAN, .5, .7)
    for i in bells:
        x, y = pts[i]
        out += (f'<g transform="translate({x:.1f} {y:.1f})"><g {an("sw", 2.6 + rr.random(), rr.random() * 2, origin="0 0")}>'
                f'<path d="M0 0V4" stroke="#1a5a46" stroke-width=".6"/><circle cy="6.4" r="5" fill="url(#pbg)"/>'
                f'<path d="M-2.4 7.6C-2.6 4.6-1.4 3.4 0 3.4S2.6 4.6 2.4 7.6L1.2 6.8L0 7.8L-1.2 6.8Z" fill="url(#pcb)" stroke="#1d2a7a" stroke-width=".4"/></g></g>')
    return out


KEY = (P("M-13-13H13L10 13H-10Z", "url(#pso)", "#120e20", .8) + L("M-12-12H12", "#c8bfe0", .8, .6)
       + f'<g {an("spin", 16, 0, tf="linear", origin="0 1px")}>' + L("M0-7.6A8.6 8.6 0 1 1-.1-7.6", "url(#pgd)", 1) + runes(6.2, 0, 360, 8, PINK, .45, 0, 1) + "</g>"
       + f'<circle cy="1" r="4" fill="url(#pvx)" {an("pul", 2.4, 0, box=True)}/>')
def mound(pts, seed):
    """Motte de mousse irrégulière (coin du cadre)."""
    return P(taper(pts, 13, 3, .9, seed), "url(#pmo)", "#0a1f1c", .6) + L(smooth(offset(pts, -4.5)[:-2]), "#9fffe0", .6, .45)


def colony(seed, caps):
    """Coin de champilunes : motte de mousse en diagonale, champignons qui poussent vers le haut, clochettes qui pendent."""
    c1, c2, c3 = caps
    return (g(shroom(70, 30, 1.5, c2, "", 14, 0, 1.6) + shroom(104, 16, 1.2, c3, "", -8, 0, 1.4), extra='filter="url(#pbl)" opacity=".55"')
            + vine(bez((22, 58), (28, 64), (18, 68), (24, 72), 4), seed, (4,)) + vine(bez((62, 36), (58, 48), (66, 56), (60, 66), 6), seed + 1, (3, 6))
            + mound(bez((-10, 64), (24, 56), (64, 32), (128, -6), 10), seed)
            + shroom(12, 56, 2.5, c1, "", -12, 0, 1.3) + shroom(36, 46, 1.8, c2, "", 8, 0, 1.25) + shroom(-2, 66, 1.2, c3, "", -34, 0)
            + shroom(58, 34, 1.3, c3, "", 14, 0, 1.2) + shroom(48, 44, .9, c1, "", 26, 0) + shroom(80, 20, 1, c1, "", 6, 0, 1.2)
            + shroom(100, 8, .8, c2, "", 16, 0) + shroom(26, 54, .8, c3, "", -24, 0)
            + sprite_dot(88, 40, 1.4, "ppg", .3) + sprite_dot(130, 18, 1.2, "pbg", 1.4) + sprite_dot(30, 22, 1.1, "pvg", 2.1)
            + spark(70, 8, 2.4, "#fff", .5 + seed % 2) + spark(150, 8, 1.8, "#ffd2f4", 1.6))


TOP_L = colony(3, ("pcp", "pcv", "pcb"))
TOP_R = mir(colony(5, ("pcb", "pcp", "pcv")), 185)
TOP_C = (vine([(6, 0), (8, 6), (14, 12)], 1) + vine([(34, 0), (32, 6), (26, 12)], 2) + f'<g transform="translate(20 26)">{KEY}</g>')
BOT_R = (f'<g transform="translate(40 34)"><g {an("rspin", 20, 0, tf="linear", origin="0 0")}>' + L("M0-22A22 22 0 1 1-.1-22", "url(#pgd)", 1.4) + L("M0-17A17 17 0 1 1-.1-17", PINK, .5, .7)
         + runes(19.5, 0, 360, 14, CYAN, .7, 0, 0) + "</g>" + f'<circle r="9" fill="url(#pvx)" {an("pul", 2.6, 0, box=True)}/></g>'
         + shroom(70, 66, 1.2, "pcp", "ppg", 8, 0, 1.2) + shroom(84, 66, .8, "pcb", "pbg", 20, 1))
PF_CSS = pframe_css("pt-champilune", [
    (sv(TOP_L, "0 -4 185 76", DEFS), "left top/auto 100%"),
    (sv(TOP_R, "0 -4 185 76", DEFS), "right top/auto 100%"),
    (sv(TOP_C, "0 0 40 42", DEFS), "center top/auto 50px"),
], 99, 0, [
    (sv(BOT_R, "0 0 96 72", DEFS), "right 4px bottom 4px/88px 66px"),
], "#b46bff55", "inset 0 0 0 1px #b46bff2a")

# ── Effet de profil : un cercle de runes s'ouvre en haut à droite, le vortex tourbillonne, éclair, les farfadets jaillissent
#    en spirale et filent vers la gauche, puis le portail se referme ; il reste un petit glyphe qui tourne
EFX = ("@keyframes gone{0%,74%{opacity:1}100%{opacity:0}}"
       "@keyframes open{0%{transform:scale(0) rotate(-180deg);opacity:0}100%{transform:scale(1) rotate(0);opacity:1}}"
       "@keyframes close{0%,70%{transform:scale(1)}100%{transform:scale(0)}}"
       "@keyframes vspin{to{transform:rotate(-2turn)}}"
       "@keyframes bang{0%{transform:scale(.2);opacity:0}20%{opacity:1}100%{transform:scale(2.4);opacity:0}}"
       "@keyframes jet{0%{transform:translate(0,0) scale(.3);opacity:0}15%{opacity:1}100%{transform:translate(var(--x),var(--y)) scale(1);opacity:0}}"
       "@keyframes last{from{opacity:0}to{opacity:.28}}")
VC = (226, 92)
arms = "".join(P(taper([(VC[0] + (4 + t * 3) * math.cos(math.radians(a0 + t * 32)), VC[1] + (4 + t * 3) * math.sin(math.radians(a0 + t * 32))) for t in range(13)], 1, 9, .1, k),
                 ("url(#pcp)", "url(#pcb)", "url(#pcv)")[k % 3], None, 0, 'opacity=".85"') for k, a0 in enumerate(range(0, 360, 60)))
rr = random.Random(5)
jets = "".join(f'<g transform="translate({VC[0]} {VC[1]})"><g style="--x:{rr.uniform(-210, -40):.0f}px;--y:{rr.uniform(-60, 150):.0f}px;animation:jet {rr.uniform(1.4, 2.2):.1f}s cubic-bezier(.2,.6,.3,1) {1.4 + i * .08:.2f}s both">'
               f'<circle r="7" fill="url(#{("ppg", "pbg", "pvg")[i % 3]})"/><circle r="1.6" fill="#fff"/></g></g>' for i in range(16))
SCENE = (f'<g {once("gone", 4.5, 0, "linear")}>'
         + f'<g style="transform-origin:{VC[0]}px {VC[1]}px;animation:close 3.6s ease-in .4s both"><g style="transform-origin:{VC[0]}px {VC[1]}px;animation:open 1.1s cubic-bezier(.2,.9,.3,1.2) .2s both">'
         + f'<circle cx="{VC[0]}" cy="{VC[1]}" r="74" fill="url(#pvg)"/>'
         + f'<g {an("spin", 10, 0, tf="linear", origin=f"{VC[0]}px {VC[1]}px")}>' + L(arc(60, 0, 359.9, *VC), "url(#pgd)", 2.4) + runes(54, 0, 360, 18, CYAN, 1.1, *VC) + "</g>"
         + f'<g {an("rspin", 14, 0, tf="linear", origin=f"{VC[0]}px {VC[1]}px")}>' + L(arc(46, 0, 359.9, *VC), PINK, 1.2, .8) + runes(40, 0, 360, 14, GOLD, .9, *VC) + "</g>"
         + f'<g style="transform-origin:{VC[0]}px {VC[1]}px;animation:vspin 2.4s linear infinite"><circle cx="{VC[0]}" cy="{VC[1]}" r="36" fill="url(#pvx)" opacity=".8"/>{arms}</g>'
         + f'<circle cx="{VC[0]}" cy="{VC[1]}" r="10" fill="#fff"/></g></g>'
         + f'<circle cx="{VC[0]}" cy="{VC[1]}" r="40" fill="url(#pvx)" {once("bang", .9, 1.3, box=True)}/>'
         + jets
         + "".join(spark(VC[0] + dx, VC[1] + dy, s, "#fff", k * .3, 1.4) for k, (dx, dy, s) in enumerate(((-70, -30, 4), (60, 40, 5), (40, -60, 3.4), (-50, 60, 3))))
         + "</g>"
         + f'<g {once("last", 1, 4.3)}><g transform="translate(262 52)"><g {an("spin", 12, 0, tf="linear", origin="0 0")}>' + L("M0-12A12 12 0 1 1-.1-12", "url(#pgd)", 1.2) + runes(9, 0, 360, 8, CYAN, .8, 0, 0) + "</g></g></g>")

# ── Bandeau : crépuscule violet, forêt en couches et brume, grande arche de pierre au centre où tourne un vortex, champilunes
def trees(y, n, col, seed, hmin=60, hmax=120):
    rr = random.Random(seed)
    out = ""
    for _ in range(n):
        x, h, w = rr.uniform(-20, 820), rr.uniform(hmin, hmax), rr.uniform(10, 22)
        out += P(taper([(x, y), (x + rr.uniform(-6, 6), y - h * .5), (x + rr.uniform(-10, 10), y - h)], w, w * .3), col)
        out += f'<ellipse cx="{x:.0f}" cy="{y - h:.0f}" rx="{w * 2.6:.0f}" ry="{w * 1.8:.0f}" fill="{col}"/>'
    return out


ARCH = (stones([(-70, 0), (-66, -40), (-56, -76), (-36, -104), (0, -116), (36, -104), (56, -76), (66, -40), (70, 0)], 18, 9)
        + f'<g transform="translate(0 -116)">{KEY}</g>')
VORTEX = (f'<g style="transform-origin:400px 160px;animation:vspin 14s linear infinite"><circle cx="400" cy="160" r="62" fill="url(#pvx)"/>'
          + "".join(P(taper([(400 + (6 + t * 4.6) * math.cos(math.radians(a0 + t * 30)), 160 + (6 + t * 4.6) * math.sin(math.radians(a0 + t * 30))) for t in range(13)], 1, 12, .1, k),
                      ("url(#pcp)", "url(#pcb)", "url(#pcv)")[k % 3], None, 0, 'opacity=".7"') for k, a0 in enumerate(range(0, 360, 45))) + "</g>")
rr = random.Random(11)
BANNER = ('<rect width="800" height="240" fill="url(#psk)"/>'
          + "".join(spark(rr.uniform(0, 800), rr.uniform(0, 110), rr.uniform(1, 2.6), "#f3e6ff", rr.uniform(0, 3), 3) for _ in range(14))
          + trees(190, 22, "#2c1650", 1, 80, 140) + f'<g {an("dr", 13)}><ellipse cx="300" cy="170" rx="360" ry="22" fill="url(#pvg)" opacity=".5"/></g>'
          + trees(214, 14, "#1a0c34", 2, 100, 170)
          + '<path d="M0 214Q200 200 400 210T800 206V240H0Z" fill="#0f0722"/>'
          + f'<g transform="translate(400 222)">' + "<g>" + ARCH + "</g></g>"
          + f'<defs><clipPath id="pcl"><path d="M330 222V180Q334 140 360 120Q400 100 440 120Q466 140 470 180V222Z"/></clipPath></defs>'
          + f'<g clip-path="url(#pcl)"><rect x="320" y="90" width="160" height="140" fill="#1a0b33"/>' + VORTEX + "</g>"
          + f'<circle cx="400" cy="170" r="110" fill="url(#pvg)" opacity=".5" {an("gl", 4)}/>'
          + shroom(300, 226, 3.2, "pcp", "ppg", -8, 0, 1.5) + shroom(332, 228, 2, "pcv", "pvg", 10, 1) + shroom(500, 226, 3, "pcb", "pbg", 8, .5, 1.6)
          + shroom(470, 228, 1.8, "pcp", "ppg", -12, 1.5) + shroom(120, 230, 2.4, "pcv", "pvg", 6, 2) + shroom(690, 230, 2.6, "pcp", "ppg", -6, .8, 1.3)
          + shroom(720, 232, 1.6, "pcb", "pbg", 14, 2.4) + shroom(80, 232, 1.4, "pcb", "pbg", -14, 1.2)
          + "".join(sprite_dot(rr.uniform(60, 740), rr.uniform(90, 200), rr.uniform(1.2, 2.2), rr.choice(("ppg", "pbg", "pvg")), rr.uniform(0, 3)) for _ in range(12)))

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    frame_css("pt-portail", sv(FRAME, "-20 -20 140 140", DEFS), "#b46bff77"),
    PF_CSS,
    pfx_css("pt-ouverture", sv(SCENE, "0 0 300 300", DEFS, EFX, SLICE, prec=0)),
    banner_css("pt-foret", sv(BANNER, "0 0 800 240", DEFS, "@keyframes vspin{to{transform:rotate(-1turn)}}", SLICE, prec=0)),
    name_css("pt-feerie", "#ffe6f8", "0 1px 0 #0009,0 0 3px #ff8fe0,0 0 10px #d63fb4,0 0 20px #7a3fe099",
             ("pt-sh", "{0%,100%{opacity:1}50%{opacity:.86}}", 3.2)),
]

# Curseur : chapeau de magicien penché, pointe en haut à gauche, bande d'or et étoiles
CD = dd(lg("pkh", "#d2b4ff", "#7a3fe0", "#2e1470", x2=1, y2=0), lg("pkb", "#b48cff", "#5a28b8", "#22104e"), lg("pkg", "#fff6d6", "#ffd27a", "#a06a14"),
        lg("pkm", "#ffe3f7", "#ff8fe0", "#c03fa0"))
# Curseur : chapeau de magicien façon champilune (pois lumineux), pointe en haut à gauche, petit champignon sur le bord
CURSOR = cursor('<g transform="translate(1.6 1.6) rotate(-45)">'
                '<path d="M0 0C1.6 3 3.4 7 5.4 11.4C6.6 14 7.6 16.6 7.8 19H-6.8C-6 15.6-4.4 12-3.2 8.6C-2 5.4-.8 2.6 0 0Z" fill="url(#pkh)" stroke="#1a0b40" stroke-width="1"/>'
                '<path d="M.6 2.6C2.2 6 4 10.4 5.8 15.6" stroke="#f1e6ff" stroke-width=".8" fill="none" stroke-linecap="round"/>'
                '<circle cx="-1" cy="9" r="1.5" fill="#ffe3f7"/><circle cx="2.6" cy="13.6" r="1.2" fill="#ffe3f7"/><circle cx="-3.4" cy="15" r="1" fill="#d9f9ff"/><circle cx=".6" cy="5.2" r=".8" fill="#d9f9ff"/>'
                '<path d="M-7.2 17.4H8.2L8.6 19.8H-7.6Z" fill="url(#pkg)" stroke="#5e3606" stroke-width=".6"/>'
                '<path d="M-11.6 20.6C-8 23.4 9 23.4 12.6 20.6C10 18.6 6 18.2.6 18.2C-5 18.2-9.2 18.6-11.6 20.6Z" fill="url(#pkb)" stroke="#1a0b40" stroke-width="1"/>'
                '<path d="M-9 20.8C-4 21.8 4 21.8 9.6 20.6" stroke="#d2b4ff" stroke-width=".6" fill="none"/>'
                '<path d="M8.6 19.6V16.6" stroke="#f1e6ff" stroke-width="1.2"/><path d="M6.2 17C6.2 14.6 11 14.6 11 17Z" fill="url(#pkm)" stroke="#4a0e44" stroke-width=".5"/></g>', CD)


def comet(col, i):
    """Comète tournée vers la droite (tête à droite, queue qui s'efface à gauche)."""
    return sprite(f'<path d="M2 10C14 7.6 26 6.4 33 7.4A3 3 0 0 1 33 12.6C26 13.6 14 12.4 2 10Z" fill="url(#pq{i})"/><circle cx="33" cy="10" r="4.6" fill="url(#ph{i})"/><circle cx="33" cy="10" r="1.8" fill="#fff"/>',
                  "0 0 40 20", dd(lg(f"pq{i}", (col, 0), (col, .5), ("#fff", .9), x2=1, y2=0), rg(f"ph{i}", "#fff", (col, .8), (col, 0))))


STAR = sprite('<path d="M10 1L12.2 7.8L19 10L12.2 12.2L10 19L7.8 12.2L1 10L7.8 7.8Z" fill="url(#psr)"/>', "0 0 20 20", dd(rg("psr", "#fff", ("#ffd27a", .9), ("#ffd27a", .2))))
PACK = {
    "css": "\n".join(CSS),
    "curs": {"pt-chapeau": [CURSOR, 2, 2]},
    "trails": {"pt-farfadets": {"sprites": [comet(PINK, 1), comet(CYAN, 2), comet("#c09bff", 3), STAR], "size": [9, 17], "vx": [-.04, .04], "vy": [-.04, .04],
                                "life": [380, 640], "orient": True, "shrink": .3}},
    "labels": {"frame": [["pt-portail", "Anneaux de runes"]], "pframe": [["pt-champilune", "Arche aux champilunes"]],
               "effect": [["pt-ouverture", "Ouverture du vortex"]], "banner": [["pt-foret", "Forêt du grand portail"]],
               "name": [["pt-feerie", "Rose féerique"]], "cur": [["pt-chapeau", "Chapeau de magicien"]], "trail": [["pt-farfadets", "Comètes de farfadets"]]},
    "packs": {"magic-portals": ["Portails et champilunes", "Anneaux de runes, arche aux champilunes, vortex et comètes de farfadets."]},
    "hero": {"portails": ["bn-pt-foret", "Nouveau"]},
    "en": {"Anneaux de runes": "Rune rings", "Arche aux champilunes": "Moonshroom arch", "Ouverture du vortex": "Vortex opening",
           "Forêt du grand portail": "Great portal forest", "Rose féerique": "Fairy pink", "Chapeau de magicien": "Wizard hat",
           "Comètes de farfadets": "Sprite comets", "Nouveau": "New",
           "Anneaux de runes, arche aux champilunes, vortex et comètes de farfadets.": "Rune rings, moonshroom arch, a vortex and sprite comets."},
}

if __name__ == "__main__":
    write("magic-portals", PACK)
