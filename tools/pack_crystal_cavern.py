"""Pack « Grotte de cristal » : grappes d'améthyste et de quartz taillées (faces claires et sombres, reflets qui passent),
bord de géode d'où pendent les cristaux, éclat prismatique qui se brise, grotte au lac souterrain. Créations originales.
Écrit packs/crystal-cavern.js. Lancer : .venv/Scripts/python.exe tools/pack_crystal_cavern.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_c import (L, P, an, banner_css, bez, blur, cursor, dd, frame_css, g, lg, mir, name_css, offset, once, pfx_css,  # noqa: E402
                     pframe_css, pol, rg, smooth, spark, sprite, sv, taper, use, write)

VIO, LIL, ICE, PINK = "#8a4dff", "#d9c2ff", "#bfeaff", "#ff9ae6"
NS = 'vector-effect="non-scaling-stroke"'


def _crystal(k, dark, mid, light, ol):
    """Prisme unitaire (largeur 30, hauteur 100, pied en 0,0, pointe en haut) : face sombre, face médiane, face claire, arêtes."""
    return (f'<g id="c{k}">'
            f'<path d="M-15 0L-15-72L0-100L-5-70L-5 0Z" fill="url(#c{k}d)"/><path d="M-5 0L-5-70L0-100L6-70L6 0Z" fill="url(#c{k}m)"/>'
            f'<path d="M6 0L6-70L0-100L15-74L15 0Z" fill="url(#c{k}l)"/>'
            f'<path d="M-15-72L-5-70L6-70L15-74M-5-70V0M6-70V0" fill="none" stroke="{light}" stroke-width=".7" opacity=".7" {NS}/>'
            f'<path d="M12-6V-70" stroke="#fff" stroke-width="1" opacity=".75" {NS}/>'
            f'<path d="M-15 0L-15-72L0-100L15-74L15 0" fill="none" stroke="{ol}" stroke-width=".9" stroke-linejoin="round" {NS}/>'
            f'<path d="M-2-40L2-56L3-44Z" fill="#fff" opacity=".8"/>'
            f'<rect x="-15" y="-22" width="30" height="22" fill="url(#cbd)"/></g>')


DEFS = dd(
    lg("cad", "#3a1670", "#5d2bb0", "#2a0d55"), lg("cam", "#9a62ff", "#7a3fe0", "#4a1fa0"), lg("cal", "#f3eaff", "#c9a6ff", "#8a5ae0"),
    lg("cqd", "#5a7fa8", "#8fb4d8", "#3d5a80"), lg("cqm", "#e6f6ff", "#bfe2fa", "#7fa8d0"), lg("cql", "#ffffff", "#eaf8ff", "#b8dcf5"),
    lg("ckd", "#8a2a7a", "#c04aa8", "#5e1a5a"), lg("ckm", "#ffc6ee", "#ff8fd8", "#c04aa8"), lg("ckl", "#fff2fb", "#ffd0f1", "#ff9ae0"),
    lg("cbd", ("#14062a", 0), ("#14062a", .75)),
    lg("crk", "#7a6a9a", "#463862", "#221838"),
    rg("cgv", ("#c9a6ff", .75), ("#8a4dff", .25), ("#8a4dff", 0)), rg("cgq", ("#e6f8ff", .7), ("#9fd8ff", .2), ("#9fd8ff", 0)),
    rg("cgp", ("#ffd0f1", .7), ("#ff8fd8", .2), ("#ff8fd8", 0)),
    lg("csk", "#06020f", "#150a2e", "#2a1252", "#1a0b38"),
    lg("cbm", ("#ffffff", 0), ("#ffffff", .9), ("#ffffff", 0), x2=1, y2=0),
    lg("cwt", "#120830", "#2a1460", "#120830"),
    blur("cbl", 1.2),
    _crystal("a", "#3a1670", "#7a3fe0", "#e6d6ff", "#1e0a40"),
    _crystal("q", "#3d5a80", "#bfe2fa", "#ffffff", "#2a3f5e"),
    _crystal("k", "#5e1a5a", "#ff8fd8", "#ffe6f7", "#4a0e44"),
    '<g id="cgl"><path d="M6 0L6-70L0-100L15-74L15 0Z" fill="#fff"/></g>',
)


def crystal(x, y, ln, w, rot, k="a", d=None):
    """Cristal posé en (x, y), longueur ln, largeur w, rot en degrés (0 = vers le haut) ; d = reflet qui passe (délai)."""
    t = f"translate({x:.1f} {y:.1f}) rotate({rot:.0f}) scale({w / 30:.2f} {ln / 100:.2f})"
    out = f'<use href="#c{k}" transform="{t}"/>'
    if d is not None:
        out += f'<g transform="{t}"><use href="#cgl" {an("tw", 3.6, d).replace("animation:tw", "opacity:0;animation:tw")}/></g>'
    return out


def cluster(x, y, base, spec, seed, kinds=("a", "a", "q", "k"), glints=True):
    """Grappe : cristaux en éventail autour de l'angle `base`, tailles et teintes variées, les plus courts devant."""
    rr = random.Random(seed)
    parts = []
    for i, (da, ln, w) in enumerate(spec):
        k = kinds[rr.randrange(len(kinds))] if i else kinds[0]
        parts.append((ln, crystal(x + rr.uniform(-2, 2) * w / 10, y + rr.uniform(-1, 1) * w / 10, ln, w, base + da, k,
                                  rr.uniform(0, 4) if glints and rr.random() < .6 else None)))
    parts.sort(key=lambda p: -p[0])
    return "".join(p[1] for p in parts)


def rock(pts, w, seed, bands=True):
    """Roche de géode : bloc irrégulier sombre, bandes d'agate claires sur la tranche."""
    out = P(taper(pts, w, w * .6, .9, seed), "url(#crk)", "#0c0718", .7) + L(smooth(offset(pts, -w * .3)[1:-1]), "#7a6a98", .8, .6)
    if bands:
        for k, (o, c) in enumerate(((w * .26, "#b9a2e0"), (w * .16, "#e8dcff"), (w * .06, "#7a5ab0"))):
            out += L(smooth(offset(pts, o)[1:-1]), c, .7, .55)
    return out


def shard(x, y, s, k="a", d=0):
    """Éclat flottant : petit losange taillé qui flotte et brille."""
    return (f'<g transform="translate({x:.1f} {y:.1f})"><g {an("bob2", 3.2 + d % 1, d)}><circle r="{6 * s:.1f}" fill="url(#cg{"v" if k == "a" else "q" if k == "q" else "p"})"/>'
            + crystal(0, 4 * s, 9 * s, 4 * s, 20 + d * 30, k) + "</g></g>")


# ── Avatar : grappe d'améthyste qui jaillit du haut gauche (en éventail), petite grappe de quartz à droite, éclats qui flottent
def lumps(x, y, seed, n=4, r0=5):
    """Pied rocheux : galets sombres facettés sous une grappe."""
    rr = random.Random(seed)
    return "".join(f'<ellipse cx="{x + rr.uniform(-r0, r0):.1f}" cy="{y + rr.uniform(-r0 * .4, r0 * .4):.1f}" rx="{rr.uniform(.5, 1) * r0:.1f}" ry="{rr.uniform(.4, .7) * r0:.1f}" '
                   f'fill="url(#crk)" stroke="#0c0718" stroke-width=".5" transform="rotate({rr.uniform(-30, 30):.0f} {x:.1f} {y:.1f})"/>' for _ in range(n))


FRAME = (f'<circle cx="2" cy="2" r="22" fill="url(#cgv)" {an("gl", 3.6)}/>'
         + cluster(15, 15, -45, ((0, 46, 15), (-28, 38, 13), (24, 40, 12), (-52, 28, 10), (46, 28, 10), (-14, 24, 9), (12, 22, 8), (66, 18, 7)), 5, ("a", "a", "a", "k"))
         + lumps(15, 15, 3, 5, 6)
         + f'<circle cx="104" cy="88" r="16" fill="url(#cgq)" {an("gl", 3.6, 1)}/>'
         + cluster(91, 74, 125, ((0, 30, 10), (-26, 22, 8), (26, 22, 8), (48, 14, 6), (-46, 14, 6)), 9, ("q", "q", "a"))
         + lumps(91, 74, 7, 4, 4)
         + shard(80, -8, 1.1, "q", .3) + shard(112, 34, .8, "a", 1.4) + shard(-12, 74, .9, "k", 2.2)
         + spark(56, -12, 2.6, "#fff", .6) + spark(-14, 48, 2, LIL, 1.8) + spark(50, 112, 1.8, ICE, 1))

# ── Cadre de profil : bord de géode en haut (roche à bandes d'agate) d'où pendent des grappes de cristaux, les plus grosses aux
#    coins ; veine de cristal fine à gauche ; petite grappe en bas à droite
def geode_half(seed, kinds):
    return (g(cluster(70, 2, 170, ((0, 34, 12), (20, 26, 9), (-20, 24, 9)), seed + 9, ("a",), False)
              + cluster(130, 2, 185, ((0, 26, 10), (24, 20, 8)), seed + 8, ("q",), False), extra='filter="url(#cbl)" opacity=".5"')
            + rock([(-8, 0), (30, 6), (70, 1), (110, 5), (150, 1), (194, 4)], 17, seed)
            + f'<circle cx="16" cy="18" r="40" fill="url(#cgv)" {an("gl", 4, seed % 3)}/>'
            + cluster(18, 8, 140, ((0, 62, 18), (-24, 48, 15), (22, 50, 14), (-46, 34, 12), (44, 30, 10), (-10, 30, 10), (12, 26, 9), (64, 20, 8)), seed, kinds)
            + cluster(76, 6, 176, ((0, 30, 10), (-18, 22, 8), (20, 20, 8), (34, 14, 6)), seed + 1, (kinds[2], "a", "k"))
            + crystal(128, 6, 34, 9, 182, kinds[3], 1.2) + crystal(138, 6, 16, 6, 160, "a")
            + shard(100, 40, 1, "q", .5) + shard(50, 56, .8, "k", 1.6) + shard(150, 30, .7, "a", 2.4)
            + spark(96, 22, 2.4, "#fff", .4) + spark(40, 40, 1.8, LIL, 1.2) + spark(170, 22, 1.6, ICE, 2))


TOP_L = geode_half(3, ("a", "a", "q", "k"))
TOP_R = mir(geode_half(11, ("a", "k", "q", "q")), 185)
VEIN = (L("M10 0L12 18L8 34L13 52L9 70L12 90L10 110", "#2a1460", 3) + L("M10 0L12 18L8 34L13 52L9 70L12 90L10 110", LIL, 1, .9)
        + L("M10 0L12 18L8 34L13 52", "#fff", .5, .8)
        + crystal(12, 20, 12, 5, 60, "a", .4) + crystal(8, 36, 10, 4, -60, "q", 1.6) + crystal(13, 54, 9, 4, 70, "k") + crystal(9, 74, 7, 3, -50, "a", 2.4)
        + spark(10, 96, 1.6, LIL, .8))
BOT_R = (f'<circle cx="54" cy="60" r="34" fill="url(#cgv)" {an("gl", 4, 1)}/>' + lumps(58, 66, 41, 7, 9)
         + cluster(58, 64, 0, ((0, 44, 13), (-26, 32, 10), (24, 34, 10), (-48, 20, 8), (46, 22, 8), (10, 20, 7)), 43, ("a", "a", "q", "k"))
         + shard(20, 30, .8, "q", .6) + spark(90, 24, 1.8, "#fff", 1.4))
PF_CSS = pframe_css("cr-geode", [
    (sv(TOP_L, "0 -4 185 76", DEFS), "left top/auto 100%"),
    (sv(TOP_R, "0 -4 185 76", DEFS), "right top/auto 100%"),
], 99, 0, [
    (sv(VEIN, "0 0 24 112", DEFS), "left 8px top 82px/18px 84px"),
    (sv(BOT_R, "0 10 100 64", DEFS), "right 2px bottom 2px/90px 58px"),
], "#a87bff66", "inset 0 0 0 1px #c9a6ff2a")

# ── Effet de profil : les cristaux poussent depuis le coin haut droit, un rayon de lumière frappe le grand prisme et s'ouvre en
#    éventail d'arc-en-ciel qui balaie, puis la grappe se brise en éclats ; il ne reste qu'un petit cristal qui luit
EFX = ("@keyframes gone{0%,74%{opacity:1}100%{opacity:0}}"
       "@keyframes grow{0%{transform:scale(0)}100%{transform:scale(1)}}"
       "@keyframes beam{0%{transform:scaleX(0);opacity:0}30%{opacity:1}100%{transform:scaleX(1);opacity:1}}"
       "@keyframes fan{0%{transform:rotate(-30deg) scaleX(0);opacity:0}40%{opacity:.9}100%{transform:rotate(18deg) scaleX(1);opacity:.75}}"
       "@keyframes broke{0%,100%{opacity:1}}"
       "@keyframes vanish{0%{opacity:1}100%{opacity:0}}"
       "@keyframes fly{0%{transform:none;opacity:0}8%{opacity:1}100%{transform:translate(var(--x),var(--y)) rotate(var(--r));opacity:0}}"
       "@keyframes last{from{opacity:0}to{opacity:.3}}")
PR = (228, 96)   # grand prisme
rr = random.Random(21)
grow = ""
for i, (x, y, rot, ln, w, k) in enumerate(((300, 0, 225, 120, 30, "a"), (300, 40, 250, 90, 24, "q"), (260, 0, 200, 80, 22, "k"), (300, 90, 265, 60, 18, "a"),
                                            (210, 0, 185, 54, 16, "a"), (300, 140, 280, 40, 14, "q"), (170, 0, 175, 34, 12, "k"))):
    grow += (f'<g style="transform-origin:{x}px {y}px;animation:grow .7s cubic-bezier(.2,1.4,.4,1) {i * .1:.1f}s both">' + crystal(x, y, ln, w, rot, k) + "</g>")
rainbow = "".join(f'<path d="M0 0L240 {-14 + i * 6}L240 {-8 + i * 6}Z" fill="{c}" opacity=".8"/>' for i, c in enumerate(("#ff5a7a", "#ffa04d", "#ffe45c", "#6aff9a", "#5cc8ff", "#9a6bff")))
shards = "".join(f'<g transform="translate({PR[0] + rr.uniform(-30, 70):.0f} {PR[1] + rr.uniform(-60, 40):.0f})"><g style="--x:{rr.uniform(-160, 60):.0f}px;--y:{rr.uniform(-40, 170):.0f}px;'
                 f'--r:{rr.uniform(-400, 400):.0f}deg;animation:fly {rr.uniform(1.2, 1.8):.1f}s cubic-bezier(.1,.6,.3,1) {2.6 + rr.uniform(0, .2):.2f}s both">'
                 + crystal(0, 0, rr.uniform(10, 22), rr.uniform(5, 9), rr.uniform(0, 360), rr.choice(("a", "q", "k"))) + "</g></g>" for _ in range(18))
SCENE = (f'<g {once("gone", 4.5, 0, "linear")}>'
         + f'<circle cx="270" cy="50" r="120" fill="url(#cgv)" opacity=".8" {once("vanish", 1, 2.7)}/>'
         + f'<g {once("vanish", .3, 2.6)}>{grow}</g>'
         + f'<g transform="translate(300 10) rotate(150)"><g {once("beam", .5, .9, "ease-out", origin="0 0")}><path d="M0-3L130-5L130 5L0 3Z" fill="url(#cbm)"/><path d="M0-1L130-1.4L130 1.4L0 1Z" fill="#fff"/></g></g>'
         + f'<g transform="translate({PR[0]} {PR[1]}) rotate(150)"><g {once("fan", 1.4, 1.3, "cubic-bezier(.3,.7,.3,1)", origin="0 0")}><g {once("vanish", .4, 2.6)}>{rainbow}</g></g></g>'
         + f'<circle cx="{PR[0]}" cy="{PR[1]}" r="26" fill="url(#cgq)" {once("vanish", 1, 2.6)}/>'
         + shards
         + "".join(spark(PR[0] + dx, PR[1] + dy, s, "#fff", k * .4, 1.6) for k, (dx, dy, s) in enumerate(((-40, 30, 5), (30, -30, 6), (-80, 70, 4), (10, 60, 4.4))))
         + "</g>"
         + f'<g {once("last", 1, 4.3)}><g transform="translate(266 66)"><g {an("bob", 3.6)}>' + crystal(0, 0, 26, 9, 15, "a", 0) + "</g></g></g>")

# ── Bandeau : grotte violette (parois en couches, stalactites), puits de lumière, grande grappe d'améthyste au centre sur un rocher,
#    lac souterrain qui la reflète, poussières lumineuses
def wall(y0, amp, seed, col, top=True, step=26):
    r = random.Random(seed)
    pts = [(x, y0 + (r.uniform(0, amp) if top else -r.uniform(0, amp))) for x in range(-step, 800 + 2 * step, step)]
    edge = "L".join(f"{x} {y:.0f}" for x, y in pts)
    return f'<path d="M-30 {0 if top else 240}L{edge}L830 {0 if top else 240}Z" fill="{col}"/>'


def stalactites(seed, n, col, ymax):
    r = random.Random(seed)
    return "".join(P(f"M{x - w:.0f} 0L{x:.0f} {h:.0f}L{x + w:.0f} 0Z", col) for x, w, h in ((r.uniform(0, 800), r.uniform(8, 20), r.uniform(20, ymax)) for _ in range(n)))


HERO = (f'<circle cx="400" cy="140" r="140" fill="url(#cgv)" {an("gl", 5)}/>'
        + rock([(300, 196), (360, 182), (440, 184), (500, 196)], 30, 61)
        + cluster(400, 186, 0, ((0, 150, 40), (-22, 120, 34), (20, 124, 34), (-44, 90, 28), (42, 94, 28), (-62, 60, 22), (62, 62, 22), (-8, 70, 22), (12, 64, 20), (-30, 50, 18), (32, 46, 16)), 63, ("a", "a", "k", "q"))
        + cluster(312, 194, -30, ((0, 50, 16), (-24, 36, 12), (20, 30, 10)), 64, ("q", "q", "a"))
        + cluster(488, 196, 32, ((0, 46, 15), (24, 34, 12), (-20, 28, 10)), 65, ("k", "a", "q")))
BANNER = ('<rect width="800" height="240" fill="url(#csk)"/>'
          + "".join(f'<path d="M{x} -10L{x + 40} -10L{x - 30} 220L{x - 100} 220Z" fill="url(#cbm)" opacity=".12" {an("gl", 6 + k, k)}/>' for k, x in enumerate((420, 470)))
          + wall(60, 50, 1, "#1a0c36") + stalactites(2, 16, "#1a0c36", 110)
          + wall(170, 40, 3, "#170a30", False)
          + cluster(110, 174, -10, ((0, 60, 18), (-26, 44, 14), (22, 40, 12)), 71, ("q", "a")) + cluster(700, 172, 12, ((0, 66, 20), (26, 48, 14), (-24, 40, 12)), 72, ("a", "k"))
          + wall(30, 30, 4, "#0d0620") + stalactites(5, 12, "#0d0620", 70)
          + '<rect y="200" width="800" height="40" fill="url(#cwt)"/>'
          + f'<g transform="translate(0 400) scale(1 -1)" opacity=".28">{HERO}</g>'
          + L("M200 206H330M460 212H620M120 222H260M520 226H700", "#c9a6ff", 1, .35)
          + HERO
          + "".join(f'<circle cx="{rr.uniform(60, 740):.0f}" cy="{rr.uniform(40, 190):.0f}" r="{rr.uniform(.8, 2):.1f}" fill="{rr.choice(("#fff", LIL, ICE))}" {an("up", rr.uniform(4, 7), rr.uniform(0, 6), tf="linear")}/>' for _ in range(16))
          + "".join(spark(x, y, s, "#fff", k * .7, 3) for k, (x, y, s) in enumerate(((360, 60, 4), (440, 90, 3), (300, 130, 2.6), (520, 120, 3), (406, 30, 2.4)))))

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    frame_css("cr-amethyste", sv(FRAME, "-20 -20 140 140", DEFS), "#a87bff88"),
    PF_CSS,
    pfx_css("cr-eclat", sv(SCENE, "0 0 300 300", DEFS, EFX, SLICE)),
    banner_css("cr-grotte", sv(BANNER, "0 0 800 240", DEFS, "", SLICE, prec=0)),
    name_css("cr-prisme", "#f4ecff", "0 1px 0 #0009,0 0 3px #d9c2ff,0 0 10px #8a4dff,0 0 20px #5cc8ff88",
             ("cr-tw", "{0%,100%{opacity:1}60%{opacity:1}64%{opacity:.8}68%{opacity:1}}", 4)),
]


# ═══════════════════════ v4 : carte de profil, effet scénarisé ═══════════════════════
from v4kit_e import crm, lg as klg, rg as krg, CARD_H, CARD_W, blur as kblur, full, glow as kglow, noise, pcard_css, pfx_css as pfx4, raster, relief, svg as svg4  # noqa: E402

PID = "crystal-cavern"
ALLDEFS = "<defs>" + "".join(DEFS.values()) + "</defs>"


def stal(x, w, h, col, rim=None, seed=0):
    """Stalactite irrégulière (pointe en bas), bord éclairé à droite."""
    r = random.Random(seed)
    k1, k2 = r.uniform(.3, .6), r.uniform(.55, .8)
    d = (f"M{x - w:.1f} -2C{x - w * .8:.1f} {h * k1:.1f} {x - w * .3:.1f} {h * k2:.1f} {x:.1f} {h:.1f}"
         f"C{x + w * .25:.1f} {h * k2:.1f} {x + w * .7:.1f} {h * k1:.1f} {x + w:.1f} -2Z")
    g = f'<path d="{d}" fill="{col}"/>'
    if rim:
        g += f'<path d="M{x + w * .55:.1f} {h * .3:.1f}C{x + w * .6:.1f} {h * k1:.1f} {x + w * .2:.1f} {h * k2:.1f} {x:.1f} {h - 1:.1f}" stroke="{rim}" stroke-width=".9" fill="none" opacity=".55"/>'
    return g


def card_art():
    R = random.Random(7)
    W, H, WL = CARD_W, CARD_H, 158
    d = (klg("vsky", [(0, "#04060c"), (.5, "#0a1424"), (1, "#0e1e34")])
         + krg("vhaze", [(0, "#9fe6ff", .55), (.35, "#4aa8d8", .22), (1, "#1a3a6a", 0)])
         + krg("vam", [(0, "#d9b8ff", .6), (.4, "#8a4dff", .2), (1, "#8a4dff", 0)])
         + klg("vshaft", [(0, "#e6fbff", .5), (1, "#9fe6ff", 0)])
         + klg("vpool", [(0, "#16324a"), (.3, "#0b1a2a"), (1, "#05090f")])
         + klg("vdark", [(0, "#000", .2), (.3, "#000", .5), (1, "#000", .66)])
         + relief("vstone", .018, 5, 4, "#4a5a78", "#dff0ff", 32, 225, 4)
         + noise("vgrain", .8, .8, 2, 9, "0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .6 -.15")
         + klg("vst", [(0, "#060a12"), (.55, "#14233a"), (.85, "#34567a"), (1, "#7fb8e0")], 0, 0, 1, 0) + kblur("vb1", 1.4) + kblur("vb3", 3.5) + kblur("vb8", 9) + kglow("vgl", 2.5))
    g = ALLDEFS + f"<defs>{d}</defs>"
    g += f'<rect width="{W}" height="{H}" fill="url(#vsky)"/>'
    # chambre du fond qui luit (bleu glacier), puits de lumière en biais
    g += f'<ellipse cx="300" cy="104" rx="200" ry="110" fill="url(#vhaze)"/>'
    g += f'<path d="M352 -10L410 -10L330 160L236 160Z" fill="url(#vshaft)" opacity=".5" filter="url(#vb8)"/>'
    g += f'<path d="M372 -10L392 -10L318 150L286 150Z" fill="url(#vshaft)" opacity=".45" filter="url(#vb3)"/>'
    # parois lointaines et cristaux du fond, flous
    g += '<path d="M-10 160L-10 60C30 70 60 40 90 70C120 96 150 80 180 110C200 130 220 140 236 160Z" fill="#0d1a2c" filter="url(#vb1)"/>'
    g += '<path d="M450 160L450 40C420 60 410 90 380 100C356 110 352 140 330 160Z" fill="#0c1828" filter="url(#vb1)"/>'
    g += f'<g filter="url(#vb1)" opacity=".45">{cluster(120, 150, -8, ((0, 40, 12), (-22, 30, 10), (22, 26, 9)), 3, ("q", "q", "a"), False)}'
    g += f'{cluster(410, 152, 10, ((0, 46, 14), (24, 30, 10), (-20, 26, 9)), 4, ("q", "a"), False)}</g>'
    # stalactites : plan lointain flou, plan proche net, gouttes qui brillent
    for i in range(16):
        x = R.uniform(0, W)
        g += f'<g filter="url(#vb1)" opacity=".8">{stal(x, R.uniform(6, 14), R.uniform(24, 60), "#132238", None, i)}</g>'
    g += '<path d="M-10 -2H450V14C420 22 380 10 340 20C300 28 260 12 220 22C180 30 140 14 100 24C60 32 20 16 -10 26Z" fill="#05080e"/>'
    for i in range(13):
        x = 6 + i * 34 + R.uniform(-10, 10)
        h = R.uniform(30, 84) * (1.25 if 200 < x < 420 else .8)
        g += stal(x, R.uniform(7, 15), h, "url(#vst)", None, i + 50)
        if R.random() < .6:
            g += f'<circle cx="{x:.1f}" cy="{h + 4:.1f}" r="1.4" fill="#d8f6ff" filter="url(#vgl)"/>'
    # rebord rocheux et grande grappe qui éclaire la grotte (améthyste et quartz)
    g += f'<ellipse cx="300" cy="120" rx="110" ry="70" fill="url(#vam)"/>'
    g += rock([(206, WL), (250, WL - 10), (330, WL - 8), (390, WL)], 22, 61)
    hero = (cluster(300, WL - 6, 0, ((0, 96, 26), (-20, 78, 22), (20, 82, 22), (-40, 56, 18), (40, 60, 18), (-58, 38, 14), (60, 40, 14),
                                         (-8, 46, 15), (10, 40, 13)), 63, ("a", "a", "k", "q"))
            + cluster(236, WL - 2, -34, ((0, 34, 11), (-22, 24, 8), (20, 22, 8)), 64, ("q", "q", "a"))
            + cluster(370, WL - 2, 30, ((0, 38, 12), (24, 26, 9), (-20, 22, 8)), 65, ("k", "a", "q")))
    hero += cluster(176, WL + 2, -20, ((0, 22, 8), (-24, 16, 6)), 66, ("q", "a")) + cluster(420, WL + 2, 16, ((0, 28, 9), (22, 18, 7)), 67, ("a", "k"))
    # lac souterrain : reflet de la grappe, lignes d'eau
    g += f'<rect y="{WL}" width="{W}" height="{H - WL}" fill="url(#vpool)"/>'
    g += f'<g transform="translate(0 {2 * WL}) scale(1 -1)" opacity=".32" filter="url(#vb1)">{hero}</g>'
    g += hero
    for i in range(30):
        y = WL + 3 + (i / 30) ** 1.6 * 70
        x = R.uniform(180, 420)
        g += f'<path d="M{x:.1f} {y:.1f}h{R.uniform(10, 40):.1f}" stroke="#bfe8ff" stroke-width=".6" opacity="{R.uniform(.1, .35) * (1 - (y - WL) / 90):.2f}"/>'
    # rive gauche : roche texturée, petite grappe derrière l'avatar
    g += f'<path d="M-10 136C30 130 70 140 110 150C140 156 170 158 190 {WL + 4}L-10 {WL + 10}Z" fill="#0a1220"/>'
    g += cluster(40, 140, 20, ((0, 30, 10), (-26, 22, 8), (24, 18, 7)), 77, ("q", "a"))
    # bas : pierre en relief, assombrie (texte blanc lisible), veines de quartz fines
    edge = [(x, 196 + 14 * math.sin(x / 37) + 8 * math.sin(x / 13 + 1) + R.uniform(-3, 3)) for x in range(-10, 470, 12)]
    ledge = "M-10 430L" + "L".join(f"{x} {y:.1f}" for x, y in edge) + "L470 430Z"
    g += f'<clipPath id="vlc"><path d="{ledge}"/></clipPath><path d="{ledge}" fill="#0a111c"/>'
    g += f'<rect y="150" width="{W}" height="{H - 150}" filter="url(#vstone)" opacity=".9" clip-path="url(#vlc)"/>'
    g += f'<rect y="{WL}" width="{W}" height="{H - WL}" fill="url(#vdark)"/>'
    g += f'<path d="M{"L".join(f"{x} {y:.1f}" for x, y in edge)}" stroke="#9fd8ff" stroke-width="1" fill="none" opacity=".2"/>'
    g += f'<path d="M{"L".join(f"{x} {y + 3:.1f}" for x, y in edge)}" stroke="#000" stroke-width="3" fill="none" opacity=".4" filter="url(#vb1)"/>'
    for k in range(5):
        y0 = 230 + k * 38 + R.uniform(-8, 8)
        pts = [(x, y0 + 10 * math.sin(x / 50 + k) + R.uniform(-3, 3)) for x in range(-10, 460, 30)]
        g += f'<path d="M{" L".join(f"{x:.0f} {y:.1f}" for x, y in pts)}" stroke="#9fd8ff" stroke-width=".5" fill="none" opacity=".08"/>'
    g += f'<rect width="{W}" height="{H}" filter="url(#vgrain)" opacity=".45"/>'
    return full(g, W, H)


def card_detail():
    W, H = 150, 150
    g = ALLDEFS + f"<defs>{kblur('qb', 3)}</defs>"
    g += '<ellipse cx="90" cy="142" rx="64" ry="10" fill="#000" opacity=".7" filter="url(#qb)"/>'
    g += '<circle cx="94" cy="96" r="54" fill="url(#cgv)" opacity=".75"/>'
    g += lumps(96, 140, 41, 8, 12)
    g += cluster(96, 138, -8, ((0, 92, 24), (-26, 66, 19), (22, 72, 19), (-48, 42, 14), (44, 46, 14), (10, 40, 12), (-12, 36, 11)), 43, ("a", "a", "q", "k"))
    g += cluster(132, 142, 34, ((0, 40, 12), (26, 26, 9)), 44, ("q", "a")) + cluster(52, 142, -40, ((0, 30, 10), (-24, 20, 7)), 45, ("k", "a"))
    return full(g, W, H)


def card_layers():
    """Calques animés (même cadrage que l'image) : éclats qui scintillent sur les pointes, gouttes et poussières dans le puits."""
    R = random.Random(4)

    def star(x, y, s):
        return (f'<path d="M{x} {y - s}Q{x + s * .12} {y - s * .12} {x + s} {y}Q{x + s * .12} {y + s * .12} {x} {y + s}Q{x - s * .12} {y + s * .12} {x - s} {y}'
                f'Q{x - s * .12} {y - s * .12} {x} {y - s}Z" fill="#fff"/><circle cx="{x}" cy="{y}" r="{s * .5:.1f}" fill="#cfefff" opacity=".5"/>')
    a = star(300, 58, 7) + star(262, 92, 4.5) + star(352, 104, 5) + "".join(f'<circle cx="{R.uniform(290, 380):.0f}" cy="{R.uniform(10, 140):.0f}" r=".9" fill="#e8fbff"/>' for _ in range(10))
    b = star(318, 76, 4) + star(236, 118, 3.4) + star(376, 120, 4.2) + star(46, 112, 3.4) + "".join(f'<circle cx="{R.uniform(250, 370):.0f}" cy="{R.uniform(20, 150):.0f}" r=".7" fill="#e8fbff"/>' for _ in range(10))
    vb, par = f"0 0 {CARD_W} {CARD_H}", "xMaxYMin slice"

    def bg(inner):
        return f'background:{svg4(inner, vb, par)} right top/cover no-repeat'
    kf = ("@keyframes cr-gl1{0%,100%{opacity:0}50%{opacity:1}}"
          "@keyframes cr-gl2{0%,30%,100%{opacity:0;transform:translateY(0)}65%{opacity:1;transform:translateY(-3px)}}")
    return bg(a) + ";animation:cr-gl1 4.4s ease-in-out infinite", bg(b) + ";animation:cr-gl2 5.6s ease-in-out infinite", kf


def card_images():
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", PID)
    raster(card_art(), os.path.join(out, "pcd-cr-grotte.webp"), CARD_W, CARD_H)
    raster(card_detail(), os.path.join(out, "pcd-cr-grotte-d.webp"), 150, 150, alpha=True)


# ── Effet v4 « La géode s'ouvre » : une pierre brute tombe et rebondit, se fend de fissures lumineuses, s'ouvre en deux
#    moitiés qui révèlent bandes d'agate et cristaux ; éclair, rayons, éclats ; puis calme (petit cristal en haut à droite).
def geode_scene():
    R = random.Random(12)
    CX, CY, RG = 318, 96, 44
    crack = [(CX - 4, CY - RG - 4), (CX + 5, CY - 30), (CX - 6, CY - 14), (CX + 6, CY + 2), (CX - 5, CY + 18), (CX + 4, CY + 32), (CX - 2, CY + RG + 4)]
    cl = "L".join(f"{x} {y}" for x, y in crack)
    left = f"M{CX - RG - 30} {CY - RG - 30}L{cl}L{CX - RG - 30} {CY + RG + 30}Z"
    right = f"M{CX + RG + 30} {CY - RG - 30}L{cl}L{CX + RG + 30} {CY + RG + 30}Z"
    rock_d = crm([(CX + RG * math.cos(a) * (1 + .07 * math.sin(3 * a + 1) + .04 * math.sin(7 * a)), CY + RG * .92 * math.sin(a) * (1 + .06 * math.cos(5 * a)))
                  for a in [i * math.pi / 12 for i in range(24)]])
    d = (klg("gx", [(0, "#8a8496"), (.4, "#5a5468"), (1, "#24202e")], .2, 0, .7, 1)
         + krg("gin", [(0, "#ffffff"), (.25, "#e8d8ff"), (.6, "#8a4dff", .5), (1, "#3a1670", 0)])
         + krg("gfl", [(0, "#ffffff", .95), (.3, "#d8f4ff", .6), (1, "#8fd8ff", 0)])
         + krg("gcav", [(0, "#fff6ff"), (.25, "#c8a8ff"), (.6, "#4a1f90"), (1, "#14062a")])
         + kblur("gb", 1.6) + kglow("gg", 2.2)
         + f'<clipPath id="gcl"><path d="{left}"/></clipPath><clipPath id="gcr"><path d="{right}"/></clipPath>'
         + f'<path id="grk" d="{rock_d}"/>')
    kf = ("@keyframes drop{0%{transform:translateY(-170px);opacity:0}10%{opacity:1}55%{transform:translateY(0) scale(1.06,.9)}68%{transform:translateY(-14px) scale(.97,1.03)}"
          "82%{transform:translateY(0) scale(1.03,.97)}100%{transform:none}}"
          "@keyframes dust{0%{opacity:0;transform:translate(0,0) scale(.4)}20%{opacity:.7}100%{opacity:0;transform:translate(var(--x),-8px) scale(1.4)}}"
          "@keyframes shake{0%,100%{transform:rotate(0)}20%{transform:rotate(-3deg)}40%{transform:rotate(3deg)}60%{transform:rotate(-2deg)}80%{transform:rotate(2deg)}}"
          "@keyframes on{0%{opacity:0}30%{opacity:1}45%{opacity:.4}60%,100%{opacity:1}}"
          "@keyframes leak{0%{opacity:0;transform:scale(.5)}100%{opacity:1;transform:scale(1)}}"
          "@keyframes opl{0%{transform:none}100%{transform:translate(-24px,4px) rotate(-16deg)}}"
          "@keyframes opr{0%{transform:none}100%{transform:translate(24px,4px) rotate(16deg)}}"
          "@keyframes face{0%{opacity:0}100%{opacity:1}}@keyframes skin{0%{opacity:1}100%{opacity:0}}"
          "@keyframes flash{0%{opacity:0;transform:scale(.2)}25%{opacity:1;transform:scale(1)}100%{opacity:0;transform:scale(2.2)}}"
          "@keyframes rays{0%{opacity:0;transform:rotate(-8deg) scale(.4)}30%{opacity:.9}100%{opacity:0;transform:rotate(12deg) scale(1.3)}}"
          "@keyframes fly{0%{opacity:0;transform:translate(0,0) rotate(0)}10%{opacity:1}100%{opacity:0;transform:translate(var(--x),var(--y)) rotate(var(--r))}}"
          "@keyframes tw{0%,100%{opacity:.2}50%{opacity:1}}"
          "@keyframes calm{to{opacity:0}}@keyframes end{from{opacity:0}to{opacity:.3}}@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}")

    def at(t, dur, name, tf="ease-out", it="1", fill="both", origin=None):
        o = f"transform-origin:{origin};" if origin else ""
        return f'style="{o}animation:{name} {dur}s {tf} {t}s {it} {fill}"'

    # extérieur : pierre brute, bandes de sédiment, piqûres, lumière de bord
    skin = (f'<use href="#grk" fill="url(#gx)" stroke="#16121e" stroke-width="1.2"/>'
            f'<clipPath id="gsk"><use href="#grk"/></clipPath><g clip-path="url(#gsk)">'
            + "".join(f'<ellipse cx="{CX + R.uniform(-30, 30):.0f}" cy="{CY + R.uniform(-34, 34):.0f}" rx="{R.uniform(2, 7):.1f}" ry="{R.uniform(1.4, 4):.1f}" fill="#2a2634" opacity="{R.uniform(.3, .7):.2f}"/>' for _ in range(26))
            + "".join(f'<circle cx="{CX + R.uniform(-40, 40):.0f}" cy="{CY + R.uniform(-40, 40):.0f}" r="{R.uniform(.4, 1.1):.1f}" fill="#d8d0e8" opacity=".5"/>' for _ in range(30))
            + f'<path d="M{CX - 40} {CY - 8}C{CX - 10} {CY - 20} {CX + 20} {CY - 4} {CX + 44} {CY - 16}" stroke="#a49cb4" stroke-width="2" fill="none" opacity=".35"/>'
            + f'<ellipse cx="{CX - 14}" cy="{CY - 22}" rx="22" ry="12" fill="#fff" opacity=".12" filter="url(#gb)"/>'
            + f'<path d="M{CX - 30} {CY + 30}C{CX - 10} {CY + 44} {CX + 20} {CY + 44} {CX + 38} {CY + 26}" stroke="#000" stroke-width="8" fill="none" opacity=".3" filter="url(#gb)"/></g>')

    # face coupée : écorce, bandes d'agate, couronne de cristaux tournés vers le centre, cœur lumineux
    def face(sgn):
        g = f'<use href="#grk" fill="#2a2434"/>'
        for k, (sc, c) in enumerate(((.9, "#7a6a98"), (.82, "#d6ccf0"), (.76, "#5a7fa8"), (.7, "#e8f4ff"), (.64, "#6a44b0"))):
            g += f'<use href="#grk" transform="translate({CX} {CY}) scale({sc}) translate({-CX} {-CY})" fill="{c}"/>'
        g += f'<use href="#grk" transform="translate({CX} {CY}) scale(.6) translate({-CX} {-CY})" fill="url(#gcav)"/>'
        for i in range(22):
            a = i * 2 * math.pi / 22 + R.uniform(-.08, .08)
            r0 = RG * .58
            x, y = CX + math.cos(a) * r0, CY + math.sin(a) * r0 * .92
            g += crystal(x, y, R.uniform(10, 17), R.uniform(5, 8), math.degrees(a) - 90 + 180, R.choice(("a", "a", "q", "k")))
        for i in range(12):
            a = i * 2 * math.pi / 12 + .2
            x, y = CX + math.cos(a) * RG * .36, CY + math.sin(a) * RG * .33
            g += crystal(x, y, R.uniform(7, 10), R.uniform(4, 5), math.degrees(a) + 90, R.choice(("q", "a", "k")))
        g += f'<circle cx="{CX}" cy="{CY}" r="12" fill="url(#gin)" {at(0, 2.6, "tw", "ease-in-out", "infinite", "none")}/>'
        return g

    T1, T2 = 1.2, 2.3       # fissures, ouverture
    cracks = ""
    for k, pts in enumerate((crack[:3], crack[2:5], crack[4:] + [(CX + 18, CY + 28)], [(CX + 6, CY + 2), (CX + 24, CY - 8), (CX + 36, CY - 4)], [(CX - 6, CY - 14), (CX - 22, CY - 20), (CX - 34, CY - 12)])):
        dd_ = "M" + "L".join(f"{x} {y}" for x, y in pts)
        cracks += (f'<g {at(T1 + k * .18, .5, "on", "linear")}><path d="{dd_}" stroke="#b98aff" stroke-width="4" fill="none" opacity=".6" filter="url(#gb)"/>'
                   f'<path d="{dd_}" stroke="#fff" stroke-width="1.3" fill="none" stroke-linejoin="round"/></g>')
    halves = ""
    for sgn, clip, kfn in ((-1, "gcl", "opl"), (1, "gcr", "opr")):
        halves += (f'<g {at(T2, .9, kfn, "cubic-bezier(.2,.9,.3,1)", origin=f"{CX}px {CY + RG}px")}><g clip-path="url(#{clip})">'
                   f'<g {at(T2 + .1, .5, "face")}>{face(sgn)}</g><g {at(T2 + .05, .45, "skin")}>{skin}{cracks}</g></g></g>')
    rays = "".join(f'<path d="M0 0L{L_ * math.cos(math.radians(a - 2)):.0f} {L_ * math.sin(math.radians(a - 2)):.0f}L{L_ * math.cos(math.radians(a + 2)):.0f} {L_ * math.sin(math.radians(a + 2)):.0f}Z"/>'
                   for a, L_ in ((a, R.uniform(50, 95)) for a in range(-170, 10, 15)))
    scene = (f'<g transform="translate({CX} {CY})"><g fill="#e8f6ff" opacity=".3" filter="url(#gb)" {at(T2, 1.4, "rays", origin="0 0")}>{rays}</g></g>'
             f'<circle cx="{CX}" cy="{CY}" r="50" fill="url(#gfl)" {at(T1 + .2, 1.1, "leak", origin=f"{CX}px {CY}px")}/>')
    # pierre qui tombe, puis tremble, puis s'ouvre
    scene += (f'<g {at(0, 1.1, "drop", "cubic-bezier(.5,0,.6,1)", origin=f"{CX}px {CY + RG}px")}><g {at(T1 - .1, .9, "shake", "linear", origin=f"{CX}px {CY + RG}px")}>'
              f'<ellipse cx="{CX}" cy="{CY + RG + 2}" rx="40" ry="5" fill="#000" opacity=".45" filter="url(#gb)"/>{halves}</g></g>')
    scene += "".join(f'<ellipse cx="{CX + s * 30}" cy="{CY + RG}" rx="12" ry="5" fill="#b8b0c8" style="--x:{s * 26}px;animation:dust .9s ease-out .6s both;transform-box:fill-box;transform-origin:center" filter="url(#gb)"/>' for s in (-1, 1))
    scene += f'<circle cx="{CX}" cy="{CY}" r="40" fill="url(#gfl)" {at(T2, 1, "flash", origin=f"{CX}px {CY}px")}/>'
    for i in range(16):
        a = math.radians(R.uniform(-170, -10) if i % 3 else R.uniform(0, 360))
        L = R.uniform(50, 110)
        piece = crystal(0, 0, R.uniform(8, 16), R.uniform(4, 7), R.uniform(0, 360), R.choice(("a", "q", "k"))) if i % 2 else \
            '<path d="M0-6Q.8-.8 6 0Q.8.8 0 6Q-.8.8-6 0Q-.8-.8 0-6Z" fill="#fff"/>'
        scene += (f'<g transform="translate({CX} {CY})"><g style="--x:{math.cos(a) * L:.0f}px;--y:{math.sin(a) * L:.0f}px;--r:{R.uniform(-300, 300):.0f}deg;'
                  f'animation:fly {R.uniform(1.1, 1.6):.1f}s cubic-bezier(.1,.7,.3,1) {T2 + R.uniform(0, .15):.2f}s both">{piece}</g></g>')
    g = f"<defs>{d}</defs>" + f'<g {at(4.4, .8, "calm", "ease-in")}>{scene}</g>'
    g += (f'<g {at(4.9, 1, "end")}><g transform="translate(384 44)"><g style="animation:bob 3.6s ease-in-out infinite">'
          + crystal(0, 8, 24, 9, 12, "a") + crystal(-6, 8, 14, 6, -24, "q") + "</g></g></g>")
    return ALLDEFS + g, kf


CSS.append(pcard_css("cr-grotte", PID, *card_layers()))
CSS[2] = pfx4("cr-eclat", *geode_scene(), vb="120 0 285 250")


CD = dd(lg("kad", "#2a0d55", "#5d2bb0"), lg("kam", "#c9a6ff", "#7a3fe0", "#4a1fa0"), lg("kal", "#ffffff", "#e6d6ff", "#a87bff"), rg("kag", ("#c9a6ff", .75), ("#8a4dff", 0)))
# Curseur : éclat d'améthyste taillé, pointe en haut à gauche (point actif) ; trois faces, arête claire, reflet, contour violet sombre
CURSOR = cursor('<circle cx="15" cy="15" r="12" fill="url(#kag)"/><g transform="translate(1.6 1.6) rotate(-45)">'
                '<path d="M0 0L-5.6 7.4V30.6H-1.8V7Z" fill="url(#kad)"/><path d="M0 0L-1.8 7V30.6H2.2V7Z" fill="url(#kam)"/><path d="M0 0L2.2 7V30.6H5.6V7.6Z" fill="url(#kal)"/>'
                '<path d="M0 0L-5.6 7.4V30.6H5.6V7.6Z" fill="none" stroke="#1e0a40" stroke-width="1.1" stroke-linejoin="round"/>'
                '<path d="M-5.6 7.4L-1.8 7L2.2 7L5.6 7.6" fill="none" stroke="#f3eaff" stroke-width=".55"/><path d="M4.6 9V29.4" stroke="#fff" stroke-width=".8"/>'
                '<path d="M-.6 12L.8 17L-.4 20Z" fill="#fff" opacity=".8"/><path d="M-5.6 26H5.6V30.6H-5.6Z" fill="#14062a" opacity=".35"/></g>'
                '<circle cx="23" cy="6" r=".9" fill="#fff"/><circle cx="26" cy="11" r=".6" fill="#bfeaff"/>', CD)


def shard_sprite(k, cols):
    d, m, l = cols
    return sprite(f'<g transform="translate(10 18) rotate(10)"><path d="M-4 0L-4-11L0-16L-1.3-10.6L-1.3 0Z" fill="{d}"/><path d="M-1.3 0L-1.3-10.6L0-16L1.6-10.6L1.6 0Z" fill="{m}"/>'
                  f'<path d="M1.6 0L1.6-10.6L0-16L4-11.4L4 0Z" fill="{l}"/><path d="M-4 0L-4-11L0-16L4-11.4L4 0Z" fill="none" stroke="#fff" stroke-width=".5" opacity=".8"/></g>', "0 0 20 20")


PRISM = sprite('<path d="M10 1L11.6 8.4L19 10L11.6 11.6L10 19L8.4 11.6L1 10L8.4 8.4Z" fill="url(#crp)"/>', "0 0 20 20",
               dd(rg("crp", "#fff", ("#bfeaff", .9), ("#ff9ae6", .5))))
PACK = {
    "css": "\n".join(CSS),
    "curs": {"cr-cristal": [CURSOR, 2, 2]},
    "trails": {"cr-eclats": {"sprites": [shard_sprite("a", ("#5d2bb0", "#9a62ff", "#f3eaff")), shard_sprite("q", ("#5a7fa8", "#bfe2fa", "#ffffff")),
                                         shard_sprite("k", ("#a03a90", "#ff8fd8", "#fff2fb")), PRISM],
                             "size": [7, 13], "vx": [-.25, .25], "vy": [.05, .35], "life": [550, 950], "shrink": .2}},
    "labels": {"frame": [["cr-amethyste", "Grappe d'améthyste"]], "pframe": [["cr-geode", "Bord de géode"]],
               "effect": [["cr-eclat", "La géode s'ouvre"]], "banner": [["cr-grotte", "Grotte au lac de cristal"]], "pcard": [["cr-grotte", "Lac de cristal"]],
               "name": [["cr-prisme", "Prisme"]], "cur": [["cr-cristal", "Cristal taillé"]], "trail": [["cr-eclats", "Éclats de cristal"]]},
    "packs": {"crystal-cavern": ["Grotte de cristal", "Grappes d'améthyste, bord de géode, éclat prismatique et lac souterrain."]},
    "hero": {"cristal": ["bn-cr-grotte", "Nouveau"]},
    "en": {"Grotte de cristal": "Crystal Cavern", "Grappe d'améthyste": "Amethyst cluster", "Bord de géode": "Geode rim", "La géode s'ouvre": "The geode cracks open",
           "Grotte au lac de cristal": "Crystal lake cave", "Prisme": "Prism", "Lac de cristal": "Crystal lake", "Cristal taillé": "Cut crystal", "Éclats de cristal": "Crystal shards",
           "Nouveau": "New", "Grappes d'améthyste, bord de géode, éclat prismatique et lac souterrain.": "Amethyst clusters, a geode rim, a prismatic burst and an underground lake."},
}

if __name__ == "__main__":
    if "--no-img" not in sys.argv:
        card_images()
    write("crystal-cavern", PACK)
