"""Pack « Mélodie des sirènes » v2 (collection Sirènes) : couronne de grosses perles irisées, dauphins nacrés, coquillage, bulles, arc-en-ciel.
Écrit packs/mermaid-melodies.js. Créations originales. Lancer : .venv/Scripts/python.exe tools/pack_mermaid_melodies.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2kit_p4 import A, P, dd, hi, lg, mir, rg, sv as _sv, use, write  # noqa: E402
from decorations import star  # noqa: E402

OL, PINK, VIO = "#3d2a73", "#ff9ad8", "#b79bff"
COLS = ("#ffb3d9", "#a9d6ff", "#a8f0dc", "#cdb4ff", "#fff0b3")


def pearl(k):
    return (f'<g id="pl{k}"><circle r="6" fill="url(#pr{k})" stroke="{OL}" stroke-width="2.4"/>'
            '<ellipse cx="-2" cy="-2.2" rx="2" ry="1.2" fill="#fff" opacity=".95" transform="rotate(-30 -2 -2)"/><circle cx="2.3" cy="2.5" r=".9" fill="#fff" opacity=".6"/></g>')


def shell():
    d, ribs = "M-4 5", ""
    for k in range(7):
        a0, a1, am = (-84 + 24 * k), (-60 + 24 * k), (-72 + 24 * k)
        p0, p1, pm = (math.sin(math.radians(a)) for a in (a0, a1, am))
        c0, c1, cm = (math.cos(math.radians(a)) for a in (a0, a1, am))
        d += f"L{20*p0:.1f} {5-20*c0:.1f}Q{31*pm:.1f} {5-31*cm:.1f} {20*p1:.1f} {5-20*c1:.1f}"
        ribs += f"M0 5L{20*p1:.1f} {5-20*c1:.1f}"
    d += "L4 5Z"
    return (f'<g id="sh">' + P(d, "url(#shg)", OL, 2.8) + f'<path d="{ribs}" stroke="#b27ad8" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
            + hi("M-14 -12Q-8 -19 0 -21", "#fff", 2) + P("M-6 5Q0 12 6 5Q4 1 0 1Q-4 1-6 5Z", "#ffe1f3", OL, 2.2) + "</g>")


BODY = "M0 30C6 12 24 3 42 6C46 6.5 50 8 54 9C51 12 47 12.5 44 13C38 26 20 34 0 30Z"
DOL = ('<g id="dol">' + P("M20 6C22 -2 28 -6 33 -5C29 0 29 4 31 6Z", "url(#dg)", OL, 2.4) + P("M2 30C-4 26-9 24-15 25C-12 29-8 32-3 32Z", "url(#dg)", OL, 2.4)
       + P("M2 30C-3 34-7 38-13 41C-10 35-7 32-2 29Z", "url(#dg)", OL, 2.4) + P(BODY, "url(#dg)", OL, 2.8)
       + P("M30 20C28 28 31 33 37 36C36 30 37 25 37 19Z", "#c6b3ff", OL, 2.2)
       + '<path d="M44 13C38 26 20 34 0 30C14 28 30 24 42 11Z" fill="#fff" opacity=".4"/>'
       + hi("M9 18Q20 8 36 9", "#fff", 2.2) + '<circle cx="42" cy="9.4" r="1.7" fill="#3d2a73"/><circle cx="41.5" cy="8.9" r=".55" fill="#fff"/></g>')
DEFS = dd(*[rg(f"pr{k}", "#ffffff", c, (c, 1), cx=.35, cy=.3, r=.8) for k, c in enumerate(COLS)], *[pearl(k) for k in range(5)],
          lg("dg", "#a9ecff", "#dccbff", "#ffc2e6", x2=1, y2=1), lg("shg", "#fff0fb", "#ffbfe4", "#c79bff"),
          rg("bg", ("#ffffff", .05), ("#ffd0f0", .25), ("#a9ecff", .5), cx=.5, cy=.5, r=.5),
          lg("wat", "#8fe3ff", "#b49cff", "#ff9fd8"), lg("sea", "#2d7fb8", "#4b4bb0", "#3a2a80"), lg("cor", "#ff9fc4", "#ff5d9e"), lg("cb", "#8ff0d6", "#2fb9a5"),
          rg("halo", ("#fff8d0", .8), ("#ffc7ee", .3), ("#ffc7ee", 0)),
          '<g id="bu"><circle r="10" fill="url(#bg)" stroke="#fff" stroke-width="1.6" stroke-opacity=".85"/><path d="M-6 -3Q-4 -7 0 -8" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"/><circle cx="4" cy="4" r="1.3" fill="#fff" opacity=".8"/></g>',
          '<g id="sf">' + P("M0-10L3-3L10-3L4 2L6 9L0 5L-6 9L-4 2L-10-3L-3-3Z", "#ffb36b", "#a2431f", 2.2) + "</g>",
          shell(), DOL)
STYLE = ('@keyframes gone{0%,55%{opacity:1}100%{opacity:0}}@keyframes rise{from{transform:translateY(110px)}to{transform:none}}@keyframes calm{0%,62%{opacity:1}100%{opacity:.3}}'
         '@keyframes xx{0%{transform:translateX(-70px)}100%{transform:translateX(350px)}}@keyframes lightson{from{opacity:0}to{opacity:1}}@keyframes cross{0%{transform:translateX(-90px)}100%{transform:translateX(400px)}}'
         '@keyframes jump{0%{transform:translateY(60px) rotate(40deg)}50%{transform:translateY(-40px) rotate(0)}100%{transform:translateY(60px) rotate(-40deg)}}'
         '@keyframes float{0%{transform:translateY(0)}100%{transform:translateY(-300px)}}@keyframes slide{from{transform:translateX(-30px)}to{transform:translateX(30px)}}'
         '@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.06)}}')


def sv(inner, vb, extra=""):
    return _sv(inner, vb, DEFS, STYLE, extra)


def pol(a, r, cx=50, cy=50):
    t = math.radians(a)
    return cx + r * math.sin(t), cy - r * math.cos(t)


def bubble(x, y, r, dur=6, d=0, rise=False):
    inner = use("bu", x, y, r / 10)
    return f'<g {A("bob", dur, delay=d)}>{inner}</g>' if not rise else inner


# ── Avatar : couronne de grosses perles irisées en haut (perle centrale plus grosse), dauphin nacré qui saute en bas à droite, bulles
CROWN = ""
for i, a in enumerate(range(-70, 71, 14)):
    x, y = pol(a, 53)
    CROWN += use(f"pl{i % 5}", x, y, 1.35 if a == 0 else 1, 0)
FRAME = (CROWN + f'<g {A("bob", 3.4)}>' + use("dol", 62, 98, .7, -22) + "</g>"
         + bubble(-6, 70, 6, 5) + bubble(-12, 88, 4, 4, 1) + bubble(110, 40, 5, 6, .6) + star(-10, 36, 4, "#fff", .4) + star(112, 88, 3.4, "#fff", 1.1) + star(24, -14, 3, "#ffe6fb", .8))
FRAME_CSS = '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 6px #ff9ad899) drop-shadow(0 3px 3px #2a1a5faa)'

# ── Cadre de profil : cordon de perles sur tout le tour (9 tranches), grand coquillage-diadème en haut, dauphin et bulles en bas à droite
TILE = '<path d="M0 11H90" stroke="#3d2a73" stroke-width="3"/>' + "".join(use(f"pl{(i % 2) * 2 + 1 - (i % 2)}", 7.5 + 15 * i, 11, .8 if i % 2 else 1) for i in range(6))


def border_svg():
    s = "".join(f'<g transform="rotate({r} 45 45)">{TILE}</g>' for r in (0, 90, 180, 270))
    return s + "".join(use("pl2", x, y, 1.1) for x, y in ((12, 12), (78, 12), (12, 78), (78, 78)))


BORDER = sv(border_svg(), "0 0 90 90", 'width="90" height="90"')
TOPSHELL = (f'<g {A("pulse", 4, "0px 4px")}>' + use("sh", 0, 0, 1.9) + "</g>" + use("pl3", 0, -30, 1.5) + use("sf", -52, 4, .8, -20) + use("sf", 52, 4, .8, 20)
            + "".join(use(f"pl{i}", -26 - i * 8, 10 - i * 2, .7) for i in range(3)) + "".join(use(f"pl{i + 1}", 26 + i * 8, 10 - i * 2, .7) for i in range(3))
            + star(-30, -34, 4, "#fff", .3) + star(32, -36, 3.4, "#fff", 1.2))
BOTTOM = (f'<g {A("bob", 3.4)}>' + use("dol", 22, 54, 1.25, -14) + "</g>" + bubble(70, 36, 8, 5) + bubble(80, 62, 5, 4, 1) + bubble(10, 20, 4, 6, .5) + use("sf", 84, 80, .9, 20))


# ── Effet de profil : eau nacrée qui monte, bulles géantes, deux dauphins qui sautent, puis bulles discrètes
def dolphin_jump(delay, x0):
    return (f'<g style="animation:xx 2.8s linear {delay}s both"><g style="animation:jump 2.8s ease-in-out {delay}s both"><g transform="translate({x0} 160) scale(1.3)">'
            + use("dol") + "</g></g></g>")


SCENE = ('<g style="animation:gone 4.2s ease-out forwards">'
         '<rect width="300" height="300" fill="url(#wat)" opacity=".28" style="animation:lightson 1.6s ease-out both"/>'
         + "".join(f'<path d="M-20 {y}Q40 {y-26} 100 {y}T220 {y}T340 {y}" fill="none" stroke="{c}" stroke-width="14" opacity=".28" style="animation:slide {6+i*2}s ease-in-out -{i}s infinite alternate"/>'
                   for i, (y, c) in enumerate(((120, "#ff9ad8"), (146, "#ffe08a"), (172, "#8ff0d6"), (198, "#9bb8ff"))))
         + "".join(f'<g style="animation:float {7+i*1.3}s linear -{i*1.7}s infinite">' + use("bu", x, 330, r) + "</g>" for i, (x, r) in enumerate(((40, 1.8), (230, 1.4), (150, 2.3), (90, .9), (200, 1), (270, .8))))
         + '</g>' + dolphin_jump(.3, 0) + dolphin_jump(1.1, 0)
         + '<g style="animation:calm 4.2s ease-out forwards">' + use("bu", 270, 24, 1.6) + use("bu", 244, 52, .8) + use("bu", 286, 74, .6) + '</g>')
BUBLEFT = ""

# ── Bandeau : arc-en-ciel au-dessus d'une mer nacrée, grand coquillage à perle lumineuse au centre, dauphins, récif de corail, bulles
BANNER = ('<rect width="800" height="240" fill="url(#sea)"/><rect width="800" height="150" fill="url(#wat)" opacity=".85"/>'
          + "".join(f'<path d="M180 150A220 220 0 0 1 620 150" fill="none" stroke="{c}" stroke-width="12" transform="translate(0 {i*-12 + 8})" opacity=".55"/>' for i, c in enumerate(("#ff7ab8", "#ffc46b", "#fff08a", "#8ff0d6", "#8fb8ff")))
          + '<circle cx="400" cy="150" r="130" fill="url(#halo)"/>'
          + '<path d="M0 150Q100 138 200 150T400 150T600 150T800 150V240H0Z" fill="#3b3aa8" opacity=".6"/>'
          + f'<g {A("bob", 4)}>' + use("pl4", 400, 112, 5.5) + "</g>"
          + f'<g {A("bob", 4.5)}>' + use("dol", 130, 112, 2, -20) + "</g>" + f'<g {A("bob", 5, delay=1)}><g transform="translate(800 0) scale(-1 1)">' + use("dol", 130, 100, 1.7, -20) + "</g></g>"
          + '<path d="M0 240V196Q14 186 20 160Q28 190 40 176Q44 200 60 204V240Z" fill="url(#cor)" stroke="#8a2a66" stroke-width="3.4" stroke-linejoin="round"/>'
          + '<path d="M800 240V190Q786 182 780 156Q772 186 760 172Q754 196 738 200V240Z" fill="url(#cor)" stroke="#8a2a66" stroke-width="3.4" stroke-linejoin="round"/>'
          + '<path d="M72 240V210Q80 196 90 214Q96 200 104 240Z" fill="url(#cb)" stroke="#1f6a60" stroke-width="3" stroke-linejoin="round"/>'
          + "".join(bubble(x, y, r, 5 + i, i * .6) for i, (x, y, r) in enumerate(((250, 60, 14), (330, 34, 8), (480, 44, 10), (560, 80, 16), (300, 100, 6), (660, 40, 9), (170, 40, 7))))
          + "".join(star(x, y, s, "#fff", i * .5, 3) for i, (x, y, s) in enumerate(((220, 120, 3), (590, 128, 3), (100, 60, 2.4), (700, 100, 2.4)))))

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    f'.av.fr-si-couronne::before{{inset:-20%;border-radius:0;border:0;background:{sv(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;{FRAME_CSS}}}.fr-si-couronne::after{{content:none}}',
    '.pfr.pf-si-lagon{background:none;box-shadow:inset 0 0 26px #ff9ad822}'
    f'.pfr.pf-si-lagon::before{{background:{sv(TOPSHELL, "-62 -44 124 66")} 50% 2px/200px 107px no-repeat;filter:drop-shadow(0 0 6px #ff9ad877) drop-shadow(0 3px 3px #2a1a5faa)}}'
    f'.pfr.pf-si-lagon::after{{border:15px solid transparent;border-image:{BORDER} 30/15px round;'
    f'background:{sv(BOTTOM, "-6 8 100 84")} bottom -6px right -6px/112px 94px no-repeat;filter:drop-shadow(0 0 4px #ff9ad866)}}',
    f'.pfx-si-dauphins::before{{background:{sv(SCENE, "0 0 300 300", "preserveAspectRatio=\'xMidYMax slice\'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-si-dauphins::after{{display:none}}',
    f'.banner.bn-si-recif{{background:{sv(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    f'.nf-si-perle{{color:#fff0fa;text-shadow:0 0 3px {PINK},0 0 10px {VIO},0 0 20px #5fe3e0aa;animation:si-shine 6s ease-in-out infinite}}'
    '@keyframes si-shine{0%,100%{filter:none}50%{filter:brightness(1.2)}}@media (prefers-reduced-motion:reduce){.nf-si-perle{animation:none}}',
]
CURSOR = ('<defs><linearGradient id="d" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#a9ecff"/><stop offset=".5" stop-color="#dccbff"/><stop offset="1" stop-color="#ffc2e6"/></linearGradient></defs>'
          '<g transform="translate(7 20) scale(.33) rotate(-35)"><path d="M2 30C-4 26-9 24-15 25C-12 29-8 32-3 32Z" fill="url(#d)" stroke="#3d2a73" stroke-width="3" stroke-linejoin="round"/>'
          '<path d="M0 30C6 12 24 3 42 6C46 6.5 50 8 54 9C51 12 47 12.5 44 13C38 26 20 34 0 30Z" fill="url(#d)" stroke="#3d2a73" stroke-width="3.4" stroke-linejoin="round"/>'
          '<path d="M9 18Q20 8 36 9" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/><circle cx="42" cy="9.4" r="2" fill="#3d2a73"/></g>')


def dot(col, ring=False):
    if ring:
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8ff0ff"/>'
                '<stop offset=".5" stop-color="#ffa6dc"/><stop offset="1" stop-color="#c3a2ff"/></linearGradient></defs><circle cx="10" cy="10" r="8" fill="#fff" fill-opacity=".2" stroke="url(#g)" stroke-width="2.2"/>'
                '<path d="M5 9A5 5 0 0 1 9 5" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/></svg>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><circle cx="10" cy="10" r="7" fill="{col}" stroke="#3d2a73" stroke-width="2"/>'
            '<circle cx="7.6" cy="7.4" r="2" fill="#fff" opacity=".9"/></svg>')


PACK = {
    "css": "\n".join(CSS),
    "curs": {"si-dauphin": [CURSOR, 4, 4]},
    "trails": {"si-bulles": {"sprites": [dot("", True), dot("#ffd3ee"), dot("", True), dot("#bff3f1")], "size": [6, 12], "vx": [-.15, .15], "vy": [-.35, -.1], "life": [600, 1000]}},
    "labels": {"frame": [["si-couronne", "Couronne de perles"]], "pframe": [["si-lagon", "Lagon scintillant"]],
               "effect": [["si-dauphins", "Dauphins sauteurs"]], "banner": [["si-recif", "Récif nacré"]],
               "name": [["si-perle", "Perle irisée"]], "cur": [["si-dauphin", "Dauphin nacré"]], "trail": [["si-bulles", "Bulles irisées"]]},
    "packs": {"mermaid-melodies": ["Mélodie des sirènes", "Perles arc-en-ciel, dauphins nacrés, bulles irisées et nageoire de sirène."]},
    "hero": {"sirenes": ["bn-si-recif", "Nouveau"]},
    "en": {"Couronne de perles": "Pearl crown", "Lagon scintillant": "Sparkling lagoon", "Dauphins sauteurs": "Leaping dolphins", "Récif nacré": "Pearly reef",
           "Perle irisée": "Iridescent pearl", "Dauphin nacré": "Pearly dolphin", "Bulles irisées": "Iridescent bubbles", "Nouveau": "New",
           "Perles arc-en-ciel, dauphins nacrés, bulles irisées et nageoire de sirène.": "Rainbow pearls, pearly dolphins, iridescent bubbles and a mermaid tail."},
}

if __name__ == "__main__":
    write(PACK, "mermaid-melodies")
