import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day12/tech_durs.json"))
LINES = json.load(open("/home/claude/day12/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
from PIL import ImageFilter
SS = 520
yy_, xx_ = np.mgrid[0:SS, 0:SS].astype(np.float32)
rng = np.random.default_rng(7)
def vnoise(n):
    g = rng.random((n, n)).astype(np.float32); return np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((SS, SS), Image.BICUBIC), np.float32) / 255
NOI = vnoise(12) * 0.6 + vnoise(40) * 0.4
row = np.floor(yy_ / 52); bx = (xx_ + (row % 2) * 52) % 104; by = yy_ % 52
MORTAR = ((bx < 6) | (by < 6)).astype(np.float32)
BRICK = np.array([0.68, 0.33, 0.25]) * np.ones((SS, SS, 3)) * (0.8 + 0.3 * NOI[..., None])
BRICK = BRICK * (1 - MORTAR[..., None]) + np.array([0.72, 0.7, 0.66]) * MORTAR[..., None]
MOSS = np.array([0.25, 0.5, 0.18]) * (0.6 + 0.7 * NOI[..., None])
GRID = (((xx_ % 40) < 2) | ((yy_ % 40) < 2)).astype(np.float32)

PATH = [(0.2 + 0.6 * k / 40, 0.3 + 0.35 * math.sin(k / 40 * 6.3) * 0.6 + k / 40 * 0.35) for k in range(41)]
def paint_mask(p, soft=1.0):
    m = np.zeros((SS, SS), np.float32); n = int(len(PATH) * p)
    for (u, v) in PATH[:n]:
        d2 = ((xx_ / SS - u) ** 2 + (yy_ / SS - v) ** 2) / (0.09 ** 2)
        m = np.maximum(m, np.clip(1 - d2, 0, 1))
    m = np.clip(m * 1.6 + (NOI - 0.5) * 0.6 * m, 0, 1)
    if soft < 1:
        small = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((7, 7), Image.BILINEAR))
        m = np.asarray(Image.fromarray(small).resize((SS, SS), Image.BILINEAR), np.float32) / 255
    return m

def wall(p=1.0, mode="blend", soft=1.0, grid=False):
    m = paint_mask(p, soft)
    if mode == "mask": col = np.dstack([m, np.zeros_like(m), np.zeros_like(m)]) * 0.9 + 0.05
    else: col = BRICK * (1 - m[..., None]) + MOSS * m[..., None]
    if grid: col = col * (1 - 0.5 * GRID[..., None]) + 0.5 * GRID[..., None]
    img = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    if 0 < p < 1:
        n = int(len(PATH) * p); u, v = PATH[max(0, n - 1)]
        ImageDraw.Draw(img).ellipse([u * SS - 46, v * SS - 46, u * SS + 46, v * SS + 46], outline=(255, 255, 255), width=4)
    return img

def put(im, img, size, x, y, col=(63, 208, 255)):
    s = img.resize((size, size), Image.BILINEAR); im.alpha_composite(s, (x, y))
    ImageDraw.Draw(im).rectangle([x, y, x + size, y + size], outline=col, width=5)

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "VERTEX PAINT", R.font(R.F_BOLD, 104))
        R.text_c(d, W / 2, 405, "blend textures with a brush", R.font(R.F_BOLD, 52), fill=(63, 208, 255))
        put(im, wall(0), 440, 70, 560, (170, 175, 190)); put(im, wall(min(1, t / 3.5)), 440, 570, 560); d = ImageDraw.Draw(im)
        d.text((220, 1020), "before", font=R.font(R.F_SEMI, 44), fill=(170, 175, 190)); d.text((710, 1020), "painted", font=R.font(R.F_SEMI, 44), fill=(63, 208, 255))
    elif sc in (1, 2, 3):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        vc = R.node(d, 20, 300, 260, "VertexColor", [], ["R", "G", "B", "A"], (60, 90, 130))
        if sc >= 2:
            lp = R.node(d, 340, 300, 380, "Lerp", ["A  (brick)", "B  (moss)", "Alpha"], ["Out"], (60, 60, 70))
            ma = R.node(d, 760, 300, 300, "M_Wall", ["Base Color"], [], (110, 70, 40))
            R.wire(d, vc["out:R"], lp["in:Alpha"], e((t - 0.3) / 0.6) if sc == 2 else 1, (255, 90, 90))
            R.wire(d, lp["out:Out"], ma["in:Base Color"], e((t - 1.0) / 0.6) if sc == 2 else 1, (63, 208, 255))
        if sc == 1: put(im, wall(1.0, mode="mask"), 560, 260, 640, (255, 90, 90)); d = ImageDraw.Draw(im); R.text_c(d, W / 2, 1250, "red = paint here", R.font(R.F_SEMI, 46), fill=(255, 120, 120))
        elif sc == 2: put(im, wall(1.0), 560, 260, 640)
        else:
            put(im, wall(min(1, t / 3.6)), 560, 260, 640); d = ImageDraw.Draw(im); R.text_c(d, W / 2, 1250, "Mesh Paint mode", R.font(R.F_BOLD, 50), fill=(255, 200, 60))
    elif sc in (4, 5):
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        vc = R.node(d, 20, 300, 260, "Vertex Color", [], ["Out(4)"], (60, 90, 130))
        sp = R.node(d, 320, 300, 160, "Split", ["In"], ["R", "G", "B"], (60, 60, 70))
        R.wire(d, vc["out:Out(4)"], sp["in:In"], e((t - 0.3) / 0.6) if sc == 4 else 1)
        if sc == 5:
            lp = R.node(d, 520, 300, 240, "Lerp", ["A", "B", "T"], ["Out"], (60, 60, 70))
            fo = R.node(d, 800, 300, 260, "Fragment", ["Base Color"], [], (110, 70, 40))
            R.wire(d, sp["out:R"], lp["in:T"], e((t - 0.2) / 0.5), (255, 90, 90))
            R.wire(d, lp["out:Out"], fo["in:Base Color"], e((t - 0.8) / 0.5), (63, 208, 255))
            put(im, wall(min(1, t / 3.4)), 560, 260, 640); d = ImageDraw.Draw(im); R.text_c(d, W / 2, 1250, "paint with Polybrush", R.font(R.F_BOLD, 48), fill=(255, 200, 60))
        else:
            put(im, wall(1.0, mode="mask"), 560, 260, 640, (255, 90, 90))
    elif sc == 6:
        R.tag(d, "PRO TIP: MORE VERTICES", (255, 180, 80))
        put(im, wall(1.0, soft=0.0), 420, 60, 560, (255, 140, 120)); put(im, wall(1.0, grid=True), 420, 600, 560, (120, 230, 120)); d = ImageDraw.Draw(im)
        d.text((150, 1010), "low poly", font=R.font(R.F_SEMI, 42), fill=(255, 140, 120)); d.text((660, 1010), "subdivided", font=R.font(R.F_SEMI, 42), fill=(120, 230, 120))
    else:
        put(im, wall(1.0), 480, 300, 380); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day12/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day12/t{sc}.mp4")
