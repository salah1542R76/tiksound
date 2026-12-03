"""Pack « Encre et acier » v3 : kuwagata d'or et visière laquée, grand coup de pinceau d'encre avec branche de cerisier et sceau,
coupe de lame qui fend la carte, soleil d'encre sur les montagnes. Traînée : coups de pinceau orientés (encre posée, pas lumineuse).
Créations originales. Écrit packs/ink-steel.js. Lancer : .venv/Scripts/python.exe tools/pack_ink_steel.py
"""
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4kit_c import BAN_H, blob, fade, noise, pcard_css  # noqa: E402
from v3kit_c import (L, P, an, banner_css, bez, blur, dd, frame_css, g, lg, mir, name_css, offset, once, pfx_css,  # noqa: E402
                     pframe_css, pol, rg, smooth, spark, sprite, sv, taper, use, write, cursor)

RED, PINK, GOLD = "#d7263d", "#ffb3c8", "#f2c14e"

DEFS = dd(
    lg("sgd", "#fff6cf", "#f6c95a", "#b8781a", "#5e3606", x2=.6, y2=1),
    lg("slq", "#4a1414", "#9c1f24", "#3a0a0c", "#120405"),
    lg("sbk", "#3d261c", "#22140e", "#0e0806"),
    lg("spe", "#fff6f8", "#ffc4d4", "#ec7499"),
    lg("sink", "#1d1112", "#0b0607", "#2a0c10", x2=0, y2=1),
    lg("sinr", "#ff6a74", "#d01c2c", "#8c0c18", "#4a050b"),
    rg("ssun", ("#ff5b4f", 1), ("#e0202f", 1), ("#9e0e1c", 1)),
    rg("sglo", ("#ff6d5e", .55), ("#ff3b3b", .15), ("#ff3b3b", 0)),
    rg("swh", ("#fff", .9), ("#ffd9df", .3), ("#ffd9df", 0)),
    lg("ssky", "#09070a", "#1a0d12", "#3b1218", "#6a1c1f"),
    lg("smt1", "#4a3a3c", "#2a2023"), lg("smt2", "#2e2426", "#171113"), lg("smt3", "#171012", "#0a0607"),
    lg("smi", ("#e8d9cf", 0), ("#e8d9cf", .32), ("#e8d9cf", 0), x2=1, y2=0),
    lg("ssl", ("#fff", 0), ("#fff", 1), ("#ffe1e6", 1), ("#fff", 0), x2=1, y2=0),
    rg("smr", ("#e8d9cf", .3), ("#e8d9cf", .12), ("#e8d9cf", 0)),
    rg("sbm", ("#0b0405", .85), ("#2a0608", .55), ("#2a0608", 0)),
    blur("sbl", 1),
    # fleur de cerisier : 5 pétales échancrés, étamines
    '<g id="sfl">' + "".join(f'<path transform="rotate({a})" d="M0 0C-3.8-2.6-5.2-7.6-2.4-10.2L0-8.6L2.4-10.2C5.2-7.6 3.8-2.6 0 0Z" fill="url(#spe)" stroke="#8a2445" stroke-width=".45"/>' for a in range(0, 360, 72))
    + '<circle r="2.2" fill="#c2184f"/>' + "".join(f'<path d="M0 0L{3.6*math.sin(math.radians(a)):.1f} {-3.6*math.cos(math.radians(a)):.1f}" stroke="#7a1030" stroke-width=".4"/>'
                                                  f'<circle cx="{3.8*math.sin(math.radians(a)):.1f}" cy="{-3.8*math.cos(math.radians(a)):.1f}" r=".55" fill="#ffd56a"/>' for a in range(18, 360, 45)) + '</g>',
    '<g id="sbu"><path d="M0 0C-2.4-2-2.4-6 0-8C2.4-6 2.4-2 0 0Z" fill="url(#spe)" stroke="#8a2445" stroke-width=".45"/><path d="M-1.6-.6L0 1.6L1.6-.6" fill="#5b7a3a"/></g>',
    '<g id="spt"><path d="M0-4C3-3 4 0 2.6 2.4C1.4 4-1.6 4-2.6 2.4C-4 0-3-3 0-4Z" fill="url(#spe)" stroke="#8a2445" stroke-width=".35"/><path d="M0-3.6V2" stroke="#e8879f" stroke-width=".3"/></g>',
)


def blossom(x, y, s=1, rot=0):
    return use("sfl", x, y, s, rot)


def bud(x, y, a, s=1):
    return use("sbu", x, y, s, a)


def branch(pts, w0, w1, seed, twigs=()):
    out = P(taper(pts, w0, w1, .4, seed), "url(#sbk)", "#070403", .7) + L(smooth(offset(pts, -w0 * .25)[:-1]), "#8a5a44", max(w0 * .1, .5), .6)
    for t, dx, dy, w in twigs:
        bx, by = pts[t]
        tp = bez((bx, by), (bx + dx * .4, by + dy * .1), (bx + dx * .7, by + dy * .7), (bx + dx, by + dy), 5)
        out += P(taper(tp, w, .3, .3, seed + t), "url(#sbk)", "#070403", .5)
    return out


def brush(pts, w0, w1, seed, streaks=6, wet="url(#sinr)"):
    """Coup de pinceau d'encre : corps effilé irrégulier, poils secs clairs sur les bords, éclaboussures au départ."""
    r = random.Random(seed)
    out = P(taper(pts, w0, w1, .5, seed), wet, "#3a0408", .5)
    for k in range(streaks):
        o = (k / (streaks - 1) - .5) * w0 * .8
        n0 = r.randint(1, len(pts) // 3)
        seg = offset(pts[n0:], o)
        dash = f'{r.uniform(30, 70):.0f} {r.uniform(2, 6):.0f} {r.uniform(10, 40):.0f} {r.uniform(3, 9):.0f}'
        out += L(smooth(seg), r.choice(("#1a0607", "#2a0a0c", "#4a050b", "#ffb3a8")), r.uniform(.5, 1.6), r.uniform(.25, .55), f'stroke-dasharray="{dash}"')
    x0, y0 = pts[0]
    out += "".join(f'<circle cx="{x0 + r.uniform(-w0, w0 * .6):.1f}" cy="{y0 + r.uniform(-w0, w0):.1f}" r="{r.uniform(.5, 2.2):.1f}" fill="#0b0607" stroke="#5e070d" stroke-width=".3"/>' for _ in range(6))
    return out


def hanko(x, y, s=1, rot=-6):
    """Sceau rouge à bord irrégulier, signe abstrait (lame et vague), pas d'écriture réelle."""
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'
            '<path d="M-9-9.4L8.6-9.8L9.4-1L9 9.2L-.4 9.6L-9.4 9Z" fill="#c4161c" stroke="#7a0a10" stroke-width=".5"/>'
            '<path d="M-6.4-6.6H6.2V6.4H-6.4Z" fill="none" stroke="#f6e7d8" stroke-width="1.1"/>'
            '<path d="M-4 3.6L3.8-4.4M-3.6-2.4C-1.6-1 .4-1 2.4-2.4M-1 4.6C.6 3.2 2.2 3.2 3.6 4.4" fill="none" stroke="#f6e7d8" stroke-width="1.2" stroke-linecap="round"/>'
            '<path d="M-8-8H-4M5 8.4H8" stroke="#ff9d9d" stroke-width=".5" opacity=".6"/></g>')


# ── Avatar : kuwagata d'or (cornes en V), visière laquée rouge à lamelles et rivets d'or, cordon de soie à gland, brin de cerisier
def horn():
    pts = bez((46, -1), (38, -10), (22, -14), (2, -19), 12)
    return (P(taper(pts, 9, .5, 0, 1), "url(#sgd)", "#5e3606", .8) + L(smooth(offset(pts, -1.2)[:-2]), "#fffbe6", .9, .9)
            + L(smooth(offset(pts[2:], 1.6)[:-2]), "#7a4a0c", .6, .6))


ARC = lambda r0, r1, a0, a1: (f"M{pol(a0, r1)[0]:.1f} {pol(a0, r1)[1]:.1f}A{r1} {r1} 0 0 1 {pol(a1, r1)[0]:.1f} {pol(a1, r1)[1]:.1f}"
                              f"L{pol(a1, r0)[0]:.1f} {pol(a1, r0)[1]:.1f}A{r0} {r0} 0 0 0 {pol(a0, r0)[0]:.1f} {pol(a0, r0)[1]:.1f}Z")
BRIM = (P(ARC(47, 58, -64, 64), "url(#slq)", "#1a0405", .9)
        + "".join(L(f"M{pol(a, 48.5)[0]:.1f} {pol(a, 48.5)[1]:.1f}L{pol(a, 56.5)[0]:.1f} {pol(a, 56.5)[1]:.1f}", "#2a0608", .6, .8) for a in range(-56, 60, 9))
        + L(f"M{pol(-62, 57.4)[0]:.1f} {pol(-62, 57.4)[1]:.1f}A57.4 57.4 0 0 1 {pol(62, 57.4)[0]:.1f} {pol(62, 57.4)[1]:.1f}", GOLD, 1.2)
        + L(f"M{pol(-62, 47.6)[0]:.1f} {pol(-62, 47.6)[1]:.1f}A47.6 47.6 0 0 1 {pol(62, 47.6)[0]:.1f} {pol(62, 47.6)[1]:.1f}", "#b8781a", .7)
        + L(f"M{pol(-40, 55)[0]:.1f} {pol(-40, 55)[1]:.1f}A55 55 0 0 1 {pol(-8, 55)[0]:.1f} {pol(-8, 55)[1]:.1f}", "#ff8a8a", .8, .55)
        + "".join(f'<circle cx="{pol(a, 52.5)[0]:.1f}" cy="{pol(a, 52.5)[1]:.1f}" r="1.3" fill="url(#sgd)" stroke="#5e3606" stroke-width=".3"/>' for a in (-50, -30, 30, 50))
        # fukigaeshi : rabats repliés aux extrémités
        + mir(P("M8 26C1 24-6 28-9 34C-4 33 2 34 7 37Z", "url(#slq)", "#1a0405", .8) + L("M7 27C2 27-3 29-6 32", GOLD, .8), 0).replace('translate(0 0) scale(-1 1)', 'translate(0 0) scale(1 1)')
        + mir(P("M8 26C1 24-6 28-9 34C-4 33 2 34 7 37Z", "url(#slq)", "#1a0405", .8) + L("M7 27C2 27-3 29-6 32", GOLD, .8)))
TASSEL = (L("M0 0C2 8-1 16 1 24", "#c4161c", 1.6) + L("M0 0C2 8-1 16 1 24", "#ff6b6b", .5, .7)
          + '<circle cx="1" cy="25" r="2.2" fill="url(#sgd)" stroke="#5e3606" stroke-width=".4"/>'
          + P("M-2 26.4L4 26.4L5.4 40L-3.4 40Z", "url(#sinr)", "#5e070d", .5) + L("M-1 28L-1.6 39M1 28V39.6M3 28L3.8 39", "#ff9d9d", .4, .7))
FRAME = (BRIM + horn() + mir(horn())
         + '<circle cx="50" cy="-2" r="7.6" fill="url(#sglo)"/>' + P("M50-8.4a6.4 6.4 0 1 0 .1 0Z", "url(#ssun)", "#5e3606", .9)
         + L("M50-9.8a7.8 7.8 0 1 0 .1 0Z", "url(#sgd)", 1.4) + L("M46.6-4.6C47.6-6.4 49-7.2 50.8-7.4", "#ffd1c9", .8, .8)
         + f'<g transform="translate(103 30)"><g {an("sw", 3.2, 0, origin="0 0", tf="ease-in-out", it="infinite")}>{TASSEL}</g></g>'
         + g(branch(bez((-6, 22), (2, 16), (8, 8), (18, 2), 6), 2.6, .8, 3, ((3, -8, -6, 1),)) + blossom(14, 4, .62, 10) + blossom(2, 12, .5, 40)
             + blossom(-8, 26, .44, 0) + bud(20, 1, 40, .55) + bud(-12, 14, -40, .5), extra=an("swl", 5, 1, origin="-6px 22px"))
         + "".join(f'<g transform="translate({x} {y})"><use href="#spt" transform="scale({s})" {an("fall", d2, d, tf="linear").replace('style="', 'style="--h:60px;')}/></g>' for x, y, s, d2, d in ((96, -14, .7, 5, 0), (110, 0, .6, 6, 2.5)))
         + f'<path d="M40 1C44-2 48-3 52-2" stroke="#fff" stroke-width=".9" fill="none" opacity="0" {an("tw", 3.6, 0)}/>')

# ── Cadre de profil : un grand coup de pinceau d'encre barre le haut (poils secs, éclaboussures), branche de cerisier en fleurs
#    par-dessus, sceau rouge ; à gauche deux coulures d'encre inégales, en bas à droite un sceau et des pétales tombés
STROKE_L = bez((6, 22), (60, 6), (120, 30), (196, 14), 16)
TOP_L = (g(brush(bez((-4, 34), (40, 26), (90, 40), (190, 30), 14), 10, 2, 9, 4), extra='opacity=".55" filter="url(#sbl)"')
         + brush(STROKE_L, 30, 8, 3, 8)
         + branch(bez((-6, 44), (40, 14), (100, 18), (180, 4), 14), 6.5, 1.4, 5, ((4, 10, 22, 2), (7, -6, -18, 1.6), (10, 16, 14, 1.4)))
         + blossom(30, 26, 1.25, 0) + blossom(46, 18, 1, 30) + blossom(16, 38, .9, 15) + blossom(60, 36, .75, 50) + blossom(96, 16, 1.1, -20)
         + blossom(118, 30, .8, 10) + blossom(146, 10, .9, 40) + bud(70, 14, -30, .9) + bud(132, 22, 60, .8) + bud(160, 4, 20, .7)
         + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#sgd)" opacity=".85" {an("tw", 3, d)}/>' for x, y, r, d in ((80, 8, 1, 0), (110, 40, .8, 1), (170, 30, 1.1, 2), (56, 52, .7, .6)))
         + "".join(f'<g transform="translate({x} {y})"><use href="#spt" transform="scale({s}) rotate({a})" {an("fall", d2, d, tf="linear").replace('style="', 'style="--h:80px;')}/></g>'
                   for x, y, s, a, d2, d in ((70, 30, 1, 20, 7, 0), (130, 24, .8, -40, 8, 3), (24, 50, .9, 60, 9, 5))))
TOP_R = (g(brush(bez((190, 36), (140, 24), (80, 40), (-4, 30), 14), 12, 2, 19, 4), extra='opacity=".5" filter="url(#sbl)"')
         + brush(bez((190, 20), (150, 8), (100, 30), (20, 18), 16), 26, 4, 13, 8)
         + branch(bez((192, 40), (150, 16), (100, 30), (40, 10), 12), 5.5, 1.2, 15, ((3, -10, 20, 1.8), (6, 8, -16, 1.4)))
         + blossom(166, 26, 1.15, 10) + blossom(148, 18, .85, 40) + blossom(122, 32, 1, 0) + blossom(92, 24, .8, 25) + blossom(66, 14, .7, -10)
         + bud(176, 40, 150, .8) + bud(108, 18, -20, .8) + bud(52, 10, 30, .7)
         + hanko(178, 50, 1.05, 4)
         + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#sgd)" opacity=".85" {an("tw", 3, d)}/>' for x, y, r, d in ((140, 6, 1, .5), (80, 40, .8, 1.5), (30, 30, 1, 2.4))))
DRIPS = (P(taper([(10, 0), (11, 30), (9, 60), (10, 96), (10, 120)], 5, 1.2, .3, 41), "url(#sinr)", "#3a0408", .3) + '<circle cx="10" cy="122" r="2.6" fill="#b5121f" stroke="#5e070d" stroke-width=".4"/>'
         + L("M8.6 4V110", "#2a0a0c", .7, .5, 'stroke-dasharray="14 4 6 3"')
         + P(taper([(22, 0), (23, 20), (21, 44)], 3.6, 1, .3, 42), "url(#sinr)", "#3a0408", .3) + '<circle cx="21" cy="46" r="1.9" fill="#b5121f"/>')
BOT_R = (brush(bez((0, 54), (30, 46), (60, 60), (96, 50), 8), 9, 2, 51, 4) + hanko(70, 34, 1.3, -8)
         + "".join(use("spt", x, y, s, a) for x, y, s, a in ((20, 50, 1.3, 30), (36, 58, 1, -50), (50, 52, .9, 80), (90, 58, 1.1, 10)))
         + blossom(30, 40, .9, 20))
PF_CSS = pframe_css("sa-oni", [
    (sv(TOP_L, "0 -4 185 76", DEFS), "left top/auto 100%"),
    (sv(TOP_R, "0 -4 185 76", DEFS), "right top/auto 100%"),
], 99, 0, [
    (sv(DRIPS, "0 0 30 130", DEFS), "left 14px top 84px/22px 96px"),
    (sv(BOT_R, "0 20 100 46", DEFS), "right 6px bottom 6px/104px 48px"),
], "#d7263d44")

# ── Effet de profil : l'encre éclot en haut à droite, le soleil rouge monte, une lame fend la carte en diagonale (éclair blanc,
#    étincelles), la coupe libère une rafale de pétales et de gouttes d'encre ; il ne reste que trois pétales qui flottent
EFX = ("@keyframes gone{0%,74%{opacity:1}100%{opacity:0}}"
       "@keyframes bloom{0%{transform:scale(0);opacity:0}40%{opacity:.9}100%{transform:scale(1);opacity:.75}}"
       "@keyframes sunup{0%{transform:translateY(40px);opacity:0}100%{transform:none;opacity:1}}"
       "@keyframes slash{0%{transform:scaleX(0);opacity:1}35%{transform:scaleX(1);opacity:1}100%{transform:scaleX(1);opacity:0}}"
       "@keyframes flash{0%{opacity:0}10%{opacity:.5}100%{opacity:0}}"
       "@keyframes cut{0%{transform:none;opacity:0}6%{opacity:1}100%{transform:translate(var(--x),var(--y)) rotate(var(--r));opacity:0}}"
       "@keyframes inkfly{0%{transform:scale(.2);opacity:0}15%{opacity:1}100%{transform:translate(var(--x),var(--y)) scale(1);opacity:0}}"
       "@keyframes last{from{opacity:0}to{opacity:.3}}")
SL = (182, 118)   # point d'impact de la coupe
burst_p = ""
r = random.Random(7)
for i in range(16):
    a = r.uniform(-150, 40)
    dist = r.uniform(60, 130)
    x, y = dist * math.cos(math.radians(a)), dist * math.sin(math.radians(a)) + 40
    burst_p += (f'<g transform="translate({SL[0] + r.uniform(-60, 60):.0f} {SL[1] + r.uniform(-30, 30):.0f})"><use href="#spt" transform="scale({r.uniform(1.4, 2.6):.1f})" '
                f'style="--x:{x:.0f}px;--y:{y:.0f}px;--r:{r.uniform(-300, 300):.0f}deg;animation:cut {r.uniform(1.8, 2.8):.1f}s cubic-bezier(.1,.7,.3,1) {1.35 + r.uniform(0, .25):.2f}s both"/></g>')
ink_d = "".join(f'<circle cx="{SL[0]}" cy="{SL[1]}" r="{r.uniform(1.5, 4):.1f}" fill="#0b0607" stroke="#b5121f" stroke-width=".6" '
                f'style="--x:{r.uniform(-120, 110):.0f}px;--y:{r.uniform(-90, 90):.0f}px;animation:inkfly {r.uniform(1, 1.6):.1f}s ease-out {1.3 + r.uniform(0, .2):.2f}s both"/>' for _ in range(14))
SCENE = (f'<g {once("gone", 4.5, 0, "linear")}>'
         + "".join(f'<g transform="translate({x} {y})"><g {once("bloom", 1.2, d, "cubic-bezier(.2,.8,.2,1)")}>' + f'<circle r="{rr}" fill="url(#sbm)"/><circle cx="{rr * .3:.0f}" cy="{-rr * .2:.0f}" r="{rr * .45:.0f}" fill="url(#sbm)"/>' + "</g></g>"
                   for i, (x, y, rr, d) in enumerate(((250, 70, 50, 0), (212, 40, 34, .15), (286, 120, 40, .3))))
         + f'<g {once("sunup", 1.2, .3, "cubic-bezier(.2,.8,.2,1)")}><circle cx="240" cy="76" r="60" fill="url(#sglo)"/><circle cx="240" cy="76" r="30" fill="url(#ssun)"/></g>'
         + brush(bez((140, 30), (190, 20), (240, 40), (300, 26), 10), 16, 3, 61, 5)
         + f'<rect width="300" height="300" fill="#ffe8ea" {once("flash", .35, 1.25, "ease-out")}/>'
         + f'<g transform="translate({SL[0]} {SL[1]}) rotate(-28)"><g {once("slash", 1.1, 1.2, "cubic-bezier(.1,.9,.2,1)", origin="0 0")}>'
         + '<path d="M-170 0L0-5L170 0L0 5Z" fill="url(#swh)"/><path d="M-160 0L0-1.6L160 0L0 1.6Z" fill="url(#ssl)"/></g></g>'
         + burst_p + ink_d
         + "".join(re.sub(r"animation:tw[^\"]*", f"animation:flash .9s ease-out {1.3 + k * .05:.2f}s both", spark(SL[0] + dx, SL[1] + dy, s, "#fff"))
                   for k, (dx, dy, s) in enumerate(((-40, 20, 7), (30, -16, 9), (70, -36, 6), (-80, 44, 5))))
         + "</g>"
         + f'<g {once("last", 1, 4.3)}>' + "".join(f'<g transform="translate({x} {y})"><g {an("bob2", 4 + k, k)}><use href="#spt" transform="scale({s}) rotate({a})"/></g></g>'
                                                  for k, (x, y, s, a) in enumerate(((256, 52, 1.8, 20), (276, 72, 1.3, -40), (240, 74, 1.1, 70)))) + "</g>")

# ── Bandeau : nuit d'encre, soleil rouge immense, montagnes en lavis et brume, pagode sur l'éperon, pin tordu, branche en fleurs
def ridge(y, amp, seed, col, w=800, step=40):
    rr = random.Random(seed)
    pts = [(x, y - rr.uniform(0, amp) * (1 if (x // step) % 2 else .5)) for x in range(-step, w + 2 * step, step)]
    return f'<path d="{smooth(pts)}L{w + 80} 240L-40 240Z" fill="{col}"/>'


PAGODA = ('<g fill="#0a0607" stroke="#0a0607" stroke-width="1">'
          + "".join(f'<path d="M{-w} {y}Q{-w * .5} {y - 3} {-w * .2} {y - 7}H{w * .2}Q{w * .5} {y - 3} {w} {y}L{w * .7} {y + 2}H{-w * .7}Z"/><rect x="{-w * .45}" y="{y + 1}" width="{w * .9}" height="9"/>'
                    for w, y in ((34, 0), (28, -16), (23, -31), (18, -45), (13, -58)))
          + '<path d="M0-64V-86M-3-72H3M-2.4-78H2.4" stroke-width="1.6"/></g>'
          + "".join(f'<rect x="{-w * .3}" y="{y + 4}" width="{w * .6}" height="3" fill="#ff9a5e" opacity=".8" {an("gl", 3, k)}/>' for k, (w, y) in enumerate(((34, 0), (23, -31)))))
PINE = (P(taper(bez((0, 0), (-10, -40), (30, -60), (10, -110), 10), 12, 4, .3, 71), "#0a0607")
        + "".join(f'<path transform="translate({x} {y})" d="M-{w} 0Q-{w * .4} -{h} 0 -{h * .8}Q{w * .4} -{h} {w} 0Q0 {h * .3} -{w} 0Z" fill="#0d0a0a"/>' for x, y, w, h in ((-20, -60, 30, 12), (30, -74, 36, 14), (0, -100, 26, 11), (40, -50, 22, 9))))
r = random.Random(3)
BANNER = ('<rect width="800" height="240" fill="url(#ssky)"/>'
          + f'<g {an("gl", 6)}><circle cx="400" cy="110" r="190" fill="url(#sglo)"/></g><circle cx="400" cy="110" r="84" fill="url(#ssun)"/>'
          + L("M340 80C360 60 390 52 420 54", "#ff9a8e", 3, .35)
          + ridge(150, 50, 1, "url(#smt1)") + f'<g {an("dr", 14)}><ellipse cx="300" cy="146" rx="320" ry="18" fill="url(#smr)"/><ellipse cx="640" cy="140" rx="240" ry="14" fill="url(#smr)"/></g>'
          + ridge(180, 60, 2, "url(#smt2)") + f'<g {an("dr", 11, 4)}><ellipse cx="200" cy="180" rx="260" ry="14" fill="url(#smr)"/><ellipse cx="560" cy="186" rx="300" ry="16" fill="url(#smr)"/></g>'
          + '<path d="M250 240L270 176Q300 150 330 156L360 170L380 240Z" fill="#0a0607"/>' + f'<g transform="translate(318 158) scale(.95)">{PAGODA}</g>'
          + ridge(214, 36, 3, "url(#smt3)")
          + f'<g transform="translate(640 230) scale(1.1)">{PINE}</g>'
          + "".join(f'<path d="M{x} {y}q4-3 8 0q4-3 8 0" fill="none" stroke="#0a0607" stroke-width="1.6" {an("bob", 3 + k, k)}/>' for k, (x, y) in enumerate(((520, 60), (540, 74), (500, 82))))
          + brush(bez((-10, 20), (60, 30), (120, 10), (230, 26), 12), 24, 4, 81, 7)
          + branch(bez((-10, 0), (40, 30), (120, 40), (250, 52), 14), 10, 1.4, 82, ((4, 20, 30, 3), (8, -10, -24, 2), (11, 24, 16, 1.6)))
          + "".join(blossom(x, y, s, k * 37) for k, (x, y, s) in enumerate(((30, 20, 2), (66, 36, 1.6), (100, 44, 1.8), (140, 40, 1.4), (190, 50, 1.6), (230, 56, 1.2), (84, 64, 1.3), (12, 40, 1.4), (160, 70, 1.1))))
          + "".join(bud(x, y, a, 1.5) for x, y, a in ((120, 30, -20), (210, 40, 40), (50, 50, 160)))
          + "".join(f'<g transform="translate({r.randint(40, 780)} 0)"><use href="#spt" transform="scale({r.uniform(1.4, 2.4):.1f})" '
                    f'style="--h:{r.randint(220, 280)}px;animation:fall {r.uniform(7, 12):.1f}s linear -{r.uniform(0, 10):.1f}s infinite"/></g>' for _ in range(12))
          + hanko(760, 200, 2, -4))

SLICE = "preserveAspectRatio='xMidYMid slice'"

# ── v4 : effet scénarisé « Goutte et lame » : une goutte d'encre tombe, éclot en grand nuage d'encre qui boit le papier,
#    un trait de sabre net la coupe en deux, les deux moitiés glissent et s'effacent ; il reste un petit sceau rouge.
EFX = ("@keyframes drop{0%{transform:translateY(-110px);opacity:0}15%{opacity:1}100%{transform:none;opacity:1}}"
       "@keyframes hit{0%,99%{opacity:1}100%{opacity:0}}"
       "@keyframes ring{0%{transform:scale(.1);opacity:.9}100%{transform:scale(1);opacity:0}}"
       "@keyframes bloom{0%{transform:scale(0);opacity:0}25%{opacity:1}100%{transform:scale(1);opacity:1}}"
       "@keyframes reach{0%{transform:scale(0,.4);opacity:0}30%{opacity:1}100%{transform:none;opacity:1}}"
       "@keyframes slash{0%{transform:scaleX(0);opacity:1}40%{transform:scaleX(1);opacity:1}100%{transform:scaleX(1);opacity:0}}"
       "@keyframes flash{0%{opacity:0}12%{opacity:.55}100%{opacity:0}}"
       "@keyframes partA{0%{transform:none;opacity:1}100%{transform:translate(-26px,-52px) rotate(-6deg);opacity:0}}"
       "@keyframes partB{0%{transform:none;opacity:1}100%{transform:translate(30px,48px) rotate(5deg);opacity:0}}"
       "@keyframes cut{0%{transform:none;opacity:0}6%{opacity:1}100%{transform:translate(var(--x),var(--y)) rotate(var(--r));opacity:0}}"
       "@keyframes inkfly{0%{transform:scale(.2);opacity:0}15%{opacity:1}100%{transform:translate(var(--x),var(--y)) scale(1);opacity:0}}"
       "@keyframes last{from{opacity:0}to{opacity:.3}}")
FX_DEFS = dict(DEFS, **dd(
    rg("xik", ("#050304", 1), ("#0d0607", .97), ("#2a070b", .9), ("#5a0a12", .55)),
    rg("xwa", ("#1a0b0d", .5), ("#3a0d12", .28), ("#3a0d12", 0)),
))
CX, CY, ANG = 206, 96, -24          # centre du nuage d'encre et angle de la coupe
r = random.Random(11)


def inkcloud():
    out = ""
    for k, (dx, dy, rad, d) in enumerate(((0, 0, 62, .55), (-48, -30, 34, .75), (52, 40, 40, .85), (40, -46, 28, .95), (-34, 44, 26, 1.05), (78, -6, 22, 1.15))):
        x, y = CX + dx, CY + dy
        out += (f'<g transform="translate({x} {y})"><g {once("bloom", 1.3, d, "cubic-bezier(.15,.75,.25,1)")}>'
                f'<path d="{blob(0, 0, rad * 1.35, k + 40, 16, .45)}" fill="url(#xwa)"/>'
                f'<path d="{blob(0, 0, rad, k + 1, 18, .42)}" fill="url(#xik)"/>'
                f'<path d="{blob(-rad * .25, -rad * .3, rad * .35, k + 9, 10, .5)}" fill="#3a1216" opacity=".35"/></g></g>')
    for k in range(9):        # coulures qui boivent le papier
        a = r.uniform(0, 360)
        ln = r.uniform(40, 80)
        pts = bez((0, 0), (ln * .3, r.uniform(-8, 8)), (ln * .7, r.uniform(-10, 10)), (ln, r.uniform(-6, 6)), 6)
        out += (f'<g transform="translate({CX} {CY}) rotate({a:.0f})"><g {once("reach", 1.1, .8 + k * .07, "cubic-bezier(.2,.8,.3,1)", origin="0 0")}>'
                + P(taper(pts, r.uniform(6, 11), .4, .5, k + 70), "#0b0607") + f'<circle cx="{ln + 3:.0f}" cy="0" r="{r.uniform(1, 2.4):.1f}" fill="#0b0607"/></g></g>')
    return out


ca, sa_ = math.cos(math.radians(ANG)), math.sin(math.radians(ANG))
nx, ny = -sa_, ca                    # normale de la coupe (vers le bas)
half = lambda s: (f"M{CX - ca * 400 + s * nx * 0:.0f} {CY - sa_ * 400:.0f}L{CX + ca * 400:.0f} {CY + sa_ * 400:.0f}"
                  f"L{CX + ca * 400 + s * nx * 400:.0f} {CY + sa_ * 400 + s * ny * 400:.0f}L{CX - ca * 400 + s * nx * 400:.0f} {CY - sa_ * 400 + s * ny * 400:.0f}Z")
FX_DEFS.update(dd(f'<clipPath id="xca"><path d="{half(-1)}"/></clipPath>', f'<clipPath id="xcb"><path d="{half(1)}"/></clipPath>',
                  f'<g id="xcl">{inkcloud()}</g>'))
burst = ""
for i in range(14):
    t = r.uniform(-90, 90)
    sx, sy = CX + ca * t, CY + sa_ * t
    side = r.choice((-1, 1))
    burst += (f'<g transform="translate({sx:.0f} {sy:.0f})"><use href="#spt" transform="scale({r.uniform(1.3, 2.4):.1f})" '
              f'style="--x:{side * nx * r.uniform(30, 90) + ca * r.uniform(-30, 30):.0f}px;--y:{side * ny * r.uniform(30, 90) + 30:.0f}px;--r:{r.uniform(-280, 280):.0f}deg;'
              f'animation:cut {r.uniform(1.8, 2.6):.1f}s cubic-bezier(.1,.7,.3,1) {2.15 + r.uniform(0, .2):.2f}s both"/></g>')
drops = "".join(f'<circle cx="{CX + ca * (t := r.uniform(-80, 80)):.0f}" cy="{CY + sa_ * t:.0f}" r="{r.uniform(1.2, 3.2):.1f}" fill="#0b0607" '
                f'style="--x:{r.uniform(-70, 70):.0f}px;--y:{r.uniform(-60, 80):.0f}px;animation:inkfly {r.uniform(.9, 1.5):.1f}s ease-out {2.1 + r.uniform(0, .15):.2f}s both"/>' for _ in range(16))
SCENE = (f'<g transform="translate({CX} {CY})"><g {once("hit", .65, 0, "linear")}><path d="M0-12C3-6 5-2 5 1A5 5 0 0 1-5 1C-5-2-3-6 0-12Z" fill="#0b0607" {once("drop", .6, 0, "cubic-bezier(.5,0,.9,.5)")}/></g></g>'
         + f'<g transform="translate({CX} {CY + 2})"><ellipse rx="44" ry="14" fill="none" stroke="#0b0607" stroke-width="2" {once("ring", .9, .62, "ease-out")}/></g>'
         + f'<g {once("partA", 1.5, 2.2, "cubic-bezier(.3,0,.2,1)")}><use href="#xcl" clip-path="url(#xca)"/></g>'
         + f'<g {once("partB", 1.5, 2.2, "cubic-bezier(.3,0,.2,1)")}><use href="#xcl" clip-path="url(#xcb)"/></g>'
         + f'<rect width="300" height="300" fill="#fff4f2" {once("flash", .5, 2.08, "ease-out")}/>'
         + f'<g transform="translate({CX} {CY}) rotate({ANG})"><g {once("slash", 1.0, 2.05, "cubic-bezier(.1,.9,.2,1)", origin="0 0")}>'
         + '<path d="M-190 0L0-6L190 0L0 6Z" fill="url(#swh)"/><path d="M-180 0L0-1.4L180 0L0 1.4Z" fill="url(#ssl)"/></g></g>'
         + drops + burst
         + "".join(re.sub(r"animation:tw[^\"]*", f"animation:flash .9s ease-out {2.1 + k * .05:.2f}s both", spark(CX + ca * t, CY + sa_ * t, s, "#fff"))
                   for k, (t, s) in enumerate(((-70, 7), (10, 10), (60, 6), (110, 5))))
         + f'<g {once("last", 1.2, 4.2)}>{hanko(262, 40, 1.15, 6)}<g transform="translate(244 58)"><g {an("bob2", 5)}><use href="#spt" transform="scale(1.5) rotate(30)"/></g></g></g>')

# ── v4 : carte de profil « Soleil d'encre » : lavis de montagnes sur papier washi, soleil rouge, cascade, pin sur l'éperon,
#    barque ; en bas, washi teint à l'encre avec paillettes d'or (kirikane) et une tsuba ajourée de fleurs.
PC_DEFS = dd(
    lg("pcp", "#f4ecda", "#ece0c6", "#dccaa6"),
    noise("pcg", .8, .8, 3, 4, (.35, .24, .14), (-.12, .3)),
    noise("pcm", .012, .02, 3, 9, (.55, .42, .26), (-.2, .35)),
    rg("pcs", ("#e63a32", 1), ("#cf1f26", 1), ("#a8121c", .95), ("#a8121c", 0)),
    rg("pch", ("#ff8d6e", .45), ("#ff6d5e", .12), ("#ff6d5e", 0)),
    lg("pm1", ("#7d7272", .55), ("#8d8380", .25), ("#8d8380", 0)),
    lg("pm2", ("#3b3233", .85), ("#4e4445", .45), ("#4e4445", 0)),
    lg("pm3", ("#141011", 1), ("#211a1b", .8), ("#211a1b", 0)),
    lg("pwf", ("#fff", .95), ("#fff", .6), ("#fff", 0)),
    rg("pmi", ("#f4ecda", .9), ("#f4ecda", .5), ("#f4ecda", 0)),
    fade("pfd", .62, .98),
    lg("ptk", "#3a3434", "#151213", "#050404", x2=1, y2=1),
    lg("ptg", "#fff3c4", "#e2b04a", "#8a5a12", "#4a2c06", x2=1, y2=1),
)


def mt(x0, x1, base, peaks, seed, step=6):
    rr = random.Random(seed)
    pts = []
    for x in range(x0, x1 + step, step):
        h = max(hh * math.exp(-((x - px) / w) ** 2) for px, hh, w in peaks)
        pts.append((x, base - h - rr.uniform(0, 3)))
    return smooth(pts) + f"L{x1} {base + 80}L{x0} {base + 80}Z", pts


def cun(pts, seed, n=10, col="#1b1516", o=.5):
    """Rides de lavis (cun) : petits coups secs le long des pentes."""
    rr = random.Random(seed)
    out = ""
    for _ in range(n):
        x, y = rr.choice(pts[2:-2])
        ln = rr.uniform(6, 16)
        out += L(f"M{x:.0f} {y + 2:.0f}q{rr.uniform(-3, 3):.0f} {ln * .5:.0f} {rr.uniform(-6, 6):.0f} {ln:.0f}", col, rr.uniform(.6, 1.4), o)
    return out


m1, p1 = mt(0, 440, 150, ((60, 70, 34), (130, 96, 30), (200, 60, 40), (380, 84, 36), (440, 50, 30)), 1)
m2, p2 = mt(0, 440, 178, ((20, 66, 26), (96, 50, 30), (250, 74, 34), (330, 44, 36)), 2)
m3, p3 = mt(-10, 150, 214, ((10, 150, 32), (70, 104, 26), (128, 40, 24)), 3)
r = random.Random(21)
PC_TOP = ('<rect width="440" height="240" fill="url(#pcp)"/><rect width="440" height="240" filter="url(#pcm)"/>'
          + '<circle cx="318" cy="74" r="74" fill="url(#pch)"/>' + f'<path d="{blob(318, 74, 40, 5, 20, .06)}" fill="url(#pcs)"/>'
          + L("M296 56C302 46 312 40 324 40", "#ff9d86", 2, .5)
          + f'<path d="{m1}" fill="url(#pm1)"/>' + cun(p1, 4, 14, "#5a4f4f", .35)
          + '<ellipse cx="200" cy="150" rx="260" ry="16" fill="url(#pmi)"/>'
          + f'<path d="{m2}" fill="url(#pm2)"/>' + cun(p2, 5, 16, "#211a1b", .45)
          + '<ellipse cx="300" cy="186" rx="220" ry="18" fill="url(#pmi)"/><ellipse cx="80" cy="196" rx="140" ry="12" fill="url(#pmi)"/>'
          + f'<path d="{m3}" fill="url(#pm3)"/>' + cun(p3, 6, 18, "#000", .6)
          + P("M86 116C84 140 87 170 85 210L92 210C90 170 92 140 91 116Z", "url(#pwf)") + L("M88 124V200", "#fff", .7, .7)
          + '<ellipse cx="88" cy="212" rx="22" ry="5" fill="#fff" opacity=".55"/>'
          + '<path d="M300 240L318 196Q350 176 382 182L420 196L440 240Z" fill="#100c0d"/>'
          + f'<g transform="translate(392 196) scale(.82)">{PINE}</g>'
          + '<g transform="translate(222 204)"><path d="M-16 0Q0 5 16 0L12 3H-12Z" fill="#141011"/><path d="M-2 0V-12L6-1Z" fill="#2b2426"/>'
          + '<path d="M-24 6H24" stroke="#5a4f4f" stroke-width=".8" opacity=".5"/><path d="M-14 9H14" stroke="#5a4f4f" stroke-width=".6" opacity=".35"/></g>'
          + "".join(f'<path d="M{x} {y}q4-3 8 0q4-3 8 0" fill="none" stroke="#1b1516" stroke-width="1.3"/>' for x, y in ((236, 52), (252, 64), (220, 68)))
          + hanko(30, 30, .95, -4)
          + "".join(L(f"M{x} 46v{h}", "#2b2426", 1.2, .55, f'stroke-dasharray="{r.randint(3, 7)} {r.randint(2, 4)}"') for x, h in ((48, 54), (56, 40), (64, 62)))
          + '<rect width="440" height="240" filter="url(#pcg)"/>')
PC_TOP_SV = sv(f'<g mask="url(#pfd)">{PC_TOP}</g>', "0 0 440 240", dict(DEFS, **PC_DEFS), "", "preserveAspectRatio='xMidYMax slice'", prec=0)

r = random.Random(31)
MAT_DEFS = dd(noise("pmf", .05, .7, 2, 6, (.85, .78, .7), (-.25, .14)), noise("pmg", .7, .7, 2, 2, (0, 0, 0), (0, .45)),
              rg("pmv", ("#000", 0), ("#000", .25), ("#000", .7)), rg("pmr", ("#7a0d16", .35), ("#7a0d16", 0)))
PC_MAT = ('<rect width="400" height="420" fill="#141013"/><rect width="400" height="420" filter="url(#pmf)"/>'
          + '<ellipse cx="330" cy="360" rx="160" ry="110" fill="url(#pmr)"/>'
          + "".join(f'<rect x="{r.uniform(0, 400):.0f}" y="{r.uniform(150, 420):.0f}" width="{(s := r.uniform(1, 3.4)):.1f}" height="{s * r.uniform(.5, 1.4):.1f}" '
                    f'transform="rotate({r.randint(0, 90)} 0 0)" fill="#d9a441" opacity="{r.uniform(.25, .7):.2f}"/>' for _ in range(70))
          + '<rect width="400" height="420" filter="url(#pmg)"/><rect width="400" height="420" fill="url(#pmv)"/>')
PC_MAT_SV = sv(PC_MAT, "0 0 400 420", MAT_DEFS, "", "preserveAspectRatio='xMidYMid slice'", prec=0)

# tsuba : disque de fer patiné, bord d'or, ajours en fleurs de cerisier, fente centrale
petal_hole = "".join(f'<path transform="translate(50 50) rotate({a})" d="M0-14C-7-18-8-28-3-31L0-28L3-31C8-28 7-18 0-14Z" fill="#0a0809" stroke="#000" stroke-width=".6"/>' for a in range(0, 360, 72))
TSUBA = (brush(bez((-10, 74), (20, 64), (60, 80), (110, 66), 10), 16, 3, 91, 5)
         + '<ellipse cx="52" cy="54" rx="40" ry="38" fill="#000" opacity=".45"/>'
         + '<ellipse cx="50" cy="50" rx="38" ry="36" fill="url(#ptk)" stroke="url(#ptg)" stroke-width="3.2"/>'
         + '<ellipse cx="50" cy="50" rx="34" ry="32" fill="none" stroke="#5e5656" stroke-width=".6" opacity=".7"/>'
         + petal_hole + '<circle cx="50" cy="50" r="4" fill="url(#ptg)"/>'
         + P("M47 36H53L54 64H46Z", "#050404", "#8a5a12", .8) + '<ellipse cx="38" cy="50" rx="3" ry="5.5" fill="#050404"/><ellipse cx="62" cy="50" rx="3" ry="5.5" fill="#050404"/>'
         + L("M20 36C26 22 40 15 54 15", "#fff3c4", 1.4, .8) + L("M84 58C80 74 66 84 52 86", "#4a2c06", 1.4, .7)
         + blossom(82, 22, 1.2, 10) + blossom(92, 36, .8, 40) + bud(72, 14, -30, .9) + hanko(16, 82, .7, -8))
PC_CORNER = sv(TSUBA, "-14 4 120 94", dict(DEFS, **PC_DEFS))
MIST = sv('<ellipse cx="160" cy="30" rx="150" ry="16" fill="url(#pmi)"/><ellipse cx="420" cy="36" rx="170" ry="14" fill="url(#pmi)"/>', "0 0 600 60",
          PC_DEFS, "", "preserveAspectRatio='none'")
PC_CSS = pcard_css("sa-encre", PC_TOP_SV, PC_MAT_SV, "#141013", PC_CORNER, "right 12px bottom 58px/96px auto", MIST,
                   "@keyframes sa-mist{0%{transform:translateX(-12%);opacity:.5}50%{opacity:.85}100%{transform:translateX(12%);opacity:.5}}",
                   f"top:calc(.56 * {BAN_H});bottom:auto;height:46px;left:-25%;right:-25%;", "sa-mist 14s ease-in-out infinite alternate")
CSS = [PC_CSS,
    frame_css("sa-kabuto", sv(FRAME, "-20 -20 140 140", DEFS), "#f2c14e55"),
    PF_CSS,
    pfx_css("sa-eclair", sv(SCENE, "0 0 300 300", FX_DEFS, EFX, SLICE, prec=0)),
    banner_css("sa-encre", sv(BANNER, "0 0 800 240", DEFS, "", SLICE, prec=0)),
    name_css("sa-lame", "#fff1f1", "0 1px 0 #000a,0 0 2px #ff6b6b,0 0 9px #d7263d,0 0 20px #8a0d1a",
             ("sa-glint", "{0%,88%,100%{opacity:1}92%{opacity:.72}95%{opacity:1}}", 5)),
]

# Curseur : katana, pointe en haut à gauche ; lame dégradée acier avec hamon, tsuba d'or, poignée tressée rouge
CD = dd(lg("skb", "#ffffff", "#dbe3ec", "#7f8ca0", x1=0, y1=0, x2=1, y2=0), lg("skg", "#fff6cf", "#f2c14e", "#8a560e"), lg("skh", "#e0303f", "#9c1220", "#4a050b", x2=1, y2=0))
# Curseur : katana, pointe en haut à gauche (point actif) ; lame légèrement courbe à 3 tons et hamon, habaki et tsuba d'or, tsuka tressée
CURSOR = cursor('<g transform="translate(1.6 1.6) rotate(-45)">'
                '<path d="M0 0C1.4 1.6 2.1 4 2.1 8L2 19.2H-1.8L-1.8 8C-1.8 4.2-1.2 1.8 0 0Z" fill="url(#skb)" stroke="#232833" stroke-width=".9"/>'
                '<path d="M1.2 3.4C1.4 7 1.3 13 1.2 18.8" stroke="#fff" stroke-width=".7" fill="none"/>'
                '<path d="M-.9 5C-.2 7-1 9-.3 11S-1 15-.3 18.8" stroke="#9aa6b6" stroke-width=".55" fill="none"/>'
                '<path d="M-2.2 19H2.4V20.8H-2.2Z" fill="url(#skg)" stroke="#5e3606" stroke-width=".5"/>'
                '<ellipse cx=".1" cy="21.6" rx="4.6" ry="1.5" fill="url(#skg)" stroke="#5e3606" stroke-width=".7"/><path d="M-3 21.1H2.8" stroke="#fff6cf" stroke-width=".5"/>'
                '<path d="M-1.9 23H2.1L2.2 33.4H-2Z" fill="url(#skh)" stroke="#2a0306" stroke-width=".8"/>'
                '<path d="M-1.9 24.2L2.1 26.4M-1.9 26.4L2.1 24.2M-1.9 28L2.1 30.2M-1.9 30.2L2.1 28M-1.9 31.6L2.1 33.2" stroke="#ffd1c9" stroke-width=".55"/>'
                '<rect x="-2.3" y="33.2" width="4.6" height="1.6" rx=".6" fill="url(#skg)" stroke="#5e3606" stroke-width=".5"/></g>', CD)


def stroke_sprite(core, edge, i):
    """Coup de pinceau orienté vers la droite (la traînée le tourne dans le sens du geste)."""
    pts = [(2, 10), (8, 8.4), (16, 9.4), (24, 9), (30, 10.4), (37, 10)]
    rr = random.Random(i)
    streaks = "".join(L(smooth(offset(pts, o)), edge, .5, .55, f'stroke-dasharray="{rr.randint(5, 10)} {rr.randint(1, 3)}"') for o in (-2.4, -.6, 1.4, 2.6))
    return sprite(P(taper(pts, 7.5, 1, .5, i), core) + streaks + f'<circle cx="{rr.uniform(3, 6):.1f}" cy="{rr.uniform(3, 6):.1f}" r="1" fill="{core}"/>', "0 0 40 20")


PETAL = sprite('<g transform="translate(10 10) scale(2) rotate(90)"><path d="M0-4C3-3 4 0 2.6 2.4C1.4 4-1.6 4-2.6 2.4C-4 0-3-3 0-4Z" fill="url(#sdp)" stroke="#8a2445" stroke-width=".35"/></g>',
               "0 0 20 20", dd(lg("sdp", "#fff6f8", "#ffc4d4", "#ec7499")))
PACK = {
    "css": "\n".join(CSS),
    "curs": {"sa-katana": [CURSOR, 2, 2]},
    "trails": {"sa-petales": {"sprites": [stroke_sprite("#c8182a", "#3a0408", 1), stroke_sprite("#e9dccb", "#8a7a70", 2), stroke_sprite("#8c0c18", "#ff9d9d", 3), PETAL],
                              "size": [10, 18], "vx": [-.05, .05], "vy": [-.05, .05], "life": [500, 850], "orient": True, "blend": "source-over", "alpha": .9, "shrink": .15}},
    "labels": {"frame": [["sa-kabuto", "Kuwagata d'or"]], "pframe": [["sa-oni", "Encre et cerisier"]],
               "effect": [["sa-eclair", "Goutte et lame"]], "banner": [["sa-encre", "Soleil d'encre"]], "pcard": [["sa-encre", "Lavis et tsuba"]],
               "name": [["sa-lame", "Lame rouge"]], "cur": [["sa-katana", "Katana"]], "trail": [["sa-petales", "Coup de pinceau"]]},
    "packs": {"ink-steel": ["Encre et acier", "Kuwagata d'or, coup de pinceau d'encre, cerisiers et coupe de lame."]},
    "hero": {"samourai": ["bn-sa-encre", "Nouveau"]},
    "en": {"Kuwagata d'or": "Golden kuwagata", "Encre et cerisier": "Ink and cherry", "Goutte et lame": "Ink drop and blade", "Lavis et tsuba": "Ink wash and tsuba", "Soleil d'encre": "Ink sun",
           "Lame rouge": "Red blade", "Katana": "Katana", "Coup de pinceau": "Brush stroke", "Nouveau": "New",
           "Kuwagata d'or, coup de pinceau d'encre, cerisiers et coupe de lame.": "Golden kuwagata, ink brush stroke, cherry blossoms and a blade cut."},
}

if __name__ == "__main__":
    write("ink-steel", PACK)
