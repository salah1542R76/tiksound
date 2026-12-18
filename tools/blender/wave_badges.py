"""Ribbon and record, modelled for the six Wave membership pins.
blender -b -t 6 -P tools/blender/wave_badges.py
"""
from math import sin, cos, pi
from pathlib import Path
import sys
import bpy
from mathutils import Matrix

sys.path.insert(0, str(Path(__file__).parent))
from collection import ROOT, sc, disc, pose, render, finish, ring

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
tiers = [
    ('16141b','ff6b0e','ffda95'),
    ('b0552a','ed9b67','fff1dc'),
    ('7991ad','e3edff','ffffff'),
    ('ff9300','ffda42','fffbd7'),
    ('028b77','42fbd7','fcffc6'),
    ('8541e7','fdb4ff','8efaff'),
]

def ribbon(colors):
    meshes = bpy.data.meshes.new("Pressed vinyl")
    obj = bpy.data.objects.new("Wave",meshes)
    sc.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    for tint in colors[:2]:
        finish(tint,.44)
    verts,faces,finishes=[],[],[]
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
                    finishes.append(int(k in (0,1,18,19) or dy>0 and i+j/n<4))
    faces.extend([tuple(range(width)),tuple(reversed(range(len(verts)-width,len(verts))))])
    finishes.extend([0,0])
    meshes.from_pydata(verts,[],faces)
    meshes.update()
    for poly,mat in zip(meshes.polygons,finishes):
        poly.material_index=mat
        poly.use_smooth=True
    disc(.78,.451,.42,.217,'191921',.055)
    ring(.198,.019,colors[1],.78,.451,.486)
    disc(.78,.451,.49,.155,colors[2])
    disc(.78,.451,.54,.046,'131219',.018)

for i,colors in enumerate(tiers):
    for size,suffix in [(128,''),(64,'@64')]:
        ribbon(colors)
        pose(Matrix.Rotation(.015,4,'Z'))
        render(ROOT/'badges'/f'wave-t{i}{suffix}.webp',2.16,size,size)
