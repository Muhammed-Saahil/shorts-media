"""StoryZone episode: Hold My Paw (fun fact: sea otters hold paws while sleeping)."""
import sys, json, math, os, subprocess, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
spec = importlib.util.spec_from_file_location("m3", "/home/claude/ep3/movie.py"); m3 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m3)  # loads helpers (uses this folder's timeline.json harmlessly)

W, H, FPS = 1080, 1920, 30
F, FB, FI = m3.F, m3.FB, m3.FI
TL = json.load(open("timeline.json")); EP = json.load(open("ep.json"))
LINES = TL["lines"]; TOTAL = TL["total"] + 0.8
OL = (45, 35, 40); S = 2
lerp, ease, paste = m3.lerp, m3.ease, m3.paste
rng = np.random.default_rng(31)
YY = np.linspace(0, 1, H)[:, None, None]
def grad(top, bot): return np.broadcast_to(np.array(top) * (1 - YY) + np.array(bot) * YY, (H, W, 3)).astype(np.uint8)

def otter(t, size=1.0, pup=False, sleeping=False, talk=0.0, mood="happy", reach=None, ph=0.0):
    """Floating on back, head to the right. reach=(dx,dy) in 1x px from paw base to target: extend arm."""
    w, h = int(620 * size * S), int(420 * size * S); u = w / 620
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fur = (150, 100, 65) if not pup else (175, 130, 90); belly = (200, 160, 120) if not pup else (215, 185, 150)
    face = (235, 215, 190); bob = math.sin(t * 1.6 + ph) * 5 * u
    # tail + feet (left)
    d.ellipse([20 * u, 230 * u + bob, 170 * u, 290 * u + bob], fill=fur, outline=OL, width=int(6 * u))
    for k in range(2):
        d.ellipse([(110 + k * 40) * u, (150 + k * 10) * u + bob, (170 + k * 40) * u, (215 + k * 10) * u + bob], fill=(90, 60, 40), outline=OL, width=int(5 * u))
    # body
    d.ellipse([110 * u, 180 * u + bob, 470 * u, 330 * u + bob], fill=fur, outline=OL, width=int(7 * u))
    d.ellipse([150 * u, 185 * u + bob, 440 * u, 260 * u + bob], fill=belly)
    # head
    hx, hy = 480 * u, 215 * u + bob
    d.ellipse([hx - 95 * u, hy - 85 * u, hx + 95 * u, hy + 85 * u], fill=fur, outline=OL, width=int(7 * u))
    d.ellipse([hx - 75 * u, hy - 50 * u, hx + 80 * u, hy + 75 * u], fill=face)
    d.ellipse([hx - 95 * u, hy - 95 * u, hx - 55 * u, hy - 55 * u], fill=fur, outline=OL, width=int(5 * u))
    ey = hy - 5 * u
    for s in (-1, 1):
        ex = hx + s * 35 * u
        if sleeping or (t * 0.8 + ph) % 3.4 < 0.1:
            d.arc([ex - 16 * u, ey - 8 * u, ex + 16 * u, ey + 14 * u], 200, 340, fill=OL, width=int(6 * u))
        else:
            r = 15 * u * (1.25 if mood == "shock" else 1)
            d.ellipse([ex - r, ey - r * 1.1, ex + r, ey + r * 1.1], fill=(25, 20, 25))
            d.ellipse([ex - r * 0.5, ey - r * 0.8, ex, ey - r * 0.3], fill=(255, 255, 255))
    d.ellipse([hx - 16 * u, hy + 18 * u, hx + 16 * u, hy + 38 * u], fill=(40, 30, 30))
    my = hy + 48 * u
    if talk > 0.08:
        mh = (8 + talk * 24) * u; d.ellipse([hx - 16 * u, my - 4 * u, hx + 16 * u, my + mh], fill=(110, 40, 50), outline=OL, width=int(4 * u))
    elif mood == "shock":
        d.ellipse([hx - 10 * u, my, hx + 10 * u, my + 20 * u], fill=(110, 40, 50))
    else:
        d.arc([hx - 22 * u, my - 14 * u, hx + 22 * u, my + 10 * u], 20, 160, fill=OL, width=int(5 * u))
    for s in (-1, 1):
        for k in (-1, 1):
            d.line([(hx + s * 30 * u, hy + 30 * u + k * 6 * u), (hx + s * 85 * u, hy + 24 * u + k * 14 * u)], fill=(90, 70, 60), width=int(3 * u))
    # paws on belly; one may reach
    paws = [(300 * u, 190 * u + bob), (370 * u, 185 * u + bob)]
    for i, (px, py) in enumerate(paws):
        if reach is not None and i == (0 if reach[0] < 0 else 1):
            tx, ty = px + reach[0] * S, py + reach[1] * S
            d.line([(px, py), (tx, ty)], fill=OL, width=int(28 * u)); d.line([(px, py), (tx, ty)], fill=fur, width=int(18 * u))
            d.ellipse([tx - 20 * u, ty - 18 * u, tx + 20 * u, ty + 18 * u], fill=(90, 60, 40), outline=OL, width=int(4 * u))
        else:
            d.ellipse([px - 22 * u, py - 22 * u, px + 22 * u, py + 18 * u], fill=(90, 60, 40), outline=OL, width=int(4 * u))
    if sleeping:
        f = F(FB, int(40 * u)); zz = (t * 0.7 + ph) % 1.0
        d.text((hx + 60 * u, hy - 120 * u - zz * 40 * u), "z", font=f, fill=(255, 255, 255, int(255 * (1 - zz))))
    return im.resize((w // S, h // S), Image.LANCZOS)

KELP = [(rng.uniform(0, W), rng.uniform(0.6, 1.0), rng.uniform(0, 6)) for _ in range(9)]
STARS = [(rng.integers(0, W), rng.integers(0, 900), rng.random()) for _ in range(160)]

def sky(kind, t):
    if kind == "day": im = Image.fromarray(grad((110, 190, 245), (210, 238, 255))).convert("RGBA")
    elif kind == "sunset": im = Image.fromarray(grad((250, 140, 110), (255, 210, 150))).convert("RGBA")
    elif kind == "night": im = Image.fromarray(grad((10, 15, 45), (40, 45, 95))).convert("RGBA")
    else: im = Image.fromarray(grad((255, 170, 150), (255, 225, 190))).convert("RGBA")
    d = ImageDraw.Draw(im)
    if kind == "night":
        for x, y, b in STARS:
            v = int(150 + 100 * (0.5 + 0.5 * math.sin(t * 3 + b * 20))); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(v, v, 255))
        d.ellipse([720, 180, 900, 360], fill=(250, 245, 220))
    elif kind == "sunset": d.ellipse([380, 760, 700, 1080], fill=(255, 200, 120))
    elif kind == "dawn": d.ellipse([420, 820, 660, 1060], fill=(255, 230, 160))
    else: d.ellipse([800, 160, 960, 320], fill=(255, 240, 170))
    return im

def water(im, kind, t, wl=1050, current=0.0):
    wc = {"day": (40, 130, 190), "sunset": (150, 90, 120), "night": (15, 30, 70), "dawn": (170, 120, 140)}[kind]
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    pts = [(0, H)] + [(x, wl + math.sin(x * 0.012 + t * 1.5) * 10 + math.sin(x * 0.03 - t * 2) * 5) for x in range(0, W + 20, 20)] + [(W, H)]
    d.polygon(pts, fill=wc + (215,))
    for k in range(10):
        y = wl + 60 + k * 85; off = (t * (60 + current * 200) + k * 140) % (W + 400) - 200
        d.line([(off, y), (off + 140, y)], fill=(255, 255, 255, 60 + int(current * 80)), width=5)
    for kx, kh, kp in KELP:
        top = wl + 10; bot = H
        pts = [(kx + math.sin(y * 0.01 + t + kp) * 25, y) for y in range(int(top), bot, 40)]
        if len(pts) > 1: d.line(pts, fill=(60, 120, 50, 200), width=14)
    im.alpha_composite(L)

def env_of(i, t):
    ln = LINES[i]
    if ln["start"] <= t < ln["start"] + ln["dur"]: return ln["env"][min(int((t - ln["start"]) * FPS), len(ln["env"]) - 1)]
    return 0.0

def raft(im, t, n, wl, sleeping=True, size=0.62, x0=170, gap=245):
    for k in range(n):
        x = x0 + k * gap; y = wl - 40 + math.sin(t + k) * 6
        paste(im, otter(t, size=size, pup=(k == 1), sleeping=sleeping, ph=k * 1.3, reach=(-70, 10) if k > 0 else None), x, y)

def beat(i, t, lt):
    D = LINES[i]["dur"] + 0.28; u = min(1, lt / D); env = env_of(i, t)
    zoom, cx, cy = 1.0, W / 2, H / 2
    if i == 0:
        im = sky("day", t); paste(im, otter(t, size=0.9), 540, 990); paste(im, otter(t, size=0.45, pup=True, ph=1), 600, 905)
        water(im, "day", t); zoom = lerp(1.0, 1.1, u); cy = 1000
    elif i == 1:
        im = sky("sunset", t); paste(im, otter(t, size=1.1), 470, 980); paste(im, otter(t, size=0.62, pup=True, talk=env, mood="worried", ph=1), 560, 870)
        water(im, "sunset", t); zoom, cx, cy = 1.2, 560, 920
    elif i == 2:
        im = sky("sunset", t); paste(im, otter(t, size=1.2, talk=env), 520, 990)
        paste(im, otter(t, size=0.6, pup=True, ph=1, reach=(-70, 25)), 820, 1010)
        water(im, "sunset", t); zoom, cx, cy = 1.15, 620, 960
    elif i == 3:
        im = sky("night", t); paste(im, otter(t, size=0.8, sleeping=True), 330, 1010)
        paste(im, otter(t, size=0.45, pup=True, sleeping=True, ph=1), lerp(560, 860, ease(u)), 1020)
        water(im, "night", t, current=1.0); zoom = lerp(1.0, 1.08, u); cy = 1000
    elif i == 4:
        im = sky("night", t); paste(im, otter(t, size=1.0, pup=True, talk=env, mood="shock", ph=1), 560, 1000)
        water(im, "night", t, current=1.0); zoom, cy = 1.2, 980
    elif i == 5:
        im = sky("night", t)
        k = ease(u * 1.4)
        paste(im, otter(t, size=0.62, sleeping=True, reach=(lerp(0, 90, k), 0) if k < 1 else (90, 0)), 330, 1010)
        paste(im, otter(t, size=0.42, pup=True, sleeping=k > 0.8, mood="shock" if k < 0.8 else "happy", ph=1), lerp(700, 560, k), 1015)
        n_extra = int(u * 3.2)
        for j in range(n_extra):
            paste(im, otter(t, size=0.5, sleeping=True, ph=j + 3, reach=(-80, 0)), 760 + j * 190, 1005)
        water(im, "night", t, current=0.4); zoom = lerp(1.1, 1.0, u); cx = lerp(450, 560, u); cy = 1000
    elif i == 6:
        im = sky("dawn", t); raft(im, t, 4, 1060); water(im, "dawn", t, wl=1060); zoom = lerp(1.0, 1.06, u); cy = 1000
    else:
        im = sky("day", t); raft(im, t, 4, 1060, sleeping=True); water(im, "day", t, wl=1060); d = ImageDraw.Draw(im)
        a = min(1, lt / 0.5)
        d.rounded_rectangle([120, 260, 960, 640], 36, fill=(255, 255, 255, int(235 * a)), outline=OL, width=6)
        d.rounded_rectangle([380, 220, 700, 300], 30, fill=(255, 200, 60, int(255 * a)), outline=OL, width=5)
        tw = d.textlength("TRUE FACT", font=F(FB, 50)); d.text((540 - tw / 2, 232), "TRUE FACT", font=F(FB, 50), fill=(40, 30, 40))
        for r, s in enumerate(["Sea otters hold paws", "while they sleep", "so they don't drift apart."]):
            f = F(FB, 58); tw = d.textlength(s, font=f); d.text((540 - tw / 2, 340 + r * 86), s, font=f, fill=(40, 30, 40, int(255 * a)))
    if zoom != 1.0:
        cw, ch = W / zoom, H / zoom
        x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    return im

m3.LINES = LINES; m3.EP = EP; m3.NAMECOL.update({"pip": (255, 210, 150), "mom": (200, 160, 120)})

def frame(t):
    i = 0
    for j, ln in enumerate(LINES):
        if t >= ln["start"] - 0.15: i = j
    lt = t - LINES[i]["start"]; im = beat(i, t, lt)
    if i > 0 and lt < 0.25: im = Image.blend(beat(i - 1, t, t - LINES[i - 1]["start"]), im, max(0, (lt + 0.15) / 0.4))
    m3.captions(im, i, t); d = ImageDraw.Draw(im)
    if t < 3.0:
        a = int(255 * min(1, t / 0.5) * (1 if t < 2.5 else (3.0 - t) / 0.5)); f = F(FB, 96)
        tw = d.textlength(EP["title"], font=f); d.text(((W - tw) / 2, 170), EP["title"], font=f, fill=(255, 255, 255, a), stroke_width=10, stroke_fill=(30, 25, 50))
    if t > TOTAL - 1.4:
        f = F(FB, 54); s = "Follow StoryZone for more"; tw = d.textlength(s, font=f)
        d.text(((W - tw) / 2, 120), s, font=f, fill=(255, 255, 255), stroke_width=8, stroke_fill=(30, 25, 50))
    return im.convert("RGB")

def render(a, b, out):
    n0, n1 = round(a * FPS), round(b * FPS); tmp = out.replace(".mp4", ".tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(n0, n1): p.stdin.write(frame(f / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    else: raise SystemExit("fail")

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        ims = [frame(ln["start"] + ln["dur"] * 0.6).resize((270, 480)) for ln in LINES]
        c = Image.new("RGB", (270 * 4, 480 * 2))
        for k, x in enumerate(ims): c.paste(x, ((k % 4) * 270, (k // 4) * 480))
        c.save("sheet.jpg", quality=85)
    else:
        part, parts = int(sys.argv[2]), int(sys.argv[3]); seg = TOTAL / parts
        render(part * seg, TOTAL if part == parts - 1 else (part + 1) * seg, f"part{part}.mp4")
