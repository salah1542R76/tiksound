"""Pack « Raies mantas de minuit » (v3) : océan de nuit bioluminescent, mantas vues de dessus, étoile tombée qui réveille une manta.

Créations originales (dessins faits pour TikWave). Lancer : .venv/Scripts/python.exe tools/pack_midnight_mantas.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_a import G, P, anim, banner_css, f, frame_css, lg, name_css, pfx_css, pframe_css, pol, raw, rg, svg, write  # noqa: E402

# ── La manta (vue de dessus, tête en haut, envergure 102 : x -51..51, queue jusqu'à y 50)
HALF = "M0-11C3-11 4.6-12 5.6-13.6C6-17 6.6-20.4 7.6-22.4C9.8-20.6 10.8-17 10.6-13C20-13.4 35-9 51 4C40 3.4 28 7 18 13C13 16 9 19 4 20.4L0 20.6"


def mirror_d(d):
    import re
    out, i = [], 0
    for tok in re.findall(r"[MLC]|-?\d*\.?\d+", d):
        if tok in "MLC":
            out.append(tok)
            i = 0
        else:
            v = float(tok)
            out.append(f(-v) if i % 2 == 0 else f(v))
            i += 1
    s = ""
    for t in out:
        s += t if t in "MLC" else (("" if s[-1:] in "MLC" or t.startswith("-") else " ") + t)
    return s


def manta_defs(p, glow="#6ff6ff", tail=52):
    left = mirror_d(HALF)
    d = (lg(p + "mb", [(0, "#4a66a8"), (.45, "#22386e"), (1, "#0c1630")], 0, 0, 0, 1)
         + rg(p + "mw", [(0, "#3a5288", .9), (1, "#0a1428", 0)], .5, .1, .6)
         + f'<path id="{p}mh" d="{HALF}Z"/><path id="{p}ml" d="{left}Z"/>')
    patch = "M4-5C10-8 19-6 26-1C17-3 10-1.6 4 2.4Z"
    g = (f'<path d="M0 19Q-1.4 {(19 + tail) / 2:.0f} .6 {tail}" fill="none" stroke="#0a1428" stroke-width="1.8" stroke-linecap="round"/>'
         f'<path d="M0 19Q-1.4 {(19 + tail) / 2:.0f} .6 {tail}" fill="none" stroke="{glow}" stroke-width=".5" opacity=".6"/>'
         f'<use href="#{p}mh" fill="url(#{p}mb)"/><use href="#{p}ml" fill="url(#{p}mb)"/>'
         f'<path d="{patch}" fill="#d8e8f6" opacity=".55"/><path d="{mirror_d(patch)}Z" fill="#d8e8f6" opacity=".55"/>'
         f'<ellipse cx="0" cy="2" rx="9" ry="16" fill="url(#{p}mw)"/>'
         '<path d="M0-10V18" stroke="#5a74aa" stroke-width=".8" opacity=".55"/>'
         '<circle cx="8.4" cy="-12" r=".9" fill="#02040a"/><circle cx="-8.4" cy="-12" r=".9" fill="#02040a"/>'
         f'<path d="M10.6-13C20-13.4 35-9 51 4M-10.6-13C-20-13.4-35-9-51 4M7.6-22.4C9.8-20.6 10.8-17 10.6-13M-7.6-22.4C-9.8-20.6-10.8-17-10.6-13" '
         f'fill="none" stroke="{glow}" stroke-width="1.3" stroke-linecap="round" style="filter:drop-shadow(0 0 2px {glow})"/>'
         f'<use href="#{p}mh" fill="none" stroke="#02060f" stroke-width=".5"/><use href="#{p}ml" fill="none" stroke="#02060f" stroke-width=".5"/>')
    return d + f'<g id="{p}manta">{g}</g>'


FLAP = "@keyframes flap{0%,100%{transform:scale(1,1)}50%{transform:scale(.8,1.04)}}"
SPEC = rg("glo", [(0, "#ffffff"), (.3, "#aaffff", .9), (1, "#3fd8ff", 0)])


def specks(R, n, x0, x1, y0, y1, r=(.6, 1.8), dur=(2, 4), col="url(#glo)"):
    return "".join(f'<circle cx="{R.uniform(x0, x1):.1f}" cy="{R.uniform(y0, y1):.1f}" r="{R.uniform(*r):.1f}" fill="{col}" '
                   f'style="{anim("tw", R.uniform(*dur), -R.uniform(0, 4))}"/>' for _ in range(n))


def manta(p, x, y, s, r=0, flap=3.2, delay=0, extra=""):
    return G(f'<g style="{anim("flap", flap, -delay)}"><use href="#{p}manta"/></g>', x, y, s, r, extra=extra)


# ── Décoration d'avatar : une manta plane au-dessus de la tête, ailes qui battent, traînée de plancton qui tourne autour
def frame():
    R = random.Random(3)
    css = (FLAP + "@keyframes orb{to{transform:rotate(1turn)}}@keyframes glide{0%,100%{transform:translateY(0)}50%{transform:translateY(-2.4px)}}")
    d = manta_defs("f", tail=30) + SPEC + lg("rib", [(0, "#6ff6ff", 0), (.6, "#6ff6ff", .5), (1, "#e8ffff", .95)], 0, 0, 1, 0)
    g = f"<style>{css}</style><defs>{d}</defs>"
    # traînée de plancton en spirale (arc lumineux + points), tourne lentement
    arc = ""
    for a in range(110, 251, 10):
        x, y = pol(a, 60 + 2 * math.sin(a / 9), 50, 50)
        arc += f'<circle cx="{f(x)}" cy="{f(y)}" r="{.5 + 1.6 * (a - 110) / 140:.1f}" fill="url(#glo)"/>'
    g += f'<g style="transform-origin:50px 50px;{anim("orb", 14, 0, timing="linear")}">{arc}</g>'
    g += specks(R, 10, -14, 114, 20, 116, (.6, 1.6))
    g += f'<g style="{anim("glide", 4)}">' + manta("f", 50, -3, .92, 0, 3.4) + "</g>"
    return g


# ── Cadre de profil : banc de mantas sous un halo de lune, courant de plancton lumineux, filet qui descend à droite
W, H = 440, 100


def top_piece():
    R = random.Random(5)
    css = (FLAP + "@keyframes flow{to{stroke-dashoffset:-200}}@keyframes halo{0%,100%{opacity:.7}50%{opacity:1}}"
           "@keyframes drift{0%,100%{transform:translate(0,0)}50%{transform:translate(-8px,3px)}}")
    d = (manta_defs("t") + SPEC + rg("moon", [(0, "#fff6d8", .9), (.25, "#c8e8ff", .45), (1, "#3a6aa8", 0)])
         + lg("night", [(0, "#0a1a3e", .95), (.55, "#0a1a3e", .55), (1, "#0a1a3e", 0)]))
    g = f"<style>{css}</style><defs>{d}</defs>"
    g += '<path d="M0 0H440V50Q390 74 330 58T220 70T110 56T0 68Z" fill="url(#night)"/>'
    g += f'<ellipse cx="300" cy="-6" rx="120" ry="70" fill="url(#moon)" style="{anim("halo", 6)}"/>'
    for i, (w, o, dy) in enumerate(((3, .25, 0), (1.4, .8, 0), (.8, .6, 6))):
        path = "M-20 " + f(30 + dy) + "".join(f"Q{x - 55} {f(30 + dy + (16 if (x // 110) % 2 else -16))} {x} {f(30 + dy)}" for x in range(90, 560, 110))
        g += (f'<path d="{path}" fill="none" stroke="#6ff6ff" stroke-width="{w}" opacity="{o}" stroke-linecap="round" '
              f'stroke-dasharray="{"60 30" if i else "none"}" style="{anim("flow", 9 + i * 3, 0, timing="linear")};filter:drop-shadow(0 0 2px #6ff6ff)"/>')
    g += specks(R, 40, 0, 440, 0, 60)
    # banc : une grande devant, deux plus petites derrière (sombres, floues)
    g += f'<g style="filter:brightness(.55) blur(.6px)">{manta("t", 96, 30, .5, 18, 3.6, 1)}{manta("t", 398, 26, .44, -22, 3.9, 2)}</g>'
    g += f'<g style="{anim("drift", 7)}">{manta("t", 250, 36, .78, -8, 3.2)}</g>'
    g += specks(R, 14, 160, 340, 20, 60, (.8, 2.2), (1.4, 2.6))
    return g


def side_strand():
    R = random.Random(2)
    css = "@keyframes sink{0%{transform:translate(0,-20px);opacity:0}20%{opacity:1}100%{transform:translate(-4px,60px);opacity:0}}"
    out = f"<style>{css}</style><defs>{SPEC}</defs>"
    pts = [(30 + 10 * math.sin(i * .5), i * 9) for i in range(24)]
    out += f'<path d="M{" ".join(P(x, y) for x, y in pts)}" fill="none" stroke="#6ff6ff" stroke-width=".7" opacity=".35"/>'
    for i, (x, y) in enumerate(pts):
        if i % 2:
            out += (f'<circle cx="{f(x)}" cy="{f(y)}" r="{.6 + (i % 5) * .35:.1f}" fill="url(#glo)" '
                    f'style="{anim("sink", R.uniform(3, 5), -R.uniform(0, 5), timing="linear")}"/>')
    return out


def bottom_piece():
    R = random.Random(7)
    d = SPEC + lg("cor", [(0, "#ff7ab8"), (1, "#3a1050")]) + lg("rock", [(0, "#22305a"), (1, "#070d1e")])
    css = "@keyframes sw{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(5deg)}}"
    g = f"<style>{css}</style><defs>{d}</defs>" + '<path d="M0 70Q20 48 50 52T110 56L120 70Z" fill="url(#rock)"/>'
    for i, (x, h, a) in enumerate(((52, 30, -18), (62, 38, -4), (72, 34, 10), (82, 26, 22), (46, 22, -30))):
        tip = pol(a, h, x, 56)
        g += (f'<g style="{anim("sw", 3 + i * .4, -i * .6, origin=f"{x}px 56px")}"><path d="M{x} 56Q{P(x + a * .2, 56 - h * .5)} {P(*tip)}" fill="none" '
              f'stroke="url(#cor)" stroke-width="3" stroke-linecap="round"/><circle cx="{f(tip[0])}" cy="{f(tip[1])}" r="2.2" fill="url(#glo)" '
              f'style="{anim("tw", 2 + i * .3, -i)}"/></g>')
    return g + specks(R, 6, 30, 110, 20, 60)


# ── Effet : l'étoile tombe dans l'océan, éclaboussure de lumière, une manta s'élève dans la traînée, puis calme
def scene():
    R = random.Random(9)
    d = (manta_defs("e", "#ffe08a") + SPEC + rg("burst", [(0, "#fffbe0", 1), (.3, "#ffe08a", .6), (1, "#ffb84a", 0)])
         + lg("tail", [(0, "#ffe08a", 0), (1, "#fffbe8", 1)], 0, 0, 1, 1) + rg("dim", [(0, "#020818", .65), (1, "#020818", 0)]))
    css = (FLAP + "@keyframes fall{0%{transform:translate(330px,-40px);opacity:0}10%{opacity:1}88%{transform:translate(215px,120px);opacity:1}100%{transform:translate(215px,120px);opacity:0}}"
           "@keyframes trailin{0%{opacity:0;transform:scaleX(.1)}30%{opacity:1}100%{opacity:0;transform:scaleX(1)}}"
           "@keyframes flash{0%{transform:scale(.1);opacity:0}20%{opacity:1}100%{transform:scale(1.8);opacity:0}}"
           "@keyframes ring{0%{transform:scale(.1);opacity:1}100%{transform:scale(2.6);opacity:0}}"
           "@keyframes rise{0%{transform:translate(200px,250px) rotate(-30deg) scale(.4);opacity:0}25%{opacity:1}80%{opacity:1}"
           "100%{transform:translate(280px,40px) rotate(20deg) scale(1.05);opacity:0}}"
           "@keyframes spark{0%{transform:translate(0,0);opacity:0}15%{opacity:1}100%{transform:translate(var(--dx),var(--dy));opacity:0}}"
           "@keyframes dim{0%{opacity:0}20%{opacity:1}80%{opacity:.8}100%{opacity:0}}@keyframes corner{from{opacity:0}to{opacity:.3}}")
    g = f"<style>{css}</style><defs>{d}</defs>"
    g += f'<rect width="300" height="300" fill="url(#dim)" style="{anim("dim", 4.8, 0, "1", "ease-out", more=" both")}"/>'
    star = ('<path d="M-70-50L0 0" stroke="url(#tail)" stroke-width="3" stroke-linecap="round"/>'
            '<path d="M0-9Q1-1 9 0Q1 1 0 9Q-1 1-9 0Q-1-1 0-9Z" fill="#fffbe8" style="filter:drop-shadow(0 0 4px #ffe08a)"/>')
    g += f'<g style="{anim("fall", 1.25, 0, "1", "cubic-bezier(.5,0,.9,.6)", more=" both")}"><g transform="rotate(-8)">{star}</g></g>'
    g += f'<g transform="translate(215 120)"><circle r="70" fill="url(#burst)" style="{anim("flash", 1.3, 1.05, "1", "ease-out", more=" both")}"/>'
    for k in range(3):
        g += (f'<ellipse rx="30" ry="9" fill="none" stroke="#ffe8a8" stroke-width="{1.6 - k * .4:.1f}" '
              f'style="{anim("ring", 1.8, 1.1 + k * .25, "1", "ease-out", more=" both")}"/>')
    for i in range(26):
        a = R.uniform(0, 360)
        dist = R.uniform(40, 110)
        g += (f'<circle r="{R.uniform(1, 2.6):.1f}" fill="url(#glo)" style="--dx:{math.cos(math.radians(a)) * dist:.0f}px;--dy:{math.sin(math.radians(a)) * dist * .7 - 20:.0f}px;'
              f'{anim("spark", R.uniform(1.4, 2.4), 1.1 + R.uniform(0, .3), "1", "ease-out", more=" both")}"/>')
    g += "</g>"
    g += f'<g style="{anim("rise", 2.9, 1.5, "1", "cubic-bezier(.3,.2,.4,1)", more=" both")}"><g style="{anim("flap", 1.6)}"><use href="#emanta" transform="scale(1.3)"/></g></g>'
    trail = "".join(f'<circle cx="{200 + 80 * t + R.uniform(-12, 12):.0f}" cy="{250 - 210 * t + R.uniform(-10, 10):.0f}" r="{R.uniform(.8, 2.2):.1f}" fill="url(#glo)" '
                    f'style="{anim("dim", 2.2, 1.8 + t * 1.4, "1", "ease-out", more=" both")}"/>' for t in [i / 30 for i in range(30)])
    g += trail
    g += (f'<g style="{anim("corner", 1, 4.4, "1", "ease-out", more=" both")}">'
          f'<path d="M262 96Q263 101 268 102Q263 103 262 108Q261 103 256 102Q261 101 262 96Z" fill="#fffbe8" style="{anim("tw", 3)}"/>'
          f'<circle cx="276" cy="112" r="1.2" fill="url(#glo)" style="{anim("tw", 2.4, -1)}"/></g>')
    return g


# ── Bandeau : nuit sur l'océan, lune et étoiles au-dessus, sous la ligne d'eau mantas et plancton lumineux
def banner():
    R = random.Random(4)
    d = (manta_defs("n") + SPEC
         + lg("sky", [(0, "#03061a"), (1, "#14285a")]) + lg("sea", [(0, "#0e2e66"), (.4, "#071a40"), (1, "#020818")])
         + rg("moonh", [(0, "#fff8e0", 1), (.08, "#fff2c8", 1), (.12, "#d8ecff", .45), (1, "#3a6aa8", 0)])
         + lg("col", [(0, "#fff2c8", .7), (1, "#9fd8ff", 0)]))
    css = (FLAP + "@keyframes glide{0%,100%{transform:translate(392px,160px) rotate(80deg)}50%{transform:translate(404px,152px) rotate(84deg)}}"
           "@keyframes wav{from{transform:translateX(0)}to{transform:translateX(-60px)}}@keyframes far{from{transform:translateX(860px)}to{transform:translateX(-120px)}}")
    g = f"<style>{css}</style><defs>{d}</defs>" + '<rect width="800" height="80" fill="url(#sky)"/>'
    g += "".join(f'<circle cx="{R.uniform(0, 800):.0f}" cy="{R.uniform(2, 70):.0f}" r="{R.uniform(.4, 1.3):.1f}" fill="#fff" style="{anim("tw", R.uniform(2, 5), -R.uniform(0, 5))}"/>' for _ in range(46))
    g += '<circle cx="560" cy="34" r="160" fill="url(#moonh)"/>'
    g += '<rect y="76" width="800" height="164" fill="url(#sea)"/>'
    g += '<path d="M520 78L600 78L640 240L480 240Z" fill="url(#col)" opacity=".22"/>'
    waves = "".join(f"Q{x + 15} {74 + (x // 30) % 2 * 4} {x + 30} 78" for x in range(-30, 900, 30))
    g += f'<g style="{anim("wav", 4, 0, timing="linear")}"><path d="M-30 78{waves}" fill="none" stroke="#9fd8ff" stroke-width="1.4" opacity=".7"/></g>'
    g += specks(R, 70, 0, 800, 90, 236)
    for i, (y, s, dur, dl) in enumerate(((120, .5, 46, 0), (200, .42, 60, 26))):
        g += (f'<g style="{anim("far", dur, -dl, timing="linear")}"><g transform="translate(0 {y}) rotate(-90) scale({s})" style="filter:brightness(.5) blur(1px)">'
              f'<g style="{anim("flap", 3.6)}"><use href="#nmanta"/></g></g></g>')
    g += f'<g style="{anim("glide", 8)}"><g transform="scale(1.6)"><g style="{anim("flap", 3)}"><use href="#nmanta"/></g></g></g>'
    return g


def cursor():
    """Manta vue de dessus, tête (lobes céphaliques) en pointe : dos bleu en 3 tons, épaules claires, bord d'attaque doré lumineux, contour fin."""
    half = HALF.replace("C6-17 6.6-20.4 7.6-22.4C9.8-20.6 10.8-17 10.6-13", "C6.4-17 9.4-17.6 10.6-13")
    left = mirror_d(half)
    patch = "M4-5C10-8 19-6 26-1C17-3 10-1.6 4 2.4Z"
    inner = ('<defs><linearGradient id="rmcb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7a9ae8"/><stop offset=".45" stop-color="#34509e"/>'
             '<stop offset="1" stop-color="#121e4a"/></linearGradient></defs>'
             '<path d="M0 18Q-1.6 26 .8 32" fill="none" stroke="#0a1230" stroke-width="2.6" stroke-linecap="round"/>'
             f'<path d="{half}Z{left}Z" fill="url(#rmcb)" stroke="#050a1c" stroke-width="3.4" stroke-linejoin="round"/>'
             f'<path d="{patch}" fill="#e8f2ff" opacity=".8"/><path d="{mirror_d(patch)}Z" fill="#e8f2ff" opacity=".8"/>'
             '<path d="M0-10V17" stroke="#9ab4ff" stroke-width="1.6" opacity=".6"/>'
             '<path d="M10.6-13C20-13.4 35-9 51 4M-10.6-13C-20-13.4-35-9-51 4" fill="none" stroke="#ffe08a" stroke-width="2.6" stroke-linecap="round"/>')
    return f'<g stroke="none" transform="translate(10.5 10.5) rotate(-45) scale(.29)">{inner}</g>'


def sprite(kind):
    if kind == "comet":
        return raw('<defs><linearGradient id="c" x1="0" x2="1"><stop offset="0" stop-color="#3fd8ff" stop-opacity="0"/><stop offset="1" stop-color="#e8ffff"/></linearGradient></defs>'
                   '<path d="M1 10Q16 8.4 30 10Q16 11.6 1 10Z" fill="url(#c)"/><circle cx="29" cy="10" r="2.2" fill="#fff"/>', "0 0 32 20")
    return raw('<path d="M10 1Q11 9 19 10Q11 11 10 19Q9 11 1 10Q9 9 10 1Z" fill="#ffe08a"/><circle cx="10" cy="10" r="2" fill="#fff"/>', "0 0 20 20")


# ════════════════ v4 : carte « Nocturne » (manta qui saute devant la lune) et effet « La traversée de la lune » ════════════════
from v4kit_d import blurf, fx_css, g, kf, loop, noise, once, pcard_css, stars  # noqa: E402


def moon(p, r, craters=True):
    """Lune pleine : dégradé chaud, mers sombres en bruit, liseré, halo."""
    d = (rg(p + "mo", [(0, "#fffbea"), (.7, "#f4e6c0"), (1, "#d8c08a")], .42, .4, .62)
         + rg(p + "ha", [(0, "#fff2c8", .5), (.35, "#ffe08a", .16), (1, "#ffd27a", 0)])
         + noise(p + "cr", .035, 3, 9, "0 0 0 0 .55  0 0 0 0 .5  0 0 0 0 .4  2.4 0 0 0 -1.05")
         + f'<clipPath id="{p}cl"><circle r="{r}"/></clipPath>')
    art = (f'<circle r="{r * 3.4}" fill="url(#{p}ha)"/><circle r="{r}" fill="url(#{p}mo)"/>'
           + (f'<g clip-path="url(#{p}cl)" opacity=".55"><rect x="{-r}" y="{-r}" width="{2 * r}" height="{2 * r}" filter="url(#{p}cr)"/></g>' if craters else "")
           + f'<circle r="{r}" fill="none" stroke="#fffdf2" stroke-width="{r * .03:.1f}" opacity=".7"/>')
    return d, art


def leaper(p):
    """Manta qui saute, vue de dessous en contre-jour : silhouette, ventre à peine éclairé, liseré doré."""
    left = mirror_d(HALF)
    d = lg(p + "lv", [(0, "#1a2a48"), (1, "#050a16")])
    art = (f'<path d="M0 19Q-3 36 2 54" fill="none" stroke="#050a16" stroke-width="1.6" stroke-linecap="round"/>'
           f'<path d="{HALF}Z" fill="url(#{p}lv)"/><path d="{left}Z" fill="url(#{p}lv)"/>'
           '<path d="M-6-6C-4 4 4 4 6-6C3 10-3 10-6-6Z" fill="#c8d4e4" opacity=".22"/>'
           + "".join(f'<path d="M{s * 3.6} {y}l{s * 3.4} 1" stroke="#c8d4e4" stroke-width=".7" opacity=".3"/>' for s in (1, -1) for y in (-4, -1.6, .8, 3.2, 5.6))
           + f'<path d="{HALF}" fill="none" stroke="#ffd98a" stroke-width="1" opacity=".85"/><path d="{left}" fill="none" stroke="#ffd98a" stroke-width=".7" opacity=".55"/>')
    return d, art


def pc_top():
    R = random.Random(23)
    md, ma = moon("p", 48)
    ld, la = leaper("p")
    d = (lg("sk", [(0, "#03060f"), (.45, "#08162c"), (.8, "#16324a"), (1, "#2a4a5a")]) + lg("sea", [(0, "#122a3c"), (.3, "#071626"), (1, "#020810")])
         + lg("gl", [(0, "#fff0c0", .95), (1, "#ffd27a", 0)], 0, 0, 0, 1) + md + ld + blurf("b2", 2) + blurf("b6", 6)
         + noise("gr", .85, 2, 3, "0 0 0 0 .7  0 0 0 0 .8  0 0 0 0 1  0 0 0 .07 0"))
    H0 = 168
    out = f"<defs>{d}</defs><rect width='440' height='240' fill='url(#sk)'/>"
    out += stars(R, 90, 0, 440, 0, 150, 1.1, "#e8f0ff", .3)
    # Voie lactée discrète en diagonale
    out += f'<path d="M-20 40C80 70 160 40 260 10L280 -10L-20 0Z" fill="#a8c0e0" opacity=".08" filter="url(#b6)"/>'
    out += f'<g transform="translate(306 84)">{ma}</g>'
    # fins nuages devant la lune
    out += ('<path d="M196 104C230 98 268 102 300 98C330 94 370 100 404 96C380 104 330 106 300 108C270 110 230 108 196 104Z" fill="#0c1a2e" opacity=".75"/>'
            '<path d="M220 101C250 98 290 100 330 97" stroke="#ffe8b0" stroke-width=".8" fill="none" opacity=".5"/>')
    out += f'<rect y="{H0}" width="440" height="80" fill="url(#sea)"/><path d="M0 {H0}H440" stroke="#4a6a7a" stroke-width=".8" opacity=".7"/>'
    # chemin de lune : traits scintillants qui s'élargissent vers le bas
    for i in range(48):
        t = R.random() ** 1.4
        y = H0 + 3 + t * 70
        w = 4 + t * 26
        x = 306 + R.gauss(0, 6 + t * 30)
        out += f'<path d="M{f(x - w / 2)} {f(y)}h{f(w)}" stroke="#ffe6a8" stroke-width="{f(.6 + t * 1.2)}" stroke-linecap="round" opacity="{R.uniform(.35, .9):.2f}"/>'
    # la manta en plein saut devant la lune, gouttes dorées qui retombent
    out += f'<g transform="translate(298 90) rotate(-24) scale(1.45)">{la}</g>'
    for i in range(26):
        t = i / 26
        x, y = 262 + t * 40 + R.uniform(-6, 6), 128 + 40 * t * t + R.uniform(-4, 4) - 30 * (1 - t)
        out += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(R.uniform(.6, 1.7))}" fill="#ffe6a8" opacity="{R.uniform(.5, 1):.2f}"/>'
    out += (f'<ellipse cx="292" cy="{H0 + 4}" rx="26" ry="3.4" fill="none" stroke="#ffe6a8" stroke-width="1" opacity=".8"/>'
            f'<ellipse cx="292" cy="{H0 + 5}" rx="44" ry="5" fill="none" stroke="#ffe6a8" stroke-width=".6" opacity=".45"/>'
            f'<path d="M280 {H0 + 2}l2-10l3 9l3-13l3 12l3-8l2 10Z" fill="#fff4d0" opacity=".85"/>')
    # une autre manta, lointaine, juste une gerbe à l'horizon gauche
    out += f'<path d="M78 {H0}l2-6l2 5l2-8l2 7l2-4l1 6Z" fill="#ffe6a8" opacity=".5"/><ellipse cx="84" cy="{H0 + 2}" rx="12" ry="1.6" fill="none" stroke="#ffe6a8" stroke-width=".6" opacity=".4"/>'
    out += "<rect width='440' height='240' filter='url(#gr)'/>"
    return out


def pc_tex():
    """Eau de minuit pleine de plancton : points lumineux nés du bruit (dorés et cyan), grain."""
    d = (lg("dp", [(0, "#0a1a2c"), (.5, "#050e1c"), (1, "#02060e")])
         + noise("pk", .55, 1, 11, "0 0 0 0 1  0 0 0 0 .86  0 0 0 0 .5  9 0 0 0 -6.3", "turbulence")
         + noise("pc", .4, 1, 5, "0 0 0 0 .45  0 0 0 0 .95  0 0 0 0 1  9 0 0 0 -6.6", "turbulence")
         + noise("gn", .8, 2, 2, "0 0 0 0 .5  0 0 0 0 .7  0 0 0 0 1  0 0 0 .06 0")
         + lg("mk", [(0, "#fff", .2), (.5, "#fff", .7), (1, "#fff", .35)]) + '<mask id="m"><rect width="440" height="400" fill="url(#mk)"/></mask>')
    return (f"<defs>{d}</defs><rect width='440' height='400' fill='url(#dp)'/><g mask='url(#m)'>"
            "<rect width='440' height='400' filter='url(#pk)' opacity='.55'/><rect width='440' height='400' filter='url(#pc)' opacity='.45'/></g>"
            "<rect width='440' height='400' filter='url(#gn)'/>")


def pc_detail():
    """Bommie de corail en contre-jour : éventails, plumes de mer qui luisent, petit banc de poissons-lanternes."""
    R = random.Random(4)
    d = lg("rk", [(0, "#16283c"), (1, "#060c16")]) + rg("gw", [(0, "#ffe6a8"), (1, "#ffb84a", 0)])
    out = f"<defs>{d}</defs>"
    out += '<path d="M40 140C44 112 60 96 84 92C96 78 122 74 140 84C160 80 184 92 196 112L200 140Z" fill="url(#rk)"/>'
    fan = "".join(f'<path d="M150 88Q{150 + math.cos(a) * 20:.0f} {88 - math.sin(a) * 18:.0f} {150 + math.cos(a) * 34:.0f} {88 - math.sin(a) * 34:.0f}" stroke="#2a4a64" stroke-width="1.1" fill="none"/>'
                  for a in [math.radians(40 + i * 11) for i in range(10)])
    out += fan + '<path d="M118 84C121 60 136 46 150 50C170 46 184 62 182 84" fill="none" stroke="#2a4a64" stroke-width=".6" opacity=".6"/>'
    for x, h in ((70, 30), (80, 42), (92, 26), (178, 34), (188, 24)):
        out += (f'<path d="M{x} {96 + (x % 7)}V{96 - h}" stroke="#4a3a28" stroke-width="1.6"/>'
                + "".join(f'<path d="M{x} {96 - h + k * 3.2}l{s * 4.6} -2.6" stroke="#ffd98a" stroke-width="1" opacity="{.95 - k * .07:.2f}"/>' for k in range(int(h / 4)) for s in (1, -1))
                + f'<circle cx="{x}" cy="{96 - h}" r="5" fill="url(#gw)" opacity=".6"/>')
    out += "".join(f'<g transform="translate({R.uniform(100, 190):.0f} {R.uniform(30, 64):.0f}) scale(.5)"><path d="M-6 0C-3-2.4 3-2.6 6 0C3 2.4-3 2.4-6 0ZM-5 0L-9-2.6V2.6Z" fill="#0c1a2a"/><circle cx="3" cy="0" r="1.1" fill="#bff8ff"/></g>' for _ in range(7))
    return out


def pc_over():
    """Voile : scintillement du chemin de lune (sur la scène du haut) et deux grains de plancton qui montent."""
    R = random.Random(8)
    css = kf("gl", (0, "opacity:0"), (50, "opacity:.9"), (100, "opacity:0")) + kf("up", (0, "transform:translateY(0);opacity:0"), (20, "opacity:.9"), (100, "transform:translateY(-60px);opacity:0"))
    out = f"<style>{css}</style>"
    for i in range(16):
        t = R.random()
        out += (f'<path d="M{306 + R.gauss(0, 8 + t * 26):.0f} {178 + t * 56:.0f}h{5 + t * 14:.0f}" stroke="#fff6d8" stroke-width="1.4" stroke-linecap="round" '
                f'style="{loop("gl", R.uniform(1.6, 3), -R.uniform(0, 3))}"/>')
    out += "".join(f'<g style="{loop("up", R.uniform(5, 8), -R.uniform(0, 8), "linear")}"><circle cx="{R.uniform(20, 420):.0f}" cy="{R.uniform(280, 380):.0f}" r="1.3" fill="#ffe6a8"/></g>' for _ in range(5))
    return out


def fx_v4():
    """Acte 1 : la nuit tombe sur la carte, la lune se lève en haut à droite. Acte 2 : une grande manta monte du fond
    en diagonale, passe en ombre chinoise devant la lune et sème un sillage de plancton doré qui tourbillonne.
    Acte 3 : le plancton se disperse, la nuit se lève ; reste un mince croissant en haut à droite."""
    R = random.Random(31)
    md, ma = moon("e", 40)
    d = manta_defs("e", "#ffd27a") + md + rg("dk", [(0, "#020814", .8), (.6, "#020814", .5), (1, "#020814", 0)], .6, .25, .8) + SPEC.replace('id="glo"', 'id="eglo"').replace("#aaffff", "#ffe6a8").replace("#3fd8ff", "#ffb84a")
    # chemin de la manta (temps linéaire ↔ position)
    pts = [(-70, 370), (20, 300), (96, 220), (150, 150), (196, 86), (260, 20), (350, -60)]
    rot = [34, 38, 36, 34, 36, 40, 44]
    T0, DUR = 1.0, 3.3
    steps = [(round(i / (len(pts) - 1) * 100), f"transform:translate({x}px,{y}px) rotate({a}deg)") for i, ((x, y), a) in enumerate(zip(pts, rot))]
    css = (FLAP + kf("ni", (0, "opacity:0"), (100, "opacity:1")) + kf("no", (0, "opacity:1"), (100, "opacity:0"))
           + kf("mr", (0, "transform:translateY(30px) scale(.7);opacity:0"), (100, "transform:translateY(0) scale(1);opacity:1"))
          
           + kf("sh", (0, "opacity:1"), (100, "opacity:0"))
           + kf("mv", *steps)
           + kf("pk", (0, "transform:translate(0,0) scale(.3);opacity:0"), (12, "transform:translate(0,0) scale(1);opacity:1"),
                (60, "opacity:.8"), (100, "transform:translate(var(--dx),var(--dy)) scale(.6);opacity:0"))
           + kf("cs", (0, "opacity:0"), (100, "opacity:.3")))
    out = f"<style>{css}</style><defs>{d}</defs>"
    out += g(g('<rect width="360" height="340" fill="url(#dk)"/>', once("no", 1.2, 4.2)), once("ni", .8, 0))
    out += g(stars(R, 40, 120, 360, 0, 150, 1, "#fff4d8", .8), once("no", 1, 4.3))
    moon_g = g(g(ma, "", "translate(186 82)"), once("no", .9, 4.1))
    out += g(moon_g, once("mr", 1.1, .1, "cubic-bezier(.2,.7,.3,1)", "186px 82px"))
    # sillage : grains semés sur le passage (le grain i naît quand la manta passe)
    def at(t):
        k = min(len(pts) - 2, int(t * (len(pts) - 1)))
        u = t * (len(pts) - 1) - k
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
        return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    for i in range(70):
        t = .08 + .8 * i / 70
        x, y = at(t)
        x += R.gauss(0, 14) + 18
        y += R.gauss(0, 10) + 26
        a = R.uniform(0, 6.28)
        out += (f'<g style="--dx:{math.cos(a) * 26 - 10:.0f}px;--dy:{math.sin(a) * 18 - 14:.0f}px;{once("pk", R.uniform(1.6, 2.6), T0 + t * DUR, "ease-out")}">'
                f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(R.uniform(.8, 2.4))}" fill="url(#eglo)"/></g>')
    # la manta : grande, ailes qui battent ; ombre portée floue décalée (profondeur)
    body = g(g('<use href="#emanta"/>', loop("flap", 1.7)), "", "scale(1.5)")
    out += g(g(g(body, "", "translate(26 40) scale(.9)") , "opacity:.25;filter:blur(4px)"), once("mv", DUR, T0 + .12, "linear"))
    out += g(body, once("mv", DUR, T0, "linear"))
    # reste : croissant fin qui respire en haut à droite
    cres = ('<path d="M0-12A12 12 0 1 0 0 12A9 12 0 1 1 0-12Z" fill="#fff0c0"/>'
            '<circle cx="-16" cy="10" r=".9" fill="#fff4d8"/><circle cx="10" cy="-14" r=".7" fill="#fff4d8"/>')
    out += g(g(cres, "", "translate(306 56) rotate(-20)"), once("cs", 1, 4.8))
    return out


# ── v4 (2e passe) : traînée « Sillage de plancton » : une petite manta vue de dessus ouvre la marche (suit la souris),
#    derrière elle un sillage en chevrons et des grappes de plancton bioluminescent
from v3kit_a import raw as _raw  # noqa: E402


def mini_manta():
    """Manta vue de dessus, tête vers la droite : ailes en croissant, nageoires céphaliques, queue fine, liseré bioluminescent."""
    body = ("M17 0C15 -2 12 -3 9 -3.4C6 -6 1 -13 -5 -16C-4 -10 -5 -6 -8 -2.6C-10 -1.4 -12 -.6 -13 0"
            "C-12 .6 -10 1.4 -8 2.6C-5 6 -4 10 -5 16C1 13 6 6 9 3.4C12 3 15 2 17 0Z")
    return _raw('<defs><radialGradient id="b" cx=".55" cy=".5" r=".6"><stop offset="0" stop-color="#2a4a6e"/><stop offset=".7" stop-color="#132a46"/><stop offset="1" stop-color="#0a1a30"/></radialGradient>'
                '<radialGradient id="h" r=".5"><stop offset="0" stop-color="#6ff6ff" stop-opacity=".35"/><stop offset="1" stop-color="#6ff6ff" stop-opacity="0"/></radialGradient></defs>'
                '<ellipse cx="2" rx="19" ry="17" fill="url(#h)"/>'
                '<path d="M-12 0Q-17 .4 -22 1.4" stroke="#6ff6ff" stroke-width=".8" stroke-linecap="round" opacity=".8"/>'
                f'<path d="{body}" fill="url(#b)" stroke="#8ff8ff" stroke-width=".7" stroke-linejoin="round"/>'
                '<path d="M16.6 -.6C18.6 -1.6 19.4 -2.8 19 -3.6M16.6 .6C18.6 1.6 19.4 2.8 19 3.6" stroke="#8ff8ff" stroke-width=".9" fill="none" stroke-linecap="round"/>'
                '<path d="M9 -2.4C4 -6 -1 -11 -4 -13.6M9 2.4C4 6 -1 11 -4 13.6" stroke="#d8ffff" stroke-width=".4" opacity=".6" fill="none"/>'
                '<path d="M12 0H-8" stroke="#d8ffff" stroke-width=".5" opacity=".4"/>'
                '<circle cx="2" cy="-6" r=".7" fill="#d8ffff" opacity=".8"/><circle cx="2" cy="6" r=".7" fill="#d8ffff" opacity=".8"/><circle cx="-2" cy="-9" r=".5" fill="#d8ffff" opacity=".6"/><circle cx="-2" cy="9" r=".5" fill="#d8ffff" opacity=".6"/>',
                "-24 -20 46 40")


def wake(seed):
    """Sillage en chevrons qui s'ouvre vers l'arrière (gauche), traits fins qui s'effacent."""
    R = random.Random(seed)
    arcs = ""
    for i in range(3):
        x = 10 - i * 7
        w = 4 + i * 4
        arcs += f'<path d="M{x + 4:.1f} 0Q{x:.1f} {-w * .5:.1f} {x - 5:.1f} {-w:.1f}M{x + 4:.1f} 0Q{x:.1f} {w * .5:.1f} {x - 5:.1f} {w:.1f}" stroke="#7ff4ff" stroke-width="{1.1 - i * .3:.1f}" opacity="{.85 - i * .25:.2f}" fill="none" stroke-linecap="round"/>'
    dots = "".join(f'<circle cx="{R.uniform(-12, 8):.1f}" cy="{R.uniform(-8, 8):.1f}" r="{R.uniform(.4, .9):.1f}" fill="#c8ffff" opacity="{R.uniform(.4, .9):.1f}"/>' for _ in range(4))
    return _raw(arcs + dots, "-20 -20 40 40")


def plankton(seed, cols=("#7ff4ff", "#9effc8", "#e0ffff")):
    """Grappe de plancton : quelques points lumineux de tailles différentes avec un halo doux."""
    R = random.Random(seed)
    out = '<defs><radialGradient id="p" r=".5"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="#9ff8ff" stop-opacity=".8"/><stop offset="1" stop-color="#3fd8ff" stop-opacity="0"/></radialGradient></defs>'
    x, y = 0, 0
    for i in range(5):
        r = R.uniform(1.2, 3.4) if i else 4.2
        out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 1.3:.1f}" fill="url(#p)" opacity=".55"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r * .4:.1f}" fill="{R.choice(cols)}"/>'
        a = R.uniform(0, 6.28)
        x, y = x + math.cos(a) * R.uniform(4, 7), y + math.sin(a) * R.uniform(4, 7)
        x, y = max(-12, min(12, x)), max(-12, min(12, y))
    return _raw(out, "-20 -20 40 40")


RM_TRAIL = {"sprites": [mini_manta(), wake(1), plankton(2), wake(3), plankton(4), plankton(5)],
            "size": [10, 16], "vx": [0, 0], "vy": [-.06, 0], "life": [550, 900], "orient": True, "seq": True, "shrink": .25}


def build():
    return {
        "css": "\n".join([
            frame_css("rm-manta", frame(), "#6ff6ff55"),
            pframe_css("rm-maree", top_piece(), f"0 0 {W} {H}",
                       f"{svg(side_strand(), '0 0 50 220')} right 0 top 16%/11% auto,{svg(bottom_piece(), '0 0 120 70')} right 4px bottom 4px/26% auto",
                       "#6ff6ff33", "#6ff6ff1f"),
            fx_css("rm-etoile", fx_v4()),
            pcard_css("rm-nocturne", pc_top(), pc_tex(), pc_detail(), pc_over(), "#030a14", detail_size="auto 36%"),
            banner_css("rm-nocturne", banner()),
            name_css("rm-dore", "#ffe6a6", [(3, "#ffb84a"), (10, "#ffc94daa"), (22, "#6ff6ff55")], True),
        ]),
        "curs": {"rm-manta": [cursor(), 7, 7]},
        "trails": {"rm-etoiles": RM_TRAIL},
        "labels": {"frame": [["rm-manta", "Manta de minuit"]], "pframe": [["rm-maree", "Courant de plancton"]],
                   "effect": [["rm-etoile", "La traversée de la lune"]], "banner": [["rm-nocturne", "Océan de minuit"]],
                   "pcard": [["rm-nocturne", "Nocturne"]], "name": [["rm-dore", "Or de minuit"]], "cur": [["rm-manta", "Raie manta"]], "trail": [["rm-etoiles", "Sillage de plancton"]]},
        "packs": {"midnight-mantas": ["Raies mantas de minuit", "Mantas dans un océan de nuit bioluminescent, lune et étoile tombée à la mer."]},
        "hero": {"mantas": ["bn-rm-nocturne", "Nouveau"]},
        "en": {"Manta de minuit": "Midnight manta", "Courant de plancton": "Plankton current", "La traversée de la lune": "Across the moon", "Nocturne": "Nocturne",
               "Océan de minuit": "Midnight ocean", "Or de minuit": "Midnight gold", "Raie manta": "Manta ray", "Sillage de plancton": "Plankton wake",
               "Nouveau": "New",
               "Mantas dans un océan de nuit bioluminescent, lune et étoile tombée à la mer.":
                   "Manta rays in a glowing night ocean, the moon and a star fallen into the sea."},
    }


if __name__ == "__main__":
    write("midnight-mantas", "pack_midnight_mantas.py", build())
