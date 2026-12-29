"""StoryZone ep14 (3D): My Best Friend Stole My Project.
Usage: python3 scene3d.py still <frame> | python3 scene3d.py render <part> <parts>"""
import sys, os, json, math
sys.path.insert(0, "/home/claude/b3d")
import bpy
import blocky3d as B
from PIL import Image, ImageDraw

FPS = 12
TL = json.load(open("/home/claude/ep18/timeline.json")); LINES = TL["lines"]; TOTAL = TL["total"] + 0.9
NF = int(TOTAL * FPS) + 1
OUT = "/home/claude/ep18/frames2"; os.makedirs(OUT, exist_ok=True)

sc = B.reset(540, 960, 6); sc.render.threads_mode = "FIXED"; sc.render.threads = 1
B.world_sky(); B.school()

# ---- props ----
metal = B.mat("metal", B.srgb((170, 175, 185)), 0.35); wood = B.mat("wood", B.srgb((170, 120, 75)), 0.7)
yellow = B.mat("yel", B.srgb((250, 200, 40)), 0.5)
B.box("bucket", (-0.1, 0.4, 0.3), (0.55, 0.55, 0.6), yellow, bevel=0.05)
mop = bpy.data.objects.new("mop", None); bpy.context.collection.objects.link(mop)
B.box("mstick", (0, 0, 0), (0.08, 0.08, 1.9), wood, mop, 0.01); B.box("mhead", (0, 0, -0.95), (0.5, 0.2, 0.18), B.mat("mophead", B.srgb((230, 230, 220)), 0.9), mop, 0.04)
puddle = B.mat("puddle", B.srgb((140, 190, 230)), 0.05)
bpy.ops.mesh.primitive_cylinder_add(radius=0.6, depth=0.02, location=(-1.2, -0.6, 0.02)); pd = bpy.context.object; pd.scale = (1.4, 0.8, 1); pd.data.materials.append(puddle); pd.hide_render = True
gold = B.mat("gold", B.srgb((250, 200, 60)), 0.2); gold.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 1.0
badge = B.box("badge", (0, 0, 0), (0.2, 0.04, 0.2), gold, bevel=0.03)

# ---- cast (original designs) ----
LEO = dict(skin=(245, 205, 160), hair=(70, 50, 35), shirt=(60, 120, 220), pants=(50, 50, 60), shoe=(240, 240, 240))
JAKE = dict(skin=(250, 210, 170), hair=(240, 200, 60), shirt=(220, 40, 50), pants=(40, 60, 140), shoe=(250, 250, 250), cap=(30, 30, 30), hood=True)
BEN = dict(skin=(205, 160, 125), hair=(215, 215, 220), shirt=(60, 90, 140), pants=(60, 90, 140), shoe=(50, 40, 30))
BEN_SUIT = dict(skin=(205, 160, 125), hair=(215, 215, 220), shirt=(25, 25, 30), pants=(25, 25, 30), shoe=(15, 15, 15), tie=(200, 160, 40))
REED = dict(skin=(200, 150, 115), hair=(60, 35, 25), shirt=(130, 70, 180), pants=(50, 40, 70), shoe=(30, 30, 30), long=True)
K1 = dict(skin=(250, 215, 180), hair=(230, 120, 40), shirt=(250, 160, 60), pants=(60, 60, 80), shoe=(240, 240, 240))
K2 = dict(skin=(150, 100, 70), hair=(20, 20, 20), shirt=(240, 120, 180), pants=(70, 70, 90), shoe=(250, 250, 250), long=True)
ben = B.Char("ben", BEN, (0.4, 0.5, 0), math.radians(-10))
bens = B.Char("bens", BEN_SUIT, (0.4, 0.5, 0), math.radians(-10))
jake = B.Char("jake", JAKE, (-1.4, -0.1, 0), math.radians(25))
leo = B.Char("leo", LEO, (2.2, -0.3, 0), math.radians(-30))
reed = B.Char("reed", REED, (-2.8, 0.8, 0), math.radians(30))
crowd = [B.Char("k1", K1, (-2.0, 2.8, 0), math.radians(15)), B.Char("k2", K2, (2.6, 2.6, 0), math.radians(-15))]
mop.parent = ben.parts["armL"]; mop.location = (0, -0.3, -0.95); mop.rotation_euler = (1.2, 0, 0)
badge.parent = bens.root; badge.location = (-0.3, -0.27, 1.75)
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
    suit = i >= 6
    show(ben.root, not suit); show(bens.root, suit); show(reed.root, i >= 5)
    ben.set_face("normal"); ben.pose(t=t, armL=-0.5 + 0.25 * math.sin(t * 4), armR=0.1)
    bens.set_face("smug"); bens.pose(t=t)
    jake.set_face("smug"); jake.pose(t=t, armL=-0.3, armR=0.3); leo.set_face("normal"); leo.pose(t=t)
    reed.set_face("normal"); reed.pose(t=t)
    for k, c in enumerate(crowd): c.set_face("normal"); c.pose(t=t + k)
    if i == 0:
        shot((0.2, -7.0, 2.2), (0.4, 1, 1.9), (0.2, -6.0, 2.1), (0.4, 1, 1.9), u)
        jake.set_face("smug"); jake.pose(t=t, armL=-1.5, armR=0.2)
        for c in crowd: c.set_face("smug"); c.pose(t=t, armL=-1.2 - abs(math.sin(t * 8)) * 0.4, armR=0.2)
    elif i == 1:
        shot((-1.3, -3.4, 2.6), (-1.1, 0.2, 2.4)); jake.set_face("smug", tk("jake")); jake.pose(t=t, armL=-1.55, armR=0.3)
    elif i == 2:
        shot((2.0, -3.2, 2.6), (2.2, -0.3, 2.5)); leo.set_face("normal")
    elif i == 3:
        shot((1.4, -4.2, 2.5), (1.3, 0.1, 2.3)); leo.set_face("normal", tk("me")); leo.pose(t=t, armL=-0.9, armR=0.1)
    elif i == 4:
        shot((0.4, -2.8, 2.7), (0.4, 0.5, 2.7)); ben.set_face("smug", tk("ben"))
    elif i == 5:
        shot((-2.4, -4.4, 2.4), (-2.6, 0.8, 2.2), (-2.0, -3.6, 2.4), (-2.6, 0.8, 2.3), u); reed.pose(walk=1 if u < 0.7 else 0, t=t)
    elif i == 6:
        if lt < 1.4: shot((-2.2, -3.6, 2.6), (-2.7, 0.8, 2.5)); reed.set_face("normal", tk("teacher")); reed.pose(t=t, armL=-1.3, armR=0.1)
        else: shot((0.4, -3.6, 2.6), (0.4, 0.5, 2.4)); bens.set_face("smug"); bens.pose(t=t, armL=-0.6, armR=0.1)
        for c in crowd: c.set_face("shock")
    elif i == 7:
        shot((-1.3, -2.8, 2.8), (-1.35, -0.1, 2.75)); jake.set_face("shock", tk("jake")); jake.pose(t=t, armL=-2.6, armR=-2.6)
    else:
        shot((-0.4, -5.2, 2.3), (-0.4, 0.3, 2.0)); bens.set_face("smug", tk("ben")); bens.pose(t=t, armL=-1.3, armR=0.1)
        jake.set_face("sad"); leo.set_face("smug")
        for c in crowd: c.set_face("shock")

EP = json.load(open("/home/claude/ep18/ep.json"))

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for f in map(int, sys.argv[2:]):
            state(f); sc.render.filepath = f"/home/claude/ep18/still_{f}.jpg"; bpy.ops.render.render(write_still=True)
    else:
        part, parts = int(sys.argv[2]), int(sys.argv[3])
        for f in range(part, NF, parts):
            p = f"{OUT}/f{f:04d}.jpg"
            if os.path.exists(p): continue
            state(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
