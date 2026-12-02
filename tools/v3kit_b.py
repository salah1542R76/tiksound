"""Outils v3 (kit b) : packs RL DROP, Pole Position, UHQ, Miami Nights, Rétrofuturisme.
Rendu « illustration Discord » : dégradés 3–4 tons, contour fin teinté, lumière de bord, lueurs ; cadres de profil riches en haut."""
import itertools
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def _r1(m):
    t = "%g" % round(float(m.group(1)), 1)
    return "-" + t[2:] if t.startswith("-0.") else (t[1:] if t.startswith("0.") else t)


def rnd(s):
    return re.sub(r"(?<![\d.#a-zA-Z])(-?\d*\.\d{2,})", _r1, s)


def svg(inner, vb, extra=""):
    """SVG en data-URI léger : nombres à 1 décimale, seuls % et # échappés (< > sont acceptés dans url("…")), coupure en mouvement réduit."""
    s = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{vb}' stroke-linejoin='round' stroke-linecap='round' {extra}>"
         f"<style>@keyframes tw{{0%,100%{{opacity:.2}}50%{{opacity:1}}}}{RM}</style>" + rnd(inner).replace('"', "'") + "</svg>")
    return 'url("data:image/svg+xml,' + s.replace("%", "%25").replace("#", "%23") + '")'


def f(v):
    return ("%.1f" % v).rstrip("0").rstrip(".")


_n = itertools.count(1)


def uid(p="k"):
    return f"{p}{next(_n)}"


def _h(c):
    c = c.lstrip("#")
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def mix(a, b, t):
    return "#%02x%02x%02x" % tuple(round(p + (q - p) * t) for p, q in zip(_h(a), _h(b)))


def lg(i, stops, x1=0, y1=0, x2=0, y2=1, units=""):
    s = "".join(f'<stop offset="{o}" stop-color="{c[0] if isinstance(c, tuple) else c}"' + (f' stop-opacity="{c[1]}"' if isinstance(c, tuple) else "") + "/>" for o, c in stops)
    u = f' gradientUnits="{units}"' if units else ""
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{u}>{s}</linearGradient>'


def rg(i, stops, cx=.5, cy=.5, r=.5, fx=None, fy=None):
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    fo = (f' fx="{fx}" fy="{fy}"' if fx is not None else "")
    return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}"{fo}>{s}</radialGradient>'


def blur(i, sd):
    return f'<filter id="{i}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{sd}"/></filter>'


def poly(pts):
    return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + "Z"


def crm(pts, closed=True, k=1 / 6):
    """Courbe lisse par les points (Catmull-Rom)."""
    n = len(pts)
    P = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
    d = f"M{f(pts[0][0])} {f(pts[0][1])}"
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = P(i - 1), P(i), P(i + 1), P(i + 2)
        d += (f"C{f(p1[0] + (p2[0] - p0[0]) * k)} {f(p1[1] + (p2[1] - p0[1]) * k)} "
              f"{f(p2[0] - (p3[0] - p1[0]) * k)} {f(p2[1] - (p3[1] - p1[1]) * k)} {f(p2[0])} {f(p2[1])}")
    return d + ("Z" if closed else "")


def path(d, fill="none", stroke=None, w=1, extra=""):
    s = f' stroke="{stroke}" stroke-width="{w}"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{s} {extra}/>'.replace(" />", "/>")


def spark(x, y, s, fill="#fff", extra=""):
    """Étincelle à 4 branches fines."""
    k = s * .18
    return f'<path d="M{f(x)} {f(y - s)}L{f(x + k)} {f(y - k)}L{f(x + s)} {f(y)}L{f(x + k)} {f(y + k)}L{f(x)} {f(y + s)}L{f(x - k)} {f(y + k)}L{f(x - s)} {f(y)}L{f(x - k)} {f(y - k)}Z" fill="{fill}" {extra}/>'


def anim(name, dur, delay=0, origin=None, timing="ease-in-out", it="infinite", fill=""):
    o = f"transform-origin:{origin};transform-box:view-box;" if origin else ""
    return f'style="{o}animation:{name} {dur}s {timing} {delay}s {it} {fill}"'.replace(" \"", "\"")


def style(kf):
    return f"<style>{kf}{RM}</style>"


# ── CSS ────────────────────────────────────────────────────────────────────────
def frame_css(v, art, vb="-20 -20 140 140", glow="#fff6", inset=20):
    return (f'.av.fr-{v}::before{{inset:-{inset}%;border-radius:0;border:0;background:{svg(art, vb)} center/100% 100% no-repeat;'
            f'-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 3px {glow}) drop-shadow(0 2px 2px #0009)}}.fr-{v}::after{{content:none}}')


def pframe_css(v, pieces, top_h, top_up, sides=None, bot=None, glow="#0000", line=None, side_x=-4):
    """pieces = [(svg, position, largeur_px)] pour l'amas du haut (débord de top_up px) ;
    sides = (svg_gauche, svg_droite, largeur, hauteur, haut) liane fine ; bot = (svg, largeur, hauteur) accent bas droite."""
    bg = ",".join(f"{svg(s, vb)} {pos} top/{w}px 100% no-repeat" for s, vb, pos, w in pieces)
    after = []
    if sides:
        (ls, lvb), (rs, rvb), sw, sh, st = sides
        if ls:
            after.append(f"{svg(ls, lvb)} left {side_x}px top {st}px/{sw}px {sh}px no-repeat")
        if rs:
            after.append(f"{svg(rs, rvb)} right {side_x}px top {st}px/{sw}px {sh}px no-repeat")
    if bot:
        bs, bvb, bw, bh = bot
        after.append(f"{svg(bs, bvb)} right -6px bottom -6px/{bw}px {bh}px no-repeat")
    ln = f"box-shadow:inset 0 0 0 1px {line};" if line else "box-shadow:none;"
    return (f'.pfr.pf-{v}{{{ln}background:none;border:0;filter:drop-shadow(0 0 4px {glow}) drop-shadow(0 3px 3px #000a)}}'
            f'.pfr.pf-{v}::before{{inset:-{top_up}px -8px auto -8px;height:{top_h}px;border-radius:0;z-index:2;background:{bg}}}'
            f'.pfr.pf-{v}::after{{inset:0;border-radius:inherit;background:{",".join(after) if after else "none"};border:0}}')


def pfx_css(v, scene, vb="0 0 300 300", par="xMaxYMin slice"):
    return (f'.pfx-{v}::before{{background:{svg(scene, vb, "preserveAspectRatio=" + chr(39) + par + chr(39))} center/cover no-repeat;animation:none;top:0;bottom:0}}'
            f'.pfx-{v}::after{{display:none}}')


def banner_css(v, art):
    return f'.banner.bn-{v}{{background:{svg(art, "0 0 800 240", "preserveAspectRatio=" + chr(39) + "xMidYMid slice" + chr(39))} center/cover no-repeat}}'


def name_css(v, color, shadows, flick=None):
    """Couleur unie + halo ; flick = nom de keyframes « scintillement » (opacité du halo) ajoutées ici."""
    css = f'.nf-{v}{{color:{color};text-shadow:{shadows}' + (f';animation:nf{v.replace("-", "")} 5s ease-in-out infinite' if flick else "") + "}"
    if flick:
        css += f'@keyframes nf{v.replace("-", "")}{{{flick}}}@media (prefers-reduced-motion:reduce){{.nf-{v}{{animation:none}}}}'
    return css


def sprite(inner, vb="-12 -12 24 24"):
    return rnd(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{inner}</svg>')


def write(pack_id, script, data):
    out = os.path.join(ROOT, "packs", pack_id + ".js")
    data = dict(data, curs={k: [rnd(v[0])] + v[1:] for k, v in data.get("curs", {}).items()})
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(f"// Généré par tools/{script} : ne pas modifier à la main.\nxmAdd(" + json.dumps(data, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
