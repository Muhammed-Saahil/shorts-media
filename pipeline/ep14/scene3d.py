"""StoryZone ep14 (3D): My Best Friend Stole My Project.
Usage: python3 scene3d.py still <frame> | python3 scene3d.py render <part> <parts>"""
import sys, os, json, math
sys.path.insert(0, "/home/claude/b3d")
import bpy
import blocky3d as B
from PIL import Image, ImageDraw

FPS = 12
TL = json.load(open("/home/claude/ep14/timeline.json")); LINES = TL["lines"]; TOTAL = TL["total"] + 0.9
NF = int(TOTAL * FPS) + 1
OUT = "/home/claude/ep14/frames2"; os.makedirs(OUT, exist_ok=True)

sc = B.reset(540, 960, 6); sc.render.threads_mode = "FIXED"; sc.render.threads = 1
B.world_sky(); B.school()

# ---- science fair props ----
wood = B.mat("wood", B.srgb((170, 120, 75)), 0.7); cloth = B.mat("cloth", B.srgb((40, 90, 200)), 0.9)
B.box("table", (0.7, 0.9, 0.85), (2.0, 1.1, 0.1), wood); B.box("tcloth", (0.7, 0.35, 0.55), (2.0, 0.04, 0.6), cloth, bevel=0.01)
for x in (-0.2, 1.6):
    for y in (0.45, 1.35): B.box(f"leg{x}{y}", (x, y, 0.4), (0.1, 0.1, 0.8), wood, bevel=0.01)
board = B.mat("board", B.srgb((250, 250, 245)), 0.6); red = B.mat("red", B.srgb((220, 50, 60)), 0.5)
B.box("banner", (0, 4.2, 3.3), (5.0, 0.1, 1.0), red, bevel=0.03)
for x in (-2.3, 2.3): B.box(f"pole{x}", (x, 4.2, 1.6), (0.12, 0.12, 3.2), B.mat(f"pl{x}", B.srgb((90, 90, 95)), 0.4), bevel=0.02)
bpy.ops.object.text_add(location=(0, 4.13, 3.3), rotation=(math.pi / 2, 0, 0)); tx = bpy.context.object
tx.data.body = "SCIENCE FAIR"; tx.data.align_x = "CENTER"; tx.data.align_y = "CENTER"; tx.data.size = 0.62; tx.data.extrude = 0.02
tx.data.materials.append(B.mat("bt", (1, 1, 1), 0.4))
# ribbon / trophy
gold = B.mat("gold", B.srgb((240, 190, 50)), 0.25)
B.box("trophyb", (1.35, 0.8, 0.98), (0.3, 0.3, 0.16), wood, bevel=0.02); B.box("trophy", (1.35, 0.8, 1.25), (0.26, 0.26, 0.4), gold, bevel=0.06)

# ---- robot ----
metal = B.mat("metal", B.srgb((190, 200, 215)), 0.3); dark = B.mat("dark", B.srgb((40, 45, 55)), 0.4)
rob = bpy.data.objects.new("robot", None); bpy.context.collection.objects.link(rob); rob.location = (0.45, 0.85, 0.9)
B.box("rbody", (0, 0, 0.35), (0.6, 0.45, 0.6), metal, rob, 0.05)
B.box("rhead", (0, 0, 0.92), (0.66, 0.5, 0.5), metal, rob, 0.06)
B.box("rant", (0, 0, 1.3), (0.04, 0.04, 0.3), dark, rob, 0.0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(0, 0, 1.47)); bulb = bpy.context.object; bulb.parent = rob
bulbm = B.mat("bulb", B.srgb((255, 60, 60)), 0.3, emit=0.0); bulb.data.materials.append(bulbm)
for s in (-1, 1): B.box(f"rarm{s}", (s * 0.4, 0, 0.4), (0.14, 0.14, 0.5), dark, rob, 0.03)
TEXD = "/home/claude/ep14/tex"; os.makedirs(TEXD, exist_ok=True)
def screen_png(state, talk=0):
    p = f"{TEXD}/scr_{state}_{talk}.png"
    if os.path.exists(p): return p
    im = Image.new("RGBA", (256, 160), (10, 15, 25, 255)); d = ImageDraw.Draw(im)
    if state != "off":
        for x in (80, 176): d.rounded_rectangle([x - 22, 40, x + 22, 90], 8, fill=(80, 230, 255))
        if talk: d.rounded_rectangle([98, 110, 158, 110 + 12 + talk * 10], 6, fill=(80, 230, 255))
        else: d.rounded_rectangle([98, 115, 158, 125], 5, fill=(80, 230, 255))
    im.save(p); return p
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -0.256, 0.92), rotation=(math.pi / 2, 0, 0)); scr = bpy.context.object; scr.parent = rob
scr.scale = (0.5, 0.32, 1)
SCR = {}
def set_screen(state, talk=0):
    k = (state, talk)
    if k not in SCR:
        m = B.mat(f"scr{state}{talk}", (1, 1, 1), 0.2, tex=screen_png(state, talk))
        nt = m.node_tree; p = nt.nodes["Principled BSDF"]; t = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
        nt.links.new(t.outputs["Color"], p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = 1.5 if state != "off" else 0.0
        SCR[k] = m
    scr.data.materials.clear(); scr.data.materials.append(SCR[k])

# ---- cast (original designs) ----
LEO = dict(skin=(245, 205, 160), hair=(70, 50, 35), shirt=(150, 150, 140), pants=(90, 80, 70), shoe=(120, 90, 60))
MAX = dict(skin=(235, 190, 150), hair=(30, 25, 25), shirt=(60, 170, 90), pants=(40, 50, 80), shoe=(250, 250, 250), hood=True, cap=(250, 250, 250))
REED = dict(skin=(200, 150, 115), hair=(60, 35, 25), shirt=(130, 70, 180), pants=(50, 40, 70), shoe=(30, 30, 30), long=True)
K1 = dict(skin=(250, 215, 180), hair=(230, 120, 40), shirt=(250, 160, 60), pants=(60, 60, 80), shoe=(240, 240, 240))
K2 = dict(skin=(150, 100, 70), hair=(20, 20, 20), shirt=(240, 120, 180), pants=(70, 70, 90), shoe=(250, 250, 250), long=True)
K3 = dict(skin=(240, 200, 160), hair=(250, 220, 90), shirt=(70, 140, 230), pants=(50, 50, 60), shoe=(30, 30, 30))
leo = B.Char("leo", LEO, (2.6, -0.4, 0), math.radians(-30))
mx = B.Char("max", MAX, (-0.7, 0.5, 0), math.radians(15))
reed = B.Char("reed", REED, (-2.7, 0.2, 0), math.radians(35))
crowd = [B.Char("k1", K1, (-1.6, 2.6, 0), math.radians(10)), B.Char("k2", K2, (0.2, 2.9, 0), 0.0), B.Char("k3", K3, (1.9, 2.6, 0), math.radians(-10))]
cam, look = B.camera((0, -9, 3), (0, 1, 2), 30)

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

def state(f):
    t = f / FPS; i = line_at(t); lt = t - LINES[i]["start"]; D = LINES[i]["dur"] + 0.3; u = max(0, min(1, lt / D))
    e = env(i, t); talk = lambda who: e if LINES[i].get("who", None) == who else 0
    who = EP["lines"][i][0]
    tk = lambda w: e if who == w else 0.0
    # defaults
    leo.set_face("sad", 0); leo.pose(t=t); mx.set_face("smug", 0); mx.pose(t=t, armL=-0.3, armR=0.3)
    reed.set_face("happy" if False else "normal", 0); reed.pose(t=t)
    for k, c in enumerate(crowd): c.set_face("normal", 0); c.pose(t=t + k)
    set_screen("off"); bulbm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0
    leo.root.location = (2.6, -0.4, 0)
    if i == 0:
        shot((0.2, -7.4, 2.3), (0.3, 1, 1.9), (0.2, -6.2, 2.1), (0.3, 1, 1.9), u)
        mx.pose(t=t, armL=-2.9, armR=-2.9); mx.set_face("smug")
        for k, c in enumerate(crowd): c.pose(t=t, armL=-2.0 + math.sin(t * 12 + k) * 0.4, armR=-2.0 - math.sin(t * 12 + k) * 0.4); c.set_face("normal")
        leo.set_face("sad")
    elif i == 1:
        shot((-0.6, -4.6, 2.7), (-0.2, 0.6, 2.2)); mx.set_face("normal", tk("max")); mx.pose(t=t, armL=-1.4, armR=0.3 + math.sin(t * 5) * 0.1)
    elif i == 2:
        shot((2.2, -3.4, 2.6), (2.4, -0.3, 2.5)); leo.set_face("angry", tk("me")); leo.pose(t=t, armL=-1.6, armR=0.1)
    elif i == 3:
        shot((-0.9, -2.9, 2.8), (-0.75, 0.4, 2.75)); mx.set_face("smug", tk("max")); mx.pose(t=t, armL=0.4, armR=-0.4)
    elif i == 4:
        shot((0, -6.8, 2.2), (0, 1.2, 1.9), (0.6, -6.2, 2.2), (0.8, 1, 1.9), u)
        for k, c in enumerate(crowd): c.set_face("smug"); c.pose(t=t, armL=-0.5 - abs(math.sin(t * 8 + k)) * 0.6, armR=-0.5 - abs(math.sin(t * 8 + k + 1)) * 0.6)
        reed.set_face("smug"); reed.pose(t=t, armL=-1.0 - abs(math.sin(t * 9)) * 0.4, armR=-1.0 - abs(math.sin(t * 9)) * 0.4)
        leo.set_face("sad")
    elif i == 5:
        shot((-2.2, -3.6, 2.7), (-2.6, 0.2, 2.4)); reed.set_face("normal", tk("teacher")); reed.pose(t=t, armL=-1.2, armR=0.2)
    elif i == 6:
        shot((0.5, -2.6, 2.3), (0.45, 0.85, 1.9), (0.5, -2.0, 2.15), (0.45, 0.85, 1.85), u)
        mx.set_face("normal"); leo.set_face("smug")
    elif i == 7:
        shot((0.5, -1.9, 2.1), (0.45, 0.85, 1.85)); set_screen("on", int(min(3, tk("robot") * 4)))
        bulbm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6.0 * (0.5 + 0.5 * math.sin(t * 12))
    elif i == 8:
        set_screen("on"); shot((-0.9, -2.7, 2.8), (-0.75, 0.4, 2.75)); mx.set_face("shock", tk("max")); mx.pose(t=t, armL=-2.6, armR=-2.6)
    else:
        set_screen("on"); shot((-1.6, -5.2, 2.2), (-1.4, 0.4, 1.9))
        reed.set_face("angry", tk("teacher")); reed.pose(t=t, armL=-1.5, armR=0.2); mx.set_face("sad"); mx.pose(t=t, armL=0.1, armR=-0.1)
        leo.set_face("smug"); leo.pose(t=t, armL=0.5, armR=-0.5)
        for c in crowd: c.set_face("shock")

EP = json.load(open("/home/claude/ep14/ep.json"))

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for f in map(int, sys.argv[2:]):
            state(f); sc.render.filepath = f"/home/claude/ep14/still_{f}.jpg"; bpy.ops.render.render(write_still=True)
    else:
        part, parts = int(sys.argv[2]), int(sys.argv[3])
        for f in range(part, NF, parts):
            p = f"{OUT}/f{f:04d}.jpg"
            if os.path.exists(p): continue
            state(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
