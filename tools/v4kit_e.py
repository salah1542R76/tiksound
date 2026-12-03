"""Boîte à outils v4 (kit « e ») : cartes de profil (image WebP + calques animés), effets scénarisés, textures.

Utilisé par tools/pack_frog_pond.py, pack_crystal_cavern.py, pack_jade_dragon.py, pack_neon_chaos.py.
Une carte de profil = une illustration riche (dessinée en SVG ici, avec textures feTurbulence / éclairage), rendue une fois
en WebP par Chrome (packs/<id>/card-<v>.webp, + un détail détouré en bas à droite), et deux calques CSS animés légers.
"""
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_e import crm, f, frames, lg, mix, poly, rg, sample, sprite, tube, write  # noqa: E402,F401

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = os.environ.get("CHROME_BIN", r"C:\Program Files\Google\Chrome\Application\chrome.exe")
CARD_W, CARD_H = 440, 420          # repère de dessin d'une carte (zone haute illustrée : 0–160)
RM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def svg(inner, vb, par="", kf=""):
    """SVG en data-URI pour le CSS (guillemets simples, mouvement réduit = rien ne bouge)."""
    pa = f" preserveAspectRatio='{par}'" if par else ""
    s = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='{vb}'{pa}><style>{kf}{RM}</style>{inner.replace(chr(34), chr(39))}</svg>"
    return 'url("data:image/svg+xml,' + urllib.parse.quote(s, safe=" =:/,.-()'<>;!*@") + '")'


def pfx_css(v, scene, kf, vb="0 0 400 360", par="xMaxYMin slice"):
    """Effet scénarisé : ancré en haut à droite (la scène se joue en haut et à droite, avatar et pseudo restent dégagés)."""
    return (f'.pfx-{v}::before{{background:{svg(scene, vb, par, kf)} center/cover no-repeat;animation:none;top:0;bottom:0}}'
            f'.pfx-{v}::after{{display:none}}')


def off(sel):
    """Animations coupées : mouvement réduit du système et réglage de l'appli."""
    return (f"@media (prefers-reduced-motion:reduce){{{sel}{{animation:none!important}}}}"
            f"html[data-motion=off] {sel.replace(',', ',html[data-motion=off] ')}{{animation:none!important}}")


def pcard_css(v, pack, before="", after="", kf="", detail_w=128):
    """Carte de profil : fond = illustration (haut droite, couvre) + détail en bas à droite ; ::before / ::after = calques animés."""
    css = (f".pcd-{v}{{background:url(/packs/{pack}/pcd-{v}-d.webp) right 0 bottom 0/{detail_w}px auto no-repeat,"
           f"url(/packs/{pack}/pcd-{v}.webp) right top/cover no-repeat,#07090c}}")
    if before:
        css += f".pcd-{v}::before{{{before}}}"
    if after:
        css += f".pcd-{v}::after{{{after}}}"
    return css + kf + off(f".pcd-{v}::before,.pcd-{v}::after")


def raster(markup, out, w, h, scale=2, alpha=False, q=84):
    """Rend un SVG (balisage complet) en WebP avec Chrome. alpha = fond transparent (détail détouré)."""
    from io import BytesIO

    from PIL import Image
    from playwright.sync_api import sync_playwright
    os.makedirs(os.path.dirname(out), exist_ok=True)
    html = f"<!doctype html><style>html,body{{margin:0;background:{'transparent' if alpha else '#000'}}}svg{{display:block}}</style>{markup}"
    with sync_playwright() as p:
        kw = {"executable_path": CHROME} if os.path.exists(CHROME) else {}
        b = p.chromium.launch(**kw)
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
        pg.set_content(html)
        pg.wait_for_timeout(300)
        png = pg.screenshot(omit_background=alpha, clip={"x": 0, "y": 0, "width": w, "height": h})
        b.close()
    im = Image.open(BytesIO(png))
    im.save(out, "WEBP", quality=q, method=6)
    print(out, os.path.getsize(out), "octets")


def full(inner, w, h):
    """Balisage SVG complet (pour raster)."""
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{inner}</svg>'


def noise(id_, fx, fy, octaves, seed, matrix, kind="fractalNoise"):
    """Filtre de texture : bruit coloré par une matrice (5×4 valeurs) ; à appliquer sur un <rect> plein."""
    return (f'<filter id="{id_}" x="0" y="0" width="100%" height="100%"><feTurbulence type="{kind}" baseFrequency="{fx} {fy}" '
            f'numOctaves="{octaves}" seed="{seed}" stitchTiles="stitch"/><feColorMatrix values="{matrix}"/></filter>')


def relief(id_, freq, octaves, seed, color, light="#ffffff", el=40, az=235, k=2.2, surf=1.0):
    """Matière en relief (pierre, laque, écorce) : bruit → éclairage diffus, teinté par `color` (multiplié)."""
    return (f'<filter id="{id_}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="{freq}" '
            f'numOctaves="{octaves}" seed="{seed}" result="n"/><feDiffuseLighting in="n" surfaceScale="{k}" diffuseConstant="{surf}" lighting-color="{light}" result="l">'
            f'<feDistantLight azimuth="{az}" elevation="{el}"/></feDiffuseLighting><feFlood flood-color="{color}"/>'
            f'<feBlend in2="l" mode="multiply"/></filter>')


def blur(id_, s, pad=40):
    return f'<filter id="{id_}" x="-{pad}%" y="-{pad}%" width="{100 + 2 * pad}%" height="{100 + 2 * pad}%"><feGaussianBlur stdDeviation="{s}"/></filter>'


def glow(id_, s, pad=60):
    """Lueur : flou ajouté par-dessus l'original."""
    return (f'<filter id="{id_}" x="-{pad}%" y="-{pad}%" width="{100 + 2 * pad}%" height="{100 + 2 * pad}%"><feGaussianBlur stdDeviation="{s}" result="b"/>'
            f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


def path_anim(name, d, dur, delay=0, it="1", tf="linear", fill="both", rot="auto", extra=""):
    """Style CSS « motion path » : l'élément suit le tracé d (offset-path), tourné dans le sens de la marche."""
    return (f"offset-path:path(&quot;{d}&quot;);offset-rotate:{rot};offset-distance:0%;"
            f"animation:{name} {dur}s {tf} {delay}s {it} {fill}{extra}")
