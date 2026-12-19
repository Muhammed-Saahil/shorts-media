"""StoryZone episode 13: The Poorest Kid in School (block-character drama)."""
import sys, json, math, os, subprocess, importlib.util
import numpy as np
from PIL import Image, ImageDraw
spec = importlib.util.spec_from_file_location("m3", "/home/claude/ep3/movie.py"); m3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m3)

W, H, FPS = 1080, 1920, 30
F, FB = m3.F, m3.FB
TL = json.load(open("timeline.json")); EP = json.load(open("ep.json"))
LINES = TL["lines"]; TOTAL = TL["total"] + 0.8
OL = (25, 22, 30)
lerp, ease, paste = m3.lerp, m3.ease, m3.paste

def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)

# ---------- blocky characters ----------
LEO = dict(skin=(245, 205, 160), hair=(70, 50, 35), shirt=(150, 150, 140), pants=(90, 80, 70), shoe=(120, 90, 60), patch=True)
LEO_RICH = dict(skin=(245, 205, 160), hair=(70, 50, 35), shirt=(30, 30, 40), pants=(30, 30, 40), shoe=(20, 20, 20), tie=(200, 40, 50))
JAKE = dict(skin=(250, 210, 170), hair=(240, 200, 60), shirt=(230, 50, 60), pants=(40, 60, 140), shoe=(250, 250, 250), cap=(30, 30, 30))
MIA = dict(skin=(200, 150, 110), hair=(110, 50, 140), shirt=(250, 120, 190), pants=(60, 60, 80), shoe=(250, 250, 250), long=True)
BUTLER = dict(skin=(235, 195, 160), hair=(200, 200, 205), shirt=(20, 20, 25), pants=(20, 20, 25), shoe=(10, 10, 10), tie=(240, 240, 240), stache=True)
KID2 = dict(skin=(230, 180, 140), hair=(30, 30, 30), shirt=(60, 170, 90), pants=(50, 50, 60), shoe=(200, 200, 200))
KID3 = dict(skin=(250, 215, 180), hair=(180, 80, 40), shirt=(70, 140, 230), pants=(70, 60, 50), shoe=(240, 240, 240))

def limb(d, x, y, w, h, ang, col):
    """rectangle hanging from (x,y) rotated by ang radians"""
    c, s = math.cos(ang), math.sin(ang)
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
    d.polygon([(x + px * c - py * s, y + px * s + py * c) for px, py in pts], fill=col, outline=OL)

def blocky(o, t, s=1.0, walk=0.0, talk=0.0, mood="normal", arm=None, face=1, bounce=True):
    """o: outfit; walk: speed (0 idle); arm: (left, right) angles; face: 1 right / -1 left."""
    Wc, Hc = int(300 * s), int(560 * s)
    im = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = s; cx = Wc / 2
    ph = t * 9 * walk
    sw = math.sin(ph) * 0.6 * min(1, walk)
    by = 0 if not bounce else abs(math.sin(ph)) * -8 * u * min(1, walk)
    hip = 360 * u + by; sh = 200 * u + by
    # legs
    for k, a in ((-1, sw), (1, -sw)):
        limb(d, cx + k * 22 * u, hip, 42 * u, 150 * u, a, o["pants"])
    for k, a in ((-1, sw), (1, -sw)):
        fx = cx + k * 22 * u - math.sin(a) * 150 * u; fy = hip + math.cos(a) * 150 * u
        d.rectangle([fx - 24 * u, fy - 14 * u, fx + 24 * u, fy + 6 * u], fill=o["shoe"], outline=OL)
    # back arm
    la, ra = arm if arm else (-sw * 0.9, sw * 0.9)
    limb(d, cx + 62 * u, sh + 10 * u, 38 * u, 150 * u, ra, shade(o["shirt"], 0.8))
    # torso
    d.rectangle([cx - 62 * u, sh, cx + 62 * u, hip + 6 * u], fill=o["shirt"], outline=OL, width=max(2, int(4 * u)))
    d.rectangle([cx + 40 * u, sh, cx + 62 * u, hip + 6 * u], fill=shade(o["shirt"], 0.8))
    if o.get("patch"):
        d.rectangle([cx - 40 * u, sh + 60 * u, cx - 10 * u, sh + 90 * u], fill=(170, 130, 90), outline=OL)
        d.rectangle([cx + 10 * u, hip - 40 * u, cx + 35 * u, hip - 15 * u], fill=(120, 110, 100), outline=OL)
    if o.get("tie"):
        d.polygon([(cx - 12 * u, sh), (cx + 12 * u, sh), (cx + 8 * u, sh + 110 * u), (cx, sh + 125 * u), (cx - 8 * u, sh + 110 * u)], fill=o["tie"], outline=OL)
        d.polygon([(cx - 40 * u, sh), (cx - 12 * u, sh), (cx - 12 * u, sh + 70 * u)], fill=(245, 245, 245))
        d.polygon([(cx + 40 * u, sh), (cx + 12 * u, sh), (cx + 12 * u, sh + 70 * u)], fill=(245, 245, 245))
    # front arm
    limb(d, cx - 62 * u, sh + 10 * u, 38 * u, 150 * u, la, o["shirt"])
    hx = cx - 62 * u - math.sin(la) * 150 * u; hy = sh + 10 * u + math.cos(la) * 150 * u
    d.rectangle([hx - 18 * u, hy - 10 * u, hx + 18 * u, hy + 22 * u], fill=o["skin"], outline=OL)
    # head (cube with side face)
    hs = 150 * u; top = sh - hs - 6 * u
    d.polygon([(cx + hs / 2, top), (cx + hs / 2 + 22 * u, top - 16 * u), (cx + hs / 2 + 22 * u, top + hs - 16 * u), (cx + hs / 2, top + hs)], fill=shade(o["skin"], 0.75), outline=OL)
    d.polygon([(cx - hs / 2, top), (cx - hs / 2 + 22 * u, top - 16 * u), (cx + hs / 2 + 22 * u, top - 16 * u), (cx + hs / 2, top)], fill=shade(o["hair"], 1.1), outline=OL)
    d.rectangle([cx - hs / 2, top, cx + hs / 2, top + hs], fill=o["skin"], outline=OL, width=max(2, int(5 * u)))
    d.rectangle([cx - hs / 2, top, cx + hs / 2, top + 34 * u], fill=o["hair"])
    if o.get("long"):
        d.rectangle([cx - hs / 2 - 8 * u, top, cx - hs / 2 + 18 * u, top + hs + 40 * u], fill=o["hair"], outline=OL)
        d.rectangle([cx + hs / 2 - 18 * u, top, cx + hs / 2 + 8 * u, top + hs + 40 * u], fill=o["hair"], outline=OL)
    if o.get("cap"):
        d.rectangle([cx - hs / 2 - 4 * u, top - 20 * u, cx + hs / 2 + 4 * u, top + 26 * u], fill=o["cap"], outline=OL)
        d.rectangle([cx + 10 * u, top + 14 * u, cx + (hs / 2 + 50 * u), top + 30 * u], fill=o["cap"], outline=OL)
    # face (pixel style)
    ex = 34 * u; ey = top + 62 * u; es = 18 * u
    blink = (t * 0.7 % 1) < 0.05
    for k in (-1, 1):
        x0 = cx + k * ex + 6 * u
        if mood == "shock": d.rectangle([x0 - es * 0.8, ey - es * 0.8, x0 + es * 0.8, ey + es * 0.8], fill=(255, 255, 255), outline=OL, width=3); d.rectangle([x0 - 5 * u, ey - 5 * u, x0 + 5 * u, ey + 5 * u], fill=OL)
        elif blink: d.rectangle([x0 - es / 2, ey - 2 * u, x0 + es / 2, ey + 3 * u], fill=OL)
        else: d.rectangle([x0 - es / 2, ey - es / 2, x0 + es / 2, ey + es / 2], fill=OL)
        if mood == "angry": d.line([(x0 - 16 * u * k, ey - 26 * u), (x0 + 14 * u * k, ey - 16 * u)], fill=OL, width=int(6 * u))
        if mood == "sad": d.line([(x0 - 14 * u * k, ey - 18 * u), (x0 + 14 * u * k, ey - 28 * u)], fill=OL, width=int(5 * u))
    if mood == "sad":
        tp = (t * 0.9) % 1.0; d.rectangle([cx - ex - 6 * u, ey + 20 * u + tp * 40 * u, cx - ex + 4 * u, ey + 34 * u + tp * 40 * u], fill=(110, 180, 255))
    my = top + 110 * u; mw = 34 * u; op = talk * 20 * u
    if mood == "smug": d.polygon([(cx - mw, my), (cx + mw, my - 10 * u), (cx + mw, my - 2 * u), (cx - mw, my + 6 * u)], fill=OL)
    elif mood == "shock": d.rectangle([cx - 14 * u, my - 12 * u, cx + 14 * u, my + 20 * u], fill=OL)
    elif mood == "sad": d.rectangle([cx - mw * 0.7, my + 4 * u, cx + mw * 0.7, my + 10 * u], fill=OL); d.rectangle([cx - mw * 0.7, my + 4 * u, cx - mw * 0.5, my + 14 * u], fill=OL)
    elif op > 3: d.rectangle([cx - mw * 0.6, my - 4 * u, cx + mw * 0.6, my + op], fill=(120, 30, 40), outline=OL)
    else: d.rectangle([cx - mw * 0.7, my - 2 * u, cx + mw * 0.7, my + 6 * u], fill=OL)
    if o.get("stache"): d.rectangle([cx - 30 * u, my - 20 * u, cx + 30 * u, my - 8 * u], fill=o["hair"], outline=OL)
    if face < 0: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im

def put(im, o, t, x, y, **k):
    sp = blocky(o, t, **k); im.alpha_composite(sp, (int(x - sp.width / 2), int(y - sp.height)))

# ---------- voxel worlds ----------
def checker(d, x0, y0, x1, y1, a, b, cell=60):
    for yy in range(int(y0), int(y1), cell):
        for xx in range(int(x0), int(x1), cell):
            d.rectangle([xx, yy, xx + cell, yy + cell], fill=a if ((xx // cell + yy // cell) % 2) else b)

CACHE = {}
def hallway():
    if "hall" in CACHE: return CACHE["hall"].copy()
    im = Image.new("RGBA", (W, H), (230, 225, 210, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 300], fill=(200, 195, 185))
    for k in range(6): d.rectangle([k * 190 + 20, 60, k * 190 + 140, 120], fill=(250, 250, 240), outline=(170, 170, 160), width=4)
    for k in range(9):
        x = k * 120; d.rectangle([x + 4, 420, x + 116, 1150], fill=(60, 120, 200) if k % 3 else (70, 135, 215), outline=(30, 60, 110), width=5)
        for v in range(4): d.rectangle([x + 30, 470 + v * 22, x + 90, 480 + v * 22], fill=(40, 90, 160))
        d.rectangle([x + 90, 780, x + 104, 830], fill=(200, 200, 210))
    checker(d, 0, 1150, W, H, (205, 200, 190), (180, 175, 165), 90)
    CACHE["hall"] = im; return im.copy()

def cafeteria():
    if "caf" in CACHE: return CACHE["caf"].copy()
    im = Image.new("RGBA", (W, H), (245, 230, 190, 255)); d = ImageDraw.Draw(im)
    for k in range(4): d.rectangle([k * 280 + 30, 200, k * 280 + 230, 520], fill=(150, 210, 250), outline=(90, 80, 70), width=8)
    checker(d, 0, 1100, W, H, (240, 120, 100), (250, 245, 235), 90)
    CACHE["caf"] = im; return im.copy()

def street():
    if "street" in CACHE: return CACHE["street"].copy()
    im = Image.new("RGBA", (W, H), (140, 200, 250, 255)); d = ImageDraw.Draw(im)
    for k in range(6): d.rectangle([k * 60 + 700, 150 - k * 0, k * 60 + 760, 210], fill=(255, 255, 255))
    d.rectangle([0, 300, W, 1100], fill=(220, 190, 150))
    for r in range(4):
        for c in range(6): d.rectangle([60 + c * 170, 360 + r * 170, 170 + c * 170, 470 + r * 170], fill=(150, 210, 250), outline=(90, 70, 50), width=5)
    d.rectangle([380, 900, 700, 1100], fill=(130, 80, 50), outline=OL, width=6)
    d.text((340, 320), "SCHOOL", font=F(FB, 110), fill=(255, 255, 255), stroke_width=8, stroke_fill=(90, 70, 50))
    d.rectangle([0, 1100, W, 1250], fill=(190, 190, 190)); d.rectangle([0, 1250, W, H], fill=(70, 70, 75))
    for k in range(6): d.rectangle([k * 200 + 40, 1560, k * 200 + 150, 1580], fill=(250, 220, 80))
    CACHE["street"] = im; return im.copy()

def mansion():
    if "man" in CACHE: return CACHE["man"].copy()
    im = Image.new("RGBA", (W, H), (255, 200, 140, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 700], fill=(250, 170, 120))
    d.rectangle([60, 350, 1020, 1150], fill=(245, 240, 230), outline=OL, width=6)
    d.polygon([(30, 360), (540, 120), (1050, 360)], fill=(90, 90, 110), outline=OL)
    for c in range(5):
        x = 110 + c * 190; d.rectangle([x, 380, x + 40, 1150], fill=(255, 255, 250), outline=(200, 195, 185), width=3)
    for r in range(2):
        for c in range(4): d.rectangle([190 + c * 190, 470 + r * 280, 290 + c * 190, 640 + r * 280], fill=(255, 230, 140), outline=OL, width=4)
    d.rectangle([0, 1150, W, H], fill=(110, 180, 90)); checker(d, 380, 1150, 700, H, (230, 225, 215), (210, 205, 195), 80)
    CACHE["man"] = im; return im.copy()

def car(im, x, y, s=1.0):
    d = ImageDraw.Draw(im); u = s
    d.rectangle([x - 300 * u, y - 150 * u, x + 300 * u, y], fill=(15, 15, 20), outline=(90, 90, 100), width=4)
    d.rectangle([x - 180 * u, y - 260 * u, x + 180 * u, y - 150 * u], fill=(15, 15, 20), outline=(90, 90, 100), width=4)
    d.rectangle([x - 160 * u, y - 240 * u, x - 10 * u, y - 160 * u], fill=(60, 70, 90)); d.rectangle([x + 10 * u, y - 240 * u, x + 160 * u, y - 160 * u], fill=(60, 70, 90))
    for k in (-1, 1): d.rectangle([x + k * 190 * u - 55 * u, y - 40 * u, x + k * 190 * u + 55 * u, y + 50 * u], fill=(35, 35, 35), outline=(120, 120, 120), width=4)
    d.rectangle([x + 270 * u, y - 120 * u, x + 300 * u, y - 90 * u], fill=(255, 240, 160))

def react(im, text, t0, col=(255, 230, 60), y=380, size=150):
    if t0 < 0: return
    d = ImageDraw.Draw(im); k = min(1, t0 / 0.15); f = F(FB, int(size * (1.4 - 0.4 * k)))
    jit = math.sin(t0 * 60) * 6 if t0 < 0.5 else 0
    tw = d.textlength(text, font=f); d.text(((W - tw) / 2 + jit, y), text, font=f, fill=col, stroke_width=14, stroke_fill=OL)

def env_of(i, t):
    ln = LINES[i]
    if ln["start"] <= t < ln["start"] + ln["dur"]: return ln["env"][min(int((t - ln["start"]) * FPS), len(ln["env"]) - 1)]
    return 0.0

def zoomcrop(im, z, cx, cy):
    if z == 1.0: return im
    cw, ch = W / z, H / z; x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)

def beat(i, t, lt):
    env = env_of(i, t); z, zx, zy = 1.0, W / 2, H / 2
    if i == 0:
        if lt < 1.5:
            im = hallway(); k = ease(lt / 1.5)
            put(im, LEO, t, lerp(-100, 540, k), 1520, s=1.6, walk=1 if k < 1 else 0, mood="sad", face=1)
            z = lerp(1.25, 1.0, k); zy = 1100
        else:
            im = hallway()
            for j, (o, x) in enumerate([(KID2, 170), (MIA, 900), (KID3, 330)]):
                put(im, o, t + j, x, 1420, s=1.1, mood="smug", face=1 if x < 540 else -1, arm=(-2.4, 0.2) if j == 0 else None)
            put(im, LEO, t, 620, 1560, s=1.5, mood="sad", face=-1)
            react(im, "BROKE?", lt - 1.7, (255, 90, 90))
    elif i == 1:
        im = hallway()
        put(im, LEO, t, 790, 1560, s=1.45, mood="sad", face=-1)
        put(im, JAKE, t, 330, 1580, s=1.6, talk=env, mood="smug", face=1, arm=(-1.9 + math.sin(t * 8) * 0.2, 0.2))
        z, zx, zy = 1.12, 480, 1100
        react(im, "TRASH?", lt - 1.6, (255, 90, 90), 330, 130)
    elif i == 2:
        im = cafeteria()
        put(im, MIA, t, 380, 1560, s=1.6, talk=env, mood="smug", face=1, arm=(-2.8, 0.1))
        put(im, KID2, t, 140, 1500, s=1.2, mood="smug", face=1, arm=(-0.4 + math.sin(t * 14) * 0.3, 0.3))
        put(im, LEO, t, 850, 1560, s=1.3, mood="sad", face=-1)
        react(im, "HAHAHA", lt - 0.3, (255, 255, 255), 300, 130)
    elif i == 3:
        im = hallway(); put(im, LEO, t, 540, 1800, s=2.6, talk=env, mood="sad")
        z, zy = 1.05, 1000
    elif i == 4:
        cut = int(lt / 0.9) % 3
        im = [hallway, cafeteria, street][cut]()
        if cut == 2:
            put(im, LEO, t, lerp(900, 200, (lt % 0.9) / 0.9), 1500, s=1.2, walk=1, mood="sad", face=-1)
            put(im, JAKE, t, 700, 1500, s=1.2, mood="smug", face=-1, arm=(-2.6, 0.2))
        else:
            put(im, LEO, t, 700, 1540, s=1.4, mood="sad", face=-1)
            put(im, JAKE if cut == 0 else MIA, t, 300, 1540, s=1.4, mood="smug", talk=0.6 * abs(math.sin(t * 10)), face=1, arm=(-2.2, 0.2))
        ImageDraw.Draw(im).text((60, 110), ["DAY 1", "DAY 47", "DAY 112"][cut], font=F(FB, 90), fill=(255, 255, 255), stroke_width=10, stroke_fill=OL)
    elif i == 5:
        im = street(); k = ease(min(1, lt / 1.8))
        car(im, lerp(-400, 540, k), 1480, 1.0)
        put(im, JAKE, t, 860, 1250, s=0.9, mood="shock" if k > 0.95 else "smug", face=-1)
        put(im, LEO, t, 980, 1250, s=0.85, mood="normal", face=-1)
        z, zx, zy = lerp(1.0, 1.1, k), 600, 1200
    elif i == 6:
        im = street(); car(im, 380, 1480, 1.0)
        put(im, BUTLER, t, 760, 1700, s=1.8, talk=env, mood="normal", face=1, arm=(-1.2, 0.1))
        z, zx, zy = 1.1, 700, 1150
    elif i == 7:
        im = street(); put(im, JAKE, t, 540, 1850, s=2.7, talk=env, mood="shock", face=1)
        react(im, "WHAT?!", lt, (255, 230, 60), 300, 180)
        z = 1.0 + 0.03 * math.sin(t * 40)
    elif i == 8:
        if lt < 1.0:
            im = street(); put(im, JAKE, t, 540, 1850, s=2.7, mood="shock", face=1); react(im, "WHAT?!", 1.0, (255, 230, 60), 300, 180)
        else:
            im = mansion(); k = ease(min(1, (lt - 1.0) / 1.5))
            put(im, LEO_RICH, t, lerp(260, 460, k), 1600, s=1.4, walk=1 if k < 1 else 0, mood="smug", face=1)
            put(im, BUTLER, t, 760, 1600, s=1.4, mood="normal", face=-1)
            react(im, "SECRET TEST", lt - 2.0, (120, 230, 255), 230, 110)
    else:
        im = hallway()
        for j, (o, x) in enumerate([(JAKE, 150), (MIA, 340), (KID2, 760), (KID3, 940)]):
            put(im, o, t + j, x, 1420, s=1.05, mood="normal", face=1 if x < 540 else -1, arm=(-2.6 + math.sin(t * 6 + j) * 0.25, 0.2))
        put(im, LEO_RICH, t, 540, 1620, s=1.5, talk=env, mood="smug", arm=(0.9, -0.9))
        react(im, "TOO LATE.", lt - 1.6, (255, 90, 90), 260, 140)
    return zoomcrop(im, z, zx, zy)

m3.LINES = LINES; m3.EP = EP; m3.NAMECOL.update({"me": (180, 180, 170), "jake": (240, 90, 90), "kid": (250, 140, 200), "butler": (220, 220, 225)})

def frame(t):
    i = 0
    for j, ln in enumerate(LINES):
        if t >= ln["start"] - 0.1: i = j
    lt = t - LINES[i]["start"]; im = beat(i, t, lt)
    if i > 0 and lt < -0.02: pass
    m3.captions(im, i, t); d = ImageDraw.Draw(im)
    if t < 2.2:
        a = int(255 * min(1, t / 0.2) * (1 if t < 1.8 else (2.2 - t) / 0.4)); f = F(FB, 92)
        for r, s in enumerate(["POOREST KID", "IN SCHOOL"]):
            tw = d.textlength(s, font=f); d.text(((W - tw) / 2, 150 + r * 105), s, font=f, fill=(255, 230, 60, a), stroke_width=12, stroke_fill=OL)
    if t > TOTAL - 1.2:
        f = F(FB, 54); s = "Follow for Part 2"; tw = d.textlength(s, font=f)
        d.text(((W - tw) / 2, 140), s, font=f, fill=(255, 255, 255), stroke_width=8, stroke_fill=OL)
    return im.convert("RGB")

def render(a, b, out):
    n0, n1 = round(a * FPS), round(b * FPS); tmp = out.replace(".mp4", ".tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(n0, n1): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    else: raise SystemExit("fail")

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        ts = [ln["start"] + ln["dur"] * 0.7 for ln in LINES]
        ims = [frame(t).resize((216, 384)) for t in ts]
        c = Image.new("RGB", (216 * 5, 384 * 2))
        for k, x in enumerate(ims): c.paste(x, ((k % 5) * 216, (k // 5) * 384))
        c.save("sheet.jpg", quality=85)
    else:
        part, parts = int(sys.argv[2]), int(sys.argv[3]); seg = TOTAL / parts
        render(part * seg, TOTAL if part == parts - 1 else (part + 1) * seg, f"part{part}.mp4")
