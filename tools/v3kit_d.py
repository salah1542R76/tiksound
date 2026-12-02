"""Outils de dessin v3 (kit « d ») : dégradés 3-4 tons, contour fin teinté, lumière de bord, nuages volumétriques,
étincelles, feux d'artifice, drapeau en tissu qui ondule (bandes animées + plis ombrés). Packs lunar-dream, lunar-new-year,
ancient-greece, israel, algerie. Animations : transform / opacity seulement (KF de decorations.py coupe tout en mouvement réduit)."""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, svg  # noqa: E402,F401

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def f1(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def lg(i, *stops, x1=0, y1=0, x2=0, y2=1):
    n = len(stops) - 1 or 1
    s = ""
    for k, c in enumerate(stops):
        c, o = c if isinstance(c, tuple) else (c, 1)
        s += f'<stop offset="{k / n:.2f}" stop-color="{c}"' + (f' stop-opacity="{o}"' if o != 1 else "") + "/>"
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def rg(i, *stops, cx=.5, cy=.5, r=.5, fx=None, fy=None):
    n = len(stops) - 1 or 1
    s = ""
    for k, c in enumerate(stops):
        c, o = c if isinstance(c, tuple) else (c, 1)
        s += f'<stop offset="{k / n:.2f}" stop-color="{c}"' + (f' stop-opacity="{o}"' if o != 1 else "") + "/>"
    fo = (f' fx="{fx}"' if fx is not None else "") + (f' fy="{fy}"' if fy is not None else "")
    return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}"{fo}>{s}</radialGradient>'


def blur(i, sd):
    return f'<filter id="{i}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{sd}"/></filter>'


def dd(*items):
    return {re.search(r'id="(\w+)"', x).group(1): x for x in items}


def use(i, x=0, y=0, s=1, rot=0, sy=None, extra=""):
    t = f"translate({f1(x)} {f1(y)})" + (f" rotate({f1(rot)})" if rot else "")
    if sy is not None:
        t += f" scale({f1(s) if abs(s) >= .1 else f'{s:.2f}'} {f1(sy) if abs(sy) >= .1 else f'{sy:.2f}'})"
    elif s != 1:
        t += f" scale({s:.2f})"
    return f'<use href="#{i}" transform="{t}" {extra}/>'


def sv(inner, vb, defs, style="", extra=""):
    """svg() qui ne garde que les définitions servies."""
    need, todo = [], re.findall(r'#(\w+)', inner)
    while todo:
        i = todo.pop()
        if i in defs and i not in need:
            need.append(i)
            todo += re.findall(r'#(\w+)', defs[i])
    g = "".join(defs[i] for i in need)
    return svg((f"<defs>{g}</defs>" if g else "") + (f"<style>{style}</style>" if style else "") + inner, vb, extra)


def raw_svg(inner, vb, defs, style=""):
    """SVG brut (curseurs, sprites de traînée)."""
    need, todo = [], re.findall(r'#(\w+)', inner)
    while todo:
        i = todo.pop()
        if i in defs and i not in need:
            need.append(i)
            todo += re.findall(r'#(\w+)', defs[i])
    g = "".join(defs[i] for i in need)
    return (f"<defs>{g}</defs>" if g else "") + (f"<style>{style}</style>" if style else "") + inner


def an(name, dur, delay=0, origin=None, it="infinite", tf="ease-in-out", extra=""):
    o = f"transform-origin:{origin};" if origin else ""
    return f'style="{o}animation:{name} {dur}s {tf} {f1(delay)}s {it}{";" + extra if extra else ""}"'


def pol(cx, cy, r, a):
    t = math.radians(a)
    return cx + r * math.cos(t), cy + r * math.sin(t)


def path(d, fill, ol=None, w=1.2, extra=""):
    s = f' stroke="{ol}" stroke-width="{w}" stroke-linejoin="round"' if ol else ""
    return f'<path d="{d}" fill="{fill}"{s} {extra}/>'


def line(d, c, w=1, o=1, extra=""):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"' + (f' opacity="{o}"' if o != 1 else "") + f" {extra}/>"


def spark(x, y, s, c="#fff", rot=0):
    """Étincelle à 4 branches fines."""
    k = s * .16
    d = f"M0 {-s}Q{k} {-k} {s} 0Q{k} {k} 0 {s}Q{-k} {k} {-s} 0Q{-k} {-k} 0 {-s}Z"
    return f'<path d="{d}" fill="{c}" transform="translate({f1(x)} {f1(y)})' + (f' rotate({rot})' if rot else "") + '"/>'


def twinkle(x, y, s, c, dur=2.6, delay=0, rot=0):
    return f'<g transform="translate({f1(x)} {f1(y)})"><g {an("tws", dur, -delay, "0 0")}>{spark(0, 0, s, c, rot)}</g></g>'


def star5(R, r, n=5, rot=-90, cx=0, cy=0):
    pts = []
    for i in range(2 * n):
        x, y = pol(cx, cy, R if i % 2 == 0 else r, rot + i * 180 / n)
        pts.append(f"{f1(x)} {f1(y)}")
    return "M" + "L".join(pts) + "Z"


def cloud_d(blobs, k=.82):
    """Contour d'un nuage : union d'ellipses (x, y, r) un peu aplaties, en un seul chemin."""
    return "".join(f"M{f1(x - r)} {f1(y)}a{f1(r)} {f1(r * k)} 0 1 0 {f1(2 * r)} 0a{f1(r)} {f1(r * k)} 0 1 0 {f1(-2 * r)} 0Z" for x, y, r in blobs)


def mass(x0, x1, y, r0, r1, seed, rows=2):
    """Amas de nuage irrégulier entre x0 et x1 : gros dômes au milieu, petits aux bords, une rangée basse."""
    import random
    rnd = random.Random(seed)
    out, x = [], x0
    while x < x1:
        t = (x - x0) / max(x1 - x0, 1)
        r = r0 + (r1 - r0) * math.sin(math.pi * t) * rnd.uniform(.7, 1.1)
        out.append((x, y - r * .35 + rnd.uniform(-3, 3), r))
        x += r * rnd.uniform(.9, 1.3)
    for _ in range(rows - 1):
        x = x0 + 8
        while x < x1 - 8:
            r = r0 * rnd.uniform(.6, .95)
            out.append((x, y + r * .5, r))
            x += r * rnd.uniform(1.3, 1.8)
    return out


def cloud(blobs, body, rim, shade=None, dy=1.6):
    """Nuage volumétrique : bord éclairé (rim) en dessous, corps décalé vers le bas, ombre en bas."""
    d = cloud_d(blobs)
    out = f'<path d="{d}" fill="{rim}"/>' + f'<path d="{d}" fill="{body}" transform="translate(0 {dy})"/>'
    if shade:
        out += f'<path d="{d}" fill="{shade}" transform="translate(0 {dy * 3.2:.1f}) scale(1 .97)" opacity=".55"/>'
    return out


def burst(x, y, r, cols, delay, dur=1.9, n=14, w=1.6, trail=True):
    """Feu d'artifice : rayons qui s'ouvrent puis tombent et s'éteignent (une seule fois)."""
    out = f'<g transform="translate({f1(x)} {f1(y)})"><g style="opacity:0;animation:fwo {dur}s ease-out {f1(delay)}s both">'
    out += f'<g style="animation:fws {dur}s cubic-bezier(.1,.8,.3,1) {f1(delay)}s both">'
    for i in range(n):
        a = i * 360 / n + (7 if i % 2 else 0)
        c = cols[i % len(cols)]
        rr = r * (1 if i % 2 == 0 else .78)
        x2, y2 = pol(0, 0, rr, a)
        x1, y1 = pol(0, 0, rr * .45, a)
        out += line(f"M{f1(x1)} {f1(y1)}L{f1(x2)} {f1(y2)}", c, w) + f'<circle cx="{f1(x2)}" cy="{f1(y2)}" r="{f1(w * .9)}" fill="#fff"/>'
    out += f'<circle r="{f1(r * .3)}" fill="{cols[0]}" opacity=".5"/></g></g></g>'
    if trail:
        out += (f'<g transform="translate({f1(x)} {f1(y)})"><g style="opacity:0;animation:rkt .7s ease-in {f1(delay - .7)}s both">'
                + line(f"M0 0L0 {f1(r * 1.6)}", cols[0], 1.2, .8) + '<circle r="1.6" fill="#fff"/></g></g>')
    return out


FX_STYLE = ("@keyframes tws{0%,100%{opacity:.25;transform:scale(.6)}50%{opacity:1;transform:scale(1)}}"
            "@keyframes fws{0%{transform:scale(.1)}100%{transform:scale(1) translateY(6px)}}"
            "@keyframes fwo{0%{opacity:0}8%{opacity:1}60%{opacity:1}100%{opacity:0}}"
            "@keyframes rkt{0%{opacity:0;transform:translateY(60px)}20%{opacity:1}100%{opacity:1;transform:none}}"
            "@keyframes gone{0%,70%{opacity:1}100%{opacity:0}}@keyframes calm{0%,75%{opacity:0}100%{opacity:1}}"
            "@keyframes inn{from{opacity:0}to{opacity:1}}"
            "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-2px)}}"
            "@keyframes sway{0%{transform:rotate(-4deg)}100%{transform:rotate(4deg)}}"
            "@keyframes drift{0%{transform:translateX(-6px)}100%{transform:translateX(6px)}}"
            "@keyframes glow{0%,100%{opacity:.55}50%{opacity:1}}"
            "@keyframes shine{0%,60%{transform:translateX(-120px)}100%{transform:translateX(120px)}}"
            "@keyframes fw{from{transform:translateY(calc(var(--a)*-1px))}to{transform:translateY(calc(var(--a)*1px))}}"
            "@keyframes fsd{from{opacity:0}to{opacity:var(--o)}}")


def wave_flag(pid, w, h, n=16, amp=(.3, 3), dur=1.1, k=1.6, shade=.38, light=.3, gap=.5):
    """Drapeau en tissu : n bandes verticales remplies du motif `pid` (pattern userSpaceOnUse de taille w×h),
    chacune monte et descend avec un décalage de phase (vague qui court du mât vers le bout), avec plis ombrés / éclairés
    au quart de période. Coin haut gauche en (0, 0)."""
    sw = w / n
    out = ""
    for i in range(n):
        t = i / (n - 1)
        a = amp[0] + (amp[1] - amp[0]) * t
        dl = -(1 - t) * dur * k
        x = i * sw
        r = f'x="{f1(x)}" width="{f1(sw + gap)}" height="{f1(h)}"'
        out += f'<rect {r} fill="url(#{pid})" style="--a:{f1(a)};animation:fw {dur}s ease-in-out {f1(dl)}s infinite alternate"/>'
        if shade:
            out += (f'<rect {r} fill="#000" style="--a:{f1(a)};--o:{shade};animation:fw {dur}s ease-in-out {f1(dl)}s infinite alternate,'
                    f'fsd {dur}s ease-in-out {f1(dl - dur / 2)}s infinite alternate"/>')
        if light:
            out += (f'<rect {r} fill="#fff" style="--a:{f1(a)};--o:{light};animation:fw {dur}s ease-in-out {f1(dl)}s infinite alternate,'
                    f'fsd {dur}s ease-in-out {f1(dl + dur / 2)}s infinite alternate"/>')
    return out


def write(pack, name):
    out = os.path.join(ROOT, "packs", name + ".js")
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"// Généré par tools/pack_{name.replace('-', '_')}.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(pack, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")


def flag_on_pole(pid, w, h, pole_h, n=16, amp=(.2, 1.9), dur=1.1, gold="url(#pole)"):
    """Mât doré (pied en bas à (0, 0)) et drapeau qui ondule accroché en haut, vers la droite. Le motif `pid` fait w×h."""
    top = -pole_h
    out = f'<rect x="-1.3" y="{f1(top)}" width="2.6" height="{f1(pole_h)}" rx="1.2" fill="{gold}" stroke="#5a3a0a" stroke-width=".4"/>'
    out += f'<g transform="translate(1.2 {f1(top + 2)})">' + wave_flag(pid, w, h, n, amp, dur, shade=.42, light=0) + "</g>"
    out += f'<circle cy="{f1(top - 1.6)}" r="2.6" fill="{gold}" stroke="#5a3a0a" stroke-width=".4"/><circle cx="-.8" cy="{f1(top - 2.4)}" r=".8" fill="#fff" opacity=".8"/>'
    return out


def heart_pts(n, s, cx, cy):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        out.append((cx + x * s, cy + y * s))
    return out
