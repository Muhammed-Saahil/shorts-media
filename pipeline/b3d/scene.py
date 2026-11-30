"""Build a 3D StoryZone episode in Blender (bpy) and render frames.
Usage: python3 scene.py preview|render"""
import bpy, json, math, sys, os
from mathutils import Vector

FPS = 24
TL = json.load(open("timeline.json")); LINES = TL["lines"]; TOTAL = TL["total"] + 0.3
NF = int(TOTAL * FPS)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF

def mat(name, col, rough=0.45, sss=0.0, emit=0.0, coat=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Coat Weight"].default_value = coat
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = (0.3, 0.15, 0.1)
    if emit:
        p.inputs["Emission Color"].default_value = (*col, 1); p.inputs["Emission Strength"].default_value = emit
    return m

def obj_add(prim, name, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), m=None, parent=None, **kw):
    getattr(bpy.ops.mesh, "primitive_" + prim + "_add")(location=loc, rotation=rot, **kw)
    o = bpy.context.object; o.name = name; o.scale = scale
    if prim in ("uv_sphere", "cylinder", "cone", "torus"): bpy.ops.object.shade_smooth()
    if m: o.data.materials.append(m)
    if parent: o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o

def sub(o, lv=2):
    md = o.modifiers.new("s", "SUBSURF"); md.levels = lv; md.render_levels = lv

# ---------- materials ----------
M = dict(
    white=mat("white", (0.95, 0.95, 0.95), 0.25, coat=0.6), pupil=mat("pupil", (0.02, 0.02, 0.03), 0.15, coat=1.0),
    mouth=mat("mouth", (0.12, 0.01, 0.02), 0.5), limb=mat("limb", (0.12, 0.08, 0.07), 0.5), glove=mat("glove", (0.96, 0.96, 0.96), 0.4),
    shoe=mat("shoe", (0.35, 0.12, 0.1), 0.35, coat=0.7), brow=mat("brow", (0.08, 0.05, 0.04), 0.6),
    tomato=mat("tomato", (0.8, 0.06, 0.03), 0.25, sss=0.2, coat=0.8), leaf=mat("leaf", (0.12, 0.45, 0.08), 0.5),
    egg=mat("egg", (0.93, 0.88, 0.8), 0.55, sss=0.15, coat=0.2), carrot=mat("carrot", (0.95, 0.38, 0.05), 0.5, sss=0.15),
    wood=mat("wood", (0.3, 0.14, 0.06), 0.55, coat=0.4), wall=mat("wall", (0.75, 0.45, 0.3), 0.9, coat=0),
    tile=mat("tile", (0.55, 0.78, 0.82), 0.2, coat=0.5), sky=mat("sky", (0.55, 0.8, 1.0), 1, emit=2.5, coat=0),
    bowl=mat("bowl", (0.95, 0.95, 0.92), 0.2, coat=0.8), lettuce=mat("lettuce", (0.35, 0.7, 0.15), 0.5),
)

# ---------- set ----------
obj_add("cube", "table", (0, 0.5, -0.1), (2.7, 1.6, 0.1), m=M["wood"])
obj_add("cube", "tableleg", (0, 0.5, -1.6), (2.4, 1.4, 1.4), m=M["wood"])
obj_add("plane", "floor", (0, 0, -3.0), (30, 30, 1), m=M["tile"])
obj_add("plane", "wall", (0, 3.5, 3), (30, 1, 8), rot=(math.radians(90), 0, 0), m=M["wall"])
for i in range(-6, 7):
    for j in range(0, 4):
        obj_add("cube", f"t{i}{j}", (i * 0.62, 3.45, 0.35 + j * 0.62), (0.29, 0.02, 0.29), m=M["tile"])
obj_add("plane", "window", (2.6, 3.44, 4.1), (1.3, 1, 1.0), rot=(math.radians(90), 0, 0), m=M["sky"])
bowl = obj_add("uv_sphere", "bowl", (-2.3, 1.4, 0.35), (0.9, 0.9, 0.45), m=M["bowl"], segments=48, ring_count=24)
for k in range(7):
    a = k / 7 * 6.28
    obj_add("uv_sphere", f"lt{k}", (-2.3 + math.cos(a) * 0.45, 1.4 + math.sin(a) * 0.45, 0.72), (0.38, 0.3, 0.15), m=M["lettuce"])

# ---------- characters ----------
CH = {}
def character(name, kind, x):
    root = empty("root_" + name, (x, 0, 0))
    body_z = {"tomato": 0.95, "egg": 1.05, "carrot": 0.97}[kind]
    rig = empty("body_" + name, (0, 0, body_z), root)
    if kind == "tomato":
        b = obj_add("uv_sphere", "b_" + name, (x, 0, body_z), (0.62, 0.6, 0.52), m=M["tomato"], parent=rig, segments=48, ring_count=24)
        for k in range(6):
            a = k / 6 * 6.28
            obj_add("uv_sphere", f"lf{k}", (x + math.cos(a) * 0.16, math.sin(a) * 0.16, body_z + 0.5), (0.2, 0.06, 0.03),
                    rot=(0, 0, a), m=M["leaf"], parent=rig)
        obj_add("cylinder", "stem", (x, 0, body_z + 0.58), (0.04, 0.04, 0.1), m=M["leaf"], parent=rig)
        fy, fz, ew = -0.56, 0.08, 0.2
    elif kind == "egg":
        b = obj_add("uv_sphere", "b_" + name, (x, 0, body_z), (0.5, 0.48, 0.66), m=M["egg"], parent=rig, segments=48, ring_count=24)
        fy, fz, ew = -0.45, 0.12, 0.17
    else:
        b = obj_add("cone", "b_" + name, (x, 0, body_z), (0.42, 0.42, 0.75), rot=(math.pi, 0, 0), m=M["carrot"], parent=rig,
                    vertices=48, radius1=1, radius2=0.12, depth=1)
        for k in range(5):
            a = (k - 2) * 0.3
            obj_add("cylinder", f"cl{k}", (x + math.sin(a) * 0.18, 0, body_z + 0.62), (0.035, 0.035, 0.28), rot=(0, a, 0), m=M["leaf"], parent=rig)
        fy, fz, ew = -0.33, 0.22, 0.15
    parts = {"root": root, "rig": rig, "body": b, "eyes": [], "pupils": [], "z": body_z}
    for s in (-1, 1):
        e = obj_add("uv_sphere", f"eye{s}_{name}", (x + s * ew, fy, body_z + fz), (0.13, 0.08, 0.15), m=M["white"], parent=rig, segments=32, ring_count=16)
        p = obj_add("uv_sphere", f"pup{s}_{name}", (x + s * ew, fy - 0.08, body_z + fz), (0.065, 0.03, 0.075), m=M["pupil"], parent=rig, segments=24, ring_count=12)
        obj_add("uv_sphere", f"hl{s}_{name}", (x + s * ew - 0.025, fy - 0.11, body_z + fz + 0.035), (0.022, 0.01, 0.022), m=M["white"], parent=p)
        br = obj_add("cylinder", f"brow{s}_{name}", (x + s * ew, fy - 0.02, body_z + fz + 0.22), (0.022, 0.022, 0.1), rot=(0, math.pi / 2, 0), m=M["brow"], parent=rig)
        parts["eyes"].append(e); parts["pupils"].append(p); parts.setdefault("brows", []).append(br)
    parts["mouth"] = obj_add("uv_sphere", f"mouth_{name}", (x, fy - 0.012, body_z + fz - 0.24), (0.12, 0.025, 0.02), m=M["mouth"], parent=rig, segments=24, ring_count=12)
    # legs
    for s in (-1, 1):
        obj_add("cylinder", f"leg{s}_{name}", (x + s * 0.17, 0, 0.3), (0.045, 0.045, 0.28), m=M["limb"], parent=root)
        obj_add("uv_sphere", f"shoe{s}_{name}", (x + s * 0.19, -0.06, 0.06), (0.12, 0.17, 0.07), m=M["shoe"], parent=root)
    # arms: pivot empties at shoulders
    parts["arms"] = []
    sw = {"tomato": 0.6, "egg": 0.48, "carrot": 0.38}[kind]
    for s in (-1, 1):
        piv = empty(f"sh{s}_{name}", (s * sw, 0, -0.02), rig)
        arm = obj_add("cylinder", f"arm{s}_{name}", (0, 0, 0), (0.04, 0.04, 0.24), m=M["limb"])
        arm.parent = piv; arm.location = (0, 0, -0.24)
        hand = obj_add("uv_sphere", f"hand{s}_{name}", (0, 0, 0), (0.09, 0.09, 0.09), m=M["glove"])
        hand.parent = piv; hand.location = (0, 0, -0.5)
        parts["arms"].append((s, piv))
    CH[name] = parts
character("tomato", "tomato", -1.25)
character("egg", "egg", 0.0)
character("carrot", "carrot", 1.25)
X = {"tomato": -1.25, "egg": 0.0, "carrot": 1.25}

# ---------- lights / world / camera ----------
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1.0, 0.85, 0.7, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.25
def area(loc, energy, size, rot):
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot); l = bpy.context.object; l.data.energy = energy; l.data.size = size; return l
area((-3, -4, 5), 420, 5, (math.radians(50), 0, math.radians(-35)))
area((4, -3, 3), 140, 4, (math.radians(65), 0, math.radians(50)))
area((0, 3, 4), 250, 4, (math.radians(-60), 0, 0))
bpy.ops.object.camera_add(location=(0, -6, 1.6)); cam = bpy.context.object; sc.camera = cam
cam.data.lens = 40; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8
tgt = empty("camtgt", (0, 0, 1.0))
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
cam.data.dof.focus_object = tgt

# ---------- animation ----------
def line_at(t):
    cur = None
    for i, ln in enumerate(LINES):
        if t >= ln["start"] - 0.2: cur = i
    return cur
def env_of(name, t):
    for ln in LINES:
        if ln["who"] == name and ln["start"] <= t < ln["start"] + ln["dur"]:
            return ln["env"][min(int((t - ln["start"]) * FPS), len(ln["env"]) - 1)], True
    return 0.0, False

EMO = {1: {"egg": "happy"}, 2: {"carrot": "smug", "egg": "worried"}, 3: {"egg": "worried"}, 4: {"tomato": "happy", "egg": "worried"},
       5: {"carrot": "smug", "egg": "worried"}, 6: {"egg": "worried"}, 7: {"tomato": "smug", "carrot": "worried"}}
roll_start = LINES[6]["start"] + LINES[6]["dur"] - 0.3 if len(LINES) > 7 else 1e9
EDGE = 2.65

for f in range(1, NF + 1):
    t = (f - 1) / FPS; li = line_at(t); spk = LINES[li]["who"] if li is not None else None
    for name, P in CH.items():
        env, talking = env_of(name, t)
        ph = hash(name) % 10
        P["rig"].location.z = P["z"] + math.sin(t * 3 + ph) * 0.02 + (env * 0.05 if talking else 0)
        sq = 1 + (env * 0.06 if talking else 0)
        P["rig"].scale = (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq)
        P["rig"].keyframe_insert("location", frame=f); P["rig"].keyframe_insert("scale", frame=f)
        P["mouth"].scale = (0.11 + env * 0.02, 0.025, 0.012 + (env * 0.1 if talking else 0))
        P["mouth"].keyframe_insert("scale", frame=f)
        blink = ((t + ph * 0.41) % 3.3) < 0.12
        look = (X[spk] - X[name]) if spk and spk != name else 0.0
        lx = max(-1, min(1, look / 1.25)) * 0.035
        for e in P["eyes"]: e.scale.z = 0.015 if blink else 0.15; e.keyframe_insert("scale", frame=f)
        for p in P["pupils"]:
            p.hide_render = blink; p.keyframe_insert("hide_render", frame=f)
            p.delta_location = (lx, 0, 0); p.keyframe_insert("delta_location", frame=f)
        emo = EMO.get(li, {}).get(name, "neutral")
        tilt = {"worried": -0.35, "smug": 0.3, "happy": -0.1}.get(emo, 0.0)
        for s_, br in zip((-1, 1), P["brows"]):
            br.rotation_euler = (0, math.pi / 2 + s_ * tilt, 0); br.delta_location = (0, 0, 0.04 if emo == "worried" else 0)
            br.keyframe_insert("rotation_euler", frame=f); br.keyframe_insert("delta_location", frame=f)
        for s, piv in P["arms"]:
            if talking and s == 1: ang = 1.9 + env * 0.6 + math.sin(t * 7) * 0.15
            elif emo == "worried": ang = 2.6 if s == -1 else 2.6
            else: ang = 0.35 + math.sin(t * 2 + ph + s) * 0.08
            piv.rotation_euler = (0, -s * ang, 0); piv.keyframe_insert("rotation_euler", frame=f)
    # egg roll off the table
    eg = CH["egg"]["root"]
    if t > roll_start:
        u = t - roll_start
        x = min(u * 2.6, EDGE + 0.4) if u * 2.6 < EDGE + 0.4 else EDGE + 0.4
        drop = max(0, u - (EDGE + 0.4) / 2.6)
        z = max(-3.0, -6 * drop * drop)
        eg.location = (x if z > -3.0 else EDGE + 0.4, 0, z)
        eg.rotation_euler = (0, u * 6.0 if z > -3.0 else 0, 0)
    else:
        eg.location = (0, 0, 0); eg.rotation_euler = (0, 0, 0)
    eg.keyframe_insert("location", frame=f); eg.keyframe_insert("rotation_euler", frame=f)
    # camera
    if li is None or li == 0: cx, dist, z = 0.0, 6.2, 1.25
    elif li == 7: cx, dist, z = 1.3, 5.0, 1.0
    elif li == 8: cx, dist, z = 3.0, 3.6, -1.9
    else: cx, dist, z = X[spk], 3.6, 1.25
    prevx = cam.get("px", cx); prevd = cam.get("pd", dist); prevz = cam.get("pz", z)
    k = 0.12
    nx = prevx + (cx - prevx) * k; nd = prevd + (dist - prevd) * k; nz = prevz + (z - prevz) * k
    cam["px"], cam["pd"], cam["pz"] = nx, nd, nz
    cam.location = (nx * 0.85, -nd, nz + 0.55); cam.keyframe_insert("location", frame=f)
    tgt.location = (nx, 0, nz); tgt.keyframe_insert("location", frame=f)

# ---------- render settings ----------
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 8; sc.cycles.adaptive_threshold = 0.05; sc.render.use_persistent_data = True; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.use_adaptive_sampling = True
sc.render.resolution_x = 540; sc.render.resolution_y = 960
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
os.makedirs("frames", exist_ok=True)
if sys.argv[1] == "preview":
    for i, ln in enumerate(LINES):
        if i not in (1, 2, 8): continue
        f = int((ln["start"] + ln["dur"] * 0.5) * FPS)
        sc.frame_set(f); sc.render.filepath = f"/home/claude/b3d/prev_{i}.png"; bpy.ops.render.render(write_still=True)
else:
    a, b = int(sys.argv[2]), int(sys.argv[3])
    sc.frame_start, sc.frame_end = a, b
    sc.render.filepath = "/home/claude/b3d/frames/f"
    bpy.ops.render.render(animation=True)
