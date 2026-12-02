"""StoryZone episode: The Pineapple Who Wanted a Hug (funny)."""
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

def limbs(d, u, cx, cy, w, h, t, wave=0.0, hug=0.0, col=OL):
    for s_ in (-1, 1):
        x0 = cx + s_ * w * 0.48; y0 = cy + h * 0.05
        ang = (-0.6 - wave * (0.5 + 0.5 * math.sin(t * 8)) if s_ == 1 else -0.6) * (1 - hug) + hug * -1.4
        x1 = x0 + s_ * math.cos(ang) * 90 * u * (1 - hug * 0.5); y1 = y0 + math.sin(-ang) * -90 * u
        if hug > 0: x1 = x0 + s_ * (90 - 140 * hug) * u; y1 = y0 - 20 * u
        d.line([(x0, y0), (x1, y1)], fill=col, width=int(8 * u)); d.ellipse([x1 - 12 * u, y1 - 12 * u, x1 + 12 * u, y1 + 12 * u], fill=col)
    for s_ in (-1, 1):
        lx = cx + s_ * w * 0.2; ly = cy + h * 0.47; sw = math.sin(t * 7 + s_) * 6 * u
        d.line([(lx, ly), (lx + sw, ly + 70 * u)], fill=col, width=int(8 * u)); d.ellipse([lx + sw - 22 * u, ly + 58 * u, lx + sw + 18 * u, ly + 80 * u], fill=col)

def pineapple(t, talk=0.0, mood="happy", size=1.0, wave=0.0, hug=0.0, tilt=0):
    im, d, u = canvas(420, 640, size)
    cx, cy, w, h = 210 * u, 380 * u, 240 * u, 300 * u
    for k in range(5):
        a = -0.9 + k * 0.45; d.polygon([(cx, cy - h * 0.45), (cx + math.sin(a) * 130 * u, cy - h * 0.45 - math.cos(a) * 190 * u), (cx + math.sin(a) * 40 * u + 20 * u, cy - h * 0.45)], fill=(70, 160, 70), outline=OL)
    limbs(d, u, cx, cy, w, h, t, wave, hug)
    d.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=(245, 190, 50), outline=OL, width=int(7 * u))
    for k in range(-3, 4):
        d.line([(cx - w / 2 + 20 * u, cy + k * 45 * u - 60 * u), (cx + w / 2 - 20 * u, cy + k * 45 * u + 60 * u)], fill=(200, 140, 40), width=int(4 * u))
        d.line([(cx - w / 2 + 20 * u, cy + k * 45 * u + 60 * u), (cx + w / 2 - 20 * u, cy + k * 45 * u - 60 * u)], fill=(200, 140, 40), width=int(4 * u))
    for k in range(10):
        a = k / 10 * 6.28; px, py = cx + math.cos(a) * w / 2, cy + math.sin(a) * h / 2
        d.polygon([(px, py), (px + math.cos(a) * 24 * u, py + math.sin(a) * 24 * u), (px + math.cos(a + 0.3) * 6 * u, py + math.sin(a + 0.3) * 6 * u)], fill=(140, 100, 40))
    eyes(d, cx, cy - 40 * u, 20 * u, t, mood, 1.4, u); mouth(d, cx, cy + 30 * u, 36 * u, talk, mood, u)
    return done(im, tilt)

def apple(t, talk=0.0, mood="happy", size=1.0, roll=0.0):
    im, d, u = canvas(360, 440, size)
    cx, cy, r = 180 * u, 220 * u, 140 * u
    d.line([(cx, cy - r + 10 * u), (cx + 10 * u, cy - r - 40 * u)], fill=(110, 75, 45), width=int(9 * u))
    d.ellipse([cx + 10 * u, cy - r - 50 * u, cx + 80 * u, cy - r - 15 * u], fill=(90, 170, 70), outline=OL, width=int(4 * u))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(220, 50, 55), outline=OL, width=int(7 * u))
    d.ellipse([cx - r * 0.6, cy - r * 0.6, cx - r * 0.25, cy - r * 0.2], fill=(250, 140, 140))
    eyes(d, cx, cy - 20 * u, 18 * u, t, mood, 1.4, u); mouth(d, cx, cy + 40 * u, 32 * u, talk, mood, u)
    return done(im, roll)

def balloon(t, size=1.0, popped=0.0):
    im, d, u = canvas(320, 600, size)
    cx, cy = 160 * u, 170 * u
    if popped <= 0:
        d.ellipse([cx - 120 * u, cy - 150 * u, cx + 120 * u, cy + 150 * u], fill=(240, 90, 160), outline=OL, width=int(6 * u))
        d.ellipse([cx - 70 * u, cy - 110 * u, cx - 30 * u, cy - 50 * u], fill=(255, 190, 220))
        d.polygon([(cx - 15 * u, cy + 150 * u), (cx + 15 * u, cy + 150 * u), (cx, cy + 170 * u)], fill=(240, 90, 160), outline=OL)
        eyes(d, cx, cy - 10 * u, 16 * u, t, "happy", 1.3, u); mouth(d, cx, cy + 50 * u, 28 * u, 0, "happy", u)
    else:
        for k in range(8):
            a = k / 8 * 6.28; r = 60 * u + popped * 160 * u
            px, py = cx + math.cos(a) * r, cy + math.sin(a) * r
            d.polygon([(px, py), (px + 30 * u, py + 10 * u), (px + 10 * u, py + 30 * u)], fill=(240, 90, 160), outline=OL)
    pts = [(cx, cy + 170 * u + k * 20 * u) for k in range(20)]
    pts = [(x + math.sin(t * 3 + k * 0.5) * 10 * u, y) for k, (x, y) in enumerate(pts)]
    d.line(pts, fill=(80, 80, 90), width=int(3 * u))
    return done(im)

def cactus(t, talk=0.0, mood="smug", size=1.0, hug=0.0):
    im, d, u = canvas(440, 720, size)
    cx = 220 * u
    d.polygon([(cx - 130 * u, 600 * u), (cx + 130 * u, 600 * u), (cx + 110 * u, 710 * u), (cx - 110 * u, 710 * u)], fill=(200, 110, 70), outline=OL)
    for s_ in (-1, 1):
        ay = 330 * u - hug * 60 * u; ax = cx + s_ * 80 * u
        tipx = ax + s_ * (90 - 160 * hug) * u
        d.rounded_rectangle([min(ax, tipx) - 5 * u, ay - 30 * u, max(ax, tipx) + 5 * u, ay + 30 * u], 30 * u, fill=(80, 170, 90), outline=OL, width=int(5 * u))
        if hug < 0.5: d.rounded_rectangle([tipx - 30 * u, ay - 140 * u, tipx + 30 * u, ay + 20 * u], 30 * u, fill=(80, 170, 90), outline=OL, width=int(5 * u))
    d.rounded_rectangle([cx - 95 * u, 80 * u, cx + 95 * u, 610 * u], 95 * u, fill=(90, 185, 100), outline=OL, width=int(7 * u))
    for k in range(5): d.line([(cx - 60 * u + k * 30 * u, 120 * u), (cx - 60 * u + k * 30 * u, 580 * u)], fill=(70, 150, 80), width=int(4 * u))
    for k in range(16):
        x = cx + ((k * 53) % 160 - 80) * u; y = 130 * u + (k * 97 % 440) * u
        d.line([(x, y), (x + 14 * u, y - 10 * u)], fill=(250, 245, 220), width=int(3 * u))
    d.ellipse([cx - 25 * u, 55 * u, cx + 25 * u, 105 * u], fill=(250, 110, 160), outline=OL)
    eyes(d, cx, 230 * u, 20 * u, t, mood, 1.3, u); mouth(d, cx, 300 * u, 36 * u, talk, mood, u)
    return done(im)

def party(t):
    im = base((255, 220, 170), (250, 180, 140)); d = ImageDraw.Draw(im, "RGBA")
    d.rectangle([0, 1350, W, H], fill=(200, 150, 100))
    for k in range(9):
        x0 = k * 135; d.polygon([(x0, 120), (x0 + 135, 120), (x0 + 67, 200 + 10 * math.sin(t * 2 + k))], fill=[(240, 90, 90), (80, 170, 240), (250, 210, 60)][k % 3])
    d.line([(0, 120), (W, 120)], fill=(90, 70, 60), width=5)
    return im

def desert(t):
    im = base((130, 190, 245), (250, 220, 170)); d = ImageDraw.Draw(im)
    d.ellipse([780, 200, 940, 360], fill=(255, 225, 120))
    d.rectangle([0, 1300, W, H], fill=(230, 195, 130))
    return im

def env_of(i, t):
    ln = LINES[i]
    if ln["start"] <= t < ln["start"] + ln["dur"]: return ln["env"][min(int((t - ln["start"]) * FPS), len(ln["env"]) - 1)]
    return 0.0

def beat(i, t, lt):
    D = LINES[i]["dur"] + 0.28; u = min(1, lt / D); env = env_of(i, t)
    zoom, cx, cy = 1.0, W / 2, H / 2
    if i == 0:
        im = base((140, 200, 250), (230, 245, 220)); d = ImageDraw.Draw(im, "RGBA")
        d.rectangle([0, 1300, W, H], fill=(120, 190, 90))
        for k in range(6):
            a = k / 6 * 6.28 + t; hx, hy = 540 + math.cos(a) * 330, 650 + math.sin(a) * 120
            d.polygon([(hx, hy + 30), (hx - 30, hy), (hx - 15, hy - 18), (hx, hy - 5), (hx + 15, hy - 18), (hx + 30, hy)], fill=(240, 80, 120, 220))
        paste(im, pineapple(t, mood="happy", size=1.0, tilt=math.sin(t * 2) * 4), 540, 1000)
        zoom = lerp(1.0, 1.1, ease(u)); cy = 950
    elif i == 1:
        im = party(t); d = ImageDraw.Draw(im)
        d.rounded_rectangle([640, 560, 1040, 700], 20, fill=(255, 255, 255), outline=OL, width=6)
        d.text((665, 595), "FREE HUGS", font=F(FB, 58), fill=(230, 60, 90))
        paste(im, pineapple(t, talk=env, mood="happy", size=1.15, wave=1.0), 420, 1000 - abs(math.sin(t * 5)) * 25)
    elif i in (2, 3):
        im = party(t)
        if i == 2:
            k = ease(min(1, max(0, (lt - 1.6) / 1.4)))
            paste(im, pineapple(t, mood="happy", size=0.8, hug=0.6 * min(1, lt / 1.0)), 300, 1080)
            paste(im, apple(t, mood="shock", size=0.8, roll=-k * 720), lerp(700, 1250, k), 1160)
            dd = ImageDraw.Draw(im)
            for j in range(4):
                if k > 0.05: dd.line([(lerp(700, 1250, k) - 160 - j * 40, 1100 + j * 25), (lerp(700, 1250, k) - 120 - j * 40, 1100 + j * 25)], fill=(120, 90, 70), width=6)
        else:
            paste(im, apple(t, talk=env, mood="shock", size=1.6, roll=math.sin(t * 20) * 6), 540, 980)
            zoom, cy = 1.05, 980
    elif i in (4, 5):
        im = base((140, 200, 250), (230, 245, 220)); d = ImageDraw.Draw(im)
        d.rectangle([0, 1300, W, H], fill=(120, 190, 90))
        if i == 4:
            k = ease(min(1, lt / 1.6))
            paste(im, balloon(t, size=1.0), 650, 760 + math.sin(t * 2) * 15)
            paste(im, pineapple(t, mood="happy", size=0.95, hug=k), lerp(200, 430, k), 1050)
            zoom = lerp(1.0, 1.1, k); cy = 950
        else:
            p = min(1, lt / 0.4)
            paste(im, balloon(t, size=1.0, popped=max(0.01, p)), 650, 760)
            paste(im, pineapple(t, mood="shock", size=0.95, tilt=8 if lt > 0.3 else 0), 430, 1050)
            if lt < 0.35:
                d = ImageDraw.Draw(im); d.text((600, 450), "POP!", font=F(FB, 150), fill=(255, 255, 255), stroke_width=12, stroke_fill=(220, 50, 80))
            elif lt < 1.6:
                d = ImageDraw.Draw(im); d.text((640, 480), "POP!", font=F(FB, 110), fill=(255, 255, 255), stroke_width=10, stroke_fill=(220, 50, 80))
    elif i == 6:
        im = desert(t)
        paste(im, pineapple(t, mood="sad", size=1.0), 600, 1050)
        k = ease(min(1, lt / 1.2))
        paste(im, cactus(t, mood="smug", size=0.75), lerp(-200, 220, k), 1000)
        if lt > 1.4:
            d = ImageDraw.Draw(im); d.text((560, 600), "!", font=F(FB, 160), fill=(255, 255, 255), stroke_width=10, stroke_fill=OL)
    elif i == 7:
        im = desert(t)
        paste(im, cactus(t, talk=env, mood="smug", size=1.1, hug=0.2 * math.sin(t * 3) + 0.2), 540, 960)
        zoom, cy = 1.05, 950
    else:
        im = desert(t); d = ImageDraw.Draw(im, "RGBA")
        k = ease(min(1, lt / 0.8))
        paste(im, cactus(t, mood="happy", size=0.9, hug=k), 620, 980)
        paste(im, pineapple(t, talk=env, mood="happy", size=0.9, hug=k), 440, 1040)
        for j in range(8):
            a = j / 8 * 6.28 + t; hx, hy = 540 + math.cos(a) * 380, 900 + math.sin(a) * 300
            d.polygon([(hx, hy + 30), (hx - 30, hy), (hx - 15, hy - 18), (hx, hy - 5), (hx + 15, hy - 18), (hx + 30, hy)], fill=(240, 80, 120, 230))
    if zoom != 1.0 or cx != W / 2:
        cw, ch = W / zoom, H / zoom
        x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    return im

m3.LINES = LINES; m3.EP = EP; m3.NAMECOL.update({"pip": (250, 200, 60), "apple": (240, 90, 90), "cactus": (120, 210, 120)})

def frame(t):
    i = 0
    for j, ln in enumerate(LINES):
        if t >= ln["start"] - 0.15: i = j
    lt = t - LINES[i]["start"]; im = beat(i, t, lt)
    if i > 0 and lt < 0.25: im = Image.blend(beat(i - 1, t, t - LINES[i - 1]["start"]), im, max(0, (lt + 0.15) / 0.4))
    m3.captions(im, i, t); d = ImageDraw.Draw(im)
    if t < 3.0:
        a = int(255 * min(1, t / 0.5) * (1 if t < 2.5 else (3.0 - t) / 0.5)); f = F(FB, 84)
        for r, s in enumerate(["The Pineapple Who", "Wanted a Hug"]):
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
