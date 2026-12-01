"""Pack « Encre et acier » (collection samourai) : encre de Chine noir et blanc, rouge vif, kabuto, masque oni, katana, cerisiers. Écrit packs/ink-steel.js.

Créations originales (le masque oni est une créature du folklore, pas un personnage existant). Lancer : .venv/Scripts/python.exe tools/pack_ink_steel.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decorations import A, star, svg  # noqa: E402

INK, PAPER, RED, PINK, GOLD = "#14110f", "#f4efe6", "#d7263d", "#ffd9e2", "#e8c15a"


def sakura(x, y, s, rot=0, anim=""):
    """Fleur de cerisier à 5 pétales échancrés."""
    petals = "".join(f'<path transform="rotate({a})" d="M0 0C-5-3-5-10 0-8.5C5-10 5-3 0 0Z" fill="{PINK}" stroke="#c93a5a" stroke-width=".7"/>' for a in range(0, 360, 72))
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({s})"><g {anim}>{petals}<circle r="1.6" fill="{RED}"/></g></g>'


def petal(x, y, s, rot=0):
    return f'<path transform="translate({x} {y}) rotate({rot}) scale({s})" d="M0 0C-5-2-5-9 0-8C2-7 2-1 0 0Z M0 0C4-1 5-6 2-8" fill="{PINK}" stroke="#c93a5a" stroke-width=".7"/>'


def oni(x, y, s, glow=True):
    """Masque oni : visage rouge, deux cornes ivoire, sourcils en V, yeux dorés, crocs."""
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<path d="M-15-22L-27-42L-8-27ZM15-22L27-42L8-27Z" fill="{PAPER}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<path d="M-24-6Q-27-26 0-27Q27-26 24-6Q27 14 14 26Q0 32-14 26Q-27 14-24-6Z" fill="{RED}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
            '<path d="M-17-17Q-8-23 0-21" fill="none" stroke="#fff" stroke-width="2" opacity=".4" stroke-linecap="round"/>'
            f'<path d="M-21-11L-4-4M21-11L4-4" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
            '<ellipse cx="-11" cy="-1" rx="5.4" ry="3.4" fill="#ffd23f" stroke="#14110f" stroke-width="1"/><ellipse cx="11" cy="-1" rx="5.4" ry="3.4" fill="#ffd23f" stroke="#14110f" stroke-width="1"/>'
            '<ellipse cx="-11" cy="-1" rx="1.4" ry="3.2" fill="#14110f"/><ellipse cx="11" cy="-1" rx="1.4" ry="3.2" fill="#14110f"/>'
            '<path d="M-3.5 5L0 0L3.5 5Q0 8-3.5 5Z" fill="#9d1427"/><path d="M-22 7Q-17 8-14 13M22 7Q17 8 14 13" fill="none" stroke="#14110f" stroke-width="1.2" opacity=".55"/>'
            f'<path d="M-17 14Q0 24 17 14Q0 18-17 14Z" fill="{INK}"/>'
            f'<path d="M-13 15L-10 22L-7.5 16.5ZM13 15L10 22L7.5 16.5Z" fill="{PAPER}" stroke="{INK}" stroke-width=".8" stroke-linejoin="round"/></g>')


def katana(cx, cy, rot, s=1, shine=True):
    """Katana horizontal (pointe à gauche) puis tournée ; garde et poignée à manche rouge."""
    sh = (f'<path {A("tw", 3.2)} d="M-20-1.2L-8-1.2" stroke="#fff" stroke-width="1.2" stroke-linecap="round" fill="none"/>') if shine else ""
    return (f'<g transform="translate({cx} {cy}) rotate({rot}) scale({s})">'
            f'<path d="M-44 1Q-36-3.6 0-3.6H9V2.8H-2Q-30 3.6-44 1Z" fill="#f2f4f8" stroke="{INK}" stroke-width="1.1" stroke-linejoin="round"/>'
            '<path d="M-38 .6Q-24 1.6-6 1" fill="none" stroke="#aab4c6" stroke-width=".9"/>' + sh
            + f'<ellipse cx="11" cy="-.4" rx="2.8" ry="6.8" fill="{INK}" stroke="{GOLD}" stroke-width="1.3"/>'
            f'<path d="M13.5-3H34V3H13.5Z" fill="{INK}" stroke="{PAPER}" stroke-width="1"/>'
            f'<path d="M17-3L20 3M23-3L26 3M29-3L32 3M17 3L20-3M23 3L26-3M29 3L32-3" stroke="{RED}" stroke-width="1.3"/>'
            f'<circle cx="35" cy="0" r="3.2" fill="{RED}" stroke="{INK}" stroke-width="1"/></g>')


def kabuto():
    return (# cornes en croissant (maedate) et disque rouge
        f'<path d="M50-3Q40-20 20-24Q34-12 45 2Z" fill="{PAPER}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
        f'<path d="M50-3Q60-20 80-24Q66-12 55 2Z" fill="{PAPER}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
        f'<circle cx="50" cy="-10" r="6.5" fill="{RED}" stroke="{INK}" stroke-width="1.6"/><circle cx="48" cy="-12" r="2" fill="#fff" opacity=".5"/>'
        # calotte laquée noire à nervures, bandeau rouge
        f'<path d="M7 28Q4-8 50-9Q96-8 93 28Q50 14 7 28Z" fill="{INK}" stroke="{PAPER}" stroke-width="1.8" stroke-linejoin="round"/>'
        f'<path d="M50-8Q36 4 28 20M50-8Q50 4 50 16M50-8Q64 4 72 20M50-8Q22 2 15 22M50-8Q78 2 85 22" fill="none" stroke="#6b625a" stroke-width="1.1"/>'
        '<path d="M16-1Q30-7 46-8" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" opacity=".45"/>'
        f'<path d="M6 29Q50 14 94 29" fill="none" stroke="{RED}" stroke-width="3.6" stroke-linecap="round"/>'
        f'<circle cx="50" cy="20" r="2.4" fill="{GOLD}" stroke="{INK}" stroke-width=".8"/>'
        # rabats de nuque retroussés
        f'<g {A("sway", 4, "10px 28px", 0, "infinite alternate")}><path d="M12 26Q-8 22-10 46Q4 40 15 36Z" fill="{INK}" stroke="{PAPER}" stroke-width="1.6" stroke-linejoin="round"/>'
        f'<path d="M-10 46Q4 40 15 36" fill="none" stroke="{RED}" stroke-width="2.4" stroke-linecap="round"/></g>'
        f'<g {A("sway", 4, "90px 28px", 1.5, "infinite alternate")}><path d="M88 26Q108 22 110 46Q96 40 85 36Z" fill="{INK}" stroke="{PAPER}" stroke-width="1.6" stroke-linejoin="round"/>'
        f'<path d="M110 46Q96 40 85 36" fill="none" stroke="{RED}" stroke-width="2.4" stroke-linecap="round"/></g>')


def faller(inner, x, dur, delay, h=130, y=0):
    return f'<g transform="translate({x} {y})"><g style="--h:{h}px;animation:fall {dur}s linear {-delay}s infinite">{inner}</g></g>'


# ── Décoration d'avatar : kabuto sur le haut, katana posé en tangente en bas à droite, soleil rouge, pinceau, pétales
FRAME = (f'<circle {A("glow", 4)} cx="102" cy="-4" r="13" fill="{RED}" stroke="{INK}" stroke-width="1.4"/><circle cx="98" cy="-8" r="3.4" fill="#fff" opacity=".35"/>'
         f'<path d="M31 106A58 58 0 0 1 -7 42" fill="none" stroke="{PAPER}" stroke-width="6.5" stroke-linecap="round" opacity=".9"/>'
         f'<path d="M31 106A58 58 0 0 1 -7 42" fill="none" stroke="{INK}" stroke-width="4.2" stroke-linecap="round"/>'
         f'<path d="M31 106A58 58 0 0 1 -7 42" fill="none" stroke="{PAPER}" stroke-width=".8" stroke-dasharray="3 6 1 5" opacity=".5"/>'
         + f'<g {A("bob", 3.6)}>' + katana(93, 93, -45, 1.2) + "</g>"
         + sakura(100, 100, .9, 20, A("spin", 40, None, 0, "infinite", "linear").replace('style="', 'style="transform-origin:0 0;')) + sakura(76, 114, .7, -30)
         + sakura(-4, 98, .8, 10) + faller(petal(0, 0, 1.1, 20), 106, 7, 1, 120, 14) + faller(petal(0, 0, .9, -30), 90, 9, 5, 120, 30)
         + kabuto()
         + star(-12, 30, 3.6, "#fff", .6) + star(112, 100, 3, "#fff", 1.5))

# ── Cadre de profil
BRANCH = (f'<path d="M-4 52Q30 44 62 8" fill="none" stroke="{PAPER}" stroke-width="5.4" stroke-linecap="round"/>'
          f'<path d="M-4 52Q30 44 62 8" fill="none" stroke="{INK}" stroke-width="3.6" stroke-linecap="round"/>'
          f'<path d="M26 40Q34 54 30 66M44 22Q58 26 66 38" fill="none" stroke="{INK}" stroke-width="2" stroke-linecap="round"/>')
TOPL = (f'<circle cx="60" cy="40" r="19" fill="{RED}" stroke="{INK}" stroke-width="2"/><path d="M48 33Q56 27 66 30" fill="none" stroke="#fff" stroke-width="3" opacity=".3" stroke-linecap="round"/>'
        f'<path d="M0 60Q30 40 92 52" fill="none" stroke="{PAPER}" stroke-width="9" stroke-linecap="round" opacity=".9"/>'
        f'<path d="M0 60Q30 40 92 52" fill="none" stroke="{INK}" stroke-width="6.5" stroke-linecap="round"/>'
        f'<path d="M12 56Q40 44 80 52" fill="none" stroke="{PAPER}" stroke-width=".8" stroke-dasharray="4 6" opacity=".55"/>'
        + BRANCH + sakura(18, 48, 1.3, 10) + sakura(38, 34, 1.1, 40) + sakura(56, 14, 1.3, -20) + sakura(30, 66, 1.0, 70) + sakura(66, 40, .9, 0)
        + faller(petal(0, 0, 1, 10), 74, 8, 2, 70, 24))
TOPR = (f'<path d="M50 -2V18" stroke="{RED}" stroke-width="2.4"/><circle cx="50" cy="19" r="2.6" fill="{GOLD}" stroke="{INK}" stroke-width=".8"/>'
        + f'<g {A("sway", 4.4, "50px 18px", 0, "infinite alternate")}>' + oni(50, 56, 1.15) + '</g>'
        + sakura(86, 20, 1.0, 20) + sakura(18, 22, .8, -30) + sakura(92, 40, .7, 50))
BOTR = (sakura(60, 54, .9, 20) + sakura(40, 62, .7, -40) + petal(74, 62, 1, 60) + petal(26, 66, .9, -20)
        + f'<path d="M20 70Q50 64 84 70" fill="none" stroke="{PAPER}" stroke-width="4" stroke-linecap="round" opacity=".55"/><path d="M20 70Q50 64 84 70" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>')

# ── Effet de profil : papier qui s'étale, soleil rouge, coup de pinceau, éclair de lame, pétales, encre discrète
SCENE_KF = ("<style>@keyframes calm{0%,50%{opacity:1}100%{opacity:.26}}"
            "@keyframes spread{from{transform:scale(0);opacity:0}30%{opacity:1}to{transform:scale(1);opacity:1}}"
            "@keyframes rise{from{transform:scale(0)}to{transform:scale(1)}}"
            "@keyframes draw{from{stroke-dashoffset:var(--l)}to{stroke-dashoffset:0}}"
            "@keyframes flash{0%{opacity:0}12%{opacity:1}100%{opacity:0}}"
            "@keyframes slash{from{stroke-dashoffset:420;opacity:1}60%{opacity:1}to{stroke-dashoffset:0;opacity:.9}}"
            "@keyframes gone{0%,45%{opacity:1}100%{opacity:.3}}"
            "@keyframes drop{0%{transform:translate(0,-30px) rotate(0);opacity:0}12%{opacity:1}100%{transform:translate(var(--dx),var(--h)) rotate(400deg);opacity:0}}"
            "@keyframes rest{0%{transform:translate(var(--dx),-260px) rotate(120deg);opacity:0}25%{opacity:1}100%{transform:none;opacity:.65}}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
PAPER_BLOB = "M150 78C196 60 252 92 262 144C276 196 234 252 176 258C120 268 54 238 46 184C38 134 96 96 150 78Z"
STROKE1 = "M12 238Q80 180 150 196T290 130"
SCENE = ('<defs><radialGradient id="pg" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#fffaf0"/><stop offset="1" stop-color="#e5dccb"/></radialGradient>'
         '<filter id="gw" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter></defs>' + SCENE_KF
         + '<g style="animation:calm 6s ease-out forwards"><g transform="translate(20 -62) scale(.88)">'
         + f'<g style="transform-origin:150px 168px;animation:spread 1.3s cubic-bezier(.2,.9,.3,1) both"><path d="{PAPER_BLOB}" fill="url(#pg)" stroke="{INK}" stroke-width="2"/>'
         + f'<path d="M70 120Q90 100 120 98M214 220Q190 240 160 244" fill="none" stroke="{INK}" stroke-width="1.2" opacity=".35"/></g>'
         + f'<g style="transform-origin:206px 108px;animation:rise .9s cubic-bezier(.2,1.4,.4,1) .8s both"><circle cx="206" cy="108" r="46" fill="{RED}" stroke="{INK}" stroke-width="2"/>'
         + '<path d="M180 92Q196 78 220 82" fill="none" stroke="#fff" stroke-width="4" opacity=".3" stroke-linecap="round"/></g>'
         + f'<g style="animation:gone 6s ease-out both"><path d="{STROKE1}" fill="none" stroke="{INK}" stroke-width="18" stroke-linecap="round" stroke-dasharray="360" style="--l:360;animation:draw .9s cubic-bezier(.5,0,.3,1) 1.5s both"/>'
         + f'<path d="M30 226Q90 188 150 200T272 142" fill="none" stroke="{PAPER}" stroke-width="1.4" stroke-dasharray="360" opacity=".55" style="--l:360;animation:draw .9s cubic-bezier(.5,0,.3,1) 1.55s both"/>'
         + f'<g style="transform-origin:96px 100px;animation:rise .7s cubic-bezier(.2,1.4,.4,1) 1.9s both"><circle cx="76" cy="84" r="5" fill="{INK}"/><circle cx="104" cy="74" r="3" fill="{INK}"/><circle cx="62" cy="108" r="2.4" fill="{INK}"/></g></g></g>'
         + f'<path d="M-10 250L310 40" stroke="#ff9aa8" stroke-width="9" stroke-linecap="round" fill="none" filter="url(#gw)" stroke-dasharray="420" style="animation:slash .5s cubic-bezier(.6,0,.2,1) 2.35s both,flash 1.2s ease-out 2.4s both"/>'
         + f'<path d="M-10 250L310 40" stroke="#fff" stroke-width="3.2" stroke-linecap="round" fill="none" stroke-dasharray="420" style="animation:slash .5s cubic-bezier(.6,0,.2,1) 2.35s both,flash 1.2s ease-out 2.4s both"/>'
         + f'<path d="M-10 250L310 40" stroke="{RED}" stroke-width="1.8" fill="none" stroke-dasharray="420" opacity="0" style="animation:flash 3.4s ease-out 2.6s both"/></g>'
         + "".join(f'<g transform="translate({x} 0)"><g style="--h:{300 + i * 8}px;--dx:{dx}px;animation:drop {3.2 + (i % 3) * .5}s ease-in {2.6 + i * .17:.2f}s both">'
                   + petal(0, 0, 1.4 + (i % 3) * .2, i * 40) + '</g></g>' for i, (x, dx) in enumerate(((30, 40), (80, -30), (130, 50), (180, -40), (230, 30), (270, -50), (55, 30), (110, -20), (160, 40), (210, -30), (250, 20), (15, 50))))
         + "".join(f'<g transform="translate({x} {y})"><g style="--dx:{dx}px;animation:rest 1.6s cubic-bezier(.3,.8,.4,1) {4.2 + i * .25:.2f}s both">{sakura(0, 0, s, r)}</g></g>'
                   for i, (x, y, s, r, dx) in enumerate(((286, 26, 1.1, 20, 20), (270, 270, 1.2, -30, -20), (22, 22, 1.0, 40, 20), (290, 286, .9, 70, 10), (246, 292, .8, 10, -10), (12, 150, .8, -20, 10)))))

# ── Bandeau : papier de riz, grand soleil rouge, montagnes à l'encre, katana qui brille, masque oni et kabuto sur les côtés
BANNER_KF = ("<style>@keyframes shine{0%,100%{opacity:.15}50%{opacity:1}}@keyframes sunp{0%,100%{transform:scale(1)}50%{transform:scale(1.03)}}</style>")


def mountain(pts, fill, op=1):
    return f'<path d="{pts}" fill="{fill}" opacity="{op}"/>'


def pine(x, y, s):
    return (f'<g transform="translate({x} {y}) scale({s})"><path d="M0-40L10-26H4L14-12H6L18 2H-18L-6-12H-14L-4-26H-10Z" fill="{INK}"/><rect x="-1.6" y="2" width="3.2" height="8" fill="{INK}"/></g>')


BANNER = ('<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6f0e4"/><stop offset="1" stop-color="#e1d6c0"/></linearGradient>'
          '<radialGradient id="sunh" cx=".5" cy=".5" r=".5"><stop offset=".6" stop-color="#d7263d" stop-opacity=".35"/><stop offset="1" stop-color="#d7263d" stop-opacity="0"/></radialGradient></defs>' + BANNER_KF
          + '<rect width="800" height="240" fill="url(#bg)"/>'
          + '<g opacity=".18">' + "".join(f'<path d="M0 {y}Q200 {y - 8} 400 {y}T800 {y}" stroke="{INK}" stroke-width=".8" fill="none"/>' for y in range(30, 200, 22)) + '</g>'
          + '<circle cx="400" cy="108" r="104" fill="url(#sunh)"/>'
          + f'<g style="transform-origin:400px 108px;animation:sunp 5s ease-in-out infinite"><circle cx="400" cy="108" r="74" fill="{RED}" stroke="{INK}" stroke-width="2.4"/>'
          + '<path d="M350 84Q374 56 410 56" fill="none" stroke="#fff" stroke-width="6" opacity=".28" stroke-linecap="round"/></g>'
          + mountain("M0 170L60 118L96 142L150 92L214 150L262 128L330 176V240H0Z", INK, .85) + mountain("M470 176L536 122L590 150L650 96L712 144L760 120L800 150V240H470Z", INK, .85)
          + mountain("M0 196L90 160L170 186L260 168L340 200L420 182L520 204L640 176L720 198L800 184V240H0Z", "#2b2622")
          + f'<path d="M0 214Q200 196 400 212T800 206V240H0Z" fill="{INK}"/>'
          + pine(40, 206, 1.5) + pine(88, 212, 1.1) + pine(752, 206, 1.5) + pine(706, 212, 1.15)
          # coup de pinceau
          + f'<path d="M168 214Q300 190 400 200T640 190" fill="none" stroke="{RED}" stroke-width="3" stroke-linecap="round" opacity=".85"/>'
          # katana en travers devant le soleil
          + katana(400, 128, -24, 3.1)
          + f'<g {A("shine", 3.6)}><path d="M342 158L358 150M380 140L396 132" stroke="#fff" stroke-width="2" stroke-linecap="round"/></g>'
          + f'<g transform="translate(110 70) scale(1.1)">{kabuto()}</g>'
          + f'<g transform="translate(686 120)"><path d="M-34 -2H34M-30 -14Q0 -22 30 -14" stroke="{INK}" stroke-width="7" stroke-linecap="round" fill="none"/><path d="M-30 -14Q0 -22 30 -14M-34 -2H34" stroke="{RED}" stroke-width="4" stroke-linecap="round" fill="none"/>'
          f'<path d="M-24 -12V50M24 -12V50" stroke="{INK}" stroke-width="8"/><path d="M-24 -12V50M24 -12V50" stroke="{RED}" stroke-width="4.6"/></g>'
          # branches de cerisier dans les coins hauts + pétales
          + f'<path d="M-4 36Q70 38 128 6" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/><path d="M804 30Q730 34 680 -4" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
          + "".join(sakura(x, y, s, r) for x, y, s, r in ((30, 34, 1.6, 10), (70, 36, 1.4, 40), (110, 18, 1.5, -20), (88, 50, 1.1, 70), (770, 30, 1.6, 20), (726, 30, 1.4, -30), (690, 8, 1.4, 50), (746, 52, 1.1, 0)))
          + "".join(faller(petal(0, 0, 1.5 + (i % 3) * .3, i * 50), x, d, dl, 230, 0) for i, (x, d, dl) in enumerate(((60, 9, 0), (130, 11, 4), (210, 8, 7), (300, 12, 2), (360, 10, 8), (440, 9, 5), (500, 11, 1), (560, 8, 9), (620, 12, 3), (720, 10, 6), (780, 9, 10)))))

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    f'.av.fr-sa-kabuto::before{{inset:-20%;border-radius:0;border:0;background:{svg(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;'
    '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 4px #d7263d66) drop-shadow(0 2px 3px #0008)}.fr-sa-kabuto::after{content:none}',
    f'.pfr.pf-sa-oni{{box-shadow:inset 0 0 0 2px {PAPER}cc,inset 0 0 0 4px {INK},inset 0 0 0 5px {RED};background:none}}'
    f'.pfr.pf-sa-oni::before{{background:{svg(TOPL, "-6 -2 100 80")} top 4px left 4px/112px 90px no-repeat}}'
    f'.pfr.pf-sa-oni::after{{background:{svg(TOPR, "0 -2 100 100")} top 0 right 4px/100px 100px no-repeat,{svg(BOTR, "10 40 90 40")} bottom 4px right 6px/96px 43px no-repeat}}',
    f'.pfx-sa-eclair::before{{background:{svg(SCENE, "0 0 300 300", "preserveAspectRatio='xMidYMax slice'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-sa-eclair::after{{display:none}}',
    f'.banner.bn-sa-encre{{background:{svg(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    f'.nf-sa-lame{{color:#fff;text-shadow:0 0 2px {RED},0 0 9px {RED},0 0 18px #d7263d99}}',
]
CURSOR = (f'<g transform="rotate(-45 14 14) translate(22 14) scale(.62)"><path d="M-44 1Q-36-3.6 0-3.6H9V2.8H-2Q-30 3.6-44 1Z" fill="#f2f4f8" stroke="#14110f" stroke-width="1.6" stroke-linejoin="round"/>'
          '<ellipse cx="11" cy="-.4" rx="2.8" ry="6.8" fill="#14110f" stroke="#e8c15a" stroke-width="1.6"/><path d="M13.5-3H34V3H13.5Z" fill="#14110f" stroke="#f4efe6" stroke-width="1.4"/>'
          '<path d="M17-3L20 3M23-3L26 3M29-3L32 3" stroke="#d7263d" stroke-width="1.8"/><circle cx="35" cy="0" r="3.2" fill="#d7263d" stroke="#14110f" stroke-width="1.4"/></g>')
PETAL_SPRITE = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-8 -10 16 14"><path d="M0 0C-5-2-5-9 0-8C2-7 2-1 0 0Z M0 0C4-1 5-6 2-8" fill="COL" stroke="#c93a5a" stroke-width=".7"/></svg>')
INK_DOT = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><defs><radialGradient id="g"><stop offset=".5" stop-color="#f4efe6"/><stop offset="1" stop-color="#d7263d"/></radialGradient></defs><circle cx="10" cy="10" r="8" fill="url(#g)" stroke="#14110f" stroke-width="1.4"/></svg>')
PACK = {
    "css": "\n".join(CSS),
    "curs": {"sa-katana": [CURSOR, 2, 2]},
    "trails": {"sa-petales": {"sprites": [PETAL_SPRITE.replace("COL", c) for c in (PINK, "#ffffff", "#ffb3c4")] + [INK_DOT],
                              "size": [8, 14], "vx": [-.25, .25], "vy": [.05, .3], "life": [650, 1100]}},
    "labels": {"frame": [["sa-kabuto", "Kabuto"]], "pframe": [["sa-oni", "Masque oni"]],
               "effect": [["sa-eclair", "Éclair de lame"]], "banner": [["sa-encre", "Soleil d'encre"]],
               "name": [["sa-lame", "Lame rouge"]], "cur": [["sa-katana", "Katana"]], "trail": [["sa-petales", "Pétales de cerisier"]]},
    "packs": {"ink-steel": ["Encre et acier", "Encre de Chine, kabuto, masque oni, katana et cerisiers."]},
    "hero": {"samourai": ["bn-sa-encre", "Nouveau"]},
    "en": {"Kabuto": "Kabuto", "Masque oni": "Oni mask", "Éclair de lame": "Blade flash", "Soleil d'encre": "Ink sun", "Lame rouge": "Red blade",
           "Katana": "Katana", "Pétales de cerisier": "Cherry petals", "Nouveau": "New",
           "Encre de Chine, kabuto, masque oni, katana et cerisiers.": "India ink, kabuto helmet, oni mask, katana and cherry blossoms."},
}

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packs", "ink-steel.js")
    with open(out, "w", encoding="utf-8") as f:
        f.write("// Généré par tools/pack_ink_steel.py : ne pas modifier à la main.\nxmAdd(" + json.dumps(PACK, ensure_ascii=False) + ");\n")
    print(out, os.path.getsize(out), "octets")
