"""Pack « Pole Position » (collection F1) : monoplace originale (aucune écurie, aucun logo), casque de pilote, feux de départ,
drapeau à damier de tissu, vibreurs rouge et blanc. Écrit packs/pole-position.js.
Lancer : .venv/Scripts/python.exe tools/pack_pole_position.py
"""
import itertools
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, star  # noqa: E402
from decorations import svg as _svg  # noqa: E402
import pack_israel as PI  # noqa: E402  (tissu qui ondule)


def svg(inner, vb, extra=""):
    """Comme decorations.svg, mais guillemets simples dans le dessin (un guillemet double coûte 3 caractères une fois encodé)."""
    return _svg(inner.replace('"', "'"), vb, extra.replace('"', "'"))


_N = itertools.count(1)


def uid(p="u"):
    return f"{p}{next(_N)}"


def f1(v):
    return f"{v:.1f}"


YEL, YEL2, RED, SMOKE = "#ffcf1a", "#d98a00", "#ff3b30", "#d4d8e4"
OL = "#0b0c16"
PI.OL = OL
KF = ("<style>@keyframes wv{0%,100%{transform:translateY(calc(var(--a)*-1))}50%{transform:translateY(var(--a))}}"
      "@keyframes shd{0%,100%{opacity:0}50%{opacity:.16}}"
      "@keyframes puff{0%{transform:scale(.3);opacity:.75}100%{transform:scale(1.7) translateY(-6px);opacity:0}}"
      "@keyframes dash{from{transform:translateX(0)}to{transform:translateX(var(--d))}}"
      "@keyframes bob2{0%,100%{transform:translateY(0)}50%{transform:translateY(-1.4px)}}"
      "@keyframes spinw{to{transform:rotate(1turn)}}@keyframes pl{0%,100%{opacity:.35}50%{opacity:1}}"
      "@keyframes sw2{0%{transform:rotate(-4deg)}100%{transform:rotate(4deg)}}</style>")
DF = ('<defs><linearGradient id="bd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff0a0"/><stop offset=".35" stop-color="#ffcf1a"/><stop offset="1" stop-color="#c47a00"/></linearGradient>'
      '<linearGradient id="pd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb02e"/><stop offset="1" stop-color="#a85a00"/></linearGradient>'
      '<linearGradient id="ch" x1="0" x2="1"><stop offset="0" stop-color="#f4f7ff"/><stop offset=".45" stop-color="#9aa3bd"/><stop offset="1" stop-color="#454c63"/></linearGradient>'
      '<linearGradient id="vz" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5a6a8f"/><stop offset=".5" stop-color="#1a2038"/><stop offset="1" stop-color="#0a0d1c"/></linearGradient>'
      '<radialGradient id="hl" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="#fff"/><stop offset=".5" stop-color="#e3e8f7"/><stop offset="1" stop-color="#8b94b3"/></radialGradient>'
      '<linearGradient id="kb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".45"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".3"/></linearGradient></defs>')


def pole(x, y1, y2, r=1.4):
    """Mât chromé à contour sombre, boule de sommet."""
    return (f'<rect x="{f1(x - r)}" y="{f1(y1)}" width="{f1(2 * r)}" height="{f1(y2 - y1)}" rx="{f1(r)}" fill="url(#ch)" stroke="{OL}" stroke-width="{r * .75:.2f}"/>'
            f'<circle cx="{x}" cy="{f1(y1 - r * .9)}" r="{f1(r * 1.9)}" fill="url(#hl)" stroke="{OL}" stroke-width="{r * .75:.2f}"/>'
            f'<circle cx="{f1(x - r * .6)}" cy="{f1(y1 - r * 1.6)}" r="{f1(r * .55)}" fill="#fff"/>')


def checker(w, h, cols=8, rows=5):
    sq = w / cols
    d = "".join(f"M{f1(c * sq)} {f1(r * h / rows)}h{f1(sq)}v{f1(h / rows)}h{f1(-sq)}z" for r in range(rows) for c in range(cols) if (r + c) % 2)
    return f'<rect width="{w}" height="{h}" fill="#f6f7fb"/><path d="{d}" fill="#0c0d12"/>'


def flag(x, y, w, h, n=7, amp=1.6, dur=2.4, ol=2):
    return PI.cloth(x, y, w, h, lambda ww, hh: checker(ww, hh, 6, 4), n=n, amp=amp, dur=dur, ol=ol)


def lamps(x, y, n, sp, r, on_t, period, hold=.5, loop=True):
    """Feux de départ : un feu rouge de plus à chaque temps, tous éteints en même temps. Boîtier rond à contour épais, reflet."""
    out = ""
    for i in range(n):
        name = uid("lp")
        a = (on_t + i * .22) / period * 100
        o = (on_t + n * .22 + hold) / period * 100
        kf = f"@keyframes {name}{{0%,{a:.1f}%{{opacity:0}}{a + 2:.1f}%,{o:.1f}%{{opacity:1}}{o + 2:.1f}%,100%{{opacity:0}}}}"
        cx = x + i * sp
        out += (f'<style>{kf}</style><circle cx="{cx}" cy="{y}" r="{r}" fill="#080912" stroke="{OL}" stroke-width="{r * .3:.1f}"/>'
                f'<g style="animation:{name} {period}s linear {"infinite" if loop else "both"}"><circle cx="{cx}" cy="{y}" r="{r * 1.9:.1f}" fill="{RED}" opacity=".35"/>'
                f'<circle cx="{cx}" cy="{y}" r="{r * .8:.2f}" fill="#ff2a22"/><circle cx="{cx - r * .28:.2f}" cy="{y - r * .3:.2f}" r="{r * .26:.2f}" fill="#fff" opacity=".85"/></g>')
    return out


def gantry(x, y, w, h, n, r, on_t, period, hold=.5, loop=True):
    """Portique de feux : barre arrondie en métal sombre, deux montants, lampes."""
    sp = (w - 2 * r * 2) / max(n - 1, 1)
    return (f'<path d="M{f1(x + w * .18)} {f1(y + h)}v{h * .6:.1f}M{f1(x + w * .82)} {f1(y + h)}v{h * .6:.1f}" stroke="{OL}" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="M{f1(x + w * .18)} {f1(y + h)}v{h * .6:.1f}M{f1(x + w * .82)} {f1(y + h)}v{h * .6:.1f}" stroke="#7a8299" stroke-width="2.4" stroke-linecap="round"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h * .4:.1f}" fill="#272b45" stroke="{OL}" stroke-width="2.8"/>'
            f'<rect x="{x + 3}" y="{y + 2}" width="{w - 6}" height="{h * .22:.1f}" rx="{h * .11:.1f}" fill="#fff" opacity=".22"/>'
            + lamps(x + r * 2, y + h / 2, n, sp, r, on_t, period, hold, loop))


def wheel(cx, cy, r, spin=True, ol=2.6):
    """Roue large : pneu à flanc rouge, jante argentée à rayons qui tournent, moyeu, reflet."""
    sp = f' style="transform-origin:{cx}px {cy}px;animation:spinw .5s linear infinite"' if spin else ""
    spokes = "".join(f'<path d="M{cx} {cy}L{f1(cx + r * .5 * math.cos(a))} {f1(cy + r * .5 * math.sin(a))}" stroke="{OL}" stroke-width="{r * .2:.1f}" stroke-linecap="round"/>' for a in (0, 1.2566, 2.5133, 3.7699, 5.0265))
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#171924" stroke="{OL}" stroke-width="{ol}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * .78:.1f}" fill="none" stroke="{RED}" stroke-width="{r * .1:.1f}"/>'
            f'<g{sp}><circle cx="{cx}" cy="{cy}" r="{r * .56:.1f}" fill="url(#ch)" stroke="{OL}" stroke-width="{ol * .6:.1f}"/>{spokes}</g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * .14:.1f}" fill="{OL}"/>'
            f'<path d="M{f1(cx - r * .82)} {f1(cy - r * .35)}A{r * .88:.1f} {r * .88:.1f} 0 0 1 {f1(cx - r * .2)} {f1(cy - r * .85)}" stroke="#fff" stroke-opacity=".32" stroke-width="{r * .13:.1f}" fill="none" stroke-linecap="round"/>')


def car(x, y, s=1, spin=True, ol=3.2, body="url(#bd)"):
    """Monoplace de profil (vers la droite), dessin original sans logo : monocoque effilé, pontons, airbox, halo, casque, ailerons, roues larges. 128 x 42."""
    return (f'<g transform="translate({x} {y}) scale({s})">'
            # ailerons arrière
            f'<path d="M8 11H21" stroke="{OL}" stroke-width="7" stroke-linecap="round"/><path d="M8 11H21" stroke="url(#pd)" stroke-width="3.6" stroke-linecap="round"/>'
            f'<path d="M5 18H24" stroke="{OL}" stroke-width="7" stroke-linecap="round"/><path d="M5 18H24" stroke="url(#pd)" stroke-width="3.6" stroke-linecap="round"/>'
            f'<path d="M14 18V25" stroke="{OL}" stroke-width="4"/>'
            f'<path d="M2 6H10L12 27H4Z" fill="#222640" stroke="{OL}" stroke-width="{ol * .75:.1f}" stroke-linejoin="round"/><path d="M3.2 7.4H8" stroke="#fff" stroke-opacity=".5" stroke-width="1.2" stroke-linecap="round"/>'
            # carrosserie
            f'<path d="M10 33L11 22L17 18L38 15L47 9.5L58 9L62 13L78 14.5L100 22L125 29V33.5L98 34L32 36Z" fill="{body}" stroke="{OL}" stroke-width="{ol}" stroke-linejoin="round"/>'
            f'<path d="M30 20L60 19L80 26L76 33L28 35Z" fill="url(#pd)" stroke="{OL}" stroke-width="{ol * .6:.1f}" stroke-linejoin="round"/>'
            f'<path d="M60 19L65 19L74 27L70 30Z" fill="#12141f" stroke="{OL}" stroke-width="1"/>'
            f'<path d="M12 33L125 31.4V33.5L98 34L32 36Z" fill="#000" opacity=".28"/>'
            f'<path d="M17 19.6L38 16.6L47.6 11L58 10.6" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M80 17L124 28.6" stroke="#fff" stroke-opacity=".55" stroke-width="1.6" stroke-linecap="round"/>'
            f'<path d="M34 25.5H72" stroke="#fff" stroke-width="2.6" stroke-linecap="round" opacity=".92"/><path d="M34 25.5H72" stroke="{OL}" stroke-width=".8" opacity=".25" transform="translate(0 1.8)"/>'
            # airbox, halo, casque
            f'<path d="M44 10L52 2.6L60 3.2L60 11Z" fill="#1c2036" stroke="{OL}" stroke-width="{ol * .7:.1f}" stroke-linejoin="round"/><path d="M53 4.6H58.6" stroke="#fff" stroke-opacity=".5" stroke-width="1.2" stroke-linecap="round"/>'
            f'<circle cx="66" cy="10.2" r="6.2" fill="url(#hl)" stroke="{OL}" stroke-width="{ol * .7:.1f}"/><path d="M67.4 7.6Q73.4 8 72.6 12.6Q69 13.4 65.8 11.6Z" fill="url(#vz)" stroke="{OL}" stroke-width="1"/>'
            f'<path d="M62 5.6Q66 3.2 70 5.6" stroke="{RED}" stroke-width="1.6" fill="none" stroke-linecap="round"/><path d="M68.6 8.6l2 .1" stroke="#fff" stroke-width="1" stroke-linecap="round"/>'
            f'<path d="M56 14Q69 -2 84 16" fill="none" stroke="{OL}" stroke-width="4.6" stroke-linecap="round"/><path d="M56 14Q69 -2 84 16" fill="none" stroke="url(#ch)" stroke-width="2" stroke-linecap="round"/>'
            # aileron avant
            f'<path d="M104 33H127" stroke="{OL}" stroke-width="6.4" stroke-linecap="round"/><path d="M104 33H127" stroke="url(#pd)" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M122 24H128L127 38H121Z" fill="#222640" stroke="{OL}" stroke-width="{ol * .7:.1f}" stroke-linejoin="round"/>'
            + wheel(31, 31, 11, spin, ol * .8) + wheel(100, 33, 9, spin, ol * .8) + "</g>")


def helmet(x, y, s=1):
    """Casque de pilote (profil vers la droite), original : coque blanche, visière fumée, bande rouge, jugulaire."""
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M2 27C0 10 14 0 30 2C45 4 54 14 54 27L54 36C54 41 50 44 45 44L14 44C6 44 3 36 2 27Z" fill="url(#hl)" stroke="{OL}" stroke-width="3" stroke-linejoin="round"/>'
            f'<path d="M2 27C0 10 14 0 30 2L26 14C14 12 8 18 8 30Z" fill="#fff" opacity=".35"/>'
            f'<path d="M2 25C0 12 12 3 24 2.4L26 8C16 9 8 14 8 24Z" fill="{RED}" stroke="{OL}" stroke-width="2" stroke-linejoin="round"/>'
            f'<path d="M26 17C40 14 52 18 54 27L54 31L28 31Z" fill="url(#vz)" stroke="{OL}" stroke-width="2.6" stroke-linejoin="round"/>'
            f'<path d="M32 19.6C40 18 47 20 51 24" stroke="#fff" stroke-width="2" fill="none" stroke-linecap="round" opacity=".6"/>'
            f'<path d="M20 36H44" stroke="{OL}" stroke-width="2" stroke-linecap="round"/><path d="M26 39H40" stroke="{OL}" stroke-width="2" stroke-linecap="round" opacity=".6"/>'
            f'<path d="M6 36L12 44" stroke="{OL}" stroke-width="1.8" opacity=".5"/></g>')


def puffs(x, y, n, spread, dur=1.6, size=6, t0=0):
    out = ""
    for i in range(n):
        out += (f'<circle cx="{f1(x - i * spread)}" cy="{f1(y + (i % 2) * 2)}" r="{f1(size + (i % 3) * 1.6)}" fill="{SMOKE}" '
                f'style="transform-origin:{f1(x - i * spread)}px {f1(y)}px;animation:puff {dur}s ease-out {t0 + i * dur / n:.2f}s infinite"/>')
    return out


def kerb(w, h, y=0, dur=1.2):
    """Vibreur rouge et blanc qui défile, bords sombres."""
    n = int(w / 18) + 4
    st = "".join(f'<path d="M{i * 18 - 18} {y + h}l6-{h}h12l-6 {h}z" fill="{RED if i % 2 else "#f6f7fb"}"/>' for i in range(n))
    return (f'<g clip-path="url(#kc)"><defs><clipPath id="kc"><rect y="{y}" width="{w}" height="{h}"/></clipPath></defs><g style="--d:-36px;animation:dash {dur}s linear infinite">{st}</g></g>'
            f'<path d="M0 {y}H{w}M0 {y + h}H{w}" stroke="{OL}" stroke-width="2"/><rect y="{y}" width="{w}" height="{h}" fill="url(#kb)"/>')


# ── décoration d'avatar : drapeau à damier de tissu sur mât chromé (haut gauche), portique de feux (haut droite), monoplace en bas
FRAME = KF + DF
FRAME += pole(-5, -14, 52, 2) + flag(-3, -11, 40, 27, n=8, amp=1.7, dur=2.4, ol=2.2)
FRAME += gantry(46, -18, 54, 16, 5, 3.4, .3, 4.2)
FRAME += f'<g {A("bob2", 1.2)}>' + puffs(18, 106, 3, 7, 1.2, 3.2) + car(20, 92, .62) + "</g>"
FRAME += star(110, 40, 3.6, "#fff", .4) + star(-12, 76, 3, YEL, 1.2)


# ── cadre de profil : vibreur rouge et blanc tout autour, casque entre deux drapeaux croisés en haut à gauche, petite monoplace en bas à droite
def kerb_tile(vertical):
    st = "".join(f'<path d="M{i * 24 - 12} 9l6-8h12l-6 8z" fill="{RED if i % 2 else "#f6f7fb"}"/>' for i in range(3))
    inner = f'{st}<rect width="48" height="9" fill="url(#kb)"/><path d="M0 .8H48M0 8.2H48" stroke="{OL}" stroke-width="1.6"/>'
    if vertical:
        return svg(DF + f'<g transform="translate(9 0) rotate(90)">{inner}</g>', "0 0 9 48")
    return svg(DF + inner, "0 0 48 9")


def crest():
    t = KF + DF
    t += f'<g transform="translate(24 78) rotate(-20)">' + pole(0, -62, 0, 1.4) + flag(1.4, -60, 36, 24, n=6, amp=1.3, dur=2.4, ol=1.8) + "</g>"
    t += f'<g transform="translate(64 78) rotate(-6)">' + pole(0, -64, 0, 1.4) + flag(1.4, -62, 34, 22, n=6, amp=1.3, dur=2.1, ol=1.8) + "</g>"
    t += helmet(16, 40, .95)
    return svg(t, "0 0 110 90")


def small_car():
    return svg(KF + DF + f'<g {A("bob2", 1.2)}>' + puffs(10, 40, 3, 6, 1.2, 3) + car(12, 14, .46) + "</g>"
               + f'<path d="M6 30h-12M2 24h-12" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".6" style="--d:-8px;animation:dash .7s linear infinite"/>', "0 0 80 50")


# ── effet de profil : le portique allume ses feux, la monoplace traverse avec traînées et fumée, puis damier discret
S_KF = ("<style>@keyframes calm{0%,60%{opacity:1}100%{opacity:.35}}@keyframes off4{0%,35%{opacity:1}100%{opacity:0}}@keyframes wash{from{opacity:0}to{opacity:1}}"
        "@keyframes go{0%{transform:translateX(-260px)}100%{transform:translateX(440px)}}"
        "@keyframes streak{0%{transform:translateX(-260px);opacity:0}15%{opacity:.9}85%{opacity:.9}100%{transform:translateX(400px);opacity:0}}"
        "@keyframes smk{0%{transform:scale(.3);opacity:0}15%{opacity:.7}100%{transform:scale(2.1) translateY(-14px);opacity:0}}"
        "@keyframes flagin{from{opacity:0}to{opacity:1}}@keyframes fadeo{0%,70%{opacity:1}100%{opacity:0}}</style>")
S = KF + S_KF + DF
S += f'<defs><radialGradient id="bg" cx=".5" cy="1" r="1"><stop offset="0" stop-color="{YEL}" stop-opacity=".55"/><stop offset=".55" stop-color="#ff6a00" stop-opacity=".2"/><stop offset="1" stop-color="#ff6a00" stop-opacity="0"/></radialGradient></defs>'
S += '<g style="animation:off4 4s ease-out forwards"><rect width="300" height="300" fill="url(#bg)" style="animation:wash 1s ease-out both"/></g><g>'
S += f'<g style="animation:fadeo 2.4s linear both">{gantry(65, 124, 170, 30, 5, 7, .25, 2.4, .35, False)}</g>'
for i, (yy, c, dl) in enumerate(((190, "#fff", 0), (204, YEL, .08), (218, "#fff", .04), (232, "#ffb347", .12), (180, YEL, .1))):
    S += f'<path d="M-180 {yy}h120" stroke="{c}" stroke-width="{4 - i % 2}" stroke-linecap="round" style="animation:streak 1.9s cubic-bezier(.5,0,.3,1) {2.5 + dl:.2f}s both"/>'
for i in range(6):
    x = 10 + i * 50
    S += f'<circle cx="{x}" cy="248" r="{14 + i % 3 * 3}" fill="{SMOKE}" style="transform-origin:{x}px 248px;animation:smk 1.3s ease-out {2.9 + i * .22:.2f}s both"/>'
S += '<g style="animation:go 1.9s cubic-bezier(.5,0,.3,1) 2.5s both">' + car(0, 184, 1.55) + "</g>"
S += '<g style="animation:flagin .8s ease-out 3.5s both"><g style="animation:calm 6s ease-out forwards">' + pole(254, 118, 300, 2.4) + flag(257, 122, 40, 27, n=7, amp=2, dur=2.4, ol=2.4) + "</g></g></g>"

# ── bandeau : grand prix de nuit, monoplace vedette au centre, portique de feux, tours d'éclairage, drapeaux à damier
B = KF + DF
B += (f'<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070a1f"/><stop offset=".55" stop-color="#2a1b5e"/><stop offset="1" stop-color="#ff8a3d"/></linearGradient>'
      f'<linearGradient id="road" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a3f58"/><stop offset="1" stop-color="#0e1018"/></linearGradient>'
      f'<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6c8" stop-opacity=".6"/><stop offset="1" stop-color="#fff6c8" stop-opacity="0"/></linearGradient></defs>')
B += '<rect width="800" height="240" fill="url(#sk)"/>'
for x in (190, 610):
    B += (f'<path d="M{x} 40L{x - 56} 190H{x + 56}Z" fill="url(#beam)" opacity=".5"/><rect x="{x - 3}" y="40" width="6" height="150" fill="#1b1e33" stroke="{OL}" stroke-width="2"/>'
          f'<rect x="{x - 17}" y="28" width="34" height="14" rx="4" fill="#272b45" stroke="{OL}" stroke-width="2.4"/>'
          + "".join(f'<circle cx="{x - 10 + i * 6.6}" cy="35" r="2.4" fill="#fff6c8" style="animation:pl {2 + i * .3}s ease-in-out {-i * .4}s infinite"/>' for i in range(4)))
B += f'<path d="M0 150Q120 126 260 140T560 134T800 146V196H0Z" fill="#0d0f1d" stroke="{OL}" stroke-width="2"/>'
B += "".join(f'<circle cx="{14 + i * 31 + (i * 7) % 9}" cy="{152 + (i * 5) % 16}" r="2" fill="{["#fff", YEL, "#ff8a8a", "#9fe8ff"][i % 4]}" style="animation:pl {1.6 + i % 5 * .4}s ease-in-out {-i * .3}s infinite"/>' for i in range(10))
B += f'<path d="M0 192H800V240H0Z" fill="url(#road)"/>' + kerb(800, 11, 190, 1.2)
B += '<path d="M0 226h800" stroke="#f6f7fb" stroke-width="2.6" stroke-dasharray="30 24" opacity=".4" style="--d:-54px;animation:dash 1s linear infinite"/>'
B += gantry(300, 14, 200, 36, 5, 8, .3, 4.6, .6)
for i in range(5):
    B += f'<path d="M{20 + i * 70} {206 + i % 3 * 8}h60" stroke="{["#fff", YEL][i % 2]}" stroke-width="3" stroke-linecap="round" opacity=".55" style="--d:-120px;animation:dash {.6 + i * .1}s linear infinite"/>'
B += f'<g {A("bob2", 1)}>' + puffs(240, 208, 4, 18, 1.3, 7) + car(232, 108, 2.6) + "</g>"
B += pole(46, 70, 214, 2.6) + flag(49, 74, 74, 49, n=6, amp=2.8, dur=2.6, ol=2.8)
B += pole(690, 70, 214, 2.6) + flag(693, 74, 74, 49, n=6, amp=2.8, dur=2.8, ol=2.8)

SLICE = "preserveAspectRatio='xMidYMid slice'"
KH, KV = kerb_tile(False), kerb_tile(True)
CSS = [
    f'.av.fr-po-damier::before{{inset:-20%;border-radius:0;border:0;background:{svg(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
    f'-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px {YEL}88) drop-shadow(0 2px 2px #000a)}}.av.fr-po-damier::after{{content:none}}',
    f'.pfr.pf-po-grille{{--kh:{KH};--kv:{KV};background:var(--kh) top left/48px 9px repeat-x,var(--kh) bottom left/48px 9px repeat-x,var(--kv) left top/9px 48px repeat-y,var(--kv) right top/9px 48px repeat-y;'
    f'box-shadow:inset 0 -26px 28px -24px {RED}66;filter:drop-shadow(0 0 4px {YEL}66)}}'
    f'.pfr.pf-po-grille::before{{inset:auto;top:6px;left:6px;width:112px;height:92px;background:{crest()} top left/100% 100% no-repeat}}'
    f'.pfr.pf-po-grille::after{{inset:auto;right:6px;bottom:8px;width:86px;height:54px;background:{small_car()} center/100% 100% no-repeat}}',
    f'.pfx-po-depart::before{{background:{svg(S, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-po-depart::after{{display:none}}',
    f'.banner.bn-po-circuit{{background:{svg(B, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    f'.nf-po-pole{{color:#fff7d6;text-shadow:0 0 3px {YEL},0 0 11px {YEL},0 0 22px #ff6a0099;animation:po-blink 6s linear infinite}}'
    '@keyframes po-blink{0%,92%,96%,100%{opacity:1}94%{opacity:.65}}@media (prefers-reduced-motion:reduce){.nf-po-pole{animation:none}}',
]


def cursor_car():
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 28 28">' + DF + '<g transform="rotate(-35 14 14)"><g transform="translate(-4.5 6)">'
            + car(0, 0, .26, spin=False, ol=5) + '</g></g></svg>')


def spr(inner):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">{DF}{inner}</svg>'


SP_CHK = spr(f'<rect x="3" y="3" width="18" height="18" rx="1.5" fill="#f6f7fb" stroke="{OL}" stroke-width="2"/>' + "".join(
    f'<rect x="{3 + c * 4.5}" y="{3 + r * 4.5}" width="4.5" height="4.5" fill="#0c0d12"/>' for r in range(4) for c in range(4) if (r + c) % 2))
SP_STREAK = spr(f'<path d="M2 12h20" stroke="{OL}" stroke-width="6.6" stroke-linecap="round"/><path d="M2 12h20" stroke="{YEL}" stroke-width="3.6" stroke-linecap="round"/><path d="M5 12h12" stroke="#fff" stroke-width="1.2" stroke-linecap="round"/>')
SP_SMOKE = spr(f'<defs><radialGradient id="g"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="{SMOKE}" stop-opacity="0"/></radialGradient></defs><circle cx="12" cy="12" r="11" fill="url(#g)"/>')
SP_LAMP = spr(f'<circle cx="12" cy="12" r="11" fill="{RED}" opacity=".35"/><circle cx="12" cy="12" r="7" fill="#080912" stroke="{OL}" stroke-width="2"/><circle cx="12" cy="12" r="5.2" fill="#ff2a22"/><circle cx="10.2" cy="10.2" r="1.6" fill="#fff" opacity=".85"/>')
SP_HELM = spr(helmet(2, 2, .38))

PACK = {
    "css": "\n".join(CSS),
    "curs": {"po-monoplace": [cursor_car(), 24, 6]},
    "trails": {"po-vitesse": {"sprites": [SP_STREAK, SP_CHK, SP_SMOKE, SP_LAMP, SP_HELM], "size": [8, 14], "vx": [-.3, .1], "vy": [-.15, .1], "life": [420, 750]}},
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
