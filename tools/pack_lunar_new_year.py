"""Pack « Nouvel An lunaire » (collection lunaire) : lanternes rouges et or, pétards, carpes koï, enveloppes rouges, lotus. Écrit packs/lunar-new-year.js.

Créations originales. Lancer : .venv/Scripts/python.exe tools/pack_lunar_new_year.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, star, svg  # noqa: E402

RED, DRED, GOLD, LGOLD = "#d7191f", "#7a0c14", "#f7c948", "#ffe58a"

DEFS = ('<defs><linearGradient id="lb" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8a0b16"/><stop offset=".38" stop-color="#ef3128"/>'
        '<stop offset=".62" stop-color="#ff5b3a"/><stop offset="1" stop-color="#8a0b16"/></linearGradient>'
        '<radialGradient id="lg"><stop offset="0" stop-color="#ffd25a" stop-opacity=".85"/><stop offset=".5" stop-color="#ff7a2a" stop-opacity=".3"/><stop offset="1" stop-color="#ff5a2a" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="kg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff8a2a"/><stop offset=".5" stop-color="#fff1dc"/><stop offset="1" stop-color="#ffd2a0"/></linearGradient></defs>')


LT = (f'<g id="lt"><rect x="-6.5" y="-16" width="13" height="4.4" rx="1.6" fill="{GOLD}" stroke="#8a5a00" stroke-width=".9"/>'
      '<path d="M-6-12Q-18-6-18 2Q-18 11-6 15H6Q18 11 18 2Q18-6 6-12Z" fill="url(#lb)" stroke="#6e0a12" stroke-width="1.1"/>'
      f'<path d="M-6-12Q-10 2-6 15M0-12.5V15.5M6-12Q10 2 6 15" fill="none" stroke="{LGOLD}" stroke-width=".9" opacity=".85"/>'
      '<ellipse cx="-9" cy="-1" rx="1.8" ry="6" fill="#fff" opacity=".28"/>'
      f'<rect x="-6.5" y="14.6" width="13" height="4" rx="1.6" fill="{GOLD}" stroke="#8a5a00" stroke-width=".9"/>'
      f'<path d="M0 18.6V25" stroke="{GOLD}" stroke-width="1.4"/><circle cy="25.5" r="2.2" fill="{GOLD}" stroke="#8a5a00" stroke-width=".6"/>'
      f'<path d="M-3.2 27.5H3.2L4.4 40H-4.4Z" fill="{RED}" stroke="#6e0a12" stroke-width=".8"/><path d="M-1.6 28V40M0 28V40M1.6 28V40" stroke="{LGOLD}" stroke-width=".6" opacity=".8"/></g>')
KO = ('<g id="ko"><g ' + A("wag", 1.0, "-20px 0px", 0, "infinite alternate") + '><path d="M-19 0Q-30-10-40-8Q-34 0-40 8Q-30 10-19 0Z" fill="#ff7a22" stroke="#9a3a00" stroke-width=".9" stroke-linejoin="round"/>'
      '<path d="M-26 0Q-33-3-37-5M-26 0H-36M-26 0Q-33 3-37 5" stroke="#ffd2a0" stroke-width=".6" fill="none" opacity=".8"/></g>'
      '<path d="M-20 0Q-10-9 8-6Q20-3 26 0Q20 3 8 6Q-10 9-20 0Z" fill="url(#kg)" stroke="#9a3a00" stroke-width=".9" stroke-linejoin="round"/>'
      '<path d="M-12-3Q-4-8 4-5Q-2-1-12-3Z" fill="#e6392b"/><ellipse cx="9" cy="-3" rx="4" ry="2" fill="#ff7a22"/><circle cx="-6" cy="3" r="1.5" fill="#222"/><circle cx="2" cy="4" r="1" fill="#222"/>'
      '<path d="M-4-7Q2-14 11-6Z" fill="#ff7a22" stroke="#9a3a00" stroke-width=".8" stroke-linejoin="round"/>'
      '<path d="M8 4Q2 12-4 10Q0 6 4 3Z" fill="#ffb066" stroke="#9a3a00" stroke-width=".7" stroke-linejoin="round"/>'
      '<path d="M15-4Q17 0 15 4" fill="none" stroke="#9a3a00" stroke-width=".8"/><circle cx="20" cy="-1.2" r="1.3" fill="#111"/>'
      '<path d="M25 1Q29 3 28 7M25 1Q30 1 31 4" fill="none" stroke="#ffd2a0" stroke-width=".8" stroke-linecap="round"/></g>')
LO = ('<g id="lo"><ellipse cx="0" cy="4" rx="26" ry="6" fill="#1f7a4a" stroke="#0e4a2a" stroke-width="1"/><path d="M0 4L-20 2M0 4L20 2" stroke="#4fc07a" stroke-width=".7" opacity=".7"/><g '
      + A("glow", 3.2) + '>' + "".join(f'<path transform="rotate({a})" d="M0 0Q-7-9 0-22Q7-9 0 0Z" fill="#ff8fb0" stroke="#b8305a" stroke-width=".8" stroke-linejoin="round"/>' for a in (-62, 62, -34, 34))
      + "".join(f'<path transform="rotate({a})" d="M0 0Q-8-8 0-23Q8-8 0 0Z" fill="#ffc2d6" stroke="#b8305a" stroke-width=".8" stroke-linejoin="round"/>' for a in (-16, 16, 0))
      + f'<path d="M-3 -3Q0-8 3-3Z" fill="{GOLD}"/></g></g>')
DEFS = DEFS.replace('</defs>', LT + LO + '</defs>')
KDEF = '<defs>' + KO + '</defs>'


def lantern(x, y, s=1, cord=0, dur=3.4, d=0, glow=.8, lit="", sway=True):
    """Lanterne suspendue (forme partagée #lt) ; `cord` = longueur de la corde au-dessus, `lit` = style d'allumage."""
    parts = (f'<circle cy="2" r="27" fill="url(#lg)" opacity="{glow}" {lit or A("glow", 2.6, delay=d)}/>' if glow else "")
    if cord:
        parts += f'<path d="M0 -{cord + 15}V-15" stroke="{GOLD}" stroke-width="1.6"/>'
    parts += '<use href="#lt"' + (f' {lit}' if lit and not glow else "") + '/>'
    inner = f'<g {A("sway", dur, "0px -16px", d, "infinite alternate")}>{parts}</g>' if sway else parts
    return f'<g transform="translate({x} {y}) scale({s})">{inner}</g>'


def koi(x, y, s=1, rot=0, wag=1.1, d=0, flip=False):
    f = " scale(-1 1)" if flip else ""
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s}){f}"><use href="#ko"/></g>'


def lotus(x, y, s=1, d=0):
    return f'<g transform="translate({x} {y}) scale({s})"><use href="#lo"/></g>'


def crackers(x, y, n=5, s=1):
    """Chapelet de pétards rouges à capuchons dorés et mèche qui étincelle."""
    out = f'<g transform="translate({x} {y}) scale({s})"><path d="M0 0V{n * 15 + 6}" stroke="{GOLD}" stroke-width="1.6"/>'
    for i in range(n):
        out += (f'<g transform="translate(0 {6 + i * 15}) rotate({-12 if i % 2 else 12})"><rect x="-4" y="0" width="8" height="15" rx="1.8" fill="{RED}" stroke="#6e0a12" stroke-width=".9"/>'
                f'<rect x="-4" y="0" width="8" height="2.6" fill="{GOLD}"/><rect x="-4" y="12.4" width="8" height="2.6" fill="{GOLD}"/><path d="M-1.4 4V11" stroke="#ff8a7a" stroke-width="1" opacity=".7"/></g>')
    return out + f'<path d="M0 {n * 15 + 6}q3 6 -1 10" fill="none" stroke="#c9a56a" stroke-width="1.2"/>' + star(-1, n * 15 + 17, 5, "#fff3b0", 0, 1.1) + "</g>"


def envelope(x, y, s=1, rot=0):
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><rect x="-13" y="-17" width="26" height="34" rx="2.4" fill="{RED}" stroke="#6e0a12" stroke-width="1.2"/>'
            f'<path d="M-13-17Q0 2 13-17" fill="#b5121a" stroke="#6e0a12" stroke-width="1"/><circle cy="-2.4" r="5.4" fill="{GOLD}" stroke="#8a5a00" stroke-width=".9"/>'
            f'<path d="M-2-2.4H2M0-4.6V-.2" stroke="#8a5a00" stroke-width="1"/><path d="M-9 8H9M-9 12H9" stroke="{LGOLD}" stroke-width=".9" opacity=".7"/></g>')


def burst(cx, cy, r, c1, c2, rays=14, style=""):
    out = f'<g transform="translate({cx} {cy})"><g {style}>'
    for i in range(rays):
        a = i * 360 / rays
        l = r if i % 2 else r * .72
        c = c1 if i % 2 else c2
        out += (f'<g transform="rotate({a})"><path d="M{r * .3:.0f} 0L{l:.0f} 0" stroke="{c}" stroke-width="2.2" stroke-linecap="round"/>'
                f'<circle cx="{l + 4:.0f}" r="2.4" fill="{c}"/></g>')
    return out + f'<circle r="{r * .16:.0f}" fill="#fff"/></g></g>'


# ── Décoration d'avatar : deux lanternes suspendues, carpe koï sous l'avatar, lotus, étincelles
FRAME = (DEFS + KDEF
         + f'<path d="M24 120Q50 126 76 120" fill="none" stroke="{GOLD}" stroke-width="1.2" opacity=".5" {A("glow", 3)}/>'
         + lantern(2, 22, 1.05, 36, 3.6, 0) + lantern(100, 26, .88, 40, 3.2, 1.2)
         + f'<g {A("bob", 3.4)}>' + koi(50, 111, .95, 0, 1.0) + "</g>"
         + lotus(102, 90, .8, .5) + lotus(-4, 94, .62, 1.4)
         + star(112, 56, 4, "#fff3b0", .3) + star(-10, 60, 3.4, "#fff3b0", 1.1) + star(76, -12, 3.6, "#fff3b0", .8))

# ── Cadre de profil : trois lanternes en haut à gauche, pétards et lotus en haut à droite, enveloppe et lotus en bas à droite
TOPL = (DEFS + f'<path d="M-4 4H92" stroke="{GOLD}" stroke-width="3.4" stroke-linecap="round"/><path d="M-4 4H92" stroke="#8a5a00" stroke-width=".8" stroke-dasharray="3 5"/>'
        + lantern(14, 20, 1.2, 4, 3.8, 0) + lantern(48, 17, .95, 2, 3.2, 1) + lantern(78, 21, 1.1, 5, 4.2, 2)
        + star(32, 50, 3.6, "#fff3b0", .4) + star(64, 56, 3, "#fff3b0", 1.2))
TOPR = (DEFS + f'<path d="M30 4H100" stroke="{GOLD}" stroke-width="3.4" stroke-linecap="round"/>'
        + f'<g {A("sway", 3.4, "58px 4px", 0, "infinite alternate")}>' + crackers(58, 4, 5, 1.05) + "</g>" + f'<g {A("sway", 4, "88px 4px", 1.5, "infinite alternate")}>' + crackers(88, 4, 4, .9) + "</g>"
        + lotus(34, 64, .9, 0))
BOTR = (DEFS + envelope(56, 38, 1.0, -14) + envelope(36, 44, .8, 12) + lotus(80, 44, .6, .8)
        + f'<circle cx="56" cy="30" r="14" fill="url(#lg)" opacity=".5"/>')

# ── Effet de profil : lanternes qui s'allument, feux d'artifice, deux carpes qui tournent, puis lanternes calmes
SCENE_KF = ("<style>@keyframes calm{0%,50%{opacity:1}100%{opacity:.32}}"
            "@keyframes warm{from{opacity:.3}to{opacity:1}}"
            "@keyframes drop{from{transform:translateY(-90px)}to{transform:none}}"
            "@keyframes bloom{0%{transform:scale(.1);opacity:0}15%{opacity:1}70%{opacity:1}100%{transform:scale(1.15);opacity:0}}"
            "@keyframes turn{0%{transform:rotate(0);opacity:0}12%{opacity:1}82%{opacity:1}100%{transform:rotate(600deg);opacity:0}}"
            "@keyframes ring{0%,100%{opacity:.15}50%{opacity:.5}}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
LANTS = [(30, 46, .9), (90, 70, 1.1), (150, 52, 1.0), (210, 78, 1.15), (270, 50, .95)]
SCENE = (DEFS + KDEF + SCENE_KF
         + '<rect width="300" height="300" fill="#2a0408" opacity=".0"/>'
         + "".join(f'<g style="animation:calm 6s ease-out forwards"><g style="animation:drop .9s cubic-bezier(.3,1.3,.5,1) {.2 + i * .3:.2f}s both">'
                   f'<path d="M{x} 0V{h - 15 * s:.0f}" stroke="{GOLD}" stroke-width="1.6"/><g style="animation:warm .7s ease-out {.7 + i * .45:.2f}s both">'
                   + lantern(x, h, s, 0, 3 + i * .4, i * .5, glow=.9) + '</g></g></g>' for i, (x, h, s) in enumerate(LANTS))
         + "".join(f'<g style="animation:calm 6s ease-out forwards">{burst(cx, cy, r, c1, c2, 14, f"style=%22transform-origin:0 0;animation:bloom 1.5s ease-out {d}s both%22".replace("%22", chr(34)))}</g>'
                   for cx, cy, r, c1, c2, d in ((78, 128, 40, GOLD, "#ff6a4a", 2.3), (222, 118, 46, "#ff6a8a", LGOLD, 3.1), (150, 176, 36, LGOLD, "#ff8a3a", 3.8)))
         + f'<g transform="translate(150 218)"><ellipse rx="86" ry="86" fill="none" stroke="{GOLD}" stroke-width="1.4" stroke-dasharray="3 7" style="animation:ring 1.4s ease-in-out 1.6s 3 both"/>'
         + '<g style="animation:turn 5s cubic-bezier(.4,0,.5,1) 1.6s both">'
         + koi(86, 0, 1.05, 90, .6) + koi(-86, 0, 1.05, -90, .7, .3, True) + '</g></g>')

# ── Bandeau : nuit rouge, rangée de lanternes, feux d'artifice, mare aux carpes et lotus
BANNER_KF = ("<style>@keyframes bloom{0%{transform:scale(.1);opacity:0}12%{opacity:1}65%{opacity:1}100%{transform:scale(1.1);opacity:0}}"
             "@keyframes swimr{0%{transform:translateX(-120px)}100%{transform:translateX(920px)}}"
             "@keyframes ripple{0%{transform:scale(.3);opacity:.8}100%{transform:scale(1.6);opacity:0}}"
             "@keyframes shimmer{0%,100%{opacity:.2}50%{opacity:.7}}</style>")
TOPLANT = [(40, 40, .85), (112, 62, 1.0), (190, 38, .9), (272, 70, 1.1), (336, 44, .95), (400, 66, 1.6), (464, 44, .95), (528, 70, 1.1), (610, 38, .9), (688, 62, 1.0), (760, 40, .85)]
BANNER = ('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2c0509"/><stop offset=".55" stop-color="#6e0d17"/><stop offset="1" stop-color="#a3191f"/></linearGradient>'
          '<linearGradient id="pond" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a0a14"/><stop offset="1" stop-color="#12030a"/></linearGradient></defs>'
          + DEFS + KDEF + BANNER_KF
          + '<rect width="800" height="240" fill="url(#sky)"/>'
          + "".join(star(x, y, s, "#ffe9a0", i * .5, 3) for i, (x, y, s) in enumerate(((60, 120, 2.4), (140, 96, 1.8), (250, 130, 2), (560, 120, 2.2), (680, 100, 1.8), (750, 130, 2.4), (330, 118, 1.6), (480, 110, 1.6))))
          + burst(250, 96, 44, GOLD, "#ff6a4a", 14, 'style="transform-origin:0 0;animation:bloom 4.5s ease-out 0s infinite"')
          + burst(560, 88, 50, "#ff7a9a", LGOLD, 16, 'style="transform-origin:0 0;animation:bloom 5s ease-out -2s infinite"')
          + burst(400, 108, 38, LGOLD, "#ff8a3a", 12, 'style="transform-origin:0 0;animation:bloom 4s ease-out -3s infinite"')
          + f'<path d="M-4 6Q200 20 400 8T804 6" fill="none" stroke="{GOLD}" stroke-width="2.4"/>'
          + "".join(lantern(x, h, s, 0, 3 + (i % 4) * .6, i * .45, glow=.7) + f'<path d="M{x} 6V{h - 16 * s:.0f}" stroke="{GOLD}" stroke-width="1.4"/>' for i, (x, h, s) in enumerate(TOPLANT))
          + '<rect y="170" width="800" height="70" fill="url(#pond)"/><path d="M0 170H800" stroke="#ffb347" stroke-width="1" opacity=".5"/>'
          + "".join(f'<ellipse cx="{x}" cy="{y}" rx="34" ry="5" fill="none" stroke="{GOLD}" stroke-width="1.2" style="transform-origin:{x}px {y}px;animation:ripple 4s ease-out {-d}s infinite"/>'
                    for x, y, d in ((120, 200, 0), (330, 214, 1.5), (520, 198, 2.6), (700, 212, 3.3)))
          + "".join(f'<rect x="{x - w / 2}" y="{176 + i * 10}" width="{w}" height="2" rx="1" fill="#ffb347" style="animation:shimmer {2.4 + i * .5}s ease-in-out {-i * .6}s infinite"/>' for i, (x, w) in enumerate(((400, 120), (400, 80), (400, 46))))
          + '<g style="animation:swimr 16s linear infinite">' + koi(0, 200, 1.3, 0, .8) + koi(-60, 214, 1.0, 0, .9, .4) + '</g>'
          + '<g transform="translate(800 0) scale(-1 1)"><g style="animation:swimr 20s linear -8s infinite">' + koi(0, 192, 1.1, 0, .7, .2) + '</g></g>'
          + lotus(80, 204, 1.3, 0) + lotus(236, 218, 1.0, 1) + lotus(468, 220, 1.1, .5) + lotus(640, 206, 1.4, 1.5) + lotus(764, 222, .9, 2))

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    f'.av.fr-nl-lanterne::before{{inset:-20%;border-radius:0;border:0;background:{svg(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
    '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 5px #ffb34777) drop-shadow(0 2px 3px #0008)}.fr-nl-lanterne::after{content:none}',
    f'.pfr.pf-nl-fete{{box-shadow:inset 0 0 0 2px {GOLD}cc,inset 0 0 0 4px {DRED},inset 0 0 18px #d7191f44;background:none}}'
    f'.pfr.pf-nl-fete::before{{background:{svg(TOPL, "-6 -2 98 60")} top 2px left 4px/136px 83px no-repeat}}'
    f'.pfr.pf-nl-fete::after{{background:{svg(TOPR, "20 -2 84 100")} top 2px right 4px/92px 110px no-repeat,{svg(BOTR, "20 14 80 44")} bottom 4px right 6px/92px 50px no-repeat}}',
    f'.pfx-nl-veillee::before{{background:{svg(SCENE, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-nl-veillee::after{{display:none}}',
    f'.banner.bn-nl-etang{{background:{svg(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    f'.nf-nl-or{{color:#ffe58a;text-shadow:0 0 3px #d7191f,0 0 10px #d7191f,0 0 20px #f7c94888}}',
]
CURSOR = ('<defs><linearGradient id="lb" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8a0b16"/><stop offset=".4" stop-color="#ef3128"/><stop offset=".62" stop-color="#ff5b3a"/><stop offset="1" stop-color="#8a0b16"/></linearGradient></defs>'
          '<g transform="translate(14 8.5) rotate(-10) scale(.5)"><path d="M0-6V-14" stroke="#f7c948" stroke-width="2.2"/><rect x="-6.5" y="-6" width="13" height="4.4" rx="1.6" fill="#f7c948" stroke="#8a5a00" stroke-width="1.2"/>'
          '<path d="M-6-2Q-18 4-18 12Q-18 21-6 25H6Q18 21 18 12Q18 4 6-2Z" fill="url(#lb)" stroke="#6e0a12" stroke-width="1.4"/><path d="M-6-2Q-10 12-6 25M0-2.5V25.5M6-2Q10 12 6 25" fill="none" stroke="#ffe58a" stroke-width="1.1"/>'
          '<rect x="-6.5" y="24.6" width="13" height="4" rx="1.6" fill="#f7c948" stroke="#8a5a00" stroke-width="1.2"/><path d="M-3.2 29H3.2L4.4 38H-4.4Z" fill="#d7191f" stroke="#6e0a12" stroke-width="1"/></g>')
SPARK = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -10 20 20"><defs><radialGradient id="g"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="COL"/><stop offset="1" stop-color="COL" stop-opacity="0"/></radialGradient></defs>'
         '<circle r="9" fill="url(#g)"/><path d="M0-9Q0 0 9 0Q0 0 0 9Q0 0-9 0Q0 0 0-9Z" fill="#fff" opacity=".9"/></svg>')
PETAL = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -12 20 24"><path d="M0 10Q-8 0 0-10Q8 0 0 10Z" fill="#ffc2d6" stroke="#b8305a" stroke-width="1"/></svg>')
PACK = {
    "css": "\n".join(CSS),
    "curs": {"nl-lanterne": [CURSOR, 14, 2]},
    "trails": {"nl-etincelles": {"sprites": [SPARK.replace("COL", c) for c in (GOLD, "#ff5a3a", "#ffe58a")] + [PETAL],
                                 "size": [8, 15], "vx": [-.25, .25], "vy": [-.1, .25], "life": [550, 1000]}},
    "labels": {"frame": [["nl-lanterne", "Lanternes et koï"]], "pframe": [["nl-fete", "Guirlande de fête"]],
               "effect": [["nl-veillee", "Veillée des lanternes"]], "banner": [["nl-etang", "Étang aux lotus"]],
               "name": [["nl-or", "Or du Nouvel An"]], "cur": [["nl-lanterne", "Lanterne rouge"]], "trail": [["nl-etincelles", "Étincelles de fête"]]},
    "packs": {"lunar-new-year": ["Nouvel An lunaire", "Lanternes rouges et or, pétards, carpes koï, enveloppes rouges et lotus."]},
    "hero": {"lunaire": ["bn-nl-etang", "Nouveau"]},
    "en": {"Lanternes et koï": "Lanterns and koi", "Guirlande de fête": "Festival garland", "Veillée des lanternes": "Lantern night", "Étang aux lotus": "Lotus pond",
           "Or du Nouvel An": "New Year gold", "Lanterne rouge": "Red lantern", "Étincelles de fête": "Festival sparks", "Nouveau": "New",
           "Lanternes rouges et or, pétards, carpes koï, enveloppes rouges et lotus.": "Red and gold lanterns, firecrackers, koi carp, red envelopes and lotus flowers."},
}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "lunar-new-year.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Généré par tools/pack_lunar_new_year.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(PACK, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
