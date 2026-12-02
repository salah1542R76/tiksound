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


# ── Décoration d'avatar : cœur brisé posé en haut à droite, éclair qui crépite à gauche, éclats de pixels
def frame_art():
    g = KFS
    g += f'<g style="animation:zap 2.3s linear infinite">{bolt(6, -10, -8, 66, GR, 2.6, 4, 6, 7, 2)}</g>'
    g += f'<g style="animation:zap 3.1s linear -1.2s infinite">{bolt(-14, 30, 4, 92, CY, 1.4, 9, 5, 5, 0)}</g>'
    g += broken_heart(86, 4, 1.65, MG, 1, 3)
    g += splat(104, 34, .55, GR, 5) + splat(-6, 98, .45, MG, 6)
    g += pixels(60, -18, 122, 10, 7, 3) + pixels(-20, 60, 10, 100, 5, 8)
    g += sparkle(118, -12, 4, "#fff", 0, 1.2) + sparkle(30, -14, 3, GR, .5, 1.6)
    return g


# ── Cadre de profil : bombe qui coule tout le long du haut, cœur brisé, éclair, câble électrique qui pend à droite
PF_W, PF_H = 520, 330


def pframe_art():
    g = KFS
    g += f'<g style="transform-origin:0 0;animation:drip 5s ease-in-out infinite alternate">{paint(-520, -230, 24, MG, 11, 7)}</g>'
    g += f'<g style="transform-origin:0 0;animation:drip 6s ease-in-out -2s infinite alternate">{paint(-262, 4, 20, GR, 23, 9, dark=GRD)}</g>'
    g += splat(-330, 26, 1.1, GR, 3) + splat(-82, 36, .8, MG, 4) + splat(-440, 40, .6, CY, 7)
    # câble : pend du coin et descend le long du bord droit (irrégulier), étincelles au bout
    cable = "M-30 22C-14 40-10 60-16 90S-8 140-14 170S-22 200-12 214"
    g += f'<path d="{cable}" fill="none" stroke="#000" stroke-width="5" stroke-linecap="round"/><path d="{cable}" fill="none" stroke="#2a2a33" stroke-width="3" stroke-linecap="round"/>'
    g += f'<path d="{cable}" fill="none" stroke="{GR}" stroke-width="1" stroke-dasharray="2 14" opacity=".9" style="animation:pulse 1.4s linear infinite"/>'
    g += f'<g style="animation:zap 1.7s linear infinite">{bolt(-12, 214, -26, 246, GR, 1.6, 31, 4, 5, 1)}{bolt(-12, 214, 0, 240, CY, 1, 37, 3, 4, 0)}</g>'
    g += sparkle(-12, 214, 6, "#fff", 0, .9)
    g += f'<g style="animation:zap 2.6s linear -.6s infinite">{bolt(-120, 2, -40, 64, GR, 2.8, 17, 8, 9, 3)}</g>'
    g += f'<g style="animation:gl 3.4s steps(1) infinite">{broken_heart(-190, 40, 2.1, MG, 2, 4)}</g>'
    # tag stylisé (traits de bombe, pas de texte lisible)
    g += neon("M-300 46C-292 30-284 30-288 44S-276 58-266 38L-258 52C-252 40-246 40-244 50", CY, 2.2)
    g += pixels(-380, 4, -40, 60, 16, 5) + pixels(-30, 60, -2, 160, 6, 13)
    g += sparkle(-226, 8, 4.4, "#fff", .2, 1.3) + sparkle(-56, 70, 3.4, MG, .8, 1.7) + sparkle(-400, 56, 3, GR, 1.4, 2)
    return g


def bottom_art():
    return (KFS + splat(58, 30, .7, MG, 9) + f'<g style="animation:zap 2.2s linear infinite">{bolt(30, 4, 46, 40, GR, 1.8, 41, 4, 5, 1)}</g>'
            + pixels(4, 20, 80, 44, 6, 21) + broken_heart(70, 18, .55, CY, 3, 1.5))


def pframe_css():
    art = svg(pframe_art(), f"-{PF_W} 0 {PF_W} {PF_H}")
    v = "nc-graffiti"
    return (f'.pfr.pf-{v}{{box-shadow:inset 0 0 0 1px #ff2bd626,inset 0 0 18px #39ff6a14;background:none;filter:drop-shadow(0 0 3px #ff2bd655) drop-shadow(0 2px 3px #000c)}}'
            f'.pfr.pf-{v}::before{{z-index:2;background:{art} right top/{PF_W}px {PF_H}px no-repeat}}'
            f'.pfr.pf-{v}::after{{background:{svg(bottom_art(), "0 0 86 50")} right 6px bottom 4px/86px 50px no-repeat}}')


# ── Effet de profil : surtension — lignes de balayage, bandes glitch, éclairs en chaîne, cœur géant qui se brise en pixels
def scene_art():
    kf = ("<style>@keyframes calm{0%,74%{opacity:1}100%{opacity:0}}@keyframes on{0%{opacity:0}10%{opacity:1}14%{opacity:.2}20%,100%{opacity:1}}"
          "@keyframes band{0%{transform:translateX(0);opacity:0}10%{opacity:.8}30%{transform:translateX(var(--a))}55%{transform:translateX(var(--b))}80%{opacity:.6}100%{transform:translateX(0);opacity:0}}"
          "@keyframes strike{0%{opacity:0}3%,9%{opacity:1}6%{opacity:.25}40%{opacity:.8}60%,100%{opacity:0}}"
          "@keyframes pop{0%{transform:scale(0) rotate(-12deg)}60%{transform:scale(1.15) rotate(4deg)}100%{transform:scale(1)}}"
          "@keyframes cl{to{transform:translate(-34px,18px) rotate(-24deg);opacity:0}}@keyframes cr{to{transform:translate(38px,26px) rotate(28deg);opacity:0}}"
          "@keyframes burst{0%{transform:translate(0,0);opacity:0}10%{opacity:1}100%{transform:translate(var(--x),var(--y));opacity:0}}"
          "@keyframes end{from{opacity:0}to{opacity:.26}}</style>")
    g = KFS + kf + '<g style="animation:calm 4.6s ease-in forwards">'
    g += ('<defs><pattern id="scl" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.4" fill="#fff"/></pattern>'
          + rg("hz", [(0, MG, .55), (.5, "#7a0a8a", .2), (1, INK, 0)]) + "</defs>")
    g += '<g transform="translate(70 -40)"><rect width="300" height="300" fill="url(#hz)" style="animation:on 1s steps(1) both"/></g>'
    g += '<g opacity=".08"><rect width="300" height="300" fill="url(#scl)" style="animation:on .9s steps(1) both"/></g>'
    r = rnd(77)
    for i in range(9):
        y, h = r(60, 220), r(3, 13)
        g += (f'<rect x="{f(r(60, 160))}" y="{f(y)}" width="{f(r(80, 200))}" height="{f(h)}" fill="{(GR, MG, CY)[i % 3]}" opacity="0" '
              f'style="--a:{f(r(-30, 30))}px;--b:{f(r(-40, 40))}px;animation:band {r(1.4, 2.6):.1f}s steps(4) {r(.1, 1.8):.1f}s both"/>')
    # éclairs en chaîne depuis le coin haut droit
    for k, (x1, y1, col, dl) in enumerate(((150, 180, GR, 1.0), (230, 230, MG, 1.5), (110, 120, CY, 2.0), (200, 160, GR, 2.4))):
        g += f'<g opacity="0" style="animation:strike 2.2s linear {dl}s both">{bolt(300, 40 + k * 10, x1, y1, col, 3.2 - k * .4, 50 + k, 8, 16, 3)}</g>'
    # cœur géant : apparaît, se fend, les moitiés tombent, éclats de pixels
    heart = ""
    for half, an in ((CRACK_L, "cl"), (CRACK_R, "cr")):
        heart += (f'<g style="animation:{an} 1s cubic-bezier(.5,0,.8,.6) 2.4s forwards"><path d="{half}" fill="{mix(MG, INK, .7)}" stroke="{MG}" stroke-width="5" opacity=".25"/>'
                  f'<path d="{half}" fill="{mix(MG, INK, .68)}" stroke="{MG}" stroke-width="1.5"/><path d="{half}" fill="none" stroke="#fff" stroke-width=".5"/></g>')
    g += f'<g transform="translate(222 112) scale(2.5)"><g style="animation:pop .6s cubic-bezier(.2,1.5,.4,1) 1.1s both">{heart}</g></g>'
    sh = ""
    for i in range(18):
        a = math.radians(i * 20 + 5)
        L = 60 + (i * 29) % 70
        w = 3 + i % 4 * 2
        sh += (f'<rect x="{-w / 2}" y="-2" width="{w}" height="{2 + i % 3}" fill="{(GR, MG, CY, "#fff")[i % 4]}" '
               f'style="--x:{f(L * math.cos(a))}px;--y:{f(L * math.sin(a))}px;animation:burst 1.1s cubic-bezier(.1,.7,.3,1) {2.4 + i % 3 * .06:.2f}s both"/>')
    g += f'<g transform="translate(222 114)">{sh}</g>'
    g += "</g>"
    g += f'<g style="animation:end .8s ease-out 4.4s both"><g style="animation:zap 2.4s linear infinite">{bolt(276, 76, 258, 112, GR, 2, 61, 4, 5, 0)}</g></g>'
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


def build():
    v = "nc"
    css = [
        frame_css(f"{v}-glitch", frame_art(), "-26 -26 152 152", "#ff2bd6aa"),
        pframe_css(),
        pfx_css(f"{v}-surtension", scene_art()),
        banner_css(f"{v}-ruelle", banner_art()),
        f'.nf-{v}-acide{{color:#b8ff5a;text-shadow:-1.5px 0 #ff2bd6cc,1.5px 0 #2bf3ffaa,0 0 6px #39ff6a,0 0 16px #39ff6a88;animation:nc-acide 3.6s steps(1) infinite}}'
        f'@keyframes nc-acide{{0%,90%,94%,100%{{opacity:1}}92%{{opacity:.55}}}}@media (prefers-reduced-motion:reduce){{.nf-{v}-acide{{animation:none}}}}',
    ]
    return {
        "css": "\n".join(css),
        "curs": {f"{v}-eclair": [CURSOR, 3, 2]},
        "trails": {f"{v}-pixels": {"sprites": [px_sprite([(4, 8, 12, 4)], GR), px_sprite([(6, 6, 6, 6)], MG), px_sprite([(2, 9, 16, 2), (8, 5, 4, 3)], CY),
                                               px_sprite([(7, 7, 5, 5)], "#fff"), px_sprite([(3, 6, 6, 3), (10, 11, 7, 3)], GR)],
                                   "size": [5, 10], "vx": [-.6, .6], "vy": [-.3, .3], "life": [260, 560], "shrink": 0, "alpha": .95}},
        "labels": {"frame": [[f"{v}-glitch", "Cœur glitché"]], "pframe": [[f"{v}-graffiti", "Mur de graffitis"]],
                   "effect": [[f"{v}-surtension", "Surtension"]], "banner": [[f"{v}-ruelle", "Ruelle néon"]],
                   "name": [[f"{v}-acide", "Vert acide"]], "cur": [[f"{v}-eclair", "Éclair néon"]], "trail": [[f"{v}-pixels", "Pixels glitch"]]},
        "packs": {"neon-chaos": ["Chaos néon", "Graffitis qui coulent, glitch, cœurs brisés et éclairs vert et magenta."]},
        "hero": {"neon": [f"bn-{v}-ruelle", "Nouveau"]},
        "en": {"Chaos néon": "Neon Chaos", "Cœur glitché": "Glitched heart", "Mur de graffitis": "Graffiti wall", "Surtension": "Overload",
               "Ruelle néon": "Neon alley", "Vert acide": "Acid green", "Éclair néon": "Neon bolt", "Pixels glitch": "Glitch pixels", "Nouveau": "New",
               "Graffitis qui coulent, glitch, cœurs brisés et éclairs vert et magenta.": "Dripping graffiti, glitches, broken hearts and green and magenta lightning."},
    }


if __name__ == "__main__":
    write("neon-chaos", "pack_neon_chaos.py", build())
