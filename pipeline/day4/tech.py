import sys, json, math, os, subprocess
import numpy as np
sys.path.insert(0, "/home/claude/short1")
import render as R
from PIL import Image, ImageDraw

W, H, FPS = R.W, R.H, R.FPS
DURS = json.load(open("/home/claude/day4/tech_durs.json"))
LINES = json.load(open("/home/claude/day4/tech.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.5
nx, ny, nz, mask, lam, edge = R.nx, R.ny, R.nz, R.mask, R.lam, R.edge
nzc = np.clip(nz, 0, 1)

def checker(u, v, k):
    return ((np.floor(u * k) + np.floor(v * k)) % 2).astype(np.float32)

STONE_A = np.array([0.85, 0.78, 0.66]); STONE_B = np.array([0.38, 0.3, 0.26])
def shade(c):
    col = c * (0.15 + 0.85 * lam)[..., None]
    a = edge
    return Image.fromarray((np.dstack([np.clip(col, 0, 1) * a[..., None], a]) * 255).astype(np.uint8), "RGBA")

def uv_sphere(rot=0.0, k=8):
    u = (np.arctan2(nx, nzc + 1e-6) / (2 * np.pi) + 0.5 + rot) * 3.0; v = np.arccos(np.clip(ny, -1, 1)) / np.pi * 0.35
    c = checker(u, v, k)[..., None]
    return shade(STONE_A * c + STONE_B * (1 - c))

def tri_sphere(blend=4.0, k=3.0, tint=False, offx=0.0, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot)
    wx_, wz_ = nx * ca + nzc * sa, -nx * sa + nzc * ca
    px, py, pz = wx_ + offx, ny, wz_
    wx, wy, wz = np.abs(wx_) ** blend, np.abs(ny) ** blend, np.abs(wz_) ** blend
    s = wx + wy + wz + 1e-6; wx, wy, wz = wx / s, wy / s, wz / s
    cx = checker(py, pz, k); cy = checker(px, pz, k); cz = checker(px, py, k)
    if tint:
        col = (wx[..., None] * (np.array([0.9, 0.3, 0.3]) * (0.5 + 0.5 * cx[..., None])) + wy[..., None] * (np.array([0.3, 0.85, 0.35]) * (0.5 + 0.5 * cy[..., None])) +
               wz[..., None] * (np.array([0.3, 0.5, 0.95]) * (0.5 + 0.5 * cz[..., None])))
    else:
        c = (wx * cx + wy * cy + wz * cz)[..., None]
        col = STONE_A * c + STONE_B * (1 - c)
    return shade(col)

def put(im, img, size, x, y): im.alpha_composite(img.resize((size, size), Image.LANCZOS), (x, y))

def frame(sc, t):
    im = Image.fromarray(R.BG).convert("RGBA"); d = ImageDraw.Draw(im); e = R.ease
    if sc == 0:
        R.tag(d, "TECH ART TIP")
        R.text_c(d, W / 2, 290, "NO MORE STRETCHING", R.font(R.F_BOLD, 84))
        R.text_c(d, W / 2, 395, "triplanar mapping", R.FMID, fill=(63, 208, 255))
        put(im, uv_sphere(t * 0.05), 430, 70, 560); put(im, tri_sphere(rot=t * 0.3), 430, 580, 560); d = ImageDraw.Draw(im)
        d.text((150, 1010), "UV mapped", font=R.font(R.F_SEMI, 44), fill=(255, 120, 120))
        d.text((680, 1010), "triplanar", font=R.font(R.F_SEMI, 44), fill=(120, 230, 120))
    elif sc in (1, 2):
        R.tag(d, "UNREAL ENGINE 5", (255, 255, 255))
        to = R.node(d, 20, 330, 300, "Texture Object", [], ["Tex"], (60, 90, 130))
        ts = R.node(d, 20, 500, 300, "Texture Size", [], ["400"], (90, 90, 50))
        wa = R.node(d, 340, 330, 480, "WorldAlignedTexture", ["TextureObject", "TextureSize"], ["XYZ Texture", "XY Texture", "Z Texture"], (60, 60, 70))
        o = R.node(d, 860, 560, 210, "Output", ["Base Color"], [], (50, 50, 55))
        R.wire(d, to["out:Tex"], wa["in:TextureObject"], e((t - 0.4) / 0.6) if sc == 1 else 1)
        if sc == 2:
            R.wire(d, ts["out:400"], wa["in:TextureSize"], e((t - 0.2) / 0.6), (240, 220, 120))
            R.wire(d, wa["out:XYZ Texture"], o["in:Base Color"], e((t - 1.0) / 0.7), (63, 208, 255))
        k = 3.0 if sc == 1 else 3.0 + 2.0 * (0.5 + 0.5 * math.sin(t * 1.2))
        put(im, tri_sphere(k=k, rot=t * 0.3), 520, 280, 820)
    elif sc == 3:
        R.tag(d, "WATCH OUT: SWIMMING", (255, 180, 80))
        off = math.sin(t * 1.5) * 0.5
        im2 = tri_sphere(offx=-off * 1.0)
        put(im, im2, 460, int(310 + off * 300), 560); d = ImageDraw.Draw(im)
        R.text_c(d, W / 2, 1100, "object moves, texture stays put", R.font(R.F_SEMI, 44), fill=(255, 180, 80))
    elif sc in (4, 5):
        R.tag(d, "UNITY SHADER GRAPH", (63, 208, 255))
        tn = R.node(d, 40, 330, 480, "Triplanar", ["Texture", "Position", "Normal", "Tile", "Blend"], ["Out"], (60, 90, 130))
        o = R.node(d, 640, 380, 400, "Fragment", ["Base Color"], [], (50, 50, 55))
        R.wire(d, tn["out:Out"], o["in:Base Color"], e((t - 0.4) / 0.6) if sc == 4 else 1, (63, 208, 255))
        if sc == 4:
            put(im, tri_sphere(rot=t * 0.3), 500, 290, 760)
        else:
            bl = 1.0 + 7.0 * (0.5 + 0.5 * math.sin(t * 1.3))
            put(im, tri_sphere(blend=bl, tint=True, rot=t * 0.3), 500, 290, 760); d = ImageDraw.Draw(im)
            R.text_c(d, W / 2, 1290, f"Blend  {bl:.1f}", R.font(R.F_BOLD, 56))
    elif sc == 6:
        R.tag(d, "PRO TIP: 3 SAMPLES")
        put(im, tri_sphere(tint=True, rot=t * 0.3), 300, 60, 420); put(im, tri_sphere(rot=t * 0.3), 300, 720, 420); d = ImageDraw.Draw(im)
        R.text_c(d, W / 2, 530, "=", R.FBIG)
        for i, (lab, c) in enumerate([("X plane", (255, 120, 120)), ("Y plane", (120, 230, 120)), ("Z plane", (120, 160, 255))]):
            d.rounded_rectangle([120, 820 + i * 120, 960, 910 + i * 120], 20, fill=(26, 29, 38), outline=c, width=4)
            R.text_c(d, W / 2, 838 + i * 120, lab + "  =  1 texture sample", R.font(R.F_SEMI, 42), fill=c)
    else:
        put(im, tri_sphere(rot=t * 0.3), 520, 280, 380); d = ImageDraw.Draw(im)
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
        c.save("/home/claude/day4/tech_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day4/t{sc}.mp4")
