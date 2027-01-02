import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day21/tech_durs.json"))
LINES = json.load(open("/home/claude/day21/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
from PIL import ImageFilter
SS = 480
yy, xx = (np.mgrid[0:SS, 0:SS] + 0.5) / SS * 2 - 1
INS = (xx ** 2 + yy ** 2) <= 0.82
NZ = np.sqrt(np.clip(0.82 - xx ** 2 - yy ** 2, 0, None)) / math.sqrt(0.82)
NX, NY = xx / math.sqrt(0.82), -yy / math.sqrt(0.82)
def sphere(steps=0, t=0.0, colpost=False):
    lx, ly, lz = math.cos(t * 0.8) * 0.6, 0.5, 0.62
    n = math.sqrt(lx * lx + ly * ly + lz * lz)
    L = np.clip((NX * lx + NY * ly + NZ * lz) / n, 0, 1)
    if steps: L = np.floor(L * steps) / steps
    base = np.array([1.0, 0.45, 0.25])
    col = L[..., None] * base + 0.12 * base
    if colpost: col = np.floor(col * 4) / 4
    img = np.zeros((SS, SS, 3)) + np.array([0.08, 0.09, 0.12]); img[INS] = col[INS]
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
def put(im, img, size, x, y, col=(63, 208, 255)):
    im.alpha_composite(img.resize((size, size), Image.BILINEAR), (x, y)); ImageDraw.Draw(im).rectangle([x, y, x + size, y + size], outline=col, width=5)

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "TOON SHADING", R.font(R.F_BOLD, 100))
        R.text_c(d, W / 2, 405, "posterize your lighting", R.font(R.F_BOLD, 52), fill=(63, 208, 255))
        put(im, sphere(0, t), 420, 90, 560, (170, 175, 190)); put(im, sphere(3, t), 420, 570, 560); d = ImageDraw.Draw(im)
        d.text((220, 1000), "smooth", font=R.font(R.F_SEMI, 42), fill=(170, 175, 190)); d.text((700, 1000), "toon", font=R.font(R.F_SEMI, 42), fill=(63, 208, 255))
    elif sc in (1, 2, 3, 4):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        mu = R.node(d, 20, 300, 300, "Multiply", ["A  Light", "B  Steps"], ["Out"], (60, 60, 70))
        if sc >= 2:
            fl = R.node(d, 380, 300, 240, "Floor", ["In"], ["Out"], (60, 60, 70))
            R.wire(d, mu["out:Out"], fl["in:In"], e((t - 0.3) / 0.6) if sc == 2 else 1)
        if sc >= 3:
            dv = R.node(d, 680, 300, 360, "Divide", ["A", "B  Steps"], ["Out"], (60, 60, 70))
            R.wire(d, fl["out:Out"], dv["in:A"], e((t - 0.3) / 0.6) if sc == 3 else 1, (63, 208, 255))
        if sc == 1: put(im, sphere(0, t), 560, 260, 700, (170, 175, 190))
        elif sc == 2: put(im, sphere(0, t), 560, 260, 700, (170, 175, 190))
        elif sc == 3: put(im, sphere(3 if t > 1.0 else 0, t), 560, 260, 700)
        else:
            st = [2, 3, 5, 8][int(t / 1.1) % 4]; put(im, sphere(st, t), 560, 260, 700); d = ImageDraw.Draw(im)
            R.text_c(d, W / 2, 1320, f"Steps = {st}", R.font(R.F_BOLD, 56), fill=(255, 200, 60))
    elif sc == 5:
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        li = R.node(d, 20, 300, 300, "Light (N dot L)", [], ["Out"], (60, 90, 130))
        po = R.node(d, 390, 300, 280, "Posterize", ["In", "Steps"], ["Out"], (60, 60, 70))
        fo = R.node(d, 730, 300, 320, "Fragment", ["Base Color"], [], (110, 70, 40))
        R.wire(d, li["out:Out"], po["in:In"], e((t - 0.3) / 0.6))
        R.wire(d, po["out:Out"], fo["in:Base Color"], e((t - 1.0) / 0.6), (63, 208, 255))
        put(im, sphere(3, t), 560, 260, 720)
    elif sc == 6:
        R.tag(d, "PRO TIP: POSTERIZE COLOR", (255, 180, 80))
        put(im, sphere(3, t, colpost=True), 640, 220, 520)
    else:
        put(im, sphere(3, t), 480, 300, 380); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day21/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day21/t{sc}.mp4")
