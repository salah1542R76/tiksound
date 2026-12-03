"""Outils v4 (kit « c ») : cartes de profil (`pcard`) et matières, pour israel, algerie, dark-folklore, ink-steel,
starlight-magic, lunar-new-year. Reprend tout le kit v3 « c » (dessin, sv, effets) et ajoute :

- noise()      : filtre feTurbulence teinté (papier washi, pierre, bois, soie, sable) pour de vraies matières ;
- fade()       : masque qui fond le bas de la scène du haut dans la matière du bas ;
- pcard_css()  : `.pcd-<v>` (scène du haut à la hauteur du bandeau + matière), `::before` (détail illustré en bas à droite),
                 `::after` (calque animé en boucle, transform / opacity, coupé par prefers-reduced-motion et data-motion=off).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_c import *  # noqa: F401,F403,E402
from v3kit_c import KEYS  # noqa: E402

KEYS.update({
    "shim": "{0%,100%{opacity:.25;transform:translateX(-3px)}50%{opacity:.9;transform:translateX(3px)}}",
    "drift": "{0%{transform:translateX(-14px)}100%{transform:translateX(14px)}}",
})

# Hauteur de la scène = hauteur du bandeau dans l'appli (carte normale / mini / vignette de Personnaliser)
BAN_H = "clamp(170px,22vw,240px)"


def noise(i, fx, fy=None, oct=3, seed=1, rgb=(0, 0, 0), alpha=(0, .5), kind="fractalNoise"):
    """Grain teinté : couleur rgb (0..1), opacité = bruit ramené entre alpha[0] et alpha[1]."""
    a0, a1 = alpha
    return (f'<filter id="{i}" x="0" y="0" width="100%" height="100%"><feTurbulence type="{kind}" baseFrequency="{fx} {fy if fy is not None else fx}" '
            f'numOctaves="{oct}" seed="{seed}"/><feColorMatrix values="0 0 0 0 {rgb[0]} 0 0 0 0 {rgb[1]} 0 0 0 0 {rgb[2]} {a1 - a0:.2f} 0 0 0 {a0:.2f}"/></filter>')


def fade(i, top=.72, bottom=1.0):
    """Masque vertical : plein jusqu'à `top` (fraction de hauteur), transparent à `bottom`."""
    return (f'<linearGradient id="{i}g" x1="0" y1="0" x2="0" y2="1"><stop offset="{top}" stop-color="#fff"/><stop offset="{bottom}" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="{i}" maskContentUnits="objectBoundingBox"><rect width="1" height="1" fill="url(#{i}g)"/></mask>')


def blob(cx, cy, r, seed=1, n=14, jag=.35):
    """Tache irrégulière (encre, nuage, rocher, feuillage) : rayon bruité, contour lissé."""
    import random
    rr = random.Random(seed)
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        q = r * (1 + jag * (rr.random() - .5))
        pts.append((cx + q * math.cos(a), cy + q * math.sin(a)))
    mid = lambda p, q: ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    m0 = mid(pts[-1], pts[0])
    s = f"M{m0[0]:.1f} {m0[1]:.1f}"
    for k in range(n):
        p, m = pts[k], mid(pts[k], pts[(k + 1) % n])
        s += f"Q{p[0]:.1f} {p[1]:.1f} {m[0]:.1f} {m[1]:.1f}"
    return s + "Z"


def ridge(x0, x1, y, amp, seed, step=24, bottom=None):
    """Ligne de crête bruitée fermée vers le bas (montagnes, dunes, toits)."""
    import random
    rr = random.Random(seed)
    pts = [(x, y - rr.uniform(0, amp)) for x in range(int(x0), int(x1) + step, step)]
    b = bottom if bottom is not None else y + 400
    return smooth(pts) + f"L{x1 + step} {b}L{x0} {b}Z"


def pcard_css(v, top, mat, base, corner=None, corner_pos="right 10px bottom 10px/112px auto", anim=None, anim_kf="", anim_box="", anim_run=""):
    """Carte de profil. top = scène (viewBox à l'échelle du bandeau, xMidYMax slice) ; mat = matière plein cadre ;
    anim = image du calque ::after ; anim_kf = @keyframes ; anim_box = placement du calque ; anim_run = propriété animation."""
    s = (f'.pcd-{v}{{background:{top} center top/100% {BAN_H} no-repeat,{mat} center/cover no-repeat,{base}}}'
         f'.mini>.pcd-{v}{{background-size:100% 104px,cover}}.pzpc .pcd-{v}{{background-size:100% 50%,cover}}')
    if corner:
        s += f'.pcd-{v}::before{{background:{corner} {corner_pos} no-repeat}}'
    if anim:
        s += (f'.pcd-{v}::after{{background:{anim};{anim_box}animation:{anim_run}}}{anim_kf}'
              f'@media (prefers-reduced-motion:reduce){{.pcd-{v}::after{{animation:none}}}}html[data-motion=off] .pcd-{v}::after{{animation:none}}')
    return s
