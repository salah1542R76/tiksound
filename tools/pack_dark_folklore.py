"""Pack « Folklore sombre » (collection Folklore) : forêt de nuit, phalène fantôme, feux follets, fleurs de lune, ramures. Écrit packs/dark-folklore.js.

Créations originales. Lancer : .venv/Scripts/python.exe tools/pack_dark_folklore.py
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, star, svg  # noqa: E402

TEAL, SIL, NIGHT = "#4df5d8", "#e6f0f7", "#0a1820"
GRADS = ('<radialGradient id="wg"><stop offset="0" stop-color="#eafffb" stop-opacity=".95"/><stop offset=".3" stop-color="#4df5d8" stop-opacity=".55"/>'
        '<stop offset="1" stop-color="#4df5d8" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="wl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f4fbff" stop-opacity=".85"/><stop offset="1" stop-color="#7f9cc4" stop-opacity=".6"/></linearGradient>'
        '<radialGradient id="mist" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#7fd9cf" stop-opacity=".4"/><stop offset="1" stop-color="#7fd9cf" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="moon" cx=".5" cy=".5" r=".5"><stop offset=".55" stop-color="#e9f4ff" stop-opacity=".5"/><stop offset="1" stop-color="#e9f4ff" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050d14"/><stop offset=".6" stop-color="#0e2a33"/><stop offset="1" stop-color="#1c4a4d"/></linearGradient>')
STYLE = ('<style>@keyframes mflap{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.5)}}'
        '@keyframes rise{from{transform:translateY(110px)}to{transform:none}}'
        '@keyframes calm{0%,62%{opacity:1}100%{opacity:.3}}'
        '@keyframes pop{from{transform:scale(0);opacity:0}60%{opacity:1}to{transform:scale(1);opacity:1}}'
        '@keyframes orbit{from{transform:rotate(0)}to{transform:rotate(720deg)}}'
        '@keyframes cross{0%{transform:translateX(-70px)}100%{transform:translateX(380px)}}'
        '@keyframes mbob{0%{transform:translateY(0)}100%{transform:translateY(-70px)}}'
        '@keyframes lightson{from{opacity:0}to{opacity:1}}'
        '@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}'
        '@keyframes slide{from{transform:translateX(-60px)}to{transform:translateX(60px)}}'
        '</style>')


import re  # noqa: E402


def sv(inner, vb, extra=""):
    """svg() avec seulement les dégradés dont l'élément se sert (fichier plus léger)."""
    ids = set(re.findall(r"url\(#(\w+)\)", inner))
    g = "".join(m.group(0) for m in re.finditer(r'<(radial|linear)Gradient id="(\w+)".*?</Gradient>', GRADS, flags=re.S) if m.group(2) in ids)
    return svg(f"<defs>{g}</defs>" + STYLE + inner, vb, extra)


DEFS = "<defs>" + GRADS + "</defs>" + STYLE


def pol(a, r, cx=50, cy=50):
    t = math.radians(a)
    return cx + r * math.sin(t), cy - r * math.cos(t)


def wisp(x, y, r=3.2, d=0, dur=3.2):
    """Feu follet : halo turquoise, flamme en goutte au cœur blanc, petite queue de lueurs."""
    return (f'<g transform="translate({x:.1f} {y:.1f})"><g {A("bob", dur, delay=d)}><circle r="{r * 3:.1f}" fill="url(#wg)" {A("glow", dur * .7, delay=d)}/>'
            f'<path d="M0 {-r * 1.9:.1f}C{r * .7:.1f} {-r * .7:.1f} {r * 1.05:.1f} {r * .3:.1f} 0 {r:.1f}C{-r * 1.05:.1f} {r * .3:.1f} {-r * .7:.1f} {-r * .7:.1f} 0 {-r * 1.9:.1f}Z" fill="#7ff7e4" stroke="#d9fffa" stroke-width="{r * .18:.2f}"/>'
            f'<ellipse cy="{r * .1:.1f}" rx="{r * .38:.1f}" ry="{r * .6:.1f}" fill="#fff"/>'
            f'<circle cx="{r * .5:.1f}" cy="{r * 2.2:.1f}" r="{r * .22:.1f}" fill="#9ffbee" opacity=".7"/><circle cx="{-r * .3:.1f}" cy="{r * 3:.1f}" r="{r * .15:.1f}" fill="#9ffbee" opacity=".5"/></g></g>')


WING = ('<path d="M2 -3C10 -26 38 -30 47 -12C45 2 22 7 2 2Z" fill="url(#wl)" stroke="#eef8ff" stroke-width="1" stroke-linejoin="round"/>'
        '<path d="M2 3C18 6 35 14 31 33C21 37 6 23 2 7Z" fill="url(#wl)" stroke="#eef8ff" stroke-width="1" stroke-linejoin="round"/>'
        '<path d="M2 -3C10 -26 38 -30 47 -12C45 2 22 7 2 2ZM2 3C18 6 35 14 31 33C21 37 6 23 2 7Z" fill="none" stroke="#fff" stroke-width="2.2" stroke-dasharray=".1 3.2" stroke-linecap="round" opacity=".9"/>'
        '<path d="M8 -2C15 -18 33 -21 40 -11C37 -3 22 1 8 0Z" fill="none" stroke="#cfe6f5" stroke-width=".6"/>'
        '<path d="M3 0L40 -12M3 1L43 -3M4 2L36 3M4 5L24 26M5 6L30 16" stroke="#dcecf8" stroke-width=".5" fill="none" opacity=".8"/>'
        '<circle cx="31" cy="-9" r="5" fill="#0e3a40" stroke="#eef8ff" stroke-width=".8"/><circle cx="31" cy="-9" r="2.3" fill="#4df5d8"/><circle cx="30" cy="-10" r=".9" fill="#fff"/>'
        '<circle cx="21" cy="22" r="3" fill="#0e3a40" stroke="#eef8ff" stroke-width=".6"/><circle cx="21" cy="22" r="1.2" fill="#4df5d8"/>')


def moth(x, y, s=1, rot=0, dur=1.7, d=0):
    """Phalène fantôme : ailes de dentelle argentée (bord perlé, nervures, yeux turquoise), antennes plumeuses."""
    right = f'<g {A("mflap", dur, "0px 0px", d)}>{WING}</g>'
    body = ('<path d="M-1 -7C-3 -14-9 -17-13 -15M1 -7C3 -14 9 -17 13 -15M-4 -12l-3 1M-7 -15l-3 0M4 -12l3 1M7 -15l3 0" stroke="#dbeaf5" stroke-width=".7" fill="none"/>'
            '<ellipse cy="5" rx="2.7" ry="10" fill="#d6e6f2" stroke="#8fb0c4" stroke-width=".6"/><circle cy="-6" r="2.4" fill="#eef7ff" stroke="#8fb0c4" stroke-width=".5"/>'
            '<circle cx="-1" cy="-6.5" r=".6" fill="#4df5d8"/><circle cx="1" cy="-6.5" r=".6" fill="#4df5d8"/>')
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({s})">{right}<g transform="scale(-1 1)">{right}</g>{body}</g>'


def antler(x, y, s=1, flip=False, rot=0):
    """Bois de cerf sombre à reflet turquoise, pointes qui luisent."""
    paths = "M0 0C-1 -10-8 -20-6 -34M-1.5 -9C-8 -10-12 -15-13 -21M-5 -20C0 -23 3 -28 3 -34M-6.5 -30C-11 -32-12 -38-10 -42M-6 -34C-5 -40-3 -44-3 -47"
    tips = "".join(f'<circle cx="{a}" cy="{b}" r="1.4" fill="#aafcee" {A("glow", 2 + i * .5, delay=i * .4)}/>' for i, (a, b) in enumerate(((-13, -21), (3, -34), (-10, -42), (-3, -47))))
    g = (f'<path d="{paths}" fill="none" stroke="#120b1b" stroke-width="5.2" stroke-linecap="round"/>'
         f'<path d="{paths}" fill="none" stroke="#7ff7e4" stroke-width="1" stroke-linecap="round" opacity=".85" transform="translate(-1.1 -.4)"/>' + tips)
    return f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({-s if flip else s} {s})">{g}</g>'


def moonflower(x, y, s=1, d=0, rot=0):
    petals = "".join(f'<ellipse cy="-5" rx="2.9" ry="5.3" transform="rotate({a})" fill="#f2eeff" stroke="#b3a9e4" stroke-width=".6"/>' for a in range(0, 360, 72))
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({s})"><circle r="10" fill="url(#wg)" opacity=".5" {A("glow", 3, delay=d)}/>{petals}'
            '<circle r="2.2" fill="#ffe9a8"/><circle r=".9" fill="#fff"/></g>')


def leaf(x, y, a, s=1):
    return (f'<path transform="translate({x:.1f} {y:.1f}) rotate({a}) scale({s})" d="M0 0C4 -6 10 -6 14 -1C9 4 3 4 0 0ZM1 0L12 -1" fill="#0f3d44" stroke="#4df5d8" stroke-width=".7" stroke-linejoin="round"/>')


def vine(a0, a1, r=54, n=9, cx=50, cy=50, leaves=True, flowers=()):
    pts = [pol(a0 + (a1 - a0) * i / n, r + (3 if i % 2 else -2), cx, cy) for i in range(n + 1)]
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}" + "".join(f"L{x:.1f} {y:.1f}" for x, y in pts[1:])
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}" + "".join(f"Q{pts[i][0]:.1f} {pts[i][1]:.1f} {(pts[i][0] + pts[i + 1][0]) / 2:.1f} {(pts[i][1] + pts[i + 1][1]) / 2:.1f}" for i in range(1, n)) + f"T{pts[-1][0]:.1f} {pts[-1][1]:.1f}"
    out = f'<path d="{d}" fill="none" stroke="#0d2f36" stroke-width="3.2" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#4df5d8" stroke-width=".8" stroke-linecap="round" opacity=".75"/>'
    if leaves:
        for i in range(1, n):
            x, y = pts[i]
            ang = math.degrees(math.atan2(y - cy, x - cx)) + (0 if i % 2 else 180)
            out += leaf(x, y, ang + (-20 if i % 2 else 20), .75)
    for i, s in flowers:
        out += moonflower(*pts[i], s=s, d=i * .5, rot=i * 25)
    return out


# ── Décoration d'avatar : ramures sombres en haut, liane de fleurs de lune à gauche, phalène en bas à droite, feux follets
FRAME = (vine(-125, -35, 55, 8, flowers=((2, .55), (5, .7), (7, .5)))
         + f'<path d="M-4 70Q-2 82 8 92" fill="none" stroke="#0d2f36" stroke-width="2.6" stroke-linecap="round"/>' + leaf(-3, 74, 150, .7) + leaf(2, 84, 20, .7)
         + antler(*pol(-34, 51), .5, False, -34) + antler(*pol(34, 51), .5, True, 34)
         + moth(92, 95, .55, 18) + wisp(-8, 26, 2.8) + wisp(110, 22, 2.4, 1.1) + wisp(18, 112, 2.2, .6) + wisp(70, 114, 1.9, 1.7)
         + star(112, 52, 2, "#c9fff6", .3, 3) + star(-12, 50, 2, "#c9fff6", 1.3, 3))

# ── Cadre de profil : liane et fleurs de lune en haut à gauche, phalène et ramure en haut à droite, bas léger
TL = ('<path d="M-4 18C14 26 28 12 44 20S74 12 92 22" fill="none" stroke="#0d2f36" stroke-width="3.4" stroke-linecap="round"/>'
      '<path d="M-4 18C14 26 28 12 44 20S74 12 92 22" fill="none" stroke="#4df5d8" stroke-width=".8" opacity=".75"/>'
      '<path d="M6 22C4 40 12 52 8 70" fill="none" stroke="#0d2f36" stroke-width="2.8" stroke-linecap="round"/><path d="M6 22C4 40 12 52 8 70" fill="none" stroke="#4df5d8" stroke-width=".7" opacity=".7"/>'
      + leaf(16, 22, -30, .9) + leaf(34, 14, -60, .8) + leaf(56, 16, -35, .8) + leaf(78, 18, -50, .8) + leaf(6, 44, 200, .8) + leaf(9, 58, 30, .7)
      + moonflower(20, 22, 1.05) + moonflower(46, 19, .8, 1, 20) + moonflower(10, 50, .7, 2) + moonflower(74, 20, .65, 1.5, 40)
      + wisp(98, 38, 3, .5) + wisp(26, 56, 2.2, 1.4) + wisp(60, 40, 1.8, 2.2))
TR = (antler(86, 2, .8, True) + antler(54, -2, .55, True) + moth(48, 40, .75, 12, 1.9, .3) + wisp(98, 62, 2.6, .7) + wisp(14, 20, 2, 1.8)
      + '<path d="M104 4C100 22 108 34 100 52" fill="none" stroke="#0d2f36" stroke-width="2.6" stroke-linecap="round"/>' + leaf(104, 18, 160, .7) + moonflower(102, 40, .6, .4))

# ── Effet de profil : brume qui se lève, feux follets un à un puis en orbite, phalène qui traverse, puis lueurs discrètes
def tree(x, h, lean, d):
    trunk = f'<path d="M{x - 7} 304Q{x - 3 + lean * .3:.0f} {304 - h * .5:.0f} {x + lean - 3} {304 - h}L{x + lean + 3} {304 - h}Q{x + 4 + lean * .3:.0f} {304 - h * .5:.0f} {x + 7} 304Z" fill="#06121a" stroke="#4df5d8" stroke-width=".8" stroke-opacity=".5"/>'
    br = "".join(f'<path d="M{x + lean * k:.0f} {304 - h * k:.0f}q{sd * 14} -10 {sd * 24} -26" fill="none" stroke="#06121a" stroke-width="{3.6 - k * 2:.1f}" stroke-linecap="round"/>'
                 for k, sd in ((.45, 1), (.62, -1), (.8, 1)))
    hang = "".join(f'<path d="M{x + lean * k + sd * 10:.0f} {304 - h * k - 14:.0f}q{sd * 3} 20 0 38" fill="none" stroke="#12404a" stroke-width="1.4" opacity=".8"/>' for k, sd in ((.45, 1), (.62, -1)))
    return f'<g style="transform-origin:{x}px 304px;animation:grow 1.4s cubic-bezier(.2,.9,.3,1) {d}s both">{trunk}{br}{hang}</g>'


ORBIT = [(150 + 92 * math.cos(math.radians(a)), 140 + 82 * math.sin(math.radians(a)), r) for a, r in ((-90, 7), (-18, 6), (54, 7.4), (126, 5.6), (198, 6.6))]
SCENE = (f'<g style="animation:calm 6.4s ease-out forwards">'
         '<rect width="300" height="300" fill="url(#wg)" opacity=".18" style="animation:lightson 1.6s ease-out both"/>'
         + "".join(f'<g style="animation:rise {1.6 + i * .4}s cubic-bezier(.2,.8,.2,1) {i * .15}s both"><g {A("slide", 7 + i * 2, delay=i * 2, extra="infinite alternate")}>'
                   f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#mist)"/></g></g>'
                   for i, (cx, cy, rx, ry) in enumerate(((150, 280, 190, 48), (90, 236, 150, 34), (230, 200, 130, 28))))
         + tree(12, 210, 10, .2) + tree(284, 250, -12, .4) + tree(250, 150, -6, .7)
         + "".join(moonflower(x, y, s, i) for i, (x, y, s) in enumerate(((60, 292, .9), (96, 296, .7), (204, 294, .8), (170, 298, .6))))
         + '<g style="transform-origin:150px 150px;animation:orbit 3.6s cubic-bezier(.3,.6,.3,1) .8s both">'
         + "".join(f'<g style="transform-box:fill-box;transform-origin:center;animation:pop .5s ease-out {.8 + i * .45}s both">{wisp(x, y, r, i * .7)}</g>' for i, (x, y, r) in enumerate(ORBIT))
         + '</g></g>'
         + '<g style="animation:cross 2.6s linear 2.3s both"><g style="animation:mbob 2.6s ease-in-out 2.3s both alternate">'
         + moth(0, 240, 1.15, 25, .45) + '</g></g>'
         )

# ── Bandeau : lune brumeuse, phalène devant la lune, arbres à lianes, feux follets, brume qui glisse
def banner_tree(x, h, lean, flip=1):
    t = f'<path d="M{x - 12} 244Q{x - 5 + lean * .3:.0f} {244 - h * .5:.0f} {x + lean - 5} {244 - h}L{x + lean + 5} {244 - h}Q{x + 6 + lean * .3:.0f} {244 - h * .5:.0f} {x + 12} 244Z" fill="#050f16"/>'
    for k, sd in ((.35, 1), (.5, -1), (.65, 1), (.8, -1), (.92, 1)):
        bx, by = x + lean * k, 244 - h * k
        t += f'<path d="M{bx:.0f} {by:.0f}q{sd * 24 * flip} -8 {sd * 46 * flip} -34" fill="none" stroke="#050f16" stroke-width="{6 - k * 3.4:.1f}" stroke-linecap="round"/>'
        t += f'<path d="M{bx + sd * 30 * flip:.0f} {by - 14:.0f}q{sd * 2} 30 -2 56" fill="none" stroke="#14444c" stroke-width="1.6" opacity=".85"/>'
        t += leaf(bx + sd * 30 * flip, by - 14, 90, .8)
    return t


BANNER = ('<rect width="800" height="240" fill="url(#sk)"/>'
          + f'<g {A("glow", 6)}><circle cx="400" cy="92" r="104" fill="url(#moon)"/></g><circle cx="400" cy="92" r="46" fill="#eaf4ff"/><circle cx="400" cy="92" r="46" fill="none" stroke="#bcd8ee" stroke-width="2"/>'
          '<circle cx="384" cy="82" r="9" fill="#c9deef"/><circle cx="414" cy="106" r="6" fill="#c9deef"/><circle cx="410" cy="76" r="4" fill="#d4e6f4"/>'
          + "".join(star(x, y, s, "#d9fff8", i * .5, 3) for i, (x, y, s) in enumerate(((70, 30, 2.4), (160, 60, 1.8), (250, 22, 2), (560, 28, 2.2), (660, 56, 1.8), (740, 24, 2.4), (330, 150, 1.6), (480, 150, 1.6))))
          + banner_tree(60, 200, 10) + banner_tree(160, 150, 14, .8) + banner_tree(742, 210, -12, -1) + banner_tree(640, 160, -10, -.8)
          + '<path d="M0 232Q120 218 230 232T440 230T640 232T800 226V240H0Z" fill="#06151c"/>'
          + "".join(f'<g {A("slide", 11 + i * 3, delay=i * 3, extra="infinite alternate")}><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#mist)"/></g>'
                    for i, (cx, cy, rx, ry) in enumerate(((220, 222, 200, 26), (560, 218, 220, 30), (400, 232, 260, 20))))
          + "".join(moonflower(x, y, s, i) for i, (x, y, s) in enumerate(((290, 232, .8), (330, 238, .6), (470, 236, .7), (520, 232, .85), (130, 236, .7), (690, 236, .7))))
          + '<g style="animation:cross 12s linear infinite">' + moth(-10, 100, 1.1, 8, .5) + '</g>'
          + moth(410, 100, .9, 0, .9, .2)
          + wisp(290, 150, 6.5, 0) + wisp(520, 126, 6, 1.3) + wisp(340, 192, 5, .6) + wisp(472, 188, 5.4, 2.1) + wisp(110, 120, 4, 1.7) + wisp(700, 150, 4, .9))

EXTRA = [("TL", "-6 -4 106 76", 450, 325), ("TR", "6 -6 104 74", 450, 320)]
SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    f'.av.fr-fo-ramure::before{{inset:-20%;border-radius:0;border:0;background:{sv(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
    '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px #4df5d866) drop-shadow(0 2px 3px #000a)}.fr-fo-ramure::after{content:none}',
    '.pfr.pf-fo-sousbois{box-shadow:inset 0 0 0 2px #4df5d8aa,inset 0 0 20px #4df5d833;background:none}'
    f'.pfr.pf-fo-sousbois::before{{background:{sv(TL, "-6 -4 106 76")} top left/150px 108px no-repeat}}'
    f'.pfr.pf-fo-sousbois::after{{background:{sv(TR, "6 -6 104 74")} top right/120px 85px no-repeat}}',
    f'.pfx-fo-brume::before{{background:{sv(SCENE, "0 0 300 300", "preserveAspectRatio=\'xMidYMax slice\'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-fo-brume::after{{display:none}}',
    f'.banner.bn-fo-clairiere{{background:{sv(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    '.nf-fo-feu{color:#d6fff8;text-shadow:0 0 3px #4df5d8,0 0 10px #4df5d8,0 0 22px #4df5d888;animation:fo-flick 5s linear infinite}'
    '@keyframes fo-flick{0%,60%,100%{opacity:1}64%{opacity:.7}68%{opacity:1}}@media (prefers-reduced-motion:reduce){.nf-fo-feu{animation:none}}',
]
CURSOR = ('<defs><radialGradient id="g"><stop offset="0" stop-color="#eafffb"/><stop offset=".4" stop-color="#4df5d8" stop-opacity=".6"/><stop offset="1" stop-color="#4df5d8" stop-opacity="0"/></radialGradient></defs>'
          '<circle cx="15" cy="15" r="13" fill="url(#g)"/><g transform="rotate(-40 14 14)"><path d="M14 2C19 8 22 14 14 22C6 14 9 8 14 2Z" fill="#4df5d8" stroke="#e8fffb" stroke-width="1.4" stroke-linejoin="round"/>'
          '<path d="M14 9C16 12 16.5 15 14 18C11.5 15 12 12 14 9Z" fill="#fff"/></g>')


def dot(col):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><defs><radialGradient id="g"><stop offset="0" stop-color="#fff"/>'
            f'<stop offset=".35" stop-color="{col}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs><circle cx="10" cy="10" r="10" fill="url(#g)"/></svg>')


PETAL = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><path d="M10 2C16 7 16 14 10 18C4 14 4 7 10 2Z" fill="#f2eeff" stroke="#b3a9e4" stroke-width="1"/><path d="M10 6V15" stroke="#b3a9e4" stroke-width=".8"/></svg>')
PACK = {
    "css": "\n".join(CSS),
    "curs": {"fo-follet": [CURSOR, 6, 5]},
    "trails": {"fo-lueurs": {"sprites": [dot("#4df5d8"), dot("#c9fff6"), PETAL], "size": [5, 10], "vx": [-.2, .2], "vy": [-.25, .05], "life": [500, 900]}},
    "labels": {"frame": [["fo-ramure", "Ramures et phalène"]], "pframe": [["fo-sousbois", "Sous-bois hanté"]],
               "effect": [["fo-brume", "Brume des feux follets"]], "banner": [["fo-clairiere", "Clairière sous la lune"]],
               "name": [["fo-feu", "Feu follet"]], "cur": [["fo-follet", "Feu follet"]], "trail": [["fo-lueurs", "Lueurs de la forêt"]]},
    "packs": {"dark-folklore": ["Folklore sombre", "Forêt de nuit, phalène fantôme, feux follets et fleurs de lune."]},
    "hero": {"folklore": ["bn-fo-clairiere", "Nouveau"]},
    "en": {"Ramures et phalène": "Antlers and moth", "Sous-bois hanté": "Haunted woods", "Brume des feux follets": "Mist of the wisps",
           "Clairière sous la lune": "Clearing under the moon", "Feu follet": "Will-o'-the-wisp", "Lueurs de la forêt": "Forest glimmers", "Nouveau": "New",
           "Forêt de nuit, phalène fantôme, feux follets et fleurs de lune.": "Night forest, ghost moth, will-o'-the-wisps and moonflowers."},
}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "dark-folklore.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Généré par tools/pack_dark_folklore.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(PACK, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
