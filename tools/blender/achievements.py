"""Transparent TikWave profile pins. blender -b -t 6 -P tools/blender/achievements.py"""
import sys
from pathlib import Path
from math import sin, cos, pi, tau
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
from collection import ROOT, sc, jewel, box, polygon, ring, star, pose, render, gold, white, ink

sc.cycles.samples = 20
sc.view_settings.look = 'AgX - Medium High Contrast'


def save(key, slant=.12, scale=2.24):
    pose(Matrix.Rotation(-.19, 4, 'X') @ Matrix.Rotation(.23, 4, 'Y')
         @ Matrix.Rotation(slant, 4, 'Z'))
    render(ROOT / 'badges' / (key + '.webp'), scale, 128, 128)


def enamel(points, color, depth=.2, edge=.14, z=0):
    # Keep the front face pointing towards the camera.
    area = sum(x*v - y*u for (x,y),(u,v) in zip(points, points[1:]+points[:1]))
    polygon(points if area > 0 else points[::-1], z, color, depth, edge)


def soft(x, y, z, w, h, color, depth=.2):
    box(x, y, z, w, h, color, d=depth, b=.88*min(w,h,depth))


# Alchemist's flask with a violet meniscus and bubbles
enamel([(-.29,.87),(.29,.87),(.29,.22),(.94,-.77),(.82,-.94),(-.82,-.94),(-.94,-.77),(-.29,.22)], 'a695ff')
soft(0,.84,0,.43,.13,'6225ed',.29)
enamel([(-.73,-.78),(.73,-.78),(.34,-.13),(-.39,-.24)],'7624ef',.095,.075,.22)
for x,y,r in [(-.29,-.53,.115),(.21,-.37,.074),(.51,.44,.126)]:
    jewel(x,y,.31,r,r,white)
save('beta', -.14)

# Golden cut stone
enamel([(-1,.27),(-.6,.81),(.6,.81),(1,.27),(0,-.92)], 'f9890a', .25,.095)
enamel([(-.46,.25),(.46,.25),(0,-.86)],gold,.055,.034,.25)
enamel([(-.44,.29),(.44,.29),(.22,.77),(-.22,.77)], 'ffe899',.05,.03,.25)
star(-.67,.59,.35,.32,white)
save('supporter')

# Midnight
jewel(0,0,0,.95,.95,'332694',d=.31)
ring(.9,.093,gold,z=.1)
star(0,0,.32,.82,gold,5,pi/2)
star(.69,.68,.39,.33,white)
save('ny2027',-.12)

# Streak
enamel([(-.11,1.05),(.34,.69),(.46,.14),(.7,.47),(.87,-.25),(.58,-.8),
        (0,-1),(-.54,-.84),(-.89,-.39),(-.81,.34),(-.52,.04),(-.19,.47)],'ff4816',.245,.205)
enamel([(.05,.35),(.44,-.36),(.27,-.78),(0,-.89),(-.42,-.64),(-.34,-.15),(-.17,-.28)],'ffbf13',.13,.12,.25)
save('fidele',-.1)

# Bow and parcel
soft(0,-.28,0,.81,.62,'e3196b',.36)
soft(0,.21,0,.94,.22,'ff5287',.42)
soft(0,-.22,.31,.16,.68,gold)
for sign in [-1,1]:
    jewel(.28*sign,.6,0,.44,.235,gold,.57*sign)
jewel(0,.51,.19,.22,.21,'ff8c17')
save('genereux',-.18)

soft(0,.12,0,.95,.7,'227bf7',.32)
enamel([(-.65,-.31),(-.63,-.99),(.05,-.42)],'227bf7',.19,.1)
for x in [-.48,0,.48]:
    jewel(x,.12,.32,.145,.145,white)
save('bavard')

# Rounded heart
enamel([(0,.5),(.34,.82),(.78,.76),(1,.37),(.91,-.06),(0,-.98),
        (-.91,-.06),(-1,.37),(-.78,.76),(-.34,.82)],'fa1244',.29,.27)
jewel(-.58,.45,.29,.082,.165,'ffb6b8',-.57,d=.03)
save('populaire',-.16)

jewel(0,-.13,0,.85,.85,'d40831',d=.72)
soft(0,.66,0,.33,.2,gold)
ring(.21,.068,gold,y=.86)
star(-.1,-.28,.73,.46,white,6)
save('noel2026',-.19,2.4)

for tier, metal in enumerate(['d77a40','d8e6ff','ffb208'], 1):
    enamel([(-.96,.68),(0,1.03),(.96,.68),(.84,-.38),(0,-1.06),(-.84,-.38)],metal)
    enamel([(-.72,.51),(0,.78),(.72,.51),(.61,-.27),(0,-.78),(-.61,-.27)],'029974',.08,.075,.2)
    star(0,.03,.315,.57,white,4)
    save('quetes-t'+str(tier),-.11,2.34)

    # Vocal mic
    soft(0,-.36,0,.19,.7,metal)
    jewel(0,.36,0,.63,.63,'9539df')
    soft(0,.31,0,.69,.1,metal,.65)
    jewel(-.24,.67,.48,.13,.087,white,.6)
    save('createur-t'+str(tier),-.58)

    # Headphones
    arc = [(r*cos(i*pi/40),r*sin(i*pi/40)-.04)
           for r,steps in [(.99,range(41)),(.68,range(40,-1,-1))] for i in steps]
    enamel(arc,metal,.17,.12)
    for side in [-1,1]:
        soft(side*.66,-.42,0,.23,.47,'1740cb',.35)
        soft(side*.9,-.38,.02,.155,.33,metal,.25)
    save('ecoute-t'+str(tier),.16,2.32)

    # Treasure chest
    soft(0,-.25,0,.92,.54,'184577',.4)
    soft(0,.38,0,.94,.34,metal,.41)
    for x in [-.7,.7]:
        soft(x,-.29,.37,.11,.48,metal,.12)
    soft(0,-.03,.44,.3,.28,metal,.12)
    jewel(0,.01,.58,.104,.122,ink)
    star(.54,.7,.38,.35,white)
    save('collec-t'+str(tier),-.11,2.45)
