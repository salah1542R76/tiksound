"""Pack « Chaos néon » (v3) : graffitis qui coulent, glitch, cœurs brisés et éclairs électriques vert / magenta sur noir.

Créations originales (dessins faits pour TikWave). Lancer : .venv/Scripts/python.exe tools/pack_neon_chaos.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_e import banner_css, crm, f, frame_css, lg, mix, pfx_css, poly, rg, sparkle, sprite, svg, write  # noqa: E402

GR, MG, CY, INK = "#39ff6a", "#ff2bd6", "#2bf3ff", "#0a0410"
GRD, MGD = "#063a14", "#3a0634"

KFS = ("<style>@keyframes fk{0%,18%,22%,62%,64%,100%{opacity:1}20%,63%{opacity:.25}}"
       "@keyframes gl{0%,86%,100%{transform:none}88%{transform:translate(-3px,0)}90%{transform:translate(4px,1px)}92%{transform:translate(-1px,0)}}"
       "@keyframes gs{0%,84%,100%{opacity:0}86%,90%{opacity:.85}}"
       "@keyframes px{0%,49%{opacity:1}50%,100%{opacity:0}}"
       "@keyframes split{0%,70%,100%{transform:none}76%,94%{transform:translate(var(--d),calc(var(--d) * -.4)) rotate(var(--r))}}"
       "@keyframes zap{0%,40%,100%{opacity:.6}42%,47%{opacity:1}44%{opacity:.2}}"
       "@keyframes drip{0%{transform:scaleY(.9)}100%{transform:scaleY(1.05)}}"
       "@keyframes pulse{0%,100%{opacity:.55}50%{opacity:1}}</style>")


def rnd(seed):
    """Suite pseudo-aléatoire fixe (même dessin à chaque génération)."""
    s = [seed]

    def r(a=0., b=1.):
        s[0] = (s[0] * 1103515245 + 12345) % 2147483648
        return a + (b - a) * s[0] / 2147483648
    return r


def neon(d, col, w=2.4, extra="", core="#fff"):
    """Tube néon : halo large et pâle, tube coloré, âme blanche."""
    return (f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{f(w * 3.2)}" stroke-linecap="round" stroke-linejoin="round" opacity=".22" {extra}/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
            f'<path d="{d}" fill="none" stroke="{core}" stroke-width="{f(w * .34)}" stroke-linecap="round" stroke-linejoin="round" opacity=".9" {extra}/>')


def bolt_pts(x0, y0, x1, y1, n, amp, r):
    pts = [(x0, y0)]
    for i in range(1, n):
        t = i / n
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        o = r(-amp, amp) * (1 - abs(2 * t - 1) * .4)
        pts.append((x0 + dx * t + nx * o, y0 + dy * t + ny * o))
    return pts + [(x1, y1)]


def bolt(x0, y0, x1, y1, col, w, seed, n=7, amp=10, branches=2):
    """Éclair zigzag avec quelques branches plus fines."""
    r = rnd(seed)
    pts = bolt_pts(x0, y0, x1, y1, n, amp, r)
    g = neon(poly(pts, False), col, w)
    for k in range(branches):
        i = 1 + int(r(0, n - 2))
        a = pts[i]
        L = math.dist((x0, y0), (x1, y1)) * r(.18, .32)
        ang = math.atan2(y1 - y0, x1 - x0) + r(-.9, .9)
        g += neon(poly(bolt_pts(a[0], a[1], a[0] + L * math.cos(ang), a[1] + L * math.sin(ang), 4, amp * .5, r), False), col, w * .5)
    return g


HEART = "M0 9C-6 3-15-1-15-8C-15-14-9-17-5-15C-2-14 0-11 0-9C0-11 2-14 5-15C9-17 15-14 15-8C15-1 6 3 0 9Z"
CRACK_L = "M0-9-3-4 1-1-2 3 0 9C-6 3-15-1-15-8C-15-14-9-17-5-15C-2-14 0-11 0-9Z"
CRACK_R = "M0-9C0-11 2-14 5-15C9-17 15-14 15-8C15-1 6 3 0 9L-2 3 1-1-3-4Z"


def broken_heart(x, y, s, col=MG, seed=1, split=3, anim=True):
    """Cœur brisé au néon : deux moitiés qui s'écartent par à-coups, fantômes RVB décalés (glitch)."""
    w = 1.6
    halves = ""
    for half, sg in ((CRACK_L, -1), (CRACK_R, 1)):
        st = f' style="--d:{sg * split}px;--r:{sg * 7}deg;animation:split 4.4s ease-in-out {seed * .7:.1f}s infinite"' if anim else ""
        halves += (f'<g{st}><path d="{half}" fill="{mix(col, INK, .72)}" stroke="{col}" stroke-width="{f(w * 3)}" stroke-linejoin="round" opacity=".25"/>'
                   f'<path d="{half}" fill="{mix(col, INK, .7)}" stroke="{col}" stroke-width="{f(w)}" stroke-linejoin="round"/>'
                   f'<path d="{half}" fill="none" stroke="#fff" stroke-width="{f(w * .35)}" stroke-linejoin="round" opacity=".85"/></g>')
    ghosts = (f'<g style="animation:gs 3.1s steps(1) {seed * .4:.1f}s infinite" opacity="0"><path d="{HEART}" transform="translate(-2.4 .4)" fill="none" stroke="{CY}" stroke-width="1.2"/>'
              f'<path d="{HEART}" transform="translate(2.6 -.6)" fill="none" stroke="{GR}" stroke-width="1.2"/></g>') if anim else ""
    hl = '<path d="M-11-9C-11-12-8-14-6-13" fill="none" stroke="#fff" stroke-width="1.3" stroke-linecap="round" opacity=".9"/>'
    return f'<g transform="translate({f(x)} {f(y)}) scale({f(s)})">{ghosts}{halves}{hl}</g>'


def paint(x0, x1, y, col, seed, drips, sh="", dark=INK):
    """Bande de peinture en bombe qui coule : bord ondulé, coulures de longueurs toutes différentes, reflet, contour teinté."""
    r = rnd(seed)
    top = f"M{f(x0)} -2H{f(x1)}"
    edge = []
    x = x1
    pos = sorted([r(x0 + 10, x1 - 10) for _ in range(drips)], reverse=True)
    pts = f"V{f(y + r(-3, 3))}"
    drops = ""
    for px_ in pos:
        w = r(3, 7)
        L = r(14, 64) if r() > .3 else r(5, 14)
        yy = y + r(-4, 4)
        e = w * .55
        # coulure effilée : large en haut, goutte ronde en bas
        pts += (f"Q{f(px_ + w * 2.5)} {f(yy)} {f(px_ + w)} {f(yy + 3)}C{f(px_ + e)} {f(yy + L * .5)} {f(px_ + e * 1.2)} {f(yy + L * .8)} {f(px_ + e)} {f(yy + L)}"
                f"a{f(e)} {f(e)} 0 0 1 {f(-2 * e)} 0C{f(px_ - e * 1.2)} {f(yy + L * .8)} {f(px_ - e)} {f(yy + L * .5)} {f(px_ - w)} {f(yy + 3)}"
                f"Q{f(px_ - w * 2.5)} {f(yy)} {f(px_ - w * 4)} {f(yy + r(-2, 2))}")
        edge.append((px_, yy + L, e))
        if L > 24 and r() > .4:
            drops += f'<circle cx="{f(px_)}" cy="{f(yy + L + r(5, 12))}" r="{f(e * .8)}"/>'
    d = top + pts + f"L{f(x0)} {f(y + r(-3, 3))}Z"
    gid = f"pg{seed}"
    g = (lg(gid, [(0, mix(col, "#ffffff", .35)), (.5, col), (1, mix(col, INK, .45))]).join(("<defs>", "</defs>"))
         + f'<path d="{d}" fill="url(#{gid})" stroke="{mix(col, dark, .75)}" stroke-width="1.4" stroke-linejoin="round"/>')
    g += f'<g fill="{col}" stroke="{mix(col, dark, .75)}" stroke-width="1">{drops}</g>'
    g += f'<path d="M{f(x0 + 8)} {f(y - 6)}H{f(x1 - 14)}" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="40 9 3 14 22 30" opacity=".55"/>'
    g += "".join(f'<circle cx="{f(px_ - w * .35)}" cy="{f(yy - w * .2)}" r="{f(w * .3)}" fill="#fff" opacity=".7"/>' for px_, yy, w in edge)
    # quelques gouttes et éclaboussures (spray)
    g += "".join(f'<circle cx="{f(r(x0, x1))}" cy="{f(y + r(6, 30))}" r="{f(r(.6, 2.2))}" fill="{col}" opacity="{f(r(.4, .9))}"/>' for _ in range(int((x1 - x0) / 14)))
    return g


def pixels(x0, y0, x1, y1, n, seed, cols=(GR, MG, CY, "#fff")):
    """Blocs de pixels qui clignotent (glitch), tailles et rythmes tous différents."""
    r = rnd(seed)
    g = ""
    for i in range(n):
        w = r(2, 9) if r() > .4 else r(10, 22)
        h = r(2, 5)
        g += (f'<rect x="{f(r(x0, x1))}" y="{f(r(y0, y1))}" width="{f(w)}" height="{f(h)}" fill="{cols[int(r(0, len(cols)))]}" '
              f'style="animation:px {r(.6, 2.6):.1f}s steps(1) {-r(0, 2):.1f}s infinite"/>')
    return g


def splat(x, y, s, col, seed):
    """Éclaboussure de bombe : tache centrale + projections irrégulières."""
    r = rnd(seed)
    pts = []
    for i in range(14):
        a = i / 14 * 2 * math.pi
        rad = (1 if i % 2 else r(.55, .75)) * r(.8, 1.3)
        pts.append((x + math.cos(a) * rad * 10 * s, y + math.sin(a) * rad * 10 * s))
    g = f'<path d="{crm(pts)}" fill="{col}" stroke="{mix(col, INK, .7)}" stroke-width="1"/>'
    g += "".join(f'<circle cx="{f(x + math.cos(a) * L * s)}" cy="{f(y + math.sin(a) * L * s)}" r="{f(r(.8, 2.4) * s)}" fill="{col}"/>'
                 for a, L in ((r(0, 6.3), r(14, 22)) for _ in range(7)))
    return g




# ── Bandeau : ruelle de nuit, mur couvert de graffitis, enseigne « cœur brisé » qui grésille, sol mouillé qui reflète
def banner_art():
    g = KFS + ("<defs>" + lg("bsk", [(0, "#05010a"), (1, "#1a0626")]) + lg("bfl", [(0, "#1a0a24"), (1, "#050208")])
               + lg("bwl", [(0, "#160a1e"), (1, "#0a040e")], 0, 0, 1, 0) + lg("bwr", [(0, "#0a040e"), (1, "#160a1e")], 0, 0, 1, 0)
               + rg("bgl", [(0, MG, .45), (.5, MG, .12), (1, MG, 0)]) + rg("bgg", [(0, GR, .35), (1, GR, 0)])
               + '<pattern id="brk" width="24" height="12" patternUnits="userSpaceOnUse"><path d="M0 .5H24M0 6.5H24M12 .5V6.5M0 6.5V12M24 6.5V12" stroke="#000" stroke-width="1" opacity=".6"/></pattern>'
               + '<filter id="bbl"><feGaussianBlur stdDeviation="2.4"/></filter></defs>')
    g += '<rect width="800" height="240" fill="url(#bsk)"/>'
    # mur du fond, briques, lueur des néons
    g += '<rect x="200" y="20" width="400" height="180" fill="#140a1c"/><rect x="200" y="20" width="400" height="180" fill="url(#brk)"/>'
    g += '<circle cx="400" cy="104" r="170" fill="url(#bgl)" style="animation:pulse 3s ease-in-out infinite"/>'
    # graffitis : coulures, éclaboussures, tags
    g += f'<g transform="translate(0 22)">{paint(200, 600, 8, GR, 81, 8, dark=GRD)}</g>'
    g += splat(250, 150, 1.6, CY, 12) + splat(560, 60, 1.2, GR, 13) + splat(520, 168, 1, MG, 14)
    g += neon("M232 90C240 62 256 60 252 80S266 108 280 70L292 96C300 74 310 74 314 92", GR, 2.6)
    g += neon("M500 150C510 126 524 124 522 142S540 162 552 132L560 152", CY, 2.2)
    # enseigne : cœur brisé géant + éclairs, grésillement
    g += f'<g style="animation:fk 5s steps(1) infinite">{broken_heart(400, 100, 4.2, MG, 4, 6)}</g>'
    g += f'<g style="animation:zap 2.4s linear infinite">{bolt(330, 46, 350, 150, GR, 3, 71, 6, 10, 2)}</g>'
    g += f'<g style="animation:zap 3s linear -1.1s infinite">{bolt(470, 46, 452, 150, GR, 3, 73, 6, 10, 2)}</g>'
    # murs latéraux en perspective, escalier de secours
    g += '<path d="M0 0H200V200L0 240Z" fill="url(#bwl)"/><path d="M0 0H200V200L0 240Z" fill="url(#brk)" opacity=".7"/>'
    g += '<path d="M800 0H600V200L800 240Z" fill="url(#bwr)"/><path d="M800 0H600V200L800 240Z" fill="url(#brk)" opacity=".7"/>'
    g += "".join(f'<path d="M30 {y}L170 {y + 6}M30 {y}V{y + 18}M170 {y + 6}V{y + 22}" stroke="#2a1a34" stroke-width="2.4" fill="none"/>' for y in (40, 100, 160))
    g += "".join(f'<path d="M{50 + i * 22} {44 + i * 9}L{68 + i * 22} {98 + i * 9}" stroke="#2a1a34" stroke-width="1.6"/>' for i in range(5))
    g += f'<rect x="620" y="70" width="80" height="50" rx="4" fill="#0a040e" stroke="{CY}" stroke-width="1.6" opacity=".9"/>' + pixels(626, 76, 694, 114, 10, 33, (CY, MG, GR))
    g += '<circle cx="660" cy="95" r="60" fill="url(#bgg)" opacity=".5"/>'
    # câbles au-dessus avec étincelles
    g += '<path d="M0 26Q200 70 400 30T800 34M0 50Q260 92 520 46T800 66" fill="none" stroke="#000" stroke-width="2.6"/>'
    g += f'<g style="animation:zap 1.9s linear infinite">{bolt(520, 46, 540, 70, CY, 1.4, 77, 3, 4, 1)}</g>' + sparkle(520, 46, 6, "#fff", 0, .8)
    # sol mouillé : reflets flous qui ondulent
    g += '<path d="M0 240L200 200H600L800 240Z" fill="url(#bfl)"/>'
    g += f'<g opacity=".5" filter="url(#bbl)" style="animation:pulse 2.6s ease-in-out infinite"><g transform="translate(0 400) scale(1 -1)">{broken_heart(400, 196, 3, MG, 4, 0, False)}</g>'
    g += f'<rect x="330" y="214" width="20" height="26" fill="{GR}" opacity=".5"/><rect x="452" y="214" width="20" height="26" fill="{GR}" opacity=".5"/></g>'
    g += "".join(f'<path d="M{x} {y}h{w}" stroke="#fff" stroke-width="1" opacity=".35" style="animation:pulse {1.6 + i * .3:.1f}s ease-in-out {-i * .4:.1f}s infinite"/>'
                 for i, (x, y, w) in enumerate(((300, 214, 40), (420, 222, 60), (520, 230, 30), (250, 228, 24))))
    g += pixels(200, 20, 600, 200, 14, 44)
    return g

# ── Curseur : éclair néon, pointe en haut à gauche
CURSOR = '<defs><linearGradient id="ncg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d8ffe2"/><stop offset="0.4" stop-color="#39ff6a"/><stop offset="1" stop-color="#0a9a38"/></linearGradient></defs><path d="M3 2 15 3 11 11H19L6 27 10 15H3Z" fill="none" stroke="#39ff6a" stroke-opacity=".2" stroke-width="3" stroke-linejoin="round"/><path d="M3 2 15 3 11 11H19L6 27 10 15H3Z" fill="#ff2bd6" stroke="#3a0634" stroke-width=".8" transform="translate(1.8 1)"/><path d="M3 2 15 3 11 11H19L6 27 10 15H3Z" fill="url(#ncg)" stroke="#062a10" stroke-width="1.1" stroke-linejoin="round"/><path d="M3 2 15 3 11 11 7.6 11.2Z" fill="#fff" opacity=".25" stroke="none"/><path d="M5 4.2 12.4 4.8 8.8 12.4H15.4L9.4 19.6" fill="none" stroke="#f2fff5" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"/><path d="M16.6 14.2L17 15.2 18 15.6 17 16 16.6 17 16.2 16 15.2 15.6 16.2 15.2Z" fill="#2bf3ff" stroke="none"/>'


def px_sprite(cells, col):
    """Petit amas de pixels glitch avec décalage RVB."""
    g = "".join(f'<rect x="{x + 1}" y="{y}" width="{w}" height="{h}" fill="{CY}" opacity=".7"/><rect x="{x - 1}" y="{y}" width="{w}" height="{h}" fill="{MG}" opacity=".7"/>'
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{col}"/>' for x, y, w, h in cells)
    return sprite(g, "0 0 20 20")



# ═══════════════════════ v5 : refonte « ruelle cyberpunk » ═══════════════════════
# Le dessin riche (matière, lueurs, flous) est rendu une fois en WebP par Chrome (packs/neon-chaos/*.webp) ;
# par-dessus, un petit calque SVG animé (quelques éléments : grésillement, étincelles, glitch) en transform / opacity.
import random  # noqa: E402

from v4kit_e import CARD_H, CARD_W, blur as kblur, full, glow as kglow, noise, off, raster, svg as svg4  # noqa: E402

PID = "neon-chaos"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", PID)
YL, OR = "#ffd23a", "#ff7a2b"


def img(name):
    return f"url(/packs/{PID}/{name}.webp)"


def svgv(inner, vb, w, h):
    """Balisage SVG complet avec un viewBox libre (pour raster)."""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{vb}">{inner}</svg>'


def nt(d, col, w=2.4, core="#fff", halo=1.0, extra=""):
    """Tube néon « rendu » : grande lueur floue, verre coloré, âme blanche (pour les images figées)."""
    return (f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{f(w * 4.5)}" stroke-linecap="round" stroke-linejoin="round" opacity="{f(.55 * halo)}" filter="url(#b4)" {extra}/>'
            f'<path d="{d}" fill="none" stroke="{mix(col, "#000000", .55)}" stroke-width="{f(w * 1.5)}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{f(w)}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
            f'<path d="{d}" fill="none" stroke="{core}" stroke-width="{f(w * .38)}" stroke-linecap="round" stroke-linejoin="round" opacity=".95" {extra}/>')


def ntext(x, y, s, txt, col, size, w=1.3, rot=0, font="Arial Black,Arial,sans-serif", anchor="middle"):
    """Lettres en tube néon (texte détouré), pour les images figées seulement."""
    a = f'x="{f(x)}" y="{f(y)}" font-family="{font}" font-size="{size}" text-anchor="{anchor}" transform="rotate({rot} {f(x)} {f(y)})" stroke-linejoin="round"'
    return (f'<text {a} fill="none" stroke="{col}" stroke-width="{f(w * 4.5)}" opacity=".5" filter="url(#b4)">{txt}</text>'
            f'<text {a} fill="none" stroke="{mix(col, "#000000", .5)}" stroke-width="{f(w * 1.6)}">{txt}</text>'
            f'<text {a} fill="none" stroke="{col}" stroke-width="{f(w)}">{txt}</text>'
            f'<text {a} fill="none" stroke="#fff" stroke-width="{f(w * .36)}" opacity=".9">{txt}</text>')


BASE_DEFS = (kblur("b1", 1) + kblur("b2", 2) + kblur("b4", 4, 80) + kblur("b8", 8, 80)
             + rg("gmg", [(0, MG, .7), (.45, MG, .22), (1, MG, 0)]) + rg("ggr", [(0, GR, .6), (.5, GR, .18), (1, GR, 0)])
             + rg("gcy", [(0, CY, .6), (.5, CY, .18), (1, CY, 0)]) + rg("gwm", [(0, "#ffe0a8", .8), (.4, "#ffb060", .25), (1, "#ff8a30", 0)])
             + rg("gsp", [(0, "#ffffff", 1), (.25, "#fff6c0", .8), (.6, CY, .25), (1, CY, 0)])
             + lg("chs", [(0, "#000", .1), (.55, "#000", .25), (1, "#000", .8)])
             + lg("plate", [(0, "#2a2534"), (.5, "#14111c"), (1, "#07060b")])
             + lg("steel", [(0, "#5a5668"), (.18, "#2c2936"), (.6, "#15131c"), (1, "#060509")])
             + lg("cam", [(0, "#d8d6de"), (.35, "#9a98a6"), (.7, "#4a4856"), (1, "#1c1b22")]))


def plate(x, y, w, h, rx=5, rot=0, bolts=True, seed=1):
    """Plaque d'enseigne : acrylique sombre, biseau clair en haut, ombre portée, vis, rayures fines."""
    r = rnd(seed)
    g = (f'<g transform="translate({f(x)} {f(y)}) rotate({rot})">'
         f'<rect x="{f(-w / 2 + 2)}" y="{f(-h / 2 + 3)}" width="{f(w)}" height="{f(h)}" rx="{rx}" fill="#000" opacity=".7" filter="url(#b2)"/>'
         f'<rect x="{f(-w / 2)}" y="{f(-h / 2)}" width="{f(w)}" height="{f(h)}" rx="{rx}" fill="url(#plate)" stroke="#040307" stroke-width="1.3"/>'
         f'<path d="M{f(-w / 2 + rx)} {f(-h / 2 + 1.2)}H{f(w / 2 - rx)}" stroke="#6a6278" stroke-width=".9" opacity=".9"/>'
         f'<rect x="{f(-w / 2 + 1.6)}" y="{f(-h / 2 + 1.6)}" width="{f(w - 3.2)}" height="{f(h - 3.2)}" rx="{f(rx * .8)}" fill="none" stroke="#3a3446" stroke-width=".6"/>')
    g += "".join(f'<path d="M{f(r(-w / 2 + 4, w / 2 - 10))} {f(r(-h / 2 + 4, h / 2 - 4))}l{f(r(4, 9))} {f(r(-1, 1))}" stroke="#8a84a0" stroke-width=".35" opacity=".35"/>' for _ in range(5))
    if bolts:
        for bx, by in ((-w / 2 + 4, -h / 2 + 4), (w / 2 - 4, -h / 2 + 4), (-w / 2 + 4, h / 2 - 4), (w / 2 - 4, h / 2 - 4)):
            g += (f'<circle cx="{f(bx)}" cy="{f(by)}" r="1.7" fill="#5e5a6c" stroke="#0a090e" stroke-width=".6"/>'
                  f'<path d="M{f(bx - 1)} {f(by)}h2" stroke="#1a1820" stroke-width=".5"/><circle cx="{f(bx - .5)}" cy="{f(by - .6)}" r=".5" fill="#d8d4e4"/>')
    return g + "</g>"


def cable(pts, w, base, hi, outline="#030205", stripe=None):
    """Câble gainé : contour sombre, gaine, reflet fin décalé, éventuel liseré coloré."""
    d = crm(pts, False)
    g = (f'<path d="{d}" fill="none" stroke="{outline}" stroke-width="{f(w + 1.4)}" stroke-linecap="round"/>'
         f'<path d="{d}" fill="none" stroke="{base}" stroke-width="{f(w)}" stroke-linecap="round"/>')
    if stripe:
        g += f'<path d="{d}" fill="none" stroke="{stripe}" stroke-width="{f(w * .28)}" stroke-dasharray="7 3 2 3" opacity=".9"/>'
    g += f'<path d="{d}" fill="none" stroke="{hi}" stroke-width="{f(w * .26)}" stroke-linecap="round" opacity=".75" transform="translate(-.4 -.5)"/>'
    return g


def arc_pts(r, a0, a1, n=9, cx=50, cy=50, wob=0, seed=3):
    rr = rnd(seed)
    return [(cx + (r + rr(-wob, wob)) * math.cos(math.radians(a0 + (a1 - a0) * i / (n - 1))),
             cy + (r + rr(-wob, wob)) * math.sin(math.radians(a0 + (a1 - a0) * i / (n - 1)))) for i in range(n)]


def chunk(outline, bw, bh, seed, col="#3a1e22", lit="#ff2bd6", rot=0):
    """Morceau de mur arraché : briques de teintes variées, joints, arête du haut éclairée, bord cassé ombré."""
    r = random.Random(seed)
    xs, ys = [p[0] for p in outline], [p[1] for p in outline]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    cid = f"ck{seed}"
    d = poly(outline)
    g = f'<path d="{d}" fill="#000" opacity=".75" filter="url(#b2)" transform="translate(2 4)"/>'
    g += f'<clipPath id="{cid}"><path d="{d}"/></clipPath><g clip-path="url(#{cid})"><rect x="{f(x0)}" y="{f(y0)}" width="{f(x1 - x0)}" height="{f(y1 - y0)}" fill="#0c0608"/>'
    y, row = y0, 0
    while y < y1:
        x = x0 - (bw / 2 if row % 2 else r.uniform(0, bw / 3))
        while x < x1:
            c = mix(col, "#000000", r.uniform(.05, .5)) if r.random() > .1 else mix(col, "#7a4a3a", .45)
            g += (f'<rect x="{f(x + .7)}" y="{f(y + .7)}" width="{f(bw - 1.4)}" height="{f(bh - 1.4)}" rx=".6" fill="{c}"/>'
                  f'<path d="M{f(x + 1)} {f(y + 1)}h{f(bw - 2.4)}" stroke="#ffffff" stroke-width=".4" opacity=".14"/>')
            x += bw
        y += bh
        row += 1
    g += f'<rect x="{f(x0)}" y="{f(y0)}" width="{f(x1 - x0)}" height="{f(y1 - y0)}" fill="url(#chs)"/>'
    g += f'<path d="{d}" fill="none" stroke="{lit}" stroke-width="2.2" opacity=".35" filter="url(#b2)"/></g>'
    g += f'<path d="{d}" fill="none" stroke="#050304" stroke-width="1.1"/>'
    return g


def sticker(x, y, s, rot, kind, seed=1):
    """Autocollant collé de travers : bord blanc, coin qui se décolle, pictogramme propre."""
    g = f'<g transform="translate({f(x)} {f(y)}) rotate({rot}) scale({f(s)})">'
    g += '<rect x="-7" y="-5" width="14" height="10" rx="1.4" fill="#000" opacity=".5" transform="translate(.8 1)" filter="url(#b1)"/>'
    if kind == "haz":
        g += ('<rect x="-7" y="-5" width="14" height="10" rx="1.2" fill="#f2efe6"/><rect x="-6" y="-4" width="12" height="8" rx=".8" fill="#ffd23a"/>'
              '<path d="M-6-1 -3-4M-6 3 1-4M-3 4 5-4M1 4 6-1" stroke="#141218" stroke-width="1.5"/>')
    elif kind == "heart":
        g += f'<rect x="-7" y="-5" width="14" height="10" rx="1.2" fill="#f2efe6"/><rect x="-6" y="-4" width="12" height="8" rx=".8" fill="#14101c"/><path d="{HEART}" transform="translate(0 1) scale(.2)" fill="{MG}"/>'
    elif kind == "eye":
        g += (f'<rect x="-7" y="-5" width="14" height="10" rx="1.2" fill="#f2efe6"/><rect x="-6" y="-4" width="12" height="8" rx=".8" fill="{CY}"/>'
              '<path d="M-4.5 0Q0-3.6 4.5 0Q0 3.6-4.5 0Z" fill="#fff" stroke="#0a1a20" stroke-width=".6"/><circle r="1.5" fill="#0a1a20"/>')
    elif kind == "bolt":
        g += f'<rect x="-7" y="-5" width="14" height="10" rx="1.2" fill="#f2efe6"/><rect x="-6" y="-4" width="12" height="8" rx=".8" fill="#101418"/><path d="M1-3.4-2.2.4H.2L-1 3.4 2.4-.6H0Z" fill="{GR}"/>'
    g += '<path d="M7 5 7-.2 4.4 5Z" fill="#c8c4b8"/><path d="M7-.2 4.4 5 6.2 2Z" fill="#8a867c"/></g>'
    return g


def drips(spec, col, dark, hi="#ffffff"):
    """Coulures de peinture : (x, y, largeur, longueur) ; effilées, goutte au bout, reflet."""
    g = ""
    for x, y, w, L in spec:
        e = w * .5
        d = (f"M{f(x - w)} {f(y)}C{f(x - e)} {f(y + L * .35)} {f(x - e * .8)} {f(y + L * .8)} {f(x - e * .9)} {f(y + L)}"
             f"a{f(e * .95)} {f(e * 1.1)} 0 1 0 {f(e * 1.8)} 0C{f(x + e * .8)} {f(y + L * .8)} {f(x + e)} {f(y + L * .35)} {f(x + w)} {f(y)}Z")
        g += f'<path d="{d}" fill="{col}" stroke="{dark}" stroke-width=".8"/>'
        g += f'<path d="M{f(x - e * .3)} {f(y + 2)}V{f(y + L * .85)}" stroke="{hi}" stroke-width="{f(max(.5, w * .2))}" stroke-linecap="round" opacity=".55"/>'
        g += f'<circle cx="{f(x - e * .35)}" cy="{f(y + L + e * .2)}" r="{f(e * .35)}" fill="{hi}" opacity=".8"/>'
    return g


# ── Décoration d'avatar « Cœur glitché » : enseigne néon (cœur brisé) vissée sur une plaque, en haut à droite ;
#    faisceau de câbles qui enlace le haut gauche de l'avatar (collier en nylon, étiquette « danger »), bout dénudé qui crépite.
FVB = "-26 -26 152 152"
HEART_C = "M0-9-3-4 1-1-2 3 0 9"


def frame_img():
    g = f"<defs>{BASE_DEFS}</defs>"
    # câbles : arrivent du bas gauche, enlacent l'avatar et montent jusqu'au morceau de mur
    A = [(-30, 92), (-20, 78)] + arc_pts(53, 166, 250, 8, wob=.6, seed=4)
    B = [(-30, 100), (-18, 84)] + arc_pts(57.5, 163, 246, 8, wob=.8, seed=5)
    C = [(-30, 86), (-22, 72)] + arc_pts(62, 168, 240, 7, wob=.9, seed=6)
    g += f'<g filter="url(#b1)" opacity=".7" transform="translate(2 3)">{cable(B, 6, "#000", "#000", "#000")}</g>'
    g += cable(C, 2.8, "#0f3a44", "#6ae8f4")
    g += cable(B, 3.6, "#141119", "#5a5468", stripe=GR)
    g += cable(A, 4, "#1c1824", "#6a6478")
    # colliers de serrage en nylon + étiquette « danger »
    for ang in (190, 222):
        a = math.radians(ang)
        x0, y0 = 50 + 49 * math.cos(a), 50 + 49 * math.sin(a)
        x1, y1 = 50 + 66 * math.cos(a), 50 + 66 * math.sin(a)
        g += (f'<path d="M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}" stroke="#05040a" stroke-width="3.8" stroke-linecap="round"/>'
              f'<path d="M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}" stroke="#e9e4d4" stroke-width="2.3" stroke-linecap="round"/>'
              f'<path d="M{f(x0)} {f(y0)}L{f(x1)} {f(y1)}" stroke="#9a9484" stroke-width=".7" stroke-dasharray="1 1"/>'
              f'<rect x="{f(x1 - 2.2)}" y="{f(y1 - 2.2)}" width="4.4" height="4.4" rx=".8" fill="#d8d2c0" stroke="#05040a" stroke-width=".6" transform="rotate({ang} {f(x1)} {f(y1)})"/>')
    a = math.radians(206)
    tx, ty = 50 + 67 * math.cos(a), 50 + 67 * math.sin(a)
    g += f'<path d="M{f(tx + 1)} {f(ty + 1)}L{f(tx - 4)} {f(ty + 6)}" stroke="#d8d2c0" stroke-width=".7"/>' + sticker(tx - 7, ty + 10, 1, -28, "haz")
    # morceau de mur arraché posé sur le haut de l'avatar (le « socle » de l'amas)
    wall = [(16, -2), (12, -12), (20, -20), (34, -24), (52, -26), (70, -24), (88, -26), (106, -24), (120, -16), (125, -4), (122, 8),
            (114, 12), (106, 8), (98, 10), (90, 4), (80, 6), (72, 0), (62, 2), (52, -2), (42, 2), (32, -1), (24, 3)]
    g += chunk(wall, 9, 4.6, 21, col="#5a2a32")
    # graffiti sur le mur : trait de bombe vert qui coule, coulures magenta
    tag = "M24 -14C30 -20 36 -12 32 -8C28 -4 40 -2 44 -12C46 -18 52 -16 50 -10"
    g += f'<path d="{tag}" stroke="#062a12" stroke-width="4.4" fill="none" stroke-linecap="round"/><path d="{tag}" stroke="#3cf06a" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
    g += drips([(33, -6, 1.1, 8), (47, -9, .9, 11)], "#3cf06a", "#062a12") + drips([(64, -2, 1.2, 9), (72, 1, .9, 6)], MG, "#3a0634")
    # éclair néon vert vissé au mur (tube + pattes)
    g += '<path d="M58 -22v-2M64 -6v2" stroke="#6a6676" stroke-width="1.2"/>'
    g += nt("M64 -24L56 -12H63L57 -1", GR, 2)
    # bouts dénudés : fils de cuivre écartés, étincelle cyan
    for (ex, ey), ang in ((A[-1], 250), (C[-1], 240)):
        for k, da in enumerate((-24, -8, 8, 22)):
            a = math.radians(ang + 90 + da)
            L = 3.6 + k % 2 * 1.6
            g += f'<path d="M{f(ex)} {f(ey)}l{f(L * math.cos(a))} {f(L * math.sin(a))}" stroke="{OR}" stroke-width=".9" stroke-linecap="round"/>'
        g += f'<circle cx="{f(ex)}" cy="{f(ey)}" r="2" fill="#0a090e" stroke="#2a2632" stroke-width=".6"/>'
    ex, ey = A[-1]
    g += f'<circle cx="{f(ex + 2)}" cy="{f(ey - 3)}" r="9" fill="url(#gcy)"/>'
    # enseigne : plaque vissée sur le mur, cœur brisé en tube magenta, fêlure blanche, lueur sur la brique
    g += '<ellipse cx="92" cy="2" rx="40" ry="34" fill="url(#gmg)"/>'
    g += plate(94, 0, 46, 40, 6, 10, seed=7)
    g += f'<g transform="translate(94 0) rotate(10)"><g transform="translate(0 4) scale(1.05)">{nt(HEART, MG, 2.4)}{nt(HEART_C, "#ffe6fb", .9, halo=.6)}</g>'
    g += f'<path d="M-14 14.5H-5M5 14.5H14" stroke="{CY}" stroke-width=".8" opacity=".9"/><circle cx="0" cy="14.5" r="1" fill="{CY}"/></g>'
    g += sticker(116, 18, .8, 16, "eye")
    # éclats de glitch figés (petits blocs RVB décalés)
    r = rnd(12)
    for _ in range(5):
        x, y, w = r(104, 124), r(-24, 26), r(3, 9)
        g += f'<rect x="{f(x)}" y="{f(y)}" width="{f(w)}" height="1.5" fill="{CY}" opacity=".8"/><rect x="{f(x + 1.4)}" y="{f(y + .8)}" width="{f(w)}" height="1.5" fill="{MG}" opacity=".8"/>'
    return svgv(g, FVB, 228, 228)


def frame_overlay():
    """Calque animé : le tube gauche du cœur lâche par à-coups, fantômes RVB, étincelles qui tombent du câble dénudé."""
    kf = ("@keyframes nf{0%,30%,34%,70%,72%,100%{opacity:0}31%,33%,71%{opacity:.9}}"
          "@keyframes ng{0%,80%,100%{opacity:0}82%,86%{opacity:1}}"
          "@keyframes ns{0%{opacity:0;transform:translate(0,0)}8%{opacity:1}100%{opacity:0;transform:translate(var(--x),var(--y))}}"
          "@keyframes nb{0%,100%{opacity:0}10%,14%{opacity:.9}12%{opacity:.2}}")
    g = (f'<g transform="translate(94 0) rotate(10)"><g transform="translate(0 4) scale(1.05)">'
         f'<path d="{CRACK_L}" fill="none" stroke="#1a0618" stroke-width="3.8" stroke-linejoin="round" style="animation:nf 4.2s steps(1) infinite"/>'
         f'<g style="animation:ng 3.3s steps(1) infinite"><path d="{HEART}" transform="translate(-2.6 .4)" fill="none" stroke="{CY}" stroke-width="1.1"/>'
         f'<path d="{HEART}" transform="translate(2.8 -.8)" fill="none" stroke="{GR}" stroke-width="1.1"/></g></g></g>')
    g += f'<g style="animation:ng 2.7s steps(1) -1s infinite"><rect x="66" y="-22" width="44" height="2.4" fill="{CY}"/><rect x="78" y="10" width="40" height="1.8" fill="{MG}"/></g>'
    ex, ey = 32.1, -0.1
    g += f'<path d="M{ex + 2} {ey - 9}l1.4 4.6 4.6 1.4-4.6 1.4-1.4 4.6-1.4-4.6-4.6-1.4 4.6-1.4Z" fill="#e8ffff" style="animation:nb 1.9s linear infinite"/>'
    for x, y, dl in ((-9, 26, 0), (7, 30, .35), (-3, 34, .8), (12, 20, 1.2), (-14, 18, 1.5)):
        g += (f'<path d="M{ex} {ey}l1.6-.7" stroke="#fff4b8" stroke-width="1.3" stroke-linecap="round" '
              f'style="--x:{x}px;--y:{y}px;animation:ns 1.9s cubic-bezier(.3,.1,.7,1) {dl}s infinite"/>')
    return g, kf


def frame_css5():
    g, kf = frame_overlay()
    ov = svg4(g, FVB, "", kf)
    v = "nc-glitch"
    return (f'.av.fr-{v}::before{{inset:-26%;border-radius:0;border:0;background:{ov} center/100% 100% no-repeat,{img("fr5-nc-glitch")} center/100% 100% no-repeat;'
            f'-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:none}}.fr-{v}::after{{content:none}}')


# ── Cadre de profil « Mur de graffitis » : en haut, un graffiti « CHAOS » en lettres bulles qui coule, une poutre d'acier
#    qui porte une enseigne « 24/7 » au cœur brisé, une ampoule nue, une caméra de surveillance ; un câble descend le long
#    du bord droit et crépite au bout ; en bas à droite, une bombe de peinture et sa flaque.
PVB_W, PVB_H = 440, 210


def chaos_letters(x, y, size, rot):
    """Lettres bulles « CHAOS » : relief sombre, contour magenta épais, remplissage vert acide, ombre basse, reflet."""
    t = f'x="{x}" y="{y}" font-family="Arial Black,Arial,sans-serif" font-size="{size}" letter-spacing="-3" stroke-linejoin="round"'
    g = f'<g transform="rotate({rot} {x} {y})">'
    g += f'<g transform="translate(4 5)"><text {t} fill="#12021a" stroke="#12021a" stroke-width="12">CHAOS</text></g>'
    g += f'<text {t} fill="none" stroke="#14021c" stroke-width="12">CHAOS</text>'
    g += f'<text {t} fill="none" stroke="{MG}" stroke-width="7.4">CHAOS</text>'
    g += f'<text {t} fill="url(#lt)" stroke="#2a0430" stroke-width="1.2">CHAOS</text>'
    g += f'<text {t} fill="url(#lsh)">CHAOS</text>'
    g += f'<g transform="translate(-1.2 -1.6)"><text {t} fill="none" stroke="#ffffff" stroke-width="1.1" opacity=".55">CHAOS</text></g>'
    return g + "</g>"


def pframe_img():
    W, H = PVB_W, PVB_H
    d = (BASE_DEFS + lg("lt", [(0, "#f4ff9a"), (.45, "#5dff7a"), (1, "#0a8a4a")])
         + lg("lsh", [(0, "#ffffff", .0), (.52, "#ffffff", 0), (.56, "#000", .28), (1, "#000", .35)])
         + lg("beam", [(0, "#4c4858"), (.25, "#24212c"), (.75, "#100e16"), (1, "#050408")]))
    g = f"<defs>{d}</defs>"
    # fils du fond (sombres, flous) : profondeur
    g += ('<g filter="url(#b1)" opacity=".85"><path d="M-10 4Q110 44 236 8" stroke="#1c1824" stroke-width="2" fill="none"/>'
          '<path d="M150 2Q300 58 450 6" stroke="#1c1824" stroke-width="1.6" fill="none"/></g>')
    # pan de mur arraché derrière le graffiti (le graffiti est peint dessus)
    g += chunk([(-4, -4), (232, -4), (236, 8), (226, 22), (230, 40), (214, 52), (196, 48), (180, 60), (150, 56), (128, 66), (100, 60), (78, 70), (52, 62), (30, 70), (10, 60), (-4, 66)], 13, 6.5, 22, col="#4a242a")
    # brume de bombe derrière le graffiti
    g += f'<ellipse cx="120" cy="34" rx="130" ry="36" fill="{MG}" opacity=".32" filter="url(#b8)"/><ellipse cx="70" cy="30" rx="60" ry="22" fill="{CY}" opacity=".22" filter="url(#b8)"/>'
    # flèche de bombe cyan sous les lettres
    sw = "M18 66C70 80 150 78 210 62L224 50"
    g += f'<path d="{sw}" stroke="#04121a" stroke-width="9" fill="none" stroke-linecap="round"/><path d="{sw}" stroke="{CY}" stroke-width="5.6" fill="none" stroke-linecap="round"/>'
    g += f'<path d="M212 44L230 46 222 62Z" fill="{CY}" stroke="#04121a" stroke-width="2" stroke-linejoin="round"/><path d="M24 64C70 76 140 75 200 62" stroke="#dffcff" stroke-width="1.2" fill="none" opacity=".7"/>'
    # coulures vertes (avant les lettres pour qu'elles sortent de dessous)
    g += drips([(30, 52, 3.2, 26), (58, 54, 2.4, 12), (96, 52, 3.6, 44), (122, 50, 2.2, 9), (150, 50, 3, 30), (186, 46, 2.6, 18), (205, 44, 2, 7)],
               "#3cf06a", "#0a3a1a")
    g += drips([(14, 40, 2.4, 96)], MG, "#3a0634")      # longue coulure qui descend sur le bord gauche
    g += chaos_letters(12, 58, 54, -5)
    # reflets ronds sur les bulles
    for x, y, rr in ((26, 22, 2.2), (70, 20, 1.8), (112, 16, 2.4), (150, 14, 1.6), (192, 10, 2)):
        g += f'<ellipse cx="{x}" cy="{y}" rx="{rr * 1.6}" ry="{rr}" fill="#fff" opacity=".85" transform="rotate(-20 {x} {y})"/>'
    # éclats de bombe
    r = rnd(31)
    g += "".join(f'<circle cx="{f(r(10, 230))}" cy="{f(r(60, 92))}" r="{f(r(.5, 1.8))}" fill="{(GR, MG, CY)[i % 3]}" opacity="{f(r(.5, 1))}"/>' for i in range(26))
    # petit éclair néon vert planté dans le coin gauche, devant
    g += '<path d="M236 12v-3M240 44v3" stroke="#6a6676" stroke-width="1.4"/>' + nt("M242 8L230 26H240L232 44", GR, 2.4)
    # poutre d'acier (de 228 à la droite) : rivets irréguliers, rouille, bord ombré
    g += '<path d="M226 -2H444V10H236Z" fill="#000" opacity=".6" filter="url(#b2)" transform="translate(0 3)"/>'
    g += '<path d="M226 -2H444V11H236Z" fill="url(#beam)" stroke="#040307" stroke-width="1.2"/><path d="M238 9.8H444" stroke="#5a5466" stroke-width=".6" opacity=".6"/>'
    for x in (244, 268, 301, 352, 371, 418):
        g += f'<circle cx="{x}" cy="4.5" r="1.6" fill="#55505f" stroke="#0a090e" stroke-width=".5"/><circle cx="{x - .5}" cy="4" r=".5" fill="#c8c4d4"/>'
    g += f'<path d="M282 11c1 4 0 7 1 11" stroke="#7a3a1a" stroke-width="1.6" opacity=".7"/><path d="M398 11c-1 3 1 5 0 8" stroke="#7a3a1a" stroke-width="1.2" opacity=".6"/>'
    # enseigne suspendue « 24/7 » au cœur brisé
    for cx in (270, 326):
        g += f'<path d="M{cx} 10V24" stroke="#0a090e" stroke-width="2.2"/><path d="M{cx} 10V24" stroke="#6a6676" stroke-width="1.2" stroke-dasharray="2 1.2"/>'
    g += f'<ellipse cx="298" cy="44" rx="66" ry="40" fill="url(#gcy)" opacity=".55"/>'
    g += plate(298, 44, 80, 42, 6, 3, seed=9)
    g += f'<g transform="translate(298 44) rotate(3)">{nt("M-35-16H35Q36-16 36-15V15Q36 16 35 16H-35Q-36 16-36 15V-15Q-36-16-35-16Z", CY, 1.2, halo=.7)}'
    g += f'<g transform="translate(-19 3) scale(.78)">{nt(HEART, MG, 2.2)}{nt(HEART_C, "#ffe6fb", .9, halo=.5)}</g></g>'
    g += ntext(316, 52, 1, "24/7", GR, 17, 1, 3)
    # ampoule nue qui pend (chaud, contraste avec les néons)
    g += '<path d="M356 10C356 22 358 30 357 38" stroke="#050408" stroke-width="1.6" fill="none"/>'
    g += '<circle cx="357" cy="46" r="20" fill="url(#gwm)"/>'
    g += '<rect x="354" y="37" width="6" height="5" rx="1" fill="#5a5664" stroke="#0a090e" stroke-width=".5"/>'
    g += '<path d="M353.6 42C351 45 351 50 357 52C363 50 363 45 360.4 42Z" fill="#fff2cc" stroke="#c88a3a" stroke-width=".6"/><path d="M355.5 44.5Q357 48 358.5 44.5" stroke="#ff9a30" stroke-width=".7" fill="none"/>'
    # caméra de surveillance sur son bras
    g += '<path d="M424 10V20L414 26" stroke="#0a090e" stroke-width="3.4" fill="none" stroke-linejoin="round"/><path d="M424 10V20L414 26" stroke="#4a4656" stroke-width="1.4" fill="none" stroke-linejoin="round"/>'
    g += ('<g transform="translate(404 30) rotate(28)"><rect x="-17" y="-7" width="30" height="13" rx="2.5" fill="url(#cam)" stroke="#0a090e" stroke-width="1"/>'
          '<path d="M-20-9H15L13-6H-18Z" fill="#2a2832" stroke="#0a090e" stroke-width=".7"/><rect x="-21" y="-5.5" width="5" height="10" rx="1.4" fill="#16151c" stroke="#0a090e" stroke-width=".6"/>'
          '<circle cx="-21" cy="-.5" r="3.2" fill="#0a0a12" stroke="#3a3846" stroke-width=".7"/><circle cx="-22" cy="-1.5" r="1" fill="#9ad8ff"/>'
          '<path d="M-12-4.4H8" stroke="#fff" stroke-width=".8" opacity=".6"/><circle cx="8" cy="2" r="1.1" fill="#ff2a3a"/></g>')
    g += sticker(398, 22, .8, 18, "eye")
    # autocollants sur la poutre
    g += sticker(250, 14, .85, -9, "haz") + sticker(343, 13, .8, 7, "heart") + sticker(384, 6, .7, -14, "bolt")
    # câbles devant, qui pendent de la poutre
    g += cable([(232, 6), (246, 22), (262, 27), (276, 16)], 2.2, "#16131c", "#5a5468")
    g += cable([(330, 8), (342, 18), (352, 14)], 1.8, "#0f3a44", "#6ae8f4")
    # câble qui descend le long du bord droit en s'amincissant, prise au bout qui crépite
    side = [(426, 12), (436, 30), (432, 58), (437, 86), (430, 112), (434, 136), (428, 160), (430, 176)]
    for i in range(len(side) - 1):
        w = 3.4 - i * .32
        seg = [side[max(0, i - 1)], side[i], side[i + 1], side[min(len(side) - 1, i + 2)]]
        dd = crm(seg, False)
        g += f'<path d="{dd}" fill="none" stroke="#030205" stroke-width="{f(w + 1.3)}" stroke-linecap="round"/><path d="{dd}" fill="none" stroke="#1c1824" stroke-width="{f(w)}" stroke-linecap="round"/>'
    g += f'<path d="{crm(side[:6], False)}" fill="none" stroke="#6a6478" stroke-width=".6" opacity=".6" transform="translate(-.6 0)"/>'
    g += '<rect x="426" y="176" width="8" height="10" rx="1.5" fill="#2a2834" stroke="#05040a" stroke-width=".8"/><path d="M428 186v4M432 186v4" stroke="#c8a24a" stroke-width="1.1"/>'
    g += f'<circle cx="430" cy="192" r="10" fill="url(#gsp)" opacity=".7"/>'
    g += sticker(433, 98, .7, 80, "haz")
    return svgv(g, f"0 0 {W} {H}", W, H)


def pframe_overlay():
    kf = ("@keyframes pb{0%,100%{opacity:0}6%{opacity:.85}7%{opacity:0}9%{opacity:.7}10%,52%{opacity:0}53%{opacity:.8}54%{opacity:0}}"
          "@keyframes pl{0%,46%,100%{opacity:1}50%,96%{opacity:.15}}"
          "@keyframes pg{0%,88%,100%{opacity:0}89%,93%{opacity:1}}"
          "@keyframes ps{0%{opacity:0;transform:translate(0,0)}8%{opacity:1}100%{opacity:0;transform:translate(var(--x),var(--y))}}"
          "@keyframes pd{0%,60%{opacity:0;transform:translateY(0)}64%{opacity:1}100%{opacity:0;transform:translateY(34px)}}")
    g = (f'<path d="M262 30H334V58H262Z" fill="#05060a" opacity="0" style="animation:pb 4.6s steps(1) infinite"/>'
         f'<circle cx="412.6" cy="35.6" r="2.4" fill="#ff4a5a" style="animation:pl 1.6s steps(1) infinite"/>'
         f'<g style="animation:pg 3.8s steps(1) -1.4s infinite"><rect x="30" y="22" width="120" height="3" fill="{CY}" opacity=".9"/>'
         f'<rect x="64" y="38" width="90" height="2.4" fill="{MG}"/><rect x="20" y="46" width="60" height="2" fill="{GR}"/></g>')
    for x, y, L, dl in ((96, 96, 34, 0), (30, 78, 30, 1.7), (14, 132, 40, .9)):
        g += f'<circle cx="{x}" cy="{y + 2}" r="1.6" fill="#5dff7a" style="animation:pd 3.4s ease-in {dl}s infinite"/>'
    for x, y, dl in ((-8, 26, 0), (6, 30, .4), (-2, 36, .9), (10, 18, 1.3)):
        g += f'<path d="M430 190l1.4-1" stroke="#fff4b8" stroke-width="1.4" stroke-linecap="round" style="--x:{x}px;--y:{y}px;animation:ps 1.8s cubic-bezier(.3,.1,.7,1) {dl}s infinite"/>'
    return g, kf


def pframe_accent():
    """Bas droite, au ras du sol : bombe de peinture renversée qui fuit, flaque vert acide, capuchon tombé."""
    W, H = 130, 50
    d = BASE_DEFS + lg("can", [(0, "#24232c"), (.25, "#5a5866"), (.45, "#e8e6f0"), (.6, "#b8b6c4"), (1, "#24232c")])
    g = f"<defs>{d}</defs>"
    g += '<ellipse cx="74" cy="44" rx="54" ry="5" fill="#000" opacity=".75" filter="url(#b2)"/>'
    g += f'<ellipse cx="62" cy="42" rx="44" ry="6" fill="{GR}" opacity=".4" filter="url(#b4)"/>'
    g += '<path d="M16 42C26 35 48 38 64 40C86 43 104 37 122 42C112 49 26 50 16 42Z" fill="#2fd860" stroke="#0a3a1a" stroke-width=".8"/>'
    g += '<path d="M28 41C46 38 64 40 86 42" stroke="#e6ffd8" stroke-width="1.1" fill="none" opacity=".8"/><ellipse cx="96" cy="42.5" rx="6" ry="1.2" fill="#fff" opacity=".5"/>'
    g += ('<g transform="translate(76 30) rotate(-6)"><rect x="-26" y="-9" width="50" height="18" rx="4" fill="url(#can)" stroke="#121118" stroke-width="1"/>'
          f'<rect x="-8" y="-9" width="18" height="18" fill="{MG}"/><rect x="-8" y="-9" width="18" height="18" fill="url(#can)" opacity=".35"/>'
          '<path d="M-4 4 1-4 3 1 7-5" stroke="#fff" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
          '<path d="M-26-6Q-33 0-26 6Z" fill="#9a98a6" stroke="#121118" stroke-width=".8"/><rect x="-36" y="-2.5" width="5" height="5" rx="1" fill="#2a2934" stroke="#0a090e" stroke-width=".6"/>'
          '<path d="M-22-6.5H20" stroke="#fff" stroke-width="1" opacity=".55"/></g>')
    g += '<path d="M40 30Q38 38 42 41" stroke="#2fd860" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
    g += f'<g transform="translate(112 34) rotate(24)"><rect x="-6" y="-5" width="12" height="10" rx="2.6" fill="{MG}" stroke="#3a0634" stroke-width=".8"/><path d="M-4-3H4" stroke="#fff" opacity=".6"/></g>'
    return svgv(g, f"0 0 {W} {H}", W, H)


def pframe_css5():
    g, kf = pframe_overlay()
    ov = svg4(g, f"0 0 {PVB_W} {PVB_H}", "", kf)
    v = "nc-graffiti"
    return (f'.pfr.pf-{v}{{box-shadow:inset 0 0 0 1px #ff2bd630,inset 0 0 22px #2bf3ff10;background:none}}'
            f'.pfr.pf-{v}::before{{z-index:2;background:{ov} left top/100% auto no-repeat,{img("pf5-nc-graffiti")} left top/100% auto no-repeat}}'
            f'.pfr.pf-{v}::after{{background:{img("pf5-nc-graffiti-d")} right 2px bottom 0/96px auto no-repeat}}' + off(f".pfr.pf-{v}::before"))
# ── Carte de profil « Ruelle sous la pluie » : ruelle en perspective, ville au loin, enseignes en drapeau sur le mur droit
#    (VINYL, 24H, cœur brisé), grand graffiti sur le mur gauche, escalier de secours, clim qui goutte, porte chaude au fond,
#    sol mouillé qui reflète tout ; bas : asphalte sombre et grain (texte blanc lisible) ; détail : une radiocassette posée.
VP = (290, 98)


def wall_bricks(poly_pts, rows, cols, seed, col, vp=VP, side=1):
    """Briques en perspective : lignes de rangs qui filent vers le point de fuite, joints décalés, teintes variées."""
    r = random.Random(seed)
    cid = f"wb{seed}"
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = poly_pts     # près-haut, loin-haut, loin-bas, près-bas
    g = f'<clipPath id="{cid}"><path d="{poly(poly_pts)}"/></clipPath><g clip-path="url(#{cid})"><path d="{poly(poly_pts)}" fill="#0a0507"/>'
    for i in range(rows):
        t0, t1 = i / rows, (i + 1) / rows
        for j in range(cols):
            u0 = (j + (.5 if i % 2 else 0)) / cols
            u1 = u0 + 1 / cols
            u0, u1 = u0 ** 1.6, min(1, u1) ** 1.6             # les briques rapetissent vers le fond
            def P(u, t):
                tx, ty = ax + (bx - ax) * u, ay + (by - ay) * u
                bx_, by_ = dx + (cx - dx) * u, dy + (cy - dy) * u
                return (tx + (bx_ - tx) * t, ty + (by_ - ty) * t)
            q = [P(u0, t0), P(u1, t0), P(u1, t1), P(u0, t1)]
            k = r.uniform(.1, .6) if r.random() > .07 else -.25
            c = mix(col, "#000000", k) if k > 0 else mix(col, "#8a5040", .4)
            sh = .06 + .04 * j / cols
            q = [(q[0][0] + sh, q[0][1] + sh), (q[1][0] - sh, q[1][1] + sh), (q[2][0] - sh, q[2][1] - sh), (q[3][0] + sh, q[3][1] - sh)]
            g += f'<path d="{poly(q)}" fill="{c}" stroke="#070304" stroke-width="{f(.9 - .6 * u0)}"/>'
    return g + "</g>"


def blade(x, y, w, h, words, col, seed, tilt=0, fs=None):
    """Enseigne en drapeau (perpendiculaire au mur, face à nous) : potence, caisson, lettres néon empilées."""
    g = f'<path d="M{x + w} {y + 6}H{x + w + 10}M{x + w} {y + h - 6}H{x + w + 10}" stroke="#0a090e" stroke-width="2.6"/>'
    g += f'<ellipse cx="{x + w / 2}" cy="{y + h / 2}" rx="{w * 1.8}" ry="{h * .8}" fill="url(#{ {MG: "gmg", CY: "gcy", GR: "ggr"}[col] })" opacity=".75"/>'
    g += f'<rect x="{x + 2}" y="{y + 3}" width="{w}" height="{h}" rx="3" fill="#000" opacity=".7" filter="url(#b2)"/>'
    g += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="url(#plate)" stroke="#05040a" stroke-width="1.2"/>'
    g += f'<rect x="{x + 1.5}" y="{y + 1.5}" width="{w - 3}" height="{h - 3}" rx="2" fill="none" stroke="#3a3446" stroke-width=".7"/>'
    fs = fs or w * .62
    step = (h - 8) / len(words)
    for i, ch in enumerate(words):
        g += ntext(x + w / 2, y + 4 + step * (i + .78), 1, ch, col, f(fs), max(.7, fs / 15), 0)
    return g


def boombox(x, y, s):
    """Radiocassette posée (création originale) : poignée chromée, deux haut-parleurs, cassette, autocollant néon."""
    g = f'<g transform="translate({x} {y}) scale({s})">'
    g += '<ellipse cx="0" cy="25" rx="58" ry="6" fill="#000" opacity=".8" filter="url(#b2)"/>'
    g += ('<path d="M-30-28V-34Q-30-40-24-40H24Q30-40 30-34V-28" fill="none" stroke="#08070c" stroke-width="5"/>'
          '<path d="M-30-28V-34Q-30-40-24-40H24Q30-40 30-34V-28" fill="none" stroke="url(#chr)" stroke-width="3"/>')
    g += '<rect x="-52" y="-28" width="104" height="52" rx="7" fill="url(#bbx)" stroke="#06050a" stroke-width="1.4"/>'
    g += '<path d="M-46-26H46" stroke="#8a8698" stroke-width="1" opacity=".7"/>'
    for cx in (-30, 30):
        g += (f'<circle cx="{cx}" cy="2" r="17" fill="#0a090e" stroke="#4a4656" stroke-width="1.2"/><circle cx="{cx}" cy="2" r="14" fill="url(#spk)"/>'
              f'<circle cx="{cx}" cy="2" r="5" fill="#1e1c26" stroke="#5a5666" stroke-width=".8"/><circle cx="{cx - 1.5}" cy=".5" r="1.4" fill="#fff" opacity=".5"/>'
              f'<circle cx="{cx}" cy="2" r="16.5" fill="none" stroke="{CY}" stroke-width=".8" opacity=".55"/>')
    g += ('<rect x="-11" y="-14" width="22" height="16" rx="2" fill="#16141c" stroke="#5a5666" stroke-width=".8"/>'
          '<rect x="-8" y="-11" width="16" height="7" rx="1" fill="#2a2632"/><circle cx="-4" cy="-7.5" r="2" fill="#0a090e" stroke="#8a8698" stroke-width=".5"/>'
          '<circle cx="4" cy="-7.5" r="2" fill="#0a090e" stroke="#8a8698" stroke-width=".5"/>')
    g += ''.join(f'<rect x="{-10 + i * 5}" y="6" width="3.6" height="5" rx=".8" fill="#3a3646" stroke="#06050a" stroke-width=".4"/>' for i in range(5))
    g += f'<rect x="-46" y="-23" width="8" height="2" fill="{GR}"/><rect x="38" y="-23" width="8" height="2" fill="{MG}"/>'
    g += sticker(40, 16, 1, 14, "heart")
    return g + "</g>"


def card_art():
    R = random.Random(13)
    W, H = CARD_W, CARD_H
    d = (BASE_DEFS + lg("sky", [(0, "#04040a"), (.6, "#14102a"), (1, "#2a1036")])
         + lg("shl", [(0, "#000", .75), (.6, "#000", .35), (1, "#000", .15)], 0, 0, 1, 0) + lg("shr", [(0, "#000", .15), (.5, "#000", .3), (1, "#000", .7)], 0, 0, 1, 0)
         + lg("flr", [(0, "#120e1c"), (.5, "#07060c"), (1, "#020204")])
         + lg("fade", [(0, "#000", 0), (.35, "#000", .55), (1, "#000", .9)])
         + lg("chr", [(0, "#f2f2f8"), (.5, "#8a8898"), (1, "#3a3846")]) + lg("bbx", [(0, "#3a3846"), (.1, "#24222c"), (1, "#0c0b10")])
         + rg("spk", [(0, "#2a2832"), (.7, "#141219"), (1, "#050408")]) + rg("door", [(0, "#ffd7a0"), (.5, "#ff9a48", .6), (1, "#ff7a2b", 0)])
         + noise("asph", .9, .9, 3, 5, "0 0 0 0 .6  0 0 0 0 .62  0 0 0 0 .7  0 0 0 1.1 -.45")
         + noise("wet", .004, .18, 2, 8, "0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 2 -1.2")
         + noise("fog", .012, .03, 3, 4, "0 0 0 0 .8  0 0 0 0 .8  0 0 0 0 1  0 0 0 1.2 -.45")
         + '<filter id="refl" x="-30%" y="-10%" width="160%" height="120%"><feGaussianBlur stdDeviation="1.6 6"/></filter>')
    g = f"<defs>{d}</defs>"
    g += f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'
    # ville au loin : silhouettes de tours, fenêtres, brume magenta, antenne qui clignote (calque)
    g += f'<ellipse cx="290" cy="48" rx="140" ry="40" fill="{MG}" opacity=".18" filter="url(#b8)"/>'
    for x, w, h in ((206, 22, 30), (226, 16, 52), (242, 26, 40), (268, 14, 64), (282, 24, 46), (306, 18, 58), (324, 26, 36), (350, 20, 48)):
        g += f'<rect x="{x}" y="{44 - h}" width="{w}" height="{h + 4}" fill="#0b0a16"/>'
        g += "".join(f'<rect x="{x + 2 + R.randrange(0, w - 4, 3)}" y="{44 - h + 3 + R.randrange(0, h - 4, 4)}" width="1.4" height="1.6" fill="{R.choice(("#ffcf8a", "#9ad8ff", "#ff9ae6"))}" opacity="{R.uniform(.4, .9):.2f}"/>' for _ in range(w * h // 70))
    g += '<path d="M275 -20V-4" stroke="#0b0a16" stroke-width="2"/>'
    # fond de ruelle : mur, porte éclairée chaude, vapeur
    g += wall_bricks([(236, 40), (344, 40), (344, 152), (236, 152)], 16, 9, 2, "#2e1a20")
    g += '<circle cx="290" cy="128" r="46" fill="url(#door)" opacity=".55"/>'
    g += '<rect x="278" y="104" width="24" height="46" fill="#ffc98a"/><rect x="278" y="104" width="24" height="46" fill="url(#door)"/><path d="M276 102H304V150" fill="none" stroke="#1a0f0c" stroke-width="2.4"/>'
    g += f'<rect x="262" y="60" width="56" height="16" rx="2" fill="#0a090e" stroke="#2a2632"/>' + ntext(290, 72, 1, "OPEN", "#ff4a5a", 11, .7, 0)
    # mur gauche : briques, gros graffiti « WAVE », escalier de secours, clim qui goutte, tuyau
    g += wall_bricks([(0, -4), (236, 40), (236, 152), (0, 218)], 22, 10, 4, "#3a1e26")
    g += '<path d="M0 -4L236 40V152L0 218Z" fill="url(#shl)"/>' + f'<ellipse cx="110" cy="108" rx="110" ry="50" fill="{CY}" opacity=".16" filter="url(#b8)"/>'
    gt = 'font-family="Arial Black,Arial,sans-serif" font-size="46" letter-spacing="-2" stroke-linejoin="round"'
    g += (f'<g transform="matrix(.9 .12 0 .82 20 110)"><text {gt} fill="none" stroke="#12021a" stroke-width="10" x="2" y="4">WAVE</text>'
          f'<text {gt} fill="none" stroke="{CY}" stroke-width="5.5">WAVE</text><text {gt} fill="url(#lt2)" stroke="#063040" stroke-width="1">WAVE</text>'
          f'<text {gt} fill="none" stroke="#fff" stroke-width=".9" opacity=".5" transform="translate(-1 -1.4)">WAVE</text></g>')
    g = g.replace("</defs>", lg("lt2", [(0, "#ffb8f4"), (.5, MG), (1, "#6a0a5e")]) + "</defs>", 1)
    g += drips([(40, 117, 2, 18), (78, 122, 1.6, 30), (120, 128, 2, 12), (160, 134, 1.4, 22)], MG, "#3a0634")
    for k in range(3):                                      # escalier de secours (paliers + échelle)
        x0, y0, x1 = 24 + k * 64, 10 + k * 10, 70 + k * 58
        y1 = y0 + 9
        g += (f'<path d="M{x0} {y0 + 22}L{x1} {y1 + 22}" stroke="#05030a" stroke-width="3.2"/><path d="M{x0} {y0 + 22}L{x1} {y1 + 22}" stroke="#4a3a5a" stroke-width=".8"/>'
              f'<path d="M{x0} {y0 + 8}L{x1} {y1 + 8}" stroke="#05030a" stroke-width="1.6"/>'
              + "".join(f'<path d="M{x0 + (x1 - x0) * t:.1f} {y0 + 8 + 9 * t:.1f}v14" stroke="#05030a" stroke-width="1.1"/>' for t in (0, .25, .5, .75, 1))
              + f'<path d="M{x0 + 8} {y0 + 22}L{x1 - 8} {y1 + 52}" stroke="#05030a" stroke-width="2"/>')
    g += ('<g transform="translate(150 62)"><rect width="26" height="18" rx="2" fill="#4a4856" stroke="#0a090e"/><rect x="2" y="2" width="22" height="14" fill="#2a2834"/>'
          + "".join(f'<path d="M3 {4 + i * 2.6}h20" stroke="#5a5866" stroke-width="1"/>' for i in range(5)) + '<path d="M13 18v4" stroke="#6ae8f4" stroke-width="1" opacity=".6"/></g>')
    g += '<path d="M206 0V120Q206 128 214 130" stroke="#06050a" stroke-width="4" fill="none"/><path d="M205 0V120" stroke="#3a3446" stroke-width="1" opacity=".7"/>'
    # mur droit : briques, enseignes en drapeau (VINYL, 24H, cœur brisé)
    g += wall_bricks([(440, -14), (344, 40), (344, 152), (440, 240)], 24, 8, 6, "#301a24")
    g += '<path d="M440 -14L344 40V152L440 240Z" fill="url(#shr)"/>'
    g += blade(346, 70, 12, 30, "♥", MG, 31, fs=9)
    g += blade(360, 44, 20, 54, "24H", CY, 32, fs=12)
    g += blade(388, 6, 32, 120, "VINYL", MG, 33, fs=20)
    # câbles et guirlande d'ampoules
    for x0, y0, x1, y1, sag in ((0, 26, 440, 10, 30), (40, 4, 400, 34, 24), (150, 34, 344, 58, 12)):
        g += f'<path d="M{x0} {y0}Q{(x0 + x1) / 2} {max(y0, y1) + sag} {x1} {y1}" stroke="#030205" stroke-width="1.4" fill="none"/>'
    for t in (.32, .41, .5, .59, .68):
        x = 40 + 360 * t
        y = (1 - t) ** 2 * 4 + 2 * (1 - t) * t * 58 + t * t * 34
        g += f'<circle cx="{x:.1f}" cy="{y + 3:.1f}" r="1.8" fill="#ffd9a0"/><circle cx="{x:.1f}" cy="{y + 3:.1f}" r="6" fill="url(#gwm)"/>'
    # sol mouillé : asphalte, flaques, reflets étirés des enseignes et de la porte
    gp = "M0 218L236 152H344L440 240V420H0Z"
    g += f'<path d="{gp}" fill="url(#flr)"/><path d="{gp}" filter="url(#asph)" opacity=".4"/>'
    pud = [(296, 172, 40, 7), (378, 204, 52, 11), (150, 200, 74, 11), (262, 230, 70, 10), (60, 250, 60, 9)]
    g += "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#161c34" opacity=".8"/><path d="M{cx - rx * .8} {cy - ry * .45}Q{cx} {cy - ry * 1.05} {cx + rx * .8} {cy - ry * .45}" stroke="#8ab0ff" stroke-width=".8" fill="none" opacity=".35"/>' for cx, cy, rx, ry in pud)
    g += (f'<g filter="url(#refl)" opacity=".7"><rect x="392" y="160" width="24" height="90" fill="{MG}" opacity=".7"/><rect x="363" y="160" width="14" height="50" fill="{CY}" opacity=".6"/>'
          f'<rect x="279" y="154" width="22" height="50" fill="#ffc98a" opacity=".7"/><path d="M40 160L180 150V200L40 230Z" fill="{CY}" opacity=".18"/></g>')
    g += f'<rect y="150" width="{W}" height="140" fill="#fff" filter="url(#wet)" opacity=".06"/>'
    g += '<ellipse cx="200" cy="186" rx="22" ry="5" fill="#05050a" stroke="#2a2a34"/><rect x="150" y="80" width="110" height="110" fill="#fff" filter="url(#fog)" opacity=".16"/>'
    g += "".join(f'<path d="M{x:.0f} {y:.0f}l-2.4 11" stroke="#b8c8ff" stroke-width=".6" opacity="{R.uniform(.12, .35):.2f}"/>' for x, y in ((R.uniform(0, 440), R.uniform(0, 210)) for _ in range(70)))
    # bas lisible : assombri, quelques reflets étirés, grain
    g += f'<rect y="200" width="{W}" height="{H - 200}" fill="url(#fade)"/>'
    g += f'<g filter="url(#refl)" opacity=".16"><rect x="394" y="250" width="18" height="130" fill="{MG}"/><rect x="364" y="240" width="10" height="90" fill="{CY}"/></g>'
    return full(g, W, H)


def card_detail():
    W, H = 150, 130
    d = (BASE_DEFS + lg("chr", [(0, "#f2f2f8"), (.5, "#8a8898"), (1, "#3a3846")]) + lg("bbx", [(0, "#3a3846"), (.1, "#24222c"), (1, "#0c0b10")])
         + rg("spk", [(0, "#2a2832"), (.7, "#141219"), (1, "#050408")]))
    g = f"<defs>{d}</defs>"
    g += f'<ellipse cx="80" cy="118" rx="66" ry="9" fill="#0a0c1a"/><g filter="url(#b4)" opacity=".5"><rect x="40" y="112" width="80" height="10" fill="{CY}" opacity=".3"/></g>'
    g += boombox(80, 88, .95)
    g += "".join(f'<path d="M{x} {y}h{w}" stroke="#fff" stroke-width=".8" opacity=".35"/>' for x, y, w in ((30, 120, 16), (110, 116, 22), (64, 124, 30)))
    return full(g, W, H)


def card_layers():
    """::before = l'enseigne VINYL qui grésille + l'antenne qui clignote ; ::after = pluie (motif en boucle)."""
    vb, par = f"0 0 {CARD_W} {CARD_H}", "xMaxYMin slice"
    dm = (f'<defs><radialGradient id="m"><stop offset="0" stop-color="{MG}" stop-opacity=".6"/><stop offset="1" stop-color="{MG}" stop-opacity="0"/></radialGradient>'
          f'<radialGradient id="c"><stop offset="0" stop-color="{CY}" stop-opacity=".5"/><stop offset="1" stop-color="{CY}" stop-opacity="0"/></radialGradient></defs>')
    sign = dm + '<ellipse cx="404" cy="66" rx="46" ry="80" fill="url(#m)"/><circle cx="275" cy="-20" r="3" fill="#ff4a5a"/>'
    R = random.Random(2)
    rain = "".join(f'<path d="M{R.uniform(0, 60):.0f} {R.uniform(0, 60):.0f}l-2 9" stroke="#c8d4ff" stroke-width=".7" opacity="{R.uniform(.25, .55):.2f}"/>' for _ in range(5))
    kf = ("@keyframes nc-buzz{0%,100%{opacity:.35}8%{opacity:1}9%{opacity:.1}11%{opacity:.9}40%{opacity:.6}62%{opacity:1}63%{opacity:.05}65%{opacity:.85}}"
          "@keyframes nc-rain{from{transform:translateY(0)}to{transform:translateY(60px)}}")
    return (f'background:{svg4(sign, vb, par)} right top/cover no-repeat;animation:nc-buzz 3.4s steps(1) infinite',
            f'top:-60px;background:{svg4(rain, "0 0 60 60")} 0 0/60px 60px repeat;opacity:.5;animation:nc-rain .7s linear infinite', kf)


# ── Effet « Court-circuit » : une bombe de peinture entre en secouant, trace un grand cœur à la bombe (la peinture apparaît
#    jet par jet derrière la buse), la bombe file ; le tag s'allume d'un coup en néon, grésille, surchauffe : éclairs,
#    pluie d'étincelles, bandes de glitch, le cœur se fend en deux. Calme : il ne reste qu'un petit cœur néon en haut à droite.
def tl(points, total):
    """Images clés d'opacité à partir de (instant, valeur)."""
    return "".join(f"{min(100, t / total * 100):.2f}%{{opacity:{o}}}" for t, o in points)


def heart_pts(cx, cy, s, n):
    """Cœur paramétrique : départ au creux du haut, sens horaire."""
    out = []
    for i in range(n + 1):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        out.append((cx + x * s, cy + y * s))
    return out


SPRAY_CAN = (  # buse en (0,0), corps vers le haut à droite
    '<g transform="rotate(32)"><rect x="-3" y="-1" width="6" height="5" rx="1" fill="#2a2934" stroke="#0a090e" stroke-width=".8"/>'
    '<path d="M-9 4H9L11 9H-11Z" fill="#c8c6d4" stroke="#0a090e" stroke-width=".8"/>'
    '<rect x="-12" y="9" width="24" height="46" rx="4" fill="url(#cm)" stroke="#0a090e" stroke-width="1"/>'
    f'<rect x="-12" y="20" width="24" height="18" fill="{MG}"/><rect x="-12" y="20" width="24" height="18" fill="url(#cm)" opacity=".35"/>'
    '<path d="M-6 34 0 24 2 29 7 22" stroke="#fff" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    '<path d="M-8 12V52" stroke="#fff" stroke-width="1.4" opacity=".55"/></g>')


def short_scene():
    TOT = 4.6
    CX, CY, SC = 270, 72, 2.95
    kf = ("@keyframes in{0%{opacity:0;transform:translate(90px,-90px) rotate(30deg)}100%{opacity:1;transform:none}}"
          "@keyframes rat{0%,100%{transform:rotate(0)}25%{transform:rotate(-9deg)}75%{transform:rotate(9deg)}}"
          "@keyframes on{to{opacity:1}}@keyframes offk{to{opacity:0}}"
          "@keyframes away{to{opacity:0;transform:translate(140px,-120px) rotate(70deg)}}"
          "@keyframes flick{0%{opacity:0}8%{opacity:1}16%{opacity:.15}26%{opacity:1}36%{opacity:.4}46%,100%{opacity:1}}"
          "@keyframes boom{0%{opacity:0;transform:scale(.4)}25%{opacity:.9}100%{opacity:0;transform:scale(1.9)}}"
          "@keyframes strike{0%,100%{opacity:0}10%,30%{opacity:1}20%{opacity:.15}}"
          "@keyframes spark{0%{opacity:0;transform:translate(0,0)}6%{opacity:1}50%{transform:translate(var(--x),var(--y))}100%{opacity:0;transform:translate(calc(var(--x)*1.4),calc(var(--y) + 80px))}}"
          "@keyframes band{0%{opacity:0;transform:translateX(0)}15%{opacity:.95;transform:translateX(var(--a))}45%{transform:translateX(var(--b))}70%{opacity:.8;transform:translateX(var(--a))}100%{opacity:0;transform:translateX(0)}}"
          "@keyframes hl{to{transform:translate(-8px,6px)}}@keyframes hr{to{transform:translate(8px,9px)}}"
          "@keyframes calm{to{opacity:0}}@keyframes end{from{opacity:0}to{opacity:.3}}@keyframes hum{0%,100%{opacity:1}50%{opacity:.6}}")
    d = (f'<defs><radialGradient id="sp"><stop offset="0" stop-color="#7dff9a" stop-opacity=".95"/><stop offset=".5" stop-color="{GR}" stop-opacity=".5"/><stop offset="1" stop-color="{GR}" stop-opacity="0"/></radialGradient>'
         f'<radialGradient id="hb"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".3" stop-color="{MG}" stop-opacity=".5"/><stop offset="1" stop-color="{MG}" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="cm" x1="0" x2="1"><stop offset="0" stop-color="#4a4856"/><stop offset=".25" stop-color="#eceaf2"/><stop offset=".5" stop-color="#a8a6b4"/><stop offset="1" stop-color="#2a2932"/></linearGradient>'
         f'<clipPath id="cl"><rect x="0" y="0" width="{CX}" height="300"/></clipPath><clipPath id="cr"><rect x="{CX}" y="0" width="200" height="300"/></clipPath></defs>')
    N = 44
    P = heart_pts(CX, CY, SC, N)
    T0, T1 = 1.15, 2.55            # tracé à la bombe
    g = ""
    # 1) la peinture : jets ronds qui apparaissent derrière la buse
    paint = ""
    for i, (x, y) in enumerate(P):
        t = T0 + (T1 - T0) * i / N
        paint += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="url(#sp)" opacity="0" style="animation:on .12s linear {t:.2f}s forwards"/>'
    g += f'<g style="animation:offk .6s ease-in 2.8s forwards">{paint}'
    # coulures qui descendent sous le tracé pendant que la peinture est fraîche
    for k, (i, L) in enumerate(((14, 16), (19, 24), (25, 11), (30, 19))):
        x, y = P[i]
        g += (f'<path d="M{x - 1.6:.1f} {y:.1f}V{y + L - 2:.1f}a1.6 1.8 0 1 0 3.2 0V{y:.1f}Z" fill="#5dff7a" opacity=".8" '
              f'style="transform-box:fill-box;transform-origin:top;transform:scaleY(0);animation:grow 1s ease-in {T0 + (T1 - T0) * i / N + .1:.2f}s forwards"/>')
    g += "</g>"
    kf += "@keyframes grow{to{transform:scaleY(1)}}"
    # 2) la bombe : entre en secouant, suit le tracé, puis file
    steps = "".join(f"{i / N * 100:.1f}%{{transform:translate({x:.1f}px,{y:.1f}px)}}" for i, (x, y) in enumerate(P))
    kf += f"@keyframes trace{{{steps}}}"
    x0, y0 = P[0]
    g += (f'<g style="animation:trace {T1 - T0:.2f}s linear {T0}s both"><g style="animation:away .5s ease-in {T1 + .05:.2f}s forwards">'
          f'<g style="animation:in .55s cubic-bezier(.2,.8,.3,1) .1s both"><g style="transform-origin:10px 30px;animation:rat .14s linear .65s 3">'
          f'<circle r="9" fill="url(#sp)" opacity="0" style="animation:hum .16s linear {T0}s 9"/><g transform="translate(-3 -4) scale(.72)">{SPRAY_CAN}</g></g></g></g></g>')
    # 3) le néon s'allume, se fend en deux moitiés qui s'écartent
    hd = poly(P)
    tube = (f'<path d="{hd}" fill="none" stroke="{MG}" stroke-width="13" opacity=".28" stroke-linejoin="round"/>'
            f'<path d="{hd}" fill="none" stroke="{MG}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="{hd}" fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round" opacity=".95"/>')
    g += f'<circle cx="{CX}" cy="{CY + 18}" r="60" fill="url(#hb)" opacity="0" style="transform-box:fill-box;transform-origin:center;animation:boom .9s ease-out 2.6s both"/>'
    g += (f'<g opacity="0" style="animation:flick 1s steps(1) 2.6s forwards">'
          f'<g clip-path="url(#cl)"><g style="animation:hl .5s cubic-bezier(.3,1.6,.5,1) 3.5s forwards">{tube}</g></g>'
          f'<g clip-path="url(#cr)"><g style="animation:hr .5s cubic-bezier(.3,1.6,.5,1) 3.5s forwards">{tube}</g></g></g>')
    crack = f"M{CX} {CY - 13}l-5 11 7 5-6 9 5 7-4 11 3 8"
    g += (f'<g opacity="0" style="animation:on .05s linear 3.45s forwards">'
          f'<path d="{crack}" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/><path d="{crack}" fill="none" stroke="{CY}" stroke-width="6" opacity=".35" stroke-linejoin="round"/></g>')
    # 4) surchauffe : éclairs vers les bords, pluie d'étincelles, bandes de glitch
    for k, (x1, y1, col, dl) in enumerate(((396, 8, GR, 3.0), (210, 10, CY, 3.25), (398, 160, GR, 3.55), (200, 150, MG, 3.75))):
        g += f'<g opacity="0" style="animation:strike .55s linear {dl}s both">{bolt(CX + (x1 - CX) * .3, CY + 20 + (y1 - CY - 20) * .3, x1, y1, col, 2.4, 80 + k, 6, 9, 1)}</g>'
    R = random.Random(9)
    for i in range(14):
        a = math.radians(R.uniform(180, 360))
        L = R.uniform(30, 80)
        g += (f'<path d="M{CX} {CY + 30}l2.6-1.2" stroke="{("#fff6c0", "#fff", CY)[i % 3]}" stroke-width="2" stroke-linecap="round" opacity="0" '
              f'style="--x:{math.cos(a) * L:.0f}px;--y:{math.sin(a) * L * .7:.0f}px;animation:spark {R.uniform(.9, 1.3):.2f}s cubic-bezier(.2,.6,.6,1) {3.45 + R.uniform(0, .25):.2f}s both"/>')
    for i, (y, h, col) in enumerate(((50, 3, CY), (68, 2, GR), (86, 4, MG), (104, 2, "#fff"))):
        g += (f'<rect x="{CX - 46 + i * 7}" y="{y}" width="{92 - i * 10}" height="{h}" fill="{col}" opacity="0" '
              f'style="--a:{(-1) ** i * 14}px;--b:{(-1) ** (i + 1) * 22}px;animation:band .6s steps(3) {3.0 + i * .12:.2f}s both"/>')
    out = d + f'<g style="animation:calm .8s ease-in {TOT}s forwards">{g}</g>'
    # fin : petit cœur néon brisé qui reste en haut à droite
    small = poly(heart_pts(352, 28, .7, 20))
    out += (f'<g opacity="0" style="animation:end 1s ease-out {TOT + .4}s forwards"><g style="animation:hum 3s ease-in-out infinite">'
            f'<path d="{small}" fill="none" stroke="{MG}" stroke-width="2.2"/><path d="{small}" fill="none" stroke="#fff" stroke-width=".8"/>'
            f'<path d="M352 25l-2 4 3 2-2 4" fill="none" stroke="#fff" stroke-width="1"/></g></g>')
    return out, kf


from v4kit_e import pfx_css as pfx4  # noqa: E402

def glitch_sprite(kind):
    """Éclats de la traînée « Pixels glitch » : chacun a son décalage RVB (cyan à gauche, magenta à droite) et une âme blanche."""
    if kind == 0:      # barre de scanline déchirée
        cells = [(2, 9, 16, 3), (6, 6, 7, 2), (9, 13, 8, 2)]
        core = GR
    elif kind == 1:    # bloc de pixels en escalier
        cells = [(5, 5, 5, 5), (10, 10, 5, 5), (10, 5, 3, 3), (6, 12, 3, 3)]
        core = MG
    elif kind == 2:    # trait fin + pixel isolé
        cells = [(1, 10, 13, 2), (16, 9, 3, 3)]
        core = CY
    else:              # croix de pixels (étincelle numérique)
        cells = [(8, 4, 4, 12), (4, 8, 12, 4)]
        core = "#ffffff"
    g = "".join(f'<rect x="{x - 1.4}" y="{y}" width="{w}" height="{h}" fill="{CY}" opacity=".75"/><rect x="{x + 1.4}" y="{y + .4}" width="{w}" height="{h}" fill="{MG}" opacity=".75"/>' for x, y, w, h in cells)
    g += "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{core}"/><rect x="{x}" y="{y}" width="{w}" height="{min(h, 1)}" fill="#fff" opacity=".8"/>' for x, y, w, h in cells)
    return sprite(g, "0 0 20 20")


def bolt_sprite():
    g = (f'<path d="M12 1 5 11H10L7 19 15 8H10Z" fill="{GR}" stroke="#063a14" stroke-width="1" stroke-linejoin="round"/>'
         '<path d="M11 3 7 10H10" fill="none" stroke="#fff" stroke-width="1" stroke-linecap="round" opacity=".9"/>')
    return sprite(g, "0 0 20 20")


TRAIL = {"nc-pixels": {"sprites": [glitch_sprite(0), glitch_sprite(1), bolt_sprite(), glitch_sprite(2), glitch_sprite(3)],
                       "size": [11, 18], "vx": [-.7, .7], "vy": [-.5, .3], "life": [280, 620], "seq": True, "shrink": .2, "alpha": .95}}


def pcard_css5():
    v = "nc-ruelle"
    before, after, kf = card_layers()
    return (f".pcd-{v}{{background:{img('pcd5-' + v + '-d')} right 0 bottom 0/128px auto no-repeat,{img('pcd5-' + v)} right top/cover no-repeat,#07090c}}"
            f".pcd-{v}::before{{{before}}}.pcd-{v}::after{{{after}}}" + kf + off(f".pcd-{v}::before,.pcd-{v}::after"))


def build():
    v = "nc"
    css = [
        frame_css5(),
        pframe_css5(),
        pfx4(f"{v}-surtension", *short_scene(), vb="0 0 400 360"),
        banner_css(f"{v}-ruelle", banner_art()),
        pcard_css5(),
        f'.nf-{v}-acide{{color:#b8ff5a;text-shadow:-1.5px 0 #ff2bd6cc,1.5px 0 #2bf3ffaa,0 0 6px #39ff6a,0 0 16px #39ff6a88;animation:nc-acide 3.6s steps(1) infinite}}'
        f'@keyframes nc-acide{{0%,90%,94%,100%{{opacity:1}}92%{{opacity:.55}}}}@media (prefers-reduced-motion:reduce){{.nf-{v}-acide{{animation:none}}}}',
    ]
    return {
        "css": "\n".join(css),
        "curs": {f"{v}-eclair": [CURSOR, 3, 2]},
        "trails": TRAIL,
        "labels": {"frame": [[f"{v}-glitch", "Cœur glitché"]], "pframe": [[f"{v}-graffiti", "Mur de graffitis"]],
                   "effect": [[f"{v}-surtension", "Court-circuit"]], "banner": [[f"{v}-ruelle", "Ruelle néon"]], "pcard": [[f"{v}-ruelle", "Ruelle sous la pluie"]],
                   "name": [[f"{v}-acide", "Vert acide"]], "cur": [[f"{v}-eclair", "Éclair néon"]], "trail": [[f"{v}-pixels", "Pixels glitch"]]},
        "packs": {"neon-chaos": ["Chaos néon", "Graffitis qui coulent, enseignes qui grésillent, glitch et étincelles dans une ruelle sous la pluie."]},
        "hero": {"neon": [f"bn-{v}-ruelle", "Nouveau"]},
        "en": {"Chaos néon": "Neon Chaos", "Cœur glitché": "Glitched heart", "Mur de graffitis": "Graffiti wall", "Court-circuit": "Short circuit",
               "Ruelle néon": "Neon alley", "Ruelle sous la pluie": "Rainy neon alley", "Vert acide": "Acid green", "Éclair néon": "Neon bolt", "Pixels glitch": "Glitch pixels", "Nouveau": "New",
               "Graffitis qui coulent, enseignes qui grésillent, glitch et étincelles dans une ruelle sous la pluie.":
               "Dripping graffiti, buzzing signs, glitches and sparks in a rainy back alley."},
    }


def images():
    raster(frame_img(), os.path.join(OUT, "fr5-nc-glitch.webp"), 228, 228, alpha=True)
    raster(pframe_img(), os.path.join(OUT, "pf5-nc-graffiti.webp"), PVB_W, PVB_H, alpha=True)
    raster(pframe_accent(), os.path.join(OUT, "pf5-nc-graffiti-d.webp"), 130, 50, alpha=True)
    raster(card_art(), os.path.join(OUT, "pcd5-nc-ruelle.webp"), CARD_W, CARD_H)
    raster(card_detail(), os.path.join(OUT, "pcd5-nc-ruelle-d.webp"), 150, 130, alpha=True)


if __name__ == "__main__":
    if "--no-img" not in sys.argv:
        images()
    write("neon-chaos", "pack_neon_chaos.py", build())
