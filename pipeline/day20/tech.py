import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day20/tech_durs.json"))
LINES = json.load(open("/home/claude/day20/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
from PIL import ImageFilter
SS = 480
yy, xx = (np.mgrid[0:SS, 0:SS] + 0.5) / SS
def pattern(u, v, arms=5):
    dx, dy = u - 0.5, v - 0.5; r = np.sqrt(dx * dx + dy * dy); a = np.arctan2(dy, dx)
    sw = 0.5 + 0.5 * np.sin(a * arms + r * 18)
    ring = np.clip(1 - np.abs(r - 0.38) * 14, 0, 1)
    return sw, r, ring
def rot_uv(ang, cx=0.5, cy=0.5):
    c, s = math.cos(ang), math.sin(ang); u, v = xx - cx, yy - cy
    return c * u - s * v + cx, s * u + c * v + cy
def portal(ang, two=False, off=False):
    cx = 0.0 if off else 0.5
    u, v = rot_uv(ang, cx, cx); sw, r, ring = pattern(u, v)
    if two:
        u2, v2 = rot_uv(-ang * 1.6); sw2, _, _ = pattern(u2, v2, 3); sw = sw * 0.6 + sw2 * 0.5
    fade = np.clip(1 - r * 2.0, 0, 1)[..., None]
    col = np.dstack([0.35 + 0.6 * sw, 0.15 + 0.35 * sw, 0.75 + 0.25 * sw]) * fade
    col += np.dstack([ring * 1.0, ring * 0.8, ring * 0.3])
    return Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
def put(im, img, size, x, y, col=(63, 208, 255)):
    im.alpha_composite(img.resize((size, size), Image.BILINEAR), (x, y)); ImageDraw.Draw(im).rectangle([x, y, x + size, y + size], outline=col, width=5)

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    ang = t * 1.6
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "ROTATE UVs", R.font(R.F_BOLD, 100))
        R.text_c(d, W / 2, 405, "spin anything, no animation", R.font(R.F_BOLD, 52), fill=(63, 208, 255))
        put(im, portal(ang), 640, 220, 500)
    elif sc in (1, 2, 3, 4):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        tc = R.node(d, 20, 300, 300, "TexCoord", [], ["UV"], (60, 90, 130))
        ro = R.node(d, 380, 300, 380, "Rotator", ["Coordinate", "Time"], ["Out"], (60, 60, 70))
        R.wire(d, tc["out:UV"], ro["in:Coordinate"], e((t - 0.4) / 0.6) if sc == 1 else 1)
        if sc >= 2: d.text((390, 500), "Center X 0.5  Y 0.5", font=R.font(R.F_SEMI, 36), fill=(255, 200, 60))
        if sc >= 3: d.text((390, 550), "Speed 0.25" if sc == 3 and int(t / 1.6) % 2 == 0 else ("Speed -0.25" if sc == 3 else "Speed 0.25"), font=R.font(R.F_SEMI, 36), fill=(255, 200, 60))
        if sc >= 4:
            ts = R.node(d, 800, 300, 270, "Texture Sample", ["UVs"], ["RGB"], (60, 90, 130))
            R.wire(d, ro["out:Out"], ts["in:UVs"], e((t - 0.3) / 0.6), (63, 208, 255))
        if sc == 1: put(im, portal(0.0), 560, 260, 720, (170, 175, 190))
        elif sc == 2:
            off = t < 1.8; put(im, portal(ang, off=off), 560, 260, 720); d = ImageDraw.Draw(im)
            d.text((300, 1290), "center 0,0" if off else "center 0.5,0.5", font=R.font(R.F_SEMI, 44), fill=(255, 140, 120) if off else (120, 230, 120))
        elif sc == 3:
            sgn = 1 if int(t / 1.6) % 2 == 0 else -1; put(im, portal(ang * sgn), 560, 260, 720)
        else: put(im, portal(ang), 560, 260, 720)
    elif sc == 5:
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        tm = R.node(d, 20, 300, 260, "Time", [], ["Time"], (60, 90, 130))
        ro = R.node(d, 340, 300, 300, "Rotate", ["UV", "Center", "Rotation"], ["Out"], (60, 60, 70))
        sp = R.node(d, 700, 300, 340, "Sample Texture 2D", ["UV"], ["RGBA"], (60, 90, 130))
        R.wire(d, tm["out:Time"], ro["in:Rotation"], e((t - 0.3) / 0.6), (255, 200, 60))
        R.wire(d, ro["out:Out"], sp["in:UV"], e((t - 1.0) / 0.6), (63, 208, 255))
        put(im, portal(ang), 560, 260, 720)
    elif sc == 6:
        R.tag(d, "PRO TIP: COUNTER-SPIN", (255, 180, 80))
        put(im, portal(ang, two=True), 640, 220, 520)
    else:
        put(im, portal(ang), 480, 300, 380); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day20/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day20/t{sc}.mp4")
