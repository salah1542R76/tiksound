"""Boîte à outils v3 (kit « e ») : corps serpentins ombrés, nuages, perles, étincelles. Dessins originaux pour TikWave.

Utilisé par tools/pack_jade_dragon.py et tools/pack_neon_chaos.py.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import urllib.parse  # noqa: E402



def _h(c):
    c = c.lstrip("#")
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def mix(a, b, t):
    return "#%02x%02x%02x" % tuple(round(p + (q - p) * t) for p, q in zip(_h(a), _h(b)))


def f(v):
    s = "%.1f" % v
    s = s.rstrip("0").rstrip(".") if "." in s else s
    return "0" if s in ("-0", "") else s


def crm(pts, closed=True, k=1 / 6):
    """Courbe lisse passant par les points (Catmull-Rom vers Bézier)."""
    n = len(pts)
    P = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
    d = f"M{f(pts[0][0])} {f(pts[0][1])}"
    for i in range(n if closed else n - 1):
        p0, p1, p2, p3 = P(i - 1), P(i), P(i + 1), P(i + 2)
        c2 = f"{f(p2[0] - (p3[0] - p1[0]) * k)} {f(p2[1] - (p3[1] - p1[1]) * k)} {f(p2[0])} {f(p2[1])}"
        # le 1er point de contrôle Catmull-Rom est le reflet du précédent : « S » suffit (plus léger)
        d += f"S{c2}" if i else f"C{f(p1[0] + (p2[0] - p0[0]) * k)} {f(p1[1] + (p2[1] - p0[1]) * k)} {c2}"
    return d + ("Z" if closed else "")


def poly(pts, close=True):
    return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + ("Z" if close else "")


def sample(ctrl, n):
    """n points régulièrement espacés sur la courbe Catmull-Rom qui passe par ctrl."""
    m = len(ctrl)
    P = lambda i: ctrl[max(0, min(m - 1, i))]
    dense = []
    for i in range(m - 1):
        p0, p1, p2, p3 = P(i - 1), P(i), P(i + 1), P(i + 2)
        for s in range(16):
            t = s / 16
            t2, t3 = t * t, t * t * t
            dense.append(tuple(.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3)
                               for a, b, c, d in zip(p0, p1, p2, p3)))
    dense.append(ctrl[-1])
    L = [0]
    for a, b in zip(dense, dense[1:]):
        L.append(L[-1] + math.dist(a, b))
    out, j = [], 0
    for k in range(n):
        target = L[-1] * k / (n - 1)
        while j < len(L) - 2 and L[j + 1] < target:
            j += 1
        seg = (L[j + 1] - L[j]) or 1
        u = (target - L[j]) / seg
        out.append((dense[j][0] + (dense[j + 1][0] - dense[j][0]) * u, dense[j][1] + (dense[j + 1][1] - dense[j][1]) * u))
    return out


def frames(pts, side=1):
    """Tangente T et normale « dos » N (à gauche du sens de marche quand side=1) pour chaque point."""
    T, N = [], []
    for i in range(len(pts)):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy) or 1
        T.append((dx / n, dy / n))
        N.append((side * dy / n, -side * dx / n))
    return T, N


def tube(pts, W, side=1, off=None, tip=True):
    """Contour d'un corps qui s'amincit : W[i] = demi-largeur, off[i] = décalage du centre vers le dos."""
    T, N = frames(pts, side)
    off = off or [0] * len(pts)
    c = [(p[0] + n[0] * o, p[1] + n[1] * o) for p, n, o in zip(pts, N, off)]
    up = [(q[0] + n[0] * w, q[1] + n[1] * w) for q, n, w in zip(c, N, W)]
    lo = [(q[0] - n[0] * w, q[1] - n[1] * w) for q, n, w in zip(c, N, W)]
    end = [(c[-1][0] + T[-1][0] * W[-1] * 1.6, c[-1][1] + T[-1][1] * W[-1] * 1.6)] if tip else []
    return crm(up + end + lo[::-1]), up, lo, T, N


def lg(id_, stops, x1=0, y1=0, x2=0, y2=1, units=""):
    u = f' gradientUnits="userSpaceOnUse"' if units else ""
    s = "".join(f'<stop offset="{o}" stop-color="{c}"{"" if a == 1 else f" stop-opacity={chr(34)}{a}{chr(34)}"}/>'
                for o, c, *r in stops for a in [r[0] if r else 1])
    return f'<linearGradient id="{id_}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"{u}>{s}</linearGradient>'


def rg(id_, stops, cx=.5, cy=.5, r=.5, fx=None, fy=None):
    fo = f' fx="{fx}" fy="{fy}"' if fx is not None else ""
    s = "".join(f'<stop offset="{o}" stop-color="{c}"{"" if a == 1 else f" stop-opacity={chr(34)}{a}{chr(34)}"}/>'
                for o, c, *r_ in stops for a in [r_[0] if r_ else 1])
    return f'<radialGradient id="{id_}" cx="{cx}" cy="{cy}" r="{r}"{fo}>{s}</radialGradient>'


def sparkle(x, y, s, c="#fff", d=0, dur=2.4, o=1):
    """Éclat à 4 branches fines, scintillant."""
    return (f'<path style="animation:tw {dur}s ease-in-out {-d}s infinite" opacity="{o}" fill="{c}" d="M{f(x)} {f(y - s)}Q{f(x + s * .14)} {f(y - s * .14)} {f(x + s)} {f(y)}'
            f'Q{f(x + s * .14)} {f(y + s * .14)} {f(x)} {f(y + s)}Q{f(x - s * .14)} {f(y + s * .14)} {f(x - s)} {f(y)}Q{f(x - s * .14)} {f(y - s * .14)} {f(x)} {f(y - s)}Z"/>')


# Seulement les animations communes dont ce kit se sert (scintillement, lueur) ; coupées en mouvement réduit
KF = ("@keyframes tw{0%,100%{opacity:.2}50%{opacity:1}}@keyframes glow{0%,100%{opacity:.75}50%{opacity:1}}"
      "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")


def svg(inner, vb, extra=""):
    """Comme decorations.svg, en plus léger : apostrophes, et < > laissés tels quels (permis dans une URL data: entre guillemets)."""
    s = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{vb}' {extra}><style>{KF}</style>{inner.replace(chr(34), chr(39))}</svg>"
    return 'url("data:image/svg+xml,' + urllib.parse.quote(s, safe=" =:/,.-()'<>;!*@") + '")'


def sprite(inner, vb="0 0 20 20"):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{inner}</svg>'


def frame_css(v, art, vb, glow, inset=26):
    return (f'.av.fr-{v}::before{{inset:-{inset}%;border-radius:0;border:0;background:{svg(art, vb)} center/100% 100% no-repeat;'
            f'-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px {glow}) drop-shadow(0 2px 3px #000a)}}.fr-{v}::after{{content:none}}')


def pfx_css(v, scene):
    return (f'.pfx-{v}::before{{background:{svg(scene, "0 0 300 300", "preserveAspectRatio=" + chr(39) + "xMidYMax slice" + chr(39))} center/cover no-repeat;animation:none;top:0;bottom:0}}'
            f'.pfx-{v}::after{{display:none}}')


def banner_css(v, art):
    return f'.banner.bn-{v}{{background:{svg(art, "0 0 800 240", "preserveAspectRatio=" + chr(39) + "xMidYMid slice" + chr(39))} center/cover no-repeat}}'


def write(pack_id, script, data):
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", pack_id + ".js")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(f"// Généré par tools/{script} : ne pas modifier à la main.\nxmAdd(" + json.dumps(data, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
