"""StoryZone episode: The Snowman's Scarf (emotional)."""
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
SCARF = (215, 40, 50)

def grad(top, bot):
    yy = np.linspace(0, 1, H)[:, None, None]
    return np.broadcast_to(np.array(top) * (1 - yy) + np.array(bot) * yy, (H, W, 3)).astype(np.uint8)
def base(top, bot): return Image.fromarray(grad(top, bot)).convert("RGBA")
def canvas(wu, hu, size):
    w, h = int(wu * size * S), int(hu * size * S); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); return im, ImageDraw.Draw(im), w / wu
def done(im, tilt=0, flip=False):
    out = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    if flip: out = out.transpose(Image.FLIP_LEFT_RIGHT)
    return out.rotate(tilt, resample=Image.BICUBIC, expand=True) if tilt else out

def snowman(t, talk=0.0, mood="happy", size=1.0, melt=0.0, scarf=True, wave=0.0):
    im, d, u = canvas(520, 760, size)
    sq = 1 - melt * 0.55
    by = 740 * u
    d.ellipse([60 * u - melt * 60 * u, by - 40 * u - 10 * u, 460 * u + melt * 60 * u, by + 10 * u], fill=(225, 235, 245))
    r1 = 170 * u * (1 - melt * 0.25); c1 = by - r1 * 1.9 * sq * 0.55 - 20 * u
    d.ellipse([260 * u - r1, c1 - r1 * sq, 260 * u + r1, c1 + r1 * sq], fill=(250, 252, 255), outline=OL, width=int(6 * u))
    r2 = 125 * u * (1 - melt * 0.25); c2 = c1 - r1 * sq - r2 * 0.75 * sq
    for k in range(3): d.ellipse([260 * u - 10 * u, c2 - 40 * u + k * 45 * u, 260 * u + 10 * u, c2 - 20 * u + k * 45 * u], fill=(50, 45, 50))
    for s in (-1, 1):
        sw = wave * math.sin(t * 6) * 25 * u if s == 1 else 0
        x0 = 260 * u + s * r2 * 0.9
        d.line([(x0, c2), (x0 + s * 120 * u, c2 - 70 * u - sw)], fill=(110, 75, 45), width=int(9 * u))
        d.line([(x0 + s * 95 * u, c2 - 55 * u - sw * 0.8), (x0 + s * 120 * u, c2 - 105 * u - sw)], fill=(110, 75, 45), width=int(7 * u))
    d.ellipse([260 * u - r2, c2 - r2 * sq, 260 * u + r2, c2 + r2 * sq], fill=(250, 252, 255), outline=OL, width=int(6 * u))
    r3 = 95 * u * (1 - melt * 0.2); c3 = c2 - r2 * sq - r3 * 0.8
    if scarf:
        d.rounded_rectangle([260 * u - r3 * 1.05, c3 + r3 * 0.65, 260 * u + r3 * 1.05, c3 + r3 * 1.0], 16 * u, fill=SCARF, outline=OL, width=int(4 * u))
        d.polygon([(300 * u, c3 + r3 * 0.9), (340 * u, c3 + r3 * 2.2), (380 * u, c3 + r3 * 2.0), (340 * u, c3 + r3 * 0.9)], fill=SCARF, outline=OL)
    d.ellipse([260 * u - r3, c3 - r3, 260 * u + r3, c3 + r3], fill=(250, 252, 255), outline=OL, width=int(6 * u))
    d.polygon([(260 * u, c3 + 5 * u), (330 * u, c3 + 22 * u), (260 * u, c3 + 30 * u)], fill=(245, 140, 40), outline=OL)
    eyes(d, 260 * u, c3 - 25 * u, 15 * u, t, mood, 1.0, u)
    mouth(d, 260 * u, c3 + 50 * u, 32 * u, talk, mood, u)
    if melt > 0.05:
        for k in range(4):
            p = (t * 0.8 + k / 4) % 1.0; dx = 160 * u + k * 70 * u
            d.ellipse([dx, c2 + p * 260 * u, dx + 12 * u, c2 + p * 260 * u + 20 * u], fill=(150, 200, 240))
    return done(im)

def robin(t, talk=0.0, mood="happy", size=1.0, flip=False, fly=False):
    im, d, u = canvas(300, 260, size)
    flap = math.sin(t * 22) if fly else 0.2
    d.polygon([(40 * u, 140 * u), (5 * u, 120 * u), (15 * u, 170 * u)], fill=(120, 85, 60), outline=OL)
    d.ellipse([30 * u, 90 * u, 210 * u, 220 * u], fill=(140, 100, 70), outline=OL, width=int(5 * u))
    d.ellipse([110 * u, 130 * u, 205 * u, 215 * u], fill=(235, 110, 60))
    d.polygon([(80 * u, 140 * u), (160 * u, 140 * u - flap * 70 * u), (130 * u, 175 * u)], fill=(110, 75, 55), outline=OL)
    hx, hy = 200 * u, 95 * u
    d.ellipse([hx - 60 * u, hy - 60 * u, hx + 60 * u, hy + 60 * u], fill=(140, 100, 70), outline=OL, width=int(5 * u))
    d.ellipse([hx - 30 * u, hy, hx + 50 * u, hy + 58 * u], fill=(235, 110, 60))
    d.polygon([(hx + 52 * u, hy), (hx + 92 * u, hy + 10 * u + talk * 10 * u), (hx + 52 * u, hy + 22 * u)], fill=(250, 190, 50), outline=OL)
    eyes(d, hx + 12 * u, hy - 15 * u, 12 * u, t, mood, 0.5, u)
    if not fly:
        for s in (0, 1): d.line([(100 * u + s * 40 * u, 215 * u), (100 * u + s * 40 * u, 250 * u)], fill=(240, 170, 60), width=int(6 * u))
    return done(im, flip=flip)

RNG = np.random.default_rng(10)
FLAKES = RNG.uniform(0, 1, (70, 3))
def snowfall(im, t, n=70, a=220):
    d = ImageDraw.Draw(im, "RGBA")
    for k in range(n):
        x0, y0, s = FLAKES[k]; y = ((y0 + t * (0.05 + 0.05 * s)) % 1.0) * H; x = x0 * W + math.sin(t + k) * 30
        r = 4 + 6 * s; d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a))

def hill(top, bot, ground=(235, 242, 250)):
    im = base(top, bot); d = ImageDraw.Draw(im)
    d.ellipse([-500, 1150, 1580, 2700], fill=ground, outline=(200, 215, 230), width=6)
    return im

def tree(d, x, y, s=1.0, leaves=None):
    d.polygon([(x - 30 * s, y), (x + 30 * s, y), (x + 15 * s, y - 500 * s), (x - 15 * s, y - 500 * s)], fill=(110, 75, 50), outline=OL)
    d.line([(x, y - 330 * s), (x + 260 * s, y - 460 * s)], fill=(110, 75, 50), width=int(24 * s))
    d.line([(x, y - 400 * s), (x - 220 * s, y - 520 * s)], fill=(110, 75, 50), width=int(20 * s))
    if leaves:
        d.ellipse([x - 300 * s, y - 720 * s, x + 300 * s, y - 400 * s], fill=leaves)
        for k in range(14):
            a = k / 14 * 6.28; d.ellipse([x + math.cos(a) * 260 * s - 120 * s, y - 560 * s + math.sin(a) * 150 * s - 90 * s, x + math.cos(a) * 260 * s + 120 * s, y - 560 * s + math.sin(a) * 150 * s + 90 * s], fill=leaves)

def env_of(i, t):
    ln = LINES[i]
    if ln["start"] <= t < ln["start"] + ln["dur"]: return ln["env"][min(int((t - ln["start"]) * FPS), len(ln["env"]) - 1)]
    return 0.0

def beat(i, t, lt):
    D = LINES[i]["dur"] + 0.28; u = min(1, lt / D); env = env_of(i, t)
    zoom, cx, cy = 1.0, W / 2, H / 2
    if i == 0:
        im = hill((120, 150, 200), (215, 225, 240)); snowfall(im, t)
        paste(im, snowman(t, mood="sad" if lt > 1 else "happy", size=0.9), 540, 1000)
        zoom = lerp(1.0, 1.15, ease(u)); cy = 1000
    elif i == 1:
        im = hill((120, 150, 200), (215, 225, 240)); snowfall(im, t, 40)
        k = ease(min(1, lt / 1.6))
        paste(im, snowman(t, mood="shock" if lt < 1.6 else "happy", size=0.9), 470, 1000)
        paste(im, robin(t, talk=env, size=0.8, fly=k < 1), lerp(1200, 720, k), lerp(400, 690, k) + (math.sin(t * 4) * 20 if k < 1 else 0))
        zoom, cx, cy = 1.1, 600, 900
    elif i == 2:
        im = hill((120, 150, 200), (215, 225, 240)); snowfall(im, t, 30)
        paste(im, snowman(t, talk=env, mood="smug" if env < 0.1 else "happy", size=1.4, wave=1.0), 540, 1000)
        paste(im, robin(t, size=0.55, flip=True), 860, 720)
        zoom, cy = 1.04, 950
    elif i == 3:
        im = base((15, 20, 55), (60, 60, 110)); d = ImageDraw.Draw(im, "RGBA")
        for k in range(90):
            x, y = (k * 211) % W, (k * 137) % 1000; tw = 0.5 + 0.5 * math.sin(t * 3 + k)
            d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 230, int(120 + 135 * tw)))
        d.ellipse([780, 150, 920, 290], fill=(250, 245, 220))
        d.ellipse([-500, 1250, 1580, 2700], fill=(170, 180, 215))
        snowfall(im, t, 25, 160)
        paste(im, snowman(t, mood="happy", size=0.85), 420, 1100)
        paste(im, robin(t, size=0.5), 620, 900)
        zoom = lerp(1.0, 1.06, u)
    elif i == 4:
        k = ease(u)
        im = base((lerp(120, 150, k), lerp(150, 205, k), lerp(200, 250, k)), (lerp(215, 250, k), lerp(225, 240, k), lerp(240, 210, k))); d = ImageDraw.Draw(im)
        d.ellipse([760, lerp(500, 180, k), 940, lerp(680, 360, k)], fill=(255, 220, 110))
        d.ellipse([-500, 1150, 1580, 2700], fill=(int(lerp(235, 140, k)), int(lerp(242, 200, k)), int(lerp(250, 110, k))))
        for f in range(8):
            if k > f / 8: x = 100 + f * 120; d.ellipse([x, 1300 + (f % 2) * 60, x + 30, 1330 + (f % 2) * 60], fill=(250, 210, 80))
        paste(im, snowman(t, mood="sad", size=0.9, melt=0.35 * k), 540, 1000 + 40 * k)
    elif i == 5:
        im = base((150, 205, 250), (250, 240, 210)); d = ImageDraw.Draw(im)
        d.ellipse([-500, 1150, 1580, 2700], fill=(140, 200, 110))
        paste(im, robin(t, talk=env, mood="sad", size=1.6), 540, 950)
        d = ImageDraw.Draw(im, "RGBA")
        p = (lt * 0.7) % 1.0; d.ellipse([650, 870 + p * 120, 670, 900 + p * 120], fill=(120, 190, 250, int(255 * (1 - p))))
        zoom, cy = 1.05, 950
    elif i == 6:
        im = base((150, 205, 250), (250, 240, 210)); d = ImageDraw.Draw(im)
        d.ellipse([-500, 1150, 1580, 2700], fill=(140, 200, 110))
        k = ease(min(1, max(0, (lt - 1.2) / 1.2)))
        paste(im, snowman(t, talk=env, mood="happy", size=1.0, melt=0.5, scarf=k < 0.05), 450, 1050)
        if k >= 0.05:
            sc = Image.new("RGBA", (300, 80), (0, 0, 0, 0)); ImageDraw.Draw(sc).rounded_rectangle([0, 0, 299, 79], 30, fill=SCARF, outline=OL, width=5)
            paste(im, sc.rotate(lerp(0, 20, k), expand=True, resample=Image.BICUBIC), lerp(460, 760, k), lerp(820, 760, k))
        paste(im, robin(t, mood="sad", size=0.7, flip=True), 820, 700)
        zoom, cy = 1.05, 950
    elif i == 7:
        im = base((150, 210, 250), (240, 245, 220)); d = ImageDraw.Draw(im)
        d.rectangle([0, 1450, W, H], fill=(130, 195, 100)); tree(d, 360, 1500, 1.3, (110, 180, 90))
        nx, ny = 720, 900
        d.ellipse([nx - 170, ny - 40, nx + 170, ny + 90], fill=(150, 105, 65), outline=OL, width=6)
        d.ellipse([nx - 150, ny - 60, nx + 150, ny + 40], fill=SCARF, outline=OL, width=5)
        for k in range(5): d.arc([nx - 140 + k * 50, ny - 55, nx - 80 + k * 50, ny + 5], 200, 340, fill=(160, 25, 35), width=5)
        paste(im, robin(t, mood="happy", size=0.75), nx, ny - 110)
        zoom = lerp(1.0, 1.12, ease(u)); cx, cy = 680, 950
    else:
        im = hill((120, 150, 200), (215, 225, 240)); snowfall(im, t)
        k = ease(min(1, lt / 2.0))
        paste(im, snowman(t, mood="happy", size=0.9, wave=1.0), 540, 1000)
        paste(im, robin(t, size=0.6, fly=k < 1), lerp(1100, 680, k), lerp(500, 690, k))
        im.alpha_composite(Image.new("RGBA", (W, H), (255, 220, 160, int(40 * k))))
        zoom = lerp(1.15, 1.0, ease(u)); cy = 1000
    if zoom != 1.0 or cx != W / 2:
        cw, ch = W / zoom, H / zoom
        x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    return im

m3.LINES = LINES; m3.EP = EP; m3.NAMECOL.update({"frost": (200, 225, 255), "robin": (240, 130, 80)})

def frame(t):
    i = 0
    for j, ln in enumerate(LINES):
        if t >= ln["start"] - 0.15: i = j
    lt = t - LINES[i]["start"]; im = beat(i, t, lt)
    if i > 0 and lt < 0.25: im = Image.blend(beat(i - 1, t, t - LINES[i - 1]["start"]), im, max(0, (lt + 0.15) / 0.4))
    m3.captions(im, i, t); d = ImageDraw.Draw(im)
    if t < 3.0:
        a = int(255 * min(1, t / 0.5) * (1 if t < 2.5 else (3.0 - t) / 0.5)); f = F(FB, 88)
        for r, s in enumerate(["The Snowman's", "Scarf"]):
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
        ts = [ln["start"] + ln["dur"] * 0.7 for ln in LINES]
        ims = [frame(t).resize((216, 384)) for t in ts]
        c = Image.new("RGB", (216 * 5, 384 * 2))
        for k, x in enumerate(ims): c.paste(x, ((k % 5) * 216, (k // 5) * 384))
        c.save("sheet.jpg", quality=85)
    else:
        part, parts = int(sys.argv[2]), int(sys.argv[3]); seg = TOTAL / parts
        render(part * seg, TOTAL if part == parts - 1 else (part + 1) * seg, f"part{part}.mp4")
