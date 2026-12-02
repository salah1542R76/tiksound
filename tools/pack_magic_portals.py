"""Pack « Portails et champilunes » v2 (collection portails) : anneau de portail néon, chapeau de magicien, champignons lumineux, boule de cristal.
Écrit packs/magic-portals.js. Créations originales. Lancer : .venv/Scripts/python.exe tools/pack_magic_portals.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack_kit_b import A, blob, ell, border9, frame_css, lg, name_css, pfx_css, banner_css, pframe_css, pol, rg, sparkle, sprite, svg, write  # noqa: E402

PINK, PINK_D, BLUE, MINT, GOLD = "#ff5fd8", "#b3158a", "#4fc8ff", "#6df0c8", "#ffd978"
OUT = "#1d0b3d"
KF = ("<style>@keyframes pulse{0%,100%{opacity:.6}50%{opacity:1}}@keyframes spin2{to{transform:rotate(-1turn)}}@keyframes hover{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}</style>")
DEFS = "<defs>" + lg("hat", [(0, "#6a3fd0"), (1, "#2c1470")]) + lg("tube", [(0, "#ffd0f4"), (.4, "#ff5fd8"), (1, "#b3158a")]) + rg("pg", [(0, "#fff", .95), (.35, "#ff9bea", .8), (.7, "#7a3cff", .55), (1, "#2a0e6a", 0)]) + "</defs>"


def tube(cx, cy, r, w, spin=True):
    """Anneau de portail néon : halo, tube sombre, tube rose dégradé, reflet blanc, runes qui tournent."""
    t = f"M{cx - r} {cy}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0Z"
    return (f'<path d="{t}" fill="none" stroke="{PINK}" stroke-width="{w + 8}" opacity=".32"/>'
            f'<path d="{t}" fill="none" stroke="{OUT}" stroke-width="{w + 4.4}"/><path d="{t}" fill="none" stroke="url(#tube)" stroke-width="{w}"/>'
            f'<path d="M{cx - r * .78:.1f} {cy - r * .55:.1f}A{r} {r} 0 0 1 {cx + r * .1:.1f} {cy - r:.1f}" fill="none" stroke="#fff" stroke-width="{w * .22:.1f}" stroke-linecap="round" opacity=".85"/>'
            + (f'<g style="transform-origin:{cx}px {cy}px;animation:spin 40s linear infinite" fill="none">'
               + "".join(f'<circle cx="{pol(cx, cy, r, a)[0]:.1f}" cy="{pol(cx, cy, r, a)[1]:.1f}" r="{w * .16:.1f}" fill="#fff" opacity=".9"/>' for a in range(15, 360, 45)) + "</g>" if spin else ""))


def swirl(cx, cy, r):
    """Intérieur du portail : lueur et spirale qui tourne."""
    arms = "".join(f'<path d="M{cx} {cy}C{cx + r * .3:.1f} {cy - r * .5:.1f} {cx + r * .8:.1f} {cy - r * .4:.1f} {cx + r * .85:.1f} {cy}" fill="none" stroke="{c}" stroke-width="{r * .09:.1f}" stroke-linecap="round" transform="rotate({a} {cx} {cy})" opacity=".75"/>'
                   for a, c in ((0, "#fff"), (120, BLUE), (240, MINT)))
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#pg)"/><g style="transform-origin:{cx}px {cy}px;animation:spin 7s linear infinite">{arms}</g>')


def hat(tf=""):
    """Chapeau de magicien, base du bord en (0,0), pointe courbée vers la droite."""
    return (f'<g transform="{tf}">'
            + blob("M-38 0C-38 -8 38 -8 38 0C38 9 -38 9 -38 0Z", "#4a2aa8", "#241060", OUT, 3, hi="M-32 -2C-20 -6 10 -7 28 -4C8 -4 -18 -2 -32 -2Z", hop=.4)
            + blob("M-22 -2C-20 -16 -12 -30 0 -44C6 -48 20 -48 28 -38C22 -40 16 -36 14 -30C20 -18 26 -8 24 -2C8 4 -10 4 -22 -2Z", "url(#hat)", "#1c0c55", OUT, 3.2,
                   hi="M-17 -5C-15 -17 -8 -28 0 -40C-6 -28 -9 -16 -9 -4Z", hop=.4)
            + blob("M-22 -4C-8 2 12 2 24 -4L25 -11C10 -5 -10 -5 -23 -11Z", GOLD, "#d49a1c", OUT, 2.4)
            + blob("M-4 -10h8v7h-8Z", "#fff3b0", "#e0a82a", OUT, 1.8) + '<rect x="-1.4" y="-8" width="2.8" height="3.6" fill="#7a4a06"/>'
            + sparkle(-6, -22, 3.4, "#fff", .2, 2.6) + sparkle(6, -34, 2.6, "#ffe7a0", 1, 3) + sparkle(-12, -12, 2, "#fff", .6, 2.2)
            + f'<path d="M26 -40l2.4 5 5.2.8-3.8 3.6 1 5.2-4.8-2.6-4.8 2.6 1-5.2-3.8-3.6 5.2-.8z" fill="{GOLD}" stroke="{OUT}" stroke-width="1.6" stroke-linejoin="round" transform="translate(-1 -2)"/></g>')


def mush_def(i, cap, capsh, spot="#fff"):
    return (f'<g id="{i}">' + f'<ellipse cx="0" cy="4" rx="16" ry="7" fill="{cap}" opacity=".3"/>'
            + blob("M-5 -2Q-6 8 -9 14H9Q6 8 5 -2Z", "#fff0e0", "#d9b9a8", OUT, 2.4)
            + blob("M-17 0C-17 -17 -5 -24 0 -24C5 -24 17 -17 17 0Q0 6 -17 0Z", cap, capsh, OUT, 3, hi="M-12 -6C-11 -14 -5 -19 0 -20C-6 -15 -8 -9 -9 -3Z", hop=.55)
            + f'<circle cx="-7" cy="-8" r="2.6" fill="{spot}"/><circle cx="5" cy="-14" r="2" fill="{spot}"/><circle cx="9" cy="-5" r="1.6" fill="{spot}"/></g>')


def mush(i, x, y, s=1, d=0):
    return f'<use href="#{i}" transform="translate({x} {y}) scale({s})"/>'


def ball(x, y, s=1):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            + blob("M-14 28L-8 16H8L14 28Z", GOLD, "#c98e18", OUT, 2.6) + blob("M-18 30h36v5h-36Z", "#e8b53a", "#a8701a", OUT, 2.4)
            + f'<circle cx="0" cy="0" r="19" fill="#5a2aa8" fill-opacity=".55" stroke="{OUT}" stroke-width="3.2"/><circle cx="0" cy="0" r="16" fill="url(#pg)"/>'
            + f'<g style="transform-origin:0 0;animation:spin 6s linear infinite"><path d="M0 0C4-6 10-6 12 0" stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round"/><path d="M0 0C-4 6 -10 6 -12 0" stroke="{BLUE}" stroke-width="2" fill="none" stroke-linecap="round"/></g>'
            + '<path d="M-12 -8Q-8 -15 0 -16" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" opacity=".9"/><circle cx="8" cy="-10" r="1.8" fill="#fff"/></g>')


# ── Décoration d'avatar : anneau de portail néon épais autour de l'avatar, chapeau de magicien penché sur le haut, champignons lumineux en bas
FRAME = (DEFS + KF + "<defs>" + mush_def("m1", PINK, PINK_D) + mush_def("m2", MINT, "#1c9a76", "#eafff7") + "</defs>"
         + tube(50, 50, 46, 7.5)
         + hat("translate(36 6) rotate(-12) scale(.95)")
         + mush("m1", 98, 100, .8) + mush("m2", 86, 108, .55, 1.4) + mush("m2", 14, 108, .5, .6)
         + f'<g {A("hover", 3.6)}>' + sparkle(-10, 30, 5, "#fff", .2, 2.6, OUT) + sparkle(112, 20, 4, PINK, 1, 2.8, OUT) + sparkle(106, 64, 3, "#fff", .6, 2.2) + "</g>")

# ── Cadre de profil : lianes à champignons lumineux sur tout le tour, croissant de lune et gros champignons en haut, boule de cristal en bas à droite
_edge = ('<rect x="24" y="0" width="24" height="24" fill="#1a0f40"/><rect x="24" y="0" width="24" height="10" fill="#2a1a62"/>'
         f'<path d="M24 12q6-8 12 0t12 0" fill="none" stroke="{OUT}" stroke-width="6" stroke-linecap="round"/><path d="M24 12q6-8 12 0t12 0" fill="none" stroke="#3ccf8a" stroke-width="3" stroke-linecap="round"/>'
         + blob("M30 5q4-6 8 0q-4 4-8 0Z", "#6df0b0", "#1c9a62", OUT, 1.6) + blob("M40 18q4 6 8 0q-4-4-8 0Z", "#6df0b0", "#1c9a62", OUT, 1.6)
         + f'<circle cx="36" cy="18" r="3" fill="{PINK}" stroke="{OUT}" stroke-width="1.4"/><circle cx="36" cy="18" r="6" fill="{PINK}" opacity=".3"/>')
_corner = blob("M0 0h24v24h-24Z", "#3a1f8a", "#1a0d45", OUT, 2.6, hi="M3 3h12v4h-12Z", hop=.3) + f'<circle cx="12" cy="12" r="7" fill="{PINK}" opacity=".35"/>' \
    + blob("M5 13C5 6 10 4 12 4C14 4 19 6 19 13Q12 16 5 13Z", PINK, PINK_D, OUT, 2, hi="M7 11C7 8 9 6 11 6C9 8 8 10 8 12Z")
BORDER = border9(_edge, _corner)
TOP = (DEFS + KF + "<defs>" + mush_def("m1", PINK, PINK_D) + mush_def("m2", MINT, "#1c9a76", "#eafff7") + mush_def("m3", "#a98bff", "#5a3cc0", "#f1ecff") + "</defs>"
       + '<circle cx="112" cy="46" r="34" fill="#ffe9a0" opacity=".2"/>'
       + blob("M112 10A36 36 0 1 0 140 70A28 28 0 1 1 112 10Z", "#fff1b8", "#e8b85a", OUT, 3.4, hi="M104 18A30 30 0 0 0 88 52", hop=.6)
       + mush("m3", 70, 76, 1.2) + mush("m1", 112, 82, 1.9) + mush("m2", 158, 78, 1.3) + mush("m2", 40, 82, .7, 1) + mush("m3", 190, 84, .8, 2)
       + sparkle(30, 30, 5, "#fff", .3, 2.6, OUT) + sparkle(196, 22, 4, PINK, 1.1, 2.8, OUT) + sparkle(150, 12, 3, "#fff", .7, 2.4))
BOT = (DEFS + KF + ball(40, 34, 1.15) + sparkle(8, 12, 4, "#fff", .2, 2.6, OUT) + sparkle(72, 10, 3, PINK, 1, 2.4, OUT))

# ── Effet de profil : le portail s'ouvre, des étincelles en jaillissent, des champignons poussent, puis le portail se calme
SCENE_KF = ("<style>@keyframes outro{0%,55%{opacity:1}80%,100%{opacity:0}}@keyframes finin{0%,70%{opacity:0}100%{opacity:1}}@keyframes lit{from{opacity:0}to{opacity:1}}@keyframes open{0%{transform:scale(0) rotate(-120deg);opacity:0}60%{opacity:1}100%{transform:scale(1) rotate(0);opacity:1}}"
            "@keyframes settle{0%,55%{transform:scale(1)}100%{transform:scale(.66)}}@keyframes spark{0%{transform:translate(0,0) scale(.4);opacity:0}15%{opacity:1}100%{transform:translate(var(--x),var(--y)) scale(1);opacity:0}}"
            "@keyframes sprout{0%{transform:scale(0)}70%{transform:scale(1.15)}100%{transform:scale(1)}}@keyframes dimm{0%,55%{opacity:1}100%{opacity:.75}}</style>")
SCENE = (DEFS + KF + SCENE_KF + "<defs>" + mush_def("m1", PINK, PINK_D) + mush_def("m2", MINT, "#1c9a76", "#eafff7") + mush_def("m3", "#a98bff", "#5a3cc0", "#f1ecff") + lg("bg", [(0, "#2a1470"), (1, "#0d0626")]) + "</defs>"
         + '<g style="animation:outro 5s ease-in both"><rect width="300" height="300" fill="url(#bg)" opacity=".82" style="animation:lit 1s ease-out both"/>'
         + "".join(sparkle(x, y, s, "#fff", i * .5, 3) for i, (x, y, s) in enumerate(((30, 30, 3), (250, 50, 3.4), (80, 120, 2), (270, 140, 2.4), (200, 20, 2))))
         + '<g transform="translate(190 112)"><g style="animation:settle 6s ease-in-out both"><g style="transform-origin:0 0;animation:open 1.8s cubic-bezier(.2,.8,.2,1) .3s both">'
         + swirl(0, 0, 62) + tube(0, 0, 64, 12) + "</g></g>"
         + "".join(f'<g style="--x:{x}px;--y:{y}px;animation:spark 2.4s ease-out {1.4 + i * .25}s both"><path d="M0-6Q0 0 6 0Q0 0 0 6Q0 0-6 0Q0 0 0-6Z" fill="{c}" stroke="{OUT}" stroke-width="1"/></g>'
                   for i, (x, y, c) in enumerate(((-110, -60, "#fff"), (-130, 30, PINK), (-90, 100, BLUE), (110, -40, MINT), (120, 70, "#fff"), (60, -110, PINK), (-30, 120, BLUE))))
         + "</g>"
         + '<path d="M0 300V262Q40 244 84 262T170 266T300 250V300Z" fill="#150a3a" stroke="#241466" stroke-width="3"/>'
         + "".join(f'<g transform="translate({x} {y})"><g style="transform-origin:0 12px;animation:sprout 1s cubic-bezier(.2,1.4,.4,1) {d}s both">{mush(i, 0, 0, s)}</g></g>'
                   for x, y, i, s, d in ((24, 268, "m1", 1.3, 1.6), (270, 262, "m2", 1.4, 1.9), (252, 280, "m3", .8, 2.2), (60, 284, "m2", .7, 2.4), (118, 290, "m3", .6, 2.6)))
         + "</g>"
         + '<g opacity=".3"><g style="animation:finin 5s ease-out both">' + tube(252, 46, 24, 6, False) + swirl(252, 46, 22) + mush("m2", 276, 292, 1.1) + sparkle(210, 24, 3, "#fff", .3, 3) + "</g></g>")

# ── Bandeau : forêt de nuit, grand portail néon au centre, champignons lumineux, boule de cristal, lune
BANNER = (DEFS + KF + "<defs>" + mush_def("m1", PINK, PINK_D) + mush_def("m2", MINT, "#1c9a76", "#eafff7") + mush_def("m3", "#a98bff", "#5a3cc0", "#f1ecff")
          + lg("sk", [(0, "#0d0626"), (.6, "#2a1470"), (1, "#5a2aa0")]) + "</defs>"
          + '<rect width="800" height="240" fill="url(#sk)"/>'
          + '<circle cx="90" cy="54" r="26" fill="#fff1b8" opacity=".25"/>' + ell(90, 54, 22, 22, "#fff1b8", "#e8b85a", OUT, 2.6) + '<circle cx="82" cy="50" r="4" fill="#e8b85a" opacity=".6"/><circle cx="98" cy="62" r="3" fill="#e8b85a" opacity=".6"/>'
          + "".join(sparkle(x, y, s, "#fff", i * .5, 3) for i, (x, y, s) in enumerate(((200, 30, 3), (300, 60, 2), (560, 40, 3.4), (700, 80, 2.4), (740, 30, 3), (30, 120, 2))))
          + '<path d="M0 240V90Q18 60 30 100Q44 30 66 96L78 240ZM800 240V70Q784 40 770 84Q756 20 730 90L718 240Z" fill="#12082e" stroke="#1f1050" stroke-width="3"/>'
          + '<circle cx="400" cy="112" r="120" fill="url(#pg)" opacity=".45"/>'
          + swirl(400, 112, 82) + tube(400, 112, 84, 15)
          + '<path d="M0 240V212Q80 190 170 214T340 220T520 214T700 206T800 214V240Z" fill="#150a3a" stroke="#241466" stroke-width="3"/>'
          + mush("m1", 300, 214, 1.7) + mush("m2", 340, 226, 1.1, 1) + mush("m3", 232, 222, 1.2, 2) + mush("m1", 520, 222, 1.2, 1.5) + mush("m2", 470, 226, 1.0, .5)
          + mush("m3", 590, 220, 1.6, 2.5) + mush("m2", 40, 222, 1.8) + mush("m1", 130, 228, 1.0, 1) + mush("m3", 740, 224, 1.7, .7)
          + ball(660, 168, 1.05)
          + "".join(f'<circle cx="{x}" cy="{y}" r="2.4" fill="#ffe27a" {A("pulse", 2 + i % 3, delay=i * .4)}/>' for i, (x, y) in enumerate(((150, 120), (260, 150), (330, 70), (470, 80), (540, 150), (620, 100), (60, 170), (710, 140)))))

HAT_CUR = ('<g transform="rotate(-16 14 14)"><ellipse cx="14" cy="22.4" rx="12.4" ry="3.4" fill="#4a2aa8" stroke="#1d0b3d" stroke-width="2.4"/>'
           '<path d="M6.5 22C7 16 10 9 14.5 3C18 1.4 22 3 23.6 7C21 6.6 19 8 19.4 10.6C21 14 22 18 21.6 22Q14 25 6.5 22Z" fill="#6a3fd0" stroke="#1d0b3d" stroke-width="2.4" stroke-linejoin="round"/>'
           '<path d="M7 20Q14 23.4 21.4 20L21.6 17.4Q14 20.6 6.8 17.4Z" fill="#ffd978" stroke="#1d0b3d" stroke-width="1.4"/><path d="M9.6 17Q10.6 11 13.6 6" stroke="#b9a0ff" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
           '<path d="M12 11l.8 1.8 1.8.8-1.8.8-.8 1.8-.8-1.8-1.8-.8 1.8-.8z" fill="#fff"/></g>')
SPARK = sprite('<circle cx="10" cy="10" r="9.6" fill="COL" opacity=".3"/><path d="M10 1Q10 10 19 10Q10 10 10 19Q10 10 1 10Q10 10 10 1Z" fill="#fff" stroke="COL" stroke-width="1.6" stroke-linejoin="round"/>')

CSS = [
    frame_css("pt-portail", FRAME, "-30 -30 160 160", "#ff5fd8aa", 30),
    pframe_css("pt-champilune", BORDER, 24, 18, svg(TOP, "0 0 224 100"), 104, 0, svg(BOT, "0 0 80 80"), 80, 80, "#ff5fd877"),
    pfx_css("pt-ouverture", SCENE),
    banner_css("pt-foret", BANNER),
    name_css("pt-feerie", "#ffe3f8", PINK, "#ff5fd8", "#b46bff88"),
]
PACK = {
    "css": "\n".join(CSS),
    "curs": {"pt-chapeau": [HAT_CUR, 12, 4]},
    "trails": {"pt-farfadets": {"sprites": [SPARK.replace("COL", c) for c in (PINK, BLUE, MINT)],
                                "size": [7, 12], "vx": [-.2, .2], "vy": [-.18, .1], "life": [450, 750]}},
    "labels": {"frame": [["pt-portail", "Portail enchanté"]], "pframe": [["pt-champilune", "Jardin de champilunes"]],
               "effect": [["pt-ouverture", "Ouverture du portail"]], "banner": [["pt-foret", "Forêt des portails"]],
               "name": [["pt-feerie", "Rose féerique"]], "cur": [["pt-chapeau", "Chapeau de magicien"]], "trail": [["pt-farfadets", "Poussière de farfadets"]]},
    "packs": {"magic-portals": ["Portails et champilunes", "Portails magiques, farfadets, champignons lumineux et boule de cristal."]},
    "hero": {"portails": ["bn-pt-foret", "Nouveau"]},
    "en": {"Portail enchanté": "Enchanted portal", "Jardin de champilunes": "Moonshroom garden", "Ouverture du portail": "Portal opening",
           "Forêt des portails": "Portal forest", "Rose féerique": "Fairy pink", "Chapeau de magicien": "Wizard hat",
           "Poussière de farfadets": "Sprite dust", "Nouveau": "New",
           "Portails magiques, farfadets, champignons lumineux et boule de cristal.": "Magic portals, glowing sprites, luminous mushrooms and a crystal ball."},
}

if __name__ == "__main__":
    write("magic-portals", "pack_magic_portals.py", PACK)
