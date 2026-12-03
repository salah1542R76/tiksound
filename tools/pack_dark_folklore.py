"""Pack « Folklore sombre » v3 : ramure de cerf en os (feux follets dans la couronne), sous-bois de nuit (branche moussue,
champignons lumineux, fleurs de lune, phalène, lanterne), brume des feux follets, clairière sous la lune. Créations originales.
Écrit packs/dark-folklore.js. Lancer : .venv/Scripts/python.exe tools/pack_dark_folklore.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4kit_c import BAN_H, blob, fade, noise, pcard_css  # noqa: E402
from v3kit_c import (L, P, an, banner_css, bez, blur, dd, frame_css, g, lg, mir, name_css, offset, once, pfx_css,  # noqa: E402
                     pframe_css, rg, smooth, spark, sprite, sv, taper, use, write, cursor)

OL = "#16201d"       # contour teinté (vert nuit)
TEAL, PALE = "#4df5d8", "#c9fff6"
FLICK = "transform-box:fill-box;transform-origin:50% 85%;animation:fl {d}s ease-in-out -{o}s infinite"

DEFS = dd(
    lg("fbo", "#fbf6ea", "#d8cdb6", "#8f826d", "#463d33", x2=1, y2=1),
    lg("fbk", "#5a4c40", "#33291f", "#17110d"),
    rg("fwg", (TEAL, .7), ("#2fe3c6", .28), ("#2fe3c6", 0)),
    rg("fwh", ("#e8fffb", .5), (TEAL, .12), (TEAL, 0)),
    lg("fwf", "#f2fffd", "#7ff7e4", "#21bfae", "#0d6e68"),
    lg("fpe", "#ffffff", "#ebe6fb", "#aca2d8"),
    lg("fmc", "#d9fff8", "#55e6d0", "#168a84", "#0b4a4a"),
    lg("fms", "#f1f4ec", "#b5c1b6", "#5f6f68"),
    lg("flf", "#8fdcae", "#3b8a68", "#1a4536"),
    lg("fmo", "#a7c4ab", "#6b8a74", ("#3d5546", .2)),
    lg("fwi", "#ffffff", "#e3e9f3", "#a3b1c6", x2=1, y2=.4),
    rg("fmn", ("#f4fbff", .9), ("#cfe9f5", .35), ("#cfe9f5", 0)),
    lg("fsk", "#030b10", "#0a2129", "#123a3d", "#1d4f4b"),
    lg("ffg", ("#bdeee4", 0), ("#bdeee4", .4), ("#bdeee4", 0), x2=1, y2=0),
    lg("fry", ("#e9fbff", .55), ("#e9fbff", 0)),
    lg("fvg", ("#0a2129", 0), ("#0a2129", .5), ("#0a2129", .75), x2=1, y2=0),
    blur("fbl", .9), blur("fbs", 2.2),
    # feu follet : halo, flamme turquoise à 4 tons, cœur blanc (base en 0,6)
    '<g id="fwp"><circle r="12" fill="url(#fwg)"/><path d="M0 6C-6.2 6-7.4-.6-4.4-4.8C-3-7.2-.6-9.6 0-15.6C1.4-11.4 4.6-9 5.4-4.6C7-.6 5.8 6 0 6Z" fill="url(#fwf)" stroke="#0b5650" stroke-width=".6"/>'
    '<path d="M0 4.2C-2.8 4.2-3.4.6-1.6-2.4C-.8-4.2-.2-5.4 0-7.6C1.2-5.6 2.6-3.8 2.7-1.4C3 1.8 2.1 4.2 0 4.2Z" fill="#f4fffd"/></g>',
    # fleur de lune : 5 pétales nervurés, cœur doré
    '<g id="ffl"><circle r="11" fill="url(#fwh)"/>' + "".join(
        f'<g transform="rotate({a})"><path d="M0-1C-3.4-3-3.8-7.6 0-9.2C3.8-7.6 3.4-3 0-1Z" fill="url(#fpe)" stroke="#4a4470" stroke-width=".5"/>'
        '<path d="M0-2.4V-7.4M0-4.6L-1.4-6.2M0-4.6L1.4-6.2" stroke="#b4abdd" stroke-width=".45" fill="none"/></g>' for a in (0, 72, 144, 216, 288))
    + '<circle r="2" fill="#ffd76a" stroke="#8a6a1a" stroke-width=".4"/><circle cx="-.6" cy="-.6" r=".7" fill="#fff"/></g>',
    # feuille de lierre
    '<g id="flv"><path d="M0 0C2.6-3.4 8-3.6 11.4 0C8 3.6 2.6 3.4 0 0Z" fill="url(#flf)" stroke="#0f2a22" stroke-width=".5"/>'
    '<path d="M1 0H9" stroke="#b7f0cc" stroke-width=".45" opacity=".7"/></g>',
    # champignon lumineux (pied en 0,0)
    '<g id="fmu"><circle cy="-10" r="13" fill="url(#fwg)" opacity=".7"/><path d="M-1.6 0C-1.4-4-1.8-7-1-9.6H1.4C1.8-7 1.6-4 1.8 0Z" fill="url(#fms)" stroke="#2e3a35" stroke-width=".5"/>'
    '<path d="M-7.4-8.4C-7.4-15.6 7.4-15.6 7.4-8.4C3.6-10 -3.6-10-7.4-8.4Z" fill="url(#fmc)" stroke="#0a4442" stroke-width=".6"/>'
    '<path d="M-5.6-9.6C-3-10.4 3-10.4 5.6-9.6" stroke="#0a3d3b" stroke-width=".5" fill="none" opacity=".7"/>'
    '<path d="M-5-11.6C-3.8-14 -.6-14.6 1.4-14.2" stroke="#efffff" stroke-width=".8" fill="none" stroke-linecap="round" opacity=".85"/>'
    '<circle cx="3.2" cy="-12" r=".9" fill="#efffff"/><circle cx="-1.6" cy="-12.8" r=".6" fill="#efffff"/><circle cx="5" cy="-10.2" r=".5" fill="#efffff"/></g>',
)


def wisp(x, y, s=1, d=0):
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({s})"><g {an("bob2", 3.4 + d % 1, d)}>'
            f'<use href="#fwp" style="{FLICK.format(d=1.3 + d % .5, o=d)}"/></g></g>')


def flower(x, y, s=1, rot=0):
    return use("ffl", x, y, s, rot)


def leaf(x, y, a, s=1):
    return use("flv", x, y, s, a)


def mush(x, y, s=1, rot=0, d=0):
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({s})"><g {an("gl", 3.2, d)}><use href="#fmu"/></g></g>'


def bark(pts, w0, w1, seed=1, hl="#7a6a5a"):
    """Branche noueuse : écorce dégradée, contour teinté, reflet du dessus, lumière turquoise dessous."""
    return (P(taper(pts, w0, w1, .35, seed), "url(#fbk)", "#0c0907", .9)
            + L(smooth(offset(pts, -w0 * .22)), hl, max(w0 * .12, .6), .7)
            + L(smooth(offset(pts[2:], w0 * .3)), TEAL, .7, .35))


def moss(x, y, n, ln, seed, sway=True):
    """Mousse pendante : brins fins de longueurs inégales (un seul tracé) qui se balancent."""
    r = random.Random(seed)
    d = ""
    for i in range(n):
        dx = (i - n / 2) * 2.2 + r.uniform(-1, 1)
        h = ln * r.uniform(.45, 1)
        d += smooth([(x + dx, y), (x + dx + r.uniform(-2, 2), y + h * .4), (x + dx + r.uniform(-3, 3), y + h * .75), (x + dx + r.uniform(-2, 2), y + h)])
    out = f'<path d="{d}" fill="none" stroke="url(#fmo)" stroke-width="1.1" stroke-linecap="round"/>'
    return f'<g {an("swl", 4 + seed % 3, seed % 2, origin=f"{x}px {y}px")}>{out}</g>' if sway else out


def fern(x, y, a, s=1, col="#2f6f55"):
    """Fougère : tige courbe et folioles qui raccourcissent (un seul tracé)."""
    pts = bez((0, 0), (2, -12), (8, -24), (16, -30), 7)
    d = taper(pts, 1.6, .3)
    for i in range(1, 7):
        px, py = pts[i]
        k = (7 - i) / 7
        d += f"M{px:.1f} {py:.1f}q{-6*k:.1f} {-1*k:.1f} {-9*k:.1f} {-5*k:.1f}q{5*k:.1f} 0 {9*k:.1f} {5*k:.1f}ZM{px:.1f} {py:.1f}q{5*k:.1f} {2*k:.1f} {9*k:.1f} {1*k:.1f}q{-4*k:.1f} {3*k:.1f} {-9*k:.1f} {-1*k:.1f}Z"
    return f'<path transform="translate({x} {y}) rotate({a}) scale({s})" d="{d}" fill="{col}"/>'


# ── Avatar : ramure de cerf en os poli, lierre et fleurs de lune, un feu follet dans la couronne, deux autres sur les côtés
def antler(tines, seed):
    beam = bez((27, 13), (12, 4), (-8, -2), (-5, -15), 12)
    out = P(taper(beam, 9.5, 3, .2, seed), "url(#fbo)", "#3a3128", .9)
    for t, (ex, ey), w in tines:
        bx, by = beam[t]
        mx, my = (bx + ex) / 2 + (ey - by) * .12, (by + ey) / 2 - (ex - bx) * .12
        tp = bez((bx, by), (mx, my), (mx, my), (ex, ey), 6)
        out += P(taper(tp, w, .3, .1, seed + t), "url(#fbo)", "#3a3128", .7) + L(smooth(offset(tp, -w * .2)[:-1]), "#fffaf0", .6, .7)
    out += L(smooth(offset(beam, -1.6)[:-2]), "#fffbf2", 1, .75) + L(smooth(offset(beam[3:], 2)), TEAL, .8, .55)
    # meule (base bosselée) + mousse
    out += "".join(f'<circle cx="{27 + dx}" cy="{13 + dy}" r="{r}" fill="#8f826d" stroke="#3a3128" stroke-width=".5"/>' for dx, dy, r in ((-4, 1, 2.8), (0, -.8, 3), (4, 1.6, 2.6)))
    out += moss(25, 14, 6, 12, seed, False)
    # lierre qui s'enroule
    vine = [(beam[i][0] + math.sin(i * 1.7) * 2.6, beam[i][1] + math.cos(i * 1.7) * 1.4) for i in range(2, 10)]
    out += L(smooth(vine), "#1f5a44", .9) + leaf(*vine[1], -150, .55) + leaf(*vine[4], -30, .5) + leaf(*vine[6], -170, .45)
    return out


ANT_L = antler([(3, (26, -10), 5), (6, (8, -18), 4.6), (8, (-16, -6), 3.6), (11, (-14, -18), 2.8)], 3)
ANT_R = antler([(2, (24, -8), 4.6), (5, (4, -18), 5), (9, (-17, -2), 3.4), (11, (0, -19), 2.6)], 7)
FRAME = (g(ANT_L, extra=an("swl", 6, 0, origin="27px 13px")) + mir(g(ANT_R, extra=an("swl", 6, 2, origin="27px 13px")))
         + flower(9, -1, .55, 20) + flower(93, 3, .48, -10) + flower(17, 5, .36, 50)
         + wisp(50, -7, .95, 0) + wisp(-9, 40, .7, 1.1) + wisp(110, 30, .62, 2.3)
         + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{PALE}" {an("up", 3.6, d, tf="linear")}/>' for x, y, r, d in ((44, 2, .9, 0), (58, -2, .7, 1.2), (-6, 50, .8, .6), (112, 40, .7, 2)))
         + spark(78, -18, 2.4, PALE, .4) + spark(18, -20, 1.8, PALE, 1.6))

# ── Cadre de profil : sous-bois au-dessus de la carte (trois amas qui se chevauchent selon la largeur), racine à gauche,
#    mousse à droite, champignons en bas à droite
def moth(x, y, s=1, d=0):
    """Phalène posée, ailes ouvertes (vue de dessus), dentelle et ocelles turquoise : pas de visage."""
    fw = "M0-1C-6-10-18-14-24-10C-26-6-22-2-16 1C-11 2.6-5 2.6 0 1Z"
    hw = "M0 1C-5 3-12 5-14 10C-14 14-9 15-5 12C-2 9.6-.6 5 0 1Z"
    wing = (P(hw, "url(#fwi)", "#3d4a5c", .6) + P(fw, "url(#fwi)", "#3d4a5c", .6)
            + L("M-1 0L-20-9M-2 .4L-21-4M-3 1L-15 1M-1 2L-11 8M-1 2.6L-7 11", "#8796ad", .4, .8)
            + f'<path d="{fw}" fill="none" stroke="#fff" stroke-width="1" stroke-dasharray=".1 2.2" stroke-linecap="round" transform="scale(.86)" opacity=".9"/>'
            + '<circle cx="-14" cy="-5" r="2.4" fill="#0e3a40" stroke="#3d4a5c" stroke-width=".4"/><circle cx="-14" cy="-5" r="1.4" fill="#4df5d8"/>'
            + '<circle cx="-8" cy="9" r="1.6" fill="#0e3a40"/><circle cx="-8" cy="9" r=".9" fill="#4df5d8"/>')
    body = ('<path d="M0-5C1.4-3 1.4 7 0 10C-1.4 7-1.4-3 0-5Z" fill="#dfe6ef" stroke="#3d4a5c" stroke-width=".5"/>'
            '<path d="M-.5-5C-2-9-5-10-7-9.4M.5-5C2-9 5-10 7-9.4" fill="none" stroke="#c9d3e0" stroke-width=".6" stroke-linecap="round"/>')
    return (f'<g transform="translate({x} {y}) scale({s})"><g {an("flap", 5, d, origin="0 0")}>{wing}</g>'
            f'<g {an("flapr", 5, d, origin="0 0")}>{mir(wing, 0)}</g>{body}</g>')


TOP_L = (g(fern(24, 24, -24, .75, "#1d4a3b") + fern(70, 22, 10, .7, "#1a4034") + fern(128, 22, 26, .72, "#1d4a3b"), extra='filter="url(#fbl)" opacity=".8"')
         + bark(bez((-6, 24), (50, 10), (112, 28), (192, 14), 10), 12, 4, 3)
         + bark(bez((34, 20), (52, 10), (64, 4), (86, 1), 6), 4, .8, 4)
         + moss(26, 26, 7, 46, 2) + moss(104, 24, 6, 30, 5) + moss(150, 20, 5, 22, 8)
         + mush(72, 16, 1.35, -4, 0) + mush(86, 19, .95, 8, 1) + mush(62, 19, .7, -14, 2)
         + leaf(40, 16, -120, 1) + leaf(46, 22, 160, .9) + leaf(118, 20, -60, .9) + leaf(130, 22, 200, .8) + leaf(20, 30, 120, 1)
         + flower(14, 14, 1.45, 10) + flower(34, 8, 1.05, -25) + flower(6, 32, .9, 40) + flower(26, 26, .7, 0)
         + moth(152, 14, 1.1, 0) + wisp(112, 6, 1, .6) + wisp(50, 46, .7, 1.9)
         + spark(96, 4, 2, PALE, .3) + spark(176, 30, 1.6, PALE, 1.4))


def bracket(x, y, s, d=0):
    """Polypore en console sur l'écorce, bord lumineux."""
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M0 0C-2-5 10-9 18-6C20-4 18-1 14 0C9 1.6 4 1.4 0 0Z" fill="url(#fmc)" stroke="#0a4442" stroke-width=".6"/>'
            f'<path d="M2-3C6-6 12-7 16-5.6" stroke="#efffff" stroke-width=".7" fill="none" opacity=".7"/><ellipse cx="9" cy="-2" rx="14" ry="7" fill="url(#fwg)" {an("gl", 3, d)}/></g>')


LANTERN = ('<path d="M0-26V-4" stroke="#2a2420" stroke-width=".8"/><path d="M-5-4H5L4-1H-4Z" fill="#3b332c" stroke="#120e0b" stroke-width=".5"/>'
           '<circle cy="7" r="14" fill="url(#fwg)"/>'
           '<path d="M-5-1H5L6 13H-6Z" fill="#a6fff0" fill-opacity=".18" stroke="#2a2420" stroke-width="1"/><path d="M-2-1V13M2-1V13" stroke="#2a2420" stroke-width=".6"/>'
           '<g transform="translate(0 10) scale(.5)"><use href="#fwp" style="' + FLICK.format(d=1.1, o=.3) + '"/></g>'
           '<path d="M-6.6 13H6.6L5 16H-5Z" fill="#3b332c" stroke="#120e0b" stroke-width=".5"/>')
TOP_R = (g(fern(60, 24, -30, .72, "#1d4a3b") + fern(150, 24, 14, .76, "#1a4034"), extra='filter="url(#fbl)" opacity=".8"')
         + bark(bez((191, 24), (140, 8), (80, 28), (-6, 14), 10), 12, 4, 21)
         + bark(bez((140, 18), (128, 8), (118, 2), (100, 0), 6), 3.6, .8, 22)
         + bracket(146, 22, 1.2, 0) + bracket(134, 27, .8, 1) + bracket(160, 18, .9, 2)
         + moss(170, 24, 7, 60, 4) + moss(56, 20, 5, 24, 9)
         + f'<g {an("swl", 3.6, 0, origin="100px 20px")}><g transform="translate(100 46)">{LANTERN}</g></g>'
         + mush(52, 15, 1, -6, .4) + mush(64, 17, .7, 10, 1.4)
         + leaf(120, 18, -60, 1) + leaf(108, 22, 200, .9) + leaf(178, 20, -120, .9) + leaf(160, 30, 60, .8)
         + flower(176, 14, 1.4, 15) + flower(158, 8, 1, -15) + flower(184, 32, .85, 50) + flower(80, 12, .8, 30)
         + wisp(26, 6, .85, 2.2) + spark(126, 4, 2, PALE, .8) + spark(14, 30, 1.4, PALE, 1.8))

ROOT_L = (P(taper(bez((14, 0), (2, 40), (22, 80), (8, 150), 9), 4.6, .3, .3, 31), "url(#fbk)", "#0c0907", .6)
          + L(smooth(bez((20, 6), (30, 40), (16, 60), (26, 92), 8)), "#2f6f55", .9)
          + leaf(12, 36, 160, .7) + leaf(16, 62, 20, .6) + leaf(28, 50, -10, .55) + leaf(24, 84, 170, .5) + leaf(12, 104, 30, .45))
BOT_R = (fern(40, 64, -40, 1.1, "#1f5a44") + fern(56, 64, 10, 1.25, "#2a6a52")
         + mush(30, 62, 1.6, -8, 0) + mush(50, 64, 1.1, 6, 1) + mush(64, 64, .7, 14, 2) + mush(20, 64, .6, -18, 1.5)
         + flower(74, 58, .8, 10) + wisp(78, 22, .7, .9) + spark(10, 30, 1.6, PALE, .5))

PF_CSS = pframe_css("fo-sousbois", [
    (sv(TOP_L, "0 -4 185 76", DEFS), "left top/auto 100%"),
    (sv(TOP_R, "0 -4 185 76", DEFS), "right top/auto 100%"),
], 99, 0, [
    (sv(ROOT_L, "0 0 40 160", DEFS), "left 2px top 76px/30px 120px"),
    (sv(BOT_R, "0 0 90 70", DEFS), "right 4px bottom 2px/96px 75px"),
], "#4df5d855", "inset 0 0 0 1px #4df5d822")

# ── Effet de profil : brume qui roule, rayons de lune entre les troncs, ronde de feux follets, phalène qui passe ; à la fin un seul
#    feu follet discret en haut à droite
EFX = ("@keyframes gone{0%,72%{opacity:1}100%{opacity:0}}@keyframes fin{from{opacity:0}to{opacity:1}}"
       "@keyframes mist{from{transform:translateX(140px);opacity:0}to{transform:none;opacity:1}}"
       "@keyframes trunk{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
       "@keyframes ray{0%{opacity:0}40%{opacity:1}100%{opacity:.6}}"
       "@keyframes ronde{from{transform:rotate(0)}to{transform:rotate(300deg)}}@keyframes unr{from{transform:rotate(0)}to{transform:rotate(-300deg)}}"
       "@keyframes pop{0%{transform:scale(0);opacity:0}60%{transform:scale(1.3);opacity:1}100%{transform:scale(1);opacity:1}}"
       "@keyframes away{0%{transform:none;opacity:1}100%{transform:translate(40px,-90px) scale(.4);opacity:0}}"
       "@keyframes mflight{0%{transform:translate(330px,180px)}50%{transform:translate(200px,90px)}100%{transform:translate(60px,40px)}}"
       "@keyframes spore{0%{transform:translateY(0);opacity:0}25%{opacity:1}100%{transform:translateY(-120px);opacity:0}}"
       "@keyframes last{0%{opacity:0}100%{opacity:.28}}")
trunks = ""
for i, (x, w, h, sh) in enumerate(((292, 30, 300, "#06141a"), (258, 16, 300, "#0a1f26"), (226, 9, 300, "#0e2a31"), (182, 6, 300, "#12333a"))):
    pts = [(x, 300), (x - 4, 200), (x + 3, 100), (x - 2, -10)]
    trunks += f'<g {once("trunk", 1.1, .1 + i * .12, "cubic-bezier(.2,.9,.3,1)", origin=f"{x}px 300px")}>' + P(taper(pts, w, w * .75, .2, 40 + i), sh, OL, .8) + "</g>"
rays = "".join(f'<path d="M{x} 0L{x + w} 0L{x - 50 + w} 190L{x - 80} 190Z" fill="url(#fry)" {once("ray", 2.2, .5 + i * .2)}/>' for i, (x, w) in enumerate(((250, 22), (204, 14), (290, 30))))
ORB = "".join(f'<g transform="translate({200 + 62 * math.cos(math.radians(a)):.1f} {116 + 46 * math.sin(math.radians(a)):.1f})"><g {once("pop", .6, 1 + i * .22, box=True)}>'
              f'<g {once("away", .9, 3.1 + i * .08)}><g style="animation:unr 3s cubic-bezier(.4,0,.3,1) 1s both">' + wisp(0, 0, s * .8, i * .4) + "</g></g></g></g>" for i, (a, s) in enumerate(((-90, 1.3), (-30, 1), (30, 1.2), (90, .9), (150, 1.1), (210, 1))))
SCENE = (f'<g {once("gone", 4.5, 0, "linear")}>'
         f'<rect x="120" width="180" height="300" fill="url(#fvg)" {once("fin", 1)}/>'
         f'<g {once("fin", 1.4, .3)}><circle cx="258" cy="58" r="70" fill="url(#fmn)"/><circle cx="258" cy="58" r="20" fill="#eef8ff"/>'
         '<circle cx="251" cy="52" r="4" fill="#d3e6f2"/><circle cx="265" cy="66" r="2.6" fill="#d3e6f2"/></g>'
         + rays + trunks
         + "".join(f'<g {once("mist", 1.6 + i * .3, i * .2, "cubic-bezier(.2,.8,.2,1)")}><g {an("dr", 6 + i * 2, i)}>'
                   f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#fmn)" opacity=".5"/></g></g>'
                   for i, (cx, cy, rx, ry) in enumerate(((250, 200, 90, 22), (240, 150, 100, 18), (210, 90, 90, 14))))
         + f'<g style="transform-origin:200px 116px;animation:ronde 3s cubic-bezier(.4,0,.3,1) 1s both">{ORB}</g>'
         + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{PALE}" {once("spore", 2.6, d, "ease-out")}/>' for x, y, r, d in
                   ((150, 220, 1.4, .8), (190, 240, 1, 1.2), (230, 210, 1.6, 1.5), (260, 250, 1.2, 1.9), (210, 260, 1, 2.3), (170, 180, 1.2, 2.6), (280, 170, 1, 1)))
         + f'<g {once("mflight", 3, .9, "ease-in-out")}><g transform="scale(1.1)">{moth(0, 0, 1, 0).replace("5s", ".45s")}</g></g>'
         + "</g>"
         + f'<g {once("last", 1, 4.3)}><g transform="translate(262 62)">{wisp(0, 0, 1.1, 0)}</g></g>')

# ── Bandeau : clairière sous une lune immense, vieil arbre creux qui luit, brume, fleurs de lune, feux follets
def pines(y, n, hmin, hmax, col, seed, w=800):
    r = random.Random(seed)
    d, x = f"M0 {y}", 0
    while x < w:
        h = r.uniform(hmin, hmax)
        bw = r.uniform(18, 34)
        d += f"L{x + bw * .15:.0f} {y - h * .3:.0f}L{x + bw * .3:.0f} {y - h * .28:.0f}L{x + bw * .5:.0f} {y - h:.0f}L{x + bw * .7:.0f} {y - h * .28:.0f}L{x + bw * .85:.0f} {y - h * .3:.0f}L{x + bw:.0f} {y}"
        x += bw * r.uniform(.7, 1)
    return f'<path d="{d}L{w} 240L0 240Z" fill="{col}"/>'


def big_tree(x, y):
    trunk = [(x, y), (x - 8, y - 50), (x + 10, y - 100), (x - 4, y - 150)]
    out = P(taper(trunk, 54, 18, .25, 51), "url(#fbk)", "#090706", 1.4)
    out += L(smooth(offset(trunk, -14)), "#6d5d4f", 2, .6) + L(smooth(offset(trunk, 16)), TEAL, 1.4, .45)
    for i, (t, ex, ey, w) in enumerate(((1, -120, -150, 14), (1, 110, -160, 13), (2, -70, -210, 9), (2, 90, -215, 9), (3, 20, -230, 6), (2, -150, -110, 7), (1, 160, -100, 7))):
        bx, by = trunk[t]
        pts = bez((bx, by), (bx + ex * .3, by - 30), (bx + ex * .7, y + ey * .7), (x + ex, y + ey), 10)
        out += P(taper(pts, w, .8, .3, 60 + i), "url(#fbk)", "#090706", 1) + L(smooth(offset(pts, -w * .25)[:-2]), "#6d5d4f", 1, .5)
        out += moss(*pts[6], 6, 26, 70 + i)
    roots = "".join(P(taper(bez((x + sx, y - 6), (x + sx * 1.6, y), (x + sx * 2.2, y + 4), (x + sx * 3, y + 10), 6), 12, 1, .2, 80 + k), "url(#fbk)", "#090706", 1)
                    for k, sx in enumerate((-24, -14, 16, 26)))
    hollow = (f'<ellipse cx="{x - 2}" cy="{y - 40}" rx="11" ry="17" fill="#04110f"/><ellipse cx="{x - 2}" cy="{y - 38}" rx="34" ry="40" fill="url(#fwg)" {an("gl", 4)}/>'
              + f'<g transform="translate({x - 2} {y - 36}) scale(1.4)"><use href="#fwp" style="{FLICK.format(d=1.4, o=0)}"/></g>')
    return out + roots + hollow


BANNER = ('<rect width="800" height="240" fill="url(#fsk)"/>'
          + "".join(spark(x, y, s, "#e6fffb", i * .6, 3.4) for i, (x, y, s) in enumerate(((60, 24, 2.4), (150, 60, 1.6), (230, 18, 2), (330, 40, 1.4), (560, 22, 2), (640, 56, 1.6), (720, 20, 2.4), (770, 70, 1.4), (500, 70, 1.2))))
          + f'<g {an("gl", 7)}><circle cx="430" cy="78" r="150" fill="url(#fmn)"/></g><circle cx="430" cy="78" r="52" fill="#eef8ff"/>'
          '<circle cx="412" cy="64" r="11" fill="#d3e6f2"/><circle cx="448" cy="96" r="7" fill="#d3e6f2"/><circle cx="452" cy="58" r="4.6" fill="#dbeaf5"/>'
          + "".join(f'<path d="M{x} 40L{x + 30} 40L{x - 80} 240L{x - 140} 240Z" fill="url(#fry)" {an("gl", 6 + i, i * 2)} opacity=".5"/>' for i, x in enumerate((420, 470, 520)))
          + pines(176, 0, 50, 90, "#1a4045", 3) + f'<rect y="130" width="800" height="50" fill="url(#ffg)" opacity=".7"/>'
          + pines(196, 0, 70, 120, "#0f2b31", 5) + f'<g {an("dr", 12)}><rect x="-20" y="168" width="840" height="34" fill="url(#ffg)"/></g>'
          + big_tree(400, 214)
          + bark(bez((-10, 240), (20, 140), (10, 60), (40, -10), 12), 46, 20, 90) + bark(bez((60, 60), (90, 50), (120, 60), (170, 40), 8), 9, 1, 91)
          + bark(bez((810, 240), (770, 140), (790, 60), (760, -10), 12), 50, 22, 92) + bark(bez((760, 70), (720, 60), (690, 72), (640, 50), 8), 9, 1, 93)
          + moss(120, 56, 7, 40, 94) + moss(700, 66, 7, 46, 95)
          + '<path d="M0 222Q120 206 240 216T480 214T700 218T800 212V240H0Z" fill="#06140f" stroke="#16201d" stroke-width="2"/>'
          + "".join(f'<g {an("dr", 9 + i * 3, i * 2)}><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#fmn)" opacity=".35"/></g>'
                    for i, (cx, cy, rx, ry) in enumerate(((240, 222, 200, 22), (580, 220, 220, 24), (400, 236, 260, 16))))
          + fern(300, 230, -30, 1.4, "#1f5a44") + fern(510, 232, 20, 1.5, "#1f5a44") + fern(150, 234, -10, 1.3, "#1a4a3a") + fern(650, 234, 30, 1.3, "#1a4a3a")
          + "".join(flower(x, y, s, i * 37) for i, (x, y, s) in enumerate(((320, 226, 1.4), (500, 224, 1.5), (620, 228, 1.1))))
          + mush(270, 228, 1.3, -6, 0) + mush(286, 230, .9, 8, 1) + mush(540, 230, 1.2, 6, .6) + mush(556, 232, .8, -10, 2)
          + wisp(300, 150, 1.6, 0) + wisp(520, 130, 1.4, 1.3) + wisp(340, 192, 1.1, .6) + wisp(470, 190, 1.2, 2.1) + wisp(170, 120, 1, 1.7) + wisp(660, 150, 1, .9))

# ── v4 : effet « Le cerf blanc » : la brume monte du bas, un cerf pâle sort de la brume ramure la première, deux yeux de chouette
#    s'ouvrent dans l'arbre, la chouette s'envole au-dessus de la carte, le cerf se dissout ; il reste une phalène discrète.
EFX = ("@keyframes gone{0%,76%{opacity:1}100%{opacity:0}}@keyframes fin{from{opacity:0}to{opacity:1}}"
       "@keyframes fogup{from{transform:translateY(90px);opacity:0}to{transform:none;opacity:1}}"
       "@keyframes rise{0%{transform:translateY(70px);opacity:0}35%{opacity:.25}100%{transform:none;opacity:1}}"
       "@keyframes melt{0%{transform:none;opacity:1}100%{transform:translateY(26px) scale(1.04,.96);opacity:0}}"
       "@keyframes blink{0%{transform:scaleY(0)}100%{transform:scaleY(1)}}"
       "@keyframes eyeoff{0%{opacity:1}100%{opacity:0}}"
       "@keyframes owl{0%{transform:translate(250px,54px) scale(.5);opacity:0}8%{opacity:1}100%{transform:translate(-40px,-30px) scale(1.25);opacity:1}}"
       "@keyframes wingf{0%,100%{transform:scaleY(1)}50%{transform:scaleY(-.55)}}"
       "@keyframes last{from{opacity:0}to{opacity:.3}}")
FX_DEFS = dict(DEFS, **dd(
    lg("xsg", ("#f4fffd", .98), ("#cfeee8", .9), ("#7fb9b1", .55), ("#7fb9b1", 0)),
    rg("xfg", ("#d8f4ee", .75), ("#bfe6df", .38), ("#bfe6df", 0)),
    lg("xtr", "#0a1c20", "#06141a", "#030b0e"),
))
STAG = ('<path d="M-14 26C-20 50-32 80-46 130H46C32 80 20 50 14 26Z" fill="url(#xsg)"/><g transform="scale(1.75)">'
        '<path d="M-12-22C-15-10-11 6-7 18C-4 25 4 25 7 18C11 6 15-10 12-22C6-27-6-27-12-22Z" fill="url(#xsg)" stroke="#5e8f88" stroke-width=".7"/>'
        + "".join(f'<path transform="scale({sx} 1)" d="M-10-16C-17-27-29-30-36-26C-31-17-21-12-10-11Z" fill="url(#xsg)" stroke="#5e8f88" stroke-width=".6"/>'
                  f'<path transform="scale({sx} 1)" d="M-13-16C-19-22-26-25-31-25" stroke="#9cc9c2" stroke-width=".8" fill="none"/>' for sx in (1, -1))
        + '<path d="M-4 19C-2 22 2 22 4 19C2 17-2 17-4 19Z" fill="#2c4a46"/><path d="M-11-4C-9 4-7 10-5 15M11-4C9 4 7 10 5 15M-6-16L-4-12M6-16L4-12M-2-18L0-14L2-18" stroke="#6f9e97" stroke-width=".6" fill="none"/><ellipse cx="-7" cy="-6" rx="4.4" ry="3" fill="#3e6863" opacity=".5"/><ellipse cx="7" cy="-6" rx="4.4" ry="3" fill="#3e6863" opacity=".5"/><path d="M0-20V8" stroke="#ffffff" stroke-width="1.4" opacity=".55"/>'
        + "".join(f'<ellipse cx="{x}" cy="-6" rx="2.4" ry="1.6" fill="{TEAL}"/><circle cx="{x}" cy="-6" r="5" fill="url(#fwg)"/>' for x in (-7, 7)) + '</g>'
        + f'<g transform="translate({-16 - 27 * 1.7:.1f} {-36 - 13 * 1.7:.1f}) scale(1.7)">{ANT_L}</g>'
        + f'<g transform="translate({16 + 27 * 1.7:.1f} {-36 - 13 * 1.7:.1f}) scale(-1.7 1.7)">{ANT_R}</g>')
OWL_WING = '<path d="M0 0C-8-10-22-16-36-12C-30-8-30-4-34 0C-28 0-26 4-30 7C-20 6-10 5 0 4Z" fill="#0b1d22" stroke="#4d7f78" stroke-width=".6"/><path d="M-6-2L-30-9M-8 1L-31-1M-8 3L-27 6" stroke="#2c4a46" stroke-width=".6"/>'
OWL = (f'<g {an("wingf", .5, 0, origin="0 0", tf="ease-in-out")}>{OWL_WING}{mir(OWL_WING, 0)}</g>'
       '<path d="M-6-8C-7 0-5 8 0 11C5 8 7 0 6-8C4-11-4-11-6-8Z" fill="#0d2228" stroke="#4d7f78" stroke-width=".6"/>'
       '<path d="M-6-9L-5-13L-2-9M6-9L5-13L2-9" fill="#0d2228"/><circle cx="-2.6" cy="-5" r="1.5" fill="#ffd76a"/><circle cx="2.6" cy="-5" r="1.5" fill="#ffd76a"/>')
TREE = (P(taper([(286, 310), (282, 200), (290, 110), (284, -10)], 34, 24, .2, 61), "url(#xtr)", OL, .8)
        + P(taper(bez((286, 64), (262, 54), (240, 60), (214, 46), 8), 9, 1.4, .3, 62), "url(#xtr)", OL, .7)
        + P(taper(bez((284, 150), (262, 140), (250, 124), (236, 120), 6), 7, 1, .3, 63), "url(#xtr)", OL, .6)
        + moss(250, 58, 6, 26, 64, False) + L("M298 300L300 120L296 0", TEAL, 1, .25))
FOG = "".join(f'<g {once("fogup", 1.4 + i * .25, i * .15, "cubic-bezier(.2,.8,.2,1)")}><g {an("dr", 7 + i * 2, i)}><path d="{blob(cx, cy, rr, 50 + i, 12, .3)}" transform="translate(0 {cy * .62:.0f}) scale(1 .38)" fill="url(#xfg)"/></g></g>'
              for i, (cx, cy, rr) in enumerate(((210, 250, 120), (120, 270, 110), (260, 200, 110), (190, 180, 90), (300, 150, 80))))
SCENE = (f'<g {once("gone", 5, 0, "linear")}>'
         f'<g {once("fin", 1)}><rect width="300" height="300" fill="#04100f" opacity=".3"/></g>'
         + f'<g {once("fin", 1, .1)}>{TREE}</g>'
         + f'<g {once("melt", 1.3, 3.2, "ease-in")}><g transform="translate(196 150)"><g {once("rise", 1.8, .7, "cubic-bezier(.2,.7,.2,1)")}>{STAG}</g></g></g>'
         + FOG
         + f'<g transform="translate(250 54)"><g {once("eyeoff", .2, 2.75, "linear")}>'
         + "".join(f'<g transform="translate({x} 0)"><g {once("blink", .25, 1.7 + k * .02, "ease-out", box=True)}><circle r="5" fill="url(#fwg)"/><circle r="2.3" fill="#ffd76a"/><circle r="1" fill="#1a1205"/></g></g>' for k, x in enumerate((-4, 4)))
         + '</g></g>'
         + f'<g {once("owl", 1.8, 2.75, "cubic-bezier(.4,0,.6,1)")}>{OWL}</g>'
         + "</g>"
         + f'<g {once("last", 1, 4.6)}>{moth(262, 50, .9, 0)}</g>')

# ── v4 : carte de profil « Cercle de pierres » : clairière de menhirs sous la lune, chouette sur un vieux chêne, brume ;
#    en bas, écorce sombre moussue, et champignons lumineux + fougère en bas à droite.
PC_DEFS = dd(
    lg("pst", "#8d968f", "#59625d", "#2b322f", "#151a18", x2=.8, y2=1),
    lg("pgr", "#0d201b", "#071310"),
    rg("pmn", ("#f4fbff", .7), ("#cfe9f5", .2), ("#cfe9f5", 0)),
    lg("pmi", ("#bdeee4", 0), ("#bdeee4", .45), ("#bdeee4", 0), x2=1, y2=0),
    fade("pfd", .66, .98),
    noise("pgn", .9, .9, 2, 4, (0, 0, 0), (0, .35)),
)


def menhir(x, y, w, h, seed, rune=False):
    rr = random.Random(seed)
    d = f"M{x - w / 2:.0f} {y}C{x - w * .6:.0f} {y - h * .5:.0f} {x - w * .4 + rr.uniform(-3, 3):.0f} {y - h:.0f} {x + rr.uniform(-3, 3):.0f} {y - h:.0f}C{x + w * .5:.0f} {y - h * .95:.0f} {x + w * .6:.0f} {y - h * .4:.0f} {x + w / 2:.0f} {y}Z"
    out = P(d, "url(#pst)", "#0b0f0e", .9) + L(f"M{x - w * .3:.0f} {y - h * .2:.0f}Q{x - w * .35:.0f} {y - h * .7:.0f} {x - w * .05:.0f} {y - h * .92:.0f}", "#c7d3cc", 1, .45)
    out += "".join(L(f"M{x + rr.uniform(-w * .3, w * .3):.0f} {y - rr.uniform(.2, .8) * h:.0f}l{rr.uniform(-4, 4):.0f} {rr.uniform(3, 8):.0f}", "#0b0f0e", .7, .6) for _ in range(2))
    out += f'<path d="{blob(x, y - h + 4, w * .32, seed, 8, .5)}" fill="#3d6b52" opacity=".85"/>'
    if rune:
        out += L(f"M{x} {y - h * .55}m-5 0a5 5 0 1 1 5 5a3 3 0 1 1-3-3", TEAL, 1.2, .8) + f'<circle cx="{x}" cy="{y - h * .5:.0f}" r="10" fill="url(#fwg)" opacity=".6"/>'
    return out


OWL_SIT = ('<path d="M0-16C-8-16-10-8-9 0C-8 8-4 13 0 14C4 13 8 8 9 0C10-8 8-16 0-16Z" fill="#0b1a1d" stroke="#3d6b66" stroke-width=".7"/>'
           '<path d="M-8-14L-7-20L-3-15M8-14L7-20L3-15" fill="#0b1a1d"/><path d="M-6 0C-4 6 4 6 6 0" stroke="#2a4a46" stroke-width=".7" fill="none"/>'
           '<circle cx="-3.4" cy="-8" r="3.4" fill="url(#fwg)"/><circle cx="3.4" cy="-8" r="3.4" fill="url(#fwg)"/><circle cx="-3.4" cy="-8" r="1.7" fill="#ffd76a"/><circle cx="3.4" cy="-8" r="1.7" fill="#ffd76a"/>'
           '<circle cx="-3.4" cy="-8" r=".7" fill="#1a1205"/><circle cx="3.4" cy="-8" r=".7" fill="#1a1205"/>')
oak = [(404, 250), (396, 180), (408, 110), (398, 40)]
PC_TOP = ('<rect width="440" height="240" fill="url(#fsk)"/>'
          + "".join(f'<circle cx="{x}" cy="{y}" r="{s}" fill="#e6fffb" opacity="{o}"/>' for x, y, s, o in ((40, 30, 1.2, .8), (90, 18, .8, .6), (150, 44, 1, .7), (210, 20, .7, .5), (250, 50, .9, .6), (370, 22, 1, .7), (20, 70, .7, .5), (120, 80, .6, .4)))
          + '<circle cx="300" cy="66" r="110" fill="url(#pmn)"/><circle cx="300" cy="66" r="30" fill="#eef8ff"/>'
          + '<circle cx="290" cy="58" r="6" fill="#d3e6f2"/><circle cx="310" cy="78" r="4" fill="#d3e6f2"/><circle cx="313" cy="54" r="2.6" fill="#dbeaf5"/>'
          + pines(176, 0, 40, 76, "#173a3f", 13, 440) + '<rect y="146" width="440" height="34" fill="url(#pmi)"/>'
          + pines(196, 0, 56, 96, "#0c2429", 15, 440)
          + '<path d="M0 214Q110 196 220 204T440 200V240H0Z" fill="url(#pgr)"/>'
          + '<ellipse cx="200" cy="208" rx="120" ry="16" fill="#1d4f4b" opacity=".5"/>'
          + menhir(118, 206, 20, 46, 1) + menhir(286, 204, 18, 40, 2) + menhir(158, 214, 26, 70, 3) + menhir(244, 214, 28, 78, 4, True) + menhir(200, 220, 34, 92, 5)
          + '<rect y="196" width="440" height="30" fill="url(#pmi)" opacity=".8"/>'
          + bark(oak, 40, 22, 71) + bark(bez((402, 70), (370, 60), (346, 72), (318, 58), 8), 10, 1.4, 72) + bark(bez((400, 130), (420, 116), (430, 110), (446, 96), 6), 9, 2, 73)
          + f'<g transform="translate(352 54) scale(1.05)">{OWL_SIT}</g>'
                    + "".join(f'<use href="#fwp" transform="translate({x} {y}) scale({s})"/>' for x, y, s in ((182, 150, .7), (272, 130, .55), (90, 160, .5)))
          + fern(60, 238, -30, 1.3, "#1f5a44") + fern(330, 240, 20, 1.4, "#1a4a3a") + fern(150, 240, 10, 1.1, "#1a4a3a")
          + '<rect width="440" height="240" filter="url(#pgn)" opacity=".5"/>')
PC_TOP_SV = sv(f'<g mask="url(#pfd)">{PC_TOP}</g>', "0 0 440 240", dict(DEFS, **PC_DEFS), "", "preserveAspectRatio='xMidYMax slice'", prec=0)
r = random.Random(5)
MAT_DEFS = dd(noise("pwd", .012, .22, 3, 7, (.35, .3, .22), (-.25, .38), "turbulence"), noise("pwn", .8, .8, 2, 3, (0, 0, 0), (0, .4)),
              rg("pmv", ("#000", 0), ("#000", .3), ("#000", .75)), rg("pml", ("#5fae86", .5), ("#5fae86", 0)))
PC_MAT = ('<rect width="400" height="420" fill="#0c1411"/><rect width="400" height="420" filter="url(#pwd)"/>'
          + "".join(f'<circle cx="{r.uniform(0, 400):.0f}" cy="{r.uniform(160, 420):.0f}" r="{r.uniform(4, 14):.0f}" fill="url(#pml)" opacity="{r.uniform(.2, .5):.2f}"/>' for _ in range(6))
          + '<rect width="400" height="420" filter="url(#pwn)"/><rect width="400" height="420" fill="url(#pmv)"/>')
PC_MAT_SV = sv(PC_MAT, "0 0 400 420", MAT_DEFS, "", "preserveAspectRatio='xMidYMid slice'", prec=0)
CORNER = (bark(bez((0, 84), (30, 76), (70, 82), (110, 72), 8), 14, 6, 81)
          + "".join(f'<use href="#fmu" transform="translate({x} {y}) rotate({a}) scale({s})"/>' for x, y, a, s in ((44, 78, -8, 1.9), (60, 80, 6, 1.4), (30, 80, -16, 1.1), (74, 78, 10, 1), (86, 76, 14, .7)))
          + flower(98, 62, 1.1, 20) + flower(12, 64, .8, 50) + '<use href="#fwp" transform="translate(70 30) scale(.8)"/>')
PC_CORNER = sv(CORNER, "-4 10 120 80", DEFS)
WISP = sv('<use href="#fwp" transform="translate(20 24)"/>', "0 0 40 40", DEFS)
PC_CSS = pcard_css("fo-clairiere", PC_TOP_SV, PC_MAT_SV, "#0c1411", PC_CORNER, "right 10px bottom 52px/100px auto", WISP,
                   "@keyframes fo-wisp{0%{transform:translate(0,0);opacity:0}15%{opacity:.9}50%{transform:translate(-60px,-18px)}85%{opacity:.9}100%{transform:translate(-120px,6px);opacity:0}}",
                   f"top:calc(.5 * {BAN_H});left:auto;right:8%;width:30px;height:30px;bottom:auto;", "fo-wisp 11s ease-in-out infinite")

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [PC_CSS,
    frame_css("fo-ramure", sv(FRAME, "-20 -20 140 140", DEFS), "#4df5d866"),
    PF_CSS,
    pfx_css("fo-brume", sv(SCENE, "0 0 300 300", FX_DEFS, EFX, SLICE, prec=0)),
    banner_css("fo-clairiere", sv(BANNER, "0 0 800 240", DEFS, "", SLICE, prec=0)),
    name_css("fo-feu", "#dffcf6", "0 1px 0 #0008,0 0 3px #7ff7e4,0 0 9px #2fe3c6,0 0 20px #1aa89a99",
             ("fo-flick", "{0%,100%{opacity:1}46%{opacity:1}50%{opacity:.78}54%{opacity:1}80%{opacity:.9}}", 4.5)),
]

CD = dd(lg("fcm", "#8a7c6c", "#4a3f35", "#1e1814", x2=1, y2=0), rg("fcg", ("#7ff7e4", .85), ("#2fe3c6", .3), ("#2fe3c6", 0)),
        lg("fcf", "#f2fffd", "#7ff7e4", "#21bfae", "#0d6e68"), lg("fcv", ("#c9fff6", .55), ("#4df5d8", .2), x2=1, y2=0))
# Curseur : lanterne de feu follet, pointe de fer en haut à gauche (point actif), cage sombre, flamme turquoise qui éclaire le verre
CURSOR = cursor('<circle cx="17" cy="17" r="10.5" fill="url(#fcg)"/><g transform="translate(1.6 1.6) rotate(-45)">'
                '<path d="M0 0L1.3 4.4H-1.3Z" fill="url(#fcm)" stroke="#120e0b" stroke-width=".7"/>'
                '<path d="M-4.6 7.6C-4.6 5.4-2.6 4.2 0 4.2S4.6 5.4 4.6 7.6Z" fill="url(#fcm)" stroke="#120e0b" stroke-width=".9"/>'
                '<path d="M-5.4 7.6H5.4L4.8 20.6H-4.8Z" fill="url(#fcv)" stroke="#120e0b" stroke-width="1"/>'
                '<path d="M0 19.6C-3.4 19.6-3.8 16.2-2.2 13.8C-1.2 12.2-.4 10.8 0 8.8C1 10.8 2.6 12.4 2.9 14.4C3.4 17.4 2.6 19.6 0 19.6Z" fill="url(#fcf)" stroke="#0b5650" stroke-width=".4"/>'
                '<path d="M0 18.4C-1.4 18.4-1.6 16.6-.8 15.4C-.3 14.6 0 13.8 0 12.8C.6 14 1.4 14.8 1.4 16C1.5 17.6 1 18.4 0 18.4Z" fill="#f4fffd"/>'
                '<path d="M-1.8 7.8V20.4M1.8 7.8V20.4" stroke="#1e1814" stroke-width=".9"/><path d="M4.2 8.4L3.8 19.8" stroke="#c9fff6" stroke-width=".7" opacity=".8"/>'
                '<path d="M-6.2 20.4H6.2L5.2 23.6H-5.2Z" fill="url(#fcm)" stroke="#120e0b" stroke-width=".9"/><path d="M-4.6 21.2H3.6" stroke="#b9ab9a" stroke-width=".5"/>'
                '<path d="M-3.4 5.6C-2.4 5-1 4.8.4 4.9" stroke="#d8ccbc" stroke-width=".6" fill="none"/></g>'
                '<circle cx="24.6" cy="12" r=".9" fill="#c9fff6"/><circle cx="12" cy="25" r=".7" fill="#c9fff6"/>', CD)


def dot(col, i):
    return sprite(f'<circle cx="10" cy="10" r="10" fill="url(#fd{i})"/>', "0 0 20 20", dd(rg(f"fd{i}", "#fff", (col, .8), (col, 0))))


PETAL = sprite('<path d="M10 2C15.6 6.6 15.6 13.6 10 18C4.4 13.6 4.4 6.6 10 2Z" fill="url(#fdp)" stroke="#4a4470" stroke-width=".8"/><path d="M10 5.4V14.6" stroke="#b4abdd" stroke-width=".8"/>',
               "0 0 20 20", dd(lg("fdp", "#ffffff", "#e8e3fa", "#aca2d8")))
PACK = {
    "css": "\n".join(CSS),
    "curs": {"fo-follet": [CURSOR, 2, 2]},
    "trails": {"fo-lueurs": {"sprites": [dot(TEAL, 1), dot(PALE, 2), PETAL], "size": [5, 11], "vx": [-.2, .2], "vy": [-.3, .02], "life": [550, 950]}},
    "labels": {"frame": [["fo-ramure", "Ramure aux feux follets"]], "pframe": [["fo-sousbois", "Sous-bois de minuit"]],
               "effect": [["fo-brume", "Le cerf blanc"]], "banner": [["fo-clairiere", "Clairière du vieil arbre"]], "pcard": [["fo-clairiere", "Cercle de pierres"]],
               "name": [["fo-feu", "Feu follet"]], "cur": [["fo-follet", "Feu follet"]], "trail": [["fo-lueurs", "Lueurs de la forêt"]]},
    "packs": {"dark-folklore": ["Folklore sombre", "Ramure d'os, sous-bois de minuit, feux follets et fleurs de lune."]},
    "hero": {"folklore": ["bn-fo-clairiere", "Nouveau"]},
    "en": {"Ramure aux feux follets": "Wisp-lit antlers", "Sous-bois de minuit": "Midnight undergrowth", "Le cerf blanc": "The white stag", "Cercle de pierres": "Stone circle",
           "Clairière du vieil arbre": "Old tree clearing", "Feu follet": "Will-o'-the-wisp", "Lueurs de la forêt": "Forest glimmers", "Nouveau": "New",
           "Ramure d'os, sous-bois de minuit, feux follets et fleurs de lune.": "Bone antlers, midnight undergrowth, will-o'-the-wisps and moonflowers."},
}

if __name__ == "__main__":
    write("dark-folklore", PACK)
