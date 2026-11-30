import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day3/tech_durs.json"))
LINES = json.load(open("/home/claude/day3/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
rng = np.random.default_rng(9)
LEAF = [(rng.uniform(-1, 1), rng.uniform(0.55, 1.05), rng.uniform(0.5, 1.0)) for _ in range(46)]
GRASS = [(rng.uniform(0, 1), rng.uniform(0.5, 1.0), rng.uniform(0, 6.28)) for _ in range(70)]

def wind(h01, t, strength, speed=1.0, flutter=0.0, ph=0.0):
    """vertex-shader style offset: grows with height^2"""
    o = math.sin(t * 2.0 * speed + ph) * strength * h01 * h01
    if flutter: o += math.sin(t * 11 + ph * 3) * flutter * h01
    return o

def draw_tree(im, cx, base, size, t, strength, speed=1.0, flutter=0.0, mask_view=False, weighted=True):
    d = ImageDraw.Draw(im)
    Ht = 520 * size
    pts_l, pts_r = [], []
    for k in range(21):
        h = k / 20; wgt = h if weighted else 1.0
        x = cx + wind(wgt, t, strength * 120 * size, speed)
        w = (34 - 20 * h) * size
        pts_l.append((x - w, base - h * Ht)); pts_r.append((x + w, base - h * Ht))
    trunk_col = (120, 80, 50)
    if mask_view:
        for k in range(20):
            g = int(255 * (k / 20)); d.polygon([pts_l[k], pts_r[k], pts_r[k + 1], pts_l[k + 1]], fill=(g, g, g))
    else:
        d.polygon(pts_l + pts_r[::-1], fill=trunk_col, outline=(50, 35, 25))
    for lx, ly, s in LEAF:
        h = ly; wgt = h if weighted else 1.0
        x = cx + lx * 230 * size * (0.4 + 0.6 * (1 - abs(ly - 0.8))) + wind(wgt, t, strength * 120 * size, speed, flutter * 10 * size, lx * 5)
        y = base - h * Ht - 40 * size
        r = 62 * size * s
        if mask_view:
            g = int(255 * min(1, h)); d.ellipse([x - r, y - r, x + r, y + r], fill=(g, g, g))
        else:
            c = (int(50 + 60 * s), int(140 + 60 * s), int(60 + 20 * s))
            d.ellipse([x - r, y - r, x + r, y + r], fill=c, outline=(30, 70, 35), width=3)

def draw_grass(im, x0, x1, base, t, strength):
    d = ImageDraw.Draw(im)
    for gx, gh, ph in GRASS:
        x = x0 + gx * (x1 - x0); hh = 140 * gh
        tip = x + wind(1.0, t, strength * 40, 1.3, ph=ph * 0.3)
        d.polygon([(x - 8, base), (x + 8, base), (tip, base - hh)], fill=(80, 170, 70))

def scene_box(im, x0, y0, x1, y1):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0, y0, x1, y1], 30, fill=(150, 205, 240), outline=(63, 208, 255), width=4)
    d.rectangle([x0 + 4, y1 - 120, x1 - 4, y1 - 4], fill=(110, 175, 90))

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "WIND IN TREES", R.font(R.F_BOLD, 96))
        R.text_c(d, W / 2, 400, "vertex shader magic", R.FMID, fill=(120, 230, 120))
        scene_box(im, 110, 520, 970, 1380)
        k = e((t - 1.0) / 0.6)
        draw_tree(im, 540, 1280, 1.0, t, 0.6 * k)
        draw_grass(im, 140, 940, 1300, t, k)
    elif sc in (1, 2):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        n = R.node(d, 30, 320, 420, "SimpleGrassWind", ["WindIntensity", "WindWeight", "WindSpeed", "AdditionalWPO"], ["Result"], (60, 90, 130))
        o = R.node(d, 560, 460, 480, "Material Output", ["Base Color", "World Position Offset"], [], (50, 50, 55))
        R.wire(d, n["out:Result"], o["in:World Position Offset"], e((t - 0.6) / 0.7) if sc == 1 else 1, (63, 208, 255))
        if sc == 2:
            p1 = R.node(d, 30, 650, 300, "Intensity", [], ["0.6"], (90, 90, 50))
            p2 = R.node(d, 30, 800, 300, "Speed", [], ["1.5"], (90, 90, 50))
            R.wire(d, p1["out:0.6"], n["in:WindIntensity"], 1, (240, 220, 120)); R.wire(d, p2["out:1.5"], n["in:WindSpeed"], 1, (240, 220, 120))
        scene_box(im, 380, 860, 1040, 1420)
        draw_tree(im, 710, 1340, 0.68, t, 0.7 if sc == 1 else 0.3 + 0.5 * (0.5 + 0.5 * math.sin(t * 0.8)), speed=1.0 if sc == 1 else 1.6)
    elif sc == 3:
        R.tag(d, "UNREAL: WIND WEIGHT MASK", (255, 255, 255))
        scene_box(im, 50, 420, 520, 1300); scene_box(im, 560, 420, 1030, 1300)
        d = ImageDraw.Draw(im)
        draw_tree(im, 285, 1230, 0.75, t, 0.7, weighted=False)
        draw_tree(im, 795, 1230, 0.75, t, 0.7, mask_view=(int(t / 1.6) % 2 == 0))
        d.text((110, 1320), "no mask", font=R.font(R.F_SEMI, 42), fill=(255, 120, 120))
        d.text((600, 1320), "gradient mask", font=R.font(R.F_SEMI, 42), fill=(120, 230, 120))
    elif sc in (4, 5):
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        pn = R.node(d, 20, 300, 270, "Position", [], ["Out"], (60, 90, 130))
        tn = R.node(d, 20, 470, 270, "Time", [], ["Sine Time"], (90, 90, 50))
        mu = R.node(d, 330, 400, 250, "Multiply", ["A", "B"], ["Out"], (60, 60, 70))
        ad = R.node(d, 330, 600, 250, "Add", ["A", "B"], ["Out"], (60, 60, 70))
        vx = R.node(d, 640, 420, 420, "Vertex", ["Position", "Normal", "Tangent"], [], (50, 50, 55))
        k1 = e((t - 0.3) / 0.6) if sc == 4 else 1
        R.wire(d, pn["out:Out"], mu["in:A"], k1); R.wire(d, tn["out:Sine Time"], mu["in:B"], k1, (240, 220, 120))
        R.wire(d, mu["out:Out"], ad["in:B"], e((t - 1.0) / 0.6) if sc == 4 else 1)
        R.wire(d, pn["out:Out"], ad["in:A"], e((t - 1.4) / 0.6) if sc == 4 else 1)
        if sc == 5: R.wire(d, ad["out:Out"], vx["in:Position"], e((t - 0.3) / 0.7), (63, 208, 255))
        scene_box(im, 200, 820, 880, 1420)
        draw_tree(im, 540, 1340, 0.68, t, 0.6 if sc == 5 else 0.6 * (t > 2))
    elif sc == 6:
        R.tag(d, "PRO TIP: LEAF FLUTTER")
        scene_box(im, 50, 420, 520, 1300); scene_box(im, 560, 420, 1030, 1300)
        draw_tree(im, 285, 1230, 0.75, t, 0.5)
        draw_tree(im, 795, 1230, 0.75, t, 0.5, flutter=0.8)
        d = ImageDraw.Draw(im)
        d.text((150, 1320), "1 wave", font=R.font(R.F_SEMI, 42), fill=(170, 175, 190))
        d.text((640, 1320), "+ flutter wave", font=R.font(R.F_SEMI, 42), fill=(120, 230, 120))
    else:
        scene_box(im, 200, 360, 880, 960)
        draw_tree(im, 540, 900, 0.8, t, 0.6, flutter=0.6); d = ImageDraw.Draw(im)
        R.text_c(d, W / 2, 1050, "FOLLOW", R.FBIG)
        R.text_c(d, W / 2, 1165, "daily Unity + Unreal tech-art tips", R.font(R.F_SEMI, 46), fill=(63, 208, 255))
    d = ImageDraw.Draw(im); R.caption(d, LINES[sc])
    return im.convert("RGB")

def render_scene(sc, out):
    t0 = STARTS[sc]; t1 = STARTS[sc + 1] if sc < len(DURS) - 1 else END
    n = round(t1 * FPS) - round(t0 * FPS); tmp = out.replace(".mp4", ".tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(sc, (round(t0 * FPS) + i) / FPS - t0).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    else: raise SystemExit("fail " + out)

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        ims = [frame(sc, 2.4).resize((270, 480)) for sc in range(8)]
        c = Image.new("RGB", (270 * 4, 480 * 2))
        for i, x in enumerate(ims): c.paste(x, ((i % 4) * 270, (i // 4) * 480))
        c.save("/home/claude/day3/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day3/t{sc}.mp4")
