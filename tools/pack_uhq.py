"""Pack « UHQ Setup » (collection UHQ) : clavier mécanique RGB, micro de studio sur bras articulé, casque, ondes. Écrit packs/uhq.js.

Créations originales. Lancer : .venv/Scripts/python.exe tools/pack_uhq.py
"""
import itertools
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, star, svg  # noqa: E402

_N = itertools.count(1)


def uid(p="u"):
    return f"{p}{next(_N)}"


CY, MG, VI, YL = "#3ef2ff", "#ff2fd0", "#8a5cff", "#ffe94a"
DARK, DARK2, STEEL, EDGE = "#14172a", "#232842", "#8a93b5", "#2d3354"
HUES = ["#ff3b3b", "#ffb02e", "#f4ff3a", "#38ff7a", "#2ee6ff", "#4d6bff", "#c13bff"]
KF = ("<style>@keyframes rbs{from{transform:translateX(0)}to{transform:translateX(calc(var(--p)*-1))}}"
      "@keyframes eq{0%,100%{transform:scaleY(.25)}50%{transform:scaleY(1)}}"
      "@keyframes thump{0%,100%{transform:scale(1)}50%{transform:scale(1.07)}}"
      "@keyframes ringp{0%{transform:scale(.3);opacity:.9}100%{transform:scale(1.6);opacity:0}}"
      "@keyframes sway3{0%{transform:rotate(-2deg)}100%{transform:rotate(2deg)}}</style>")


def rainbow(x0, y0, w, h, clip, period=None, dur=3.2, extra=""):
    """Reflets arc-en-ciel qui défilent, vus seulement à travers un détourage (clipPath) : translation seule."""
    p = period or max(w, 60)
    g = uid("g")
    stops = "".join(f'<stop offset="{i / 7:.3f}" stop-color="{c}"/>' for i, c in enumerate(HUES + [HUES[0]]))
    return (f'<defs><linearGradient id="{g}" gradientUnits="userSpaceOnUse" x1="{x0}" x2="{x0 + p}" spreadMethod="repeat">{stops}</linearGradient></defs>'
            f'<g clip-path="url(#{clip})" {extra}><g style="--p:{p}px;animation:rbs {dur}s linear infinite"><rect x="{x0}" y="{y0}" width="{w + p}" height="{h}" fill="url(#{g})"/></g></g>')


def keys_d(x, y, cols, rows, kw, kh, gap, inflate=0, space=True):
    """Rangées de touches : un seul tracé. La dernière rangée porte une grande barre d'espace au milieu."""
    d = ""
    i = inflate
    for r in range(rows):
        last = space and r == rows - 1
        c = 0
        while c < cols:
            span = 1
            if last and c == cols // 2 - 3:
                span = 6
            kx, ky = x + c * (kw + gap), y + r * (kh + gap)
            ww = span * kw + (span - 1) * gap
            if not (last and cols // 2 - 3 < c < cols // 2 + 3):
                d += f"M{kx - i:.1f} {ky - i:.1f}h{ww + 2 * i:.1f}v{kh + 2 * i:.1f}h{-(ww + 2 * i):.1f}z"
            c += span
    return d


def keyboard(x, y, cols, rows, kw, kh, gap, dur=3.2, glow=True):
    """Clavier mécanique : boîtier, halos RGB défilants autour des touches, capuchons avec reflet."""
    w, h = cols * (kw + gap) - gap, rows * (kh + gap) - gap
    c = uid("kc")
    pad = gap * 2 + 1
    s = (f'<rect x="{x - pad - 1}" y="{y - pad - 1}" width="{w + 2 * pad + 2}" height="{h + 2 * pad + 2}" rx="{kh * .5 + 1}" fill="{DARK}" stroke="{EDGE}" stroke-width=".9"/>'
         f'<defs><clipPath id="{c}"><path d="{keys_d(x, y, cols, rows, kw, kh, gap, gap * .9)}"/></clipPath></defs>')
    s += rainbow(x - 2, y - 2, w + 4, h + 4, c, period=w * .8, dur=dur)
    d = keys_d(x, y, cols, rows, kw, kh, gap)
    s += f'<path d="{d}" fill="{DARK2}" stroke="{DARK2}" stroke-width="{kw * .22:.2f}" stroke-linejoin="round"/>'
    # reflet du dessus des touches
    top = keys_d(x + kw * .1, y + kh * .08, cols, rows, kw * .8, kh * .35, gap + kw * .2 + (0))
    s += f'<path d="{top}" fill="#fff" opacity=".13"/>'
    return s, (w, h)


def mic(cx, cy, s=1, rb=True):
    """Micro de studio à condensateur vu de face : capsule à grille, support antichoc, filtre anti-pop derrière."""
    k = uid("mc")
    pop = (f'<circle cx="-7" cy="-4" r="21" fill="#0b0e1a" fill-opacity=".55" stroke="{STEEL}" stroke-width="1.6"/>'
           f'<circle cx="-7" cy="-4" r="19" fill="none" stroke="#fff" stroke-opacity=".18" stroke-width=".6" stroke-dasharray="1.6 1.6"/>'
           f'<path d="M-24 -9h34M-26 -4h38M-24 1h34" stroke="#fff" stroke-opacity=".1" stroke-width=".5"/>')
    body = (f'<rect x="-9.5" y="-16" width="19" height="31" rx="9.5" fill="{DARK2}" stroke="{STEEL}" stroke-width="1.2"/>'
            f'<clipPath id="{k}"><rect x="-8.5" y="-15" width="17" height="29" rx="8.5"/></clipPath>'
            f'<g clip-path="url(#{k})" stroke="#aab4d8" stroke-width=".5" opacity=".6">'
            + "".join(f'<path d="M-9 {y}h18"/>' for y in range(-13, 14, 3)) + "".join(f'<path d="M{x} -16v31"/>' for x in range(-7, 8, 3.5 if False else 4))
            + f'</g><path d="M-6 -11q0-3 3-4" stroke="#fff" stroke-width="1.4" stroke-linecap="round" fill="none" opacity=".7"/>'
            f'<path d="M-14 -3q-1 16 14 18q15-2 14-18" fill="none" stroke="{MG}" stroke-width="2.2" stroke-linecap="round"/>'
            f'<path d="M-14 -3q-1 16 14 18q15-2 14-18" fill="none" stroke="#ffb3ee" stroke-width=".7" stroke-linecap="round"/>'
            f'<rect x="-3" y="15" width="6" height="8" rx="1.5" fill="{DARK2}" stroke="{STEEL}" stroke-width="1"/><rect x="-5.5" y="22" width="11" height="3.4" rx="1.7" fill="{STEEL}"/>')
    return f'<g transform="translate({cx} {cy}) scale({s})">{pop}{body}</g>'


def arm(pts, w=3.4):
    """Bras articulé : segments rigides, ressort sur le premier, articulations à vis."""
    s = ""
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        s += (f'<path d="M{x1} {y1}L{x2} {y2}" stroke="#0e1120" stroke-width="{w + 1.6}" stroke-linecap="round"/>'
              f'<path d="M{x1} {y1}L{x2} {y2}" stroke="#4a5275" stroke-width="{w}" stroke-linecap="round"/>'
              f'<path d="M{x1} {y1 - w * .25:.1f}L{x2} {y2 - w * .25:.1f}" stroke="#9aa5cf" stroke-width=".7" stroke-linecap="round" opacity=".8"/>')
    x1, y1 = pts[0]
    x2, y2 = pts[1]
    s += f'<path d="M{x1} {y1}L{x2} {y2}" stroke="#0e1120" stroke-width="{w * .95:.1f}" stroke-dasharray=".9 1.5"/>'
    for (x, y) in pts[1:-1]:
        s += f'<circle cx="{x}" cy="{y}" r="{w * .85:.1f}" fill="{DARK2}" stroke="{STEEL}" stroke-width=".9"/><circle cx="{x}" cy="{y}" r="{w * .3:.1f}" fill="{CY}"/>'
    return s


def cup(x, y, w, h, flip=False, dur=3.2):
    """Écouteur de casque : coque sombre, anneau RGB défilant, coussin."""
    k = uid("cp")
    r = min(w, h) * .4
    cush = (f'<rect x="{x + (w - 3 if not flip else -2)}" y="{y + 3}" width="5" height="{h - 6}" rx="2.4" fill="#0b0d18" stroke="{EDGE}" stroke-width=".6"/>')
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r:.1f}" fill="{DARK}" stroke="#05060d" stroke-width=".8"/>'
            f'<defs><clipPath id="{k}"><rect x="{x + .6}" y="{y + .6}" width="{w - 1.2}" height="{h - 1.2}" rx="{r:.1f}"/></clipPath></defs>'
            + rainbow(x, y, w, h, k, period=max(w, h) * 1.2, dur=dur)
            + f'<rect x="{x + w * .2:.1f}" y="{y + h * .12:.1f}" width="{w * .6:.1f}" height="{h * .76:.1f}" rx="{r * .75:.1f}" fill="{DARK2}"/>'
            f'<path d="M{x + w * .3:.1f} {y + h * .26:.1f}h{w * .22:.1f}" stroke="#fff" stroke-width=".9" stroke-linecap="round" opacity=".45"/>' + cush)


def bars(x, y, n, bw, gap, hmax, cols, dur=1.1, delay0=0):
    """Égaliseur : barres qui montent et descendent (échelle verticale, ancrage en bas)."""
    out = ""
    for i in range(n):
        h = hmax * (.5 + .5 * ((i * 7) % 5) / 4)
        out += (f'<rect x="{x + i * (bw + gap):.1f}" y="{y - h:.1f}" width="{bw}" height="{h:.1f}" rx="{bw / 2}" fill="{cols[i % len(cols)]}" '
                f'style="transform-origin:{x + i * (bw + gap) + bw / 2:.1f}px {y}px;animation:eq {dur + (i % 4) * .22:.2f}s ease-in-out {-i * .17 - delay0:.2f}s infinite"/>')
    return out


def headphones_front(cx, cy, r, dur=3.2):
    """Casque de face : arceau fin, deux écouteurs."""
    k = uid("hb")
    band = (f'<path d="M{cx - r - 1.5} {cy}A{r + 1.5} {r + 1.5} 0 0 1 {cx + r + 1.5} {cy}L{cx + r - 3.5} {cy}A{r - 3.5} {r - 3.5} 0 0 0 {cx - r + 3.5} {cy}Z"')
    return (f'<defs><clipPath id="{k}">{band}/></clipPath></defs>{band} fill="{DARK}" stroke="#05060d" stroke-width=".7"/>'
            + rainbow(cx - r - 2, cy - r - 2, 2 * r + 4, r + 3, k, period=r * 1.6, dur=dur)
            + f'<path d="M{cx - r + 2.5} {cy - 3}A{r - 2.5} {r - 2.5} 0 0 1 {cx + r - 2.5} {cy - 3}" fill="none" stroke="{DARK}" stroke-width="2.6" opacity=".95"/>'
            + cup(cx - r - 9, cy - 3, 14, 30, dur=dur) + cup(cx + r - 5, cy - 3, 14, 30, flip=True, dur=dur))


# ── décoration d'avatar : casque autour de l'avatar, clavier en bas, micro à droite, égaliseur
KC = uid("kk")
HB = uid("hr")
FRAME = KF
FRAME += (f'<defs><clipPath id="{HB}"><path d="M-9.5 50A59.5 59.5 0 0 1 109.5 50L104 50A54 54 0 0 0 -4 50Z"/></clipPath></defs>'
          f'<path d="M-9.5 50A59.5 59.5 0 0 1 109.5 50L104 50A54 54 0 0 0 -4 50Z" fill="{DARK}" stroke="#05060d" stroke-width=".8"/>'
          + rainbow(-12, -12, 124, 62, HB, period=90, dur=3.6, extra="")
          + f'<path d="M-3 48A53 53 0 0 1 103 48" fill="none" stroke="{DARK}" stroke-width="2.4" opacity=".92"/>'
          f'<path d="M-6 50A56 56 0 0 1 106 50" fill="none" stroke="#fff" stroke-width=".6" opacity=".25"/>')
FRAME += cup(-19, 33, 16, 34) + cup(103, 33, 16, 34, flip=True)
kb, (kw_, kh_) = keyboard(18, 105, 12, 3, 4.6, 3.6, .9)
FRAME += kb
FRAME += (f'<g {A("bob", 3)}>' + mic(106, 92, .52) + f'<path d="M106 105v6" stroke="{STEEL}" stroke-width="2"/><rect x="99" y="110" width="14" height="3.6" rx="1.8" fill="{STEEL}"/></g>')
FRAME += bars(-17, 12, 4, 3, 1.6, 12, [CY, MG, VI, CY], dur=.9)
FRAME += star(104, 2, 3.4, "#fff", .5) + star(-12, 82, 2.8, CY, 1.2) + star(60, -14, 2.6, MG, .2)

# ── cadre de profil : bras de micro articulé en haut à gauche, casque suspendu en haut à droite, bande LED en haut
LEDG = uid("ld")
LED = (KF + f'<defs><clipPath id="{LEDG}"><rect x="0" y="0" width="120" height="4" rx="2"/></clipPath></defs>'
       + rainbow(0, 0, 120, 5, LEDG, period=120, dur=4))
PF_L = (KF + f'<rect x="0" y="4" width="10" height="22" rx="2" fill="{DARK2}" stroke="{STEEL}" stroke-width=".8"/><rect x="2" y="9" width="6" height="2" fill="{CY}" opacity=".8"/>'
        + arm([(8, 8), (46, 14), (86, 10)], 3.4)
        + f'<g style="transform-origin:86px 12px;animation:sway3 3.2s ease-in-out infinite alternate">{mic(86, 38, .95)}</g>'
        + "".join(f'<path d="M{104 + i * 3} {32 - i * 3}q{3 + i * 1} {7 + i * 1} 0 {14 + i * 2}" fill="none" stroke="{c}" stroke-width="1.4" stroke-linecap="round" '
                 f'style="animation:tw 1.6s ease-in-out {-i * .4}s infinite"/>' for i, c in enumerate((CY, MG, VI)))
        + star(26, 40, 3.4, "#fff", .5) + star(8, 60, 2.6, CY, 1.4))
PF_R = (KF + f'<path d="M40 0v8" stroke="{STEEL}" stroke-width="2"/><circle cx="40" cy="2" r="2.6" fill="{DARK2}" stroke="{STEEL}" stroke-width=".8"/>'
        + f'<g style="transform-origin:40px 6px;animation:sway3 3.6s ease-in-out infinite alternate">' + headphones_front(40, 36, 23, dur=3.6) + "</g>"
        + bars(0, 70, 5, 3.4, 1.8, 14, [CY, MG, VI, MG, CY], dur=.9) + star(72, 60, 3, "#fff", .3))

# ── effet de profil : le setup s'allume (clavier touche par touche, micro et ondes, égaliseur), puis calme
S_KF = ("<style>@keyframes calm{0%,50%{opacity:1}100%{opacity:.3}}@keyframes wash{from{opacity:0}to{opacity:1}}"
        "@keyframes lit{0%{opacity:0}40%{opacity:1}100%{opacity:.9}}"
        "@keyframes eqs{0%{transform:scaleY(0)}35%{transform:scaleY(1)}60%{transform:scaleY(.4)}80%{transform:scaleY(.9)}100%{transform:scaleY(.25)}}"
        "@keyframes wave{0%{transform:scale(.25);opacity:.95}100%{transform:scale(2.6);opacity:0}}"
        "@keyframes powr{from{transform:translateY(-70px);opacity:0}to{transform:none;opacity:1}}"
        "@keyframes swp{from{transform:translateX(-330px)}to{transform:translateX(330px)}}</style>")
S = KF + S_KF + f'<defs><radialGradient id="bg" cx=".5" cy="1" r="1"><stop offset="0" stop-color="{VI}" stop-opacity=".6"/><stop offset=".6" stop-color="#2a1260" stop-opacity=".25"/><stop offset="1" stop-color="#2a1260" stop-opacity="0"/></radialGradient></defs>'
S += '<g style="animation:calm 6s ease-out forwards">'
S += '<rect width="300" height="300" fill="url(#bg)" style="animation:wash 1s ease-out both"/>'
# égaliseur derrière
for i in range(22):
    h = 34 + ((i * 53) % 71)
    S += (f'<rect x="{12 + i * 13}" y="{205 - h}" width="8" height="{h}" rx="4" fill="{HUES[i % 7]}" opacity=".85" style="transform-origin:{16 + i * 13}px 205px;'
          f'animation:eqs 2.2s cubic-bezier(.3,1.4,.5,1) {2.0 + i * .06:.2f}s both"/>')
# clavier : boîtier puis chaque touche s'allume avec sa couleur
KX, KY, KCOLS, KROWS, KKW, KKH, KG = 24, 216, 14, 4, 16.3, 12, 2.4
S += f'<rect x="{KX - 8}" y="{KY - 8}" width="{KCOLS * (KKW + KG) - KG + 16}" height="{KROWS * (KKH + KG) - KG + 16}" rx="10" fill="{DARK}" stroke="{EDGE}" stroke-width="1.5" style="animation:wash .6s ease-out both"/>'
for r in range(KROWS):
    for c in range(KCOLS):
        if r == KROWS - 1 and KCOLS // 2 - 3 < c < KCOLS // 2 + 3:
            continue
        span = 6 if (r == KROWS - 1 and c == KCOLS // 2 - 3) else 1
        x, y = KX + c * (KKW + KG), KY + r * (KKH + KG)
        w = span * KKW + (span - 1) * KG
        S += (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{KKH}" rx="3" fill="{DARK2}" stroke="#05060d" stroke-width=".6"/>'
              f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{KKH}" rx="3" fill="{HUES[(c + r) % 7]}" opacity="0" style="animation:lit .35s ease-out {.3 + (c + r * 1.5) * .09:.2f}s both"/>'
              )
# micro : arrive du haut, anneau rose, ondes qui partent en pulsations
S += f'<g style="animation:powr .9s cubic-bezier(.2,1.2,.4,1) 1.5s both">' + mic(150, 96, 1.9) + "</g>"
for i, c in enumerate((CY, MG, YL, VI, CY)):
    S += (f'<circle cx="150" cy="96" r="40" fill="none" stroke="{c}" stroke-width="3" style="transform-origin:150px 96px;animation:wave 1.5s ease-out {2.3 + i * .5:.1f}s both"/>')
S += "</g>"

# ── bandeau : bureau de nuit (clavier RGB au centre, micro sur bras, casque sur support, enceintes qui vibrent)
BKF = KF
B = BKF + (f'<defs><linearGradient id="bgw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070914"/><stop offset=".7" stop-color="#1c1048"/><stop offset="1" stop-color="#3a1a78"/></linearGradient>'
           f'<linearGradient id="desk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a1d34"/><stop offset="1" stop-color="#090a14"/></linearGradient></defs>')
B += '<rect width="800" height="240" fill="url(#bgw)"/>'
B += f'<g opacity=".55">{bars(20, 176, 30, 14, 12, 120, [VI, MG, CY, VI], dur=1.6)}</g>'
for i, x in enumerate((70, 730)):
    ck = uid("ls")
    B += f'<defs><clipPath id="{ck}"><rect x="{x - 3}" y="0" width="6" height="176" rx="3"/></clipPath></defs>' + rainbow(x - 3, 0, 6, 176, ck, period=120, dur=3 + i)
B += '<rect y="172" width="800" height="68" fill="url(#desk)"/>'
dk = uid("de")
B += f'<defs><clipPath id="{dk}"><rect y="171" width="800" height="3"/></clipPath></defs>' + rainbow(0, 170, 800, 5, dk, period=260, dur=5)
kbb, _ = keyboard(268, 186, 17, 4, 12.4, 8.4, 2.0, dur=3.6)
B += kbb
B += arm([(606, 190), (572, 120), (500, 54), (452, 44)], 4.4)
B += f'<g style="transform-origin:452px 44px;animation:sway3 3.4s ease-in-out infinite alternate">{mic(452, 80, 1.5)}</g>'
for i, c in enumerate((CY, MG, VI)):
    B += (f'<circle cx="452" cy="80" r="34" fill="none" stroke="{c}" stroke-width="2.2" style="transform-origin:452px 80px;animation:ringp 2.8s ease-out {-i * .93:.2f}s infinite"/>')
# casque sur support à gauche
B += (f'<path d="M200 190v-30" stroke="{STEEL}" stroke-width="3"/><rect x="186" y="188" width="28" height="5" rx="2.5" fill="{STEEL}"/>'
      + headphones_front(200, 128, 28, dur=3.6))
# enceintes de studio (les haut-parleurs battent)
for x in (112, 688):
    B += (f'<rect x="{x - 30}" y="106" width="60" height="84" rx="7" fill="{DARK}" stroke="{EDGE}" stroke-width="1.2"/>'
          f'<g style="transform-origin:{x}px 136px;animation:thump .9s ease-in-out infinite"><circle cx="{x}" cy="136" r="14" fill="#0a0c18" stroke="{CY}" stroke-width="1.6"/><circle cx="{x}" cy="136" r="5" fill="{DARK2}" stroke="{STEEL}" stroke-width="1"/></g>'
          f'<g style="transform-origin:{x}px 168px;animation:thump .9s ease-in-out -.45s infinite"><circle cx="{x}" cy="168" r="9" fill="#0a0c18" stroke="{MG}" stroke-width="1.4"/><circle cx="{x}" cy="168" r="3" fill="{DARK2}"/></g>'
          f'<circle cx="{x}" cy="114" r="1.8" fill="{CY}"/>')
B += star(330, 30, 3, "#fff", .4) + star(560, 24, 2.6, CY, 1.1) + star(250, 70, 2.2, MG, .7)

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    f'.av.fr-uq-casque::before{{inset:-20%;border-radius:0;border:0;background:{svg(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
    f'-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 5px {VI}88) drop-shadow(0 2px 3px #0008)}}.av.fr-uq-casque::after{{content:none}}',
    f'.pfr.pf-uq-setup{{box-shadow:inset 0 0 0 2px {VI}aa,inset 0 -26px 28px -24px {MG}66;background:{svg(LED, "0 0 120 5")} top left/120px 5px repeat-x}}'
    f'.pfr.pf-uq-setup::before{{background:{svg(PF_L, "0 0 120 84")} top 6px left 4px/120px 84px no-repeat}}'
    f'.pfr.pf-uq-setup::after{{background:{svg(PF_R, "0 0 80 76")} top 8px right 6px/80px 76px no-repeat}}',
    f'.pfx-uq-allume::before{{background:{svg(S, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-uq-allume::after{{display:none}}',
    f'.banner.bn-uq-bureau{{background:{svg(B, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    f'.nf-uq-rgb{{color:#f2f6ff;text-shadow:-1px 0 {MG},1px 0 {CY},0 0 9px {VI}cc,0 0 20px {VI}77;animation:uq-glitch 6s linear infinite}}'
    '@keyframes uq-glitch{0%,93%,97%,100%{opacity:1}95%{opacity:.6}}@media (prefers-reduced-motion:reduce){.nf-uq-rgb{animation:none}}',
]
CUR = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 28"><g transform="rotate(45 14 14)">'
       f'<rect x="9.5" y="2" width="9" height="15" rx="4.5" fill="{DARK2}" stroke="#aab4d8" stroke-width="1"/>'
       '<path d="M10 6h8M10 9h8M10 12h8M12 3v13M14 3v13M16 3v13" stroke="#aab4d8" stroke-width=".5" opacity=".7"/>'
       f'<path d="M7 11q0 9 7 9t7-9" fill="none" stroke="{MG}" stroke-width="1.8" stroke-linecap="round"/>'
       f'<rect x="12.2" y="20" width="3.6" height="5" rx="1" fill="#8a93b5"/><rect x="10" y="24.6" width="8" height="2.2" rx="1.1" fill="#aab4d8"/>'
       f'<path d="M11 4.6q1-1.6 3-1.6" stroke="#fff" stroke-width="1" stroke-linecap="round" fill="none"/></g></svg>')


def spr(inner):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">{inner}</svg>'


def keycap(col):
    return spr(f'<rect x="2.5" y="3" width="19" height="19" rx="4.5" fill="#0a0c18" stroke="{col}" stroke-width="1.6"/>'
               f'<rect x="5" y="5" width="14" height="12" rx="3" fill="{DARK2}" stroke="{col}" stroke-opacity=".6" stroke-width=".8"/><rect x="7" y="6.4" width="10" height="2.2" rx="1.1" fill="#fff" opacity=".35"/>')


SP_EQ = spr("".join(f'<rect x="{3 + i * 4.4:.1f}" y="{20 - h}" width="3" height="{h}" rx="1.5" fill="{c}"/>' for i, (h, c) in enumerate(((8, CY), (15, MG), (11, VI), (17, CY), (9, MG)))))
SP_DOT = spr(f'<defs><radialGradient id="g"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="{CY}"/><stop offset="1" stop-color="{CY}" stop-opacity="0"/></radialGradient></defs><circle cx="12" cy="12" r="11" fill="url(#g)"/>')

PACK = {
    "css": "\n".join(CSS),
    "curs": {"uq-micro": [CUR, 5, 4]},
    "trails": {"uq-touches": {"sprites": [keycap(CY), keycap(MG), SP_EQ, keycap(YL), SP_DOT], "size": [8, 13], "vx": [-.25, .25], "vy": [-.2, .05], "life": [450, 800]}},
    "labels": {"frame": [["uq-casque", "Casque RGB"]], "pframe": [["uq-setup", "Setup de nuit"]], "effect": [["uq-allume", "Setup allumé"]],
               "banner": [["uq-bureau", "Bureau RGB"]], "name": [["uq-rgb", "Pseudo RGB"]], "cur": [["uq-micro", "Micro de studio"]], "trail": [["uq-touches", "Touches RGB"]]},
    "packs": {"uhq": ["UHQ Setup", "Clavier RGB, micro de studio, casque et ondes sonores."]},
    "hero": {"uhq": ["bn-uq-bureau", "Nouveau"]},
    "en": {"Casque RGB": "RGB headset", "Setup de nuit": "Night setup", "Setup allumé": "Setup powering on", "Bureau RGB": "RGB desk", "Pseudo RGB": "RGB name",
           "Micro de studio": "Studio microphone", "Touches RGB": "RGB keys", "Nouveau": "New", "UHQ Setup": "UHQ Setup",
           "Clavier RGB, micro de studio, casque et ondes sonores.": "RGB keyboard, studio microphone, headset and sound waves."},
}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "uhq.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Généré par tools/pack_uhq.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(PACK, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
