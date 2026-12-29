import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day17/tech_durs.json"))
LINES = json.load(open("/home/claude/day17/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
from PIL import ImageFilter
SS = 520
rng = np.random.default_rng(12)
def vn(n, size=SS): return np.asarray(Image.fromarray((rng.random((n, n)) * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC), np.float32) / 255
T = 65
tile = np.zeros((T, T, 3), np.float32)
g = vn(9, T); stone = np.clip(0.55 + 0.35 * g, 0, 1)
tile[:] = np.dstack([stone * 0.62, stone * 0.6, stone * 0.55])
tile[30:36, 10:50] *= 0.6; tile[5:12, 40:52] *= 1.25
FLOOR = np.tile(tile, (SS // T + 1, SS // T + 1, 1))[:SS, :SS]
M1 = vn(4); M2 = vn(11)
def floor(k=0.0, two=True, strength=1.0, tint=False):
    m = M1 * (0.6 if two else 1.0) + (M2 * 0.4 if two else 0)
    mm = np.clip((m - 0.35) * 2.2, 0, 1)[..., None] * k * strength
    dark = FLOOR * (np.array([0.55, 0.6, 0.45]) if tint else 0.6)
    col = FLOOR * (1 - mm) + dark * mm
    return Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
def noise_img(two=False):
    m = M1 * (0.6 if two else 1.0) + (M2 * 0.4 if two else 0)
    return Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

def put(im, img, size, x, y, col=(63, 208, 255), frame=True):
    s = img.resize((size, size), Image.BILINEAR); im.alpha_composite(s, (x, y))
    if frame: ImageDraw.Draw(im).rectangle([x, y, x + size, y + size], outline=col, width=5)

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "NO MORE TILING", R.font(R.F_BOLD, 100))
        R.text_c(d, W / 2, 405, "macro variation", R.font(R.F_BOLD, 56), fill=(63, 208, 255))
        put(im, floor(0), 440, 70, 560, (170, 175, 190)); put(im, floor(e(t / 2.0)), 440, 570, 560); d = ImageDraw.Draw(im)
        d.text((180, 1020), "repeating", font=R.font(R.F_SEMI, 44), fill=(170, 175, 190)); d.text((710, 1020), "varied", font=R.font(R.F_SEMI, 44), fill=(63, 208, 255))
    elif sc in (1, 2, 3):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        tc = R.node(d, 20, 300, 270, "TexCoord", ["Tiling 0.05"], ["UV"], (60, 90, 130))
        ns = R.node(d, 330, 300, 260, "Noise Texture", ["UVs"], ["R"], (60, 90, 130))
        R.wire(d, tc["out:UV"], ns["in:UVs"], e((t - 0.3) / 0.6) if sc == 1 else 1)
        if sc >= 2:
            lp = R.node(d, 660, 300, 360, "Lerp", ["A  color", "B  darker", "Alpha"], ["Out"], (60, 60, 70))
            R.wire(d, ns["out:R"], lp["in:Alpha"], e((t - 0.3) / 0.6) if sc == 2 else 1, (63, 208, 255))
        if sc == 1: put(im, noise_img(), 560, 260, 640, (170, 175, 190))
        elif sc == 2: put(im, floor(e((t - 0.9) / 1.0), two=False), 560, 260, 660)
        else:
            ns2 = R.node(d, 330, 480, 260, "Noise 2 (x0.2)", ["UVs"], ["R"], (60, 90, 130))
            put(im, floor(1.0, two=t > 1.5), 560, 260, 660); d = ImageDraw.Draw(im)
            R.text_c(d, W / 2, 1260, "two scales" if t > 1.5 else "one scale", R.font(R.F_BOLD, 48), fill=(255, 200, 60))
    elif sc in (4, 5):
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        sn = R.node(d, 20, 300, 300, "Simple Noise", ["UV", "Scale  3"], ["Out"], (60, 90, 130))
        if sc == 5:
            lp = R.node(d, 380, 300, 260, "Lerp", ["A  color", "B  tinted", "T"], ["Out"], (60, 60, 70))
            fo = R.node(d, 700, 300, 340, "Fragment", ["Base Color"], [], (110, 70, 40))
            R.wire(d, sn["out:Out"], lp["in:T"], e((t - 0.2) / 0.5), (63, 208, 255))
            R.wire(d, lp["out:Out"], fo["in:Base Color"], e((t - 0.8) / 0.5))
            put(im, floor(e((t - 1.2) / 1.0), tint=True), 560, 260, 680)
        else:
            put(im, noise_img(True), 560, 260, 640, (170, 175, 190))
    elif sc == 6:
        R.tag(d, "PRO TIP: SUBTLE", (255, 180, 80))
        put(im, floor(1.0, strength=2.2), 420, 60, 560, (255, 140, 120)); put(im, floor(1.0, strength=0.7), 420, 600, 560, (120, 230, 120)); d = ImageDraw.Draw(im)
        d.text((180, 1010), "stains", font=R.font(R.F_SEMI, 42), fill=(255, 140, 120)); d.text((710, 1010), "natural", font=R.font(R.F_SEMI, 42), fill=(120, 230, 120))
    else:
        put(im, floor(0.8), 480, 300, 380); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day17/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day17/t{sc}.mp4")
