"""Assemble les rendus Blender de tools/blender/rl_crates.py en bandes WebP pour packs/rl-drop/ (lueur ajoutée ici).

    .venv/Scripts/python.exe tools/blender/rl_strips.py <dossier des PNG bruts>
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "packs", "rl-drop")
SRC = sys.argv[1]


def bloom(im, radius, k=.5, thr=.82):
    """Halo des zones émissives (joints, noyau) : le flou des pixels très lumineux, ajouté en couleur prémultipliée."""
    a = np.asarray(im.convert("RGBA"), dtype=np.float32) / 255
    rgb, al = a[..., :3] * a[..., 3:], a[..., 3]
    m = np.clip((rgb.max(-1) - thr) / (1 - thr), 0, 1)[..., None]
    br = Image.fromarray((np.dstack([rgb * m, m[..., 0] * al]) * 255).astype(np.uint8), "RGBA")
    g = np.asarray(br.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) / 255
    rgb = np.clip(rgb + g[..., :3] * k * 1.6, 0, 1)
    al = np.clip(np.maximum(al, g[..., 3] * k * 1.3), 0, 1)
    al = np.where(al < .05, 0, al)          # pas de voile presque transparent : la compression en ferait un rectangle visible
    out = np.where(al[..., None] > 1e-3, rgb / np.maximum(al[..., None], 1e-3), 0)
    return Image.fromarray((np.dstack([np.clip(out, 0, 1), al]) * 255).astype(np.uint8), "RGBA")


def strip(names, size, out, q=82, glow=5):
    frames = [bloom(Image.open(os.path.join(SRC, n)), glow).resize((size, size), Image.LANCZOS) for n in names]
    s = Image.new("RGBA", (size * len(frames), size))
    for i, f in enumerate(frames):
        s.paste(f, (i * size, 0))
    path = os.path.join(OUT, out)
    s.save(path, "WEBP", quality=q, alpha_quality=80, method=6)
    print(out, os.path.getsize(path) // 1024, "Ko")
    return frames


def main():
    os.makedirs(OUT, exist_ok=True)
    first = {}
    for k, name in (("r", "import"), ("g", "exotique"), ("m", "marche-noir")):
        first[k] = strip([f"{k}-spin-{i:02d}.png" for i in range(24)], 160, f"{name}-spin.webp")[0]
    strip([f"seq-{i:02d}.png" for i in range(32)], 256, "ouverture.webp", q=76, glow=7)
    sh = bloom(Image.open(os.path.join(SRC, "shelf.png")), 6)
    sh = sh.resize((sh.width * 2 // 3, sh.height * 2 // 3), Image.LANCZOS)
    sh.save(os.path.join(OUT, "vitrine.webp"), "WEBP", quality=84, alpha_quality=85, method=6)
    print("vitrine.webp", os.path.getsize(os.path.join(OUT, "vitrine.webp")) // 1024, "Ko")
    # petite caisse pour le curseur (collée en base64 dans le SVG du curseur par tools/pack_rl_drop.py)
    cur = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rl_cursor.png")
    first["m"].resize((40, 40), Image.LANCZOS).save(cur, "PNG", optimize=True)
    print("curseur", os.path.getsize(cur), "octets")


if __name__ == "__main__":
    main()
