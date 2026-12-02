"""Pack « Requin » v2 (collection requin) : tête de requin qui engloutit l'avatar, aileron, océan profond, bancs de requins. Écrit packs/shark-attack.js.

Créations originales. Lancer : .venv/Scripts/python.exe tools/pack_shark_attack.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack_kit_b import A, blob, ell, frame_css, lg, name_css, pfx_css, banner_css, pframe_css, pol, rg, sparkle, sprite, star, svg, write  # noqa: E402

OUT = "#0f2238"      # contour sombre teinté
G_TOP, G_MID, G_SH, G_HI = "#7fa0c2", "#5f83a8", "#35506f", "#bcd3e6"
BELLY, BELLY_SH = "#e9f2f8", "#b4c9d9"
GUM, CAV = "#b3324f", "#2a0a1b"
TOOTH, TOOTH_SH = "#fff8ea", "#cdbf9f"
SEA = "#1b78c0"


def tooth(cx, cy, r0, r1, ang, wd, w=1.8):
    """Dent radiale : base au rayon r0, pointe au rayon r1 (vers le centre de l'avatar)."""
    bx, by = pol(cx, cy, r0, ang)
    tx, ty = pol(cx, cy, r1, ang + 1.2)
    px, py = -math.sin(math.radians(ang)) * wd / 2, math.cos(math.radians(ang)) * wd / 2
    d = f"M{bx + px:.1f} {by + py:.1f}Q{(bx + tx) / 2 + px * .45:.1f} {(by + ty) / 2 + py * .45:.1f} {tx:.1f} {ty:.1f}Q{(bx + tx) / 2 - px * .45:.1f} {(by + ty) / 2 - py * .45:.1f} {bx - px:.1f} {by - py:.1f}Z"
    return blob(d, TOOTH, TOOTH_SH, OUT, w, dx=-.8, dy=-1)


def ring_seg(cx, cy, r0, r1, a0, a1):
    p = lambda r, a: "%.1f %.1f" % pol(cx, cy, r, a)
    return f"M{p(r0, a0)}A{r0} {r0} 0 0 1 {p(r0, a1)}L{p(r1, a1)}A{r1} {r1} 0 0 0 {p(r1, a0)}Z"


def annulus(cx, cy, r0, r1):
    return (f"M{cx - r1} {cy}a{r1} {r1} 0 1 0 {2 * r1} 0a{r1} {r1} 0 1 0 {-2 * r1} 0Z"
            f"M{cx - r0} {cy}a{r0} {r0} 0 1 1 {2 * r0} 0a{r0} {r0} 0 1 1 {-2 * r0} 0Z")


def bubble(x, y, r, d=0, dur=4, rise=-26):
    return (f'<g style="animation:rise {dur}s ease-in {-d}s infinite"><circle cx="{x}" cy="{y}" r="{r}" fill="#9be4ff" fill-opacity=".35" stroke="#e8fbff" stroke-width="{max(1, r * .28):.1f}"/>'
            f'<circle cx="{x - r * .35:.1f}" cy="{y - r * .35:.1f}" r="{r * .28:.1f}" fill="#fff"/></g>')


RISE = "<style>@keyframes rise{0%{transform:translateY(0);opacity:0}15%{opacity:1}85%{opacity:1}100%{transform:translateY(-34px);opacity:0}}@keyframes chomp{0%,100%{transform:translateY(0)}50%{transform:translateY(2.4px)}}</style>"

# ── Décoration d'avatar : la tête du requin engloutit l'avatar par le haut, deux rangées de dents
HEADGRAD = "<defs>" + lg("hg", [(0, "#9dbbd8"), (.55, "#6485ab"), (1, "#3d5b7e")]) + lg("jg", [(0, "#f3f8fb"), (1, "#a9c1d3")]) + "</defs>"
_head = ("M-10 76C-24 16 8 -26 50 -26C92 -26 124 16 110 76Q106 90 96 92L4 92Q-6 90 -10 76ZM3 50a47 47 0 1 0 94 0a47 47 0 1 0 -94 0Z")
_hi = "M6 40C2 10 22 -14 50 -17C32 -8 22 8 20 28C16 36 10 42 6 40Z"
FRAME = (HEADGRAD + RISE
         + f'<path d="{annulus(50, 50, 38.6, 49)}" fill="{CAV}" fill-rule="evenodd"/>'
         + f'<path d="{annulus(50, 50, 44, 49.5)}" fill="{GUM}" fill-rule="evenodd" opacity=".9"/>'
         # mâchoire du bas (qui claque doucement)
         + '<g style="animation:chomp 3.2s ease-in-out infinite">'
         + blob(ring_seg(50, 50, 47, 62, 24, 156), "url(#jg)", BELLY_SH, OUT, 3, hi="M26 78Q50 92 74 78Q50 86 26 78Z", dx=-1.5, dy=-2)
         + "".join(tooth(50, 50, 48, 39.5, a, 8.2) for a in (36, 52, 68, 82, 98, 112, 128, 144)) + "</g>"
         # tête
         + blob(_head, "url(#hg)", G_SH, OUT, 3.4, hi=_hi, hop=.42, dx=-3, dy=-3.4)
         + "".join(tooth(50, 50, 47.4, 39.6, a, 8.6) for a in range(-172, -2, 12))
         # branchies, narines, yeux
         + "".join(f'<path d="M{x} {y}q{s * 5} 7 {s * 1} 15" fill="none" stroke="{OUT}" stroke-width="2.4" stroke-linecap="round"/>' for x, y, s in
                   ((-2, 38, 1), (4, 36, 1), (10, 35, 1), (102, 38, -1), (96, 36, -1), (90, 35, -1)))
         + f'<ellipse cx="44" cy="-12" rx="2.3" ry="1.5" fill="{OUT}"/><ellipse cx="56" cy="-12" rx="2.3" ry="1.5" fill="{OUT}"/>'
         + "".join(f'<g transform="translate({x} 3)"><path d="M-{s * 9} -5Q{s * 1} -13 {s * 10} -2" fill="none" stroke="{OUT}" stroke-width="3.4" stroke-linecap="round"/>'
                   f'<ellipse rx="6.4" ry="5.2" fill="#0a1626" stroke="{OUT}" stroke-width="2"/><ellipse cx="-1.4" cy="-1.6" rx="2.2" ry="2" fill="#fff"/></g>'
                   for x, s in ((17, -1), (83, 1)))
         # accents : bulles qui montent, petit poisson avalé
         + bubble(104, 96, 4.2) + bubble(112, 80, 2.8, 1.5, 3.4) + bubble(-6, 100, 3.6, .8, 4.6)
         + f'<g {A("bob", 3, delay=.5)}><path d="M-2 112q7-7 14 0q-7 7-14 0ZM12 112l5-4v8Z" fill="#ffd36e" stroke="{OUT}" stroke-width="1.8" stroke-linejoin="round"/><circle cx="2" cy="111" r="1.2" fill="{OUT}"/></g>')

# ── Cadre de profil : bouche de requin (gencive + dents tout autour), tête qui dépasse en haut, aileron et bulles en bas à droite
def _t(x, y, a, w=11, h=13):
    d = f"M{-w / 2} 0Q{-w * .15} {h * .55} 0 {h}Q{w * .15} {h * .55} {w / 2} 0Z"
    return f'<g transform="translate({x} {y}) rotate({a})">' + blob(d, TOOTH, TOOTH_SH, OUT, 1.8, dx=-.8, dy=-1) + "</g>"


_BD = ("<defs>" + lg("bd", [(0, "#082a4a"), (1, "#1b78c0")]) + lg("bh", [(0, "#1b78c0"), (1, "#082a4a")]) + "</defs>")
_t0 = 18  # 3 × 24 = 72 : cases d'angle de 24, épaisseur 24 ; dents sur le bord intérieur
BORDER = (_BD
          + '<rect width="72" height="72" fill="none"/>'
          # haut / bas / gauche / droite : bande de gencive sombre + dents qui pointent vers le centre
          + '<rect x="24" y="0" width="24" height="15" fill="url(#bd)"/><rect x="24" y="57" width="24" height="15" fill="url(#bh)"/>'
          + '<rect x="0" y="24" width="15" height="24" fill="url(#bd)" transform="rotate(0)"/><rect x="57" y="24" width="15" height="24" fill="url(#bh)"/>'
          + f'<path d="M24 14.5h24M24 57.5h24M14.5 24v24M57.5 24v24" stroke="{OUT}" stroke-width="2.6"/>'
          + _t(36, 14, 0) + _t(36, 58, 180) + _t(14, 36, -90) + _t(58, 36, 90)
          + '<path d="M26 5q5 3 10 0t10 0M26 66q5-3 10 0t10 0" stroke="#7fd6ff" stroke-width="1.4" fill="none" opacity=".55" stroke-linecap="round"/>'
          # coins : bloc de roche corallienne + bulle
          + "".join(blob(f"M{x} {y}h24v24h-24Z", "#2a6aa0", "#0c3157", OUT, 2.4, hi=f"M{x + 3} {y + 3}h12v6h-12Z", hop=.3) +
                    f'<circle cx="{x + 12}" cy="{y + 12}" r="5" fill="#9be4ff" fill-opacity=".4" stroke="#e8fbff" stroke-width="1.6"/><circle cx="{x + 10}" cy="{y + 10}" r="1.6" fill="#fff"/>'
                    for x, y in ((0, 0), (48, 0), (0, 48), (48, 48))))
TOP = ("<defs>" + lg("th", [(0, "#9dbbd8"), (.6, "#6485ab"), (1, "#3d5b7e")]) + "</defs>" + RISE
       # aileron dorsal + tête de requin vue de face, mâchoire du haut qui retombe sur la carte
       + blob("M92 38C98 22 108 8 114 -2C120 10 128 26 134 40Z", "#7fa0c2", G_SH, OUT, 3, hi="M104 30C106 20 110 12 113 6C112 18 110 26 108 32Z")
       + blob("M6 66C0 38 40 22 112 22C184 22 224 38 218 66Q212 78 200 80L24 80Q12 78 6 66Z", "url(#th)", G_SH, OUT, 3.4, hi="M20 52C26 36 60 28 112 28C70 34 44 42 30 62Z", hop=.4)
       + f'<path d="M30 70h164" stroke="{CAV}" stroke-width="7" stroke-linecap="round"/><path d="M26 68q86 14 172 0" stroke="{GUM}" stroke-width="6" fill="none" opacity=".95"/>'
       + "".join(_t(x, 68 + 3 * math.sin(i * .9), 0, 11, 14) for i, x in enumerate(range(38, 190, 12)))
       + "".join(f'<g transform="translate({x} 46)"><path d="M-9 -7Q{s} -14 9 -3" fill="none" stroke="{OUT}" stroke-width="3.4" stroke-linecap="round" transform="scale({s} 1)"/><ellipse rx="6" ry="5" fill="#0a1626" stroke="{OUT}" stroke-width="2"/><circle cx="-1.4" cy="-1.6" r="1.9" fill="#fff"/></g>' for x, s in ((60, 1), (164, -1)))
       + f'<ellipse cx="108" cy="42" rx="2.6" ry="1.6" fill="{OUT}"/><ellipse cx="116" cy="42" rx="2.6" ry="1.6" fill="{OUT}"/>')
FIN_BOT = ("<defs>" + lg("fb", [(0, "#a9c4dc"), (1, "#4c6c8e")]) + "</defs>" + RISE
           + '<path d="M0 50q14-6 28 0t28 0t28 0t28 0" fill="none" stroke="#9be4ff" stroke-width="3.4" stroke-linecap="round" opacity=".8"/>'
           + blob("M26 52C32 34 46 18 62 6C64 22 72 40 82 52Z", "url(#fb)", G_SH, OUT, 3.2, hi="M36 46C40 34 48 24 56 16C54 28 50 38 48 46Z")
           + '<path d="M2 58q14-6 28 0t28 0t28 0t28 0" fill="none" stroke="#e8fbff" stroke-width="2.6" stroke-linecap="round" opacity=".7"/>'
           + bubble(96, 38, 5, 0) + bubble(8, 34, 3.6, 1.4, 3.6))

# ── Effet de profil : l'aileron fend la surface, un banc de requins tourne dans les profondeurs, puis calme bleu
def shark_def(i, col):
    """Requin vu de côté, tourné vers la droite, dessiné une seule fois (<use> ensuite) : boîte 100 × 50."""
    return (f'<g id="{i}" transform="translate(-50 -25)">'
            + blob("M52 8C54 2 58-6 64-10C68 -2 72 4 76 10Z", col[0], col[1], OUT, 3)
            + blob("M60 36C56 44 50 52 44 58C58 56 70 50 78 40Z", col[0], col[1], OUT, 3)
            + blob("M100 27C88 12 66 4 42 10C34 12 26 14 16 11L1-2C5 8 9 17 11 24C9 31 5 40 1 52L18 38C28 40 34 41 42 43C68 50 90 42 100 27Z", col[0], col[1], OUT, 3.2,
                   hi="M94 24C80 12 62 8 44 12C64 8 82 14 94 24Z", hop=.4)
            + blob("M98 28C86 40 66 46 44 43C66 40 84 36 98 28Z", BELLY, BELLY_SH, "none", 0, hop=0, dx=0, dy=0)
            + f'<path d="M72 17q3 5 0 10M77 17q3 5 0 10M82 18q3 4 0 8" fill="none" stroke="{OUT}" stroke-width="1.8" stroke-linecap="round"/>'
            + f'<circle cx="90" cy="22" r="2.4" fill="#0a1626" stroke="{OUT}" stroke-width="1"/><circle cx="89.4" cy="21.2" r=".9" fill="#fff"/>'
            + f'<path d="M100 28Q94 32 86 31" fill="none" stroke="{OUT}" stroke-width="1.8" stroke-linecap="round"/></g>')


def shark_use(i, x, y, s, rot=0, flip=False):
    return f'<use href="#{i}" transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({-s if flip else s} {s})"/>'


SCENE_KF = ("<style>@keyframes outro{0%,55%{opacity:1}80%,100%{opacity:0}}@keyframes finin{0%,70%{opacity:0}100%{opacity:1}}@keyframes lit{from{opacity:0}to{opacity:1}}@keyframes cross{0%{transform:translateX(-70px)}100%{transform:translateX(390px)}}"
            "@keyframes finout{0%,50%{opacity:1}62%,100%{opacity:0}}@keyframes school{0%{opacity:0}30%{opacity:1}100%{opacity:.5}}"
            "@keyframes rays{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(2deg)}}"
            "@keyframes dim{0%,45%{opacity:1}100%{opacity:.62}}@keyframes ripple{0%{transform:scale(.4);opacity:.9}100%{transform:scale(1.6);opacity:0}}</style>")
SCHOOL = "".join(shark_use("sa" if i % 2 else "sb", *pol(150, 168, r, a), s, rot=a + 90)
                 for i, (r, a, s) in enumerate(((98, -80, .55), (86, -20, .42), (100, 40, .6), (84, 100, .38), (96, 150, .5), (88, 205, .44))))
SCENE = ("<defs>" + shark_def("sa", (G_MID, G_SH)) + shark_def("sb", ("#6f93b6", "#3a5878")) + lg("wat", [(0, "#1d7fc4"), (.45, "#0c4a80"), (1, "#041a33")]) + lg("ray", [(0, "#bff3ff"), (1, "#bff3ff")]) + "</defs>" + RISE + SCENE_KF
         + '<g style="animation:outro 5s ease-in both">'
         + '<rect width="300" height="300" fill="url(#wat)" opacity=".86" style="animation:lit 1s ease-out both"/>'
         + '<g opacity=".16" fill="url(#ray)"><g style="transform-origin:150px 0;animation:rays 8s ease-in-out infinite"><path d="M70 0h30L40 300H-20Z"/><path d="M140 0h24L150 300H80Z"/><path d="M210 0h34L290 300H210Z"/></g></g>'
         + f'<g style="transform-origin:150px 168px;animation:school 3s ease-out 1s both"><g style="transform-origin:150px 168px;animation:spin 38s linear infinite">{SCHOOL}</g></g>'
         + '<path d="M0 36q19-8 38 0t38 0t38 0t38 0t38 0t38 0t38 0t38 0" fill="none" stroke="#bff3ff" stroke-width="4" stroke-linecap="round" opacity=".8"/>'
         + '<path d="M0 44q19-8 38 0t38 0t38 0t38 0t38 0t38 0t38 0t38 0" fill="none" stroke="#7fd6ff" stroke-width="2.4" stroke-linecap="round" opacity=".5"/>'
         + '<g style="animation:cross 3.6s cubic-bezier(.45,0,.6,1) .9s both"><g style="animation:finout 4.6s linear .9s both">'
         + '<path d="M-40 40q16-8 32-2" stroke="#e8fbff" stroke-width="3" fill="none" stroke-linecap="round" opacity=".7"/>'
         + blob("M0 40C6 26 16 10 30 -2C32 14 38 30 46 40Z", "#7fa0c2", G_SH, OUT, 3.2, hi="M9 34C13 24 19 15 25 8C25 18 22 28 20 36Z")
         + '<path d="M-6 44q10-6 24 0t26 0" stroke="#e8fbff" stroke-width="3.4" fill="none" stroke-linecap="round"/></g></g>'
         + "".join(bubble(x, y, r, d, 5 + d) for x, y, r, d in ((40, 250, 5, 0), (255, 260, 7, 1.7), (110, 280, 4, 3), (205, 230, 4.4, 2.2)))
         + '<path d="M0 300V268Q30 250 58 262Q80 270 100 284V300ZM300 300V262Q270 244 242 258Q222 268 206 286V300Z" fill="#071f38" stroke="#0b2d52" stroke-width="3"/>'
         + "</g>"
         + '<g opacity=".3"><g style="animation:finin 5s ease-out both">' + shark_use("sa", 244, 46, .5, -6) + bubble(270, 110, 5, 0) + bubble(282, 70, 3.4, 1.5) + "</g></g>")

# ── Bandeau : un grand requin blanc au centre, banc au loin, rayons de lumière, fond rocheux
BANNER = ("<defs>" + shark_def("bs", ("#2f6da3", "#1a4a7a")) + shark_def("bh", (G_TOP, G_SH)) + lg("sea", [(0, "#2a98d8"), (.5, "#0e5a96"), (1, "#05213f")]) + lg("ray2", [(0, "#d6f6ff"), (1, "#d6f6ff")]) + "</defs>" + RISE
          + "<style>@keyframes glide{0%{transform:translateX(-18px)}100%{transform:translateX(18px)}}@keyframes rays2{0%,100%{opacity:.14}50%{opacity:.3}}</style>"
          + '<rect width="800" height="240" fill="url(#sea)"/>'
          + '<g fill="url(#ray2)" style="animation:rays2 7s ease-in-out infinite"><path d="M150 0h46L90 240H0Z"/><path d="M330 0h40L290 240H200Z"/><path d="M520 0h50L610 240H500Z"/><path d="M690 0h40L800 240H720Z"/></g>'
          + '<path d="M0 22q25-9 50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0t50 0" fill="none" stroke="#d6f6ff" stroke-width="3" opacity=".6"/>'
          + "".join(shark_use("bs", x, y, s, r, f) for x, y, s, r, f in
                    ((70, 70, .42, -6, False), (150, 108, .3, 4, False), (700, 60, .4, 5, True), (640, 118, .28, -4, True), (40, 140, .24, 0, False), (760, 150, .26, 3, True)))
          + '<g style="animation:glide 9s ease-in-out infinite alternate">' + shark_use("bh", 400, 112, 2.9, -3) + "</g>"
          + "".join(bubble(x, y, r, d, 5 + d % 3) for x, y, r, d in ((246, 186, 6, 0), (262, 150, 4, 1.4), (560, 190, 7, 2), (578, 160, 4, .6), (90, 210, 5, 3), (720, 214, 6, 1)))
          + '<path d="M0 240V206Q60 186 120 206Q170 224 230 214V240ZM800 240V200Q730 182 670 204Q620 222 560 212V240Z" fill="#061f3a" stroke="#0a2c52" stroke-width="3"/>'
          + "".join(f'<path d="M{x} 240q-4-22 3-38q6 14 0 38M{x + 9} 240q4-18-1-32" fill="none" stroke="#1c6f6a" stroke-width="3.4" stroke-linecap="round"/>' for x in (22, 140, 654, 770)))

FIN_CUR = ('<g transform="rotate(-6 14 14)"><path d="M0 22Q9 21 14 22T28 22" fill="none" stroke="#e8fbff" stroke-width="3.4" stroke-linecap="round" transform="translate(0 1)"/>'
           '<path d="M5 22Q8 8 17 2Q18 14 24 22Z" fill="#6485ab" stroke="#0f2238" stroke-width="2.6" stroke-linejoin="round"/>'
           '<path d="M9 19Q11 11 16 6" fill="none" stroke="#bcd3e6" stroke-width="2" stroke-linecap="round"/>'
           '<path d="M1 25.5Q8 22 13 25.5T27 25" fill="none" stroke="#7fd6ff" stroke-width="2.2" stroke-linecap="round"/></g>')
BUB = sprite('<circle cx="10" cy="10" r="8" fill="COL" fill-opacity=".3" stroke="#0f4a7a" stroke-width="2.2"/><circle cx="10" cy="10" r="6.6" fill="none" stroke="#e8fbff" stroke-width="1.2"/><circle cx="7" cy="7" r="2.2" fill="#fff"/>')
TOOTH_SPR = sprite('<path d="M4 3Q10 9 10 18Q10 9 16 3Z" fill="#fff8ea" stroke="#0f2238" stroke-width="2" stroke-linejoin="round"/>')

CSS = [
    frame_css("rq-machoire", FRAME, "-26 -26 152 152", "#1b78c0bb"),
    pframe_css("rq-dents", BORDER, 24, 18, svg("<g transform=\"translate(0 14)\">" + TOP + "</g>", "0 0 224 98"), 104, 0, svg(FIN_BOT, "0 0 112 64"), 98, 56, "#1b78c0aa"),
    pfx_css("rq-aileron", SCENE),
    banner_css("rq-abysses", BANNER),
    name_css("rq-abyssal", "#d6f6ff", SEA, "#3fa9e8", "#1b78c0aa"),
]
PACK = {
    "css": "\n".join(CSS),
    "curs": {"rq-aileron": [FIN_CUR, 12, 4]},
    "trails": {"rq-bulles": {"sprites": [BUB.replace("COL", c) for c in ("#7fd6ff", "#bff3ff", "#3fa9e8")] + [TOOTH_SPR],
                             "size": [6, 13], "vx": [-.15, .15], "vy": [-.35, -.1], "life": [500, 900]}},
    "labels": {"frame": [["rq-machoire", "Mâchoire de requin"]], "pframe": [["rq-dents", "Les dents du récif"]],
               "effect": [["rq-aileron", "Aileron en approche"]], "banner": [["rq-abysses", "Le grand bleu"]],
               "name": [["rq-abyssal", "Bleu abyssal"]], "cur": [["rq-aileron", "Aileron"]], "trail": [["rq-bulles", "Bulles"]]},
    "packs": {"shark-attack": ["Requin", "Mâchoire, aileron, océan profond et bancs de requins."]},
    "hero": {"requin": ["bn-rq-abysses", "Nouveau"]},
    "en": {"Mâchoire de requin": "Shark jaws", "Les dents du récif": "Reef teeth", "Aileron en approche": "Fin approaching", "Le grand bleu": "The deep blue",
           "Bleu abyssal": "Abyssal blue", "Aileron": "Shark fin", "Bulles": "Bubbles", "Nouveau": "New",
           "Mâchoire, aileron, océan profond et bancs de requins.": "Jaws, fin, deep ocean and schools of sharks."},
}

if __name__ == "__main__":
    write("shark-attack", "pack_shark_attack.py", PACK)
