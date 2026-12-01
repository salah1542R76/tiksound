"""Pack « Pole Position » (collection F1) : monoplace originale (aucune écurie, aucun logo), feux de départ, damier, fumée de pneus.
Écrit packs/pole-position.js. Lancer : .venv/Scripts/python.exe tools/pack_pole_position.py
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


YEL, YEL2, CARB, RED, SMOKE = "#ffcf1a", "#e69a00", "#12141c", "#ff3b30", "#d4d8e4"
KF = ("<style>@keyframes wv{0%,100%{transform:translateY(calc(var(--a)*-1))}50%{transform:translateY(var(--a))}}"
      "@keyframes shd{0%,100%{opacity:0}50%{opacity:.16}}"
      "@keyframes puff{0%{transform:scale(.3);opacity:.75}100%{transform:scale(1.7) translateY(-6px);opacity:0}}"
      "@keyframes dash{from{transform:translateX(0)}to{transform:translateX(var(--d))}}"
      "@keyframes bob2{0%,100%{transform:translateY(0)}50%{transform:translateY(-1.4px)}}</style>")


def lamps(x, y, n, sp, r, on_t, period, hold=.5, loop=True):
    """Feux de départ : un feu rouge de plus à chaque temps, tous éteints en même temps (départ). Animation d'opacité."""
    out = ""
    for i in range(n):
        name = uid("lp")
        a = (on_t + i * .22) / period * 100
        o = (on_t + n * .22 + hold) / period * 100
        kf = f"@keyframes {name}{{0%,{a:.1f}%{{opacity:0}}{a + 2:.1f}%,{o:.1f}%{{opacity:1}}{o + 2:.1f}%,100%{{opacity:0}}}}"
        cx = x + i * sp
        out += (f'<style>{kf}</style><circle cx="{cx}" cy="{y}" r="{r}" fill="#05060b" stroke="#2a2f45" stroke-width=".8"/>'
                f'<g style="animation:{name} {period}s linear {"infinite" if loop else "both"}"><circle cx="{cx}" cy="{y}" r="{r * 2}" fill="{RED}" opacity=".35"/>'
                f'<circle cx="{cx}" cy="{y}" r="{r * .82:.2f}" fill="#ff2a22"/><circle cx="{cx - r * .25:.2f}" cy="{y - r * .3:.2f}" r="{r * .28:.2f}" fill="#fff" opacity=".8"/></g>')
    return out


def checker(x, y, cols, rows, sq, c1="#f6f7fb", c2="#0c0d12"):
    d1, d2 = "", ""
    for r in range(rows):
        for c in range(cols):
            (d1 if (r + c) % 2 == 0 else d2)
            p = f"M{x + c * sq:.1f} {y + r * sq:.1f}h{sq}v{sq}h-{sq}z"
            if (r + c) % 2 == 0:
                d1 += p
            else:
                d2 += p
    return f'<rect x="{x}" y="{y}" width="{cols * sq}" height="{rows * sq}" fill="{c1}"/><path d="{d2}" fill="{c2}"/>'


def flag_wave(x, y, w, h, cols=6, rows=4, n=6, amp=1.4, dur=2.2, left=False):
    k = uid("f")
    sw = w / n
    defs = f'<defs><g id="{k}">{checker(0, 0, cols, rows, w / cols)}<rect width="{w}" height="{h}" fill="none" stroke="#000" stroke-opacity=".3" stroke-width=".7"/></g>'
    defs += "".join(f'<clipPath id="{k}c{i}"><rect x="{i * sw - .3:.2f}" y="{-amp * 3:.1f}" width="{sw + .6:.2f}" height="{h + amp * 6:.1f}"/></clipPath>' for i in range(n))
    out = defs + f'</defs><g transform="translate({x} {y})">'
    for i in range(n):
        j = (n - 1 - i) if left else i
        a = amp * (.2 + .8 * j / max(n - 1, 1))
        d = f"{dur}s ease-in-out {-j * dur / n * .8:.2f}s infinite"
        out += (f'<g style="--a:{a:.2f}px;animation:wv {d}"><g clip-path="url(#{k}c{i})"><use href="#{k}"/>'
                f'<rect x="{i * sw - .3:.2f}" width="{sw + .6:.2f}" height="{h}" fill="#000" style="animation:shd {d}"/></g></g>')
    return out + "</g>"


def pole(x, y1, y2, r=1.3):
    return (f'<rect x="{x - r}" y="{y1}" width="{2 * r}" height="{y2 - y1}" rx="{r}" fill="#c9d2e3" stroke="#1b2438" stroke-width=".6"/>'
            f'<circle cx="{x}" cy="{y1 - r * .5:.1f}" r="{r * 1.8:.2f}" fill="#f2f5fb" stroke="#1b2438" stroke-width=".6"/>')


def wheel(cx, cy, r, spin=True):
    spokes = "".join(f'<path d="M{cx} {cy}L{cx + r * .5 * math.cos(a):.2f} {cy + r * .5 * math.sin(a):.2f}" stroke="#7a8196" stroke-width="{r * .13:.2f}" stroke-linecap="round"/>'
                     for a in (0, 1.2566, 2.5133, 3.7699, 5.0265))
    sp = f' style="transform-origin:{cx}px {cy}px;animation:spinw .45s linear infinite"' if spin else ""
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#0b0c12" stroke="#000" stroke-width=".8"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * .72:.2f}" fill="none" stroke="{RED}" stroke-width="{r * .12:.2f}" opacity=".9"/>'
            f'<g{sp}><circle cx="{cx}" cy="{cy}" r="{r * .52:.2f}" fill="#c9ceda"/>{spokes}</g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * .14:.2f}" fill="#3b4156"/><path d="M{cx - r * .8:.2f} {cy - r * .45:.2f}A{r * .9:.2f} {r * .9:.2f} 0 0 1 {cx - r * .1:.2f} {cy - r * .9:.2f}" stroke="#fff" stroke-opacity=".25" stroke-width=".9" fill="none" stroke-linecap="round"/>')


def car(x, y, s=1, spin=True, body=YEL):
    """Monoplace de profil (vers la droite), dessin original : aileron, pontons, airbox, halo, casque, roues qui tournent. 102 x 28."""
    g = uid("cb")
    return (f'<g transform="translate({x} {y}) scale({s})"><defs><linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe980"/>'
            f'<stop offset=".45" stop-color="{body}"/><stop offset="1" stop-color="{YEL2}"/></linearGradient></defs>'
            f'<path d="M4 17L12 12L28 10L36 5L45 4.5L50 9.5L62 11L72 12.5L100 20.5V23H8L3 21Z" fill="url(#{g})" stroke="{CARB}" stroke-width="1" stroke-linejoin="round"/>'
            f'<path d="M30 13L56 12.5L52 21H30Z" fill="{YEL2}" stroke="{CARB}" stroke-width=".7"/><path d="M54.5 12.6L57.4 12.2L54 20.8L51.4 21Z" fill="{CARB}"/>'
            f'<path d="M36 5L45 4.5L47 8L35 9Z" fill="{CARB}"/><path d="M37 5.6L44 5.2" stroke="#fff" stroke-opacity=".5" stroke-width=".7"/>'
            f'<path d="M74 13.3L100 20.5" stroke="#fff" stroke-width="1.1" opacity=".9"/><path d="M14 11.6L28 9.6L36 4.8" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width=".9" stroke-linecap="round"/>'
            f'<path d="M1 3H11V17L3 17Z" fill="{CARB}"/><path d="M1 3H11V5.2H1Z" fill="{body}"/><path d="M8 17L9.5 12" stroke="{CARB}" stroke-width="1.6"/>'
            f'<path d="M8 23H98V24.4H8Z" fill="{CARB}"/>'
            + wheel(22, 19.5, 8.5, spin) + wheel(80, 21, 7, spin)
            + f'<path d="M81 23.4H101V25.2H81Z" fill="{CARB}"/><path d="M96.5 18H102V26.4H96.5Z" fill="{CARB}"/><path d="M96.5 18H102V19.8H96.5Z" fill="{body}"/>'
            f'<circle cx="58" cy="8.8" r="3.3" fill="#f4f6fb" stroke="{CARB}" stroke-width=".8"/><path d="M58.6 7.6h2.8v2.6h-2.8z" fill="#1b2b52"/>'
            f'<path d="M50.5 11Q57 3 68 9.5" fill="none" stroke="{CARB}" stroke-width="1.5" stroke-linecap="round"/><path d="M68 9.5V12.6" stroke="{CARB}" stroke-width="1.5"/></g>')


def puffs(x, y, n, spread, dur=1.6, size=6, t0=0):
    out = ""
    for i in range(n):
        out += (f'<circle cx="{x - i * spread:.1f}" cy="{y + (i % 2) * 2:.1f}" r="{size + (i % 3) * 1.6:.1f}" fill="{SMOKE}" '
                f'style="transform-origin:{x - i * spread:.1f}px {y:.1f}px;animation:puff {dur}s ease-out {t0 + i * dur / n:.2f}s infinite"/>')
    return out


# ── décoration d'avatar : feux de départ au-dessus, arcs à damier sur les côtés, drapeau à damier, monoplace en bas
FRAME = KF + "<style>@keyframes spinw{to{transform:rotate(1turn)}}</style>"


def checker_arc(a0, a1, r0=53.5, r1=58.5, n=14):
    out = ""
    da = (a1 - a0) / n
    for i in range(n):
        for row in range(2):
            ra, rb = (r0, (r0 + r1) / 2) if row == 0 else ((r0 + r1) / 2, r1)
            if (i + row) % 2 == 0:
                continue
            p = [(50 + rr * math.cos(math.radians(aa)), 50 + rr * math.sin(math.radians(aa))) for rr, aa in ((ra, a0 + i * da), (rb, a0 + i * da), (rb, a0 + (i + 1) * da), (ra, a0 + (i + 1) * da))]
            out += f'M{p[0][0]:.1f} {p[0][1]:.1f}L{p[1][0]:.1f} {p[1][1]:.1f}A{rb} {rb} 0 0 1 {p[2][0]:.1f} {p[2][1]:.1f}L{p[3][0]:.1f} {p[3][1]:.1f}A{ra} {ra} 0 0 0 {p[0][0]:.1f} {p[0][1]:.1f}Z'
    return out


for a0, a1 in ((135, 215), (-28, 40)):
    d = f"M{50 + 58.5 * math.cos(math.radians(a0)):.1f} {50 + 58.5 * math.sin(math.radians(a0)):.1f}A58.5 58.5 0 0 1 {50 + 58.5 * math.cos(math.radians(a1)):.1f} {50 + 58.5 * math.sin(math.radians(a1)):.1f}"
    FRAME += (f'<path d="M{50 + 53.5 * math.cos(math.radians(a0)):.1f} {50 + 53.5 * math.sin(math.radians(a0)):.1f}A53.5 53.5 0 0 1 {50 + 53.5 * math.cos(math.radians(a1)):.1f} {50 + 53.5 * math.sin(math.radians(a1)):.1f}'
              f'L{50 + 58.5 * math.cos(math.radians(a1)):.1f} {50 + 58.5 * math.sin(math.radians(a1)):.1f}A58.5 58.5 0 0 0 {50 + 58.5 * math.cos(math.radians(a0)):.1f} {50 + 58.5 * math.sin(math.radians(a0)):.1f}Z" fill="#f6f7fb" stroke="#05060b" stroke-width=".8"/>'
              f'<path d="{checker_arc(a0, a1)}" fill="#0c0d12"/>')
FRAME += (f'<path d="M28 -3V-9M72 -3V-9" stroke="{STEEL if False else "#6b7390"}" stroke-width="1.6"/><rect x="24" y="-18" width="52" height="14" rx="4" fill="{CARB}" stroke="#4a5275" stroke-width="1"/>'
          + lamps(33, -11, 5, 8.5, 2.9, .3, 4.2) + f'<path d="M26 -16.6h48" stroke="#fff" stroke-opacity=".25" stroke-width=".8"/>')
FRAME += pole(113, -13, 46) + flag_wave(83, -12, 29, 19, 6, 4, 6, 1.4, 2.2, left=True)
FRAME += f'<g {A("bob2", 1.2, delay=0)}>' + puffs(15, 112, 3, 7, 1.2, 3.4) + car(16, 98.5, .62) + "</g>"
FRAME += ''.join(f'<path d="M{4 - i * 2} {104 + i * 4}h{-12 + i * 3}" stroke="{c}" stroke-width="1.4" stroke-linecap="round" opacity=".8" style="--d:-8px;animation:dash .8s linear {-i * .25}s infinite"/>' for i, c in enumerate(("#fff", YEL, "#fff")))
FRAME += star(-12, 20, 3, "#fff", .4) + star(112, 72, 3, YEL, 1.2)

# ── cadre de profil : bande à damier qui défile en haut, portique de feux (haut gauche), drapeaux à damier croisés (haut droite)
STRIP = KF + ''.join(
    f'<g style="--d:-8px;animation:dash 1.4s linear infinite"><rect x="-8" y="0" width="64" height="8" fill="#f6f7fb"/>'
    + "".join(f'<rect x="{c * 4 - 8}" y="{r * 4}" width="4" height="4" fill="#0c0d12"/>' for r in range(2) for c in range(16) if (r + c) % 2 == 0) + "</g>")
PF_L = (KF + f'<path d="M20 4V18M92 4V18" stroke="#6b7390" stroke-width="2.4"/><rect x="10" y="16" width="92" height="22" rx="6" fill="{CARB}" stroke="#4a5275" stroke-width="1.2"/>'
        + lamps(26, 27, 5, 15, 4.6, .4, 5, hold=.7) + f'<path d="M14 19.4h84" stroke="#fff" stroke-opacity=".25" stroke-width="1"/>'
        + f'<path d="M20 38v12" stroke="#6b7390" stroke-width="2"/>' + star(14, 60, 3.4, "#fff", .6) + star(100, 56, 2.8, YEL, 1.5))
PF_R = (KF + pole(20, 6, 70, 1.5) + flag_wave(21, 8, 46, 31, 8, 5, 7, 1.8, 2.4)
        + f'<path d="M30 8l0 0" /><g transform="translate(2 20) rotate(-10 20 30)">' + pole(14, 20, 66, 1.3) + "</g>" + star(70, 54, 3, "#fff", .3))

# ── effet de profil : feux de départ, la F1 traverse avec traînées et fumée, puis damier discret
S_KF = ("<style>@keyframes calm{0%,60%{opacity:1}100%{opacity:.3}}@keyframes wash{from{opacity:0}to{opacity:1}}"
        "@keyframes go{0%{transform:translateX(-240px)}100%{transform:translateX(420px)}}"
        "@keyframes streak{0%{transform:translateX(-260px);opacity:0}15%{opacity:.9}85%{opacity:.9}100%{transform:translateX(400px);opacity:0}}"
        "@keyframes smk{0%{transform:scale(.3);opacity:0}15%{opacity:.7}100%{transform:scale(2.1) translateY(-14px);opacity:0}}"
        "@keyframes lampout{0%,70%{opacity:1}100%{opacity:0}}@keyframes flagin{from{opacity:0}to{opacity:1}}"
        "@keyframes fadeo{0%,70%{opacity:1}100%{opacity:0}}</style>")
S = KF + S_KF + "<style>@keyframes spinw{to{transform:rotate(1turn)}}</style>"
S += f'<defs><radialGradient id="bg" cx=".5" cy="1" r="1"><stop offset="0" stop-color="{YEL}" stop-opacity=".5"/><stop offset=".55" stop-color="#ff6a00" stop-opacity=".18"/><stop offset="1" stop-color="#ff6a00" stop-opacity="0"/></radialGradient></defs>'
S += '<g style="animation:calm 6s ease-out forwards"><rect width="300" height="300" fill="url(#bg)" style="animation:wash 1s ease-out both"/>'
# portique de départ (s'efface après le « go »)
S += (f'<g style="animation:fadeo 2.4s linear both"><path d="M60 8V28M240 8V28" stroke="#6b7390" stroke-width="3"/><rect x="50" y="22" width="200" height="38" rx="9" fill="{CARB}" stroke="#4a5275" stroke-width="1.6"/>'
      + lamps(82, 41, 5, 34, 9, .25, 2.4, hold=.35, loop=False) + "</g>")
# la monoplace, ses traînées et la fumée
for i, (yy, c, dl) in enumerate(((158, "#fff", 0), (170, YEL, .08), (184, "#fff", .04), (198, "#ffb347", .12), (146, YEL, .1))):
    S += f'<path d="M-180 {yy}h120" stroke="{c}" stroke-width="{3 - i % 2}" stroke-linecap="round" style="animation:streak 1.9s cubic-bezier(.5,0,.3,1) {2.5 + dl:.2f}s both"/>'
for i in range(8):
    x = 6 + i * 40
    S += f'<circle cx="{x}" cy="200" r="{11 + i % 3 * 3}" fill="{SMOKE}" style="transform-origin:{x}px 200px;animation:smk 1.3s ease-out {2.9 + i * .19:.2f}s both"/>'
S += f'<g style="animation:go 1.9s cubic-bezier(.5,0,.3,1) 2.5s both">' + car(0, 170, 2.1) + "</g>"
# arrivée : drapeau à damier qui reste (discret)
S += f'<g style="animation:flagin .8s ease-out 3.5s both">' + pole(262, 130, 280, 2) + flag_wave(206, 132, 54, 36, 8, 5, 7, 2, 2.4, left=True) + "</g></g>"

# ── bandeau : Grand Prix de nuit
B = KF + "<style>@keyframes spinw{to{transform:rotate(1turn)}}@keyframes cruise{0%{transform:translateX(-200px)}100%{transform:translateX(1000px)}}"
B += "@keyframes pl{0%,100%{opacity:.35}50%{opacity:1}}</style>"
B += (f'<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070a1f"/><stop offset=".55" stop-color="#2a1b5e"/><stop offset="1" stop-color="#ff8a3d"/></linearGradient>'
      f'<linearGradient id="road" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2b2f40"/><stop offset="1" stop-color="#0e1018"/></linearGradient>'
      f'<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6c8" stop-opacity=".6"/><stop offset="1" stop-color="#fff6c8" stop-opacity="0"/></linearGradient></defs>')
B += '<rect width="800" height="240" fill="url(#sk)"/>'
for x, sgn in ((120, 1), (690, -1)):
    B += (f'<path d="M{x} 40L{x - 50} 176H{x + 50}Z" fill="url(#beam)" opacity=".5"/><rect x="{x - 2}" y="40" width="4" height="136" fill="#10121c"/><rect x="{x - 14}" y="30" width="28" height="12" rx="3" fill="#1a1d2e" stroke="#4a5275" stroke-width=".8"/>'
          + "".join(f'<circle cx="{x - 9 + i * 6}" cy="36" r="2" fill="#fff6c8" style="animation:pl {2 + i * .3}s ease-in-out {-i * .4}s infinite"/>' for i in range(4)))
B += '<path d="M0 150Q120 128 260 140T560 134T800 146V176H0Z" fill="#0d0f1d"/>'
B += "".join(f'<circle cx="{14 + i * 21 + (i * 7) % 9}" cy="{150 + (i * 5) % 14}" r="1.5" fill="{["#fff", YEL, "#ff8a8a", "#9fe8ff"][i % 4]}" style="animation:pl {1.6 + i % 5 * .4}s ease-in-out {-i * .3}s infinite"/>' for i in range(26))
B += '<rect y="168" width="800" height="72" fill="url(#road)"/>'
B += ('<g clip-path="url(#cb)"><defs><clipPath id="cb"><rect y="168" width="800" height="9"/></clipPath></defs><g style="--d:-48px;animation:dash 1.2s linear infinite">'
      + "".join(f'<rect x="{i * 24 - 48}" y="168" width="24" height="9" fill="{"#f6f7fb" if i % 2 else RED}"/>' for i in range(34)) + "</g></g>")
B += f'<path d="M0 214h800" stroke="#f6f7fb" stroke-width="2" stroke-dasharray="26 22" opacity=".35" style="--d:-48px;animation:dash 1s linear infinite"/>'
# portique central (feux qui s'allument en boucle)
B += (f'<path d="M262 168V52M538 168V52" stroke="#2a2f45" stroke-width="5"/><rect x="250" y="34" width="300" height="24" rx="8" fill="{CARB}" stroke="#4a5275" stroke-width="1.4"/>'
      + lamps(300, 46, 5, 50, 7, .3, 4.6, hold=.6))
for i in range(5):
    B += f'<path d="M{80 + i * 160} 214h46" stroke="{["#fff", YEL][i % 2]}" stroke-width="2" stroke-linecap="round" opacity=".5" style="--d:-80px;animation:dash {.7 + i * .1}s linear infinite"/>'
B += '<g style="animation:cruise 5.2s linear infinite">' + puffs(-8, 206, 4, 26, 1.4, 6) + car(0, 182, 1.45) + "</g>"
B += '<g style="animation:cruise 5.2s linear -2.6s infinite">' + puffs(-8, 224, 4, 26, 1.4, 5) + car(0, 198, 1.2, body="#2fd5ff") + "</g>"
B += pole(54, 60, 170, 2) + flag_wave(55, 62, 66, 44, 8, 5, 8, 2.6, 2.6)
B += pole(752, 60, 170, 2) + flag_wave(686, 62, 66, 44, 8, 5, 8, 2.6, 2.6, left=True)

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    f'.av.fr-po-damier::before{{inset:-20%;border-radius:0;border:0;background:{svg(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
    f'-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px {YEL}77) drop-shadow(0 2px 3px #0008)}}.av.fr-po-damier::after{{content:none}}',
    f'.pfr.pf-po-grille{{box-shadow:inset 0 0 0 2px {YEL}aa,inset 0 -26px 28px -24px {RED}55;background:{svg(STRIP, "0 0 32 8")} top left/32px 8px repeat-x}}'
    f'.pfr.pf-po-grille::before{{background:{svg(PF_L, "0 0 112 62")} top 12px left 4px/112px 62px no-repeat}}'
    f'.pfr.pf-po-grille::after{{background:{svg(PF_R, "0 0 80 76")} top 12px right 4px/80px 76px no-repeat}}',
    f'.pfx-po-depart::before{{background:{svg(S, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-po-depart::after{{display:none}}',
    f'.banner.bn-po-circuit{{background:{svg(B, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    f'.nf-po-pole{{color:#fff7d6;text-shadow:0 0 3px {YEL},0 0 11px {YEL},0 0 22px #ff6a0099;animation:po-blink 6s linear infinite}}'
    '@keyframes po-blink{0%,92%,96%,100%{opacity:1}94%{opacity:.65}}@media (prefers-reduced-motion:reduce){.nf-po-pole{animation:none}}',
]


def cursor_car():
    g = uid("cc")
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 28"><g transform="rotate(-35 14 14)"><g transform="translate(-3 6.5) scale(.3)">'
            f'<defs><linearGradient id="{g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe980"/><stop offset="1" stop-color="{YEL2}"/></linearGradient></defs>'
            f'<path d="M4 17L12 12L28 10L36 5L45 4.5L50 9.5L62 11L72 12.5L100 20.5V23H8L3 21Z" fill="url(#{g})" stroke="{CARB}" stroke-width="2.6" stroke-linejoin="round"/>'
            f'<path d="M1 3H11V17L3 17Z" fill="{CARB}"/><path d="M81 23.4H101V25.2H81Z" fill="{CARB}"/><path d="M96.5 18H102V26.4H96.5Z" fill="{CARB}"/>'
            f'<circle cx="58" cy="8.8" r="3.6" fill="#f4f6fb" stroke="{CARB}" stroke-width="1.4"/>'
            f'<circle cx="22" cy="19.5" r="8.5" fill="#0b0c12" stroke="#000" stroke-width="1"/><circle cx="22" cy="19.5" r="4.4" fill="#c9ceda"/><circle cx="22" cy="19.5" r="6.1" fill="none" stroke="{RED}" stroke-width="1.2"/>'
            f'<circle cx="80" cy="21" r="7" fill="#0b0c12" stroke="#000" stroke-width="1"/><circle cx="80" cy="21" r="3.6" fill="#c9ceda"/><circle cx="80" cy="21" r="5" fill="none" stroke="{RED}" stroke-width="1"/>'
            '</g></g></svg>')


def spr(inner):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">{inner}</svg>'


SP_CHK = spr('<rect x="3" y="3" width="18" height="18" fill="#f6f7fb" stroke="#0c0d12" stroke-width="1.2"/>' + "".join(
    f'<rect x="{3 + c * 4.5}" y="{3 + r * 4.5}" width="4.5" height="4.5" fill="#0c0d12"/>' for r in range(4) for c in range(4) if (r + c) % 2))
SP_STREAK = spr(f'<path d="M2 12h20" stroke="{YEL}" stroke-width="3.4" stroke-linecap="round"/><path d="M5 8h13M5 16h13" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>')
SP_SMOKE = spr(f'<defs><radialGradient id="g"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="{SMOKE}" stop-opacity="0"/></radialGradient></defs><circle cx="12" cy="12" r="11" fill="url(#g)"/>')
SP_LAMP = spr(f'<circle cx="12" cy="12" r="11" fill="{RED}" opacity=".35"/><circle cx="12" cy="12" r="6.4" fill="#05060b" stroke="#2a2f45" stroke-width="1"/><circle cx="12" cy="12" r="5" fill="#ff2a22"/><circle cx="10.4" cy="10.4" r="1.6" fill="#fff" opacity=".8"/>')

PACK = {
    "css": "\n".join(CSS),
    "curs": {"po-monoplace": [cursor_car(), 24, 6]},
    "trails": {"po-vitesse": {"sprites": [SP_STREAK, SP_CHK, SP_SMOKE, SP_LAMP], "size": [8, 14], "vx": [-.3, .1], "vy": [-.15, .1], "life": [420, 750]}},
    "labels": {"frame": [["po-damier", "Damier et monoplace"]], "pframe": [["po-grille", "Grille de départ"]], "effect": [["po-depart", "Départ lancé"]],
               "banner": [["po-circuit", "Grand Prix de nuit"]], "name": [["po-pole", "Pole position"]], "cur": [["po-monoplace", "Monoplace"]], "trail": [["po-vitesse", "Traînée de vitesse"]]},
    "packs": {"pole-position": ["Pole Position", "Monoplace, feux de départ, drapeau à damier et fumée de pneus."]},
    "hero": {"f1": ["bn-po-circuit", "Nouveau"]},
    "en": {"Damier et monoplace": "Checkers and race car", "Grille de départ": "Starting grid", "Départ lancé": "Race start", "Grand Prix de nuit": "Night Grand Prix",
           "Pole position": "Pole position", "Monoplace": "Race car", "Traînée de vitesse": "Speed trail", "Nouveau": "New", "Pole Position": "Pole Position",
           "Monoplace, feux de départ, drapeau à damier et fumée de pneus.": "Race car, start lights, chequered flag and tyre smoke."},
}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "pole-position.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Généré par tools/pack_pole_position.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(PACK, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
