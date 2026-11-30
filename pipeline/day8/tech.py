import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day8/tech_durs.json"))
LINES = json.load(open("/home/claude/day8/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
from PIL import ImageFilter
SS = 520
yy_, xx_ = np.mgrid[0:SS, 0:SS].astype(np.float32)
NX = (xx_ - SS / 2) / (SS / 2 * 0.9); NY = -(yy_ - SS / 2) / (SS / 2 * 0.9)
R2 = NX ** 2 + NY ** 2; NZ = np.sqrt(np.clip(1 - R2, 0, 1)); EDGE = np.clip((1 - np.sqrt(R2)) * SS / 2 * 0.9 / 1.5, 0, 1)
LAM = np.clip(NX * -0.5 + NY * 0.6 + NZ * 0.62, 0, 1)

def holo(t, density=14.0, speed=0.5, crisp=True, rim=0.0, lines=True, lit=False):
    if lit:
        col = (0.2 + 0.7 * LAM)[..., None] * np.array([0.75, 0.75, 0.8]); a = EDGE
    else:
        st = np.mod(NY * density * 0.5 + t * speed, 1.0)
        band = (st > 0.45).astype(np.float32) if crisp else st
        if not lines: band = np.ones_like(band)
        a = EDGE * (0.15 + 0.75 * band)
        f = (1 - NZ) ** 2.5
        a = np.clip(a + rim * f * EDGE * 1.2, 0, 1)
        col = np.array([0.25, 0.85, 1.0])[None, None, :] * np.ones((SS, SS, 1)) + rim * f[..., None] * 0.5
        flick = 0.9 + 0.1 * math.sin(t * 23)
        a = a * flick
    img = Image.fromarray((np.dstack([np.clip(col, 0, 1), a]) * 255).astype(np.uint8), "RGBA")
    if not lit:
        g = img.filter(ImageFilter.GaussianBlur(18)); out = Image.new("RGBA", (SS, SS), (0, 0, 0, 0)); out.alpha_composite(g); out.alpha_composite(img); img = out
    return img

def put(im, img, size, x, y):
    s = img.resize((size, size), Image.BILINEAR); im.alpha_composite(s, (x, y))
    d = ImageDraw.Draw(im)
    cx = x + size // 2; by = y + size + 10
    d.ellipse([cx - size * 0.35, by - 22, cx + size * 0.35, by + 22], fill=(40, 60, 80), outline=(63, 208, 255), width=4)

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "HOLOGRAM", R.font(R.F_BOLD, 110))
        R.text_c(d, W / 2, 415, "moving scanline shader", R.font(R.F_BOLD, 56), fill=(63, 208, 255))
        put(im, holo(t, lit=True), 400, 60, 580); put(im, holo(t, rim=0.6), 400, 620, 580); d = ImageDraw.Draw(im)
        d.text((180, 1030), "before", font=R.font(R.F_SEMI, 44), fill=(170, 175, 190)); d.text((760, 1030), "after", font=R.font(R.F_SEMI, 44), fill=(63, 208, 255))
    elif sc in (1, 2, 3):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        wp = R.node(d, 20, 300, 430, "Absolute World Position", [], ["XYZ"], (60, 90, 130))
        mk = R.node(d, 480, 300, 200, "Mask (B)", ["In"], ["Out"], (60, 60, 70))
        tm = R.node(d, 480, 470, 200, "Time", [], ["Out"], (60, 60, 70))
        ad = R.node(d, 720, 300, 180, "Add", ["A", "B"], ["Out"], (60, 60, 70))
        R.wire(d, wp["out:XYZ"], mk["in:In"], e((t - 0.3) / 0.6) if sc == 1 else 1)
        R.wire(d, mk["out:Out"], ad["in:A"], e((t - 0.8) / 0.6) if sc == 1 else 1)
        R.wire(d, tm["out:Out"], ad["in:B"], e((t - 1.3) / 0.6) if sc == 1 else 1)
        if sc >= 2:
            mu = R.node(d, 620, 620, 200, "Multiply", ["A", "B"], ["Out"], (60, 60, 70))
            fr = R.node(d, 860, 620, 200, "Frac", ["In"], ["Out"], (60, 60, 70))
            R.wire(d, ad["out:Out"], mu["in:A"], e((t - 0.3) / 0.6) if sc == 2 else 1)
            R.wire(d, mu["out:Out"], fr["in:In"], e((t - 1.0) / 0.6) if sc == 2 else 1)
        dens = 14.0 if sc != 2 else 6 + 18 * (0.5 + 0.5 * math.sin(t * 1.3))
        if sc == 3:
            ma = R.node(d, 700, 840, 340, "M_Hologram", ["Emissive Color", "Opacity"], [], (110, 70, 40))
            R.wire(d, fr["out:Out"], ma["in:Opacity"], e((t - 0.3) / 0.6), (63, 208, 255))
            put(im, holo(t, density=dens, crisp=False), 520, 120, 760)
        else:
            put(im, holo(t, density=dens, crisp=False), 560, 260, 760 if sc == 2 else 620)
        d = ImageDraw.Draw(im)
        if sc == 2: R.text_c(d, W / 2, 1400, f"Multiply  {dens:.0f}", R.font(R.F_BOLD, 48), fill=(255, 200, 60))
    elif sc in (4, 5):
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        po = R.node(d, 20, 300, 300, "Position (World)", [], ["Out(3)"], (60, 90, 130))
        sp = R.node(d, 360, 300, 200, "Split", ["In"], ["R", "G", "B"], (60, 60, 70))
        R.wire(d, po["out:Out(3)"], sp["in:In"], e((t - 0.3) / 0.6) if sc == 4 else 1)
        if sc == 5:
            ad = R.node(d, 600, 300, 200, "Add", ["A", "B"], ["Out"], (60, 60, 70))
            fr = R.node(d, 840, 300, 220, "Fraction", ["In"], ["Out"], (60, 60, 70))
            st = R.node(d, 560, 540, 220, "Step", ["Edge", "In"], ["Out"], (60, 60, 70))
            fo = R.node(d, 840, 540, 220, "Fragment", ["Base Color", "Alpha"], [], (110, 70, 40))
            R.wire(d, sp["out:G"], ad["in:A"], e((t - 0.2) / 0.5), (120, 230, 120))
            R.wire(d, ad["out:Out"], fr["in:In"], e((t - 0.7) / 0.5))
            R.wire(d, fr["out:Out"], st["in:In"], e((t - 1.2) / 0.5))
            R.wire(d, st["out:Out"], fo["in:Alpha"], e((t - 1.7) / 0.5), (63, 208, 255))
            put(im, holo(t, crisp=t > 2.6), 520, 280, 800)
        else:
            d.text((580, 400), "G = Y (up)", font=R.font(R.F_SEMI, 44), fill=(120, 230, 120))
            put(im, holo(t, lines=False), 520, 280, 760)
    elif sc == 6:
        R.tag(d, "PRO TIP: ADD FRESNEL", (255, 180, 80))
        k = e(t / 2.0)
        put(im, holo(t, rim=0.0), 420, 60, 520); put(im, holo(t, rim=1.2 * k), 420, 600, 520); d = ImageDraw.Draw(im)
        d.text((150, 1020), "lines only", font=R.font(R.F_SEMI, 42), fill=(170, 175, 190)); d.text((660, 1020), "+ Fresnel rim", font=R.font(R.F_SEMI, 42), fill=(255, 180, 80))
    else:
        put(im, holo(t, rim=0.8), 480, 300, 380); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day8/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day8/t{sc}.mp4")
