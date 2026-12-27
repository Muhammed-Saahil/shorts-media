import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day15/tech_durs.json"))
LINES = json.load(open("/home/claude/day15/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
from PIL import ImageFilter
SS = 520
yy_, xx_ = np.mgrid[0:SS, 0:SS].astype(np.float32)
rng = np.random.default_rng(5)
def vn(n): return np.asarray(Image.fromarray((rng.random((n, n)) * 255).astype(np.uint8)).resize((SS, SS), Image.BICUBIC), np.float32) / 255
PANEL = ((np.floor(xx_ / 130) + np.floor(yy_ / 130)) % 2)
AO = np.clip(0.55 + 0.45 * vn(10) - 0.5 * (((xx_ % 130) < 8) | ((yy_ % 130) < 8)), 0, 1)
RO = np.clip(0.3 + 0.5 * vn(30) * (PANEL * 0.7 + 0.3), 0, 1)
ME = (PANEL > 0).astype(np.float32) * np.clip(0.9 - 0.4 * vn(18), 0, 1)
def gray(a, col=(255, 255, 255)):
    c = np.array(col, np.float32) / 255
    return Image.fromarray((np.clip(a[..., None] * c, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
def packed(k=1.0):
    return Image.fromarray((np.dstack([AO, RO * k, ME * k]) * 255).astype(np.uint8)).convert("RGBA")
X = (xx_ - SS / 2) / (SS * 0.42); Y = (yy_ - SS / 2) / (SS * 0.42); R2 = X ** 2 + Y ** 2; NZ = np.sqrt(np.clip(1 - R2, 0, 1))
def ball(on=1.0, srgb_bug=False):
    u = ((np.arctan2(X, NZ) / 3.1416 + 0.5) * SS * 0.999).astype(int) % SS; v = ((Y * 0.5 + 0.5) * SS * 0.999).astype(int).clip(0, SS - 1)
    ao, ro, me = AO[v, u], RO[v, u], ME[v, u]
    if srgb_bug: ro = ro ** 2.2; me = me ** 0.45
    ro = 1 - (1 - ro) * on; me = me * on; ao = 1 - (1 - ao) * on
    base = np.array([0.75, 0.6, 0.45]); lam = 0.3 + 0.9 * np.clip(-0.5 * X - 0.55 * Y + 0.7 * NZ, 0, 1)
    rx, ry = -X, -Y; spec = np.clip(1 - ((X + 0.35) ** 2 + (Y + 0.4) ** 2) / (0.02 + 0.25 * ro), 0, 1) ** 2
    env = 0.5 + 0.5 * np.sin(Y * 6 + X * 2)
    diff = base * (1 - me[..., None]) * lam[..., None] * ao[..., None]
    refl = (np.array([0.8, 0.82, 0.86]) * env[..., None] * 0.6 + spec[..., None]) * (me[..., None] * 0.9 + 0.1 * (1 - ro[..., None]))
    col = np.clip(diff + refl * ao[..., None], 0, 1)
    a = (R2 < 1).astype(np.float32)
    return Image.fromarray((np.dstack([col, a]) * 255).astype(np.uint8), "RGBA")

def put(im, img, size, x, y, col=(63, 208, 255), frame=True):
    s = img.resize((size, size), Image.BILINEAR); im.alpha_composite(s, (x, y))
    if frame: ImageDraw.Draw(im).rectangle([x, y, x + size, y + size], outline=col, width=5)

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "CHANNEL PACKING", R.font(R.F_BOLD, 96))
        R.text_c(d, W / 2, 405, "3 textures in 1", R.font(R.F_BOLD, 56), fill=(63, 208, 255))
        for k, (a, nm) in enumerate([(AO, "AO"), (RO, "Rough"), (ME, "Metal")]):
            put(im, gray(a), 260, 60 + k * 340, 540, (170, 175, 190)); d = ImageDraw.Draw(im); d.text((140 + k * 340, 810), nm, font=R.font(R.F_SEMI, 40), fill=(170, 175, 190))
        k = e((t - 1.0) / 1.5); put(im, packed(), 380, 350, 900, (63, 208, 255)) if k > 0 else None
    elif sc == 1:
        R.tag(d, "ORM MAP")
        cols = [(255, 80, 80), (80, 230, 120), (80, 150, 255)]
        for k, (a, nm) in enumerate([(AO, "R = Occlusion"), (RO, "G = Roughness"), (ME, "B = Metallic")]):
            kk = e((t - k * 0.6) / 0.6); put(im, gray(a, cols[k]), 260, 60 + k * 340, 300, cols[k]); d = ImageDraw.Draw(im)
            d.text((60 + k * 340, 575), nm, font=R.font(R.F_SEMI, 36), fill=cols[k])
            if kk > 0: d.line([(190 + k * 340, 620), (lerp_ := 190 + k * 340 + (540 - 190 - k * 340) * kk, 620 + 200 * kk)], fill=cols[k], width=6)
        if t > 1.8: put(im, packed(), 420, 330, 840)
    elif sc in (2, 3):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        if sc == 2:
            d.rounded_rectangle([40, 300, 1040, 450], 20, fill=(30, 34, 46), outline=(80, 90, 110), width=3)
            d.text((70, 340), "Compression Settings", font=R.font(R.F_SEMI, 40), fill=(170, 175, 190)); d.text((620, 340), "Masks (no sRGB)", font=R.font(R.F_BOLD, 40), fill=(255, 200, 60))
            on = t > 2.0
            put(im, ball(srgb_bug=not on), 560, 260, 520, (120, 230, 120) if on else (255, 120, 120), frame=False); d = ImageDraw.Draw(im)
            R.text_c(d, W / 2, 1120, "correct values" if on else "sRGB on: wrong values", R.font(R.F_BOLD, 46), fill=(120, 230, 120) if on else (255, 120, 120))
        else:
            ts = R.node(d, 20, 300, 380, "Texture Sample (ORM)", ["UVs"], ["R", "G", "B"], (60, 90, 130))
            ma = R.node(d, 640, 300, 420, "M_Metal", ["Base Color", "Metallic", "Roughness", "Ambient Occlusion"], [], (110, 70, 40))
            R.wire(d, ts["out:R"], ma["in:Ambient Occlusion"], e((t - 0.2) / 0.5), (255, 80, 80))
            R.wire(d, ts["out:G"], ma["in:Roughness"], e((t - 0.7) / 0.5), (80, 230, 120))
            R.wire(d, ts["out:B"], ma["in:Metallic"], e((t - 1.2) / 0.5), (80, 150, 255))
            put(im, ball(on=e((t - 1.5) / 1.0)), 560, 260, 640, frame=False)
    elif sc in (4, 5):
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        if sc == 4:
            d.rounded_rectangle([40, 300, 1040, 450], 20, fill=(30, 34, 46), outline=(80, 90, 110), width=3)
            d.text((70, 340), "sRGB (Color Texture)", font=R.font(R.F_SEMI, 40), fill=(170, 175, 190))
            on = t > 1.6; d.rounded_rectangle([880, 335, 930, 385], 8, outline=(255, 255, 255), width=4, fill=(30, 34, 46) if on else (63, 208, 255))
            d.text((950, 340), "off" if on else "on", font=R.font(R.F_BOLD, 40), fill=(120, 230, 120) if on else (255, 120, 120))
            put(im, packed(), 440, 320, 560)
        else:
            ts = R.node(d, 20, 300, 330, "Sample Texture 2D", ["UV"], ["R", "G", "B"], (60, 90, 130))
            om = R.node(d, 390, 480, 200, "One Minus", ["In"], ["Out"], (60, 60, 70))
            fo = R.node(d, 640, 300, 420, "Fragment", ["Base Color", "Metallic", "Smoothness", "Ambient Occlusion"], [], (110, 70, 40))
            R.wire(d, ts["out:R"], fo["in:Ambient Occlusion"], e((t - 0.2) / 0.5), (255, 80, 80))
            R.wire(d, ts["out:G"], om["in:In"], e((t - 0.7) / 0.5), (80, 230, 120))
            R.wire(d, om["out:Out"], fo["in:Smoothness"], e((t - 1.2) / 0.5), (80, 230, 120))
            R.wire(d, ts["out:B"], fo["in:Metallic"], e((t - 1.7) / 0.5), (80, 150, 255))
            put(im, ball(on=e((t - 2.0) / 1.0)), 560, 260, 640, frame=False)
    elif sc == 6:
        R.tag(d, "PRO TIP: 3 SAMPLES TO 1", (255, 180, 80))
        for k, a in enumerate([AO, RO, ME]):
            put(im, gray(a), 200, 80 + k * 140, 330 + k * 40, (170, 175, 190))
        d = ImageDraw.Draw(im); d.text((380, 820), "3 samples", font=R.font(R.F_SEMI, 44), fill=(255, 140, 120))
        put(im, packed(), 300, 660, 420, (120, 230, 120)); d = ImageDraw.Draw(im); d.text((700, 760), "1 sample", font=R.font(R.F_SEMI, 44), fill=(120, 230, 120))
    else:
        put(im, ball(), 480, 300, 380, frame=False); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day15/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day15/t{sc}.mp4")
