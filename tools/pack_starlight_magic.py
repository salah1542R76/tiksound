"""Pack « Magie étoilée » v3 : ailes de fée irisées et diadème étoile à facettes, festons de ruban de satin retenus par des
étoiles bijoux et rangs de perles, étoile filante qui éclate, nuit pastel au croissant de lune. Traînée : étoiles en rafale de
couleurs (dans l'ordre). Créations originales. Écrit packs/starlight-magic.js. Lancer : .venv/Scripts/python.exe tools/pack_starlight_magic.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_c import (L, P, an, banner_css, bez, blur, dd, frame_css, g, lg, mir, name_css, offset, once, pfx_css,  # noqa: E402
                     pframe_css, pol, rg, smooth, spark, sprite, sv, taper, use, write, cursor)

PINK, LIL, CYAN, GOLD = "#ff7ac8", "#b99bff", "#8fe8ff", "#ffd98a"


def facet_star(R, r, light, dark, ol, w=.6):
    """Étoile à 5 branches taillée : chaque branche a une face claire et une face sombre."""
    out = ""
    for i in range(5):
        a = i * 72
        o = pol(a, R, 0, 0)
        il, ir = pol(a - 36, r, 0, 0), pol(a + 36, r, 0, 0)
        out += f'<path d="M0 0L{il[0]:.1f} {il[1]:.1f}L{o[0]:.1f} {o[1]:.1f}Z" fill="{light}"/><path d="M0 0L{o[0]:.1f} {o[1]:.1f}L{ir[0]:.1f} {ir[1]:.1f}Z" fill="{dark}"/>'
    pts = []
    for i in range(10):
        pts.append(pol(i * 36, R if i % 2 == 0 else r, 0, 0))
    out += f'<path d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}Z" fill="none" stroke="{ol}" stroke-width="{w}" stroke-linejoin="round"/>'
    return out


DEFS = dd(
    lg("mwg", ("#ffffff", .95), ("#ffc6ec", .8), ("#c7a6ff", .7), ("#8fe8ff", .75), x2=1, y2=1),
    lg("mrb", "#ffe3f3", "#ff9fd6", "#e5509f", "#8a1f5e"),
    lg("mrd", "#ff9fd6", "#c23a86", "#5e1040"),
    lg("mgo", "#fff8dc", "#ffd98a", "#d79a32", "#7a4a10", x2=.6, y2=1),
    lg("msk", "#120a2e", "#2b1660", "#6a2f86", "#d4709a", "#ffb39a"),
    lg("mcl", "#ffe9f6", "#e3b8ef", "#8a6ab8"),
    lg("mcd", "#6a4a9a", "#3b2768", "#1f1440"),
    rg("mgl", ("#fff", .9), ("#ffb8e4", .4), ("#ffb8e4", 0)),
    rg("mgc", ("#e6fbff", .8), ("#8fe8ff", .3), ("#8fe8ff", 0)),
    rg("mpe", "#ffffff", "#f3e8ff", "#b8a2d8", fx=.35, fy=.3),
    lg("msh", ("#fff", 0), ("#fff", .9), ("#fff", 0), x2=1, y2=0),
    lg("mtl", ("#ffb8e4", 0), ("#ffd6f1", .6), ("#ffffff", 1), x2=1, y2=0),
    blur("mbl", 1.2),
    '<g id="mst">' + facet_star(10, 4.4, "#fff6c9", "#e8a93a", "#7a4a10") + '<circle cx="-2" cy="-3" r="1.2" fill="#fff"/></g>',
    '<g id="msp">' + facet_star(10, 4.4, "#ffe3f3", "#ff5fb5", "#8a1f5e") + '<circle cx="-2" cy="-3" r="1.2" fill="#fff"/></g>',
    '<g id="mpl"><circle r="2" fill="url(#mpe)" stroke="#8a6ab8" stroke-width=".3"/></g>',
)


def star(x, y, s, kind="mst", rot=0, d=None):
    u = use(kind, x, y, s, rot)
    if d is None:
        return u
    return f'<g transform="translate({x} {y})"><g {an("pul", 2.6, d, box=True)}>{use(kind, 0, 0, s, rot)}</g></g>'


def glint(x, y, s, d=0):
    return f'<circle cx="{x}" cy="{y}" r="{s * 2.2}" fill="url(#mgl)" {an("gl", 2.4, d)}/>' + spark(x, y, s, "#fff", d, 2.4)


# ── Avatar : deux paires d'ailes de fée irisées (nervures blanches, reflet qui passe) sur les côtés hauts + diadème étoile
def wing():
    up = "M40 18C28 6 12-12-6-16C-14-14-12-2-6 8C0 18 18 24 40 22Z"
    low = "M40 24C26 26 10 34 4 46C2 54 12 56 20 50C30 42 36 32 40 26Z"
    veins = "M40 20C26 10 10-2-4-10M40 21C24 16 8 10-6 6M40 21C28 20 14 20 2 18M40 25C28 32 16 40 8 48M40 25C30 34 24 42 18 50"
    return (P(low, "url(#mwg)", "#8a5ab8", .7, 'opacity=".9"') + P(up, "url(#mwg)", "#8a5ab8", .7, 'opacity=".9"')
            + L(veins, "#fff", .6, .85) + L("M-4-12C-10-8-10 0-4 8", "#fff", 1.2, .9) + L("M8 46C6 50 10 52 14 50", "#fff", .9, .8)
            + f'<g {an("tw", 3, 0)}><circle cx="8" cy="0" r="1.6" fill="#fff"/><circle cx="16" cy="38" r="1.2" fill="#fff"/></g>'
            + '<circle cx="2" cy="-6" r="1.4" fill="#ff7ac8"/><circle cx="12" cy="44" r="1.2" fill="#8fe8ff"/>')


TIARA = (L("M28 4C38-2 62-2 72 4", "url(#mgo)", 2.6) + L("M28 4C38-2 62-2 72 4", "#7a4a10", .4)
         + "".join(use("mpl", x, y, .9) for x, y in ((34, 1), (40, -.6), (60, -.6), (66, 1)))
         + f'<circle cx="50" cy="-8" r="14" fill="url(#mgl)" {an("gl", 2.6)}/>' + star(50, -8, 1.05, "mst", 0, 0) + star(40, -3, .45, "msp") + star(60, -3, .45, "msp"))
WT = "translate(9 24) rotate(26) scale(.74) translate(-40 -22)"
FRAME = (f'<g transform="{WT}"><g {an("flap", 2.8, 0, origin="40px 22px")}>{wing()}</g></g>'
         + mir(f'<g transform="{WT}"><g {an("flap", 2.8, 0, origin="40px 22px")}>{wing()}</g></g>')
         + TIARA + glint(-10, 2, 2.6, .4) + glint(112, 10, 2.2, 1.4) + glint(100, 70, 1.6, 2) + glint(-2, 64, 1.4, .9))

# ── Cadre de profil : festons de ruban de satin (plis, reflets) retenus par des étoiles bijoux, rangs de perles, nœuds aux coins,
#    un pan de ruban qui descend à gauche, une petite breloque étoile en bas à droite
def ribbon(pts, w, seed, fill="url(#mrb)"):
    """Bande de satin : corps dégradé, envers plus sombre sur le bas, reflet brillant sur le haut, plis."""
    out = P(taper(pts, w, w * .9, .15, seed), fill, "#6a1748", .7)
    out += P(taper(offset(pts, w * .3), w * .35, w * .3, .1, seed + 1), "url(#mrd)", None, 0, 'opacity=".55"')
    out += L(smooth(offset(pts, -w * .28)), "#fff", w * .12, .75)
    rr = random.Random(seed)
    for i in range(2, len(pts) - 2, 3):
        x, y = pts[i]
        out += L(f"M{x:.1f} {y - w * .4:.1f}q{rr.uniform(-2, 2):.1f} {w * .4:.1f} {rr.uniform(-1, 1):.1f} {w * .8:.1f}", "#a32a6e", .5, .5)
    return out


def bow(x, y, s, d=0):
    loop = "M0 0C-6-8-18-10-20-2C-21 5-12 8 0 2Z"
    tail = "M0 2C-3 10-8 18-12 26L-6 24L-4 30C0 22 2 12 0 2Z"
    one = (P(tail, "url(#mrd)", "#5e1040", .6) + P(loop, "url(#mrb)", "#6a1748", .6) + L("M-3-1C-8-5-14-6-17-3", "#fff", .9, .7)
           + L("M-4 4C-6 11-8 16-10 22", "#ffb8e4", .6, .6))
    return (f'<g transform="translate({x} {y}) scale({s})"><g {an("swl", 3.4, d, origin="0 0")}>{one}{mir(one, 0)}</g>'
            f'<ellipse rx="3.6" ry="3" fill="url(#mrb)" stroke="#6a1748" stroke-width=".6"/>{star(0, 0, .42, "mst")}</g>')


def pearls(p0, p1, sag, n):
    pts = bez(p0, (p0[0], p0[1] + sag), (p1[0], p1[1] + sag), p1, n)
    return L(smooth(pts), "#c7b4e6", .4, .6) + "".join(use("mpl", x, y, .8) for x, y in pts[1:-1])


SWAG_L = bez((-6, 6), (40, 44), (110, 44), (152, 18), 14)
TOP_L = (g(ribbon(bez((10, 2), (60, 30), (120, 34), (160, 10), 12), 8, 5, "url(#mrd)"), extra='filter="url(#mbl)" opacity=".5"')
         + pearls((14, 14), (150, 18), 46, 13) + pearls((40, 20), (130, 24), 22, 8)
         + ribbon(SWAG_L, 13, 3)
         + bow(16, 14, 1.3, 0)
         + star(152, 18, .85, "mst", 0, .5) + star(64, 34, .45, "mst")
         + glint(90, 10, 2.4, .5) + glint(150, 50, 1.8, 1.4) + glint(40, 52, 1.6, 2.2)
         + "".join(f'<g transform="translate({x} {y})"><g {an("bob", 3 + k, k)}>{star(0, 0, s, kd)}</g></g>' for k, (x, y, s, kd) in enumerate(((150, 62, .35, "mst"), (78, 60, .3, "msp")))))
TOP_R = mir(g(ribbon(bez((10, 2), (70, 28), (124, 32), (160, 10), 12), 8, 15, "url(#mrd)"), extra='filter="url(#mbl)" opacity=".5"')
            + pearls((14, 14), (150, 18), 44, 13) + pearls((50, 22), (136, 24), 20, 8)
            + ribbon(bez((-6, 6), (50, 46), (116, 44), (152, 18), 14), 13, 13)
            + bow(16, 14, 1.3, 1.2)
            + star(152, 18, .85, "msp", 0, 1.1) + star(58, 36, .45, "msp")
            + glint(84, 12, 2.2, 1) + glint(140, 50, 1.8, .2) + glint(36, 54, 1.4, 1.8), 185)
TOP_C = (f'<circle cx="30" cy="20" r="22" fill="url(#mgl)" {an("gl", 3)}/>' + bow(30, 22, 1, .6).replace(f'{star(0, 0, .42, "mst")}', "")
         + star(30, 20, 1.5, "mst", 0, 0) + glint(10, 8, 1.6, .4) + glint(52, 10, 1.4, 1.6))
SIDE = (ribbon([(10, 0), (16, 20), (6, 44), (14, 70), (8, 96), (12, 120), (8, 140)], 7, 31)
        + star(10, 142, .5, "msp", 0, 1))
BOT_R = (L("M60 0C58 14 64 24 60 34", "#c7b4e6", .6) + "".join(use("mpl", 60 + 2 * math.sin(i), i * 3.4, .8) for i in range(1, 10))
         + f'<g transform="translate(60 46)"><g {an("sw", 3, 0, origin="0 -12px")}><circle r="14" fill="url(#mgl)"/>{star(0, 0, 1.2, "msp")}</g></g>'
         + ribbon(bez((10, 60), (30, 54), (50, 62), (90, 56), 8), 6, 41) + glint(24, 40, 1.6, .7) + glint(84, 30, 1.4, 1.9))
PF_CSS = pframe_css("ma-ruban", [
    (sv(TOP_C, "0 0 60 48", DEFS), "center top 4px/auto 54px"),
    (sv(TOP_L, "0 -4 185 76", DEFS), "left top/auto 100%"),
    (sv(TOP_R, "0 -4 185 76", DEFS), "right top/auto 100%"),
], 99, 0, [
    (sv(SIDE, "0 -4 24 160", DEFS), "left 4px top 66px/18px 120px"),
    (sv(BOT_R, "0 0 96 70", DEFS), "right 4px bottom 4px/84px 61px"),
], "#ff7ac855", "inset 0 0 0 1px #ff9fd62a")

# ── Effet de profil : une étoile filante traverse en diagonale depuis le coin haut droit, freine, éclate en rayons tournants,
#    onde de choc et éclats d'étoiles ; une poussière d'étoiles retombe ; il ne reste qu'une petite étoile qui scintille
EFX = ("@keyframes gone{0%,74%{opacity:1}100%{opacity:0}}"
       "@keyframes shoot{0%{transform:translate(140px,-120px);opacity:0}15%{opacity:1}100%{transform:none;opacity:1}}"
       "@keyframes hide{0%,90%{opacity:1}100%{opacity:0}}"
       "@keyframes rays{0%{transform:scale(0) rotate(0);opacity:0}25%{opacity:1}100%{transform:scale(1.2) rotate(70deg);opacity:0}}"
       "@keyframes ring{0%{transform:scale(0);opacity:1}100%{transform:scale(1);opacity:0}}"
       "@keyframes bit{0%{transform:translate(0,0) scale(.2) rotate(0);opacity:0}10%{opacity:1}100%{transform:translate(var(--x),var(--y)) scale(1) rotate(var(--r));opacity:0}}"
       "@keyframes dust{0%{transform:translateY(-20px);opacity:0}20%{opacity:1}100%{transform:translateY(120px);opacity:0}}"
       "@keyframes last{from{opacity:0}to{opacity:.3}}")
C = (204, 96)
rr = random.Random(9)
bits = "".join(f'<g transform="translate({C[0]} {C[1]})"><g style="--x:{rr.uniform(-140, 90):.0f}px;--y:{rr.uniform(-80, 140):.0f}px;--r:{rr.uniform(-360, 360):.0f}deg;'
               f'animation:bit {rr.uniform(1.3, 2):.1f}s cubic-bezier(.1,.7,.3,1) {1.25 + rr.uniform(0, .15):.2f}s both">{use(rr.choice(("mst", "msp")), 0, 0, rr.uniform(.4, .9))}</g></g>' for _ in range(14))
dust = "".join(f'<circle cx="{rr.uniform(110, 290):.0f}" cy="{rr.uniform(40, 150):.0f}" r="{rr.uniform(.8, 2):.1f}" fill="{rr.choice(("#fff", "#ffd6f1", "#d9f6ff"))}" '
               f'style="animation:dust {rr.uniform(1.6, 2.4):.1f}s ease-in {2 + rr.uniform(0, 1):.1f}s both"/>' for _ in range(22))
RAYS = "".join(f'<path transform="rotate({a})" d="M0-8L7-56L0-110L-7-56Z" fill="url(#msh)" opacity=".9"/>' for a in range(0, 360, 30))
SCENE = (f'<g {once("gone", 4.5, 0, "linear")}>'
         + f'<g style="animation:shoot 1.2s cubic-bezier(.3,.7,.3,1) .1s both"><g {once("hide", 1.3, 0)}>'
         + f'<path d="M{C[0]} {C[1]}L{C[0] + 150} {C[1] - 128}L{C[0] + 158} {C[1] - 118}Z" fill="url(#mtl)"/>'
         + f'<circle cx="{C[0]}" cy="{C[1]}" r="18" fill="url(#mgl)"/>{use("mst", C[0], C[1], 1.2, 20)}</g></g>'
         + f'<g transform="translate({C[0]} {C[1]})"><g {once("rays", 1.6, 1.2, "ease-out", origin="0 0")}>{RAYS}</g>'
         + f'<circle r="70" fill="none" stroke="#fff" stroke-width="3" {once("ring", 1, 1.25, origin="0 0")}/>'
         + f'<circle r="46" fill="none" stroke="{PINK}" stroke-width="2" {once("ring", .8, 1.35, origin="0 0")}/>'
         + f'<circle r="40" fill="url(#mgl)" {once("ring", 1.4, 1.2, origin="0 0")}/></g>'
         + bits + dust + "</g>"
         + f'<g {once("last", 1, 4.3)}><g transform="translate(262 50)"><g {an("pul", 2.4, 0, box=True)}>{use("mst", 0, 0, .7)}</g></g></g>')

# ── Bandeau : nuit pastel, nuages en couches éclairés de rose, grand croissant de lune doré au centre avec étoiles suspendues
#    à des rubans, étoiles filantes
def cloud(x, y, s, fill, rim, seed):
    rr = random.Random(seed)
    bumps = [(x + i * 22 * s, y - rr.uniform(6, 22) * s, rr.uniform(14, 26) * s) for i in range(6)]
    d = "".join(f'<circle cx="{bx:.0f}" cy="{by:.0f}" r="{br:.0f}"/>' for bx, by, br in bumps)
    rims = "".join(f'<path d="M{bx - br * .7:.0f} {by - br * .5:.0f}A{br:.0f} {br:.0f} 0 0 1 {bx + br * .6:.0f} {by - br * .6:.0f}"/>' for bx, by, br in bumps)
    return (f'<g fill="{fill}">{d}<rect x="{x - 10 * s:.0f}" y="{y - 12 * s:.0f}" width="{130 * s:.0f}" height="{30 * s:.0f}" rx="{14 * s:.0f}"/></g>'
            f'<g fill="none" stroke="{rim}" stroke-width="{2.4 * s:.1f}" stroke-linecap="round" opacity=".8">{rims}</g>')


SHOOT = "".join(f'<g style="animation:sh {7 + k * 2}s linear {-k * 3}s infinite"><path d="M{x} {y}l60-16l2 3Z" fill="url(#mtl)" transform="scale(-1 1) translate({-2 * x} 0)"/></g>'
                for k, (x, y) in enumerate(((620, 40), (240, 30))))
BANNER = ('<rect width="800" height="240" fill="url(#msk)"/>'
          + "".join(spark(rr.uniform(0, 800), rr.uniform(0, 120), rr.uniform(1.2, 3), "#fff6d6", rr.uniform(0, 3), 3) for _ in range(18))
          + SHOOT
          + cloud(20, 200, 1.1, "url(#mcd)", "#c48ad8", 1) + cloud(560, 196, 1.3, "url(#mcd)", "#c48ad8", 2)
          + f'<circle cx="400" cy="100" r="120" fill="url(#mgl)" opacity=".7" {an("gl", 5)}/>'
          + P("M430 30A72 72 0 1 0 452 158A58 58 0 1 1 430 30Z", "url(#mgo)", "#7a4a10", 1.4) + L("M420 40A64 64 0 0 0 392 152", "#fff8dc", 3, .7)
          + "".join(f'<g transform="translate({x} 0)"><g {an("sw", 3.4 + k * .4, k, origin=f"0 {y0}px")}>' + L(f"M0 {y0}V{y1}", "#ffb8e4", 1.2, .9)
                    + star(0, y1 + 8, s, kd) + "</g></g>" for k, (x, y0, y1, s, kd) in enumerate(((356, 60, 120, .9, "msp"), (420, 150, 180, .8, "mst"), (330, 100, 150, .6, "mst"), (470, 20, 60, .7, "msp"))))
          + star(512, 70, 1.8, "mst", 0, 0)
          + cloud(140, 236, 1.6, "url(#mcl)", "#fff", 3) + cloud(440, 240, 1.8, "url(#mcl)", "#fff", 4) + cloud(-60, 250, 1.4, "url(#mcl)", "#fff", 5) + cloud(680, 246, 1.3, "url(#mcl)", "#fff", 6)
          + "".join(glint(x, y, s, k * .5) for k, (x, y, s) in enumerate(((300, 70, 3), (560, 140, 2.4), (200, 120, 2), (660, 60, 2.6)))))

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    frame_css("ma-ailes", sv(FRAME, "-20 -20 140 140", DEFS), "#ff9fd677"),
    PF_CSS,
    pfx_css("ma-etoile", sv(SCENE, "0 0 300 300", DEFS, EFX, SLICE, prec=0)),
    banner_css("ma-nuit", sv(BANNER, "0 0 800 240", DEFS, "@keyframes sh{0%{transform:translate(0,0);opacity:0}5%{opacity:1}20%{transform:translate(-300px,80px);opacity:0}100%{opacity:0}}", SLICE, prec=0)),
    name_css("ma-poussiere", "#fff0fb", "0 1px 0 #0008,0 0 3px #ffb8e4,0 0 10px #ff5fb5,0 0 20px #b99bffaa",
             ("ma-tw", "{0%,100%{opacity:1}30%{opacity:.82}34%{opacity:1}}", 3.6)),
]

CD = dd(lg("mkw", "#fff8dc", "#ffd98a", "#a06a14", x2=1, y2=0), lg("mkr", "#ffd6f1", "#ff7ac8", "#b83a86", x2=1, y2=0))
# Curseur : baguette à étoile taillée (une branche pointe en haut à gauche = point actif), manche d'or entouré d'un ruban rose
CURSOR = cursor('<path d="M8 8L25.6 25.6" stroke="#4a1a3a" stroke-width="4" stroke-linecap="round"/><path d="M8 8L25.6 25.6" stroke="url(#mkw)" stroke-width="2.4" stroke-linecap="round"/>'
                '<path d="M12.6 14.2L14.6 12.4M16 17.6L18 15.8M19.4 21L21.4 19.2" stroke="url(#mkr)" stroke-width="2.2" stroke-linecap="round"/>'
                '<path d="M11 10.4L24.4 23.8" stroke="#fff8dc" stroke-width=".6" opacity=".8"/>'
                '<g transform="translate(8.4 8.4) rotate(-45)">' + facet_star(9, 4, "#fff6c9", "#e8a93a", "#6a3a08", 1) + '<path d="M-1.6-5.4L0-8.4L.6-4.6Z" fill="#fff"/></g>'
                '<circle cx="18" cy="5" r="1" fill="#ffb8e4"/><circle cx="4.4" cy="19" r=".9" fill="#8fe8ff"/><circle cx="21" cy="9" r=".6" fill="#fff"/>', CD)


def star_sprite(light, dark):
    return sprite('<g transform="translate(10 10.6)">' + facet_star(9.4, 4, light, dark, "#5e3a60", .6) + "</g>", "0 0 20 20")


PACK = {
    "css": "\n".join(CSS),
    "curs": {"ma-baguette": [CURSOR, 2, 2]},
    "trails": {"ma-eclats": {"sprites": [star_sprite("#ffe3f3", "#ff5fb5"), star_sprite("#fff6c9", "#e8a93a"), star_sprite("#e6fbff", "#4fb6e0"), star_sprite("#efe6ff", "#9b6bff")],
                             "size": [7, 13], "vx": [-.2, .2], "vy": [-.1, .3], "life": [500, 900], "seq": True}},
    "labels": {"frame": [["ma-ailes", "Ailes irisées et diadème"]], "pframe": [["ma-ruban", "Festons de satin"]],
               "effect": [["ma-etoile", "Étoile filante"]], "banner": [["ma-nuit", "Nuit du croissant doré"]],
               "name": [["ma-poussiere", "Poussière d'étoiles"]], "cur": [["ma-baguette", "Baguette étoilée"]], "trail": [["ma-eclats", "Rafale d'étoiles"]]},
    "packs": {"starlight-magic": ["Magie étoilée", "Ailes irisées, festons de satin, étoiles bijoux et étoile filante."]},
    "hero": {"magie": ["bn-ma-nuit", "Nouveau"]},
    "en": {"Ailes irisées et diadème": "Iridescent wings and tiara", "Festons de satin": "Satin swags", "Étoile filante": "Shooting star",
           "Nuit du croissant doré": "Golden crescent night", "Poussière d'étoiles": "Stardust", "Baguette étoilée": "Star wand", "Rafale d'étoiles": "Star burst",
           "Nouveau": "New", "Ailes irisées, festons de satin, étoiles bijoux et étoile filante.": "Iridescent wings, satin swags, jewel stars and a shooting star."},
}

if __name__ == "__main__":
    write("starlight-magic", PACK)
