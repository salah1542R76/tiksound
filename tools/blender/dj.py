"""Tête 3D du DJ (index.html, .dj-face) : tête blanche, visière noire, écouteurs. Les yeux sont dessinés en CSS.

    blender -b -P tools/blender/dj.py -- dj.png
    python tools/blender/dj.py dj.png          (Pillow : écrit dj.webp à la racine, 320 px)
"""
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def render(out):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene

    def mat(name, color, rough, metal=0, coat=0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        for k, v in {"Base Color": (*color, 1), "Roughness": rough, "Metallic": metal, "Coat Weight": coat}.items():
            b.inputs[k].default_value = v
        return m
    white = mat("white", (.82, .83, .86), .28, 0, .6)
    black = mat("black", (.006, .006, .01), .06, 0, 1)
    dark = mat("dark", (.03, .03, .036), .42)
    steel = mat("steel", (.6, .61, .66), .2, 1)

    def add(kind, m, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), sub=0, bevel=0, **kw):
        getattr(bpy.ops.mesh, f"primitive_{kind}_add")(location=loc, rotation=rot, **kw)
        o = bpy.context.object
        o.scale = scale
        bpy.ops.object.transform_apply(location=False, rotation=False)
        if bevel:
            x = o.modifiers.new("b", "BEVEL"); x.width = bevel; x.segments = 8
        if sub:
            x = o.modifiers.new("s", "SUBSURF"); x.levels = x.render_levels = sub
        bpy.ops.object.shade_smooth()
        o.data.materials.append(m)
        return o
    def pebble(m, loc, scale, cube):                     # galet : sphère tirée vers le cube
        o = add("uv_sphere", m, loc=loc, scale=scale, segments=128, ring_count=64)
        x = o.modifiers.new("c", "CAST"); x.cast_type = "CUBOID"; x.factor = cube; x.size = 0
        return o
    # tête ronde, visière bombée devant (-Y)
    pebble(white, (0, 0, 0), (1.22, 1.05, 1.16), .1)
    pebble(steel, (0, -.4, -.06), (1.0, .78, .76), .16)
    pebble(black, (0, -.47, -.06), (.93, .785, .69), .16)
    # casque audio
    add("torus", dark, loc=(0, .05, .1), rot=(math.pi / 2, 0, 0), major_radius=1.15, minor_radius=.11, major_segments=96, minor_segments=24)
    for s in (-1, 1):
        r = (0, math.pi / 2, 0)
        add("cylinder", dark, loc=(s * 1.16, -.04, -.04), rot=r, radius=.56, depth=.34, vertices=96, bevel=.13)
        add("cylinder", white, loc=(s * 1.36, -.04, -.04), rot=r, radius=.47, depth=.16, vertices=96, bevel=.07)
        add("torus", steel, loc=(s * 1.45, -.04, -.04), rot=r, major_radius=.3, minor_radius=.022, major_segments=72)
    def light(loc, power, size, color=(1, 1, 1)):
        d = bpy.data.lights.new("l", "AREA"); d.energy = power; d.size = size; d.color = color
        o = bpy.data.objects.new("l", d); o.location = loc
        sc.collection.objects.link(o)
        c = o.constraints.new("TRACK_TO"); c.target = aim; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    aim = bpy.data.objects.new("aim", None); aim.location = (0, 0, .05); sc.collection.objects.link(aim)
    light((-3, -4, 4), 420, 2.4)
    light((4, -2.5, 1), 170, 2, (.8, .88, 1))
    light((0, 4, 3), 380, 2)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.25, .26, .3, 1)
    cam = bpy.data.cameras.new("c"); cam.lens = 70
    co = bpy.data.objects.new("c", cam); co.location = (0, -7, .4); sc.collection.objects.link(co); sc.camera = co
    c = co.constraints.new("TRACK_TO"); c.target = aim; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 160
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = 640
    sc.view_settings.view_transform = "AgX"
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    if "bpy" in sys.modules or "--" in sys.argv:
        render(os.path.abspath(sys.argv[sys.argv.index("--") + 1]))
    else:
        from PIL import Image
        im = Image.open(sys.argv[1]).convert("RGBA").resize((320, 320), Image.LANCZOS)
        im.save(os.path.join(ROOT, "dj.webp"), quality=86, method=6)
        print(os.path.getsize(os.path.join(ROOT, "dj.webp")), im.getbbox())
