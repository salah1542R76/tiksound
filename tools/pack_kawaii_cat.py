"""Pack « Chaton kawaii » v4 : carte de profil (royaume de nuages, chaton endormi, tricot) et effet scénarisé
(une pelote suspendue, un chaton surgit, la tape : le fil dessine un cœur). Les autres objets restent dans index.html.
Écrit packs/kawaii-cat.js. Lancer : .venv/Scripts/python.exe tools/pack_kawaii_cat.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4kit_b import DRW, OUT, at, blur, crm, f, fx_css, grain, lg, path, pcard_css, rg, style, svg, use, write  # noqa: E402
from v3kit_d import cloud, mass  # noqa: E402

OL = "#6b4a5e"          # contour teinté prune


def heart_d(s=1, cx=0, cy=0):
    return (f"M{f(cx)} {f(cy + 6 * s)}C{f(cx - 9 * s)} {f(cy - .5 * s)} {f(cx - 7 * s)} {f(cy - 8.5 * s)} {f(cx)} {f(cy - 4.6 * s)}"
            f"C{f(cx + 7 * s)} {f(cy - 8.5 * s)} {f(cx + 9 * s)} {f(cy - .5 * s)} {f(cx)} {f(cy + 6 * s)}Z")


def defs(p):
    d = lg(p + "fur", [(0, "#ffffff"), (.6, "#fbf3f6"), (1, "#ecdbe6")])
    d += lg(p + "ear", [(0, "#ffc2d4"), (1, "#ff8fb3")])
    d += rg(p + "yb", [(0, "#ffe3ec", 1), (.55, "#ff9fbf", 1), (1, "#d9578a", 1)], cx=.35, cy=.32, r=.75)
    d += lg(p + "hg", [(0, "#ffb3cc"), (1, "#ff4f86")])
    d += f'<clipPath id="{p}yc"><circle r="14"/></clipPath><clipPath id="{p}hc"><path d="{head_d()}"/></clipPath>'
    # pelote : boule, brins enroulés (arcs croisés), reflet
    strands = "".join(f'<ellipse rx="{rx}" ry="14.5" transform="rotate({a})" fill="none" stroke="{c}" stroke-width="1.1"/>'
                      for rx, a, c in ((5, 20, "#c94a7c"), (9, 20, "#ffd0df"), (12.5, 20, "#c94a7c"), (6, -60, "#ffd0df"), (10.5, -60, "#c94a7c"), (13.5, 75, "#ffd0df")))
    d += (f'<g id="{p}yarn"><circle r="14" fill="url(#{p}yb)"/><g clip-path="url(#{p}yc)" opacity=".85">{strands}</g>'
          f'<circle r="14" fill="none" stroke="#9c2f5c" stroke-width="1"/><ellipse cx="-5" cy="-6" rx="4" ry="2.4" fill="#fff" opacity=".7" transform="rotate(-30 -5 -6)"/></g>')
    d += (f'<g id="{p}ht"><path d="{heart_d()}" fill="url(#{p}hg)" stroke="#b83565" stroke-width=".7"/>'
          f'<ellipse cx="-3.6" cy="-3.4" rx="2" ry="1.2" fill="#fff" opacity=".85" transform="rotate(-35 -3.6 -3.4)"/></g>')
    return d


def head_d():
    """Tête ronde de chaton avec deux oreilles arrondies (centre 0, 0 ; ~64 × 56)."""
    return ("M-30 4C-31 -8 -28 -16 -24 -21L-27 -38Q-27 -42 -23 -40L-10 -29C-4 -31 4 -31 10 -29L23 -40Q27 -42 27 -38L24 -21"
            "C28 -16 31 -8 30 4C29 20 16 27 0 27C-16 27 -29 20 -30 4Z")


def kitten(p, eyes="open"):
    """Chaton (tête + pattes) : pelage crème, tache rousse, oreilles roses, joues, moustaches ; yeux ouverts brillants."""
    g = f'<path d="{head_d()}" fill="url(#{p}fur)" stroke="{OL}" stroke-width="1.4"/>'
    g += f'<g clip-path="url(#{p}hc)"><path d="M-34 -44L-6 -30C-10 -22 -18 -14 -34 -12Z" fill="#f5b07a" opacity=".9"/><path d="M8 -32C14 -30 18 -24 16 -18C22 -22 26 -28 26 -40Z" fill="#8a7a86" opacity=".55"/>'
    g += '<ellipse cx="0" cy="22" rx="26" ry="9" fill="#e6cfdc" opacity=".6"/></g>'
    g += f'<path d="M-24 -23L-24.5 -35L-14 -27Z" fill="url(#{p}ear)"/><path d="M24 -23L24.5 -35L14 -27Z" fill="url(#{p}ear)"/>'
    g += path("M-27 -38Q-27 -42 -23 -40", stroke="#fff", w=.8, extra='opacity=".8"')
    # yeux ouverts (animés : regardent la pelote) / yeux heureux
    g += (f'<g class="eo"><g class="lk"><ellipse cx="-11" cy="2" rx="5" ry="6" fill="#3a2838"/><ellipse cx="11" cy="2" rx="5" ry="6" fill="#3a2838"/>'
          '<circle cx="-12.6" cy="-.6" r="2.1" fill="#fff"/><circle cx="9.4" cy="-.6" r="2.1" fill="#fff"/><circle cx="-9.4" cy="4.4" r=".9" fill="#fff"/><circle cx="12.6" cy="4.4" r=".9" fill="#fff"/></g></g>')
    g += f'<g class="eh">' + path("M-16 3Q-11 -3 -6 3M6 3Q11 -3 16 3", stroke="#3a2838", w=1.8) + "</g>"
    g += '<ellipse cx="-19" cy="11" rx="5" ry="3" fill="#ff8fb3" opacity=".55"/><ellipse cx="19" cy="11" rx="5" ry="3" fill="#ff8fb3" opacity=".55"/>'
    g += path("M-1.8 8.4H1.8L0 10.4Z", "#ff7aa5", "#c94a7c", .5) + path("M0 10.4V12M-4 12.4Q-2 14.6 0 12.4Q2 14.6 4 12.4", stroke="#6b4a5e", w=.9)
    g += path("M-22 9L-34 6M-22 12L-34 13M22 9L34 6M22 12L34 13", stroke="#b49aab", w=.7)
    return g


def paw(p, x, y, r=0):
    g = path("M-8 6C-9 -4 -6 -9 0 -9C6 -9 9 -4 8 6Z", f"url(#{p}fur)", OL, 1.2)
    g += path("M-3 -8.6V-5M3 -8.6V-5", stroke=OL, w=.8)
    g += '<ellipse cx="0" cy="-1" rx="3" ry="2.2" fill="#ffb3c9"/>'
    return f'<g transform="translate({f(x)} {f(y)}) rotate({r})">{g}</g>'


# ── Effet : la pelote, le chaton, le cœur de laine ──────────────────────────
def scene():
    p = "k"
    kf = (DRW + OUT
          + "@keyframes drop{0%{transform:translateY(-120px)}55%{transform:translateY(6px)}75%{transform:translateY(-4px)}100%{transform:none}}"
          "@keyframes swing{0%{transform:rotate(0)}30%{transform:rotate(9deg)}46%{transform:rotate(-26deg)}62%{transform:rotate(16deg)}78%{transform:rotate(-8deg)}100%{transform:rotate(3deg)}}"
          "@keyframes up{0%{transform:translateY(110px)}100%{transform:none}}@keyframes away{to{transform:translateY(-150px)}}@keyframes down{0%{transform:none}100%{transform:translateY(120px)}}"
          "@keyframes swat{0%,100%{transform:none}35%{transform:translate(-6px,-46px) rotate(-30deg)}55%{transform:translate(-10px,-40px) rotate(-40deg)}}"
          "@keyframes look{0%{transform:none}40%{transform:translate(-2px,-2px)}70%{transform:translate(2px,-1px)}100%{transform:translate(-1px,-2px)}}"
          "@keyframes twitch{0%,100%{transform:none}50%{transform:rotate(-12deg)}}"
          "@keyframes hop{0%{transform:scale(0);opacity:0}50%{transform:scale(1.25);opacity:1}100%{transform:translateY(-12px) scale(1);opacity:1}}"
          "@keyframes fade{0%{opacity:1}100%{opacity:0}}@keyframes show{0%{opacity:0}100%{opacity:1}}@keyframes calm{0%{opacity:0}100%{opacity:.28}}"
          ".eo{animation:fade .2s 3.3s both}.eh{opacity:0;animation:show .2s 3.3s both}.lk{animation:look 2.4s ease-in-out .9s both}")
    d = "<defs>" + defs(p) + blur("b1", 1.2) + blur("b5", 6) + rg("pk", [(0, "#ffd6e4", .7), (1, "#ffd6e4", 0)]) + "</defs>" + style(kf)
    yx, yy = 232, 92
    g = '<g style="animation:fxout 1s ease-in 4.6s both">'
    # lueur rose douce derrière la scène
    g += '<ellipse cx="210" cy="160" rx="110" ry="90" fill="url(#pk)" style="animation:show 1s ease-out both"/>'
    # pelote suspendue à son fil (tombe, rebondit, se balance, puis remonte)
    ball = path(f"M0 -{yy + 30}V-14", stroke="#ff8fb3", w=1.4) + use(p + "yarn")
    g += (f'<g transform="translate({yx} {yy})"><g style="animation:drop 1s cubic-bezier(.3,.7,.4,1) .1s both, away .9s ease-in 4.2s forwards">'
          f'<g style="transform-origin:0px -{yy}px;animation:swing 3s ease-in-out 1.1s both">{ball}</g></g></g>')
    # le fil qui se déroule de la pelote et dessine un grand cœur, puis repart en boucle
    hd = ("M226 104C214 130 196 150 168 168C146 152 120 132 116 108C112 86 134 72 150 84C158 90 166 98 168 106"
          "C170 98 178 88 188 84C204 76 222 90 218 110C214 128 200 140 190 150C182 158 172 166 160 176C150 184 140 186 134 182")
    g += f'<path d="{hd}" pathLength="1" fill="none" stroke="#ff8fb3" stroke-width="2.2" class="dw" style="animation-duration:1.5s;animation-delay:2.1s"/>'
    g += f'<path d="{hd}" pathLength="1" fill="none" stroke="#fff" stroke-width=".7" stroke-opacity=".8" class="dw" style="animation-duration:1.5s;animation-delay:2.1s" transform="translate(-.6 -.7)"/>'
    for k, (x, y, s) in enumerate(((167, 128, 1.7), (134, 96, 1), (200, 98, 1.1), (150, 66, .75), (190, 62, .8), (112, 136, .7), (226, 132, .7))):
        g += f'<g transform="translate({x} {y})"><g style="animation:hop .7s cubic-bezier(.2,1.4,.4,1) {f(3.1 + k * .1)}s both">{use(p + "ht", 0, 0, s)}</g></g>'
    # chaton : surgit du bas à droite, suit la pelote des yeux, la tape, ferme les yeux de bonheur, redescend
    swat = f'<g style="animation:swat .8s ease-in-out 2s both">{paw(p, 18, 36, -8)}</g>'
    body = path("M-34 70C-36 44 -26 30 0 30C26 30 36 44 34 70Z", f"url(#{p}fur)", OL, 1.4)
    g += (f'<g transform="translate(250 236) scale(.82)"><g style="animation:up .8s cubic-bezier(.2,1.2,.4,1) .7s both, down .8s ease-in 4.1s forwards">'
          f'{body}{paw(p, -16, 36, 6)}<g style="transform-origin:0px 20px;animation:twitch .5s ease-in-out 1.5s 2">{kitten(p)}</g>{swat}</g></g>')
    g += "</g>"
    # fin calme : petite pelote et un cœur, suspendus en haut à droite
    g += (f'<g style="opacity:0;animation:calm 1.2s ease-out 5s both"><g transform="translate(270 70)">' + path("M0 -80V-9", stroke="#ffb3cc", w=1)
          + use(p + "yarn", 0, 0, .6) + use(p + "ht", 10, 9, .6) + "</g></g>")
    return d + g


# ── Carte de profil : royaume de nuages ─────────────────────────────────────
def sleeping_kitten(p):
    """Chaton roulé en boule, endormi (yeux en croissant), queue autour du corps."""
    g = path("M-30 8C-34 -6 -22 -18 -4 -18C18 -18 34 -8 32 6C30 16 16 20 0 20C-16 20 -28 16 -30 8Z", f"url(#{p}fur)", OL, 1.3)
    g += path("M30 4C38 10 30 22 10 22C-6 22 -18 20 -24 14", stroke=OL, w=7.6) + path("M30 4C38 10 30 22 10 22C-6 22 -18 20 -24 14", stroke="#fbf3f6", w=5.4)
    g += path("M-24 14C-28 12 -27 9 -23 10", stroke="#f5b07a", w=5)
    g += f'<g transform="translate(-14 -6) scale(.62)">{kitten(p).replace("class=" + chr(34) + "eo" + chr(34), "opacity=" + chr(34) + "0" + chr(34)).replace("class=" + chr(34) + "eh" + chr(34), "")}</g>'
    return g


def top_scene():
    p = "c"
    d = ("<defs>" + defs(p) + blur("c2", 2) + blur("c6", 6)
         + lg("sky", [(0, "#8fb8e8"), (.45, "#c9d6f2"), (.8, "#ffd3dc"), (1, "#ffe6d6")])
         + lg("cw", [(0, "#ffffff"), (1, "#f2e4f0")]) + lg("cs", [(0, "#d9c3df"), (1, "#c2a9cf")])
         + "</defs>" + style("@keyframes dr{0%{transform:translateX(-8px)}100%{transform:translateX(8px)}}"
                             "@keyframes zz{0%{transform:translate(0,0);opacity:0}30%{opacity:1}100%{transform:translate(10px,-18px);opacity:0}}"
                             "@keyframes bal{0%,100%{transform:translateY(0) rotate(-3deg)}50%{transform:translateY(-4px) rotate(3deg)}}"))
    g = '<rect width="440" height="240" fill="url(#sky)"/>'
    g += '<circle cx="70" cy="40" r="40" fill="#fff6e8" opacity=".45" filter="url(#c6)"/>'
    R = random.Random(9)
    g += "".join(f'<path d="M0 -3L.8 -.8L3 0L.8 .8L0 3L-.8 .8L-3 0L-.8 -.8Z" fill="#fff" transform="translate({R.randint(0, 440)} {R.randint(6, 90)}) scale({R.choice((.7, 1, 1.3))})" opacity=".8"/>' for _ in range(14))
    # nuages lointains (pâles, flous), moyens, proches
    g += f'<g opacity=".7" filter="url(#c2)">' + cloud(mass(-20, 460, 150, 18, 34, 3), "#f6eaf4", "#ffffff", None, 1.4) + "</g>"
    g += f'<g style="animation:dr 12s ease-in-out infinite alternate">' + cloud(mass(250, 430, 176, 18, 40, 6), "url(#cw)", "#ffffff", "url(#cs)", 2) + "</g>"
    g += cloud(mass(-30, 170, 196, 16, 36, 8), "url(#cw)", "#ffffff", "url(#cs)", 2)
    # chaton endormi sur le grand nuage, petits « z » en coeur
    g += at(334, 146, sleeping_kitten(p), 1.35)
    g += "".join(f'<g transform="translate({x} {y})"><g style="animation:zz 3.6s ease-out {dl}s infinite">{use(p + "ht", 0, 0, s)}</g></g>' for x, y, s, dl in ((364, 122, .5, 0), (372, 112, .38, -1.2), (356, 116, .32, -2.4)))
    # pelote sur un petit nuage, ballon cœur qui flotte
    g += cloud([(150, 120, 14), (168, 114, 17), (186, 121, 13)], "url(#cw)", "#fff", "url(#cs)", 1.6) + use(p + "yarn", 168, 100, .8)
    g += path("M140 104C150 112 158 110 168 104", stroke="#ff8fb3", w=1.2)
    g += f'<g transform="translate(232 56)"><g style="transform-origin:0px 40px;animation:bal 5s ease-in-out infinite">' + path("M0 10C-2 22 3 30 0 42", stroke="#9c7e92", w=.8) + use(p + "ht", 0, 0, 1.5) + "</g></g>"
    g += cloud(mass(120, 330, 222, 14, 30, 11), "url(#cw)", "#ffffff", "url(#cs)", 2)
    return d + g


def knit():
    """Tricot jersey sombre (mailles en V), en tuile."""
    v = "".join(f'<path d="M{x} {y}q2.6 3 3 7.4M{x + 6} {y}q-2.6 3 -3 7.4" stroke="{c}" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
                for i, (x, y) in enumerate((xx, yy) for yy in range(0, 32, 8) for xx in range(0, 24, 6)) for c in ("#2c2030",))
    hl = "".join(f'<path d="M{x + .6} {y + .6}q1.8 2 2.2 4.6" stroke="#4a3850" stroke-width=".8" fill="none"/>' for yy in range(0, 32, 8) for xx in range(0, 24, 6) for x, y in ((xx, yy),))
    return svg(f'<rect width="24" height="32" fill="#1e1622"/>{v}{hl}', "0 0 24 32")


def corner_detail():
    """Bas droite : traces de pattes qui montent et une queue de chat rayée qui dépasse et se balance."""
    p = "d"
    g = "<defs>" + defs(p) + "</defs>" + style("@keyframes tl{0%,100%{transform:rotate(-8deg)}50%{transform:rotate(10deg)}}")
    for k, (x, y, r) in enumerate(((20, 112, -30), (38, 100, -30), (48, 82, -36), (66, 72, -36))):
        g += f'<g transform="translate({x} {y}) rotate({r})" fill="#ffb3c9" opacity="{.35 + k * .12:.2f}"><ellipse cy="2" rx="3.6" ry="3"/><circle cx="-3.4" cy="-2.6" r="1.3"/><circle cx="-1.2" cy="-4.4" r="1.3"/><circle cx="1.2" cy="-4.4" r="1.3"/><circle cx="3.4" cy="-2.6" r="1.3"/></g>'
    tail = "M0 10C-8 -10 12 -26 2 -46C-6 -60 4 -76 20 -72"
    g += (f'<g transform="translate(116 132)"><g style="transform-origin:0 10px;animation:tl 4s ease-in-out infinite">'
          + path(tail, stroke=OL, w=15) + path(tail, stroke="#f5b07a", w=12.4)
          + path("M-5 -6l12 -3M3 -22l11 2M-4 -40l11 -4", stroke="#d9874e", w=3)
          + path("M2 -60C6 -70 12 -73 20 -72", stroke="#fff6f0", w=12) + path("M-3 0C-6 -12 5 -22 -1 -36", stroke="#ffd9b8", w=2, extra='opacity=".7"') + "</g></g>")
    g += use(p + "ht", 92, 44, .9)
    return svg(g, "0 0 140 130")


def heart_tile():
    p = "t"
    R = random.Random(5)
    g = "<defs>" + defs(p) + "</defs>"
    g += "".join(use(p + "ht", R.uniform(10, 190), R.uniform(10, 250), R.uniform(.5, .8), R.uniform(-20, 20), 'opacity=".35"') for _ in range(5))
    return svg(g, "0 0 200 260")


def build():
    css = [
        fx_css("ch-coeurs", scene(), "0 0 300 300", "xMaxYMid slice"),
        pcard_css("ch-nuages",
                  f"{corner_detail()} right 0 bottom 0/150px 140px no-repeat,radial-gradient(90% 60% at 100% 100%,#3a2236,#0000 70%),{knit()} 0 0/18px 24px",
                  top_scene(), "0 0 440 240",
                  after=f"bottom:-260px;background:{heart_tile()} 0 0/200px 260px repeat",
                  after_anim="chup 26s linear infinite",
                  kf="@keyframes chup{from{transform:translateY(0)}to{transform:translateY(-260px)}}"),
    ]
    return {
        "css": "\n".join(css),
        "labels": {"pcard": [["ch-nuages", "Royaume des nuages"]], "effect": [["ch-coeurs", "Cœur de laine"]]},
        "en": {"Royaume des nuages": "Cloud kingdom", "Cœur de laine": "Yarn heart"},
    }


if __name__ == "__main__":
    write("kawaii-cat", "pack_kawaii_cat.py", build())
