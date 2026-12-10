"""Packs de saison : Saint-Valentin, Printemps, Été, Halloween (7 objets chacun : décoration, cadre, effet en 3 temps,
carte de profil, pseudo, curseur, traînée).

Créations originales (dessins faits pour TikWave, en SVG). Une même mise en page sert aux quatre packs, chacun avec ses
propres motifs, couleurs et paysage. Lancer : .venv/Scripts/python.exe tools/pack_seasons.py   (écrit packs/<id>.js)
Aperçu : .venv/Scripts/python.exe tools/preview_pack.py saint-valentin apercu.png
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3kit_a import f, frame_css, lg, name_css, pframe_css, pol, raw, rg, sparkle, svg, write  # noqa: E402
from v4kit_d import blurf, fx_css, g, kf, loop, noise, once, pcard_css, ridge  # noqa: E402


# ── Outils ──────────────────────────────────────────────────────────────────
def at(inner, x, y, s=1.0, r=0.0):
    """Motif dessiné à l'échelle 10 (rayon ≈ 10) placé en (x, y), taille s (1 = rayon 10)."""
    return f'<g transform="translate({f(x)} {f(y)}) rotate({f(r)}) scale({f(s)})">{inner}</g>'


def box(style):
    """Style d'animation autour du centre de l'objet."""
    return "transform-box:fill-box;transform-origin:center;" + style


def pa(a, r):
    return pol(a, r, 50, 50)


def stars(R, n, x0, x1, y0, y1, col="#fff"):
    return "".join(f'<circle cx="{R.uniform(x0, x1):.0f}" cy="{R.uniform(y0, y1):.0f}" r="{R.uniform(.4, 1.3):.1f}" fill="{col}" '
                   f'opacity="{R.uniform(.3, .9):.2f}"/>' for _ in range(n))


GRAIN = noise("gr", .9, 2, 4, "0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .07 0")


# ── Motifs Saint-Valentin ───────────────────────────────────────────────────
HEART = "M0 9C-5 5-11 1-11-4C-11-8.5-7.5-11-4.5-11C-2-11-.5-9.5 0-7.5C.5-9.5 2-11 4.5-11C7.5-11 11-8.5 11-4C11 1 5 5 0 9Z"


def heart(k):
    return lambda p: (f'<path d="{HEART}" fill="url(#{p}{k})" stroke="#4a0410" stroke-width=".7" stroke-opacity=".55"/>'
                      '<ellipse cx="-5" cy="-6" rx="2.6" ry="1.4" transform="rotate(-35 -5 -6)" fill="#fff" opacity=".55"/>')


def rose(p):
    pet = "".join(f'<ellipse cy="-5.4" rx="5.4" ry="6" transform="rotate({a})" fill="url(#{p}ro)" stroke="#5a0614" stroke-width=".5"/>'
                  for a in range(0, 360, 72))
    return (pet + f'<circle r="6" fill="url(#{p}rc)"/>'
            '<path d="M0 0C2-1 2.5-3 .5-3.8C-2.5-4.5-4-1.5-3 1C-1.5 4 3 4 4.5 1" fill="none" stroke="#ffb3c1" stroke-width=".8" stroke-linecap="round"/>'
            '<path d="M-4.5-2C-3-5.5 2-6.5 4.6-3.6" fill="none" stroke="#ff8fa6" stroke-width=".6" opacity=".8"/>')


def leaf(p):
    return (f'<path d="M0 0C3-3 3.5-8 0-12C-3.5-8-3-3 0 0Z" fill="url(#{p}lf)" stroke="#123e1e" stroke-width=".5"/>'
            '<path d="M0-1V-10" stroke="#b8f0b0" stroke-width=".5" opacity=".7"/>')


def sv_defs(p):
    return (rg(p + "h1", [(0, "#ffb3c1"), (.45, "#f0284e"), (1, "#7a0618")], .35, .3, .8)
            + rg(p + "h2", [(0, "#ffe6ee"), (.5, "#ff7aa2"), (1, "#a8285a")], .35, .3, .8)
            + rg(p + "h3", [(0, "#fff6dc"), (.5, "#f4c25a"), (1, "#9a6410")], .35, .3, .8)
            + lg(p + "ro", [(0, "#ff6a86"), (1, "#9a0c2a")]) + rg(p + "rc", [(0, "#ff9aac"), (.6, "#d0183e"), (1, "#6a0818")])
            + lg(p + "lf", [(0, "#6fcf7a"), (1, "#1c5e2e")]))


# ── Motifs Printemps ────────────────────────────────────────────────────────
def tulip(k):
    return lambda p: ('<path d="M0 3C.6 8 0 12-.6 17" fill="none" stroke="#3f8a3a" stroke-width="1.4" stroke-linecap="round"/>'
                      '<path d="M-.4 14C-4 12-6 8-6 4C-3 6-1.4 9-.4 14Z" fill="#4f9e44" stroke="#1f5a22" stroke-width=".4"/>'
                      f'<path d="M-6-8C-4-5-2-6 0-10C2-6 4-5 6-8C7-2 5 4 0 4C-5 4-7-2-6-8Z" fill="url(#{p}{k})" stroke="#5a1430" stroke-width=".5" stroke-opacity=".6"/>'
                      '<path d="M0-9.4C-1.2-4-.6 1 0 4M-4-6C-4.6-2-3 2-.6 3.6" fill="none" stroke="#fff" stroke-width=".5" opacity=".45"/>')


def daisy(p):
    pet = "".join(f'<ellipse cy="-5.4" rx="1.9" ry="4.8" transform="rotate({a})" fill="url(#{p}dp)" stroke="#a4aec4" stroke-width=".3"/>'
                  for a in range(0, 360, 30))
    return pet + f'<circle r="3.2" fill="url(#{p}dc)"/>' + "".join(
        f'<circle cx="{f(1.6 * math.cos(a))}" cy="{f(1.6 * math.sin(a))}" r=".35" fill="#a85a06"/>' for a in (0, 1.3, 2.6, 3.9, 5.2))


def butterfly(k):
    def m(p):
        w = (f'<path d="M0 0C-3-6-9-10-10-5C-11-1-6 1 0 0Z" fill="url(#{p}{k})" stroke="#2a1838" stroke-width=".5"/>'
             f'<path d="M0 0C-4 1-8 4-6 7C-4 9-1 5 0 0Z" fill="url(#{p}{k})" stroke="#2a1838" stroke-width=".5" opacity=".9"/>'
             '<circle cx="-6.4" cy="-4.4" r="1.1" fill="#fff" opacity=".7"/>')
        return (f'<g style="{box(loop("bf", .5, 0))}">{w}<g transform="scale(-1 1)">{w}</g></g>'
                '<ellipse rx=".9" ry="4.2" fill="#2a1838"/><path d="M0-3.6C-1-6-2-7-3-7.4M0-3.6C1-6 2-7 3-7.4" fill="none" stroke="#2a1838" stroke-width=".4"/>')
    return m


def egg(k):
    return lambda p: (f'<path d="M0-9C5-9 7-2 7 2C7 7 4 9 0 9C-4 9-7 7-7 2C-7-2-5-9 0-9Z" fill="url(#{p}{k})" stroke="#3a4a6a" stroke-width=".5" stroke-opacity=".5"/>'
                      '<path d="M-6.8 1L-4.5-1.2L-2.2 1L0-1.2L2.2 1L4.5-1.2L6.8 1" fill="none" stroke="#ff7aa8" stroke-width="1.2" stroke-linejoin="round"/>'
                      '<path d="M-5.4 5H5.4" stroke="#ffd23f" stroke-width="1.1" stroke-dasharray="1.2 1.4" stroke-linecap="round"/>'
                      '<ellipse cx="-2.6" cy="-5" rx="1.6" ry="2.6" transform="rotate(25 -2.6 -5)" fill="#fff" opacity=".5"/>')


def pv_defs(p):
    return (lg(p + "t1", [(0, "#ffd6e6"), (.5, "#ff6f9f"), (1, "#b8306a")]) + lg(p + "t2", [(0, "#fffbd0"), (.5, "#ffd23f"), (1, "#c88a10")])
            + lg(p + "t3", [(0, "#ffc0b0"), (.5, "#ff4a3a"), (1, "#a8141a")])
            + lg(p + "dp", [(0, "#ffffff"), (1, "#dfe6f2")]) + rg(p + "dc", [(0, "#fff3a0"), (.6, "#ffc21a"), (1, "#c07a08")])
            + rg(p + "b1", [(0, "#d8f0ff"), (.5, "#5aa8f0"), (1, "#2a4ab0")], .7, .4, .9)
            + rg(p + "b2", [(0, "#ffe6f4"), (.5, "#ff8ac0"), (1, "#b03a8a")], .7, .4, .9)
            + lg(p + "e1", [(0, "#e4f6ff"), (1, "#8cc8f0")]) + lg(p + "e2", [(0, "#f0e6ff"), (1, "#b49af0")])
            + lg(p + "lf", [(0, "#8ad86a"), (1, "#2a7a32")]))


PV_KF = kf("bf", (0, "transform:scaleX(1)"), (50, "transform:scaleX(.3)"), (100, "transform:scaleX(1)"))


# ── Motifs Été ──────────────────────────────────────────────────────────────
def sun(p):
    rays = "".join(f'<path d="M-1.6-7.4L0-12L1.6-7.4Z" transform="rotate({a})" fill="#ffb21a"/>' for a in range(0, 360, 30))
    return (f'<g style="{box(loop("sp", 18, 0, "linear"))}">{rays}</g><circle r="7.4" fill="url(#{p}su)" stroke="#d86a0a" stroke-width=".4"/>'
            '<ellipse cx="-2.6" cy="-3" rx="2.2" ry="1.4" transform="rotate(-30 -2.6 -3)" fill="#fff" opacity=".6"/>')


def shell(p):
    ribs = "".join(f'<path d="M0 6L{f(x)} {f(-math.sqrt(max(0, 100 - x * x)) * .78)}" stroke="#b85a48" stroke-width=".5" opacity=".55"/>'
                   for x in (-7.5, -5, -2.5, 0, 2.5, 5, 7.5))
    return (f'<path d="M0 7C-3 7-4 5-5 5C-9 3-11-3-9-6C-6-10 6-10 9-6C11-3 9 3 5 5C4 5 3 7 0 7Z" fill="url(#{p}sh)" stroke="#8a3a2a" stroke-width=".5"/>'
            + ribs + '<path d="M-3 6.4L-4.4 8.4H4.4L3 6.4Z" fill="#f0b49a" stroke="#8a3a2a" stroke-width=".4"/>')


def starfish(p):
    pts = []
    for i in range(10):
        a = math.radians(i * 36)
        r = 10 if i % 2 == 0 else 4.2
        pts.append((r * math.sin(a), -r * math.cos(a)))
    d = f"M{f(pts[0][0])} {f(pts[0][1])}"
    for i in range(1, 11):
        x0, y0 = pts[(i - 1) % 10]
        x1, y1 = pts[i % 10]
        d += f"Q{f((x0 + x1) / 2 * 1.08)} {f((y0 + y1) / 2 * 1.08)} {f(x1)} {f(y1)}"
    dots = "".join(f'<circle cx="{f(r * math.sin(math.radians(a)))}" cy="{f(-r * math.cos(math.radians(a)))}" r=".55" fill="#fff3e6" opacity=".85"/>'
                   for a in range(0, 360, 72) for r in (3.4, 5.6, 7.6))
    return f'<path d="{d}Z" fill="url(#{p}sf)" stroke="#8a2a12" stroke-width=".5" stroke-linejoin="round"/>' + dots


def hibiscus(p):
    pet = "".join(f'<path d="M0 0C-5-3-6-9 0-10.4C6-9 5-3 0 0Z" transform="rotate({a})" fill="url(#{p}hi)" stroke="#7a0a2a" stroke-width=".4"/>'
                  for a in range(0, 360, 72))
    return (pet + '<circle r="2.2" fill="#ffd0e0" opacity=".6"/><path d="M0 0L3.4-5.6" stroke="#ffe27a" stroke-width=".8"/>'
            + "".join(f'<circle cx="{f(3.4 + dx)}" cy="{f(-5.6 + dy)}" r=".6" fill="#ffd23f"/>' for dx, dy in ((0, 0), (.9, .5), (-.6, -.7), (.6, -.9))))


def palm_leaf(p):
    fr = "".join(f'<path d="M{f(.15 * t)} {f(-t)}L{f(3.4 - t * .12)} {f(-t + 1.6)}M{f(.15 * t)} {f(-t)}L{f(-3.4 + t * .12)} {f(-t + 1.6)}" '
                 f'stroke="url(#{p}lf)" stroke-width="1.1" stroke-linecap="round"/>' for t in (3, 5, 7, 9, 11))
    return '<path d="M0 0C2-4 2-9 0-13" fill="none" stroke="#2a7a32" stroke-width="1"/>' + fr


def ee_defs(p):
    return (rg(p + "su", [(0, "#fff8d0"), (.55, "#ffd23a"), (1, "#f0880e")]) + lg(p + "sh", [(0, "#fff2e4"), (.55, "#f7a58a"), (1, "#c8604a")])
            + rg(p + "sf", [(0, "#ffd0a8"), (.55, "#ff7a4a"), (1, "#b8361a")]) + rg(p + "hi", [(0, "#ffd6e2"), (.5, "#ff3a6a"), (1, "#a0103a")])
            + lg(p + "lf", [(0, "#7ad86a"), (1, "#1e6a2e")], 0, 0, 1, 0, "userSpaceOnUse"))


EE_KF = kf("sp", (0, "transform:rotate(0)"), (100, "transform:rotate(1turn)"))


# ── Motifs Halloween ────────────────────────────────────────────────────────
def pumpkin(face=False):
    def m(p):
        body = "".join(f'<ellipse cx="{cx}" cy="1" rx="{rx}" ry="{ry}" fill="url(#{p}pk)" stroke="#6a2402" stroke-width=".5"/>'
                       for cx, rx, ry in ((-7, 4.4, 7), (7, 4.4, 7), (-3.6, 5.4, 8), (3.6, 5.4, 8), (0, 4.6, 8.4)))
        body += ('<path d="M-1-7C-1-10 0-12 2-12.6L2.8-11.4C1.4-10.8 1.2-9 1.4-7Z" fill="#4f6e22" stroke="#22340e" stroke-width=".4"/>'
                 '<path d="M2.4-11.6C4.4-12.6 6-11.4 5.4-9.8" fill="none" stroke="#5f8a2a" stroke-width=".6"/>')
        if face:
            body += (f'<g style="{loop("fk", 2.2, 0, "steps(4)")}" fill="#ffe27a">'
                     '<path d="M-5.4-2.4L-2.4-2.4L-3.9-5Z"/><path d="M5.4-2.4L2.4-2.4L3.9-5Z"/>'
                     '<path d="M-5.6 2.6L-3.8 4.2L-2 3L0 4.6L2 3L3.8 4.2L5.6 2.6C4 6.4-4 6.4-5.6 2.6Z"/></g>')
        else:
            body += '<path d="M-4.8-4C-5.6-1-5.6 3-4.4 6.4" fill="none" stroke="#ffd9a0" stroke-width=".6" opacity=".55"/>'
        return body
    return m


def bat(p):
    w = '<path d="M0-1C-3-4-7-5-11-3C-9.4-2-9.4 0-8.4 1C-7 0-5.4 0-4.4 1.2C-3.4 0-1.4 0 0 2Z" fill="#1a1024" stroke="#8a6ac8" stroke-width=".6"/>'
    return (f'<g style="{box(loop("bt", .36, 0))}">{w}<g transform="scale(-1 1)">{w}</g></g>'
            '<ellipse cy=".4" rx="2" ry="2.8" fill="#1a1024"/><path d="M-1.6-1.6L-1.2-4L-.4-2.2M1.6-1.6L1.2-4L.4-2.2" fill="#1a1024"/>'
            '<circle cx="-.7" cy="-.4" r=".35" fill="#ffd23f"/><circle cx=".7" cy="-.4" r=".35" fill="#ffd23f"/>')


def candy(p):
    return (f'<path d="M0-10C2-4 4 3 4.4 7C2 8.4-2 8.4-4.4 7C-4 3-2-4 0-10Z" fill="url(#{p}cc)" stroke="#5a2a06" stroke-width=".5" stroke-linejoin="round"/>'
            '<path d="M-1-7C-1.6-3-2.4 1-2.6 5" fill="none" stroke="#fff" stroke-width=".6" opacity=".55"/>')


def curl(p):
    return ('<path d="M0 0C3-2 4-6 1-8C-1.6-9.4-3.4-7-2-5.4C-1-4.4.6-5 .4-6.2" fill="none" stroke="#3e5a1e" stroke-width="1" stroke-linecap="round"/>'
            '<path d="M1-1.6C3.6-1.4 5 .4 4.4 2.4C3 1.4 1.6.6 1-1.6Z" fill="#4f6e22"/>')


def hw_defs(p):
    return (rg(p + "pk", [(0, "#ffc87a"), (.55, "#ff7a12"), (1, "#a03806")], .4, .35, .75)
            + lg(p + "cc", [(0, "#fffbe6"), (.3, "#fffbe6"), (.3, "#ff9a1a"), (.66, "#ff7a0a"), (.66, "#ffd23f"), (1, "#f0b010")])
            + rg(p + "mo", [(0, "#fffbe0"), (.7, "#f4dc8a"), (1, "#d8b45a")]))


HW_KF = (kf("bt", (0, "transform:scaleY(1)"), (50, "transform:scaleY(.35)"), (100, "transform:scaleY(1)"))
         + kf("fk", (0, "opacity:1"), (30, "opacity:.72"), (55, "opacity:1"), (80, "opacity:.85"), (100, "opacity:1")))


# ── Paysages des cartes de profil (440 × 240) ───────────────────────────────
def scene_sv(T):
    R = random.Random(11)
    p = "c"
    d = (T["defs"](p) + lg("sk", [(0, "#1e0826"), (.45, "#5a1440"), (.8, "#c8466a"), (1, "#ff8a8a")])
         + rg("mo", [(0, "#fff4f0", .9), (.5, "#ffc8d0", .5), (1, "#ff8aa0", 0)]))
    out = f"<defs>{d}</defs><rect width='440' height='240' fill='url(#sk)'/>" + stars(R, 50, 0, 440, 0, 120)
    out += '<circle cx="330" cy="88" r="74" fill="url(#mo)"/><circle cx="330" cy="88" r="32" fill="#ffe8ec"/>'
    for col, base, hmin, hmax, op in (("#6a1c4a", 196, 20, 56, .75), ("#2a0a26", 206, 22, 70, 1)):
        x = -10
        while x < 450:
            w, h = R.uniform(14, 30), R.uniform(hmin, hmax)
            out += f'<rect x="{x:.0f}" y="{base - h:.0f}" width="{w:.0f}" height="{h + 40:.0f}" fill="{col}" opacity="{op}"/>'
            if op == 1:
                out += "".join(f'<rect x="{x + 3 + (i % 3) * 5:.0f}" y="{base - h + 5 + (i // 3) * 7:.0f}" width="2.4" height="3" fill="#ffb3c1" '
                               f'opacity="{R.uniform(.2, .8):.2f}"/>' for i in range(int(h // 7) * 3) if R.random() < .4)
            x += w + R.uniform(0, 4)
    for x, y, s, r in ((70, 64, 2.4, -8), (128, 38, 1.6, 6), (36, 118, 1.3, -4), (176, 86, 1.1, 10), (238, 52, .9, -6)):
        out += (f'<path d="M{x} {y + 9 * s:.0f}C{x - 6} {y + 30 * s:.0f} {x + 6} {y + 40 * s:.0f} {x - 2} {y + 70 * s:.0f}" fill="none" '
                'stroke="#ffd0dc" stroke-width=".7" opacity=".7"/>')
        out += at(heart("h1" if s > 1.4 else "h2")(p), x, y, s, r)
    out += f'<path d="{ridge(R, -10, 450, 216, 8, 22, 240)}" fill="#1a0616"/>'
    for x in range(6, 440, 26):
        y = 214 + R.uniform(-4, 4)
        out += at(leaf(p), x - 6, y + 4, .8, -50) + at(leaf(p), x + 6, y + 4, .8, 50) + at(rose(p), x, y, R.uniform(.8, 1.15), R.uniform(0, 70))
    return out


def scene_pv(T):
    R = random.Random(12)
    p = "c"
    d = T["defs"](p) + lg("sk", [(0, "#5ab6f0"), (.6, "#bfe6ff"), (1, "#fff3dc")]) + rg("su", [(0, "#fffbe0"), (.4, "#fff3b0", .8), (1, "#fff3b0", 0)])
    out = f"<defs>{d}</defs><rect width='440' height='240' fill='url(#sk)'/>"
    out += '<circle cx="360" cy="48" r="60" fill="url(#su)"/><circle cx="360" cy="48" r="20" fill="#fffbe6"/>'
    for cx, cy, s in ((90, 44, 1), (230, 30, .8), (300, 76, .6)):
        out += "".join(f'<circle cx="{cx + dx * s:.0f}" cy="{cy + dy * s:.0f}" r="{r * s:.0f}" fill="#fff" opacity=".92"/>'
                       for dx, dy, r in ((-22, 6, 12), (-6, -4, 16), (14, 2, 13), (30, 8, 9), (0, 10, 12)))
    for y, col in ((150, "#a6da86"), (178, "#6cba58"), (206, "#3f8e3c")):
        out += f'<path d="{ridge(R, -10, 450, y, 9, 10, 240, .7)}" fill="{col}"/>'
    for row, (y0, s0) in enumerate(((176, .42), (200, .55), (222, .72))):
        for x in range(4 + row * 5, 440, int(15 + row * 4)):
            out += at(tulip(R.choice(("t1", "t2", "t3")))(p), x + R.uniform(-3, 3), y0 + R.uniform(-3, 3), s0 * R.uniform(.9, 1.1), R.uniform(-8, 8))
    out += at(butterfly("b2")(p), 150, 96, 1.1, -12) + at(butterfly("b1")(p), 262, 120, .9, 14) + at(butterfly("b1")(p), 60, 132, .7, -4)
    out += "".join(at(daisy(p), x, 232 + R.uniform(-3, 3), R.uniform(.6, .85)) for x in (20, 120, 210, 330, 410))
    return out


def scene_ee(T):
    R = random.Random(13)
    p = "c"
    d = (T["defs"](p) + lg("sk", [(0, "#24305e"), (.4, "#7a3a6a"), (.75, "#ff7a4a"), (1, "#ffc86a")])
         + lg("se", [(0, "#ff9a5a"), (.15, "#3a4a8a"), (1, "#122650")]) + rg("sg", [(0, "#fff3c0", .9), (.5, "#ffb23a", .5), (1, "#ff6a2a", 0)])
         + lg("sa", [(0, "#f6d09a"), (1, "#c8904a")]))
    out = f"<defs>{d}</defs><rect width='440' height='150' fill='url(#sk)'/>" + stars(R, 18, 0, 440, 0, 50)
    out += '<circle cx="300" cy="146" r="90" fill="url(#sg)"/><circle cx="300" cy="150" r="42" fill="#ffd27a"/>'
    out += '<rect y="150" width="440" height="90" fill="url(#se)"/>'
    for i in range(14):
        w = 60 - i * 3 + R.uniform(-6, 6)
        out += f'<rect x="{300 - w / 2:.0f}" y="{156 + i * 4}" width="{w:.0f}" height="1.6" rx=".8" fill="#ffd27a" opacity="{.8 - i * .05:.2f}"/>'
    for y in range(162, 210, 9):
        out += f'<path d="M-10 {y}' + "q7 -3 14 0" * 33 + '" fill="none" stroke="#bfe0ff" stroke-width=".6" opacity=".25"/>'
    out += '<path d="M0 240V206C80 196 160 214 260 206C340 200 400 208 440 200V240Z" fill="url(#sa)"/>'
    out += '<path d="M0 206C80 196 160 214 260 206C340 200 400 208 440 200" fill="none" stroke="#fff" stroke-width="1.6" opacity=".6"/>'
    out += at(shell(p), 150, 222, .9, -10) + at(starfish(p), 230, 220, .8, 12) + at(shell(p), 360, 216, .7, 16) + at(starfish(p), 410, 226, .6, -20)
    out += at(palm_leaf(p), 22, 220, 2.6, 30) + at(palm_leaf(p), 10, 228, 2.2, 70) + at(hibiscus(p), 44, 214, 1.4, 10) + at(hibiscus(p), 70, 226, .9, -20)
    return out


def tree(R, x, y, ang, L, w, depth):
    if depth == 0 or L < 4:
        return ""
    x2, y2 = x + L * math.sin(math.radians(ang)), y - L * math.cos(math.radians(ang))
    out = (f'<path d="M{x:.1f} {y:.1f}Q{(x + x2) / 2 + R.uniform(-4, 4):.1f} {(y + y2) / 2:.1f} {x2:.1f} {y2:.1f}" stroke="#0c0614" '
           f'stroke-width="{w:.1f}" stroke-linecap="round" fill="none"/>')
    for da in (-R.uniform(18, 34), R.uniform(16, 32)):
        out += tree(R, x2, y2, ang + da, L * R.uniform(.62, .78), w * .64, depth - 1)
    return out


def scene_hw(T):
    R = random.Random(14)
    p = "c"
    d = (T["defs"](p) + lg("sk", [(0, "#05030e"), (.55, "#1c0c34"), (1, "#4a1a3a")])
         + rg("mg", [(0, "#fff3c0", .6), (.5, "#f4c25a", .2), (1, "#f4c25a", 0)]) + blurf("fg", 6))
    out = f"<defs>{d}</defs><rect width='440' height='240' fill='url(#sk)'/>" + stars(R, 60, 0, 440, 0, 150)
    out += f'<circle cx="300" cy="80" r="96" fill="url(#mg)"/><circle cx="300" cy="80" r="44" fill="url(#{p}mo)"/>'
    out += "".join(f'<circle cx="{300 + dx}" cy="{80 + dy}" r="{r}" fill="#c8a04a" opacity=".35"/>' for dx, dy, r in ((-14, -10, 7), (12, 8, 9), (-6, 20, 5), (18, -18, 4)))
    for x, y, s in ((266, 60, .9), (318, 92, .7), (346, 52, .55), (210, 40, .6), (390, 110, .5), (150, 70, .45)):
        out += at(bat(p), x, y, s, R.uniform(-15, 15))
    out += f'<path d="{ridge(R, -10, 450, 172, 12, 12, 240)}" fill="#24123a"/>'
    out += f'<path d="{ridge(R, -10, 450, 198, 8, 14, 240)}" fill="#140a20"/>'
    out += tree(R, 64, 214, 6, 52, 9, 6)
    out += '<ellipse cx="220" cy="206" rx="240" ry="16" fill="#c8b0ff" opacity=".1" filter="url(#fg)"/>'
    for x, s in ((150, 1.3), (190, .9), (260, 1.6), (322, 1.0), (384, 1.25), (420, .8)):
        out += f'<ellipse cx="{x}" cy="224" rx="{14 * s:.0f}" ry="{5 * s:.0f}" fill="#ff9a1a" opacity=".18"/>'
        out += at(pumpkin(True)(p), x, 216 - 3 * s, s)
    return out


# ── Les quatre packs ────────────────────────────────────────────────────────
THEMES = [
    dict(id="saint-valentin", v="sv", col=("valentin", "Saint-Valentin"), seed=21, defs=sv_defs, kf="",
         small=[heart("h2"), heart("h1"), heart("h3")], mid=[rose, heart("h1"), rose, heart("h2")], hero=heart("h1"), filler=leaf,
         beat=True, glow="#ff5a8a", string="#ffc0d0", scene=scene_sv, tex=("#3a0c26", "#1e0616", "#0c0208"),
         name=("#ffd0de", [(3, "#ff3a7a"), (10, "#ff2a6abb"), (20, "#c0105a99")]),
         items=dict(frame=("sv-coeurs", "Couronne de cœurs"), pframe=("sv-guirlande", "Guirlande de cœurs"),
                    effect=("sv-battement", "Cœur battant"), pcard=("sv-ville", "Ville en rose"), name=("sv-rose", "Rose tendre"),
                    cur=("sv-fleche", "Flèche d'amour"), trail=("sv-coeurs", "Pluie de cœurs")),
         pack=("Saint-Valentin", "Cœurs, roses et une ville en rose pour la Saint-Valentin."),
         en={"Saint-Valentin": "Valentine's Day", "Couronne de cœurs": "Heart crown", "Guirlande de cœurs": "Heart garland",
             "Cœur battant": "Beating heart", "Ville en rose": "City in pink", "Rose tendre": "Soft rose", "Flèche d'amour": "Love arrow",
             "Pluie de cœurs": "Heart shower", "Cœurs, roses et une ville en rose pour la Saint-Valentin.": "Hearts, roses and a city in pink for Valentine's Day."}),
    dict(id="spring-garden", v="pv", col=("printemps", "Printemps"), seed=22, defs=pv_defs, kf=PV_KF,
         small=[daisy, egg("e1"), tulip("t2"), egg("e2")], mid=[tulip("t1"), butterfly("b2"), tulip("t3"), daisy], hero=daisy, filler=leaf,
         beat=False, glow="#ffe27a", string="#7ac25a", scene=scene_pv, tex=("#1e3a1e", "#10220f", "#060e06"),
         name=("#e8d6ff", [(3, "#b48af0"), (10, "#9a6ae0bb"), (20, "#6a3ac099")]),
         items=dict(frame=("pv-tulipes", "Bouquet de tulipes"), pframe=("pv-prairie", "Prairie fleurie"),
                    effect=("pv-eclosion", "Éclosion"), pcard=("pv-collines", "Collines au printemps"), name=("pv-lilas", "Lilas"),
                    cur=("pv-tulipe", "Tulipe"), trail=("pv-petales", "Pétales au vent")),
         pack=("Printemps", "Tulipes, papillons et œufs peints : le jardin se réveille."),
         en={"Printemps": "Spring", "Bouquet de tulipes": "Tulip bouquet", "Prairie fleurie": "Flower meadow", "Éclosion": "Blossoming",
             "Collines au printemps": "Spring hills", "Lilas": "Lilac", "Tulipe": "Tulip", "Pétales au vent": "Petals in the wind",
             "Tulipes, papillons et œufs peints : le jardin se réveille.": "Tulips, butterflies and painted eggs: the garden wakes up."}),
    dict(id="summer-beach", v="ee", col=("ete", "Été"), seed=23, defs=ee_defs, kf=EE_KF,
         small=[starfish, shell, hibiscus], mid=[shell, hibiscus, starfish, shell], hero=sun, filler=palm_leaf,
         beat=False, glow="#ffb23a", string="#f6d09a", scene=scene_ee, tex=("#14284e", "#0a1830", "#040a16"),
         name=("#ffd6c4", [(3, "#ff6a4a"), (10, "#ff7a3abb"), (20, "#ff3a6a88")]),
         items=dict(frame=("ee-soleil", "Soleil et coquillages"), pframe=("ee-plage", "Bord de plage"),
                    effect=("ee-lever", "Lever de soleil"), pcard=("ee-couchant", "Coucher sur la mer"), name=("ee-corail", "Corail"),
                    cur=("ee-etoile", "Étoile de mer"), trail=("ee-reflets", "Reflets d'été")),
         pack=("Été", "Soleil, coquillages et coucher de soleil sur la mer."),
         en={"Été": "Summer", "Soleil et coquillages": "Sun and seashells", "Bord de plage": "Beach edge", "Lever de soleil": "Sunrise",
             "Coucher sur la mer": "Sunset over the sea", "Corail": "Coral", "Étoile de mer": "Starfish", "Reflets d'été": "Summer sparkles",
             "Soleil, coquillages et coucher de soleil sur la mer.": "Sunshine, seashells and a sunset over the sea."}),
    dict(id="halloween-night", v="hw", col=("halloween", "Halloween"), seed=24, defs=hw_defs, kf=HW_KF,
         small=[bat, candy, pumpkin()], mid=[pumpkin(), bat, pumpkin(True), candy], hero=pumpkin(True), filler=curl,
         beat=False, glow="#ff8a1a", string="#5a3a7a", scene=scene_hw, tex=("#24123a", "#120a20", "#06030c"),
         name=("#ffd08a", [(3, "#ff7a0a"), (10, "#ff6a00bb"), (20, "#a03aff77")]),
         items=dict(frame=("hw-citrouilles", "Citrouilles et chauves-souris"), pframe=("hw-veillee", "Nuit des citrouilles"),
                    effect=("hw-envol", "La citrouille s'allume"), pcard=("hw-lune", "Pleine lune"), name=("hw-lueur", "Lueur de citrouille"),
                    cur=("hw-bonbon", "Bonbon d'Halloween"), trail=("hw-braises", "Braises et chauves-souris")),
         pack=("Halloween", "Citrouilles qui s'allument, chauves-souris et pleine lune."),
         en={"Halloween": "Halloween", "Citrouilles et chauves-souris": "Pumpkins and bats", "Nuit des citrouilles": "Pumpkin night",
             "La citrouille s'allume": "The pumpkin lights up", "Pleine lune": "Full moon", "Lueur de citrouille": "Pumpkin glow",
             "Bonbon d'Halloween": "Candy corn", "Braises et chauves-souris": "Embers and bats",
             "Citrouilles qui s'allument, chauves-souris et pleine lune.": "Glowing pumpkins, bats and a full moon."}),
]


# ── Décoration d'avatar : amas en haut à droite, petit bouquet en bas à gauche, un motif qui monte ──
def frame(T):
    R = random.Random(T["seed"])
    p = "f"
    css = (T["kf"] + kf("sw", (0, "transform:rotate(-1.6deg)"), (50, "transform:rotate(1.6deg)"), (100, "transform:rotate(-1.6deg)"))
           + kf("fl", (0, "transform:translate(0,0);opacity:0"), (15, "opacity:1"), (100, "transform:translate(-8px,-44px);opacity:0"))
           + kf("hb", (0, "transform:scale(1)"), (12, "transform:scale(1.1)"), (24, "transform:scale(1)"), (36, "transform:scale(1.06)"),
                (60, "transform:scale(1)"), (100, "transform:scale(1)")))
    back = "".join(at(T["small"][i % len(T["small"])](p), *pa(a + R.uniform(-3, 3), 61 + R.uniform(-2, 3)), R.uniform(.6, .75), R.uniform(-30, 30))
                   for i, a in enumerate(range(-64, 86, 12)))
    fill = "".join(at(T["filler"](p), *pa(a, 57), .8, a + R.choice((-60, 60))) for a in range(-50, 80, 26))
    mid = "".join(at(T["mid"][i % len(T["mid"])](p), *pa(a + R.uniform(-4, 4), 62 + R.uniform(-1, 3)), R.uniform(.85, 1.05), R.uniform(-25, 25))
                  for i, a in enumerate(range(-56, 80, 19)))
    hero = at(T["hero"](p), 0, 0, 1.5)
    if T["beat"]:
        hero = g(hero, box(loop("hb", 1.6, 0)))
    hx, hy = pa(18, 64)
    hero = g(hero, tr=f"translate({f(hx)} {f(hy)})")
    hero2 = at(T["mid"][0](p), *pa(-34, 63), 1.2, -20)
    bl = "".join(at((T["filler"] if i % 2 else T["small"][i % len(T["small"])])(p), *pa(a, 60), .8 if i % 2 else .7, a)
                 for i, a in enumerate(range(200, 246, 11)))
    fx, fy = pa(98, 60)
    fl = g(g(at(T["small"][0](p), 0, 0, .55), loop("fl", 4.2, 0, "ease-out")), tr=f"translate({f(fx)} {f(fy)})")
    gl = sparkle(84, -6, 3.2, "#fff6e0", 0, 2.6) + sparkle(116, 34, 2.4, "#fff", 1.1, 3) + sparkle(-6, 90, 2.2, "#fff", 1.8, 2.8)
    top = g(f'<g style="filter:brightness(.6)">{back}</g>' + fill + mid + hero2 + hero, "transform-origin:50px 50px;" + loop("sw", 6, 0))
    return f"<style>{css}</style><defs>{T['defs'](p)}</defs>" + top + bl + fl + gl


# ── Cadre de profil : guirlande en haut (amas aux deux coins), petit bouquet en bas à droite ──
W, H = 440, 96


def pframe_top(T):
    R = random.Random(T["seed"] + 1)
    p = "p"
    css = T["kf"] + kf("hg", (0, "transform:rotate(-5deg)"), (50, "transform:rotate(5deg)"), (100, "transform:rotate(-5deg)"))

    def y_of(x):
        return 8 + 9 * (1 - math.cos(2 * math.pi * x / 220))
    dd = "M-4 8" + "".join(f"L{x} {y_of(x):.1f}" for x in range(0, 445, 8))
    out = f"<style>{css}</style><defs>{T['defs'](p)}</defs>"
    out += f'<path d="{dd}" fill="none" stroke="{T["string"]}" stroke-width="1.4" opacity=".9"/>'
    for i, x in enumerate(range(70, 380, 26)):
        y = y_of(x)
        big = abs(x - 110) < 14 or abs(x - 330) < 14
        L = 8 if big else 5
        m = T["mid"][i % len(T["mid"])] if big else T["small"][i % len(T["small"])]
        s = .95 if big else .6
        item = f'<path d="M0 0V{L}" stroke="{T["string"]}" stroke-width=".7"/>' + at(m(p), 0, L + 10 * s, s)
        out += g(g(item, f"transform-origin:0 0;{loop('hg', R.uniform(3, 4.6), -R.uniform(0, 3))}"), tr=f"translate({x} {y:.1f})")
    for cx, sg in ((0, 1), (440, -1)):
        out += "".join(at(T["filler"](p), cx + sg * dx, dy, .9, sg * r) for dx, dy, r in ((10, 14, 120), (34, 6, 70), (22, 30, 150), (48, 18, 100)))
        out += "".join(at(T["small"][i % len(T["small"])](p), cx + sg * dx, dy, s, R.uniform(-20, 20))
                       for i, (dx, dy, s) in enumerate(((40, 30, .65), (60, 10, .6), (8, 42, .55))))
        out += at(T["mid"][0](p), cx + sg * 22, 16, 1.2, sg * 10) + at(T["hero"](p), cx + sg * 6, 4, 1.0)
    out += sparkle(90, 34, 2.6, "#fff", 0, 2.4) + sparkle(250, 40, 2.2, "#fff", .9, 3) + sparkle(380, 36, 2.4, "#fff", 1.6, 2.6)
    return out


def pframe_bottom(T):
    p = "b"
    out = f"<style>{T['kf']}</style><defs>{T['defs'](p)}</defs>"
    out += "".join(at(T["filler"](p), x, y, .9, r) for x, y, r in ((70, 66, -50), (96, 64, 20), (112, 60, 60)))
    out += at(T["mid"][1](p), 76, 52, .85, -10) + at(T["small"][1](p), 56, 60, .6, 15) + at(T["mid"][0](p), 100, 46, 1.1, 8)
    return out


# ── Effet de profil en 3 temps (360 × 340, la scène se joue en haut à droite) ──
def effect(T):
    R = random.Random(T["seed"] + 2)
    p = "e"
    css = (T["kf"] + kf("ha", (0, "opacity:0"), (40, "opacity:1"), (100, "opacity:.3"))
           + kf("ri", (0, "transform:translate(0,0) rotate(0);opacity:0"), (12, "opacity:1"), (75, "opacity:.9"),
                (100, "transform:translate(var(--dx),-380px) rotate(var(--dr));opacity:0"))
           + kf("hp", (0, "transform:scale(0) rotate(-25deg);opacity:0"), (55, "transform:scale(1.2) rotate(5deg);opacity:1"),
                (78, "transform:scale(.94) rotate(-2deg)"), (100, "transform:scale(1) rotate(0);opacity:1"))
           + kf("hb", (0, "transform:scale(1)"), (14, "transform:scale(1.12)"), (28, "transform:scale(1)"), (42, "transform:scale(1.07)"),
                (70, "transform:scale(1)"), (100, "transform:scale(1)"))
           + kf("hs", (0, "opacity:1"), (100, "opacity:.4")) + kf("wi", (0, "opacity:0"), (100, "opacity:.32"))
           + kf("bo", (0, "transform:translateY(0)"), (50, "transform:translateY(-6px)"), (100, "transform:translateY(0)")))
    out = f"<style>{css}</style><defs>{T['defs'](p)}{rg('eg', [(0, T['glow'], .55), (1, T['glow'], 0)])}</defs>"
    out += g('<circle cx="276" cy="96" r="120" fill="url(#eg)"/>', once("ha", 4.6, .2))
    pool = T["small"] + T["mid"]
    for i in range(26):
        st = f"--dx:{R.uniform(-60, 40):.0f}px;--dr:{R.uniform(-80, 80):.0f}deg;" + once("ri", R.uniform(2.4, 3.6), .4 + R.uniform(0, 2.6), "cubic-bezier(.3,.5,.5,1)")
        out += g(g(at(pool[i % len(pool)](p), 0, 0, R.uniform(.55, 1.05), R.uniform(-30, 30)), st), tr=f"translate({R.uniform(150, 350):.0f} {R.uniform(352, 390):.0f})")
    hero = at(T["hero"](p), 0, 0, 3.4)
    if T["beat"]:
        hero = g(hero, box(loop("hb", 1.5, 2)))
    hero = g(g(hero, box(once("hp", 1, 1, "cubic-bezier(.3,1.4,.5,1)"))), once("hs", 1.2, 4.4))
    out += g(hero, tr="translate(276 96)")
    calm = "".join(g(g(at(pool[i % len(pool)](p), 0, 0, s), loop("bo", R.uniform(3, 4.4), -R.uniform(0, 3))), tr=f"translate({x} {y})")
                   for i, (x, y, s) in enumerate(((210, 60, .6), (336, 150, .55), (226, 160, .5), (330, 40, .45))))
    out += g(calm, once("wi", 1.2, 4.8))
    return out


# ── Carte de profil ─────────────────────────────────────────────────────────
def card_tex(T):
    a, b, c = T["tex"]
    return (f"<defs>{lg('dp', [(0, a), (.45, b), (1, c)])}{GRAIN}</defs><rect width='440' height='400' fill='url(#dp)'/>"
            "<rect width='440' height='400' filter='url(#gr)'/>")


def card_detail(T):
    p = "d"
    out = f"<style>{T['kf']}</style><defs>{T['defs'](p)}</defs>"
    out += '<ellipse cx="130" cy="138" rx="80" ry="12" fill="#000" opacity=".35"/>'
    out += "".join(at(T["filler"](p), x, y, 1.1, r) for x, y, r in ((92, 130, -50), (170, 126, 40), (140, 116, 0)))
    out += (at(T["mid"][0](p), 104, 112, 1.5, -10) + at(T["hero"](p), 150, 96, 2.0, 6) + at(T["small"][0](p), 180, 118, .9, 14)
            + at(T["small"][1](p), 74, 126, .8, -14))
    return out


def card_over(T):
    R = random.Random(T["seed"] + 3)
    p = "o"
    css = T["kf"] + kf("ov", (0, "transform:translate(0,0) rotate(0);opacity:0"), (15, "opacity:.6"), (85, "opacity:.5"),
                       (100, "transform:translate(var(--dx),-430px) rotate(var(--dr));opacity:0"))
    out = f"<style>{css}</style><defs>{T['defs'](p)}</defs>"
    for i in range(9):
        st = f"--dx:{R.uniform(-50, 50):.0f}px;--dr:{R.uniform(-120, 120):.0f}deg;" + loop("ov", R.uniform(12, 18), -R.uniform(0, 18), "linear")
        out += g(g(at(T["small"][i % len(T["small"])](p), 0, 0, R.uniform(.45, .7)), st), tr=f"translate({R.uniform(10, 430):.0f} 420)")
    return out


# ── Curseurs (28 × 28, pointe en haut à gauche) et traînées ────────────────
def cur_tip(inner, L, tip=2.5):
    t = tip + L * math.sin(math.radians(45))
    return f'<g stroke="none" transform="translate({f(t)} {f(t)}) rotate(-45)">{inner}</g>'


def cursor(T):
    p = "k"
    d = f"<defs>{T['defs'](p)}</defs>"
    v = T["v"]
    if v == "sv":
        art = ('<path d="M0 1V22" stroke="#7a3a1a" stroke-width="2" stroke-linecap="round"/>'
               '<path d="M0-6L4 2.4L0 1L-4 2.4Z" fill="#f4c25a" stroke="#6a4206" stroke-width=".8" stroke-linejoin="round"/>'
               + at(heart("h1")(p), 0, 22, .42))
        return d + cur_tip(art, 6)
    if v == "pv":
        return d + cur_tip(at(tulip("t1")(p), 0, 0, .95), 9.5)
    if v == "ee":
        return d + cur_tip(at(starfish(p), 0, 0, 1.15), 11.5)
    return d + cur_tip(at(candy(p), 0, 0, 1.3), 13)


def sprite(T, m, s=1.0):
    return raw(f"<defs>{T['defs']('s')}</defs>" + at(m("s"), 0, 0, s), "-12 -12 24 24")


def petal(c):
    return raw(f'<path d="M0-8C4-6 5 0 0 8C-5 0-4-6 0-8Z" fill="{c}" stroke="#fff" stroke-width=".6" stroke-opacity=".6"/>', "-12 -12 24 24")


def ember(c):
    return raw(f'<circle r="4" fill="{c}" opacity=".35"/><circle r="2" fill="{c}"/><circle r=".9" fill="#fff6d0"/>', "-12 -12 24 24")


def trail(T):
    v = T["v"]
    if v == "sv":
        return {"sprites": [sprite(T, heart("h1")), sprite(T, heart("h2")), sprite(T, heart("h3"))],
                "size": [10, 15], "vx": [-.03, .03], "vy": [-.07, -.02], "life": [600, 950], "alpha": .95, "shrink": .5}
    if v == "pv":
        return {"sprites": [petal("#ff9ac0"), petal("#fff3a0"), petal("#c8a8ff")],
                "size": [8, 12], "vx": [-.05, .05], "vy": [.01, .05], "life": [700, 1100], "alpha": .95, "shrink": .3}
    if v == "ee":
        return {"sprites": [raw(sparkle(0, 0, 9, "#fff6c0", 0, 99), "-12 -12 24 24"), raw(sparkle(0, 0, 7, "#ffd27a", 0, 99), "-12 -12 24 24"),
                            raw('<circle r="5" fill="none" stroke="#bfe8ff" stroke-width="1.4"/><circle cx="-1.6" cy="-1.6" r="1.2" fill="#fff"/>', "-12 -12 24 24")],
                "size": [8, 13], "vx": [-.03, .03], "vy": [-.05, -.01], "life": [500, 850], "alpha": .95, "shrink": .6}
    return {"sprites": [sprite(T, bat, .95), ember("#ff8a1a"), ember("#ffc23a")],
            "size": [8, 14], "vx": [-.04, .04], "vy": [-.06, -.02], "life": [550, 900], "alpha": .95, "shrink": .5}


# ── Images peintes (GPT Image, via Codex) : fond magenta retiré, rangées dans packs/<id>/ ──
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOLE = .70          # rayon du trou de la décoration / demi-côté de l'image (l'avatar remplit le trou)


def key_magenta(im):
    """Fond magenta #FF00FF → transparent, bords adoucis, reflets magenta retirés."""
    import numpy as np
    from PIL import Image
    a = np.asarray(im.convert("RGB")).astype(np.float32)
    r, gg, b = a[..., 0], a[..., 1], a[..., 2]
    mag = np.minimum(r, b) - gg                             # « magenta-ité » : haut pour le fond
    alpha = np.clip((200 - mag) / 90, 0, 1)
    spill = np.clip(mag, 0, None) * (1 - alpha * .4)
    r2, b2 = np.clip(r - spill * .9, 0, 255), np.clip(b - spill * .9, 0, 255)
    out = np.dstack([r2, gg, b2, alpha * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def frame_webp(src, dst):
    """Décoration peinte : fond retiré, recadrée pour que le trou central fasse HOLE du demi-côté, 512 × 512."""
    import numpy as np
    from PIL import Image
    fr = key_magenta(Image.open(src))
    al = np.asarray(fr)[..., 3]
    h, w = al.shape

    def span(v, c):
        i = j = c
        while i > 0 and v[i - 1]:
            i -= 1
        while j < len(v) - 1 and v[j + 1]:
            j += 1
        return i, j
    x0, x1 = span(al[h // 2] < 40, w // 2)          # trou : pixels transparents qui traversent le centre
    y0, y1 = span(al[:, w // 2] < 40, h // 2)
    cx, cy, rad = (x0 + x1) / 2, (y0 + y1) / 2, ((x1 - x0) + (y1 - y0)) / 4
    assert rad > w * .2, f"trou central introuvable dans {src}"
    half = rad / HOLE
    sq = Image.new("RGBA", (int(2 * half), int(2 * half)), (0, 0, 0, 0))
    sq.paste(fr, (int(half - cx), int(half - cy)), fr)
    sq.resize((512, 512), Image.LANCZOS).save(dst, "WEBP", quality=86, method=6)


def card_webp(src, dst):
    from PIL import Image
    Image.open(src).convert("RGB").resize((640, 960), Image.LANCZOS).save(dst, "WEBP", quality=80, method=6)


def garland_webp(src, dst):
    from PIL import Image
    ga = key_magenta(Image.open(src))
    bb = ga.getchannel("A").point(lambda v: 255 if v > 30 else 0).getbbox()
    ga = ga.crop((0, 0, ga.width, min(ga.height, bb[3] + 6)))
    ga.resize((880, round(880 * ga.height / ga.width)), Image.LANCZOS).save(dst, "WEBP", quality=84, method=6)


def process_images(T, src):
    """src/<id>/{frame,card,garland}.png → packs/<id>/{frame,card,garland}.webp"""
    d, out = os.path.join(src, T["id"]), os.path.join(ROOT, "packs", T["id"])
    os.makedirs(out, exist_ok=True)
    for n, fn in (("frame", frame_webp), ("garland", garland_webp), ("card", card_webp)):
        fn(os.path.join(d, n + ".png"), os.path.join(out, n + ".webp"))
        print(os.path.join(out, n + ".webp"), os.path.getsize(os.path.join(out, n + ".webp")), "octets")


def painted(T):
    return all(os.path.isfile(os.path.join(ROOT, "packs", T["id"], n + ".webp")) for n in ("frame", "garland", "card"))


def painted_css(T):
    """Décoration, cadre et carte à partir des images peintes ; l'effet, le pseudo, le curseur et la traînée restent animés en SVG."""
    from PIL import Image
    it, pid, gl = T["items"], T["id"], T["glow"]
    fv, pv, cv = it["frame"][0], it["pframe"][0], it["pcard"][0]
    ins = f"{(1 / HOLE - 1) / 2 * 100:.2f}"
    gw, gh = Image.open(os.path.join(ROOT, "packs", pid, "garland.webp")).size
    url = lambda n: f"url(/packs/{pid}/{n}.webp)"   # noqa: E731
    return [
        f".av.fr-{fv}::before{{inset:-{ins}%;border-radius:0;border:0;background:{url('frame')} center/100% 100% no-repeat;-webkit-mask:none;mask:none;"
        f"box-shadow:none;filter:drop-shadow(0 2px 2px #0008);animation:{fv}-gl 3.6s ease-in-out infinite}}.fr-{fv}::after{{content:none}}"
        f"@keyframes {fv}-gl{{0%,100%{{filter:drop-shadow(0 2px 2px #0008)}}50%{{filter:drop-shadow(0 2px 2px #0008) drop-shadow(0 0 6px {gl}99)}}}}"
        f"@media (prefers-reduced-motion:reduce){{.av.fr-{fv}::before{{animation:none}}}}html[data-motion=off] .av.fr-{fv}::before{{animation:none}}",
        f".pfr.pf-{pv}{{box-shadow:inset 0 0 0 1px {gl}33;background:none;border:0;filter:drop-shadow(0 2px 3px #000b)}}"
        f".pfr.pf-{pv}::before{{content:\"\";position:absolute;left:0;right:0;top:0;aspect-ratio:{gw}/{gh};z-index:2;background:{url('garland')} center top/100% 100% no-repeat}}"
        f".pfr.pf-{pv}::after{{inset:0;background:{svg(pframe_bottom(T), '0 0 120 70')} right 4px bottom 4px/30% auto no-repeat}}",
        f".pcd-{cv}{{background:linear-gradient(#0000 38%,{T['tex'][2]}cc 72%,{T['tex'][2]} 96%),{url('card')} center top/cover no-repeat,{T['tex'][2]}}}"
        f".pcd-{cv}::after{{background:{svg(card_over(T), '0 0 440 400', chr(32) + 'preserveAspectRatio=' + chr(39) + 'xMidYMin slice' + chr(39))} center top/cover no-repeat}}"
        f"html[data-motion=off] .pcd-{cv}::after{{display:none}}"
        f".banner.bn-{cv}{{background:{url('card')} center 30%/cover no-repeat}}",
    ]


# ── Assemblage ──────────────────────────────────────────────────────────────
def build(T):
    it = T["items"]
    v = it["pcard"][0]
    if painted(T):
        css = painted_css(T)[:2] + [fx_css(it["effect"][0], effect(T)), painted_css(T)[2],
                                     name_css(it["name"][0], T["name"][0], T["name"][1], flicker=True)]
        return finish(T, css)
    css = [
        frame_css(it["frame"][0], frame(T), T["glow"] + "66", 24),
        pframe_css(it["pframe"][0], pframe_top(T), f"0 0 {W} {H}", f"{svg(pframe_bottom(T), '0 0 120 70')} right 4px bottom 4px/30% auto",
                   T["glow"] + "33", T["glow"] + "22"),
        fx_css(it["effect"][0], effect(T)),
        pcard_css(v, T["scene"](T), card_tex(T), card_detail(T), card_over(T), T["tex"][2], detail_size="auto 34%", banner=True),
        name_css(it["name"][0], T["name"][0], T["name"][1], flicker=True),
    ]
    return finish(T, css)


def finish(T, css):
    it = T["items"]
    v = it["pcard"][0]
    labels = {k: [list(it[k])] for k in ("frame", "pframe", "effect", "pcard", "name", "cur", "trail")}
    labels["banner"] = [list(it["pcard"])]
    return {
        "css": "\n".join(css),
        "curs": {it["cur"][0]: [cursor(T), 3, 3]},
        "trails": {it["trail"][0]: trail(T)},
        "labels": labels,
        "packs": {T["id"]: list(T["pack"])},
        "hero": {T["col"][0]: [f"bn-{v}", "Nouveau"]},
        "en": {**T["en"], "Nouveau": "New"},
    }


if __name__ == "__main__":
    # --img <dossier> : prépare d'abord les images peintes (dossier/<id>/{frame,card,garland}.png)
    src = sys.argv[sys.argv.index("--img") + 1] if "--img" in sys.argv else None
    only = [a for a in sys.argv[1:] if a in {t["id"] for t in THEMES}]
    for T in THEMES:
        if not only or T["id"] in only:
            if src and all(os.path.isfile(os.path.join(src, T["id"], n + ".png")) for n in ("frame", "card", "garland")):
                process_images(T, src)
            write(T["id"], "pack_seasons.py", build(T))
