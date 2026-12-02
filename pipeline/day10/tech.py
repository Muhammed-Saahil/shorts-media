import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day10/tech_durs.json"))
LINES = json.load(open("/home/claude/day10/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
from PIL import ImageFilter
SS = 520
FACETS = [((260, 20), (350, 200), (260, 500), (170, 200)), ((260, 20), (350, 200), (400, 160)), ((260, 20), (170, 200), (120, 160)),
          ((170, 200), (120, 160), (150, 380), (260, 500)), ((350, 200), (400, 160), (370, 380), (260, 500))]
SHADE = [1.0, 0.75, 0.6, 0.45, 0.8]

def crystal(t, glow=1.0, col=(80, 200, 255), off=0.0, speed=2.0, mode="pulse"):
    if mode == "pulse": g = (0.12 + 0.88 * (0.5 + 0.5 * math.sin((t + off) * speed))) * glow
    else: g = glow
    im = Image.new("RGBA", (SS, SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for f, sh in zip(FACETS, SHADE):
        c = tuple(int(min(255, cc * (0.25 + 0.35 * sh) + 255 * 0.75 * g * sh * cc / 255 + 60 * g)) for cc in col)
        d.polygon(f, fill=c + (255,), outline=(20, 30, 50, 255))
    if g > 0.02:
        halo = Image.new("RGBA", (SS, SS), (0, 0, 0, 0)); hd = ImageDraw.Draw(halo)
        hd.ellipse([60, 60, 460, 460], fill=col + (int(170 * g),)); halo = halo.filter(ImageFilter.GaussianBlur(60))
        out = Image.new("RGBA", (SS, SS), (0, 0, 0, 0)); out.alpha_composite(halo); out.alpha_composite(im); im = out
    return im

def put(im, img, size, x, y):
    s = img.resize((size, size), Image.BILINEAR); im.alpha_composite(s, (x, y))

def graph(d, x, y, w, h, fn, col, lo=-1.1, hi=1.1, t=0.0):
    d.rounded_rectangle([x, y, x + w, y + h], 18, fill=(22, 26, 36), outline=(70, 80, 100), width=3)
    for v in (0.0, 1.0, -1.0):
        if lo <= v <= hi:
            yy = y + h - (v - lo) / (hi - lo) * h; d.line([(x + 10, yy), (x + w - 10, yy)], fill=(60, 66, 80), width=2)
            d.text((x + w + 10, yy - 18), f"{v:g}", font=R.font(R.F_SEMI, 30), fill=(150, 155, 170))
    pts = [(x + 10 + k * (w - 20) / 120, y + h - (fn(t - 3 + k * 3 / 120) - lo) / (hi - lo) * h) for k in range(121)]
    d.line(pts, fill=col, width=6)

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    sn = lambda x: math.sin(x * 2.0)
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "PULSING GLOW", R.font(R.F_BOLD, 100))
        R.text_c(d, W / 2, 405, "Time + Sine emissive", R.font(R.F_BOLD, 56), fill=(63, 208, 255))
        put(im, crystal(t, glow=0, mode="flat"), 420, 80, 560); put(im, crystal(t), 420, 580, 560); d = ImageDraw.Draw(im)
        d.text((200, 1010), "static", font=R.font(R.F_SEMI, 44), fill=(170, 175, 190)); d.text((730, 1010), "pulse", font=R.font(R.F_SEMI, 44), fill=(63, 208, 255))
    elif sc in (1, 2, 3):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        tm = R.node(d, 20, 300, 140, "Time", [], ["Out"], (60, 90, 130))
        mu = R.node(d, 190, 300, 200, "Multiply", ["A", "B  2"], ["Out"], (60, 60, 70))
        si = R.node(d, 420, 300, 200, "Sine", ["In"], ["Out"], (60, 60, 70))
        R.wire(d, tm["out:Out"], mu["in:A"], e((t - 0.3) / 0.5) if sc == 1 else 1)
        R.wire(d, mu["out:Out"], si["in:In"], e((t - 1.0) / 0.5) if sc == 1 else 1)
        last = si
        if sc >= 2:
            rm = R.node(d, 650, 300, 410, "ConstantBiasScale", ["In", "Bias 1", "Scale 0.5"], ["Out"], (60, 60, 70))
            R.wire(d, si["out:Out"], rm["in:In"], e((t - 0.3) / 0.6) if sc == 2 else 1); last = rm
        if sc == 3:
            cm = R.node(d, 420, 560, 220, "Multiply", ["A", "B  color"], ["Out"], (60, 60, 70))
            ma = R.node(d, 700, 560, 360, "M_Crystal", ["Base Color", "Emissive Color"], [], (110, 70, 40))
            R.wire(d, last["out:Out"], cm["in:A"], e((t - 0.2) / 0.5))
            R.wire(d, cm["out:Out"], ma["in:Emissive Color"], e((t - 0.8) / 0.5), (63, 208, 255))
            put(im, crystal(t, glow=e((t - 1.2) / 0.8)), 480, 300, 820)
        else:
            lo = -1.1 if sc == 1 else -1.1
            graph(d, 140, 640, 760, 360, sn if sc == 1 else (lambda x: 0.5 + 0.5 * sn(x)), (255, 200, 60) if sc == 1 else (120, 230, 120), t=t)
            if sc == 2: R.text_c(d, W / 2, 1080, "now 0 to 1", R.font(R.F_BOLD, 50), fill=(120, 230, 120))
            else: R.text_c(d, W / 2, 1080, "-1 to 1", R.font(R.F_BOLD, 50), fill=(255, 200, 60))
    elif sc in (4, 5):
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        tm = R.node(d, 20, 300, 260, "Time", [], ["Time", "Sine Time", "Cosine Time"], (60, 90, 130))
        if sc == 5:
            rm = R.node(d, 310, 300, 400, "Remap", ["In", "In Min Max  -1, 1", "Out Min Max  0, 1"], ["Out"], (60, 60, 70))
            mu = R.node(d, 750, 300, 220, "Multiply", ["A", "B"], ["Out"], (60, 60, 70))
            fo = R.node(d, 700, 540, 340, "Fragment", ["Base Color", "Emission"], [], (110, 70, 40))
            R.wire(d, tm["out:Sine Time"], rm["in:In"], e((t - 0.2) / 0.5), (255, 200, 60))
            R.wire(d, rm["out:Out"], mu["in:A"], e((t - 1.0) / 0.5))
            R.wire(d, mu["out:Out"], fo["in:Emission"], e((t - 1.8) / 0.5), (63, 208, 255))
            put(im, crystal(t, glow=e((t - 2.2) / 0.8), col=(120, 255, 150)), 480, 300, 820)
        else:
            d.text((320, 360), "built-in sine wave", font=R.font(R.F_SEMI, 44), fill=(255, 200, 60))
            graph(d, 140, 640, 760, 360, sn, (255, 200, 60), t=t)
    elif sc == 6:
        R.tag(d, "PRO TIP: OFFSET EACH ONE", (255, 180, 80))
        for k in range(3):
            put(im, crystal(t, off=k * 1.1, col=[(80, 200, 255), (200, 120, 255), (255, 140, 90)][k]), 340, 30 + k * 340, 560 + (k % 2) * 120)
        d = ImageDraw.Draw(im); R.text_c(d, W / 2, 1120, "Time + world position", R.font(R.F_SEMI, 48), fill=(255, 180, 80))
    else:
        put(im, crystal(t), 480, 300, 400); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day10/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day10/t{sc}.mp4")
