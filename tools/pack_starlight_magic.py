"""Pack « Magie étoilée » (collection Magie) : baguette étoile à cœur, ruban enchanté, cœur bijou, ailes de fée, éclats. Écrit packs/starlight-magic.js.

Créations originales. Lancer : .venv/Scripts/python.exe tools/pack_starlight_magic.py
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, star, svg  # noqa: E402

PINK, VIO = "#ff7ac8", "#a77bff"


def grad(i, stops, kind="linear", attrs='x1="0" y1="0" x2="0" y2="1"'):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a}"' if a is not None else "") + "/>" for o, c, a in stops)
    return f'<{kind}Gradient id="{i}" {attrs}>{s}</{kind}Gradient>'


GRADS = (
    grad("gs", [(0, "#fff", None), (.45, "#ffc4ec", None), (1, "#b48cff", None)], "radial", 'cx=".4" cy=".35" r=".8"')
    + grad("gj", [(0, "#ffd2ee", None), (.5, "#ff5fb5", None), (1, "#8f3fd0", None)], "linear", 'x1="0" y1="0" x2="1" y2="1"')
    + grad("gw", [(0, "#fff", .7), (.5, "#ffc2ea", .5), (1, "#a77bff", .45)], "linear", 'x1="0" y1="0" x2="1" y2="1"')
    + grad("gp", [(0, "#ff9ad5", None), (1, "#a77bff", None)], "linear", 'x1="0" y1="0" x2="1" y2="1"')
    + grad("gk", [(0, "#150a3a", None), (.55, "#3b1a78", None), (1, "#a8408f", None)])
    + grad("hl", [(0, "#fff", .9), (.4, "#ff9ad5", .4), (1, "#ff9ad5", 0)], "radial", 'cx=".5" cy=".5" r=".5"')
    + grad("gr", [(0, "#ffb3e0", None), (1, "#ff5fb5", None)]))
STYLE = ('<style>@keyframes rise{from{transform:translateY(80px);opacity:0}to{transform:none;opacity:1}}'
         '@keyframes calm{0%,62%{opacity:1}100%{opacity:.3}}'
         '@keyframes draw{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}'
         '@keyframes burst{0%{transform:translate(0,0) scale(.2) rotate(0);opacity:1}100%{transform:translate(var(--dx),var(--dy)) scale(1.1) rotate(200deg);opacity:0}}'
         '@keyframes waveW{0%{transform:rotate(18deg)}25%{transform:rotate(-22deg)}50%{transform:rotate(14deg)}75%{transform:rotate(-12deg)}100%{transform:rotate(0)}}'
         '@keyframes fillin{from{opacity:0}to{opacity:.55}}'
         '@keyframes lightson{from{opacity:0}to{opacity:1}}'
         '@keyframes flow{to{stroke-dashoffset:-60}}'
         '@keyframes shoot{0%{transform:translate(0,0);opacity:0}6%{opacity:1}22%{transform:translate(-300px,170px);opacity:0}100%{transform:translate(-300px,170px);opacity:0}}'
         '@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.08)}}</style>')
DEFS = "<defs>" + GRADS + "</defs>" + STYLE


def sv(inner, vb, extra=""):
    """svg() avec seulement les dégradés dont l'élément se sert (fichier plus léger)."""
    ids = set(re.findall(r"url\(#(\w+)\)", inner))
    g = "".join(m.group(0) for m in re.finditer(r'<(radial|linear)Gradient id="(\w+)".*?</\1Gradient>', GRADS, flags=re.S) if m.group(2) in ids)
    return svg(f"<defs>{g}</defs>" + STYLE + inner, vb, extra)


def pol(a, r, cx=50, cy=50):
    t = math.radians(a)
    return cx + r * math.sin(t), cy - r * math.cos(t)


def star5(cx, cy, R, r=None, rot=0):
    r = r or R * .5
    pts = []
    for i in range(10):
        a = math.radians(rot + i * 36)
        k = R if i % 2 == 0 else r
        pts.append(f"{cx + k * math.sin(a):.1f} {cy - k * math.cos(a):.1f}")
    return "M" + "L".join(pts) + "Z"


HEART = "M0 8C-14 -2-10 -14 0 -6C10 -14 14 -2 0 8Z"


def gem(x, y, s=1, d=0, rot=0):
    """Cœur bijou : taille à facettes, reflets, étincelle."""
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({s})"><g {A("pulse", 3, "0px 0px", d)}><circle r="15" fill="url(#hl)" opacity=".6"/>'
            f'<path d="{HEART}" fill="url(#gj)" stroke="#fff" stroke-width="1.4" stroke-linejoin="round"/>'
            '<path d="M0 -6L-6 -1L0 8L6 -1Z" fill="#ff9ad5" opacity=".75"/><path d="M-10 -4L-6 -1M10 -4L6 -1M0 -6L0 -1M-6 -1L0 -1L6 -1M-3 -9L-6 -1M3 -9L6 -1" stroke="#fff" stroke-width=".6" opacity=".7" fill="none"/>'
            '<path d="M-8 -7C-6 -10-3 -10-2 -9" stroke="#fff" stroke-width="1.6" stroke-linecap="round" fill="none"/></g></g>')


def wand(x, y, s=1, rot=0, d=0):
    """Baguette : manche rayé, étoile rose-violette cerclée de blanc avec un cœur au milieu."""
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({s})">'
            '<path d="M-2 0L-1.6 -34L1.6 -34L2 0Z" fill="url(#gr)" stroke="#fff" stroke-width=".9" stroke-linejoin="round"/>'
            '<path d="M-2 -6L2 -9M-2 -14L2 -17M-2 -22L2 -25M-2 -30L1.6 -33" stroke="#fff" stroke-width="1" opacity=".85"/>'
            f'<g transform="translate(0 -46)"><circle r="22" fill="url(#hl)" {A("glow", 2.4, delay=d)}/>'
            f'<g {A("pulse", 3, "0px 0px", d)}><path d="{star5(0, 0, 14, 7)}" fill="url(#gs)" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/>'
            '<path d="M0 3.6C-6 -1-4 -6 0 -3C4 -6 6 -1 0 3.6Z" fill="#ff5fb5" stroke="#fff" stroke-width=".7" stroke-linejoin="round"/>'
            '<path d="M-6 -7L-3 -10" stroke="#fff" stroke-width="1.4" stroke-linecap="round"/></g></g></g>')


def wing(x, y, s=1, rot=0, mirror=False, d=0):
    """Ailes de fée translucides (paire haute et basse), nervures, scintillements."""
    w = ('<path d="M0 0C-2 -24-20 -46-46 -44C-52 -26-34 -4 0 3Z" fill="url(#gw)" stroke="#fff" stroke-width="1.3" stroke-linejoin="round"/>'
         '<path d="M0 4C-18 4-36 14-32 34C-16 38-2 24 0 4Z" fill="url(#gw)" stroke="#fff" stroke-width="1.3" stroke-linejoin="round"/>'
         '<path d="M-1 0L-42 -40M-1 1L-44 -24M-1 2L-36 -8M-1 5L-28 26M-1 4L-18 30" stroke="#fff" stroke-width=".7" opacity=".75" fill="none"/>'
         '<path d="M-24 -26C-18 -22-14 -14-14 -6M-20 14C-14 16-10 20-8 24" stroke="#ffb3e0" stroke-width=".8" fill="none" opacity=".8"/>'
         '<circle cx="-36" cy="-32" r="1.6" fill="#fff"/><circle cx="-26" cy="24" r="1.2" fill="#fff"/><circle cx="-8" cy="-14" r="1" fill="#fff"/>')
    m = "scale(-1 1)" if mirror else ""
    return f'<g transform="translate({x} {y}) rotate({rot}) {m}"><g transform="scale({s})"><g {A("flap", 2.8, "0px 0px", d)}>{w}</g></g></g>'


def ribbon(d, w=6, draw=""):
    """Ruban rose à liseré sombre et reflet ; draw = animation de déroulement (durée et délai), sinon fixe."""
    dr = f'pathLength="100" stroke-dasharray="100" style="animation:draw {draw} both"' if draw else ""
    return (f'<g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="{d}" stroke="#c63a94" stroke-width="{w + 2}" {dr}/>'
            f'<path d="{d}" stroke="url(#gr)" stroke-width="{w}" {dr}/><path d="{d}" stroke="#fff" stroke-width="{max(1, w * .22):.1f}" opacity=".75" transform="translate(-.6 -.8)" {dr}/></g>')


def bow(x, y, s=1, rot=0):
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><path d="M0 0C-8 -10-20 -8-18 0C-20 8-8 10 0 0ZM0 0C8 -10 20 -8 18 0C20 8 8 10 0 0Z" fill="url(#gr)" stroke="#fff" stroke-width="1.3" stroke-linejoin="round"/>'
            '<path d="M-1 3L-7 16L-2 13L0 18L2 13L7 16L1 3Z" fill="url(#gr)" stroke="#fff" stroke-width="1" stroke-linejoin="round"/><circle r="3.2" fill="#ff5fb5" stroke="#fff" stroke-width="1.2"/></g>')


# ── Décoration d'avatar : ailes de fée de chaque côté, cœur bijou couronnant le haut, petits cœurs, baguette en bas à droite
FRAME = (wing(12, 40, .66, 36, False, 0) + wing(88, 40, .66, -36, True, .5)
         + gem(50, -5, 1.1) + gem(*pol(-30, 57), .5, .6, -25) + gem(*pol(30, 57), .5, 1.2, 25)
         + wand(96, 104, .5, 40) + bow(18, 104, .5, -20)
         + star(-10, 20, 3, "#fff", .3) + star(112, 22, 3, "#ffd2ee", 1) + star(50, -18, 2.4, "#fff", .8) + star(-8, 88, 2.4, "#e3d6ff", 1.4))

# ── Cadre de profil : baguette et ruban en haut à gauche, cœurs bijoux et étoiles en haut à droite, bas léger
TL = (ribbon("M62 78C40 70 70 52 44 44C22 38 40 24 22 20", 5)
      + bow(60, 78, .7, 25) + wand(66, 74, 1.1, -42, .3)
      + star(80, 14, 3.4, "#fff", .2) + star(14, 56, 2.6, "#ffd2ee", 1) + star(90, 46, 2.4, "#e3d6ff", 1.4))
TR = (gem(50, 24, 1.5, .2) + gem(18, 12, .7, 1, -18) + gem(86, 14, .8, .6, 16) + gem(100, 46, .55, 1.4, 20)
      + '<path d="M20 14C34 30 44 20 54 22C66 20 76 22 90 16" fill="none" stroke="#fff" stroke-width=".9" stroke-dasharray="1.6 2.4" opacity=".8"/>'
      + star(30, 44, 3.2, "#fff", .1) + star(76, 42, 2.6, "#ffd2ee", .9) + star(8, 36, 2.2, "#e3d6ff", 1.5) + star(66, 4, 2.4, "#fff", .5))


# ── Effet de profil : la baguette trace une étoile, paillettes qui explosent, ruban qui se déroule, puis petites étoiles calmes
def burst(n=22):
    out = ""
    for i in range(n):
        a = math.radians(i * 360 / n + (i % 3) * 7)
        dist = 70 + (i * 37) % 70
        dx, dy = dist * math.cos(a), dist * math.sin(a)
        col = ("#fff", "#ffb3e0", "#c8a8ff")[i % 3]
        shape = star(0, 0, 5 + i % 3 * 2, col, 0) if i % 4 else f'<path d="M0 3C-5 -1-3 -5 0 -2C3 -5 5 -1 0 3Z" fill="{col}"/>'
        shape = shape.replace(' style="', ' data-x="').replace("animation:tw", "")  # l'étoile ne scintille pas : elle est lancée
        shape = re.sub(r' data-x="[^"]*"', "", shape)
        out += f'<g transform="translate(150 118)"><g style="--dx:{dx:.0f}px;--dy:{dy:.0f}px;animation:burst {1.2 + (i % 4) * .15}s ease-out {1.9 + (i % 5) * .05}s both">{shape}</g></g>'
    return out


STAR_D = star5(150, 118, 84, 38)
SCENE = ('<g style="animation:calm 6.4s ease-out forwards">'
         '<rect width="300" height="300" fill="url(#hl)" opacity=".3" style="animation:lightson 1.4s ease-out both"/>'
         f'<path d="{STAR_D}" fill="#ff9ad5" stroke="none" style="animation:fillin 1s ease-out 1.7s both"/>'
         f'<path d="{STAR_D}" pathLength="100" fill="none" stroke="#ffb3e0" stroke-width="12" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="100" opacity=".35" style="animation:draw 1.4s ease-in-out .5s both"/>'
         f'<path d="{STAR_D}" pathLength="100" fill="none" stroke="#fff" stroke-width="4" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="100" style="animation:draw 1.4s ease-in-out .5s both"/>'
         f'<path d="{STAR_D}" pathLength="100" fill="none" stroke="url(#gp)" stroke-width="2" stroke-linejoin="round" stroke-dasharray="100" style="animation:draw 1.4s ease-in-out .5s both"/>'
         + '<g style="animation:rise .6s ease-out .1s both"><g transform="translate(236 292)"><g style="animation:waveW 1.8s ease-in-out .5s both">'
         + wand(0, 0, 1.6, -28, 0) + '</g></g></g>'
         + gem(150, 118, 2.6, 0).replace('<g transform="translate(150.0 118.0) rotate(0) scale(2.6)">', '<g transform="translate(150 118) scale(2.6)" style="opacity:0;animation:fillin .8s ease-out 2s both">')
         + '</g>'
         + burst()
         + '<g style="animation:calm 6.4s ease-out forwards">' + ribbon("M150 118C220 130 260 70 200 40C150 20 80 60 90 130C98 190 200 210 250 180C282 160 270 120 262 104", 7, "2.2s ease-in-out 2.4s") + '</g>'
         + '<g style="animation:calm 6.4s ease-out forwards">'
         + "".join(star(x, y, s, c, i * .5, 3) for i, (x, y, s, c) in enumerate(((40, 60, 5, "#fff"), (262, 46, 4, "#ffd2ee"), (30, 180, 4, "#e3d6ff"), (270, 140, 5, "#fff"), (200, 250, 4, "#ffd2ee"), (80, 240, 3, "#fff"))))
         + '</g>')

# ── Bandeau : nuit étoilée, grande étoile à cœur qui tourne et brille, ruban qui scintille, ailes de fée qui battent, étoile filante
BANNER = ('<rect width="800" height="240" fill="url(#gk)"/>'
          + "".join(star(x, y, s, c, i * .37, 2.6) for i, (x, y, s, c) in enumerate(
              ((50, 30, 3, "#fff"), (120, 80, 2, "#ffd2ee"), (210, 28, 2.6, "#e3d6ff"), (300, 70, 2, "#fff"), (500, 66, 2, "#fff"), (580, 24, 2.8, "#ffd2ee"),
               (680, 74, 2, "#e3d6ff"), (750, 36, 3, "#fff"), (40, 150, 2, "#fff"), (760, 150, 2.4, "#ffd2ee"), (350, 200, 1.8, "#fff"), (450, 205, 1.8, "#e3d6ff"))))
          + '<path d="M0 220C80 200 160 214 240 206S400 214 520 204S700 214 800 200V240H0Z" fill="#2c1160" opacity=".8"/>'
          + wing(262, 128, 2.2, 20, False, 0) + wing(538, 128, 2.2, -20, True, .7)
          + f'<g {A("glow", 4)}><circle cx="400" cy="112" r="112" fill="url(#hl)"/></g>'
          + f'<g {A("spin", 40, "400px 112px", 0, "infinite", "linear")}><path d="{star5(400, 112, 92, 40)}" fill="none" stroke="#ffb3e0" stroke-width="1.6" stroke-dasharray="3 5" opacity=".8"/></g>'
          + f'<g {A("spin", 60, "400px 112px", 0, "infinite", "linear")}><path d="{star5(400, 112, 74, 32, 36)}" fill="none" stroke="#c8a8ff" stroke-width="1.2" opacity=".7"/></g>'
          + ribbon("M110 168C190 130 250 200 330 164C380 140 430 198 500 166C560 140 620 190 700 150", 7)
          + '<path d="M110 168C190 130 250 200 330 164C380 140 430 198 500 166C560 140 620 190 700 150" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="6 54" stroke-linecap="round" style="animation:flow 2.4s linear infinite"/>'
          + bow(104, 170, 1, -14) + bow(706, 148, 1, 14)
          + wand(400, 238, 3.0, 0, .3)
          + gem(300, 36, 1.2, .2, -12) + gem(500, 34, 1.2, .9, 12) + gem(160, 40, .9, 1.4, -8) + gem(650, 44, .9, .4, 8)
          + '<g transform="translate(790 10)"><g style="animation:shoot 7s linear 1s infinite"><path d="M0 0L60 -34" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".7"/>' + star(0, 0, 6, "#fff", 0) + '</g></g>')

SLICE = "preserveAspectRatio='xMidYMid slice'"
EXTRA = [("TL", "0 0 100 90", 450, 405), ("TR", "0 0 120 70", 600, 350)]
CSS = [
    f'.av.fr-ma-ailes::before{{inset:-20%;border-radius:0;border:0;background:{sv(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
    '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px #ff7ac899) drop-shadow(0 2px 3px #0007)}.fr-ma-ailes::after{content:none}',
    '.pfr.pf-ma-ruban{box-shadow:inset 0 0 0 2px #ff7ac8aa,inset 0 0 18px #a77bff44;background:none}'
    f'.pfr.pf-ma-ruban::before{{background:{sv(TL, "0 0 100 90")} top left/120px 108px no-repeat}}'
    f'.pfr.pf-ma-ruban::after{{background:{sv(TR, "0 0 120 70")} top right/140px 82px no-repeat}}',
    f'.pfx-ma-etoile::before{{background:{sv(SCENE, "0 0 300 300", "preserveAspectRatio=\'xMidYMax slice\'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-ma-etoile::after{{display:none}}',
    f'.banner.bn-ma-nuit{{background:{sv(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    f'.nf-ma-poussiere{{color:#ffe8f7;text-shadow:0 0 3px {PINK},0 0 10px {VIO},0 0 22px #ff7ac888;animation:ma-twinkle 4s ease-in-out infinite}}'
    '@keyframes ma-twinkle{0%,100%{filter:none}50%{filter:brightness(1.25)}}@media (prefers-reduced-motion:reduce){.nf-ma-poussiere{animation:none}}',
]
CURSOR = ('<defs><radialGradient id="s" cx=".4" cy=".35" r=".8"><stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="#ffc4ec"/><stop offset="1" stop-color="#b48cff"/></radialGradient></defs>'
          '<g transform="translate(24 25) rotate(-45) scale(.42)"><path d="M-2.4 0L-1.8 -34L1.8 -34L2.4 0Z" fill="#ff7ac8" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/>'
          f'<g transform="translate(0 -46)"><path d="{star5(0, 0, 15, 7.5)}" fill="url(#s)" stroke="#a04bd8" stroke-width="2.6" stroke-linejoin="round"/>'
          '<path d="M0 4C-6 -1-4 -6 0 -3C4 -6 6 -1 0 4Z" fill="#ff5fb5" stroke="#fff" stroke-width="1"/></g></g>')


def spark(col, kind=0):
    if kind == 1:
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><path d="M10 17C1 10 3 3 10 6C17 3 19 10 10 17Z" fill="{col}" stroke="#fff" stroke-width="1.2" stroke-linejoin="round"/></svg>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><path d="M10 1Q10 10 19 10Q10 10 10 19Q10 10 1 10Q10 10 10 1Z" fill="{col}" stroke="#fff" stroke-width=".8"/></svg>'


PACK = {
    "css": "\n".join(CSS),
    "curs": {"ma-baguette": [CURSOR, 11, 12]},
    "trails": {"ma-eclats": {"sprites": [spark("#ff9ad5"), spark("#c8a8ff"), spark("#fff"), spark("#ff5fb5", 1)], "size": [6, 12], "vx": [-.25, .25], "vy": [-.1, .3], "life": [500, 900]}},
    "labels": {"frame": [["ma-ailes", "Ailes de fée et cœur bijou"]], "pframe": [["ma-ruban", "Ruban enchanté"]],
               "effect": [["ma-etoile", "Étoile de la baguette"]], "banner": [["ma-nuit", "Nuit de magie étoilée"]],
               "name": [["ma-poussiere", "Poussière d'étoiles"]], "cur": [["ma-baguette", "Baguette étoilée"]], "trail": [["ma-eclats", "Éclats magiques"]]},
    "packs": {"starlight-magic": ["Magie étoilée", "Baguette étoile à cœur, ruban enchanté, cœur bijou et ailes de fée."]},
    "hero": {"magie": ["bn-ma-nuit", "Nouveau"]},
    "en": {"Ailes de fée et cœur bijou": "Fairy wings and jewel heart", "Ruban enchanté": "Enchanted ribbon", "Étoile de la baguette": "Wand star",
           "Nuit de magie étoilée": "Starlit magic night", "Poussière d'étoiles": "Stardust", "Baguette étoilée": "Star wand", "Éclats magiques": "Magic sparkles", "Nouveau": "New",
           "Baguette étoile à cœur, ruban enchanté, cœur bijou et ailes de fée.": "Heart star wand, enchanted ribbon, jewel heart and fairy wings."},
}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "starlight-magic.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Généré par tools/pack_starlight_magic.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(PACK, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
