import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day9/tech_durs.json"))
LINES = json.load(open("/home/claude/day9/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
from PIL import ImageFilter
SS = 520
yy_, xx_ = np.mgrid[0:SS, 0:SS].astype(np.float32)
X = (xx_ - SS / 2) / (SS / 2 * 0.9); Y = -(yy_ - SS / 2) / (SS / 2 * 0.9)
rng = np.random.default_rng(4)
def vnoise(n, sc):
    g = rng.random((n, n)).astype(np.float32); im = Image.fromarray((g * 255).astype(np.uint8)).resize((SS, SS), Image.BICUBIC)
    return np.asarray(im, np.float32) / 255
NOI = vnoise(9, 1) * 0.6 + vnoise(23, 1) * 0.3 + vnoise(60, 1) * 0.1

def rock(t, snow=1.0, lo=0.25, hi=0.6, ang=0.0, mask_only=False):
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    ox, oy = c * X + s_ * Y, -s_ * X + c * Y
    r = np.sqrt(ox ** 2 + (oy * 1.25) ** 2) * (1 + 0.12 * (NOI - 0.5))
    inside = r < 1
    nz = np.sqrt(np.clip(1 - r ** 2, 0, 1))
    gx, gy = np.gradient(NOI)
    onx = ox / 1 + gx * -14; ony = oy * 1.25 + gy * 14
    ln = np.sqrt(onx ** 2 + ony ** 2 + nz ** 2) + 1e-6
    onx, ony, onz = onx / ln, ony / ln, nz / ln
    wnx, wny = c * onx - s_ * ony, s_ * onx + c * ony
    lam = np.clip(wnx * -0.5 + wny * 0.6 + onz * 0.62, 0, 1)
    k = np.clip((wny - lo) / max(hi - lo, 1e-3), 0, 1); k = k * k * (3 - 2 * k) * snow
    if mask_only:
        col = np.repeat(k[..., None], 3, -1) * 0.95 + 0.03
    else:
        rockc = np.array([0.42, 0.38, 0.35]) * (0.7 + 0.5 * NOI)[..., None]
        col = rockc * (1 - k[..., None]) + np.array([0.95, 0.97, 1.0]) * k[..., None]
        col = col * (0.25 + 0.85 * lam)[..., None]
    edge = np.clip((1 - r) * 60, 0, 1) * inside
    img = Image.fromarray((np.dstack([np.clip(col, 0, 1), edge]) * 255).astype(np.uint8), "RGBA")
    return img

def put(im, img, size, x, y):
    s = img.resize((size, size), Image.BILINEAR); im.alpha_composite(s, (x, y))

def holo(t, **k): return rock(t)

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "SNOW ON TOP", R.font(R.F_BOLD, 104))
        R.text_c(d, W / 2, 410, "world-normal mask", R.font(R.F_BOLD, 56), fill=(63, 208, 255))
        put(im, rock(t, snow=0), 440, 70, 560); put(im, rock(t, snow=e(t / 2.0)), 440, 570, 560); d = ImageDraw.Draw(im)
        d.text((200, 1020), "before", font=R.font(R.F_SEMI, 44), fill=(170, 175, 190)); d.text((730, 1020), "after", font=R.font(R.F_SEMI, 44), fill=(63, 208, 255))
    elif sc in (1, 2, 3):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        vn = R.node(d, 20, 300, 320, "VertexNormalWS", [], ["XYZ"], (60, 90, 130))
        mk = R.node(d, 360, 300, 220, "Mask (B)", ["In"], ["Out"], (60, 60, 70))
        R.wire(d, vn["out:XYZ"], mk["in:In"], e((t - 0.3) / 0.6) if sc == 1 else 1)
        lo, hi = 0.25, 0.6
        if sc >= 2:
            lp = R.node(d, 640, 300, 420, "Lerp", ["A  (rock)", "B  (snow)", "Alpha"], ["Out"], (60, 60, 70))
            R.wire(d, mk["out:Out"], lp["in:Alpha"], e((t - 0.3) / 0.7) if sc == 2 else 1, (63, 208, 255))
        if sc == 3:
            hi = lo + 0.05 + 0.5 * (0.5 + 0.5 * math.sin(t * 1.6))
        put(im, rock(t, mask_only=(sc == 1), lo=lo, hi=hi), 560, 260, 640); d = ImageDraw.Draw(im)
        if sc == 1: R.text_c(d, W / 2, 1290, "white = facing up", R.font(R.F_SEMI, 46), fill=(120, 230, 120))
        if sc == 3: R.text_c(d, W / 2, 1290, f"edge softness  {hi - lo:.2f}", R.font(R.F_BOLD, 48), fill=(255, 200, 60))
    elif sc in (4, 5):
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        nv = R.node(d, 20, 300, 380, "Normal Vector (World)", [], ["Out(3)"], (60, 90, 130))
        sp = R.node(d, 430, 300, 160, "Split", ["In"], ["R", "G", "B"], (60, 60, 70))
        R.wire(d, nv["out:Out(3)"], sp["in:In"], e((t - 0.3) / 0.6) if sc == 4 else 1)
        if sc == 5:
            sm = R.node(d, 620, 300, 300, "Smoothstep", ["Edge1", "Edge2", "In"], ["Out"], (60, 60, 70))
            lp = R.node(d, 620, 580, 200, "Lerp", ["A", "B", "T"], ["Out"], (60, 60, 70))
            fo = R.node(d, 850, 580, 210, "Fragment", ["Base Color"], [], (110, 70, 40))
            R.wire(d, sp["out:G"], sm["in:In"], e((t - 0.2) / 0.5), (120, 230, 120))
            R.wire(d, sm["out:Out"], lp["in:T"], e((t - 0.8) / 0.5))
            R.wire(d, lp["out:Out"], fo["in:Base Color"], e((t - 1.4) / 0.5), (63, 208, 255))
            put(im, rock(t, snow=e((t - 1.4) / 1.0)), 500, 290, 800)
        else:
            d.text((600, 420), "G = up in Unity", font=R.font(R.F_SEMI, 44), fill=(120, 230, 120))
            put(im, rock(t, mask_only=True), 540, 270, 700)
    elif sc == 6:
        R.tag(d, "PRO TIP: WORLD SPACE", (255, 180, 80))
        put(im, rock(t, ang=math.sin(t * 0.9) * 70), 640, 220, 420); d = ImageDraw.Draw(im)
        R.text_c(d, W / 2, 1120, "rotate it: snow stays on top", R.font(R.F_SEMI, 46), fill=(255, 180, 80))
    else:
        put(im, rock(t, ang=math.sin(t) * 25), 500, 290, 380); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day9/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day9/t{sc}.mp4")
