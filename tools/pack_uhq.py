"""Pack « UHQ Setup » (collection UHQ) : casque gamer épais (coussinets, LED RGB, micro-perche), clavier mécanique à touches en relief,
micro de studio sur bras articulé, égaliseur. Écrit packs/uhq.js. Créations originales.
Lancer : .venv/Scripts/python.exe tools/pack_uhq.py
"""
import itertools
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, star  # noqa: E402
from decorations import svg as _svg  # noqa: E402


def svg(inner, vb, extra=""):
    """Comme decorations.svg, mais guillemets simples dans le dessin (un guillemet double coûte 3 caractères une fois encodé)."""
    return _svg(inner.replace('"', "'"), vb, extra.replace('"', "'"))


_N = itertools.count(1)


def uid(p="u"):
    return f"{p}{next(_N)}"


def f1(v):
    return f"{v:.1f}"


CY, MG, VI, YL = "#3ef2ff", "#ff2fd0", "#8a5cff", "#ffe94a"
OL = "#090b1c"                      # contour sombre teinté
DARK, DARK2 = "#1b1f3d", "#2c3260"
HUES = ["#ff3b3b", "#ffb02e", "#f4ff3a", "#38ff7a", "#2ee6ff", "#4d6bff", "#c13bff"]
KF = ("<style>@keyframes rbs{from{transform:translateX(0)}to{transform:translateX(calc(var(--p)*-1))}}"
      "@keyframes eq{0%,100%{transform:scaleY(.25)}50%{transform:scaleY(1)}}"
      "@keyframes thump{0%,100%{transform:scale(1)}50%{transform:scale(1.06)}}"
      "@keyframes ringp{0%{transform:scale(.3);opacity:.9}100%{transform:scale(1.6);opacity:0}}"
      "@keyframes sway3{0%{transform:rotate(-2deg)}100%{transform:rotate(2deg)}}</style>")
UD = ('<defs><linearGradient id="shl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#454c86"/><stop offset=".5" stop-color="#262b57"/><stop offset="1" stop-color="#14172f"/></linearGradient>'
      '<linearGradient id="pad" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#737aae"/><stop offset=".5" stop-color="#4a5083"/><stop offset="1" stop-color="#262a50"/></linearGradient>'
      '<linearGradient id="mt" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#dfe4fa"/><stop offset=".45" stop-color="#8f98c4"/><stop offset="1" stop-color="#4a5180"/></linearGradient>'
      '<radialGradient id="foam" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="#4b4f73"/><stop offset="1" stop-color="#0d0f20"/></radialGradient></defs>')


def mix(c, k):
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r * k), int(g * k), int(b * k))


def rr(x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    return (f"M{f1(x + r)} {f1(y)}h{f1(w - 2 * r)}a{f1(r)} {f1(r)} 0 0 1 {f1(r)} {f1(r)}v{f1(h - 2 * r)}a{f1(r)} {f1(r)} 0 0 1 {f1(-r)} {f1(r)}"
            f"h{f1(-(w - 2 * r))}a{f1(r)} {f1(r)} 0 0 1 {f1(-r)} {f1(-r)}v{f1(-(h - 2 * r))}a{f1(r)} {f1(r)} 0 0 1 {f1(r)} {f1(-r)}z")


def rainbow(x0, y0, w, h, clip, period=None, dur=3.2, extra=""):
    """Reflets arc-en-ciel qui défilent, vus seulement à travers un détourage (clipPath) : translation seule."""
    p = period or max(w, 60)
    g = uid("g")
    stops = "".join(f'<stop offset="{i / 7:.3f}" stop-color="{c}"/>' for i, c in enumerate(HUES + [HUES[0]]))
    return (f'<defs><linearGradient id="{g}" gradientUnits="userSpaceOnUse" x1="{x0}" x2="{x0 + p}" spreadMethod="repeat">{stops}</linearGradient></defs>'
            f'<g clip-path="url(#{clip})" {extra}><g style="--p:{p}px;animation:rbs {dur}s linear infinite"><rect x="{x0}" y="{y0}" width="{w + p}" height="{h}" fill="url(#{g})"/></g></g>')


def arc_pt(r, a):
    return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))


def arc_path(r, a0, a1):
    x0, y0 = arc_pt(r, a0)
    x1, y1 = arc_pt(r, a1)
    return f"M{f1(x0)} {f1(y0)}A{r} {r} 0 {1 if abs(a1 - a0) > 180 else 0} 1 {f1(x1)} {f1(y1)}"


def arc_ring(r0, r1, a0, a1):
    x0, y0 = arc_pt(r1, a0)
    x1, y1 = arc_pt(r1, a1)
    x2, y2 = arc_pt(r0, a1)
    x3, y3 = arc_pt(r0, a0)
    return f"M{f1(x0)} {f1(y0)}A{r1} {r1} 0 0 1 {f1(x1)} {f1(y1)}L{f1(x2)} {f1(y2)}A{r0} {r0} 0 0 0 {f1(x3)} {f1(y3)}Z"


def cup(x, y, w, h, flip=False, dur=3.2):
    """Écouteur gamer épais : coque dégradée à contour sombre, anneau RGB qui défile, plaque centrale, coussinet côté tête."""
    k = uid("cp")
    o1, o2 = rr(x + w * .08, y + h * .05, w * .84, h * .9, w * .4), rr(x + w * .24, y + h * .2, w * .52, h * .6, w * .26)
    px = x + w - 2 if not flip else x - 5.2
    return (f'<path d="{rr(px, y + h * .12, 7.2, h * .76, 3.4)}" fill="url(#pad)" stroke="{OL}" stroke-width="2"/>'
            f'<path d="M{f1(px + 1.8)} {f1(y + h * .22)}v{f1(h * .5)}" stroke="#fff" stroke-width="1.2" stroke-linecap="round" opacity=".35"/>'
            f'<path d="{rr(x, y, w, h, w * .46)}" fill="url(#shl)" stroke="{OL}" stroke-width="2.6"/>'
            f'<defs><clipPath id="{k}"><path clip-rule="evenodd" d="{o1}{o2}"/></clipPath></defs>'
            + rainbow(x, y, w, h, k, period=max(w, h) * 1.3, dur=dur)
            + f'<path d="{o2}" fill="{DARK}" stroke="{OL}" stroke-width="1.2"/>'
            f'<circle cx="{f1(x + w / 2)}" cy="{f1(y + h / 2)}" r="{f1(w * .13)}" fill="{MG}" stroke="{OL}" stroke-width="1"/>'
            f'<path d="M{f1(x + w * .22)} {f1(y + h * .3)}q.5-{f1(h * .14)} {f1(w * .3)}-{f1(h * .16)}" stroke="#fff" stroke-width="1.6" stroke-linecap="round" fill="none" opacity=".5"/>')


def headset(dur=3.4):
    """Casque centré sur (0,0), arceau de rayon 58 : arceau métal, coussin du haut, LED RGB, deux écouteurs, micro-perche à gauche."""
    kr = uid("hr")
    s = (f'<path d="{arc_path(58, 180, 360)}" fill="none" stroke="{OL}" stroke-width="11.5" stroke-linecap="round"/>'
         f'<path d="{arc_path(58, 180, 360)}" fill="none" stroke="#4a5188" stroke-width="7.4" stroke-linecap="round"/>'
         f'<path d="{arc_path(60.6, 188, 262)}" fill="none" stroke="#fff" stroke-width="1.5" stroke-linecap="round" opacity=".4"/>'
         f'<defs><clipPath id="{kr}"><path d="{arc_ring(56.8, 59.2, 180, 360)}"/></clipPath></defs>'
         + rainbow(-62, -62, 124, 62, kr, period=100, dur=dur)
         + f'<path d="{arc_path(58, 218, 322)}" fill="none" stroke="{OL}" stroke-width="14.5" stroke-linecap="round"/>'
         f'<path d="{arc_path(58, 218, 322)}" fill="none" stroke="url(#pad)" stroke-width="11" stroke-linecap="round"/>'
         f'<path d="{arc_path(61.2, 226, 300)}" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" opacity=".4"/>'
         f'<path d="{arc_path(58, 226, 314)}" fill="none" stroke="{OL}" stroke-width=".8" stroke-dasharray="1.6 2.2" opacity=".55"/>')
    s += cup(-67, -14, 18, 36, dur=dur) + cup(49, -14, 18, 36, flip=True, dur=dur)
    s += (f'<path d="M-63 22Q-66 54 -33 58" fill="none" stroke="{OL}" stroke-width="5.4" stroke-linecap="round"/>'
          f'<path d="M-63 22Q-66 54 -33 58" fill="none" stroke="url(#mt)" stroke-width="2.6" stroke-linecap="round"/>'
          f'<g transform="translate(-31 58) rotate(-14)"><path d="{rr(-3, -4.6, 15, 9.2, 4.6)}" fill="url(#foam)" stroke="{OL}" stroke-width="2"/>'
          f'<path d="{rr(11, -3.4, 3, 6.8, 1.4)}" fill="{MG}" stroke="{OL}" stroke-width="1"/><path d="M0 -2.6h8" stroke="#fff" stroke-width="1.2" stroke-linecap="round" opacity=".45"/></g>')
    return s


def keycap(x, y, w, h, col, rot=0):
    sk, top = mix(col, .45), rr(x + w * .12, y + h * .05, w * .76, h * .66, w * .17)
    return (f'<g transform="rotate({rot} {f1(x + w / 2)} {f1(y + h / 2)})"><path d="{rr(x, y, w, h, w * .22)}" fill="{sk}" stroke="{OL}" stroke-width="2"/>'
            f'<path d="{top}" fill="{col}" stroke="{OL}" stroke-width="1.2"/><path d="{rr(x + w * .2, y + h * .12, w * .6, h * .16, w * .08)}" fill="#fff" opacity=".55"/>'
            f'<path d="M{f1(x + w * .2)} {f1(y + h * .6)}h{f1(w * .6)}" stroke="{OL}" stroke-width="1" opacity=".3"/></g>')


def keys_d(x, y, cols, rows, kw, kh, gap, inset=0, r=1.6, space=True, hh=None):
    d = ""
    for rw in range(rows):
        last = space and rw == rows - 1
        c = 0
        while c < cols:
            span = 6 if (last and c == cols // 2 - 3) else 1
            kx, ky = x + c * (kw + gap), y + rw * (kh + gap)
            ww = span * kw + (span - 1) * gap
            if not (last and cols // 2 - 3 < c < cols // 2 + 3):
                d += rr(kx + inset, ky + inset, ww - 2 * inset, (hh if hh else kh) - 2 * inset, r)
            c += span
    return d


def keyboard(x, y, cols, rows, kw, kh, gap, dur=3.2):
    """Clavier mécanique : boîtier épais, touches en relief (jupe sombre, dessus arc-en-ciel défilant, reflet en haut)."""
    w, h = cols * (kw + gap) - gap, rows * (kh + gap) - gap
    c = uid("kc")
    pad = gap * 2 + 1.5
    s = (f'<path d="{rr(x - pad, y - pad, w + 2 * pad, h + 2 * pad + 2, kh * .5)}" fill="url(#shl)" stroke="{OL}" stroke-width="2.6"/>'
         f'<path d="{rr(x - pad + 1.6, y - pad + 1.6, w + 2 * pad - 3.2, 3, 1.5)}" fill="#fff" opacity=".22"/>')
    s += f'<path d="{keys_d(x, y, cols, rows, kw, kh, gap)}" fill="#1d2146" stroke="{OL}" stroke-width="2" stroke-linejoin="round"/>'
    s += f'<defs><clipPath id="{c}"><path d="{keys_d(x, y, cols, rows, kw, kh, gap, kw * .1, kw * .16, hh=kh * .8)}"/></clipPath></defs>'
    s += rainbow(x - 2, y - 2, w + 4, h + 4, c, period=w * .8, dur=dur)
    s += f'<path d="{keys_d(x, y, cols, rows, kw, kh, gap, kw * .16, kw * .08, hh=kh * .26)}" fill="#fff" opacity=".42"/>'
    return s, (w, h)


def mic(cx, cy, s=1):
    """Micro de studio vu de face : filtre anti-pop, capsule à grille et anneau RGB, pied."""
    k = uid("mc")
    pop = (f'<circle cx="-5" cy="-3" r="21" fill="#0b0e1a" fill-opacity=".6" stroke="{OL}" stroke-width="5"/><circle cx="-5" cy="-3" r="20.5" fill="none" stroke="#b9c1e6" stroke-width="2"/>'
           '<path d="M-24 -9h38M-26 -3h42M-24 3h38" stroke="#fff" stroke-opacity=".14" stroke-width=".7"/><path d="M-19 -10q4-8 12-10" stroke="#fff" stroke-width="1.6" stroke-linecap="round" fill="none" opacity=".5"/>')
    body = (f'<path d="{rr(-10, -17, 20, 33, 10)}" fill="url(#shl)" stroke="{OL}" stroke-width="2.6"/>'
            f'<clipPath id="{k}"><rect x="-9" y="-16" width="18" height="31" rx="9"/></clipPath>'
            f'<g clip-path="url(#{k})" stroke="#aab4d8" stroke-width=".7" opacity=".6">'
            + "".join(f'<path d="M-9 {y}h18"/>' for y in range(-13, 14, 3)) + "".join(f'<path d="M{x} -16v31"/>' for x in (-6, -2, 2, 6))
            + f'</g><path d="M-6 -12q0-3 3-4" stroke="#fff" stroke-width="1.6" stroke-linecap="round" fill="none" opacity=".75"/>'
            f'<path d="M-15 -4q-1 18 15 20q16-2 15-20" fill="none" stroke="{OL}" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M-15 -4q-1 18 15 20q16-2 15-20" fill="none" stroke="{MG}" stroke-width="2.4" stroke-linecap="round"/>'
            f'<path d="{rr(-3.5, 16, 7, 9, 2)}" fill="url(#mt)" stroke="{OL}" stroke-width="1.8"/><path d="{rr(-6.5, 24, 13, 4.2, 2.1)}" fill="url(#mt)" stroke="{OL}" stroke-width="1.8"/>')
    return f'<g transform="translate({cx} {cy}) scale({s})">{pop}{body}</g>'


def arm(pts, w=3.4):
    """Bras articulé épais : segments en métal à contour sombre, ressort, articulations à vis."""
    s = ""
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        s += (f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{OL}" stroke-width="{w + 3}" stroke-linecap="round"/>'
              f'<path d="M{x1} {y1}L{x2} {y2}" stroke="#5d6595" stroke-width="{w}" stroke-linecap="round"/>'
              f'<path d="M{x1} {f1(y1 - w * .28)}L{x2} {f1(y2 - w * .28)}" stroke="#dfe4fa" stroke-width="{w * .22:.1f}" stroke-linecap="round" opacity=".7"/>')
    x1, y1 = pts[0]
    x2, y2 = pts[1]
    s += f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{OL}" stroke-width="{w * .9:.1f}" stroke-dasharray="1 1.8"/>'
    for (x, y) in pts[1:-1]:
        s += (f'<circle cx="{x}" cy="{y}" r="{w * 1.05:.1f}" fill="url(#mt)" stroke="{OL}" stroke-width="2"/><circle cx="{x}" cy="{y}" r="{w * .38:.1f}" fill="{CY}" stroke="{OL}" stroke-width="1"/>')
    return s


def bars(x, y, n, bw, gap, hmax, cols, dur=1.1, delay0=0, ol=1.8):
    """Égaliseur épais : barres arrondies à contour sombre et reflet, qui montent et descendent (échelle verticale)."""
    out = ""
    for i in range(n):
        h = hmax * (.5 + .5 * ((i * 7) % 5) / 4)
        bx = x + i * (bw + gap)
        out += (f'<g style="transform-origin:{f1(bx + bw / 2)}px {y}px;animation:eq {dur + (i % 4) * .22:.2f}s ease-in-out {-i * .17 - delay0:.2f}s infinite">'
                f'<rect x="{f1(bx)}" y="{f1(y - h)}" width="{bw}" height="{f1(h)}" rx="{bw / 2}" fill="{cols[i % len(cols)]}" stroke="{OL}" stroke-width="{ol}"/>'
                f'<rect x="{f1(bx + bw * .2)}" y="{f1(y - h + bw * .3)}" width="{f1(bw * .22)}" height="{f1(h * .55)}" rx="{f1(bw * .11)}" fill="#fff" opacity=".5"/></g>')
    return out


# ── décoration d'avatar : gros casque gamer sur le haut et les côtés, micro-perche, touches en relief en bas à droite
FRAME = KF + UD + f'<g transform="translate(50 50)">{headset()}</g>'
FRAME += f'<g {A("bob", 3)}>' + keycap(86, 92, 15, 14, CY, -10) + keycap(100, 99, 14, 13, MG, 8) + "</g>"
FRAME += star(104, 4, 3.6, "#fff", .5) + star(-12, 90, 2.8, CY, 1.2) + star(50, -18, 2.8, MG, .2)


# ── cadre de profil : rail métal avec bande LED RGB tout autour, micro de studio sur bras articulé en haut à gauche, touches en bas à droite
def rail(vertical):
    k = uid("rl")
    inner = (f'<rect y=".6" width="96" height="8.8" fill="url(#shl)"/><path d="M0 .6H96M0 9.4H96" stroke="{OL}" stroke-width="1.6"/>'
             f'<defs><clipPath id="{k}"><rect y="3" width="96" height="3.6"/></clipPath></defs>' + rainbow(0, 3, 96, 4, k, period=96, dur=4)
             + '<path d="M0 1.8h96" stroke="#fff" stroke-width=".8" opacity=".4" stroke-linecap="round"/>')
    if vertical:
        return svg(KF + UD + f'<g transform="translate(9.5 0) rotate(90)">{inner}</g>', "0 0 10 96")
    return svg(KF + UD + inner, "0 0 96 10")


PF_L = (KF + UD + arm([(8, 12), (40, 18), (76, 10)], 3.4)
        + f'<path d="{rr(1, 1, 14, 26, 3)}" fill="url(#shl)" stroke="{OL}" stroke-width="2.4"/><circle cx="8" cy="10" r="2.4" fill="{CY}" stroke="{OL}" stroke-width="1"/>'
        + f'<g style="transform-origin:76px 10px;animation:sway3 3.2s ease-in-out infinite alternate">{mic(76, 46, .9)}</g>'
        + "".join(f'<path d="M{100 + i * 4} {38 - i * 3}q{3 + i} {8 + i} 0 {16 + i * 2}" fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round" '
                  f'style="animation:tw 1.6s ease-in-out {-i * .4}s infinite"/>' for i, c in enumerate((CY, MG, VI))))
PF_R = (KF + UD + f'<g {A("bob", 3)}>' + keycap(30, 38, 24, 22, CY, -8) + keycap(52, 46, 22, 20, MG, 7) + keycap(8, 48, 20, 19, VI, -4) + "</g>")

# ── effet de profil : le setup s'allume (égaliseur qui monte, clavier, micro et ondes), puis calme
S_KF = ("<style>@keyframes calm{0%,50%{opacity:1}100%{opacity:.3}}@keyframes off4{0%,35%{opacity:1}100%{opacity:0}}@keyframes wash{from{opacity:0}to{opacity:1}}"
        "@keyframes lit{0%{opacity:0}40%{opacity:1}100%{opacity:.95}}"
        "@keyframes eqs{0%{transform:scaleY(0)}35%{transform:scaleY(1)}60%{transform:scaleY(.4)}80%{transform:scaleY(.9)}100%{transform:scaleY(.25)}}"
        "@keyframes wave{0%{transform:scale(.25);opacity:.95}100%{transform:scale(2.6);opacity:0}}"
        "@keyframes powr{from{transform:translateY(-70px);opacity:0}to{transform:none;opacity:1}}</style>")
S = KF + S_KF + UD + f'<defs><radialGradient id="bg" cx=".5" cy="1" r="1"><stop offset="0" stop-color="{VI}" stop-opacity=".65"/><stop offset=".6" stop-color="#2a1260" stop-opacity=".28"/><stop offset="1" stop-color="#2a1260" stop-opacity="0"/></radialGradient></defs>'
S += '<g style="animation:off4 4s ease-out forwards">'
S += '<rect width="300" height="300" fill="url(#bg)" style="animation:wash 1s ease-out both"/>'
for i in range(10):
    h = 40 + ((i * 53) % 71)
    S += (f'<g style="transform-origin:{16 + i * 30}px 212px;animation:eqs 2.2s cubic-bezier(.3,1.4,.5,1) {1.6 + i * .07:.2f}s both">'
          f'<rect x="{10 + i * 30}" y="{212 - h}" width="13" height="{h}" rx="6.5" fill="{HUES[i % 7]}" stroke="{OL}" stroke-width="2"/>'
          f'<rect x="{13 + i * 30}" y="{216 - h}" width="3" height="{h * .5:.0f}" rx="1.5" fill="#fff" opacity=".45"/></g>')
kb, _ = keyboard(16, 224, 12, 3, 20, 15, 3, dur=3.6)
S += f'<g style="animation:lit 1.2s ease-out .4s both">{kb}</g>'
S += '<g style="animation:powr .9s cubic-bezier(.2,1.2,.4,1) 1.3s both">' + mic(150, 100, 1.9) + "</g>"
for i, c in enumerate((CY, MG, YL, VI)):
    S += f'<circle cx="150" cy="100" r="40" fill="none" stroke="{c}" stroke-width="4" style="transform-origin:150px 100px;animation:wave 1.5s ease-out {2.1 + i * .5:.1f}s both"/>'
S += "</g>"
S += '<g style="animation:lit 1s ease-out 3s both"><g opacity=".32">' + mic(262, 156, .8) + keycap(236, 196, 18, 17, CY, -8) + keycap(256, 200, 16, 15, MG, 7) + "</g></g>"

# ── bandeau : bureau de nuit (clavier RGB au centre, micro sur bras, casque sur support, enceintes qui vibrent)
B = KF + UD + ('<defs><linearGradient id="bgw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070914"/><stop offset=".7" stop-color="#1c1048"/><stop offset="1" stop-color="#3a1a78"/></linearGradient>'
               '<linearGradient id="desk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2f5c"/><stop offset="1" stop-color="#090a14"/></linearGradient></defs>')
B += '<rect width="800" height="240" fill="url(#bgw)"/>'
B += f'<g opacity=".6">{bars(30, 176, 16, 28, 20, 120, [VI, MG, CY, VI], dur=1.6, ol=2.4)}</g>'
B += f'<path d="M0 172H800V240H0Z" fill="url(#desk)" stroke="{OL}" stroke-width="3"/>'
dk = uid("de")
B += f'<defs><clipPath id="{dk}"><rect y="173" width="800" height="4"/></clipPath></defs>' + rainbow(0, 172, 800, 6, dk, period=260, dur=5)
kbb, _ = keyboard(262, 184, 14, 4, 15.5, 10.4, 2.4, dur=3.6)
B += kbb
B += arm([(640, 196), (600, 124), (520, 58), (470, 50)], 5.2)
B += f'<g style="transform-origin:470px 50px;animation:sway3 3.4s ease-in-out infinite alternate">{mic(470, 92, 1.7)}</g>'
for i, c in enumerate((CY, MG, VI)):
    B += f'<circle cx="470" cy="92" r="40" fill="none" stroke="{c}" stroke-width="2.6" style="transform-origin:470px 92px;animation:ringp 2.8s ease-out {-i * .93:.2f}s infinite"/>'
B += (f'<path d="M168 190v-30" stroke="{OL}" stroke-width="6.4" stroke-linecap="round"/><path d="M168 190v-30" stroke="url(#mt)" stroke-width="3" stroke-linecap="round"/><path d="{rr(150, 186, 36, 7, 3.5)}" fill="url(#mt)" stroke="{OL}" stroke-width="2"/>'
      f'<g transform="translate(168 124) scale(.72)">{headset(3.6)}</g>')
for x in (84, 716):
    B += (f'<path d="{rr(x - 34, 100, 68, 90, 8)}" fill="url(#shl)" stroke="{OL}" stroke-width="3"/>'
          f'<g style="transform-origin:{x}px 140px;animation:thump .9s ease-in-out infinite"><circle cx="{x}" cy="140" r="17" fill="#0a0c18" stroke="{OL}" stroke-width="3"/><circle cx="{x}" cy="140" r="14" fill="none" stroke="{CY}" stroke-width="2"/><circle cx="{x}" cy="140" r="5.5" fill="url(#pad)" stroke="{OL}" stroke-width="1.6"/></g>'
          f'<g style="transform-origin:{x}px 172px;animation:thump .9s ease-in-out -.45s infinite"><circle cx="{x}" cy="172" r="10" fill="#0a0c18" stroke="{OL}" stroke-width="2.4"/><circle cx="{x}" cy="172" r="7.6" fill="none" stroke="{MG}" stroke-width="1.6"/></g>'
          f'<circle cx="{x}" cy="112" r="2.6" fill="{CY}" stroke="{OL}" stroke-width="1"/>')
B += star(340, 30, 3.4, "#fff", .4) + star(580, 24, 3, CY, 1.1) + star(270, 80, 2.6, MG, .7)

SLICE = "preserveAspectRatio='xMidYMid slice'"
RH, RV = rail(False), rail(True)
CSS = [
    f'.av.fr-uq-casque::before{{inset:-20%;border-radius:0;border:0;background:{svg(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
    f'-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 5px {VI}99) drop-shadow(0 2px 2px #000a)}}.av.fr-uq-casque::after{{content:none}}',
    f'.pfr.pf-uq-setup{{--rh:{RH};--rv:{RV};background:var(--rh) top left/96px 10px repeat-x,var(--rh) bottom left/96px 10px repeat-x,var(--rv) left top/10px 96px repeat-y,var(--rv) right top/10px 96px repeat-y;'
    f'box-shadow:inset 0 0 24px -8px {MG}88;filter:drop-shadow(0 0 4px {VI}88)}}'
    f'.pfr.pf-uq-setup::before{{inset:auto;top:8px;left:6px;width:130px;height:84px;background:{svg(PF_L, "0 0 130 84")} top left/100% 100% no-repeat}}'
    f'.pfr.pf-uq-setup::after{{inset:auto;right:6px;bottom:6px;width:84px;height:74px;background:{svg(PF_R, "0 0 84 74")} center/100% 100% no-repeat}}',
    f'.pfx-uq-allume::before{{background:{svg(S, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-uq-allume::after{{display:none}}',
    f'.banner.bn-uq-bureau{{background:{svg(B, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    f'.nf-uq-rgb{{color:#f2f6ff;text-shadow:-1px 0 {MG},1px 0 {CY},0 0 9px {VI}cc,0 0 20px {VI}77;animation:uq-glitch 6s linear infinite}}'
    '@keyframes uq-glitch{0%,93%,97%,100%{opacity:1}95%{opacity:.6}}@media (prefers-reduced-motion:reduce){.nf-uq-rgb{animation:none}}',
]
CUR = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 28">' + UD + '<g transform="rotate(45 14 14)">'
       f'<path d="{rr(9, 1.5, 10, 16, 5)}" fill="url(#shl)" stroke="{OL}" stroke-width="1.8"/>'
       '<path d="M10 6h8M10 9h8M10 12h8M12 3v13M14 3v13M16 3v13" stroke="#aab4d8" stroke-width=".5" opacity=".7"/>'
       f'<path d="M6.5 11q0 10 7.500 10t7.500-10" fill="none" stroke="{OL}" stroke-width="3.6" stroke-linecap="round"/><path d="M6.5 11q0 10 7.500 10t7.500-10" fill="none" stroke="{MG}" stroke-width="1.8" stroke-linecap="round"/>'
       f'<path d="{rr(12, 21, 4, 4.6, 1)}" fill="url(#mt)" stroke="{OL}" stroke-width="1.2"/><path d="{rr(9.6, 24.6, 8.8, 2.6, 1.3)}" fill="url(#mt)" stroke="{OL}" stroke-width="1.2"/>'
       '<path d="M11 4.4q1-1.6 3-1.6" stroke="#fff" stroke-width="1.1" stroke-linecap="round" fill="none"/></g></svg>')


def spr(inner):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">{UD}{inner}</svg>'


def sp_key(col):
    return spr(keycap(3, 3, 18, 18, col))


SP_EQ = spr("".join(f'<rect x="{3 + i * 4.4:.1f}" y="{20 - h}" width="3.4" height="{h}" rx="1.7" fill="{c}" stroke="{OL}" stroke-width="1.2"/>' for i, (h, c) in enumerate(((8, CY), (15, MG), (11, VI), (17, CY), (9, MG)))))
SP_DOT = spr(f'<defs><radialGradient id="g"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="{CY}"/><stop offset="1" stop-color="{CY}" stop-opacity="0"/></radialGradient></defs><circle cx="12" cy="12" r="11" fill="url(#g)"/>')

PACK = {
    "css": "\n".join(CSS),
    "curs": {"uq-micro": [CUR, 5, 4]},
    "trails": {"uq-touches": {"sprites": [sp_key(CY), sp_key(MG), SP_EQ, sp_key(YL), SP_DOT], "size": [8, 13], "vx": [-.25, .25], "vy": [-.2, .05], "life": [450, 800]}},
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
