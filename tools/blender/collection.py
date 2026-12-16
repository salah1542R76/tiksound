"""Blender 5.3: blender -b -t 6 -P tools/blender/collection.py [-- turntable art lunar-dream ...].
Original hard-surface models in XY. Camera along Z. Avatar radius = 1.
"""
import bpy
import sys
from pathlib import Path
from math import sin, cos, pi, tau
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
only = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 12
sc.cycles.max_bounces = 3
sc.cycles.use_denoising = True
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'WEBP'
sc.render.image_settings.color_mode = 'RGBA'
sc.render.image_settings.quality = 91
sc.view_settings.view_transform = 'AgX'
sc.world = bpy.data.worlds.new("Studio")
sc.world.color = (.26,.27,.32)
bpy.ops.object.camera_add(location=(0,0,9))
cam = sc.camera = bpy.context.object
cam.data.type = 'ORTHO'
for pos, energy, size, tint in [((-3,4,4),460,3,(1,.91,.8)),((4,1,2),310,2,(.65,.78,1)),((0,-4,4),140,4,(1,.7,.65))]:
    bpy.ops.object.light_add(type='AREA', location=pos)
    lamp=bpy.context.object
    lamp.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    lamp.data.energy, lamp.data.size, lamp.data.color=energy,size,tint

gold='ffb439'
white='fff2da'
ink='11121d'
silver='ccd4e1'
materials={}
def finish(c, metal=.28):
    ob=bpy.context.object
    if (c,metal) not in materials:
        mat=bpy.data.materials.new(c)
        mat.use_nodes=True
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=[(v/255)**2.2 for v in bytes.fromhex(c)]+[1]
        bs.inputs['Roughness'].default_value=.27
        bs.inputs['Metallic'].default_value=metal
        materials[c,metal]=mat
    ob.data.materials.append(materials[c,metal])
    return ob

def jewel(x,y,z,w,h,c,a=0,d=None,cut=False):
    if cut: bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,location=(x,y,z))
    else: bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14,location=(x,y,z))
    o=finish(c,.65 if c in (gold,silver) else .18)
    o.scale=(w,h,d or min(w,h))
    o.rotation_euler.z=a
    if not cut:
        for p in o.data.polygons: p.use_smooth=True

def ring(r,t,c,x=0,y=0,z=0):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=t,major_segments=128,minor_segments=12,location=(x,y,z))
    o=finish(c,.69)
    for p in o.data.polygons: p.use_smooth=True

def polygon(points,z,c,h=.055,b=.013):
    n=len(points)
    me=bpy.data.meshes.new("Cut")
    me.from_pydata([(x,y,z+side*h) for side in (-1,1) for x,y in points],[],
        [list(reversed(range(n))),list(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
    o=bpy.data.objects.new("Enamel",me)
    sc.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o
    finish(c)
    mod=o.modifiers.new('Round','BEVEL')
    mod.width=b
    mod.segments=4
    o.modifiers.new('Normals','WEIGHTED_NORMAL')

def box(x,y,z,w,h,c,a=0,d=.045,b=.012):
    polygon([(x+i*cos(a)-j*sin(a),y+i*sin(a)+j*cos(a)) for i,j in [(-w,-h),(w,-h),(w,h),(-w,h)]],z,c,d,b)

def disc(x,y,z,r,c,h=.035):
    polygon([(x+r*cos(tau*i/96),y+r*sin(tau*i/96)) for i in range(96)],z,c,h,.006)

def star(x,y,z,r,c,n=4,a=0):
    polygon([(x+cos(i*pi/n+a)*r*(.43 if i%2 else 1),y+sin(i*pi/n+a)*r*(.43 if i%2 else 1)) for i in range(2*n)],z,c,.042,.014)

def render(path,scale,w=400,h=400):
    cam.data.ortho_scale=scale
    sc.render.resolution_x,sc.render.resolution_y=w,h
    path.parent.mkdir(parents=True,exist_ok=True)
    sc.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    for o in list(sc.objects):
        if o.type=='MESH': bpy.data.objects.remove(o,do_unlink=True)

# Posed like the turntable: the whole object leans towards the viewer
from mathutils import Matrix
POSE=Matrix.Rotation(-.26,4,'X') @ Matrix.Rotation(.19,4,'Y') @ Matrix.Rotation(-.20,4,'Z')
def pose(m=POSE):
    bpy.context.view_layer.update()
    for o in list(sc.objects):
        if o.type=='MESH': o.matrix_world=m @ o.matrix_world

# The label (cover of the current song) and the tonearm move in the app: index.html places them with the same POSE (.dk-lab, .dk-arm)
if __name__ == '__main__' and (not only or 'turntable' in only):
    sc.render.image_settings.quality = 75
    red='fb4424'
    box(0,0,0,1.61,1.24,'292734',d=.16,b=.11)
    box(0,0,.13,1.61,1.24,red,d=.095,b=.085)
    x=-.23
    disc(x,0,.26,1.12,ink)
    ring(1.09,.026,silver,x,0,.3)
    disc(x,0,.33,1.063,'151421')
    for i in range(43):
        ring(.41+.0145*i,.005 if i%11 else .009,'292936',x,0,.367)
    disc(x,0,.37,.391,'ff602a')
    for cx,cy,r in [(1.22,.81,.24),(1.29,-.87,.136),(-1.36,-.97,.115)]:
        disc(cx,cy,.26,r,ink)
        disc(cx,cy,.34,r*.76,silver,.07)
        ring(r*.65,.014,white,cx,cy,.41)
    box(1.36,-.025,.23,.034,.39,ink)
    box(1.36,.1,.298,.092,.057,silver)
    for i in range(7): box(-1.475,-.35+i*.12,.23,.05,.009,ink,d=.009,b=.003)
    pose()
    render(ROOT/'turntable.webp',4.04,830,740)
    box(1.115,.188,.472,.044,.66,silver,-.17)
    box(.855,-.57,.47,.245,.044,silver,.68)
    box(.63,-.75,.46,.17,.086,ink,.68)
    box(.61,-.77,.51,.084,.063,white,.68)
    disc(1.22,.81,.5,.1,silver,.05)
    pose()
    render(ROOT/'turntable-arm.webp',4.04,830,740)

# Objects for empty screens and big actions (art/<name>.webp)
LEAN=Matrix.Rotation(-.95,4,'X') @ Matrix.Rotation(-.5,4,'Z')      # seen from above, three quarters
def cube(x,y,z,w,h,d,c,b=.05): box(x,y,z,w,h,c,d=d,b=b)
def record(x,y,z,r,c,ry=0,rz=0):
    """A vinyl standing on its edge (spun around Y, then Z)."""
    before=set(sc.objects)
    disc(0,0,0,r,ink,.02)
    for i in range(6): ring(r*(.48+.085*i),.006,'343342',0,0,.026)
    disc(0,0,.012,r*.36,c,.02)
    disc(0,0,.03,r*.06,white,.02)
    bpy.context.view_layer.update()
    for o in set(sc.objects)-before: o.matrix_world=Matrix.Translation((x,y,z)) @ Matrix.Rotation(rz,4,'Z') @ Matrix.Rotation(pi/2+ry,4,'X') @ o.matrix_world
if __name__ == '__main__' and (not only or 'art' in only):
    sc.render.image_settings.quality = 80
    red,teal,wood='fb4424','1aa7a0','d98a3d'
    # crate of records
    for y,c,t in [(-.42,red,.16),(-.14,teal,.08),(.14,gold,0),(.42,'8b6bff',-.1)]: record(.04*sin(y*9),y,.62,.82,c,t)
    for y in (-.74,.74):
        for z in (.12,.46): cube(0,y,z,1.06,.05,.13,wood,.03)
    for x in (-1.03,1.03):
        for z in (.12,.46): cube(x,0,z,.05,.74,.13,wood,.03)
        for y in (-.74,.74): cube(x,y,.3,.08,.08,.36,'a85f22',.03)
    cube(0,0,-.03,1.0,.7,.04,'a85f22',.02)
    pose(Matrix.Translation((0,-.27,0)) @ LEAN)
    render(ROOT/'art'/'crate.webp',3.35,420,360)
    # cassette
    cube(0,0,0,1.25,.8,.16,'2b2836',.09)
    cube(0,.06,.15,1.12,.6,.05,red,.06)
    cube(0,.3,.21,.95,.2,.02,white,.03)
    for i in range(3): cube(-.1,.39-i*.09,.235,.7,.008,.004,'c9b99a',.002)
    cube(0,-.14,.2,.62,.2,.03,ink,.09)
    for x in (-.4,.4):
        disc(x,-.14,.24,.155,white,.02)
        disc(x,-.14,.262,.07,ink,.02)
        for i in range(6): box(x+.115*cos(i*pi/3),-.14+.115*sin(i*pi/3),.265,.028,.02,ink,i*pi/3,d=.012,b=.004)
    cube(0,-.14,.235,.17,.1,.01,'4a4658',.02)
    polygon([(-.7,-.8),(.7,-.8),(.6,-.6),(-.6,-.6)],.17,'3b3748',.05,.02)
    for x in (-.4,.4): disc(x,-.7,.23,.05,ink,.01)
    for x in (-1.13,1.13):
        for y in (-.68,.68): jewel(x,y,.16,.045,.045,silver)
    pose()
    render(ROOT/'art'/'cassette.webp',2.95,420,360)
    # compass
    disc(0,0,0,1.06,'b97a1e',.13)
    ring(1.0,.09,gold,0,0,.13)
    disc(0,0,.12,.93,white,.03)
    ring(.78,.012,'c9b99a',0,0,.155)
    for i in range(24): box(.85*cos(i*pi/12),.85*sin(i*pi/12),.16,.05 if i%6==0 else .028,.012,ink,i*pi/12,d=.008,b=.003)
    star(0,0,.15,.6,teal,4,pi/4)
    star(0,0,.19,.72,'2b2836',4)
    for s,c in ((1,red),(-1,silver)): polygon([(s*.1*cos(.75+pi/2),s*.1*sin(.75+pi/2)),(s*.7*cos(.75),s*.7*sin(.75)),(-s*.1*cos(.75+pi/2),-s*.1*sin(.75+pi/2))][::s],.29,c,.035,.012)
    jewel(0,0,.34,.09,.09,gold,d=.07)
    cube(0,1.16,.04,.1,.12,.09,gold,.04)
    ring(.17,.04,gold,0,1.38,.05)
    pose(Matrix.Translation((0,-.17,0)) @ POSE)
    render(ROOT/'art'/'compass.webp',3.5,420,360)
    # mystery box
    cube(0,0,0,.72,.72,.7,'7c4dff',.08)
    cube(0,0,.82,.8,.8,.14,'9a73ff',.06)
    cube(0,0,.02,.735,.15,.71,gold,.03); cube(0,0,.02,.15,.735,.71,gold,.03)
    cube(0,0,.83,.815,.16,.145,gold,.03); cube(0,0,.83,.16,.815,.145,gold,.03)
    for s in (-1,1): jewel(s*.28,.02*s,1.13,.3,.17,gold,s*.5,d=.15)
    jewel(0,0,1.1,.12,.12,gold,d=.12)
    pose(Matrix.Translation((0,-.22,0)) @ LEAN)
    star(-.98,.95,.3,.16,white); star(1.05,.75,.3,.11,gold); star(.98,-.75,.3,.09,white)
    render(ROOT/'art'/'mystery.webp',3.3,420,360)

sc.render.image_settings.quality = 91
# Each edition has a different enamel, mounting and silhouette.
editions={
    'christmas-magic':('c51122','147950','holly'),
    'frozen-aurora':('4389ec','89f6ff','ice'),
    'sakura-garden':('ff6599','ffb8cb','flower'),
    'kawaii-cat':('fd769f','fff0c3','cat'),
    'lunar-dream':('6644cd',gold,'moon'),
    'miami-nights':('cf157b','36e9de','sun'),
    'israel':('235fe6',white,'hex'),
    'algerie':('138951','ec203a','moon'),
    'dark-folklore':('236449','df8324','forest'),
    'ink-steel':('2e374a','db2234','helm'),
    'starlight-magic':('de51ae','7cb9ff','star'),
    'lunar-new-year':('ca1220',gold,'lantern'),
    'mermaid-melodies':('03afa6','ff8cca','shell'),
    'magic-portals':('813df6','45fada','portal'),
    'shark-attack':('16759d',white,'teeth'),
    'midnight-mantas':('192e87','23d8ff','ray'),
    'autumn-leaves':('b43d14','ff9c18','autumn'),
    'ancient-greece':('2241a1',gold,'laurel'),
    'frog-pond':('67b92c','ffd34a','frog'),
    'crystal-cavern':('642acb','d897ff','crystal'),
    'saint-valentin':('c41042','ff77ae','heart'),
    'spring-garden':('41ac65','ff8096','tulip'),
    'summer-beach':('00afca','ff9e14','sun'),
    'halloween-night':('572491','ff690a','pumpkin'),
    'jade-dragon':('068465',gold,'scales')
}
for name,(c,f,m) in (editions.items() if __name__ == '__main__' else ()):
    if only and name not in only: continue
    trim=silver if m in ('ice','ray','moon','teeth','crystal','hex','portal') else gold
    ring(1.005,.058,c)
    ring(.959,.013,trim,z=.04)
    ring(1.075,.016,trim)
    for i in range(24):
        a=i*tau/24
        r=.043 if i%3 else .069
        jewel(1.048*cos(a),1.048*sin(a),.045,r,r,trim if i%3 else f)
    for sign in (-1,1):
        for i in range(3):
            a=.21*i+.23
            x,y=sign*1.025*cos(a),-1.025*sin(a)
            if m in ('laurel','autumn','holly','forest','spring','tulip','scales'):
                for s in (-1,1):
                    jewel(x+sign*s*.067,y,.11,.071,.168,f if s==1 else c,-sign*(a+s*.74),cut=m=='scales')
            elif m in ('crystal','ice','helm','portal','star'):
                jewel(x,y,.12,.098,.212-i*.035,f if i%2==0 else c,sign*(1.15-a),cut=True)
            else:
                jewel(x,y,.10,.079,.079,white if i==1 else f)
        star(sign*.894,.61,.16,.122,white,4)
        jewel(sign*.80,.745,.1,.04,.04,trim)
    if m=='helm':
        # Kabuto with two swept brass horns.
        for sign in (-1,1):
            pts=[(sign*x,y) for x,y in [(0,.92),(.49,.89),(.82,1.26),(.41,1.08),(0,1.03)]]
            polygon(pts[::sign],.12,trim)
            for k in range(3):
                box(sign*(.873+k*.054),.54-k*.105,.125-k*.028,.154,.065,ink,sign*.28)
                jewel(sign*(.94+k*.047),.57-k*.105,.198,.028,.028,f)
        disc(0,1,.24,.167,f)
        ring(.154,.021,trim,0,1,.286)
        star(0,1,.33,.109,trim)
    elif m=='scales':
        # Two horns, whiskers and a pearl held by the dragon.
        for sign in (-1,1):
            for i in range(4):
                jewel(sign*(.19+i*.103),1.061-i*.031,.12-i*.011,.085,.174,f,-sign*(.51+i*.21),cut=True)
            jewel(sign*.128,1.05,.23,.147,.097,c,-sign*.32)
            jewel(sign*.134,1.055,.316,.062,.032,white,-sign*.38)
            jewel(sign*.117,1.054,.348,.016,.028,ink)
            jewel(sign*.236,.908,.23,.186,.018,f,sign*.22)
        jewel(0,.965,.26,.162,.09,c)
        jewel(0,.863,.3,.085,.085,white)
    elif m in ('forest','autumn'):
        for sign in (-1,1):
            if m=='forest':
                pts=[(sign*x,y) for x,y in [(.22,.91),(.44,.894),(.93,1.016),(.69,1.04),(.78,1.27),(.57,1.018),(.42,1.08),(.44,1.31),(.31,1.067)]]
                polygon(pts[::sign],.107,f,.05,.024)
            else:
                pts=[(sign*x,y) for x,y in [(.02,1.023),(.27,.99),(.246,1.32)]]
                polygon(pts[::sign],.11,c)
        jewel(0,1.023,.15,.289,.218,c)
        for sign in (-1,1):
            jewel(sign*.117,.952,.30,.15,.075,white,sign*.56)
            jewel(sign*.117,1.04,.36,.038,.047,ink)
        jewel(0,.899,.40,.061,.043,ink)
    elif name=='miami-nights':
        disc(0,1.02,.105,.25,'ff8438')
        for k in range(4):
            box(0,.88+k*.064,.162,.208,.016,c,d=.014)
        for sign in (-1,1):
            box(sign*.535,.982,.12,.019,.182,ink,-sign*.12)
            for k in range(5):
                a=k*.8-.08
                jewel(sign*.55+.104*cos(a),1.13+.08*sin(a),.2,.15,.043,f,a)
    elif m=='sun':
        star(0,1.026,.127,.326,f,12)
        disc(0,1.026,.191,.185,'ff7b13')
        for sign in (-1,1):
            jewel(sign*.081,1.053,.237,.071,.061,ink)
            jewel(sign*.065,1.074,.301,.028,.012,white,.6)
        for k in range(7):
            a=pi*1.23+k*.28
            jewel(.112*cos(a),1.041+.112*sin(a),.246,.018,.018,ink)
    elif m=='ice':
        for k in range(6):
            a=tau*k/6+pi/2
            box(.151*cos(a),1.024+.151*sin(a),.12,.154,.024,f,a)
            for sign in (-1,1):
                box(.191*cos(a)-sign*.037*sin(a),1.024+.191*sin(a)+sign*.037*cos(a),.121,.068,.018,white,a+sign*.75)
        jewel(0,1.024,.19,.114,.114,c,cut=True)
    elif m=='portal':
        for radius, color in [(.256,c),(.198,trim),(.14,f),(.078,c)]:
            ring(radius,.029,color,0,1.026,.168-radius*.24)
        for k in range(4):
            a=k*pi/2
            jewel(.254*cos(a),1.026+.254*sin(a),.18,.055,.055,f)
    elif m in ('cat','frog'):
        for s in (-1,1):
            x=s*.59
            if m=='frog':
                jewel(x,.89,.11,.231,.227,c)
                jewel(x,.91,.3,.162,.151,white)
                jewel(x,.914,.423,.084,.105,ink)
                jewel(x-.04,.961,.5,.025,.025,white)
            else:
                for scale,z,color in [(1,.04,c),(.63,.15,f)]:
                    pts=[(x+s*u*scale,.91+v*scale) for u,v in [(-.36,.07),(.21,-.29),(.174,.37)]]
                    polygon(pts[::s],z,color,.074,.05)
    elif m in ('flower','tulip','holly','heart','lantern','pumpkin'):
        for x,y,r in [(-.43,.973,.235),(.48,.95,.18),(.725,-.749,.15)]:
            if m=='heart':
                polygon([(x+r*16*sin(t)**3/16,y+r*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))/16) for t in [-n*tau/64 for n in range(64)]],.16,c,.067,.028)
            elif m in ('lantern','pumpkin'):
                for k in (-1,1): box(x,y+k*r,.14,r*.46,.033,trim if m=='lantern' else '68a938')
                for i in (-2,2,-1,1,0): jewel(x+i*r*.38,y,.15-i*i*.015,.48*r,r*(1-.056*i*i),c if m=='lantern' else f)
                if m=='pumpkin':
                    for s in (-1,1): star(x+s*r*.47,y+.012,.27,.055,ink,3,pi/2)
            else:
                n=3 if m in ('holly','tulip') else 5
                for j in range(n):
                    a=tau*j/n+pi/2
                    jewel(x+.53*r*cos(a),y+.53*r*sin(a),.145,r*.63,r*.45,c if m=='holly' else f,a)
                jewel(x,y,.238,r*.38,r*.38,trim)
    elif m=='teeth':
        for s in (-1,1):
            for i in range(9):
                a=(i-4)*.205
                star(.978*sin(a),s*.978*cos(a),.12,.117,white,3,-s*pi/2-s*a)
    elif m=='moon':
        pts=[(cos(a),sin(a)) for a in [1.01+i*(tau-2.02)/36 for i in range(37)]]
        pts += [(.65+.854*cos(a),.854*sin(a)) for a in [4.57-i*2.86/32 for i in range(33)]]
        polygon([(-.32+.272*x,1.015+.272*y) for x,y in pts],.15,f,.06,.02)
        star(-.17,1.02,.16,.118,f,5,pi/2)
        star(.516,.93,.14,.169,white)
    elif m in ('shell','crystal','laurel'):
        for i in range(-4,5):
            a=i*.31
            jewel(.244*sin(a),.923+.215*cos(a),.125,.065,.154-abs(i)*.013,f if i%2==0 else trim,-a,cut=m=='crystal')
        jewel(0,.957,.216,.145,.145,white if m=='shell' else c)
    elif m=='ray':
        polygon([(-.57,1.2),(-.32,.93),(0,.83),(.32,.93),(.57,1.2),(.18,1.08),(0,1.18),(-.18,1.08)],.12,f)
        jewel(0,1,.2,.129,.19,c)
    else:
        star(0,1.035,.13,.28,f,6 if m=='hex' else 5,pi/2)
        jewel(0,1.035,.20,.099,.099,c,cut=True)
        for s in (-1,1): star(s*.432,.982,.12,.121,trim)
    star(0,-1.034,.137,.157,trim if m!='ice' else white,4)
    render(ROOT/'packs'/name/'enamel.webp',2.8)
