"""Pack « Portails et champilunes » (collection portails) : portail magique, farfadets, champignons fluorescents, boule de cristal, chapeau étoilé.
Écrit packs/magic-portals.js. Créations originales. Lancer : .venv/Scripts/python.exe tools/pack_magic_portals.py
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, star, svg  # noqa: E402

PINK, BLUE, NIGHT, MINT, GOLD = "#ff5fd8", "#4fc8ff", "#1b1040", "#8dffc4", "#ffd978"
DEFS = ('<defs><radialGradient id="void"><stop offset="0" stop-color="#eefcff"/><stop offset=".22" stop-color="#6fd4ff"/>'
        '<stop offset=".6" stop-color="#6a30c8"/><stop offset="1" stop-color="#1b1040"/></radialGradient>'
        '<radialGradient id="ball" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="#e8f8ff"/><stop offset=".35" stop-color="#74c8ff"/>'
        '<stop offset=".8" stop-color="#6a30c8"/><stop offset="1" stop-color="#2a1166"/></radialGradient></defs>')


def spiral(turns, r0, r1, rot=0, steps=34):
    n = int(turns * steps)
    pts = []
    for i in range(n + 1):
        t = i / n
        a = math.radians(rot) + t * turns * 2 * math.pi
        r = r0 + (r1 - r0) * t
        pts.append(f"{r * math.cos(a):.1f} {r * math.sin(a):.1f}")
    return "M" + "L".join(pts)


def portal(cx, cy, r, k=1, spd=7, void=True):
    """Portail : cœur lumineux, deux spirales rose et bleue qui tournent, anneau pointillé en sens inverse."""
    g = f'<g transform="translate({cx} {cy}) scale(1 {k})">'
    if void:
        g += f'<circle r="{r}" fill="url(#void)"/>'
    g += (f'<g {A("spin", spd, "0px 0px", 0, "infinite", "linear")} fill="none" stroke-linecap="round">'
          f'<path d="{spiral(2.2, r * .08, r * .95)}" stroke="{BLUE}" stroke-width="{max(r * .05, 1.4):.1f}"/>'
          f'<path d="{spiral(2.2, r * .08, r * .95, 180)}" stroke="{PINK}" stroke-width="{max(r * .05, 1.4):.1f}"/></g>'
          f'<circle r="{r}" fill="none" stroke="{PINK}" stroke-width="{max(r * .12, 3):.1f}" opacity=".28"/>'
          f'<circle r="{r}" fill="none" stroke="#ffe0fa" stroke-width="{max(r * .035, 1.2):.1f}"/>'
          f'<circle r="{r * 1.1:.1f}" fill="none" stroke="{BLUE}" stroke-width="{max(r * .04, 1.2):.1f}" stroke-dasharray="{r * .25:.1f} {r * .14:.1f}" '
          f'{A("spin", spd * 1.6, "0px 0px", 0, "infinite reverse", "linear")}/></g>')
    return g


def sprite(x, y, s=1, c=MINT, d=0):
    """Farfadet lumineux : halo, deux ailes qui battent, petit corps et chapeau pointu."""
    wing = f'<ellipse cx="-5.5" cy="-2" rx="6" ry="2.4" transform="rotate(-28 -5.5 -2)" fill="#fff" opacity=".8" stroke="{BLUE}" stroke-width=".6"/>'
    return (f'<g transform="translate({x} {y}) scale({s})"><circle {A("tw", 1.6, delay=d)} r="10" fill="{c}" opacity=".4"/>'
            f'<g {A("flap", .35, "0px 0px", d)}>{wing}</g><g transform="scale(-1 1)"><g {A("flap", .35, "0px 0px", d)}>{wing}</g></g>'
            f'<path d="M-2.6 -3.4L0 -9L2.6 -3.4Z" fill="{PINK}" stroke="#7a1f6a" stroke-width=".5"/>'
            f'<circle cy="0" r="3" fill="#fff6e0" stroke="{c}" stroke-width=".8"/><circle cx="-1" cy="-.3" r=".5" fill="#2a1166"/><circle cx="1" cy="-.3" r=".5" fill="#2a1166"/>'
            f'<path d="M-2 3L0 7L2 3Z" fill="{c}" opacity=".8"/></g>')


def shroom(x, y, s=1, cap="#3fe0b0", glow=MINT, d=0):
    """Champilune : chapeau fluorescent à pois, pied clair, halo qui pulse."""
    return (f'<g transform="translate({x} {y}) scale({s})"><ellipse cy="-8" rx="17" ry="10" fill="{glow}" {A("glow", 2.4, delay=d)} opacity=".35"/>'
            f'<path d="M-3 0Q-4.5 -7 -3.5 -12H3.5Q4.5 -7 3 0Z" fill="#eafff4" stroke="#1d6b58" stroke-width="1"/>'
            f'<path d="M-12 -11Q-12 -26 0 -26Q12 -26 12 -11Q0 -8 -12 -11Z" fill="{cap}" stroke="#14513f" stroke-width="1.2" stroke-linejoin="round"/>'
            f'<path d="M-9 -17Q-6 -23 -1 -24" fill="none" stroke="#fff" stroke-width="1.4" stroke-linecap="round" opacity=".75"/>'
            f'<circle cx="-4" cy="-17" r="2" fill="#fff" opacity=".9"/><circle cx="5" cy="-20" r="1.6" fill="#fff" opacity=".9"/><circle cx="6" cy="-14.5" r="1.2" fill="#fff" opacity=".9"/>'
            f'<path d="M-12 -11Q0 -8 12 -11" fill="none" stroke="{glow}" stroke-width="1" opacity=".8"/></g>')


def ball(x, y, s=1):
    """Boule de cristal sur son socle, avec un petit tourbillon à l'intérieur."""
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M-12 0L-7 -6H7L12 0Z" fill="#3a1f8a" stroke="{GOLD}" stroke-width="1.2" stroke-linejoin="round"/>'
            f'<circle cy="-17" r="13" fill="url(#ball)" stroke="#d6f4ff" stroke-width="1"/>'
            f'<g {A("spin", 6, "0px -17px", 0, "infinite", "linear")}><path d="M0 -17m-2 0a2 2 0 1 1 4 0a5 5 0 1 1 -8 0a8 8 0 1 1 12 0" fill="none" stroke="#fff" stroke-width="1.1" opacity=".85"/></g>'
            f'<path d="M-8 -22Q-6 -28 -1 -29" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" opacity=".9"/>{star(7, -12, 2.2, "#fff", .5)}</g>')


def hat(x, y, s=1, rot=0):
    """Chapeau de magicien : cône plié, bord large, ruban doré, étoiles."""
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><path d="M-14 -2Q-5 -12 -2 -34Q6 -30 14 -36Q12 -30 8 -22Q12 -10 15 -2Z" fill="#3a1f8a" stroke="{PINK}" stroke-width="1.3" stroke-linejoin="round"/>'
            f'<path d="M-9 -9Q0 -5 10 -10L11 -4Q0 0 -10 -3Z" fill="{GOLD}" stroke="#a8721a" stroke-width=".8"/><rect x="-1.5" y="-9" width="4" height="5" rx=".8" fill="none" stroke="#7a4d0a" stroke-width=".8"/>'
            f'<ellipse cy="0" rx="22" ry="5.6" fill="#2a1470" stroke="{PINK}" stroke-width="1.3"/><ellipse cy="-.6" rx="16" ry="3.2" fill="#1b1040"/>'
            f'{star(-3, -24, 3, "#fff", .2)}{star(5, -16, 2.2, "#ffe6a8", .9)}{star(-8, -14, 1.8, "#bfe9ff", 1.5)}</g>')


# ── Décoration d'avatar : anneau de portail, chapeau, deux champilunes, farfadets en orbite
orbit = "".join(sprite(50 + 62 * math.cos(math.radians(a)), 50 + 62 * math.sin(math.radians(a)), .75, c, i * .4)
                for i, (a, c) in enumerate(((20, MINT), (140, "#ffd0f4"), (260, "#bfe9ff"))))
FRAME = (DEFS
         + f'<g {A("spin", 14, "50px 50px", 0, "infinite", "linear")}><circle cx="50" cy="50" r="56" fill="none" stroke="{PINK}" stroke-width="6" opacity=".25"/>'
           f'<circle cx="50" cy="50" r="56" fill="none" stroke="#ffe0fa" stroke-width="2" stroke-dasharray="26 8 5 8" stroke-linecap="round"/></g>'
         + f'<g {A("spin", 20, "50px 50px", 0, "infinite reverse", "linear")}><circle cx="50" cy="50" r="62" fill="none" stroke="{BLUE}" stroke-width="1.8" stroke-dasharray="3 9" stroke-linecap="round"/></g>'
         + f'<g {A("spin", 16, "50px 50px", 0, "infinite", "linear")}>{orbit}</g>'
         + hat(30, 3, .85, -16) + shroom(84, 108, .9, "#3fe0b0", MINT) + shroom(98, 100, .55, "#ff8fe0", "#ffb3ec", .7) + shroom(6, 104, .6, "#7fd0ff", BLUE, 1.1)
         + star(100, 14, 4, "#fff", .3) + star(-8, 58, 3, "#d6f4ff", 1.2))

# ── Cadre de profil : coins du haut (chapeau + boule de cristal à gauche, portail + farfadet à droite), champilunes en bas
LEFT = DEFS + hat(34, 52, 1.3, -10) + ball(76, 62, 1.1) + sprite(22, 14, .9, MINT) + star(60, 8, 3, "#fff", .4)
RIGHT = (DEFS + portal(56, 46, 34, .9, 8, True) + sprite(14, 22, .85, "#ffd0f4", .5) + star(98, 12, 3.4, "#fff", 1.1) + star(100, 76, 2.4, "#bfe9ff", .2))
GROUND = (DEFS + "".join(shroom(x, 34, s, c, g, i * .5) for i, (x, s, c, g) in
                         enumerate(((12, .8, "#3fe0b0", MINT), (44, .55, "#ff8fe0", "#ffb3ec"), (76, .7, "#7fd0ff", BLUE), (108, .5, "#3fe0b0", MINT)))))

# ── Effet de profil : portail qui s'ouvre, farfadets qui sortent, champilunes qui s'allument, puis portail discret
SCENE_KF = ("<style>@keyframes open{0%{transform:scale(0) rotate(-180deg);opacity:0}60%{opacity:1}100%{transform:scale(1) rotate(0)}}"
            "@keyframes out{0%{transform:translate(0,0) scale(.2);opacity:0}15%{opacity:1}100%{transform:translate(var(--dx),var(--dy)) scale(1);opacity:1}}"
            "@keyframes calm{0%,52%{opacity:1}100%{opacity:.3}}"
            "@keyframes light{0%{opacity:0;transform:scale(0)}100%{opacity:1;transform:scale(1)}}"
            "@keyframes shock{0%{transform:scale(.3);opacity:.9}100%{transform:scale(2.2);opacity:0}}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")


def fly(sx, sy, ex, ey, delay, c, s=1.1):
    return (f'<g style="--dx:{ex - sx}px;--dy:{ey - sy}px;animation:out 2.2s cubic-bezier(.3,.8,.3,1) {delay}s both">'
            f'<g {A("bob", 1.1, delay=delay)}>{sprite(sx, sy, s, c, delay)}</g></g>')


def grow(inner, x, y, delay):
    return f'<g style="transform-origin:{x}px {y}px;animation:light 1s cubic-bezier(.2,1.4,.4,1) {delay}s both">{inner}</g>'


SCENE = (DEFS + SCENE_KF
         + '<g style="animation:calm 5.5s ease-out forwards">'
         + f'<circle cx="150" cy="110" r="70" fill="none" stroke="{PINK}" stroke-width="3" style="transform-origin:150px 110px;animation:shock 1.6s ease-out 1s both"/>'
         + '<g style="transform-origin:150px 110px;animation:open 1.6s cubic-bezier(.2,.9,.3,1) both">' + portal(150, 110, 66, 1, 6) + '</g>'
         + fly(150, 110, 62, 70, 1.4, MINT) + fly(150, 110, 238, 58, 1.7, "#ffd0f4") + fly(150, 110, 210, 170, 2, "#bfe9ff", 1)
         + fly(150, 110, 96, 188, 2.3, MINT, .95) + fly(150, 110, 150, 30, 2.6, "#ffd0f4", .9)
         + grow(shroom(24, 296, 1.3, "#3fe0b0", MINT, 0) + shroom(58, 298, .8, "#ff8fe0", "#ffb3ec", .5), 40, 296, 2.8)
         + grow(shroom(276, 296, 1.4, "#7fd0ff", BLUE, .3) + shroom(244, 298, .85, "#3fe0b0", MINT, .8), 260, 296, 3.1)
         + grow(shroom(286, 200, .8, "#ff8fe0", "#ffb3ec", .2), 286, 200, 3.4)
         + "</g>")

# ── Bandeau : forêt nocturne, grand portail au centre, farfadets qui tournent, champilunes, boule de cristal, chapeau
BANNER_KF = "<style>@keyframes hover{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}</style>"


def tree(x, h, c="#140a33"):
    return (f'<path d="M{x - 7} 240Q{x - 4} {240 - h * .5} {x - 2} {240 - h}Q{x + 6} {240 - h * .5} {x + 8} 240Z" fill="{c}"/>'
            f'<ellipse cx="{x + 1}" cy="{240 - h}" rx="{h * .28:.0f}" ry="{h * .22:.0f}" fill="{c}"/>')


ring_a = "".join(sprite(400 + 118 * math.cos(math.radians(a)), 112 + 118 * math.sin(math.radians(a)) * .7, .9, c, i * .3)
                 for i, (a, c) in enumerate(((0, MINT), (90, "#ffd0f4"), (180, "#bfe9ff"), (270, MINT))))
BANNER = (DEFS + BANNER_KF + '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d0830"/><stop offset=".6" stop-color="#2d1670"/>'
          '<stop offset="1" stop-color="#1a6b8a"/></linearGradient><radialGradient id="aura"><stop offset="0" stop-color="#ff5fd8" stop-opacity=".55"/><stop offset="1" stop-color="#ff5fd8" stop-opacity="0"/></radialGradient></defs>'
          + '<rect width="800" height="240" fill="url(#sky)"/>'
          + "".join(star(x, y, s, "#fff", i * .37, 3) for i, (x, y, s) in enumerate(((50, 30, 2.6), (150, 70, 1.8), (230, 24, 2.2), (580, 28, 2.2), (680, 66, 1.8), (760, 30, 2.6), (110, 140, 1.6), (700, 130, 1.6))))
          + '<ellipse cx="400" cy="112" rx="190" ry="120" fill="url(#aura)"/>'
          + tree(40, 150) + tree(110, 110) + tree(700, 120) + tree(765, 160) + tree(205, 80, "#1a0e44") + tree(600, 90, "#1a0e44")
          + portal(400, 112, 78, 1, 9) + f'<g {A("spin", 18, "400px 112px", 0, "infinite", "linear")}>{ring_a}</g>'
          + '<path d="M0 222Q150 206 300 224T600 222T800 220V240H0Z" fill="#0f0a2a"/>'
          + shroom(30, 236, 1.6, "#3fe0b0", MINT) + shroom(80, 238, 1, "#ff8fe0", "#ffb3ec", .6) + shroom(150, 236, .9, "#7fd0ff", BLUE, 1)
          + shroom(330, 237, 1.1, "#ff8fe0", "#ffb3ec", .3) + shroom(470, 237, 1.2, "#7fd0ff", BLUE, .9) + shroom(610, 236, 1.2, "#3fe0b0", MINT, .2)
          + shroom(700, 238, .8, "#ff8fe0", "#ffb3ec", .5) + shroom(765, 236, 1.5, "#7fd0ff", BLUE, .8)
          + f'<g {A("bob", 3)}>' + ball(236, 232, 1.1) + "</g>" + hat(566, 232, 1.0, 12))

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    f'.av.fr-pt-portail::before{{inset:-20%;border-radius:0;border:0;background:{svg(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
    '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 5px #ff5fd877) drop-shadow(0 2px 3px #0008)}.fr-pt-portail::after{content:none}',
    f'.pfr.pf-pt-champilune{{box-shadow:inset 0 0 0 2px {PINK}99,inset 0 0 18px #4fc8ff33;background:none}}'
    f'.pfr.pf-pt-champilune::before{{background:{svg(LEFT, "0 0 100 80")} top 4px left 4px/100px 80px no-repeat,'
    f'{svg(RIGHT, "0 0 110 90")} top 4px right 4px/110px 90px no-repeat}}'
    f'.pfr.pf-pt-champilune::after{{background:{svg(GROUND, "0 0 120 40")} bottom left/120px 36px repeat-x;opacity:.6}}',
    f'.pfx-pt-ouverture::before{{background:{svg(SCENE, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-pt-ouverture::after{{display:none}}',
    f'.banner.bn-pt-foret{{background:{svg(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    f'.nf-pt-feerie{{color:#ffe3fa;text-shadow:0 0 4px {PINK},0 0 12px {PINK},0 0 22px #4fc8ffaa}}',
]
HAT_CUR = ('<g transform="rotate(-18 14 14)"><path d="M6 21Q11 17 12 5Q16 8 21 4Q20 9 18 13Q20 18 22 21Z" fill="#3a1f8a" stroke="#ff5fd8" stroke-width="1.3" stroke-linejoin="round"/>'
           '<path d="M8.5 18Q14 20 20 17.5L21 20Q14 22.5 7.5 20.5Z" fill="#ffd978"/><ellipse cx="14" cy="22" rx="12" ry="3.2" fill="#2a1470" stroke="#ff5fd8" stroke-width="1.3"/>'
           '<path d="M12 11l.8 1.8 1.8.8-1.8.8-.8 1.8-.8-1.8-1.8-.8 1.8-.8z" fill="#fff"/></g>')
SPARK = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><defs><radialGradient id="g"><stop offset="0" stop-color="COL" stop-opacity=".8"/><stop offset="1" stop-color="COL" stop-opacity="0"/></radialGradient></defs>'
         '<circle cx="10" cy="10" r="10" fill="url(#g)"/><path d="M10 1Q10 10 19 10Q10 10 10 19Q10 10 1 10Q10 10 10 1Z" fill="#fff"/></svg>')
PACK = {
    "css": "\n".join(CSS),
    "curs": {"pt-chapeau": [HAT_CUR, 12, 4]},
    "trails": {"pt-farfadets": {"sprites": [SPARK.replace("COL", c) for c in (PINK, BLUE, MINT)],
                                "size": [6, 11], "vx": [-.2, .2], "vy": [-.18, .1], "life": [450, 750]}},
    "labels": {"frame": [["pt-portail", "Portail enchanté"]], "pframe": [["pt-champilune", "Jardin de champilunes"]],
               "effect": [["pt-ouverture", "Ouverture du portail"]], "banner": [["pt-foret", "Forêt des portails"]],
               "name": [["pt-feerie", "Rose féerique"]], "cur": [["pt-chapeau", "Chapeau de magicien"]], "trail": [["pt-farfadets", "Poussière de farfadets"]]},
    "packs": {"magic-portals": ["Portails et champilunes", "Portails magiques, farfadets, champignons lumineux et boule de cristal."]},
    "hero": {"portails": ["bn-pt-foret", "Nouveau"]},
    "en": {"Portail enchanté": "Enchanted portal", "Jardin de champilunes": "Moonshroom garden", "Ouverture du portail": "Portal opening",
           "Forêt des portails": "Portal forest", "Rose féerique": "Fairy pink", "Chapeau de magicien": "Wizard hat",
           "Poussière de farfadets": "Sprite dust", "Nouveau": "New",
           "Portails magiques, farfadets, champignons lumineux et boule de cristal.": "Magic portals, glowing sprites, luminous mushrooms and a crystal ball."},
}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "magic-portals.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Généré par tools/pack_magic_portals.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(PACK, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
