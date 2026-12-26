"""StoryZone ep14 (3D): My Best Friend Stole My Project.
Usage: python3 scene3d.py still <frame> | python3 scene3d.py render <part> <parts>"""
import sys, os, json, math
sys.path.insert(0, "/home/claude/b3d")
import bpy
import blocky3d as B
from PIL import Image, ImageDraw

FPS = 12
TL = json.load(open("/home/claude/ep15/timeline.json")); LINES = TL["lines"]; TOTAL = TL["total"] + 0.9
NF = int(TOTAL * FPS) + 1
OUT = "/home/claude/ep15/frames2"; os.makedirs(OUT, exist_ok=True)

sc = B.reset(540, 960, 6); sc.render.threads_mode = "FIXED"; sc.render.threads = 1
B.world_sky(); B.school()

# ---- props ----
wood = B.mat("wood", B.srgb((170, 120, 75)), 0.7)
bench = B.mat("bench", B.srgb((60, 110, 190)), 0.6)
B.box("bench", (0.6, 1.6, 0.45), (3.0, 0.7, 0.12), bench); B.box("benchb", (0.6, 1.95, 0.8), (3.0, 0.1, 0.6), bench)
for x in (-0.8, 2.0): B.box(f"bl{x}", (x, 1.6, 0.2), (0.12, 0.6, 0.4), B.mat(f"bm{x}", B.srgb((60, 60, 65)), 0.4), bevel=0.01)
red = B.mat("bagred", B.srgb((200, 40, 50)), 0.7)
bag = bpy.data.objects.new("bag", None); bpy.context.collection.objects.link(bag); bag.location = (-1.5, 0.9, 0)
B.box("bagb", (0, 0, 0.35), (0.7, 0.35, 0.7), red, bag, 0.08); B.box("bagp", (0, -0.2, 0.25), (0.5, 0.06, 0.3), B.mat("bagp", B.srgb((160, 30, 40)), 0.7), bag, 0.04)
cash = B.mat("cash", B.srgb((110, 190, 90)), 0.6)
money = []
for k in range(4):
    bpy.ops.mesh.primitive_plane_add(size=0.3, location=(-1.5 + (k - 1.5) * 0.12, 0.7, 0.75 + k * 0.02), rotation=(0.3, 0.2 * k, 0.4 * k)); m = bpy.context.object; m.scale = (1.0, 0.5, 1); m.data.materials.append(cash); m.hide_render = True; money.append(m)
grey = B.mat("camg", B.srgb((220, 220, 225)), 0.3); blk = B.mat("camb", B.srgb((20, 20, 25)), 0.2)
B.box("seccam", (3.4, 7.3, 5.0), (0.5, 0.8, 0.35), grey, bevel=0.04); B.box("seclens", (3.4, 6.85, 4.98), (0.22, 0.12, 0.22), blk, bevel=0.02)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(3.6, 6.88, 5.12)); led = bpy.context.object
ledm = B.mat("led", B.srgb((255, 40, 40)), 0.3, emit=4.0); led.data.materials.append(ledm)

# ---- cast (original designs) ----
LEO = dict(skin=(245, 205, 160), hair=(70, 50, 35), shirt=(60, 120, 220), pants=(50, 50, 60), shoe=(240, 240, 240))
JAKE = dict(skin=(250, 210, 170), hair=(240, 200, 60), shirt=(220, 40, 50), pants=(40, 60, 140), shoe=(250, 250, 250), cap=(30, 30, 30), hood=True)
SAM = dict(skin=(160, 110, 80), hair=(25, 20, 20), shirt=(120, 120, 110), pants=(70, 65, 60), shoe=(90, 80, 70), hood=True)
REED = dict(skin=(200, 150, 115), hair=(60, 35, 25), shirt=(130, 70, 180), pants=(50, 40, 70), shoe=(30, 30, 30), long=True)
K1 = dict(skin=(250, 215, 180), hair=(230, 120, 40), shirt=(250, 160, 60), pants=(60, 60, 80), shoe=(240, 240, 240))
K2 = dict(skin=(150, 100, 70), hair=(20, 20, 20), shirt=(240, 120, 180), pants=(70, 70, 90), shoe=(250, 250, 250), long=True)
sam = B.Char("sam", SAM, (0.5, 0.6, 0), math.radians(-5))
jake = B.Char("jake", JAKE, (-1.0, 0.2, 0), math.radians(25))
leo = B.Char("leo", LEO, (2.4, -0.3, 0), math.radians(-30))
reed = B.Char("reed", REED, (-2.7, 0.6, 0), math.radians(35))
crowd = [B.Char("k1", K1, (-2.0, 2.8, 0), math.radians(15)), B.Char("k2", K2, (2.6, 2.6, 0), math.radians(-15))]
reed.root.hide_render = False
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

def show_reed(v):
    for o in [reed.root] + list(reed.root.children_recursive): o.hide_render = not v

def state(f):
    t = f / FPS; i = line_at(t); lt = t - LINES[i]["start"]; D = LINES[i]["dur"] + 0.3; u = max(0, min(1, lt / D))
    e = env(i, t); who = EP["lines"][i][0]
    tk = lambda w: e if who == w else 0.0
    sam.set_face("sad"); sam.pose(t=t, armL=0.1, armR=-0.1); jake.set_face("smug"); jake.pose(t=t, armL=-0.3, armR=0.3)
    leo.set_face("normal"); leo.pose(t=t)
    for k, c in enumerate(crowd): c.set_face("normal"); c.pose(t=t + k)
    show_reed(i >= 7); reed.set_face("normal"); reed.pose(t=t)
    for m in money: m.hide_render = True
    ledm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4.0 * (0.5 + 0.5 * math.sin(t * 6))
    sam.root.location = (0.5, 0.6, 0)
    if i == 0:
        k = min(1, lt / 2.0); sam.root.location = (lerp(4.0, 0.5, k), lerp(-0.6, 0.6, k), 0); sam.pose(walk=1 if k < 1 else 0, t=t)
        sam.root.rotation_euler = (0, 0, math.radians(90 if k < 1 else -5))
        shot((0.2, -7.0, 2.2), (0.6, 1, 1.9), (0.2, -6.0, 2.1), (0.6, 1, 1.9), u)
        for c in crowd: c.set_face("smug")
    else:
        sam.root.rotation_euler = (0, 0, math.radians(-5))
    if i == 1:
        shot((-0.8, -3.6, 2.6), (-0.6, 0.5, 2.3)); jake.set_face("smug", tk("jake")); jake.pose(t=t, armL=-1.5, armR=0.3)
    elif i == 2:
        shot((2.2, -3.2, 2.6), (2.4, -0.3, 2.5)); leo.set_face("shock"); leo.pose(t=t, armL=-0.8 + math.sin(t * 6) * 0.2, armR=0.2)
    elif i == 3:
        shot((-0.4, -5.2, 2.4), (-0.2, 0.5, 2.0)); jake.set_face("angry", tk("jake")); jake.pose(t=t, armL=-1.55, armR=0.2)
        for c in crowd: c.set_face("shock")
    elif i == 4:
        shot((0.5, -2.8, 2.7), (0.5, 0.6, 2.7)); sam.set_face("sad", tk("sam")); sam.pose(t=t, armL=-0.6, armR=0.6)
    elif i == 5:
        shot((0.2, -6.6, 2.2), (0.4, 1, 1.9), (0.8, -5.6, 2.2), (1.4, 0.5, 2.0), u)
        jake.set_face("smug"); jake.pose(t=t, armL=-1.5, armR=0.2)
        for k, c in enumerate(crowd): c.set_face("angry"); c.pose(t=t, armL=-1.5, armR=0.2)
        leo.set_face("normal")
    elif i == 6:
        if lt < 1.0: shot((2.2, -3.2, 2.6), (2.4, -0.3, 2.5)); leo.set_face("normal", tk("me")); leo.pose(t=t, armL=-2.4, armR=0.1)
        else: shot((2.6, 3.5, 3.6), (3.4, 7.0, 5.0))
    elif i == 7:
        shot((-1.8, -4.4, 2.3), (-1.8, 0.7, 1.4)); reed.set_face("angry", tk("teacher")); reed.pose(t=t, armL=-1.4, armR=0.2)
        for m in money: m.hide_render = False
        jake.set_face("shock")
    elif i == 8:
        shot((-1.0, -2.8, 2.8), (-0.95, 0.2, 2.75)); jake.set_face("shock", tk("jake")); jake.pose(t=t, armL=-2.6, armR=-2.6)
        for m in money: m.hide_render = False
    elif i == 9:
        shot((1.4, -5.0, 2.2), (1.4, 0.4, 2.0)); sam.set_face("normal", tk("sam")); sam.pose(t=t, armL=-1.2, armR=0.1)
        leo.set_face("smug"); leo.pose(t=t, armL=-1.2, armR=0.1); jake.set_face("sad")
        for m in money: m.hide_render = False

EP = json.load(open("/home/claude/ep15/ep.json"))

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for f in map(int, sys.argv[2:]):
            state(f); sc.render.filepath = f"/home/claude/ep15/still_{f}.jpg"; bpy.ops.render.render(write_still=True)
    else:
        part, parts = int(sys.argv[2]), int(sys.argv[3])
        for f in range(part, NF, parts):
            p = f"{OUT}/f{f:04d}.jpg"
            if os.path.exists(p): continue
            state(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
