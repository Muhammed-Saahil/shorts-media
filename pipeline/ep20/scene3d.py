"""StoryZone ep20 (3D): The Lemonade Deal.
Usage: python3 scene3d.py still <frame> | python3 scene3d.py render <part> <parts>"""
import sys, os, json, math
sys.path.insert(0, "/home/claude/b3d")
import bpy
import blocky3d as B

D0 = "/home/claude/ep20"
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
# snow fort
fortm = B.mat("fortm", B.srgb((245, 248, 255)), 0.7)
B.box("fortw", (2.2, -0.9, 0.65), (3.4, 0.7, 1.3), fortm, bevel=0.08)
for x in (0.8, 1.8, 2.8, 3.6): B.box(f"crn{x}", (x, -0.9, 1.45), (0.5, 0.7, 0.35), fortm, bevel=0.06)
for k in range(5):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(1.0 + k * 0.3, -1.4, 0.16)); bpy.context.object.data.materials.append(fortm)
sb = []
for k in range(3):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(0, 0, 0)); o = bpy.context.object; o.data.materials.append(fortm); o.hide_render = True; sb.append(o)

# ---- cast (original designs) ----
LEO = dict(skin=(245, 205, 160), hair=(70, 50, 35), shirt=(60, 120, 220), pants=(50, 50, 60), shoe=(240, 240, 240), cap=(240, 80, 60))
MAX = dict(skin=(230, 185, 140), hair=(40, 30, 25), shirt=(90, 60, 160), pants=(40, 40, 50), shoe=(30, 30, 30), hood=(90, 60, 160))
MIA = dict(skin=(245, 205, 160), hair=(70, 50, 35), shirt=(250, 120, 180), pants=(80, 70, 140), shoe=(250, 250, 250), long=True)
leo = B.Char("leo", LEO, (2.4, 0.2, 0), math.radians(-15))
mx = B.Char("max", MAX, (-2.6, -0.4, 0), math.radians(25)); mx.root.scale = (1.15, 1.15, 1.15)
pals = [B.Char(f"pal{k}", dict(skin=(225, 180, 140), hair=(60, 45, 35), shirt=c, pants=(45, 45, 55), shoe=(30, 30, 30)), (-4.0 + k * 0.7, 0.9, 0), math.radians(20))
        for k, c in enumerate([(70, 160, 90), (200, 120, 40), (60, 60, 70)])]
mia = B.Char("mia", MIA, (1.4, -0.3, 0), math.radians(-5)); mia.root.scale = (0.75, 0.75, 0.75)
KC = [(240, 200, 60), (90, 200, 220), (230, 90, 90), (120, 200, 110), (180, 120, 230), (250, 150, 80)]
kids = [B.Char(f"kid{k}", dict(skin=sk, hair=(50 + k * 20, 40, 30), shirt=c, pants=(60, 60, 80), shoe=(240, 240, 240)), (0.9 + k * 0.55, -0.3 + (k % 2) * 0.3, 0), math.radians(-10 + k * 4))
        for k, (c, sk) in enumerate(zip(KC, [(245, 205, 160), (200, 150, 110), (235, 190, 150), (160, 110, 80), (245, 210, 170), (210, 165, 125)]))]
for k in kids: k.root.scale = (0.7, 0.7, 0.7)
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
    leo.set_face("normal"); leo.pose(t=t); mx.set_face("smug"); mx.pose(t=t); mia.set_face("smug"); mia.pose(t=t)
    for p in pals: p.set_face("smug"); p.pose(t=t)
    up = 0.0 if i < 6 else min(1.0, (t - LINES[6]["start"]) / 0.6) if i == 6 else 1.0
    for k, kd in enumerate(kids):
        show(kd.root, i >= 6); kd.root.location.z = -1.2 + 1.2 * up + (0.25 * abs(math.sin(t * 6 + k)) if i >= 6 else 0)
        kd.root.location.y = 0.5 - 1.2 * up * (k % 2); kd.set_face("smug" if i != 6 else "shock"); kd.pose(t=t, armL=-2.6 if i >= 7 else -1.0, armR=-1.0)
    show(mia.root, i >= 5); mia.root.location = (1.4, -0.3 if i >= 5 else 0.6, 0.55)
    show(leo.root, i >= 1); show(mx.root, True)
    for k, o in enumerate(sb):
        o.hide_render = i != 8
        if i == 8: q = ((t * 1.2 + k * 0.33) % 1.0); o.location = (lerp(1.5, -2.6, q), lerp(-0.6, -0.4, q), 1.6 + math.sin(q * math.pi) * 1.4)
    if i == 0:
        shot((-0.3, -15.0, 3.2), (-0.3, 0.0, 1.5), (-0.3, -13.0, 3.0), (-0.3, 0.0, 1.5), u); mx.pose(t=t, armL=-1.6, armR=-0.3)
        show(leo.root, True); leo.set_face("shock")
    elif i == 1:
        shot((-2.2, -4.2, 2.9), (-2.6, -0.4, 2.7)); mx.set_face("smug", tk("max")); mx.pose(t=t, armL=-1.6, armR=-0.3)
    elif i == 2:
        if lt < 1.9: shot((-3.0, -6.0, 2.6), (-3.2, 0.3, 1.9))
        else: shot((2.3, -4.6, 2.6), (2.4, 0.2, 2.3)); leo.set_face("sad"); leo.pose(t=t, head=-0.2)
    elif i == 3:
        shot((3.6, -6.0, 3.4), (2.2, -0.6, 1.0), (3.0, -5.0, 3.0), (2.2, -0.6, 1.2), u); leo.set_face("smug"); leo.pose(t=t, armL=-1.2, armR=-1.2)
    elif i == 4:
        shot((-2.2, -4.2, 2.9), (-2.6, -0.4, 2.7)); mx.set_face("smug", tk("max")); mx.pose(t=t, armL=-2.6, armR=-0.3)
    elif i == 5:
        shot((1.6, -4.0, 2.3), (1.4, -0.3, 2.1)); mia.set_face("smug", tk("mia")); mia.pose(t=t, armL=-2.6, armR=-0.3)
    elif i == 6:
        shot((2.2, -8.0, 2.4), (2.2, -0.4, 1.4)); leo.set_face("smug")
    elif i == 7:
        shot((-2.2, -4.0, 2.9), (-2.6, -0.4, 2.75)); mx.set_face("shock", tk("max")); mx.pose(t=t, armL=-2.8, armR=-2.8)
        for p in pals: p.set_face("shock")
    else:
        shot((-0.3, -14.0, 3.0), (-0.3, 0.0, 1.5)); leo.set_face("smug", tk("me")); leo.pose(t=t, armL=-2.4, armR=-0.4)
        mx.set_face("shock"); mx.pose(t=t, armL=-2.6, armR=-2.6)
        for p in pals: p.set_face("shock")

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
