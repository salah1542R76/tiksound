"""Pack « Miami Nights » (collection Miami) : couchers de soleil, palmiers, néons, voiture de sport. Écrit packs/miami-nights.js.

Créations originales (aucune ressource d'un jeu existant). Lancer : .venv/Scripts/python.exe tools/pack_miami_nights.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, star, svg  # noqa: E402

PINK, CYAN, NIGHT = "#ff4fb8", "#3ef2ff", "#1a0833"
SUNGRAD = ('<linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe66d"/>'
           '<stop offset=".5" stop-color="#ff8a5c"/><stop offset="1" stop-color="#ff3d9a"/></linearGradient>')


def retro_sun(cx, cy, r, mid, bands=5):
    """Soleil rétro : disque dégradé coupé par des bandes horizontales de plus en plus larges vers le bas."""
    cuts = "".join(f'<rect x="{cx - r - 1}" y="{cy + r * (i / bands) * .9:.1f}" width="{2 * r + 2}" height="{r * .05 * (i + 1):.1f}" fill="#000"/>'
                   for i in range(1, bands + 1))
    return (f'<mask id="{mid}"><rect x="{cx - r - 2}" y="{cy - r - 2}" width="{2 * r + 4}" height="{2 * r + 4}" fill="#fff"/>{cuts}</mask>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#sun)" mask="url(#{mid})"/>')


def frond(angle, length, fill, rim, width=.28):
    w = length * width
    return (f'<path transform="rotate({angle})" d="M0 0Q{length * .45:.1f} {-w:.1f} {length:.1f} {w * .35:.1f}'
            f'Q{length * .5:.1f} {-w * .15:.1f} 0 0Z" fill="{fill}" stroke="{rim}" stroke-width="1.1" stroke-linejoin="round"/>')


def palm(x, y, h, lean, fill=NIGHT, rim=PINK, sway=0, scale=1):
    """Palmier en silhouette avec liseré néon : tronc courbé à anneaux, couronne de palmes qui se balance."""
    tx, ty = x + lean, y - h
    trunk = (f'<path d="M{x - 3} {y}Q{x + lean * .2:.1f} {y - h * .55:.1f} {tx - 1.5:.1f} {ty}L{tx + 1.5:.1f} {ty}'
             f'Q{x + lean * .2 + 5:.1f} {y - h * .55:.1f} {x + 3} {y}Z" fill="{fill}" stroke="{rim}" stroke-width="1"/>')
    rings = "".join(f'<path d="M{x + lean * f * f - 2.6:.1f} {y - h * f:.1f}h5.2" stroke="{rim}" stroke-width=".8" opacity=".55"/>'
                    for f in (.2, .38, .55, .7, .84))
    crown = "".join(frond(a, 26 * scale, fill, rim) for a in (-200, -165, -135, -45, -15, 20))
    crown += f'<circle r="3.2" fill="{fill}" stroke="{rim}" stroke-width=".8"/><circle cx="-2" cy="3" r="2" fill="#3b1530"/><circle cx="2" cy="3.4" r="2" fill="#3b1530"/>'
    return trunk + rings + f'<g transform="translate({tx:.1f} {ty:.1f})"><g {A("sway", 3.2, "0px 0px", sway, "infinite alternate")}>{crown}</g></g>'


def car(x, y, s=1, body="#ff3d9a", glow=True, mid="c"):
    """Voiture de sport (profil, vers la droite), feux allumés et néon sous la caisse."""
    under = f'<ellipse cx="31" cy="17" rx="34" ry="3.4" fill="{CYAN}" opacity=".55"/>' if glow else ""
    return (f'<g transform="translate({x} {y}) scale({s})">{under}'
            '<path d="M60 9q2 0 3 2l1 3H0l1-4 6-2 9-3 9-4q10-2 19 1l9 4z" fill="url(#cb' + mid + ')" stroke="#2a0b2e" stroke-width="1"/>'
            '<path d="M18 5l8-3.6q8-1.6 15 .6l5 3z" fill="#1b2b52" stroke="#9fe8ff" stroke-width=".6"/>'
            '<path d="M3 10.5h59" stroke="#ffd6f0" stroke-width=".7" opacity=".7"/>'
            '<circle cx="14" cy="14.5" r="4.6" fill="#140616" stroke="#c9c9d6" stroke-width="1.2"/><circle cx="14" cy="14.5" r="1.6" fill="#c9c9d6"/>'
            '<circle cx="50" cy="14.5" r="4.6" fill="#140616" stroke="#c9c9d6" stroke-width="1.2"/><circle cx="50" cy="14.5" r="1.6" fill="#c9c9d6"/>'
            '<path d="M62 9.4l3 .4" stroke="#fff6c2" stroke-width="2.2" stroke-linecap="round"/><path d="M0.6 10.4h2.6" stroke="#ff2a4a" stroke-width="2" stroke-linecap="round"/>'
            f'<defs><linearGradient id="cb{mid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ff8fd1"/><stop offset="1" stop-color="{body}"/></linearGradient></defs></g>')


def skyline(x0, base, w, seed, fill="#140726", lit="#ffd36e", n=11):
    out, x, k = "", x0, seed
    for _ in range(n):
        k = (k * 37 + 11) % 97
        bw, bh = 14 + k % 12, 26 + (k * 3) % 54
        out += f'<rect x="{x}" y="{base - bh}" width="{bw}" height="{bh}" fill="{fill}"/>'
        for wy in range(base - bh + 5, base - 4, 8):
            for wx in (x + 3, x + bw - 6):
                if (wx * 7 + wy * 3 + k) % 5 < 2:
                    out += f'<rect {A("tw", 3 + (wx % 5), delay=(wy % 7) * .4)} x="{wx}" y="{wy}" width="2.6" height="3.4" fill="{lit}"/>'
        x += bw + 2
        if x > x0 + w:
            break
    return out


# ── Décoration d'avatar : deux palmiers, soleil rétro en haut à droite, arcs néon, voiture devant
FRAME = ("<defs>" + SUNGRAD + "</defs>"
         + f'<g {A("glow", 3)}>' + retro_sun(100, -2, 17, "fs", 4) + "</g>"
         + f'<path d="M104 62A52 52 0 0 1 66 100" fill="none" stroke="{PINK}" stroke-width="5" opacity=".35" stroke-linecap="round"/>'
         + f'<path {A("glow", 1.8)} d="M104 62A52 52 0 0 1 66 100" fill="none" stroke="#ffd1ef" stroke-width="1.6" stroke-linecap="round"/>'
         + f'<path d="M-3 40A52 52 0 0 1 22 6" fill="none" stroke="{CYAN}" stroke-width="4" opacity=".3" stroke-linecap="round"/>'
         + f'<path {A("glow", 2.2, delay=.7)} d="M-3 40A52 52 0 0 1 22 6" fill="none" stroke="#d6fbff" stroke-width="1.4" stroke-linecap="round"/>'
         + palm(-4, 104, 70, 6, scale=1.05) + palm(110, 108, 46, -8, sway=1.2, scale=.8)
         + f'<g {A("bob", 2.4)}>' + car(18, 96, 1.0, mid="f") + "</g>"
         + star(30, -12, 4, "#fff3fb", .4) + star(-12, 70, 3, "#c8fbff", 1.3))

# ── Cadre de profil : enseigne néon (palmier + soleil) en haut à gauche, ville allumée en bas
NEON_SIGN = ('<g fill="none" stroke-linecap="round" stroke-linejoin="round">'
             f'<g stroke="{PINK}" stroke-width="5" opacity=".35"><path d="M14 58V22"/><path d="M14 22q-12-4-16 4M14 22q12-6 18 2M14 22q-6-10-16-8M14 22q8-10 18-6"/>'
             '<path d="M40 44a14 14 0 0 1 28 0"/><path d="M38 48h32M42 53h24"/></g>'
             f'<g {A("glow", 2.6)} stroke="#ffd1ef" stroke-width="1.6"><path d="M14 58V22"/><path d="M14 22q-12-4-16 4M14 22q12-6 18 2M14 22q-6-10-16-8M14 22q8-10 18-6"/></g>'
             f'<g {A("glow", 1.9, delay=.6)} stroke="#fff4c2" stroke-width="1.6"><path d="M40 44a14 14 0 0 1 28 0"/><path d="M38 48h32M42 53h24"/></g>'
             f'<path d="M4 64h72" stroke="{CYAN}" stroke-width="4" opacity=".3"/><path {A("glow", 2.2, delay=1.1)} d="M4 64h72" stroke="#d6fbff" stroke-width="1.2"/></g>')
CITY = skyline(0, 60, 160, 7)

# ── Effet de profil : scène en trois temps (apparition, voiture qui traverse, état calme)
SCENE_KF = ("<style>@keyframes rise{from{transform:translateY(160px)}to{transform:none}}"
            "@keyframes calm{0%,55%{opacity:1}100%{opacity:.3}}"
            "@keyframes grow{from{transform:scale(0)}to{transform:scale(1)}}"
            "@keyframes drive{0%{transform:translateX(-120px);opacity:0}8%{opacity:1}92%{opacity:1}100%{transform:translateX(420px);opacity:0}}"
            "@keyframes lightson{from{opacity:0}to{opacity:1}}"
            "@keyframes sweep{from{stroke-dashoffset:1176}to{stroke-dashoffset:0}}"
            "@keyframes fadeline{0%,70%{opacity:1}100%{opacity:.25}}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
SCENE = ('<defs>' + SUNGRAD + '<radialGradient id="dusk" cx=".5" cy="1" r=".9"><stop offset="0" stop-color="#ff7a59" stop-opacity=".8"/>'
         '<stop offset=".45" stop-color="#d63384" stop-opacity=".4"/><stop offset="1" stop-color="#2a0b4a" stop-opacity="0"/></radialGradient></defs>' + SCENE_KF
         + '<g style="animation:calm 5s ease-out forwards">'
         + '<rect width="300" height="300" fill="url(#dusk)" style="animation:lightson 1.2s ease-out both"/>'
         + '<g style="animation:rise 1.8s cubic-bezier(.2,.8,.2,1) both">' + retro_sun(150, 300, 74, "es", 6) + '</g>'
         + '<g style="animation:lightson 1s ease-out 1.2s both" transform="translate(0 300) scale(1 .55) translate(0 -300)">' + skyline(0, 300, 300, 3, n=18) + '</g>'
         + '<g style="transform-origin:0px 300px;animation:grow 1.1s cubic-bezier(.2,1.4,.4,1) .5s both">' + palm(14, 306, 120, 14, scale=1.4) + '</g>'
         + '<g style="transform-origin:300px 300px;animation:grow 1.1s cubic-bezier(.2,1.4,.4,1) .75s both">' + palm(290, 308, 96, -12, sway=1, scale=1.2) + '</g>'
         + '</g>'
         + '<g style="animation:drive 2.4s cubic-bezier(.5,0,.5,1) 1.4s both">' + car(0, 272, 1.5, mid="e")
         + f'<path d="M-90 290h86" stroke="{PINK}" stroke-width="3" stroke-linecap="round" opacity=".6"/><path d="M-60 284h56" stroke="{CYAN}" stroke-width="2" stroke-linecap="round" opacity=".6"/></g>'
         + f'<rect x="3" y="3" width="294" height="294" rx="18" fill="none" stroke="{PINK}" stroke-width="3" stroke-dasharray="300 876" '
           'style="animation:sweep 2.6s linear .2s both,fadeline 5s ease-out both"/>'
         + f'<rect x="3" y="3" width="294" height="294" rx="18" fill="none" stroke="{CYAN}" stroke-width="2" stroke-dasharray="160 1016" '
           'style="animation:sweep 2.6s linear .9s both,fadeline 5s ease-out both"/>')

# ── Bandeau : panorama coucher de soleil, mer qui scintille, ville, palmiers, voiture qui passe en boucle
BANNER_KF = ("<style>@keyframes cruise{0%{transform:translateX(-160px)}100%{transform:translateX(960px)}}"
             "@keyframes shimmer{0%,100%{opacity:.25}50%{opacity:.8}}</style>")
BANNER = ('<defs>' + SUNGRAD + '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14062e"/><stop offset=".45" stop-color="#5a1a6b"/>'
          '<stop offset=".75" stop-color="#e0457b"/><stop offset="1" stop-color="#ff9a5a"/></linearGradient>'
          '<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3b1060"/><stop offset="1" stop-color="#12051f"/></linearGradient></defs>' + BANNER_KF
          + '<rect width="800" height="240" fill="url(#sky)"/>'
          + "".join(star(x, y, s, "#fff", i * .41, 3) for i, (x, y, s) in enumerate(((60, 26, 2.4), (170, 46, 1.6), (260, 18, 2), (540, 30, 2.2), (650, 52, 1.6), (740, 22, 2.4))))
          + retro_sun(400, 150, 92, "bs", 6)
          + skyline(70, 170, 200, 5, "#1d0a33", n=12) + skyline(520, 170, 220, 9, "#1d0a33", n=12)
          + '<rect y="168" width="800" height="72" fill="url(#sea)"/>'
          + "".join(f'<rect x="{400 - w / 2}" y="{176 + i * 9}" width="{w}" height="2.2" rx="1.1" fill="#ff9ec9" '
                    f'style="animation:shimmer {2.2 + i * .4}s ease-in-out {-i * .5}s infinite"/>' for i, w in enumerate((150, 120, 96, 70, 46, 26)))
          + '<rect y="214" width="800" height="26" fill="#0d0418"/>'
          + f'<path d="M0 214h800" stroke="{PINK}" stroke-width="1.6" opacity=".7"/>'
          + '<g style="animation:cruise 9s linear infinite">' + car(0, 198, 1.1, mid="b")
          + f'<path d="M-70 214h66" stroke="{PINK}" stroke-width="3" stroke-linecap="round" opacity=".7"/></g>'
          + palm(40, 246, 170, 24, scale=1.9) + palm(110, 250, 120, 14, sway=.8, scale=1.4)
          + palm(760, 248, 160, -22, sway=.4, scale=1.8) + palm(690, 252, 110, -10, sway=1.3, scale=1.3))

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    f'.av.fr-mn-palmier::before{{inset:-20%;border-radius:0;border:0;background:{svg(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
    '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 5px #ff4fb877) drop-shadow(0 2px 3px #0008)}.fr-mn-palmier::after{content:none}',
    f'.pfr.pf-mn-ocean{{box-shadow:inset 0 0 0 2px {PINK}aa,inset 0 0 18px #ff4fb833;background:none}}'
    f'.pfr.pf-mn-ocean::before{{background:{svg(NEON_SIGN, "-6 8 86 62")} top 6px left 6px/112px 81px no-repeat}}'
    f'.pfr.pf-mn-ocean::after{{background:{svg(CITY, "0 0 160 60")} bottom right/120px 46px no-repeat;opacity:.7}}',
    f'.pfx-mn-coucher::before{{background:{svg(SCENE, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-mn-coucher::after{{display:none}}',
    f'.banner.bn-mn-skyline{{background:{svg(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    f'.nf-mn-neon{{color:#ffe3f5;text-shadow:0 0 4px {PINK},0 0 12px {PINK},0 0 22px #ff4fb888;animation:mn-flicker 6s linear infinite}}'
    '@keyframes mn-flicker{0%,92%,96%,100%{opacity:1}94%{opacity:.55}}@media (prefers-reduced-motion:reduce){.nf-mn-neon{animation:none}}',
]
CAR_CURSOR = ('<g transform="rotate(-35 14 14)"><g transform="translate(-3 4) scale(.5)">'
              '<path d="M60 9q2 0 3 2l1 3H0l1-4 6-2 9-3 9-4q10-2 19 1l9 4z" fill="#ff3d9a" stroke="#2a0b2e" stroke-width="2"/>'
              '<path d="M18 5l8-3.6q8-1.6 15 .6l5 3z" fill="#1b2b52"/>'
              '<circle cx="14" cy="14.5" r="4.6" fill="#140616" stroke="#ddd" stroke-width="1.6"/><circle cx="50" cy="14.5" r="4.6" fill="#140616" stroke="#ddd" stroke-width="1.6"/>'
              '<path d="M62 9.4l3 .4" stroke="#fff6c2" stroke-width="3" stroke-linecap="round"/></g></g>')
NEON_DOT = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><defs><radialGradient id="g"><stop offset="0" stop-color="#fff"/>'
            '<stop offset=".35" stop-color="COL"/><stop offset="1" stop-color="COL" stop-opacity="0"/></radialGradient></defs><circle cx="10" cy="10" r="10" fill="url(#g)"/></svg>')
PACK = {
    "css": "\n".join(CSS),
    "curs": {"mn-voiture": [CAR_CURSOR, 24, 6]},
    "trails": {"mn-neon": {"sprites": [NEON_DOT.replace("COL", PINK), NEON_DOT.replace("COL", CYAN), NEON_DOT.replace("COL", "#b46bff")],
                           "size": [5, 9], "vx": [-.2, .2], "vy": [-.15, .15], "life": [420, 700]}},
    "labels": {"frame": [["mn-palmier", "Palmiers au néon"]], "pframe": [["mn-ocean", "Ocean Drive"]],
               "effect": [["mn-coucher", "Coucher de soleil"]], "banner": [["mn-skyline", "Miami au crépuscule"]],
               "name": [["mn-neon", "Néon rose"]], "cur": [["mn-voiture", "Voiture de sport"]], "trail": [["mn-neon", "Traînée néon"]]},
    "packs": {"miami-nights": ["Miami Nights", "Palmiers, néons, coucher de soleil et voiture de sport."]},
    "hero": {"miami": ["bn-mn-skyline", "Nouveau"]},
    "en": {"Palmiers au néon": "Neon palms", "Ocean Drive": "Ocean Drive", "Coucher de soleil": "Sunset", "Miami au crépuscule": "Miami at dusk",
           "Néon rose": "Pink neon", "Voiture de sport": "Sports car", "Traînée néon": "Neon trail", "Nouveau": "New",
           "Palmiers, néons, coucher de soleil et voiture de sport.": "Palm trees, neon lights, sunset and a sports car."},
}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "miami-nights.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Généré par tools/pack_miami_nights.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(PACK, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
