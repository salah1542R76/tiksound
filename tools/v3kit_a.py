"""Outils des packs v3 (kit a : automne, requin, mantas, sirènes, mare) : dessins ombrés à 3–4 tons, contour fin teinté,
lumière de bord, profondeur. Créations originales pour TikWave. Ne dépend que de tools/decorations.py."""
import json
import math
import os
import random
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import svg as _svg  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REDUCE = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def _r1(m):
    t = "%g" % round(float(m.group(1)), 1)
    return "-" + t[2:] if t.startswith("-0.") else (t[1:] if t.startswith("0.") else t)


def rnd(s):
    return re.sub(r"(?<![\d.#a-zA-Z])(-?\d*\.\d{2,})", _r1, s)


TW = "@keyframes tw{0%,100%{opacity:.2}50%{opacity:1}}"


def svg(inner, vb, extra=""):
    """Image SVG en data-URI pour le CSS : nombres arrondis à 1 décimale, guillemets simples, seuls % # et " encodés (poids),
    toujours `prefers-reduced-motion` qui coupe toutes les animations."""
    s = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{vb}' {extra}><style>{TW}{REDUCE}</style>{rnd(inner)}</svg>".replace('"', "'")
    return 'url("data:image/svg+xml,' + urllib.parse.quote(s, safe=" =:/,.-()'<>;{}!*@[]+?&|~^$_") + '")'


def raw(inner, vb):
    """SVG brut (sprites de traînée)."""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{rnd(inner)}</svg>'


def f(v):
    return ("%.1f" % v).rstrip("0").rstrip(".") or "0"


def P(x, y):
    return f"{f(x)} {f(y)}"


def lg(i, stops, x1=0, y1=0, x2=0, y2=1, units=""):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a[0]}"' if a else "") + "/>" for o, c, *a in stops)
    u = f' gradientUnits="{units}"' if units else ""
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{u}>{s}</linearGradient>'


def rg(i, stops, cx=.5, cy=.5, r=.5, fx=None, fy=None, units=""):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"' + (f' stop-opacity="{a[0]}"' if a else "") + "/>" for o, c, *a in stops)
    fo = (f' fx="{fx}" fy="{fy}"' if fx is not None else "")
    u = f' gradientUnits="{units}"' if units else ""
    return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}"{fo}{u}>{s}</radialGradient>'


def crm(pts, closed=True, k=1 / 6):
    """Courbe lisse par les points (Catmull-Rom → Bézier)."""
    n = len(pts)
    Q = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
    d = "M" + P(*pts[0])
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = Q(i - 1), Q(i), Q(i + 1), Q(i + 2)
        d += ("C" + P(p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k) + " "
              + P(p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k) + " " + P(*p2))
    return d + ("Z" if closed else "")


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def pol(a, r, cx=0, cy=0):
    """Angle en degrés depuis le haut, sens horaire."""
    t = math.radians(a)
    return (cx + r * math.sin(t), cy - r * math.cos(t))


def tf(x=0, y=0, s=1, r=0, sy=None):
    out = f"translate({P(x, y)})" if (x or y) else ""
    if round(r):
        out += f" rotate({r:.0f})"
    if s != 1 or (sy is not None and sy != s):
        out += f" scale({f(s)}" + (f" {f(sy)})" if sy is not None and sy != s else ")")
    return out


def use(i, x=0, y=0, s=1, r=0, sy=None, extra=""):
    return f'<use href="#{i}" transform="{tf(x, y, s, r, sy)}"{(" " + extra) if extra else ""}/>'


def G(inner, x=0, y=0, s=1, r=0, sy=None, style="", extra=""):
    st = f' style="{style}"' if style else ""
    return f'<g transform="{tf(x, y, s, r, sy)}"{st}{(" " + extra) if extra else ""}>{inner}</g>'


def anim(name, dur, delay=0, it="infinite", timing="ease-in-out", origin=None, box=False, more=""):
    o = (f"transform-origin:{origin};" if origin else "") + ("transform-box:fill-box;" if box else "")
    return f"{o}animation:{name} {dur}s {timing} {f(delay)}s {it}{more}"


def sparkle(x, y, s, fill="#fff", d=0, dur=2.4):
    return (f'<path style="{anim("tw", dur, -d)}" fill="{fill}" d="M{P(x, y - s)}Q{P(x, y)} {P(x + s, y)}Q{P(x, y)} {P(x, y + s)}'
            f'Q{P(x, y)} {P(x - s, y)}Q{P(x, y)} {P(x, y - s)}Z"/>')


# ── Feuilles (unité : rayon ~1, pétiole vers le bas) ─────────────────────────
def _round_path(pts):
    """pts = [(x, y, lisse?)] → tracé fermé, angles vifs sauf les points lisses (arrondis)."""
    n = len(pts)
    d = ""
    for i, (x, y, sm) in enumerate(pts):
        if sm:
            a, b = pts[i - 1], pts[(i + 1) % n]
            m1, m2 = lerp((x, y), a[:2], .4), lerp((x, y), b[:2], .4)
            d += ("M" if not d else "L") + P(*m1) + "Q" + P(x, y) + " " + P(*m2)
        else:
            d += ("M" if not d else "L") + P(x, y)
    return d + "Z"


def maple_d(seed=0, wide=1.0, k=1):
    """Érable à 5 lobes larges et dentés (pointes vers l'avant), sinus arrondis."""
    R = random.Random(seed)
    half = [(.4, .2), (.56, .27), (.67, .35), (.68, .25), (.83, .23), (.86, .14), (1, 0)]
    lobes = [(248, .6), (306, .9), (0, 1.0), (54, .9), (112, .6)]
    pts = [(*pol(178, .08), False), (*pol(206, .2), True)]
    for li, (a, L) in enumerate(lobes):
        L *= 1 + R.uniform(-.04, .04)
        u = (math.sin(math.radians(a)), -math.cos(math.radians(a)))
        n = (-u[1], u[0])  # perpendiculaire (côté horaire)
        side = lambda s_, w_, sg: (u[0] * s_ * L - sg * n[0] * w_ * L * wide, u[1] * s_ * L - sg * n[1] * w_ * L * wide)
        prof = half if li else half[1:]
        pts += [(*side(s_, w_, 1), False) for s_, w_ in prof]
        pts += [(*side(s_, w_, -1), False) for s_, w_ in reversed(half[:-1] if li < 4 else half[1:-1])]
        if li < 4:
            mid = (a + lobes[li + 1][0] + (360 if li == 1 else 0)) / 2
            pts.append((*pol(mid, .33 if li in (1, 2) else .36), True))
    pts += [(*pol(154, .2), True), (*pol(182, .08), False)]
    return _round_path([(x * k, y * k, sm) for x, y, sm in pts])


def oak_d(k=1):
    half = []
    n = 11
    for i in range(n):
        u = i / (n - 1)
        y = -1 + 1.9 * u
        w = .46 * math.sin(math.pi * (.06 + .9 * u)) ** .8 * (1.0 if i % 2 else .62)
        half.append((-w, y))
    right = [(-x, y) for x, y in reversed(half[1:-1])]
    return crm([(x * k, y * k) for x, y in [(0, -1.02)] + half[1:-1] + [(0, .92)] + right])


def elm_d(k=1):
    """Feuille simple (bouleau / hêtre) à bord finement denté."""
    pts = []
    for i in range(36):
        t = 2 * math.pi * i / 36
        r = 1 + (.06 if i % 2 else 0)
        x, y = .5 * math.sin(t) * r, -math.cos(t) * r * (1 if math.cos(t) > 0 else .9)
        x *= (1 - .35 * max(0, math.cos(t)) ** 3)
        pts.append((x, y))
    return "M" + "L".join(P(x * k, y * k) for x, y in pts) + "Z"


LEAF_PAL = {
    "rouge": ("#ffc04a", "#f2641e", "#c4221c", "#6e0c10"),
    "ambre": ("#ffe486", "#f8a52c", "#de5d18", "#7e2a0c"),
    "or": ("#fff6b0", "#f6d143", "#d99a1a", "#7a4c08"),
    "pourpre": ("#ff8a50", "#d42a2a", "#8e1220", "#46081a"),
    "brun": ("#efc072", "#bf7a32", "#80441a", "#3e1e0c"),
}


_NUM = re.compile(r"-?\d*\.?\d+")


def x10(frag, k=10):
    """Multiplie les coordonnées (d, cx, cy, r, rx, ry, stroke-width) : le dessin unitaire garde sa précision après l'arrondi à 1 décimale."""
    sc = lambda m: _NUM.sub(lambda n: " " + f(float(n.group()) * k), m.group(0)).replace("=\" ", "=\"")
    return re.sub(r'(?<=[ 	])(?:d|cx|cy|r|rx|ry|stroke-width)="[^"]*"', sc, frag)


def unit(i, frag):
    """Symbole <g id> dessiné ×10 puis réduit : s'utilise à l'échelle 1 = rayon 1."""
    return f'<g id="{i}" transform="scale(.1)">{x10(frag)}</g>'


def leaf_defs(p="L", kinds=("m",), pals=("rouge", "ambre", "or"), lite=False):
    """Feuilles ombrées : ids <p><kind>_<palette> (kind m = érable, o = chêne, e = simple). L'ombrage est neutre (blanc / noir
    transparents) : une seule forme par sorte, la palette n'est qu'un dégradé posé par fill."""
    d = lg(p + "lt", [(0, "#fff", .5), (.45, "#fff", 0), (1, "#000", .3)], 0, 0, 1, 1)
    shapes = {"m": (maple_d(3, k=10), "M0 .14L0-.86M0 .1L.62-.5M0 .1L-.62-.5M0 .14L.52 .22M0 .14L-.52 .22",
                    "M0-.3L.16-.42M0-.55L-.13-.66M.3-.2L.36-.36M-.3-.2L-.36-.36"),
              "o": (oak_d(10), "M0 .9L0-.92", "M0 .5L.28 .34M0 .5L-.28 .34M0 .1L.33-.08M0 .1L-.33-.08M0-.32L.3-.5M0-.32L-.3-.5"),
              "e": (elm_d(10), "M0 .9L0-.92", "M0 .5L.3 .26M0 .5L-.3 .26M0 .12L.36-.1M0 .12L-.36-.1M0-.28L.3-.5M0-.28L-.3-.5")}
    for pal in pals:
        c = LEAF_PAL[pal]
        d += rg(f"{p}g{pal}", [(0, c[0]), (.38, c[1]), (.78, c[2]), (1, c[3])], 0, .1, 10.5, units="userSpaceOnUse")
    for k in kinds:
        sh, v1, v2 = shapes[k]
        stem_y = .78 if k == "m" else 1.15
        d += f'<clipPath id="{p}c{k}"><path id="{p}{k}p" d="{sh}"/></clipPath>'
        shade = ("" if lite else f'<path d="M0-1.2H1.2V1.2H0Z" fill="#200400" opacity=".2"/><use href="#{p}{k}p" fill="url(#{p}lt)"/>'
                 f'<path d="{v2}" stroke="#fff6c8" stroke-width=".02" opacity=".38"/>')
        d += unit(f"{p}{k}", f'<path d="M0 .05Q.03 .5-.06 {stem_y}" fill="none" stroke="#3a1206" stroke-width=".07" stroke-linecap="round"/>'
                  f'<use href="#{p}{k}p"/><g clip-path="url(#{p}c{k})" fill="none">{shade}'
                  f'<path d="{v1}" stroke="#fff6c8" stroke-width=".034" opacity=".5"/></g>'
                  f'<use href="#{p}{k}p" fill="none" stroke="#2a0400" stroke-opacity=".6" stroke-width=".035" stroke-linejoin="round"/>')
        for pal in pals:
            d += f'<use id="{p}{k}_{pal}" href="#{p}{k}" fill="url(#{p}g{pal})"/>'
    return d


def acorn_defs(p="A"):
    """Gland ombré (hauteur ~2, centre 0,0), id <p>acorn."""
    return (rg(p + "nut", [(0, "#f2c06a"), (.45, "#c98232"), (.85, "#7e4614"), (1, "#4a2608")], .35, .3, .8)
            + rg(p + "cap", [(0, "#a8784a"), (.6, "#6a4022"), (1, "#36200e")], .4, .25, .9)
            + unit(f"{p}acorn", f'<path d="M-.62-.12C-.68 .52-.2 .98 0 1.08C.2 .98 .68 .52 .62-.12Z" fill="url(#{p}nut)" stroke="#4a2608" stroke-width=".05"/>'
            + '<path d="M-.3 .1Q-.32 .5-.12 .82" fill="none" stroke="#ffe2a8" stroke-width=".09" stroke-linecap="round" opacity=".6"/>'
            + f'<path d="M-.74-.1C-.8-.62-.36-.86 0-.86C.36-.86.8-.62.74-.1C.36.04-.36.04-.74-.1Z" fill="url(#{p}cap)" stroke="#2e180a" stroke-width=".05"/>'
            + '<path d="M-.6-.3Q-.4-.18-.2-.3T.2-.3T.6-.3M-.5-.56Q-.3-.44-.1-.56T.3-.56T.56-.5" fill="none" stroke="#2e180a" stroke-width=".05" opacity=".55"/>'
            + '<path d="M-.42-.62Q-.1-.8.3-.7" fill="none" stroke="#e0b07a" stroke-width=".06" stroke-linecap="round" opacity=".5"/>'
            + '<path d="M0-.84Q.04-1.06.16-1.14" fill="none" stroke="#3a200c" stroke-width=".14" stroke-linecap="round"/>'))


def berry_defs(p="B", c=("#ffb0a0", "#e0302a", "#8a0e14", "#4a0608")):
    return (rg(p + "be", [(0, c[0]), (.35, c[1]), (.85, c[2]), (1, c[3])], .35, .3, .7)
            + unit(f"{p}berry", f'<circle r="1" fill="url(#{p}be)" stroke="{c[3]}" stroke-width=".07"/>'
            + '<circle cx="-.34" cy="-.36" r=".22" fill="#fff" opacity=".75"/>'))


def berries(p, pts, s=1, stem="#5a2a14"):
    """Grappe de baies reliées par de fines tiges à (0,0)."""
    out = "".join(f'<path d="M0 0Q{P(x * .4, y * .2 - 2)} {P(x, y)}" fill="none" stroke="{stem}" stroke-width=".9" stroke-linecap="round"/>' for x, y, r in pts)
    out += "".join(use(p + "berry", x, y, r) for x, y, r in pts)
    return G(out, 0, 0, s)


def branch(d, w=4, dark="#2c1608", mid="#5e3418", hi_="#b07a48", tex=True):
    """Branche torse : contour sombre, corps, lumière de bord en haut à gauche, rides d'écorce."""
    o = (f'<path d="{d}" fill="none" stroke="{dark}" stroke-width="{f(w + 1.4)}" stroke-linecap="round" stroke-linejoin="round"/>'
         f'<path d="{d}" fill="none" stroke="{mid}" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round"/>'
         f'<path d="{d}" fill="none" stroke="{hi_}" stroke-width="{f(w * .28)}" stroke-linecap="round" opacity=".7" transform="translate(-.4 {f(-w * .28)})"/>')
    if tex:
        o += f'<path d="{d}" fill="none" stroke="{dark}" stroke-width="{f(w * .18)}" stroke-dasharray="{f(w * .9)} {f(w * 1.7)}" opacity=".6" transform="translate(.3 {f(w * .16)})"/>'
    return o


def canopy(cx, cy, rx, ry, cols, n=26, seed=1, rmin=.22, rmax=.42, light=(-1, -1), extra=""):
    """Houppier en touffes : cols = (ombre, moyen, clair, reflet). Touffes du côté de la lumière plus claires."""
    R = random.Random(seed)
    items = []
    for _ in range(n):
        a = R.uniform(0, 2 * math.pi)
        rr = math.sqrt(R.uniform(0, 1))
        x, y = cx + math.cos(a) * rx * rr * .82, cy + math.sin(a) * ry * rr * .8
        r = min(rx, ry) * R.uniform(rmin, rmax)
        lit = ((x - cx) * light[0] / rx + (y - cy) * light[1] / ry)
        items.append((y, x, r, lit))
    items.sort()
    lay = {0: "", 1: "", 2: "", 3: ""}
    for y, x, r, lit in items:
        lay[0 if lit < -.25 else 1 if lit < .25 else 2] += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}"/>'
        if lit > .35:
            lay[3] += f'<circle cx="{x + light[0] * r * .3:.0f}" cy="{y + light[1] * r * .3:.0f}" r="{r * .5:.0f}"/>'
    out = "".join(f'<g fill="{cols[i]}"' + (' opacity=".55"' if i == 3 else "") + f">{lay[i]}</g>" for i in range(4) if lay[i])
    return f"<g{(' ' + extra) if extra else ''}>{out}</g>"


# ── CSS ─────────────────────────────────────────────────────────────────────
def frame_css(v, art, glow="#0000", inset=20):
    vb = f"{-inset} {-inset} {100 + 2 * inset} {100 + 2 * inset}"
    return (f'.av.fr-{v}::before{{inset:-{inset}%;border-radius:0;border:0;background:{svg(art, vb)} center/100% 100% no-repeat;'
            f'-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 3px {glow}) drop-shadow(0 2px 2px #0009)}}.fr-{v}::after{{content:none}}')


def pframe_css(v, top, top_vb, after_bg, glow="#0000", line="#0000"):
    """top = amas du haut (SVG en largeur de carte, hauteur proportionnelle) ; after_bg = calques CSS (lianes, accent bas droite)."""
    w, h = top_vb.split()[2:]
    return (f'.pfr.pf-{v}{{box-shadow:inset 0 0 0 1px {line};background:none;border:0;filter:drop-shadow(0 0 4px {glow}) drop-shadow(0 2px 3px #000b)}}'
            f'.pfr.pf-{v}::before{{content:"";position:absolute;left:0;right:0;top:0;aspect-ratio:{w}/{h};z-index:2;'
            f'background:{svg(top, top_vb, "preserveAspectRatio=" + chr(39) + "xMidYMin slice" + chr(39))} center top/100% 100% no-repeat}}'
            f'.pfr.pf-{v}::after{{inset:0;background:{after_bg};background-repeat:no-repeat}}')


def pfx_css(v, scene):
    return (f'.pfx-{v}::before{{background:{svg(scene, "0 0 300 300", "preserveAspectRatio=" + chr(39) + "xMidYMax slice" + chr(39))} center/cover no-repeat;animation:none;top:0;bottom:0}}'
            f'.pfx-{v}::after{{display:none}}')


def banner_css(v, art):
    return f'.banner.bn-{v}{{background:{svg(art, "0 0 800 240", "preserveAspectRatio=" + chr(39) + "xMidYMid slice" + chr(39))} center/cover no-repeat}}'


def name_css(v, color, glows, flicker=False):
    sh = ",".join(f"0 0 {b}px {c}" for b, c in glows)
    a = (f";animation:nf-{v} 3.2s ease-in-out infinite}}@keyframes nf-{v}{{0%,100%{{opacity:1}}50%{{opacity:.86}}}}"
         f"@media (prefers-reduced-motion:reduce){{.nf-{v}{{animation:none}}" if flicker else "")
    return f'.nf-{v}{{color:{color};text-shadow:0 1px 0 #0007,{sh}{a}}}'


def write(pack_id, script, data):
    out = os.path.join(ROOT, "packs", pack_id + ".js")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(f"// Généré par tools/{script} : ne pas modifier à la main.\nxmAdd(" + json.dumps(data, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")


def cur_tip(inner, L, tip=2.5, rot=-45):
    """Curseur 28×28 : `inner` dessiné pointe vers le haut en (0,-L), tourné de 45° vers le haut gauche, pointe posée en (tip, tip).
    Le <g stroke="none"> évite le contour noir que curSVG met sur tout le SVG."""
    t = tip + L * math.sin(math.radians(-rot))
    return f'<g stroke="none" transform="translate({f(t)} {f(t)}) rotate({rot})">{inner}</g>'
