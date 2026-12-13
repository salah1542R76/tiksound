"""Blender 5.3 · blender -b -t 6 -P tools/blender/profile_sets.py [-- lunar-dream ...].
Small transparent dioramas for profile cards and matching particles for profile effects.
"""
import sys
from pathlib import Path
import bpy
from math import sin, cos, pi, tau

sys.path.insert(0, str(Path(__file__).parent))
from collection import ROOT, box, disc, editions, gold, ink, jewel, polygon, render, ring, silver, star, white, only


def heart(x, y, z, r, color):
    polygon([(x+r*sin(t)**3,y+r*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))/16)
             for t in [-n*tau/64 for n in range(64)]],z,color,.08,.033)


def sparkle(x,y,z,r):
    if m == 'heart':
        heart(x,y,z,r,c)
    elif m in ('flower','tulip','holly','laurel','autumn','forest','frog'):
        for i in range(5):
            a=i*tau/5
            jewel(x+r*.51*cos(a),y+r*.51*sin(a),z,r*.48,r*.32,f,a)
        jewel(x,y,z+r*.27,r*.33,r*.33,gold)
    elif m in ('crystal','ice','scales','helm','portal'):
        jewel(x,y,z,r*.77,r,c,cut=True)
        jewel(x,y,z+.45*r,r*.43,r*.66,f,cut=True)
    elif m in ('ray','teeth','shell'):
        jewel(x,y,z,r*.9,r*.9,c)
        jewel(x-r*.32,y+r*.36,z+r*.79,r*.2,r*.16,white)
    else:
        star(x,y,z,r,f,6 if m=='hex' else 5,pi/2)
        jewel(x,y,z+.064,r*.33,r*.33,gold)


def leaf(x,y,angle,length,color,z=.22):
    jewel(x+.5*length*cos(angle),y+.5*length*sin(angle),z,length*.55,length*.18,color,angle)


def animal():
    ear = m in ('cat','autumn','forest')
    if ear:
        for s in (-1,1):
            polygon([(s*x,y) for x,y in [(.15,.43),(.63,.1),(.62,.87)]][::s],.2,c,.1,.05)
            polygon([(s*x,y) for x,y in [(.27,.44),(.54,.24),(.55,.69)]][::s],.31,'ff9179')
    jewel(0,0,.24,.68,.5,c,d=.37)
    for s in (-1,1):
        x=s*.32
        if m=='frog':
            jewel(x,.33,.32,.259,.26,c)
            jewel(x,.34,.525,.189,.189,white)
        else:
            jewel(s*.203,-.14,.522,.271,.195,white)
        y=.34 if m=='frog' else .095
        jewel(x,y,.668,.067,.093,ink)
        jewel(x-.018,y+.035,.74,.02,.02,white)
        jewel(s*.44,-.06,.573,.085,.044,'ff766c')
        jewel(s*.32,-.438,.526,.15,.1,c)
    if m!='frog':
        jewel(0,-.077,.724,.089,.059,ink)
    else:
        for i in range(-4,5):
            jewel(i*.04,-.11+.004*i*i,.608,.024,.024,ink)


def scene():
    # Elliptical enamel plinth and stepped landscape.
    jewel(0,-.545,-.42,1.22,.344,c,d=.23)
    jewel(0,-.484,-.26,1.234,.29,trim,d=.153)
    jewel(0,-.437,-.18,1.207,.273,f,d=.11)
    if m in ('cat','frog','autumn','forest'):
        for s in (-1,1):
            for i in range(3):
                leaf(s*.65,-.48,pi/2-s*(.11+i*.5),.85-i*.13,f if i%2 else c,.04)
        animal()
    elif name=='miami-nights' or m=='sun':
        disc(0,.27,-.32,.584,'ff8231')
        if name=='miami-nights':
            for j in range(5):
                box(0,.27-j*.088,-.22,.576-.01*j*j,.016,c)
        for s in (-1,1):
            box(s*.805,.04,.05,.038,.538,'6c3942',-.16*s)
            for i in range(6):
                leaf(s*.891,.55,i*tau/6,.39,'288472' if m=='sun' else f)
        for i in range(3):
            jewel(.12*i-.19,-.45+i*.085,.15,.53-i*.11,.027,white)
    elif m in ('flower','tulip','holly','laurel','lantern'):
        if m=='holly':
            for k in range(3):
                h=.3*k
                polygon([(-.6+k*.113,-.32+h),(.6-k*.113,-.32+h),(0,.33+h)],.16+k*.09,f,.06,.052)
            star(0,.853,.52,.163,gold,5,pi/2)
            for x,y in [(.26,-.1),(-.32,-.18),(-.181,.204),(.087,.442)]:
                jewel(x,y,.53,.094,.094,c)
        elif m=='laurel':
            for i in (-2,-1,0,1,2):
                box(i*.29,.016,.06,.097,.484,white,b=.04)
                box(i*.29,.42,.13,.122,.058,trim)
            polygon([(-.89,.486),(.89,.486),(0,.903)],.15,white)
            star(0,.65,.26,.139,trim)
        elif m=='lantern':
            for x,y in [(-.72,.4),(0,.07),(.72,.4)]:
                for i in (-2,2,-1,1,0):
                    jewel(x+.11*i,y,.22-abs(i)*.068,.137,.37,c)
                for s in (-1,1): box(x,y+s*.36,.31,.16,.043,gold)
                box(x,y-.533,.3,.047,.124,gold)
                star(x,y,.375,.104,f)
        else:
            for i,(x,y) in enumerate([(-.62,.16),(.03,.54),(.61,.20)]):
                box(x,(y-.42)/2,.05,.025,(y+.42)/2,'23794b')
                leaf(x,-.29,1.06 if i%2 else 2.19,.47,'65b34d')
                sparkle(x,y,.34,.38)
    elif m in ('teeth','ray','shell'):
        for i in range(7):
            a=i*.44
            leaf(0,-.391,a,1.17 if m=='shell' else .91,f if i%2 else c)
        if m=='shell':
            jewel(0,-.106,.478,.34,.34,white)
        elif m=='ray':
            polygon([(-1.07,.7),(-.58,.184),(0,-.11),(.58,.184),(1.07,.7),(.32,.44),(0,.64),(-.32,.44)],.38,c)
            jewel(0,.32,.44,.28,.4,c)
            for s in (-1,1): jewel(s*.14,.443,.717,.055,.05,white)
        else:
            polygon([(-.48,-.26),(.53,-.26),(.22,.35),(.55,.911),(-.11,.65)],.51,'174361')
            for i in range(5): jewel(.38*i-.76,-.28,.6,.23,.122,white)
    elif m in ('ice','crystal','scales','helm'):
        for i in range(-3,4):
            h=.691-abs(i)*.102
            jewel(i*.274,h-.425,.22-.04*abs(i),.282,h,c if i%2 else f,-i*.21,cut=True)
        if m in ('helm','scales'):
            for s in (-1,1):
                leaf(0,-.12,pi/2-s*.95,1.083,gold,.57)
            disc(0,-.08,.684,.26,trim)
            star(0,-.08,.749,.21,c,5)
    elif m=='pumpkin':
        for x,y in [(-.728,-.2),(.728,-.2),(0,.134)]:
            box(x,y+.419,.13,.066,.132,'578444',-.23)
            for i in (-2,2,-1,1,0): jewel(x+i*.17,y,.28-i*i*.064,.253,.428,f)
            for s in (-1,1): star(x+s*.205,y+.045,.536,.10,ink,3,pi/2)
            box(x,y-.162,.55,.137,.037,ink)
    elif m=='heart':
        for x,y,r in [(-.738,-.017,.31),(.721,-.085,.29),(0,.256,.601)]:
            heart(x,y,.32,r,c if x==0 else f)
            jewel(x-.41*r,y+.45*r,.425,.17*r,.07*r,white,.71)
    else:
        if m=='moon':
            pts=[(cos(a),sin(a)) for a in [1.01+i*(tau-2.02)/36 for i in range(37)]]
            pts+=[(.65+.854*cos(a),.854*sin(a)) for a in [4.57-i*2.86/32 for i in range(33)]]
            polygon([(-.126+.71*x,.156+.71*y) for x,y in pts],.123,f,.13,.041)
            star(.28,.195,.214,.328,f,5,pi/2)
        elif m=='portal':
            for i in range(5): ring(.674-i*.114,.049,f if i%2 else c,0,.228,.17-i*.07)
        else:
            sparkle(0,.215,.34,.709)
        for i in range(7): jewel(i*.26-.78,-.44+.084*sin(i*8),.32,.242,.152,white)
    for x,y,r in [(-1.11,.22,.11),(.831,.723,.127),(1.077,.394,.071)]:
        star(x,y,.41,r,trim)


for name,(c,f,m) in editions.items():
    if only and name not in only: continue
    trim=silver if m in ('ice','ray','moon','teeth','crystal','hex','portal') else gold
    scene()
    render(ROOT/'packs'/name/'scene.webp',2.92,360,262)
    sparkle(0,0,.15,.81)
    render(ROOT/'packs'/name/'spark.webp',2.03,80,80)
