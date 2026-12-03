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


# ════════════════ v4 : carte « Le trilithe aux runes » et effet « Le portail de runes » ════════════════
import random  # noqa: E402
from v3kit_a import f as fa, lg as lg4, rg as rg4  # noqa: E402
from v4kit_d import blurf, fx_css, g as g4, glint, kf, loop, noise, once, pcard_css, ridge  # noqa: E402

RUNES = ["M0-6V6M0-6L4-2M0 0L4 4", "M-3-6V6M-3-6L3 0L-3 6", "M0-6V6M-4-2L4 2", "M-3 6V-6L3-2L-3 2", "M-3-6L3 6M3-6L-3 6M0-6V6",
         "M-3 6V-6M3 6V-6M-3-1L3 1", "M0-6L-4 0L0 6L4 0Z", "M-3-6V6M-3 0L3-6M-3 0L3 6", "M3-6L-3-1L3 4V6", "M-4-6H4M0-6V6M-3 6H3"]


def dawn_world(cx, cy, r, p):
    """L'autre monde vu par le portail : ciel d'aube chaud, île flottante avec cascade, nuages, oiseaux."""
    d = (lg4(p + "dw", [(0, "#7ab8e8"), (.5, "#ffd0a8"), (1, "#ffe8c0")]) + lg4(p + "is", [(0, "#6aa84a"), (.3, "#4a7a3a"), (.35, "#8a6a4a"), (1, "#3a2a1a")]))
    art = (f'<rect x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" fill="url(#{p}dw)"/>'
           f'<circle cx="{fa(cx + r * .3)}" cy="{fa(cy + r * .1)}" r="{fa(r * .22)}" fill="#fff6dc" opacity=".9"/>'
           f'<path d="M{fa(cx - r)} {fa(cy + r * .5)}C{fa(cx - r * .4)} {fa(cy + r * .35)} {fa(cx + r * .3)} {fa(cy + r * .55)} {fa(cx + r)} {fa(cy + r * .4)}V{fa(cy + r)}H{fa(cx - r)}Z" fill="#c8b0c8" opacity=".7"/>'
           f'<path d="M{fa(cx - r * .55)} {fa(cy - r * .05)}C{fa(cx - r * .3)} {fa(cy - r * .2)} {fa(cx + r * .1)} {fa(cy - r * .18)} {fa(cx + r * .25)} {fa(cy - r * .02)}'
           f'C{fa(cx + r * .1)} {fa(cy + r * .3)} {fa(cx - r * .2)} {fa(cy + r * .5)} {fa(cx - r * .3)} {fa(cy + r * .3)}Z" fill="url(#{p}is)"/>'
           f'<path d="M{fa(cx - r * .05)} {fa(cy + r * .02)}V{fa(cy + r * .6)}" stroke="#e8f8ff" stroke-width="{fa(r * .05)}" opacity=".85"/>'
           + "".join(f'<circle cx="{fa(cx - r * (.45 - k * .1))}" cy="{fa(cy - r * .14 - (k % 2) * r * .06)}" r="{fa(r * .07)}" fill="#3a6a2a"/>' for k in range(6))
           + f'<path d="M{fa(cx - r * .2)} {fa(cy - r * .55)}q{fa(r * .03)} -{fa(r * .04)} {fa(r * .06)} 0q{fa(r * .03)} -{fa(r * .04)} {fa(r * .06)} 0" stroke="#5a4a5a" stroke-width="1" fill="none"/>')
    return d, art


def trunk(x, w, top=0, col="#0e1c18"):
    return (f'<path d="M{fa(x - w)} 240C{fa(x - w * .7)} 180 {fa(x - w * .5)} 100 {fa(x - w * .4)} {top}H{fa(x + w * .4)}C{fa(x + w * .5)} 100 {fa(x + w * .7)} 180 {fa(x + w * 1.2)} 240Z" fill="{col}"/>'
            + "".join(f'<path d="M{fa(x + k * w * .25)} 236C{fa(x + k * w * .2)} 170 {fa(x + k * w * .15)} 90 {fa(x + k * w * .12)} {top}" stroke="#000" stroke-width="1" opacity=".35" fill="none"/>' for k in (-2, -1, 1, 2)))


def glowshroom(x, y, s, c):
    return (f'<g transform="translate({fa(x)} {fa(y)}) scale({fa(s)})"><circle cy="-6" r="10" fill="{c}" opacity=".18"/><path d="M-1 0Q0-4-.4-7H1Q1.4-3 1 0Z" fill="#e8f0e0"/>'
            f'<path d="M-5-6C-5-10 5-10 5-6Z" fill="{c}"/><circle cx="-2" cy="-8" r=".7" fill="#fff"/><circle cx="1.6" cy="-7.4" r=".5" fill="#fff"/></g>')


def pc_top():
    """Forêt de nuit bleu-vert, brume au clair de lune, grands troncs ; au centre un trilithe de pierres levées aux runes
    ambrées ; par l'ouverture, un autre monde à l'aube (île flottante, cascade). Champignons lumineux, lucioles."""
    R = random.Random(9)
    dd_, dart = dawn_world(250, 132, 54, "p")
    d = (lg4("sk", [(0, "#050f14"), (.6, "#0e2a2a"), (1, "#1a3a34")]) + lg4("st", [(0, "#6a7a72"), (.5, "#3a4a44"), (1, "#1a2420")], 0, 0, 1, 0)
         + rg4("lw", [(0, "#ffd08a", .55), (1, "#ffb060", 0)]) + lg4("fg", [(0, "#9ac8b8", 0), (.5, "#9ac8b8", .3), (1, "#9ac8b8", 0)])
         + dd_ + blurf("b2", 2) + blurf("b4", 4) + '<clipPath id="op"><rect x="214" y="78" width="72" height="112"/></clipPath>'
         + noise("rk", ".06 .12", 3, 3, "0 0 0 0 0  0 0 0 0 .05  0 0 0 0 .03  -2.4 0 0 0 1.25")
         + noise("gr", .85, 2, 3, "0 0 0 0 .7  0 0 0 0 .9  0 0 0 0 .8  0 0 0 .07 0"))
    out = f"<defs>{d}</defs><rect width='440' height='240' fill='url(#sk)'/>"
    out += '<circle cx="360" cy="40" r="18" fill="#e8f4ec" opacity=".85"/><circle cx="360" cy="40" r="48" fill="#cfe8dc" opacity=".08"/>'
    out += f'<g opacity=".5" filter="url(#b4)">{trunk(60, 14, -10, "#16302a")}{trunk(140, 10, -10, "#16302a")}{trunk(380, 12, -10, "#16302a")}</g>'
    out += '<rect y="120" width="440" height="60" fill="url(#fg)"/>'
    out += f'<path d="{ridge(R, -10, 450, 196, 6, 18, 260)}" fill="#0a1a16"/>'
    # l'autre monde, puis le trilithe
    out += f'<g clip-path="url(#op)">{dart}</g><rect x="214" y="78" width="72" height="112" fill="url(#lw)" opacity=".6"/>'
    for x0 in (190, 286):
        out += (f'<path d="M{x0} 196L{x0 + 2} 86L{x0 + 12} 80L{x0 + 24} 84L{x0 + 25} 196Z" fill="url(#st)"/>'
                f'<path d="M{x0} 196L{x0 + 2} 86L{x0 + 12} 80L{x0 + 24} 84L{x0 + 25} 196Z" filter="url(#rk)" opacity=".6"/>')
    out += '<path d="M182 84L186 64L250 58L316 64L320 84L250 80Z" fill="url(#st)"/><path d="M182 84L186 64L250 58L316 64L320 84L250 80Z" filter="url(#rk)" opacity=".6"/>'
    out += '<path d="M186 64L250 58L316 64" stroke="#9ab8b0" stroke-width="1" fill="none" opacity=".7"/>'
    runes = "".join(f'<path d="{RUNES[k % 10]}" transform="translate({x} {y}) scale(.7)" stroke="#ffc870" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
                    for k, (x, y) in enumerate(((202, 104), (202, 128), (202, 152), (298, 110), (298, 136), (298, 162), (226, 71), (250, 69), (274, 71))))
    out += f'<g filter="url(#b2)" opacity=".9">{runes}</g>{runes}'
    # premier plan : racines, champignons lumineux, fougères, lucioles
    out += trunk(16, 22, -20, "#06100e") + trunk(424, 26, -20, "#06100e")
    out += '<path d="M0 206C40 196 70 204 100 214C60 210 30 214 0 220ZM440 200C400 194 370 204 344 214C380 210 410 212 440 216Z" fill="#06100e"/>'
    for x, y, s, c in ((176, 200, 1.4, "#7ff0e0"), (166, 204, 1, "#ffd08a"), (316, 202, 1.6, "#7ff0e0"), (330, 206, 1, "#ffd08a"), (110, 214, 1.2, "#ffd08a"), (370, 214, 1.3, "#7ff0e0")):
        out += glowshroom(x, y, s, c)
    out += "".join(f'<circle cx="{R.uniform(20, 420):.0f}" cy="{R.uniform(60, 220):.0f}" r="{R.uniform(.8, 1.6):.1f}" fill="#e8ffb0" opacity="{R.uniform(.5, 1):.2f}"/>' for _ in range(22))
    out += "<rect width='440' height='240' filter='url(#gr)'/>"
    return out


def pc_tex():
    """Sol de forêt : mousse sombre (bruit vert), lichen clair épars, grain."""
    d = (lg4("bg", [(0, "#0c1c18"), (1, "#050c0a")])
         + noise("ms", .05, 4, 12, "0 0 0 0 .12  0 0 0 0 .3  0 0 0 0 .2  4 0 0 0 -2.2")
         + noise("lc", .3, 2, 6, "0 0 0 0 .7  0 0 0 0 .8  0 0 0 0 .6  6 0 0 0 -4.1")
         + noise("gn", .9, 2, 2, "0 0 0 0 .6  0 0 0 0 .8  0 0 0 0 .7  0 0 0 .06 0"))
    return (f"<defs>{d}</defs><rect width='440' height='400' fill='url(#bg)'/><rect width='440' height='400' filter='url(#ms)' opacity='.3'/>"
            "<rect width='440' height='400' filter='url(#lc)' opacity='.1'/><rect width='440' height='400' filter='url(#gn)'/>")


def pc_detail():
    """Pierre à rune moussue (rune ambrée qui luit), touffe de champignons lumineux, crosse de fougère."""
    d = lg4("rs", [(0, "#5a6a62"), (1, "#18221e")], 0, 0, 1, 0) + rg4("rg", [(0, "#ffc870", .6), (1, "#ffc870", 0)])
    out = f"<defs>{d}</defs>"
    out += '<path d="M0 140C40 130 120 128 200 132V140Z" fill="#06100e"/>'
    out += '<path d="M96 136L100 52L114 40L130 46L136 136Z" fill="url(#rs)"/><path d="M100 60C108 54 120 52 128 56L124 64C116 60 108 62 101 68Z" fill="#3a5a3a"/>'
    out += '<circle cx="117" cy="92" r="20" fill="url(#rg)"/>'
    out += f'<path d="{RUNES[7]}" transform="translate(117 92) scale(1.6)" stroke="#ffd690" stroke-width="1.4" fill="none" stroke-linecap="round"/>'
    for x, y, s, c in ((150, 134, 1.8, "#7ff0e0"), (162, 136, 1.2, "#7ff0e0"), (172, 138, .9, "#ffd08a")):
        out += glowshroom(x, y, s, c)
    out += '<path d="M60 138C56 110 64 92 78 90C86 90 88 98 82 102C78 104 74 100 76 96" stroke="#2a5a3a" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
    return out


def pc_over():
    R = random.Random(4)
    css = kf("ff", (0, "transform:translate(0,0);opacity:0"), (30, "opacity:1"), (70, "opacity:.8"), (100, "transform:translate(var(--dx),var(--dy));opacity:0")) + kf("pu", (0, "opacity:.35"), (50, "opacity:.75"), (100, "opacity:.35"))
    out = f"<style>{css}</style>"
    out += "".join(f'<g style="--dx:{R.uniform(-30, 30):.0f}px;--dy:{R.uniform(-30, 10):.0f}px;{loop("ff", R.uniform(3, 6), -R.uniform(0, 6))}"><circle cx="{R.uniform(30, 410):.0f}" cy="{R.uniform(80, 230):.0f}" r="1.4" fill="#eaffb8"/></g>' for _ in range(10))
    return out


def fx_v4():
    """Acte 1 : un cercle se trace en runes ambrées qui s'allument une à une, à droite de l'avatar.
    Acte 2 : l'anneau tourne, le cœur s'ouvre en iris sur un ciel d'aube (île flottante, cascade), rayons de lumière,
    feuilles et étincelles qui s'en échappent. Acte 3 : l'iris se referme, les runes s'éteignent ; reste un petit anneau de runes en haut à droite."""
    R = random.Random(21)
    CX, CY, RR = 248, 132, 74
    dd_, dart = dawn_world(CX, CY, RR, "e")
    d = (dd_ + rg4("hl", [(0, "#ffe0a8", .6), (.6, "#ffb060", .2), (1, "#ffb060", 0)]) + lg4("ry", [(0, "#fff0c8", .55), (1, "#fff0c8", 0)], 0, 0, 1, 0)
         + rg4("dk", [(0, "#04100c", .55), (1, "#04100c", .15)], .65, .4, .8) + blurf("bg", 2.4)
         + f'<clipPath id="iris"><circle cx="{CX}" cy="{CY}" r="{RR - 10}"/></clipPath>')
    css = (kf("on", (0, "opacity:0;transform:scale(1.6)"), (60, "opacity:1;transform:scale(.9)"), (100, "opacity:1;transform:scale(1)"))
           + kf("of", (0, "opacity:1"), (100, "opacity:0")) + kf("ri", (0, "opacity:0"), (100, "opacity:1"))
           + kf("sp", (0, "transform:rotate(0)"), (100, "transform:rotate(200deg)"))
           + kf("ir", (0, "transform:scale(0)"), (100, "transform:scale(1)")) + kf("ic", (0, "transform:scale(1)"), (100, "transform:scale(0)"))
           + kf("rb", (0, "transform:scale(.4);opacity:0"), (30, "opacity:1"), (100, "transform:scale(1.4);opacity:0"))
           + kf("ex", (0, "transform:translate(0,0) rotate(0);opacity:0"), (12, "opacity:1"), (100, "transform:translate(var(--dx),var(--dy)) rotate(var(--r));opacity:0"))
           + kf("rs", (0, "opacity:0"), (100, "opacity:.28")) + kf("rt", (0, "transform:rotate(0)"), (100, "transform:rotate(1turn)")))
    out = f"<style>{css}</style><defs>{d}</defs>"
    out += g4(g4('<rect width="360" height="340" fill="url(#dk)"/>', once("of", 1, 4.1)), once("ri", .8, 0))
    # anneau de runes : chaque rune s'allume à son tour
    ring = f'<circle cx="{CX}" cy="{CY}" r="{RR}" fill="none" stroke="#ffc870" stroke-width="1.4" opacity=".7"/><circle cx="{CX}" cy="{CY}" r="{RR - 12}" fill="none" stroke="#ffc870" stroke-width=".8" opacity=".55"/>'
    n = 16
    for k in range(n):
        a = math.radians(-90 + k * 360 / n)
        x, y = CX + math.cos(a) * (RR - 6), CY + math.sin(a) * (RR - 6)
        rune = (f'<g transform="translate({fa(x)} {fa(y)}) rotate({fa(math.degrees(a) + 90)})"><path d="{RUNES[k % 10]}" stroke="#fff0c8" stroke-width="3" opacity=".35" fill="none" filter="url(#bg)"/>'
                f'<path d="{RUNES[k % 10]}" stroke="#ffd690" stroke-width="1.3" fill="none" stroke-linecap="round"/></g>')
        ring += g4(rune, once("on", .35, .15 + k * .05, "ease-out", f"{fa(x)}px {fa(y)}px"))
    ring_spin = g4(ring, once("sp", 3.6, .9, "cubic-bezier(.4,0,.3,1)", f"{CX}px {CY}px"))
    out += g4(ring_spin, once("of", .9, 3.9))
    # l'iris qui s'ouvre sur l'autre monde
    world = f'<g clip-path="url(#iris)">{dart}<circle cx="{CX}" cy="{CY}" r="{RR}" fill="url(#hl)"/></g>'
    out += g4(g4(world, once("ic", .6, 3.5, "cubic-bezier(.6,0,.8,.4)", f"{CX}px {CY}px")), once("ir", .8, 1.35, "cubic-bezier(.2,.8,.3,1.1)", f"{CX}px {CY}px"))
    rays = "".join(f'<path d="M{CX} {CY}L{fa(CX + math.cos(math.radians(a - 4)) * 170)} {fa(CY + math.sin(math.radians(a - 4)) * 170)}L{fa(CX + math.cos(math.radians(a + 4)) * 170)} {fa(CY + math.sin(math.radians(a + 4)) * 170)}Z" fill="#fff0c8" opacity=".22"/>'
                   for a in range(0, 360, 30))
    out += g4(rays, once("rb", 1.6, 1.6, "ease-out", f"{CX}px {CY}px"))
    # ce qui s'échappe du portail : feuilles d'or, étincelles
    for i in range(18):
        a = R.uniform(0, 6.28)
        dist = R.uniform(70, 150)
        shape = ('<path d="M0 0C3-3 8-3 11 0C8 3 3 3 0 0Z" fill="#ffd08a"/>' if i % 2 else '<circle r="1.6" fill="#fff6d8"/>')
        out += (f'<g style="--dx:{math.cos(a) * dist:.0f}px;--dy:{math.sin(a) * dist:.0f}px;--r:{R.uniform(-300, 300):.0f}deg;{once("ex", R.uniform(1.2, 1.9), 1.8 + R.uniform(0, 1), "ease-out")}">'
                f'<g transform="translate({CX} {CY})">{shape}</g></g>')
    # reste : petit anneau de runes qui tourne lentement en haut à droite
    small = f'<circle r="11" fill="none" stroke="#ffc870" stroke-width=".8"/>' + "".join(
        f'<path d="{RUNES[k]}" transform="rotate({k * 72}) translate(0 -11) scale(.35)" stroke="#ffd690" stroke-width="2" fill="none"/>' for k in range(5))
    out += g4(g4(g4(small, loop("rt", 14, 0, "linear", "0px 0px")), "", "translate(312 46)"), once("rs", 1, 4.6))
    return out


# ── v4 (2e passe) : décoration et cadre accordés à la carte : pierre moussue, runes ambrées, nuit bleu-vert (plus de champignons néon ni de violet)
from v4kit_d import uri  # noqa: E402

STONE_D = (lg4("sA", [(0, "#9aaaa0"), (.45, "#62726a"), (1, "#26302c")], 0, 0, .3, 1) + lg4("sB", [(0, "#7a8a82"), (1, "#1e2824")], 0, 0, 1, 1)
           + lg4("mo", [(0, "#8ac46a"), (.5, "#3e7a44"), (1, "#163a2a")]) + rg4("am", [(0, "#ffe0a0", .9), (.4, "#ffb050", .35), (1, "#ffb050", 0)])
           + rg4("tq", [(0, "#c8fff0", .9), (.4, "#5ae0c0", .3), (1, "#5ae0c0", 0)]) + blurf("rb", 1.2)
           + noise("sx", .3, 3, 7, "0 0 0 0 .05  0 0 0 0 .08  0 0 0 0 .06  -3 0 0 0 1.5"))
RUNE_KF = kf("rp", (0, "opacity:.65"), (20, "opacity:1"), (45, "opacity:.75"), (100, "opacity:.65")) + kf("ff2", (0, "transform:translate(0,0)"), (50, "transform:translate(4px,-6px)"), (100, "transform:translate(0,0)"))


def rune_glyph(k, x, y, s, rot=0, delay=0):
    st = loop("rp", 3.6, delay)
    return (f'<g transform="translate({fa(x)} {fa(y)}) rotate({fa(rot)}) scale({fa(s)})" style="{st}">'
            f'<path d="{RUNES[k % 10]}" stroke="#ffd690" stroke-width="3.4" fill="none" opacity=".45" filter="url(#rb)"/>'
            f'<path d="{RUNES[k % 10]}" stroke="#ffe2a8" stroke-width="1.9" fill="none" stroke-linecap="round"/></g>')


def moss_cap(R, pts, w=4):
    """Mousse posée sur un bord : bande bosselée + touffes + petites gouttes qui pendent."""
    d = "M" + " ".join(f"{fa(x)} {fa(y)}" for x, y in pts)
    out = f'<path d="{d}" fill="none" stroke="url(#mo)" stroke-width="{w}" stroke-linecap="round"/>'
    for x, y in pts[1:-1]:
        out += f'<circle cx="{fa(x + R.uniform(-2, 2))}" cy="{fa(y - w * .3)}" r="{fa(w * R.uniform(.5, .9))}" fill="{R.choice(("#4e8a4a", "#6aa65a", "#2e5a36"))}"/>'
        if R.random() < .35:
            out += f'<path d="M{fa(x)} {fa(y)}q{fa(R.uniform(-1, 1))} {fa(R.uniform(4, 9))} {fa(R.uniform(-1, 1))} {fa(R.uniform(6, 14))}" stroke="#3e7a44" stroke-width="1.1" fill="none"/>'
    return out


def ivy(R, x, y, L, s=1):
    out = f'<path d="M{fa(x)} {fa(y)}c{fa(-3 * s)} {fa(L * .3)} {fa(3 * s)} {fa(L * .6)} {fa(-1 * s)} {fa(L)}" stroke="#1e4a30" stroke-width="{fa(.9 * s)}" fill="none"/>'
    for k in range(int(L / 7)):
        yy = y + 4 + k * 7
        sd = 1 if k % 2 else -1
        out += f'<path d="M{fa(x)} {fa(yy)}c{fa(sd * 2 * s)} {fa(-2 * s)} {fa(sd * 5 * s)} {fa(-1 * s)} {fa(sd * 5 * s)} {fa(1.6 * s)}c{fa(-sd * 1 * s)} {fa(2 * s)} {fa(-sd * 4 * s)} {fa(2 * s)} {fa(-sd * 5 * s)} {fa(-1.6 * s)}Z" fill="{R.choice(("#3e7a44", "#5a9a52", "#2a5a36"))}"/>'
    return out


def nohalo(s):
    return s.replace('<circle cy="-6" r="10"', '<circle r="0"')


def frame_v4():
    """Fragment d'anneau de pierres levées posé sur le haut de l'avatar : voussoirs moussus taillés, une rune ambrée par pierre
    qui s'allume à tour de rôle, clé de voûte plus haute, lierre qui pend à gauche, deux petits champignons d'ambre à droite,
    une luciole qui tourne."""
    R = random.Random(8)
    out = f"<style>{RUNE_KF}</style><defs>{STONE_D}</defs>"
    blocks = [(-158, -134), (-130, -108), (-104, -76), (-72, -50), (-46, -24)]
    for i, (a0, a1) in enumerate(blocks):
        r0, r1 = (51, 64) if i != 2 else (51, 69)
        pts = [(50 + r0 * math.cos(math.radians(a)), 50 + r0 * math.sin(math.radians(a))) for a in (a0, a1)]
        q = [(50 + r1 * math.cos(math.radians(a)), 50 + r1 * math.sin(math.radians(a))) for a in (a1, a0)]
        d = (f"M{fa(pts[0][0])} {fa(pts[0][1])}A{r0} {r0} 0 0 1 {fa(pts[1][0])} {fa(pts[1][1])}L{fa(q[0][0])} {fa(q[0][1])}"
             f"A{r1} {r1} 0 0 0 {fa(q[1][0])} {fa(q[1][1])}Z")
        out += f'<path d="{d}" fill="url(#sA)" stroke="#121a16" stroke-width=".9"/><path d="{d}" filter="url(#sx)" opacity=".5"/>'
        am = math.radians((a0 + a1) / 2)
        out += f'<path d="M{fa(50 + (r1 - 1) * math.cos(math.radians(a0 + 2)))} {fa(50 + (r1 - 1) * math.sin(math.radians(a0 + 2)))}A{r1 - 1} {r1 - 1} 0 0 1 {fa(50 + (r1 - 1) * math.cos(math.radians(a1 - 2)))} {fa(50 + (r1 - 1) * math.sin(math.radians(a1 - 2)))}" stroke="#c8d8cc" stroke-width=".8" fill="none" opacity=".6"/>'
        if R.random() < .6:
            cx, cy = 50 + (r0 + 4) * math.cos(am + .12), 50 + (r0 + 4) * math.sin(am + .12)
            out += f'<path d="M{fa(cx)} {fa(cy)}l{fa(R.uniform(-2, 2))} 2.4l{fa(R.uniform(-1.6, 1.6))} 2" stroke="#121a16" stroke-width=".6" fill="none"/>'
        rr = (r0 + r1) / 2
        out += rune_glyph(i * 3, 50 + rr * math.cos(am), 50 + rr * math.sin(am), .7, math.degrees(am) + 90, -i * .7)
        top = [(50 + (r1 + .5) * math.cos(math.radians(a)), 50 + (r1 + .5) * math.sin(math.radians(a))) for a in range(int(a0), int(a1) + 1, 5)]
        if i in (1, 2, 3):
            out += moss_cap(R, top, 3.2)
    out += ivy(R, 50 + 60 * math.cos(math.radians(-150)), 50 + 60 * math.sin(math.radians(-150)), 34, .9)
    out += nohalo(glowshroom(103, 22, .8, "#ffc870") + glowshroom(110, 30, .55, "#7ff0e0"))
    out += f'<g style="{loop("ff2", 4)}"><circle cx="96" cy="0" r="5" fill="url(#am)"/><circle cx="96" cy="0" r="1.1" fill="#fff6d8"/></g>'
    out += f'<g style="{loop("ff2", 5, -2)}"><circle cx="4" cy="12" r="4" fill="url(#tq)"/><circle cx="4" cy="12" r=".9" fill="#e8fff8"/></g>'
    return out


def lintel_v4():
    """Linteau de pierres levées sur toute la largeur : blocs inégaux, runes ambrées, mousse et lierre qui pendent irrégulièrement."""
    R = random.Random(15)
    out = f"<style>{RUNE_KF}</style><defs>{STONE_D}</defs>"
    x, k = 0, 0
    while x < 560:
        w = R.uniform(52, 86)
        h = R.uniform(20, 27)
        y0 = R.uniform(-1, 2)
        d = f"M{fa(x + .8)} {fa(y0)}L{fa(x + w - .8)} {fa(y0 + R.uniform(-1, 1))}L{fa(x + w - 1.6)} {fa(y0 + h)}L{fa(x + 1.6)} {fa(y0 + h + R.uniform(-1.5, 1.5))}Z"
        out += f'<path d="{d}" fill="url(#sB)" stroke="#0e1612" stroke-width=".9"/><path d="{d}" filter="url(#sx)" opacity=".55"/>'
        out += f'<path d="M{fa(x + 3)} {fa(y0 + h - 1.5)}H{fa(x + w - 3)}" stroke="#0a100e" stroke-width="1.4" opacity=".5"/>'
        if k % 2 == 0:
            out += rune_glyph(k, x + w / 2, y0 + h * .5, .8, 0, -k * .5)
        x += w
        k += 1
    out += moss_cap(R, [(xx, R.uniform(-1, 2)) for xx in range(-4, 570, 9)], 4)
    for xx, L in ((70, 30), (150, 14), (236, 42), (330, 20), (420, 36), (498, 16)):
        out += ivy(R, xx, 22, L, .95)
    out += "".join(f'<g style="{loop("ff2", R.uniform(3, 6), -R.uniform(0, 5))}"><circle cx="{R.uniform(20, 540):.0f}" cy="{R.uniform(34, 56):.0f}" r="3.4" fill="url(#{R.choice(("am", "tq"))})"/></g>' for _ in range(6))
    return out


def menhir_v4(flip=False):
    """Pilier de coin : menhir moussu qui dépasse, rune qui luit, fougère et petits champignons à sa base."""
    R = random.Random(22 if flip else 21)
    out = f"<style>{RUNE_KF}</style><defs>{STONE_D}</defs>"
    d = "M4 110L2 30L10 8L26 2L40 10L44 110Z"
    out += f'<path d="{d}" fill="url(#sA)" stroke="#0e1612" stroke-width="1"/><path d="{d}" filter="url(#sx)" opacity=".55"/>'
    out += '<path d="M10 8L26 2L40 10" stroke="#c8d8cc" stroke-width="1" fill="none" opacity=".6"/><path d="M18 40l3 6l-2 6M30 70l-2 5" stroke="#0e1612" stroke-width=".8" fill="none"/>'
    out += moss_cap(R, [(4, 34), (8, 18), (14, 8), (24, 4)], 4)
    out += rune_glyph(7 if flip else 2, 23, 58, 1.1, 0, -1)
    out += ivy(R, 40, 12, 46, .9)
    fern = "".join(f'<path d="M{46 + i * 2} {104 - i * 6}q6 -1 9 -6M{46 + i * 2} {104 - i * 6}q-2 -5 -1 -9" stroke="#3e7a44" stroke-width="1.3" fill="none"/>' for i in range(7))
    out += f'<path d="M44 108Q52 80 62 62" stroke="#2a5a36" stroke-width="1.4" fill="none"/>{fern}'
    out += glowshroom(50, 110, 1.1, "#ffc870") + glowshroom(58, 112, .7, "#7ff0e0")
    return f'<g transform="translate(70 0) scale(-1 1)">{out}</g>' if flip else out


def runestone_v4():
    out = f"<style>{RUNE_KF}</style><defs>{STONE_D}</defs>"
    out += '<path d="M6 70C20 64 60 62 92 66V72H6Z" fill="#0a1612"/>'
    out += '<path d="M34 68L37 16L48 6L60 12L64 68Z" fill="url(#sA)" stroke="#0e1612" stroke-width=".9"/><path d="M34 68L37 16L48 6L60 12L64 68Z" filter="url(#sx)" opacity=".5"/>'
    out += moss_cap(random.Random(3), [(37, 20), (42, 10), (50, 7)], 3) + rune_glyph(5, 49, 40, 1.1)
    out += glowshroom(70, 68, 1, "#7ff0e0") + glowshroom(24, 68, .8, "#ffc870") + glowshroom(78, 69, .6, "#ffc870")
    return out


FRAME_V4_CSS = frame_css("pt-portail", uri(frame_v4(), "-20 -20 140 140", "xMidYMid meet"), "#ffb05033")
PF_V4_CSS = pframe_css("pt-champilune", [
    (uri(menhir_v4(), "0 0 70 116", "xMinYMin meet"), "left -4px top 0/auto 100%"),
    (uri(menhir_v4(True), "0 0 70 116", "xMinYMin meet"), "right -4px top 0/auto 100%"),
    (uri(lintel_v4(), "0 0 560 60", "none"), "left top/100% 52px"),
], 104, 0, [
    (uri(runestone_v4(), "0 0 96 72", "xMaxYMax meet"), "right 4px bottom 4px/88px 66px"),
], "#ffb05044", "inset 0 0 0 1px #9ab8a826")


SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    FRAME_V4_CSS,
    PF_V4_CSS,
    fx_css("pt-ouverture", fx_v4()),
    pcard_css("pt-foret", pc_top(), pc_tex(), pc_detail(), pc_over(), "#050c0a", detail_size="auto 36%", banner=True),
    name_css("pt-feerie", "#ffe8b8", "0 1px 0 #0009,0 0 3px #ffb050,0 0 10px #c8701a,0 0 20px #3e7a4499",
             ("pt-sh", "{0%,100%{opacity:1}50%{opacity:.86}}", 3.2)),
]

# Curseur : chapeau de magicien penché, pointe en haut à gauche, bande d'or et étoiles
# Curseur : baguette de bois noueux à pointe de cristal d'ambre (pointe = coin haut gauche), runes gravées, poignée de cuir et brin de mousse
CD = dd(lg("pkw", "#c08a52", "#7a4a22", "#3a2210", x2=1, y2=1), rg("pka", "#fff6d8", ("#ffc060", .95), ("#c06a10", 1)), rg("pkh", ("#ffd690", .7), ("#ffb050", 0)))
CURSOR = cursor('<circle cx="4.6" cy="4.6" r="4.6" fill="url(#pkh)"/>'
                '<path d="M7.4 6.2L24.8 22.4C25.8 23.4 25.2 25 23.8 25.2L22.6 25.4L5.6 8Z" fill="url(#pkw)" stroke="#24140a" stroke-width=".9" stroke-linejoin="round"/>'
                '<path d="M8.6 7.6L22 20.2" stroke="#e8b880" stroke-width=".6" opacity=".7"/>'
                '<path d="M11 11.6l1.4-.4M13.6 14l1.4-.4M16.2 16.4l1.4-.4" stroke="#ffd690" stroke-width=".7" stroke-linecap="round"/>'
                '<path d="M18.4 19.4L20.4 17.4M19.8 20.8L21.8 18.8M21.2 22.2L23.2 20.2" stroke="#24140a" stroke-width="1.1"/>'
                '<path d="M8 5.4C9.6 5.2 10.6 6.4 10 8C9 8.6 7.6 8.4 7 7.4" fill="#4e8a4a"/>'
                '<path d="M1.6 1.6L6.8 3.2L8.4 6.6L6.6 8.4L3.2 6.8Z" fill="url(#pka)" stroke="#7a3e08" stroke-width=".7" stroke-linejoin="round"/>'
                '<path d="M2.6 2.6L6.4 4L7.4 6.4" stroke="#fffbe8" stroke-width=".6" fill="none" opacity=".9"/>', CD)


def comet(col, i):
    """Comète tournée vers la droite (tête à droite, queue qui s'efface à gauche)."""
    return sprite(f'<path d="M2 10C14 7.6 26 6.4 33 7.4A3 3 0 0 1 33 12.6C26 13.6 14 12.4 2 10Z" fill="url(#pq{i})"/><circle cx="33" cy="10" r="4.6" fill="url(#ph{i})"/><circle cx="33" cy="10" r="1.8" fill="#fff"/>',
                  "0 0 40 20", dd(lg(f"pq{i}", (col, 0), (col, .5), ("#fff", .9), x2=1, y2=0), rg(f"ph{i}", "#fff", (col, .8), (col, 0))))


STAR = sprite('<path d="M10 1L12.2 7.8L19 10L12.2 12.2L10 19L7.8 12.2L1 10L7.8 7.8Z" fill="url(#psr)"/>', "0 0 20 20", dd(rg("psr", "#fff", ("#ffd27a", .9), ("#ffd27a", .2))))
# ── v4 (2e passe) : traînée « Runes et lucioles » : sceaux de runes d'ambre qui montent comme des braises, lucioles bleu-vert entre eux
from v3kit_a import raw as _raw  # noqa: E402


def rune_seal(k):
    """Sceau : petit disque de pierre sombre, anneau d'ambre gravé de traits, rune qui luit au centre."""
    ticks = "".join(f'M{math.cos(a) * 8.2:.1f} {math.sin(a) * 8.2:.1f}L{math.cos(a) * 9.6:.1f} {math.sin(a) * 9.6:.1f}' for a in [i * math.pi / 6 for i in range(12)])
    return _raw('<defs><radialGradient id="h" r=".5"><stop offset="0" stop-color="#ffcf70" stop-opacity=".55"/><stop offset=".6" stop-color="#ffb050" stop-opacity=".15"/><stop offset="1" stop-color="#ffb050" stop-opacity="0"/></radialGradient>'
                '<radialGradient id="s" cx=".4" cy=".35" r=".7"><stop offset="0" stop-color="#4e5e56"/><stop offset="1" stop-color="#18221e"/></radialGradient></defs>'
                '<circle r="16" fill="url(#h)"/><circle r="10" fill="url(#s)" stroke="#0a100e" stroke-width=".6"/>'
                f'<circle r="8.9" fill="none" stroke="#e8a848" stroke-width=".9"/><path d="{ticks}" stroke="#ffd690" stroke-width=".6"/>'
                f'<path d="{RUNES[k % 10]}" stroke="#ffb050" stroke-width="2.6" opacity=".45" fill="none" stroke-linecap="round"/>'
                f'<path d="{RUNES[k % 10]}" stroke="#fff0c8" stroke-width="1.2" fill="none" stroke-linecap="round"/>', "-17 -17 34 34")


def firefly(c="#7ff0e0"):
    """Luciole : corps sombre, deux ailes translucides, abdomen qui luit bleu-vert."""
    return _raw(f'<defs><radialGradient id="g" r=".5"><stop offset="0" stop-color="#f0fff8"/><stop offset=".25" stop-color="{c}" stop-opacity=".85"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient></defs>'
                '<circle cy="3" r="9" fill="url(#g)"/>'
                '<path d="M-.4 -2C-5 -7 -8 -5 -7 -2.4C-6 -.6 -3 -.4 -.4 -1ZM.4 -2C5 -7 8 -5 7 -2.4C6 -.6 3 -.4 .4 -1Z" fill="#e0f4f0" opacity=".45" stroke="#bfe" stroke-width=".3"/>'
                '<ellipse cy="-2.6" rx="1.3" ry="1.6" fill="#1a2420"/><path d="M-.6 -4L-1.6 -6.4M.6 -4L1.6 -6.4" stroke="#1a2420" stroke-width=".4"/>'
                f'<ellipse cy="1.6" rx="1.7" ry="3" fill="{c}"/><ellipse cy="1.2" rx=".7" ry="1.6" fill="#fff"/>', "-17 -17 34 34")


PT_TRAIL = {"sprites": [rune_seal(0), firefly(), rune_seal(3), firefly("#b8ff9a"), rune_seal(6), firefly()],
            "size": [8, 14], "vx": [-.08, .08], "vy": [-.22, -.05], "life": [650, 1050], "seq": True, "shrink": .35}


PACK = {
    "css": "\n".join(CSS),
    "curs": {"pt-chapeau": [CURSOR, 2, 2]},
    "trails": {"pt-farfadets": PT_TRAIL},
    "labels": {"frame": [["pt-portail", "Voûte de pierres levées"]], "pframe": [["pt-champilune", "Linteau aux runes d'ambre"]],
               "effect": [["pt-ouverture", "Le portail de runes"]], "banner": [["pt-foret", "Forêt du grand portail"]],
               "pcard": [["pt-foret", "Le trilithe aux runes"]], "name": [["pt-feerie", "Ambre des runes"]], "cur": [["pt-chapeau", "Baguette d'ambre"]], "trail": [["pt-farfadets", "Runes et lucioles"]]},
    "packs": {"magic-portals": ["Portails et champilunes", "Voûte de pierres levées, linteau aux runes d'ambre, trilithe et lucioles."]},
    "hero": {"portails": ["bn-pt-foret", "Nouveau"]},
    "en": {"Voûte de pierres levées": "Standing-stone vault", "Linteau aux runes d'ambre": "Amber-rune lintel", "Le portail de runes": "The rune portal", "Le trilithe aux runes": "The rune trilithon",
           "Forêt du grand portail": "Great portal forest", "Ambre des runes": "Rune amber", "Baguette d'ambre": "Amber wand",
           "Runes et lucioles": "Runes and fireflies", "Nouveau": "New",
           "Voûte de pierres levées, linteau aux runes d'ambre, trilithe et lucioles.": "Standing-stone vault, amber-rune lintel, a trilithon and fireflies."},
}

if __name__ == "__main__":
    write("magic-portals", PACK)
