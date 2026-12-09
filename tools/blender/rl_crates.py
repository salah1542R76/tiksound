"""Caisses de drop TikWave (pack RL DROP) modélisées et rendues dans Blender 5.3 (Cycles, fond transparent).
Créations originales : caisse octogonale à coins blindés, charnières, verrou, grilles, noyau lumineux.

    blender -b -P tools/blender/rl_crates.py -- <mode> <dossier>
    mode : test (1 image par rareté) | spin (24 vues par rareté) | seq (ouverture, 32 images) | shelf (3 caisses) | all

Les PNG bruts vont dans <dossier> ; tools/blender/rl_strips.py les assemble en bandes WebP (packs/rl-drop/).
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["test", "."]
MODE, OUT = ARGS[0], ARGS[1]
os.makedirs(OUT, exist_ok=True)
H, C = 1.0, 0.42                     # demi-largeur et chanfrein de l'octogone du corps
Z0, ZL, ZT = 0.16, 0.98, 1.30        # bas du corps, joint couvercle, haut du couvercle
RAD = math.radians


# ── Scène ─────────────────────────────────────────────────────────────────────
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 40
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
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
    e[0].position, e[0].color = 0.42, (0.004, 0.004, 0.006, 1)
    e[1].position, e[1].color = 0.75, (0.16, 0.17, 0.2, 1)
    for pos, v in ((0.5, .03), (0.545, .03), (0.56, .9), (0.585, .9), (0.6, .04), (0.66, .04)):  # bande de studio : reflet net sur le métal
        el = e.new(pos)
        el.color = (v, v, v * 1.05, 1)
    bg.inputs[1].default_value = 0.7
    return sc


def light(name, loc, energy, size, col=(1, 1, 1), target=(0, 0, 0.6)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = energy, size, col
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def studio(rim=(1, 1, 1)):
    light("key", (-3.2, -4.2, 4.4), 900, 2.6, (1, .95, .88))
    light("fill", (4.5, -2.5, 1.6), 220, 4.0, (.8, .88, 1))
    light("rimL", (-2.6, 3.6, 2.8), 650, 1.6, rim)
    light("rimR", (3.0, 3.2, 2.2), 450, 1.4, rim)
    light("top", (0, 0, 6), 110, 3.5, (1, 1, 1))


def camera(dist, elev, target_z, lens=70):
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    ob = bpy.data.objects.new("cam", cd)
    bpy.context.scene.collection.objects.link(ob)
    a = RAD(elev)
    ob.location = (0, -dist * math.cos(a), target_z + dist * math.sin(a))
    d = Vector((0, 0, target_z)) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = ob
    return ob


# ── Matières ──────────────────────────────────────────────────────────────────
def mat(name, base, metal=0., rough=.4, coat=0., emit=None, es=0., wear=None, checker=None, stripes=None, trans=0.):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*base, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = .05
    if trans:
        p.inputs["Transmission Weight"].default_value = trans
    if emit:
        p.inputs["Emission Color"].default_value = (*emit, 1)
        p.inputs["Emission Strength"].default_value = es
    L = nt.links
    if wear:  # peinture usée : métal nu sur les arêtes vives + rayures, crasse dans les creux
        ao_in = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao_in.inside, ao_in.only_local = True, True
        ao_in.inputs["Distance"].default_value = .035
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
        ao.only_local = True
        ao.inputs["Distance"].default_value = .25
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 9
        noise.inputs["Detail"].default_value = 12
        mx = nt.nodes.new("ShaderNodeMath")
        mx.operation = "SUBTRACT"
        L.new(noise.outputs["Fac"], mx.inputs[0])
        L.new(ao_in.outputs["AO"], mx.inputs[1])
        rp = nt.nodes.new("ShaderNodeValToRGB")
        rp.color_ramp.elements[0].position = .02
        rp.color_ramp.elements[1].position = .1
        L.new(mx.outputs[0], rp.inputs[0])
        mixc = nt.nodes.new("ShaderNodeMix")
        mixc.data_type = "RGBA"
        mixc.inputs[6].default_value = (*base, 1)
        mixc.inputs[7].default_value = (*wear, 1)
        L.new(rp.outputs[0], mixc.inputs[0])
        grime = nt.nodes.new("ShaderNodeMix")
        grime.data_type = "RGBA"
        grime.blend_type = "MULTIPLY"
        grime.inputs[0].default_value = .7
        L.new(mixc.outputs[2], grime.inputs[6])
        L.new(ao.outputs["Color"], grime.inputs[7])
        L.new(grime.outputs[2], p.inputs["Base Color"])
        L.new(rp.outputs[0], p.inputs["Metallic"])
        rr = nt.nodes.new("ShaderNodeMapRange")
        rr.inputs[3].default_value, rr.inputs[4].default_value = rough, .28
        L.new(rp.outputs[0], rr.inputs[0])
        L.new(rr.outputs[0], p.inputs["Roughness"])
    if checker:  # fibre de carbone : damier fin tissé
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ck = nt.nodes.new("ShaderNodeTexChecker")
        ck.inputs["Scale"].default_value = checker
        ck.inputs["Color1"].default_value = (*base, 1)
        ck.inputs["Color2"].default_value = (base[0] * 2.6, base[1] * 2.6, base[2] * 2.8, 1)
        L.new(tc.outputs["Object"], ck.inputs["Vector"])
        L.new(ck.outputs["Color"], p.inputs["Base Color"])
    if stripes:  # bandes de danger jaunes et noires
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sp = nt.nodes.new("ShaderNodeSeparateXYZ")
        L.new(tc.outputs["Object"], sp.inputs[0])
        a1 = nt.nodes.new("ShaderNodeMath")
        a1.operation = "ADD"
        L.new(sp.outputs["X"], a1.inputs[0])
        L.new(sp.outputs["Z"], a1.inputs[1])
        a2 = nt.nodes.new("ShaderNodeMath")
        a2.operation = "SUBTRACT"
        L.new(a1.outputs[0], a2.inputs[0])
        L.new(sp.outputs["Y"], a2.inputs[1])
        mu = nt.nodes.new("ShaderNodeMath")
        mu.operation = "MULTIPLY"
        mu.inputs[1].default_value = 5.5
        L.new(a2.outputs[0], mu.inputs[0])
        fr = nt.nodes.new("ShaderNodeMath")
        fr.operation = "FRACT"
        L.new(mu.outputs[0], fr.inputs[0])
        gt = nt.nodes.new("ShaderNodeMath")
        gt.operation = "GREATER_THAN"
        gt.inputs[1].default_value = .5
        L.new(fr.outputs[0], gt.inputs[0])
        mixc = nt.nodes.new("ShaderNodeMix")
        mixc.data_type = "RGBA"
        mixc.inputs[6].default_value = (*stripes[0], 1)
        mixc.inputs[7].default_value = (*stripes[1], 1)
        L.new(gt.outputs[0], mixc.inputs[0])
        L.new(mixc.outputs[2], p.inputs["Base Color"])
    return m


def mats(k):
    """Jeu de matières par rareté : r = Import, g = Exotique, m = Marché noir."""
    M = {"chrome": mat("chrome", (.92, .92, .94), 1, .07),
         "rubber": mat("rubber", (.018, .018, .02), 0, .75),
         "slot": mat("slot", (.005, .005, .006), 0, .9),
         "steel": mat("steel", (.11, .115, .125), 1, .38, wear=(.55, .56, .58))}
    if k == "r":
        col = (1, .07, .05)
        M["paint"] = mat("paint", (.24, .01, .008), 0, .5, .12, wear=(.62, .62, .64))
        M["lid"] = M["paint"]
        M["trim"] = M["steel"]
        M["plinth"] = mat("hazard", (0, 0, 0), .2, .5, stripes=((.75, .48, .02), (.02, .02, .022)))
        M["glass"] = mat("glassr", (.3, .02, .02), 0, .05, emit=col, es=1.6)
        M["seam"] = mat("seamr", (0, 0, 0), emit=col, es=7)
    elif k == "g":
        col = (1, .62, .16)
        M["paint"] = mat("carbon", (.012, .012, .014), 0, .32, 1, checker=90)
        M["trim"] = mat("gold", (1, .7, .3), 1, .2)
        M["lid"] = mat("goldbr", (.95, .62, .24), 1, .32)
        M["gem"] = mat("gem", (1, .5, .08), .3, .05, emit=col, es=1.4)
        M["plinth"] = mat("goldb", (.85, .55, .2), 1, .3)
        M["glass"] = mat("glassg", (.9, .55, .1), 0, .02, emit=col, es=1.8)
        M["seam"] = mat("seamg", (0, 0, 0), emit=col, es=9)
    else:
        col = (1, .08, .7)
        M["paint"] = mat("obsid", (.01, .008, .012), .5, .18, 1)
        M["lid"] = mat("gunm", (.03, .027, .034), 1, .45, wear=(.22, .2, .24))
        M["trim"] = M["lid"]
        M["plinth"] = M["lid"]
        M["glass"] = mat("glassm", (.4, .02, .3), 0, .02, emit=col, es=2.4)
        M["seam"] = mat("seamm", (0, 0, 0), emit=col, es=14)
    M["col"] = col
    return M


# ── Géométrie ─────────────────────────────────────────────────────────────────
def link(ob, parent):
    bpy.context.scene.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def finish(ob, m, bevel=.02, seg=3, smooth=35, mats_=None):
    for mm in (mats_ or [m]):
        ob.data.materials.append(mm)
    if bevel:
        md = ob.modifiers.new("bv", "BEVEL")
        md.width, md.segments, md.limit_method = bevel, seg, "ANGLE"
        md.angle_limit = RAD(30)
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob], selected_editable_objects=[ob]):
        for md in list(ob.modifiers):
            bpy.ops.object.modifier_apply(modifier=md.name)
        if smooth:
            bpy.ops.object.shade_smooth_by_angle(angle=RAD(smooth))
    return ob


def oct_pts(h, c):
    return [(h, -h + c), (h, h - c), (h - c, h), (-h + c, h), (-h, h - c), (-h, -h + c), (-h + c, -h), (h - c, -h)]


def prism(name, h, c, z0, z1, m, parent=None, bevel=.025, inset=None, m2=None, smooth=35):
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y, z0)) for x, y in oct_pts(h, c)])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0, z1 - z0), verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if inset:
        top = max(bm.faces, key=lambda q: q.calc_center_median().z + q.normal.z)
        bmesh.ops.inset_region(bm, faces=[top], thickness=inset[0], depth=inset[1])
        if m2:
            top.material_index = 1
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me), parent)
    return finish(ob, m, bevel, mats_=[m, m2] if m2 else None, smooth=smooth)


def box(name, dims, loc, rz, m, parent=None, bevel=.012, seg=2, rx=0):
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.active_object
    ob.scale = dims
    bpy.ops.object.transform_apply(scale=True)
    for c in ob.users_collection:
        c.objects.unlink(ob)
    link(ob, parent)
    ob.location, ob.rotation_euler = loc, (rx, 0, rz)
    return finish(ob, m, bevel, seg)


def prim(kind, loc, rot, m, parent=None, bevel=0, smooth=40, **kw):
    getattr(bpy.ops.mesh, "primitive_" + kind + "_add")(**kw)
    ob = bpy.context.active_object
    for c in ob.users_collection:
        c.objects.unlink(ob)
    link(ob, parent)
    ob.location, ob.rotation_euler = loc, rot
    return finish(ob, m, bevel, smooth=smooth)


def on_face(ang, dist, along=0., out=0.):
    """Point sur une face verticale d'angle `ang` (normale), à `dist` du centre, décalé de `along` sur la face."""
    a = RAD(ang)
    return (math.cos(a) * (dist + out) - math.sin(a) * along, math.sin(a) * (dist + out) + math.cos(a) * along)


DIAG = (2 * H - C) / math.sqrt(2)


def crate(k, root):
    """Construit une caisse ; renvoie (pivot du couvercle, lumière intérieure, plaque lumineuse intérieure)."""
    M = mats(k)
    col = M["col"]
    pm = M["paint"]
    # socle, corps, joint lumineux
    prism("plinth", H * 1.07, C * 1.07, 0, Z0 + .02, M["plinth"], root, .03)
    prism("rubberline", H * 1.03, C * 1.03, Z0 + .02, Z0 + .045, M["rubber"], root, .005)
    prism("body", H, C, Z0 + .04, ZL - .02, pm, root, .03)
    prism("seam", H * .985, C * .985, ZL - .025, ZL + .003, M["seam"], root, 0, smooth=0)
    # couvercle (enfant d'un pivot sur l'arête arrière)
    piv = bpy.data.objects.new("lidpivot", None)
    link(piv, root)
    piv.location = (0, H * 1.05, ZL)
    lid = bpy.data.objects.new("lid", None)
    link(lid, piv)
    lid.location = (0, -H * 1.05, -ZL)
    prism("lidbody", H * 1.05, C * 1.05, ZL + .005, ZT, M["lid"], lid, .035, inset=(.13, -.045))
    # intérieur lumineux (vu seulement quand le couvercle s'ouvre)
    glow = prism("inner", H * .9, C * .9, ZL - .06, ZL - .04, mat("innerglow", (0, 0, 0), emit=col, es=.9), root, 0, smooth=0)
    ld = bpy.data.lights.new("innerL", "POINT")
    ld.color, ld.energy, ld.shadow_soft_size = col, 0, .4
    il = link(bpy.data.objects.new("innerL", ld), root)
    il.location = (0, 0, ZL + .25)

    if k == "r":  # Import : industriel, blindé, boulonné
        for ang in (45, 135, 225, 315):
            x, y = on_face(ang, DIAG, out=.045)
            box("guard", (.46, .09, ZL - Z0 + .06), (x, y, (ZL + Z0) / 2 + .01), RAD(ang - 90), M["steel"], root, .02)
            for z in (.3, .58, .86):
                for s in (-.15, .15):
                    bx, by = on_face(ang, DIAG, s, .095)
                    prim("cylinder", (bx, by, z), (RAD(90), 0, RAD(ang - 90)), M["chrome"], root, vertices=6, radius=.032, depth=.03)
            x, y = on_face(ang, DIAG * 1.05, out=.04)  # coin du couvercle
            box("lidcap", (.4, .08, .3), (x, y, ZL + .16), RAD(ang - 90), M["steel"], lid, .02)
        prism("band", H * 1.018, C * 1.018, .52, .6, M["steel"], root, .012)
        for ang in (0, 180):  # grilles d'aération latérales
            x, y = on_face(ang, H, out=.012)
            box("ventframe", (.62, .03, .42), (x, y, .57), RAD(ang - 90), M["steel"], root, .01)
            for i in range(5):
                x, y = on_face(ang, H, out=.03)
                box("slot", (.5, .02, .035), (x, y, .41 + i * .08), RAD(ang - 90), M["slot"], root, .004)
        for sx in (-1, 1):  # poignées latérales + plaque boulonnée du couvercle
            prim("torus", (sx * (H + .005), 0, .84), (0, 0, 0), M["chrome"], root, major_radius=.2, minor_radius=.028, major_segments=32, minor_segments=10)
            for sy in (-.2, .2):
                box("hmount", (.05, .07, .09), (sx * (H + .02), sy, .84), 0, M["steel"], root, .01)
        box("lidplate", (.8, .56, .05), (0, 0, ZT - .03), 0, M["steel"], lid, .015)
        for bx in (-.32, .32):
            for by in (-.2, .2):
                prim("cylinder", (bx, by, ZT), (0, 0, 0), M["chrome"], lid, vertices=6, radius=.035, depth=.04)
        lock = (.34, .1, .38)
    elif k == "g":  # Exotique : carbone, filets d'or, facettes, gemme
        for ang in (45, 135, 225, 315):
            x, y = on_face(ang, DIAG, out=.02)
            box("goldedge", (.34, .05, ZL - Z0 + .04), (x, y, (ZL + Z0) / 2 + .01), RAD(ang - 90), M["trim"], root, .022, 1)
            for z in (.34, .7):
                bx, by = on_face(ang, DIAG, 0, .055)
                prim("ico_sphere", (bx, by, z), (0, 0, 0), M["glass"], root, smooth=0, subdivisions=1, radius=.045)
            x, y = on_face(ang, DIAG * 1.05, out=.02)
            box("lidgold", (.22, .05, .3), (x, y, ZL + .16), RAD(ang - 90), M["trim"], lid, .02, 1)
        prism("band", H * 1.01, C * 1.01, .56, .585, M["trim"], root, .006)
        prism("band2", H * 1.01, C * 1.01, .62, .632, M["trim"], root, .004)
        for ang in (0, 180):
            x, y = on_face(ang, H, out=.012)
            box("goldframe", (.66, .025, .44), (x, y, .57), RAD(ang - 90), M["trim"], root, .008, 1)
            x, y = on_face(ang, H, out=.03)
            box("carbonpanel", (.6, .02, .38), (x, y, .57), RAD(ang - 90), M["paint"], root, .006, 1)
        prism("pin", H * .97, C * .97, ZT - .05, ZT - .036, M["trim"], lid, .004)
        prism("toppanel", H * .9, C * .9, ZT - .05, ZT - .03, M["paint"], lid, .006)
        # gemme taillée au centre du couvercle, sertie d'or
        prism("gembezel", .3, .125, ZT - .05, ZT + .03, M["trim"], lid, .015)
        g = prim("ico_sphere", (0, 0, ZT + .1), (0, 0, RAD(18)), M["gem"], lid, smooth=0, subdivisions=1, radius=.25)
        g.scale = (1, 1, .7)
        lock = (.26, .07, .3)
    else:  # Marché noir : obsidienne, plaques disjointes, énergie qui fuit des jointures
        for ang in (45, 135, 225, 315):
            x, y = on_face(ang, DIAG, out=.004)
            box("leak", (.06, .02, ZL - Z0 - .02), (x, y, (ZL + Z0) / 2 + .01), RAD(ang - 90), M["seam"], root, 0)
            for (z0, z1) in ((Z0 + .06, .44), (.48, .7), (.74, ZL - .04)):
                for s in (-.11, .11):
                    bx, by = on_face(ang, DIAG, s, .035)
                    box("plate", (.15, .06, z1 - z0), (bx, by, (z0 + z1) / 2), RAD(ang - 90 + (8 if s > 0 else -8)), M["lid"], root, .015)
            x, y = on_face(ang, DIAG * 1.05, out=.02)
            box("lidplate", (.36, .06, .28), (x, y, ZL + .16), RAD(ang - 90), M["lid"], lid, .02)
        for ang in (0, 180):
            for i in range(4):
                x, y = on_face(ang, H, out=.01)
                box("eslot", (.52, .02, .03), (x, y, .44 + i * .09), RAD(ang - 90), M["seam"], root, 0)
        # anneau d'énergie + pyramide sombre au centre du couvercle
        prism("ering", .34, .14, ZT - .05, ZT - .02, M["seam"], lid, 0, smooth=0)
        prism("bmtop", H * .9, C * .9, ZT - .05, ZT - .035, M["paint"], lid, .006)
        prism("pyrbase", .3, .125, ZT - .05, ZT + .04, M["lid"], lid, .015)
        prim("cone", (0, 0, ZT + .14), (0, 0, RAD(22.5)), M["paint"], lid, smooth=0, vertices=8, radius1=.24, radius2=.02, depth=.2)
        lock = (.3, .08, .34)
    # avant : verrou (sur le couvercle) + noyau lumineux à iris (sur le corps)
    lw, ld_, lh = lock
    box("hasp", (lw, ld_, lh), (0, -H * 1.05 - ld_ / 2 + .01, ZL + .02), 0, M["trim"] if k != "r" else M["steel"], lid, .02)
    prim("cylinder", (0, -H * 1.05 - ld_ + .005, ZL - .03), (RAD(90), 0, 0), M["glass"], lid, vertices=16, radius=.04, depth=.02)
    zc = .47
    prim("cylinder", (0, -H - .012, zc), (RAD(90), 0, 0), M["glass"], root, vertices=32, radius=.25, depth=.03)
    prim("torus", (0, -H - .03, zc), (RAD(90), 0, 0), M["chrome"] if k == "r" else M["trim"], root,
         major_radius=.26, minor_radius=.042, major_segments=40, minor_segments=10)
    for i in range(6):  # lames de l'iris
        a = i * 60 + 15
        bx, bz = math.cos(RAD(a)) * .14, math.sin(RAD(a)) * .14
        ob = box("blade", (.2, .012, .055), (bx, -H - .032, zc + bz), 0, M["steel"] if k != "g" else M["trim"], root, .004, 1)
        ob.rotation_euler = (0, -RAD(a + 70), 0)
    prim("uv_sphere", (0, -H - .03, zc), (RAD(90), 0, 0), M["glass"], root, segments=16, ring_count=8, radius=.055)
    # charnières arrière
    for x in (-.42, .42):
        prim("cylinder", (x, H * 1.05 + .02, ZL), (0, RAD(90), 0), M["chrome"], root, vertices=20, radius=.055, depth=.26)
        box("hingeleaf", (.24, .015, .14), (x, H * 1.04, ZL - .06), 0, M["steel"], root, .004)
        box("hingeleaf2", (.24, .015, .12), (x, H * 1.08, ZL + .06), 0, M["steel"], lid, .004)
    # pieds
    for ang in (45, 135, 225, 315):
        x, y = on_face(ang, DIAG * .95)
        box("foot", (.3, .2, .06), (x, y, -.02), RAD(ang - 90), M["rubber"], root, .02)
    return piv, il, glow


def wheel(m_tire, m_rim, m_glow, parent):
    """Jante de récompense (révélée par l'ouverture) : pneu, 5 branches, moyeu lumineux."""
    w = bpy.data.objects.new("wheel", None)
    link(w, parent)
    prim("torus", (0, 0, 0), (RAD(90), 0, 0), m_tire, w, major_radius=.42, minor_radius=.13, major_segments=40, minor_segments=14)
    prim("torus", (0, 0, 0), (RAD(90), 0, 0), m_rim, w, major_radius=.32, minor_radius=.035, major_segments=40, minor_segments=8)
    for i in range(5):
        a = RAD(i * 72)
        b = box("spoke", (.06, .05, .3), (math.sin(a) * .15, 0, math.cos(a) * .15), 0, m_rim, w, .015)
        b.rotation_euler = (0, a, 0)
    prim("cylinder", (0, 0, 0), (RAD(90), 0, 0), m_glow, w, vertices=24, radius=.08, depth=.09)
    return w



def ball(m_panel, m_seam, parent=None, r=1.0, name="ball", gap=.955, n=6, m_pent=None):
    """Ballon à panneaux : icosaèdre tronqué (12 pentagones + 20 hexagones) projeté sur la sphère, chaque panneau bombé et
    un peu rétréci ; une sphère lumineuse dessous apparaît dans les joints."""
    src = bmesh.new()
    bmesh.ops.create_icosphere(src, subdivisions=1, radius=1)
    bmesh.ops.bevel(src, geom=list(src.verts), offset=33.3, offset_type="PERCENT", affect="VERTICES", segments=1)
    bm = bmesh.new()
    pent = []
    for fc in src.faces:
        vs = [v.co.copy() for v in fc.verts]
        f0 = len(bm.faces)
        c = sum(vs, Vector()) / len(vs)
        vs = [c + (v - c) * gap for v in vs]
        grid = {}
        def P(i, a_, b_):
            key = (i, a_, b_) if 0 < b_ < n - a_ or b_ == 0 and a_ == 0 else None
            p_ = c + (vs[i] - c) * (a_ / n) + (vs[(i + 1) % len(vs)] - c) * (b_ / n)
            k = tuple(round(x, 5) for x in p_)
            if k not in grid:
                grid[k] = bm.verts.new(p_.normalized() * r)
            return grid[k]
        for i in range(len(vs)):
            for a_ in range(n):
                for b_ in range(n - a_):
                    q = [P(i, a_, b_), P(i, a_ + 1, b_), P(i, a_, b_ + 1)]
                    if len(set(q)) == 3:
                        try:
                            bm.faces.new(q)
                        except ValueError:
                            pass
                    if b_ < n - a_ - 1:
                        q = [P(i, a_ + 1, b_), P(i, a_ + 1, b_ + 1), P(i, a_, b_ + 1)]
                        if len(set(q)) == 3:
                            try:
                                bm.faces.new(q)
                            except ValueError:
                                pass
        if len(vs) == 5:
            pent.append((f0, len(bm.faces)))
    src.free()
    bm.faces.ensure_lookup_table()
    for f0, f1 in pent:
        for i in range(f0, f1):
            bm.faces[i].material_index = 1
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = link(bpy.data.objects.new(name, me), parent)
    ob.data.materials.append(m_panel)
    ob.data.materials.append(m_pent or m_panel)
    for poly_ in ob.data.polygons:
        poly_.use_smooth = True
    core = prim("uv_sphere", (0, 0, 0), (0, 0, 0), m_seam, ob, segments=48, ring_count=24, radius=r * .985)
    return ob


def gold_ball_mats():
    return (mat("ballgold", (1, .7, .3), 1, .3, .3), mat("ballseam", (0, 0, 0), emit=(1, .72, .32), es=3.5),
            mat("ballpent", (.012, .01, .012), .2, .12, 1))


def ball_still(res=256):
    """Ballon doré seul, vu de face (pour la décoration Exotique qui le fait tourner en CSS, et l'effet)."""
    sc = setup(res, (1, .85, .55))
    pm, sm, pn = gold_ball_mats()
    light("under", (0, -3, -3), 260, 3, (1, .8, .5))
    ob = ball(pm, sm, m_pent=pn)
    ob.rotation_euler = (RAD(18), RAD(8), RAD(12))
    cd = camera(8, 0, 0, 70)
    cd.data.type = "ORTHO"
    cd.data.ortho_scale = 2.16
    render(os.path.join(OUT, "ball.png"))


def parts_still(k="g", res=320):
    """Caisse Exotique en deux morceaux (corps ouvert / couvercle seul), même caméra : l'effet les anime séparément."""
    sc = setup(res, RIM[k])
    sc.cycles.samples = 48
    root = bpy.data.objects.new("root", None)
    link(root, None)
    piv, il, glow = crate(k, root)
    root.rotation_euler.z = RAD(-24)
    cd = camera(8.2, 18, .78, 70)
    lid_objs = set()
    def walk(o):
        for c in o.children:
            lid_objs.add(c)
            walk(c)
    walk(piv)
    il.data.energy = 14
    for o in lid_objs:
        o.hide_render = True
    render(os.path.join(OUT, "body.png"))
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = o not in lid_objs
    il.data.energy = 0
    render(os.path.join(OUT, "lid.png"))
    for o in bpy.data.objects:
        o.hide_render = False
    render(os.path.join(OUT, "closed.png"))


def mini_crate(k="m", res=256):
    sc = setup(res, RIM[k])
    root = bpy.data.objects.new("root", None)
    link(root, None)
    crate(k, root)
    root.rotation_euler.z = RAD(-32)
    camera(6.4, 20, .62)
    render(os.path.join(OUT, f"mini-{k}.png"))


def cluster(res_x=1200, res_y=520):
    """Amas du cadre de profil : trois caisses empilées de travers, l'Exotique ouverte au centre, ballon doré, éclats."""
    sc = reset()
    sc.render.resolution_x, sc.render.resolution_y = res_x, res_y
    sc.cycles.samples = 56
    studio((1, .7, .8))
    roots = {}
    for k, loc, rot, s in (("r", (-3.55, .6, 0), (0, 0, RAD(-34)), .9),
                           ("g", (0, 0, 0), (0, 0, RAD(-14)), 1.08),
                           ("m", (3.45, .5, .12), (RAD(-6), RAD(8), RAD(38)), .94)):
        root = bpy.data.objects.new("root" + k, None)
        link(root, None)
        piv, il, glow = crate(k, root)
        root.location, root.rotation_euler, root.scale = loc, rot, (s, s, s)
        roots[k] = (piv, il)
    piv, il = roots["g"]
    piv.rotation_euler.x = -RAD(24)
    il.data.energy = 70
    pm, sm, pn = gold_ball_mats()
    b = ball(pm, sm, r=.5, m_pent=pn)
    b.location = (-1.75, -1.25, .5)
    b.rotation_euler = (RAD(30), 0, RAD(20))
    # éclats d'obsidienne et d'or posés autour
    gem = mat("shardg", (1, .6, .15), .4, .08, emit=(1, .6, .2), es=1.2)
    obs = mat("shardm", (.02, .01, .02), .6, .1, 1, emit=(1, .1, .7), es=.6)
    for i, (x, y, z, s, m_) in enumerate(((1.5, -1.3, .12, .16, gem), (-.9, -1.5, .08, .1, gem), (2.2, -1.1, .1, .12, obs),
                                          (-2.4, -1.0, .06, .09, obs), (.9, -1.7, .05, .08, gem), (4.9, -.6, .1, .13, obs))):
        o = prim("ico_sphere", (x, y, z), (RAD(i * 37), RAD(i * 21), RAD(i * 53)), m_, None, smooth=0, subdivisions=1, radius=s)
        o.scale = (1, .6, 1.8)
    cd = camera(14, 13, .9, 70)
    cd.data.type = "ORTHO"
    cd.data.ortho_scale = 10.4
    render(os.path.join(OUT, "cluster.png"))


def arena(res_x=960, res_y=380):
    """Arène de foot-voiture fermée, la nuit : pelouse à bandes, lignes et pastilles de boost lumineuses, parois courbes,
    dôme à alvéoles, but encadré de néon, ballon géant au centre. Créations originales (aucune arène existante)."""
    sc = reset()
    sc.render.resolution_x, sc.render.resolution_y = res_x, res_y
    sc.render.film_transparent = False
    sc.cycles.samples = 64
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = .05
    nt = None
    # pelouse : bandes de tonte (texture à vagues) + saleté légère
    turf = mat("turf", (.02, .09, .07), 0, .85)
    nt = turf.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_profile = "SAW"
    wv.inputs["Scale"].default_value = .9
    wv.inputs["Distortion"].default_value = 0
    nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.interpolation = "CONSTANT"
    rp.color_ramp.elements[0].color = (.008, .04, .036, 1)
    rp.color_ramp.elements[1].position = .5
    rp.color_ramp.elements[1].color = (.016, .07, .058, 1)
    nt.links.new(wv.outputs["Fac"], rp.inputs[0])
    nt.links.new(rp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    bpy.ops.mesh.primitive_plane_add(size=1)
    fl = bpy.context.active_object
    fl.scale = (34, 52, 1)
    fl.data.materials.append(turf)
    line = mat("line", (0, 0, 0), emit=(.75, .95, 1), es=2.2)
    def strip(dims, loc, m=line, rz=0):
        return box("ln", dims, loc, rz, m, None, 0, 1)
    strip((26, .09, .01), (0, 0, .01))
    for sx in (-1, 1):
        strip((.09, 44, .01), (sx * 13, 0, .01))
    prim("torus", (0, 0, .01), (0, 0, 0), line, None, smooth=0, major_radius=4.2, minor_radius=.05, major_segments=64, minor_segments=4).scale = (1, 1, .1)
    for y in (16, -16):
        strip((10, .09, .01), (0, y, .01))
    # pastilles de boost (dorées, petites et grandes)
    pad = mat("pad", (0, 0, 0), emit=(1, .45, .08), es=2.4)
    padr = mat("padr", (.1, .1, .11), 1, .3)
    for x, y, big in ((-10, -6, 1), (10, -6, 1), (-10, 9, 1), (10, 9, 1), (0, -9, 0), (-5, 3, 0), (5, 3, 0), (0, 12, 0), (-7, -2, 0), (7, -2, 0)):
        r = 1.0 if big else .45
        prim("cylinder", (x, y, .03), (0, 0, 0), padr, None, vertices=32, radius=r * 1.25, depth=.06)
        prim("cylinder", (x, y, .07), (0, 0, 0), pad, None, vertices=32, radius=r, depth=.04)
    # parois : bord courbe (quart de tube) le long des côtés et au fond, puis mur vertical
    wall = mat("wall", (.014, .017, .028), .5, .4)
    trim = mat("trimL", (0, 0, 0), emit=(1, .15, .65), es=3.5)
    trimg = mat("trimG", (0, 0, 0), emit=(1, .55, .12), es=3.5)
    for sx in (-1, 1):
        o = prim("cylinder", (sx * 17, 0, 3), (RAD(90), 0, 0), wall, None, vertices=48, radius=3, depth=52)
        strip((.12, 52, .12), (sx * 14.6, 0, 1.1), trim if sx < 0 else trimg)
        box("w", (.4, 52, 9), (sx * 20, 0, 6.5), 0, wall, None, .02)
        strip((.15, 52, .15), (sx * 19.7, 0, 9.5), trim if sx < 0 else trimg)
    box("end", (40, .4, 12), (0, 26.2, 6), 0, wall, None, .02)
    groove = mat("groove", (.002, .002, .003), 0, .9)
    for z in (3.2, 6.4, 8.6):
        strip((40, .05, .06), (0, 25.95, z), groove)
    for x in range(-18, 19, 4):
        if abs(x) > 7:
            strip((.06, .05, 12), (x, 25.95, 6), groove)
    for sx in (-1, 1):
        for y in range(-24, 26, 4):
            strip((.05, .06, 9), (sx * 19.78, y, 6.5), groove)
    # but : ouverture sombre, cadre néon, filet
    box("goalin", (12, .6, 5.4), (0, 25.9, 2.7), 0, mat("void", (.002, .002, .004), 0, 1), None, 0)
    gf = mat("goalf", (0, 0, 0), emit=(1, .2, .7), es=9)
    strip((12.6, .35, .35), (0, 25.5, 5.6), gf)
    for sx in (-1, 1):
        strip((.35, .35, 5.6), (sx * 6.2, 25.5, 2.8), gf)
    net = mat("net", (0, 0, 0), emit=(1, .3, .75), es=.5)
    for i in range(1, 12):
        strip((.03, .03, 5.3), (-6 + i, 25.7, 2.7), net)
    for j in range(1, 6):
        strip((12, .03, .03), (0, 25.7, j * .9), net)
    # tribunes au-dessus des murs : foule = points lumineux (bruit seuillé en émission)
    crowd = mat("crowd", (.01, .012, .02), 0, .9)
    nt = crowd.node_tree
    vn = nt.nodes.new("ShaderNodeTexVoronoi")
    vn.inputs["Scale"].default_value = 34
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = .0
    rp.color_ramp.elements[0].color = (1, .85, .7, 1)
    rp.color_ramp.elements[1].position = .07
    rp.color_ramp.elements[1].color = (0, 0, 0, 1)
    nt.links.new(vn.outputs["Distance"], rp.inputs[0])
    nt.links.new(rp.outputs[0], nt.nodes["Principled BSDF"].inputs["Emission Color"])
    nt.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 5
    for sx in (-1, 1):
        o = box("st", (8, 56, .3), (sx * 24, 0, 13), 0, crowd, None, 0)
        o.rotation_euler = (0, RAD(sx * -32), 0)
    o = box("st2", (48, 8, .3), (0, 30.5, 15), 0, crowd, None, 0)
    o.rotation_euler = (RAD(32), 0, 0)
    # dôme à alvéoles : icosphère tronquée, arêtes en fil lumineux discret
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
    bmesh.ops.bevel(bm, geom=list(bm.verts), offset=33.3, offset_type="PERCENT", affect="VERTICES", segments=1)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < .05], context="VERTS")
    me = bpy.data.meshes.new("dome")
    bm.to_mesh(me)
    bm.free()
    dome = link(bpy.data.objects.new("dome", me), None)
    dome.scale = (30, 40, 26)
    dome.location.z = 8
    wf = dome.modifiers.new("wf", "WIREFRAME")
    wf.thickness = .0035
    dome.data.materials.append(mat("domew", (0, 0, 0), emit=(.35, .45, .7), es=.45))
    # projecteurs sur l'anneau du dôme
    lamp = mat("lamp", (0, 0, 0), emit=(1, .95, .85), es=30)
    for x, y in ((-16, 18), (16, 18), (-19, 4), (19, 4), (-8, 27), (8, 27)):
        box("lp", (2.2, .5, 1), (x, y, 19), 0, lamp, None, 0)
    # ballon géant au centre, panneaux d'acier clair, joints dorés
    bp, bs, bn = mat("bpanel", (.75, .77, .82), 1, .34, .3), mat("bseam", (0, 0, 0), emit=(1, .6, .2), es=5), mat("bpent", (.02, .02, .025), .3, .15, 1)
    b = ball(bp, bs, r=2.3, m_pent=bn)
    b.location = (0, 6, 4.2)
    b.rotation_euler = (RAD(20), RAD(10), RAD(30))
    light("arenaKey", (0, -6, 18), 3800, 10, (1, .95, .88), (0, 8, 0))
    light("ballKey", (-6, -2, 9), 1800, 3, (1, .9, .8), (0, 6, 4))
    light("ballRim", (6, 14, 7), 1500, 3, (1, .4, .8), (0, 6, 4))
    cd = bpy.data.cameras.new("cam")
    cd.lens = 22
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = (0, -20, 5.2)
    d = Vector((0, 8, 5)) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    render(os.path.join(OUT, "arena.png"))


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def setup(res, rim):
    sc = reset()
    sc.render.resolution_x = sc.render.resolution_y = res
    studio(rim)
    return sc


RIM = {"r": (1, .45, .4), "g": (1, .85, .55), "m": (1, .5, .9)}


def turntable(k, n, res, only=None):
    setup(res, RIM[k])
    root = bpy.data.objects.new("root", None)
    link(root, None)
    crate(k, root)
    camera(6.2, 24, .62)
    for i in range(n):
        if only is not None and i not in only:
            continue
        root.rotation_euler.z = RAD(-30 + i * 360 / n)
        render(os.path.join(OUT, f"{k}-spin-{i:02d}.png"))


def ease(t):
    return t * t * (3 - 2 * t)


def sequence(k="g", n=32, res=384):
    sc = setup(res, RIM[k])
    sc.cycles.samples = 48
    root = bpy.data.objects.new("root", None)
    link(root, None)
    piv, il, glow = crate(k, root)
    M = mats(k)
    w = wheel(M["rubber"], M["trim"], M["glass"], None)
    parts = [o for o in bpy.data.objects if o.parent == w]  # cacher l'empty ne cache pas ses enfants
    camera(8.6, 16, 1.25, 70)
    for i in range(n):
        t = i / (n - 1)
        # 0–0.3 chute + rebond, 0.3–0.45 pose, 0.42–0.62 ouverture, 0.55–1 faisceau + jante qui monte
        if t < .2:
            z = 4.2 * (1 - (t / .2) ** 2)
        elif t < .32:
            u = (t - .2) / .12
            z = .45 * 4 * u * (1 - u)
        else:
            z = 0
        root.location.z = z
        root.rotation_euler.z = RAD(-160 + 160 * ease(min(1, t / .42)) - 28)
        root.rotation_euler.x = RAD(4 * math.sin(t * 60) * max(0, 1 - abs(t - .34) / .06)) if .28 < t < .4 else 0
        o = ease(min(1, max(0, (t - .42) / .2)))
        piv.rotation_euler.x = -RAD(112 * o + 8 * math.sin(o * math.pi))
        il.data.energy = 90 * o
        g = max(0, (t - .5) / .5)
        for o_ in parts:
            o_.hide_render = g <= 0
        w.location = (0, 0, ZL + .05 + 1.45 * ease(min(1, g * 1.3)))
        w.rotation_euler = (0, 0, RAD(-28 + 360 * ease(g)))
        w.scale = [min(1.25, .3 + g * 1.9)] * 3
        render(os.path.join(OUT, f"seq-{i:02d}.png"))


def shelf(res_x=960, res_y=280):
    sc = reset()
    sc.render.resolution_x, sc.render.resolution_y = res_x, res_y
    studio((1, .7, .8))
    for k, x, rz, s in (("r", -2.9, -38, .92), ("m", 0, -22, 1.08), ("g", 2.9, -8, .92)):
        root = bpy.data.objects.new("root" + k, None)
        link(root, None)
        crate(k, root)
        root.location.x, root.rotation_euler.z, root.scale = x, RAD(rz), (s, s, s)
    cd = camera(13.5, 14, .7, 70)
    cd.data.type = "ORTHO"
    cd.data.ortho_scale = 8.6
    render(os.path.join(OUT, "shelf.png"))


if MODE == "ball":
    ball_still()
elif MODE == "parts":
    parts_still()
elif MODE == "mini":
    mini_crate()
elif MODE == "cluster":
    cluster()
elif MODE == "arena":
    arena()
elif MODE == "test":
    for k in "rgm":
        turntable(k, 24, 320, only=[0])
