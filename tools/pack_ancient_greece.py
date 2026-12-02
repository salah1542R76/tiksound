"""Pack « Grèce antique » (collection grece) : couronne de lauriers, temple de marbre, Olympe et éclair d'or, Acropole, trident, olivier.
Écrit packs/ancient-greece.js. Créations originales. Lancer : .venv/Scripts/python.exe tools/pack_ancient_greece.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack_kit_b import A, blob, border9, ell, frame_css, lg, name_css, pfx_css, banner_css, pframe_css, pol, rg, sparkle, sprite, svg, write  # noqa: E402

OUT = "#4a3414"          # contour brun doré
OUTB = "#0a2147"         # contour bleu égéen
GOLD, GOLD_SH, GOLD_HI = "#ffd45c", "#c98e18", "#fff3b0"
MARB, MARB_SH = "#f7f2e6", "#cfc4a8"
AEG, AEG_D = "#1f6ab5", "#0a2b57"
OLIVE, OLIVE_D = "#8aa044", "#4f6420"
KF = ("<style>@keyframes flutter{0%{transform:rotate(-5deg)}100%{transform:rotate(6deg)}}@keyframes pulse{0%,100%{opacity:.55}50%{opacity:1}}"
      "@keyframes sway3{0%{transform:rotate(-3deg)}100%{transform:rotate(3deg)}}</style>")
GRAD = "<defs>" + lg("gold", [(0, "#fff0a0"), (.5, "#ffd45c"), (1, "#d99a1c")]) + lg("col", [(0, "#cfc4a8"), (.28, "#fffaf0"), (.6, "#f1e8d2"), (1, "#c4b894")], 0, 0, 1, 0) \
    + lg("mar", [(0, "#fffaf0"), (1, "#e2d6b8")]) + "</defs>"


def leaf_def(i, base, shade):
    return (f'<g id="{i}">' + blob("M0 0C3-6 12-7 18 0C12 7 3 6 0 0Z", base, shade, OUT, 2.2, hi="M3 -1C7-4 12-4 15-1C11-2 7-2 3-1Z", hop=.6, dx=-1, dy=-1.2)
            + '<path d="M2 0H15" stroke="#9a6a10" stroke-width=".9" stroke-linecap="round"/></g>')


def vein(x, y, d, w=1):
    return f'<path d="M{x} {y}{d}" stroke="#a89c80" stroke-width="{w}" fill="none" opacity=".5" stroke-linecap="round"/>'


def column(cx, top, w, h):
    """Colonne cannelée : chapiteau, fût (dégradé en cylindre), base. Demande le dégradé #col."""
    s = h - 14
    flutes = "".join(f'<path d="M{cx + k * w * .22:.1f} {top + 9}V{top + 9 + s}" stroke="#a89c80" stroke-width="1.2" opacity=".7"/>' for k in (-1, 0, 1))
    return (f'<rect x="{cx - w / 2:.1f}" y="{top + 7}" width="{w}" height="{s}" fill="url(#col)" stroke="{OUT}" stroke-width="2.2"/>' + flutes
            + f'<path d="M{cx - w * .62:.1f} {top + 7}Q{cx} {top + 12} {cx + w * .62:.1f} {top + 7}L{cx + w * .55:.1f} {top + 3}H{cx - w * .55:.1f}Z" fill="{MARB}" stroke="{OUT}" stroke-width="2.2" stroke-linejoin="round"/>'
            + f'<rect x="{cx - w * .78:.1f}" y="{top - 1}" width="{w * 1.56:.1f}" height="5" rx="1" fill="{MARB}" stroke="{OUT}" stroke-width="2.2"/>'
            + f'<rect x="{cx - w * .7:.1f}" y="{top + h - 8}" width="{w * 1.4:.1f}" height="8" rx="1.5" fill="{MARB}" stroke="{OUT}" stroke-width="2.2"/>')


def olive_sprig(tf="", n=6, length=40, curve=-.5):
    leaves = ""
    for i in range(n):
        t = (i + 1) / (n + 1)
        x, y = length * t, curve * length * t * t
        leaves += f'<use href="#ol" transform="translate({x:.1f} {y:.1f}) rotate({-48 if i % 2 else 48 + 0}) scale({1.05 - t * .3:.2f})"/>'
    leaves += f'<use href="#ol" transform="translate({length:.1f} {curve * length:.1f}) rotate(-20) scale(.8)"/>'
    return f'<g transform="{tf}"><path d="M0 0Q{length * .5:.1f} {curve * length * .2:.1f} {length} {curve * length:.1f}" fill="none" stroke="{OUT}" stroke-width="3.6" stroke-linecap="round"/><path d="M0 0Q{length * .5:.1f} {curve * length * .2:.1f} {length} {curve * length:.1f}" fill="none" stroke="#7a5a1c" stroke-width="1.6" stroke-linecap="round"/>{leaves}</g>'


OLIVE_DEF = "<defs>" + leaf_def("ol", OLIVE, OLIVE_D).replace(OUT, "#2c3a10") + "</defs>"

# ── Décoration d'avatar : couronne de lauriers dorée qui ceint le haut de l'avatar, ruban égéen
def wreath():
    out = "<defs>" + leaf_def("la", "url(#gold)", GOLD_SH) + leaf_def("lb", "#f0b83a", "#b07a14") + "</defs>"
    r = 46
    for sgn, a0, a1 in ((1, 152, 268), (-1, 28, -88)):
        p0, p1 = pol(50, 50, r, a0), pol(50, 50, r, a1)
        d = f"M{p0[0]:.1f} {p0[1]:.1f}A{r} {r} 0 0 {1 if sgn > 0 else 0} {p1[0]:.1f} {p1[1]:.1f}"
        out += f'<path d="{d}" fill="none" stroke="{OUT}" stroke-width="5.4" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#9a6a1a" stroke-width="2.4" stroke-linecap="round"/>'
        n = 11
        for i in range(n):
            a = a0 + (a1 - a0) * i / (n - 1)
            x, y = pol(50, 50, r, a)
            tang = a + 90 * sgn          # direction de croissance (vers le haut de la couronne)
            s = 1.15 - .25 * (i / n) * 0
            for side, ang, ref in ((1, -42, "la"), (-1, 42, "lb")):
                out += f'<use href="#{ref}" transform="translate({x:.1f} {y:.1f}) rotate({tang + ang * sgn:.0f}) scale({s * (1.1 if side > 0 else .92):.2f})"/>'
    return out


FRAME = (GRAD + KF + wreath()
         # gemme au sommet, baies, ruban
         + blob("M50 -9L56 -3L50 5L44 -3Z", "#5fb0ff", "#1f6ab5", OUTB, 2.2, hi="M48 -6L50 -2L46 -3Z", hop=.8) + blob("M43 -4Q50 -1 57 -4L57 1Q50 5 43 1Z", GOLD, GOLD_SH, OUT, 1.8)
         + f'<g style="transform-origin:94px 72px;animation:flutter 3.4s ease-in-out infinite alternate">'
         + blob("M94 70C98 78 100 92 94 106L99 103L104 108C106 96 102 80 98 68Z", "#2a7fd8", "#0f4c8a", OUTB, 2.2, hi="M96 76C98 84 98 94 96 100", hop=.35)
         + blob("M90 72C90 82 86 96 78 104L85 104L88 110C94 98 96 84 94 72Z", "#1f6ab5", "#0a3a78", OUTB, 2.2) + "</g>"
         + blob("M85 66Q94 60 102 66Q104 72 98 76Q92 74 88 76Q82 72 85 66Z", "#3b8fe8", "#0f4c8a", OUTB, 2.4, hi="M86 66Q92 63 98 65", hop=.5)
         + f'<circle cx="94" cy="71" r="4.6" fill="{GOLD}" stroke="{OUT}" stroke-width="2"/>'
         + "".join(f'<circle cx="{x}" cy="{y}" r="2.4" fill="#f4eed8" stroke="{OUT}" stroke-width="1.4"/>' for x, y in ((50, -2), (6, 66)))
         + sparkle(-14, 20, 4.4, "#fff3b0", .2, 2.6, OUT) + sparkle(116, 24, 3.6, "#fff3b0", 1.2, 3, OUT) + sparkle(110, 108, 3, "#fff", .6, 2.4))

# ── Cadre de profil : marbre veiné et frise à méandres tout autour, fronton de temple et colonnes en haut, amphore en bas à droite
_key = lambda x, y: f'<path d="M{x} {y + 12}H{x + 5}V{y}H{x + 19}V{y + 8}H{x + 11}V{y + 4}H{x + 14}M{x + 19} {y + 12}H{x + 24}" fill="none" stroke="{AEG}" stroke-width="2.6" stroke-linecap="square"/>'
_edge = (f'<rect x="24" y="0" width="24" height="24" fill="url(#mar)"/><rect x="24" y="0" width="24" height="3.4" fill="{GOLD}"/><rect x="24" y="20.6" width="24" height="3.4" fill="{GOLD}"/>'
         f'<path d="M24 3.4H48M24 20.6H48" stroke="{OUT}" stroke-width="1.6"/>' + _key(24, 6) + vein(26, 22, "q8-4 14 0", 1) + vein(34, 3.6, "q6 2 12 0", .8))
_corner = (blob("M0 0h24v24h-24Z", "#fffaf0", MARB_SH, OUT, 2.6, hi="M3 3h14v4h-14Z", hop=.5) + f'<rect x="5" y="5" width="14" height="14" fill="{AEG}" stroke="{OUT}" stroke-width="1.8"/>'
           + f'<circle cx="12" cy="12" r="4.6" fill="{GOLD}" stroke="{OUT}" stroke-width="1.6"/><circle cx="12" cy="12" r="1.6" fill="{AEG_D}"/>')
BORDER = GRAD + border9(_edge, _corner)
_trig = "".join(f'<path d="M{x} 49h2M{x + 4} 49h2M{x + 8} 49h2" stroke="{OUT}" stroke-width="1.6"/>' for x in range(30, 190, 20))
TOP = (GRAD + KF
       + "".join(column(x, 54, 15, 46) for x in (34, 66, 98, 130, 162, 194)).replace("%", "%")
       + blob("M10 54H214V44H10Z", "url(#mar)", MARB_SH, OUT, 2.8) + _trig
       + blob("M6 44L112 3L218 44Z", "url(#mar)", MARB_SH, OUT, 3, hi="M14 42L108 6", hop=.0)
       + f'<path d="M26 40L112 11L198 40Z" fill="{AEG}" stroke="{OUT}" stroke-width="2"/><path d="M60 40L112 20L164 40Z" fill="{AEG_D}" opacity=".5"/>'
       + f'<g {A("pulse", 3.6)}><circle cx="112" cy="33" r="9" fill="{GOLD}" stroke="{OUT}" stroke-width="2"/>' + "".join(f'<path d="M112 33L{112 + 15 * math.cos(math.radians(a)):.1f} {33 + 15 * math.sin(math.radians(a)):.1f}" stroke="{GOLD}" stroke-width="2.2" stroke-linecap="round"/>' for a in range(-180, 1, 30)) + "</g>"
       + blob("M106 5Q112-6 118 5Q112 9 106 5Z", GOLD, GOLD_SH, OUT, 1.8) + blob("M4 46Q10 38 16 46Q10 50 4 46Z", GOLD, GOLD_SH, OUT, 1.8) + blob("M208 46Q214 38 220 46Q214 50 208 46Z", GOLD, GOLD_SH, OUT, 1.8))
BOT = (GRAD + OLIVE_DEF
       + blob("M20 14C12 18 14 26 18 30C8 40 10 60 24 70H40C54 60 56 40 46 30C50 26 52 18 44 14Z", "url(#mar)", MARB_SH, OUT, 2.8, hi="M18 34C14 46 16 58 22 66", hop=.45)
       + f'<path d="M12 44H52" stroke="{OUT}" stroke-width="6"/><path d="M12 44H52" stroke="{AEG}" stroke-width="3"/>' + f'<path d="M14 44h4v-2h4v2h4v-2h4v2h4v-2h4v2h4" stroke="{GOLD}" stroke-width="1.2" fill="none"/>'
       + blob("M18 10H46L44 15H20Z", GOLD, GOLD_SH, OUT, 2.2)
       + f'<path d="M20 22Q4 22 8 38Q10 46 16 36" fill="none" stroke="{OUT}" stroke-width="5" stroke-linecap="round"/><path d="M20 22Q4 22 8 38Q10 46 16 36" fill="none" stroke="{MARB}" stroke-width="2.2" stroke-linecap="round"/>'
       + f'<path d="M44 22Q60 22 56 38Q54 46 48 36" fill="none" stroke="{OUT}" stroke-width="5" stroke-linecap="round"/><path d="M44 22Q60 22 56 38Q54 46 48 36" fill="none" stroke="{MARB}" stroke-width="2.2" stroke-linecap="round"/>'
       + olive_sprig("translate(26 70) rotate(-8)", 4, 36, .35))

# ── Effet de profil : des colonnes de marbre s'élèvent, un éclair d'or fend le ciel, l'olivier se balance, puis lueur calme de fin de journée
SCENE_KF = ("<style>@keyframes outro{0%,55%{opacity:1}80%,100%{opacity:0}}@keyframes finin{0%,70%{opacity:0}100%{opacity:1}}@keyframes lit{from{opacity:0}to{opacity:1}}@keyframes rise{from{transform:translateY(300px)}to{transform:none}}"
            "@keyframes bolt{0%,100%{opacity:0}4%,12%{opacity:1}8%{opacity:.2}20%{opacity:0}}@keyframes flash{0%,100%{opacity:0}4%,12%{opacity:.5}8%{opacity:.1}24%{opacity:0}}"
            "@keyframes dimg{0%,55%{opacity:1}100%{opacity:.7}}@keyframes glow2{0%,100%{opacity:.5}50%{opacity:.9}}</style>")
SCENE = (GRAD + KF + SCENE_KF + OLIVE_DEF + "<defs>" + lg("sky", [(0, "#0a2b57"), (.55, "#2a63a8"), (1, "#f2b866")]) + rg("sun", [(0, "#fff3b0", 1), (1, "#ffc94d", 0)]) + "</defs>"
         + '<g style="animation:outro 5s ease-in both"><rect width="300" height="300" fill="url(#sky)" opacity=".82" style="animation:lit 1s ease-out both"/>'
         + '<circle cx="150" cy="270" r="150" fill="url(#sun)" style="animation:glow2 5s ease-in-out infinite"/>'
         + '<g fill="#fff" opacity=".55"><ellipse cx="80" cy="60" rx="46" ry="12"/><ellipse cx="108" cy="52" rx="30" ry="12"/><ellipse cx="230" cy="100" rx="40" ry="10"/><ellipse cx="206" cy="94" rx="24" ry="10"/></g>'
         + '<rect width="300" height="300" fill="#fff3b0" style="animation:flash 6s linear 1.2s both"/>'
         + '<g style="animation:bolt 6s linear 1.2s both"><path d="M214 -10L180 62L204 66L156 150L178 154L132 232" fill="none" stroke="#ffc94d" stroke-width="14" stroke-linejoin="round" opacity=".45"/>'
         + '<path d="M214 -10L180 62L204 66L156 150L178 154L132 232" fill="none" stroke="#fff" stroke-width="4.4" stroke-linejoin="round"/></g>'
         + '<g style="animation:rise 1.4s cubic-bezier(.2,.9,.2,1) .35s both">' + column(24, 84, 24, 220) + "</g>"
         + '<g style="animation:rise 1.4s cubic-bezier(.2,.9,.2,1) .6s both">' + column(276, 70, 28, 240) + "</g>"
         + '<g style="animation:rise 1.4s cubic-bezier(.2,.9,.2,1) .85s both">' + column(250, 150, 18, 160) + "</g>"
         + '<g style="animation:rise 1.4s cubic-bezier(.2,.9,.2,1) 1.1s both">' + column(52, 190, 14, 120) + "</g>"
         + f'<g style="transform-origin:300px 300px;animation:sway3 5s ease-in-out infinite alternate">{olive_sprig("translate(296 286) rotate(200)", 6, 70, -.3)}</g>'
         + f'<g style="transform-origin:0 300px;animation:sway3 6s ease-in-out infinite alternate">{olive_sprig("translate(0 292) rotate(-18)", 6, 70, .3)}</g>'
         + '<path d="M0 300V282Q70 266 150 280T300 276V300Z" fill="#2a3a14" opacity=".9"/>'
         + "".join(sparkle(x, y, s, "#fff3b0", i * .6, 3, None) for i, (x, y, s) in enumerate(((120, 200, 3), (180, 150, 2.6), (90, 120, 2.4), (210, 230, 3))))
         + "</g>"
         + '<g opacity=".3"><g style="animation:finin 5s ease-out both">' + column(280, 20, 14, 130) + olive_sprig("translate(296 150) rotate(200)", 5, 46, -.3) + sparkle(220, 26, 3, "#fff3b0", .3, 3) + "</g></g>")

# ── Bandeau : l'Acropole au coucher du soleil, mer Égée, cyprès et oliviers
def temple(cx, base, w=140):
    n, h = 8, 44
    x0 = cx - w / 2
    out = (blob(f"M{x0 - 14} {base}H{x0 + w + 14}V{base - 6}H{x0 - 14}Z", "url(#mar)", MARB_SH, OUT, 2.4) + blob(f"M{x0 - 8} {base - 6}H{x0 + w + 8}V{base - 11}H{x0 - 8}Z", "url(#mar)", MARB_SH, OUT, 2.4))
    for i in range(n):
        out += column(x0 + 8 + i * (w - 16) / (n - 1), base - 11 - h, 11, h)
    out += blob(f"M{x0 - 4} {base - 11 - h}H{x0 + w + 4}V{base - 11 - h - 9}H{x0 - 4}Z", "url(#mar)", MARB_SH, OUT, 2.4)
    out += blob(f"M{x0 - 10} {base - 20 - h}L{cx} {base - 46 - h}L{x0 + w + 10} {base - 20 - h}Z", "url(#mar)", MARB_SH, OUT, 2.8, hi=f"M{x0} {base - 22 - h}L{cx - 4} {base - 42 - h}", hop=0)
    out += f'<path d="M{cx - 40} {base - 24 - h}L{cx} {base - 38 - h}L{cx + 40} {base - 24 - h}Z" fill="{AEG}" opacity=".85"/>'
    return out


def cypress(x, y, h, w):
    return blob(f"M{x} {y}C{x - w} {y - h * .3:.1f} {x - w * .8:.1f} {y - h * .8:.1f} {x} {y - h}C{x + w * .8:.1f} {y - h * .8:.1f} {x + w} {y - h * .3:.1f} {x} {y}Z", "#3a5a28", "#1f3414", "#142208", 2.4, hi=f"M{x - w * .5:.1f} {y - h * .3:.1f}Q{x - w * .5:.1f} {y - h * .7:.1f} {x} {y - h * .92:.1f}", hop=.2)


def olive_tree(x, y, s=1):
    return (f'<g transform="translate({x} {y}) scale({s})">' + blob("M-6 0C-4-14 -12-24 -6-36C-2-28 2-22 4-14C6-22 12-26 14-34C16-22 10-12 8 0Z", "#6b4a22", "#3e2a10", "#2a1a08", 2.4)
            + "".join(ell(cx, cy, rx, ry, "#8aa044", "#4f6420", "#2c3a10", 2.2) for cx, cy, rx, ry in ((-8, -42, 18, 11), (14, -48, 18, 12), (4, -58, 16, 10), (28, -38, 12, 8), (-24, -34, 11, 8))) + "</g>")


BANNER = (GRAD + OLIVE_DEF + KF + "<defs>" + lg("sk", [(0, "#1b3f7a"), (.4, "#6a6aa8"), (.7, "#f08a5a"), (1, "#ffd079")]) + rg("sun", [(0, "#fff6c0", 1), (.4, "#ffd079", .7), (1, "#ff9a4a", 0)])
          + lg("sea", [(0, "#2a8ad0"), (1, "#0a2b57")]) + lg("hill", [(0, "#c9a86a"), (1, "#8a6a34")]) + "</defs>"
          + '<rect width="800" height="240" fill="url(#sk)"/><circle cx="500" cy="150" r="130" fill="url(#sun)"/><circle cx="500" cy="150" r="34" fill="#fff6c0"/>'
          + '<g fill="#fff" opacity=".45"><ellipse cx="120" cy="50" rx="70" ry="9"/><ellipse cx="640" cy="40" rx="90" ry="10"/><ellipse cx="330" cy="30" rx="50" ry="7"/></g>'
          + '<path d="M0 240V176Q100 160 190 172T330 168L330 240Z" fill="#1d4a82" opacity=".0"/>'
          + '<rect x="560" y="168" width="240" height="72" fill="url(#sea)"/>' + "".join(f'<path d="M{580 + i * 40} {178 + (i % 3) * 18}h22" stroke="#ffe9b0" stroke-width="2" stroke-linecap="round" {A("pulse", 3 + i % 3, delay=i * .4)}/>' for i in range(6))
          + blob("M650 160h36L680 172H656Z", "#7a4a22", "#4a2a10", "#2a1a08", 2) + blob("M668 158V120L690 156Z", "#fffaf0", MARB_SH, OUT, 2) + blob("M664 158V132L648 156Z", "#f4ddb0", "#d8b878", OUT, 2)
          + "".join(f'<path d="M{x} {y}q4-5 8 0q4-5 8 0" stroke="#2a1a3a" stroke-width="2" fill="none" stroke-linecap="round" {A("pulse", 2 + i, delay=i * .5)}/>' for i, (x, y) in enumerate(((210, 70), (240, 54), (600, 80), (640, 66))))
          + blob("M130 240Q250 120 400 118Q550 120 680 240Z", "url(#hill)", "#6a4a1c", "#3a2808", 3, hi="M170 220Q260 140 380 128Q300 150 220 226Z", hop=.3)
          + temple(400, 134, 150)
          + cypress(140, 220, 120, 16) + cypress(168, 226, 90, 12) + cypress(110, 232, 80, 11) + olive_tree(690, 226, 1.4) + olive_tree(760, 232, 1.0) + olive_tree(60, 236, .9)
          + '<path d="M0 240V218Q120 206 260 226T520 224T800 214V240Z" fill="#33481a" stroke="#222f10" stroke-width="3"/>'
          + olive_sprig("translate(330 236) rotate(-12)", 5, 50, -.4).replace("ol", "ol") + olive_sprig("translate(470 238) rotate(192)", 5, 50, .4))

TRIDENT_CUR = ('<g transform="rotate(38 14 14)"><path d="M14 27V9" stroke="#4a3414" stroke-width="5.4" stroke-linecap="round"/><path d="M14 27V9" stroke="#ffd45c" stroke-width="2.6" stroke-linecap="round"/>'
               '<path d="M6 4Q6 12 14 12Q22 12 22 4" fill="none" stroke="#4a3414" stroke-width="5.4" stroke-linecap="round"/><path d="M6 4Q6 12 14 12Q22 12 22 4" fill="none" stroke="#ffd45c" stroke-width="2.6" stroke-linecap="round"/>'
               '<path d="M14 12V3" stroke="#4a3414" stroke-width="5.4" stroke-linecap="round"/><path d="M14 12V3" stroke="#ffd45c" stroke-width="2.6" stroke-linecap="round"/>'
               '<path d="M14 .4L17.6 5.4H10.4Z" fill="#ffd45c" stroke="#4a3414" stroke-width="1.8" stroke-linejoin="round"/><path d="M6 1.4L9 6H3Z" fill="#ffd45c" stroke="#4a3414" stroke-width="1.8" stroke-linejoin="round"/>'
               '<path d="M22 1.4L25 6H19Z" fill="#ffd45c" stroke="#4a3414" stroke-width="1.8" stroke-linejoin="round"/><path d="M12.6 14V24" stroke="#fff6c0" stroke-width="1.1" stroke-linecap="round"/></g>')
LEAF = sprite('<path d="M2 18C2 8 9 2 18 2C18 12 12 18 2 18Z" fill="COL" stroke="#2c3a10" stroke-width="1.8" stroke-linejoin="round"/><path d="M4 16L14 6" stroke="#e8f0b8" stroke-width="1.3" stroke-linecap="round"/>')
SHARD = sprite('<circle cx="10" cy="10" r="9.6" fill="#ffd45c" opacity=".3"/><path d="M10 1.6L12.3 7.7 18.4 10 12.3 12.3 10 18.4 7.7 12.3 1.6 10 7.7 7.7Z" fill="#fff3b0" stroke="#8a5a0a" stroke-width="1.8" stroke-linejoin="round"/>')

CSS = [
    frame_css("gr-laurier", FRAME, "-26 -26 152 152", "#ffd45caa"),
    pframe_css("gr-temple", BORDER, 24, 18, svg(TOP, "0 0 224 104"), 104, 0, svg(BOT, "0 0 64 80"), 56, 70, "#ffd45c66"),
    pfx_css("gr-olympe", SCENE),
    banner_css("gr-acropole", BANNER),
    name_css("gr-or", "#ffe9a0", "#8a5a0a", "#ffc94d", "#ffc94d88"),
]
PACK = {
    "css": "\n".join(CSS),
    "curs": {"gr-trident": [TRIDENT_CUR, 4, 3]},
    "trails": {"gr-olivier": {"sprites": [LEAF.replace("COL", c) for c in (OLIVE, "#b6c864", "#6a8230")] + [SHARD],
                              "size": [7, 13], "vx": [-.2, .2], "vy": [-.2, .15], "life": [500, 850]}},
    "labels": {"frame": [["gr-laurier", "Couronne de lauriers"]], "pframe": [["gr-temple", "Temple de marbre"]],
               "effect": [["gr-olympe", "Colère de l'Olympe"]], "banner": [["gr-acropole", "L'Acropole au couchant"]],
               "name": [["gr-or", "Or antique"]], "cur": [["gr-trident", "Trident doré"]], "trail": [["gr-olivier", "Feuilles d'olivier"]]},
    "packs": {"ancient-greece": ["Grèce antique", "Lauriers dorés, temple de marbre, éclair de l'Olympe, Acropole et oliviers."]},
    "hero": {"grece": ["bn-gr-acropole", "Nouveau"]},
    "en": {"Couronne de lauriers": "Laurel wreath", "Temple de marbre": "Marble temple", "Colère de l'Olympe": "Wrath of Olympus",
           "L'Acropole au couchant": "The Acropolis at sunset", "Or antique": "Ancient gold", "Trident doré": "Golden trident",
           "Feuilles d'olivier": "Olive leaves", "Nouveau": "New",
           "Lauriers dorés, temple de marbre, éclair de l'Olympe, Acropole et oliviers.": "Golden laurels, a marble temple, a bolt from Olympus, the Acropolis and olive trees."},
}

if __name__ == "__main__":
    write("ancient-greece", "pack_ancient_greece.py", PACK)
