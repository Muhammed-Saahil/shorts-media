import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day13/tech_durs.json"))
LINES = json.load(open("/home/claude/day13/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
from PIL import ImageFilter
SS = 520
yy_, xx_ = np.mgrid[0:SS, 0:SS].astype(np.float32)
row = np.floor(yy_ / 40)
BG = np.where(((np.floor(xx_ / 40) + row) % 2)[..., None] > 0, np.array([235, 235, 240]), np.array([60, 70, 90])).astype(np.float32)
for k, c in enumerate([(240, 80, 80), (80, 200, 120), (80, 150, 250)]):
    m = (np.abs(xx_ - (130 + k * 130)) < 22); BG[m] = c
X = (xx_ - SS / 2) / (SS * 0.36); Y = (yy_ - SS / 2) / (SS * 0.36); R2 = X ** 2 + Y ** 2
INS = R2 < 1; NZ = np.sqrt(np.clip(1 - R2, 0, 1))

def glass(t, ior=1.33, ripple=0.0, on=True, transparent_only=False):
    k = (ior - 1.0) * 0.55
    rx = ripple * 0.045 * np.sin(yy_ * 0.08 + t * 4) ; ry = ripple * 0.045 * np.cos(xx_ * 0.08 + t * 3.3)
    dx = (-X * k * (1 - NZ) * 2.2 + rx) * SS * 0.36; dy = (-Y * k * (1 - NZ) * 2.2 + ry) * SS * 0.36
    if transparent_only or not on: dx = dy = 0 * X
    sx = np.clip(xx_ + dx, 0, SS - 1).astype(int); sy = np.clip(yy_ + dy, 0, SS - 1).astype(int)
    out = BG.copy(); ref = BG[sy, sx] * 0.92 + np.array([20, 30, 40])
    out[INS] = ref[INS]
    spec = np.clip((X + 0.45) ** 2 + (Y + 0.45) ** 2, 0, 1); hl = (spec < 0.03) & INS
    out[hl] = 255
    rim = INS & (R2 > 0.93); out[rim] = out[rim] * 0.6 + 100
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert("RGBA")

def put(im, img, size, x, y, col=(63, 208, 255)):
    s = img.resize((size, size), Image.BILINEAR); im.alpha_composite(s, (x, y))
    ImageDraw.Draw(im).rectangle([x, y, x + size, y + size], outline=col, width=5)

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "REFRACTION", R.font(R.F_BOLD, 108))
        R.text_c(d, W / 2, 405, "glass that bends the world", R.font(R.F_BOLD, 52), fill=(63, 208, 255))
        put(im, glass(t, on=False), 440, 70, 560, (170, 175, 190)); put(im, glass(t, ior=1.33 + 0.15 * math.sin(t * 2)), 440, 570, 560); d = ImageDraw.Draw(im)
        d.text((150, 1020), "see-through", font=R.font(R.F_SEMI, 44), fill=(170, 175, 190)); d.text((690, 1020), "refracted", font=R.font(R.F_SEMI, 44), fill=(63, 208, 255))
    elif sc in (1, 2, 3):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        if sc == 1:
            d.rounded_rectangle([40, 300, 1040, 540], 20, fill=(30, 34, 46), outline=(80, 90, 110), width=3)
            d.text((70, 330), "Blend Mode", font=R.font(R.F_SEMI, 44), fill=(170, 175, 190)); d.text((620, 330), "Translucent", font=R.font(R.F_BOLD, 44), fill=(255, 200, 60))
            d.text((70, 430), "Lighting Mode", font=R.font(R.F_SEMI, 44), fill=(170, 175, 190)); d.text((420, 430), "Surface Translucency Volume", font=R.font(R.F_BOLD, 36), fill=(255, 200, 60))
            put(im, glass(t, on=False), 560, 260, 640)
        else:
            cn = R.node(d, 20, 300, 260, "Constant  1.33", [], ["Out"], (60, 90, 130))
            ma = R.node(d, 660, 300, 400, "M_Glass", ["Base Color", "Normal", "Refraction"], [], (110, 70, 40))
            R.wire(d, cn["out:Out"], ma["in:Refraction"], e((t - 0.3) / 0.6) if sc == 2 else 1, (63, 208, 255))
            if sc == 3:
                nm = R.node(d, 20, 520, 380, "Texture Sample (Normal)", ["UVs"], ["RGB"], (60, 90, 130))
                R.wire(d, nm["out:RGB"], ma["in:Normal"], e((t - 0.3) / 0.6), (180, 140, 255))
            if sc == 2: d.text((300, 560), "Refraction Method: Index of Refraction", font=R.font(R.F_SEMI, 34), fill=(255, 200, 60))
            put(im, glass(t, ior=1.33 if sc == 3 else 1.0 + 0.33 * e((t - 0.8) / 0.8), ripple=e((t - 0.8) / 0.8) if sc == 3 else 0), 560, 260, 680)
    elif sc in (4, 5):
        R.tag(d, "UNITY URP SHADER GRAPH", (63, 208, 255))
        if sc == 4:
            d.rounded_rectangle([40, 300, 1040, 540], 20, fill=(30, 34, 46), outline=(80, 90, 110), width=3)
            d.text((70, 330), "URP Asset: Opaque Texture", font=R.font(R.F_SEMI, 42), fill=(170, 175, 190)); d.text((860, 330), "ON", font=R.font(R.F_BOLD, 44), fill=(120, 230, 120))
            d.text((70, 430), "Surface Type", font=R.font(R.F_SEMI, 42), fill=(170, 175, 190)); d.text((690, 430), "Transparent", font=R.font(R.F_BOLD, 44), fill=(255, 200, 60))
            put(im, glass(t, on=False), 560, 260, 640)
        else:
            sp = R.node(d, 20, 300, 280, "Screen Position", [], ["Out"], (60, 90, 130))
            nm = R.node(d, 20, 470, 280, "Normal (offset)", [], ["Out"], (60, 90, 130))
            ad = R.node(d, 330, 300, 200, "Add", ["A", "B"], ["Out"], (60, 60, 70))
            sc_ = R.node(d, 560, 300, 230, "Scene Color", ["UV"], ["Out"], (60, 60, 70))
            fo = R.node(d, 820, 300, 240, "Fragment", ["Base Color"], [], (110, 70, 40))
            R.wire(d, sp["out:Out"], ad["in:A"], e((t - 0.2) / 0.5)); R.wire(d, nm["out:Out"], ad["in:B"], e((t - 0.6) / 0.5), (180, 140, 255))
            R.wire(d, ad["out:Out"], sc_["in:UV"], e((t - 1.1) / 0.5)); R.wire(d, sc_["out:Out"], fo["in:Base Color"], e((t - 1.6) / 0.5), (63, 208, 255))
            put(im, glass(t, ior=1.33, ripple=0.6, on=t > 2.0), 560, 260, 680)
    elif sc == 6:
        R.tag(d, "PRO TIP: SMALL OBJECTS", (255, 180, 80))
        put(im, glass(t, ior=1.4, ripple=0.3), 640, 220, 420); d = ImageDraw.Draw(im)
        R.text_c(d, W / 2, 1120, "glasses, jars, gems", R.font(R.F_SEMI, 48), fill=(255, 180, 80))
    else:
        put(im, glass(t, ior=1.33 + 0.15 * math.sin(t * 2), ripple=0.4), 480, 300, 380); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day13/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day13/t{sc}.mp4")
