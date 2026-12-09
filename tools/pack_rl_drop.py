"""Pack « RL DROP » v5 : caisses de drop, ballon doré et arène de foot-voiture la nuit (créations originales : aucun logo,
nom, voiture, arène ni caisse d'un jeu existant). Rendus 3D Blender (tools/blender/rl_crates.py → rl_strips.py → packs/rl-drop/*.webp,
images fixes de quelques Ko) + dessins SVG. Animations en transform / opacity seulement, la plupart sur les pseudo-éléments
eux-mêmes (le navigateur les déplace sans redessiner) : plus aucune bande d'images en background-position (ramait sur téléphone).

- Turbo Import (frame:rl-import) : deux tuyères chromées sur le flanc gauche, jets de boost à diamants de choc qui vibrent.
- Ballon Exotique (frame:rl-exotique) : ballon doré 3D qui tourne en haut à droite au bout d'une traînée de lumière.
- Explosion Marché noir (frame:rl-marche-noir) : gerbe d'éclats d'obsidienne au-dessus de l'avatar, onde de choc magenta.
- Pile de drops (pframe:rl-drop) : les trois caisses 3D en amas sur le haut, l'Exotique entrouverte, sangle et fissure d'énergie.
- Ouverture de caisse (effect:rl-ouverture) : chute, impact, la caisse tremble, le couvercle saute, le ballon doré monte.
- Arène de nuit (pcard:rl-arene) : arène 3D fermée (dôme à alvéoles, but néon, ballon géant), fibre de carbone, caisse Marché noir.
- Caisse (cur:rl-caisse), Étincelles de boost (trail:rl-etincelles), Or exotique (name:rl-exotique).
Écrit packs/rl-drop.js. Lancer : .venv/Scripts/python.exe tools/pack_rl_drop.py
"""
import base64
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_b import blur, crm, f, lg, mix, path, poly, rg, spark, sprite, style, svg, write  # noqa: E402
from v3kit_b import banner_css, name_css  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RED, GOLD, MAG = "#ff3346", "#ffc23a", "#ff2bd0"
IMG = "/packs/rl-drop/"
STOP = ("@media (prefers-reduced-motion:reduce){{{0}{{animation:none!important}}}}"
        "html[data-motion=off] {0}{{animation:none!important}}")


def arcp(cx, cy, r, a0, a1):
    x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
    x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
    return f"M{f(x0)} {f(y0)}A{r} {r} 0 {1 if a1 - a0 > 180 else 0} 1 {f(x1)} {f(y1)}"


def pol(a, r, cx=50, cy=50):
    return cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))


def b64(name):
    return "data:image/webp;base64," + base64.b64encode(open(os.path.join(ROOT, "packs", "rl-drop", name), "rb").read()).decode()



# ── Décorations d'avatar (avatar = cercle centre 50,50 rayon 50 ; viewBox -20 -20 140 140) ─────────────────
# Chaque décoration = un SVG fixe sur ::before et UNE pièce animée sur ::after (transform/opacity du pseudo-élément :
# le navigateur la déplace sans redessiner le SVG, important quand une liste affiche beaucoup d'avatars).
def av_css(v, before, after, b_box="inset:-20%", a_box="inset:-20%", a_anim="", glow="#0000", b_vb="-20 -20 140 140", a_vb="-20 -20 140 140",
           b_anim="", b_bg=None):
    sel_a, sel_b = f".av.fr-{v}::after", f".av.fr-{v}::before"
    bb = b_bg or f"{svg(before, b_vb)} center/100% 100% no-repeat"
    css = (f'{sel_b}{{{b_box};border-radius:0;border:0;background:{bb};-webkit-mask:none;mask:none;box-shadow:none;'
           f'animation:{b_anim or "none"};filter:drop-shadow(0 1px 1.5px #000b) drop-shadow(0 0 3px {glow})}}'
           f'{sel_a}{{content:"";{a_box};background:{svg(after, a_vb)} center/100% 100% no-repeat;animation:{a_anim}}}')
    return css + STOP.format(sel_a) + (STOP.format(sel_b) if b_anim else "")


def nozzle(x, y, rot, s, p):
    """Tuyère chromée vue de côté, sortie vers -x (teinte de chauffe or → bleu près de la sortie)."""
    g = f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) scale({s})">'
    g += path("M1.5 -4.6H-1V4.6H1.5Z", "#2a2d34", "#0b0c10", .5)   # collier
    g += path("M-1 -3.8L-7 -4.4Q-10.2 -5.6 -11.6 -6.4L-11.6 6.4Q-10.2 5.6 -7 4.4L-1 3.8Z", f"url(#{p}nz)", "#120d10", .6)
    g += path("M-1 -3.8L-7 -4.4Q-10.2 -5.6 -11.6 -6.4L-11.6 6.4Q-10.2 5.6 -7 4.4L-1 3.8Z", f"url(#{p}ht)")
    g += path("M-1.6 -2.6L-10.6 -4.6", stroke="#ffffff", w=.7, extra='opacity=".75"')
    g += path("M-4 -4.1V4.1M-7.4 -4.7V4.7", stroke="#0b0c10", w=.45, extra='opacity=".5"')
    g += '<ellipse cx="-11.6" cy="0" rx="1.5" ry="6.2" fill="#2b0a08" stroke="#5a1a14" stroke-width=".4"/>'
    g += f'<ellipse cx="-11.4" cy="0" rx="1" ry="4.6" fill="url(#{p}core)"/>'
    g += '<circle cx=".2" cy="-2.9" r=".55" fill="#d9dee8"/><circle cx=".2" cy="2.9" r=".55" fill="#d9dee8"/>'
    return g + "</g>"


NZ = ((152, 53, -14, 1.05), (182, 53, -8, .92))     # (angle sur le tour, rayon, rotation, échelle) des deux tuyères


def frame_import():
    p = "fi"
    d = ("<defs>" + lg(p + "nz", [(0, "#f4f6fa"), (.28, "#9aa2b2"), (.55, "#4a505c"), (.8, "#262a32"), (1, "#5a606c")])
         + lg(p + "ht", [(0, ("#ffb347", 0)), (.45, ("#ffb347", .0)), (.7, ("#c77dff", .35)), (1, ("#4d7cff", .55))], 1, 0, 0, 0)
         + rg(p + "core", [(0, "#ffffff", 1), (.5, "#ffd27a", 1), (1, "#ff5a2a", 1)])
         + lg(p + "br", [(0, "#ff4a55"), (.4, "#c3131f"), (1, "#5c0610")])
         + rg(p + "heat", [(0, "#ff5a2a", .55), (.6, "#ff3346", .18), (1, "#ff3346", 0)])
         + lg(p + "sl", [(0, ("#ffd0d4", 0)), (1, ("#ffd0d4", .85))], 0, 0, 1, 0)
         + '<pattern id="fihz" width="3" height="3" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="3" height="3" fill="#1a1612"/><rect width="1.5" height="3" fill="#f2b21b"/></pattern>'
         + blur(p + "b2", 2.4) + "</defs>")
    g = '<ellipse cx="-6" cy="66" rx="16" ry="20" fill="url(#fiheat)"/>'
    # support : plaque cintrée qui épouse le bord, peinte en rouge, liseré de danger, boulons
    outer = [pol(a, 55.5) for a in range(136, 200, 4)]
    inner = [pol(a, 49.2) for a in range(198, 134, -4)]
    g += path(poly(outer + inner), f"url(#{p}br)", "#3a0409", .7)
    hz_o = [pol(a, 55.5) for a in range(138, 158, 4)]
    hz_i = [pol(a, 53) for a in range(154, 136, -4)]
    g += path(poly(hz_o + hz_i), "url(#fihz)", extra='opacity=".95"')
    g += path(arcp(50, 50, 54.6, 160, 197), stroke="#ff8a92", w=.6, extra='opacity=".8"')
    for a in (142, 168, 192):
        x, y = pol(a, 51.6)
        g += f'<circle cx="{f(x)}" cy="{f(y)}" r="1.1" fill="#d9dee8" stroke="#3a0409" stroke-width=".35"/>'
    for a, r, rot, s in NZ:
        x, y = pol(a, r)
        g += nozzle(x, y, rot, s, p)
    # traits de vitesse en haut à gauche (vitesse supersonique)
    for y, x0, L, o in ((6, -14, 26, .7), (14, -18, 22, .5), (22, -16, 15, .35), (-2, -6, 18, .45)):
        g += path(f"M{x0} {y}h{L}", stroke=f"url(#{p}sl)", w=1.1, extra=f'opacity="{o}"')
    return d + g


def flames_import():
    p = "fj"
    d = ("<defs>" + lg(p + "o", [(0, ("#fff6d8", 1)), (.14, ("#ffbf47", .95)), (.45, ("#ff3b3b", .75)), (1, ("#c3001a", 0))], 0, 0, 1, 0)
         + lg(p + "i", [(0, ("#ffffff", 1)), (.4, ("#fff0b0", .9)), (1, ("#ffd27a", 0))], 0, 0, 1, 0)
         + blur(p + "b", 2) + "</defs>")
    g = ""
    for a, r, rot, s in NZ:
        x, y = pol(a, r)
        L = 34 * s
        ex = -11.6 * s
        fl = f'<g transform="translate({f(x)} {f(y)}) rotate({f(rot)}) translate({f(ex)} 0) scale(-1 1)">'
        fl += f'<path d="M0 -7C9 -9 {f(L * .7)} -6 {f(L * 1.05)} 0C{f(L * .7)} 6 9 9 0 7Z" fill="#ff2a3a" opacity=".5" filter="url(#{p}b)"/>'
        fl += (f'<path d="M0 -6C5 -6.6 {f(L * .3)} -4.4 {f(L * .5)} -3.4C{f(L * .62)} -2.9 {f(L * .7)} -1.6 {f(L * .78)} -2.2C{f(L * .86)} -1.2 {f(L * .93)} -.6 {f(L)} 0'
               f'C{f(L * .9)} .9 {f(L * .82)} 1.6 {f(L * .72)} 1.8C{f(L * .64)} 2.8 {f(L * .5)} 3.6 {f(L * .38)} 4C{f(L * .25)} 5 6 6.6 0 6Z" fill="url(#{p}o)"/>')
        fl += f'<path d="M0 -3.4C5 -3.6 {f(L * .3)} -2 {f(L * .58)} 0C{f(L * .3)} 2 5 3.6 0 3.4Z" fill="url(#{p}i)"/>'
        for i, (cx, k) in enumerate(((4.6, 2.6), (9.4, 2.1), (14, 1.6), (18.4, 1.1))):
            cx *= s
            fl += f'<path d="M{f(cx - k * 1.3)} 0L{f(cx)} {f(-k)}L{f(cx + k * 1.3)} 0L{f(cx)} {f(k)}Z" fill="#fffbe8" opacity="{f(.9 - i * .17)}"/>'
        g += fl + "</g>"
    for x, y, r in ((-30, 70, .9), (-36, 60, .6), (-24, 82, .7), (-40, 74, .5)):
        g += f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffd27a"/>'
    return d + g


def frame_exotique():
    """Overlay au-dessus du ballon (qui tourne sur ::before) : traînée de lumière dorée, poussière d'or, reflet fixe du ballon."""
    p = "fe"
    bx, by, br = 86, 6, 22
    d = ("<defs>" + lg(p + "tr", [(0, ("#ffc23a", 0)), (.55, ("#ffc23a", .55)), (1, ("#fff3c4", 1))], 0, 0, 1, 0)
         + rg(p + "gl", [(0, "#ffffff", .85), (1, "#ffffff", 0)])
         + rg(p + "hal", [(0, "#ffd36e", 0), (.62, "#ffd36e", 0), (.8, "#ffd36e", .35), (1, "#ffd36e", 0)])
         + blur(p + "b1", 1.1) + "</defs>")
    g = f'<circle cx="{bx}" cy="{by}" r="{br + 7}" fill="url(#{p}hal)"/>'
    # traînée : croissant effilé le long du bord, de la gauche jusqu'au ballon
    o = [pol(a, 59 + (a - 196) * .05) for a in range(196, 302, 3)]
    i_ = [pol(a, 59 - (a - 196) * .075) for a in range(299, 193, -3)]
    g += path(poly(o + i_), f"url(#{p}tr)", extra='transform="rotate(0)"')
    g += path(arcp(50, 50, 57.6, 232, 298), stroke="#fff8e0", w=.8, extra='opacity=".85"')
    g += path(arcp(50, 50, 63, 250, 296), stroke="#ffd36e", w=.5, extra='opacity=".6" stroke-dasharray="6 3 2 3"')
    R = random.Random(5)
    for k in range(14):
        a = 200 + k * 7 + R.uniform(-2, 2)
        r = 59 + R.uniform(-6, 7)
        x, y = pol(a, r)
        s = .35 + k * .05
        g += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(s)}" fill="{"#fff3c4" if k % 3 else "#ffc23a"}" opacity="{f(.35 + k * .045)}"/>'
    g += spark(63, -12, 3.6, "#fff6d6") + spark(108, 28, 2.6, "#ffe08a") + spark(30, -2, 2.2, "#ffe08a")
    # reflet fixe (le ballon tourne dessous : il a l'air de rouler)
    g += f'<ellipse cx="{bx - 8}" cy="{by - 9}" rx="7.5" ry="4" fill="url(#{p}gl)" transform="rotate(-35 {bx - 8} {by - 9})" opacity=".75"/>'
    g += path(arcp(bx, by, br - 1.2, 20, 110), stroke="#fff3c4", w=1, extra=f'opacity=".7" filter="url(#{p}b1)"')
    return d + g


MC = (50, 3)          # centre de l'explosion (juste sur le haut de l'avatar)


def frame_marche_noir():
    """Explosion de but derrière le haut de l'avatar : noyau d'énergie magenta, éclats d'obsidienne taillés projetés en
    éventail (traînées de vitesse), anneau de fumée sombre, fragments hexagonaux du ballon."""
    p = "fm"
    cx, cy = MC
    d = ("<defs>" + lg(p + "l", [(0, "#ffb3f4"), (.35, "#e03cbf"), (1, "#5a0c4c")], 0, 0, 1, 1)
         + lg(p + "k", [(0, "#3a0d33"), (1, "#0a0309")], 0, 0, 1, 1)
         + rg(p + "core", [(0, "#ffffff", 1), (.15, "#ffd6f6", .95), (.4, "#ff4fe0", .55), (1, "#ff2bd0", 0)])
         + rg(p + "smk", [(0, "#000000", 0), (.55, "#1a0a1e", 0), (.75, "#1a0a1e", .75), (1, "#000000", 0)])
         + lg(p + "st", [(0, ("#ff6ae0", 0)), (1, ("#ffd6f6", .9))], 0, 0, 1, 0)
         + blur(p + "b1", 1) + "</defs>")
    g = f'<ellipse cx="{cx}" cy="{cy - 8}" rx="60" ry="20" fill="url(#{p}smk)" opacity=".7"/>'
    g += f'<ellipse cx="{cx}" cy="{cy - 3}" rx="34" ry="16" fill="url(#{p}core)"/>'
    # éclats : (angle depuis le centre, distance de départ, longueur, largeur, rotation propre)
    shards = ((184, 34, 17, 8.4, 14), (203, 24, 20, 10, -8), (223, 12, 19, 10.6, 18), (246, 9, 17, 9.6, -12), (269, 8, 15, 10, 6),
              (293, 9, 18, 9.8, -16), (316, 13, 20, 10.6, 10), (337, 24, 19, 10, -6), (356, 35, 16, 8, 12))
    for a, r0, L, w, tw in shards:
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        bx_, by_ = cx + ca * r0, cy + sa * r0 * .7
        tx, ty = bx_ + ca * L, by_ + sa * L * .85
        # traînée de vitesse derrière l'éclat
        g += path(f"M{f(cx + ca * (r0 * .45))} {f(cy + sa * r0 * .28)}L{f(bx_)} {f(by_)}", stroke=f"url(#{p}st)", w=1, extra='opacity=".75"')
        ang = math.degrees(math.atan2(ty - by_, tx - bx_)) + tw
        ln = math.hypot(tx - bx_, ty - by_)
        sh = (f'<g transform="translate({f(bx_)} {f(by_)}) rotate({f(ang)})">'
              + path(f"M{f(-ln * .1)} 0L{f(ln * .38)} {f(-w * .55)}L{f(ln)} 0Z", f"url(#{p}l)")
              + path(f"M{f(-ln * .1)} 0L{f(ln * .38)} {f(w * .45)}L{f(ln)} 0Z", f"url(#{p}k)")
              + path(f"M{f(ln * .38)} {f(-w * .55)}L{f(ln * .55)} {f(-w * .1)}L{f(ln)} 0Z", "#ff8af0", extra='opacity=".55"')
              + path(f"M{f(-ln * .1)} 0L{f(ln * .38)} {f(-w * .55)}L{f(ln)} 0L{f(ln * .38)} {f(w * .45)}Z", "none", "#ff2bd0", .7)
              + path(f"M{f(-ln * .1)} 0L{f(ln * .38)} {f(-w * .55)}L{f(ln)} 0", stroke="#fff0fb", w=.45) + "</g>")
        g += sh
    for x, y, s, r in ((12, -14, 2.2, -30), (90, -16, 2.6, 40), (-6, 14, 1.8, -70), (108, 16, 2, 70), (36, -17, 1.6, 10), (68, -18, 1.8, -20)):
        g += (f'<g transform="translate({x} {y}) rotate({r})">' + path(f"M0 {-s * 2}L{s * .75} 0L0 {s * 1.6}Z", "#ff8af0")
              + path(f"M0 {-s * 2}L{-s * .75} 0L0 {s * 1.6}Z", "#1a0614") + path(f"M0 {-s * 2}L{s * .75} 0L0 {s * 1.6}L{-s * .75} 0Z", "none", "#ff2bd0", .4) + "</g>")
    for x, y, s, r in ((24, -6, 2.8, 10), (80, -8, 2.4, 25)):
        h = poly([(x + s * math.cos(math.radians(k + r)), y + s * math.sin(math.radians(k + r))) for k in range(30, 390, 60)])
        g += path(h, "#1a0716", "#ff6ae0", .7) + path(h, "none", "#ffe0f8", .25, 'transform="translate(.4 .4)"')
    g += spark(cx, cy - 1, 9, "#ffffff") + spark(cx, cy - 1, 4, "#ffffff", f'transform="rotate(45 {cx} {cy - 1})"')
    return d + g


def shock_marche_noir():
    p = "fs"
    cx, cy = MC
    d = "<defs>" + lg(p + "r", [(0, ("#ffd6f6", 1)), (.5, ("#ff6ae0", .8)), (1, ("#ff2bd0", .1))]) + "</defs>"
    return d + (f'<ellipse cx="{cx}" cy="{cy}" rx="44" ry="20" fill="none" stroke="url(#{p}r)" stroke-width="2.2"/>'
                f'<ellipse cx="{cx}" cy="{cy}" rx="40" ry="17.6" fill="none" stroke="#fff" stroke-width=".5" opacity=".6"/>')


AKF = ("@keyframes rlflame{0%{transform:scaleX(1);opacity:.9}30%{transform:scaleX(.84);opacity:1}55%{transform:scaleX(1.07)}80%{transform:scaleX(.9);opacity:.85}100%{transform:scaleX(1);opacity:.9}}"
       "@keyframes rlroll{to{transform:rotate(360deg)}}"
       "@keyframes rlshock{0%{transform:scale(.3);opacity:0}10%{opacity:1}100%{transform:scale(1.35);opacity:0}}"
       "@keyframes rlbeam{from{opacity:.45}to{opacity:1}}@keyframes rlhov{from{transform:translateY(0)}to{transform:translateY(-6px)}}")


def frames_css():
    return [
        av_css("rl-import", frame_import(), flames_import(), a_box="left:-44%;right:auto;top:36%;bottom:auto;width:48%;height:56%",
               a_vb="-44 36 48 56", a_anim="rlflame .42s linear infinite;transform-origin:77% 50%", glow="#ff334666"),
        av_css("rl-exotique", None, frame_exotique(), b_box="inset:auto;left:64%;top:-16%;width:44%;height:44%",
               b_bg=f"url({IMG}ballon.webp) center/100% 100% no-repeat", b_anim="rlroll 7s linear infinite", a_anim="none", glow="#ffc23a77"),
        av_css("rl-marche-noir", frame_marche_noir(), shock_marche_noir(), a_anim="rlshock 2.6s cubic-bezier(.2,.7,.3,1) infinite;transform-origin:50% 16.4%", glow="#ff2bd066"),
    ]


# ── Bandeau : arène nocturne ─────────────────────────────────────────────────
BKF = ("@keyframes beam{0%,100%{opacity:.5}50%{opacity:.85}}@keyframes ballb{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}"
       "@keyframes glint{0%,100%{opacity:.25}50%{opacity:.9}}@keyframes boost{0%{transform:translateX(0);opacity:0}20%{opacity:1}100%{transform:translateX(-60px);opacity:0}}")


def ball(cx, cy, r, p):
    """Ballon géant à panneaux hexagonaux (générique)."""
    g = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}ball)" stroke="#0a1220" stroke-width="2"/>'
    g += f'<clipPath id="{p}bc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath><g clip-path="url(#{p}bc)">'
    hr = r * .34
    for q in range(-3, 4):
        for rr in range(-3, 4):
            hx = cx + hr * 1.73 * (q + rr / 2) - r * .12
            hy = cy + hr * 1.5 * rr - r * .1
            dd = math.hypot(hx - cx, hy - cy) / r
            if dd > 1.15:
                continue
            k = max(.25, 1 - dd * dd * .7)
            pts = [(hx + hr * k * math.cos(math.radians(a)) * .92, hy + hr * k * math.sin(math.radians(a)) * .92) for a in range(30, 390, 60)]
            on = (q + rr * 2) % 3 == 0
            g += path(poly(pts), "#16243a" if on else "none", "#5ef0ff" if on else "#0a1220", 1.6 if on else 1.2, 'opacity=".9"')
    g += "</g>"
    g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{p}bsh)"/>'
    g += path(arcp(cx, cy, r - 2, 200, 290), stroke="#fff", w=3, extra='opacity=".55"')
    g += path(arcp(cx, cy, r - 1, 20, 110), stroke="#ff4fd8", w=2.4, extra='opacity=".8"')
    return g


def banner():
    p = "bn"
    d = ("<defs>" + lg(p + "sky", [(0, "#05030f"), (.5, "#1a0b3a"), (.8, "#3a0f55"), (1, "#5a1a6a")])
         + lg(p + "turf", [(0, "#0e3a4a"), (1, "#03121a")])
         + lg(p + "cone", [(0, ("#ffffff", .55)), (1, ("#b8e9ff", 0))])
         + rg(p + "ball", [(0, "#f4f8ff", 1), (.6, "#bcc8dc", 1), (1, "#5b6880", 1)], .38, .32, .75)
         + rg(p + "bsh", [(0, "#000", 0), (.7, "#000", 0), (1, "#05030f", .55)], .4, .35, .7)
         + rg(p + "hz", [(0, "#ff4fd8", .55), (1, "#ff4fd8", 0)])
         + blur(p + "b4", 4) + blur(p + "b1", 1.2) + "</defs>" + style(BKF))
    g = f'<rect width="800" height="240" fill="url(#{p}sky)"/>'
    g += "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity="{o}"/>' for x, y, r, o in ((60, 20, 1, .6), (180, 36, .8, .5), (300, 14, 1.1, .7), (520, 24, .9, .6), (640, 40, 1, .5), (750, 16, 1.2, .7), (420, 10, .7, .5)))
    # tribunes lointaines (arc) avec foule de points lumineux
    g += path("M-20 150Q400 40 820 150V170H-20Z", "#120a26", "#3b2a6a", 1.4)
    g += path("M-20 168Q400 76 820 168V182H-20Z", "#0c071c", "#5a2f8a", 1)
    import random
    R = random.Random(3)
    dots = ""
    for i in range(110):
        x = R.uniform(0, 800)
        t = (x - 400) / 420
        y = 150 - 110 * (1 - t * t) + R.uniform(8, 26)
        dots += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(R.uniform(.7, 1.5))}" fill="{R.choice(("#ff4fd8", "#5ef0ff", "#ffd36e", "#ffffff"))}" opacity="{f(R.uniform(.3, .8))}"/>'
    g += dots
    # pylônes et projecteurs
    for x, h, side in ((70, 150, 1), (250, 118, 1), (550, 118, -1), (730, 150, -1)):
        top = 170 - h
        g += f'<g style="animation:beam {3 + (x % 3)}s ease-in-out {-(x % 5)}s infinite">' + path(poly([(x - 10, top), (x + 10, top), (x + side * 240 + 60, 240), (x + side * 240 - 60, 240)]), f"url(#{p}cone)", extra=f'filter="url(#{p}b4)" opacity=".5"') + "</g>"
        g += path(f"M{x - 2} {top + 8}L{x - 5} 172H{x + 5}L{x + 2} {top + 8}Z", "#1a1430", "#4a3a7a", .8)
        g += path(f"M{x - 13} {top - 4}H{x + 13}V{top + 8}H{x - 13}Z", "#2a2440", "#7a6aa8", .8)
        g += "".join(f'<circle cx="{x + dx}" cy="{top + 2}" r="2.4" fill="#fffbe8"/>' for dx in (-8, 0, 8))
        g += f'<ellipse cx="{x}" cy="{top + 2}" rx="20" ry="10" fill="#fff" opacity=".35" filter="url(#{p}b4)"/>'
    # terrain en perspective
    g += path("M-40 240L120 172H680L840 240Z", f"url(#{p}turf)")
    g += path("M120 172H680", stroke="#5ef0ff", w=1.6, extra='opacity=".8"')
    g += path("M400 172V240", stroke="#5ef0ff", w=1.2, extra='opacity=".5"')
    g += f'<ellipse cx="400" cy="206" rx="120" ry="22" fill="none" stroke="#5ef0ff" stroke-width="1.4" opacity=".5"/>'
    g += path("M40 210L130 172", stroke="#ff4fd8", w=1.2, extra='opacity=".6"') + path("M760 210L670 172", stroke="#ffb02e", w=1.2, extra='opacity=".6"')
    # buts néon
    g += path("M122 150L150 146V172L122 178Z", "#ff4fd822", "#ff4fd8", 2) + path("M678 150L650 146V172L678 178Z", "#ffb02e22", "#ffb02e", 2)
    g += f'<ellipse cx="400" cy="200" rx="160" ry="30" fill="url(#{p}hz)"/>'
    # ballon géant au centre
    g += f'<ellipse cx="400" cy="214" rx="64" ry="10" fill="#000" opacity=".6" filter="url(#{p}b4)"/>'
    g += f'<g style="animation:ballb 3.6s ease-in-out infinite">{ball(400, 128, 70, p)}</g>'
    # traînées de boost (sans véhicule)
    for y, col, dl in ((196, "#ff4fd8", 0), (186, "#5ef0ff", 1.3), (222, "#ffb02e", 2.1)):
        x0 = 560 if y != 186 else 200
        g += f'<g style="animation:boost 2.6s ease-out {-dl}s infinite">' + path(f"M{x0} {y}h70", stroke=col, w=2.4, extra='opacity=".8"') + path(f"M{x0 + 30} {y}h40", stroke="#fff", w=1) + "</g>"
    for i, (x, y) in enumerate(((330, 60), (480, 76), (300, 120), (520, 40))):
        g += spark(x, y, 4, "#fff", f'style="animation:glint {2 + i * .5}s ease-in-out {-i * .7}s infinite"')
    return d + g



# ── Cadre de profil : la pile des trois caisses 3D sur le haut, l'Exotique entrouverte ───────────────────────
VIT = (640, 183)          # taille de vitrine.webp (rl_strips.py) ; la lumière part de l'ouverture de l'Exotique
VIT_O = (318, 62)


def vit_rays():
    p = "vr"
    ox, oy = VIT_O
    d = ("<defs>" + lg(p + "r", [(0, ("#fff4cf", .9)), (.35, ("#ffc23a", .4)), (1, ("#ffc23a", 0))], 0, 1, 0, 0)
         + rg(p + "h", [(0, "#ffd36e", .7), (.5, "#ffb000", .22), (1, "#ffb000", 0)]) + blur(p + "b", 3) + "</defs>"
         + style("@keyframes br{0%,100%{opacity:.7}50%{opacity:1}}"))
    g = f'<ellipse cx="{ox}" cy="{oy + 6}" rx="150" ry="44" fill="url(#{p}h)"/>'
    rays = ""
    for i, (a, w, L) in enumerate(((-162, 7, 150), (-146, 12, 190), (-128, 6, 160), (-112, 16, 210), (-96, 9, 200),
                                   (-80, 18, 220), (-64, 7, 170), (-48, 13, 200), (-32, 6, 150), (-18, 10, 170))):
        rays += f'<path d="M{ox - 3} {oy}L{ox - w} {oy - L}L{ox + w} {oy - L}L{ox + 3} {oy}Z" fill="url(#{p}r)" transform="rotate({a + 90} {ox} {oy})"/>'
    g += f'<g filter="url(#{p}b)" style="animation:br 4s ease-in-out infinite">{rays}</g>'
    return d + g


def strap():
    """Sangle à cliquet rouge qui pend de la caisse Import, coutures, boucle d'acier et crochet."""
    p = "st"
    d = ("<defs>" + lg(p + "s", [(0, "#7a0c14"), (.45, "#d11f2c"), (1, "#5a0610")], 0, 0, 1, 0)
         + lg(p + "m", [(0, "#eef1f6"), (.5, "#7d8594"), (1, "#2c3038")], 0, 0, 1, 0) + "</defs>")
    sp = crm([(11, 0), (12, 30), (9.5, 58), (11, 84), (10, 100)], closed=False)
    g = path(sp, stroke="#2a0306", w=7.4) + path(sp, stroke=f"url(#{p}s)", w=6) + path(sp, stroke="#ff9aa2", w=.5, extra='opacity=".7" stroke-dasharray="2 1.6" transform="translate(-2 0)"')
    g += path(sp, stroke="#ff9aa2", w=.5, extra='opacity=".5" stroke-dasharray="2 1.6" transform="translate(2 0)"')
    g += path("M5.4 38H16.4V50H5.4Z", f"url(#{p}m)", "#15171c", .6) + path("M7 41H14.8M7 44H14.8M7 47H14.8", stroke="#2a2d34", w=.7)
    g += path("M10 100V108", stroke="#5b6372", w=1.6) + path("M10 108C3 108 3 120 10 121C16 121 17 114 13 112", stroke=f"url(#{p}m)", w=2.4)
    g += path("M10 108C3 108 3 120 10 121", stroke="#fff", w=.5, extra='opacity=".6"')
    return d + g, "0 0 22 126"


def crack():
    """Fissure d'énergie magenta qui descend de la caisse Marché noir, avec deux éclats qui flottent."""
    p = "ck"
    d = ("<defs>" + lg(p + "g", [(0, ("#ff6ae0", 1)), (.6, ("#ff2bd0", .6)), (1, ("#ff2bd0", 0))], 0, 0, 0, 1, "userSpaceOnUse").replace('y2="1"', 'y2="120"')
         + blur(p + "b", 1.2) + "</defs>" + style("@keyframes fk{0%,100%{opacity:.55}8%{opacity:1}12%{opacity:.6}60%{opacity:.9}}"))
    main = "M12 0L13.6 12L10.4 20L12.8 34L9.6 44L11.8 60L10 74L11 92L10.4 118"
    br = "M10.4 20L5 27L6.4 33M9.6 44L15 50M10 74L6 80"
    g = f'<g style="animation:fk 3.4s linear infinite">' + path(main, stroke="url(#ckg)", w=2.6, extra=f'filter="url(#{p}b)"') + path(br, stroke="url(#ckg)", w=1.6, extra=f'filter="url(#{p}b)"') + "</g>"
    g += path(main, stroke="#ffe6fa", w=.6, extra='opacity=".9"') + path(br, stroke="#ffe6fa", w=.4, extra='opacity=".7"')
    for x, y, s, r in ((4, 56, 2.4, -20), (17, 86, 1.8, 30)):
        g += f'<g transform="translate({x} {y}) rotate({r})">' + path(f"M0 {-s * 2}L{s * .7} 0L0 {s * 1.6}L{-s * .7} 0Z", "#14050f", "#ff6ae0", .45) + "</g>"
    return d + g, "0 0 22 120"


def corner():
    """Accent bas droite : pastille de boost dorée posée au sol, deux éclats d'or."""
    p = "co"
    d = ("<defs>" + rg(p + "g", [(0, "#ffd36e", .8), (.5, "#ffb000", .3), (1, "#ffb000", 0)])
         + lg(p + "r", [(0, "#5a606c"), (.5, "#1c1f26"), (1, "#3a3f4a")]) + blur(p + "b", 1) + "</defs>"
         + style("@keyframes pp{0%,100%{opacity:.55}50%{opacity:1}}"))
    g = f'<ellipse cx="50" cy="44" rx="34" ry="12" fill="url(#{p}g)"/>'
    g += f'<ellipse cx="50" cy="44" rx="20" ry="6.4" fill="url(#{p}r)" stroke="#07080a" stroke-width=".6"/>'
    g += f'<g style="animation:pp 2.6s ease-in-out infinite"><ellipse cx="50" cy="43.4" rx="14" ry="4.2" fill="#ffb000" filter="url(#{p}b)"/><ellipse cx="50" cy="43.4" rx="10" ry="2.8" fill="#fff1c0"/></g>'
    for x, y, s, r in ((30, 30, 4.4, -18), (68, 26, 3.2, 24), (60, 12, 2.2, -40)):
        g += (f'<g transform="translate({x} {y}) rotate({r})">' + path(f"M0 {-s}L{s * .45} 0L0 {s * .9}Z", "#fff1c0") + path(f"M0 {-s}L{-s * .45} 0L0 {s * .9}Z", "#c98a14")
              + path(f"M0 {-s}L{s * .45} 0L0 {s * .9}L{-s * .45} 0Z", "none", "#5a3a06", .3) + "</g>")
    g += spark(78, 34, 3, "#fff6d6")
    return d + g, "0 0 96 60"


def pframe_css():
    (ls, lvb), (rs, rvb), (bs, bvb) = strap(), crack(), corner()
    sz = "min(100%,420px) auto"
    return ('.pfr.pf-rl-drop{box-shadow:inset 0 0 0 1px #ffffff12;background:none;border:0}'
            f'.pfr.pf-rl-drop::before{{inset:0 -4px auto -4px;height:124px;border-radius:0;z-index:2;filter:drop-shadow(0 4px 4px #000b);'
            f'background:url({IMG}vitrine.webp) center top/{sz} no-repeat,{svg(vit_rays(), "0 0 640 183")} center top/{sz} no-repeat}}'
            f'.pfr.pf-rl-drop::after{{inset:0;border-radius:inherit;border:0;filter:drop-shadow(0 2px 2px #0009);'
            f'background:{svg(ls, lvb)} left 4px top 60px/22px 126px no-repeat,{svg(rs, rvb)} right 0 top 64px/22px 120px no-repeat,'
            f'{svg(bs, bvb)} right -4px bottom -4px/96px 60px no-repeat}}')


# ── Carte de profil : arène 3D de nuit en haut, fibre de carbone en bas, caisse Marché noir posée à droite ───
AR = (860, 340)           # taille d'arene.webp ; projecteurs vers x 38 % et 61 %


def beams():
    p = "bm"
    w, h = AR
    d = ("<defs>" + lg(p + "c", [(0, ("#fff6dc", .55)), (.5, ("#cfe6ff", .14)), (1, ("#cfe6ff", 0))]) + rg(p + "m", [(0, "#c8d8ff", .16), (1, "#c8d8ff", 0)])
         + blur(p + "b", 6) + "</defs>")
    g = ""
    for x, tx in ((.395 * w, .30 * w), (.605 * w, .70 * w)):
        g += path(poly([(x - 16, 14), (x + 16, 14), (tx + 120, 270), (tx - 120, 270)]), f"url(#{p}c)", extra=f'filter="url(#{p}b)"')
    g += f'<ellipse cx="{w / 2}" cy="205" rx="{w * .46}" ry="34" fill="url(#{p}m)"/>'
    return d + g


def carbon_tile():
    """Fibre de carbone tissée (sergé 2×2), tuile de 12 px."""
    return ('<defs><linearGradient id="c1" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0c0d11"/><stop offset=".5" stop-color="#1a1c22"/><stop offset="1" stop-color="#0c0d11"/></linearGradient>'
            '<linearGradient id="c2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0a0b0e"/><stop offset=".5" stop-color="#15171c"/><stop offset="1" stop-color="#0a0b0e"/></linearGradient></defs>'
            '<rect width="12" height="12" fill="#0b0c0f"/><rect width="6" height="6" fill="url(#c1)"/><rect x="6" y="6" width="6" height="6" fill="url(#c1)"/>'
            '<rect x="6" width="6" height="6" fill="url(#c2)"/><rect y="6" width="6" height="6" fill="url(#c2)"/>')


def pad_glow():
    p = "pg"
    d = ("<defs>" + rg(p + "g", [(0, MAG, .6), (.5, MAG, .2), (1, MAG, 0)]) + lg(p + "r", [(0, "#4a505c"), (.5, "#16181e"), (1, "#30343e")]) + blur(p + "b", 1.2) + "</defs>")
    g = f'<ellipse cx="60" cy="24" rx="58" ry="15" fill="url(#{p}g)"/>'
    g += f'<ellipse cx="60" cy="24" rx="40" ry="9" fill="url(#{p}r)" stroke="#06070a" stroke-width=".8"/>'
    g += f'<ellipse cx="60" cy="23.4" rx="33" ry="6.6" fill="none" stroke="{MAG}" stroke-width="2" filter="url(#{p}b)"/><ellipse cx="60" cy="23.4" rx="33" ry="6.6" fill="none" stroke="#ffc6f2" stroke-width=".6"/>'
    g += '<path d="M14 30H40M80 30H106" stroke="#ff2bd0" stroke-width=".6" opacity=".5"/>'
    return d + g


def pcard_css():
    sz = "max(100%,380px) auto"
    sel_b, sel_a = ".pcd-rl-arene::before", ".pcd-rl-arene::after"
    return (f'.pcd-rl-arene{{background:url({IMG}arene.webp) center top/{sz} no-repeat,'
            f'{svg(pad_glow(), "0 0 120 40")} right 4px bottom 10px/120px 40px no-repeat,'
            f'linear-gradient(112deg,#0000 38%,#ffffff07 48%,#0000 58%),'
            f'linear-gradient(180deg,#0b0c1000 30%,#0b0c1066 70%,#07080bcc 100%),'
            f'{svg(carbon_tile(), "0 0 12 12")} 0 0/12px 12px repeat,#0b0c10}}'
            f'{sel_b}{{background:{svg(beams(), f"0 0 {AR[0]} {AR[1]}")} center top/{sz} no-repeat;animation:rlbeam 5s ease-in-out infinite alternate}}'
            f'{sel_a}{{inset:auto 18px 26px auto;width:88px;height:73px;background:url({IMG}caisse-noire.webp) center/100% 100% no-repeat;'
            f'filter:drop-shadow(0 6px 4px #000c);animation:rlhov 3.2s ease-in-out infinite alternate}}'
            + STOP.format(sel_b) + STOP.format(sel_a))


# ── Effet : la caisse Exotique tombe, s'écrase, tremble, le couvercle saute, le ballon doré monte ─────────────
EKF = ("@keyframes on{from,to{opacity:1}}"
       "@keyframes a{from{opacity:0}to{opacity:1}}@keyframes z{from{opacity:1}to{opacity:0}}"
       "@keyframes drop{from{transform:translateY(-240px)}to{transform:translateY(0)}}"
       "@keyframes squash{0%{transform:scale(1.06,.84)}45%{transform:scale(.97,1.05)}100%{transform:scale(1,1)}}"
       "@keyframes rumble{0%{transform:rotate(0)}10%{transform:rotate(-1.5deg)}20%{transform:rotate(1.5deg)}30%{transform:rotate(-2deg)}40%{transform:rotate(2deg)}"
       "50%{transform:rotate(-2.6deg)}60%{transform:rotate(2.6deg)}70%{transform:rotate(-3.4deg)}80%{transform:rotate(3.4deg)}90%{transform:rotate(-4deg)}100%{transform:rotate(0)}}"
       "@keyframes leak{0%{opacity:0}40%{opacity:.6}55%{opacity:.25}100%{opacity:1}}"
       "@keyframes ring{from{transform:scale(.2);opacity:1}to{transform:scale(2.3);opacity:0}}"
       "@keyframes puff{from{transform:translate(0,0) scale(.3);opacity:.85}to{transform:translate(var(--x),-8px) scale(1.7);opacity:0}}"
       "@keyframes spk{from{transform:translate(0,0);opacity:1}to{transform:translate(var(--x),var(--y));opacity:0}}"
       "@keyframes lid{from{transform:translate(0,0) rotate(0)}to{transform:translate(80px,-190px) rotate(48deg)}}"
       "@keyframes flash{0%{transform:scale(.2);opacity:0}20%{transform:scale(1.25);opacity:1}100%{transform:scale(.9);opacity:0}}"
       "@keyframes rays{from{transform:rotate(-14deg) scale(.25)}to{transform:rotate(12deg) scale(1)}}"
       "@keyframes rise{from{transform:translateY(0) scale(.42)}to{transform:translateY(-70px) scale(1)}}"
       "@keyframes spin{from{transform:rotate(0)}to{transform:rotate(320deg)}}"
       "@keyframes halo{from{transform:scale(.4);opacity:.9}to{transform:scale(1.7);opacity:0}}"
       "@keyframes conf{from{transform:translate(0,0) rotate(0)}to{transform:translate(var(--x),150px) rotate(var(--r))}}"
       "@keyframes beam{from{transform:scaleY(.2);opacity:0}to{transform:scaleY(1);opacity:1}}")


def an(name, dur, delay, tm="ease-out", origin=None, extra=""):
    o = f"transform-origin:{origin};transform-box:view-box;" if origin else ""
    return f'style="{o}animation:{name} {dur}s {tm} {delay}s 1 both{extra}"'


def life(t0, t1, inner, fade_in=0, fade_out=0):
    """Visible seulement de t0 à t1 (opacité 0 sinon, aussi en mouvement réduit), fondus facultatifs."""
    g = inner
    if fade_out:
        g = f'<g {an("z", fade_out, t1 - fade_out, "ease-in")}>{g}</g>'
    if fade_in:
        g = f'<g {an("a", fade_in, t0, "ease-out")}>{g}</g>'
    return f'<g opacity="0" style="animation:on {f(t1 - t0)}s linear {f(t0)}s 1">{g}</g>'


def scene():
    p = "ef"
    G = (198, 160)                  # point d'impact (bas de la caisse)
    W, H = 116, 98.7                # caisse affichée (fx-*.webp : 168×143)
    ix, iy = G[0] - W / 2, G[1] - H + 3
    oy = iy + H * .36               # ouverture
    img = lambda n, extra="": f'<image href="{b64(n)}" x="{f(ix)}" y="{f(iy)}" width="{W}" height="{f(H)}" {extra}/>'
    d = ("<defs>" + rg(p + "vg", [(0, "#05060a", .78), (.6, "#05060a", .55), (1, "#05060a", 0)])
         + lg(p + "spot", [(0, ("#fff4d0", 0)), (.3, ("#fff4d0", .22)), (1, ("#ffd27a", .5))])
         + lg(p + "ray", [(0, ("#fff6d6", .95)), (.4, ("#ffc23a", .45)), (1, ("#ffc23a", 0))], 0, 1, 0, 0)
         + rg(p + "fl", [(0, "#ffffff", 1), (.25, "#fff1c0", .9), (.6, "#ffc23a", .35), (1, "#ffc23a", 0)])
         + rg(p + "dust", [(0, "#cdbfa8", .6), (1, "#cdbfa8", 0)])
         + rg(p + "lk", [(0, "#fff1c0", 1), (.4, "#ffc23a", .6), (1, "#ffc23a", 0)])
         + lg(p + "col", [(0, ("#ffc23a", 0)), (.6, ("#ffc23a", .25)), (1, ("#fff1c0", .55))])
         + blur(p + "b3", 3) + blur(p + "b1", 1) + "</defs>" + style(EKF))
    # voile sombre derrière la scène (lisibilité), projecteur qui marque la zone d'impact
    g = life(0, 4.7, f'<ellipse cx="{G[0]}" cy="{G[1] - 50}" rx="150" ry="140" fill="url(#{p}vg)"/>', .4, .8)
    g += life(.1, 2.1, f'<path d="M{G[0] - 12} -10L{G[0] + 12} -10L{G[0] + 62} {G[1] + 4}L{G[0] - 62} {G[1] + 4}Z" fill="url(#{p}spot)" filter="url(#{p}b3)"/>', .4, .25)
    g += life(.1, 2.1, f'<ellipse cx="{G[0]}" cy="{G[1]}" rx="50" ry="9" fill="none" stroke="#ffc23a" stroke-width="1.4" stroke-dasharray="9 5" opacity=".8"/>', .3, .3)
    # traits de vitesse pendant la chute
    for i, x in enumerate((G[0] - 34, G[0] - 12, G[0] + 16, G[0] + 38)):
        g += life(.3 + i * .04, .85, path(f"M{x} {G[1] - 190 + i * 14}v{56 + i * 10}", stroke="#fff3c4", w=1.1, extra='opacity=".7"'), 0, .2)
    # la caisse fermée : chute → écrasement → tremblement (avec la lumière qui fuit du joint)
    leak = (f'<g {an("leak", .9, 1.05, "ease-in")}><ellipse cx="{G[0]}" cy="{f(oy + 4)}" rx="58" ry="7" fill="url(#{p}lk)"/>'
            + path(f"M{f(ix + 8)} {f(oy + 4)}H{f(ix + W - 8)}", stroke="#fff6d6", w=1.6) + "</g>")
    closed = (f'<g {an("drop", .55, .25, "cubic-bezier(.55,0,1,.45)")}><g {an("squash", .3, .8, "ease-out", f"{G[0]}px {G[1]}px")}>'
              f'<g {an("rumble", .9, 1.05, "linear", f"{G[0]}px {G[1]}px")}>{img("fx-caisse.webp")}{leak}</g></g></g>')
    g += life(.25, 1.95, closed)
    # impact : onde, poussière, étincelles
    T = .8
    g += life(T, T + .9, f'<ellipse cx="{G[0]}" cy="{G[1]}" rx="44" ry="10" fill="none" stroke="#fff1c0" stroke-width="2.4" {an("ring", .7, T, "ease-out", f"{G[0]}px {G[1]}px")}/>')
    for i, (dx, s) in enumerate(((-60, 18), (-36, 13), (40, 14), (62, 19), (-14, 11), (20, 10))):
        g += life(T, T + 1.3, f'<ellipse cx="{f(G[0] + dx * .3)}" cy="{G[1] - 2}" rx="{s}" ry="{f(s * .5)}" fill="url(#{p}dust)" style="--x:{dx}px;transform-box:fill-box;transform-origin:center;animation:puff {.9 + i * .1}s ease-out {T}s 1 both"/>')
    for i, (dx, dy) in enumerate(((-64, -30), (-44, -56), (50, -48), (70, -24), (-24, -64), (28, -62), (-78, -8), (80, -6))):
        g += life(T, T + .7, f'<g style="--x:{dx}px;--y:{dy}px;animation:spk .6s cubic-bezier(.2,.7,.4,1) {T + i * .02}s 1 both">' + path(f"M{G[0]} {G[1] - 4}l{f(dx * .07)} {f(dy * .07)}", stroke="#fff6d6", w=1.4) + "</g>")
    # ouverture (1,95 s) : éclair, rayons, colonne de lumière, couvercle qui saute, éclats d'or
    O = 1.95
    rays = ""
    for i in range(14):
        a = -90 + (i - 6.5) * 13 + (3 if i % 2 else -3)
        L = 150 if i % 3 else 215
        w = 7 if i % 2 else 12
        rays += f'<path d="M{G[0] - 2} {f(oy)}L{G[0] - w} {f(oy - L)}L{G[0] + w} {f(oy - L)}L{G[0] + 2} {f(oy)}Z" fill="url(#{p}ray)" transform="rotate({f(a + 90)} {G[0]} {f(oy)})"/>'
    g += life(O, 4.4, f'<g {an("rays", 2.2, O, "cubic-bezier(.2,.8,.3,1)", f"{G[0]}px {f(oy)}px")}>{rays}</g>', .2, .9)
    g += life(O, 4.3, f'<path d="M{G[0] - 40} {f(oy)}L{G[0] - 26} -10H{G[0] + 26}L{G[0] + 40} {f(oy)}Z" fill="url(#{p}col)" {an("beam", .5, O, "ease-out", f"{G[0]}px {f(oy)}px")}/>', 0, .8)
    # ballon : derrière le corps de la caisse, il sort par l'ouverture en tournant
    bw = 54
    ball = f'<image href="{b64("fx-ballon.webp")}" x="{G[0] - bw / 2}" y="{f(oy - bw / 2 + 6)}" width="{bw}" height="{bw}"/>'
    bc = f"{G[0]}px {f(oy + 6)}px"
    g += life(O + .1, 4.5, f'<g {an("rise", .9, O + .1, "cubic-bezier(.2,.9,.3,1.15)", bc)}><g {an("spin", 2.3, O + .1, "cubic-bezier(.3,.6,.4,1)", bc)}>{ball}</g></g>', 0, .8)
    g += life(O, 4.4, img("fx-corps.webp"), 0, .8)
    g += life(O, 3.0, f'<g {an("lid", 1, O, "cubic-bezier(.15,.7,.4,1)", f"{G[0]}px {f(iy + H * .25)}px")}>{img("fx-couvercle.webp")}</g>', 0, .45)
    g += life(O - .05, O + 1.1, f'<circle cx="{G[0]}" cy="{f(oy)}" r="56" fill="url(#{p}fl)" {an("flash", 1.1, O - .05, "ease-out", f"{G[0]}px {f(oy)}px")}/>')
    hy = oy - 64
    g += life(2.8, 4.0, f'<ellipse cx="{G[0]}" cy="{f(hy)}" rx="36" ry="36" fill="none" stroke="#fff1c0" stroke-width="1.6" filter="url(#{p}b1)" {an("halo", 1.1, 2.8, "ease-out", f"{G[0]}px {f(hy)}px")}/>')
    for i, (dx, dy, s, dl) in enumerate(((-70, -120, 3.6, 0), (-36, -150, 2.8, .1), (10, -160, 4, .05), (44, -140, 3, .2), (78, -110, 3.4, .1),
                                         (-90, -60, 2.6, .3), (96, -70, 2.4, .25), (-10, -110, 3, .35))):
        sh = path(f"M{G[0]} {f(oy - s)}L{f(G[0] + s * .6)} {f(oy)}L{G[0]} {f(oy + s)}L{f(G[0] - s * .6)} {f(oy)}Z", "#ffe08a" if i % 2 else "#fff6d6", "#8a5a08", .3)
        g += life(O + dl, O + dl + 1.5, f'<g style="--x:{dx}px;--y:{dy}px;animation:spk 1.5s cubic-bezier(.2,.6,.4,1) {O + dl}s 1 both">{sh}</g>')
    R = random.Random(11)
    for i in range(12):
        x = G[0] + R.uniform(-110, 90)
        y = R.uniform(-30, 30)
        c = (GOLD, "#fff1c0", RED, MAG, GOLD, "#ffffff")[i % 6]
        t0 = 2.25 + R.uniform(0, .5)
        g += life(t0, t0 + 2.0, f'<rect x="{f(x)}" y="{f(y)}" width="{f(R.uniform(2.4, 4))}" height="{f(R.uniform(4.5, 7))}" rx=".6" fill="{c}" '
                              f'style="--x:{f(R.uniform(-30, 30))}px;--r:{R.choice((-1, 1)) * R.randint(200, 540)}deg;transform-box:fill-box;transform-origin:center;animation:conf 2s cubic-bezier(.3,.2,.6,1) {f(t0)}s 1 both"/>', 0, .5)
    # fin calme : un petit octogone doré reste en haut à droite (opacité 0,26)
    em = poly([(282 + 8 * math.cos(math.radians(a)), 16 + 8 * math.sin(math.radians(a))) for a in range(22, 382, 45)])
    g += f'<g opacity=".26" style="animation:a 1s ease-out 4.4s 1 both">' + path(em, "none", GOLD, 1.2) + spark(282, 16, 3.4, "#fff3c4") + "</g>"
    return d + g


def pfx_css():
    return (f'.pfx-rl-ouverture::before{{background:{svg(scene(), "0 0 300 300")} center top/100% 100% no-repeat;animation:none;top:0;bottom:auto;left:auto;right:0;width:min(100%,380px);height:auto;aspect-ratio:1}}'
            '.pfx-rl-ouverture::after{display:none}')


# ── Curseur et traînée ────────────────────────────────────────────────────────────────────────────────────
def cursor_():
    """Flèche d'acier facettée à liseré d'or (pointe en 2,2) + petite caisse octogonale vectorielle en bas à droite."""
    arrow = "M2 2L2 20.5L6.4 16.6L9.4 23L12.6 21.6L9.7 15.4L15.8 15Z"
    g = path(arrow, "#1d2028", "#050608", 1.6)
    g += path("M2 2L2 20.5L6.4 16.6L7.2 12.6Z", "#e9edf3") + path("M2 2L7.2 12.6L15.8 15Z", "#7c8597") + path("M7.2 12.6L6.4 16.6L9.7 15.4L15.8 15Z", "#3a404c")
    g += path(arrow, "none", "#ffc23a", .55) + path("M3 4.6V17.6", stroke="#fff", w=.7)
    # caisse : couvercle, corps, joint lumineux, noyau
    cx, cy = 20.6, 21.4
    top = poly([(cx - 5.4, cy - 3.2), (cx - 3.2, cy - 5.2), (cx + 3.2, cy - 5.2), (cx + 5.4, cy - 3.2), (cx + 3.2, cy - 1.6), (cx - 3.2, cy - 1.6)])
    body = poly([(cx - 5.4, cy - 3.2), (cx - 3.2, cy - 1.6), (cx + 3.2, cy - 1.6), (cx + 5.4, cy - 3.2), (cx + 5.4, cy + 3), (cx + 3.2, cy + 5), (cx - 3.2, cy + 5), (cx - 5.4, cy + 3)])
    g += path(body, "#14161c", "#050608", 1.1) + path(top, "#f0c75a", "#050608", .9)
    g += path(f"M{cx - 3.2} {cy - 1.6}H{cx + 3.2}V{cy + 5}H{cx - 3.2}Z", "#22262f")
    g += path(f"M{cx - 5.2} {cy + .2}L{cx - 3.2} {cy + 1.2}H{cx + 3.2}L{cx + 5.2} {cy + .2}", stroke=MAG, w=1)
    g += f'<circle cx="{cx}" cy="{cy + 2.8}" r="1.3" fill="#ffe08a" stroke="#050608" stroke-width=".4"/>'
    g += path(f"M{cx - 2.6} {cy - 4.4}H{cx + 2}", stroke="#fff8e0", w=.6)
    return f'<g stroke-linejoin="round">{g}</g>'


def trail_sprites():
    """Étincelles de boost orientées dans le sens de la souris (dessinées vers la droite) : comète d'or, braise rouge,
    filament magenta, éclat hexagonal (joli aussi en gerbe au clic)."""
    out = []
    comet = ('<defs><linearGradient id="t" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffc23a" stop-opacity="0"/>'
             '<stop offset=".65" stop-color="#ffc23a" stop-opacity=".85"/><stop offset="1" stop-color="#fff"/></linearGradient></defs>'
             '<path d="M-11.5 0C-4 -1.2 4 -2.6 8.4 -2.4A2.4 2.4 0 0 1 8.4 2.4C4 2.6 -4 1.2 -11.5 0Z" fill="url(#t)"/><circle cx="8.6" cy="0" r="1.9" fill="#fff"/>'
             '<path d="M-6 -3.4L2 -2.2M-3 3.6L4 2.4" stroke="#ffe08a" stroke-width=".6" opacity=".7"/>')
    ember = ('<defs><linearGradient id="t" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff3346" stop-opacity="0"/>'
             '<stop offset=".6" stop-color="#ff5a2a" stop-opacity=".9"/><stop offset="1" stop-color="#fff2c4"/></linearGradient></defs>'
             '<path d="M-8 0L5.5 -1.6L8.6 0L5.5 1.6Z" fill="url(#t)"/><circle cx="7.4" cy="0" r="1.3" fill="#fff6d8"/>')
    fil = ('<defs><linearGradient id="t" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ff2bd0" stop-opacity="0"/>'
           '<stop offset=".7" stop-color="#ff2bd0" stop-opacity=".9"/><stop offset="1" stop-color="#ffe6fa"/></linearGradient></defs>'
           '<path d="M-10 1L-5 -1L-1 1.2L3 -1.2L7.6 0" fill="none" stroke="url(#t)" stroke-width="1.6"/><circle cx="7.8" cy="0" r="1.2" fill="#fff"/>')
    hexs = ('<path d="M0 -5L4.3 -2.5V2.5L0 5L-4.3 2.5V-2.5Z" fill="#2a1a04" stroke="#ffc23a" stroke-width="1.2"/>'
            '<path d="M0 -2.6L2.2 -1.3V1.3L0 2.6L-2.2 1.3V-1.3Z" fill="#fff1c0"/>')
    for g in (comet, ember, comet, fil, ember, hexs):
        out.append(sprite(g))
    return out


def build():
    css = [AKF, *frames_css(), pframe_css(), pfx_css(), pcard_css(),
           banner_css("rl-arene", banner()),       # ancien bandeau : gardé pour ceux qui l'ont acheté
           name_css("rl-exotique", "#ffe7a3", "0 1px 0 #3a2600,0 0 3px #ffd36e,0 0 10px #ffb000,0 0 22px #ff9d0077", "0%,100%{opacity:1}48%{opacity:1}50%{opacity:.82}53%{opacity:1}")]
    return {
        "css": "\n".join(css),
        "curs": {"rl-caisse": [cursor_(), 2, 2]},
        "trails": {"rl-etincelles": {"sprites": trail_sprites(), "size": [11, 20], "vx": [-.25, .25], "vy": [-.25, .25], "life": [300, 560],
                                     "orient": True, "seq": True, "shrink": .25}},
        "labels": {"frame": [["rl-import", "Turbo Import"], ["rl-exotique", "Ballon Exotique"], ["rl-marche-noir", "Explosion Marché noir"]],
                   "pframe": [["rl-drop", "Pile de drops"]], "effect": [["rl-ouverture", "Ouverture de caisse"]],
                   "pcard": [["rl-arene", "Arène de nuit"]], "banner": [["rl-arene", "Arène de nuit"]], "name": [["rl-exotique", "Or exotique"]],
                   "cur": [["rl-caisse", "Caisse"]], "trail": [["rl-etincelles", "Étincelles de boost"]]},
        "packs": {"rl-drop": ["RL DROP", "Caisses 3D, ballon doré, arène de nuit et une ouverture de caisse spectaculaire."]},
        "hero": {"rldrop": ["bn-rl-arene", "Nouveau"]},
        "en": {"Turbo Import": "Import Boost", "Ballon Exotique": "Exotic Ball", "Explosion Marché noir": "Black Market Blast",
               "Pile de drops": "Drop stack", "Ouverture de caisse": "Crate opening", "Arène de nuit": "Night arena",
               "Or exotique": "Exotic gold", "Caisse": "Crate", "Étincelles de boost": "Boost sparks", "Nouveau": "New",
               "Caisses 3D, ballon doré, arène de nuit et une ouverture de caisse spectaculaire.": "3D crates, a golden ball, a night arena and a spectacular crate opening."},
    }


if __name__ == "__main__":
    write("rl-drop", "pack_rl_drop.py", build())
