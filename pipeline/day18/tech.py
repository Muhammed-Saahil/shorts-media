import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day18/tech_durs.json"))
LINES = json.load(open("/home/claude/day18/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
from PIL import ImageFilter
SS = 520
rng = np.random.default_rng(21)
def vn(n): return np.asarray(Image.fromarray((rng.random((n, n)) * 255).astype(np.uint8)).resize((SS, SS), Image.BICUBIC), np.float32) / 255
G = np.clip(vn(6) * 0.45 + vn(18) * 0.35 + vn(60) * 0.2, 0, 1); G = (G - G.min()) / (G.max() - G.min())
RAMPS = {"lava": [(0, (20, 5, 5)), (0.45, (150, 20, 10)), (0.75, (250, 120, 20)), (1, (255, 240, 150))],
         "ice": [(0, (10, 30, 60)), (0.5, (70, 150, 220)), (1, (235, 250, 255))],
         "moss": [(0, (25, 30, 15)), (0.5, (70, 110, 40)), (1, (190, 210, 120))]}
def ramp_arr(name, n=256):
    st = RAMPS[name]; x = np.linspace(0, 1, n); out = np.zeros((n, 3))
    for c in range(3): out[:, c] = np.interp(x, [p for p, _ in st], [col[c] for _, col in st])
    return out
def mapped(name, k=1.0, wrap=False):
    r = ramp_arr(name); g = G.copy()
    if wrap: g = np.mod(g * 1.08, 1.0)
    idx = (np.clip(g, 0, 1) * 255).astype(int); col = r[idx] / 255
    col = col * k + np.dstack([G, G, G]) * (1 - k)
    return Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
def gray(): return Image.fromarray((G * 255).astype(np.uint8)).convert("RGBA")
def ramp_img(name, w=420, h=60):
    r = ramp_arr(name, w).astype(np.uint8); return Image.fromarray(np.repeat(r[None], h, 0)).convert("RGBA")

def put(im, img, size, x, y, col=(63, 208, 255), frame=True):
    s = img.resize((size, size), Image.BILINEAR); im.alpha_composite(s, (x, y))
    if frame: ImageDraw.Draw(im).rectangle([x, y, x + size, y + size], outline=col, width=5)

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    names = ["lava", "ice", "moss"]
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "GRADIENT MAPS", R.font(R.F_BOLD, 100))
        R.text_c(d, W / 2, 405, "1 texture, endless colors", R.font(R.F_BOLD, 52), fill=(63, 208, 255))
        put(im, gray(), 300, 390, 520, (170, 175, 190))
        for k, n in enumerate(names):
            if t > 0.8 + k * 0.6: put(im, mapped(n), 300, 40 + k * 340, 880, (63, 208, 255))
    elif sc in (1, 2, 3):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        ts = R.node(d, 20, 300, 300, "Texture Sample", ["UVs"], ["R"], (60, 90, 130))
        if sc >= 2:
            ap = R.node(d, 360, 300, 240, "Append", ["A", "B  0.5"], ["Out"], (60, 60, 70))
            rp = R.node(d, 640, 300, 420, "Texture Sample (Ramp)", ["UVs"], ["RGB"], (60, 90, 130))
            R.wire(d, ts["out:R"], ap["in:A"], e((t - 0.2) / 0.5) if sc == 2 else 1)
            R.wire(d, ap["out:Out"], rp["in:UVs"], e((t - 0.7) / 0.5) if sc == 2 else 1, (63, 208, 255))
        if sc == 1: put(im, gray(), 560, 260, 620, (170, 175, 190))
        elif sc == 2:
            im.alpha_composite(ramp_img("lava"), (330, 560)); put(im, mapped("lava", e((t - 1.2) / 0.8)), 520, 280, 680)
        else:
            n = names[int(t / 1.3) % 3]; im.alpha_composite(ramp_img(n), (330, 560)); put(im, mapped(n), 520, 280, 680)
            d = ImageDraw.Draw(im); R.text_c(d, W / 2, 1260, n.upper(), R.font(R.F_BOLD, 56), fill=(255, 200, 60))
    elif sc in (4, 5):
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        gr = R.node(d, 20, 300, 260, "Gradient", [], ["Out"], (60, 90, 130))
        sg = R.node(d, 340, 300, 320, "Sample Gradient", ["Gradient", "Time"], ["Out"], (60, 60, 70))
        R.wire(d, gr["out:Out"], sg["in:Gradient"], e((t - 0.3) / 0.6) if sc == 4 else 1)
        if sc == 5:
            gs = R.node(d, 20, 470, 260, "Grayscale", [], ["Out"], (60, 90, 130))
            fo = R.node(d, 720, 300, 320, "Fragment", ["Base Color"], [], (110, 70, 40))
            R.wire(d, gs["out:Out"], sg["in:Time"], e((t - 0.2) / 0.5), (255, 200, 60))
            R.wire(d, sg["out:Out"], fo["in:Base Color"], e((t - 0.8) / 0.5), (63, 208, 255))
            put(im, mapped("ice", e((t - 1.2) / 0.8)), 520, 280, 700)
        else:
            im.alpha_composite(ramp_img("ice"), (330, 600)); put(im, gray(), 520, 280, 700, (170, 175, 190))
    elif sc == 6:
        R.tag(d, "PRO TIP: CLAMP THE RAMP", (255, 180, 80))
        put(im, mapped("lava", wrap=True), 420, 60, 560, (255, 140, 120)); put(im, mapped("lava"), 420, 600, 560, (120, 230, 120)); d = ImageDraw.Draw(im)
        d.text((190, 1010), "wrap", font=R.font(R.F_SEMI, 42), fill=(255, 140, 120)); d.text((740, 1010), "clamp", font=R.font(R.F_SEMI, 42), fill=(120, 230, 120))
    else:
        put(im, mapped(names[int(t / 1.0) % 3]), 480, 300, 380); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day18/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day18/t{sc}.mp4")
