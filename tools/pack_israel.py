"""Pack « Israël » (collection Israël) : drapeau de tissu épais sur mât doré, couronne de lauriers, fanions, feux d'artifice peints.
Écrit packs/israel.js. Seulement le drapeau et ses couleurs (aucune personne, carte ni slogan).
Le moteur `build_flag_pack` sert aussi au pack Algérie.  Lancer : .venv/Scripts/python.exe tools/pack_israel.py
"""
import itertools
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, star  # noqa: E402
from decorations import svg as _svg  # noqa: E402


def svg(inner, vb, extra=""):
    """Comme decorations.svg, mais guillemets simples dans le dessin (un guillemet double coûte 3 caractères une fois encodé)."""
    return _svg(inner.replace('"', "'"), vb, extra.replace('"', "'"))


_N = itertools.count(1)
OL = "#0d1630"        # contour sombre teinté (réglé par pack)
GD = ""               # défs dorées (réglées par pack)


def uid(p="u"):
    return f"{p}{next(_N)}"


def r1(v):
    return f"{v:.1f}"


WV = ("<style>@keyframes wv{0%,100%{transform:translateY(calc(var(--a)*-1))}50%{transform:translateY(var(--a))}}"
      "@keyframes shd{0%,100%{opacity:0}50%{opacity:.16}}"
      "@keyframes spinr{to{transform:rotate(1turn)}}"
      "@keyframes floatup{0%{transform:translateY(0);opacity:0}15%{opacity:.8}85%{opacity:.8}100%{transform:translateY(-290px);opacity:0}}"
      "@keyframes sw2{0%{transform:rotate(-6deg)}100%{transform:rotate(6deg)}}"
      "@keyframes burst{0%{transform:scale(.1);opacity:0}12%{opacity:1}100%{transform:scale(1);opacity:0}}"
      "@keyframes rise{from{transform:translateY(190px)}to{transform:none}}"
      "@keyframes drop{0%{transform:translateY(-90px)}60%{transform:translateY(6px)}80%{transform:translateY(-2px)}100%{transform:none}}"
      "@keyframes calm{0%,50%{opacity:1}100%{opacity:.3}}@keyframes calm2{0%,50%{opacity:1}100%{opacity:.35}}@keyframes off4{0%,35%{opacity:1}100%{opacity:0}}@keyframes off{0%,55%{opacity:1}100%{opacity:0}}"
      "@keyframes lightson{from{opacity:0}to{opacity:1}}"
      "@keyframes pop{0%{transform:scale(0) rotate(-40deg);opacity:0}70%{transform:scale(1.12) rotate(4deg);opacity:1}100%{transform:scale(1) rotate(0);opacity:1}}</style>")

def gd():
    """Dégradés dorés et feuille de laurier réutilisable (à mettre une fois dans chaque dessin)."""
    return ('<defs><path id="lf" d="M0 0C5 -7.2 14 -7.2 20 0C14 7.2 5 7.2 0 0Z" stroke="'+OL+'" stroke-width="1.7" stroke-linejoin="round"/>'
            '<path id="lh" d="M0 0C5 -7.2 14 -7.2 20 0Z" fill="#fff" opacity=".4"/><linearGradient id="gp" x1="0" x2="1"><stop offset="0" stop-color="#fff2b0"/><stop offset=".45" stop-color="#f4bd34"/><stop offset="1" stop-color="#9a5c0a"/></linearGradient>'
      '<linearGradient id="gv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff2b0"/><stop offset=".5" stop-color="#f4bd34"/><stop offset="1" stop-color="#a8690d"/></linearGradient>'
      '<radialGradient id="gb" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fffbe0"/><stop offset=".4" stop-color="#f6c443"/><stop offset="1" stop-color="#a8690d"/></radialGradient></defs>')


def cloth(x, y, w, h, content, n=8, amp=1.6, dur=2.4, ol=1.8, left=False):
    """Drapeau de tissu : bandes verticales décalées (transform seulement), plis ombrés qui suivent la vague, ourlet, contour épais."""
    k = uid("f")
    sw = w / n
    per = max(w / 3.4, 6)
    shade = (f'<linearGradient id="{k}g" gradientUnits="userSpaceOnUse" x1="0" x2="{per:.1f}" spreadMethod="repeat">'
             '<stop offset="0" stop-color="#000" stop-opacity=".36"/><stop offset=".42" stop-color="#000" stop-opacity="0"/>'
             '<stop offset=".72" stop-color="#fff" stop-opacity=".24"/><stop offset="1" stop-color="#000" stop-opacity=".36"/></linearGradient>'
             f'<linearGradient id="{k}v" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".2"/><stop offset=".55" stop-color="#fff" stop-opacity="0"/>'
             '<stop offset="1" stop-color="#000" stop-opacity=".25"/></linearGradient>')
    body = (content(w, h) + f'<rect width="{w}" height="{h}" fill="url(#{k}g)"/><rect width="{w}" height="{h}" fill="url(#{k}v)"/>'
            f'<rect width="{ol * 1.5:.1f}" height="{h}" fill="#000" opacity=".3"/>'
            f'<path d="M{ol * 2.6:.1f} {ol * 1.6:.1f}V{h - ol * 1.6:.1f}" stroke="#fff" stroke-width=".5" stroke-dasharray="1.6 1.5" opacity=".55"/>'
            f'<rect x="{ol / 2:.2f}" y="{ol / 2:.2f}" width="{w - ol:.2f}" height="{h - ol:.2f}" fill="none" stroke="{OL}" stroke-width="{ol}" stroke-linejoin="round"/>')
    out = f'<defs>{shade}<g id="{k}">{body}</g>'
    out += "".join(f'<clipPath id="{k}c{i}"><rect x="{i * sw - .3:.2f}" y="{-amp * 3:.1f}" width="{sw + .6:.2f}" height="{h + amp * 6:.1f}"/></clipPath>' for i in range(n))
    out += f'</defs><g transform="translate({r1(x)} {r1(y)})">'
    for i in range(n):
        j = (n - 1 - i) if left else i
        a = amp * (.15 + .85 * j / max(n - 1, 1))
        d = f'{dur}s ease-in-out {-j * dur / n * .8:.2f}s infinite'
        out += (f'<g style="--a:{a:.2f}px;animation:wv {d}"><g clip-path="url(#{k}c{i})"><use href="#{k}"/></g></g>')
    return out + "</g>"


def gpole(x, y1, y2, r=1.5, ball=True):
    """Mât doré : tube ombré, contour sombre, boule de sommet avec reflet."""
    s = (f'<rect x="{r1(x - r)}" y="{r1(y1)}" width="{r1(2 * r)}" height="{r1(y2 - y1)}" rx="{r1(r)}" fill="url(#gp)" stroke="{OL}" stroke-width="{r * .75:.2f}"/>'
         f'<path d="M{r1(x - r * .35)} {r1(y1 + 2)}V{r1(y2 - 2)}" stroke="#fff" stroke-width="{r * .3:.2f}" opacity=".8" stroke-linecap="round"/>')
    if ball:
        s += (f'<rect x="{r1(x - r * 1.4)}" y="{r1(y1 - .2)}" width="{r1(r * 2.8)}" height="{r1(r * 1.2)}" rx="{r1(r * .5)}" fill="url(#gp)" stroke="{OL}" stroke-width="{r * .6:.2f}"/>'
              f'<circle cx="{r1(x)}" cy="{r1(y1 - r * 1.3)}" r="{r1(r * 2.1)}" fill="url(#gb)" stroke="{OL}" stroke-width="{r * .75:.2f}"/>'
              f'<circle cx="{r1(x - r * .7)}" cy="{r1(y1 - r * 2)}" r="{r1(r * .7)}" fill="#fff" opacity=".9"/>')
    return s


def leaf(x, y, ang, L, fill):
    return (f'<g transform="translate({r1(x)} {r1(y)}) rotate({r1(ang)}) scale({L / 20:.2f})"><use href="#lf" fill="{fill}"/><use href="#lh"/></g>')


def branch(cx, cy, th0, th1, n, R, L, leafc, ol=1.5):
    """Branche de laurier le long d'un arc (angles en degrés, sens horaire à l'écran) : deux rangs de feuilles, plus petites vers la pointe."""
    base, light = leafc
    dr = 1 if th1 > th0 else -1
    pts = [(cx + R * math.cos(math.radians(th0 + (th1 - th0) * i / 12)), cy + R * math.sin(math.radians(th0 + (th1 - th0) * i / 12))) for i in range(13)]
    stem = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    s = (f'<path d="{stem}" fill="none" stroke="{OL}" stroke-width="{ol * 2.4:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
         f'<path d="{stem}" fill="none" stroke="{base[1]}" stroke-width="{ol * .9:.1f}" stroke-linecap="round" stroke-linejoin="round"/>')
    leaves = ""
    for i in range(n):
        t = i / max(n - 1, 1)
        th = th0 + (th1 - th0) * t
        sc = 1 - .5 * t
        hd = th + dr * 90
        for side in (1, -1):
            rr = R + side * 1.5
            px, py = cx + rr * math.cos(math.radians(th)), cy + rr * math.sin(math.radians(th))
            leaves += leaf(px, py, hd - dr * side * 38, L * sc, base[0] if side == 1 else base[2])
    return s + leaves


def bow(x, y, s, c1, c2):
    """Nœud de ruban (deux boucles et deux pans)."""
    return (f'<g transform="translate({r1(x)} {r1(y)}) scale({s})" stroke="{OL}" stroke-width="1.6" stroke-linejoin="round">'
            f'<path d="M0 0L-12 -7Q-16 0 -12 7Z" fill="{c1}"/><path d="M0 0L12 -7Q16 0 12 7Z" fill="{c1}"/>'
            f'<path d="M-2 2L-10 17L-5 14L-2 19ZM2 2L10 17L5 14L2 19Z" fill="{c2}"/><circle r="3.4" fill="{c2}"/>'
            '<path d="M-11 -4L-5 -1M11 -4L5 -1" stroke="#fff" stroke-width=".9" opacity=".6" stroke-linecap="round"/></g>')


def pennant(x, y, sz, col, d=0, dur=2.6):
    return (f'<g style="transform-origin:{r1(x)}px {r1(y)}px;animation:sw2 {dur}s ease-in-out {-d:.1f}s infinite alternate">'
            f'<path d="M{r1(x - sz)} {r1(y)}H{r1(x + sz)}L{r1(x)} {r1(y + sz * 1.7)}Z" fill="{col}" stroke="{OL}" stroke-width="{max(sz * .16, 1):.1f}" stroke-linejoin="round"/>'
            f'<path d="M{r1(x - sz)} {r1(y)}H{r1(x)}L{r1(x)} {r1(y + sz * 1.7)}Z" fill="#000" opacity=".16"/>'
            '</g>')


def swag(x0, y0, x1, y1, sag, n, sz, cols, d0=0, ol=1.8):
    """Guirlande : corde dorée qui pend entre deux points, fanions épais accrochés."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + sag * 2
    rope = f"M{r1(x0)} {r1(y0)}Q{r1(cx)} {r1(cy)} {r1(x1)} {r1(y1)}"
    s = (f'<path d="{rope}" fill="none" stroke="{OL}" stroke-width="{ol * 1.9:.1f}" stroke-linecap="round"/>'
         f'<path d="{rope}" fill="none" stroke="#f4bd34" stroke-width="{ol * .8:.1f}" stroke-linecap="round"/>')
    for i in range(n):
        t = (i + .5) / n
        px = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1
        py = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1
        s += pennant(px, py + 1, sz, cols[i % len(cols)], d0 + i * .5, 2.4 + i % 3 * .3)
    return s


def rays(cx, cy, n, r, fill, op):
    out = ""
    for i in range(n):
        a = i * 2 * math.pi / n
        a2 = a + math.pi / n * .55
        out += f'<path d="M{cx} {cy}L{r1(cx + r * math.cos(a))} {r1(cy + r * math.sin(a))}L{r1(cx + r * math.cos(a2))} {r1(cy + r * math.sin(a2))}Z"/>'
    return f'<g fill="{fill}" opacity="{op}">{out}</g>'


def burst(cx, cy, r, cols, t, dur=1.6, n=8, anim=None):
    """Feu d'artifice peint : gros rayons arrondis (halo, couleur, cœur blanc) et boules au bout, éclatement puis fondu."""
    out = ""
    for i in range(n):
        a = i * 2 * math.pi / n
        c = cols[i % len(cols)]
        big = i % 2
        x1, y1, x2, y2 = (cx + r * .3 * math.cos(a), cy + r * .3 * math.sin(a), cx + r * (.85 if big else .7) * math.cos(a), cy + r * (.85 if big else .7) * math.sin(a))
        d = f"M{r1(x1)} {r1(y1)}L{r1(x2)} {r1(y2)}"
        out += (f'<path d="{d}" stroke="{c}" stroke-width="{4.6 if big else 3.4}" stroke-linecap="round"/><path d="{d}" stroke="#fff" stroke-width="1.5" stroke-linecap="round" opacity=".9"/>'
                f'<circle cx="{r1(cx + r * 1.05 * math.cos(a))}" cy="{r1(cy + r * 1.05 * math.sin(a))}" r="{3.4 if big else 2.4}" fill="{c}" stroke="#fff" stroke-width="1"/>')
    an = anim or f"burst {dur}s cubic-bezier(.1,.7,.3,1) {t}s both"
    return (f'<g style="transform-origin:{cx}px {cy}px;animation:{an}" fill="none">{out}'
            f'<circle cx="{cx}" cy="{cy}" r="{r * .16:.1f}" fill="#fff"/></g>')


def rope_tile(vertical, c):
    """Tuile de cordon doré torsadé (un brin doré, un brin de couleur) avec contour sombre."""
    a = ''.join(f'<path d="M{x} 8L{x + 4} 1H{x + 12}L{x + 8} 8Z" fill="url(#gv)" stroke="{OL}" stroke-width="1"/>' for x in (-16, 0))
    b = ''.join(f'<path d="M{x + 8} 8L{x + 12} 1H{x + 20}L{x + 16} 8Z" fill="{c}" stroke="{OL}" stroke-width="1"/>' for x in (-16, 0))
    hl = ''.join(f'<path d="M{x + 5.5} 2.6H{x + 10}" stroke="#fff" stroke-width=".9" opacity=".7" stroke-linecap="round"/>' for x in (-16, 0))
    inner = f'<g clip-path="url(#rc)">{a}{b}{hl}</g><path d="M0 .6H16M0 8.4H16" stroke="{OL}" stroke-width="1.2"/>'
    inner = '<defs><clipPath id="rc"><rect width="16" height="9"/></clipPath></defs>' + inner
    if vertical:
        return svg(GD + f'<g transform="translate(9 0) rotate(90)">{inner}</g>', "0 0 9 16", 'preserveAspectRatio="none"')
    return svg(GD + inner, "0 0 16 9", 'preserveAspectRatio="none"')


# ───────── dessins propres à chaque drapeau
def il_flag(w, h):
    bl = "#0038b8"
    sh, sp = h * .17, h * .094
    star_ = il_emb(w / 2, h / 2, h * .2, bl, h * .034)
    return (f'<rect width="{w}" height="{h}" fill="#fff"/><rect y="{sp:.2f}" width="{w}" height="{sh:.2f}" fill="{bl}"/>'
            f'<rect y="{h - sp - sh:.2f}" width="{w}" height="{sh:.2f}" fill="{bl}"/>{star_}')


def il_emb(cx, cy, r, col, sw):
    """Étoile à six branches (deux triangles entrelacés), contour seulement."""
    a = [(cx, cy - r), (cx + r * .866, cy + r / 2), (cx - r * .866, cy + r / 2)]
    b = [(cx, cy + r), (cx + r * .866, cy - r / 2), (cx - r * .866, cy - r / 2)]
    d = "".join("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in t) + "Z" for t in (a, b))
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw:.2f}" stroke-linejoin="miter"/>'


# ───────── moteur commun
def build_flag_pack(c):
    """c : id, pre, flag(w,h), emb(cx,cy,r,col,sw), ratio, c1, c2, light, glow, ol, leaf, sky[3], fw (couleurs feux), noms, textes."""
    global OL, GD
    OL = c["ol"]
    GD = gd()
    FL, EMB, C1, LT, GL = c["flag"], c["emb"], c["c1"], c["light"], c["glow"]
    RY = c.get("ray", LT)
    LEAF = c["leaf"]
    R = c["ratio"]
    PEN = [C1, "#ffffff", c.get("pen", C1)]

    def medal(cx, cy, r):
        """Médaillon doré avec l'emblème du drapeau sur émail."""
        return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#gb)" stroke="{OL}" stroke-width="{r * .16:.1f}"/>'
                f'<circle cx="{cx}" cy="{cy}" r="{r * .72:.1f}" fill="{c["enamel"]}" stroke="{OL}" stroke-width="{r * .08:.1f}"/>'
                f'<path d="M{cx - r * .5:.1f} {cy - r * .3:.1f}A{r * .6:.1f} {r * .6:.1f} 0 0 1 {cx + r * .1:.1f} {cy - r * .58:.1f}" stroke="#fff" stroke-width="{r * .1:.1f}" fill="none" opacity=".45" stroke-linecap="round"/>'
                + EMB(cx, cy, r * .46, "#fff", max(r * .1, .9)))

    def flagpole(x, y, L, fw, rot=0, amp=1.4, n=7, dur=2.4, ol=1.6, r=1.4):
        fh = round(fw / R, 1)
        return (f'<g transform="translate({r1(x)} {r1(y)}) rotate({rot})">' + gpole(0, -L, 0, r) + cloth(r * .9, -L + 1.6, fw, fh, FL, n=n, amp=amp, dur=dur, ol=ol) + "</g>")

    # ── décoration d'avatar : grand drapeau sur mât doré en haut à gauche, couronne de lauriers à droite, ruban en bas
    s = WV + GD
    s += branch(50, 50, 30, -84, 9, 53, 14, LEAF, 1.5) + branch(50, 50, 135, 168, 4, 53, 12, LEAF, 1.4)
    s += bow(40, 106, .7, C1, "#ffffff")
    s += f'<g {A("bob", 2.6)}>' + medal(103, 96, 9) + "</g>"
    s += gpole(5, -12, 52, 2.1) + cloth(7.6, -9.5, 46, round(46 / R, 1), FL, n=7, amp=1.7, dur=2.4, ol=2.2)
    s += star(62, -12, 4.4, "#fff", .4) + star(108, 70, 3.6, "#fff", 1.3) + star(-14, 62, 3.4, LT, .8)
    FRAME = s

    # ── cadre de profil : cordon doré torsadé tout autour, blason (médaillon + deux drapeaux croisés) en haut à gauche, petit blason en bas à droite
    def crest():
        t = WV + GD + flagpole(10, 84, 70, 46, -3, 1.5, 5, 2.5, 1.8, 1.5)
        t += swag(10, 15, 82, 12, 8, 3, 3.6, PEN, 0, 1.2)
        t += branch(55, 62, 195, 110, 5, 17, 10, LEAF, 1.3) + branch(55, 62, -15, 70, 5, 17, 10, LEAF, 1.3)
        t += medal(55, 60, 14)
        return svg(t, "0 0 90 90")

    def crest_small():
        t = WV + GD + flagpole(27, 60, 42, 26, -8, 1.1, 5, 2.2, 1.3, 1.1) + branch(40, 48, 195, 120, 4, 13, 7, LEAF, 1.1) + branch(40, 48, -15, 60, 4, 13, 7, LEAF, 1.1)
        t += medal(40, 46, 11) + star(70, 20, 3.4, "#fff", .5) + star(8, 40, 2.8, LT, 1.2)
        return svg(t, "0 0 80 70")

    # ── effet de profil en trois temps : arrivée des fanions, feux d'artifice peints et drapeaux qui montent, état calme
    S = WV + GD + (f'<defs><radialGradient id="wash" cx=".5" cy="1" r=".9"><stop offset="0" stop-color="{C1}" stop-opacity=".75"/><stop offset=".5" stop-color="{GL}" stop-opacity=".25"/>'
                   f'<stop offset="1" stop-color="{GL}" stop-opacity="0"/></radialGradient></defs>')
    S += '<g style="animation:off4 4s ease-out forwards"><rect width="300" height="300" fill="url(#wash)" style="animation:lightson 1.2s ease-out both"/></g>'
    S += f'<g style="transform-origin:150px 330px;animation:spinr 90s linear infinite,off4 4s ease-out forwards">{rays(150, 330, 12, 420, RY, .16)}</g>'
    S += '<g style="animation:off4 4s ease-out forwards">'
    for (bx, by, br, t) in ((62, 168, 44, .9), (226, 150, 48, 1.5), (140, 216, 36, 2.1)):
        S += burst(bx, by, br, c["fw"], t, 1.8)
    S += "</g>"
    S += (f'<g style="animation:rise 1.6s cubic-bezier(.2,.9,.3,1) .3s both"><g style="animation:calm2 6s ease-out forwards">'
          + gpole(238, 140, 330, 3) + cloth(241.5, 144, 52, round(52 / R, 1), FL, n=6, amp=2, dur=2.6, ol=2.4) + "</g></g>")
    EFFECT = S

    # ── bandeau : grand drapeau qui flotte devant un soleil de rayons, lauriers en pied, guirlandes, mâts de chaque côté, feux d'artifice peints
    w = round(165 * R)
    fx = 400 - w / 2 + 3
    B = WV + GD + (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["sky"][0]}"/><stop offset=".6" stop-color="{c["sky"][1]}"/><stop offset="1" stop-color="{c["sky"][2]}"/></linearGradient>'
                   f'<radialGradient id="halo"><stop offset="0" stop-color="{RY}" stop-opacity=".6"/><stop offset="1" stop-color="{RY}" stop-opacity="0"/></radialGradient></defs>')
    B += '<rect width="800" height="240" fill="url(#sky)"/><circle cx="400" cy="118" r="190" fill="url(#halo)"/>'
    B += f'<g style="transform-origin:400px 118px;animation:spinr 120s linear infinite">{rays(400, 118, 14, 440, RY, .17)}</g>'
    for (bx, by, br, t, cc) in ((120, 78, 62, 0, 0), (690, 70, 58, 0, 1), (225, 150, 36, 0, 1), (585, 156, 38, 0, 0)):
        cols = c["fw"][cc:] + c["fw"][:cc]
        B += burst(bx, by, br, cols, 0, anim=f"glow {3 + cc}s ease-in-out infinite")
    B += "".join(star(x, y, s_, "#fff", i * .5, 3) for i, (x, y, s_) in enumerate(((60, 150, 3.4), (330, 34, 3), (470, 26, 3.4), (770, 130, 3.4), (30, 40, 2.6), (760, 30, 3))))
    B += swag(-10, 4, 400, 6, 30, 8, 9, PEN, 0, 2) + swag(400, 6, 810, 4, 30, 8, 9, PEN, 1.3, 2)
    B += branch(400, 214, 160, 255, 8, 104, 24, LEAF, 2) + branch(400, 214, 20, -75, 8, 104, 24, LEAF, 2)
    B += gpole(fx - 4, 38, 236, 3.4) + cloth(fx, 44, w, 165, FL, n=8, amp=3.2, dur=3, ol=3.2)
    B += gpole(110, 96, 236, 2.4) + cloth(113.5, 100, 84, round(84 / R), FL, n=4, amp=2, dur=2.5, ol=2.4)
    B += gpole(690, 96, 236, 2.4) + cloth(693.5, 100, 84, round(84 / R), FL, n=4, amp=2, dur=2.7, ol=2.4)
    B += f'<path d="M0 232Q200 218 400 228T800 224V240H0Z" fill="#050b1a" stroke="{OL}" stroke-width="2"/><path d="M0 232Q200 218 400 228T800 224" fill="none" stroke="#f4bd34" stroke-width="1.4" opacity=".7"/>'
    BANNER = B

    # ── curseur et traînée
    cl = '<path d="M8 4Q13 1 17 4T26 4V15Q21 18 17 15T8 15Z"/>'
    CUR = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 28">' + GD
           + f'<defs><clipPath id="k">{cl}</clipPath></defs>'
           f'<rect x="5.2" y="3" width="3" height="23" rx="1.5" fill="url(#gp)" stroke="{OL}" stroke-width="1.2"/>'
           f'<circle cx="6.7" cy="2.6" r="2.7" fill="url(#gb)" stroke="{OL}" stroke-width="1.2"/><circle cx="5.9" cy="1.8" r=".8" fill="#fff"/>'
           f'<g clip-path="url(#k)"><g transform="translate(8 2) scale({18 / 100:.4f})">{FL(100, 100 / R)}</g>'
           '<rect x="8" y="2" width="18" height="16" fill="#000" opacity=".12"/><path d="M12 2V18M18 2V18" stroke="#000" stroke-width="1" opacity=".18"/></g>'
           f'<path d="{cl[9:-3]}" fill="none" stroke="{OL}" stroke-width="1.5" stroke-linejoin="round"/></svg>')

    def spr(inner):
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">{GD}{inner}</svg>'
    k = uid("s")
    sp_flag = spr(f'<defs><clipPath id="{k}"><path d="M2 6Q7 3 12 6T22 6V17Q17 20 12 17T2 17Z"/></clipPath></defs><g clip-path="url(#{k})"><g transform="translate(2 3) scale(.2)">{FL(100, 100 / R)}</g></g>'
                  f'<path d="M2 6Q7 3 12 6T22 6V17Q17 20 12 17T2 17Z" fill="none" stroke="{OL}" stroke-width="1.6" stroke-linejoin="round"/>')
    sp_emb = spr(f'<circle cx="12" cy="12" r="10.5" fill="url(#gb)" stroke="{OL}" stroke-width="1.6"/><circle cx="12" cy="12" r="7.4" fill="{c["enamel"]}"/>' + EMB(12, 12, 4.8, "#fff", 1.3))
    sp_dot = spr(f'<defs><radialGradient id="g"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="{LT}"/><stop offset="1" stop-color="{LT}" stop-opacity="0"/></radialGradient></defs><circle cx="12" cy="12" r="11" fill="url(#g)"/>')

    P = c["pre"]
    SLICE = "preserveAspectRatio='xMidYMid slice'"
    glow = c["name_glow"]
    ropeH, ropeV = rope_tile(False, C1), rope_tile(True, C1)
    ball = svg(GD + f'<circle cx="8" cy="8" r="6.4" fill="url(#gb)" stroke="{OL}" stroke-width="1.4"/><circle cx="6" cy="6" r="1.6" fill="#fff"/>', "0 0 16 16")
    css = [
        f'.av.fr-{P}drapeau::before{{inset:-20%;border-radius:0;border:0;background:{svg(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
        f'-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px {GL}aa) drop-shadow(0 2px 2px #0009)}}.av.fr-{P}drapeau::after{{content:none}}',
        f'.pfr.pf-{P}fanions{{--rh:{ropeH};--rv:{ropeV};--bl:{ball};background:var(--rh) top left/16px 9px repeat-x,var(--rh) bottom left/16px 9px repeat-x,var(--rv) left top/9px 16px repeat-y,var(--rv) right top/9px 16px repeat-y,'
        'var(--bl) top left/16px 16px no-repeat,var(--bl) top right/16px 16px no-repeat,var(--bl) bottom left/16px 16px no-repeat,var(--bl) bottom right/16px 16px no-repeat;'
        f'box-shadow:inset 0 0 22px -6px {GL}88;filter:drop-shadow(0 0 4px {GL}88)}}'
        f'.pfr.pf-{P}fanions::before{{inset:auto;top:4px;left:4px;width:112px;height:112px;background:{crest()} top left/100% 100% no-repeat}}'
        f'.pfr.pf-{P}fanions::after{{inset:auto;right:-10px;bottom:-14px;width:76px;height:66px;background:{crest_small()} center/100% 100% no-repeat}}',
        f'.pfx-{P}feux::before{{background:{svg(EFFECT, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-{P}feux::after{{display:none}}',
        f'.banner.bn-{P}defile{{background:{svg(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
        f'.nf-{P}eclat{{color:{c["name_col"]};text-shadow:0 0 3px {glow},0 0 10px {glow},0 0 20px {glow}99;animation:{P}pulse 5s ease-in-out infinite}}'
        f'@keyframes {P}pulse{{0%,100%{{opacity:1}}50%{{opacity:.8}}}}@media (prefers-reduced-motion:reduce){{.nf-{P}eclat{{animation:none}}}}',
    ]
    n = c["names"]
    return {
        "css": "\n".join(css),
        "curs": {f"{P}drapeau": [CUR, 6, 26]},
        "trails": {f"{P}fete": {"sprites": [sp_flag, sp_emb, sp_dot], "size": [8, 14], "vx": [-.25, .25], "vy": [-.2, .05], "life": [450, 800]}},
        "labels": {"frame": [[f"{P}drapeau", n[0]]], "pframe": [[f"{P}fanions", n[1]]], "effect": [[f"{P}feux", n[2]]], "banner": [[f"{P}defile", n[3]]],
                   "name": [[f"{P}eclat", n[4]]], "cur": [[f"{P}drapeau", n[5]]], "trail": [[f"{P}fete", n[6]]]},
        "packs": {c["id"]: [c["title"], c["desc"]]},
        "hero": {c["coll"]: [f"bn-{P}defile", "Nouveau"]},
        "en": {**c["en"], "Nouveau": "New"},
    }


CFG = dict(
    id="israel", pre="il-", coll="israel", title="Israël", desc="Drapeau bleu et blanc qui flotte, étoile et feux d'artifice.",
    flag=il_flag, emb=il_emb, ratio=1.375, c1="#2f6bff", c2="#ffffff", light="#cfe0ff", glow="#1f5cff", ol="#0b1a45",
    enamel="#1d4fd8", leaf=(("#e9b73a", "#f6d46a", "#c98f1d"), "#fff0a8"), pen="#9bbcff",
    sky=("#04123a", "#0b2f86", "#3a78e8"), fw=("#ffffff", "#4f86ff", "#ffd96a"),
    name_col="#eef4ff", name_glow="#2f6bff",
    names=("Drapeau flottant", "Fanions bleu et blanc", "Feux d'artifice", "Drapeau au vent", "Bleu lumineux", "Drapeau sur mât", "Fête bleu et blanc"),
    en={"Drapeau flottant": "Waving flag", "Fanions bleu et blanc": "Blue and white bunting", "Feux d'artifice": "Fireworks", "Drapeau au vent": "Flag in the wind",
        "Bleu lumineux": "Glowing blue", "Drapeau sur mât": "Flag on a pole", "Fête bleu et blanc": "Blue and white party",
        "Israël": "Israel", "Drapeau bleu et blanc qui flotte, étoile et feux d'artifice.": "Waving blue and white flag, star and fireworks."},
)
PACK = build_flag_pack(CFG)

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "israel.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Généré par tools/pack_israel.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(PACK, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
