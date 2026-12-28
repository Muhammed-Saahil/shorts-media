import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day16/tech_durs.json"))
LINES = json.load(open("/home/claude/day16/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
from PIL import ImageFilter
SS = 520
yy_, xx_ = np.mgrid[0:SS, 0:SS].astype(np.float32)
rng = np.random.default_rng(9)
def vn(n): return np.asarray(Image.fromarray((rng.random((n, n)) * 255).astype(np.uint8)).resize((SS, SS), Image.BICUBIC), np.float32) / 255
row = np.floor(yy_ / 104); bx = (xx_ + (row % 2) * 104) % 208; by = yy_ % 104
HB = np.clip(np.minimum(np.minimum(bx, 208 - bx), np.minimum(by, 104 - by)) / 10, 0, 1) * (0.8 + 0.2 * vn(8))
HD = vn(130) * 0.6 + vn(260) * 0.4
def nrm(h, k):
    gy, gx = np.gradient(h); n = np.dstack([-gx * k, -gy * k, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True)
NB = nrm(HB, 8.0); ND = nrm(HD, 30.0)
def blend(detail=1.0, mode="rnm"):
    d = ND.copy(); d[..., :2] *= detail; d /= np.linalg.norm(d, axis=2, keepdims=True)
    if mode == "none": n = NB
    elif mode == "add":
        n = NB + d; n[..., 2] = 0.12; n /= np.linalg.norm(n, axis=2, keepdims=True)
    else:
        t = NB + np.array([0, 0, 1.0]); u = d * np.array([-1, -1, 1.0])
        n = t / t[..., 2:3] * np.sum(t * u, axis=2, keepdims=True) - u; n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n
def shade(n, view=False):
    L = np.array([-0.5, -0.55, 0.67]); L /= np.linalg.norm(L)
    lam = np.clip(np.sum(n * L, axis=2), 0, 1)
    if view: col = (n * 0.5 + 0.5)
    else:
        alb = np.where(HB[..., None] > 0.5, np.array([0.72, 0.42, 0.32]), np.array([0.7, 0.68, 0.64]))
        col = alb * (0.2 + 0.95 * lam[..., None])
    return Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGBA")

def put(im, img, size, x, y, col=(63, 208, 255), frame=True, zoom=1.0):
    if zoom > 1:
        c = img.width / zoom; o = (img.width - c) / 2; img = img.crop((int(o), int(o), int(o + c), int(o + c)))
    s = img.resize((size, size), Image.BILINEAR); im.alpha_composite(s, (x, y))
    if frame: ImageDraw.Draw(im).rectangle([x, y, x + size, y + size], outline=col, width=5)

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    z = 1.0 + 1.5 * e(min(1, t / 3.0))
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "DETAIL NORMALS", R.font(R.F_BOLD, 100))
        R.text_c(d, W / 2, 405, "sharp up close", R.font(R.F_BOLD, 56), fill=(63, 208, 255))
        put(im, shade(blend(mode="none")), 440, 70, 560, (170, 175, 190), zoom=z); put(im, shade(blend()), 440, 570, 560, zoom=z); d = ImageDraw.Draw(im)
        d.text((200, 1020), "blurry", font=R.font(R.F_SEMI, 44), fill=(170, 175, 190)); d.text((710, 1020), "detailed", font=R.font(R.F_SEMI, 44), fill=(63, 208, 255))
    elif sc in (1, 2, 3):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        b1 = R.node(d, 20, 300, 300, "Base Normal", ["UVs"], ["RGB"], (60, 90, 130))
        b2 = R.node(d, 20, 460, 300, "Detail Normal", ["UVs x10"], ["RGB"], (60, 90, 130))
        if sc >= 2:
            bl = R.node(d, 330, 330, 510, "BlendAngleCorrectedNormals", ["BaseNormal", "AdditionalNormal"], ["Out"], (60, 60, 70))
            ma = R.node(d, 860, 330, 200, "M_Wall", ["Normal"], [], (110, 70, 40))
            R.wire(d, b1["out:RGB"], bl["in:BaseNormal"], e((t - 0.2) / 0.5) if sc == 2 else 1)
            R.wire(d, b2["out:RGB"], bl["in:AdditionalNormal"], e((t - 0.6) / 0.5) if sc == 2 else 1, (180, 140, 255))
            R.wire(d, bl["out:Out"], ma["in:Normal"], e((t - 1.1) / 0.5) if sc == 2 else 1, (63, 208, 255))
        if sc == 1:
            put(im, shade(NB, view=True), 300, 100, 680, (170, 175, 190)); put(im, shade(ND, view=True), 300, 680, 680, (180, 140, 255))
        elif sc == 2:
            put(im, shade(blend(detail=e((t - 1.2) / 1.0))), 560, 260, 660, zoom=2.0)
        else:
            k = 0.5 + 0.5 * math.sin(t * 1.6)
            d.text((400, 580), f"FlattenNormal  {k:.2f}", font=R.font(R.F_BOLD, 40), fill=(255, 200, 60))
            put(im, shade(blend(detail=k)), 560, 260, 660, zoom=2.0)
    elif sc in (4, 5):
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        b1 = R.node(d, 20, 300, 320, "Sample Texture 2D", ["UV  (base)"], ["RGBA"], (60, 90, 130))
        b2 = R.node(d, 20, 460, 320, "Sample Texture 2D", ["UV  (detail)"], ["RGBA"], (60, 90, 130))
        nb = R.node(d, 400, 330, 260, "Normal Blend", ["A", "B"], ["Out"], (60, 60, 70))
        fo = R.node(d, 720, 330, 300, "Fragment", ["Normal (Tangent)"], [], (110, 70, 40))
        R.wire(d, b1["out:RGBA"], nb["in:A"], e((t - 0.2) / 0.5) if sc == 4 else 1)
        R.wire(d, b2["out:RGBA"], nb["in:B"], e((t - 0.6) / 0.5) if sc == 4 else 1, (180, 140, 255))
        R.wire(d, nb["out:Out"], fo["in:Normal (Tangent)"], e((t - 1.1) / 0.5) if sc == 4 else 1, (63, 208, 255))
        if sc == 5:
            rn = t > 1.8
            d.text((400, 560), "Mode: " + ("Reoriented" if rn else "Default"), font=R.font(R.F_BOLD, 40), fill=(120, 230, 120) if rn else (255, 200, 60))
            put(im, shade(blend(mode="rnm" if rn else "add")), 560, 260, 680, zoom=2.0)
        else:
            put(im, shade(blend()), 560, 260, 680, zoom=1.5)
    elif sc == 6:
        R.tag(d, "PRO TIP: BLEND, DON'T ADD", (255, 180, 80))
        put(im, shade(blend(mode="add")), 420, 60, 560, (255, 140, 120), zoom=2.0); put(im, shade(blend()), 420, 600, 560, (120, 230, 120), zoom=2.0); d = ImageDraw.Draw(im)
        d.text((170, 1010), "added", font=R.font(R.F_SEMI, 42), fill=(255, 140, 120)); d.text((710, 1010), "blended", font=R.font(R.F_SEMI, 42), fill=(120, 230, 120))
    else:
        put(im, shade(blend()), 480, 300, 380, zoom=1.6); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day16/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day16/t{sc}.mp4")
