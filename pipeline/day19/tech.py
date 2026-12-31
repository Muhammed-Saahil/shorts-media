import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day19/tech_durs.json"))
LINES = json.load(open("/home/claude/day19/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
from PIL import ImageFilter
SS = 520
rng = np.random.default_rng(5)
def vn(n): return np.asarray(Image.fromarray((rng.random((n, n)) * 255).astype(np.uint8)).resize((SS, SS), Image.BICUBIC), np.float32) / 255
NZ = np.clip(vn(8) * 0.5 + vn(30) * 0.5, 0, 1)
yy, xx = np.mgrid[0:SS, 0:SS] / SS
tile = ((np.floor(xx * 8) + np.floor(yy * 8)) % 2)
STONE = np.dstack([0.32 + tile * 0.08 + NZ * 0.1] * 3)
gx = np.abs(((xx * 8) % 1) - 0.5); gy = np.abs(((yy * 8) % 1) - 0.5)
line = np.clip((np.maximum(gx, gy) - 0.42) * 14, 0, 1)
MAGIC = np.dstack([0.1 + line * 0.3, 0.25 + line * 0.7 + NZ * 0.2, 0.55 + line * 0.45]) 
def mask(cx, cy, r, h, noise=0.0):
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) + (NZ - 0.5) * noise
    return np.clip(1 - np.clip((d - r) / max(1e-3, 1 - h), 0, 1), 0, 1)
def to_img(a): return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
def reveal(cx, cy, r=0.22, h=0.85, noise=0.0, edge=False):
    m = mask(cx, cy, r, h, noise)[..., None]
    col = STONE * (1 - m) + MAGIC * m
    if edge:
        e = (m[..., 0] > 0.02) & (m[..., 0] < 0.35); col[e] = col[e] * 0.3 + np.array([1.0, 0.55, 0.15]) * 0.9
    return to_img(col)
def maskimg(cx, cy, r, h): m = mask(cx, cy, r, h); return to_img(np.dstack([m] * 3))
def put(im, img, size, x, y, col=(63, 208, 255)):
    im.alpha_composite(img.resize((size, size), Image.BILINEAR), (x, y)); ImageDraw.Draw(im).rectangle([x, y, x + size, y + size], outline=col, width=5)
def orbit(t): return 0.5 + 0.25 * math.cos(t * 1.4), 0.5 + 0.25 * math.sin(t * 1.4)

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    cx, cy = orbit(t)
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "SPHERE MASK", R.font(R.F_BOLD, 100))
        R.text_c(d, W / 2, 405, "reveal that follows the player", R.font(R.F_BOLD, 50), fill=(63, 208, 255))
        put(im, reveal(cx, cy), 640, 220, 500); d = ImageDraw.Draw(im)
        px, py = 220 + cx * 640, 500 + cy * 640; d.ellipse([px - 18, py - 18, px + 18, py + 18], fill=(255, 200, 60), outline=(0, 0, 0), width=4)
    elif sc in (1, 2, 3, 4):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        wp = R.node(d, 20, 300, 380, "Absolute World Position", [], ["XYZ"], (60, 90, 130))
        sm = R.node(d, 450, 300, 300, "SphereMask", ["A", "B", "Radius", "Hardness"], ["Out"], (60, 60, 70))
        R.wire(d, wp["out:XYZ"], sm["in:A"], e((t - 0.4) / 0.6) if sc == 1 else 1)
        if sc >= 2:
            pc = R.node(d, 20, 450, 380, "Collection Param", [], ["Out"], (110, 70, 140))
            R.wire(d, pc["out:Out"], sm["in:B"], e((t - 0.3) / 0.6) if sc == 2 else 1, (255, 200, 60))
        if sc == 4:
            lp = R.node(d, 790, 300, 270, "Lerp", ["A", "B", "Alpha"], ["Out"], (60, 60, 70))
            R.wire(d, sm["out:Out"], lp["in:Alpha"], e((t - 0.3) / 0.6), (63, 208, 255))
            put(im, reveal(cx, cy), 560, 260, 720)
        elif sc == 3:
            r = 0.12 + 0.14 * (0.5 + 0.5 * math.sin(t * 2.0)); h = 0.5 + 0.45 * (0.5 + 0.5 * math.sin(t * 1.3 + 1))
            put(im, maskimg(0.5, 0.5, r, h), 560, 260, 720, (170, 175, 190)); d = ImageDraw.Draw(im)
            d.text((270, 1300), f"Radius {r * 10:.1f}   Hardness {h:.2f}", font=R.font(R.F_SEMI, 44), fill=(255, 200, 60))
        else:
            put(im, maskimg(cx, cy, 0.22, 0.85), 560, 260, 720, (170, 175, 190))
    elif sc == 5:
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        pn = R.node(d, 20, 300, 300, "Position (World)", [], ["Out"], (60, 90, 130))
        sm = R.node(d, 380, 300, 320, "Sphere Mask", ["Coords", "Center", "Radius", "Hardness"], ["Out"], (60, 60, 70))
        lp = R.node(d, 760, 300, 280, "Lerp", ["A", "B", "T"], ["Out"], (60, 60, 70))
        R.wire(d, pn["out:Out"], sm["in:Coords"], e((t - 0.3) / 0.6))
        R.wire(d, sm["out:Out"], lp["in:T"], e((t - 1.0) / 0.6), (63, 208, 255))
        put(im, reveal(cx, cy), 560, 260, 720)
    elif sc == 6:
        R.tag(d, "PRO TIP: NOISY EDGE", (255, 180, 80))
        put(im, reveal(cx, cy, 0.26, 0.85, noise=0.12, edge=True), 640, 220, 520)
    else:
        put(im, reveal(cx, cy), 480, 300, 380); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day19/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day19/t{sc}.mp4")
