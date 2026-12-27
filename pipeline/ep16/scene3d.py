"""StoryZone ep14 (3D): My Best Friend Stole My Project.
Usage: python3 scene3d.py still <frame> | python3 scene3d.py render <part> <parts>"""
import sys, os, json, math
sys.path.insert(0, "/home/claude/b3d")
import bpy
import blocky3d as B
from PIL import Image, ImageDraw

FPS = 12
TL = json.load(open("/home/claude/ep16/timeline.json")); LINES = TL["lines"]; TOTAL = TL["total"] + 0.9
NF = int(TOTAL * FPS) + 1
OUT = "/home/claude/ep16/frames2"; os.makedirs(OUT, exist_ok=True)

sc = B.reset(540, 960, 6); sc.render.threads_mode = "FIXED"; sc.render.threads = 1
B.world_sky()

# ---- birthday yard ----
grass = B.mat("grass", B.srgb((110, 175, 80)), 0.9); B.box("ground", (0, 0, -0.05), (80, 80, 0.1), grass, bevel=0)
siding = B.mat("siding", B.srgb((240, 225, 190)), 0.8); roofm = B.mat("roofm", B.srgb((150, 60, 50)), 0.7)
trim = B.mat("trim", B.srgb((250, 250, 245)), 0.5); glass = B.mat("glass", B.srgb((150, 200, 240)), 0.1)
B.box("house", (0, 8, 3), (16, 2, 6), siding, bevel=0); B.box("roof", (0, 8, 6.4), (17, 3, 0.8), roofm, bevel=0.05)
for x in (-5, 5): B.box(f"w{x}", (x, 6.98, 3.2), (2.4, 0.05, 1.8), glass, bevel=0); B.box(f"wf{x}", (x, 6.97, 3.2), (2.7, 0.04, 2.1), trim, bevel=0)
B.box("door", (0, 6.97, 1.4), (1.8, 0.06, 2.8), B.mat("doorm", B.srgb((120, 80, 50)), 0.6), bevel=0.02)
for x in range(-12, 13, 1): B.box(f"fence{x}", (x, 10.5, 0.6), (0.2, 0.1, 1.2), trim, bevel=0.02)
cloth = B.mat("tcl", B.srgb((250, 120, 160)), 0.8); wood = B.mat("wood", B.srgb((170, 120, 75)), 0.7)
B.box("table", (0.2, 1.0, 0.85), (2.6, 1.2, 0.1), cloth)
for x in (-0.9, 1.3):
    for y in (0.5, 1.5): B.box(f"tl{x}{y}", (x, y, 0.4), (0.1, 0.1, 0.8), wood, bevel=0.01)
B.box("cake", (0.2, 1.1, 1.15), (0.8, 0.8, 0.5), B.mat("cake", B.srgb((250, 240, 230)), 0.6), bevel=0.06)
B.box("icing", (0.2, 1.1, 1.42), (0.84, 0.84, 0.08), B.mat("icing", B.srgb((240, 90, 140)), 0.5), bevel=0.03)
for k in range(5): B.box(f"cnd{k}", (-0.1 + k * 0.15, 1.1, 1.6), (0.05, 0.05, 0.25), B.mat(f"cd{k}", B.srgb((90, 160, 240)), 0.5), bevel=0)
B.box("pcbox", (-1.9, 1.0, 0.45), (1.0, 0.8, 0.9), B.mat("pcbox", B.srgb((40, 40, 50)), 0.4), bevel=0.03)
B.box("pcbow", (-1.9, 1.0, 0.95), (1.04, 0.2, 0.1), B.mat("bow", B.srgb((230, 200, 40)), 0.4), bevel=0.02)
for k, (x, c) in enumerate([(-3.5, (240, 80, 80)), (-3.0, (80, 160, 240)), (3.6, (250, 210, 60)), (4.1, (160, 90, 220))]):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.35, location=(x, 2.0, 3.4 + (k % 2) * 0.4)); bl = bpy.context.object; bl.scale = (1, 1, 1.2)
    bl.data.materials.append(B.mat(f"bal{k}", B.srgb(c), 0.25)); B.box(f"str{k}", (x, 2.0, 1.8 + (k % 2) * 0.2), (0.02, 0.02, 3.0), trim, bevel=0)
# socks + key prop (held by Leo; parented later)
sockm = B.mat("sock", B.srgb((200, 60, 60)), 0.8)
gold = B.mat("gold", B.srgb((250, 200, 60)), 0.2); gold.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
socks = bpy.data.objects.new("socks", None); bpy.context.collection.objects.link(socks)
B.box("sock1", (0, 0, 0), (0.25, 0.12, 0.6), sockm, socks, 0.05); B.box("sock1f", (0.12, 0, -0.25), (0.3, 0.12, 0.18), sockm, socks, 0.05)
key = bpy.data.objects.new("key", None); bpy.context.collection.objects.link(key)
bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.05, location=(0, 0, 0.25), rotation=(math.pi / 2, 0, 0)); kr = bpy.context.object; kr.parent = key; kr.data.materials.append(gold)
B.box("kshaft", (0, 0, -0.1), (0.07, 0.07, 0.5), gold, key, 0.01); B.box("kteeth", (0.08, 0, -0.28), (0.12, 0.07, 0.12), gold, key, 0.01)

# ---- cast (original designs) ----
LEO = dict(skin=(245, 205, 160), hair=(70, 50, 35), shirt=(60, 120, 220), pants=(50, 50, 60), shoe=(240, 240, 240))
RYAN = dict(skin=(250, 215, 180), hair=(230, 170, 60), shirt=(250, 250, 250), pants=(30, 30, 40), shoe=(30, 30, 30), tie=(200, 30, 40))
GRAMPS = dict(skin=(235, 190, 160), hair=(225, 225, 230), shirt=(140, 90, 60), pants=(70, 70, 80), shoe=(50, 40, 30), hood=True)
K1 = dict(skin=(150, 100, 70), hair=(20, 20, 20), shirt=(240, 120, 180), pants=(70, 70, 90), shoe=(250, 250, 250), long=True)
K2 = dict(skin=(250, 215, 180), hair=(230, 120, 40), shirt=(250, 160, 60), pants=(60, 60, 80), shoe=(240, 240, 240))
leo = B.Char("leo", LEO, (1.9, -0.2, 0), math.radians(-20))
ryan = B.Char("ryan", RYAN, (-1.0, 0.0, 0), math.radians(20))
gp = B.Char("gp", GRAMPS, (3.6, 0.8, 0), math.radians(-40))
crowd = [B.Char("k1", K1, (-3.2, 2.6, 0), math.radians(15)), B.Char("k2", K2, (1.2, 2.9, 0), math.radians(-5))]
socks.parent = leo.parts["armL"]; socks.location = (0, -0.25, -1.05)
key.parent = leo.parts["armL"]; key.location = (0, -0.3, -1.25); key.scale = (2.2, 2.2, 2.2); key.hide_render = True
for o in key.children: o.hide_render = True
cam, look = B.camera((0, -7, 2.2), (0, 1, 1.9), 30)

def env(i, t):
    ln = LINES[i]
    if ln["start"] <= t < ln["start"] + ln["dur"]: return ln["env"][min(int((t - ln["start"]) * 30), len(ln["env"]) - 1)]
    return 0.0
def line_at(t):
    i = 0
    for j, ln in enumerate(LINES):
        if t >= ln["start"] - 0.1: i = j
    return i
def lerp(a, b, k): return a + (b - a) * k
def shot(p0, l0, p1=None, l1=None, k=0.0):
    p1 = p1 or p0; l1 = l1 or l0
    cam.location = tuple(lerp(a, b, k) for a, b in zip(p0, p1)); look.location = tuple(lerp(a, b, k) for a, b in zip(l0, l1))

def show(obj, v):
    obj.hide_render = not v
    for o in obj.children_recursive: o.hide_render = not v

def state(f):
    t = f / FPS; i = line_at(t); lt = t - LINES[i]["start"]; D = LINES[i]["dur"] + 0.3; u = max(0, min(1, lt / D))
    e = env(i, t); who = EP["lines"][i][0]
    tk = lambda w: e if who == w else 0.0
    leo.set_face("sad"); leo.pose(t=t, armL=-0.9, armR=0.1); ryan.set_face("smug"); ryan.pose(t=t, armL=-0.3, armR=0.3)
    gp.set_face("normal"); gp.pose(t=t)
    for k, c in enumerate(crowd): c.set_face("normal"); c.pose(t=t + k)
    show(socks, i < 5); show(key, i >= 5)
    if i == 0:
        shot((0.2, -7.4, 2.3), (0.4, 1, 1.9), (0.3, -6.2, 2.2), (0.5, 1, 1.9), u)
        ryan.set_face("smug"); ryan.pose(t=t, armL=-2.8, armR=-2.8)
    elif i == 1:
        shot((-1.0, -3.4, 2.6), (-1.0, 0.2, 2.4)); ryan.set_face("smug", tk("ryan")); ryan.pose(t=t, armL=-1.2, armR=0.3 + math.sin(t * 6) * 0.15)
        for c in crowd: c.set_face("shock")
    elif i == 2:
        shot((1.8, -2.9, 2.5), (1.9, -0.2, 2.2)); leo.set_face("sad", tk("me"))
    elif i == 3:
        shot((3.0, -3.6, 2.7), (3.5, 0.8, 2.6)); gp.set_face("smug"); gp.pose(t=t, armL=-0.6, armR=0.1, head=0.2 * math.sin(t * 3))
    elif i == 4:
        shot((2.8, -3.0, 2.7), (3.4, 0.6, 2.65)); gp.set_face("smug", tk("grandpa")); gp.pose(t=t, armL=-1.3, armR=0.1)
    elif i == 5:
        shot((2.4, -3.4, 2.5), (1.8, -0.5, 2.1), (2.3, -3.0, 2.4), (1.8, -0.5, 2.1), u); leo.set_face("shock"); leo.pose(t=t, armL=-1.4, armR=0.1)
    elif i == 6:
        shot((2.6, -4.6, 2.5), (2.8, 0.3, 2.2)); gp.set_face("normal", tk("grandpa")); gp.pose(t=t, armL=-1.0, armR=0.1)
        leo.set_face("shock"); leo.pose(t=t, armL=-1.4, armR=0.1)
    elif i == 7:
        shot((-1.0, -2.8, 2.8), (-1.0, 0.0, 2.75)); ryan.set_face("shock", tk("ryan")); ryan.pose(t=t, armL=-2.7, armR=-2.7)
    else:
        shot((1.6, -6.6, 2.3), (1.8, 0.5, 2.0)); gp.set_face("smug", tk("grandpa")); gp.pose(t=t, armL=-1.0, armR=0.1)
        leo.set_face("smug"); leo.pose(t=t, armL=-2.6, armR=-2.6); ryan.set_face("sad")
        for c in crowd: c.set_face("shock")

EP = json.load(open("/home/claude/ep16/ep.json"))

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for f in map(int, sys.argv[2:]):
            state(f); sc.render.filepath = f"/home/claude/ep16/still_{f}.jpg"; bpy.ops.render.render(write_still=True)
    else:
        part, parts = int(sys.argv[2]), int(sys.argv[3])
        for f in range(part, NF, parts):
            p = f"{OUT}/f{f:04d}.jpg"
            if os.path.exists(p): continue
            state(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
