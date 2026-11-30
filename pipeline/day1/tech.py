import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day1/tech_durs.json"))
LINES = json.load(open("/home/claude/day1/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5

# tileable fbm noise via FFT
rng = np.random.default_rng(7)
N = 512
def tile_noise(seed, power=2.2):
    r = np.random.default_rng(seed)
    f = np.fft.fftfreq(N)
    fx, fy = np.meshgrid(f, f)
    amp = 1.0 / np.maximum(np.sqrt(fx**2 + fy**2), 1.0 / N) ** power
    ph = np.exp(2j * np.pi * r.random((N, N)))
    n = np.real(np.fft.ifft2(amp * ph))
    n = (n - n.min()) / (n.max() - n.min())
    return n.astype(np.float32)
NA = tile_noise(1); NB = tile_noise(2, 2.0)

def ramp(x, stops):
    xs = [s[0] for s in stops]; cs = np.array([s[1] for s in stops], np.float32)
    out = np.zeros(x.shape + (3,), np.float32)
    for c in range(3): out[..., c] = np.interp(x, xs, cs[:, c])
    return out
LAVA = [(0, (10, 0, 0)), (0.45, (120, 10, 0)), (0.62, (230, 70, 0)), (0.75, (255, 170, 20)), (1, (255, 245, 180))]
WATER = [(0, (4, 20, 50)), (0.5, (10, 80, 140)), (0.75, (40, 170, 220)), (0.9, (180, 240, 255)), (1, (255, 255, 255))]

def pan(n, ox, oy, size):
    sx = int(ox * N) % N; sy = int(oy * N) % N
    t = np.roll(np.roll(n, -sy, 0), -sx, 1)
    img = Image.fromarray((t * 255).astype(np.uint8)).resize((size, size), Image.BILINEAR)
    return np.asarray(img).astype(np.float32) / 255

def swatch(kind, t, size, speed=(0.1, 0.0), layered=False):
    if layered:
        a = pan(NA, t * 0.08, t * 0.02, size); b = pan(NB, -t * 0.05, t * 0.07, size)
        v = np.clip((a * 0.55 + b * 0.55) ** 1.6 * 1.3, 0, 1)
        col = ramp(v, WATER)
    else:
        v = pan(NA, t * speed[0], t * speed[1], size)
        v = np.clip((v - 0.2) * 1.4, 0, 1)
        col = ramp(v, LAVA if kind == "lava" else WATER)
    im = Image.fromarray(col.astype(np.uint8)).convert("RGBA")
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, size - 1, size - 1], 36, fill=255)
    im.putalpha(m); return im

def paste(im, s, x, y):
    im.alpha_composite(s, (x, y))
    d = ImageDraw.Draw(im); d.rounded_rectangle([x, y, x + s.width, y + s.height], 36, outline=(63, 208, 255), width=4)

def details(d, x, y, rows):
    d.rounded_rectangle([x, y, x + 420, y + 70 + 56 * len(rows)], 14, fill=(26, 29, 38), outline=(70, 76, 92), width=2)
    d.text((x + 20, y + 14), "Details", font=R.font(R.F_BOLD, 34), fill=(255, 255, 255))
    for i, (k, v) in enumerate(rows):
        yy = y + 70 + i * 56
        d.text((x + 20, yy), k, font=R.FPIN, fill=(190, 195, 210))
        d.rounded_rectangle([x + 250, yy - 6, x + 400, yy + 38], 8, fill=(14, 16, 22))
        d.text((x + 266, yy), v, font=R.FPIN, fill=(63, 208, 255))

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im)
    e = R.ease
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "MOVING TEXTURES", R.font(R.F_BOLD, 88))
        R.text_c(d, W / 2, 400, "with 1 node", R.FMID, fill=(63, 208, 255))
        paste(im, swatch("lava", t, 760), 160, 540); d = ImageDraw.Draw(im)
    elif sc == 1:
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        p = R.node(d, 300, 420, 480, "Panner", ["Coordinate", "Time"], ["Out"], (120, 60, 60))
        k = e((t - 0.8) / 0.6)
        d.rounded_rectangle([290, 760, 790, 900], 70, fill=(20, 26, 40), outline=(63, 208, 255), width=4)
        R.text_c(d, W / 2, 795, "Hold  P  +  click", R.font(R.F_BOLD, 54), fill=(255, 255, 255) if k > 0.5 else (90, 96, 110))
        paste(im, swatch("lava", t, 420), 330, 990)
    elif sc in (2, 4):
        ue = sc == 2
        R.tag(d, "UNREAL ENGINE 5" if ue else "UNITY SHADER GRAPH", (255, 255, 255) if ue else (63, 208, 255))
        if ue:
            a = R.node(d, 40, 330, 330, "Panner", ["Coordinate", "Time"], ["Out"], (120, 60, 60))
            b = R.node(d, 420, 330, 330, "Texture Sample", ["UVs"], ["RGB"], (60, 90, 130))
            o = R.node(d, 640, 600, 400, "Material Output", ["Base Color", "Emissive Color"], [], (50, 50, 55))
            R.wire(d, a["out:Out"], b["in:UVs"], e((t - 0.5) / 0.7))
            R.wire(d, b["out:RGB"], o["in:Base Color"], e((t - 1.4) / 0.7), (63, 208, 255))
            details(d, 40, 640, [("Speed X", "0.1"), ("Speed Y", "0.0")])
        else:
            tm = R.node(d, 30, 300, 260, "Time", [], ["Time"], (90, 90, 50))
            sp = R.node(d, 30, 480, 260, "Vector2", [], ["Out"], (90, 90, 50))
            m = R.node(d, 340, 360, 250, "Multiply", ["A", "B"], ["Out"], (60, 60, 70))
            to = R.node(d, 640, 300, 410, "Tiling And Offset", ["UV", "Tiling", "Offset"], ["Out"], (60, 90, 130))
            st = R.node(d, 640, 660, 410, "Sample Texture 2D", ["Texture", "UV"], ["RGBA"], (60, 90, 130))
            d.text((50, 650), "(0.1, 0)", font=R.FPIN, fill=(63, 208, 255))
            R.wire(d, tm["out:Time"], m["in:A"], e((t - 0.3) / 0.6))
            R.wire(d, sp["out:Out"], m["in:B"], e((t - 0.8) / 0.6), (240, 220, 120))
            R.wire(d, m["out:Out"], to["in:Offset"], e((t - 1.4) / 0.7))
            R.wire(d, to["out:Out"], (st["in:UV"][0], st["in:UV"][1]), e((t - 2.0) / 0.7), (63, 208, 255))
        paste(im, swatch("lava" if ue else "water", t, 380), 350, 980)
    elif sc == 3:
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        R.node(d, 290, 430, 500, "Tiling And Offset", ["UV", "Tiling", "Offset"], ["Out"], (60, 90, 130))
        paste(im, swatch("water", t, 420), 330, 860)
    elif sc == 5:
        R.tag(d, "PRO TIP: LAYER IT")
        s1 = swatch("water", t, 300, speed=(0.08, 0.02)); s2 = swatch("water", t + 3, 300, speed=(-0.05, 0.07))
        paste(im, s1, 90, 330); paste(im, s2, 690, 330); d = ImageDraw.Draw(im)
        R.text_c(d, W / 2, 440, "+", R.FBIG, fill=(63, 208, 255))
        d.text((150, 650), "Layer A", font=R.font(R.F_SEMI, 40), fill=(170, 175, 190))
        d.text((750, 650), "Layer B", font=R.font(R.F_SEMI, 40), fill=(170, 175, 190))
        paste(im, swatch("water", t, 620, layered=True), 230, 760)
    elif sc == 6:
        paste(im, swatch("lava", t, 560), 260, 380); d = ImageDraw.Draw(im)
        R.text_c(d, W / 2, 1050, "FOLLOW", R.FBIG)
        R.text_c(d, W / 2, 1165, "daily Unity + Unreal tech-art tips", R.font(R.F_SEMI, 46), fill=(63, 208, 255))
    d = ImageDraw.Draw(im)
    R.caption(d, LINES[sc])
    return im.convert("RGB")

def render_scene(sc, out):
    t0 = STARTS[sc]; t1 = STARTS[sc + 1] if sc < len(DURS) - 1 else END
    n = round(t1 * FPS) - round(t0 * FPS)
    tmp = out.replace(".mp4", ".tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(sc, (round(t0 * FPS) + i) / FPS - t0).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    else: raise SystemExit("fail " + out)

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        ims = [frame(sc, 2.5).resize((360, 640)) for sc in range(7)]
        c = Image.new("RGB", (360 * 4, 640 * 2))
        for i, x in enumerate(ims): c.paste(x, ((i % 4) * 360, (i // 4) * 640))
        c.save("/home/claude/day1/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day1/t{sc}.mp4")
