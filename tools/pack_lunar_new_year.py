"""Pack « Nouvel An lunaire » v3 : lanternes de soie rouge qui luisent, branche de prunier en fleurs, nuages porte-bonheur dorés,
chapelet de pétards, lanternes célestes qui s'envolent, étang aux lotus sous la lune. Écrit packs/lunar-new-year.js. Créations originales.
Lancer : .venv/Scripts/python.exe tools/pack_lunar_new_year.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_d import (FX_STYLE, an, blur, dd, f1, lg, line, raw_svg, rg, spark, sv, twinkle, use, write)  # noqa: E402

RED, DRED, GOLD = "#e0242c", "#6e0b12", "#ffc94a"


def petal5(r):
    return "".join(f'<ellipse cx="0" cy="{f1(-r * .55)}" rx="{f1(r * .42)}" ry="{f1(r * .55)}" transform="rotate({a})"/>' for a in range(0, 360, 72))


DEFS = dd(
    lg("lr", "#ff8a5c", "#e8262c", "#a3101a", "#5e0910", x1=0, y1=0, x2=1, y2=0),
    rg("lgl", ("#ffd27a", .75), ("#ff6a3a", .25), ("#ff6a3a", 0)),
    rg("lin", ("#fff2b0", .9), ("#ffb347", .0), cx=.45, cy=.5, r=.5),
    lg("gd", "#fff4c2", "#ffd15a", "#d18a1c", "#7a4a0c"),
    lg("wood", "#5a3a2c", "#2e1a14"),
    lg("pk", "#ffffff", "#ffd6e2", "#f58cab"),
    lg("sky", "#06091f", "#14123d", "#3a1d4f", "#7a2c45"),
    lg("pond", "#141433", "#0a0b22"),
    lg("pv", "#2a1730", "#120a1a"),
    lg("sl", "#fff3c4", "#ffb44d", "#e0602a", x1=0, y1=0, x2=0, y2=1),
    lg("vei", ("#1a0510", .7), ("#1a0510", .25), ("#1a0510", 0), x1=1, y1=0, x2=.1, y2=.9),
    lg("cr", "#ff5a4a", "#c8141e", "#6e0b12", x1=0, y1=0, x2=1, y2=0),
    lg("rib", "#ffe28a", "#e8a42a", x1=0, y1=0, x2=1, y2=0),
    blur("b1", 1.2), blur("b3", 3), blur("b8", 8),
    # lanterne de soie : halo, côtes, chapeau et pied dorés, pompon
    '<g id="lan"><circle r="26" fill="url(#lgl)"/><path d="M0 -14C14 -14 17 -6 17 0S14 14 0 14S-17 6 -17 0S-14 -14 0 -14Z" fill="url(#lr)" stroke="' + DRED + '" stroke-width=".9"/>'
    '<path d="M0 -14C7 -12 8 -5 8 0S7 12 0 14M0 -14C-7 -12 -8 -5 -8 0S-7 12 0 14M0 -14V14" fill="none" stroke="#7a0e16" stroke-width=".7" opacity=".7"/>'
    '<ellipse cx="-3" cy="-2" rx="7" ry="9" fill="url(#lin)"/>'
    '<path d="M-11 -10C-10 -6 -10 4 -11 9" stroke="#ffb08a" stroke-width="1.1" fill="none" stroke-linecap="round" opacity=".7"/>'
    '<rect x="-8" y="-17.5" width="16" height="4.5" rx="1.2" fill="url(#gd)" stroke="#7a4a0c" stroke-width=".6"/>'
    '<rect x="-7" y="13" width="14" height="4" rx="1.2" fill="url(#gd)" stroke="#7a4a0c" stroke-width=".6"/>'
    '<path d="M0 17V21" stroke="#d18a1c" stroke-width="1.4"/><circle cy="21.5" r="1.8" fill="url(#gd)"/>'
    '<path d="M-2 23L-2.6 33M0 23V34M2 23L2.6 33" stroke="' + RED + '" stroke-width="1.1" stroke-linecap="round"/></g>',
    # fleur de prunier
    '<g id="pf"><g fill="url(#pk)" stroke="#c75a7c" stroke-width=".35">' + petal5(6) + '</g><circle r="1.6" fill="#ffd45e"/>'
    + "".join(f'<circle cx="{f1(2.6 * math.cos(math.radians(a)))}" cy="{f1(2.6 * math.sin(math.radians(a)))}" r=".45" fill="#c2410c"/>' for a in range(0, 360, 45)) + "</g>",
    '<g id="pb"><ellipse rx="2.2" ry="2.8" fill="#f7a1bb" stroke="#c75a7c" stroke-width=".35"/><path d="M0 2.6L0 4" stroke="#4a2a20" stroke-width=".8"/></g>',
    # nuage porte-bonheur : volutes dorées
    '<g id="xy"><path d="M-22 4C-30 4 -30 -8 -21 -8C-20 -16 -6 -17 -4 -9C0 -18 16 -16 16 -6C26 -8 28 6 18 6Z" fill="url(#gd)" stroke="#8a5410" stroke-width=".8"/>'
    '<path d="M-21 -2C-17 -6 -13 -2 -16 1M-4 -9C-2 -4 4 -4 5 -8M16 -6C13 -2 16 2 20 0" fill="none" stroke="#8a5410" stroke-width=".8" stroke-linecap="round"/>'
    '<path d="M-24 -1C-22 -5 -18 -6 -16 -5" stroke="#fffbe0" stroke-width="1" fill="none" stroke-linecap="round" opacity=".8"/></g>',
    # pétard
    '<g id="pt"><rect x="-2.6" y="-6" width="5.2" height="12" rx="1" fill="url(#cr)" stroke="' + DRED + '" stroke-width=".5"/>'
    '<rect x="-2.6" y="-1" width="5.2" height="2" fill="url(#gd)"/></g>',
    # lanterne céleste (papier)
    '<g id="sk"><circle r="20" fill="url(#lgl)"/><path d="M-8 -11H8L10 10H-10Z" fill="url(#sl)" stroke="#a8461a" stroke-width=".6"/>'
    '<path d="M-3 -11L-3.6 10M3 -11L3.6 10" stroke="#c8622a" stroke-width=".5" opacity=".7"/><ellipse cy="9" rx="4" ry="2" fill="#fff6c8"/></g>',
    # lotus
    '<g id="lo"><path d="M0 0C-4 -8 -2 -16 0 -20C2 -16 4 -8 0 0Z" fill="url(#pk)" stroke="#c75a7c" stroke-width=".5"/>'
    '<path d="M0 0C-8 -4 -12 -12 -11 -16C-6 -13 -2 -8 0 0ZM0 0C8 -4 12 -12 11 -16C6 -13 2 -8 0 0Z" fill="url(#pk)" stroke="#c75a7c" stroke-width=".5"/>'
    '<path d="M0 0C-12 0 -18 -6 -19 -9C-12 -8 -5 -5 0 0ZM0 0C12 0 18 -6 19 -9C12 -8 5 -5 0 0Z" fill="#f2a0b8" stroke="#c75a7c" stroke-width=".5"/></g>',
    '<g id="pad"><ellipse rx="22" ry="6" fill="#1f5a3a"/><path d="M0 0L18 -3" stroke="#0f3a24" stroke-width="1"/><ellipse rx="22" ry="6" fill="none" stroke="#3f8a5a" stroke-width=".6"/></g>',
    '<g id="koi"><path d="M0 0C6 -5 16 -5 22 0C16 5 6 5 0 0ZM22 0L30 -5L28 0L30 5Z" fill="#ff7a3a"/><path d="M6 -2C9 -4 13 -3 14 0C11 2 8 2 6 -2Z" fill="#fff" opacity=".8"/></g>',
)
STYLE = FX_STYLE + ("@keyframes swing{0%{transform:rotate(-5deg)}100%{transform:rotate(5deg)}}"
                    "@keyframes up{0%{transform:translateY(0) translateX(0);opacity:0}12%{opacity:1}80%{opacity:1}100%{transform:translateY(-230px) translateX(20px);opacity:0}}"
                    "@keyframes pop{0%{opacity:0;transform:scale(.2)}30%{opacity:1}100%{opacity:0;transform:scale(1.4)}}"
                    "@keyframes fall2{0%{transform:translateY(0) rotate(0);opacity:1}100%{transform:translateY(120px) rotate(260deg);opacity:0}}"
                    "@keyframes swim{0%{transform:translateX(0)}100%{transform:translateX(-90px)}}")


def S(inner, vb, extra=""):
    return sv(inner, vb, DEFS, STYLE, extra)


def hang(x, y, L, s, d, dim=False):
    g = (f'<g transform="translate({f1(x)} {f1(y)})"><g {an("swing", 2.8 + d % 1.3, -d, "0 0", "infinite alternate")}>'
         f'<path d="M0 0V{f1(L)}" stroke="#3a1a10" stroke-width=".8"/>' + use("lan", 0, L + 17 * s, s) + "</g></g>")
    return f'<g opacity=".6" filter="url(#b1)">{g}</g>' if dim else g


def branch(d, w=3.2):
    return (f'<path d="{d}" fill="none" stroke="url(#wood)" stroke-width="{w}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="#8a5a44" stroke-width="{f1(w * .25)}" stroke-linecap="round" opacity=".6" transform="translate(-.5 -.8)"/>')


def blooms(pts, sc=1):
    return "".join(use("pf" if k % 3 else "pb", x, y, s * sc, k * 37) for k, (x, y, s) in enumerate(pts))


# ── Avatar : branche de prunier qui passe au-dessus, deux lanternes qui pendent à droite, une à gauche plus petite
FRAME = (branch("M-18 30C0 6 22 -8 52 -10S96 2 118 18", 3.4) + branch("M70 -8C78 -18 88 -20 96 -16", 1.6)
         + blooms(((-8, 18, 1), (6, 4, .8), (24, -6, 1.1), (40, -12, .7), (62, -12, 1), (84, -14, .8), (100, 4, 1.1), (112, 14, .7), (94, -18, .6)))
         + hang(104, 8, 6, .62, 0) + hang(88, -6, 26, .48, 1.2) + hang(-6, 26, 4, .44, .6)
         + twinkle(52, -18, 2.6, "#ffe9a8", 2.4) + twinkle(118, 58, 2.2, "#ffe9a8", 2.8, 1))
FRAME_CSS = "-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px #ff6a3a77) drop-shadow(0 2px 2px #2a050888)"


# ── Cadre de profil : branche de prunier noueuse en haut, lanternes de tailles et profondeurs différentes, nuages dorés ; pétards à droite
def top_svg():
    g = '<path d="M0 0H560V30Q420 52 280 36T0 34Z" fill="#2a0508" opacity=".55" filter="url(#b3)"/>'
    g += hang(250, 0, 30, .9, 2.1, True) + hang(420, 0, 44, .8, .7, True) + hang(70, 0, 50, .7, 1.4, True)
    g += f'<g {an("drift", 10, 0, None, "infinite alternate")}>' + use("xy", 330, 18, 1.6) + use("xy", 40, 12, 1.2, 0, -1.2) + "</g>"
    g += branch("M-10 14C60 34 120 8 190 20S300 44 360 22S470 6 570 30", 5) + branch("M120 14C140 -2 160 -4 176 4", 2.2) + branch("M300 34C320 52 340 56 352 50", 2.2)
    g += branch("M440 14C452 0 470 -2 486 2", 2) + branch("M30 26C40 44 56 50 70 48", 2)
    g += blooms(((8, 18, 1.2), (34, 28, 1), (58, 24, 1.4), (70, 48, .9), (96, 22, 1.1), (130, 10, 1), (152, 0, .8), (176, 6, 1.3), (204, 22, 1), (232, 30, 1.2),
                 (268, 36, .9), (300, 36, 1.3), (326, 50, 1), (350, 48, .8), (370, 22, 1.2), (400, 14, 1), (432, 12, 1.3), (462, 0, .9), (486, 4, 1.1),
                 (510, 14, 1), (540, 24, 1.3), (556, 30, .8), (112, 30, .7), (390, 26, .7), (250, 34, .7)))
    g += hang(150, 10, 18, 1.15, .2) + hang(214, 24, 34, .75, 1.6) + hang(352, 40, 10, 1.3, .9) + hang(480, 8, 30, 1, 1.1) + hang(530, 24, 8, .7, 2.3) + hang(96, 22, 8, .8, 0)
    g += f'<g {an("drift", 8, -3, None, "infinite alternate")}>' + use("xy", 500, 52, .9) + use("xy", 190, 58, .7, 0, -.7) + "</g>"
    g += "".join(twinkle(x, y, s, "#ffe9a8", 2.2 + i % 3 * .5, i * .4) for i, (x, y, s) in enumerate(((60, 74, 2.6), (280, 80, 2.2), (404, 72, 3), (556, 78, 2.2), (186, 90, 2))))
    return g


def side_svg():
    """Chapelet de pétards qui pend en s'amenuisant, irrégulier, avec un nœud rouge en haut."""
    g = line("M20 0C18 30 24 60 20 96S22 140 21 170", "#7a0e16", 1)
    for k in range(13):
        t = k / 12
        y = 10 + k * 12
        x = 20 + 2.5 * math.sin(k * 1.3) * (1 - t * .5)
        g += use("pt", x - 4, y, 1 - t * .55, 70) + use("pt", x + 4, y + 5, 1 - t * .55, -70)
    g += '<path d="M14 2C8 -4 6 8 14 6M26 2C32 -4 34 8 26 6" fill="none" stroke="' + RED + '" stroke-width="2"/><circle cx="20" cy="4" r="3" fill="url(#gd)"/>'
    return f'<g {an("swing", 3.6, 0, "20px 0px", "infinite alternate")}>{g}</g>'


def bottom_svg():
    g = use("pad", 40, 54, 1.2) + use("lo", 50, 52, 1.2) + use("lo", 24, 54, .7) + spark(78, 22, 3, "#ffe9a8")
    g += f'<g {an("bob", 4)}>' + use("xy", 70, 40, .7) + "</g>"
    return g


# ── Effet de profil : la nuit rougit en haut à droite, des lanternes célestes montent par vagues, pétards qui éclatent
#    en confettis rouges et or, puis il ne reste qu'une lanterne lointaine
def scene():
    g = '<g style="animation:gone 4.6s ease-in forwards">'
    g += '<rect width="300" height="300" fill="url(#vei)" style="animation:inn 1s ease-out both"/>'
    for i, (x, s, dl, dur) in enumerate(((150, .9, .2, 3.6), (196, 1.3, .5, 3.2), (240, 1, .9, 3.4), (276, .7, .4, 3.8), (220, .6, 1.3, 3.5), (170, .55, 1.6, 3.6), (262, 1.15, 1.8, 3.1), (120, .5, 2, 3.4))):
        g += f'<g transform="translate({x} 240)"><g style="opacity:0;animation:up {dur}s cubic-bezier(.3,.1,.5,1) {f1(dl)}s both">' + use("sk", 0, 0, s) + "</g></g>"
    for k, (x, y, dl) in enumerate(((200, 60, 1.1), (262, 110, 1.6), (160, 40, 2.1), (240, 30, 2.6), (280, 70, 3))):
        g += (f'<g transform="translate({x} {y})"><g style="opacity:0;animation:pop .9s ease-out {f1(dl)}s both">'
              + "".join(spark(14 * math.cos(math.radians(a)), 14 * math.sin(math.radians(a)), 3.4 if a % 60 else 4.4, GOLD if a % 60 else "#ff5a4a", a) for a in range(0, 360, 30))
              + '<circle r="6" fill="#fff6d0" opacity=".8"/></g></g>')
        g += "".join(f'<g transform="translate({f1(x + 10 * math.cos(j * 1.7))} {y})"><g style="opacity:0;animation:fall2 1.6s ease-in {f1(dl + .3 + j * .08)}s both">'
                     f'<rect x="-1.6" y="-2.4" width="3.2" height="4.8" fill="{RED if j % 2 else GOLD}" transform="rotate({j * 40})"/></g></g>' for j in range(6))
    g += "</g>"
    g += ('<g style="opacity:0;animation:calm 5s ease-out forwards"><g opacity=".3">' + f'<g {an("bob", 5)}>' + use("sk", 272, 34, .6) + "</g>"
          + twinkle(246, 22, 2.2, "#ffe9a8", 3) + "</g></g>")
    return g


# ── Bandeau : étang aux lotus la nuit, pont en arc bordé de lanternes au centre, reflet tremblant, carpes, pavillons lointains
def banner():
    g = '<rect width="800" height="240" fill="url(#sky)"/>'
    g += "".join(twinkle(x, y, s, "#fff", 2.4 + i % 4 * .5, i * .37) for i, (x, y, s) in enumerate(((40, 26, 2), (130, 50, 1.4), (220, 20, 1.8), (560, 30, 1.6), (650, 54, 1.4), (760, 24, 2), (480, 18, 1.4))))
    g += '<circle cx="610" cy="56" r="60" fill="url(#lgl)" opacity=".5" filter="url(#b8)"/><circle cx="610" cy="56" r="24" fill="#fff4d0"/><circle cx="604" cy="50" r="24" fill="#ffe7a6" opacity=".4"/>'
    # pavillons lointains
    g += '<g fill="url(#pv)" opacity=".85" filter="url(#b1)"><path d="M60 150L80 128L70 128L96 112L122 128L112 128L132 150Z"/><rect x="74" y="150" width="44" height="14"/>'
    g += '<path d="M660 154L676 136L668 136L690 122L712 136L704 136L720 154Z"/><rect x="670" y="154" width="40" height="12"/></g>'
    g += '<path d="M0 166C120 150 200 160 300 156S520 150 800 162V240H0Z" fill="#1a1238"/>'
    g += '<rect y="168" width="800" height="72" fill="url(#pond)"/>'
    # pont en arc et son reflet
    br = '<path d="M250 168C300 92 500 92 550 168H530C490 116 310 116 270 168Z" fill="#7a1a20" stroke="#3a0a10" stroke-width="1.2"/><path d="M262 154C320 90 480 90 538 154" fill="none" stroke="url(#gd)" stroke-width="2.6"/>'
    br += "".join(f'<path d="M{f1(x)} {f1(y)}V{f1(y - 10)}" stroke="#3a0a10" stroke-width="1.6"/>' for x, y in ((290 + i * 44, 168 - 95 * math.sin(math.pi * (i * 44 + 40) / 300) * .62) for i in range(6)))
    g += br + f'<g transform="translate(0 336) scale(1 -1)" opacity=".28" filter="url(#b1)">{br}</g>'
    for i in range(6):
        x = 290 + i * 44
        y = 168 - 95 * math.sin(math.pi * (i * 44 + 40) / 300) * .62 - 10
        g += hang(x, y, 4, .55 if i % 2 else .65, i * .5)
        g += f'<ellipse cx="{x}" cy="{f1(336 - y - 8)}" rx="6" ry="2" fill="#ff8a4a" opacity=".5" {an("glow", 2 + i % 3 * .4, -i * .3)}/>'
    g += '<path d="M330 200H470M350 212H450M372 224H428" stroke="#ffd27a" stroke-width="1.6" stroke-linecap="round" opacity=".35" ' + an("glow", 3) + "/>"
    g += f'<g {an("swim", 14, 0, None, "infinite alternate")} opacity=".7">' + use("koi", 560, 214, 1) + use("koi", 600, 226, .7) + "</g>"
    g += f'<g {an("swim", 18, -6, None, "infinite alternate")} opacity=".6">' + use("koi", 220, 222, .8, 0, -.8) + "</g>"
    g += "".join(use("pad", x, y, s) for x, y, s in ((60, 200, 1.2), (130, 222, .9), (210, 196, .8), (600, 196, 1), (700, 220, 1.3), (760, 196, .8)))
    g += use("lo", 66, 198, 1.3) + use("lo", 700, 218, 1.5) + use("lo", 132, 220, .8) + use("lo", 764, 194, .8)
    g += f'<g {an("drift", 9, 0, None, "infinite alternate")}>' + use("sk", 160, 70, .8) + use("sk", 470, 40, .55) + use("sk", 720, 100, .7) + "</g>"
    return g


def cursor():
    """Lanterne rouge suspendue (dégradés 3 tons, reflets), hotspot en haut du fil."""
    return '<defs><radialGradient id="nlr" cx="0.38" cy="0.38" r="0.7"><stop offset="0" stop-color="#ffb07a"/><stop offset="0.45" stop-color="#ec2a2a"/><stop offset="1" stop-color="#6e0a12"/></radialGradient><linearGradient id="nlg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff2b0"/><stop offset="0.45" stop-color="#ffc93a"/><stop offset="1" stop-color="#9a5a06"/></linearGradient></defs><path d="M14 .6V4.4" stroke="#3a1a10" stroke-width="1.2" stroke-linecap="round"/><ellipse cx="14.6" cy="14.9" rx="9.2" ry="8" fill="#000" opacity=".3" stroke="none"/><ellipse cx="14" cy="14" rx="9.2" ry="8" fill="url(#nlr)" stroke="#4a0a0e" stroke-width=".9"/><path d="M14 6V22M10 6.6C7.6 9.6 7.6 18.4 10 21.4M18 6.6C20.4 9.6 20.4 18.4 18 21.4M6.4 9.4C5 12 5 16 6.4 18.6M21.6 9.4C23 12 23 16 21.6 18.6" fill="none" stroke="#7a0a12" stroke-opacity=".6" stroke-width=".6"/><ellipse cx="11.4" cy="11.4" rx="2.6" ry="3.4" fill="#ffe0a0" opacity=".35" stroke="none"/><path d="M6.6 11.6C7.4 9.4 9 8 10.6 7.4" fill="none" stroke="#fff" stroke-opacity="0.85" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round"/><g stroke="#6a3a04" stroke-width=".6"><rect x="9.6" y="4" width="8.8" height="2.8" rx="1" fill="url(#nlg)"/><rect x="10.2" y="21.2" width="7.6" height="2.6" rx="1" fill="url(#nlg)"/></g><path d="M12.4 24V27.4M14 24V27.8M15.6 24V27.4" stroke="#ffc93a" stroke-width=".9" stroke-linecap="round"/><path d="M10.6 4.8H17.4M11.2 22H16.8" stroke="#fff8d0" stroke-opacity=".8" stroke-width=".5"/>'


def sprite(kind):
    if kind == 0:     # enveloppe / papier rouge qui virevolte
        inner = '<rect x="-6" y="-8" width="12" height="16" rx="1.4" fill="url(#cr)" stroke="#6e0b12" stroke-width=".6"/><path d="M-6 -4L0 0L6 -4" fill="none" stroke="#ffc94a" stroke-width="1"/><circle r="1.8" fill="#ffc94a"/>'
    elif kind == 1:   # pièce d'or trouée
        inner = '<circle r="7" fill="url(#gd)" stroke="#7a4a0c" stroke-width=".7"/><rect x="-2" y="-2" width="4" height="4" fill="#6e0b12"/><path d="M-4 -4A6 6 0 0 1 3 -5" stroke="#fffbe0" fill="none" stroke-width="1"/>'
    else:             # fleur de prunier
        inner = '<g transform="scale(1.2)">' + DEFS["pf"].replace('<g id="pf">', "<g>") + "</g>"
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -10 20 20">' + raw_svg(inner, "", DEFS) + "</svg>"


# ── v4 : effet « Mille vœux » : une guirlande de lanternes éteintes descend, on les allume une à une (la soie s'éclaire, le pompon
#    frémit), puis elles se détachent et montent dans la nuit en se balançant, des pétales de prunier tombent ; il reste une lanterne lointaine.
from v4kit_c import BAN_H, P as cP, L as cL, bez, blob, fade, noise, once, pcard_css, pfx_css, sv as csv, taper  # noqa: E402

FX_DEFS = dict(DEFS, **dd(
    rg("xvl", ("#1a0408", .78), ("#1a0408", .5), ("#1a0408", 0), cx=.75, cy=.3, r=.75),
    rg("xfl", ("#fff6d0", .95), ("#ffb347", .45), ("#ffb347", 0)),
    '<g id="xun"><path d="M0 -14C14 -14 17 -6 17 0S14 14 0 14S-17 6 -17 0S-14 -14 0 -14Z" fill="#4a0a10" stroke="#24050a" stroke-width=".9"/>'
    '<path d="M0 -14C7 -12 8 -5 8 0S7 12 0 14M0 -14C-7 -12 -8 -5 -8 0S-7 12 0 14" fill="none" stroke="#24050a" stroke-width=".7"/>'
    '<rect x="-8" y="-17.5" width="16" height="4.5" rx="1.2" fill="#6a4a1c"/><rect x="-7" y="13" width="14" height="4" rx="1.2" fill="#6a4a1c"/>'
    '<path d="M-2 18L-2.6 30M0 18V31M2 18L2.6 30" stroke="#5a1016" stroke-width="1.1"/></g>',
))
EFX = ("@keyframes veil{0%{opacity:0}15%{opacity:1}80%{opacity:1}100%{opacity:0}}"
       "@keyframes down{0%{transform:translateY(-70px);opacity:0}30%{opacity:1}100%{transform:none;opacity:1}}"
       "@keyframes lit{0%{opacity:0}30%{opacity:1}45%{opacity:.75}100%{opacity:1}}"
       "@keyframes flare{0%{transform:scale(.2);opacity:0}30%{opacity:1}100%{transform:scale(1.6);opacity:0}}"
       "@keyframes sway{0%{transform:rotate(-6deg)}100%{transform:rotate(6deg)}}"
       "@keyframes rope{0%,100%{opacity:1}}@keyframes ropeoff{to{opacity:0}}"
       "@keyframes rise{0%{transform:none;opacity:1}100%{transform:translate(var(--x),-230px) scale(.45);opacity:0}}"
       "@keyframes pet{0%{transform:translate(0,0) rotate(0);opacity:0}10%{opacity:1}100%{transform:translate(var(--x),190px) rotate(320deg);opacity:0}}"
       "@keyframes last{from{opacity:0}to{opacity:.3}}"
       "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}"
       "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
LANS = [(132, 70, .95), (168, 84, 1.1), (206, 92, 1.25), (244, 86, 1.1), (280, 70, .95)]
rope = "M110 52Q200 108 300 52"
fx = (f'<rect width="300" height="300" fill="url(#xvl)" {once("veil", 5, 0, "linear")}/>'
      + f'<g {once("down", .9, .1, "cubic-bezier(.2,.8,.3,1)")}>'
      + f'<g {once("ropeoff", .5, 2.6, "linear")}><path d="{rope}" fill="none" stroke="#3a1a10" stroke-width="1.4"/><path d="{rope}" fill="none" stroke="#e8a42a" stroke-width=".5" stroke-dasharray="2 4"/></g>')
for k, (x, y, s) in enumerate(LANS):
    t_l, t_r = 1.0 + k * .3, 2.55 + k * .16
    dx = (-20, 10, -6, 18, 30)[k]
    fx += (f'<g transform="translate({x} {y})"><g style="--x:{dx}px;animation:rise {2.1 + k * .1:.1f}s cubic-bezier(.4,0,.6,1) {t_r:.2f}s both">'
           f'<g style="transform-origin:0 -16px;animation:sway {2 + k * .3:.1f}s ease-in-out {-k * .5:.1f}s infinite alternate">'
           f'<path d="M0 -26V-14" stroke="#3a1a10" stroke-width=".8"/>'
           + use("xun", 0, 0, s)
           + f'<g {once("lit", .5, t_l, "ease-out")}>' + use("lan", 0, 0, s) + f'<circle r="{30 * s:.0f}" fill="url(#lgl)"/></g>'
           + f'<circle r="{22 * s:.0f}" fill="url(#xfl)" {once("flare", .7, t_l, "ease-out", box=True)}/>'
           + "</g></g></g>")
fx += "</g>"
r = __import__("random").Random(9)
fx += "".join(f'<g transform="translate({r.uniform(110, 300):.0f} {r.uniform(20, 90):.0f})"><g style="--x:{r.uniform(-60, 10):.0f}px;animation:pet {r.uniform(2.4, 3.4):.1f}s linear {r.uniform(1.4, 3):.2f}s both">'
              + use("pf", 0, 0, r.uniform(.7, 1.1)) + "</g></g>" for _ in range(12))
fx += f'<g {once("last", 1, 4.7)}><g transform="translate(266 40)"><g style="animation:bob 5s ease-in-out infinite">' + use("sk", 0, 0, .7) + "</g></g></g>"
FX_SV = csv(fx, "0 0 300 300", FX_DEFS, EFX, "preserveAspectRatio='xMidYMid slice'", prec=0)

# ── v4 : carte de profil « Porte de lune » : mur blanchi d'un jardin la nuit, toit de tuiles, porte ronde ouverte sur des bambous et
#    une lanterne de pierre, pleine lune, étang aux carpes et lotus avec le reflet de la lune ; en bas, brocart de soie pourpre
#    tissé de nuages d'or, lingot et enveloppe rouge en bas à droite.
PC_DEFS = dd(
    lg("psk", "#050d18", "#0b1d2c", "#16323f", "#2a4a52"),
    rg("pmh", ("#fff4d0", .6), ("#ffe7a6", .15), ("#ffe7a6", 0)),
    lg("pwl", "#9aa3a8", "#7d878d", "#596369"),
    lg("pwt", "#26282c", "#111214"),
    lg("pgd", "#0a1a1a", "#122a26"),
    lg("ppo", "#0c1d24", "#06121a"),
    lg("prf", ("#ffe7a6", .7), ("#ffd27a", 0), x1=0, y1=0, x2=0, y2=1),
    noise("pwn", .05, .2, 3, 3, (.25, .22, .2), (-.3, .45)),
    fade("pfd", .66, .98),
)
WALL = ("M0 128H440V200H0ZM296 200V168A46 46 0 0 0 204 168V200Z")
bamboo = "".join(cP(f"M{x} 200L{x + 1} 120L{x + 4} 120L{x + 4} 200Z", "#1d3b30") + "".join(cL(f"M{x} {y}h4", "#0c1f18", 1) for y in range(132, 200, 14))
                 for x in (126, 140, 170))
leaves = "".join(cP(f"M{x} {y}q10-6 20-2q-10 6-20 2Z", "#24503f") for x, y in ((128, 140), (142, 128), (170, 146), (156, 132), (118, 160)))
STONE_L = ('<g transform="translate(160 196)"><path d="M-6 0H6L4-10H-4Z" fill="#4a4e4c"/><rect x="-7" y="-20" width="14" height="10" fill="#3a3e3c"/>'
           '<rect x="-4" y="-18" width="8" height="6" fill="#ffd27a"/><path d="M-12-20L0-28L12-20Z" fill="#2a2e2c"/><circle cy="-15" r="14" fill="url(#lgl)" opacity=".6"/></g>')
tiles = "".join(f'<path d="M{x} 116q5-4 10 0v12h-10Z" fill="url(#pwt)" stroke="#000" stroke-width=".4"/>' for x in range(-6, 446, 10))
PC_TOP = ('<rect width="440" height="240" fill="url(#psk)"/>'
          + "".join(f'<circle cx="{x}" cy="{y}" r="{s}" fill="#fff" opacity=".7"/>' for x, y, s in ((40, 24, .9), (110, 50, .6), (200, 18, .8), (260, 60, .6), (420, 30, .8), (380, 80, .6)))
          + '<circle cx="370" cy="56" r="80" fill="url(#pmh)"/><circle cx="370" cy="56" r="26" fill="#fff4d6"/><circle cx="362" cy="50" r="5" fill="#f1e2b8"/><circle cx="378" cy="64" r="3.4" fill="#f1e2b8"/>'
          + '<path d="M204 200V168A46 46 0 0 1 296 168V200Z" fill="url(#pgd)"/>' + f'<g transform="translate(100 0)">{bamboo}{leaves}{STONE_L}</g>'
          + f'<path d="{WALL}" fill="url(#pwl)" fill-rule="evenodd"/><path d="{WALL}" filter="url(#pwn)" fill-rule="evenodd"/>'
          + '<path d="M296 200V168A46 46 0 0 0 204 168V200" fill="none" stroke="#3c4448" stroke-width="5"/><path d="M290 200V168A40 40 0 0 0 210 168V200" fill="none" stroke="#e6e2d8" stroke-width="1.2" opacity=".7"/>'
          + '<rect y="124" width="440" height="6" fill="#3a3c40"/>' + tiles + '<path d="M-6 114H446" stroke="#3a3c40" stroke-width="4"/><path d="M-6 112Q-2 104 6 106M446 112Q442 104 434 106" stroke="#3a3c40" stroke-width="4" fill="none"/>'
          + "".join(f'<g transform="translate({x} 130)"><path d="M0 0V{l}" stroke="#2a1a10" stroke-width=".8"/>' + use("lan", 0, l + 17 * s, s) + "</g>" for x, l, s in ((196, 4, .62), (360, 6, .62)))
          + '<rect y="200" width="440" height="40" fill="url(#ppo)"/>'
          + '<path d="M340 204h60M348 212h44M356 220h28M362 228h16" stroke="#ffe7a6" stroke-width="2" stroke-linecap="round" opacity=".55"/>'
          + "".join(f'<ellipse cx="{x}" cy="{y + 30}" rx="5" ry="1.6" fill="#ff8a4a" opacity=".4"/>' for x, y in ((196, 180), (360, 182)))
          + use("koi", 200, 222, .9) + use("koi", 120, 230, .7, 0, -.7)
          + "".join(use("pad", x, y, s) for x, y, s in ((40, 214, 1.1), (90, 230, .8), (250, 228, .9), (420, 216, 1.1)))
          + use("lo", 44, 212, 1.2) + use("lo", 420, 214, 1)
          + branch("M-10 20C30 30 60 50 100 54S150 70 176 90", 4) + branch("M60 46C70 30 84 24 96 22", 2)
          + blooms(((20, 26, 1.1), (44, 34, 1.3), (70, 44, 1), (96, 22, 1.1), (100, 56, 1.2), (130, 64, .9), (150, 74, 1.1), (172, 88, .8), (84, 30, .7), (58, 54, .8)), 1.1))
PC_TOP_SV = csv(f'<g mask="url(#pfd)">{PC_TOP}</g>', "0 0 440 240", dict(DEFS, **PC_DEFS), "", "preserveAspectRatio='xMidYMax slice'", prec=0)
CLOUD_T = "".join(use("xy", x + (40 if (y // 70) % 2 else 0), y, .9) for y in range(170, 440, 70) for x in range(-20, 420, 80))
MAT_DEFS = dict(DEFS, **dd(noise("psn", .9, .04, 2, 8, (1, .7, .6), (-.2, .12)), rg("pmv", ("#000", 0), ("#000", .3), ("#000", .75))))
PC_MAT = ('<rect width="400" height="420" fill="#2a070c"/>' + f'<g opacity=".2">{CLOUD_T}</g>'
          + '<rect width="400" height="420" filter="url(#psn)"/><rect width="400" height="420" fill="url(#pmv)"/>')
PC_MAT_SV = csv(PC_MAT, "0 0 400 420", MAT_DEFS, "", "preserveAspectRatio='xMidYMid slice'", prec=0)
INGOT = ('<ellipse cx="50" cy="70" rx="40" ry="6" fill="#000" opacity=".4"/>'
         '<g transform="translate(64 30) rotate(12)"><rect x="-14" y="-20" width="28" height="40" rx="2" fill="url(#cr)" stroke="#6e0b12" stroke-width=".8"/>'
         '<path d="M-14-12L0-4L14-12" fill="none" stroke="#ffc94a" stroke-width="1.2"/><circle cy="-4" r="4" fill="url(#gd)" stroke="#7a4a0c" stroke-width=".6"/>'
         '<path d="M-10 4h20M-10 9h20M-10 14h14" stroke="#ff7a6a" stroke-width=".6" opacity=".6"/></g>'
         '<path d="M14 62C10 48 22 44 28 52C30 40 70 40 72 52C78 44 90 48 86 62C70 72 30 72 14 62Z" fill="url(#gd)" stroke="#7a4a0c" stroke-width="1"/>'
         '<ellipse cx="50" cy="50" rx="16" ry="8" fill="url(#gd)" stroke="#7a4a0c" stroke-width=".8"/><path d="M38 46Q44 42 52 43" stroke="#fffbe0" stroke-width="1.4" fill="none"/>'
         '<path d="M20 60Q50 70 80 60" stroke="#fffbe0" stroke-width=".8" fill="none" opacity=".6"/>'
         '<g transform="translate(20 34)"><circle r="8" fill="url(#gd)" stroke="#7a4a0c" stroke-width=".7"/><rect x="-2.4" y="-2.4" width="4.8" height="4.8" fill="#2a070c"/></g>'
         + use("pf", 88, 30, 1.2) + use("pb", 80, 20, 1))
PC_CORNER = csv(INGOT, "4 6 96 72", DEFS)
SHIM = csv('<path d="M10 6h50M20 14h30M60 4h30M74 12h20" stroke="#ffe7a6" stroke-width="2" stroke-linecap="round"/>', "0 0 100 18", {})
PC_CSS = pcard_css("nl-etang", PC_TOP_SV, PC_MAT_SV, "#2a070c", PC_CORNER, "right 12px bottom 52px/92px auto", SHIM,
                   "@keyframes nl-shim{0%,100%{transform:translateX(-6px) scaleX(.85);opacity:.15}50%{transform:translateX(6px) scaleX(1.1);opacity:.7}}",
                   f"top:calc(.86 * {BAN_H});left:auto;right:12%;width:22%;height:16px;bottom:auto;", "nl-shim 4s ease-in-out infinite")

SL = "preserveAspectRatio='xMidYMin slice'"
CSS = [PC_CSS,
    f'.av.fr-nl-lanterne::before{{inset:-20%;border-radius:0;border:0;background:{S(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;{FRAME_CSS}}}.fr-nl-lanterne::after{{content:none}}',
    '.pfr.pf-nl-fete{background:none;box-shadow:inset 0 0 0 1px #ffc94a33,inset 0 0 30px #e0242c1c}'
    f'.pfr.pf-nl-fete::before{{background:{S(top_svg(), "0 0 560 120", SL)} top center/100% 88px no-repeat;filter:drop-shadow(0 3px 3px #2a0508aa)}}'
    f'.pfr.pf-nl-fete::after{{background:{S(side_svg(), "0 -4 40 180")} top 64px right 0/30px 136px no-repeat,{S(bottom_svg(), "0 0 100 70")} bottom 2px right 4px/96px 67px no-repeat;'
    'filter:drop-shadow(0 2px 2px #2a0508aa)}',
    pfx_css("nl-veillee", FX_SV),
    f'.banner.bn-nl-etang{{background:{S(banner(), "0 0 800 240", "preserveAspectRatio=\'xMidYMid slice\'")} center/cover no-repeat}}',
    f'.nf-nl-or{{color:#ffe08a;text-shadow:0 1px 0 #8a4a0c,0 0 8px #ff8a3a,0 0 18px #e0242c99;animation:nl-glow 3s ease-in-out infinite}}'
    '@keyframes nl-glow{0%,100%{opacity:1}50%{opacity:.85}}@media (prefers-reduced-motion:reduce){.nf-nl-or{animation:none}}',
]
PACK = {
    "css": "\n".join(CSS),
    "curs": {"nl-lanterne": [cursor(), 14, 1]},
    "trails": {"nl-etincelles": {"sprites": [sprite(0), sprite(1), sprite(2)], "size": [9, 15], "vx": [-.3, .3], "vy": [.05, .35], "life": [600, 1100],
                                 "blend": "source-over", "shrink": .15, "alpha": .95}},
    "labels": {"frame": [["nl-lanterne", "Lanternes et prunier"]], "pframe": [["nl-fete", "Branche aux lanternes"]],
               "effect": [["nl-veillee", "Mille vœux"]], "banner": [["nl-etang", "Pont aux lanternes"]], "pcard": [["nl-etang", "Porte de lune"]],
               "name": [["nl-or", "Or du Nouvel An"]], "cur": [["nl-lanterne", "Lanterne de soie"]], "trail": [["nl-etincelles", "Enveloppes et pièces d'or"]]},
    "packs": {"lunar-new-year": ["Nouvel An lunaire", "Lanternes de soie, prunier en fleurs, pétards et lanternes célestes."]},
    "hero": {"lunaire": ["bn-nl-etang", "Nouveau"]},
    "en": {"Lanternes et prunier": "Lanterns and plum blossom", "Branche aux lanternes": "Lantern branch", "Mille vœux": "A thousand wishes", "Porte de lune": "Moon gate",
           "Pont aux lanternes": "Lantern bridge", "Or du Nouvel An": "New Year gold", "Lanterne de soie": "Silk lantern",
           "Enveloppes et pièces d'or": "Red envelopes and gold coins", "Nouvel An lunaire": "Lunar New Year", "Nouveau": "New",
           "Lanternes de soie, prunier en fleurs, pétards et lanternes célestes.": "Silk lanterns, plum blossom, firecrackers and sky lanterns."},
}

if __name__ == "__main__":
    write(PACK, "lunar-new-year")
