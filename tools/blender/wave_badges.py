"""Badges 3D du logo Wave (6 teintes) : rendu Cycles fond transparent, puis WebP 128 et 64 px dans badges/.

    blender -b -P tools/blender/wave_badges.py -- <dossier brut>
    python tools/blender/wave_badges.py <dossier brut>      (Pillow : recadre, centre, exporte)
"""
import math
import os
import sys

if "bpy" not in sys.modules:
    try:
        import bpy
    except ImportError:
        bpy = None
else:
    import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TIERS = ["t0", "t1", "t2", "t3", "t4", "t5"]
S = 0.01
BARS = [(112, 300), (160, 262), (208, 222)]
WAVE = [(256, 337), (256, 240), (296, 162), (360, 162), (404, 162), (428, 194), (428, 228),
        (428, 256), (408, 274), (384, 274), (364, 274), (350, 260), (350, 242)]
ZS = 0.8                                  # aplatissement du tube : bombé mais pas rond


def P(x, y, z=0):
    return ((x - 270) * S, z, -(y - 255) * S)


def tube(name, pts, rad, bez=False):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = rad * S
    cu.bevel_resolution = 10
    cu.resolution_u = 24
    sp = cu.splines.new("BEZIER" if bez else "POLY")
    if bez:
        sp.bezier_points.add(len(pts) // 3)
        for i, bp in enumerate(sp.bezier_points):
            bp.co = P(*pts[i * 3])
            bp.handle_left_type = bp.handle_right_type = "FREE"
            bp.handle_left = P(*pts[i * 3 - 1]) if i else P(*pts[0])
            bp.handle_right = P(*pts[i * 3 + 1]) if i < len(sp.bezier_points) - 1 else P(*pts[-1])
    else:
        sp.points.add(len(pts) - 1)
        for p, c in zip(sp.points, pts):
            p.co = (*P(*c), 1)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def ball(pt, rad):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=rad * S, location=P(*pt), segments=32, ring_count=16)
    return bpy.context.object


def mat(tier):
    m = bpy.data.materials.new(tier)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    L = nt.links

    def ramp(stops, fac):
        r = nt.nodes.new("ShaderNodeValToRGB")
        for i, (p, c) in enumerate(stops):
            if i >= len(r.color_ramp.elements):
                r.color_ramp.elements.new(p)
            r.color_ramp.elements[i].position = p
            r.color_ramp.elements[i].color = c
        m = nt.nodes.new("ShaderNodeMath")        # objet -0.9..0.9 -> 0..1
        m.operation = "MULTIPLY_ADD"
        m.inputs[1].default_value = 0.55
        m.inputs[2].default_value = 0.5
        L.new(fac, m.inputs[0])
        L.new(m.outputs[0], r.inputs[0])
        return r.outputs[0]

    def set_(**k):
        for a, v in k.items():
            b.inputs[a.replace("_", " ")].default_value = v

    if tier in ("t0", "t5"):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        L.new(tc.outputs["Object"], sep.inputs[0])
    if tier == "t0":                      # océan : cyan clair en haut, bleu profond en bas
        c = ramp([(0, (0.0, 0.03, 0.5, 1)), (.5, (0.0, 0.2, 1.0, 1)), (1, (0.0, 0.7, 1.0, 1))], sep.outputs["Z"])
        L.new(c, b.inputs["Base Color"])
        set_(Metallic=0.15, Roughness=0.14, Coat_Weight=1.0, Coat_Roughness=0.03)
    elif tier == "t1":
        set_(Base_Color=(0.72, 0.30, 0.10, 1), Metallic=1.0, Roughness=0.24, Coat_Weight=0.3)
    elif tier == "t2":
        set_(Base_Color=(0.88, 0.9, 0.95, 1), Metallic=1.0, Roughness=0.12)
    elif tier == "t3":
        set_(Base_Color=(1.0, 0.55, 0.06, 1), Metallic=1.0, Roughness=0.2, Coat_Weight=0.4)
    elif tier == "t4":
        set_(Base_Color=(0.0, 0.3, 0.26, 1), Metallic=0.0, Roughness=0.05, Coat_Weight=1.0,
             Transmission_Weight=0.2, Emission_Color=(0.0, 0.45, 0.35, 1), Emission_Strength=0.25, IOR=1.58)
    else:                                 # holographique : teinte pilotée par l'angle (normale) et la position
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.35
        add = nt.nodes.new("ShaderNodeMath")
        add.operation = "ADD"
        L.new(lw.outputs["Facing"], add.inputs[0])
        L.new(sep.outputs["Z"], add.inputs[1])
        wr = nt.nodes.new("ShaderNodeMath")
        wr.operation = "MULTIPLY"
        L.new(sep.outputs["X"], wr.inputs[0])
        wr.inputs[1].default_value = 0.9
        mix = nt.nodes.new("ShaderNodeMath")
        mix.operation = "ADD"
        L.new(wr.outputs[0], mix.inputs[0])
        L.new(lw.outputs["Facing"], mix.inputs[1])
        c = ramp([(0, (0.0, 0.9, 1, 1)), (.33, (0.4, 0.15, 1, 1)), (.66, (1, 0.05, 0.7, 1)), (1, (0.1, 1, 0.8, 1))], mix.outputs[0])
        L.new(c, b.inputs["Base Color"])
        set_(Metallic=0.5, Roughness=0.12, Coat_Weight=1.0, Coat_Roughness=0.02)
    return m


def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 96
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 8
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = 1024
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    try:
        sc.view_settings.view_transform = "Standard"       # AgX délavait l'or et l'holo
        sc.view_settings.look = "None"
    except Exception:
        pass
    w = bpy.data.worlds.new("W")
    sc.world = w
    nt = w.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    bg = nt.nodes.new("ShaderNodeBackground")
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs[0])
    nt.links.new(bg.outputs[0], out.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.3, (0.12, 0.13, 0.17, 1)
    e[1].position, e[1].color = 0.8, (0.6, 0.62, 0.68, 1)
    for pos, v in ((0.45, .5), (0.5, 2), (0.58, 2), (0.63, .4)):
        el = e.new(pos)
        el.color = (v, v, v * 1.05, 1)
    for loc, en, sz, col in (((-3, -4, 4), 700, 4, (1, .97, .92)), ((4, -3, 1), 450, 3, (.85, .92, 1)), ((0, 3, 2), 600, 3, (1, 1, 1))):
        d = bpy.data.lights.new("L", "AREA")
        d.energy, d.size, d.color = en, sz, col
        o = bpy.data.objects.new("L", d)
        o.location = loc
        sc.collection.objects.link(o)
        t = o.constraints.new("TRACK_TO")
        t.track_axis, t.up_axis = "TRACK_NEGATIVE_Z", "UP_Y"
    cam = bpy.data.cameras.new("C")
    cam.type = "ORTHO"
    cam.ortho_scale = 3.6
    co = bpy.data.objects.new("C", cam)
    co.location = (0, -8, 0)
    co.rotation_euler = (math.pi / 2, 0, 0)
    sc.collection.objects.link(co)
    sc.camera = co


def build(tier):
    scene()
    m = mat(tier)
    parts = [tube("w", WAVE, 20, bez=True), ball(WAVE[0], 20), ball(WAVE[-1], 20)]
    for x, top in BARS:
        parts += [tube("b", [(x, top + 18), (x, 334)], 18), ball((x, top + 18), 18), ball((x, 334), 18)]
    root = bpy.data.objects.new("root", None)
    bpy.context.scene.collection.objects.link(root)
    for o in parts:
        o.parent = o.parent or root
        o.data.materials.append(m)
        if o.type == "MESH":
            for p in o.data.polygons:
                p.use_smooth = True
    root.scale = (1, ZS, 1)
    root.rotation_euler = (math.radians(-8), math.radians(-14), math.radians(10))   # léger 3/4


def blender_main():
    out = sys.argv[sys.argv.index("--") + 1]
    os.makedirs(out, exist_ok=True)
    for t in TIERS:
        build(t)
        bpy.context.scene.render.filepath = os.path.join(out, t + ".png")
        bpy.ops.render.render(write_still=True)


def pillow_main():
    from PIL import Image
    src = sys.argv[1]
    dst = os.path.join(ROOT, "badges")
    os.makedirs(dst, exist_ok=True)
    for t in TIERS:
        im = Image.open(os.path.join(src, t + ".png")).convert("RGBA")
        im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox())
        k = 115 / max(im.size)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        big = Image.new("RGBA", (128, 128))
        big.paste(im, ((128 - im.width) // 2, (128 - im.height) // 2))
        for name, img in ((f"wave-{t}.webp", big), (f"wave-{t}@64.webp", big.resize((64, 64), Image.LANCZOS))):
            p = os.path.join(dst, name)
            img.save(p, "WEBP", quality=88, alpha_quality=90, method=6)
            print(name, os.path.getsize(p))


if __name__ == "__main__":
    blender_main() if bpy else pillow_main()
