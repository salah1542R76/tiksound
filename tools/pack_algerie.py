"""Pack « Algérie » (collection Algérie) : drapeau de tissu vert et blanc, croissant et étoile rouges, mât doré, lauriers, fanions, feux peints. Écrit packs/algerie.js.

Seulement le drapeau et ses couleurs. Utilise le moteur de tools/pack_israel.py.
Lancer : .venv/Scripts/python.exe tools/pack_algerie.py
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack_israel import build_flag_pack, uid  # noqa: E402


def dz_emb(cx, cy, r, col, sw=None):
    """Croissant ouvert vers la droite et étoile à cinq branches dans l'ouverture."""
    m = uid("m")
    scx, scy, so, si = cx + .4 * r, cy, .46 * r, .18 * r
    pts = []
    for i in range(10):
        a = math.radians(-90 + 18 + i * 36)
        rr = so if i % 2 == 0 else si
        pts.append(f"{scx + rr * math.cos(a):.1f} {scy + rr * math.sin(a):.1f}")
    return (f'<mask id="{m}"><rect x="{cx - r - 2}" y="{cy - r - 2}" width="{2 * r + 4}" height="{2 * r + 4}" fill="#fff"/>'
            f'<circle cx="{cx + .3 * r:.1f}" cy="{cy}" r="{.8 * r:.1f}" fill="#000"/></mask>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{col}" mask="url(#{m})"/><path d="M{"L".join(pts)}Z" fill="{col}"/>')


def dz_flag(w, h):
    s = (f'<rect width="{w / 2}" height="{h}" fill="#006233"/><rect x="{w / 2}" width="{w / 2}" height="{h}" fill="#fff"/>'
         f'<rect x="{w / 2 - .6}" width="1.2" height="{h}" fill="#0a3a22" opacity=".25"/>')
    return (s + dz_emb(w / 2, h / 2, h * .3, "#d21034") + f'<rect width="{w}" height="{h}" fill="none" stroke="#06241a" stroke-opacity=".3" stroke-width=".8"/>')


CFG = dict(
    id="algerie", pre="dz-", coll="algerie", title="Algérie", desc="Drapeau vert et blanc, croissant et étoile rouges qui flottent.",
    flag=dz_flag, emb=lambda cx, cy, r, col, sw: dz_emb(cx, cy, r, col, sw), ratio=1.5, c1="#e0143c", c2="#ffffff", light="#d6ffe6", glow="#12b45a",
    ol="#06241a", enamel="#0b8a46", leaf=(("#2fae5a", "#e8c44a", "#1b7a3e"), "#b9f5c8"), pen="#ffffff",
    sky=("#091030", "#3b2a63", "#e29a52"), ray="#ffdca8", fw=("#ffffff", "#2fe27c", "#ff4d6a"),
    name_col="#effff5", name_glow="#18c764",
    names=("Drapeau flottant", "Fanions rouge et blanc", "Feux d'artifice", "Drapeau au vent", "Vert éclatant", "Drapeau sur mât", "Fête verte et rouge"),
    en={"Drapeau flottant": "Waving flag", "Fanions rouge et blanc": "Red and white bunting", "Feux d'artifice": "Fireworks", "Drapeau au vent": "Flag in the wind",
        "Vert éclatant": "Bright green", "Drapeau sur mât": "Flag on a pole", "Fête verte et rouge": "Green and red party",
        "Algérie": "Algeria", "Drapeau vert et blanc, croissant et étoile rouges qui flottent.": "Waving green and white flag with a red crescent and star."},
)
PACK = build_flag_pack(CFG)

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "algerie.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Généré par tools/pack_algerie.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(PACK, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
