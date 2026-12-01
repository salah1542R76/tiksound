"""Pack « Israël » (collection Israël) : drapeau bleu et blanc qui flotte, étoile, feux d'artifice. Écrit packs/israel.js.

Seulement le drapeau et ses couleurs (aucune personne, carte ni slogan). Le moteur `build_flag_pack` sert aussi au pack Algérie.
Lancer : .venv/Scripts/python.exe tools/pack_israel.py
"""
import itertools
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, star, svg  # noqa: E402

_N = itertools.count(1)


def uid(p="u"):
    return f"{p}{next(_N)}"


WV = ("<style>@keyframes wv{0%,100%{transform:translateY(calc(var(--a)*-1))}50%{transform:translateY(var(--a))}}"
      "@keyframes shd{0%,100%{opacity:0}50%{opacity:.14}}"
      "@keyframes spinr{to{transform:rotate(1turn)}}"
      "@keyframes floatup{0%{transform:translateY(0);opacity:0}15%{opacity:.8}85%{opacity:.8}100%{transform:translateY(-290px);opacity:0}}"
      "@keyframes sw2{0%{transform:rotate(-5deg)}100%{transform:rotate(5deg)}}</style>")


def flag_wave(x, y, w, h, content, n=6, amp=1.4, dur=2.4, left=False):
    """Drapeau qui ondule : bandes verticales décalées dans le temps (transform seulement), ombre qui suit la vague."""
    k = uid("f")
    sw = w / n
    defs = f'<defs><g id="{k}">{content(w, h)}</g>'
    defs += "".join(f'<clipPath id="{k}c{i}"><rect x="{i * sw - .3:.2f}" y="{-amp * 3:.1f}" width="{sw + .6:.2f}" height="{h + amp * 6:.1f}"/></clipPath>' for i in range(n))
    out = defs + f'</defs><g transform="translate({x} {y})">'
    for i in range(n):
        j = (n - 1 - i) if left else i
        a = amp * (.2 + .8 * j / max(n - 1, 1))
        d = f'{dur}s ease-in-out {-j * dur / n * .8:.2f}s infinite'
        out += (f'<g style="--a:{a:.2f}px;animation:wv {d}"><g clip-path="url(#{k}c{i})"><use href="#{k}"/>'
                f'<rect x="{i * sw - .3:.2f}" y="0" width="{sw + .6:.2f}" height="{h}" fill="#000" style="animation:shd {d}"/></g></g>')
    return out + "</g>"


def pole(x, y1, y2, r=1.3, ball=True):
    s = (f'<rect x="{x - r}" y="{y1}" width="{2 * r}" height="{y2 - y1}" rx="{r}" fill="#c9d2e3" stroke="#1b2438" stroke-width=".6"/>'
         f'<path d="M{x - r * .35:.2f} {y1 + 1}V{y2 - 1}" stroke="#fff" stroke-width=".5" opacity=".8"/>')
    if ball:
        s += (f'<circle cx="{x}" cy="{y1 - r * .6:.1f}" r="{r * 1.9:.2f}" fill="#f2f5fb" stroke="#1b2438" stroke-width=".6"/>'
              f'<circle cx="{x - r * .5:.1f}" cy="{y1 - r * 1.1:.1f}" r="{r * .55:.2f}" fill="#fff"/>')
    return s


def rays(cx, cy, n, r, fill, op):
    out = ""
    for i in range(n):
        a = i * 2 * math.pi / n
        a2 = a + math.pi / n * .55
        out += f'<path d="M{cx} {cy}L{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}L{cx + r * math.cos(a2):.1f} {cy + r * math.sin(a2):.1f}Z"/>'
    return f'<g fill="{fill}" opacity="{op}">{out}</g>'


def burst(cx, cy, r, cols, t, dur=1.5, n=12):
    out = ""
    for i in range(n):
        a = i * 2 * math.pi / n
        c = cols[i % len(cols)]
        x1, y1, x2, y2 = (cx + r * .35 * math.cos(a), cy + r * .35 * math.sin(a), cx + r * math.cos(a), cy + r * math.sin(a))
        out += (f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}" stroke="{c}" stroke-width="{3 if i % 2 else 2}" stroke-linecap="round"/>'
                f'<circle cx="{cx + r * 1.12 * math.cos(a):.1f}" cy="{cy + r * 1.12 * math.sin(a):.1f}" r="{2.2 if i % 2 else 1.5}" fill="{c}"/>')
    return (f'<g style="transform-origin:{cx}px {cy}px;animation:burst {dur}s cubic-bezier(.1,.7,.3,1) {t}s both">{out}</g>')


# ───────── dessins propres à chaque drapeau
def il_flag(w, h):
    bl = "#0038b8"
    sh, sp = h * .17, h * .094
    star_ = il_emb(w / 2, h / 2, h * .2, bl, h * .034)
    return (f'<rect width="{w}" height="{h}" fill="#fff"/><rect y="{sp:.2f}" width="{w}" height="{sh:.2f}" fill="{bl}"/>'
            f'<rect y="{h - sp - sh:.2f}" width="{w}" height="{sh:.2f}" fill="{bl}"/>{star_}'
            f'<rect width="{w}" height="{h}" fill="none" stroke="#0a1a4a" stroke-opacity=".25" stroke-width=".8"/>')


def il_emb(cx, cy, r, col, sw):
    """Étoile à six branches (deux triangles entrelacés), contour seulement."""
    a = [(cx, cy - r), (cx + r * .866, cy + r / 2), (cx - r * .866, cy + r / 2)]
    b = [(cx, cy + r), (cx + r * .866, cy - r / 2), (cx - r * .866, cy - r / 2)]
    d = "".join("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in t) + "Z" for t in (a, b))
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw:.2f}" stroke-linejoin="miter"/>'


# ───────── moteur commun
def build_flag_pack(c):
    """c : id, pre, flag(w,h), emb(cx,cy,r,col,sw), ratio, c1, c2 (couleurs vives), light, glow, sky[3], fw (couleurs feux), noms, textes."""
    FL, EMB, C1, C2, LT, GL = c["flag"], c["emb"], c["c1"], c["c2"], c["light"], c["glow"]
    RY = c.get("ray", LT)

    def emb_glow(cx, cy, r, col=None, sw=None, op=.45):
        col = col or LT
        sw = sw or max(r * .17, 1.1)
        return (f'<g opacity="{op}" style="filter:blur(0)"><circle cx="{cx}" cy="{cy}" r="{r * 1.35:.1f}" fill="{GL}" opacity=".35"/></g>'
                + EMB(cx, cy, r, col, sw))

    # ── décoration d'avatar
    s = WV
    for th, cn in ((205, 255), (25, 75)):
        pts = [(50 + 57 * math.cos(math.radians(t)), 50 + 57 * math.sin(math.radians(t))) for t in (th - 35, th + 35)]
        d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}A57 57 0 0 1 {pts[1][0]:.1f} {pts[1][1]:.1f}"
        s += (f'<path d="{d}" fill="none" stroke="{GL}" stroke-width="6" opacity=".35" stroke-linecap="round"/>'
              f'<path {A("glow", 2.6, delay=th / 90)} d="{d}" fill="none" stroke="{LT}" stroke-width="1.8" stroke-linecap="round"/>'
              f'<path d="{d}" fill="none" stroke="{C1}" stroke-width="3.4" stroke-linecap="round" stroke-dasharray="26 70" opacity=".9"/>')
    for (ex, ey, er, dl) in ((50 + 59 * math.cos(math.radians(225)), 50 + 59 * math.sin(math.radians(225)), 6, 0),
                             (50 + 59 * math.cos(math.radians(45)), 50 + 59 * math.sin(math.radians(45)), 6, 1.2)):
        s += f'<g {A("glow", 3, delay=dl)}>{emb_glow(ex, ey, er, op=.9)}</g>'
    s += pole(112, -13, 50) + flag_wave(81, -12, 30, 20, FL, n=6, amp=1.5, dur=2.2, left=True)
    s += pole(-12, 86, 119) + flag_wave(-11, 88, 27, 18, FL, n=6, amp=1.3, dur=2.6)
    s += star(24, -12, 4, "#fff", .4) + star(112, 72, 3.4, "#fff", 1.3) + star(-14, 40, 3, LT, .8) + star(70, 118, 3, LT, 1.8)
    FRAME = s

    # ── cadre de profil : banderole de fanions en haut, deux drapeaux sur mât dans les coins
    bunt = '<path d="M0 3Q24 15 48 3" fill="none" stroke="#e8eefc" stroke-width="1.2"/>'
    for i, t in enumerate((.12, .5, .88)):
        x, y = 2 * (1 - t) * t * 24 + t * t * 48, (1 - t) ** 2 * 3 + 2 * (1 - t) * t * 15 + t * t * 3
        bunt += (f'<g style="transform-origin:{x:.1f}px {y:.1f}px;animation:sw2 {2.4 + i * .5}s ease-in-out {-i * .7}s infinite alternate">'
                 f'<path d="M{x - 6:.1f} {y:.1f}h12l-6 14z" fill="{C1 if i % 2 == 0 else "#fff"}" stroke="#16213c" stroke-width=".6"/></g>')
    BUNT = WV + bunt
    PF_L = (WV + f'<circle cx="46" cy="30" r="30" fill="{GL}" opacity=".18"/>' + pole(10, 6, 80, 1.5) + flag_wave(11, 8, 62, 42, FL, n=6, amp=2, dur=2.6)
            + star(88, 14, 4, "#fff", .6) + star(96, 44, 3, LT, 1.4))
    PF_R = (WV + f'<circle cx="38" cy="26" r="24" fill="{GL}" opacity=".18"/>' + pole(68, 6, 66, 1.3) + flag_wave(29, 8, 38, 26, FL, n=6, amp=1.5, dur=2.2, left=True)
            + f'<g {A("glow", 3)}>{emb_glow(14, 52, 7, op=.9)}</g>' + star(10, 14, 3.4, "#fff", .2))

    # ── effet de profil en trois temps
    kf = ("<style>@keyframes calm{0%,50%{opacity:1}100%{opacity:.3}}@keyframes lightson{from{opacity:0}to{opacity:1}}"
          "@keyframes burst{0%{transform:scale(.1);opacity:0}12%{opacity:1}100%{transform:scale(1);opacity:0}}"
          "@keyframes drop{0%{transform:translateY(-90px)}60%{transform:translateY(6px)}80%{transform:translateY(-2px)}100%{transform:none}}"
          "@keyframes pop{0%{transform:scale(0) rotate(-40deg);opacity:0}70%{transform:scale(1.12) rotate(4deg);opacity:1}100%{transform:scale(1) rotate(0);opacity:1}}"
          "@keyframes ping{0%{transform:scale(.2);opacity:.9}100%{transform:scale(1.9);opacity:0}}</style>")
    S = WV + kf + f'<defs><radialGradient id="wash" cx=".5" cy="1" r=".9"><stop offset="0" stop-color="{C1}" stop-opacity=".7"/><stop offset=".5" stop-color="{GL}" stop-opacity=".25"/><stop offset="1" stop-color="{GL}" stop-opacity="0"/></radialGradient></defs>'
    S += '<g style="animation:calm 6s ease-out forwards">'
    S += '<rect width="300" height="300" fill="url(#wash)" style="animation:lightson 1.2s ease-out both"/>'
    S += '<g style="animation:drop 1.3s cubic-bezier(.3,1.2,.4,1) .15s both">'
    S += f'<path d="M-10 8Q150 62 310 8" fill="none" stroke="#e8eefc" stroke-width="1.8"/>'
    for i in range(5):
        t = .1 + i * .2
        x, y = 2 * (1 - t) * t * 150 + t * t * 300 - 10 * (1 - t) ** 2 + 0 * t, (1 - t) ** 2 * 8 + 2 * (1 - t) * t * 62 + t * t * 8
        x = -10 * (1 - t) ** 2 + 2 * (1 - t) * t * 150 + 310 * t * t
        S += f'<g style="transform-origin:{x:.1f}px {y:.1f}px;animation:sw2 {2.2 + i % 3 * .4}s ease-in-out {-i * .5}s infinite alternate">' + flag_wave(x - 15, y, 30, 20, FL, n=3, amp=1, dur=2 + i % 3 * .3) + "</g>"
    S += "</g>"
    for t, dl in ((.5, 0), (.5, .55)):
        S += f'<circle cx="150" cy="130" r="56" fill="none" stroke="{LT}" stroke-width="3" style="transform-origin:150px 130px;animation:ping 1.5s ease-out {t + dl + .2}s both"/>'
    S += f'<g style="transform-origin:150px 130px;animation:pop 1.1s cubic-bezier(.2,1.3,.4,1) .35s both"><circle cx="150" cy="130" r="58" fill="{GL}" opacity=".3"/>' + EMB(150, 130, 46, "#fff", 8) + EMB(150, 130, 46, C1, 4.5) + "</g>"
    for (bx, by, br, t) in ((62, 118, 50, 1.5), (240, 100, 56, 2.1), (150, 200, 44, 2.7), (46, 230, 36, 3.2), (254, 220, 40, 3.7)):
        S += burst(bx, by, br, c["fw"], t)
    S += "</g>"
    EFFECT = S

    # ── bandeau : grand drapeau qui flotte devant un soleil de rayons, fanions, drapeaux de chaque côté, emblèmes qui montent
    w = round(150 * c["ratio"])
    fx = 400 - w / 2
    B = WV + (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c["sky"][0]}"/><stop offset=".6" stop-color="{c["sky"][1]}"/><stop offset="1" stop-color="{c["sky"][2]}"/></linearGradient>'
              f'<radialGradient id="halo"><stop offset="0" stop-color="{RY}" stop-opacity=".55"/><stop offset="1" stop-color="{RY}" stop-opacity="0"/></radialGradient></defs>')
    B += '<rect width="800" height="240" fill="url(#sky)"/><circle cx="400" cy="120" r="170" fill="url(#halo)"/>'
    B += f'<g style="transform-origin:400px 120px;animation:spinr 120s linear infinite">{rays(400, 120, 14, 420, RY, .15)}</g>'
    B += "".join(star(x, y, s_, "#fff", i * .5, 3) for i, (x, y, s_) in enumerate(((60, 30, 3), (150, 70, 2), (230, 24, 2.4), (580, 36, 2.6), (660, 82, 2), (740, 28, 3), (90, 150, 2), (720, 160, 2))))
    for i, x in enumerate((70, 160, 230, 570, 640, 735)):
        B += (f'<g style="animation:floatup {9 + i * 1.7}s linear {-i * 2.3}s infinite"><g transform="translate({x} 262)" opacity=".9">'
              + emb_glow(0, 0, 9 + i % 3 * 2, op=1) + "</g></g>")
    B += '<path d="M-10 6Q400 54 810 6" fill="none" stroke="#e8eefc" stroke-width="1.8" opacity=".8"/>'
    for i in range(11):
        t = .04 + i * .092
        x = -10 * (1 - t) ** 2 + 2 * (1 - t) * t * 400 + 810 * t * t
        y = (1 - t) ** 2 * 6 + 2 * (1 - t) * t * 54 + t * t * 6
        B += (f'<g style="transform-origin:{x:.1f}px {y:.1f}px;animation:sw2 {2.4 + i % 4 * .4}s ease-in-out {-i * .4}s infinite alternate">'
              f'<path d="M{x - 9:.1f} {y:.1f}h18l-9 22z" fill="{C1 if i % 2 == 0 else "#fff"}" stroke="#16213c" stroke-width=".8"/></g>')
    B += pole(fx - 3, 44, 238, 2.4) + flag_wave(fx, 48, w, 150, FL, n=9, amp=3, dur=3)
    B += pole(112, 92, 238, 1.8) + flag_wave(114, 96, 80, round(80 / c["ratio"]), FL, n=5, amp=2, dur=2.5)
    B += pole(688, 92, 238, 1.8) + flag_wave(608, 96, 80, round(80 / c["ratio"]), FL, n=5, amp=2, dur=2.5, left=True)
    B += f'<rect y="226" width="800" height="14" fill="#06101f" opacity=".7"/><path d="M0 226h800" stroke="{LT}" stroke-width="1" opacity=".5"/>'
    BANNER = B

    # ── curseur et traînée
    cl = '<path d="M7 4Q12 1 16 4T26 4V15Q21 18 16 15T7 15Z"/>'
    CUR = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 28">'
           f'<defs><clipPath id="k">{cl}</clipPath></defs><rect x="5" y="3" width="2.4" height="23" rx="1.2" fill="#c9d2e3" stroke="#1b2438" stroke-width=".6"/>'
           '<circle cx="6.2" cy="2.8" r="2.3" fill="#fff" stroke="#1b2438" stroke-width=".6"/>'
           f'<g clip-path="url(#k)"><g transform="translate(7 2) scale({19 / 100:.4f})">{FL(100, 100 / c["ratio"])}</g></g>'
           f'<path d="M7 4Q12 1 16 4T26 4V15Q21 18 16 15T7 15Z" fill="none" stroke="#0a1633" stroke-width=".9"/></svg>')

    def spr(inner):
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">{inner}</svg>'
    k = uid("s")
    sp_flag = spr(f'<defs><clipPath id="{k}"><path d="M2 6Q7 3 12 6T22 6V17Q17 20 12 17T2 17Z"/></clipPath></defs><g clip-path="url(#{k})"><g transform="translate(2 3) scale(.2)">{FL(100, 100 / c["ratio"])}</g></g>'
                  '<path d="M2 6Q7 3 12 6T22 6V17Q17 20 12 17T2 17Z" fill="none" stroke="#0a1633" stroke-width=".9"/>')
    sp_emb = spr(f'<circle cx="12" cy="12" r="11" fill="{GL}" opacity=".35"/>' + EMB(12, 12, 8, "#fff", 3.4) + EMB(12, 12, 8, C1, 1.9))
    sp_dot = spr(f'<defs><radialGradient id="g"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="{LT}"/><stop offset="1" stop-color="{LT}" stop-opacity="0"/></radialGradient></defs><circle cx="12" cy="12" r="11" fill="url(#g)"/>')

    P, V = c["pre"], c["pre"]
    SLICE = "preserveAspectRatio='xMidYMid slice'"
    glow = c["name_glow"]
    css = [
        f'.av.fr-{P}drapeau::before{{inset:-20%;border-radius:0;border:0;background:{svg(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
        f'-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px {GL}99) drop-shadow(0 2px 3px #0008)}}.av.fr-{P}drapeau::after{{content:none}}',
        f'.pfr.pf-{P}fanions{{box-shadow:inset 0 0 0 2px {C1}aa,inset 0 -30px 28px -26px {GL}66;background:{svg(BUNT, "0 0 48 22")} top left/48px 22px repeat-x}}'
        f'.pfr.pf-{P}fanions::before{{background:{svg(PF_L, "0 0 108 84")} top 14px left 4px/108px 84px no-repeat}}'
        f'.pfr.pf-{P}fanions::after{{background:{svg(PF_R, "0 0 80 70")} top 14px right 4px/80px 70px no-repeat}}',
        f'.pfx-{P}feux::before{{background:{svg(EFFECT, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-{P}feux::after{{display:none}}',
        f'.banner.bn-{P}defile{{background:{svg(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
        f'.nf-{P}eclat{{color:{c["name_col"]};text-shadow:0 0 3px {glow},0 0 10px {glow},0 0 20px {glow}99;animation:{P}pulse 5s ease-in-out infinite}}'
        f'@keyframes {P}pulse{{0%,100%{{opacity:1}}50%{{opacity:.8}}}}@media (prefers-reduced-motion:reduce){{.nf-{P}eclat{{animation:none}}}}',
    ]
    n = c["names"]
    return {
        "css": "\n".join(css),
        "curs": {f"{P}drapeau": [CUR, 6, 26]},
        "trails": {f"{P}fete": {"sprites": [sp_flag, sp_emb, sp_dot], "size": [8, 14], "vx": [-.25, .25], "vy": [-.2, .05], "life": [450, 800]}},
        "labels": {"frame": [[f"{P}drapeau", n[0]]], "pframe": [[f"{P}fanions", n[1]]], "effect": [[f"{P}feux", n[2]]], "banner": [[f"{P}defile", n[3]]],
                   "name": [[f"{P}eclat", n[4]]], "cur": [[f"{P}drapeau", n[5]]], "trail": [[f"{P}fete", n[6]]]},
        "packs": {c["id"]: [c["title"], c["desc"]]},
        "hero": {c["coll"]: [f"bn-{P}defile", "Nouveau"]},
        "en": {**c["en"], "Nouveau": "New"},
    }


CFG = dict(
    id="israel", pre="il-", coll="israel", title="Israël", desc="Drapeau bleu et blanc qui flotte, étoile et feux d'artifice.",
    flag=il_flag, emb=il_emb, ratio=1.375, c1="#2f6bff", c2="#ffffff", light="#cfe0ff", glow="#1f5cff",
    sky=("#04123a", "#0b2f86", "#3a78e8"), fw=("#ffffff", "#4f86ff", "#bcd3ff"),
    name_col="#eef4ff", name_glow="#2f6bff",
    names=("Drapeau flottant", "Fanions bleu et blanc", "Feux d'artifice", "Drapeau au vent", "Bleu lumineux", "Drapeau sur mât", "Fête bleu et blanc"),
    en={"Drapeau flottant": "Waving flag", "Fanions bleu et blanc": "Blue and white bunting", "Feux d'artifice": "Fireworks", "Drapeau au vent": "Flag in the wind",
        "Bleu lumineux": "Glowing blue", "Drapeau sur mât": "Flag on a pole", "Fête bleu et blanc": "Blue and white party",
        "Israël": "Israel", "Drapeau bleu et blanc qui flotte, étoile et feux d'artifice.": "Waving blue and white flag, star and fireworks."},
)
PACK = build_flag_pack(CFG)

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "israel.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Généré par tools/pack_israel.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(PACK, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
