"""3D blocky-character toolkit for StoryZone (Blender bpy, Cycles CPU).
Original characters only: cube head, block torso/limbs, face decals."""
import bpy, math, os
from PIL import Image, ImageDraw

TEX = "/home/claude/b3d/tex"; os.makedirs(TEX, exist_ok=True)

def reset(w=540, h=960, samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 1; sc.cycles.transparent_max_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = -0.2
    return sc

def mat(name, col, rough=0.6, tex=None, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough
    if emit: p.inputs["Emission Color"].default_value = (*col, 1); p.inputs["Emission Strength"].default_value = emit
    if tex:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex); t.interpolation = "Closest"
        nt.links.new(t.outputs["Color"], p.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
        m.blend_method = "HASHED" if hasattr(m, "blend_method") else None
    return m

def srgb(c): return tuple((v / 255) ** 2.2 for v in c)

def box(name, loc, size, m, parent=None, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 3
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth() if bevel else None
    if parent: o.parent = parent
    return o

def face_png(name, mood="normal", talk=0.0):
    p = f"{TEX}/face_{name}_{mood}_{int(talk*4)}.png"
    if os.path.exists(p): return p
    S = 256; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ey = 100
    for k in (-1, 1):
        x = S / 2 + k * 48
        if mood == "shock":
            d.ellipse([x - 26, ey - 30, x + 26, ey + 30], fill=(255, 255, 255), outline=(20, 20, 20), width=5); d.ellipse([x - 9, ey - 9, x + 9, ey + 9], fill=(20, 20, 20))
        elif mood == "smug":
            d.ellipse([x - 20, ey - 14, x + 20, ey + 18], fill=(255, 255, 255), outline=(20, 20, 20), width=5); d.ellipse([x - 9, ey - 2, x + 9, ey + 16], fill=(20, 20, 20))
            d.line([(x - 24, ey - 18), (x + 24, ey - 24 if k < 0 else ey - 12)], fill=(20, 20, 20), width=7)
        elif mood == "sad":
            d.ellipse([x - 20, ey - 20, x + 20, ey + 22], fill=(255, 255, 255), outline=(20, 20, 20), width=5); d.ellipse([x - 9, ey - 2, x + 9, ey + 18], fill=(20, 20, 20))
            d.line([(x - 24 * k, ey - 34), (x + 20 * k, ey - 24)], fill=(20, 20, 20), width=7)
            if k < 0: d.ellipse([x - 8, ey + 26, x + 6, ey + 48], fill=(110, 180, 255))
        elif mood == "angry":
            d.ellipse([x - 20, ey - 16, x + 20, ey + 22], fill=(255, 255, 255), outline=(20, 20, 20), width=5); d.ellipse([x - 9, ey - 2, x + 9, ey + 16], fill=(20, 20, 20))
            d.line([(x - 26 * k, ey - 34), (x + 18 * k, ey - 18)], fill=(20, 20, 20), width=8)
        else:
            d.ellipse([x - 20, ey - 22, x + 20, ey + 22], fill=(255, 255, 255), outline=(20, 20, 20), width=5); d.ellipse([x - 10, ey - 6, x + 10, ey + 14], fill=(20, 20, 20))
    my = 175
    if mood == "shock": d.ellipse([S / 2 - 22, my - 22, S / 2 + 22, my + 30], fill=(60, 20, 25), outline=(20, 20, 20), width=5)
    elif mood == "sad": d.arc([S / 2 - 40, my, S / 2 + 40, my + 50], 200, 340, fill=(20, 20, 20), width=7)
    elif mood == "smug": d.arc([S / 2 - 50, my - 40, S / 2 + 40, my + 20], 20, 120, fill=(20, 20, 20), width=7)
    elif talk > 0.2: d.ellipse([S / 2 - 30, my - 14, S / 2 + 30, my - 14 + 50 * talk], fill=(80, 20, 30), outline=(20, 20, 20), width=5)
    else: d.arc([S / 2 - 44, my - 40, S / 2 + 44, my + 10], 30, 150, fill=(20, 20, 20), width=7)
    im.save(p); return p

class Char:
    """A blocky character. Origin at feet. Pivots on shoulders/hips for posing."""
    def __init__(self, name, o, loc=(0, 0, 0), rot=0.0):
        self.name = name; self.o = o
        self.root = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(self.root)
        self.root.location = loc; self.root.rotation_euler = (0, 0, rot)
        skin = mat(name + "_skin", srgb(o["skin"]), 0.55); shirt = mat(name + "_shirt", srgb(o["shirt"]), 0.8)
        pants = mat(name + "_pants", srgb(o["pants"]), 0.85); shoe = mat(name + "_shoe", srgb(o.get("shoe", (40, 40, 40))), 0.5)
        hair = mat(name + "_hair", srgb(o["hair"]), 0.7)
        self.parts = {}
        def pivot(n, loc):
            e = bpy.data.objects.new(name + n, None); bpy.context.collection.objects.link(e); e.parent = self.root; e.location = loc; self.parts[n] = e; return e
        for side, x in (("legL", -0.25), ("legR", 0.25)):
            pv = pivot(side, (x, 0, 1.0)); box(name + side + "m", (0, 0, -0.5), (0.48, 0.5, 1.0), pants, pv)
            box(name + side + "s", (0, -0.04, -0.94), (0.5, 0.6, 0.14), shoe, pv, 0.03)
        box(name + "torso", (0, 0, 1.5), (1.0, 0.5, 1.0), shirt, self.root)
        if o.get("tie"):
            box(name + "tie", (0, -0.27, 1.55), (0.14, 0.04, 0.7), mat(name + "_tie", srgb(o["tie"]), 0.4), self.root, 0.01)
            box(name + "collar", (0, -0.26, 1.9), (0.42, 0.04, 0.16), mat(name + "_col", srgb((245, 245, 245)), 0.5), self.root, 0.01)
        if o.get("hood"):
            box(name + "pocket", (0, -0.27, 1.25), (0.6, 0.04, 0.3), mat(name + "_pk", srgb(tuple(int(v * 0.8) for v in o["shirt"])), 0.8), self.root, 0.02)
        for side, x in (("armL", -0.75), ("armR", 0.75)):
            pv = pivot(side, (x, 0, 1.95)); box(name + side + "m", (0, 0, -0.45), (0.48, 0.48, 0.9), shirt, pv)
            box(name + side + "h", (0, 0, -0.96), (0.46, 0.46, 0.14), skin, pv, 0.03)
        hp = pivot("head", (0, 0, 2.0))
        box(name + "head", (0, 0, 0.42), (0.78, 0.78, 0.78), skin, hp, 0.08)
        box(name + "hairtop", (0, 0.04, 0.86), (0.84, 0.84, 0.18), hair, hp, 0.06)
        box(name + "hairback", (0, 0.36, 0.55), (0.84, 0.14, 0.6), hair, hp, 0.04)
        if o.get("long"):
            for x in (-0.43, 0.43): box(name + f"hl{x}", (x, 0.08, 0.3), (0.12, 0.7, 1.0), hair, hp, 0.04)
        if o.get("cap"):
            cm = mat(name + "_cap", srgb(o["cap"]), 0.6)
            box(name + "cap", (0, 0.02, 0.92), (0.88, 0.88, 0.22), cm, hp, 0.05); box(name + "brim", (0, -0.5, 0.84), (0.8, 0.4, 0.06), cm, hp, 0.02)
        if o.get("tophat"):
            cm = mat(name + "_hat", srgb(o["tophat"]), 0.4)
            box(name + "hatb", (0, 0, 0.9), (1.1, 1.1, 0.06), cm, hp, 0.02); box(name + "hatt", (0, 0, 1.2), (0.7, 0.7, 0.6), cm, hp, 0.03)
        bpy.ops.mesh.primitive_plane_add(size=0.74, location=(0, -0.401, 0.42), rotation=(math.pi / 2, 0, 0))
        f = bpy.context.object; f.name = name + "face"; f.parent = hp; self.face = f
        self.face_mats = {}
        self.set_face("normal")

    def set_face(self, mood="normal", talk=0.0):
        key = (mood, int(talk * 4))
        if key not in self.face_mats:
            m = mat(f"{self.name}_f_{mood}_{key[1]}", (1, 1, 1), 0.5, tex=face_png(self.name, mood, talk)); self.face_mats[key] = m
        self.face.data.materials.clear(); self.face.data.materials.append(self.face_mats[key])

    def pose(self, walk=0.0, t=0.0, armL=None, armR=None, head=0.0):
        sw = math.sin(t * 9) * 0.6 * walk
        self.parts["legL"].rotation_euler = (sw, 0, 0); self.parts["legR"].rotation_euler = (-sw, 0, 0)
        self.parts["armL"].rotation_euler = (armL if armL is not None else -sw, 0, 0)
        self.parts["armR"].rotation_euler = (armR if armR is not None else sw, 0, 0)
        self.parts["head"].rotation_euler = (0, 0, head)

def world_sky(strength=1.0):
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].position = 0.5; ramp.color_ramp.elements[0].color = (0.75, 0.85, 1.0, 1)
    ramp.color_ramp.elements[1].position = 0.75; ramp.color_ramp.elements[1].color = (0.12, 0.35, 0.95, 1)
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), math.radians(10), math.radians(30)))
    s = bpy.context.object; s.data.energy = 3.0; s.data.angle = math.radians(3)

def brick_mat(name="brick", col=(150, 60, 45)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    b = nt.nodes.new("ShaderNodeTexBrick"); b.inputs["Color1"].default_value = (*srgb(col), 1); b.inputs["Color2"].default_value = (*srgb(tuple(int(v * 0.85) for v in col)), 1)
    b.inputs["Mortar"].default_value = (*srgb((200, 195, 185)), 1); b.inputs["Scale"].default_value = 1.2; b.inputs["Mortar Size"].default_value = 0.025
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (math.pi / 2, 0, 0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], b.inputs["Vector"])
    nt.links.new(b.outputs["Color"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = 0.85
    return m

def school(y=8.0):
    bm = brick_mat(); white = mat("trim", srgb((240, 240, 235)), 0.5); glass = mat("glass", srgb((150, 200, 240)), 0.1)
    blue = mat("sign", srgb((40, 70, 200)), 0.4); door = mat("door", srgb((200, 210, 220)), 0.3)
    box("wall", (0, y, 3.5), (30, 1, 7), bm, bevel=0)
    box("roof", (0, y, 7.1), (30.4, 1.4, 0.3), white, bevel=0.02)
    box("signb", (0, y - 0.55, 5.6), (7, 0.1, 1.0), blue, bevel=0.03)
    bpy.ops.object.text_add(location=(0, y - 0.62, 5.6), rotation=(math.pi / 2, 0, 0)); tx = bpy.context.object
    tx.data.body = "HILL SCHOOL"; tx.data.align_x = "CENTER"; tx.data.align_y = "CENTER"; tx.data.size = 0.75; tx.data.extrude = 0.02
    tx.data.materials.append(mat("signtxt", (1, 1, 1), 0.4))
    for x in (-9, -5, 5, 9):
        box(f"win{x}", (x, y - 0.52, 3.5), (2.6, 0.05, 2.0), glass, bevel=0); box(f"wf{x}", (x, y - 0.5, 3.5), (2.9, 0.04, 2.3), white, bevel=0)
    box("door", (0, y - 0.52, 1.6), (2.8, 0.06, 3.2), door, bevel=0.02)
    gnd = mat("grass", srgb((110, 170, 80)), 0.9); walk = mat("walk", srgb((185, 185, 180)), 0.8)
    box("ground", (0, 0, -0.05), (80, 80, 0.1), gnd, bevel=0); box("sidewalk", (0, 3, 0.0), (40, 10, 0.06), walk, bevel=0)
    for x in range(-20, 21, 2): box(f"seam{x}", (x, 3, 0.035), (0.04, 10, 0.01), mat(f"sm{x}", srgb((150, 150, 145)), 0.8), bevel=0)

def camera(loc, look, lens=35):
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object; c.data.lens = lens
    t = bpy.data.objects.new("look", None); bpy.context.collection.objects.link(t); t.location = look
    cn = c.constraints.new("TRACK_TO"); cn.target = t; cn.track_axis = "TRACK_NEGATIVE_Z"; cn.up_axis = "UP_Y"
    bpy.context.scene.camera = c; return c, t
