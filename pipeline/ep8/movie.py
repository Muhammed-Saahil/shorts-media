"""StoryZone episode: The Dance That Draws a Map (fun fact)."""
import sys, json, math, os, subprocess, importlib.util
import numpy as np
from PIL import Image, ImageDraw
spec = importlib.util.spec_from_file_location("m3", "/home/claude/ep3/movie.py"); m3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m3)

W, H, FPS = 1080, 1920, 30
F, FB = m3.F, m3.FB
TL = json.load(open("timeline.json")); EP = json.load(open("ep.json"))
LINES = TL["lines"]; TOTAL = TL["total"] + 0.8
OL = (40, 35, 45); S = 2
lerp, ease, paste, eyes, mouth = m3.lerp, m3.ease, m3.paste, m3.eyes, m3.mouth

def grad(top, bot):
    yy = np.linspace(0, 1, H)[:, None, None]
    return np.broadcast_to(np.array(top) * (1 - yy) + np.array(bot) * yy, (H, W, 3)).astype(np.uint8)

def canvas(wu, hu, size):
    w, h = int(wu * size * S), int(hu * size * S); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); return im, ImageDraw.Draw(im), w / wu
def done(im, tilt=0, flip=False):
    out = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    if flip: out = out.transpose(Image.FLIP_LEFT_RIGHT)
    return out.rotate(tilt, resample=Image.BICUBIC, expand=True) if tilt else out

def bee(t, talk=0.0, mood="happy", size=1.0, bow=(240, 80, 120), tilt=0, flip=False, body=(250, 200, 40)):
    im, d, u = canvas(420, 380, size)
    flap = math.sin(t * 40)
    for s, ph in ((1, 0), (-1, 1)):
        a = 0.55 + 0.45 * flap * (1 if ph == 0 else -1)
        wx = 150 * u + s * 20 * u
        d.ellipse([wx - 70 * u, 40 * u + (1 - a) * 40 * u, wx + 40 * u, 170 * u], fill=(220, 240, 255, 190), outline=OL, width=int(4 * u))
    d.ellipse([40 * u, 140 * u, 290 * u, 320 * u], fill=body, outline=OL, width=int(7 * u))
    for k in range(3):
        x = 90 * u + k * 55 * u
        d.chord([x, 140 * u, x + 32 * u, 320 * u], 0, 360, fill=(50, 40, 40))
    d.polygon([(40 * u, 225 * u), (5 * u, 235 * u), (42 * u, 250 * u)], fill=(50, 40, 40))
    for k, s in enumerate((-1, 1)):
        lx = 180 * u + s * 40 * u; sw = math.sin(t * 6 + k) * 10 * u
        d.line([(lx, 300 * u), (lx + sw, 350 * u)], fill=OL, width=int(7 * u))
    hx, hy = 300 * u, 200 * u
    for s in (-1, 1):
        ax = hx + s * 28 * u; d.line([(ax, hy - 60 * u), (ax + s * 25 * u, hy - 120 * u)], fill=OL, width=int(5 * u))
        d.ellipse([ax + s * 25 * u - 12 * u, hy - 132 * u, ax + s * 25 * u + 12 * u, hy - 108 * u], fill=OL)
    d.ellipse([hx - 85 * u, hy - 80 * u, hx + 85 * u, hy + 85 * u], fill=body, outline=OL, width=int(7 * u))
    if bow:
        bx, by = hx + 45 * u, hy - 70 * u
        d.polygon([(bx, by), (bx - 40 * u, by - 25 * u), (bx - 40 * u, by + 25 * u)], fill=bow, outline=OL)
        d.polygon([(bx, by), (bx + 40 * u, by - 25 * u), (bx + 40 * u, by + 25 * u)], fill=bow, outline=OL)
        d.ellipse([bx - 12 * u, by - 12 * u, bx + 12 * u, by + 12 * u], fill=bow, outline=OL)
    for s in (-1, 1): d.ellipse([hx + s * 50 * u - 16 * u, hy + 20 * u, hx + s * 50 * u + 16 * u, hy + 40 * u], fill=(255, 150, 140))
    eyes(d, hx, hy - 10 * u, 20 * u, t, mood, 1.3 if bow else 2.1, u)
    mouth(d, hx, hy + 45 * u, 30 * u, talk, mood, u)
    return done(im, tilt, flip)

def flower(d, x, y, s, col, t=0.0):
    sw = math.sin(t * 1.5 + x * 0.01) * 6 * s
    d.line([(x, y), (x + sw, y - 120 * s)], fill=(70, 140, 60), width=max(2, int(8 * s)))
    cx, cy = x + sw, y - 120 * s
    for k in range(6):
        a = k / 6 * 6.283; px, py = cx + math.cos(a) * 26 * s, cy + math.sin(a) * 26 * s
        d.ellipse([px - 20 * s, py - 20 * s, px + 20 * s, py + 20 * s], fill=col, outline=OL, width=max(1, int(3 * s)))
    d.ellipse([cx - 16 * s, cy - 16 * s, cx + 16 * s, cy + 16 * s], fill=(255, 200, 40), outline=OL, width=max(1, int(3 * s)))

COLS = [(250, 110, 140), (180, 120, 240), (255, 160, 60), (250, 250, 250), (240, 80, 80)]
RNG = np.random.default_rng(8)
FL = [(float(RNG.uniform(-40, 1120)), float(RNG.uniform(0, 1)), int(RNG.integers(0, 5))) for _ in range(90)]

def field(t, sky=((120, 190, 250), (250, 235, 200))):
    im = Image.fromarray(grad(*sky)).convert("RGBA"); d = ImageDraw.Draw(im)
    d.ellipse([760, 160, 960, 360], fill=(255, 225, 120))
    d.polygon([(0, 1000), (350, 900), (750, 980), (1080, 880), (1080, H), (0, H)], fill=(140, 200, 100))
    d.rectangle([0, 1120, W, H], fill=(110, 180, 80))
    for x, r, c in sorted(FL, key=lambda f: f[1]):
        y = 1000 + r * 900; s = 0.45 + r * 0.9
        flower(d, x, y, s, COLS[c], t)
    return im

def hive_out(t):
    im = Image.fromarray(grad((130, 195, 245), (230, 240, 210))).convert("RGBA"); d = ImageDraw.Draw(im)
    d.rectangle([0, 1250, W, H], fill=(120, 185, 90))
    d.line([(540, 0), (540, 420)], fill=(110, 75, 45), width=20)
    d.rectangle([0, 380, W, 430], fill=(110, 75, 45))
    for k in range(6):
        w = 300 + k * 40 - (k > 3) * (k - 3) * 120; y = 430 + k * 110
        d.rounded_rectangle([540 - w, y, 540 + w, y + 120], 60, fill=(240, 180, 60), outline=OL, width=7)
    d.ellipse([480, 900, 600, 990], fill=(60, 40, 30))
    return im

HEX_CACHE = {}
def comb():
    if "c" in HEX_CACHE: return HEX_CACHE["c"].copy()
    im = Image.new("RGBA", (W, H), (150, 95, 30, 255)); d = ImageDraw.Draw(im)
    r = 70; hw = r * math.sqrt(3)
    for row in range(-1, int(H / (r * 1.5)) + 2):
        for col in range(-1, int(W / hw) + 2):
            cx = col * hw + (row % 2) * hw / 2; cy = row * r * 1.5
            pts = [(cx + r * 0.92 * math.cos(math.radians(60 * k + 30)), cy + r * 0.92 * math.sin(math.radians(60 * k + 30))) for k in range(6)]
            fill = (250, 190, 60) if (row * 7 + col * 3) % 5 else (255, 215, 110)
            d.polygon(pts, fill=fill, outline=(170, 110, 30))
    HEX_CACHE["c"] = im; return im.copy()

def waggle_pos(p, run=1.0):
    """figure-eight: straight waggle run up the middle, then loop back right/left alternately."""
    L = 380 * run; cyc = p % 2.0; side = 1 if cyc < 1 else -1; q = cyc % 1.0
    x0, y0 = 540, 1150
    if q < 0.55:
        k = q / 0.55; return x0 + math.sin(k * 60) * 22, y0 - k * L, True
    k = (q - 0.55) / 0.45; a = math.pi * k
    return x0 + side * math.sin(a) * 170, y0 - L / 2 - math.cos(a) * L / 2, False

def sun_inset(d, x, y):
    d.rounded_rectangle([x, y, x + 260, y + 260], 30, fill=(140, 200, 250), outline=OL, width=6)
    d.ellipse([x + 90, y + 30, x + 170, y + 110], fill=(255, 220, 90), outline=OL, width=4)
    d.rectangle([x + 6, y + 200, x + 254, y + 254], fill=(120, 185, 90))
    d.line([(x + 130, y + 210), (x + 130, y + 125)], fill=(230, 50, 60), width=10)
    d.polygon([(x + 130, y + 112), (x + 112, y + 140), (x + 148, y + 140)], fill=(230, 50, 60))

def arrow_up(d, x, y0, y1, col=(230, 50, 60)):
    d.line([(x, y0), (x, y1 + 30)], fill=col, width=14)
    d.polygon([(x, y1), (x - 34, y1 + 50), (x + 34, y1 + 50)], fill=col)

def env_of(i, t):
    ln = LINES[i]
    if ln["start"] <= t < ln["start"] + ln["dur"]: return ln["env"][min(int((t - ln["start"]) * FPS), len(ln["env"]) - 1)]
    return 0.0

def swarm(im, t, n, x0, y0, x1, y1, spread, size=0.18, seed=0):
    r = np.random.default_rng(seed)
    for k in range(n):
        off = r.uniform(0, 1); sp = r.uniform(0.6, 1.0)
        p = (t * 0.25 * sp + off) % 1.0
        x = lerp(x0, x1, p) + math.sin(t * 3 + k) * spread; y = lerp(y0, y1, p) + math.cos(t * 2.5 + k * 1.7) * spread
        paste(im, bee(t + k, size=size, bow=None, flip=x1 < x0), x, y)

def beat(i, t, lt):
    D = LINES[i]["dur"] + 0.28; u = min(1, lt / D); env = env_of(i, t)
    zoom, cx, cy = 1.0, W / 2, H / 2
    if i == 0:
        im = field(t)
        paste(im, bee(t, size=0.75), lerp(-150, 560, ease(u * 1.3)), 820 + math.sin(t * 3) * 30)
        zoom = lerp(1.0, 1.12, ease(u)); cy = 900
    elif i == 1:
        im = field(t); d = ImageDraw.Draw(im, "RGBA")
        for k in range(10):
            a = k / 10 * 6.283 + t; rr = 280 + math.sin(t * 3 + k) * 30
            sx, sy = 540 + math.cos(a) * rr, 1000 + math.sin(a) * rr * 0.6
            d.regular_polygon((sx, sy, 16), 4, rotation=t * 90, fill=(255, 255, 255, 200))
        paste(im, bee(t, talk=env, mood="happy", size=1.25, tilt=math.sin(t * 2) * 5), 540, 980 + math.sin(t * 3) * 20)
        zoom, cy = 1.05, 1000
    elif i == 2:
        im = hive_out(t); d = ImageDraw.Draw(im)
        swarm(im, t, 10, 150, 1100, 930, 1100, 60, 0.22, 3)
        f = F(FB, 150)
        for k, (qx, qy) in enumerate(((240, 1350), (540, 1300), (830, 1360))):
            bob = math.sin(t * 4 + k) * 15; a = max(0, min(1, (lt - k * 0.5) / 0.3))
            if a > 0: d.text((qx - 40, qy + bob), "?", font=f, fill=(255, 255, 255), stroke_width=10, stroke_fill=OL)
        zoom = lerp(1.0, 1.08, u); cy = 900
    elif i == 3:
        im = Image.fromarray(grad((110, 180, 245), (210, 235, 255))).convert("RGBA"); d = ImageDraw.Draw(im)
        for k in range(4):
            x = (k * 330 - t * 120) % 1400 - 200; d.ellipse([x, 300 + k * 260, x + 260, 400 + k * 260], fill=(255, 255, 255))
        d.rectangle([0, 1500, W, H], fill=(120, 185, 90))
        hx = lerp(1250, 820, ease(u)); d.rounded_rectangle([hx - 150, 1180, hx + 150, 1500], 60, fill=(240, 180, 60), outline=OL, width=7)
        d.ellipse([hx - 40, 1380, hx + 40, 1440], fill=(60, 40, 30))
        paste(im, bee(t, size=0.8, tilt=-8), lerp(260, 560, ease(u)), lerp(900, 1100, ease(u)) + math.sin(t * 4) * 25)
    elif i in (4, 5):
        im = comb(); d = ImageDraw.Draw(im, "RGBA")
        run = 1.0 if i == 4 else 1.6
        p = lt * 0.55
        if i == 4:
            arrow_up(d, 540, 1300, 650); sun_inset(d, 770, 170)
            R = 360
            for k, ang in enumerate((-80, -55, 55, 80)):
                a = math.radians(ang - 90); paste(im, bee(t + k, size=0.32, bow=None, flip=ang < 0, body=(235, 185, 45)), 540 + math.cos(a) * R * 1.0, 950 + math.sin(a) * R * 0.9 + 420)
        else:
            bar = 600 * min(1, lt / 2.5)
            d.rounded_rectangle([140, 230, 940, 330], 50, fill=(255, 255, 255, 220), outline=OL, width=6)
            d.rounded_rectangle([150, 240, 150 + bar + 80, 320], 40, fill=(120, 200, 90))
            for k, s in enumerate(["near", "far"]):
                d.text((160 + k * 640, 345), s, font=F(FB, 52), fill=(255, 255, 255), stroke_width=6, stroke_fill=OL)
            flower(d, 190 + bar + 40, 330, 0.5, COLS[0], t)
        x, y, wag = waggle_pos(p, run if i == 5 else 1.0)
        if i == 5: y = y + 120
        trail = []
        for k in range(30):
            tx, ty, _ = waggle_pos(max(0, p - k * 0.02), run if i == 5 else 1.0); trail.append((tx, ty + (120 if i == 5 else 0)))
        d.line(trail, fill=(255, 255, 255, 170), width=10)
        paste(im, bee(t, talk=env, size=0.85, tilt=math.sin(t * 60) * 12 if wag else 0), x, y)
        zoom = 1.0
    elif i == 6:
        im = comb(); im.alpha_composite(Image.new("RGBA", (W, H), (255, 230, 150, 60)))
        paste(im, bee(t, size=0.55, mood="smug"), 260, 1250 + math.sin(t * 3) * 15)
        paste(im, bee(t + 1, talk=env, size=1.25, bow=None, body=(240, 175, 50), tilt=math.sin(t * 3) * 4), 640, 950 + abs(math.sin(t * 5)) * -30)
        zoom, cy = 1.04, 1000
    elif i == 7:
        im = field(t)
        hx = 160; d = ImageDraw.Draw(im)
        d.rounded_rectangle([hx - 110, 820, hx + 110, 1060], 50, fill=(240, 180, 60), outline=OL, width=6)
        swarm(im, t, 26, 140, 900, 1150, 1050, 90, 0.17, 5)
        paste(im, bee(t, size=0.5), lerp(200, 800, ease(u)), 820 + math.sin(t * 3) * 20)
        zoom = lerp(1.15, 1.0, ease(u)); cy = 1000
    else:
        im = Image.fromarray(grad((255, 210, 90), (240, 150, 60))).convert("RGBA"); d = ImageDraw.Draw(im)
        d.rounded_rectangle([90, 560, 990, 1050], 50, fill=(255, 250, 235), outline=OL, width=8)
        f = F(FB, 86); s = "TRUE FACT"; tw = d.textlength(s, font=f); d.text(((W - tw) / 2, 600), s, font=f, fill=(220, 120, 20))
        for r, s in enumerate(["Honeybees share where", "flowers are with the", "waggle dance."]):
            f = F(FB, 54); tw = d.textlength(s, font=f); d.text(((W - tw) / 2, 730 + r * 75), s, font=f, fill=(50, 40, 40))
        paste(im, bee(t, size=0.7, tilt=math.sin(t * 50) * 10), 540 + math.sin(t * 2) * 200, 1250)
    if zoom != 1.0 or cx != W / 2:
        cw, ch = W / zoom, H / zoom
        x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    return im

m3.LINES = LINES; m3.EP = EP; m3.NAMECOL.update({"juno": (255, 210, 70), "pip": (255, 180, 90)})

def frame(t):
    i = 0
    for j, ln in enumerate(LINES):
        if t >= ln["start"] - 0.15: i = j
    lt = t - LINES[i]["start"]; im = beat(i, t, lt)
    if i > 0 and lt < 0.25 and i != 5: im = Image.blend(beat(i - 1, t, t - LINES[i - 1]["start"]), im, max(0, (lt + 0.15) / 0.4))
    m3.captions(im, i, t); d = ImageDraw.Draw(im)
    if t < 3.0:
        a = int(255 * min(1, t / 0.5) * (1 if t < 2.5 else (3.0 - t) / 0.5)); f = F(FB, 84)
        for r, s in enumerate(["The Dance That", "Draws a Map"]):
            tw = d.textlength(s, font=f); d.text(((W - tw) / 2, 140 + r * 100), s, font=f, fill=(255, 255, 255, a), stroke_width=10, stroke_fill=(30, 25, 50))
    if t > TOTAL - 1.4:
        f = F(FB, 54); s = "Follow StoryZone for more"; tw = d.textlength(s, font=f)
        d.text(((W - tw) / 2, 140), s, font=f, fill=(255, 255, 255), stroke_width=8, stroke_fill=(30, 25, 50))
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
        ts = [ln["start"] + ln["dur"] * 0.6 for ln in LINES]
        ims = [frame(t).resize((216, 384)) for t in ts]
        c = Image.new("RGB", (216 * 5, 384 * 2))
        for k, x in enumerate(ims): c.paste(x, ((k % 5) * 216, (k // 5) * 384))
        c.save("sheet.jpg", quality=85)
    else:
        part, parts = int(sys.argv[2]), int(sys.argv[3]); seg = TOTAL / parts
        render(part * seg, TOTAL if part == parts - 1 else (part + 1) * seg, f"part{part}.mp4")
