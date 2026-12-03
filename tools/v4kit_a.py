"""Outils v4 (kit « a ») : packs UHQ Setup, Grand Prix de nuit (pole-position), Rétrofuturisme (retro-future).
Reprend le kit v3 « b » (svg, dégradés, CSS des objets) et ajoute les cartes de profil (`pcard`) et les matières :

- noise()     : grain feTurbulence teinté (alu brossé, fibre, bakélite, peinture) — seulement dans des images FIXES ;
- pcard_css() : `.pcd-<v>` = scène du haut (hauteur du bandeau) + matière du bas, `::before` = détail en bas à droite,
                `::after` = calque de lumière animé (transform / opacity), coupé en mouvement réduit et data-motion=off.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_b import (RM, banner_css, blur, crm, f, frame_css, lg, mix, name_css, path, pfx_css, pframe_css, poly, rg, rnd,  # noqa: F401,E402
                     spark, sprite, style, svg, write)

BAN_H = "clamp(150px,22vw,240px)"


def noise(i, fx, fy=None, oct=3, seed=1, rgb=(0, 0, 0), alpha=(0, .5), kind="fractalNoise"):
    """Filtre de grain : couleur rgb (0..1), opacité = bruit ramené entre alpha[0] et alpha[1]."""
    a0, a1 = alpha
    return (f'<filter id="{i}" x="0" y="0" width="100%" height="100%"><feTurbulence type="{kind}" baseFrequency="{fx} {fy if fy is not None else fx}" '
            f'numOctaves="{oct}" seed="{seed}"/><feColorMatrix values="0 0 0 0 {rgb[0]} 0 0 0 0 {rgb[1]} 0 0 0 0 {rgb[2]} {a1 - a0:.2f} 0 0 0 {a0:.2f}"/></filter>')


def pcard_css(v, top, mat, base, corner=None, corner_size="150px auto", glint=None, glint_kf="", glint_run=""):
    """top = scène 800×240 (xMidYMid slice) ; mat = matière plein cadre (image fixe) ; base = couleur/dégradé de fond ;
    corner = détail en bas à droite ; glint = image du calque ::after animé (glint_run = valeur de `animation`)."""
    s = (f'.pcd-{v}{{background:{top} center top/100% {BAN_H} no-repeat,{mat} center/cover no-repeat,{base}}}'
         f'.mini>.pcd-{v}{{background-size:100% 104px,cover}}.pzpc .pcd-{v}{{background-size:100% 50%,cover}}')
    if corner:
        s += f'.pcd-{v}::before{{background:{corner} right 0 bottom 0/{corner_size} no-repeat}}'
    if glint:
        s += (f'.pcd-{v}::after{{background:{glint};animation:{glint_run}}}{glint_kf}'
              f'@media (prefers-reduced-motion:reduce){{.pcd-{v}::after{{animation:none}}}}html[data-motion=off] .pcd-{v}::after{{animation:none}}')
    return s


def pframe2(v, pieces, top_h, top_up, sides=(), bot=None, glow="#0000"):
    """Cadre de profil. pieces = [(svg, viewBox, position, largeur CSS)] (largeur « 100% » possible) ;
    sides = [(svg, viewBox, "left"|"right", largeur_px, hauteur_px, haut_px)] ; bot = (svg, viewBox, largeur, hauteur) en bas à droite."""
    bg = ",".join(f"{svg(s, vb, chr(32) + 'preserveAspectRatio=' + chr(39) + 'none' + chr(39) if w == '100%' else '')} {pos} top/{w} 100% no-repeat"
                  for s, vb, pos, w in pieces)
    after = [f"{svg(s, vb)} {side} -4px top {t}px/{w}px {h}px no-repeat" for s, vb, side, w, h, t in sides]
    if bot:
        bs, bvb, bw, bh = bot
        after.append(f"{svg(bs, bvb)} right -6px bottom -6px/{bw}px {bh}px no-repeat")
    return (f'.pfr.pf-{v}{{box-shadow:none;background:none;border:0;filter:drop-shadow(0 0 4px {glow}) drop-shadow(0 3px 3px #000a)}}'
            f'.pfr.pf-{v}::before{{inset:-{top_up}px -8px auto -8px;height:{top_h}px;border-radius:0;z-index:2;background:{bg}}}'
            f'.pfr.pf-{v}::after{{inset:0;border-radius:inherit;background:{",".join(after) if after else "none"};border:0}}')


def scene_svg(inner, vb="0 0 800 240"):
    return svg(inner, vb, "preserveAspectRatio='xMidYMid slice'")
