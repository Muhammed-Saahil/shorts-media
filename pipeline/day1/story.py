import sys, json, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
DURS = json.load(open("/home/claude/day1/story_durs.json"))
LINES = json.load(open("/home/claude/day1/story.json"))["lines"]
STARTS = np.concatenate([[0], np.cumsum(DURS)])
END = STARTS[-1] + 0.6
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FS = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
FSB = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
def F(p, s): return ImageFont.truetype(p, s)
rng = np.random.default_rng(3)

def grad(top, bot):
    y = np.linspace(0, 1, H)[:, None, None]
    g = np.array(top)[None, None] * (1 - y) + np.array(bot)[None, None] * y
    return np.broadcast_to(g, (H, W, 3)).astype(np.float32)
SKY_NIGHT = grad((6, 10, 24), (24, 34, 58))
SKY_STORM = grad((10, 12, 18), (40, 44, 54))
SKY_DAWN = grad((70, 90, 130), (235, 170, 140))
STARS = [(rng.integers(0, W), rng.integers(0, 900), rng.random()) for _ in range(160)]
RAIN = rng.random((260, 3))

LX, LY = 800, 760  # lamp position

def lighthouse(d, dawn=False):
    c = (12, 14, 20) if not dawn else (40, 36, 48)
    d.polygon([(560, 1230), (1080, 1170), (1080, 1300), (520, 1300)], fill=c)  # rock
    d.polygon([(745, 1200), (855, 1200), (830, 800), (770, 800)], fill=c)  # tower
    d.rectangle([760, 730, 840, 800], fill=c)
    d.polygon([(750, 730), (850, 730), (800, 680)], fill=c)
    for yy in (900, 1000, 1100):
        d.rectangle([785, yy, 815, yy + 30], fill=(30, 32, 40) if not dawn else (70, 60, 70))

def sea(arr, t, storm, dawn=False):
    yy = np.arange(1150, H)[:, None]; xx = np.arange(W)[None, :]
    amp = 14 if storm else 5
    v = np.sin(yy * 0.22 + np.sin(xx * 0.008 + t * (1.6 if storm else 0.6)) * 2.5 - t * (2.0 if storm else 0.7)) * amp + np.sin(yy * 0.5 + xx * 0.004 - t * 1.3) * amp * 0.4
    shade = np.clip(0.5 + v / 40, 0, 1)
    base = np.array((50, 60, 80) if dawn else ((14, 18, 26) if storm else (8, 16, 34)), np.float32)
    hi = np.array((140, 130, 150) if dawn else ((60, 66, 80) if storm else (30, 50, 90)), np.float32)
    arr[1150:] = base * (1 - shade[..., None]) + hi * shade[..., None]

def beam_layer(angle, strength=1.0):
    L = Image.new("L", (W, H), 0); d = ImageDraw.Draw(L)
    ln = 1600; spread = 0.12
    p1 = (LX + math.cos(angle - spread) * ln, LY + math.sin(angle - spread) * ln * 0.35)
    p2 = (LX + math.cos(angle + spread) * ln, LY + math.sin(angle + spread) * ln * 0.35)
    d.polygon([(LX, LY), p1, p2], fill=int(120 * strength))
    d.ellipse([LX - 30, LY - 30, LX + 30, LY + 30], fill=int(255 * strength))
    return L.filter(ImageFilter.GaussianBlur(14))

def ship(alpha, x):
    S = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    a = int(alpha * 255); col = (150, 170, 190, a)
    d.polygon([(x - 170, 1150), (x + 170, 1150), (x + 130, 1210), (x - 130, 1210)], fill=col)
    d.line([(x, 1150), (x, 900)], fill=col, width=8)
    d.line([(x - 90, 1150), (x - 90, 980)], fill=col, width=6)
    d.polygon([(x + 6, 920), (x + 130, 1080), (x + 6, 1080)], fill=(150, 170, 190, int(a * 0.6)))
    d.polygon([(x - 84, 990), (x - 10, 1100), (x - 84, 1100)], fill=(150, 170, 190, int(a * 0.6)))
    return S.filter(ImageFilter.GaussianBlur(3))

def page(entries, reveal=1.0, last_red=False):
    P = Image.new("RGBA", (860, 1100), (0, 0, 0, 0)); d = ImageDraw.Draw(P)
    d.rounded_rectangle([0, 0, 859, 1099], 18, fill=(214, 198, 160, 255))
    for i in range(16): d.line([(40, 120 + i * 60), (820, 120 + i * 60)], fill=(170, 150, 110), width=2)
    d.line([(250, 40), (250, 1060)], fill=(170, 90, 80), width=3)
    d.text((40, 40), "DATE", font=F(FSB, 36), fill=(80, 60, 40)); d.text((280, 40), "SHIPS PASSED", font=F(FSB, 36), fill=(80, 60, 40))
    f = F(FS, 44)
    for i, (dt, txt) in enumerate(entries):
        y = 135 + i * 60
        if i == len(entries) - 1 and reveal < 1:
            txt = txt[:int(len(txt) * reveal)]
        col = (140, 30, 30) if (last_red and i == len(entries) - 1) else (40, 30, 70)
        ff = F(FS, 36) if d.textlength(txt, font=f) > 400 else f
        d.text((40, y), dt, font=f, fill=col); d.text((280, y + (6 if ff is not f else 0)), txt, font=ff, fill=col)
    return P

ENTRIES = [(f"Nov {d}", "41") for d in range(9, 21)]

def caption(im, idx, t):
    words = LINES[idx].split(); dur = DURS[idx] - 0.3
    k = min(len(words), int(t / max(dur, 0.1) * len(words)) + 1)
    d = ImageDraw.Draw(im); f = F(FB, 64)
    lines = []; cur = []
    for w in words:
        test = " ".join(cur + [w])
        if d.textlength(test, font=f) > 900 and cur: lines.append(cur); cur = [w]
        else: cur.append(w)
    lines.append(cur)
    y = 1440; n = 0
    for ln in lines:
        x = (W - d.textlength(" ".join(ln), font=f)) / 2
        for w in ln:
            n += 1
            if n <= k:
                col = (255, 214, 90) if n == k else (255, 255, 255)
                d.text((x, y), w, font=f, fill=col, stroke_width=7, stroke_fill=(0, 0, 0))
            x += d.textlength(w + " ", font=f)
        y += 80

def night(t, storm=False, beam=None, flash=0.0, rain=False, dawn=False, ship_a=0.0, ship_x=0, drift=0.0):
    sky = SKY_DAWN if dawn else (SKY_STORM if storm else SKY_NIGHT)
    arr = sky.copy()
    sea(arr, t, storm, dawn)
    if flash > 0: arr = arr * (1 - flash) + np.array((200, 210, 230)) * flash
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    if not storm and not dawn:
        for x, y, b in STARS:
            v = int(120 + 100 * (0.5 + 0.5 * math.sin(t * 2 + b * 10)))
            d.point((x, y), fill=(v, v, v))
    if ship_a > 0: im.alpha_composite(ship(ship_a, ship_x))
    lighthouse(d, dawn)
    if beam is not None:
        L = beam_layer(beam)
        glow = Image.new("RGBA", (W, H), (255, 236, 170, 0)); glow.putalpha(L)
        im.alpha_composite(glow)
    if rain:
        d = ImageDraw.Draw(im)
        for i, (rx, ry, rs) in enumerate(RAIN):
            x = (rx * W + t * 160) % W; y = (ry * H + t * (1400 + rs * 600)) % H
            d.line([(x, y), (x - 12, y + 46)], fill=(170, 180, 200, 140), width=2)
    # camera drift (slow zoom)
    z = 1.0 + 0.04 * drift
    if z != 1.0:
        w2, h2 = int(W / z), int(H / z)
        im = im.crop(((W - w2) // 2, (H - h2) // 2, (W - w2) // 2 + w2, (H - h2) // 2 + h2)).resize((W, H), Image.BILINEAR)
    # vignette-free title bar
    return im

def frame(sc, t):
    D = DURS[sc] if sc < len(DURS) else 3
    u = t / D
    if sc == 0:
        im = night(t, beam=-math.pi + t * 0.9, drift=u)
        d = ImageDraw.Draw(im); d.text((70, 160), "41", font=F(FB, 150), fill=(255, 236, 170))
    elif sc == 1:
        im = night(t + 6, beam=-math.pi + (t + 6) * 0.9).filter(ImageFilter.GaussianBlur(8))
        P = page(ENTRIES).rotate(-3 + u * 2, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(P, (90, 220))
    elif sc == 2:
        fl = max(0.0, 1 - abs(t - 1.2) * 4) * 0.8
        im = night(t, storm=True, beam=-math.pi + t * 1.1, flash=fl, rain=True, drift=u)
        d = ImageDraw.Draw(im); d.text((70, 160), "42", font=F(FB, 150), fill=(255, 90, 80) if t > 1.0 else (255, 236, 170))
    elif sc == 3:
        im = night(t, storm=True, beam=0.4 + math.sin(t) * 0.2, rain=True, ship_a=0.5 + 0.3 * u, ship_x=int(-150 + 520 * u), drift=1 + u)
    elif sc == 4:
        ang = math.pi - 0.15 + (1 - min(1, t / 1.5)) * 0.9
        im = night(t, storm=True, beam=ang, rain=True, ship_a=max(0.05, 0.6 - u * 0.6), ship_x=370, drift=2 + u)
    elif sc == 5:
        im = night(t, dawn=True, drift=u)
        P = page(ENTRIES[-6:] + [("Nov 21", "")]).resize((430, 550))
        im.alpha_composite(P, (60, 560))
    elif sc == 6:
        im = Image.fromarray(SKY_NIGHT.astype(np.uint8)).convert("RGBA")
        P = page(ENTRIES[-8:] + [("Nov 21", "41 ships. And one keeper.")], reveal=min(1, u * 1.6 + 0.1), last_red=True)
        im.alpha_composite(P, (110, 260))
    else:
        im = night(t, beam=-math.pi + t * 0.9)
        d = ImageDraw.Draw(im)
        tw = d.textlength("STORYZONE", font=F(FB, 120)); d.text(((W - tw) / 2, 260), "STORYZONE", font=F(FB, 120), fill=(255, 236, 170))
        tw = d.textlength("a new story every day", font=F(FS, 54)); d.text(((W - tw) / 2, 410), "a new story every day", font=F(FS, 54), fill=(220, 220, 235))
    caption(im, sc, t)
    return im.convert("RGB")

def render_scene(sc, out):
    t0 = STARTS[sc]; t1 = STARTS[sc + 1] if sc < len(DURS) - 1 else END
    n = round(t1 * FPS) - round(t0 * FPS)
    tmp = out.replace(".mp4", ".tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(frame(sc, (round(t0 * FPS) + i) / FPS - t0).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    else: raise SystemExit("fail " + out)

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        ims = [frame(sc, min(DURS[sc] * 0.7, 3.0)).resize((360, 640)) for sc in range(8)]
        c = Image.new("RGB", (360 * 4, 640 * 2))
        for i, x in enumerate(ims): c.paste(x, ((i % 4) * 360, (i // 4) * 640))
        c.save("/home/claude/day1/story_sheet.jpg", quality=85)
    else:
        for sc in map(int, sys.argv[2:]): render_scene(sc, f"/home/claude/day1/s{sc}.mp4")
