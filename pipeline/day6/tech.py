import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw, ImageFilter

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day6/tech_durs.json"))
LINES = json.load(open("/home/claude/day6/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
C = 128  # cell size
GRID = 4
yy, xx = np.mgrid[0:C, 0:C].astype(np.float32) / C
rng = np.random.default_rng(4)
NZ = [np.clip(np.real(np.fft.ifft2((1.0 / np.maximum(np.hypot(*np.meshgrid(np.fft.fftfreq(C), np.fft.fftfreq(C))), 1.0 / C) ** 1.8) *
          np.exp(2j * np.pi * rng.random((C, C))))), -9, 9) for _ in range(2)]
NZ = [(n - n.min()) / (n.max() - n.min()) for n in NZ]

def flame(k):
    p = k / (GRID * GRID)
    sh = int(p * C)
    n = np.roll(NZ[0], -sh * 2, axis=0) * 0.6 + np.roll(NZ[1], -sh, axis=0) * 0.4
    shape = np.clip(1 - (np.abs(xx - 0.5) * 2.4) ** 1.6 - (1 - yy) ** 1.2 * 0.9, 0, 1)
    v = np.clip(shape * 1.6 - (1 - n) * 0.9, 0, 1)
    r = np.clip(v * 3, 0, 1); g = np.clip(v * 2 - 0.5, 0, 1); b = np.clip(v * 3 - 2.2, 0, 1)
    a = np.clip(v * 4, 0, 1)
    return np.dstack([r, g, b, a])

FR = [flame(k) for k in range(GRID * GRID)]
SHEET = np.zeros((C * GRID, C * GRID, 4), np.float32)
for k, f in enumerate(FR):
    r, c = divmod(k, GRID); SHEET[r * C:(r + 1) * C, c * C:(c + 1) * C] = f
def to_img(a, bg=(0.04, 0.05, 0.08)):
    rgb = a[..., :3] * a[..., 3:4] + np.array(bg) * (1 - a[..., 3:4])
    return Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
SHEET_IMG = to_img(SHEET)

def sheet(im, x, y, size, cur=None):
    s = SHEET_IMG.resize((size, size), Image.LANCZOS); im.alpha_composite(s, (x, y)); d = ImageDraw.Draw(im)
    step = size / GRID
    for i in range(1, GRID): d.line([(x + i * step, y), (x + i * step, y + size)], fill=(63, 208, 255), width=2); d.line([(x, y + i * step), (x + size, y + i * step)], fill=(63, 208, 255), width=2)
    d.rectangle([x, y, x + size, y + size], outline=(63, 208, 255), width=4)
    if cur is not None:
        r, c = divmod(cur, GRID); d.rectangle([x + c * step, y + r * step, x + (c + 1) * step, y + (r + 1) * step], outline=(255, 200, 60), width=8)

def anim(im, x, y, size, frame_i, label=None):
    f = to_img(FR[frame_i % (GRID * GRID)]).resize((size, size), Image.LANCZOS)
    im.alpha_composite(f, (x, y)); d = ImageDraw.Draw(im); d.rounded_rectangle([x, y, x + size, y + size], 24, outline=(255, 140, 50), width=5)
    if label: R.text_c(d, x + size / 2, y + size + 20, label, R.font(R.F_SEMI, 44), fill=(255, 180, 80))

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    fi = int(t * 12)
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "FLIPBOOK FIRE", R.font(R.F_BOLD, 96))
        R.text_c(d, W / 2, 400, "16 frames, 1 texture", R.FMID, fill=(255, 150, 50))
        anim(im, 240, 540, 600, fi)
    elif sc == 1:
        R.tag(d, "THE SPRITE SHEET")
        sheet(im, 190, 420, 700, cur=fi % 16)
        d = ImageDraw.Draw(im); R.text_c(d, W / 2, 1160, f"frame {fi % 16 + 1} / 16", R.font(R.F_BOLD, 52), fill=(255, 200, 60))
    elif sc in (2, 3):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        tx = R.node(d, 20, 320, 290, "Texture Object", [], ["Tex"], (60, 90, 130))
        ph = R.node(d, 20, 480, 290, "Frac(Time)", [], ["Out"], (90, 90, 50))
        fb = R.node(d, 340, 320, 470, "Flipbook", ["Animation Phase", "Number of Rows", "Number of Columns", "Texture"], ["Result"], (60, 60, 70))
        o = R.node(d, 830, 560, 230, "Output", ["Emissive"], [], (50, 50, 55))
        R.wire(d, tx["out:Tex"], fb["in:Texture"], e((t - 0.3) / 0.6) if sc == 2 else 1)
        R.wire(d, fb["out:Result"], o["in:Emissive"], e((t - 1.0) / 0.6) if sc == 2 else 1, (63, 208, 255))
        d.text((360, 660), "Rows 4   Columns 4", font=R.font(R.F_SEMI, 38), fill=(255, 200, 60))
        if sc == 3: R.wire(d, ph["out:Out"], fb["in:Animation Phase"], e((t - 0.3) / 0.6), (240, 220, 120))
        if sc == 3:
            p = (t * 0.75) % 1.0
            d.rounded_rectangle([140, 760, 940, 780], 10, fill=(50, 56, 70)); d.rounded_rectangle([140, 760, 140 + 800 * p, 780], 10, fill=(255, 140, 50))
            R.text_c(d, W / 2, 800, f"phase {p:.2f}", R.font(R.F_BOLD, 44))
            anim(im, 340, 900, 400, int(p * 16))
        else:
            anim(im, 340, 800, 400, fi)
    elif sc in (4, 5):
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        tm = R.node(d, 20, 320, 260, "Time", [], ["Time"], (90, 90, 50))
        fb = R.node(d, 320, 320, 330, "Flipbook", ["UV", "Width", "Height", "Tile"], ["Out"], (60, 90, 130))
        st = R.node(d, 690, 320, 370, "Sample Texture 2D", ["Texture", "UV"], ["RGBA"], (60, 90, 130))
        d.text((330, 630), "Width 4   Height 4", font=R.font(R.F_SEMI, 38), fill=(255, 200, 60))
        if sc == 5:
            R.wire(d, tm["out:Time"], fb["in:Tile"], e((t - 0.3) / 0.6), (240, 220, 120))
            R.wire(d, fb["out:Out"], st["in:UV"], e((t - 1.0) / 0.6), (63, 208, 255))
        sheet(im, 100, 760, 420, cur=fi % 16 if sc == 5 else 0); anim(im, 600, 760, 420, fi if sc == 5 else 0)
    elif sc == 6:
        R.tag(d, "PRO TIP: FRAME RATE")
        anim(im, 80, 480, 420, int(t * 4), "Time x 4"); anim(im, 580, 480, 420, int(t * 12), "Time x 12")
    else:
        anim(im, 290, 380, 500, fi); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day6/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day6/t{sc}.mp4")
