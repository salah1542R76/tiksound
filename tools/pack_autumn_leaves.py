"""Pack « Feuillage d'automne » (collection automne) : feuilles d'érable et de chêne, glands, renard, lumière dorée. Écrit packs/autumn-leaves.js.

Créations originales. Lancer : .venv/Scripts/python.exe tools/pack_autumn_leaves.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, star, svg  # noqa: E402

ORANGE, RUST, GOLD, BROWN, CREAM = "#e8731a", "#b8321e", "#f2b134", "#5a2a10", "#fff1d6"
DARK = "#4a1f0c"

# Formes réutilisées par <use> pour garder les fichiers petits
LEAF_DEFS = ('<defs>'
             '<path id="mp" d="M0-13L2.4-7.2 6.4-9.4 5.4-3.4 11.5-4 8 .8 11 3.6 4.8 4.6 4.6 7.4 .6 6 .6 13-.6 13-.6 6-4.6 7.4-4.8 4.6-11 3.6-8 .8-11.5-4-5.4-3.4-6.4-9.4-2.4-7.2Z" stroke-width="1" stroke-linejoin="round"/>'
             '<path id="mv" d="M0 12V-8M0 5L-8 1M0 5L8 1M0 -1L-6-5M0-1L6-5" fill="none" stroke="#3a1608" stroke-width=".8" opacity=".45" stroke-linecap="round"/>'
             '<path id="op" d="M0 12C-2 8-7 8-6 4-10 3-9-1-6-2-9-5-6-8-3-7-4-11 0-13 0-13S4-11 3-7C6-8 9-5 6-2 9-1 10 3 6 4 7 8 2 8 0 12Z" stroke-width="1" stroke-linejoin="round"/>'
             '<path id="ov" d="M0 13V-10M0 6L-5 3M0 6L5 3M0 0L-6-3M0 0L6-3" fill="none" stroke="#3a1608" stroke-width=".8" opacity=".45" stroke-linecap="round"/>'
             '<linearGradient id="gl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe9a8"/><stop offset=".5" stop-color="#f2b134"/><stop offset="1" stop-color="#e8731a"/></linearGradient>'
             '</defs>')


def leaf(x, y, s, rot, fill, kind="m", stroke="#7a2a0e", extra=""):
    """Feuille d'érable (m) ou de chêne (o) avec nervures ; `extra` = attribut style d'animation."""
    p, v = ("mp", "mv") if kind == "m" else ("op", "ov")
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><g {extra}><use href="#{p}" fill="{fill}" stroke="{stroke}"/>'
            f'<use href="#{v}"/></g></g>')


def acorn(x, y, s, rot=0):
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><path d="M-6 0Q-6 11 0 14Q6 11 6 0Z" fill="#d79a45" stroke="#7a4a1a" stroke-width="1"/>'
            '<path d="M-3 3Q-3 8 -1 10" fill="none" stroke="#fff0c0" stroke-width="1.2" opacity=".7" stroke-linecap="round"/>'
            f'<path d="M-7.5 1Q-7.5-8 0-8Q7.5-8 7.5 1Z" fill="{BROWN}" stroke="#2c1307" stroke-width="1"/>'
            '<path d="M-5-2L-2-6M-1-2L2-7M3-2L6-5" stroke="#8a5530" stroke-width=".8" fill="none"/><path d="M0-8V-12" stroke="#2c1307" stroke-width="1.6" stroke-linecap="round"/></g>')


def faller(inner, x, dur, delay, h=130, y=0):
    return f'<g transform="translate({x} {y})"><g style="--h:{h}px;animation:fall {dur}s linear {-delay}s infinite">{inner}</g></g>'


# ── Décoration d'avatar : chapeau renard, feuilles et glands en bas, branche à droite
FOX = (f'<g {A("twitch", 5, "28px 10px", 0, timing="ease")}><path d="M8 10L18-19L44-8Z" fill="{ORANGE}" stroke="{DARK}" stroke-width="2.4" stroke-linejoin="round"/>'
       f'<path d="M16 3L20-11L35-5Z" fill="#7a2f12"/><path d="M18-19L27-12 14-6Z" fill="#2a1408"/></g>'
       f'<g {A("twitch", 5, "72px 10px", 2.4, timing="ease")}><path d="M92 10L82-19L56-8Z" fill="{ORANGE}" stroke="{DARK}" stroke-width="2.4" stroke-linejoin="round"/>'
       f'<path d="M84 3L80-11L65-5Z" fill="#7a2f12"/><path d="M82-19L73-12 86-6Z" fill="#2a1408"/></g>'
       f'<path d="M8 36Q2-12 50-13Q98-12 92 36Q86 14 68 12Q50 7 32 12Q14 14 8 36Z" fill="{ORANGE}" stroke="{DARK}" stroke-width="2.4" stroke-linejoin="round"/>'
       f'<path d="M8 36Q14 22 28 19Q22 28 25 40Z" fill="{CREAM}" stroke="{DARK}" stroke-width="1.6" stroke-linejoin="round"/>'
       f'<path d="M92 36Q86 22 72 19Q78 28 75 40Z" fill="{CREAM}" stroke="{DARK}" stroke-width="1.6" stroke-linejoin="round"/>'
       '<path d="M20-6Q36-15 52-13" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".4"/>'
       f'<path d="M39 10Q50 5 61 10Q57 20 50 24Q43 20 39 10Z" fill="{CREAM}" stroke="{DARK}" stroke-width="1.6" stroke-linejoin="round"/>'
       '<path d="M45.5 14Q50 11.5 54.5 14Q52.5 19 50 20Q47.5 19 45.5 14Z" fill="#2a1408"/>'
       f'<path d="M26 3Q31-3 36 3M64 3Q69-3 74 3" fill="none" stroke="{DARK}" stroke-width="2.4" stroke-linecap="round"/>'
       f'<path d="M27-9Q33-12 38-10M62-10Q67-12 73-9" fill="none" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round" opacity=".8"/>')
FRAME = (LEAF_DEFS
         + f'<circle cx="50" cy="50" r="56" fill="none" stroke="{GOLD}" stroke-width="1.4" stroke-dasharray="2 6" stroke-linecap="round" opacity=".5" {A("spin", 90, "50px 50px", 0, "infinite", "linear")}/>'
         + f'<path d="M118 14Q112 60 94 96" fill="none" stroke="{BROWN}" stroke-width="3.4" stroke-linecap="round"/>'
         + f'<g {A("sway", 3.6, "112px 20px", 0, "infinite alternate")}>' + leaf(114, 40, .9, 60, GOLD, "o") + leaf(109, 62, .85, -50, ORANGE, "m")
         + leaf(100, 82, .8, 70, RUST, "o") + leaf(122, 24, .7, 30, ORANGE, "m") + "</g>"
         + f'<g {A("bob", 3.4)}>' + leaf(6, 92, 1.25, -25, ORANGE) + leaf(22, 108, 1.15, 40, GOLD, "o") + leaf(-8, 76, 1.0, -60, RUST, "o")
         + leaf(36, 114, .8, 100, RUST) + "</g>"
         + f'<g {A("bob", 4, delay=1.2)}>' + acorn(94, 104, 1.1, 25) + acorn(108, 90, .95, -15) + leaf(78, 114, .85, -35, GOLD) + "</g>"
         + faller(leaf(0, 0, .8, 0, ORANGE), 104, 7, 1) + faller(leaf(0, 0, .65, 0, GOLD, "o"), -8, 9, 5, 120, 10)
         + FOX
         + star(-12, 40, 4, "#ffe9a8", .6) + star(112, 100, 3.4, "#ffe9a8", 1.4))

# ── Cadre de profil : branche d'érable en haut à gauche, branche de chêne et glands en haut à droite, petit tas en bas à droite
TOPL = (LEAF_DEFS + f'<path d="M-4 6Q30 6 62 34" fill="none" stroke="{BROWN}" stroke-width="4" stroke-linecap="round"/>'
        f'<path d="M20 9Q24 24 20 34" fill="none" stroke="{BROWN}" stroke-width="2.4" stroke-linecap="round"/>'
        f'<g {A("sway", 4, "0px 6px", 0, "infinite alternate")}>' + leaf(18, 40, 1.15, 175, RUST) + leaf(44, 26, 1.1, 120, ORANGE, "o") + leaf(66, 44, 1.2, 150, GOLD)
        + leaf(8, 20, .9, -80, GOLD, "o") + leaf(38, 46, .8, 160, RUST, "o") + "</g>"
        + acorn(30, 22, .9, 160) + faller(leaf(0, 0, .7, 0, ORANGE), 52, 8, 2, 70, 30))
TOPR = (LEAF_DEFS + f'<path d="M84 2Q56 8 30 36" fill="none" stroke="{BROWN}" stroke-width="3.6" stroke-linecap="round"/>'
        f'<g {A("sway", 4.6, "84px 4px", 1, "infinite alternate")}>' + leaf(66, 22, 1.0, -120, GOLD, "o") + leaf(46, 32, 1.1, -150, ORANGE) + leaf(30, 44, .95, 175, RUST, "o")
        + leaf(76, 12, .75, 100, RUST) + "</g>" + acorn(56, 24, .85, -150) + acorn(40, 40, .7, 170))
BOTR = (LEAF_DEFS + leaf(48, 44, .8, 50, ORANGE) + leaf(30, 50, .7, -80, GOLD, "o") + leaf(60, 40, .6, 110, RUST, "o") + acorn(40, 38, .7, 70))

# ── Effet de profil
SCENE_KF = ("<style>@keyframes calm{0%,52%{opacity:1}100%{opacity:.28}}"
            "@keyframes lightson{from{opacity:0}to{opacity:1}}"
            "@keyframes beam{from{opacity:0;transform:rotate(14deg)}to{opacity:1;transform:none}}"
            "@keyframes whirl{0%{transform:rotate(0) scale(.15);opacity:0}15%{opacity:1}70%{transform:rotate(560deg) scale(1.05);opacity:1}100%{transform:rotate(800deg) scale(1.8);opacity:0}}"
            "@keyframes land{0%{transform:translate(var(--dx),-240px);opacity:0}20%{opacity:1}100%{transform:none;opacity:.7}}"
            "@keyframes selfspin{to{transform:rotate(1turn)}}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
WHIRL = [(40, 0, "m", ORANGE), (70, 25, "o", GOLD), (95, 50, "m", RUST), (55, 75, "o", ORANGE), (110, 100, "m", GOLD), (85, 125, "o", RUST),
         (35, 150, "m", GOLD), (100, 175, "m", ORANGE), (65, 200, "o", RUST), (120, 225, "o", ORANGE), (48, 250, "m", RUST), (90, 275, "m", GOLD),
         (75, 300, "o", GOLD), (125, 330, "m", RUST)]


def whirl_leaf(i, r, ang, kind, col):
    return (f'<g style="transform-origin:150px 175px;animation:whirl 3.3s cubic-bezier(.4,.1,.6,.9) {.25 + i * .09:.2f}s both"><g transform="rotate({ang} 150 175)">'
            f'<g transform="translate({150 + r} 175)"><g style="animation:selfspin {1.1 + (i % 4) * .3}s linear infinite">'
            + leaf(0, 0, 1.2 + (i % 3) * .25, 0, col, kind) + '</g></g></g></g>')


SETTLED = [(22, 36, 1.1, 30, GOLD, "o", -40), (278, 30, 1.2, -40, ORANGE, "m", 40), (262, 70, .9, 70, RUST, "o", 30),
           (280, 280, 1.3, 20, ORANGE, "m", 50), (246, 288, 1.1, -70, GOLD, "o", 30), (300, 250, 1.0, 110, RUST, "m", 20),
           (16, 76, .85, -60, RUST, "m", -30), (286, 112, .8, 20, GOLD, "m", 30)]
SCENE = ('<defs><linearGradient id="rb" gradientUnits="userSpaceOnUse" x1="300" y1="0" x2="0" y2="300"><stop offset="0" stop-color="#ffe9a8" stop-opacity=".85"/>'
         '<stop offset=".6" stop-color="#f2b134" stop-opacity=".25"/><stop offset="1" stop-color="#f2b134" stop-opacity="0"/></linearGradient>'
         '<radialGradient id="sg" cx="1" cy="0" r="1"><stop offset="0" stop-color="#fff3c0" stop-opacity=".95"/><stop offset=".35" stop-color="#ffc857" stop-opacity=".45"/>'
         '<stop offset="1" stop-color="#e8731a" stop-opacity="0"/></radialGradient></defs>' + SCENE_KF + LEAF_DEFS
         + '<g style="animation:calm 6s ease-out forwards"><rect width="300" height="300" fill="url(#sg)" style="animation:lightson 1.1s ease-out both"/>'
         + '<g style="transform-origin:300px 0px;animation:beam 1.5s cubic-bezier(.2,.8,.2,1) .1s both">'
         + '<path d="M255-10L330-10L30 310L-70 310Z" fill="url(#rb)"/><path d="M215-10L240-10L-30 250L-40 215Z" fill="url(#rb)" opacity=".6"/>'
         + '<path d="M300 60L300 110L110 310L70 310Z" fill="url(#rb)" opacity=".5"/></g></g>'
         + "".join(whirl_leaf(i, *w) for i, w in enumerate(WHIRL))
         + "".join(f'<g transform="translate({x} {y})"><g style="--dx:{dx}px;animation:land 1.8s cubic-bezier(.3,.8,.4,1) {3.1 + i * .22:.2f}s both">'
                   + leaf(0, 0, s, r, c, k) + '</g></g>' for i, (x, y, s, r, c, k, dx) in enumerate(SETTLED))
         + "".join(star(x, y, 4, "#fff3c0", i * .5, 3) for i, (x, y) in enumerate(((238, 40), (276, 150), (200, 18)))))

# ── Bandeau : fin d'après-midi dans la forêt, renard assis devant le soleil
BANNER_KF = ("<style>@keyframes ray{to{transform:rotate(1turn)}}@keyframes tailw{0%{transform:rotate(-7deg)}100%{transform:rotate(9deg)}}"
             "@keyframes sunp{0%,100%{opacity:.75}50%{opacity:1}}</style>")


def canopy(cx, cy, w, h, seed):
    out, k = "", seed
    cols = (ORANGE, RUST, GOLD, "#d4541a", "#f08a2c", "#9c2a14")
    for i in range(26):
        k = (k * 31 + 17) % 101
        x = cx + (k % 100 / 100 - .5) * w
        k = (k * 31 + 17) % 101
        y = cy + (k % 100 / 100 - .5) * h
        out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{16 + k % 14}" fill="{cols[(i + seed) % 6]}" opacity=".95"/>'
    return out


def fox(x, y, s):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<g style="transform-origin:12px 48px;animation:tailw 2.6s ease-in-out infinite alternate"><path d="M12 50Q-26 56-28 20Q-22 30-8 32Q4 36 14 40Z" fill="{ORANGE}" stroke="{DARK}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<path d="M-28 20Q-24 30-12 33Q-20 34-27 28Z" fill="{CREAM}"/></g>'
            f'<path d="M8 58Q0 34 22 24Q36 20 42 34Q46 46 44 58Z" fill="{ORANGE}" stroke="{DARK}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<path d="M26 30Q38 34 40 46L40 58L30 58Q28 44 26 30Z" fill="{CREAM}"/>'
            f'<path d="M10 58h36" stroke="{DARK}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M34 18Q36 6 52 8Q62 10 70 22L52 26Q44 30 36 28Z" fill="{ORANGE}" stroke="{DARK}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<path d="M70 22L56 24 52 28Q60 28 66 25Z" fill="{CREAM}"/><circle cx="71" cy="22" r="2" fill="#2a1408"/>'
            f'<path d="M36 14L34 0L46 8ZM48 8L52-4L58 8Z" fill="{ORANGE}" stroke="{DARK}" stroke-width="1.4" stroke-linejoin="round"/>'
            '<path d="M35 3L36 9L40 7ZM52-3L53 4L56 5Z" fill="#2a1408"/>'
            '<path d="M52 16Q56 13 59 16" fill="none" stroke="#2a1408" stroke-width="1.6" stroke-linecap="round"/></g>')


def tree(x, base, h, lean, cw, seed):
    return (f'<path d="M{x - 9} {base}Q{x - 6 + lean * .3:.0f} {base - h * .5:.0f} {x + lean - 4} {base - h}L{x + lean + 4} {base - h}Q{x + 8 + lean * .3:.0f} {base - h * .5:.0f} {x + 9} {base}Z" fill="#3b1a0b"/>'
            f'<path d="M{x + lean} {base - h * .6:.0f}l-26-26M{x + lean} {base - h * .45:.0f}l24-24" stroke="#3b1a0b" stroke-width="5" stroke-linecap="round"/>'
            f'<g {A("sway", 6, f"{x}px {base}px", seed, "infinite alternate")}>' + canopy(x + lean, base - h - 10, cw, cw * .7, seed) + "</g>")


FALLERS = [(60, 9, 0, 6.0), (140, 12, 4, 8), (215, 8, 7, 7), (300, 11, 2, 9), (350, 10, 8, 10), (420, 9, 5, 7), (480, 12, 1, 9),
           (545, 10, 9, 8), (610, 8, 3, 10), (690, 12, 6, 9), (760, 9, 10, 8)]
BANNER = ('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9622a"/><stop offset=".45" stop-color="#f59a3c"/>'
          '<stop offset="1" stop-color="#fde3a0"/></linearGradient><radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#fff6d0"/>'
          '<stop offset=".35" stop-color="#ffd067" stop-opacity=".7"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient></defs>'
          + LEAF_DEFS + BANNER_KF + '<rect width="800" height="240" fill="url(#sky)"/>'
          + '<circle cx="400" cy="150" r="190" fill="url(#glow)" style="animation:sunp 5s ease-in-out infinite"/>'
          + f'<g style="transform-origin:400px 150px;animation:ray 120s linear infinite" opacity=".28">'
          + "".join(f'<path transform="rotate({a} 400 150)" d="M400 150L384-60H416Z" fill="#fff3c0"/>' for a in range(0, 360, 30)) + "</g>"
          + '<circle cx="400" cy="150" r="42" fill="#fff6d6"/><circle cx="400" cy="150" r="42" fill="none" stroke="#fff" stroke-width="3" opacity=".6"/>'
          + '<path d="M0 170Q120 120 260 160T520 150T800 160V240H0Z" fill="#c4601f" opacity=".75"/>'
          + '<path d="M0 195Q160 160 300 188T600 180T800 190V240H0Z" fill="#8c3a18"/>'
          + fox(432, 142, .9)
          + '<path d="M0 214Q200 196 400 210T800 206V240H0Z" fill="#4a1f0e"/>'
          + tree(64, 226, 120, 14, 150, 3) + tree(740, 228, 110, -14, 140, 8) + tree(190, 232, 70, 6, 80, 5) + tree(620, 232, 78, -8, 90, 11)
          + "".join(leaf(x, 222 + (x * 7) % 14, .7 + (x % 3) * .15, (x * 13) % 360, (ORANGE, GOLD, RUST)[x % 3], "mo"[x % 2]) for x in range(30, 780, 52))
          + "".join(faller(leaf(0, 0, .75 + (i % 3) * .2, 0, (ORANGE, GOLD, RUST, "#f08a2c")[i % 4], "mo"[i % 2]), x, d, dl, 270, 0) for i, (x, d, dl, _) in enumerate(FALLERS))
          + "".join(star(x, y, 3, "#fff3c0", i * .7, 3.2) for i, (x, y) in enumerate(((310, 70), (500, 50), (560, 110), (270, 120), (445, 40))))) .replace("mo[x % 2]", "")

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    f'.av.fr-au-renard::before{{inset:-20%;border-radius:0;border:0;background:{svg(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
    '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px #f2b13466) drop-shadow(0 2px 3px #0008)}.fr-au-renard::after{content:none}',
    f'.pfr.pf-au-sous-bois{{box-shadow:inset 0 0 0 2px {GOLD}99,inset 0 0 18px #e8731a33;background:none}}'
    f'.pfr.pf-au-sous-bois::before{{background:{svg(TOPL, "-6 -2 80 72")} top 4px left 4px/118px 106px no-repeat}}'
    f'.pfr.pf-au-sous-bois::after{{background:{svg(TOPR, "20 -2 70 52")} top 4px right 4px/104px 78px no-repeat,{svg(BOTR, "20 26 54 30")} bottom 4px right 6px/86px 48px no-repeat}}',
    f'.pfx-au-rayon::before{{background:{svg(SCENE, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-au-rayon::after{{display:none}}',
    f'.banner.bn-au-couchant{{background:{svg(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    f'.nf-au-braise{{color:#ffc777;text-shadow:0 0 3px #e8731a,0 0 10px #e8731acc,0 0 20px #b8321e88}}',
]
CURSOR = ('<g transform="rotate(-40 14 14)"><use href="#mp" transform="translate(14 15) scale(.95)" fill="#e8731a" stroke="#7a2a0e"/>'
          '<path d="M14 3V24M14 17L7 13M14 17L21 13M14 11L9 8M14 11L19 8" fill="none" stroke="#3a1608" stroke-width=".9" opacity=".5"/></g>')
CURSOR_SVG = ('<defs><path id="mp" d="M0-13L2.4-7.2 6.4-9.4 5.4-3.4 11.5-4 8 .8 11 3.6 4.8 4.6 4.6 7.4 .6 6 .6 13-.6 13-.6 6-4.6 7.4-4.8 4.6-11 3.6-8 .8-11.5-4-5.4-3.4-6.4-9.4-2.4-7.2Z" stroke-width="1"/></defs>' + CURSOR)
SPRITE = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-13 -14 26 28"><path d="M0-13L2.4-7.2 6.4-9.4 5.4-3.4 11.5-4 8 .8 11 3.6 4.8 4.6 4.6 7.4 .6 6 .6 13-.6 13-.6 6-4.6 7.4-4.8 4.6-11 3.6-8 .8-11.5-4-5.4-3.4-6.4-9.4-2.4-7.2Z" '
          'fill="COL" stroke="#7a2a0e" stroke-width="1" stroke-linejoin="round"/><path d="M0 12V-8M0 5L-8 1M0 5L8 1" stroke="#3a1608" stroke-width=".9" fill="none" opacity=".5"/></svg>')
PACK = {
    "css": "\n".join(CSS),
    "curs": {"au-erable": [CURSOR_SVG, 6, 5]},
    "trails": {"au-feuilles": {"sprites": [SPRITE.replace("COL", c) for c in (ORANGE, GOLD, RUST)],
                               "size": [9, 15], "vx": [-.25, .25], "vy": [.05, .3], "life": [650, 1100]}},
    "labels": {"frame": [["au-renard", "Chapeau renard"]], "pframe": [["au-sous-bois", "Sous-bois doré"]],
               "effect": [["au-rayon", "Rayon d'automne"]], "banner": [["au-couchant", "Forêt au couchant"]],
               "name": [["au-braise", "Braise d'automne"]], "cur": [["au-erable", "Feuille d'érable"]], "trail": [["au-feuilles", "Feuilles qui tombent"]]},
    "packs": {"autumn-leaves": ["Feuillage d'automne", "Feuilles d'érable et de chêne, glands, renard et lumière dorée."]},
    "hero": {"automne": ["bn-au-couchant", "Nouveau"]},
    "en": {"Chapeau renard": "Fox hat", "Sous-bois doré": "Golden woods", "Rayon d'automne": "Autumn sunbeam", "Forêt au couchant": "Forest at sunset",
           "Braise d'automne": "Autumn ember", "Feuille d'érable": "Maple leaf", "Feuilles qui tombent": "Falling leaves", "Nouveau": "New",
           "Feuilles d'érable et de chêne, glands, renard et lumière dorée.": "Maple and oak leaves, acorns, a fox and golden light."},
}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "autumn-leaves.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Généré par tools/pack_autumn_leaves.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(PACK, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
