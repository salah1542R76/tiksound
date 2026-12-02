"""Outils communs aux packs v2 (Requin, Mantas, Portails, Grèce) : formes « illustration » à contour épais et ombrage en aplats."""
import itertools
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re
from decorations import A, star  # noqa: E402,F401
from decorations import svg as _svg  # noqa: E402


def _r1(m):
    t = "%g" % round(float(m.group(1)), 1)
    return "-" + t[2:] if t.startswith("-0.") else (t[1:] if t.startswith("0.") else t)


def svg(inner, vb, extra=""):
    """Comme decorations.svg, mais arrondit les nombres à 1 décimale (poids)."""
    return _svg(re.sub(r"(?<![\d.#])(-?\d*\.\d{2,})", _r1, inner), vb, extra)


_n = itertools.count(1)


def uid(p="c"):
    return f"{p}{next(_n)}"


def lg(i, stops, x1=0, y1=0, x2=0, y2=1):
    s = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops)
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def rg(i, stops, cx=.5, cy=.5, r=.5):
    s = "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>'


def blob(d, base, shade, out, w=3, hi=None, hic="#fff", hop=.45, dx=-2.4, dy=-2.8, tf=""):
    """Forme épaisse : fond `shade`, forme `base` décalée vers le haut gauche (le croissant restant fait l'ombre), reflet `hi`, contour sombre."""
    c = uid()
    t = f' transform="{tf}"' if tf else ""
    return (f'<g{t}><clipPath id="{c}"><path d="{d}"/></clipPath><path d="{d}" fill="{shade}"/>'
            f'<g clip-path="url(#{c})"><path d="{d}" fill="{base}" transform="translate({dx} {dy})"/>'
            + (f'<path d="{hi}" fill="{hic}" opacity="{hop}"/>' if hi else "")
            + f'</g><path d="{d}" fill="none" stroke="{out}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/></g>')


def ell(cx, cy, rx, ry, base, shade, out, w=3, rot=0, hi=True):
    d = f"M{cx - rx} {cy}a{rx} {ry} 0 1 0 {2 * rx} 0a{rx} {ry} 0 1 0 {-2 * rx} 0Z"
    h = f"M{cx - rx * .6:.1f} {cy - ry * .2:.1f}a{rx * .5:.1f} {ry * .4:.1f} 0 0 1 {rx * .8:.1f} {-ry * .5:.1f}a{rx * .6:.1f} {ry * .6:.1f} 0 0 0 {-rx * .8:.1f} {ry * .5:.1f}Z" if hi else None
    return blob(d, base, shade, out, w, h, tf=f"rotate({rot} {cx} {cy})" if rot else "")


def pol(cx, cy, r, a):
    t = math.radians(a)
    return cx + r * math.cos(t), cy + r * math.sin(t)


def ring_pts(cx, cy, r, a0, a1, n):
    return [(a0 + (a1 - a0) * i / (n - 1) if n > 1 else a0) for i in range(n)]


def sparkle(x, y, s, fill="#fff", d=0, dur=2.4, out=None):
    st = f' stroke="{out}" stroke-width=".8"' if out else ""
    return (f'<path {A("tw", dur, delay=d)} fill="{fill}"{st} d="M{x} {y - s}Q{x} {y} {x + s} {y}Q{x} {y} {x} {y + s}Q{x} {y} {x - s} {y}Q{x} {y} {x} {y - s}Z"/>')


# ── CSS ────────────────────────────────────────────────────────────────────────
def frame_css(v, art, vb, glow, inset=26):
    return (f'.av.fr-{v}::before{{inset:-{inset}%;border-radius:0;border:0;background:{svg(art, vb)} center/100% 100% no-repeat;'
            f'-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px {glow}) drop-shadow(0 2px 3px #000a)}}.fr-{v}::after{{content:none}}')


def pframe_css(v, border, slice_, bw, top, top_h, top_up, bot, bot_w, bot_h, glow):
    """border = SVG carré (côté 3×slice_) en 9 cases ; top = pièce en haut au centre (déborde de top_up px) ; bot = pièce en bas à droite."""
    side = slice_ * 3
    return (f'.pfr.pf-{v}{{box-shadow:none;background:none;filter:drop-shadow(0 0 5px {glow}) drop-shadow(0 2px 3px #0008)}}'
            f'.pfr.pf-{v}::after{{border:{bw}px solid transparent;border-image:{svg(border, f"0 0 {side} {side}", f"width={chr(34)}{side}{chr(34)} height={chr(34)}{side}{chr(34)}")} {slice_} / {bw}px round;'
            f'background:{bot} right {bw + 4}px bottom {bw + 4}px/{bot_w}px {bot_h}px no-repeat;background-origin:border-box}}'
            f'.pfr.pf-{v}::before{{inset:-{top_up}px 0 auto 0;height:{top_h}px;z-index:2;background:{top} center top/auto 100% no-repeat}}')


def pfx_css(v, scene):
    return (f'.pfx-{v}::before{{background:{svg(scene, "0 0 300 300", "preserveAspectRatio=" + chr(39) + "xMidYMax slice" + chr(39))} center/cover no-repeat;animation:none;top:0;bottom:0}}'
            f'.pfx-{v}::after{{display:none}}')


def banner_css(v, art):
    return f'.banner.bn-{v}{{background:{svg(art, "0 0 800 240", "preserveAspectRatio=" + chr(39) + "xMidYMid slice" + chr(39))} center/cover no-repeat}}'


def name_css(v, color, g1, g2, g3=None):
    sh = f"0 0 3px {g1},0 0 10px {g2}" + (f",0 0 20px {g3}" if g3 else "")
    return f'.nf-{v}{{color:{color};text-shadow:0 1px 0 #0006,{sh}}}'


def sprite(inner, vb="0 0 20 20"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{inner}</svg>'


def write(pack_id, script, data):
    import json
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", pack_id + ".js")
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"// Généré par tools/{script} : ne pas modifier à la main.\nxmAdd(" + json.dumps(data, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")


def border9(edge, corner, s=24):
    """Carré 3s × 3s pour border-image : `edge` dessiné dans la case du haut (x s..2s, y 0..s), `corner` dans la case haut gauche ;
    les autres côtés et coins sont les mêmes dessins tournés."""
    c = 1.5 * s
    out = f"<g>{edge}</g><g>{corner}</g>"
    for a in (90, 180, 270):
        out += f'<g transform="rotate({a} {c} {c})">{edge}</g><g transform="rotate({a} {c} {c})">{corner}</g>'
    return out
