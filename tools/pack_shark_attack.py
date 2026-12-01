"""Pack « Requin » (collection requin) : mâchoire, aileron, océan profond, bulles, bancs de requins. Écrit packs/shark-attack.js.
Créations originales. Lancer : .venv/Scripts/python.exe tools/pack_shark_attack.py
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, svg  # noqa: E402

DEEP, SEA, FOAM, SKIN, BELLY, GUM = "#06204a", "#1b78c0", "#a8ecff", "#5b7a94", "#d8ecf6", "#c4355f"
KF2 = ("<style>@keyframes rise{0%{transform:translateY(0);opacity:0}15%{opacity:1}100%{transform:translateY(-34px);opacity:0}}"
       "@keyframes ripple{0%{transform:scale(.4);opacity:.9}100%{transform:scale(1.6);opacity:0}}</style>")
DEFS = ('<defs><linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3fa9e8" stop-opacity=".85"/><stop offset="1" stop-color="#06204a" stop-opacity=".95"/></linearGradient>'
        '<linearGradient id="skin" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a6a86"/><stop offset="1" stop-color="#7f9fb8"/></linearGradient>'
        '<linearGradient id="ray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bff3ff" stop-opacity=".55"/><stop offset="1" stop-color="#bff3ff" stop-opacity="0"/></linearGradient></defs>' + KF2)


def pol(cx, cy, r, a):
    t = math.radians(a)
    return cx + r * math.cos(t), cy + r * math.sin(t)


def jaw(cx, cy, gr, tip, a0, a1, n, tooth=7, bob=0, d=0):
    """Mâchoire : gencive en arc, dents triangulaires dont les pointes encadrent le cercle sans le recouvrir."""
    x0, y0 = pol(cx, cy, gr, a0)
    x1, y1 = pol(cx, cy, gr, a1)
    s = (f'<g {A("bob", 2.6, delay=d)}><path d="M{x0:.1f} {y0:.1f}A{gr} {gr} 0 0 1 {x1:.1f} {y1:.1f}" fill="none" stroke="#7a1636" stroke-width="12" stroke-linecap="round"/>'
         f'<path d="M{x0:.1f} {y0:.1f}A{gr} {gr} 0 0 1 {x1:.1f} {y1:.1f}" fill="none" stroke="{GUM}" stroke-width="9" stroke-linecap="round"/>')
    for i in range(n):
        a = a0 + 4 + (a1 - a0 - 8) * i / (n - 1)
        w = tooth * (1.25 - .5 * abs(i - (n - 1) / 2) / (n / 2))  # dents centrales plus grandes
        da = math.degrees(w / gr) / 2
        b1, b2, tp = pol(cx, cy, gr - 3, a - da), pol(cx, cy, gr - 3, a + da), pol(cx, cy, tip - (1.5 if i % 2 else 0), a)
        s += f'<path d="M{b1[0]:.1f} {b1[1]:.1f}L{tp[0]:.1f} {tp[1]:.1f}L{b2[0]:.1f} {b2[1]:.1f}Z" fill="#fff" stroke="#9cc4dc" stroke-width=".8" stroke-linejoin="round"/>'
    return s + "</g>"


def shark(x, y, s=1, rot=0, fill="url(#skin)", belly=BELLY, detail=True):
    """Requin de profil (museau à droite) : aileron dorsal, nageoire, queue, ventre clair, branchies, sourire de dents."""
    g = (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})">'
         f'<path d="M48 3Q34 -10 8 -13Q-16 -15 -36 -8L-52 -24Q-47 -7 -47 0Q-47 7 -52 22L-36 8Q-12 12 14 10Q36 9 48 3Z" fill="{fill}" stroke="#1a3550" stroke-width="1.4" stroke-linejoin="round"/>'
         f'<path d="M-4 -13L10 -32Q12 -19 18 -12Z" fill="{fill}" stroke="#1a3550" stroke-width="1.4" stroke-linejoin="round"/>')
    if detail:
        g += (f'<path d="M48 3Q36 9 14 10Q-12 12 -36 8Q-14 4 8 3Q32 4 48 3Z" fill="{belly}" opacity=".9"/>'
              f'<path d="M12 10L2 24Q16 18 24 8Z" fill="{fill}" stroke="#1a3550" stroke-width="1.2" stroke-linejoin="round"/>'
              '<path d="M16 -5Q19 -1 16 4M21 -5Q24 -1 21 4M26 -5Q29 -1 26 4" fill="none" stroke="#1a3550" stroke-width="1" opacity=".7"/>'
              '<circle cx="35" cy="-3" r="2.4" fill="#0a1a2e"/><circle cx="35.8" cy="-3.8" r=".8" fill="#fff"/>'
              '<path d="M47 4Q40 8 32 7" fill="none" stroke="#1a3550" stroke-width="1.1"/>'
              '<path d="M43 5.4l1.6 2.6 1.6-2.8M38 6.8l1.4 2.4 1.5-2.6" fill="#fff" stroke="#1a3550" stroke-width=".5"/>')
    return g + "</g>"


def fin(x, y, s=1, d=0):
    """Aileron qui fend l'eau : ailette courbe, sillage et ondes."""
    return (f'<g transform="translate({x} {y}) scale({s})"><ellipse cx="-4" cy="2" rx="26" ry="4" fill="none" stroke="{FOAM}" stroke-width="1.4" opacity=".7" {A("glow", 2, delay=d)}/>'
            f'<ellipse cx="-4" cy="2" rx="38" ry="6" fill="none" stroke="{FOAM}" stroke-width="1" opacity=".4"/>'
            f'<path d="M-14 2Q-8 -22 6 -34Q8 -16 16 2Z" fill="url(#skin)" stroke="#1a3550" stroke-width="1.5" stroke-linejoin="round"/>'
            f'<path d="M-6 0Q-2 -14 4 -26" fill="none" stroke="#c9e4f4" stroke-width="1.2" stroke-linecap="round" opacity=".7"/>'
            f'<path d="M-30 4Q-20 0 -14 3M16 3Q26 0 34 4" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" opacity=".8"/></g>')


def bubble(x, y, r, d=0, dur=3):
    return (f'<g {A("rise", dur, delay=d)}><circle cx="{x}" cy="{y}" r="{r}" fill="#bff3ff" fill-opacity=".25" stroke="#e8fbff" stroke-width="1"/>'
            f'<circle cx="{x - r * .35:.1f}" cy="{y - r * .35:.1f}" r="{r * .28:.1f}" fill="#fff"/></g>')


def wave_path(w, y, amp, n):
    seg = w / n
    d = f"M0 {y}"
    for i in range(n):
        d += f"Q{seg * (i + .5):.0f} {y + (-amp if i % 2 == 0 else amp)} {seg * (i + 1):.0f} {y}"
    return d


# ── Décoration d'avatar : mâchoire ouverte (haut et bas), aileron, bulles
FRAME = (DEFS
         + f'<circle cx="50" cy="50" r="58" fill="none" stroke="{SEA}" stroke-width="3" opacity=".35"/>'
         + jaw(50, 50, 63, 51, 205, 335, 9, 8) + jaw(50, 50, 63, 51, 28, 152, 8, 7, d=1.3)
         + fin(108, 100, .55, .4) + "".join(bubble(x, y, r, d) for x, y, r, d in ((-6, 76, 3.4, 0), (-12, 58, 2.2, 1), (112, 38, 3, 1.7), (118, 24, 1.8, .6)))
         )

# ── Cadre de profil : rangée de dents en haut, aileron et bulles en coin, vagues légères en bas
TOP = DEFS + "".join(
    f'<path d="M{x} 0L{x + 8} 20L{x + 16} 0Z" fill="#fff" stroke="#9cc4dc" stroke-width=".8" stroke-linejoin="round"/>' for x in range(0, 128, 16)
) + f'<rect x="0" y="-8" width="128" height="9" fill="{GUM}" stroke="#7a1636" stroke-width="1"/>'
CORNER = (DEFS + fin(60, 50, 1.2) + bubble(14, 64, 4, 0) + bubble(26, 70, 2.4, 1.2) + bubble(100, 30, 3, .6)
          + f'<path d="{wave_path(120, 66, 3, 6)}" fill="none" stroke="{FOAM}" stroke-width="1.6" opacity=".8"/>')
WAVES = (DEFS + f'<path d="{wave_path(120, 12, 5, 4)}" fill="none" stroke="{FOAM}" stroke-width="2" stroke-linecap="round" opacity=".75"/>'
         f'<path d="{wave_path(120, 24, 5, 4)}" fill="none" stroke="{SEA}" stroke-width="3" stroke-linecap="round" opacity=".6" transform="translate(15 0)"/>')

# ── Effet de profil : l'eau monte, l'ombre d'un requin tourne, un aileron traverse, puis eau calme en bas
SCENE_KF = ("<style>@keyframes tide{0%{transform:translateY(310px)}28%{transform:translateY(70px)}62%{transform:translateY(95px)}100%{transform:translateY(238px)}}"
            "@keyframes slosh{0%{transform:translateX(0)}100%{transform:translateX(-120px)}}"
            "@keyframes circle{0%{transform:rotate(0);opacity:0}12%{opacity:.7}85%{opacity:.7}100%{transform:rotate(360deg);opacity:0}}"
            "@keyframes cross{0%{transform:translateX(-80px);opacity:0}10%{opacity:1}90%{opacity:1}100%{transform:translateX(400px);opacity:0}}"
            "@keyframes calm{0%,55%{opacity:1}100%{opacity:.32}}"
            "@keyframes beam{0%,100%{opacity:.25}50%{opacity:.7}}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
SCENE = (DEFS + SCENE_KF + '<g style="animation:calm 6s ease-out forwards">'
         + '<g style="animation:tide 5.4s cubic-bezier(.4,0,.3,1) both">'
         + '<rect y="0" width="300" height="400" fill="url(#sea)"/>'
         + "".join(f'<path d="M{x} -6L{x + 34} -6L{x + 70} 160L{x + 40} 160Z" fill="url(#ray)" style="animation:beam {3 + i * .6}s ease-in-out {-i}s infinite"/>' for i, x in enumerate((40, 120, 200)))
         + f'<g style="animation:circle 3.4s linear 1s 1 both;transform-origin:150px 130px">{shark(150, 62, 1.3, 0, "#041a38", "#041a38", False)}</g>'
         + f'<g style="animation:slosh 3s linear infinite"><path d="{wave_path(660, 0, 7, 11)}" fill="none" stroke="{FOAM}" stroke-width="3" stroke-linecap="round"/>'
           f'<path d="{wave_path(660, 9, 6, 11)}" fill="none" stroke="{SEA}" stroke-width="3" stroke-linecap="round" opacity=".7"/></g>'
         + "".join(bubble(x, y, r, d, 3.4) for x, y, r, d in ((40, 100, 4, 0), (70, 140, 3, 1), (230, 110, 5, .5), (260, 150, 3, 1.8), (110, 90, 2.4, 2.2)))
         + '</g>'
         + '<g style="animation:cross 2.8s ease-in-out 3.1s both">' + fin(0, 238, 1.5) + '</g>'
         + "</g>")

# ── Bandeau : surface, rayons de lumière, grande mâchoire au centre, requin qui passe, banc de silhouettes, bulles
BANNER_KF = ("<style>@keyframes glide{0%{transform:translateX(-200px)}100%{transform:translateX(1000px)}}"
             "@keyframes school{0%{transform:translateX(900px)}100%{transform:translateX(-240px)}}"
             "@keyframes beamb{0%,100%{opacity:.3}50%{opacity:.75}}</style>")
BANNER = (DEFS + BANNER_KF + '<defs><linearGradient id="deep" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f9ee0"/><stop offset=".35" stop-color="#0f4a96"/><stop offset="1" stop-color="#030f26"/></linearGradient></defs>'
          + '<rect width="800" height="240" fill="url(#deep)"/>'
          + "".join(f'<path d="M{x} 0L{x + 60} 0L{x + 20} 240L{x - 70} 240Z" fill="url(#ray)" style="animation:beamb {4 + i}s ease-in-out {-i * 1.3}s infinite"/>' for i, x in enumerate((90, 270, 470, 640)))
          + f'<path d="{wave_path(800, 8, 4, 16)}" fill="none" stroke="#e8fbff" stroke-width="2.4" opacity=".8"/>'
          + '<g style="animation:school 26s linear infinite" opacity=".5">' + "".join(shark(x, y, .26, 180, "#05224a", "#05224a", False) for x, y in ((0, 70), (50, 90), (30, 114), (95, 60))) + '</g>'
          + '<path d="M0 240Q120 212 260 232T520 226T800 232V240Z" fill="#020a1c"/>'
          + jaw(400, 124, 88, 58, 198, 342, 11, 10) + jaw(400, 124, 88, 58, 20, 160, 10, 9, d=1.4)
          + '<g style="animation:glide 14s linear infinite">' + shark(0, 120, 1.15, 0) + '</g>'
          + "".join(bubble(x, y, r, d, 4) for x, y, r, d in ((60, 200, 5, 0), (90, 170, 3, 1.4), (700, 200, 6, .7), (730, 160, 3, 2), (330, 80, 3, 1), (560, 90, 4, 2.4), (400, 40, 2.6, 3))))

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    f'.av.fr-rq-machoire::before{{inset:-20%;border-radius:0;border:0;background:{svg(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
    '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px #1b78c0aa) drop-shadow(0 2px 3px #0008)}.fr-rq-machoire::after{content:none}',
    f'.pfr.pf-rq-dents{{box-shadow:inset 0 0 0 2px {SEA}cc,inset 0 0 20px #1b78c044;background:none}}'
    f'.pfr.pf-rq-dents::before{{background:{svg(TOP, "0 -8 128 28")} left 0 top 0/128px 28px repeat-x,{svg(CORNER, "0 0 120 80")} top 22px right 4px/110px 74px no-repeat}}'
    f'.pfr.pf-rq-dents::after{{background:{svg(WAVES, "0 0 120 34")} bottom left/120px 34px repeat-x;opacity:.55}}',
    f'.pfx-rq-aileron::before{{background:{svg(SCENE, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-rq-aileron::after{{display:none}}',
    f'.banner.bn-rq-abysses{{background:{svg(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    f'.nf-rq-abyssal{{color:#d6f6ff;text-shadow:0 0 4px {SEA},0 0 12px #3fa9e8,0 0 22px #1b78c0aa}}',
]
FIN_CUR = ('<g transform="rotate(-12 14 14)"><path d="M4 22Q9 7 18 3Q18 14 24 22Z" fill="#5b7a94" stroke="#1a3550" stroke-width="1.4" stroke-linejoin="round"/>'
           '<path d="M9 19Q12 11 16 7" fill="none" stroke="#c9e4f4" stroke-width="1.3" stroke-linecap="round"/>'
           '<path d="M1 25Q8 22 12 25T24 25T28 24" fill="none" stroke="#7fd6ff" stroke-width="1.8" stroke-linecap="round"/></g>')
BUB = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><circle cx="10" cy="10" r="8.5" fill="COL" fill-opacity=".25" stroke="#e8fbff" stroke-width="1.4"/>'
       '<circle cx="7" cy="7" r="2.2" fill="#fff"/></svg>')
PACK = {
    "css": "\n".join(CSS),
    "curs": {"rq-aileron": [FIN_CUR, 12, 4]},
    "trails": {"rq-bulles": {"sprites": [BUB.replace("COL", c) for c in ("#7fd6ff", "#bff3ff", "#3fa9e8")],
                             "size": [5, 12], "vx": [-.15, .15], "vy": [-.35, -.1], "life": [500, 900]}},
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
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "shark-attack.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Généré par tools/pack_shark_attack.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(PACK, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
