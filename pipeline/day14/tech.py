import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day14/tech_durs.json"))
LINES = json.load(open("/home/claude/day14/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
from PIL import ImageFilter
SS = 520
rng = np.random.default_rng(3)
TREES = [(float(x), float(y), float(rng.random())) for y in np.linspace(150, 470, 5) for x in np.linspace(40, 480, 6) + rng.uniform(-20, 20, 6)]
def forest(var=0.0, spread=1.0, mask=False, n=None):
    im = Image.new("RGBA", (SS, SS), (150, 205, 245, 255)); d = ImageDraw.Draw(im)
    d.rectangle([0, 200, SS, SS], fill=(120, 170, 90))
    for k, (x, y, r) in enumerate(sorted(TREES, key=lambda q: q[1])):
        if n is not None and k >= n: break
        s = 0.5 + y / SS
        a, b = np.array([40, 120, 50]), np.array([40 + 140 * spread, 120 + 60 * spread, 50 - 10 * spread])
        c = a + (b - a) * (r * var)
        if mask: c = np.array([255, 255, 255]) * r
        c = tuple(int(v) for v in np.clip(c, 0, 255))
        d.rectangle([x - 6 * s, y - 20 * s, x + 6 * s, y + 10 * s], fill=(110, 75, 45))
        for j in range(3):
            w = (42 - j * 10) * s; h = y - 20 * s - j * 26 * s
            d.polygon([(x - w, h), (x + w, h), (x, h - 46 * s)], fill=c, outline=(20, 40, 20))
        if mask: d.text((x - 12, y + 8 * s), f"{r:.1f}", fill=(255, 220, 60))
    return im

def put(im, img, size, x, y, col=(63, 208, 255)):
    s = img.resize((size, size), Image.BILINEAR); im.alpha_composite(s, (x, y))
    ImageDraw.Draw(im).rectangle([x, y, x + size, y + size], outline=col, width=5)

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "COLOR VARIATION", R.font(R.F_BOLD, 92))
        R.text_c(d, W / 2, 405, "every instance looks different", R.font(R.F_BOLD, 50), fill=(63, 208, 255))
        put(im, forest(0), 440, 70, 560, (170, 175, 190)); put(im, forest(e(t / 2.0)), 440, 570, 560); d = ImageDraw.Draw(im)
        d.text((190, 1020), "copies", font=R.font(R.F_SEMI, 44), fill=(170, 175, 190)); d.text((700, 1020), "varied", font=R.font(R.F_SEMI, 44), fill=(63, 208, 255))
    elif sc in (1, 2, 3):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        pr = R.node(d, 20, 300, 330, "PerInstanceRandom", [], ["Out"], (60, 90, 130))
        if sc >= 2:
            lp = R.node(d, 400, 300, 340, "Lerp", ["A  green 1", "B  green 2", "Alpha"], ["Out"], (60, 60, 70))
            ma = R.node(d, 780, 300, 280, "M_Tree", ["Base Color"], [], (110, 70, 40))
            R.wire(d, pr["out:Out"], lp["in:Alpha"], e((t - 0.3) / 0.6) if sc == 2 else 1, (63, 208, 255))
            R.wire(d, lp["out:Out"], ma["in:Base Color"], e((t - 1.0) / 0.6) if sc == 2 else 1)
        if sc == 1: put(im, forest(mask=True), 560, 260, 640, (255, 200, 60))
        elif sc == 2: put(im, forest(e((t - 1.0) / 1.2)), 560, 260, 640)
        else:
            put(im, forest(1.0, n=int(min(30, t * 9))), 560, 260, 640); d = ImageDraw.Draw(im)
            R.text_c(d, W / 2, 1250, "Foliage tool + instances", R.font(R.F_BOLD, 48), fill=(255, 200, 60))
    elif sc in (4, 5):
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        ob = R.node(d, 20, 300, 260, "Object", [], ["Position", "Scale"], (60, 90, 130))
        if sc == 5:
            rr = R.node(d, 320, 300, 280, "Random Range", ["Seed", "Min", "Max"], ["Out"], (60, 60, 70))
            lp = R.node(d, 640, 300, 180, "Lerp", ["A", "B", "T"], ["Out"], (60, 60, 70))
            fo = R.node(d, 860, 300, 200, "Fragment", ["Base Color"], [], (110, 70, 40))
            R.wire(d, ob["out:Position"], rr["in:Seed"], e((t - 0.2) / 0.5), (255, 200, 60))
            R.wire(d, rr["out:Out"], lp["in:T"], e((t - 0.8) / 0.5))
            R.wire(d, lp["out:Out"], fo["in:Base Color"], e((t - 1.4) / 0.5), (63, 208, 255))
            put(im, forest(e((t - 1.6) / 1.0)), 560, 260, 700)
        else:
            put(im, forest(0), 560, 260, 640, (170, 175, 190))
    elif sc == 6:
        R.tag(d, "PRO TIP: SUBTLE", (255, 180, 80))
        put(im, forest(1.0, spread=2.2), 420, 60, 560, (255, 140, 120)); put(im, forest(1.0, spread=0.6), 420, 600, 560, (120, 230, 120)); d = ImageDraw.Draw(im)
        d.text((150, 1010), "too much", font=R.font(R.F_SEMI, 42), fill=(255, 140, 120)); d.text((700, 1010), "natural", font=R.font(R.F_SEMI, 42), fill=(120, 230, 120))
    else:
        put(im, forest(1.0, spread=0.7), 480, 300, 380); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day14/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day14/t{sc}.mp4")
