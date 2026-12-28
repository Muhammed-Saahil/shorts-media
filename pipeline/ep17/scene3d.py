"""StoryZone ep14 (3D): My Best Friend Stole My Project.
Usage: python3 scene3d.py still <frame> | python3 scene3d.py render <part> <parts>"""
import sys, os, json, math
sys.path.insert(0, "/home/claude/b3d")
import bpy
import blocky3d as B
from PIL import Image, ImageDraw

FPS = 12
TL = json.load(open("/home/claude/ep17/timeline.json")); LINES = TL["lines"]; TOTAL = TL["total"] + 0.9
NF = int(TOTAL * FPS) + 1
OUT = "/home/claude/ep17/frames2"; os.makedirs(OUT, exist_ok=True)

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
# car
paint = B.mat("paint", B.srgb((40, 120, 220)), 0.25); tire = B.mat("tire", B.srgb((25, 25, 28)), 0.7); win = B.mat("cwin", B.srgb((120, 170, 210)), 0.1)
B.box("carb", (-0.4, 2.2, 0.75), (4.2, 1.9, 0.9), paint, bevel=0.12); B.box("cart", (-0.6, 2.2, 1.55), (2.4, 1.7, 0.8), paint, bevel=0.12)
B.box("carw", (-0.6, 1.33, 1.55), (2.1, 0.05, 0.6), win, bevel=0.02)
for x in (-1.8, 1.0):
    for y in (1.25, 3.15): B.box(f"tire{x}{y}", (x, y, 0.38), (0.8, 0.3, 0.8), tire, bevel=0.15)
bucket = B.mat("bucket", B.srgb((250, 210, 60)), 0.5); B.box("bucket", (1.0, 0.7, 0.25), (0.5, 0.5, 0.5), bucket, bevel=0.05)
crack = B.mat("crack", (0.95, 0.95, 0.95), 0.3)
cracks = []
for k in range(6):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(5, 6.93, 3.2), rotation=(math.pi / 2, k * 0.55, 0)); c = bpy.context.object; c.scale = (0.03, 1.0, 1); c.data.materials.append(crack); c.hide_render = True; cracks.append(c)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.18, location=(3.9, -0.2, 2.05)); ball = bpy.context.object
ball.data.materials.append(B.mat("ball", B.srgb((245, 245, 240)), 0.5)); ball.hide_render = True
phone = B.box("phone", (0, 0, 0), (0.25, 0.05, 0.4), B.mat("phone", B.srgb((20, 20, 25)), 0.2), bevel=0.02)

# ---- cast (original designs) ----
LEO = dict(skin=(245, 205, 160), hair=(70, 50, 35), shirt=(60, 120, 220), pants=(50, 50, 60), shoe=(240, 240, 240))
ZOE = dict(skin=(245, 205, 160), hair=(70, 50, 35), shirt=(250, 120, 180), pants=(80, 70, 140), shoe=(250, 250, 250), long=True)
MOM = dict(skin=(240, 200, 160), hair=(110, 60, 40), shirt=(60, 170, 120), pants=(50, 50, 70), shoe=(60, 40, 30), long=True)
leo = B.Char("leo", LEO, (1.9, -0.2, 0), math.radians(-20))
zoe = B.Char("zoe", ZOE, (-0.6, -0.1, 0), math.radians(15))
mom = B.Char("mom", MOM, (3.7, 0.6, 0), math.radians(-40))
phone.parent = zoe.parts["armR"]; phone.location = (0, -0.3, -1.05)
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
    leo.set_face("normal"); leo.pose(t=t); zoe.set_face("smug"); zoe.pose(t=t, armL=-0.3, armR=-1.0); mom.set_face("normal"); mom.pose(t=t)
    show(phone, i <= 2)
    for c in cracks: c.hide_render = i < 7
    show(ball, i >= 7)
    if i == 0:
        shot((0.4, -7.6, 2.4), (0.6, 1.2, 1.9), (0.5, -6.4, 2.2), (0.6, 1.2, 1.9), u); leo.set_face("sad"); leo.pose(t=t, armL=-0.6 + math.sin(t * 8) * 0.4, armR=0.2)
    elif i == 1:
        shot((-0.6, -3.4, 2.6), (-0.5, 0.0, 2.4)); zoe.set_face("smug", tk("zoe")); zoe.pose(t=t, armL=-2.6, armR=-1.0)
    elif i == 2:
        shot((1.8, -2.9, 2.5), (1.9, -0.2, 2.3)); leo.set_face("angry", tk("me")); leo.pose(t=t, armL=-1.5, armR=0.1)
    elif i == 3:
        shot((3.0, -3.4, 2.7), (3.6, 0.6, 2.5)); mom.set_face("normal", tk("mom")); mom.pose(t=t, armL=-1.3, armR=0.1)
    elif i == 4:
        shot((1.8, -2.6, 2.6), (1.9, -0.2, 2.5), (1.8, -2.2, 2.6), (1.9, -0.2, 2.55), u); leo.set_face("smug")
    elif i == 5:
        shot((2.6, -5.0, 2.4), (2.7, 0.3, 2.1)); leo.set_face("normal", tk("me")); leo.pose(t=t, armL=-1.0, armR=0.1)
    elif i == 6:
        shot((-0.6, -3.0, 2.7), (-0.5, -0.1, 2.6)); zoe.set_face("smug", tk("zoe")); zoe.pose(t=t, armL=-2.8, armR=-2.8)
    elif i == 7:
        if lt < 1.4: shot((5.0, 3.6, 3.0), (5.0, 7.0, 3.1))
        else: shot((3.0, -3.0, 2.6), (3.7, 0.4, 2.3))
        mom.set_face("angry", tk("mom")); mom.pose(t=t, armL=-1.7, armR=0.1)
    elif i == 8:
        shot((-0.6, -2.8, 2.8), (-0.55, -0.1, 2.75)); zoe.set_face("shock", tk("zoe")); zoe.pose(t=t, armL=-2.6, armR=-2.6)
    else:
        shot((1.2, -6.6, 2.3), (1.4, 0.4, 2.0)); leo.set_face("smug", tk("me")); leo.pose(t=t, armL=0.6, armR=-0.6)
        zoe.set_face("sad"); mom.set_face("angry"); mom.pose(t=t, armL=-1.6, armR=0.1)

EP = json.load(open("/home/claude/ep17/ep.json"))

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for f in map(int, sys.argv[2:]):
            state(f); sc.render.filepath = f"/home/claude/ep17/still_{f}.jpg"; bpy.ops.render.render(write_still=True)
    else:
        part, parts = int(sys.argv[2]), int(sys.argv[3])
        for f in range(part, NF, parts):
            p = f"{OUT}/f{f:04d}.jpg"
            if os.path.exists(p): continue
            state(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
