"""StoryZone ep22 (3D): The Lemonade Deal.
Usage: python3 scene3d.py still <frame> | python3 scene3d.py render <part> <parts>"""
import sys, os, json, math
sys.path.insert(0, "/home/claude/b3d")
import bpy
import blocky3d as B

D0 = "/home/claude/ep22"
FPS = 12
TL = json.load(open(f"{D0}/timeline.json")); LINES = TL["lines"]; TOTAL = TL["total"] + 0.9
NF = int(TOTAL * FPS) + 1
OUT = f"{D0}/frames2"; os.makedirs(OUT, exist_ok=True)
EP = json.load(open(f"{D0}/ep.json"))

sc = B.reset(540, 960, 6); sc.render.threads_mode = "FIXED"; sc.render.threads = 1
B.world_sky()

# ---- winter street ----
snow = B.mat("snow", B.srgb((232, 238, 245)), 0.8); B.box("ground", (0, 0, -0.05), (80, 80, 0.1), snow, bevel=0)
road = B.mat("road", B.srgb((70, 72, 78)), 0.8); B.box("road", (0, -3.2, 0.01), (80, 3.2, 0.02), road, bevel=0)
siding = B.mat("siding", B.srgb((95, 85, 105)), 0.8); roofm = B.mat("roofm", B.srgb((45, 35, 55)), 0.7)
trim = B.mat("trim", B.srgb((250, 250, 245)), 0.5); glass = B.mat("glass", B.srgb((120, 200, 140)), 0.1, emit=0.35)
B.box("house", (0, 8, 3), (16, 2, 6), siding, bevel=0); B.box("roof", (0, 8, 6.4), (17, 3, 0.8), roofm, bevel=0.05)
B.box("roofsnow", (0, 8, 6.85), (17.2, 3.1, 0.15), snow, bevel=0.05)
for x in (-5, 5): B.box(f"w{x}", (x, 6.98, 3.2), (2.4, 0.05, 1.8), glass, bevel=0); B.box(f"wf{x}", (x, 6.97, 3.2), (2.7, 0.04, 2.1), trim, bevel=0)
for x, y in ((-7, 3), (7.5, 4)):
    B.box(f"trunk{x}", (x, y, 1.0), (0.5, 0.5, 2.0), B.mat(f"bark{x}", B.srgb((110, 75, 50)), 0.8), bevel=0.02)
    B.box(f"leaf{x}", (x, y, 2.8), (2.2, 2.2, 1.8), B.mat(f"pine{x}", B.srgb((40, 100, 70)), 0.8), bevel=0.1)
    B.box(f"lsnow{x}", (x, y, 3.75), (2.0, 2.0, 0.2), snow, bevel=0.05)
# door + porch
doorm = B.mat("doorm", B.srgb((70, 40, 35)), 0.7); dark = B.mat("dark", B.srgb((15, 12, 18)), 0.9)
B.box("doorway", (0, 6.99, 1.3), (1.5, 0.04, 2.6), dark, bevel=0)
door = B.box("door", (0, 6.9, 1.3), (1.5, 0.12, 2.6), doorm, bevel=0.02)
B.box("doorframe", (0, 6.97, 1.35), (1.8, 0.03, 2.85), trim, bevel=0)
B.box("porch", (0, 6.2, 0.1), (3.4, 1.6, 0.2), B.mat("porchm", B.srgb((80, 70, 75)), 0.8), bevel=0.02)
B.box("knob", (0.5, 6.82, 1.25), (0.1, 0.06, 0.1), B.mat("knobm", B.srgb((220, 180, 60)), 0.3), bevel=0.02)

# ---- cast (original designs) ----
LEO = dict(skin=(245, 205, 160), hair=(70, 50, 35), shirt=(60, 120, 220), pants=(50, 50, 60), shoe=(240, 240, 240), cap=(240, 80, 60))
ZOE = dict(skin=(200, 150, 110), hair=(30, 25, 25), shirt=(250, 200, 60), pants=(60, 80, 150), shoe=(250, 250, 250), long=True)
VALE = dict(skin=(235, 200, 175), hair=(200, 200, 210), shirt=(120, 70, 140), pants=(60, 50, 70), shoe=(40, 30, 30), long=True)
leo = B.Char("leo", LEO, (-0.6, -1.0, 0), math.radians(5))
zoe = B.Char("zoe", ZOE, (0.9, -1.0, 0), math.radians(-5))
vale = B.Char("vale", VALE, (0.0, 6.55, 0.2), 0.0)
cam, look = B.camera((0, -9, 2.2), (0, 1, 1.9), 30)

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
    for c in (leo, zoe, vale): c.set_face("normal"); c.pose(t=t)
    opened = i >= 4 or (i == 3 and u > 0.35)
    door.hide_render = opened; show(vale.root, opened)
    leo.root.location = (-0.6, -1.0, 0) if i < 2 else (0.9, 5.6, 0.2); leo.root.rotation_euler.z = math.radians(5)
    zoe.root.location = (0.9, -1.0, 0) if i < 7 else (-1.3, 4.9, 0); zoe.root.rotation_euler.z = math.radians(-5 if i < 7 else 15)
    show(zoe.root, i < 2 or i >= 7)
    if i == 0:
        shot((0.2, -9.5, 2.0), (0.2, 4.0, 3.0), (0.2, -8.0, 2.0), (0.2, 4.0, 3.0), u); leo.set_face("sad"); zoe.set_face("smug")
    elif i == 1:
        shot((1.0, -4.4, 2.5), (0.9, -1.0, 2.35)); zoe.set_face("smug", tk("zoe")); zoe.pose(t=t, armL=-1.6, armR=-0.3)
    elif i == 2:
        leo.root.rotation_euler.z = math.radians(180); shot((3.6, 3.2, 2.6), (0.5, 6.2, 2.0))
        leo.pose(t=t, armR=-2.3 + 0.35 * math.sin(t * 14), armL=-0.2)
    elif i == 3:
        leo.root.rotation_euler.z = math.radians(180); shot((0.5, 1.2, 2.4), (0.0, 6.6, 2.2), (0.5, 2.4, 2.4), (0.0, 6.6, 2.3), u)
        vale.set_face("normal")
    elif i in (4, 6):
        shot((-1.1, 3.4, 2.6), (0.0, 6.55, 2.5)); vale.set_face("smug", tk("vale")); vale.pose(t=t, armL=-0.3, armR=-1.4 if i == 6 else -0.3)
    elif i == 5:
        shot((0.9, 2.6, 2.6), (0.9, 5.6, 2.55)); leo.set_face("shock", tk("me")); leo.pose(t=t, armL=-2.8, armR=-2.8)
    elif i == 7:
        shot((-1.2, 1.8, 2.5), (-1.3, 4.9, 2.35)); zoe.set_face("shock", tk("zoe")); zoe.pose(t=t, armL=-2.8, armR=-2.8)
    else:
        shot((0.0, -1.2, 2.7), (0.1, 5.6, 2.2)); leo.set_face("smug", tk("me")); leo.pose(t=t, armL=-0.3, armR=-1.4)
        vale.set_face("smug"); zoe.set_face("sad")

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for f in map(int, sys.argv[2:]):
            state(f); sc.render.filepath = f"{D0}/still_{f}.jpg"; bpy.ops.render.render(write_still=True)
    else:
        part, parts = int(sys.argv[2]), int(sys.argv[3])
        for f in range(part, NF, parts):
            p = f"{OUT}/f{f:04d}.jpg"
            if os.path.exists(p): continue
            state(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
