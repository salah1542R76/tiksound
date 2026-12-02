"""Outils de dessin v3 (kit « c ») pour les packs dark-folklore, ink-steel, magic-portals, starlight-magic, crystal-cavern.

Rendu « illustration » : dégradés 3–4 tons, contour fin teinté, lumière de bord, reflets ; animations en transform / opacity
seulement, coupées par prefers-reduced-motion. Les SVG sont encodés en data URI avec des apostrophes (plus légers que %22)
et des nombres arrondis à 1 décimale.
"""
import json
import math
import os
import re
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Animations communes (n'entrent dans un SVG que si elles y servent)
KEYS = {
    "tw": "{0%,100%{opacity:.15}50%{opacity:1}}",
    "gl": "{0%,100%{opacity:.55}50%{opacity:1}}",
    "bob": "{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}",
    "bob2": "{0%,100%{transform:translate(0,0)}50%{transform:translate(2px,-4px)}}",
    "sw": "{0%{transform:rotate(-4deg)}100%{transform:rotate(4deg)}}",
    "swl": "{0%{transform:rotate(-1.5deg)}100%{transform:rotate(1.5deg)}}",
    "fl": "{0%,100%{transform:scale(1,1)}30%{transform:scale(.92,1.08)}60%{transform:scale(1.06,.94)}}",
    "spin": "{to{transform:rotate(1turn)}}",
    "rspin": "{to{transform:rotate(-1turn)}}",
    "up": "{0%{transform:translateY(0);opacity:0}20%{opacity:1}100%{transform:translateY(-26px);opacity:0}}",
    "dr": "{0%{transform:translateX(-6px)}100%{transform:translateX(6px)}}",
    "fall": "{0%{transform:translate(0,-20px) rotate(0);opacity:0}10%{opacity:1}90%{opacity:1}100%{transform:translate(30px,var(--h,260px)) rotate(300deg);opacity:0}}",
    "flap": "{0%,100%{transform:rotate(0)}50%{transform:rotate(-9deg)}}",
    "flapr": "{0%,100%{transform:rotate(0)}50%{transform:rotate(9deg)}}",
    "pul": "{0%,100%{transform:scale(1)}50%{transform:scale(1.12)}}",
}
RM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def _r1(m):
    t = "%g" % round(float(m.group(1)), 1)
    return "-" + t[2:] if t.startswith("-0.") else (t[1:] if t.startswith("0.") else t)


def rnd(s):
    return re.sub(r"(?<![\d.#a-zA-Z])(-?\d*\.\d{2,})", _r1, s)


def an(name, dur, delay=0, it="infinite", tf="ease-in-out", origin=None, box=False, fill=""):
    """Attribut style d'animation. box=True : origine au centre de l'élément (transform-box:fill-box)."""
    o = "transform-box:fill-box;transform-origin:center;" if box else (f"transform-origin:{origin};" if origin else "")
    return f'style="{o}animation:{name} {dur}s {tf} {-delay if it == "infinite" else delay}s {it} {fill}"'.replace(" \"", "\"")


def dd(*items):
    return {re.search(r'id="(\w+)"', x).group(1): x for x in items}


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
    f = (f' fx="{fx}"' if fx is not None else "") + (f' fy="{fy}"' if fy is not None else "")
    return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}"{f}>{s}</radialGradient>'


def P(d, fill, ol=None, w=1.2, extra=""):
    """Forme : aplat (souvent un dégradé) + contour fin teinté."""
    st = f' stroke="{ol}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' if ol else ""
    return f'<path d="{d}" fill="{fill}"{st} {extra}/>'.replace(" />", "/>")


def L(d, c, w=1, o=1, extra=""):
    """Trait sans remplissage (nervure, reflet, lumière de bord)."""
    op = f' opacity="{o}"' if o != 1 else ""
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"{op} {extra}/>'.replace(" />", "/>")


def use(i, x=0, y=0, s=1, rot=0, sy=None, extra=""):
    t = f"translate({x:.1f} {y:.1f})" + (f" rotate({rot:.0f})" if rot else "")
    if sy is not None:
        t += f" scale({s:.2f} {sy:.2f})"
    elif s != 1:
        t += f" scale({s:.2f})"
    return f'<use href="#{i}" transform="{t}" {extra}/>'.replace(" />", "/>")


def g(inner, tf="", extra=""):
    t = f' transform="{tf}"' if tf else ""
    e = f" {extra}" if extra else ""
    return f"<g{t}{e}>{inner}</g>"


def mir(s, w=100):
    return f'<g transform="translate({w} 0) scale(-1 1)">{s}</g>'


def pol(a, r, cx=50, cy=50):
    """Point sur un cercle : angle en degrés, 0 = haut, sens horaire."""
    t = math.radians(a)
    return cx + r * math.sin(t), cy - r * math.cos(t)


def spark(x, y, s, fill="#fff", d=0, dur=2.6, o=1):
    """Éclat à 4 branches fines qui scintille."""
    k = s * .18
    op = f' opacity="{o}"' if o != 1 else ""
    return (f'<path {an("tw", dur, d)} fill="{fill}"{op} d="M{x:.1f} {y - s:.1f}L{x + k:.1f} {y - k:.1f}L{x + s:.1f} {y:.1f}L{x + k:.1f} {y + k:.1f}'
            f'L{x:.1f} {y + s:.1f}L{x - k:.1f} {y + k:.1f}L{x - s:.1f} {y:.1f}L{x - k:.1f} {y - k:.1f}Z"/>')


def _int_d(m):
    return m.group(1) + re.sub(r"-?\d*\.\d+", lambda k: "%d" % round(float(k.group(0))), m.group(2)) + m.group(3)


def sv(inner, vb, defs=None, style="", extra="", prec=1):
    """SVG data URI : ne garde que les définitions et animations servies."""
    defs = defs or {}
    need, todo = [], re.findall(r"#(\w+)", inner)
    while todo:
        i = todo.pop()
        if i in defs and i not in need:
            need.append(i)
            todo += re.findall(r"#(\w+)", defs[i])
    body = "".join(defs[i] for i in reversed(need))
    allsrc = inner + body
    kf = "".join(f"@keyframes {k}{v}" for k, v in KEYS.items() if re.search(rf"animation:{k} ", allsrc))
    css = kf + style + (RM if "animation" in allsrc + style else "")
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" {extra}>' + (f"<defs>{body}</defs>" if body else "")
         + (f"<style>{css}</style>" if css else "") + inner + "</svg>")
    s = rnd(s)
    if prec == 0:      # grandes scènes : coordonnées des tracés en entiers
        s = re.sub(r'( d=")([^"]*)(")', _int_d, s)
    s = s.replace('"', "'")
    return 'url("data:image/svg+xml,' + urllib.parse.quote(s, safe=" =:/,.-()'!;*") + '")'


def sprite(inner, vb="0 0 20 20", defs=None):
    """SVG brut (curseur / traînée), ids à garder uniques par pack."""
    body = "".join((defs or {}).values())
    return rnd(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">' + (f"<defs>{body}</defs>" if body else "") + inner + "</svg>")


# ── CSS ─────────────────────────────────────────────────────────────────────────
def frame_css(v, art, glow):
    """Décoration d'avatar : viewBox -20 -20 140 140 (avatar = cercle 0..100)."""
    return (f'.av.fr-{v}::before{{inset:-20%;border-radius:0;border:0;background:{art} center/100% 100% no-repeat;'
            f'-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px {glow}) drop-shadow(0 2px 2px #0009)}}'
            f'.fr-{v}::after{{content:none}}')


def pframe_css(v, top, top_h, top_up, side, glow, inset=""):
    """Cadre de profil : `top` = liste de (image, position) dans une bande de top_h px qui déborde de top_up px vers le haut ;
    `side` = liste de (image, position/taille) pour les lianes de côté et l'accent du bas."""
    tb = ",".join(f"{img} {pos} no-repeat" for img, pos in top)
    sb = ",".join(f"{img} {pos} no-repeat" for img, pos in side)
    return (f'.pfr.pf-{v}{{box-shadow:{inset or "none"};background:none;filter:drop-shadow(0 0 5px {glow}) drop-shadow(0 3px 3px #000a)}}'
            f'.pfr.pf-{v}::before{{inset:{-top_up}px 0 auto 0;height:{top_h}px;z-index:2;border-radius:0;background:{tb}}}'
            f'.pfr.pf-{v}::after{{inset:0;border-radius:0;background:{sb}}}')


def pfx_css(v, scene):
    return f'.pfx-{v}::before{{background:{scene} center/cover no-repeat;animation:none;top:0;bottom:0;left:0;right:0}}.pfx-{v}::after{{display:none}}'


def banner_css(v, art):
    return f'.banner.bn-{v}{{background:{art} center/cover no-repeat}}'


def name_css(v, color, shadow, kf=None):
    """Pseudo : couleur unie + lueur ; kf = (nom, keyframes opacity) pour un léger scintillement."""
    s = f'.nf-{v}{{color:{color};text-shadow:{shadow}' + (f';animation:{kf[0]} {kf[2]}s ease-in-out infinite' if kf else "") + "}"
    if kf:
        s += f"@keyframes {kf[0]}{kf[1]}@media (prefers-reduced-motion:reduce){{.nf-{v}{{animation:none}}}}"
    return s


def write(pack_id, data):
    out = os.path.join(ROOT, "packs", pack_id + ".js")
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"// Généré par tools/pack_{pack_id.replace('-', '_')}.py : ne pas modifier à la main.\nxmAdd("
                + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ");\n")
    print(out, os.path.getsize(out), "octets")


# ── Effets de profil : couches qui apparaissent puis s'effacent (fill-mode both / forwards)
def once(name, dur, delay=0, tf="ease-out", box=False, origin=None):
    return an(name, dur, delay, it="1", tf=tf, box=box, origin=origin, fill="both")


# ── Formes : traits effilés (bois, branches, lianes, encre, rubans)
def smooth(pts, move=True):
    """Courbe lisse qui passe près des points (quadratiques par les milieux)."""
    (x0, y0) = pts[0]
    s = f"M{x0:.1f} {y0:.1f}" if move else f"L{x0:.1f} {y0:.1f}"
    for i in range(1, len(pts) - 1):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        s += f"Q{x1:.1f} {y1:.1f} {(x1 + x2) / 2:.1f} {(y1 + y2) / 2:.1f}"
    xn, yn = pts[-1]
    return s + f"L{xn:.1f} {yn:.1f}"


def bez(p0, p1, p2, p3, n=10):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def taper(pts, w0, w1=0.0, wob=0.0, seed=1):
    """Contour d'un trait effilé le long de pts (largeur w0 -> w1) ; wob = irrégularité du bord."""
    import random
    rnd_ = random.Random(seed)
    n = len(pts)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1
        nx, ny = -dy / ln, dx / ln
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        j1, j2 = (1 + wob * (rnd_.random() - .5)), (1 + wob * (rnd_.random() - .5))
        left.append((x + nx * w * j1, y + ny * w * j1))
        right.append((x - nx * w * j2, y - ny * w * j2))
    return smooth(left) + smooth(right[::-1], move=False)[0:] + "Z"


def offset(pts, d):
    """Ligne parallèle (reflet / lumière de bord d'un trait)."""
    n, out = len(pts), []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1
        out.append((x - dy / ln * d, y + dx / ln * d))
    return out


def blur(i, s=.8):
    return f'<filter id="{i}" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="{s}"/></filter>'


def cursor(inner, defs=None):
    """Curseur 28×28 : l'appli pose fill / stroke sombre sur le <svg> parent, on coupe le contour hérité."""
    return sprite(f'<g stroke="none">{inner}</g>', "0 0 28 28", defs)
