"""Blender 5.3 • TikWave pressed metal pins (128 px, transparent).
blender -b -t 6 -P tools/blender/achievements.py
"""
from math import pi, sin, cos, tau
import sys
from pathlib import Path
from mathutils import Matrix

sys.path.insert(0,str(Path(__file__).parent))
from collection import ROOT, sc, jewel, box, polygon, disc, ring, star, pose, render

sc.cycles.samples=24
sc.view_settings.look='AgX - Medium High Contrast'
ivory='fff6de'
night='16151e'
apricot='ffac3a'

def relief(points,c,z=.21,depth=.065,bevel=.043):
    if sum(x*v-y*u for (x,y),(u,v) in zip(points,points[1:]+points[:1]))<0:
        points=points[::-1]
    polygon(points,z,c,depth,bevel)

def bar(x,y,w,h,c,z=.21,angle=0):
    box(x,y,z,w,h,c,angle,d=.068,b=min(.061,w*.9,h*.9))

def arc(x,y,r,width,start,end,c,z=.21):
    pts=[(x+rr*cos(a),y+rr*sin(a)) for rr,steps in
         [(r,range(41)),(r-width,range(40,-1,-1))]
         for i in steps for a in [start+(end-start)*i/40]]
    relief(pts,c,z,.065,.028)

def stamp(name,field,metal,turn=0):
    disc(0,0,-.045,.955,metal,.132)
    disc(0,0,.098,.872,field,.06)
    ring(.905,.071,metal,z=.10)
    ring(.82,.012,metal,z=.16)
    pose(Matrix.Rotation(-.09,4,'X') @ Matrix.Rotation(.07,4,'Y') @ Matrix.Rotation(turn,4,'Z'))
    render(ROOT/'badges'/(name+'.webp'),2.1,128,128)

# Prototype, gem, fireworks
relief([(-.18,.54),(.18,.54),(.18,.14),(.56,-.39),(.45,-.54),(-.45,-.54),(-.56,-.39),(-.18,.14)],ivory)
bar(0,.52,.265,.075,ivory)
relief([(-.39,-.395),(.39,-.395),(.19,-.09),(-.21,-.16)],'7b30da',.29,.025,.02)
jewel(.418,.257,.25,.109,.109,'eeafff')
stamp("beta","5122ad","b59aff",-.09)

relief([(-.65,.18),(-.34,.5),(.34,.5),(.65,.18),(0,-.56)],apricot)
relief([(-.32,.16),(.32,.16),(0,-.52)],'fffaaf',.28,.028,.012)
relief([(-.31,.2),(-.16,.47),(.16,.47),(.31,.2)],ivory,.28,.03,.015)
stamp("supporter","913313","ffc955")

star(-.06,.02,.22,.635,'ffdb5c',5,pi/2)
star(.45,.4,.29,.206,ivory)
star(-.53,-.37,.29,.137,ivory)
stamp("ny2027","271968","ffcd62",.16)

relief([(.24,.69),(-.51,-.08),(-.12,-.11),(-.3,-.67),(.51,.13),(.12,.12)],'fff1a2',.21,.096,.06)
stamp("fidele","eb4008","ffac45",-.07)

bar(0,-.18,.48,.34,'fd94b3')
bar(0,.14,.56,.118,ivory,.25)
bar(0,-.13,.089,.42,'ffbf53',.33)
for s in (-1,1):
    jewel(.176*s,.368,.27,.25,.12,'ffc44c',.56*s)
stamp("genereux","a70646","ff7092",-.11)

bar(0,.055,.56,.393,ivory)
relief([(-.39,-.22),(-.43,-.54),(-.023,-.28)],ivory)
for x in [-.3,0,.3]:disc(x,.077,.3,.085,"123996")
stamp("bavard","1d51c6","72d8ff",.05)

relief([(.036*sin(t)**3*16,.038*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))+.09)
        for t in (tau*i/64 for i in range(64))], "fff0e2",.23,.104,.04)
stamp("populaire","dd1442","ff9191",-.13)

for i in range(6):
    a=tau*i/6
    bar(.295*cos(a),.295*sin(a),.335,.066,ivory,.23,a)
    jewel(.548*cos(a),.548*sin(a),.236,.106,.106,ivory)
disc(0,0,.31,.152,'ffcc51')
stamp("noel2026","007554","75eeb6",.09)

for tier,metal in enumerate(['ed956e','ccdcf3','ffbe33'],1):
    # Earned tiers share a metal rim and central enamel.
    relief([(-.56,.36),(0,.60),(.56,.36),(.48,-.24),(0,-.64),(-.48,-.24)],metal)
    star(0,.03,.312,.401,'00543b',4)
    stamp(f'quetes-t{tier}',"007662",metal)

    arc(0,.07,.45,.115,pi,2*pi,ivory)
    bar(0,-.425,.065,.14,ivory)
    bar(0,-.54,.27,.062,ivory)
    bar(0,.225,.245,.37,metal)
    for y in (.16,.315):bar(0,y,.163,.03,'482268',.28)
    stamp(f'createur-t{tier}',"63239c",metal,.16)

    arc(0,-.016,.587,.143,0,pi,ivory)
    for sign in (-1,1):
        bar(.439*sign,-.212,.159,.265,metal)
        bar(.30*sign,-.212,.048,.221,ivory,.26)
    stamp(f'ecoute-t{tier}',"104aa3",metal,-.062)

    for i in (0,1,2):
        x,y=(i-1)*.135,(1-i)*.127
        disc(x,y,.213+i*.081,.437,[ivory,'3d2c47',metal][i])
    disc(x,y,.431,.213,night)
    disc(x,y,.49,.068,ivory)
    star(.405,.394,.43,.231,ivory)
    stamp(f'collec-t{tier}',"5e214d",metal,.13)
