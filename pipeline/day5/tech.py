import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day5/tech_durs.json"))
LINES = json.load(open("/home/claude/day5/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
N = 400
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N
f = np.fft.fftfreq(N); fx, fy = np.meshgrid(f, f)
amp = 1.0 / np.maximum(np.sqrt(fx**2 + fy**2), 1.0 / N) ** 2.4
NZ = np.real(np.fft.ifft2(amp * np.exp(2j * np.pi * np.random.default_rng(5).random((N, N)))))
NZ = (NZ - NZ.min()) / (NZ.max() - NZ.min())
HGT = np.clip(1.15 - 2.2 * np.sqrt((xx - 0.5) ** 2 + (yy - 0.5) ** 2) + (NZ - 0.5) * 0.5, 0, 1)  # island heightmap
gx, gy = np.gradient(HGT); LIGHT = np.clip(0.6 + (gx - gy) * 18, 0.3, 1.2)

def island(level, fade, t, soft=True, mask_view=False):
    depth = level - HGT
    sand = np.array([0.93, 0.82, 0.58]); grass = np.array([0.35, 0.65, 0.3])
    g = np.where((HGT > level + 0.08)[..., None], grass, sand) * LIGHT[..., None]
    if soft: a = np.clip(depth / max(fade, 1e-4), 0, 1) * 0.85
    else: a = (depth > 0) * 0.85
    if mask_view:
        col = np.repeat(np.clip(depth / max(fade, 1e-4), 0, 1)[..., None], 3, -1)
    else:
        wc = np.array([0.1, 0.45, 0.75]) + 0.05 * math.sin(t * 2)
        col = g * (1 - a[..., None]) + wc * a[..., None]
        foam = (depth > 0) & (depth < 0.02 + 0.01 * math.sin(t * 3))
        if soft: col[foam] = col[foam] * 0.6 + 0.4
    return Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

def put(im, img, size, x, y):
    s = img.resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, size - 1, size - 1], 30, fill=255); s.putalpha(m)
    im.alpha_composite(s, (x, y)); ImageDraw.Draw(im).rounded_rectangle([x, y, x + size, y + size], 30, outline=(63, 208, 255), width=4)

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    lvl = 0.42 + 0.02 * math.sin(t * 1.2)
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "SOFT SHORELINES", R.font(R.F_BOLD, 92))
        R.text_c(d, W / 2, 400, "with depth fade", R.FMID, fill=(63, 208, 255))
        put(im, island(lvl, 0.12, t, soft=False), 450, 60, 540); put(im, island(lvl, 0.12, t), 450, 570, 540); d = ImageDraw.Draw(im)
        d.text((180, 1010), "hard edge", font=R.font(R.F_SEMI, 44), fill=(255, 120, 120))
        d.text((660, 1010), "depth fade", font=R.font(R.F_SEMI, 44), fill=(120, 230, 120))
    elif sc in (1, 2, 3):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        op = R.node(d, 20, 330, 280, "Opacity", [], ["0.85"], (90, 90, 50))
        fdn = R.node(d, 20, 490, 280, "Fade Distance", [], ["200"], (90, 90, 50))
        df = R.node(d, 360, 380, 330, "DepthFade", ["Opacity", "FadeDistance"], ["Out"], (60, 90, 130))
        o = R.node(d, 740, 400, 320, "Material Output", ["Base Color", "Opacity"], [], (50, 50, 55))
        if sc == 1:
            d.rounded_rectangle([740, 600, 1060, 680], 14, fill=(20, 26, 40), outline=(63, 208, 255), width=3)
            d.text((760, 618), "Translucent", font=R.font(R.F_BOLD, 38), fill=(63, 208, 255))
        k = 1 if sc > 2 else (e((t - 0.3) / 0.6) if sc == 2 else 0)
        R.wire(d, op["out:0.85"], df["in:Opacity"], k, (240, 220, 120)); R.wire(d, fdn["out:200"], df["in:FadeDistance"], k, (240, 220, 120))
        R.wire(d, df["out:Out"], o["in:Opacity"], 1 if sc > 2 else (e((t - 1.0) / 0.7) if sc == 2 else 0), (63, 208, 255))
        fade = 0.02 + 0.16 * (0.5 + 0.5 * math.sin(t * 1.1)) if sc == 3 else 0.12
        put(im, island(lvl, fade, t, soft=sc > 1), 560, 260, 760); d = ImageDraw.Draw(im)
        if sc == 3: R.text_c(d, W / 2, 1340, f"Fade Distance  {fade * 1000:.0f}", R.font(R.F_BOLD, 50))
    elif sc in (4, 5):
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        sd = R.node(d, 20, 320, 320, "Scene Depth (Eye)", [], ["Out"], (60, 90, 130))
        sp = R.node(d, 20, 470, 320, "Screen Pos (Raw)", [], ["W"], (60, 90, 130))
        sb = R.node(d, 390, 380, 230, "Subtract", ["A", "B"], ["Out"], (60, 60, 70))
        if sc == 4:
            R.wire(d, sd["out:Out"], sb["in:A"], e((t - 0.3) / 0.6)); R.wire(d, sp["out:W"], sb["in:B"], e((t - 0.9) / 0.6))
            put(im, island(lvl, 0.12, t, mask_view=True), 520, 280, 740)
        else:
            dv = R.node(d, 390, 580, 230, "Divide", ["A", "B"], ["Out"], (60, 60, 70))
            sa = R.node(d, 660, 580, 210, "Saturate", ["In"], ["Out"], (60, 60, 70))
            fr = R.node(d, 700, 330, 360, "Fragment", ["Base Color", "Alpha"], [], (50, 50, 55))
            R.wire(d, sd["out:Out"], sb["in:A"], 1); R.wire(d, sp["out:W"], sb["in:B"], 1)
            R.wire(d, sb["out:Out"], dv["in:A"], e((t - 0.2) / 0.5)); R.wire(d, dv["out:Out"], sa["in:In"], e((t - 0.7) / 0.5))
            R.wire(d, sa["out:Out"], fr["in:Alpha"], e((t - 1.2) / 0.6), (63, 208, 255))
            put(im, island(lvl, 0.12, t), 480, 300, 840)
    elif sc == 6:
        R.tag(d, "PRO TIP: URP ASSET", (255, 180, 80))
        d.rounded_rectangle([140, 420, 940, 700], 18, fill=(26, 29, 38), outline=(70, 76, 92), width=2)
        d.text((180, 450), "URP Asset  >  Rendering", font=R.font(R.F_BOLD, 42), fill=(255, 255, 255))
        d.text((180, 580), "Depth Texture", font=R.font(R.F_SEMI, 46), fill=(190, 195, 210))
        on = (t % 3.0) > 1.0
        d.rounded_rectangle([780, 570, 850, 640], 10, fill=(63, 208, 255) if on else (14, 16, 22), outline=(120, 125, 140), width=4)
        if on: d.line([(792, 605), (810, 625), (840, 585)], fill=(10, 12, 18), width=8)
        put(im, island(lvl, 0.12, t, soft=on), 480, 300, 800)
    else:
        put(im, island(lvl, 0.12, t), 520, 280, 380); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day5/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day5/t{sc}.mp4")
