"""StoryZone ep19 (3D): The Lemonade Deal.
Usage: python3 scene3d.py still <frame> | python3 scene3d.py render <part> <parts>"""
import sys, os, json, math
sys.path.insert(0, "/home/claude/b3d")
import bpy
import blocky3d as B

D0 = "/home/claude/ep19"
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
siding = B.mat("siding", B.srgb((200, 215, 235)), 0.8); roofm = B.mat("roofm", B.srgb((90, 70, 110)), 0.7)
trim = B.mat("trim", B.srgb((250, 250, 245)), 0.5); glass = B.mat("glass", B.srgb((255, 220, 150)), 0.1, emit=0.6)
B.box("house", (0, 8, 3), (16, 2, 6), siding, bevel=0); B.box("roof", (0, 8, 6.4), (17, 3, 0.8), roofm, bevel=0.05)
B.box("roofsnow", (0, 8, 6.85), (17.2, 3.1, 0.15), snow, bevel=0.05)
for x in (-5, 5): B.box(f"w{x}", (x, 6.98, 3.2), (2.4, 0.05, 1.8), glass, bevel=0); B.box(f"wf{x}", (x, 6.97, 3.2), (2.7, 0.04, 2.1), trim, bevel=0)
for x, y in ((-7, 3), (7.5, 4)):
    B.box(f"trunk{x}", (x, y, 1.0), (0.5, 0.5, 2.0), B.mat(f"bark{x}", B.srgb((110, 75, 50)), 0.8), bevel=0.02)
    B.box(f"leaf{x}", (x, y, 2.8), (2.2, 2.2, 1.8), B.mat(f"pine{x}", B.srgb((40, 100, 70)), 0.8), bevel=0.1)
    B.box(f"lsnow{x}", (x, y, 3.75), (2.0, 2.0, 0.2), snow, bevel=0.05)
# lemonade stand
wood = B.mat("wood", B.srgb((200, 150, 90)), 0.7); yel = B.mat("yel", B.srgb((255, 220, 60)), 0.5)
B.box("counter", (0.6, 0.6, 0.55), (1.8, 0.7, 1.1), wood, bevel=0.03)
for x in (-0.25, 1.45): B.box(f"post{x}", (x, 0.85, 1.7), (0.1, 0.1, 3.4), wood, bevel=0.01)
B.box("sign", (0.6, 0.85, 3.35), (1.9, 0.08, 0.5), yel, bevel=0.03)
for k in range(5): B.box(f"stripe{k}", (-0.15 + k * 0.38, 0.8, 3.35), (0.18, 0.02, 0.5), B.mat(f"st{k}", B.srgb((240, 90, 70)), 0.5), bevel=0)
B.box("jug", (0.2, 0.55, 1.35), (0.35, 0.35, 0.5), B.mat("jugm", B.srgb((255, 235, 90)), 0.15), bevel=0.06)
for k in range(3): B.box(f"cup{k}", (0.75 + k * 0.25, 0.4, 1.2), (0.14, 0.14, 0.2), trim, bevel=0.02)
# black car
paint = B.mat("paint", B.srgb((18, 18, 22)), 0.15); tire = B.mat("tire", B.srgb((25, 25, 28)), 0.7); win = B.mat("cwin", B.srgb((60, 80, 100)), 0.05)
bpy.ops.object.empty_add(location=(14, -3.2, 0)); car = bpy.context.object
for o in (B.box("carb", (0, 0, 0.75), (4.6, 1.9, 0.9), paint, bevel=0.12), B.box("cart", (0.2, 0, 1.55), (2.6, 1.7, 0.8), paint, bevel=0.12),
          B.box("carw", (0.2, -0.87, 1.55), (2.3, 0.05, 0.6), win, bevel=0.02)):
    o.parent = car
for x in (-1.5, 1.5):
    for y in (-0.95, 0.95): B.box(f"tire{x}{y}", (x, y, 0.38), (0.8, 0.3, 0.8), tire, bevel=0.15).parent = car
cup = B.box("hcup", (0, 0, 0), (0.14, 0.14, 0.2), yel, bevel=0.02)

# ---- cast (original designs) ----
LEO = dict(skin=(245, 205, 160), hair=(70, 50, 35), shirt=(60, 120, 220), pants=(50, 50, 60), shoe=(240, 240, 240), cap=(240, 80, 60))
JAKE = dict(skin=(230, 185, 140), hair=(230, 190, 80), shirt=(220, 60, 60), pants=(40, 40, 50), shoe=(30, 30, 30), hood=(220, 60, 60))
GRANT = dict(skin=(200, 150, 115), hair=(60, 60, 65), shirt=(30, 30, 36), pants=(30, 30, 36), shoe=(15, 15, 15), tie=(200, 160, 40))
leo = B.Char("leo", LEO, (0.6, 1.3, 0), 0.0)
jake = B.Char("jake", JAKE, (-2.4, -0.6, 0), math.radians(25))
grant = B.Char("grant", GRANT, (3.0, -1.0, 0), math.radians(-35))
cup.parent = grant.parts["armR"]; cup.location = (0, -0.3, -1.05)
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
    leo.set_face("normal"); leo.pose(t=t); jake.set_face("smug"); jake.pose(t=t); grant.set_face("normal"); grant.pose(t=t)
    show(jake.root, i in (0, 1, 7, 8)); show(grant.root, i >= 5 or (i == 4 and u > 0.6)); show(car, i >= 4)
    car.location = (lerp(14, 4.2, min(1, u * 1.6)) if i == 4 else 4.2, -3.2, 0)
    show(cup, i >= 6)
    if i == 0:
        shot((-0.6, -9.0, 2.6), (-0.4, 0.6, 1.8), (-0.6, -7.6, 2.4), (-0.4, 0.6, 1.8), u); leo.set_face("sad")
        jake.set_face("smug"); jake.pose(t=t, armL=-2.6 + math.sin(t * 9) * 0.3, armR=-0.3)
    elif i == 1:
        shot((-2.0, -4.0, 2.6), (-2.4, -0.6, 2.4)); jake.set_face("smug", tk("jake")); jake.pose(t=t, armL=-1.6, armR=-0.3)
    elif i == 2:
        shot((0.6, -6.5, 3.4), (0.6, 0.8, 1.6), (0.6, -5.2, 3.0), (0.6, 0.8, 1.7), u); leo.set_face("sad"); leo.pose(t=t, head=-0.2)
    elif i == 3:
        shot((0.6, -2.0, 2.7), (0.6, 1.3, 2.4)); leo.set_face("sad", tk("me")); leo.pose(t=t, armL=-0.4, armR=-0.4)
    elif i == 4:
        shot((-1.0, -7.5, 2.2), (4.0, -2.4, 1.4)); leo.set_face("shock")
        if u > 0.6: grant.pose(walk=1.0, t=t)
    elif i in (5, 6):
        shot((2.0, -4.2, 2.7), (3.0, -1.0, 2.5)); grant.set_face("normal" if i == 5 else "smug", tk("grant"))
        grant.pose(t=t, armL=-0.3, armR=-1.7 if i == 6 else -0.9)
    elif i == 7:
        shot((-2.0, -3.8, 2.7), (-2.4, -0.6, 2.55)); jake.set_face("shock", tk("jake")); jake.pose(t=t, armL=-2.8, armR=-2.8)
    else:
        shot((0.2, -10.5, 2.6), (0.3, 0.0, 1.8)); leo.set_face("smug", tk("me")); leo.pose(t=t, armL=0.4, armR=-0.4)
        jake.set_face("shock"); grant.set_face("smug"); grant.pose(t=t, armR=-1.2)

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
