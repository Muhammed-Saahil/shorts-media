"""StoryZone ep21 (3D): The Lemonade Deal.
Usage: python3 scene3d.py still <frame> | python3 scene3d.py render <part> <parts>"""
import sys, os, json, math
sys.path.insert(0, "/home/claude/b3d")
import bpy
import blocky3d as B

D0 = "/home/claude/ep21"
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
# start line
chalk = B.mat("chalk", B.srgb((240, 60, 60)), 0.6)
B.box("line", (0, -0.5, 0.005), (4.0, 0.12, 0.02), chalk, bevel=0)
cone = B.mat("cone", B.srgb((255, 140, 30)), 0.5)
for x in (-2.2, 2.2): B.box(f"cone{x}", (x, -0.5, 0.3), (0.35, 0.35, 0.6), cone, bevel=0.05)

# ---- cast (original designs) ----
LEO = dict(skin=(245, 205, 160), hair=(70, 50, 35), shirt=(60, 120, 220), pants=(50, 50, 60), shoe=(240, 240, 240), cap=(240, 80, 60))
KAI = dict(skin=(230, 185, 140), hair=(30, 30, 35), shirt=(40, 170, 120), pants=(40, 40, 50), shoe=(250, 250, 250), hood=(40, 170, 120))
GJ = dict(skin=(235, 195, 160), hair=(215, 215, 220), shirt=(120, 85, 60), pants=(70, 70, 80), shoe=(40, 35, 30))
GR = dict(skin=(235, 195, 160), hair=(215, 215, 220), shirt=(220, 40, 50), pants=(30, 40, 110), shoe=(250, 250, 250))
leo = B.Char("leo", LEO, (2.7, 0.5, 0), math.radians(-15))
kai = B.Char("kai", KAI, (0.8, 0.0, 0), math.radians(-10))
gj = B.Char("gj", GJ, (-0.8, 0.0, 0), math.radians(10))
gr = B.Char("gr", GR, (-0.8, 0.0, 0), math.radians(10))
gold = B.mat("gold", B.srgb((255, 200, 40)), 0.2, emit=0.3)
medal = B.box("medal", (0, 0, 0), (0.42, 0.08, 0.42), gold, bevel=0.06); medal.parent = gr.root; medal.location = (0, -0.33, 1.72)
KC = [(240, 200, 60), (90, 200, 220), (230, 90, 90), (180, 120, 230)]
kids = [B.Char(f"kid{k}", dict(skin=sk, hair=(50 + k * 20, 40, 30), shirt=c, pants=(60, 60, 80), shoe=(240, 240, 240)), (-2.4 + k * 1.5, 2.4, 0), math.radians(-6 + k * 4))
        for k, (c, sk) in enumerate(zip(KC, [(245, 205, 160), (200, 150, 110), (160, 110, 80), (245, 210, 170)]))]
for k in kids: k.root.scale = (0.8, 0.8, 0.8)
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
    off = i >= 5 or (i == 4 and u > 0.45)
    show(gj.root, not off); show(gr.root, off)
    g = gr if off else gj
    for c in (leo, kai, gj, gr): c.set_face("normal"); c.pose(t=t)
    for k, kd in enumerate(kids): kd.set_face("smug" if i < 4 else "shock"); kd.pose(t=t, armL=-2.6 if i >= 4 else -0.3, armR=-0.3)
    kai.set_face("smug"); g.set_face("smug")
    kai.root.location = (0.8, 0.0, 0); g.root.location = (-0.8, 0.0, 0); g.root.rotation_euler.z = math.radians(10); kai.root.rotation_euler.z = math.radians(-10)
    if i == 0:
        shot((0.6, -8.5, 2.6), (0.6, 0.5, 1.7), (0.6, -7.2, 2.5), (0.6, 0.5, 1.7), u); g.pose(t=t, armL=-1.5)
    elif i == 1:
        shot((0.9, -3.8, 2.8), (0.8, 0.0, 2.6)); kai.set_face("smug", tk("kai")); kai.pose(t=t, armL=-1.6, armR=-0.3)
    elif i == 2:
        shot((-0.9, -3.8, 2.8), (-0.8, 0.0, 2.6)); g.set_face("smug", tk("gramps")); g.pose(t=t, armL=-0.3, armR=-1.2)
    elif i == 3:
        if lt < 1.9: shot((0.0, -7.0, 2.4), (0.0, 2.4, 1.5))
        else: shot((2.6, -3.8, 2.7), (2.7, 0.5, 2.4)); leo.set_face("sad"); leo.pose(t=t, head=-0.2)
    elif i == 4:
        shot((-0.8, -5.0, 2.6), (-0.8, 0.0, 2.2), (-0.8, -2.8, 2.4), (-0.8, 0.0, 2.1), u)
        g.set_face("smug"); g.pose(t=t, armL=-2.8 if u < 0.45 else -0.3, armR=-2.8 if u < 0.45 else -0.3)
    elif i == 5:
        shot((0.9, -3.6, 2.8), (0.8, 0.0, 2.65)); kai.set_face("shock", tk("kai")); kai.pose(t=t, armL=-2.8, armR=-2.8)
    elif i == 6:
        shot((-0.9, -3.6, 2.6), (-0.8, 0.0, 2.3)); g.set_face("smug", tk("gramps")); g.pose(t=t, armL=-0.3, armR=-2.6)
    elif i == 7:
        rl = lt; gx = -0.8 + rl * 3.2; kx = 0.8 + rl * 1.2
        g.root.location = (gx, -0.6, 0); kai.root.location = (kx, 0.7, 0)
        g.root.rotation_euler.z = math.radians(-90); kai.root.rotation_euler.z = math.radians(-90)
        g.pose(walk=1.0, t=t * 2.0); kai.pose(walk=1.0, t=t * 1.2); g.set_face("smug"); kai.set_face("shock")
        cx = (gx + kx) / 2; shot((cx, -7.0, 2.2), (cx, 0.0, 1.6))
        show(leo.root, False)
    else:
        show(leo.root, True); shot((2.6, -3.6, 2.7), (2.7, 0.5, 2.45)); leo.set_face("smug", tk("me")); leo.pose(t=t, armL=-0.3, armR=-1.6)
        g.root.location = (9.0, 0, 0); kai.root.location = (5.0, 0, 0)
    if i != 7: show(leo.root, True)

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
