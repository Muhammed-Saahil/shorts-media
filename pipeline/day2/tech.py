import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day2/tech_durs.json"))
LINES = json.load(open("/home/claude/day2/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5

# tileable noise for dissolve
N = R.S
f = np.fft.fftfreq(N); fx, fy = np.meshgrid(f, f)
amp = 1.0 / np.maximum(np.sqrt(fx**2 + fy**2), 1.0 / N) ** 2.0
NOISE = np.real(np.fft.ifft2(amp * np.exp(2j * np.pi * np.random.default_rng(3).random((N, N)))))
NOISE = ((NOISE - NOISE.min()) / (NOISE.max() - NOISE.min())).astype(np.float32)
NOISE = np.clip((NOISE - 0.25) / 0.5, 0, 1)

def dissolve_sphere(amount, size, edge=True, base=(0.55, 0.35, 0.95)):
    lam, spec, mask, edgeA = R.lam, R.spec, R.mask, R.edge
    col = np.array(base) * (0.12 + 0.88 * lam)[..., None] + 0.4 * spec[..., None]
    keep = NOISE > amount
    a = edgeA * keep
    if edge:
        band = (NOISE > amount) & (NOISE < amount + 0.06) & mask
        col[band] = np.array([1.0, 0.55, 0.1]) * 1.6
    col = np.clip(col, 0, 1)
    rgba = np.dstack([col * a[..., None], a]); img = Image.fromarray((rgba * 255).astype(np.uint8), "RGBA")
    if edge:
        g = np.zeros((N, N, 4), np.uint8); band = (NOISE > amount) & (NOISE < amount + 0.06) & mask
        g[..., 0] = 255; g[..., 1] = 140; g[..., 2] = 30; g[..., 3] = band * 255
        from PIL import ImageFilter
        gi = Image.fromarray(g, "RGBA").filter(ImageFilter.GaussianBlur(10))
        out = Image.new("RGBA", (N, N), (0, 0, 0, 0)); out.alpha_composite(gi); out.alpha_composite(img); out.alpha_composite(gi)
        img = out
    return img.resize((size, size), Image.LANCZOS)

def gray_mask(size):
    v = (NOISE * R.mask * 255).astype(np.uint8)
    return Image.fromarray(v).convert("RGBA").resize((size, size), Image.LANCZOS)

def slider(d, x, y, w, v, label):
    d.text((x, y - 56), label, font=R.font(R.F_SEMI, 40), fill=(200, 205, 220))
    d.rounded_rectangle([x, y, x + w, y + 20], 10, fill=(50, 56, 70))
    d.rounded_rectangle([x, y, x + w * v, y + 20], 10, fill=(255, 140, 30))
    d.ellipse([x + w * v - 24, y - 14, x + w * v + 24, y + 34], fill=(255, 255, 255))
    d.text((x + w + 20, y - 14), f"{v:.2f}", font=R.font(R.F_BOLD, 40), fill=(255, 255, 255))

def loopamt(t, period=4.0):
    p = (t % period) / period
    return 0.5 - 0.5 * math.cos(p * 2 * math.pi)

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "DISSOLVE SHADER", R.font(R.F_BOLD, 92))
        R.text_c(d, W / 2, 400, "burn anything away", R.FMID, fill=(255, 150, 50))
        im.alpha_composite(dissolve_sphere(loopamt(t, 3.5) * 0.95, 780), (150, 540))
    elif sc == 1:
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        d.rounded_rectangle([140, 420, 940, 760], 18, fill=(26, 29, 38), outline=(70, 76, 92), width=2)
        d.text((180, 450), "Material Details", font=R.font(R.F_BOLD, 44), fill=(255, 255, 255))
        d.text((180, 560), "Blend Mode", font=R.font(R.F_SEMI, 42), fill=(190, 195, 210))
        k = e((t - 0.8) / 0.4)
        d.rounded_rectangle([540, 545, 900, 615], 10, fill=(14, 16, 22), outline=(63, 208, 255) if k > 0.5 else (70, 76, 92), width=4)
        d.text((565, 557), "Masked" if k > 0.5 else "Opaque", font=R.font(R.F_BOLD, 42), fill=(63, 208, 255) if k > 0.5 else (200, 200, 200))
        d.text((180, 660), "Opacity Mask Clip Value   0.3333", font=R.font(R.F_SEMI, 34), fill=(130, 135, 150))
        im.alpha_composite(dissolve_sphere(0.0, 420, edge=False), (330, 870))
    elif sc in (2, 3):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        n = R.node(d, 30, 330, 340, "Texture Sample", ["UVs"], ["R"], (60, 90, 130))
        p = R.node(d, 30, 560, 340, "Dissolve (Param)", [], ["Out"], (90, 90, 50))
        s = R.node(d, 420, 420, 260, "Subtract", ["A", "B"], ["Result"], (60, 60, 70))
        o = R.node(d, 700, 600, 360, "Material Output", ["Base Color", "Emissive Color", "Opacity Mask"], [], (50, 50, 55))
        R.wire(d, n["out:R"], s["in:A"], e((t - 0.3) / 0.6) if sc == 2 else 1)
        R.wire(d, p["out:Out"], s["in:B"], e((t - 0.9) / 0.6) if sc == 2 else 1, (240, 220, 120))
        R.wire(d, s["out:Result"], o["in:Opacity Mask"], e((t - 1.6) / 0.7) if sc == 2 else 1, (63, 208, 255))
        amt = loopamt(t, 3.0) * 0.9
        im.alpha_composite(dissolve_sphere(amt, 400, edge=False), (340, 960)); d = ImageDraw.Draw(im)
        if sc == 3:
            d.rounded_rectangle([30, 860, 330, 950], 14, fill=(20, 26, 40), outline=(63, 208, 255), width=3)
            d.text((50, 880), "Blueprint", font=R.font(R.F_BOLD, 40), fill=(63, 208, 255))
            slider(d, 120, 1420, 700, amt, "Dissolve")
    elif sc == 4:
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        d.rounded_rectangle([180, 420, 900, 760], 18, fill=(26, 29, 38), outline=(70, 76, 92), width=2)
        d.text((220, 450), "Graph Settings", font=R.font(R.F_BOLD, 44), fill=(255, 255, 255))
        d.text((220, 580), "Alpha Clipping", font=R.font(R.F_SEMI, 44), fill=(190, 195, 210))
        k = e((t - 0.8) / 0.3)
        d.rounded_rectangle([760, 570, 830, 640], 10, fill=(63, 208, 255) if k > 0.5 else (14, 16, 22), outline=(120, 125, 140), width=4)
        if k > 0.5: d.line([(772, 605), (790, 625), (820, 585)], fill=(10, 12, 18), width=8)
        im.alpha_composite(gray_mask(420), (330, 880))
    elif sc == 5:
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        n = R.node(d, 40, 380, 360, "Simple Noise", ["UV", "Scale"], ["Out"], (60, 90, 130))
        o = R.node(d, 560, 380, 480, "Fragment", ["Base Color", "Alpha", "Alpha Clip Threshold"], [], (50, 50, 55))
        R.wire(d, n["out:Out"], o["in:Alpha"], e((t - 0.4) / 0.7), (63, 208, 255))
        amt = loopamt(t, 3.0) * 0.9
        im.alpha_composite(dissolve_sphere(amt, 420, edge=False, base=(0.2, 0.75, 0.95)), (330, 820)); d = ImageDraw.Draw(im)
        slider(d, 120, 1330, 700, amt, "Alpha Clip Threshold")
    elif sc == 6:
        R.tag(d, "PRO TIP: BURNING EDGE")
        amt = loopamt(t, 3.2) * 0.92
        im.alpha_composite(dissolve_sphere(amt, 300, edge=False), (110, 380))
        im.alpha_composite(dissolve_sphere(amt, 300, edge=True), (670, 380)); d = ImageDraw.Draw(im)
        d.text((190, 700), "plain", font=R.font(R.F_SEMI, 42), fill=(150, 156, 170))
        d.text((720, 700), "+ glow edge", font=R.font(R.F_SEMI, 42), fill=(255, 150, 50))
        im.alpha_composite(dissolve_sphere(amt, 560, edge=True), (260, 800))
    else:
        im.alpha_composite(dissolve_sphere(loopamt(t, 2.5) * 0.9, 560), (260, 380)); d = ImageDraw.Draw(im)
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
        ims = [frame(sc, 2.0).resize((270, 480)) for sc in range(8)]
        c = Image.new("RGB", (270 * 4, 480 * 2))
        for i, x in enumerate(ims): c.paste(x, ((i % 4) * 270, (i // 4) * 480))
        c.save("/home/claude/day2/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day2/t{sc}.mp4")
