"""Prépare les rendus Blender de tools/blender/rl_crates.py pour packs/rl-drop/ (lueur, recadrage, WebP léger < 60 Ko).

    blender -b -P tools/blender/rl_crates.py -- <ball|parts|mini|cluster|arena> <dossier>   (une fois par mode)
    .venv/Scripts/python.exe tools/blender/rl_strips.py <dossier des PNG bruts>

Plus aucune bande d'images animée (background-position repeint à chaque image et faisait ramer les téléphones) :
des images fixes, animées en CSS par transform / opacity seulement.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "packs", "rl-drop")
SRC = sys.argv[1] if len(sys.argv) > 1 else "."


def bloom(im, radius, k=.5, thr=.82, keep_alpha=False):
    """Halo des zones émissives (joints, noyau) : le flou des pixels très lumineux, ajouté en couleur prémultipliée."""
    a = np.asarray(im.convert("RGBA"), dtype=np.float32) / 255
    rgb, al = a[..., :3] * a[..., 3:], a[..., 3]
    m = np.clip((rgb.max(-1) - thr) / (1 - thr), 0, 1)[..., None]
    br = Image.fromarray((np.dstack([rgb * m, m[..., 0] * al]) * 255).astype(np.uint8), "RGBA")
    g = np.asarray(br.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) / 255
    rgb = np.clip(rgb + g[..., :3] * k * 1.6, 0, 1)
    if not keep_alpha:
        al = np.clip(np.maximum(al, g[..., 3] * k * 1.3), 0, 1)
    al = np.where(al < .05, 0, al)          # pas de voile presque transparent : la compression en ferait un rectangle visible
    out = np.where(al[..., None] > 1e-3, rgb / np.maximum(al[..., None], 1e-3), 0)
    return Image.fromarray((np.dstack([np.clip(out, 0, 1), al]) * 255).astype(np.uint8), "RGBA")


def bbox(*ims, pad=6):
    boxes = [im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox() for im in ims]
    x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
    x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
    w, h = ims[0].size
    return max(0, x0 - pad), max(0, y0 - pad), min(w, x1 + pad), min(h, y1 + pad)


def save(im, name, q=80, aq=80):
    path = os.path.join(OUT, name)
    im.save(path, "WEBP", quality=q, alpha_quality=aq, method=6)
    kb = os.path.getsize(path) / 1024
    print(f"{name} {im.size[0]}x{im.size[1]} {kb:.1f} Ko")
    assert kb < 60, name
    return path


def fit(im, w=None, h=None):
    W, H = im.size
    if w:
        return im.resize((w, round(H * w / W)), Image.LANCZOS)
    return im.resize((round(W * h / H), h), Image.LANCZOS)


def raw(n):
    return Image.open(os.path.join(SRC, n)).convert("RGBA")


def main():
    os.makedirs(OUT, exist_ok=True)
    # ballon doré : décoration Exotique (tourne en CSS) et récompense de l'effet
    b = bloom(raw("ball.png"), 5, .35)
    b = b.crop(bbox(b, pad=2))
    save(fit(b, 132), "ballon.webp", 82)
    save(fit(b, 88), "fx-ballon.webp", 78)
    # caisse Exotique en morceaux pour l'effet (même cadrage pour les trois)
    body, lid, closed = (bloom(raw(n), 6, .45) for n in ("body.png", "lid.png", "closed.png"))
    bb = bbox(body, lid, closed, pad=4)
    for im, n in ((body, "fx-corps.webp"), (lid, "fx-couvercle.webp"), (closed, "fx-caisse.webp")):
        save(fit(im.crop(bb), 168), n, 76, 70)
    # petite caisse Marché noir posée en bas à droite de la carte de profil
    m = bloom(raw("mini-m.png"), 5, .5)
    save(fit(m.crop(bbox(m)), 150), "caisse-noire.webp", 80)
    # amas du cadre de profil
    c = bloom(raw("cluster.png"), 7, .5)
    save(fit(c.crop(bbox(c, pad=10)), 640), "vitrine.webp", 80, 78)
    # arène de la carte de profil : lueur, vignette, bas fondu vers la fibre de carbone
    a = bloom(raw("arena.png"), 9, .7, .72, keep_alpha=True)
    a = fit(a, 860)
    arr = np.asarray(a, dtype=np.float32)
    h, w = arr.shape[:2]
    y = np.linspace(0, 1, h)[:, None]
    x = np.linspace(-1, 1, w)[None, :]
    vig = np.clip(1 - .35 * x ** 4, 0, 1) * np.clip(1 - .25 * (1 - y) ** 6, 0, 1)
    arr[..., :3] = np.clip(arr[..., :3] * vig[..., None] * 1.2, 0, 255)
    arr[..., 3] = 255 * np.clip((1 - y) / .32, 0, 1) ** 1.4 * np.ones_like(x)
    save(Image.fromarray(arr.astype(np.uint8), "RGBA"), "arene.webp", 80, 60)


if __name__ == "__main__":
    main()
