"""Pack « Frozen Aurora » v4 : carte de profil (nuit arctique, aurore en voiles, lac gelé, glace sombre givrée) et effet
scénarisé (le givre pousse sur la vitre depuis les coins, l'aurore se déploie en voiles qui ondulent, puis le givre fond).
Les autres objets restent dans index.html. Écrit packs/frozen-aurora.js. Lancer : .venv/Scripts/python.exe tools/pack_frozen_aurora.py
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v4kit_b import DRW, OUT, blur, f, fx_css, grain, lg, path, pcard_css, rg, style, svg, use, write  # noqa: E402


def frost(R, root, ang, L, w, depth, t0, speed, out, static=False):
    """Fougère de givre : segments droits, aiguilles alternées à ±60°, sous-branches qui repartent (dendrite)."""
    a = math.radians(ang)
    end = (root[0] + L * math.cos(a), root[1] + L * math.sin(a))
    dur = L / speed
    d = f"M{f(root[0])} {f(root[1])}L{f(end[0])} {f(end[1])}"
    attr = f'stroke-width="{f(w)}"'
    if static:
        out.append(f'<path d="{d}" {attr}/>')
    else:
        out.append(f'<path d="{d}" pathLength="1" {attr} class="dw" style="animation-duration:{f(dur)}s;animation-delay:{f(t0)}s"/>')
    n = int(L / 4.2)
    nd = ""
    for i in range(1, n):
        t = i / n
        px, py = root[0] + (end[0] - root[0]) * t, root[1] + (end[1] - root[1]) * t
        for side in (-1, 1):
            nl = L * .2 * (1 - t * .7) * R.uniform(.7, 1.1)
            b = a + side * math.radians(60)
            nd += f"M{f(px)} {f(py)}l{f(nl * math.cos(b))} {f(nl * math.sin(b))}"
    if nd:
        sw = f(max(.35, w * .55))
        if static:
            out.append(f'<path d="{nd}" stroke-width="{sw}"/>')
        else:
            out.append(f'<path d="{nd}" stroke-width="{sw}" style="opacity:0;animation:fxin {f(dur * .8)}s ease-out {f(t0 + dur * .3)}s both"/>')
    if depth > 0:
        for k in range(2):
            t = R.uniform(.3, .75)
            px, py = root[0] + (end[0] - root[0]) * t, root[1] + (end[1] - root[1]) * t
            frost(R, (px, py), ang + (60 if k else -60) + R.uniform(-6, 6), L * R.uniform(.45, .6), w * .7, depth - 1, t0 + dur * t, speed, out, static)
        frost(R, end, ang + R.uniform(-15, 15), L * R.uniform(.5, .7), w * .8, depth - 1, t0 + dur, speed, out, static)


def veil(i, x0, x1, y_top, y_bot, amp, seed, cols):
    """Voile d'aurore : bande ondulée (bord bas lumineux, haut qui se dissout), rayée de rayons verticaux."""
    R = random.Random(seed)
    n = 9
    xs = [x0 + (x1 - x0) * k / n for k in range(n + 1)]
    bot = [(x, y_bot + amp * math.sin(k * 1.3 + seed) + R.uniform(-4, 4)) for k, x in enumerate(xs)]
    top = [(x, y_top + amp * .6 * math.sin(k * 1.1 + seed + 1) + R.uniform(-8, 8)) for k, x in enumerate(xs)]
    d = f"M{f(top[0][0])} {f(top[0][1])}"
    for k in range(1, n + 1):
        d += f"Q{f((top[k - 1][0] + top[k][0]) / 2)} {f(top[k - 1][1])} {f(top[k][0])} {f(top[k][1])}"
    d += f"L{f(bot[-1][0])} {f(bot[-1][1])}"
    for k in range(n - 1, -1, -1):
        d += f"Q{f((bot[k + 1][0] + bot[k][0]) / 2)} {f(bot[k + 1][1] + 6)} {f(bot[k][0])} {f(bot[k][1])}"
    d += "Z"
    gr = lg(f"v{i}", [(0, (cols[0], 0)), (.45, (cols[0], .35)), (.85, (cols[1], .85)), (1, (cols[2], 1))])
    return gr, d


def ray_pattern(i, seed):
    R = random.Random(seed)
    rects = "".join(f'<rect x="{f(x)}" width="{f(R.uniform(.6, 2.6))}" height="200" fill="#fff" opacity="{R.choice((.25, .45, .7, 1))}"/>' for x in range(0, 60, 3))
    return f'<pattern id="{i}" width="60" height="200" patternUnits="userSpaceOnUse">{rects}</pattern>'


def aurora(prefix, specs, anim=True):
    """specs = [(x0, x1, yt, yb, amp, seed, cols, dur, delay)] ; renvoie (defs, svg)."""
    d, g = ray_pattern(prefix + "rp", 3), ""
    d += f'<mask id="{prefix}m"><rect x="-100" y="-100" width="800" height="600" fill="url(#{prefix}rp)"/></mask>'
    for k, (x0, x1, yt, yb, amp, seed, cols, dur, dl) in enumerate(specs):
        gr, pd = veil(prefix + str(k), x0, x1, yt, yb, amp, seed, cols)
        d += gr
        st = f' style="animation:wav {dur}s ease-in-out {dl}s infinite alternate"' if anim else ""
        g += (f'<g{st}><path d="{pd}" fill="url(#v{prefix}{k})" mask="url(#{prefix}m)"/>'
              f'<path d="{pd}" fill="url(#v{prefix}{k})" opacity=".35" filter="url(#{prefix}bl)"/></g>')
    d += blur(prefix + "bl", 4)
    return d, g


GREEN = ("#5ad1a0", "#4dffa8", "#d8fff0")
TEAL = ("#4a8fd8", "#52e0d0", "#e0fffa")
ROSE = ("#ff6fb0", "#7dffb8", "#effff6")


# ── Effet : givre, aurore, dégel ────────────────────────────────────────────
def scene():
    kf = (DRW + OUT
          + "@keyframes wav{0%{transform:translateX(-10px) skewX(-6deg) scaleY(.94)}100%{transform:translateX(12px) skewX(5deg) scaleY(1.06)}}"
          "@keyframes aur{0%{opacity:0;transform:translateY(-30px) scaleY(.4)}40%{opacity:1}100%{opacity:1;transform:none}}"
          "@keyframes melt{0%{opacity:1}100%{opacity:0}}@keyframes calm{0%{opacity:0}100%{opacity:.28}}"
          "@keyframes glint{0%{opacity:0;transform:scale(.3) rotate(0)}50%{opacity:1}100%{opacity:0;transform:scale(1) rotate(90deg)}}")
    R = random.Random(7)
    fr = []
    frost(R, (304, 304), -128, 70, 1.5, 3, .1, 120, fr)
    frost(R, (304, 250), -160, 54, 1.3, 3, .5, 110, fr)
    frost(R, (304, 44), 160, 60, 1.3, 3, .3, 115, fr)
    frost(R, (250, 304), -96, 46, 1.2, 2, .7, 100, fr)
    ad, ag = aurora("e", [(120, 330, 20, 118, 10, 1, TEAL, 3.2, 0), (140, 320, 36, 140, 14, 4, GREEN, 2.6, -.8), (180, 340, 30, 106, 8, 9, ROSE, 3.6, -1.6)])
    d = ("<defs>" + ad + blur("b1", .8) + rg("fg", [(0, "#dff6ff", .35), (1, "#dff6ff", 0)], cx=1, cy=1, r=.55)
         + lg("ng", [(0, ("#04101e", .85)), (.7, ("#061a2a", .5)), (1, ("#061a2a", 0))]) + "</defs>" + style(kf))
    g = '<g style="animation:fxout 1.1s ease-in 4.6s both">'
    # la nuit s'assombrit en haut, l'aurore descend et ondule
    g += '<rect width="300" height="190" fill="url(#ng)" style="animation:fxin 1s ease-out 1.2s both"/>'
    g += "".join(f'<circle cx="{R.randint(80, 300)}" cy="{R.randint(10, 130)}" r="{R.choice((.6, .9))}" fill="#fff" style="opacity:0;animation:fxin .6s ease-out {f(1.3 + k * .05)}s both"/>' for k in range(18))
    g += f'<g style="transform-origin:200px 0px;transform-box:view-box;animation:aur 1.6s cubic-bezier(.2,.7,.3,1) 1.6s both">{ag}</g>'
    # buée froide qui gagne les coins, puis le givre qui pousse sur la vitre
    g += '<rect width="300" height="300" fill="url(#fg)" style="animation:fxin 1.2s ease-out both"/>'
    g += f'<g fill="none" stroke="#eefaff" stroke-linecap="round" style="filter:drop-shadow(0 0 1.5px #9fdcff)">{"".join(fr)}</g>'
    # éclats de lumière sur les cristaux
    g += "".join(f'<g transform="translate({x} {y})"><path d="M0 -7L1 -1L7 0L1 1L0 7L-1 1L-7 0L-1 -1Z" fill="#fff" style="animation:glint 1s ease-out {dl}s both"/></g>'
                 for x, y, dl in ((262, 252, 1.4), (230, 64, 1.9), (282, 200, 2.6), (210, 270, 3.1)))
    g += "</g>"
    # fin calme : un petit cristal à six branches en haut à droite
    cr = "".join(f'<path d="M0 0L0 -14M0 -5l-4 -4M0 -5l4 -4M0 -10l-3 -3M0 -10l3 -3" transform="rotate({a})"/>' for a in range(0, 360, 60))
    g += f'<g style="opacity:0;animation:calm 1.2s ease-out 5s both"><g transform="translate(272 70)" fill="none" stroke="#eefaff" stroke-width="1.2" stroke-linecap="round">{cr}</g></g>'
    return d + g


# ── Carte de profil : nuit arctique ─────────────────────────────────────────
def top_scene():
    R = random.Random(2)
    ad, ag = aurora("c", [(-20, 300, 10, 120, 12, 2, TEAL, 7, 0), (120, 460, 0, 104, 14, 5, GREEN, 6, -2), (240, 470, 24, 96, 9, 8, ROSE, 8, -4)])
    d = ("<defs>" + ad + lg("sky", [(0, "#020814"), (.5, "#071d33"), (1, "#123a52")]) + lg("mt", [(0, "#dfeefa"), (.5, "#9cb8d0"), (1, "#3c5a78")])
         + lg("mt2", [(0, "#5f7d9a"), (1, "#22384f")]) + lg("lk", [(0, "#0e2f42"), (1, "#06121c")]) + blur("c2", 2) + blur("c6", 6)
         + "</defs>" + style("@keyframes wav{0%{transform:translateX(-8px) skewX(-4deg)}100%{transform:translateX(8px) skewX(4deg)}}"
                             "@keyframes tw{0%,100%{opacity:.3}50%{opacity:1}}"))
    g = '<rect width="440" height="240" fill="url(#sky)"/>'
    g += "".join(f'<circle cx="{R.randint(0, 440)}" cy="{R.randint(4, 140)}" r="{R.choice((.5, .7, 1))}" fill="#fff" '
                 + (f'style="animation:tw {R.uniform(2, 4):.1f}s ease-in-out {-R.uniform(0, 3):.1f}s infinite"' if R.random() < .3 else f'opacity="{R.choice((.4, .7))}"') + "/>" for _ in range(50))
    g += ag
    # montagnes lointaines (neige éclairée par l'aurore), puis proches
    g += path("M0 168L50 132L80 146L130 104L170 140L210 122L250 150L300 112L340 138L380 120L440 150V200H0Z", "url(#mt2)", extra='opacity=".85"')
    g += path("M120 116L130 104L141 117L136 114L130 121L125 115Z M290 122L300 112L311 124L305 121L300 126L295 121Z", "#e8f6ff", extra='opacity=".8"')
    g += path("M0 186L40 150L70 164L110 136L150 170L190 158L230 176L270 144L300 160L340 140L380 166L440 152V210H0Z", "url(#mt)")
    g += path("M110 136L122 148L114 146L106 152L98 146Z M340 140L352 152L344 150L336 156L330 151Z M270 144L282 156L274 153L266 158Z", "#2c4a66", extra='opacity=".6"')
    # lac gelé : reflet de l'aurore, fissures
    g += '<rect y="196" width="440" height="44" fill="url(#lk)"/>'
    g += f'<g opacity=".35" transform="translate(0 392) scale(1 -1)" filter="url(#c2)">{ag}</g>'
    g += path("M40 214L90 220L120 212M200 226L250 218L300 228L330 222M360 210L420 216", stroke="#bfe6ff", w=.6, extra='opacity=".45"')
    # sapins enneigés au premier plan
    for x, h in ((24, 60), (52, 44), (396, 66), (424, 48), (372, 36)):
        tri = "".join(path(f"M{x} {200 - h + k * h * .22}L{f(x - h * (.16 + k * .06))} {f(200 - h + k * h * .22 + h * .3)}H{f(x + h * (.16 + k * .06))}Z", "#0a1c26") for k in range(4))
        snow = "".join(path(f"M{f(x - h * (.1 + k * .05))} {f(200 - h + k * h * .22 + h * .2)}L{x} {f(200 - h + k * h * .22 + h * .05)}L{f(x + h * (.12 + k * .05))} {f(200 - h + k * h * .22 + h * .22)}", stroke="#e6f4ff", w=1.4) for k in range(4))
        g += tri + snow + path(f"M{x} 200V196", stroke="#0a1c26", w=3)
    return d + g


def ice():
    """Glace sombre : grain + fissures fines, en tuile."""
    R = random.Random(5)
    g = "<defs>" + grain("ig", ".7", 2, .07, (.8, .95, 1), 2).replace("fractalNoise", "fractalNoise' stitchTiles='stitch") + "</defs>"
    g += '<rect width="220" height="220" filter="url(#ig)"/>'
    for _ in range(5):
        x, y = R.uniform(0, 220), R.uniform(0, 220)
        pts = [(x, y)]
        for _ in range(4):
            x += R.uniform(-30, 30)
            y += R.uniform(-30, 30)
            pts.append((x, y))
        g += path("M" + "L".join(f"{f(a)} {f(b)}" for a, b in pts), stroke="#9fd6ff", w=.5, extra='opacity=".18"')
    return svg(g, "0 0 220 220")


def corner_frost():
    R = random.Random(11)
    out = []
    frost(R, (182, 162), -150, 80, 1.4, 3, 0, 1, out, static=True)
    frost(R, (182, 120), -170, 50, 1.1, 2, 0, 1, out, static=True)
    frost(R, (150, 162), -105, 52, 1.1, 2, 0, 1, out, static=True)
    return svg(f'<g fill="none" stroke="#dff4ff" stroke-linecap="round" opacity=".7" style="filter:drop-shadow(0 0 1px #7fcfff)">{"".join(out)}</g>', "0 0 180 160")


def build():
    css = [
        fx_css("xm-aurore", scene(), "0 0 300 300", "xMaxYMid slice"),
        pcard_css("xm-aurora",
                  f"{corner_frost()} right 0 bottom 0/190px 168px no-repeat,{ice()} 0 0/220px 220px,radial-gradient(90% 60% at 80% 0,#0f3448,#0000 70%),linear-gradient(#0b1a26,#071019)",
                  top_scene(), "0 0 440 240", top_par="xMidYMid slice",
                  after="inset:0 -60%;background:linear-gradient(105deg,#0000 42%,#bfeaff14 48%,#ffffff22 50%,#bfeaff14 52%,#0000 58%)",
                  after_anim="xaglint 9s ease-in-out infinite",
                  kf="@keyframes xaglint{0%,55%{transform:translateX(-45%)}100%{transform:translateX(45%)}}"),
    ]
    return {
        "css": "\n".join(css),
        "labels": {"pcard": [["xm-aurora", "Nuit arctique"]], "effect": [["xm-aurore", "Givre et aurore"]]},
        "en": {"Nuit arctique": "Arctic night", "Givre et aurore": "Frost and aurora"},
    }


if __name__ == "__main__":
    write("frozen-aurora", "pack_frozen_aurora.py", build())
