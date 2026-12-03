"""Outils v4 (kit b) : cartes de profil (`pcard`) et effets scénarisés. Packs sakura-garden, kawaii-cat, christmas-magic,
frozen-aurora, lunar-dream, miami-nights. S'appuie sur v3kit_b (SVG léger en data-URI : seuls % et # échappés).
Animations : transform / opacity ; `prefers-reduced-motion` coupe tout dans chaque SVG, `html[data-motion=off]` coupe les
animations CSS des couches de la carte."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_b import RM, blur, crm, f, lg, mix, path, rg, rnd, spark, svg, write  # noqa: E402,F401

TB = "transform-box:view-box;"


def style(kf):
    return f"<style>{kf}{RM}</style>"


def tf(x, y, s=1, r=0):
    t = f"translate({f(x)} {f(y)})"
    if r:
        t += f" rotate({f(r)})"
    if s != 1:
        t += f" scale({f(s) if abs(s) >= .1 else '%.2f' % s})"
    return t


def use(i, x=0, y=0, s=1, r=0, extra=""):
    return f'<use href="#{i}" transform="{tf(x, y, s, r)}" {extra}/>'.replace(" />", "/>")


def at(x, y, inner, s=1, r=0):
    return f'<g transform="{tf(x, y, s, r)}">{inner}</g>'


def anim(name, dur, delay=0, tm="ease-out", it="1", fill="both", origin=None, more=""):
    o = f"transform-origin:{origin};{TB}" if origin else ""
    return f'style="{o}animation:{name} {f(dur)}s {tm} {f(delay)}s {it} {fill}{";" + more if more else ""}"'


def grain(i, freq=".9", oct_=2, alpha=.18, col=(1, 1, 1), seed=3):
    """Filtre de grain (papier, laine, pierre) : bruit fractal coloré à appliquer sur un rect."""
    r, g, b = col
    return (f'<filter id="{i}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="{oct_}" seed="{seed}"/>'
            f'<feColorMatrix values="0 0 0 0 {r} 0 0 0 0 {g} 0 0 0 0 {b} 0 0 0 {alpha * 3} {-alpha}"/></filter>')


def bez(p0, p1, p2, p3, t):
    u = 1 - t
    return (u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
            u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1])


def cd(p0, p1, p2, p3):
    return f"M{f(p0[0])} {f(p0[1])}C{f(p1[0])} {f(p1[1])} {f(p2[0])} {f(p2[1])} {f(p3[0])} {f(p3[1])}"


def draw(d, col, w, dur, delay, extra="", static=False):
    """Trait qui se dessine (stroke-dashoffset sur pathLength=1, classe .dw de DRW) ; static=True : trait simple."""
    if static:
        return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{f(w)}" {extra}/>'.replace(" />", "/>")
    return (f'<path d="{d}" pathLength="1" fill="none" stroke="{col}" stroke-width="{f(w)}" class="dw" '
            f'style="animation-duration:{f(dur)}s;animation-delay:{f(delay)}s" {extra}/>').replace(" />", "/>")


DRW = ("@keyframes drw{0%{stroke-dashoffset:1.05;opacity:0}2%{opacity:1}100%{stroke-dashoffset:0;opacity:1}}"
       ".dw{stroke-dasharray:1 1.1;animation:drw 1s cubic-bezier(.3,.6,.4,1) both}")
OUT = "@keyframes fxout{0%{opacity:1}100%{opacity:0}}@keyframes fxin{0%{opacity:0}100%{opacity:1}}"


def fx_css(v, scene, vb="0 0 300 300", par="xMaxYMax slice"):
    """Effet de profil scénarisé : un SVG plein cadre (100 % × 100 %, ancré par preserveAspectRatio). Remplace toute règle
    plus ancienne du même sélecteur (index.html) : position, opacité, animation, ::after."""
    return (f'.pfx-{v}::before{{background:{svg(scene, vb, "preserveAspectRatio=" + chr(39) + par + chr(39))} center/100% 100% no-repeat;'
            f'inset:0;opacity:1;animation:none;filter:none;transform:none}}.pfx-{v}::after{{display:none;animation:none}}')


def pcard_css(v, base, top, top_vb, after=None, after_anim=None, kf="", top_h="60%", top_par="xMidYMax slice", extra="", top_url=None):
    """Carte de profil : `base` = fond de la carte (matière sombre, liste de couches CSS) ;
    `top` = scène illustrée (SVG) collée en haut sur `top_h` de la hauteur, fondue vers la matière ;
    `after` = couches CSS de ::after (détail bas droite, voile animé) ; `after_anim` = animation CSS de ::after."""
    css = (f'.pcd-{v}{{background:{base}}}'
           f'.pcd-{v}::before{{bottom:auto;height:{top_h};background:{top_url or svg(top, top_vb, "preserveAspectRatio=" + chr(39) + top_par + chr(39))} center bottom/100% 100% no-repeat;'
           f'-webkit-mask:linear-gradient(#000 78%,#0000);mask:linear-gradient(#000 78%,#0000)}}')
    if after:
        css += f'.pcd-{v}::after{{{after}' + (f';animation:{after_anim}' if after_anim else "") + "}"
    css += kf + extra
    css += (f'@media (prefers-reduced-motion:reduce){{.pcd-{v}::before,.pcd-{v}::after{{animation:none!important}}}}'
            f'html[data-motion=off] .pcd-{v}::before,html[data-motion=off] .pcd-{v}::after{{animation:none!important}}')
    return css


def tile(inner, vb):
    """Petit SVG de matière en tuile (sans animation)."""
    return svg(inner, vb)


# ── Sakura (partagé par l'effet et la carte) ────────────────────────────────
def petal_d(L=5.6, W=2.9):
    """Pétale de cerisier : base étroite au centre (0, 0), pointe vers le haut avec l'encoche."""
    return (f"M0 0C{f(-W * .9)} {f(-L * .2)} {f(-W)} {f(-L * .78)} {f(-W * .42)} {f(-L)}L0 {f(-L * .86)}L{f(W * .42)} {f(-L)}"
            f"C{f(W)} {f(-L * .78)} {f(W * .9)} {f(-L * .2)} 0 0Z")


def sakura_defs(p, pale=False):
    """Fleur à 5 pétales (dégradé rose profond au cœur → blanc rosé), étamines, cœur ; bouton ; pétale seul."""
    c = ("#f7c6d6", "#fbe3ec", "#fff7fa") if pale else ("#e9709b", "#f8bfd3", "#fff4f8")
    d = rg(p + "pg", [(0, c[0], 1), (.45, c[1], 1), (1, c[2], 1)], cx=.5, cy=1, r=1.05)
    d += rg(p + "pb", [(0, "#ffd8e6", 1), (.6, "#f08bb0", 1), (1, "#b93a6b", 1)], cx=.35, cy=.3, r=.8)
    pt = petal_d()
    petals = "".join(f'<path d="{pt}" transform="rotate({a})"/>' for a in range(0, 360, 72))
    st = "".join(f"M0 0L{f(2.9 * math.cos(math.radians(a)))} {f(2.9 * math.sin(math.radians(a)))}" for a in range(-90, 270, 45))
    dots = "".join(f'<circle cx="{f(3.1 * math.cos(math.radians(a)))}" cy="{f(3.1 * math.sin(math.radians(a)))}" r=".5"/>' for a in range(-90, 270, 45))
    d += (f'<g id="{p}fl"><g fill="url(#{p}pg)" stroke="#c4577f" stroke-width=".28" stroke-opacity=".55">{petals}</g>'
          f'<g stroke="#ffffff" stroke-width=".35" opacity=".55">' + "".join(f'<path d="M0 -1.4L0 -4.3" transform="rotate({a})"/>' for a in range(0, 360, 72)) + "</g>"
          f'<path d="{st}" stroke="#d8577f" stroke-width=".35"/><g fill="#ffd772">{dots}</g><circle r="1.1" fill="#b8325f"/></g>')
    d += (f'<g id="{p}bd"><path d="M0 0C-1.6 -1.4 -1.8 -4 0 -5.6C1.8 -4 1.6 -1.4 0 0Z" fill="url(#{p}pb)" stroke="#9c2f58" stroke-width=".3"/>'
          f'<path d="M-1.4 -.2L-.4 -1.8L0 -.4L.6 -1.8L1.4 -.2Z" fill="#6f7a3c"/></g>')
    d += f'<path id="{p}pt" d="{pt}" fill="url(#{p}pg)" stroke="#c4577f" stroke-width=".25" stroke-opacity=".5" transform="translate(0 2.8)"/>'
    return d


def tree(p, rnd_, root, ang, L, w, depth, t0, speed, out, flowers, bark, min_w=1.1, static=False):
    """Branche récursive : courbe de Bézier qui se dessine, puis ses enfants partent du bout (et parfois du milieu).
    `out` reçoit (largeur, svg) pour trier les traits (gros d'abord) ; `flowers` reçoit (x, y, délai, angle)."""
    a = math.radians(ang)
    end = (root[0] + L * math.cos(a), root[1] + L * math.sin(a))
    bend = rnd_.uniform(-.28, .28) * L
    nx, ny = -math.sin(a), math.cos(a)
    c1 = (root[0] + (end[0] - root[0]) * .33 + nx * bend, root[1] + (end[1] - root[1]) * .33 + ny * bend)
    c2 = (root[0] + (end[0] - root[0]) * .7 - nx * bend * .5, root[1] + (end[1] - root[1]) * .7 - ny * bend * .5)
    dur = max(.22, L / speed)
    d = cd(root, c1, c2, end)
    dark, mid, rim = bark
    s = draw(d, mid, w, dur, t0, static=static)
    if w > 3:   # écorce : ombre côté droit, lumière de bord côté gauche, gerçures
        o = w * .26
        s += draw(d, dark, w * .45, dur, t0, extra=f'transform="translate({f(o)} {f(o * .3)})"', static=static)
        s += draw(d, rim, max(.6, w * .14), dur, t0, extra=f'transform="translate({f(-w * .32)} {f(-w * .08)})" stroke-opacity=".75"', static=static)
    out.append((w, s))
    if depth == 0 or w < min_w:
        flowers.append((end[0], end[1], t0 + dur, ang))
        return t0 + dur
    last = t0 + dur
    n = 2 if depth > 1 else rnd_.choice((2, 3))
    spread = rnd_.uniform(24, 40)
    for k in range(n):
        da = (-spread if k == 0 else spread if k == 1 else rnd_.uniform(-12, 12)) + rnd_.uniform(-8, 8)
        na = ang + da
        # les branches remontent un peu (lumière) et ne plongent pas vers le bas
        if math.sin(math.radians(na)) > .35:
            na -= 30
        last = max(last, tree(p, rnd_, end, na, L * rnd_.uniform(.62, .8), w * rnd_.uniform(.58, .7), depth - 1, t0 + dur * rnd_.uniform(.9, 1.05),
                              speed * 1.08, out, flowers, bark, min_w, static))
    if depth >= 2 and rnd_.random() < .75:      # rameau latéral né au milieu de la branche
        t = rnd_.uniform(.45, .7)
        mp = bez(root, c1, c2, end, t)
        side = rnd_.choice((-1, 1))
        last = max(last, tree(p, rnd_, mp, ang + side * rnd_.uniform(38, 60), L * rnd_.uniform(.4, .55), w * .45, depth - 2, t0 + dur * t,
                              speed * 1.15, out, flowers, bark, min_w, static))
    return last
