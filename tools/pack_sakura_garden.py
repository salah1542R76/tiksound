"""Pack « Sakura Garden » v4 : carte de profil (jardin japonais au crépuscule, papier washi) et effet scénarisé
(un cerisier pousse, fleurit, perd ses pétales puis s'efface). Les autres objets du pack restent dessinés dans index.html.
Écrit packs/sakura-garden.js. Lancer : .venv/Scripts/python.exe tools/pack_sakura_garden.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4kit_b import (DRW, OUT, at, blur, cd, crm, f, fx_css, grain, lg, path, pcard_css, rg, sakura_defs, style, svg,  # noqa: E402
                     tree, use, write)

BARK = ("#1c0f14", "#3d2229", "#9a6b6e")
BARK_BACK = ("#6e5160", "#9c7d8c", "#c9a8b6")


def blossoms(p, tips, rnd_, per=(3, 5), spread=8, scale=(.8, 1.15), delay=0, pop=True):
    """Grappes de fleurs et de boutons au bout des rameaux ; chaque fleur éclot (échelle depuis 0) une à une."""
    g = ""
    for x, y, t, ang in tips:
        n = rnd_.randint(*per)
        for k in range(n):
            a = rnd_.uniform(0, 6.283)
            r = rnd_.uniform(0, spread)
            fx_, fy = x + r * math.cos(a), y + r * math.sin(a) * .8
            s = rnd_.uniform(*scale)
            kind = "bd" if rnd_.random() < .18 else "fl"
            dl = t + delay + k * .11 + rnd_.uniform(0, .25)
            rot = rnd_.uniform(0, 72) if kind == "fl" else ang + 90
            cls = f' class="b" style="animation-delay:{f(dl)}s"' if pop else ""
            g += f'<g transform="translate({f(fx_)} {f(fy)}) rotate({f(rot)}) scale({f(s)})"><use href="#{p}{kind}"{cls}/></g>'
    return g


# ── Effet : le cerisier ─────────────────────────────────────────────────────
def scene():
    p = "e"
    R = random.Random(11)
    kf = (DRW + OUT
          + "@keyframes bloom{0%{transform:scale(0) rotate(-50deg);opacity:0}55%{opacity:1}100%{transform:none;opacity:1}}"
          ".b{animation:bloom .7s cubic-bezier(.2,1.5,.4,1) both}"
          "@keyframes fall{0%{transform:translate(0,0);opacity:0}8%{opacity:1}80%{opacity:1}100%{transform:translate(var(--x),var(--y));opacity:0}}"
          "@keyframes flip{0%{transform:rotate(0) scaleX(1)}50%{transform:rotate(110deg) scaleX(-.3)}100%{transform:rotate(230deg) scaleX(1)}}"
          "@keyframes sway{0%{transform:translateX(-7px)}100%{transform:translateX(7px)}}"
          "@keyframes mist{0%{opacity:0;transform:translateX(18px)}35%{opacity:1}75%{opacity:.8}100%{opacity:0;transform:translateX(-26px)}}"
          "@keyframes ray{0%{opacity:0}40%{opacity:1}100%{opacity:0}}"
          "@keyframes sil{0%{opacity:0}100%{opacity:.26}}@keyframes breeze{0%,100%{transform:rotate(0)}50%{transform:rotate(-1.2deg)}}")
    d = ("<defs>" + sakura_defs(p) + sakura_defs("q", pale=True) + blur("b1", 1.3) + blur("b6", 9)
         + rg("mg", [(0, "#fff1f5", .85), (.6, "#fbd9e4", .35), (1, "#fbd9e4", 0)])
         + lg("rg", [(0, ("#fff4e6", 0)), (.5, ("#fff4e6", .22)), (1, ("#fff4e6", 0))], 0, 0, 1, 0)
         + rg("sm", [(0, "#fff", 1), (.5, "#fff", .6), (1, "#fff", 0)], cx=1, cy=0, r=.55)
         + '<mask id="cm"><rect width="300" height="300" fill="url(#sm)"/></mask>' + "</defs>" + style(kf))

    # arbre du fond : plus petit, pâle, flou (profondeur)
    back, btips = [], []
    tree("q", random.Random(5), (196, 304), -78, 46, 7, 4, .55, 80, back, btips, BARK_BACK)
    bg = "".join(s for _, s in sorted(back, key=lambda x: -x[0])) + blossoms("q", btips, random.Random(6), (2, 3), 7, (.7, 1), .1)
    # arbre principal : tronc depuis le bas à droite, penché vers la gauche
    main, tips = [], []
    end = tree(p, R, (268, 306), -104, 66, 15, 5, .2, 92, main, tips, BARK)
    mg = "".join(s for _, s in sorted(main, key=lambda x: -x[0]))
    # pied du tronc : racines et mousse qui apparaissent d'abord
    base = ('<g style="animation:fxin .5s ease-out both">' + '<ellipse cx="262" cy="303" rx="46" ry="7" fill="#1a0d12" opacity=".55" filter="url(#b1)"/>'
            + path("M248 304C254 298 258 296 262 290M286 304C280 299 276 296 272 290", stroke=BARK[1], w=4) + "</g>")
    fl = blossoms(p, tips, random.Random(12), (2, 4), 8, (.85, 1.2))
    tr = f'<g id="tr"><g style="transform-origin:268px 306px;{"transform-box:view-box;"}animation:breeze 5s ease-in-out 3s infinite">{base}{mg}{fl}</g></g>'

    g = '<g style="animation:fxout 1.3s ease-in 4.7s both">'
    # rayons de lumière douce depuis le haut droit
    g += "".join(f'<rect x="{x}" y="-40" width="{w}" height="420" fill="url(#rg)" transform="rotate(24 {x} 0)" style="animation:ray 3.6s ease-in-out {dl}s both"/>'
                 for x, w, dl in ((210, 40, .6), (262, 26, 1.1), (150, 22, 1.6)))
    g += f'<g filter="url(#b1)" opacity=".42">{bg}</g>'
    g += '<ellipse cx="200" cy="270" rx="120" ry="26" fill="url(#mg)" filter="url(#b6)" style="animation:mist 4.8s ease-in-out .1s both"/>'
    g += tr
    g += '<ellipse cx="250" cy="300" rx="110" ry="20" fill="url(#mg)" filter="url(#b6)" style="animation:mist 4.4s ease-in-out .5s both"/>'
    # pétales qui se détachent et tombent en se retournant (vent vers la gauche)
    PR = random.Random(21)
    src = [t for t in tips if t[0] > 120]
    for k in range(18):
        x, y, t, _ = PR.choice(src)
        dl = 2.2 + k * .09 + PR.uniform(0, .5)
        du = PR.uniform(1.9, 2.6)
        dx, dy = -PR.uniform(40, 110), PR.uniform(80, 170)
        s = PR.uniform(.7, 1.15)
        g += (f'<g transform="translate({f(x)} {f(y)})"><g style="--x:{f(dx)}px;--y:{f(dy)}px;animation:fall {f(du)}s cubic-bezier(.4,.1,.7,1) {f(dl)}s both">'
              f'<g style="animation:sway {f(PR.uniform(.8, 1.3))}s ease-in-out {f(-PR.uniform(0, 1))}s infinite alternate">'
              f'<g style="animation:flip {f(PR.uniform(.9, 1.5))}s linear {f(-PR.uniform(0, 1))}s infinite">{use(p + "pt", 0, 0, s)}</g></g></g></g>')
    g += "</g>"
    # fin calme : la silhouette de la ramure reste, très pâle, en haut à droite
    g += f'<g mask="url(#cm)" style="opacity:0;animation:sil 1.4s ease-out 5s both"><use href="#tr"/></g>'
    return d + g, end


# ── Carte de profil : jardin japonais au crépuscule ──────────────────────────
def pagoda(x, y, s):
    g = ""
    w, h = 34, 15
    for k in range(5):
        ww = w * (1 - k * .14)
        yy = y - k * h
        g += path(f"M{f(x - ww / 2 - 6)} {f(yy)}Q{f(x)} {f(yy - 6)} {f(x + ww / 2 + 6)} {f(yy)}L{f(x + ww / 2 + 9)} {f(yy - 3)}Q{f(x)} {f(yy - 11)} {f(x - ww / 2 - 9)} {f(yy - 3)}Z", "#241a26")
        g += f'<rect x="{f(x - ww / 2 + 4)}" y="{f(yy + 0)}" width="{f(ww - 8)}" height="{f(h - 5)}" fill="#2c2030"/>'
        if k < 4:
            g += f'<rect x="{f(x - 2)}" y="{f(yy + 3)}" width="4" height="5" fill="#ffc77a" opacity=".85"/>'
    g += path(f"M{f(x)} {f(y - 5 * h + 4)}V{f(y - 5 * h - 18)}", stroke="#241a26", w=1.6)
    g += "".join(f'<circle cx="{f(x)}" cy="{f(y - 5 * h - 2 - i * 4)}" r="1.6" fill="#241a26"/>' for i in range(4))
    return f'<g transform="translate({f(x)} {f(y)}) scale({s}) translate({f(-x)} {f(-y)})">{g}</g>'


def bridge(x0, x1, y):
    m = (x0 + x1) / 2
    g = path(f"M{x0} {y}Q{m} {y - 44} {x1} {y}L{x1} {y + 5}Q{m} {y - 38} {x0} {y + 5}Z", "#b7372a", "#5a1410", .8)
    g += path(f"M{x0} {y - 12}Q{m} {y - 56} {x1} {y - 12}", stroke="#d24a35", w=2.2)
    g += path(f"M{x0 + 1} {y - 13}Q{m} {y - 57} {x1 - 1} {y - 13}", stroke="#f5a07f", w=.6, extra='opacity=".8"')
    for i in range(1, 8):
        t = i / 8
        px = x0 + (x1 - x0) * t
        py = y - 44 * 2 * t * (1 - t) * 1
        g += path(f"M{f(px)} {f(py - 12 + 1)}V{f(py + 2)}", stroke="#8f2a1f", w=1.6)
    g += "".join(f'<circle cx="{f(x)}" cy="{f(y - 14)}" r="2" fill="#e8b04a"/>' for x in (x0 + 1, x1 - 1))
    return g


def lantern(x, y):
    g = f'<rect x="{x - 3}" y="{y - 22}" width="6" height="22" fill="#4a4448"/>'
    g += path(f"M{x - 12} {y - 22}H{x + 12}L{x + 9} {y - 26}H{x - 9}Z", "#5a5358")
    g += f'<rect x="{x - 7}" y="{y - 37}" width="14" height="11" fill="#4f484d"/><rect x="{x - 4}" y="{y - 35}" width="8" height="7" fill="#ffcf86"/>'
    g += path(f"M{x - 15} {y - 37}Q{x} {y - 46} {x + 15} {y - 37}Z", "#5a5358") + f'<circle cx="{x}" cy="{y - 45}" r="2.4" fill="#5a5358"/>'
    g += f'<circle cx="{x}" cy="{y - 31}" r="14" fill="#ffcf86" opacity=".18" filter="url(#c4)"/>'
    return g


def corner_branch(p, rnd_, root, ang, L, w, depth, n_per=(3, 4)):
    out, tips = [], []
    tree(p, rnd_, root, ang, L, w, depth, 0, 1e9, out, tips, ("#140a0e", "#2a161c", "#6e4a50"), static=True)
    strokes = "".join(s for _, s in sorted(out, key=lambda x: -x[0]))
    return strokes + blossoms(p, tips, rnd_, n_per, 7, (.9, 1.3), pop=False)


def top_scene():
    p = "c"
    d = ("<defs>" + sakura_defs(p) + blur("c2", 2) + blur("c4", 5) + blur("c9", 10)
         + lg("sky", [(0, "#16203a"), (.38, "#3a4466"), (.7, "#b9837f"), (1, "#f0b994")])
         + lg("mtn", [(0, "#7b7f9e"), (1, "#a49aac")]) + lg("pond", [(0, "#2a2a40"), (1, "#121424")])
         + rg("sun", [(0, "#fff3dc", 1), (.5, "#ffd9b0", .5), (1, "#ffd9b0", 0)])
         + "</defs>" + style("@keyframes dr{0%{transform:translateX(-10px)}100%{transform:translateX(10px)}}@keyframes sh{0%,100%{opacity:.35}50%{opacity:.8}}"))
    g = '<rect width="440" height="240" fill="url(#sky)"/>'
    R = random.Random(4)
    g += "".join(f'<circle cx="{R.randint(0, 440)}" cy="{R.randint(4, 70)}" r="{R.choice((.5, .7, .9))}" fill="#fff" opacity="{R.choice((.35, .6))}"/>' for _ in range(22))
    g += '<circle cx="300" cy="150" r="60" fill="url(#sun)"/><circle cx="300" cy="150" r="17" fill="#fff1dc" opacity=".9"/>'
    # mont lointain et sa neige
    g += path("M70 196L176 112Q192 100 208 112L330 196Z", "url(#mtn)", extra='opacity=".85"')
    g += path("M162 124L176 112Q192 100 208 112L222 124L210 120L200 128L190 119L180 127L172 121Z", "#eee8f0", extra='opacity=".9"')
    g += '<rect x="0" y="150" width="440" height="40" fill="#e8c4b8" opacity=".35" filter="url(#c9)"/>'
    # collines moyennes, pagode, arbres lointains
    g += path("M0 200C60 170 120 176 170 188C230 168 300 160 360 172C400 178 420 170 440 172V240H0Z", "#3c3346")
    g += pagoda(352, 176, 1)
    g += "".join(f'<g transform="translate({x} {y})" opacity=".85">' + path(crm([(-16, 0), (-14, -9), (-6, -16), (4, -15), (13, -8), (16, 0)]), "#d48aa3") + path(crm([(-11, -2), (-8, -10), (2, -12), (10, -5), (10, 0)]), "#e9a9bd") + path("M0 0V9", stroke="#3c3346", w=2) + "</g>"
                 for x, y in ((40, 188), (68, 192), (262, 182), (418, 170)))
    g += '<rect x="0" y="186" width="440" height="20" fill="#f1c9c4" opacity=".28" filter="url(#c4)" ' + 'style="animation:dr 14s ease-in-out infinite alternate"/>'
    # étang, pont et leurs reflets
    g += '<rect y="204" width="440" height="36" fill="url(#pond)"/>'
    g += f'<g opacity=".3" transform="translate(0 412) scale(1 -1)">{bridge(150, 270, 206)}</g>'
    g += '<g opacity=".45">' + "".join(f'<rect x="{300 - w / 2}" y="{208 + k * 5}" width="{w}" height="1.4" rx=".7" fill="#ffe2c2" style="animation:sh {2.4 + k * .5}s ease-in-out {-k * .7}s infinite"/>' for k, w in enumerate((70, 52, 36, 22, 12))) + "</g>"
    g += bridge(150, 270, 206)
    g += lantern(96, 210)
    # branches de cerisier au premier plan, depuis les coins hauts
    g += corner_branch(p, random.Random(31), (446, -6), 160, 64, 7, 4)
    g += corner_branch(p, random.Random(33), (-6, -4), 22, 52, 6, 3, (2, 3))
    return d + g


def petal_tile():
    p = "t"
    R = random.Random(8)
    g = "<defs>" + sakura_defs(p) + "</defs>"
    for k in range(7):
        g += use(p + "pt", R.uniform(10, 210), R.uniform(10, 290), R.uniform(.7, 1.2), R.uniform(0, 360), 'opacity=".75"')
    return svg(g, "0 0 220 300")


def washi():
    """Papier washi sombre : fibres longues + grain + quelques paillettes d'or."""
    R = random.Random(2)
    g = ("<defs>" + grain("w1", ".05", 3, .07, (1, .85, .9), 4).replace("fractalNoise", "fractalNoise' stitchTiles='stitch")
         + grain("w2", ".8", 2, .07, (1, 1, 1), 9).replace("fractalNoise", "fractalNoise' stitchTiles='stitch") + "</defs>")
    g += '<rect width="240" height="240" filter="url(#w1)"/><rect width="240" height="240" filter="url(#w2)"/>'
    g += "".join(f'<path d="M0 0l{f(R.uniform(1, 3))} {f(R.uniform(-1, 1))}l{f(R.uniform(-1, 1))} {f(R.uniform(1, 2.4))}Z" transform="translate({R.randint(0, 236)} {R.randint(0, 236)})" fill="#d9b46a" opacity="{R.choice((.35, .5, .7))}"/>' for _ in range(9))
    return svg(g, "0 0 240 240")


def corner_detail():
    """Bas droite : rameau fleuri et sceau rouge (motif de fleur, sans texte)."""
    p = "d"
    g = "<defs>" + sakura_defs(p) + "</defs>"
    g += path("M150 118C130 104 110 96 84 92M118 101C112 88 104 80 94 74M104 96C96 102 88 104 76 104", stroke="#5e3a42", w=2.6)
    g += path("M150 118C130 104 110 96 84 92", stroke="#8a5a5e", w=.7, extra='opacity=".7" transform="translate(-.6 -1.2)"')
    for x, y, s, r in ((84, 92, 1.5, 10), (95, 74, 1.2, 40), (76, 104, 1.25, 20), (108, 92, 1.05, 50)):
        g += use(p + "fl", x, y, s, r)
    g += use(p + "bd", 122, 100, 1.2, -60) + use(p + "bd", 88, 82, 1, -110)
    g += '<rect x="122" y="40" width="22" height="22" rx="4" fill="#b8322a" opacity=".9" transform="rotate(-6 133 51)"/>'
    g += '<g transform="translate(133 51) rotate(-6)" fill="none" stroke="#f6d7cf" stroke-width="1.3">' + "".join(f'<path d="M0 -1.5Q-3 -6 0 -7.5Q3 -6 0 -1.5" transform="rotate({a})"/>' for a in range(0, 360, 72)) + "</g>"
    return svg(g, "0 0 160 130")


def build():
    sc, end = scene()
    print("arbre terminé à", round(end, 2), "s")
    css = [
        fx_css("sk-petales", sc, "0 0 300 300", "xMaxYMax slice"),
        pcard_css("sk-jardin",
                  f"{corner_detail()} right 2px bottom 0/184px 150px no-repeat,{washi()} 0 0/240px 240px,radial-gradient(120% 70% at 85% 100%,#3a1a28,#0000 70%),linear-gradient(#1b1520,#120e15)",
                  top_scene(), "0 0 440 240",
                  after=f"top:-300px;background:{petal_tile()} 0 0/220px 300px repeat",
                  after_anim="skpd 22s linear infinite",
                  kf="@keyframes skpd{from{transform:translate(0,0)}to{transform:translate(-60px,300px)}}"),
    ]
    return {
        "css": "\n".join(css),
        "labels": {"pcard": [["sk-jardin", "Jardin sakura"]], "effect": [["sk-petales", "Cerisier en fleurs"]]},
        "en": {"Jardin sakura": "Sakura garden", "Cerisier en fleurs": "Cherry tree in bloom"},
    }


if __name__ == "__main__":
    write("sakura-garden", "pack_sakura_garden.py", build())
