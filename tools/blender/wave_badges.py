"""Ribbon and record, modelled for the six Wave membership pins.
blender -b -t 6 -P tools/blender/wave_badges.py
"""
from math import sin, cos, pi
from pathlib import Path
import sys
import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
from collection import ROOT, sc, pose, render, finish, ring

sc.cycles.samples = 32
sc.view_settings.look = 'AgX - Medium High Contrast'
# Screen-space centreline, in the same proportions as the launcher icon.
spans = [
    [(50,273),(60,177),(106,161),(127,294)],
    [(127,294),(150,432),(184,369),(210,257)],
    [(210,257),(235,133),(270,157),(290,279)],
    [(290,279),(310,416),(355,389),(378,218)],
    [(378,218),(392,112),(410,83),(431,145)],
]
# One pigment per tier. Neutral lights preserve its hue in the folds.
sc.world.color = (.4, .4, .4)
for lamp in bpy.data.lights:
    lamp.color = (1, 1, 1)
    lamp.size *= 1.4
    lamp.energy *= .76
tiers = ['ff631e', 'fb4789', '359aff', 'ffb708', '02cd96', '9154ff']


def ribbon(tint):
    meshes = bpy.data.meshes.new("Pressed vinyl")
    obj = bpy.data.objects.new("Wave",meshes)
    sc.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    finish(tint,.55)
    verts,faces=[],[]
    n=80
    width=40
    for i,control in enumerate(spans):
        for j in range(n+int(i==len(spans)-1)):
            t=j/n
            a=1-t
            blend=[a**3,3*t*a*a,3*t*t*a,t**3]
            tangent=[-3*a*a,3*a*a-6*t*a,6*t*a-3*t*t,3*t*t]
            x,y=[sum(v*b for v,b in zip(axis,blend)) for axis in zip(*control)]
            dx,dy=[sum(v*b for v,b in zip(axis,tangent)) for axis in zip(*control)]
            length=(dx**2+dy**2)**.5
            z=.145*sin((i+t)*pi*1.35)+.022*(i+t)
            radius=min(.172,.069+.27*(i+t))
            for k in range(width):
                angle=2*pi*k/width
                r=radius*cos(angle)
                verts.append(((x-256)/224+r*dy/length,(248-y)/224+r*dx/length,
                              z+.116*sin(angle)))
            if i+j:
                for k in range(width):
                    base=(i*n+j-1)*width
                    b=base+k
                    c=base+(k+1)%width
                    faces.append((b,b+width,c+width,c))
    faces.extend([tuple(range(width)),tuple(reversed(range(len(verts)-width,len(verts))))])
    meshes.from_pydata(verts,[],faces)
    meshes.update()
    for poly in meshes.polygons:
        poly.use_smooth=True
    # A recessed spindle, modelled entirely in the same finish.
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=.212, depth=.15,
                                       location=(.78,.451,.455))
    cap=finish(tint,.48)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=.06, depth=.32,
                                       location=(.78,.451,.455))
    hole=bpy.context.object
    cut=cap.modifiers.new("Spindle", "BOOLEAN")
    cut.object=hole
    cut.operation='DIFFERENCE'
    hole.hide_render=True
    bevel=cap.modifiers.new('Rim','BEVEL')
    bevel.width=.017
    bevel.segments=4
    cap.modifiers.new('Normals','WEIGHTED_NORMAL')
    ring(.196,.017,tint,.78,.451,.53)


for i,tint in enumerate(tiers):
    for size,suffix in [(128,''),(64,'@64')]:
        ribbon(tint)
        pose(Matrix.Rotation(.015,4,'Z'))
        render(ROOT/'badges'/f'wave-t{i}{suffix}.webp',2.16,size,size)
