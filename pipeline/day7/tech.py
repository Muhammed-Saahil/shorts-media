import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day7/tech_durs.json"))
LINES = json.load(open("/home/claude/day7/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
N = 360
TX = 512
v_, u_ = np.mgrid[0:TX, 0:TX].astype(np.float32) / TX
def brick_hm(u, v):
    rows = 6; cols = 3
    vy = v * rows; row = np.floor(vy); ux = u * cols + (row % 2) * 0.5
    fu = ux - np.floor(ux); fv = vy - row
    m = np.minimum(np.minimum(fu, 1 - fu) * 3.0, np.minimum(fv, 1 - fv) * 1.5)
    return np.clip(m * 9, 0, 1)
HM = brick_hm(u_, v_)
rng = np.random.default_rng(2)
ALB = np.where(HM[..., None] > 0.5, np.array([0.72, 0.33, 0.24]), np.array([0.78, 0.75, 0.7])) * (0.85 + 0.15 * rng.random((TX, TX, 1)))
gy, gx = np.gradient(HM)

def sample(arr, u, v):
    x = (np.mod(u, 1.0) * (TX - 1)).astype(np.int32); y = (np.mod(v, 1.0) * (TX - 1)).astype(np.int32)
    return arr[y, x]

def render_wall(view_x, view_y, depth=0.06, steps=16, mode="pom", n=N):
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32) / n
    u, v = xx * 1.0, yy * 1.0
    if mode == "pom" and depth > 0:
        vx, vy = view_x, view_y
        du = -vx * depth / steps; dv = -vy * depth / steps
        cu, cv = u.copy(), v.copy(); layer = np.ones_like(u); found = np.zeros_like(u, bool)
        for s in range(steps):
            h = sample(HM, cu, cv)
            hit = (h >= layer) & ~found
            found |= hit
            adv = ~found
            cu = np.where(adv, cu + du, cu); cv = np.where(adv, cv + dv, cv); layer = np.where(adv, layer - 1.0 / steps, layer)
        u, v = cu, cv
    alb = sample(ALB, u, v)
    nx = -sample(gx, u, v) * 25; ny = -sample(gy, u, v) * 25
    L = np.array([-0.5 - view_x * 0.3, -0.6, 0.6])
    lam = np.clip((nx * L[0] + ny * L[1] + L[2]) / np.sqrt(nx ** 2 + ny ** 2 + 1) / np.linalg.norm(L), 0, 1)
    if mode == "flat": lam = np.full_like(lam, 0.8)
    col = alb * (0.3 + 0.8 * lam)[..., None]
    return Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

def put(im, img, size, x, y, col=(63, 208, 255)):
    s = img.resize((size, size), Image.BILINEAR); im.alpha_composite(s, (x, y))
    ImageDraw.Draw(im).rectangle([x, y, x + size, y + size], outline=col, width=5)

def view(t): return math.sin(t * 1.1) * 0.9, 0.35 + math.cos(t * 0.8) * 0.3

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    vx, vy = view(t)
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "FAKE DEPTH", R.font(R.F_BOLD, 100))
        R.text_c(d, W / 2, 405, "parallax occlusion mapping", R.font(R.F_BOLD, 56), fill=(63, 208, 255))
        put(im, render_wall(vx, vy, mode="flat", n=300), 440, 70, 560, (255, 120, 120)); put(im, render_wall(vx, vy, n=300), 440, 570, 560, (120, 230, 120)); d = ImageDraw.Draw(im)
        d.text((200, 1020), "flat", font=R.font(R.F_SEMI, 44), fill=(255, 120, 120)); d.text((720, 1020), "POM", font=R.font(R.F_SEMI, 44), fill=(120, 230, 120))
    elif sc in (1, 2, 3):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        hm = R.node(d, 20, 320, 290, "Height Map", [], ["Tex"], (60, 90, 130))
        po = R.node(d, 330, 320, 600, "ParallaxOcclusionMapping", ["Heightmap Texture", "Height Ratio", "Min Steps", "Max Steps", "UVs"], ["Parallax UVs"], (60, 60, 70))
        ts = R.node(d, 700, 660, 360, "Texture Sample", ["UVs"], ["RGB"], (60, 90, 130))
        R.wire(d, hm["out:Tex"], po["in:Heightmap Texture"], e((t - 0.3) / 0.6) if sc == 1 else 1)
        if sc >= 2: R.wire(d, po["out:Parallax UVs"], ts["in:UVs"], e((t - 0.4) / 0.7) if sc == 2 else 1, (63, 208, 255))
        depth = 0.06 if sc != 2 else 0.02 + 0.08 * (0.5 + 0.5 * math.sin(t * 1.5))
        steps = 16 if sc != 3 else (4 if int(t / 1.5) % 2 == 0 else 32)
        put(im, render_wall(vx, vy, depth=depth if sc > 1 else 0.06, steps=steps), 540, 270, 860); d = ImageDraw.Draw(im)
        if sc == 2: R.text_c(d, W / 2, 1420, f"Height Ratio  {depth:.2f}", R.font(R.F_BOLD, 48))
        if sc == 3: R.text_c(d, W / 2, 1420, f"Max Steps  {steps}", R.font(R.F_BOLD, 48), fill=(255, 200, 60))
    elif sc in (4, 5):
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        po = R.node(d, 20, 320, 520, "Parallax Occlusion Mapping", ["Heightmap", "Amplitude", "Steps", "UVs"], ["Parallax UVs"], (60, 90, 130))
        st = R.node(d, 640, 520, 420, "Sample Texture 2D", ["Texture", "UV"], ["RGBA"], (60, 90, 130))
        if sc == 5:
            R.wire(d, po["out:Parallax UVs"], st["in:UV"], e((t - 0.4) / 0.7), (63, 208, 255))
            d.text((40, 640), "Amplitude 6   Steps 16", font=R.font(R.F_SEMI, 38), fill=(255, 200, 60))
        put(im, render_wall(vx, vy, mode="pom" if sc == 5 else "flat"), 540, 270, 800)
    elif sc == 6:
        R.tag(d, "PRO TIP: UV ONLY", (255, 180, 80))
        put(im, render_wall(vx, vy), 540, 270, 420); d = ImageDraw.Draw(im)
        d.line([(270, 960), (810, 960)], fill=(255, 180, 80), width=10)
        R.text_c(d, W / 2, 1000, "edges stay flat", R.font(R.F_SEMI, 48), fill=(255, 180, 80))
        R.text_c(d, W / 2, 1080, "perfect for walls and floors", R.font(R.F_SEMI, 44), fill=(170, 175, 190))
    else:
        put(im, render_wall(vx, vy), 500, 290, 380); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day7/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day7/t{sc}.mp4")
