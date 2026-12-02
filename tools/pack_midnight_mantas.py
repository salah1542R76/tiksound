"""Pack « Raies mantas de minuit » v2 (collection mantas) : mantas dorées, sphère d'eau, étoile tombée. Écrit packs/midnight-mantas.js.

Créations originales. Lancer : .venv/Scripts/python.exe tools/pack_midnight_mantas.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pack_kit_b import A, blob, border9, frame_css, lg, name_css, pfx_css, banner_css, pframe_css, pol, rg, sparkle, sprite, svg, write  # noqa: E402

OUT = "#3d2106"
GOLD, GOLD_SH = "#ffc94d", "#c9791a"
MG = lg("mg", [(0, "#ffe980"), (.5, "#ffc94d"), (1, "#e89a24")])
KF = ("<style>@keyframes flap2{0%,100%{transform:rotate(-2.2deg)}50%{transform:rotate(2.2deg)}}@keyframes glide{0%{transform:translateX(-16px)}100%{transform:translateX(16px)}}"
      "@keyframes pulse{0%,100%{opacity:.55}50%{opacity:1}}</style>")


def horns(cx, y, s=1):
    out = ""
    for k in (-1, 1):
        d = f"M{cx + k * 8 * s} {y}C{cx + k * 12 * s} {y - 10 * s} {cx + k * 8 * s} {y - 16 * s} {cx + k * 3 * s} {y - 14 * s}C{cx + k * 5 * s} {y - 9 * s} {cx + k * 4 * s} {y - 4 * s} {cx + k * 2 * s} {y}Z"
        out += blob(d, GOLD, GOLD_SH, OUT, 2.6)
    return out


def dots(pts, r=1.5, fill="#fff6c8"):
    return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {A("pulse", 3 + i % 3, delay=i * .3)}/>' for i, (x, y) in enumerate(pts))


def manta_top(tail=True):
    """Manta vue de dessus, tête en haut, envergure ±100, centre (0,0) : à placer avec translate/scale. Demande le dégradé #mg."""
    body = "M0 -30C-22 -32 -62 -28 -100 6C-70 6 -40 18 -8 34L-2 38L2 38L8 34C40 18 70 6 100 6C62 -28 22 -32 0 -30Z"
    hi = "M0 -27C-20 -29 -54 -24 -88 2C-56 -12 -26 -20 0 -22Z"
    out = ""
    if tail:
        t = "M0 34C0 56 14 70 34 76"
        out += f'<path d="{t}" fill="none" stroke="{OUT}" stroke-width="6" stroke-linecap="round"/><path d="{t}" fill="none" stroke="{GOLD_SH}" stroke-width="2.6" stroke-linecap="round"/>'
    out += blob(body, "url(#mg)", GOLD_SH, OUT, 3.4, hi=hi, hop=.55, dx=-3, dy=-3) + horns(0, -29)
    out += blob("M-14 -18C-14 -28 14 -28 14 -18C14 -4 8 8 0 12C-8 8 -14 -4 -14 -18Z", "#fff3b0", "#f2b640", "none", 0, hop=0, dx=-1.5, dy=-2)
    out += ('<circle cx="-8" cy="-23" r="2.6" fill="#2a1604"/><circle cx="8" cy="-23" r="2.6" fill="#2a1604"/><circle cx="-8.8" cy="-23.8" r=".9" fill="#fff"/><circle cx="7.2" cy="-23.8" r=".9" fill="#fff"/>'
            f'<path d="M-6 12l-4 6M-2 14l-2 6M2 14l2 6M6 12l4 6" stroke="{OUT}" stroke-width="1.4" stroke-linecap="round"/>')
    out += dots([(-30, -6), (-46, 0), (-62, 3), (-78, 4), (-92, 5), (30, -6), (46, 0), (62, 3), (78, 4), (92, 5), (-20, 8), (20, 8)], 1.6)
    return out


def star5(x, y, r, tf=""):
    return blob(f"M{x} {y - r}L{x + r * .3:.1f} {y - r * .3:.1f}L{x + r} {y}L{x + r * .3:.1f} {y + r * .3:.1f}L{x} {y + r}L{x - r * .3:.1f} {y + r * .3:.1f}L{x - r} {y}L{x - r * .3:.1f} {y - r * .3:.1f}Z",
                "#fff6c0", "#f0a830", OUT, max(1.6, r * .18), hi=f"M{x} {y - r * .8:.1f}L{x + r * .2:.1f} {y - r * .2:.1f}L{x - r * .3:.1f} {y}Z")


# ── Décoration d'avatar : une manta dorée plane autour du haut de l'avatar, étoile tombée et sphère d'eau en accents
CRES = "M-20 62C-28 20 6 -22 50 -24C94 -22 128 20 120 62C112 38 88 14 50 4C12 14 -12 38 -20 62Z"
FRAME = ("<defs>" + MG + "</defs>" + KF
         + '<g style="transform-origin:50px 50px;animation:flap2 6s ease-in-out infinite">'
         + blob(CRES, "url(#mg)", GOLD_SH, OUT, 3.4, hi="M-14 56C-18 22 12 -14 50 -18C20 -8 2 20 -14 56Z", hop=.55, dx=-3, dy=-3)
         + horns(50, -23, 1.1)
         + '<path d="M26 -1C32 -9 42 -13 50 -13C58 -13 68 -9 74 -1C66 -6 58 -7 50 -7C42 -7 34 -6 26 -1Z" fill="#fff3b0" opacity=".9"/>'
         + '<circle cx="42" cy="-14" r="2.6" fill="#2a1604"/><circle cx="58" cy="-14" r="2.6" fill="#2a1604"/><circle cx="41.2" cy="-14.8" r=".9" fill="#fff"/><circle cx="57.2" cy="-14.8" r=".9" fill="#fff"/>'
         + dots([pol(50, 50, 52, a) for a in range(-170, -9, 14)] + [(-12, 46), (112, 46), (-6, 58), (106, 58)], 1.7)
         + "</g>"
         + f'<g {A("bob", 3.4)}><path d="M-14 84L12 100" stroke="#ffe9a0" stroke-width="4" stroke-linecap="round" opacity=".5"/>' + star5(16, 102, 10) + "</g>"
         + f'<g {A("bob", 4, delay=1)}><circle cx="104" cy="104" r="13" fill="#6fb6ff" fill-opacity=".35" stroke="{OUT}" stroke-width="2.8"/><circle cx="104" cy="104" r="10.6" fill="none" stroke="#d4ecff" stroke-width="1.4" opacity=".8"/>'
         + '<path d="M97 97Q101 92 108 93" stroke="#fff" stroke-width="2.4" fill="none" stroke-linecap="round"/><path d="M99 109q5 3 10-2" stroke="#ffe9a0" stroke-width="2" fill="none" stroke-linecap="round"/><circle cx="108" cy="104" r="2" fill="#fff0a0"/></g>'
         + sparkle(-14, 20, 4.4, "#fff3b0", .3, 2.6, OUT) + sparkle(118, 20, 3.6, "#fff3b0", 1.2, 3, OUT))

# ── Cadre de profil : bordure de vagues dorées sur nuit bleue, grande manta qui survole le haut, sphère d'eau en bas à droite
_wave = ('<rect x="24" y="0" width="24" height="24" fill="#0a1f4d"/><rect x="24" y="0" width="24" height="12" fill="#13307a"/>'
         f'<path d="M24 14q6-8 12 0t12 0" fill="none" stroke="{OUT}" stroke-width="6.4" stroke-linecap="round"/><path d="M24 14q6-8 12 0t12 0" fill="none" stroke="#ffc94d" stroke-width="3" stroke-linecap="round"/>'
         '<path d="M24 20q6-7 12 0t12 0" fill="none" stroke="#7fb4ff" stroke-width="1.6" opacity=".6"/>' + sparkle(36, 6, 3, "#fff3b0", 0, 3))
_corner = blob("M0 0h24v24h-24Z", "#ffd45c", "#b8680f", OUT, 2.6, hi="M3 3h12v5h-12Z", hop=.5) + star5(12, 12, 7)
BORDER = border9(_wave, _corner)
TOP = ("<defs>" + MG + "</defs>" + KF + '<g transform="translate(112 44) scale(1.04)"><g style="animation:flap2 6s ease-in-out infinite">' + manta_top(True) + "</g></g>"
       + sparkle(10, 22, 5, "#fff3b0", .4, 2.6, OUT) + sparkle(214, 18, 4, "#fff3b0", 1.4, 3, OUT))
BOT = ("<defs>" + MG + rg("sp", [(0, "#cfe9ff", .1), (1, "#4a8fe0", .55)]) + "</defs>" + KF
       + f'<circle cx="34" cy="34" r="29" fill="url(#sp)" stroke="{OUT}" stroke-width="3.2"/><circle cx="34" cy="34" r="25.6" fill="none" stroke="#d4ecff" stroke-width="1.6" opacity=".8"/>'
       + '<path d="M15 24Q20 12 34 9" stroke="#fff" stroke-width="3.4" fill="none" stroke-linecap="round"/><circle cx="49" cy="17" r="2.4" fill="#fff"/>'
       + '<g transform="translate(34 40) scale(.2)">' + manta_top(False) + "</g>" + star5(34, 22, 6))

# ── Effet de profil : une étoile tombe dans la mer de minuit, éclaboussure, puis les mantas dorées glissent dans la lueur
SCENE_KF = ("<style>@keyframes outro{0%,55%{opacity:1}80%,100%{opacity:0}}@keyframes finin{0%,70%{opacity:0}100%{opacity:1}}@keyframes lit{from{opacity:0}to{opacity:1}}@keyframes star{0%{transform:translate(-40px,-110px)}100%{transform:translate(70px,0)}}"
            "@keyframes gone{0%{opacity:0}8%{opacity:1}92%{opacity:1}100%{opacity:0}}"
            "@keyframes splash{0%{transform:scale(.3);opacity:0}20%{opacity:1}100%{transform:scale(1.5);opacity:0}}"
            "@keyframes jet{0%{transform:scaleY(0);opacity:0}30%{transform:scaleY(1);opacity:1}100%{transform:scaleY(.2);opacity:0}}"
            "@keyframes under{0%{opacity:0}100%{opacity:1}}@keyframes sway2{0%{transform:translateX(-10px)}100%{transform:translateX(10px)}}"
            "@keyframes dimc{0%,60%{opacity:1}100%{opacity:.7}}</style>")
SCENE = ("<defs>" + lg("sky", [(0, "#050d2c"), (1, "#16357e")]) + lg("sea", [(0, "#14408e"), (.5, "#0a2358"), (1, "#050f2b")]) + rg("gl", [(0, "#fff3b0", 1), (1, "#ffc94d", 0)]) + MG + "</defs>" + KF + SCENE_KF
         + '<g style="animation:outro 5s ease-in both">'
         + '<rect width="300" height="160" fill="url(#sky)" opacity=".85" style="animation:lit 1s ease-out both"/><rect y="150" width="300" height="150" fill="url(#sea)" opacity=".9" style="animation:lit 1s ease-out both"/>'
         + "".join(sparkle(x, y, s, "#fff", i * .5, 3) for i, (x, y, s) in enumerate(((30, 24, 3), (84, 60, 2), (230, 30, 3.4), (262, 84, 2), (180, 12, 2), (130, 40, 2))))
         + '<path d="M0 152q19-7 38 0t38 0t38 0t38 0t38 0t38 0t38 0t38 0" fill="none" stroke="#7fb4ff" stroke-width="3.4" opacity=".7"/><path d="M0 160q19-7 38 0t38 0t38 0t38 0t38 0t38 0t38 0t38 0" fill="none" stroke="#3a6fd0" stroke-width="2.4" opacity=".6"/>'
         + '<g style="animation:star 1.8s cubic-bezier(.55,0,.8,.6) .5s both"><g style="animation:gone 1.8s linear .5s both"><g transform="translate(110 40)"><path d="M0 0L-46-64" stroke="#ffe9a0" stroke-width="9" stroke-linecap="round" opacity=".35"/><path d="M0 0L-46-64" stroke="#fff3b0" stroke-width="3" stroke-linecap="round"/>'
         + star5(0, 0, 13) + "</g></g></g>"
         + '<g transform="translate(180 158)"><ellipse rx="26" ry="6" fill="none" stroke="#fff3b0" stroke-width="3" style="animation:splash 1.8s ease-out 2.2s both"/><ellipse rx="26" ry="6" fill="none" stroke="#7fb4ff" stroke-width="2" style="animation:splash 2.2s ease-out 2.5s both"/>'
         + '<g style="transform-origin:0 0;animation:jet 1.6s ease-out 2.2s both"><path d="M-8 0Q-12-26 0-40Q12-26 8 0Z" fill="#cfe9ff" stroke="#fff" stroke-width="2"/></g></g>'
         + '<g style="animation:under 2s ease-out 2.4s both"><circle cx="180" cy="200" r="70" fill="url(#gl)" opacity=".8" style="animation:pulse 4s ease-in-out infinite"/>'
         + '<g style="animation:sway2 7s ease-in-out infinite alternate"><g transform="translate(206 214) rotate(-12) scale(.38)">' + manta_top(False) + '</g><g transform="translate(86 262) rotate(10) scale(.26)" opacity=".8">' + manta_top(False) + "</g></g></g>"
         + "</g>"
         + '<g opacity=".3"><g style="animation:finin 5s ease-out both"><g transform="translate(248 46) rotate(-10) scale(.24)">' + manta_top(False) + "</g>" + sparkle(280, 100, 4, "#fff3b0", .3, 3) + sparkle(214, 20, 3, "#fff3b0", 1, 2.6) + "</g></g>")

# ── Bandeau : océan de minuit vu d'en haut, grande manta dorée au centre, deux autres au loin, étoile tombée qui brille
BANNER = ("<defs>" + MG + lg("ob", [(0, "#1b4fb0"), (.55, "#0b2a66"), (1, "#050f2b")]) + rg("gl", [(0, "#fff3b0", 1), (1, "#ffc94d", 0)]) + "</defs>" + KF
          + '<rect width="800" height="240" fill="url(#ob)"/>'
          + '<g fill="none" stroke="#7fb4ff" stroke-width="2" opacity=".28"><path d="M0 40q50-14 100 0t100 0t100 0t100 0t100 0t100 0t100 0t100 0"/><path d="M0 110q50-14 100 0t100 0t100 0t100 0t100 0t100 0t100 0t100 0"/><path d="M0 190q50-14 100 0t100 0t100 0t100 0t100 0t100 0t100 0t100 0"/></g>'
          + '<circle cx="660" cy="150" r="90" fill="url(#gl)" style="animation:pulse 4s ease-in-out infinite"/>' + star5(660, 150, 30)
          + sparkle(700, 100, 7, "#fff3b0", .3, 3, OUT) + sparkle(618, 196, 5, "#fff3b0", 1.2, 2.6, OUT)
          + '<g style="animation:glide 9s ease-in-out infinite alternate"><g transform="translate(400 112) scale(1.28)"><g style="animation:flap2 6s ease-in-out infinite">' + manta_top(True) + "</g></g></g>"
          + '<g opacity=".75"><g transform="translate(110 70) rotate(-14) scale(.5)">' + manta_top(False) + '</g><g transform="translate(180 190) rotate(10) scale(.36)">' + manta_top(False) + "</g></g>"
          + "".join(sparkle(x, y, s, "#cfe0ff", i * .6, 3.2) for i, (x, y, s) in enumerate(((40, 30, 3), (290, 40, 2.4), (520, 24, 3), (560, 210, 2.6), (30, 210, 3), (780, 30, 2.4)))))

MANTA_CUR = ('<g transform="rotate(-24 14 14)"><path d="M14 24Q14 26 17 27" fill="none" stroke="#3d2106" stroke-width="3.6" stroke-linecap="round"/><path d="M14 24Q14 26 17 27" fill="none" stroke="#c9791a" stroke-width="1.4" stroke-linecap="round"/>'
             '<path d="M14 5C10 4.6 5 6 .5 12C5 12 9 13 11.6 19L14 22L16.4 19C19 13 23 12 27.5 12C23 6 18 4.6 14 5Z" fill="#ffc94d" stroke="#3d2106" stroke-width="2.4" stroke-linejoin="round"/>'
             '<path d="M10 6.4C7 7.4 4 9.6 2.6 11.4" fill="none" stroke="#fff3b0" stroke-width="1.6" stroke-linecap="round"/><path d="M11.4 5.4C10.6 3.4 11.4 2 12.4 2.2M16.6 5.4C17.4 3.4 16.6 2 15.6 2.2" fill="none" stroke="#3d2106" stroke-width="2" stroke-linecap="round"/>'
             '<circle cx="12" cy="8.6" r="1" fill="#2a1604"/><circle cx="16" cy="8.6" r="1" fill="#2a1604"/></g>')
STAR_SPR = sprite('<circle cx="10" cy="10" r="9.6" fill="COL" opacity=".28"/><path d="M10 1.6L12.3 7.7 18.4 10 12.3 12.3 10 18.4 7.7 12.3 1.6 10 7.7 7.7Z" fill="#fff6c8" stroke="#6b3f08" stroke-width="1.8" stroke-linejoin="round"/>')

CSS = [
    frame_css("rm-manta", FRAME, "-26 -26 152 152", "#ffc94daa"),
    pframe_css("rm-maree", BORDER, 24, 18, svg(TOP, "0 0 224 100"), 104, 0, svg(BOT, "0 0 68 68"), 68, 68, "#ffc94d99"),
    pfx_css("rm-etoile", SCENE),
    banner_css("rm-nocturne", BANNER),
    name_css("rm-dore", "#ffe9a0", "#c9791a", "#ffc94d", "#ffc94d88"),
]
PACK = {
    "css": "\n".join(CSS),
    "curs": {"rm-manta": [MANTA_CUR, 14, 4]},
    "trails": {"rm-etoiles": {"sprites": [STAR_SPR.replace("COL", c) for c in ("#ffc94d", "#8fc4ff", "#ffe08a")],
                              "size": [7, 13], "vx": [-.2, .2], "vy": [-.1, .2], "life": [450, 800]}},
    "labels": {"frame": [["rm-manta", "Manta dorée"]], "pframe": [["rm-maree", "Marée étoilée"]],
               "effect": [["rm-etoile", "Étoile tombée à la mer"]], "banner": [["rm-nocturne", "Océan de minuit"]],
               "name": [["rm-dore", "Or de minuit"]], "cur": [["rm-manta", "Raie manta"]], "trail": [["rm-etoiles", "Poussière d'étoiles"]]},
    "packs": {"midnight-mantas": ["Raies mantas de minuit", "Océan nocturne, mantas dorées, étoile tombée et vagues de lumière."]},
    "hero": {"mantas": ["bn-rm-nocturne", "Nouveau"]},
    "en": {"Manta dorée": "Golden manta", "Marée étoilée": "Starry tide", "Étoile tombée à la mer": "Star fallen into the sea", "Océan de minuit": "Midnight ocean",
           "Or de minuit": "Midnight gold", "Raie manta": "Manta ray", "Poussière d'étoiles": "Stardust", "Nouveau": "New",
           "Océan nocturne, mantas dorées, étoile tombée et vagues de lumière.": "Night ocean, golden manta rays, a fallen star and waves of light."},
}

if __name__ == "__main__":
    write("midnight-mantas", "pack_midnight_mantas.py", PACK)
