"""StoryZone episode: The Great Voyage (adventure + twist)."""
import sys, json, math, os, subprocess, importlib.util
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
spec = importlib.util.spec_from_file_location("m3", "/home/claude/ep3/movie.py"); m3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m3)

W, H, FPS = 1080, 1920, 30
F, FB, FI = m3.F, m3.FB, m3.FI
TL = json.load(open("timeline.json")); EP = json.load(open("ep.json"))
LINES = TL["lines"]; TOTAL = TL["total"] + 0.8
OL = (40, 35, 45); S = 2
lerp, ease, paste, eyes, mouth = m3.lerp, m3.ease, m3.paste, m3.eyes, m3.mouth
rng = np.random.default_rng(41)
YY = np.linspace(0, 1, H)[:, None, None]
def grad(top, bot, h=H, w=W):
    yy = np.linspace(0, 1, h)[:, None, None]
    return np.broadcast_to(np.array(top) * (1 - yy) + np.array(bot) * yy, (h, w, 3)).astype(np.uint8)

def boat(t, talk=0.0, mood="happy", size=1.0, tilt=0.0, ph=0.0):
    w, h = int(520 * size * S), int(460 * size * S); u = w / 520
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # sail
    d.polygon([(260 * u, 30 * u), (380 * u, 250 * u), (260 * u, 250 * u)], fill=(250, 250, 245), outline=OL, width=int(6 * u))
    d.polygon([(260 * u, 30 * u), (150 * u, 250 * u), (260 * u, 250 * u)], fill=(225, 225, 220), outline=OL, width=int(6 * u))
    # hull
    d.polygon([(30 * u, 250 * u), (490 * u, 250 * u), (400 * u, 400 * u), (120 * u, 400 * u)], fill=(245, 245, 240), outline=OL, width=int(7 * u))
    d.line([(75 * u, 250 * u), (150 * u, 400 * u)], fill=(200, 200, 195), width=int(4 * u)); d.line([(445 * u, 250 * u), (370 * u, 400 * u)], fill=(200, 200, 195), width=int(4 * u))
    eyes(d, 260 * u, 300 * u, 22 * u, t, mood, ph, u)
    mouth(d, 260 * u, 355 * u, 28 * u, talk, mood, u)
    # captain hat (folded paper)
    d.polygon([(200 * u, 30 * u), (320 * u, 30 * u), (260 * u, -10 * u)], fill=(230, 60, 60))
    out = im.resize((w // S, h // S), Image.LANCZOS)
    return out.rotate(tilt, resample=Image.BICUBIC, expand=True) if tilt else out

def frog(t, talk=0.0, mood="happy", size=1.0):
    w, h = int(360 * size * S), int(320 * size * S); u = w / 360
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    g = (90, 180, 80); bob = math.sin(t * 3) * 3 * u
    d.ellipse([40 * u, 120 * u + bob, 320 * u, 310 * u], fill=g, outline=OL, width=int(7 * u))
    for s in (-1, 1):
        cx = 180 * u + s * 75 * u
        d.ellipse([cx - 55 * u, 50 * u + bob, cx + 55 * u, 160 * u + bob], fill=g, outline=OL, width=int(7 * u))
    blink = (t * 0.7) % 3.6 < 0.1
    for s in (-1, 1):
        cx = 180 * u + s * 75 * u; cy = 105 * u + bob
        if blink or mood == "smug": d.arc([cx - 32 * u, cy - 14 * u, cx + 32 * u, cy + 20 * u], 200, 340, fill=OL, width=int(7 * u))
        else:
            d.ellipse([cx - 34 * u, cy - 34 * u, cx + 34 * u, cy + 34 * u], fill=(255, 255, 255), outline=OL, width=int(5 * u))
            d.ellipse([cx - 14 * u, cy - 14 * u, cx + 14 * u, cy + 18 * u], fill=(20, 20, 25))
    my = 215 * u + bob
    if talk > 0.08: d.ellipse([110 * u, my - 10 * u, 250 * u, my + (20 + talk * 40) * u], fill=(120, 40, 50), outline=OL, width=int(5 * u))
    else: d.arc([90 * u, my - 50 * u, 270 * u, my + 20 * u], 20, 160, fill=OL, width=int(7 * u))
    d.ellipse([70 * u, 200 * u + bob, 110 * u, 225 * u + bob], fill=(255, 150, 150, 140)); d.ellipse([250 * u, 200 * u + bob, 290 * u, 225 * u + bob], fill=(255, 150, 150, 140))
    return im.resize((w // S, h // S), Image.LANCZOS)

RAIN = rng.random((260, 3)); LEAVES = rng.random((20, 3))
def rain(d, t, dens=1.0, speed=1400):
    for i, (rx, ry, rs) in enumerate(RAIN):
        if i > len(RAIN) * dens: break
        x = (rx * W + t * 120) % W; y = (ry * H + t * (speed + rs * 500)) % H
        d.line([(x, y), (x - 10, y + 50)], fill=(200, 215, 240, 180), width=4)

def waves(d, t, base, amp, col, speed=1.0, freq=0.008, ph=0.0):
    pts = [(0, H)] + [(x, base + math.sin(x * freq + t * speed + ph) * amp + math.sin(x * freq * 2.7 - t * speed * 1.3) * amp * 0.35) for x in range(0, W + 20, 20)] + [(W, H)]
    d.polygon(pts, fill=col)

def wave_y(x, t, base, amp, speed=1.0, freq=0.008, ph=0.0):
    return base + math.sin(x * freq + t * speed + ph) * amp + math.sin(x * freq * 2.7 - t * speed * 1.3) * amp * 0.35

# ---------------- yard (big canvas, 2x) ----------------
YS = 2; YW, YH = W * YS, H * YS
POOL = (1080, 2900, 760, 300)  # cx, cy, rx, ry in yard px
def make_yard():
    im = Image.fromarray(grad((140, 205, 250), (215, 240, 255), YH, YW)).convert("RGBA"); d = ImageDraw.Draw(im)
    d.rectangle([0, 600, 900, 2300], fill=(235, 205, 170), outline=OL, width=10)
    d.polygon([(-100, 620), (450, 250), (1000, 620)], fill=(190, 80, 70), outline=OL)
    d.rectangle([180, 900, 560, 1300], fill=(170, 215, 245), outline=OL, width=12); d.line([(370, 900), (370, 1300)], fill=OL, width=10)
    d.rectangle([860, 640, 920, 2240], fill=(150, 150, 160), outline=OL, width=6)  # downspout
    d.rectangle([0, 2250, YW, YH], fill=(110, 185, 85))
    r2 = np.random.default_rng(3)
    for _ in range(140):
        x, y = r2.integers(0, YW), r2.integers(2280, YH)
        d.line([(x, y), (x + 6, y - 40)], fill=(80, 150, 60), width=6)
    for x, y, c in ((300, 2600, (255, 120, 150)), (1900, 2500, (255, 220, 80)), (200, 3500, (190, 140, 255)), (1950, 3400, (255, 150, 80))):
        d.line([(x, y), (x, y - 120)], fill=(60, 140, 60), width=12)
        for a in range(6): d.ellipse([x + math.cos(a) * 40 - 30, y - 120 + math.sin(a) * 40 - 30, x + math.cos(a) * 40 + 30, y - 120 + math.sin(a) * 40 + 30], fill=c)
        d.ellipse([x - 22, y - 142, x + 22, y - 98], fill=(250, 200, 60))
    cx, cy, rx, ry = POOL
    d.ellipse([cx - rx - 50, cy - ry - 50, cx + rx + 50, cy + ry + 50], fill=(80, 160, 230), outline=OL, width=12)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(120, 200, 245))
    for k in range(3): d.arc([cx - rx + 80 + k * 90, cy - ry + 60 + k * 40, cx + rx - 80 - k * 90, cy + ry - 60 - k * 40], 200, 330, fill=(200, 240, 255), width=8)
    # sandcastle on rim (the "new world")
    sx, sy = cx + rx - 40, cy - ry - 20
    d.polygon([(sx - 200, sy + 60), (sx + 200, sy + 60), (sx + 140, sy - 80), (sx - 140, sy - 80)], fill=(235, 200, 130), outline=OL, width=8)
    for k in (-1, 0, 1):
        d.rectangle([sx + k * 110 - 40, sy - 200, sx + k * 110 + 40, sy - 80], fill=(240, 210, 140), outline=OL, width=7)
        for j in range(3): d.rectangle([sx + k * 110 - 40 + j * 30, sy - 230, sx + k * 110 - 25 + j * 30, sy - 200], fill=(240, 210, 140), outline=OL, width=4)
    d.line([(sx, sy - 200), (sx, sy - 330)], fill=OL, width=8); d.polygon([(sx, sy - 330), (sx + 90, sy - 300), (sx, sy - 270)], fill=(230, 60, 60))
    # rubber duck + hose + sneaker
    dx, dy = cx - 450, cy + 60
    d.ellipse([dx - 90, dy - 50, dx + 90, dy + 60], fill=(255, 215, 60), outline=OL, width=8); d.ellipse([dx + 20, dy - 130, dx + 120, dy - 30], fill=(255, 215, 60), outline=OL, width=8)
    d.polygon([(dx + 115, dy - 85), (dx + 175, dy - 70), (dx + 115, dy - 55)], fill=(255, 140, 40)); d.ellipse([dx + 70, dy - 105, dx + 90, dy - 85], fill=OL)
    hose = [(1500 + 300 * math.cos(a) * (1 + a * 0.08), 3700 + 140 * math.sin(a) * (1 + a * 0.08)) for a in np.linspace(0, 12, 80)]
    d.line(hose, fill=(60, 150, 70), width=36, joint="curve")
    d.rounded_rectangle([300, 3650, 900, 3820], 70, fill=(240, 240, 245), outline=OL, width=10); d.rounded_rectangle([300, 3740, 900, 3820], 30, fill=(230, 70, 70), outline=OL, width=8)
    return im
YARD = make_yard()

def yard_shot(t, zoom, fx, fy, boat_pos, boat_kw, frog_kw=None):
    im = YARD.copy()
    bx, by = boat_pos
    b = boat(t, size=0.5, **boat_kw)
    im.alpha_composite(b, (int(bx - b.width / 2), int(by - b.height / 2)))
    if frog_kw is not None:
        f = frog(t, size=0.33, **frog_kw); im.alpha_composite(f, (int(bx + 55 - f.width / 2), int(by - 40 - f.height / 2)))
    cw, ch = YW / zoom, YH / zoom
    x0 = min(max(fx - cw / 2, 0), YW - cw); y0 = min(max(fy - ch / 2, 0), YH - ch)
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS if zoom < 2 else Image.BICUBIC)

def env_of(i, t):
    ln = LINES[i]
    if ln["start"] <= t < ln["start"] + ln["dur"]: return ln["env"][min(int((t - ln["start"]) * FPS), len(ln["env"]) - 1)]
    return 0.0

def beat(i, t, lt):
    D = LINES[i]["dur"] + 0.28; u = min(1, lt / D); env = env_of(i, t)
    zoom, cx, cy = 1.0, W / 2, H / 2
    if i == 0:
        im = Image.fromarray(grad((60, 70, 110), (120, 130, 170))).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
        d.rectangle([0, 1250, W, H], fill=(90, 95, 110)); d.rectangle([0, 1250, W, 1300], fill=(150, 150, 160))
        d.ellipse([560, 300, 1020, 760], fill=(255, 255, 255, 230), outline=OL, width=6)
        for k, r in enumerate((30, 20, 12)): d.ellipse([520 - k * 50 - r, 820 + k * 70 - r, 520 - k * 50 + r, 820 + k * 70 + r], fill=(255, 255, 255, 230))
        d2 = ImageDraw.Draw(im); waves(d2, t, 600, 25, (60, 130, 200)); im.paste(Image.fromarray(grad((120, 190, 240), (200, 230, 255))).crop((0, 0, 1, 1)).resize((1, 1)), (0, 0))
        im2 = Image.fromarray(grad((60, 70, 110), (120, 130, 170))).convert("RGBA"); d3 = ImageDraw.Draw(im2, "RGBA")
        d3.rectangle([0, 1250, W, H], fill=(90, 95, 110)); d3.rectangle([0, 1250, W, 1300], fill=(150, 150, 160))
        bub = Image.new("RGBA", (W, H), (0, 0, 0, 0)); db = ImageDraw.Draw(bub)
        db.ellipse([560, 300, 1020, 760], fill=(255, 255, 255, 240), outline=OL, width=6)
        for k, r in enumerate((30, 20, 12)): db.ellipse([520 - k * 50 - r, 820 + k * 70 - r, 520 - k * 50 + r, 820 + k * 70 + r], fill=(255, 255, 255, 240), outline=OL, width=4)
        sea = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sea)
        for k in range(5): ds.arc([600 + k * 70, 560 + math.sin(t * 2 + k) * 8, 680 + k * 70, 620 + math.sin(t * 2 + k) * 8], 180, 360, fill=(60, 130, 210), width=8)
        ds.polygon([(760, 560), (820, 480), (820, 560)], fill=(240, 240, 240), outline=OL); ds.polygon([(720, 560), (880, 560), (860, 590), (740, 590)], fill=(150, 90, 50), outline=OL)
        ds.ellipse([880, 360, 960, 440], fill=(255, 220, 90))
        bub.alpha_composite(sea); im2.alpha_composite(bub); im = im2
        d4 = ImageDraw.Draw(im, "RGBA"); rain(d4, t, 0.4)
        paste(im, boat(t, size=0.85), 330, 1150)
        zoom = lerp(1.0, 1.05, u)
    elif i == 1:
        im = Image.fromarray(grad((60, 70, 110), (120, 130, 170))).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
        d.rectangle([0, 1300, W, H], fill=(90, 95, 110)); waves(d, t, 1300, 10, (80, 110, 150, 255), speed=3)
        paste(im, boat(t, talk=env, mood="happy", size=1.35, tilt=math.sin(t * 3) * 4), 540, 1080 + math.sin(t * 3) * 10)
        rain(d, t, 0.5); zoom, cy = 1.06, 1000
    elif i == 2:
        im = Image.fromarray(grad((70, 80, 110), (110, 120, 150))).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
        for k in range(14):
            y = 700 + k * 90; off = -(t * 900 + k * 160) % (W + 300)
            d.line([(off, y), (off + 220, y)], fill=(200, 220, 240, 120), width=6)
        waves(d, t * 3, 1200, 50, (60, 100, 150, 255), speed=2.0, freq=0.012)
        for x0, y0, c in LEAVES:
            x = (x0 * W - t * 700) % W; y = wave_y(x, t * 3, 1200, 50, 2.0, 0.012) - 10
            d.ellipse([x - 26, y - 12, x + 26, y + 12], fill=[(220, 120, 50), (240, 180, 60), (150, 160, 60)][int(c * 3)])
        by = wave_y(540, t * 3, 1200, 50, 2.0, 0.012)
        paste(im, boat(t, mood="shock", size=0.9, tilt=math.sin(t * 6) * 10), 540 + math.sin(t * 2) * 30, by - 90)
        rain(d, t, 1.0, 2000)
        sh = math.sin(t * 40) * 6; zoom, cx, cy = 1.04, 540 + sh, 960 + sh
    elif i == 3:
        im = Image.new("RGBA", (W, H), (8, 8, 14, 255)); d = ImageDraw.Draw(im, "RGBA")
        for k in range(12, 0, -1):
            r = 70 * k * (1 + (t * 0.6 % 1) * 0.1)
            c = 15 + k * 7
            d.ellipse([540 - r, 960 - r, 540 + r, 960 + r], outline=(c, c, c + 8), width=10)
        d.ellipse([480, 900, 600, 1020], fill=(30, 40, 60))
        for k, (ex, ey) in enumerate(((180, 600), (880, 780), (220, 1300), (900, 1350))):
            if (t * 0.8 + k * 0.7) % 2.2 > 0.25:
                d.ellipse([ex - 22, ey - 12, ex - 2, ey + 12], fill=(255, 240, 90)); d.ellipse([ex + 8, ey - 12, ex + 28, ey + 12], fill=(255, 240, 90))
        paste(im, boat(t, mood="shock", size=lerp(0.4, 1.1, ease(u))), 540, lerp(1000, 1150, u))
        zoom = 1.0
    elif i == 4:
        im = Image.fromarray(grad((100, 170, 220), (190, 230, 250))).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
        d.rectangle([0, 1150, W, H], fill=(70, 140, 110))
        d.ellipse([-200, 700, 300, 1250], fill=(30, 30, 40), outline=OL, width=10)
        d.ellipse([620, 1260, 980, 1380], fill=(80, 170, 70), outline=OL, width=6)
        paste(im, boat(t, size=0.9, mood="happy"), 380, 1170 + math.sin(t * 2) * 8)
        k = ease((lt - 0.2) / 0.8)
        fx, fy = lerp(800, 470, k), lerp(1230, 1060, k) - math.sin(k * math.pi) * 260
        paste(im, frog(t, talk=env, size=0.85), fx, fy)
        zoom, cx, cy = 1.1, 560, 1050
    elif i == 5:
        fl = max(0.0, 1 - abs((lt % 1.6) - 0.3) * 6)
        im = Image.fromarray(grad((20, 25, 45), (50, 55, 80))).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
        if fl > 0: d.rectangle([0, 0, W, H], fill=(220, 230, 255, int(150 * fl)))
        waves(d, t, 1000, 120, (25, 50, 90, 255), speed=1.6, freq=0.006)
        by = wave_y(540, t, 1180, 120, 1.6, 0.006, 1.0)
        b = boat(t, mood="shock", size=0.9, tilt=math.sin(t * 2.5) * 18)
        paste(im, b, 540, by - 100)
        paste(im, frog(t, mood="happy", size=0.45), 600, by - 190)
        waves(d, t, 1180, 120, (35, 70, 120, 255), speed=1.6, freq=0.006, ph=1.0)
        for k in range(30):
            x = (k * 97 + t * 200) % W; y = wave_y(x, t, 1180, 120, 1.6, 0.006, 1.0)
            d.ellipse([x - 10, y - 30, x + 10, y - 10], fill=(220, 235, 255, 180))
        rain(d, t, 1.0, 2200)
        zoom = lerp(1.0, 1.08, u)
    elif i == 6:
        cxp, cyp, rx, ry = POOL
        bpos = (cxp + 300, cyp - 40)
        im = yard_shot(t, 3.0, cxp + 500, cyp - 300, bpos, dict(talk=env, mood="happy", tilt=math.sin(t * 2) * 3), dict(mood="happy"))
    elif i == 7:
        cxp, cyp, rx, ry = POOL
        z = lerp(3.0, 1.0, ease((lt - 0.4) / 2.6))
        fx = lerp(cxp + 500, YW / 2, ease((lt - 0.4) / 2.6)); fy = lerp(cyp - 300, YH / 2 + 300, ease((lt - 0.4) / 2.6))
        im = yard_shot(t, z, fx, fy, (cxp + 300, cyp - 40), dict(mood="shock"), dict(mood="smug"))
    else:
        cxp, cyp, rx, ry = POOL
        im = yard_shot(t, 2.6, cxp + 300, cyp - 120, (cxp + 300, cyp - 40), dict(mood="happy"), dict(talk=env, mood="smug" if env < 0.08 else "happy"))
    if zoom != 1.0:
        cw, ch = W / zoom, H / zoom
        x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    return im

m3.LINES = LINES; m3.EP = EP; m3.NAMECOL.update({"fold": (245, 245, 240), "frog": (120, 200, 100)})

def frame(t):
    i = 0
    for j, ln in enumerate(LINES):
        if t >= ln["start"] - 0.15: i = j
    lt = t - LINES[i]["start"]; im = beat(i, t, lt)
    if i > 0 and lt < 0.25 and i != 7: im = Image.blend(beat(i - 1, t, t - LINES[i - 1]["start"]), im, max(0, (lt + 0.15) / 0.4))
    m3.captions(im, i, t); d = ImageDraw.Draw(im)
    if t < 3.0:
        a = int(255 * min(1, t / 0.5) * (1 if t < 2.5 else (3.0 - t) / 0.5)); f = F(FB, 92)
        tw = d.textlength(EP["title"], font=f); d.text(((W - tw) / 2, 140), EP["title"], font=f, fill=(255, 255, 255, a), stroke_width=10, stroke_fill=(30, 25, 50))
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
        ts = [ln["start"] + ln["dur"] * 0.6 for ln in LINES]; ts[7] = LINES[7]["start"] + 3.5
        ims = [frame(t).resize((216, 384)) for t in ts]
        c = Image.new("RGB", (216 * 5, 384 * 2))
        for k, x in enumerate(ims): c.paste(x, ((k % 5) * 216, (k // 5) * 384))
        c.save("sheet.jpg", quality=85)
    else:
        part, parts = int(sys.argv[2]), int(sys.argv[3]); seg = TOTAL / parts
        render(part * seg, TOTAL if part == parts - 1 else (part + 1) * seg, f"part{part}.mp4")
