"""Décorations animées (CSS dans le SVG) : avatars, cadres de profil, bandeaux de Noël. Sortie : CSS à coller dans index.html."""
import math
import sys
import urllib.parse

KF = ("@keyframes tw{0%,100%{opacity:.2}50%{opacity:1}}"
      "@keyframes twitch{0%,86%,100%{transform:rotate(0)}89%{transform:rotate(-12deg)}93%{transform:rotate(5deg)}}"
      "@keyframes sway{0%{transform:rotate(-3deg)}100%{transform:rotate(3deg)}}"
      "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}"
      "@keyframes drift{0%{transform:translateX(-4px)}100%{transform:translateX(4px)}}"
      "@keyframes flap{0%,100%{transform:rotate(0)}50%{transform:rotate(-14deg)}}"
      "@keyframes spin{to{transform:rotate(1turn)}}"
      "@keyframes blink{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.1)}}"
      "@keyframes wag{0%{transform:rotate(-9deg)}100%{transform:rotate(9deg)}}"
      "@keyframes glow{0%,100%{opacity:.75}50%{opacity:1}}"
      "@keyframes fall{0%{transform:translate(0,-30px) rotate(0);opacity:0}10%{opacity:1}90%{opacity:1}100%{transform:translate(18px,var(--h)) rotate(320deg);opacity:0}}"
      "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")


def svg(inner, vb, extra=""):
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" {extra}><style>{KF}</style>{inner}</svg>'
    return 'url("data:image/svg+xml,' + urllib.parse.quote(s, safe=" =:/,.-()'") + '")'


def A(name, dur, origin=None, delay=0, extra="infinite", timing="ease-in-out"):
    o = f"transform-origin:{origin};" if origin else ""
    return f'style="{o}animation:{name} {dur}s {timing} {-delay}s {extra}"'


def star(x, y, s, fill, d=0, dur=2.4):
    return (f'<path {A("tw", dur, delay=d)} fill="{fill}" d="M{x} {y-s}Q{x} {y} {x+s} {y}Q{x} {y} {x} {y+s}'
            f'Q{x} {y} {x-s} {y}Q{x} {y} {x} {y-s}Z"/>')


def flake(x, y, r, c="#fff", w=1.4):
    spokes = ""
    for a in range(0, 360, 60):
        t = math.radians(a)
        ex, ey = x + r * math.sin(t), y - r * math.cos(t)
        bx, by = x + r * .55 * math.sin(t), y - r * .55 * math.cos(t)
        spokes += f"M{x:.1f} {y:.1f}L{ex:.1f} {ey:.1f}"
        for s in (-1, 1):
            t2 = t + s * .6
            spokes += f"M{bx:.1f} {by:.1f}L{bx + r*.3*math.sin(t2):.1f} {by - r*.3*math.cos(t2):.1f}"
    return f'<path d="{spokes}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'


def mirror(s):
    return f'<g transform="translate(100 0) scale(-1 1)">{s}</g>'


def ear(fill, inner, stroke, d):
    return (f'<g {A("twitch", 5, "26px 12px", d, timing="ease")}><path d="M6 26L14 -16L44 6Z" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="3" stroke-linejoin="round"/><path d="M14 16L18 -4L34 7Z" fill="{inner}"/></g>')


def whiskers(c):
    one = (f'<g {A("sway", 3, "8px 62px", 0, "infinite alternate")} stroke="{c}" stroke-width="3.2" stroke-linecap="round">'
           '<path d="M-16 50L9 56"/><path d="M-17 62L8 62"/><path d="M-15 74L9 68"/></g>')
    return one + mirror(one)


def pine(x, y, s, c, snow=True):
    p = (f'<g transform="translate({x} {y}) scale({s})"><path d="M0-84 18-52H8L27-24H13L34 0H-34L-13-24H-27L-8-52H-18Z" fill="{c}"/>')
    if snow:
        p += '<path d="M0-84 7-71-1-68-6-72ZM-15-40-7-46 2-43-4-38ZM-24-12-12-18-2-14-11-9ZM10-30 18-34 22-27 14-26Z" fill="#eef4ee" opacity=".85"/>'
    return p + '<rect x="-4" y="0" width="8" height="9" fill="#2a1d14"/></g>'


BULBS = ["#ffcf6e", "#ff6b5e", "#fff1c9", "#8fd694", "#7cc4ff"]


def bulb(x, y, c, d, r=4.2):
    return (f'<g transform="translate({x} {y})"><circle {A("tw", 1.8, delay=d)} cy="{r*2.1}" r="{r*3}" fill="{c}" opacity=".35"/>'
            f'<rect x="-2.5" y="-1" width="5" height="4" rx="1" fill="#3b372d"/><ellipse cy="{r*2.1}" rx="{r}" ry="{r*1.4}" fill="{c}"/></g>')


def holly_ring(cx=50, cy=50, R=53, n=18):
    s = f'<g {A("spin", 60, f"{cx}px {cy}px", 0, "infinite", "linear")}>'
    for i in range(n):
        a = i * 360 / n
        t = math.radians(a)
        x, y = cx + R * math.cos(t), cy + R * math.sin(t)
        s += (f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="10" ry="4.6" fill="{"#15803d" if i % 2 else "#22c55e"}" stroke="#0b3d1f" '
              f'stroke-width=".8" transform="rotate({a+90:.0f} {x:.1f} {y:.1f})"/>')
    s += "</g>"
    for k, a in enumerate((-90, 30, 150)):
        t = math.radians(a)
        x, y = cx + R * math.cos(t), cy + R * math.sin(t)
        s += "".join(f'<circle {A("glow", 1.6, delay=k*.5+j*.2)} cx="{x+dx:.1f}" cy="{y+dy:.1f}" r="4" fill="#ef4444" stroke="#7f1d1d" stroke-width=".8"/>'
                     for j, (dx, dy) in enumerate(((-4, 0), (4, 0), (0, -5))))
    return s


DEFS = ('<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff7d6"/><stop offset="1" stop-color="#d9b45a"/></linearGradient>'
        '<linearGradient id="w" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f5f3ff"/><stop offset="1" stop-color="#7c3aed"/></linearGradient>'
        '<linearGradient id="i" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#8fdcff"/></linearGradient></defs>')
CLOUD = (f'<g {A("drift", 6, None, 0, "infinite alternate")} fill="#ece8ff">' + "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in
         ((-4, 86, 10), (12, 96, 14), (30, 105, 16), (52, 108, 15), (72, 104, 16), (90, 94, 13), (104, 84, 10))) + '</g>'
         + f'<g {A("drift", 8, None, 2, "infinite alternate")} fill="#c9c1f0" opacity=".75">' + "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in
         ((22, 110, 9), (48, 114, 10), (78, 110, 9))) + '</g>')
WING = (f'<g {A("flap", 1.8, "14px 48px")} fill="url(#w)" stroke="#4c1d95" stroke-width="1.2">'
        '<ellipse cx="-2" cy="34" rx="9" ry="34" transform="rotate(-28 -2 34)"/><ellipse cx="6" cy="30" rx="8" ry="30" transform="rotate(-14 6 30)"/>'
        '<ellipse cx="13" cy="30" rx="6" ry="24" transform="rotate(-2 13 30)"/></g>')
ANTLER = ('<g stroke="#8b5a2b" stroke-width="5" stroke-linecap="round" fill="none"><path d="M32 8L20 -20"/><path d="M24 -10L10 -12"/>'
          '<path d="M27 -2L14 2"/><path d="M20 -20L10 -30"/><path d="M20 -20L26 -32"/></g>'
          + "".join(f'<circle {A("tw", 1.4, delay=i*.35)} cx="{x}" cy="{y}" r="2.6" fill="{c}"/>' for i, (x, y, c) in
                    enumerate(((10, -12, "#ff6b5e"), (14, 2, "#ffcf6e"), (10, -30, "#8fd694"), (26, -32, "#7cc4ff")))))
SHARDS = [("M22 12L28 -8L35 6Z", 0), ("M35 6L43 -22L50 4Z", .5), ("M50 4L57 -22L65 6Z", 1), ("M65 6L72 -8L78 12Z", 1.5)]

DECOS = {
    "chat-noir": ear("#121212", "#4a4a4a", "#fff", 0) + mirror(ear("#121212", "#4a4a4a", "#fff", 2.5)) + whiskers("#fff")
                 + star(0, 92, 8, "#fff") + star(72, -8, 4, "#fff", 1.2),
    "chat-rose": ear("#ffc2dc", "#ff7eb6", "#fff", 1) + mirror(ear("#ffc2dc", "#ff7eb6", "#fff", 3.5))
                 + f'<g {A("glow", 2.4)} fill="#ff5c9a" opacity=".6"><ellipse cx="22" cy="66" rx="11" ry="6"/><ellipse cx="78" cy="66" rx="11" ry="6"/></g>'
                 + star(96, 2, 7, "#ffd76a") + star(2, 96, 6, "#ffd76a", 1.1),
    "lune": DEFS + f'<path {A("glow", 4)} d="M50 -10A60 60 0 1 1 50 110A61 61 0 0 0 50 -10Z" fill="url(#g)"/>' + CLOUD
            + star(98, 6, 7, "#fff") + star(4, 4, 5, "#fff", .8) + star(-10, 44, 3, "#fff", 1.6),
    "ailes": DEFS + WING + mirror(WING),
    "couronne": (f'<g {A("bob", 3)}><path d="M20 12L26 -14L39 2L50 -20L61 2L74 -14L80 12Z" fill="#f5c542" stroke="#9a6b0a" stroke-width="2" stroke-linejoin="round"/>'
                 '<rect x="19" y="6" width="62" height="9" rx="3" fill="#e0a92a" stroke="#9a6b0a" stroke-width="1.5"/>'
                 + "".join(f'<circle {A("glow", 1.8, delay=i*.4)} cx="{x}" cy="{y}" r="3.6" fill="{c}" stroke="#fff" stroke-width=".8"/>'
                           for i, (x, y, c) in enumerate(((26, -14, "#ef4444"), (50, -20, "#3b82f6"), (74, -14, "#ef4444"), (50, 10, "#22c55e"))))
                 + star(84, -18, 5, "#fff6c2", .6) + '</g>'),
    "aureole": (f'<g {A("bob", 3.2)}><ellipse {A("glow", 2.4)} cx="50" cy="-8" rx="30" ry="7.5" fill="none" stroke="#fff6c2" stroke-width="5"/>'
                '<ellipse cx="50" cy="-8" rx="30" ry="7.5" fill="none" stroke="#fff" stroke-width="1.6"/></g>'
                + star(90, 0, 6, "#fff6c2") + star(10, 2, 4, "#fff6c2", 1.2)),
    "xm-bonnet": (f'<g {A("sway", 2.6, "50px 16px", 0, "infinite alternate")}><path d="M14 18Q38 -36 98 -8L84 14Z" fill="#e11d48" stroke="#7f1d1d" stroke-width="1.5" stroke-linejoin="round"/>'
                  '<path d="M30 0Q50 -22 80 -10" fill="none" stroke="#be123c" stroke-width="3" opacity=".6"/>'
                  '<rect x="6" y="8" width="84" height="15" rx="7.5" fill="#fff" stroke="#e5e7eb" transform="rotate(-8 48 15)"/>'
                  f'<g {A("bob", 1.3)}><circle cx="99" cy="-8" r="9" fill="#fff" stroke="#e5e7eb"/></g></g>'
                  + star(4, 90, 5, "#fff", .4) + star(98, 84, 3, "#fff", 1.1)),
    "xm-renne": f'<g {A("sway", 3, "50px 10px", 0, "infinite alternate")}>' + ANTLER + mirror(ANTLER)
                + '<g fill="#16a34a"><ellipse cx="38" cy="4" rx="6" ry="3" transform="rotate(-30 38 4)"/><ellipse cx="62" cy="4" rx="6" ry="3" transform="rotate(30 62 4)"/></g>'
                + f'<circle {A("glow", 1.2)} cx="50" cy="2" r="4.5" fill="#ef4444"/></g>',
    "xm-houx": holly_ring(),
    "xm-givre": DEFS + "".join(f'<path {A("glow", 2.2, delay=d)} d="{p}" fill="url(#i)" stroke="#38bdf8" stroke-width="1.5" stroke-linejoin="round"/>' for p, d in SHARDS)
                + star(96, 20, 6, "#e0f7ff") + star(4, 86, 5, "#e0f7ff", .9) + star(100, 80, 3, "#e0f7ff", 1.7),
}


def rose(x, y, r):
    return (f'<g transform="translate({x} {y})"><ellipse cx="{-r*1.3}" cy="{r*.6}" rx="{r*.9}" ry="{r*.4}" fill="#3f6212" transform="rotate(30 {-r*1.3} {r*.6})"/>'
            f'<circle r="{r}" fill="#7e22ce"/><circle r="{r*.72}" fill="#a855f7"/>'
            f'<path d="M{-r*.4} 0A{r*.4} {r*.4} 0 1 1 {r*.2} {r*.35}" fill="none" stroke="#581c87" stroke-width="{r*.16}"/><circle r="{r*.18}" fill="#581c87"/></g>')


def falling(items, w, h):
    """Petits éléments qui tombent dans une tuile w×h répétée horizontalement."""
    out = ""
    for i, (x, size, dur, delay, kind) in enumerate(items):
        shape = (f'<path d="M0 0C4 -6 10 -4 8 2C6 8 -2 6 0 0Z" fill="#c084fc" transform="scale({size})"/>' if kind == "petal"
                 else flake(0, 0, 6 * size, "#f0f9ff", 1.2))
        out += f'<g transform="translate({x} 0)"><g style="--h:{h+30}px;animation:fall {dur}s linear {-delay}s infinite">{shape}</g></g>'
    return svg(out, f"0 0 {w} {h}")


ROSES = f'<g {A("sway", 4, "10px 10px", 0, "infinite alternate")}>' + rose(18, 14, 13) + rose(44, 8, 9) + rose(10, 42, 9) + rose(66, 4, 6) + rose(6, 66, 6) + '</g>'
GARLAND = '<path d="M0 6Q15 20 30 8T60 8" fill="none" stroke="#14532d" stroke-width="2.5"/>' + "".join(
    bulb(x, 8 + (6 if i % 2 else 0), BULBS[i % 5], i * .45, 3.6) for i, x in enumerate((8, 23, 38, 53)))
ICICLES = ('<path d="M0 0H60V3L56 14L52 3L46 20L40 3L34 11L28 3L22 17L16 3L10 12L5 3L0 8Z" fill="#e0f7ff" opacity=".9"/>'
           + "".join(f'<circle {A("tw", 2.2, delay=i*.7)} cx="{x}" cy="{y}" r="1.4" fill="#fff"/>' for i, (x, y) in enumerate(((46, 18), (22, 15), (10, 10)))))
CATTOP = (f'<g {A("bob", 2.4)}><path d="M14 30L20 6L36 22Z" fill="#ffc2dc" stroke="#fff" stroke-width="2"/><path d="M106 30L100 6L84 22Z" fill="#ffc2dc" stroke="#fff" stroke-width="2"/>'
          '<ellipse cx="60" cy="40" rx="50" ry="24" fill="#ffd6e7" stroke="#fff" stroke-width="2"/>'
          f'<g {A("blink", 4, "60px 38px", 0, "infinite", "linear")}><circle cx="44" cy="38" r="3" fill="#3b2a33"/><circle cx="76" cy="38" r="3" fill="#3b2a33"/></g>'
          '<path d="M55 44Q60 48 65 44" fill="none" stroke="#3b2a33" stroke-width="2" stroke-linecap="round"/>'
          '<ellipse cx="34" cy="46" rx="6" ry="3" fill="#ff8fb8" opacity=".7"/><ellipse cx="86" cy="46" rx="6" ry="3" fill="#ff8fb8" opacity=".7"/></g>'
          + star(112, 10, 5, "#ffd76a") + star(6, 12, 3, "#ffd76a", 1.3))
CATTAIL = (f'<g {A("wag", 1.6, "10px 70px", 0, "infinite alternate")}><path d="M10 70C40 72 70 60 80 36C88 18 104 16 110 28" fill="none" stroke="#ffd6e7" stroke-width="9" stroke-linecap="round"/>'
           '<path d="M104 22C108 20 112 24 110 28" fill="none" stroke="#ff9cc4" stroke-width="9" stroke-linecap="round"/></g>' + star(20, 50, 5, "#ffd76a", .7))
SNOW = '<path d="M0 30Q20 14 40 24T80 18T120 26V40H0Z" fill="#f0f9ff"/>'
PF = {
    "roses": ("#a855f7aa", falling([(20, 1, 9, 0, "petal"), (70, .8, 11, 4, "petal"), (130, 1.1, 10, 7, "petal")], 180, 420) + " top left/180px 420px repeat-x",
              svg(ROSES, "0 0 80 80") + " top left/120px 120px no-repeat", svg(ROSES, "0 0 80 80") + " top left/120px 120px no-repeat", "transform:rotate(180deg)"),
    "chat": ("#ffc2dcaa", "none", svg(CATTOP, "0 0 120 66") + " top 4px center/104px 57px no-repeat", svg(CATTAIL, "0 0 120 80") + " bottom left/140px 92px no-repeat", ""),
    "xm-guirlande": ("#22c55e88", "none", svg(GARLAND, "0 0 60 30") + " top left/60px 30px repeat-x", svg(holly_ring(), "-20 -20 140 140") + " bottom right/74px 74px no-repeat", ""),
    "xm-frimas": ("#7dd3fc99", falling([(30, 1, 8, 0, "flake"), (90, .7, 10, 3, "flake"), (140, 1.2, 9, 6, "flake")], 170, 420) + " top left/170px 420px repeat-x",
                  svg(ICICLES, "0 0 60 22") + " top left/60px 22px repeat-x", svg(SNOW, "0 0 120 40") + " bottom left/240px 80px repeat-x", ""),
}
# Bandeaux de profil de Noël : de vraies petites scènes
SNOWFALL = "".join(f'<g transform="translate({x} 0)"><g style="--h:260px;animation:fall {d}s linear {-o}s infinite">{flake(0, 0, r, "#fff", 1)}</g></g>'
                   for x, r, d, o in ((60, 4, 9, 0), (180, 3, 11, 3), (300, 5, 10, 6), (420, 3, 12, 1), (540, 4, 9, 5), (660, 3, 11, 8), (760, 4, 10, 2)))
BANNERS = {
    "xm-magic": ('<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1626"/><stop offset="1" stop-color="#16301f"/></linearGradient></defs>'
                 '<rect width="800" height="240" fill="url(#sk)"/><circle cx="660" cy="62" r="26" fill="#fff6d8" opacity=".9"/><circle cx="672" cy="56" r="24" fill="#0f1d24"/>'
                 '<path d="M0 190Q200 150 400 182T800 168V240H0Z" fill="#1d3b2c"/>'
                 + "".join(pine(x, y, s, c) for x, y, s, c in ((70, 208, .9, "#1f4a33"), (170, 214, 1.15, "#245a3d"), (300, 212, .8, "#1a3d2b"),
                                                                   (520, 214, 1.05, "#235a3d"), (640, 210, .85, "#1d4632"), (740, 214, 1.2, "#245a3d")))
                 + '<path d="M0 214Q200 200 400 214T800 208V240H0Z" fill="#eaf1ea"/>'
                 '<path d="M-10 24Q130 70 260 40T540 36T810 30" fill="none" stroke="#2f2b22" stroke-width="2"/>'
                 + "".join(bulb(x, y, BULBS[i % 5], i * .3) for i, (x, y) in enumerate(((40, 38), (100, 50), (160, 52), (220, 45), (290, 38), (360, 40),
                                                                                         (430, 44), (500, 40), (570, 36), (640, 38), (710, 36), (770, 33))))
                 + SNOWFALL),
    "xm-aurora": ('<defs><linearGradient id="a1" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#6ef0b8" stop-opacity="0"/><stop offset=".45" stop-color="#6ef0b8" stop-opacity=".6"/><stop offset="1" stop-color="#6ef0b8" stop-opacity="0"/></linearGradient>'
                  '<linearGradient id="a2" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#9d86ff" stop-opacity="0"/><stop offset=".5" stop-color="#9d86ff" stop-opacity=".45"/><stop offset="1" stop-color="#9d86ff" stop-opacity="0"/></linearGradient></defs>'
                  '<rect width="800" height="240" fill="#060c1b"/>'
                  + "".join(star(x, y, s, "#fff", i * .4, 3) for i, (x, y, s) in enumerate(((40, 30, 2), (130, 18, 1.5), (250, 40, 2), (380, 16, 1.5), (520, 34, 2), (640, 20, 1.5), (760, 44, 2))))
                  + f'<g {A("drift", 9, None, 0, "infinite alternate")}><path d="M-40 150C80 80 200 150 330 90S560 70 840 120L840 60C700 30 560 80 420 44S120 40-40 90Z" fill="url(#a2)"/></g>'
                  + f'<g {A("drift", 7, None, 3, "infinite alternate")}><path d="M-40 130C100 60 220 140 380 70S620 50 840 100L840 20C700 0 560 50 400 20S100 20-40 60Z" fill="url(#a1)"/></g>'
                  '<path d="M0 200 90 140 140 176 230 110 330 186 400 150 480 190 560 120 650 182 720 150 800 196V240H0Z" fill="#0f1b30"/>'
                  '<path d="M230 110 248 132 238 130 228 140 220 128 212 131ZM560 120 578 140 568 138 558 146 552 136 544 138ZM90 140 102 152 94 151 87 157 82 149Z" fill="#e7f1ff" opacity=".9"/>'
                  + "".join(pine(x, y, s, "#0a1424", False) for x, y, s in ((40, 236, .7), (120, 240, .9), (680, 238, .8), (760, 240, 1)))
                  + '<path d="M0 222Q200 210 400 222T800 216V240H0Z" fill="#08111d"/>'),
}


def blossom(x, y, r, c="#ffc2d9", core="#ff7aa8", d=0, spin=False):
    petals = "".join(f'<ellipse cx="0" cy="{-r*.55:.1f}" rx="{r*.42:.1f}" ry="{r*.6:.1f}" fill="{c}" transform="rotate({a})"/>'
                     for a in range(0, 360, 72))
    anim = A("spin", 9, "0px 0px", d, "infinite", "linear") if spin else A("glow", 2.6, None, d)
    return (f'<g transform="translate({x} {y})"><g {anim}>{petals}<circle r="{r*.22:.1f}" fill="{core}"/>'
            f'<circle r="{r*.1:.1f}" fill="#fff3a0"/></g></g>')


BRANCH = ('<path d="M-14 70C4 40 14 20 34 4S76 -10 96 -16" fill="none" stroke="#5b3a29" stroke-width="5" stroke-linecap="round"/>'
          '<path d="M30 8C26 -2 30 -10 38 -14M62 -6C64 -14 70 -18 78 -18" fill="none" stroke="#5b3a29" stroke-width="3" stroke-linecap="round"/>')
CAT_EAR = lambda d: (f'<g {A("twitch", 4.6, "26px 14px", d, timing="ease")}><path d="M4 28L12 -18L46 4Z" fill="#fff4f8" stroke="#ffb3cf" '
                     f'stroke-width="3" stroke-linejoin="round"/><path d="M13 16L17 -4L34 6Z" fill="#ffb3cf"/></g>')
PAW = ('<g fill="#fff4f8" stroke="#ffb3cf" stroke-width="2"><ellipse cx="0" cy="0" rx="13" ry="11"/>'
       '<circle cx="-9" cy="-12" r="4.5"/><circle cx="0" cy="-15" r="4.5"/><circle cx="9" cy="-12" r="4.5"/></g>'
       '<g fill="#ff9cc4"><ellipse cx="0" cy="2" rx="5.5" ry="4.5"/><circle cx="-9" cy="-12" r="2"/><circle cx="0" cy="-15" r="2"/>'
       '<circle cx="9" cy="-12" r="2"/></g>')
DECOS.update({
    "sk-branche": (f'<g {A("sway", 4, "0px 60px", 0, "infinite alternate")}>' + BRANCH
                   + blossom(36, 2, 9, d=0) + blossom(62, -10, 8, d=.6) + blossom(84, -16, 9, d=1.2) + blossom(18, 30, 7, d=1.8)
                   + blossom(48, -14, 5, "#ffe0ec", d=.9) + '</g>'
                   + "".join(f'<g transform="translate({x} 0)"><g style="--h:{h}px;animation:fall {t}s linear {-o}s infinite">'
                             f'<ellipse rx="3" ry="2" fill="#ffc2d9"/></g></g>' for x, h, t, o in ((70, 120, 5, 0), (92, 100, 6, 2), (10, 110, 7, 4)))),
    "sk-couronne": "".join(blossom(50 + 52 * __import__("math").cos(__import__("math").radians(a)), 50 + 52 * __import__("math").sin(__import__("math").radians(a)),
                                   8 if i % 2 else 6, "#ffc2d9" if i % 3 else "#ffe0ec", d=i * .25)
                           for i, a in enumerate(range(-160, 30, 19))),
    "ch-oreilles": CAT_EAR(0) + mirror(CAT_EAR(2.3))
                   + '<path d="M38 8Q50 -4 62 8L50 14Z" fill="#ff7aa8"/><circle cx="50" cy="9" r="4" fill="#ff4f8b"/>'
                   + f'<g {A("bob", 1.8)}><circle cx="50" cy="104" r="6" fill="#ffd166" stroke="#c99a1e" stroke-width="1.5"/>'
                   + '<path d="M44 104h12" stroke="#c99a1e" stroke-width="1.2"/></g>'
                   + star(98, 4, 6, "#ffd76a") + star(0, 92, 5, "#ffd76a", 1.2),
    "ch-patounes": f'<g {A("bob", 2.2)}><g transform="translate(18 104) rotate(-18)">{PAW}</g></g>'
                   + f'<g {A("bob", 2.2, None, 1.1)}><g transform="translate(82 104) rotate(18)">{PAW}</g></g>'
                   + "".join(f'<path {A("tw", 2, delay=i*.5)} d="M{x} {y}c-3-4-9-1-6 3l6 6 6-6c3-4-3-7-6-3z" fill="#ff7aa8"/>'
                             for i, (x, y) in enumerate(((96, 10), (6, 18), (88, 62)))),
})

PETAL = '<ellipse rx="3.4" ry="2.2" fill="#ffc2d9"/>'
HEART = '<path d="M0 3C-4-2-10 1-7 5L0 11L7 5C10 1 4-2 0 3Z" fill="#ff7aa8"/>'
CHERRY = (f'<g {A("sway", 5, "0px 0px", 0, "infinite alternate")}>'
          '<path d="M0 0C30 10 50 24 70 50M30 12C40 4 54 2 66 4" fill="none" stroke="#5b3a29" stroke-width="4" stroke-linecap="round"/>'
          + blossom(30, 12, 8) + blossom(52, 30, 9, d=.8) + blossom(66, 4, 7, d=1.4) + blossom(14, 4, 6, "#ffe0ec", d=.4) + '</g>')
PF.pop("chat", None)
PF.update({
    "ch-chat": ("#ffc2dcaa", falling([(30, .8, 9, 0, "petal"), (120, 1, 11, 5, "petal")], 170, 420).replace("#c084fc", "#ff9cc4")
                + " top left/170px 420px repeat-x",
                svg(CATTOP, "0 0 120 66") + " top 4px center/104px 57px no-repeat",
                svg(CATTAIL, "0 0 120 80") + " bottom left/140px 92px no-repeat", ""),
    "sk-cerisier": ("#ff9cc499", falling([(25, 1, 8, 0, "petal"), (85, .8, 10, 3, "petal"), (140, 1.1, 9, 6, "petal")], 180, 420).replace("#c084fc", "#ffc2d9")
                    + " top left/180px 420px repeat-x",
                    svg(CHERRY, "0 0 90 60") + " top left/150px 100px no-repeat",
                    svg(CHERRY, "0 0 90 60") + " top left/120px 80px no-repeat", "transform:scaleX(-1) translateY(0)"),
})
BANNERS.update({
    "sk-jardin": ('<defs><linearGradient id="sj" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd9e6"/><stop offset="1" stop-color="#ffeef4"/></linearGradient></defs>'
                  '<rect width="800" height="240" fill="url(#sj)"/><circle cx="640" cy="70" r="40" fill="#fff" opacity=".7"/>'
                  '<path d="M0 200Q200 170 400 196T800 186V240H0Z" fill="#f7c6d6"/>'
                  '<path d="M-10 40C120 60 220 100 300 160M120 70C150 40 200 30 240 34" fill="none" stroke="#5b3a29" stroke-width="7" stroke-linecap="round"/>'
                  + "".join(blossom(x, y, r, d=i * .3) for i, (x, y, r) in enumerate(((60, 50, 14), (120, 70, 16), (180, 50, 12), (230, 36, 14),
                                                                                       (200, 110, 13), (260, 140, 12), (90, 30, 10))))
                  + "".join(f'<g transform="translate({x} 0)"><g style="--h:260px;animation:fall {t}s linear {-o}s infinite">{PETAL}</g></g>'
                            for x, t, o in ((100, 8, 0), (260, 10, 3), (420, 9, 6), (560, 11, 1), (700, 8, 5), (340, 12, 8)))),
    "ch-nuages": ('<rect width="800" height="240" fill="#e9dcff"/>'
                  + "".join(f'<g {A("drift", 7 + i, None, i, "infinite alternate")} fill="#fff" opacity=".9">'
                            f'<circle cx="{x}" cy="{y}" r="28"/><circle cx="{x+30}" cy="{y-12}" r="34"/><circle cx="{x+64}" cy="{y}" r="26"/></g>'
                            for i, (x, y) in enumerate(((60, 170), (320, 190), (560, 160), (240, 60))))
                  + "".join(f'<g transform="translate({x} {y})"><g {A("bob", 2 + i * .3, None, i * .4)}>{HEART}</g></g>'
                            for i, (x, y) in enumerate(((150, 60), (450, 80), (690, 50), (380, 140), (90, 110))))),
})

css = []
for k, v in DECOS.items():
    css.append(f'.fr-{k}::before{{inset:-20%;border-radius:0;border:0;background:{svg(v, "-20 -20 140 140")} center/100% 100% no-repeat;'
               f'-webkit-mask:none;mask:none;box-shadow:none;animation:none;filter:drop-shadow(0 2px 4px #0007)}}.fr-{k}::after{{content:none}}')
css.append('.fr-lune::before,.fr-aureole::before,.fr-xm-givre::before{filter:drop-shadow(0 0 6px #fff4c099)}')
for k, (border, own, before, after, extra) in PF.items():
    css.append(f'.pfr.pf-{k}{{box-shadow:inset 0 0 0 2px {border};background:{own}}}.pfr.pf-{k}::before{{background:{before}}}'
               f'.pfr.pf-{k}::after{{background:{after};{extra}}}')
for k, v in BANNERS.items():
    css.append(f'.banner.bn-{k}{{background:{svg(v, "0 0 800 240", "preserveAspectRatio=" + chr(39) + "xMidYMid slice" + chr(39))} center/cover no-repeat}}')
EFFECTS = {
    "sk-petales": falling([(20, 1.1, 7, 0, "petal"), (70, .8, 9, 2, "petal"), (120, 1.2, 8, 5, "petal"), (150, .9, 10, 7, "petal")], 170, 300).replace("#c084fc", "#ffc2d9"),
    "ch-coeurs": svg("".join(f'<g transform="translate({x} 0)"><g style="--h:330px;animation:fall {t}s linear {-o}s infinite">{HEART}</g></g>'
                             for x, t, o in ((30, 7, 0), (90, 9, 3), (140, 8, 6))), "0 0 170 300"),
}
for k, v in EFFECTS.items():
    css.append(f'.pfx-{k}::before{{background:{v} 0 0/170px 300px repeat;animation:none;top:0;bottom:0}}.pfx-{k}::after{{display:none}}')
css.append('.nf-sk-rose{background:linear-gradient(90deg,#ff7aa8,#ffc2d9,#ff7aa8);background-size:200% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;animation:nf-shine 4s linear infinite}')
css.append('.nf-ch-bonbon{background:linear-gradient(90deg,#c08bff,#ff9cc4,#8fd3ff,#c08bff);background-size:300% 100%;-webkit-background-clip:text;background-clip:text;color:transparent;animation:nf-shine 5s linear infinite}')
css.append('@keyframes nf-shine{to{background-position:200% 0}}@media (prefers-reduced-motion:reduce){.nf-sk-rose,.nf-ch-bonbon{animation:none}}')
if __name__ == "__main__":                      # importable par les scripts des nouveaux packs (tools/pack_*.py)
    sys.stdout.write("\n".join(css) + "\n")
