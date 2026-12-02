"""Petits outils de dessin v2 (contour sombre épais, dégradés, reflets) pour les packs dark-folklore, mermaid-melodies, starlight-magic, lunar-dream."""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, svg  # noqa: E402,F401


def lg(i, *stops, x2=0, y2=1, x1=0, y1=0):
    """linearGradient : stops = couleurs réparties de 0 à 1."""
    n = len(stops) - 1 or 1
    s = "".join(f'<stop offset="{k / n:.2f}" stop-color="{c}"/>' for k, c in enumerate(stops))
    return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>'


def rg(i, *stops, cx=.5, cy=.5, r=.5):
    """radialGradient : stops = (couleur, opacité) ou couleur."""
    n = len(stops) - 1 or 1
    s = ""
    for k, c in enumerate(stops):
        c, o = c if isinstance(c, tuple) else (c, 1)
        s += f'<stop offset="{k / n:.2f}" stop-color="{c}" stop-opacity="{o}"/>'
    return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">{s}</radialGradient>'


def P(d, fill, ol, w=3, extra=""):
    """Forme épaisse : aplat + contour sombre arrondi."""
    return f'<path d="{d}" fill="{fill}" stroke="{ol}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def hi(d, c="#fff", w=1.6, o=.85):
    """Reflet : trait clair arrondi."""
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" opacity="{o}"/>'


def mir(s, w=100):
    return f'<g transform="translate({w} 0) scale(-1 1)">{s}</g>'


def dd(*items):
    """Dictionnaire de définitions {id: élément} (dégradés, groupes réutilisables via <use href="#id">)."""
    return {re.search(r'id="(\w+)"', x).group(1): x for x in items}


def use(i, x=0, y=0, s=1, rot=0, sx=None, extra=""):
    t = f"translate({x:.1f} {y:.1f})" + (f" rotate({rot})" if rot else "") + (f" scale({s})" if sx is None and s != 1 else f" scale({sx} {s})" if sx is not None else "")
    return f'<use href="#{i}" transform="{t}" {extra}/>'


def sv(inner, vb, defs, style="", extra=""):
    """svg() qui ne garde que les définitions servies (defs = dict de dd())."""
    need, todo = [], re.findall(r'#(\w+)', inner)
    while todo:
        i = todo.pop()
        if i in defs and i not in need:
            need.append(i)
            todo += re.findall(r'#(\w+)', defs[i])
    g = "".join(defs[i] for i in need)
    return svg((f"<defs>{g}</defs>" if g else "") + (f"<style>{style}</style>" if style else "") + inner, vb, extra)


def write(pack, name, out_dir=None):
    import json
    d = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = os.path.join(d, "packs", name + ".js")
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"// Généré par tools/pack_{name.replace('-', '_')}.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(pack, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
