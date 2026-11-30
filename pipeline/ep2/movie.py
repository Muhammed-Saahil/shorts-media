"""StoryZone 2D movie engine: per-beat scenes, characters moving through the world, camera moves,
crossfades, captions. Episode: The Little Cloud."""
import sys, json, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FI = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
def F(p, s): return ImageFont.truetype(p, s)
TL = json.load(open("timeline.json")); EP = json.load(open("ep.json"))
LINES = TL["lines"]; TOTAL = TL["total"] + 0.8
OL = (50, 40, 60)
rng = np.random.default_rng(11)
YY = np.linspace(0, 1, H)[:, None, None]

def grad(top, bot):
    return np.broadcast_to(np.array(top) * (1 - YY) + np.array(bot) * YY, (H, W, 3)).astype(np.float32)
def lerp(a, b, k): return a + (b - a) * k
def ease(k): k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)
def lerpc(c1, c2, k): return tuple(int(lerp(a, b, k)) for a, b in zip(c1, c2))

# ---------------- characters (drawn at 2x, returned at 1x) ----------------
def cloud(t, mood="happy", gray=0.0, talk=0.0, size=1.0):
    S = 2; w, h = int(520 * size * S), int(400 * size * S)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    u = w / 520
    puffs = [(150, 230, 110), (260, 180, 140), (370, 230, 110), (210, 270, 100), (320, 275, 100), (95, 285, 70), (430, 285, 70)]
    body = lerpc((255, 255, 255), (150, 160, 180), gray); shade = lerpc((205, 220, 245), (110, 120, 140), gray)
    m = Image.new("L", (w, h), 0); dm = ImageDraw.Draw(m)
    for x, y, r in puffs:
        r2 = r * (1 + 0.03 * math.sin(t * 2 + x))
        dm.ellipse([(x - r2) * u, (y - r2) * u, (x + r2) * u, (y + r2) * u], fill=255)
    ol = m.filter(ImageFilter.MaxFilter(11)); o = Image.new("RGBA", (w, h), OL + (255,)); o.putalpha(ol); im.alpha_composite(o)
    yy = np.linspace(0, 1, h)[:, None]
    col = (np.array(body) * (1 - yy[..., None] * 0.6) + np.array(shade) * yy[..., None] * 0.6)
    col = np.broadcast_to(col, (h, w, 3)).astype(np.uint8)
    b = Image.fromarray(col).convert("RGBA"); b.putalpha(m); im.alpha_composite(b)
    d = ImageDraw.Draw(im)
    fx, fy = 260 * u, 250 * u; er = 26 * u
    blink = (t * 0.9) % 3.1 < 0.1
    for s in (-1, 1):
        ex = fx + s * 62 * u
        if blink or mood == "joy":
            d.arc([ex - er, fy - er, ex + er, fy + er], 200, 340, fill=OL, width=int(9 * u))
        elif mood == "sad":
            d.ellipse([ex - er, fy - er * 0.8, ex + er, fy + er * 1.1], fill=(255, 255, 255), outline=OL, width=int(7 * u))
            d.ellipse([ex - er * 0.45, fy, ex + er * 0.45, fy + er * 0.9], fill=(30, 30, 50))
            d.line([(ex - er, fy - er * 1.4 - s * 8 * u), (ex + er, fy - er * 1.4 + s * 8 * u)], fill=OL, width=int(7 * u))
        else:
            sz = 1.25 if mood == "surprised" else 1.0
            d.ellipse([ex - er * sz, fy - er * 1.15 * sz, ex + er * sz, fy + er * 1.15 * sz], fill=(255, 255, 255), outline=OL, width=int(7 * u))
            d.ellipse([ex - er * 0.55, fy - er * 0.4, ex + er * 0.55, fy + er * 0.7], fill=(30, 30, 50))
            d.ellipse([ex - er * 0.25, fy - er * 0.3, ex, fy - er * 0.05], fill=(255, 255, 255))
        d.ellipse([ex + s * 30 * u - 22 * u, fy + 30 * u, ex + s * 30 * u + 22 * u, fy + 48 * u], fill=(255, 160, 180, 160))
    my = fy + 62 * u
    if talk > 0.08:
        mh = (14 + talk * 34) * u
        d.ellipse([fx - 24 * u, my - 6 * u, fx + 24 * u, my + mh], fill=(110, 40, 60), outline=OL, width=int(6 * u))
    elif mood == "sad":
        d.arc([fx - 26 * u, my, fx + 26 * u, my + 30 * u], 200, 340, fill=OL, width=int(7 * u))
    elif mood == "surprised":
        d.ellipse([fx - 12 * u, my - 4 * u, fx + 12 * u, my + 22 * u], fill=(110, 40, 60), outline=OL, width=int(5 * u))
    else:
        d.arc([fx - 34 * u, my - 26 * u, fx + 34 * u, my + 18 * u], 20, 160, fill=OL, width=int(8 * u))
    if mood == "sad":  # tear
        ty = fy + er + ((t * 60) % 80) * u
        d.ellipse([fx + 62 * u + 6 * u, ty, fx + 62 * u + 24 * u, ty + 30 * u], fill=(120, 190, 255), outline=OL, width=3)
    # little arms
    wave = math.sin(t * 8) * 0.5 if mood in ("joy", "happy") and talk > 0 else 0
    for s in (-1, 1):
        ax = 260 * u + s * 205 * u; ay = 290 * u
        ang = (0.6 + (wave if s == 1 else 0)) if mood != "sad" else 1.3
        ex = ax + s * math.cos(ang) * 70 * u; ey = ay + math.sin(ang) * 70 * u
        d.line([(ax, ay), (ex, ey)], fill=OL, width=int(14 * u)); d.line([(ax, ay), (ex, ey)], fill=body, width=int(8 * u))
        d.ellipse([ex - 16 * u, ey - 16 * u, ex + 16 * u, ey + 16 * u], fill=body, outline=OL, width=int(5 * u))
    return im.resize((w // S, h // S), Image.LANCZOS)

def flower(t, health=1.0, mood="happy", talk=0.0, size=1.0):
    """health 0 = wilted, 1 = blooming"""
    S = 2; w, h = int(700 * size * S), int(900 * size * S)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); u = int(460 * size * S) / 460
    sway = math.sin(t * 1.5) * 10 * u * (0.3 + health)
    droop = (1 - health)
    stem_c = lerpc((150, 130, 60), (70, 160, 60), health)
    base = (350 * u, 890 * u)
    hx = 350 * u + sway + droop * 110 * u; hy = (300 + droop * 260) * u
    pts = []
    for i in range(21):
        k = i / 20
        x = lerp(base[0], hx, k) + math.sin(k * 3.14) * (40 + droop * 60) * u
        y = lerp(base[1], hy, k ** (1 - droop * 0.4))
        pts.append((x, y))
    d.line(pts, fill=OL, width=int(34 * u), joint="curve"); d.line(pts, fill=stem_c, width=int(22 * u), joint="curve")
    # leaf arms
    for s, k in ((-1, 0.45), (1, 0.6)):
        px, py = pts[int(k * 20)]
        lift = (0.2 + talk * 0.6) if (s == 1 and talk > 0.05) else 0
        ang = (0.5 - lift * 1.6 + droop * 0.8) if s == 1 else (0.5 + droop * 0.8)
        tipx = px + s * math.cos(ang) * 130 * u; tipy = py + math.sin(ang) * 90 * u - 30 * u
        poly = [(px, py), (lerp(px, tipx, 0.5), min(py, tipy) - 40 * u), (tipx, tipy), (lerp(px, tipx, 0.5), max(py, tipy) + 10 * u)]
        d.polygon(poly, fill=stem_c, outline=OL, width=int(6 * u))
    # head
    tilt = droop * 0.9
    pet_c = lerpc((190, 150, 70), (255, 200, 40), health)
    R = 120 * u
    for i in range(14):
        a = i / 14 * 6.283 + t * 0.1 * health
        pl = R * (0.55 + 0.45 * health)
        cx = hx + math.cos(a) * (R * 0.85); cy = hy + math.sin(a) * (R * 0.85) * (1 - tilt * 0.3)
        P = Image.new("RGBA", (int(R * 1.3), int(R * 0.6)), (0, 0, 0, 0)); dp = ImageDraw.Draw(P)
        dp.ellipse([2, 2, P.width - 3, P.height - 3], fill=pet_c, outline=OL, width=int(5 * u))
        P = P.rotate(-math.degrees(a), expand=True)
        im.alpha_composite(P, (int(cx - P.width / 2), int(cy - P.height / 2)))
    d = ImageDraw.Draw(im)
    d.ellipse([hx - R * 0.8, hy - R * 0.8 * (1 - tilt * 0.3), hx + R * 0.8, hy + R * 0.8 * (1 - tilt * 0.3)], fill=(130, 80, 40), outline=OL, width=int(7 * u))
    # face
    er = 18 * u; fy = hy - 10 * u + droop * 14 * u
    tired = health < 0.4
    for s in (-1, 1):
        ex = hx + s * 38 * u
        if tired or (t * 0.8) % 3.5 < 0.1:
            d.arc([ex - er, fy - er * 0.4, ex + er, fy + er * 1.2], 200, 340, fill=(255, 240, 220), width=int(6 * u))
        else:
            d.ellipse([ex - er, fy - er * 1.2, ex + er, fy + er * 1.2], fill=(255, 255, 255), outline=OL, width=int(5 * u))
            d.ellipse([ex - er * 0.5, fy - er * 0.4, ex + er * 0.5, fy + er * 0.7], fill=(20, 20, 30))
        d.ellipse([ex + s * 22 * u - 14 * u, fy + 26 * u, ex + s * 22 * u + 14 * u, fy + 40 * u], fill=(255, 140, 120, 150))
    my = fy + 48 * u
    if talk > 0.08:
        mh = (8 + talk * 26) * u
        d.ellipse([hx - 18 * u, my - 4 * u, hx + 18 * u, my + mh], fill=(90, 30, 30), outline=OL, width=int(4 * u))
    elif tired:
        d.arc([hx - 20 * u, my, hx + 20 * u, my + 24 * u], 200, 340, fill=(255, 240, 220), width=int(5 * u))
    else:
        d.arc([hx - 26 * u, my - 20 * u, hx + 26 * u, my + 14 * u], 20, 160, fill=(255, 240, 220), width=int(6 * u))
    return im.resize((w // S, h // S), Image.LANCZOS)

# ---------------- backgrounds ----------------
STARS = [(rng.integers(0, W), rng.integers(0, 1200), rng.random()) for _ in range(220)]
RAIN = rng.random((320, 3))
CRACKS = []
for _ in range(40):
    x, y = rng.integers(0, W), rng.integers(1350, H)
    seg = [(x, y)]
    for _ in range(5):
        x += rng.integers(-60, 60); y += rng.integers(-30, 30); seg.append((x, y))
    CRACKS.append(seg)

def hills(d, base_y, col, amp, freq, off):
    pts = [(0, H)] + [(x, base_y + math.sin(x * freq + off) * amp + math.sin(x * freq * 2.3 + off * 1.7) * amp * 0.4) for x in range(0, W + 20, 20)] + [(W, H)]
    d.polygon(pts, fill=col)

def tree(d, x, y, s, col=(60, 140, 70)):
    d.rectangle([x - 12 * s, y - 80 * s, x + 12 * s, y], fill=(110, 75, 45))
    for dx, dy, r in ((0, -150, 70), (-50, -110, 55), (50, -110, 55)):
        d.ellipse([x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s], fill=col)

def rain(d, t, dens=1.0, area=(0, 0, W, H)):
    x0, y0, x1, y1 = area
    for i, (rx, ry, rs) in enumerate(RAIN):
        if i > len(RAIN) * dens: break
        x = x0 + (rx * (x1 - x0) + t * 80) % (x1 - x0); y = y0 + (ry * (y1 - y0) + t * (1100 + rs * 500)) % (y1 - y0)
        d.line([(x, y), (x - 6, y + 40)], fill=(190, 210, 240, 200), width=4)

PARK_CACHE = {}
def park(t, wet=0.0):
    key = round(wet, 1)
    if key not in PARK_CACHE:
        sky = grad(lerpc((120, 190, 250), (110, 120, 140), wet), lerpc((210, 236, 255), (170, 175, 185), wet))
        im = Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im)
        if wet < 0.5: d.ellipse([780, 180, 960, 360], fill=(255, 236, 150))
        hills(d, 1150, lerpc((140, 200, 120), (100, 140, 100), wet), 40, 0.006, 1)
        for x, s in ((120, 1.2), (330, 0.9), (900, 1.3)): tree(d, x, 1180, s, lerpc((60, 150, 70), (50, 110, 60), wet))
        hills(d, 1300, lerpc((110, 180, 90), (80, 130, 80), wet), 25, 0.009, 3)
        # picnic blanket
        bx, by = 300, 1500
        for i in range(6):
            for j in range(3):
                c = (230, 70, 70) if (i + j) % 2 else (255, 245, 240)
                d.polygon([(bx + i * 80 + j * 30, by + j * 50), (bx + (i + 1) * 80 + j * 30, by + j * 50), (bx + (i + 1) * 80 + (j + 1) * 30, by + (j + 1) * 50), (bx + i * 80 + (j + 1) * 30, by + (j + 1) * 50)], fill=c)
        d.rounded_rectangle([420, 1400, 560, 1500], 20, fill=(180, 120, 60), outline=OL, width=5)
        d.arc([440, 1350, 540, 1450], 180, 360, fill=OL, width=8)
        if wet > 0.5:
            for x in (200, 650, 850): d.ellipse([x, 1700, x + 160, 1740], fill=(150, 170, 200))
        PARK_CACHE[key] = im
    return PARK_CACHE[key].copy()

def night(t):
    sky = grad((8, 12, 40), (40, 40, 90))
    im = Image.fromarray(sky.astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im)
    for x, y, b in STARS:
        v = int(140 + 110 * (0.5 + 0.5 * math.sin(t * 3 + b * 20))); r = 1 + (b > 0.85)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(v, v, min(255, v + 20)))
    d.ellipse([140, 200, 300, 360], fill=(250, 245, 220)); d.ellipse([185, 190, 335, 340], fill=(14, 18, 50))
    hills(d, 1500, (20, 22, 50), 30, 0.005, 2)
    for i in range(14):
        x = 40 + i * 75; hh = 120 + (i * 37 % 90)
        d.rectangle([x, 1560 - hh, x + 60, 1700], fill=(15, 16, 35))
        for wy in range(int(1580 - hh), 1680, 30):
            if (i * 7 + wy) % 3 == 0: d.rectangle([x + 15, wy, x + 27, wy + 14], fill=(255, 210, 120))
    d.rectangle([0, 1700, W, H], fill=(12, 12, 28))
    return im

def field(t, green=0.0, rainy=0.0):
    skyt = lerpc(lerpc((250, 150, 70), (120, 130, 150), rainy), (110, 190, 250), green)
    skyb = lerpc(lerpc((255, 220, 150), (170, 175, 185), rainy), (220, 240, 255), green)
    im = Image.fromarray(grad(skyt, skyb).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im)
    if rainy < 0.5 or green > 0.6:
        d.ellipse([700, 220, 940, 460], fill=lerpc((255, 120, 60), (255, 236, 150), green))
    ground = lerpc(lerpc((190, 140, 90), (120, 90, 70), rainy), (90, 170, 80), green)
    hills(d, 1250, lerpc(ground, (0, 0, 0), 0.1), 20, 0.004, 5)
    d.rectangle([0, 1330, W, H], fill=ground)
    if green < 0.5:
        for seg in CRACKS: d.line(seg, fill=lerpc((140, 100, 60), (90, 70, 55), rainy), width=4)
    if green > 0:
        r2 = np.random.default_rng(4)
        for i in range(int(90 * green)):
            x, y = r2.integers(0, W), r2.integers(1340, H)
            hgt = 40 * green
            d.line([(x, y), (x + 4, y - hgt)], fill=(60, 150, 60), width=6)
            if i % 3 == 0 and green > 0.6:
                c = [(255, 120, 150), (255, 220, 80), (180, 140, 255)][i % 3]
                d.ellipse([x - 10, y - hgt - 10, x + 14, y - hgt + 14], fill=c)
    return im

def rainbow(d, a):
    cols = [(255, 80, 80), (255, 160, 60), (255, 230, 80), (100, 210, 110), (80, 160, 255), (150, 100, 230)]
    for i, c in enumerate(cols):
        r = 760 - i * 34
        d.arc([W / 2 - r, 1250 - r, W / 2 + r, 1250 + r], 180, 360, fill=c + (int(200 * a),), width=36)

# ---------------- beats ----------------
def talk_env(i, t):
    ln = LINES[i]
    if ln["start"] <= t < ln["start"] + ln["dur"]:
        return ln["env"][min(int((t - ln["start"]) * FPS), len(ln["env"]) - 1)]
    return 0.0

def paste(img, sprite, cx, cy):
    img.alpha_composite(sprite, (int(cx - sprite.width / 2), int(cy - sprite.height / 2)))

def beat(i, t, lt):
    """Return composed RGBA frame for beat i. t = global time, lt = local time in beat."""
    D = LINES[i]["dur"] + 0.28; u = min(1, lt / D); env = talk_env(i, t)
    zoom, cx, cy = 1.0, W / 2, H / 2
    if i == 0:
        im = park(t); cx_c = lerp(-200, 560, ease(u * 1.3))
        paste(im, cloud(t, "happy", size=0.9), cx_c, 520 + math.sin(t * 2) * 10)
        zoom = lerp(1.0, 1.08, u)
    elif i == 1:
        im = park(t); paste(im, cloud(t, "joy", talk=env, size=1.1), 560, lerp(520, 760, ease(u * 2)) + math.sin(t * 3) * 10)
        zoom, cy = 1.12, 1000
    elif i == 2:
        k = ease(u * 1.5); im = park(t, wet=k * 0.6); d = ImageDraw.Draw(im, "RGBA")
        paste(im, cloud(t, "joy", gray=k * 0.7, size=1.1), 560, 760)
        rain(d, t, dens=k, area=(330, 900, 800, H))
        zoom = lerp(1.0, 1.1, u)
    elif i == 3:
        im = park(t, wet=1.0); d = ImageDraw.Draw(im, "RGBA")
        rain(d, t, dens=0.5, area=(330, 900, 800, H))
        paste(im, cloud(t, "sad", gray=0.7, size=1.1), 560, 760 + math.sin(t) * 6)
        zoom, cy = lerp(1.0, 1.2, u), 1100
    elif i == 4:
        im = night(t); paste(im, cloud(t, "sad", gray=0.3, talk=env, size=0.85), lerp(620, 420, u), 900 + math.sin(t * 1.2) * 12)
        zoom = lerp(1.15, 1.05, u)
    elif i == 5:
        im = field(t); paste(im, flower(t, health=0.05, size=0.8), 300, 1250)
        paste(im, flower(t + 1, health=0.0, size=0.6), 760, 1310)
        paste(im, cloud(t, "happy", gray=0.2, size=0.7), lerp(1300, 760, ease(u)), 420)
        zoom = lerp(1.0, 1.06, u)
    elif i == 6:
        im = field(t); paste(im, flower(t, health=0.12, talk=env, size=1.25), 540, 1180)
        zoom, cx, cy = 1.12, 540, 980
    elif i == 7:
        im = field(t); paste(im, cloud(t, "surprised", gray=0.2, talk=env, size=1.2), 540, 760 + math.sin(t * 2) * 8)
        paste(im, flower(t, health=0.15, size=0.8), 300, 1300)
        zoom, cy = 1.1, 900
    elif i == 8:
        k = ease(u); im = field(t, green=k * 0.7, rainy=1 - k * 0.3); d = ImageDraw.Draw(im, "RGBA")
        paste(im, cloud(t, "joy", gray=0.45, size=1.0), 540, 520 + math.sin(t * 4) * 12)
        rain(d, t, dens=1.0, area=(0, 640, W, H))
        paste(im, flower(t, health=k, size=0.9), 300, 1250); paste(im, flower(t + 1, health=k * 0.9, size=0.65), 780, 1320)
        zoom = lerp(1.0, 1.06, u)
    elif i == 9:
        im = field(t, green=1.0); d = ImageDraw.Draw(im, "RGBA"); rainbow(d, 0.7)
        paste(im, flower(t, health=1.0, talk=env, size=1.2), 420, 1180)
        paste(im, cloud(t, "joy", size=0.75), 760, 560 + math.sin(t * 2) * 10)
        zoom, cx, cy = 1.08, 520, 900
    else:
        im = field(t, green=1.0); d = ImageDraw.Draw(im, "RGBA"); rainbow(d, min(1, 0.7 + u))
        paste(im, flower(t, health=1.0, size=0.8), 300, 1260); paste(im, flower(t + 2, health=1.0, size=0.6), 780, 1320)
        paste(im, flower(t + 4, health=1.0, size=0.5), 560, 1360)
        paste(im, cloud(t, "happy", size=0.8), lerp(540, 600, u), lerp(520, 420, u))
        zoom = lerp(1.08, 1.0, u)
    if zoom != 1.0:
        cw, ch = W / zoom, H / zoom
        x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    return im

_g = np.zeros((H, W), np.uint8); _y = np.arange(H)
_g[:] = np.clip((_y - 1380) / 300, 0, 1)[:, None] * 150
SHADE = Image.new("RGBA", (W, H), (10, 8, 20, 0)); SHADE.putalpha(Image.fromarray(_g))
def captions(im, i, t):
    ln = LINES[i]
    if t > ln["start"] + ln["dur"] + 0.25: return
    im.alpha_composite(SHADE)
    d = ImageDraw.Draw(im)
    narr = ln["who"] == "narr"
    f = F(FI, 60) if narr else F(FB, 64)
    words = ln["text"].split(); k = min(len(words), int((t - ln["start"]) / max(ln["dur"], 0.1) * len(words)) + 1)
    rows, cur = [], []
    for w_ in words:
        if d.textlength(" ".join(cur + [w_]), font=f) > 940 and cur: rows.append(cur); cur = [w_]
        else: cur.append(w_)
    rows.append(cur)
    y = 1560
    if not narr:
        name = EP["cast"][ln["who"]]["name"]; fn = F(FB, 38); nw = d.textlength(name, font=fn) + 44
        col = (255, 214, 90) if ln["who"] == "flower" else (150, 210, 255)
        d.rounded_rectangle([(W - nw) / 2, y - 76, (W + nw) / 2, y - 22], 27, fill=col, outline=(30, 25, 40), width=4)
        d.text(((W - nw) / 2 + 22, y - 71), name, font=fn, fill=(30, 25, 40))
    n = 0
    for r in rows:
        x = (W - d.textlength(" ".join(r), font=f)) / 2
        for w_ in r:
            n += 1
            c = (255, 255, 255) if n <= k else (255, 255, 255, 110)
            if not narr and n == k: c = (255, 225, 90)
            d.text((x, y), w_, font=f, fill=c, stroke_width=8, stroke_fill=(20, 15, 30))
            x += d.textlength(w_ + " ", font=f)
        y += 80

def frame(t):
    i = 0
    for j, ln in enumerate(LINES):
        if t >= ln["start"] - 0.15: i = j
    lt = t - LINES[i]["start"]
    im = beat(i, t, lt)
    # crossfade from previous beat
    if i > 0 and lt < 0.25:
        prev = beat(i - 1, t, t - LINES[i - 1]["start"])
        im = Image.blend(prev, im, max(0, (lt + 0.15) / 0.4))
    captions(im, i, t)
    d = ImageDraw.Draw(im)
    if t < 3.0:
        a = int(255 * min(1, t / 0.5) * (1 if t < 2.5 else (3.0 - t) / 0.5))
        ttl = EP["title"]; f = F(FB, 92); tw = d.textlength(ttl, font=f)
        d.text(((W - tw) / 2, 160), ttl, font=f, fill=(255, 255, 255, a), stroke_width=10, stroke_fill=(30, 25, 50))
    if t > TOTAL - 1.4:
        f = F(FB, 54); s = "Follow StoryZone for more"; tw = d.textlength(s, font=f)
        d.text(((W - tw) / 2, 200), s, font=f, fill=(255, 255, 255), stroke_width=8, stroke_fill=(30, 25, 50))
    return im.convert("RGB")

def render(a, b, out):
    n0, n1 = round(a * FPS), round(b * FPS)
    tmp = out.replace(".mp4", ".tmp.mp4")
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
        c = Image.new("RGB", (216 * 6, 384 * 2))
        for k, x in enumerate(ims): c.paste(x, ((k % 6) * 216, (k // 6) * 384))
        c.save("sheet.jpg", quality=85)
    else:
        part, parts = int(sys.argv[2]), int(sys.argv[3]); seg = TOTAL / parts
        render(part * seg, TOTAL if part == parts - 1 else (part + 1) * seg, f"part{part}.mp4")
