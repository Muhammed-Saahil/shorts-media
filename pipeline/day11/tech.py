import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day11/tech_durs.json"))
LINES = json.load(open("/home/claude/day11/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
from PIL import ImageFilter
SS = 520
yy_, xx_ = np.mgrid[0:SS, 0:SS].astype(np.float32)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16 + 1 / 32
CELL = 10
TH = BAYER[(yy_ // CELL).astype(int) % 4, (xx_ // CELL).astype(int) % 4]

def pillar(t, fade=1.0, dither=True, scale=1.0):
    X = (xx_ - SS / 2) / (SS / 2 * 0.42 * scale); inside = np.abs(X) < 1
    top = SS / 2 - SS * 0.45 * scale; bot = SS / 2 + SS * 0.45 * scale
    inside &= (yy_ > top) & (yy_ < bot)
    nz = np.sqrt(np.clip(1 - X ** 2, 0, 1)); lam = np.clip(-0.55 * X + 0.8 * nz, 0, 1)
    v = (yy_ - top) / max(bot - top, 1); u = np.arcsin(np.clip(X, -1, 1)) / 3.1416 + 0.5
    brick = ((np.floor(v * 10) + np.floor(u * 4 + (np.floor(v * 10) % 2) * 0.5)) % 2)
    col = np.where(brick[..., None] > 0, np.array([0.78, 0.6, 0.45]), np.array([0.7, 0.52, 0.4])) * (0.25 + 0.85 * lam)[..., None]
    if dither: keep = fade > TH
    else: keep = np.ones_like(TH, bool)
    a = (inside & keep).astype(np.float32)
    if not dither: a = a * fade
    return Image.fromarray((np.dstack([np.clip(col, 0, 1), a]) * 255).astype(np.uint8), "RGBA")

def put(im, img, size, x, y):
    s = img.resize((size, size), Image.NEAREST); im.alpha_composite(s, (x, y))

def cam(d, x, y, s=1.0, col=(63, 208, 255)):
    d.rounded_rectangle([x - 50 * s, y - 32 * s, x + 50 * s, y + 32 * s], 10, fill=(40, 50, 70), outline=col, width=4)
    d.polygon([(x + 50 * s, y - 15 * s), (x + 85 * s, y - 32 * s), (x + 85 * s, y + 32 * s), (x + 50 * s, y + 15 * s)], fill=(40, 50, 70), outline=col)

def approach(t):
    p = 0.5 + 0.5 * math.sin(t * 1.2)
    return p, float(np.clip((1 - p) / 0.6, 0.15, 1))

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    p, fd = approach(t)
    def near_view(x, y, size):
        put(im, pillar(t, fade=fd, scale=0.85 + 0.3 * p), size, x, y)
        dd = ImageDraw.Draw(im); cam(dd, x - 20 + 0, y + size + 60, 0.9)
        dd.text((x + 120, y + size + 35), f"distance {(1 - p) * 300:.0f} cm", font=R.font(R.F_SEMI, 40), fill=(170, 175, 190))
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "DITHER FADE", R.font(R.F_BOLD, 104))
        R.text_c(d, W / 2, 405, "fade walls near the camera", R.font(R.F_BOLD, 52), fill=(63, 208, 255))
        put(im, pillar(t, fade=1.0, scale=1.15), 440, 70, 560); put(im, pillar(t, fade=0.35 + 0.3 * math.sin(t * 2), scale=1.15), 440, 570, 560); d = ImageDraw.Draw(im)
        d.text((160, 1020), "blocks view", font=R.font(R.F_SEMI, 44), fill=(170, 175, 190)); d.text((710, 1020), "dithered", font=R.font(R.F_SEMI, 44), fill=(63, 208, 255))
    elif sc in (1, 2, 3):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        cf = R.node(d, 20, 300, 420, "CameraDepthFade", ["Fade Length", "Fade Offset"], ["Result"], (60, 90, 130))
        if sc == 1:
            d.text((480, 330), "Blend Mode: Masked", font=R.font(R.F_SEMI, 44), fill=(255, 200, 60))
        if sc >= 2:
            dt = R.node(d, 470, 300, 420, "DitherTemporalAA", ["Alpha Threshold", "Random"], ["Out"], (60, 60, 70))
            R.wire(d, cf["out:Result"], dt["in:Alpha Threshold"], e((t - 0.3) / 0.6) if sc == 2 else 1, (63, 208, 255))
        if sc == 3:
            ma = R.node(d, 680, 540, 380, "M_Wall", ["Base Color", "Opacity Mask"], [], (110, 70, 40))
            R.wire(d, dt["out:Out"], ma["in:Opacity Mask"], e((t - 0.3) / 0.6), (63, 208, 255))
            d.text((40, 560), f"Fade Length {100 + 150 * (0.5 + 0.5 * math.sin(t)):.0f}", font=R.font(R.F_BOLD, 44), fill=(255, 200, 60))
        near_view(260, 720 if sc == 3 else 640, 560)
    elif sc in (4, 5):
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        fo = R.node(d, 640, 300, 420, "Fragment", ["Base Color", "Alpha", "Alpha Clip Threshold"], [], (110, 70, 40))
        if sc == 4:
            d.text((40, 320), "Graph Settings:", font=R.font(R.F_SEMI, 40), fill=(170, 175, 190))
            d.text((40, 375), "Alpha Clipping ON", font=R.font(R.F_BOLD, 44), fill=(255, 200, 60))
            di = R.node(d, 40, 470, 300, "Dither", ["In", "Screen Position"], ["Out"], (60, 60, 70))
        else:
            fv = R.node(d, 20, 300, 260, "Fade (float)", [], ["Out"], (60, 90, 130))
            di = R.node(d, 320, 300, 280, "Dither", ["In", "Screen Position"], ["Out"], (60, 60, 70))
            R.wire(d, fv["out:Out"], di["in:In"], e((t - 0.3) / 0.6))
            R.wire(d, di["out:Out"], fo["in:Alpha Clip Threshold"], e((t - 1.0) / 0.6), (63, 208, 255))
        near_view(260, 700, 560)
    elif sc == 6:
        R.tag(d, "PRO TIP: STILL OPAQUE", (255, 180, 80))
        put(im, pillar(t, fade=0.45, scale=1.1), 420, 60, 560); put(im, pillar(t, fade=0.45, dither=False, scale=1.1), 420, 600, 560); d = ImageDraw.Draw(im)
        d.text((110, 1010), "dither: opaque", font=R.font(R.F_SEMI, 40), fill=(120, 230, 120)); d.text((630, 1010), "translucent", font=R.font(R.F_SEMI, 40), fill=(255, 140, 120))
        R.text_c(d, W / 2, 1100, "no sorting problems", R.font(R.F_SEMI, 46), fill=(255, 180, 80))
    else:
        put(im, pillar(t, fade=0.3 + 0.7 * (0.5 + 0.5 * math.sin(t * 2))), 480, 300, 400); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day11/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day11/t{sc}.mp4")
