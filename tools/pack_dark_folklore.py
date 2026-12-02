"""Pack « Folklore sombre » v2 (collection Folklore) : ailes de phalène en dentelle, couronne de fleurs de lune, forêt hantée, feux follets.
Écrit packs/dark-folklore.js. Créations originales. Lancer : .venv/Scripts/python.exe tools/pack_dark_folklore.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2kit_p4 import A, P, dd, hi, lg, mir, rg, sv as _sv, use, write  # noqa: E402
from decorations import star  # noqa: E402

OL, TEAL = "#122431", "#4df5d8"
STYLE = ('@keyframes gone{0%,55%{opacity:1}100%{opacity:0}}@keyframes wf{0%,100%{transform:rotate(0)}50%{transform:rotate(-6deg)}}'
         '@keyframes rise{from{transform:translateY(120px)}to{transform:none}}'
         '@keyframes calm{0%,60%{opacity:1}100%{opacity:.3}}'
         '@keyframes pop{from{transform:scale(0);opacity:0}60%{opacity:1}to{transform:scale(1);opacity:1}}'
         '@keyframes orbit{from{transform:rotate(0)}to{transform:rotate(540deg)}}'
         '@keyframes cross{0%{transform:translateX(-90px)}100%{transform:translateX(400px)}}'
         '@keyframes mbob{0%{transform:translateY(0)}100%{transform:translateY(-60px)}}'
         '@keyframes lightson{from{opacity:0}to{opacity:1}}'
         '@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}'
         '@keyframes slide{from{transform:translateX(-50px)}to{transform:translateX(50px)}}'
         '@keyframes fl{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.55)}}')


def sv(inner, vb, extra=""):
    return _sv(inner, vb, DEFS, STYLE, extra)


def pol(a, r, cx=50, cy=50):
    t = math.radians(a)
    return cx + r * math.sin(t), cy - r * math.cos(t)


def _wisp(x, y, r=3.2, d=0, dur=3.2):
    """Feu follet : halo, goutte turquoise épaisse à contour sombre, cœur blanc, queue de lueurs."""
    f = f"M0 {-1.9*r:.1f}C{.8*r:.1f} {-.9*r:.1f} {1.15*r:.1f} {.3*r:.1f} 0 {1.15*r:.1f}C{-1.15*r:.1f} {.3*r:.1f} {-.8*r:.1f} {-.9*r:.1f} 0 {-1.9*r:.1f}Z"
    return (f'<g transform="translate({x:.1f} {y:.1f})"><g {A("bob", dur, delay=d)}><circle r="{r*3.4:.1f}" fill="url(#wg)" {A("glow", dur*.7, delay=d)}/>'
            + P(f, "url(#wfg)", "#0a3d44", max(r * .42, 1)) + f'<ellipse cx="{-r*.2:.1f}" cy="{r*.05:.1f}" rx="{r*.32:.1f}" ry="{r*.6:.1f}" fill="#fff" opacity=".95"/>'
            f'<circle cx="{r*.55:.1f}" cy="{r*2.3:.1f}" r="{r*.3:.1f}" fill="#9ffbee" opacity=".8"/><circle cx="{-r*.4:.1f}" cy="{r*3.1:.1f}" r="{r*.2:.1f}" fill="#9ffbee" opacity=".55"/></g></g>')


def _lwing():
    """Aile gauche de phalène (attache en 5,52), bord festonné, nervures, dentelle de perles, yeux turquoise."""
    fore = "M5 44C2 28-6 16-17 8Q-19 15-21 20Q-24 27-21 32Q-25 40-20 45Q-22 53-15 57Q-7 60 4 58Z"
    hind = "M4 57Q-7 57-14 63Q-19 70-15 76Q-17 85-9 88Q-1 92 6 86Q13 80 9 70Z"
    return (P(hind, "url(#swg)", OL, 3) + P(fore, "url(#swg)", OL, 3)
            + f'<g transform="translate(5 52) scale(.8) translate(-5 -52)"><path d="{fore}{hind}" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray=".1 4" stroke-linecap="round" opacity=".95"/></g>'
            + '<path d="M5 50L-12 14M5 51L-17 28M5 52L-17 42M5 54L-12 56M5 58L-12 68M5 59L-9 84" stroke="#5f7690" stroke-width="1.2" fill="none" stroke-linecap="round" opacity=".85"/>'
            + hi("M-3 18Q-12 20-16 30", "#fff", 2) + hi("M-5 66Q-11 70-10 78", "#fff", 1.6)
            + '<circle cx="-9" cy="30" r="5" fill="#0d2f38" stroke="#122431" stroke-width="1.8"/><circle cx="-9" cy="30" r="2.9" fill="#4df5d8"/><circle cx="-10" cy="29" r="1.1" fill="#fff"/>'
            + '<circle cx="-5" cy="76" r="3.6" fill="#0d2f38" stroke="#122431" stroke-width="1.6"/><circle cx="-5" cy="76" r="2" fill="#4df5d8"/><circle cx="-5.8" cy="75.3" r=".8" fill="#fff"/>')


def _leaf(x, y, a, s=1):
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({a}) scale({s})">' + P("M0 0C4-8 14-8 19 0C14 8 4 8 0 0Z", "url(#lfg)", OL, 2.4)
            + hi("M3 -1Q9-4 15 -1", "#c9ffe9", 1.2, .8) + "</g>")


def _flower(x, y, s=1, d=0, rot=0):
    """Fleur de lune : 5 pétales épais, ombre lilas, cœur doré, lueur."""
    pet = "".join(f'<g transform="rotate({a})">' + P("M0 -2C-6 -6-6 -14 0 -16C6 -14 6 -6 0 -2Z", "url(#flg)", OL, 2.2)
                  + '<path d="M0-4C3-6 3-11 0-13" fill="none" stroke="#b6aee6" stroke-width="1.6" stroke-linecap="round"/></g>' for a in range(0, 360, 72))
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot}) scale({s})"><circle r="19" fill="url(#wg)" {A("glow", 3.4, delay=d)}/>{pet}'
            f'<circle r="4" fill="#ffd96a" stroke="{OL}" stroke-width="1.8"/><circle cx="-1.2" cy="-1.2" r="1.3" fill="#fff"/></g>')


DEFS = dd(lg("swg", "#f8fbff", "#c5d3e2", "#8397b0", x2=1, y2=.35), lg("lfg", "#5fd1a8", "#1f6a60"), lg("flg", "#ffffff", "#d9d2f7"), lg("wfg", "#f2fffd", "#2fe3c6"),
          lg("skg", "#04101a", "#0d2c36", "#235a58"), rg("wg", (TEAL, .7), (TEAL, .25), (TEAL, 0)), rg("mist", ("#9fe8dc", .45), ("#9fe8dc", 0)),
          rg("moon", ("#eaf6ff", .6), ("#eaf6ff", 0)),
          '<g id="wi">' + _wisp(0, 0, 3) + "</g>", '<g id="lw">' + _lwing() + "</g>", '<g id="lef">' + _leaf(0, 0, 0, 1) + "</g>", '<g id="fw">' + _flower(0, 0, 1, 0, 0) + "</g>")


def wisp(x, y, r=3.2, d=0, dur=3.2):
    return use("wi", x, y, r / 3)


def lwing():
    return use("lw")


def leaf(x, y, a, s=1):
    return use("lef", x, y, s, a)


def flower(x, y, s=1, d=0, rot=0):
    return use("fw", x, y, s, rot)



def vine_arc(a0, a1, r=54, n=6):
    pts = [pol(a0 + (a1 - a0) * i / n, r + (2.5 if i % 2 else -1.5)) for i in range(n + 1)]
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}" + "".join(f"Q{pts[i][0]:.1f} {pts[i][1]:.1f} {(pts[i][0]+pts[i+1][0])/2:.1f} {(pts[i][1]+pts[i+1][1])/2:.1f}" for i in range(1, n)) + f"T{pts[-1][0]:.1f} {pts[-1][1]:.1f}"
    out = f'<path d="{d}" fill="none" stroke="{OL}" stroke-width="5" stroke-linecap="round"/><path d="{d}" fill="none" stroke="#2f8a72" stroke-width="2" stroke-linecap="round"/>'
    for i in range(1, n):
        x, y = pts[i]
        ang = math.degrees(math.atan2(y - 50, x - 50)) + (-50 if i % 2 else 50)
        out += leaf(x, y, ang, .62)
    return out, pts


# ── Avatar : grandes ailes de phalène en dentelle sur les côtés + couronne de fleurs de lune en haut + feux follets
vines, VP = vine_arc(-62, 62, 55, 8)
FRAME = ('<g transform="translate(5 52) scale(.88) translate(-5 -52)">' + f'<g {A("wf", 4.5, "5px 52px")}>' + lwing() + "</g></g>" + mir('<g transform="translate(5 52) scale(.88) translate(-5 -52)">' + f'<g {A("wf", 4.5, "5px 52px", 1.4)}>' + lwing() + "</g></g>")
         + vines + flower(*VP[1], .56, 0, -40) + flower(*VP[7], .56, 1, 40) + flower(*VP[2], .5, .6, -20) + flower(*VP[6], .5, 1.6, 20) + flower(50, -4, .9, .8)
         + wisp(-14, 12, 3.4) + wisp(114, 16, 3, 1.1) + wisp(92, 108, 3.4, .5) + wisp(4, 106, 2.4, 1.7)
         + star(112, 52, 2.2, "#c9fff6", .3, 3) + star(-12, 56, 2, "#c9fff6", 1.3, 3))

# ── Cadre de profil : bordure de lianes épineuses, de feuilles et de fleurs de lune (9 tranches), grande phalène en haut, bouquet en bas à droite
TILE = ('<path d="M0 12Q7.5 4 15 12T30 12T45 12T60 12T75 12T90 12" fill="none" stroke="#06151b" stroke-width="6" stroke-linecap="round"/>'
        '<path d="M0 12Q7.5 4 15 12T30 12T45 12T60 12T75 12T90 12" fill="none" stroke="#2c8a74" stroke-width="2.6" stroke-linecap="round"/>'
        '<path d="M0 11.5Q7.5 3.5 15 11.5T30 11.5T45 11.5T60 11.5T75 11.5T90 11.5" fill="none" stroke="#7ff7e4" stroke-width=".9" stroke-linecap="round" opacity=".8"/>'
        '<path d="M6 6L8 1M21 17L19 22M36 6L38 1M51 17L49 22M66 6L68 1M81 17L79 22" stroke="#06151b" stroke-width="2.6" stroke-linecap="round"/>')


def border_svg():
    """Image 90×90 : coins 30×30 et bords qui se répètent (vignes sur les quatre côtés)."""
    s = ""
    for rot in (0, 90, 180, 270):
        s += f'<g transform="rotate({rot} 45 45)">' + TILE + "".join(leaf(x, y, a, .55) for x, y, a in ((10, 5, -150), (25, 18, 40), (40, 6, -140), (55, 18, 30), (70, 6, -150), (85, 18, 50))) + "</g>"
    return s + "".join(flower(x, y, .5, i * .6, i * 30) for i, (x, y) in enumerate(((15, 12), (75, 12), (12, 75), (78, 78))))


BORDER = sv(border_svg(), "0 0 90 90", 'width="90" height="90"')
TOPMOTH = ('<g transform="scale(1.9 .62) translate(-5 -50)">' + f'<g {A("wf", 4, "5px 52px")}>' + lwing() + "</g>"
           + mir(f'<g {A("wf", 4, "5px 52px", 1.4)}>' + lwing() + "</g>", 10) + "</g>"
           + P("M0 -10C-4 0-4 16 0 30C4 16 4 0 0 -10Z", "#c9d6e4", OL, 2.4) + P("M0 -22a5.5 6 0 1 0 .1 0Z", "#f4f8fc", OL, 2.4) + '<circle cx="-2" cy="-17" r="1.3" fill="#4df5d8"/><circle cx="2" cy="-17" r="1.3" fill="#4df5d8"/>'
           + f'<path d="M-2 -25C-6 -32-14 -33-19 -29M2 -25C6 -32 14 -33 19 -29" fill="none" stroke="{OL}" stroke-width="3.6" stroke-linecap="round"/><path d="M-2 -25C-6 -32-14 -33-19 -29M2 -25C6 -32 14 -33 19 -29" fill="none" stroke="#dbe7f2" stroke-width="1.4" stroke-linecap="round"/>')
BOUQUET = (leaf(14, 56, -20, 1.1) + leaf(44, 60, -165, 1.1) + leaf(30, 30, -70, .9) + flower(30, 44, 1.3, 0, 10) + flower(58, 56, 1, .8, 30) + flower(12, 62, .8, 1.5, -20) + wisp(70, 24, 4, .5) + wisp(8, 30, 2.8, 1.2))
FRAME_CSS = '-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 0 5px #4df5d877) drop-shadow(0 3px 3px #000b)'


# ── Effet de profil : forêt hantée (troncs épais, lune, brume), feux follets qui montent puis orbitent, phalène qui traverse
def tree(x, h, lean, d, w=14, shade="#0b1d26"):
    top = 304 - h
    t = (f'<path d="M{x-w} 306Q{x-w*.35+lean*.3:.0f} {304-h*.5:.0f} {x+lean-w*.35:.0f} {top}L{x+lean+w*.35:.0f} {top}Q{x+w*.5+lean*.3:.0f} {304-h*.5:.0f} {x+w} 306Z" '
         f'fill="{shade}" stroke="{OL}" stroke-width="3" stroke-linejoin="round"/>'
         f'<path d="M{x-w*.55:.0f} 300Q{x-w*.1+lean*.3:.0f} {304-h*.5:.0f} {x+lean-w*.25:.0f} {top+6}" fill="none" stroke="#4df5d8" stroke-width="1.6" stroke-linecap="round" opacity=".55"/>')
    for k, sd in ((.5, 1), (.66, -1), (.82, 1)):
        bx, by = x + lean * k, 304 - h * k
        t += (f'<path d="M{bx:.0f} {by:.0f}q{sd*16} -6 {sd*30} -30" fill="none" stroke="{OL}" stroke-width="{7-k*4:.1f}" stroke-linecap="round"/>'
              f'<path d="M{bx:.0f} {by:.0f}q{sd*16} -6 {sd*30} -30" fill="none" stroke="{shade}" stroke-width="{4-k*2:.1f}" stroke-linecap="round"/>'
              f'<path d="M{bx+sd*22:.0f} {by-20:.0f}q{sd*3} 22 0 44" fill="none" stroke="#1f6a60" stroke-width="2" opacity=".8"/>')
    return f'<g style="transform-origin:{x}px 304px;animation:grow 1.4s cubic-bezier(.2,.9,.3,1) {d}s both">{t}</g>'


ORBIT = [(150 + 90 * math.cos(math.radians(a)), 135 + 80 * math.sin(math.radians(a)), r) for a, r in ((-90, 9), (-18, 8), (54, 9.4), (126, 7.6), (198, 8.6))]
SCENE = ('<g style="animation:gone 4.2s ease-out forwards">'
         '<rect width="300" height="300" fill="url(#wg)" opacity=".2" style="animation:lightson 1.6s ease-out both"/>'
         '<g style="animation:lightson 1.4s ease-out both"><circle cx="232" cy="60" r="62" fill="url(#moon)"/><circle cx="232" cy="60" r="28" fill="#eaf4ff" stroke="#9cc3dd" stroke-width="3"/>'
         '<circle cx="222" cy="52" r="6" fill="#c9deef"/><circle cx="240" cy="70" r="4" fill="#c9deef"/></g>'
         + tree(150, 150, 4, .1, 8, "#0a1b24") + tree(70, 190, -6, .2, 10, "#0b1d26")
         + tree(14, 250, 14, .3, 22) + tree(290, 270, -16, .45, 24) + tree(236, 160, -6, .7, 12)
         + "".join(f'<g style="animation:rise {1.6+i*.4}s cubic-bezier(.2,.8,.2,1) {i*.15}s both"><g {A("slide", 7+i*2, delay=i*2, extra="infinite alternate")}>'
                   f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#mist)"/></g></g>'
                   for i, (cx, cy, rx, ry) in enumerate(((150, 286, 200, 48), (90, 236, 150, 30), (230, 200, 130, 26))))
         + "".join(flower(x, y, s, i) for i, (x, y, s) in enumerate(((50, 292, 1), (96, 296, .75), (204, 294, .9), (170, 298, .65), (262, 294, .8))))
         + '<g style="transform-origin:150px 135px;animation:orbit 3.8s cubic-bezier(.3,.6,.3,1) .8s both">'
         + "".join(f'<g style="transform-box:fill-box;transform-origin:center;animation:pop .5s ease-out {.8+i*.45}s both">{wisp(x, y, r, i*.7)}</g>' for i, (x, y, r) in enumerate(ORBIT))
         + '</g></g>'
         + '<g style="animation:cross 2.8s linear 1s both"><g style="animation:mbob 2.8s ease-in-out 1s both alternate"><g transform="translate(0 235) scale(.8)">'
         + f'<g {A("fl", .5)}>' + lwing() + mir(lwing(), 10) + "</g></g></g></g>"
         + '<g style="animation:calm 4.2s ease-out forwards"><circle cx="262" cy="34" r="22" fill="#eaf4ff"/><circle cx="256" cy="28" r="4" fill="#c9deef"/>' + wisp(236, 62, 4) + wisp(286, 80, 3.4, .8) + "</g>")


# ── Bandeau : lune géante brumeuse, phalène devant, arbres tordus à lianes, clairière de fleurs de lune et de feux follets
def btree(x, h, lean, s=1):
    top = 240 - h
    t = (f'<path d="M{x-18*s} 244Q{x-6+lean*.3:.0f} {240-h*.5:.0f} {x+lean-7:.0f} {top}L{x+lean+7:.0f} {top}Q{x+8+lean*.3:.0f} {240-h*.5:.0f} {x+18*s} 244Z" fill="#071720" stroke="{OL}" stroke-width="3.4" stroke-linejoin="round"/>'
         f'<path d="M{x-8*s:.0f} 236Q{x-2+lean*.3:.0f} {240-h*.5:.0f} {x+lean-3:.0f} {top+8}" fill="none" stroke="#4df5d8" stroke-width="2" stroke-linecap="round" opacity=".5"/>')
    for k, sd in ((.35, 1), (.52, -1), (.68, 1), (.84, -1)):
        bx, by = x + lean * k, 240 - h * k
        t += (f'<path d="M{bx:.0f} {by:.0f}q{sd*26} -10 {sd*50} -36" fill="none" stroke="{OL}" stroke-width="{9-k*5:.1f}" stroke-linecap="round"/>'
              f'<path d="M{bx:.0f} {by:.0f}q{sd*26} -10 {sd*50} -36" fill="none" stroke="#071720" stroke-width="{5-k*3:.1f}" stroke-linecap="round"/>'
              f'<path d="M{bx+sd*32:.0f} {by-16:.0f}q{sd*3} 30 -2 58" fill="none" stroke="#2c8a74" stroke-width="2.4" opacity=".85"/>' + leaf(bx + sd * 32, by - 16, 90, .8))
    return t


BANNER = ('<rect width="800" height="240" fill="url(#skg)"/>'
          f'<g {A("glow", 6)}><circle cx="400" cy="96" r="130" fill="url(#moon)"/></g><circle cx="400" cy="96" r="54" fill="#eef7ff" stroke="#9cc3dd" stroke-width="4"/>'
          '<circle cx="382" cy="84" r="11" fill="#c9deef"/><circle cx="418" cy="112" r="7.5" fill="#c9deef"/><circle cx="414" cy="78" r="5" fill="#d4e6f4"/>'
          + "".join(star(x, y, s, "#d9fff8", i * .5, 3) for i, (x, y, s) in enumerate(((70, 30, 3), (170, 60, 2.2), (260, 22, 2.6), (560, 28, 2.6), (660, 56, 2.2), (740, 24, 3), (330, 160, 2), (480, 160, 2))))
          + btree(70, 190, 12) + btree(176, 130, 14, .8) + btree(738, 200, -12) + btree(632, 140, -12, .8)
          + "".join(f'<g transform="translate({x} {y}) scale({k})">' + lwing() + mir(lwing(), 10) + "</g>" for x, y, k in ((300, 112, .5), (560, 70, .36)))
          + '<path d="M0 226Q120 210 230 226T440 224T640 226T800 220V240H0Z" fill="#05110f" stroke="#122431" stroke-width="3"/>'
          + "".join(f'<g {A("slide", 11+i*3, delay=i*3, extra="infinite alternate")}><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#mist)"/></g>'
                    for i, (cx, cy, rx, ry) in enumerate(((220, 222, 200, 26), (560, 218, 220, 30), (400, 232, 260, 20))))
          + "".join(flower(x, y, s, i) for i, (x, y, s) in enumerate(((300, 228, .9), (350, 232, .7), (462, 230, .8), (512, 226, 1), (140, 232, .7), (676, 230, .7))))
          + wisp(290, 150, 8, 0) + wisp(520, 126, 7.4, 1.3) + wisp(340, 192, 6, .6) + wisp(472, 188, 6.4, 2.1) + wisp(110, 120, 5, 1.7) + wisp(700, 150, 5, .9))

SLICE = "preserveAspectRatio='xMidYMid slice'"
CSS = [
    f'.av.fr-fo-ramure::before{{inset:-20%;border-radius:0;border:0;background:{sv(FRAME, "-20 -20 140 140")} center/100% 100% no-repeat;{FRAME_CSS}}}.fr-fo-ramure::after{{content:none}}',
    '.pfr.pf-fo-sousbois{background:none;box-shadow:inset 0 0 26px #4df5d822}'
    f'.pfr.pf-fo-sousbois::before{{background:{sv(TOPMOTH, "-54 -36 108 72")} 50% 2px/190px 127px no-repeat;filter:drop-shadow(0 0 6px #4df5d866) drop-shadow(0 3px 3px #000a)}}'
    f'.pfr.pf-fo-sousbois::after{{border:16px solid transparent;border-image:{BORDER} 30/16px round;'
    f'background:{sv(BOUQUET, "0 12 76 60")} bottom -12px right -8px/118px 94px no-repeat;filter:drop-shadow(0 0 4px #4df5d855)}}',
    f'.pfx-fo-brume::before{{background:{sv(SCENE, "0 0 300 300", "preserveAspectRatio=\'xMidYMax slice\'")} center/cover no-repeat;animation:none;top:0;bottom:0}}.pfx-fo-brume::after{{display:none}}',
    f'.banner.bn-fo-clairiere{{background:{sv(BANNER, "0 0 800 240", SLICE)} center/cover no-repeat}}',
    '.nf-fo-feu{color:#d6fff8;text-shadow:0 0 3px #4df5d8,0 0 10px #4df5d8,0 0 22px #4df5d888;animation:fo-flick 5s linear infinite}'
    '@keyframes fo-flick{0%,60%,100%{opacity:1}64%{opacity:.7}68%{opacity:1}}@media (prefers-reduced-motion:reduce){.nf-fo-feu{animation:none}}',
]
CURSOR = ('<defs><radialGradient id="g"><stop offset="0" stop-color="#eafffb"/><stop offset=".4" stop-color="#4df5d8" stop-opacity=".6"/><stop offset="1" stop-color="#4df5d8" stop-opacity="0"/></radialGradient>'
          '<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f2fffd"/><stop offset="1" stop-color="#2fe3c6"/></linearGradient></defs>'
          '<circle cx="15" cy="15" r="13" fill="url(#g)"/><g transform="rotate(-40 14 14)"><path d="M14 2C20 8 23 14 14 24C5 14 8 8 14 2Z" fill="url(#f)" stroke="#0a3d44" stroke-width="2.4" stroke-linejoin="round"/>'
          '<ellipse cx="12.4" cy="14" rx="2.2" ry="4.6" fill="#fff"/></g>')


def dot(col):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><defs><radialGradient id="g"><stop offset="0" stop-color="#fff"/>'
            f'<stop offset=".35" stop-color="{col}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient></defs><circle cx="10" cy="10" r="10" fill="url(#g)"/></svg>')


PETAL = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20"><path d="M10 2C16 7 16 14 10 18C4 14 4 7 10 2Z" fill="#f2eeff" stroke="#122431" stroke-width="1.8" stroke-linejoin="round"/>'
         '<path d="M10 6V15" stroke="#b3a9e4" stroke-width="1"/></svg>')
PACK = {
    "css": "\n".join(CSS),
    "curs": {"fo-follet": [CURSOR, 6, 5]},
    "trails": {"fo-lueurs": {"sprites": [dot("#4df5d8"), dot("#c9fff6"), PETAL], "size": [5, 10], "vx": [-.2, .2], "vy": [-.25, .05], "life": [500, 900]}},
    "labels": {"frame": [["fo-ramure", "Ailes de phalène"]], "pframe": [["fo-sousbois", "Sous-bois hanté"]],
               "effect": [["fo-brume", "Brume des feux follets"]], "banner": [["fo-clairiere", "Clairière sous la lune"]],
               "name": [["fo-feu", "Feu follet"]], "cur": [["fo-follet", "Feu follet"]], "trail": [["fo-lueurs", "Lueurs de la forêt"]]},
    "packs": {"dark-folklore": ["Folklore sombre", "Forêt de nuit, phalène fantôme, feux follets et fleurs de lune."]},
    "hero": {"folklore": ["bn-fo-clairiere", "Nouveau"]},
    "en": {"Ailes de phalène": "Moth wings", "Sous-bois hanté": "Haunted woods", "Brume des feux follets": "Mist of the wisps",
           "Clairière sous la lune": "Clearing under the moon", "Feu follet": "Will-o'-the-wisp", "Lueurs de la forêt": "Forest glimmers", "Nouveau": "New",
           "Forêt de nuit, phalène fantôme, feux follets et fleurs de lune.": "Night forest, ghost moth, will-o'-the-wisps and moonflowers."},
}

if __name__ == "__main__":
    write(PACK, "dark-folklore")
