import numpy as np, subprocess, sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
F_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
F_SEMI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
def font(p, s): return ImageFont.truetype(p, s)
for p in [F_BOLD, F_SEMI]:
    if not os.path.exists(p): raise SystemExit("missing font " + p)

CYAN = np.array([0.25, 0.82, 1.0])
BG = None

# ---------- background: dark viewport with grid ----------
def make_bg():
    y = np.linspace(0, 1, H)[:, None]
    base = (np.array([13, 15, 22]) * (1 - y[..., None] * 0.3) + np.array([20, 24, 36]) * (y[..., None] * 0.3))
    img = np.broadcast_to(base, (H, W, 3)).copy()
    xs = np.arange(W); ys = np.arange(H)
    gx = (xs % 60 == 0)[None, :]; gy = (ys % 60 == 0)[:, None]
    img[gx | gy] += 8
    return np.clip(img, 0, 255).astype(np.uint8)
BG = make_bg()

# ---------- sphere renderer ----------
S = 640
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
nx = (xx - S / 2) / (S / 2 * 0.86); ny = -(yy - S / 2) / (S / 2 * 0.86)
r2 = nx**2 + ny**2
mask = r2 <= 1.0
nz = np.sqrt(np.clip(1 - r2, 0, 1))
ndotv = nz
L = np.array([-0.5, 0.6, 0.62]); L /= np.linalg.norm(L)
lam = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
Hv = L + np.array([0, 0, 1.0]); Hv /= np.linalg.norm(Hv)
spec = np.clip(nx * Hv[0] + ny * Hv[1] + nz * Hv[2], 0, 1) ** 60
# soft edge alpha
edge = np.clip((1 - np.sqrt(r2)) * (S / 2 * 0.86) / 1.5, 0, 1)

def sphere(rim_exp=3.0, rim_int=1.0, fresnel_only=False, glow=True):
    f = (1 - ndotv) ** rim_exp
    if fresnel_only:
        col = np.repeat(f[..., None], 3, -1)
    else:
        base = 0.16 * (0.15 + 0.85 * lam)[..., None] * np.array([0.9, 0.92, 1.0])
        col = base + 0.35 * spec[..., None] + CYAN * f[..., None] * 1.6 * rim_int
    col = np.clip(col, 0, 1) * edge[..., None]
    rgba = np.dstack([col, edge])
    img = (rgba * 255).astype(np.uint8)
    out = Image.fromarray(img, "RGBA")
    if glow and not fresnel_only and rim_int > 0.01:
        g = np.zeros((S, S, 4), np.uint8)
        a = np.clip(f * rim_int * edge * 255, 0, 255).astype(np.uint8)
        g[..., 0] = int(CYAN[0] * 255); g[..., 1] = int(CYAN[1] * 255); g[..., 2] = 255; g[..., 3] = a
        gi = Image.fromarray(g, "RGBA").filter(ImageFilter.GaussianBlur(22))
        base_l = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        base_l.alpha_composite(gi); base_l.alpha_composite(gi); base_l.alpha_composite(out)
        out = base_l
    return out

# ---------- drawing helpers ----------
def text_c(d, cx, y, s, f, fill=(255, 255, 255), stroke=0, sfill=(0, 0, 0)):
    w = d.textlength(s, font=f)
    d.text((cx - w / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)

def wrap(d, s, f, maxw):
    words = s.split(); lines = []; cur = ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines

FCAP = font(F_BOLD, 60)
def caption(d, s, k=1.0):
    lines = wrap(d, s, FCAP, 920)
    y0 = 1500
    for i, ln in enumerate(lines):
        text_c(d, W / 2, y0 + i * 76, ln, FCAP, fill=(255, 255, 255), stroke=7, sfill=(0, 0, 0))

FTAG = font(F_BOLD, 44)
def tag(d, s, color=(63, 208, 255)):
    w = d.textlength(s, font=FTAG) + 60
    x0 = (W - w) / 2
    d.rounded_rectangle([x0, 150, x0 + w, 230], 40, fill=(20, 26, 40), outline=color, width=4)
    text_c(d, W / 2, 163, s, FTAG, fill=color)

def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)

FNODE = font(F_SEMI, 34); FPIN = font(F_SEMI, 28)
def node(d, x, y, w, title, pins_in, pins_out, hdr, h=None):
    rows = max(len(pins_in), len(pins_out))
    h = h or 70 + rows * 52 + 10
    d.rounded_rectangle([x, y, x + w, y + h], 14, fill=(30, 33, 42), outline=(70, 76, 92), width=2)
    d.rounded_rectangle([x, y, x + w, y + 60], 14, fill=hdr)
    d.rectangle([x, y + 40, x + w, y + 60], fill=hdr)
    d.text((x + 20, y + 10), title, font=FNODE, fill=(255, 255, 255))
    pos = {}
    for i, p in enumerate(pins_in):
        py = y + 95 + i * 52
        d.ellipse([x + 14, py - 10, x + 34, py + 10], outline=(200, 200, 210), width=3)
        d.text((x + 46, py - 17), p, font=FPIN, fill=(210, 214, 225)); pos["in:" + p] = (x + 24, py)
    for i, p in enumerate(pins_out):
        py = y + 95 + i * 52
        tw = d.textlength(p, font=FPIN)
        d.ellipse([x + w - 34, py - 10, x + w - 14, py + 10], outline=(200, 200, 210), width=3)
        d.text((x + w - 46 - tw, py - 17), p, font=FPIN, fill=(210, 214, 225)); pos["out:" + p] = (x + w - 24, py)
    return pos

def wire(d, a, b, t, color=(220, 220, 230)):
    if t <= 0: return
    pts = []
    n = 40
    for i in range(int(n * min(t, 1)) + 1):
        u = i / n
        dx = max(80, abs(b[0] - a[0]) * 0.5)
        p0, p1, p2, p3 = np.array(a), np.array([a[0] + dx, a[1]]), np.array([b[0] - dx, b[1]]), np.array(b)
        p = (1 - u)**3 * p0 + 3 * (1 - u)**2 * u * p1 + 3 * (1 - u) * u**2 * p2 + u**3 * p3
        pts.append(tuple(p))
    if len(pts) > 1: d.line(pts, fill=color, width=6, joint="curve")
    d.ellipse([a[0] - 9, a[1] - 9, a[0] + 9, a[1] + 9], fill=color)
    if t >= 1: d.ellipse([b[0] - 9, b[1] - 9, b[0] + 9, b[1] + 9], fill=color)

# ---------- timing ----------
STARTS = [0, 3.63102, 8.881633, 14.367347, 19.853061, 24.137143, 27.924898]
END = 30.197551 + 0.6
LINES = ["Your materials look flat? Add a rim glow in three nodes.",
         "Fresnel is bright where the surface turns away from the camera. Dark where it faces you.",
         "In Unreal: Fresnel node, multiply by a color, plug it into Emissive Color.",
         "In Unity Shader Graph: Fresnel Effect, multiply by a color, into Emission.",
         "The exponent controls the rim. Higher value, thinner glow.",
         "Multiply by a sine of Time, and you get a pulsing shield.",
         "Follow for a tech art tip every day."]

FBIG = font(F_BOLD, 96); FMID = font(F_BOLD, 64); FFORM = font(F_MONO, 50)
SPH_CACHE = {}
def sph(e, i, fo=False, size=None):
    key = (round(e, 2), round(i, 2), fo, size)
    if key not in SPH_CACHE:
        s = sphere(e, i, fo)
        if size: s = s.resize((size, size), Image.LANCZOS)
        if len(SPH_CACHE) > 200: SPH_CACHE.clear()
        SPH_CACHE[key] = s
    return SPH_CACHE[key]

def frame(sc, t):
    im = Image.fromarray(BG).convert("RGBA")
    d = ImageDraw.Draw(im)
    if sc == 0:
        tag(d, "TECH ART TIP")
        text_c(d, W / 2, 290, "RIM GLOW", FBIG, stroke=0)
        text_c(d, W / 2, 400, "in 3 nodes", FMID, fill=(63, 208, 255))
        k = ease((t - 1.2) / 1.2)
        s = sph(3.0, round(k, 2), size=820)
        im.alpha_composite(s, (130, 560))
        d = ImageDraw.Draw(im)
        text_c(d, W / 2, 1390, "BEFORE" if k < 0.5 else "AFTER", font(F_BOLD, 46), fill=(150, 156, 170))
    elif sc == 1:
        tag(d, "WHAT IS FRESNEL?")
        s = sph(1.0, 1.0, fo=True, size=760)
        im.alpha_composite(s, (160, 330)); d = ImageDraw.Draw(im)
        text_c(d, W / 2, 1150, "1 - dot(Normal, Camera)", FFORM, fill=(63, 208, 255))
        k = ease(t / 0.8)
        # labels
        d.text((80, 1250), "edges", font=FMID, fill=(255, 255, 255, int(255 * k)))
        d.text((80, 1325), "= bright", font=font(F_SEMI, 48), fill=(170, 175, 190))
        tw = d.textlength("center", font=FMID)
        d.text((W - 80 - tw, 1250), "center", font=FMID, fill=(255, 255, 255))
        tw2 = d.textlength("= dark", font=font(F_SEMI, 48))
        d.text((W - 80 - tw2, 1325), "= dark", font=font(F_SEMI, 48), fill=(170, 175, 190))
    elif sc in (2, 3):
        ue = sc == 2
        tag(d, "UNREAL ENGINE 5" if ue else "UNITY SHADER GRAPH", (255, 255, 255) if ue else (63, 208, 255))
        a = node(d, 50, 330, 360, "Fresnel" if ue else "Fresnel Effect",
                 ["Exponent" if ue else "Power"], ["Out"], (120, 60, 60) if ue else (60, 90, 130))
        c = node(d, 50, 620, 360, "Color" if not ue else "Constant3", [], ["RGB" if ue else "Out"], (90, 90, 50))
        m = node(d, 470, 470, 260, "Multiply", ["A", "B"], ["Out" if not ue else "Result"], (60, 60, 70))
        if ue:
            o = node(d, 600, 760, 430, "Material Output", ["Base Color", "Emissive Color", "Roughness"], [], (50, 50, 55))
            dst = o["in:Emissive Color"]
        else:
            o = node(d, 600, 760, 430, "Fragment", ["Base Color", "Emission", "Smoothness"], [], (50, 50, 55))
            dst = o["in:Emission"]
        outA = a["out:Out"]; outC = c["out:RGB" if ue else "out:Out"]; outM = m["out:Result" if ue else "out:Out"]
        wire(d, outA, m["in:A"], ease((t - 0.6) / 0.7))
        wire(d, outC, m["in:B"], ease((t - 1.4) / 0.7), (240, 220, 120))
        wire(d, outM, dst, ease((t - 2.4) / 0.9), (63, 208, 255))
        # step numbers
        for i, (x, y) in enumerate([(57, 333), (477, 473), (607, 763)]):
            d.ellipse([x, y, x + 54, y + 54], fill=(63, 208, 255))
            text_c(d, x + 27, y + 6, str(i + 1), font(F_BOLD, 36), fill=(10, 12, 18))
        k = ease((t - 3.0) / 0.8)
        s = sph(5.0 if ue else 2.0, round(k, 2), size=300)
        im.alpha_composite(s, (130, 1090))
        d = ImageDraw.Draw(im)
        d.text((460, 1180), "Emissive = glow" if ue else "Emission = glow", font=font(F_SEMI, 46), fill=(170, 175, 190))
    elif sc == 4:
        tag(d, "CONTROL THE WIDTH")
        dur = STARTS[5] - STARTS[4]
        e = 1.0 + 7.0 * ease((t - 0.3) / (dur - 1.0))
        s = sph(round(e, 1), 1.0, size=760)
        im.alpha_composite(s, (160, 300)); d = ImageDraw.Draw(im)
        text_c(d, W / 2, 1100, f"Exponent  {e:.1f}", FMID, fill=(255, 255, 255))
        d.rounded_rectangle([140, 1215, 940, 1235], 10, fill=(50, 56, 70))
        kx = 140 + 800 * (e - 1) / 7
        d.rounded_rectangle([140, 1215, kx, 1235], 10, fill=(63, 208, 255))
        d.ellipse([kx - 26, 1199, kx + 26, 1251], fill=(255, 255, 255))
        d.text((140, 1265), "wide", font=font(F_SEMI, 40), fill=(150, 156, 170))
        tw = d.textlength("thin", font=font(F_SEMI, 40))
        d.text((940 - tw, 1265), "thin", font=font(F_SEMI, 40), fill=(150, 156, 170))
    elif sc == 5:
        tag(d, "BONUS: PULSE IT")
        p = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.1)
        s = sph(2.5, round(0.15 + 0.85 * p, 2), size=760)
        im.alpha_composite(s, (160, 300)); d = ImageDraw.Draw(im)
        text_c(d, W / 2, 1110, "x  (sin(Time) * 0.5 + 0.5)", font(F_MONO, 46), fill=(63, 208, 255))
        text_c(d, W / 2, 1190, "shields  pickups  hover", font(F_SEMI, 44), fill=(170, 175, 190))
    elif sc == 6:
        p = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 0.8)
        s = sph(3.0, round(0.5 + 0.5 * p, 2), size=600)
        im.alpha_composite(s, (240, 380)); d = ImageDraw.Draw(im)
        text_c(d, W / 2, 1050, "FOLLOW", FBIG, fill=(255, 255, 255))
        text_c(d, W / 2, 1165, "daily Unity + Unreal tech-art tips", font(F_SEMI, 46), fill=(63, 208, 255))
    caption(d, LINES[sc])
    return im.convert("RGB")

def render_scene(sc, out):
    t0 = STARTS[sc]; t1 = STARTS[sc + 1] if sc + 1 < len(STARTS) else END
    n = round((t1 - t0) * FPS) if sc + 1 < len(STARTS) else round(END * FPS) - round(t0 * FPS)
    n = round(t1 * FPS) - round(t0 * FPS)
    tmp = out.replace(".mp4", ".tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                          "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(sc, i / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    else: raise SystemExit("ffmpeg failed " + out)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "preview":
        for sc, t in [(0, 3.0), (1, 2.0), (2, 4.0), (3, 4.0), (4, 2.5), (5, 0.2), (6, 1.0)]:
            frame(sc, t).save(f"/home/claude/short1/prev_{sc}.jpg", quality=88)
    else:
        for sc in map(int, sys.argv[2:]):
            render_scene(sc, f"/home/claude/short1/s{sc}.mp4")
