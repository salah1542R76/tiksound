"""Outils v4 (kit d : sirènes, portails, requin, mantas, automne, Grèce) : cartes de profil (`pcard`) et effets scénarisés.

Cartes : décor illustré en haut (::before), matière texturée sombre en bas (feTurbulence), détail en bas à droite,
voile animé discret (::after, coupé en mouvement réduit). Effets : un SVG animé en 3 actes, viewBox 360×340
(zone sûre x 36–324, y 35–305 ; avatar ≈ x 20–180, y 155–280 ; pseudo en bas à gauche).
Créations originales pour TikWave. S'appuie sur v3kit_a (lecture seule).
"""
import math
import os
import random
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_a import G, P, REDUCE, TW, crm, f, frame_css, lg, name_css, pframe_css, raw, rg, rnd, write  # noqa: E402,F401

FXVB = "0 0 360 340"


def uri(inner, vb, par="xMidYMid slice"):
    s = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{vb}' preserveAspectRatio='{par}'>"
         f"<style>{TW}{REDUCE}</style>{rnd(inner)}</svg>").replace('"', "'")
    return 'url("data:image/svg+xml,' + urllib.parse.quote(s, safe=" =:/,.-()'<>;{}!*@[]+?&|~^$_") + '")'


def kf(name, *steps):
    """kf("a", (0, "opacity:0"), (100, "opacity:1")) → @keyframes."""
    return f"@keyframes {name}{{" + "".join(f"{k}%{{{v}}}" for k, v in steps) + "}"


def once(name, dur, delay=0, timing="ease-in-out", origin=None):
    o = f"transform-origin:{origin};" if origin else ""
    return f"{o}animation:{name} {f(dur)}s {timing} {f(delay)}s 1 both"


def loop(name, dur, delay=0, timing="ease-in-out", origin=None):
    o = f"transform-origin:{origin};" if origin else ""
    return f"{o}animation:{name} {f(dur)}s {timing} {f(delay)}s infinite"


def g(inner, style="", tr=""):
    return f'<g{f" style={chr(34)}{style}{chr(34)}" if style else ""}{f" transform={chr(34)}{tr}{chr(34)}" if tr else ""}>{inner}</g>'


def noise(i, freq, oct_=3, seed=1, mat="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0", kind="fractalNoise", extra="", srgb=False):
    """Filtre de matière : bruit coloré par une matrice (alpha piloté par le bruit)."""
    # en notation e-3 : l'arrondi à 1 décimale de rnd() ramènerait .006 à 0 (bruit plat)
    fr = " ".join(f"{float(v) * 1000:g}e-3" for v in str(freq).split())
    ci = ' color-interpolation-filters="sRGB"' if srgb else ""
    return (f'<filter id="{i}" x="0" y="0" width="100%" height="100%"{ci}><feTurbulence type="{kind}" baseFrequency="{fr}" numOctaves="{oct_}" seed="{seed}" stitchTiles="stitch"/>'
            f'<feColorMatrix values="{mat}"/>{extra}</filter>')


def blurf(i, s):
    return f'<filter id="{i}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{s}"/></filter>'


def ridge(R, x0, x1, y, amp, n=24, bottom=400, rough=.5):
    """Ligne de crête irrégulière fermée vers le bas."""
    pts, h = [], 0
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        h = h * rough + R.uniform(-amp, amp) * (1 - rough)
        pts.append((x, y + h + amp * .6 * math.sin(i * .7 + R.random())))
    d = "M" + P(x0, bottom) + "L" + "L".join(P(*p) for p in pts) + "L" + P(x1, bottom) + "Z"
    return d


def wave_line(x0, x1, y, amp, step, phase=0, close=None):
    d = f"M{P(x0, y)}"
    x, k = x0, 0
    while x < x1:
        d += f"Q{P(x + step / 2, y + (amp if k % 2 == 0 else -amp) + phase)} {P(x + step, y)}"
        x += step
        k += 1
    if close is not None:
        d += f"L{P(x1, close)}L{P(x0, close)}Z"
    return d


def glint(x, y, s, fill="#fff", op=1, style=""):
    st = f' style="{style}"' if style else ""
    return (f'<path{st} opacity="{op}" fill="{fill}" d="M{P(x, y - s)}Q{P(x + s * .12, y - s * .12)} {P(x + s, y)}Q{P(x + s * .12, y + s * .12)} {P(x, y + s)}'
            f'Q{P(x - s * .12, y + s * .12)} {P(x - s, y)}Q{P(x - s * .12, y - s * .12)} {P(x, y - s)}Z"/>')


def stars(R, n, x0, x1, y0, y1, rmax=1.2, col="#fff", tw=.4):
    out = ""
    for _ in range(n):
        x, y, r = R.uniform(x0, x1), R.uniform(y0, y1), R.uniform(.25, rmax)
        st = f' style="animation:tw {R.uniform(2, 5):.1f}s ease-in-out -{R.uniform(0, 5):.1f}s infinite"' if R.random() < tw else ""
        out += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{col}" opacity="{R.uniform(.4, 1):.2f}"{st}/>'
    return out


def puff(R, cx, cy, w, h, n=9, fill="#fff", op=1, shade=None):
    """Nuage / écume : amas de cercles, ombre dessous facultative."""
    out = ""
    if shade:
        out += f'<ellipse cx="{f(cx)}" cy="{f(cy + h * .3)}" rx="{f(w * .5)}" ry="{f(h * .3)}" fill="{shade}"/>'
    for i in range(n):
        t = i / max(1, n - 1)
        x = cx - w / 2 + w * t + R.uniform(-w * .05, w * .05)
        r = h * (.35 + .65 * math.sin(math.pi * t)) * R.uniform(.7, 1.05)
        out += f'<circle cx="{f(x)}" cy="{f(cy - r * .4)}" r="{f(r)}"/>'
    return f'<g fill="{fill}" opacity="{op}">{out}</g>'


def drops(R, n, cx, cy, spread, up, rmin=.8, rmax=2.6, fill="#fff", dur=1.2, delay=0, kname="drop"):
    """Gerbe de gouttes en arc (chaque goutte : --dx, --dy, chute)."""
    out = ""
    for _ in range(n):
        a = R.uniform(-1, 1)
        dx, dy = a * spread, -up * R.uniform(.5, 1)
        r = R.uniform(rmin, rmax)
        out += (f'<g style="--dx:{dx:.0f}px;--dy:{dy:.0f}px;{once(kname, R.uniform(dur * .8, dur * 1.2), delay + R.uniform(0, .15), "cubic-bezier(.2,.6,.4,1)")}">'
                f'<ellipse cx="{f(cx)}" cy="{f(cy)}" rx="{f(r * .8)}" ry="{f(r)}" fill="{fill}"/></g>')
    return out


DROP_KF = kf("drop", (0, "transform:translate(0,0);opacity:0"), (10, "opacity:1"), (55, "transform:translate(calc(var(--dx)*.8),var(--dy))"),
             (100, "transform:translate(var(--dx),calc(var(--dy)*.1 + 30px));opacity:0"))


def fx_css(v, scene, extra_kf=""):
    """Effet de profil : format exact relu par l'appli (`::before{background:url("data:image/svg+xml,`)."""
    inner = f"<style>{extra_kf}</style>" + scene if extra_kf else scene
    return (f'.pfx-{v}::before{{background:{uri(inner, FXVB)} center/cover no-repeat;animation:none;top:0;bottom:0;left:0;right:0}}'
            f'.pfx-{v}::after{{display:none}}')


def pcard_css(v, top, tex, detail, over="", base="#0b1018", top_h="64%", top_vb="0 0 440 240",
              detail_vb="0 0 200 140", detail_size="auto 40%", over_vb="0 0 440 400", fade="#000 70%,#0000 99%", banner=False):
    """Carte de profil : fond = détail bas droite + matière ; ::before = scène du haut ; ::after = voile animé (facultatif).
    banner=True : l'ancien bandeau `.banner.bn-<v>` (plus vendu) reprend la même scène, écrite une seule fois (poids)."""
    css = (f".pcd-{v}{{background:{uri(detail, detail_vb, 'xMaxYMax meet')} right 0 bottom 0/{detail_size} no-repeat,"
           f"{uri(tex, '0 0 440 400', 'xMidYMax slice')} center bottom/cover no-repeat,{base}}}"
           f".pcd-{v}::before{{bottom:auto;height:{top_h};-webkit-mask:linear-gradient({fade});mask:linear-gradient({fade})}}"
           f".pcd-{v}::before{(',.banner.bn-' + v) if banner else ''}{{background:{uri(top, top_vb, 'xMidYMax slice')} center bottom/cover no-repeat}}")
    if over:
        css += (f".pcd-{v}::after{{background:{uri(over, over_vb, 'xMidYMin slice')} center top/cover no-repeat}}"
                f"html[data-motion=off] .pcd-{v}::after{{display:none}}")
    else:
        css += f".pcd-{v}::after{{content:none}}"
    return css


def sprite(inner, vb):
    return raw(inner, vb)
