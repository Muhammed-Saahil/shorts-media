"""StoryZone episode: The Forgotten Umbrella (emotional)."""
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
rng = np.random.default_rng(61)
def grad(top, bot):
    yy = np.linspace(0, 1, H)[:, None, None]
    return np.broadcast_to(np.array(top) * (1 - yy) + np.array(bot) * yy, (H, W, 3)).astype(np.uint8)

def umbrella(t, talk=0.0, mood="happy", size=1.0, tilt=0.0, broken=False, snow=False, birds=0, faded=0.0):
    w, h = int(560 * size * S), int(640 * size * S); u = w / 560
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    red = m3.lerpc if hasattr(m3, "lerpc") else None
    col = tuple(int(c * (1 - faded) + g * faded) for c, g in zip((220, 50, 60), (170, 120, 120)))
    dark = tuple(int(c * 0.75) for c in col)
    cx, top = 280 * u, 80 * u
    # shaft + handle
    d.line([(cx, 300 * u), (cx, 600 * u)], fill=OL, width=int(16 * u)); d.line([(cx, 300 * u), (cx, 600 * u)], fill=(120, 90, 60), width=int(8 * u))
    d.arc([cx - 60 * u, 560 * u, cx + 4 * u, 640 * u], 0, 180, fill=(120, 90, 60), width=int(14 * u))
    # canopy (scalloped dome)
    d.chord([20 * u, top, 540 * u, top + 460 * u], 180, 360, fill=col, outline=OL, width=int(8 * u))
    for k in range(4):
        x0 = 20 * u + k * 130 * u
        d.chord([x0, top + 200 * u, x0 + 130 * u, top + 270 * u], 0, 180, fill=(0, 0, 0, 0))
        d.arc([x0, top + 195 * u, x0 + 130 * u, top + 265 * u], 180, 360, fill=OL, width=int(6 * u))
    for k in range(1, 4): d.line([(cx, top), (20 * u + k * 130 * u, top + 230 * u)], fill=dark, width=int(5 * u))
    d.rectangle([cx - 8 * u, top - 30 * u, cx + 8 * u, top], fill=OL)
    if broken:
        d.polygon([(440 * u, top + 150 * u), (540 * u, top + 230 * u), (470 * u, top + 300 * u)], fill=dark, outline=OL)
    if snow: d.chord([60 * u, top - 20 * u, 500 * u, top + 160 * u], 180, 360, fill=(250, 252, 255))
    eyes(d, cx, top + 140 * u, 24 * u, t, mood, 0.4, u)
    mouth(d, cx, top + 200 * u, 30 * u, talk, mood, u)
    for s in (-1, 1): d.ellipse([cx + s * 70 * u - 18 * u, top + 165 * u, cx + s * 70 * u + 18 * u, top + 182 * u], fill=(255, 150, 160, 140))
    for b in range(birds):
        bx = 150 * u + b * 120 * u; by = top + 40 * u - (1 - abs(b - 1) * 0.5) * 50 * u
        d.ellipse([bx - 34 * u, by - 26 * u, bx + 34 * u, by + 26 * u], fill=(150, 110, 75), outline=OL, width=int(4 * u))
        d.ellipse([bx - 16 * u, by - 4 * u, bx + 22 * u, by + 22 * u], fill=(230, 210, 180))
        d.ellipse([bx + 8 * u, by - 14 * u, bx + 18 * u, by - 4 * u], fill=OL)
        d.polygon([(bx + 30 * u, by - 6 * u), (bx + 48 * u, by), (bx + 30 * u, by + 4 * u)], fill=(240, 160, 50))
    out = im.resize((w // S, h // S), Image.LANCZOS)
    return out.rotate(tilt, resample=Image.BICUBIC, expand=True) if tilt else out

def cat(t, talk=0.0, mood="happy", size=1.0, wet=False, carry=False):
    w, h = int(460 * size * S), int(420 * size * S); u = w / 460
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fur = (235, 150, 70) if not wet else (200, 130, 70); belly = (250, 220, 180)
    tail = [(60 * u + math.sin(t * 2 + k * 0.4) * 10 * u * k / 8, 300 * u - k * 22 * u) for k in range(9)]
    d.line(tail, fill=OL, width=int(36 * u), joint="curve"); d.line(tail, fill=fur, width=int(24 * u), joint="curve")
    d.ellipse([70 * u, 230 * u, 330 * u, 410 * u], fill=fur, outline=OL, width=int(7 * u))
    d.ellipse([130 * u, 280 * u, 280 * u, 400 * u], fill=belly)
    hx, hy = 250 * u, 190 * u + math.sin(t * 2) * 3 * u
    for s in (-1, 1):
        d.polygon([(hx + s * 40 * u, hy - 60 * u), (hx + s * 110 * u, hy - 140 * u), (hx + s * 110 * u, hy - 30 * u)], fill=fur, outline=OL)
    d.ellipse([hx - 120 * u, hy - 100 * u, hx + 120 * u, hy + 100 * u], fill=fur, outline=OL, width=int(7 * u))
    for k in range(3): d.line([(hx - 30 * u + k * 30 * u, hy - 95 * u), (hx - 25 * u + k * 30 * u, hy - 60 * u)], fill=(200, 110, 50), width=int(8 * u))
    eyes(d, hx, hy - 5 * u, 24 * u, t, mood, 1.7, u)
    d.polygon([(hx - 12 * u, hy + 30 * u), (hx + 12 * u, hy + 30 * u), (hx, hy + 44 * u)], fill=(240, 120, 140))
    mouth(d, hx, hy + 55 * u, 26 * u, talk, mood, u)
    for s in (-1, 1):
        for k in (-1, 1): d.line([(hx + s * 40 * u, hy + 40 * u + k * 6 * u), (hx + s * 120 * u, hy + 30 * u + k * 18 * u)], fill=OL, width=int(3 * u))
    if wet:
        for k in range(4): d.ellipse([hx - 90 * u + k * 55 * u, hy + 110 * u + (t * 80 + k * 30) % 60 * u, hx - 78 * u + k * 55 * u, hy + 128 * u + (t * 80 + k * 30) % 60 * u], fill=(140, 190, 255))
    return im.resize((w // S, h // S), Image.LANCZOS)

RAIN = rng.random((260, 3)); SNOW = rng.random((220, 3)); LEAVES = rng.random((40, 3))
def rain(d, t, dens=1.0):
    for i, (rx, ry, rs) in enumerate(RAIN):
        if i > len(RAIN) * dens: break
        x = (rx * W + t * 100) % W; y = (ry * H + t * (1400 + rs * 500)) % H
        d.line([(x, y), (x - 8, y + 46)], fill=(190, 205, 235, 170), width=4)
def snow(d, t):
    for x0, y0, sp in SNOW:
        x = (x0 * W + math.sin(t + x0 * 9) * 30) % W; y = (y0 * H + t * (80 + sp * 80)) % H; r = 4 + sp * 6
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
def leaves(d, t):
    for x0, y0, c in LEAVES:
        x = (x0 * W + t * 700) % (W + 200) - 100; y = (y0 * H + math.sin(t * 4 + x0 * 10) * 60) % H
        d.ellipse([x - 18, y - 9, x + 18, y + 9], fill=[(220, 110, 40), (240, 170, 50), (190, 80, 40)][int(c * 3)])

def busstop(top, bot, ground, glass=(200, 220, 235, 120)):
    im = Image.fromarray(grad(top, bot)).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
    for k in range(6):
        x = k * 200 - 50; hh = 300 + (k * 53 % 200)
        d.rectangle([x, 1100 - hh, x + 160, 1100], fill=tuple(int(c * 0.85) for c in bot))
    d.rectangle([0, 1250, W, H], fill=ground); d.rectangle([0, 1250, W, 1275], fill=tuple(min(255, c + 30) for c in ground))
    d.rectangle([90, 700, 110, 1250], fill=(80, 85, 95)); d.rectangle([850, 700, 870, 1250], fill=(80, 85, 95))
    d.rectangle([70, 680, 890, 720], fill=(70, 75, 90)); d.rectangle([110, 720, 850, 1200], fill=glass)
    d.rectangle([150, 1110, 800, 1135], fill=(130, 90, 60)); d.rectangle([180, 1135, 200, 1250], fill=(70, 70, 80)); d.rectangle([750, 1135, 770, 1250], fill=(70, 70, 80))
    d.rounded_rectangle([930, 640, 1030, 740], 50, fill=(40, 110, 200), outline=OL, width=5); d.text((958, 660), "B", font=F(FB, 56), fill=(255, 255, 255))
    d.rectangle([975, 740, 985, 1250], fill=(90, 90, 100))
    return im

def env_of(i, t):
    ln = LINES[i]
    if ln["start"] <= t < ln["start"] + ln["dur"]: return ln["env"][min(int((t - ln["start"]) * FPS), len(ln["env"]) - 1)]
    return 0.0

def beat(i, t, lt):
    D = LINES[i]["dur"] + 0.28; u = min(1, lt / D); env = env_of(i, t)
    zoom, cx, cy = 1.0, W / 2, H / 2
    if i == 0:
        im = busstop((170, 185, 205), (210, 215, 225), (120, 125, 135))
        paste(im, umbrella(t, size=0.6, mood="happy", tilt=-12), 640, 1060)
        zoom = lerp(1.0, 1.15, ease(u)); cx, cy = lerp(540, 640, u), lerp(960, 1020, u)
    elif i == 1:
        im = busstop((240, 170, 130), (250, 210, 170), (120, 110, 115))
        paste(im, umbrella(t, talk=env, mood="happy", size=1.05, tilt=-8), 560, 980)
        zoom, cy = 1.1, 960
    elif i in (2, 3):
        im = busstop((40, 50, 75), (70, 80, 105), (60, 65, 80), glass=(120, 140, 170, 90)); d = ImageDraw.Draw(im, "RGBA")
        paste(im, umbrella(t, size=0.95, mood="happy", tilt=-4), 560, 940)
        kx = lerp(980, 600, ease(u * 1.6)) if i == 2 else 600
        paste(im, cat(t, talk=env, mood="happy" if i == 3 else "sad", size=0.5 if i == 2 else 0.55, wet=(i == 2 and u < 0.7)), kx, 1190)
        rain(d, t, 1.0)
        for k in range(10):
            x = 380 + k * 40; y = 1050 + ((t * 300 + k * 37) % 200)
            if x < 330 or x > 790: d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(200, 215, 240))
        if i == 3: zoom, cx, cy = 1.3, 600, 1080
        else: zoom = lerp(1.0, 1.1, u); cy = 1050
    elif i == 4:
        im = busstop((175, 195, 225), (225, 235, 248), (240, 244, 250), glass=(220, 230, 240, 120)); d = ImageDraw.Draw(im, "RGBA")
        paste(im, umbrella(t, size=0.95, mood="happy", snow=True, birds=min(3, int(u * 4) + 1), tilt=-4), 560, 940)
        snow(d, t); zoom = lerp(1.0, 1.12, u); cy = 900
    elif i == 5:
        im = busstop((200, 150, 100), (230, 190, 140), (110, 95, 85)); d = ImageDraw.Draw(im, "RGBA")
        tilt = -10 + math.sin(t * 7) * 14
        paste(im, umbrella(t, size=0.95, mood="worried" if False else "shock", broken=lt > D * 0.45, tilt=tilt), 560 + math.sin(t * 9) * 12, 940)
        leaves(d, t)
        if abs(lt - D * 0.45) < 0.12: im.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 80)))
        zoom = 1.05; cx = 540 + math.sin(t * 30) * 5
    elif i == 6:
        im = busstop((90, 95, 120), (130, 135, 155), (90, 90, 100)); d = ImageDraw.Draw(im, "RGBA")
        paste(im, umbrella(t, talk=env, mood="sad" if env < 0.1 else "happy", size=1.0, broken=True, faded=0.3, tilt=-14), 560, 1000)
        im.alpha_composite(Image.new('RGBA', (W, H), (20, 20, 40, 50))); zoom, cy = lerp(1.15, 1.25, u), 980
    elif i == 7:
        im = busstop((150, 205, 245), (225, 240, 255), (110, 180, 90)); d = ImageDraw.Draw(im, "RGBA")
        r2 = np.random.default_rng(2)
        for _ in range(40):
            x, y = r2.integers(0, W), r2.integers(1290, H); d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=[(255, 130, 160), (255, 220, 80), (190, 150, 255)][r2.integers(0, 3)])
        paste(im, umbrella(t, size=0.75, mood="shock" if u > 0.5 else "sad", broken=True, faded=0.3, tilt=-14), 560, 1060)
        paste(im, cat(t, size=0.85, mood="happy"), lerp(1250, 830, ease(u)), 1150)
        zoom = lerp(1.05, 1.0, u)
    elif i == 8:
        im = busstop((150, 205, 245), (225, 240, 255), (110, 180, 90))
        paste(im, umbrella(t, size=0.75, mood="happy", broken=True, faded=0.3, tilt=-14), 440, 1060)
        paste(im, cat(t, talk=env, size=0.95, mood="happy"), 760, 1150)
        zoom, cx, cy = 1.15, 600, 1000
    else:
        im = Image.fromarray(grad((255, 170, 120), (255, 225, 180))).convert("RGBA"); d = ImageDraw.Draw(im, "RGBA")
        d.rectangle([0, 600, W, 1300], fill=(190, 140, 100)); d.polygon([(-50, 620), (540, 300), (1130, 620)], fill=(150, 70, 60), outline=OL)
        d.rectangle([380, 800, 700, 1300], fill=(110, 70, 50), outline=OL, width=8)
        d.rectangle([760, 780, 1000, 1000], fill=(255, 220, 140), outline=OL, width=8); d.rectangle([60, 780, 300, 1000], fill=(255, 220, 140), outline=OL, width=8)
        d.rectangle([0, 1300, W, H], fill=(160, 110, 70)); d.ellipse([200, 1200, 900, 1450], fill=(200, 70, 80, 200))
        paste(im, umbrella(t, size=0.7, mood="happy", broken=True, faded=0.2, tilt=-6), 420, 1110)
        paste(im, cat(t, size=0.8, mood="smug"), 680, 1260)
        d2 = ImageDraw.Draw(im, "RGBA"); d2.ellipse([420, 880, 660, 960], fill=(255, 240, 200, 70))
        zoom = lerp(1.1, 1.0, u); cy = 1050
    if zoom != 1.0:
        cw, ch = W / zoom, H / zoom
        x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    return im

m3.LINES = LINES; m3.EP = EP; m3.NAMECOL.update({"umb": (240, 110, 120), "kit": (245, 175, 100), "cat": (245, 175, 100)})

def frame(t):
    i = 0
    for j, ln in enumerate(LINES):
        if t >= ln["start"] - 0.15: i = j
    lt = t - LINES[i]["start"]; im = beat(i, t, lt)
    if i > 0 and lt < 0.25 and i not in (3,): im = Image.blend(beat(i - 1, t, t - LINES[i - 1]["start"]), im, max(0, (lt + 0.15) / 0.4))
    m3.captions(im, i, t); d = ImageDraw.Draw(im)
    if t < 3.0:
        a = int(255 * min(1, t / 0.5) * (1 if t < 2.5 else (3.0 - t) / 0.5)); f = F(FB, 84)
        for r, s in enumerate(["The Forgotten", "Umbrella"]):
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
        ims = [frame(ln["start"] + ln["dur"] * 0.6).resize((216, 384)) for ln in LINES]
        c = Image.new("RGB", (216 * 5, 384 * 2))
        for k, x in enumerate(ims): c.paste(x, ((k % 5) * 216, (k // 5) * 384))
        c.save("sheet.jpg", quality=85)
    else:
        part, parts = int(sys.argv[2]), int(sys.argv[3]); seg = TOTAL / parts
        render(part * seg, TOTAL if part == parts - 1 else (part + 1) * seg, f"part{part}.mp4")
