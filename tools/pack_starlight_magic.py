"""Pack « Magie étoilée » v2 (collection Magie) : ailes de fée, nœud de ruban à cœur bijou, baguette étoile, pétales. Écrit packs/starlight-magic.js.
Créations originales. Lancer : .venv/Scripts/python.exe tools/pack_starlight_magic.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2kit_p4 import A, P, dd, hi, lg, mir, rg, sv as _sv, use, write  # noqa: E402
from decorations import star  # noqa: E402

OL, PINK, VIO = "#4a1f7a", "#ff7ac8", "#a77bff"


def spoly(R, r, n=5, rot=-90):
    pts = []
    for i in range(2 * n):
        a = math.radians(rot + i * 180 / n)
        rr = R if i % 2 == 0 else r
        pts.append(f"{rr*math.cos(a):.1f} {rr*math.sin(a):.1f}")
    return "M" + "L".join(pts) + "Z"


HEART = "M0 6C-10-2-7-10 0-5C7-10 10-2 0 6Z"
DEFS = dd(lg("wgg", "#ffe0f4", "#bcd2ff", x2=1, y2=1), lg("rbg", "#ffc0e4", "#ff5fb5"), lg("gjg", "#ffd9ef", "#ff5fb5", "#8f3fd0", x2=1, y2=1),
          lg("stg", "#fff9c4", "#ffc94d"), lg("skg", "#150a3a", "#3b1a78", "#c04a98"), lg("wdg", "#ffe6a8", "#e39a2e", x2=1, y2=0),
          rg("hl", ("#ffffff", .9), (PINK, .35), (PINK, 0)), rg("bg", ("#ffffff", .05), ("#ffd0f0", .25), ("#bfe0ff", .5)),
          '<g id="gem">' + P(HEART, "url(#gjg)", OL, 2.2) + '<path d="M-5-2Q-5-6-2-5" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/></g>',
          '<g id="stp">' + P(spoly(12, 6), "url(#stg)", "#8a4a10", 2.6) + hi("M-5-4L-1-8", "#fff", 2) + "</g>",
          '<g id="wd">' + P("M-3 4L3 4L3 56Q0 60-3 56Z", "url(#wdg)", OL, 2.6) + '<g transform="translate(0 -6)">' + P(spoly(20, 10), "url(#stg)", "#8a4a10", 3)
          + '<g transform="scale(1.1)"><path d="M-9-3C-9-9 0-9 0-3C0-9 9-9 9-3C9 4 0 10 0 10C0 10-9 4-9-3Z" fill="url(#gjg)" stroke="#4a1f7a" stroke-width="2.2" stroke-linejoin="round"/></g>'
          + hi("M-9 -10L-4 -14", "#fff", 2.2) + "</g>" + '<g transform="translate(0 30)">' + P("M0 0C-14-8-22-2-18 6C-14 12-4 6 0 0C4 6 14 12 18 6C22-2 14-8 0 0Z", "url(#rbg)", OL, 2.4)
          + P("M-3 4L-9 20L-3 17L0 22L3 17L9 20L3 4Z", "url(#rbg)", OL, 2.2) + "</g></g>",
          '<g id="wl">' + P("M8 54C-2 40-6 20 2 4C12 14 18 36 14 52Z", "url(#wgg)", OL, 2.8) + P("M8 58C-2 62-8 76-4 90C8 84 14 70 12 58Z", "url(#wgg)", OL, 2.8)
          + '<path d="M8 52C4 40 3 24 3 10M7 60C2 68 0 78 -2 86" stroke="#b78ae0" stroke-width="1.2" fill="none" stroke-linecap="round"/>'
          + hi("M2 14Q-1 26 4 40", "#fff", 2) + hi("M2 70Q0 78 3 82", "#fff", 1.6) + "</g>",
          '<g id="bw">' + P("M0 0C-8-14-26-18-30-8C-34 4-14 6 0 0Z", "url(#rbg)", OL, 2.8) + P("M0 0C8-14 26-18 30-8C34 4 14 6 0 0Z", "url(#rbg)", OL, 2.8)
          + hi("M-8-6Q-18-12-26-8", "#fff", 1.8) + hi("M8-6Q18-12 26-8", "#fff", 1.8) + P("M-4 2C-8 10-10 16-14 22L-6 20L-3 26L0 8Z", "url(#rbg)", OL, 2.4)
          + P("M4 2C8 10 10 16 14 22L6 20L3 26L0 8Z", "url(#rbg)", OL, 2.4) + P("M-5 -3Q0-8 5-3Q5 4 0 5Q-5 4-5-3Z", "url(#rbg)", OL, 2.4) + "</g>",
          '<g id="bu"><circle r="10" fill="url(#bg)" stroke="#fff" stroke-width="1.6" stroke-opacity=".85"/><path d="M-6-3Q-4-7 0-8" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"/></g>',
          '<g id="pt">' + P("M0 0C8-4 14 2 16 10C8 12 2 8 0 0Z", "#ffb8dc", "#c2468f", 1.8) + '<path d="M2 3Q8 5 12 9" stroke="#fff" stroke-width="1.2" fill="none"/></g>')
STYLE = ('@keyframes gone{0%,55%{opacity:1}100%{opacity:0}}@keyframes rise{from{transform:translateY(80px);opacity:0}to{transform:none;opacity:1}}@keyframes calm{0%,60%{opacity:1}100%{opacity:.25}}'
         '@keyframes lightson{from{opacity:0}to{opacity:1}}@keyframes burst{0%{transform:translate(0,0) scale(.2) rotate(0);opacity:1}100%{transform:translate(var(--dx),var(--dy)) scale(1.1) rotate(200deg);opacity:0}}'
         '@keyframes waveW{0%{transform:rotate(40deg)}30%{transform:rotate(-30deg)}55%{transform:rotate(22deg)}80%{transform:rotate(-8deg)}100%{transform:rotate(0)}}'
         '@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.08)}}@keyframes wf{0%,100%{transform:rotate(0)}50%{transform:rotate(-5deg)}}'
         '@keyframes draw{from{stroke-dashoffset:400}to{stroke-dashoffset:0}}@keyframes petal{0%{transform:translate(0,-30px) rotate(0);opacity:0}10%{opacity:1}90%{opacity:1}100%{transform:translate(30px,340px) rotate(400deg);opacity:0}}')


def sv(inner, vb, extra=""):
    return _sv(inner, vb, DEFS, STYLE, extra)


def pol(a, r, cx=50, cy=50):
    t = math.radians(a)
    return cx + r * math.sin(t), cy - r * math.cos(t)


def ribbon_arc(a0, a1, r, w=8):
    x0, y0 = pol(a0, r)
    x1, y1 = pol(a1, r)
    d = f"M{x0:.1f} {y0:.1f}A{r} {r} 0 0 {0 if a1 < a0 else 1} {x1:.1f} {y1:.1f}"
    return (f'<path d="{d}" fill="none" stroke="{OL}" stroke-width="{w+4}" stroke-linecap="round"/><path d="{d}" fill="none" stroke="url(#rbg)" stroke-width="{w}" stroke-linecap="round"/>'
            + f'<path d="{d}" fill="none" stroke="#fff" stroke-width="1.4" stroke-linecap="round" opacity=".7" transform="translate(-1.2 -1.2)"/>')


# ── Avatar : nœud de ruban à cœur bijou en haut, rubans qui épousent les côtés, ailes de fée, étoiles
FRAME = (mir(f'<g transform="translate(5 52) scale(.9) translate(-5 -52)"><g {A("wf", 4.5, "5px 52px")}>' + use("wl") + "</g></g>")
         + f'<g transform="translate(5 52) scale(.9) translate(-5 -52)"><g {A("wf", 4.5, "5px 52px", 1.2)}>' + use("wl") + "</g></g>"
         + ribbon_arc(-14, -62, 52, 7) + ribbon_arc(14, 62, 52, 7)
         + f'<g {A("pulse", 3.6, "50px -4px")}>' + use("bw", 50, -6, 1) + use("gem", 50, -3, 1.05) + "</g>"
         + star(-8, 8, 4, "#fff", .3) + star(108, 6, 3.4, "#ffe6fb", 1) + use("stp", 106, 100, .8, 14) + use("bu", 100, 112, .5) + use("bu", -6, 100, .4))
FRAME_CSS = '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 5px #ff7ac899) drop-shadow(0 3px 3px #2a0f55aa)'

# ── Cadre de profil : cordon de ruban rose à étoiles sur tout le tour, grand cœur bijou ailé en haut, baguette et bulles en bas à droite
TILE = ('<path d="M0 11H90" stroke="#4a1f7a" stroke-width="10" stroke-linecap="round"/><path d="M0 11H90" stroke="url(#rbg)" stroke-width="6.4"/>'
        '<path d="M0 9.2H90" stroke="#fff" stroke-width="1.2" opacity=".7"/>' + "".join(use("stp", 15 + 30 * i, 11, .5) for i in range(3)))


def border_svg():
    s = "".join(f'<g transform="rotate({r} 45 45)">{TILE}</g>' for r in (0, 90, 180, 270))
    return s + "".join(use("gem", x, y, .9) for x, y in ((12, 12), (78, 12), (12, 78), (78, 78)))


BORDER = sv(border_svg(), "0 0 90 90", 'width="90" height="90"')
TOPGEM = (''
          + f'<g {A("pulse", 3.6, "0px 0px")}>' + P("M0 18C-34-8-24-34 0-18C24-34 34-8 0 18Z", "url(#gjg)", OL, 3.4) + P("M0 10C-20-6-15-22 0-12C15-22 20-6 0 10Z", "#ffb3e2", "none", 0)
          + hi("M-20-16Q-14-24-6-18", "#fff", 2.6) + use("stp", 0, -30, 1.1) + "</g>" + star(-44, -34, 4, "#fff", .4) + star(44, -34, 4, "#ffe6fb", 1))
BOTTOM = (f'<g {A("bob", 3.4)}>' + use("wd", 56, 2, .85, 38) + "</g>" + use("bu", 14, 20, .9) + use("bu", 78, 70, .6) + use("bu", 8, 50, .5) + star(30, 6, 3.4, "#fff", .5))


# ── Effet de profil : la baguette agite l'air, étoiles / cœurs / pétales jaillissent, un ruban se dessine, puis pétales qui tombent doucement
def burst(n=14, ox=222, oy=84):
    out = ""
    for i in range(n):
        a = i * 360 / n + 10
        r = 70 + (i % 3) * 36
        dx, dy = r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
        sym = ("stp", "gem", "stp")[i % 3]
        out += f'<g transform="translate({ox} {oy})"><g style="--dx:{dx:.0f}px;--dy:{dy:.0f}px;animation:burst {1.6+i%3*.3}s ease-out {1.5+i*.04:.2f}s both">' + use(sym, 0, 0, .9 + (i % 2) * .4) + "</g></g>"
    return out


SCENE = ('<g style="animation:gone 4.2s ease-out forwards">'
         '<rect width="300" height="300" fill="url(#hl)" opacity=".35" style="animation:lightson 1.4s ease-out both"/>'
         '<path d="M-10 230C60 150 120 270 190 170S280 130 320 90" fill="none" stroke="#4a1f7a" stroke-width="14" stroke-linecap="round" stroke-dasharray="400" style="animation:draw 2.4s ease-out 1.6s both"/>'
         '<path d="M-10 230C60 150 120 270 190 170S280 130 320 90" fill="none" stroke="url(#rbg)" stroke-width="9" stroke-linecap="round" stroke-dasharray="400" style="animation:draw 2.4s ease-out 1.6s both"/>'
         '<g style="animation:rise 1s ease-out both"><g transform="translate(222 84)"><g style="transform-origin:0px 40px;animation:waveW 1.8s ease-in-out .3s both"><g transform="rotate(-8) scale(1.3)">' + use("wd", 0, 0, 1) + "</g></g></g></g>"
         + burst() + '</g>'
         + '<g opacity=".3">' + "".join(f'<g style="animation:petal {7+i%3}s linear -{i*1.4}s infinite"><g transform="translate({205+i*14} 0)">' + use("pt", 0, 0, .9 + i % 2 * .3, i * 30) + "</g></g>" for i in range(6)) + "</g>")

# ── Bandeau : nuit étoilée rose et violette, grands rubans, baguette au centre, pétales, bulles et étoiles
BANNER = ('<rect width="800" height="240" fill="url(#skg)"/><circle cx="400" cy="120" r="170" fill="url(#hl)"/>'
          + "".join(f'<path d="M-20 {y}C140 {y-70} 260 {y+60} 400 {y}S660 {y-60} 820 {y+10}" fill="none" stroke="{OL}" stroke-width="{w+5}" stroke-linecap="round"/><path d="M-20 {y}C140 {y-70} 260 {y+60} 400 {y}S660 {y-60} 820 {y+10}" fill="none" stroke="url(#rbg)" stroke-width="{w}" stroke-linecap="round" opacity=".95"/>'
                    for y, w in ((190, 14), (150, 8)))
          + "".join(star(x, y, s, "#fff", i * .4, 3) for i, (x, y, s) in enumerate(((60, 30, 3), (150, 90, 2.4), (250, 28, 3), (540, 36, 3), (650, 80, 2.4), (740, 30, 3.4), (330, 210, 2.4), (480, 220, 2.4))))
          + f'<g {A("bob", 4)}><g transform="translate(400 70) rotate(36) scale(2.1)">' + use("wd", 0, 0, 1) + "</g></g>"
          + use("stp", 160, 60, 1.6, -10) + use("stp", 650, 60, 1.4, 14) + use("gem", 90, 130, 2) + use("gem", 710, 130, 2)
          + "".join(use("pt", x, y, 1.2, r) for x, y, r in ((200, 160, 30), (260, 90, -20), (560, 110, 60), (610, 190, 10), (330, 140, 100), (480, 160, -40)))
          + use("bu", 120, 190, 1.8) + use("bu", 690, 180, 1.4) + use("bu", 360, 40, .9) + use("bu", 470, 50, 1.2))

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    f'.av.fr-ma-ailes::before{{inset:-20%;border-radius:0;border:0;background:{sv(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;{FRAME_CSS}}}.fr-ma-ailes::after{{content:none}}',
    '.pfr.pf-ma-ruban{background:none;box-shadow:inset 0 0 26px #ff7ac822}'
    f'.pfr.pf-ma-ruban::before{{background:{sv(TOPGEM, "-52 -62 104 84")} 50% 0/150px 121px no-repeat;filter:drop-shadow(0 0 6px #ff7ac888) drop-shadow(0 3px 3px #2a0f55aa)}}'
    f'.pfr.pf-ma-ruban::after{{border:15px solid transparent;border-image:{BORDER} 30/15px round;'
    f'background:{sv(BOTTOM, "-6 -10 100 84")} bottom -6px right -6px/112px 94px no-repeat;filter:drop-shadow(0 0 4px #ff7ac866)}}',
    f'.pfx-ma-etoile::before{{background:{sv(SCENE, "0 0 300 300", "preserveAspectRatio=\'xMidYMax slice\'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-ma-etoile::after{{display:none}}',
    f'.banner.bn-ma-nuit{{background:{sv(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    f'.nf-ma-poussiere{{color:#ffe8f7;text-shadow:0 0 3px {PINK},0 0 10px {VIO},0 0 22px #ff7ac888;animation:ma-twinkle 4s ease-in-out infinite}}'
    '@keyframes ma-twinkle{0%,100%{filter:none}50%{filter:brightness(1.25)}}@media (prefers-reduced-motion:reduce){.nf-ma-poussiere{animation:none}}',
]
CURSOR = ('<defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff9c4"/><stop offset="1" stop-color="#ffc94d"/></linearGradient></defs>'
          '<g transform="rotate(-40 14 14)"><path d="M-0 3L0 3" /><path d="M12.4 15L15.6 15L15.6 27L12.4 27Z" fill="#e8a63a" stroke="#4a1f7a" stroke-width="1.6" stroke-linejoin="round"/>'
          '<path d="M14 0L17.5 6.5L24 7.5L19.3 12L20.5 18.5L14 15.3L7.5 18.5L8.7 12L4 7.5L10.5 6.5Z" fill="url(#s)" stroke="#8a4a10" stroke-width="1.8" stroke-linejoin="round"/>'
          '<path d="M14 13.5C9 10 11 7 14 9.5C17 7 19 10 14 13.5Z" fill="#ff5fb5" stroke="#4a1f7a" stroke-width="1"/></g>')


def spark(col, kind=0):
    if kind == 1:
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><path d="M10 17C1 10 3 3 10 6C17 3 19 10 10 17Z" fill="{col}" stroke="#4a1f7a" stroke-width="1.8" stroke-linejoin="round"/></svg>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><path d="M10 1Q10 10 19 10Q10 10 10 19Q10 10 1 10Q10 10 10 1Z" fill="{col}" stroke="#4a1f7a" stroke-width="1.4" stroke-linejoin="round"/></svg>'


PACK = {
    "css": "\n".join(CSS),
    "curs": {"ma-baguette": [CURSOR, 14, 2]},
    "trails": {"ma-eclats": {"sprites": [spark("#ff9ad5"), spark("#c8a8ff"), spark("#fff"), spark("#ff5fb5", 1)], "size": [6, 12], "vx": [-.25, .25], "vy": [-.1, .3], "life": [500, 900]}},
    "labels": {"frame": [["ma-ailes", "Ailes de fée et nœud bijou"]], "pframe": [["ma-ruban", "Ruban enchanté"]],
               "effect": [["ma-etoile", "Étoile de la baguette"]], "banner": [["ma-nuit", "Nuit de magie étoilée"]],
               "name": [["ma-poussiere", "Poussière d'étoiles"]], "cur": [["ma-baguette", "Baguette étoilée"]], "trail": [["ma-eclats", "Éclats magiques"]]},
    "packs": {"starlight-magic": ["Magie étoilée", "Baguette étoile à cœur, ruban enchanté, cœur bijou et ailes de fée."]},
    "hero": {"magie": ["bn-ma-nuit", "Nouveau"]},
    "en": {"Ailes de fée et nœud bijou": "Fairy wings and jewel bow", "Ruban enchanté": "Enchanted ribbon", "Étoile de la baguette": "Wand star",
           "Nuit de magie étoilée": "Starlit magic night", "Poussière d'étoiles": "Stardust", "Baguette étoilée": "Star wand", "Éclats magiques": "Magic sparkles", "Nouveau": "New",
           "Baguette étoile à cœur, ruban enchanté, cœur bijou et ailes de fée.": "Heart star wand, enchanted ribbon, jewel heart and fairy wings."},
}

if __name__ == "__main__":
    write(PACK, "starlight-magic")
