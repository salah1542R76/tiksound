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
               "effect": [["cr-eclat", "Éclat prismatique"]], "banner": [["cr-grotte", "Grotte au lac de cristal"]],
               "name": [["cr-prisme", "Prisme"]], "cur": [["cr-cristal", "Cristal taillé"]], "trail": [["cr-eclats", "Éclats de cristal"]]},
    "packs": {"crystal-cavern": ["Grotte de cristal", "Grappes d'améthyste, bord de géode, éclat prismatique et lac souterrain."]},
    "hero": {"cristal": ["bn-cr-grotte", "Nouveau"]},
    "en": {"Grotte de cristal": "Crystal Cavern", "Grappe d'améthyste": "Amethyst cluster", "Bord de géode": "Geode rim", "Éclat prismatique": "Prismatic burst",
           "Grotte au lac de cristal": "Crystal lake cave", "Prisme": "Prism", "Cristal taillé": "Cut crystal", "Éclats de cristal": "Crystal shards",
           "Nouveau": "New", "Grappes d'améthyste, bord de géode, éclat prismatique et lac souterrain.": "Amethyst clusters, a geode rim, a prismatic burst and an underground lake."},
}

if __name__ == "__main__":
    write("crystal-cavern", PACK)
