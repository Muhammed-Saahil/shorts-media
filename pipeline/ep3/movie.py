"""StoryZone episode: The Slowest Delivery (funny). 2D movie engine (based on ep2)."""
import sys, json, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FI = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
def F(p, s): return ImageFont.truetype(p, s)
TL = json.load(open("timeline.json")); EP = json.load(open("ep.json"))
LINES = TL["lines"]; TOTAL = TL["total"] + 0.8
OL = (45, 35, 40)
rng = np.random.default_rng(21)
YY = np.linspace(0, 1, H)[:, None, None]
def grad(top, bot): return np.broadcast_to(np.array(top) * (1 - YY) + np.array(bot) * YY, (H, W, 3)).astype(np.uint8)
def lerp(a, b, k): return a + (b - a) * k
def ease(k): k = max(0.0, min(1.0, k)); return k * k * (3 - 2 * k)
S = 2

def eyes(d, cx, cy, er, t, mood="happy", ph=0.0, u=1.0):
    blink = (t * 0.9 + ph) % 3.2 < 0.1
    for s in (-1, 1):
        ex = cx + s * er * 1.25
        if blink or mood == "smug":
            d.arc([ex - er, cy - er * 0.6, ex + er, cy + er * 0.9], 200, 340, fill=OL, width=int(7 * u))
            if mood == "smug": d.line([(ex - er, cy - er * 0.9), (ex + er, cy - er * 0.7)], fill=OL, width=int(6 * u))
        else:
            sz = 1.3 if mood == "shock" else 1.0
            d.ellipse([ex - er * sz, cy - er * 1.15 * sz, ex + er * sz, cy + er * 1.15 * sz], fill=(255, 255, 255), outline=OL, width=int(6 * u))
            pr = er * (0.35 if mood == "shock" else 0.55)
            d.ellipse([ex - pr, cy - pr * 0.7, ex + pr, cy + pr * 1.2], fill=(25, 20, 30))
            d.ellipse([ex - pr * 0.4, cy - pr * 0.6, ex, cy - pr * 0.1], fill=(255, 255, 255))

def mouth(d, cx, cy, w, talk, mood, u=1.0):
    if talk > 0.08:
        h = w * (0.3 + talk * 0.9)
        d.ellipse([cx - w * 0.6, cy - w * 0.15, cx + w * 0.6, cy + h], fill=(110, 35, 45), outline=OL, width=int(5 * u))
    elif mood == "shock":
        d.ellipse([cx - w * 0.3, cy - w * 0.1, cx + w * 0.3, cy + w * 0.6], fill=(110, 35, 45), outline=OL, width=int(5 * u))
    else:
        d.arc([cx - w * 0.7, cy - w * 0.5, cx + w * 0.7, cy + w * 0.4], 20, 160, fill=OL, width=int(6 * u))

def cake_box(d, x, y, w, u, dusty=False):
    h = w * 0.7
    d.rectangle([x - w / 2, y - h, x + w / 2, y], fill=(255, 190, 210) if not dusty else (205, 170, 175), outline=OL, width=int(6 * u))
    d.rectangle([x - w * 0.07, y - h, x + w * 0.07, y], fill=(230, 60, 100))
    d.ellipse([x - w * 0.22, y - h - w * 0.16, x, y - h + w * 0.04], outline=(230, 60, 100), width=int(10 * u))
    d.ellipse([x, y - h - w * 0.16, x + w * 0.22, y - h + w * 0.04], outline=(230, 60, 100), width=int(10 * u))
    if dusty:
        for k in range(3):  # cobweb strands
            d.line([(x - w / 2, y - h + k * 16 * u), (x - w / 2 + (40 - k * 10) * u, y - h)], fill=(240, 240, 240), width=int(3 * u))

def turtle(t, walking=False, talk=0.0, mood="happy", box=True, snow=False, dusty=False, size=1.0, hat=None):
    w, h = int(560 * size * S), int(520 * size * S); u = w / 560
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ph = t * 2.2 if walking else 0
    bob = abs(math.sin(ph)) * 6 * u if walking else math.sin(t * 2) * 3 * u
    base = 470 * u
    # legs
    for k, lx in enumerate((150, 220, 330, 400)):
        sw = math.sin(ph + k * 1.6) * 18 * u if walking else 0
        d.rounded_rectangle([lx * u + sw - 30 * u, base - 90 * u, lx * u + sw + 30 * u, base], 22 * u, fill=(120, 190, 90), outline=OL, width=int(6 * u))
    # head + neck (right)
    hx, hy = 470 * u, 300 * u - bob + math.sin(t * 1.6) * 4 * u
    d.rounded_rectangle([370 * u, hy - 10 * u, 450 * u, 390 * u - bob], 30 * u, fill=(130, 200, 100), outline=OL, width=int(6 * u))
    d.ellipse([hx - 75 * u, hy - 80 * u, hx + 75 * u, hy + 70 * u], fill=(130, 200, 100), outline=OL, width=int(6 * u))
    eyes(d, hx + 5 * u, hy - 15 * u, 20 * u, t, mood, 1.3, u)
    mouth(d, hx + 10 * u, hy + 30 * u, 26 * u, talk, mood, u)
    d.ellipse([hx + 30 * u, hy + 5 * u, hx + 55 * u, hy + 20 * u], fill=(255, 150, 150, 150))
    # delivery cap
    d.chord([hx - 70 * u, hy - 120 * u, hx + 70 * u, hy - 10 * u], 180, 360, fill=(220, 50, 50), outline=OL, width=int(6 * u))
    d.rounded_rectangle([hx - 10 * u, hy - 72 * u, hx + 100 * u, hy - 56 * u], 8 * u, fill=(200, 40, 40), outline=OL, width=int(5 * u))
    # shell
    sy = 400 * u - bob
    d.chord([60 * u, sy - 300 * u, 420 * u, sy + 40 * u], 180, 360, fill=(90, 150, 70), outline=OL, width=int(7 * u))
    for cx, cy in ((240, -190), (160, -100), (320, -100), (240, -60)):
        pts = [((240 + (cx - 240)) * u + 48 * u * math.cos(a), sy + cy * u + 40 * u * math.sin(a)) for a in np.linspace(0, 6.283, 7)]
        d.polygon(pts, fill=(110, 175, 85), outline=(60, 110, 50))
    d.rounded_rectangle([50 * u, sy - 20 * u, 430 * u, sy + 20 * u], 18 * u, fill=(200, 180, 110), outline=OL, width=int(6 * u))
    if snow: d.chord([120 * u, sy - 310 * u, 360 * u, sy - 200 * u], 180, 360, fill=(250, 252, 255))
    if box: cake_box(d, 240 * u, sy - 160 * u, 170 * u, u, dusty)
    if hat == "party": d.polygon([(hx - 40 * u, hy - 70 * u), (hx + 40 * u, hy - 70 * u), (hx, hy - 190 * u)], fill=(80, 170, 255), outline=OL)
    return im.resize((w // S, h // S), Image.LANCZOS)

def owl(t, talk=0.0, mood="happy", size=1.0):
    w, h = int(460 * size * S), int(560 * size * S); u = w / 460
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bob = math.sin(t * 2) * 4 * u
    d.ellipse([60 * u, 150 * u + bob, 400 * u, 540 * u], fill=(150, 100, 60), outline=OL, width=int(7 * u))
    d.ellipse([130 * u, 300 * u + bob, 330 * u, 520 * u], fill=(240, 220, 180))
    flap = math.sin(t * 10) * 0.4 * min(1, talk * 3)
    for s in (-1, 1):
        cx = 230 * u + s * 170 * u
        P = Image.new("RGBA", (int(120 * u), int(220 * u)), (0, 0, 0, 0))
        ImageDraw.Draw(P).ellipse([2, 2, P.width - 3, P.height - 3], fill=(120, 80, 45), outline=OL, width=int(6 * u))
        P = P.rotate(s * (15 + math.degrees(flap) * s), expand=True)
        im.alpha_composite(P, (int(cx - P.width / 2), int(320 * u + bob)))
    d = ImageDraw.Draw(im)
    for s in (-1, 1):
        d.ellipse([230 * u + s * 75 * u - 62 * u, 230 * u + bob - 62 * u, 230 * u + s * 75 * u + 62 * u, 230 * u + bob + 62 * u], fill=(250, 190, 80), outline=OL, width=int(6 * u))
    eyes(d, 230 * u, 230 * u + bob, 44 * u, t, mood, 0.7, u)
    d.polygon([(205 * u, 290 * u + bob), (255 * u, 290 * u + bob), (230 * u, 330 * u + bob + talk * 25 * u)], fill=(250, 160, 40), outline=OL)
    # chef hat
    d.rectangle([150 * u, 100 * u + bob, 310 * u, 170 * u + bob], fill=(255, 255, 255), outline=OL, width=int(6 * u))
    for cx in (160, 230, 300):
        d.ellipse([(cx - 55) * u, 20 * u + bob, (cx + 55) * u, 130 * u + bob], fill=(255, 255, 255), outline=OL, width=int(6 * u))
    d.rectangle([156 * u, 100 * u + bob, 304 * u, 160 * u + bob], fill=(255, 255, 255))
    return im.resize((w // S, h // S), Image.LANCZOS)

def bunny(t, talk=0.0, mood="happy", size=1.0, hat=True):
    w, h = int(440 * size * S), int(700 * size * S); u = w / 440
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    hop = abs(math.sin(t * 3)) * 10 * u if mood == "happy" else (math.sin(t * 30) * 3 * u if mood == "shock" else 0)
    for s in (-1, 1):
        ex = 220 * u + s * 60 * u; tilt = s * 8 + (0 if mood != "shock" else s * 12)
        P = Image.new("RGBA", (int(90 * u), int(260 * u)), (0, 0, 0, 0)); dp = ImageDraw.Draw(P)
        dp.ellipse([2, 2, P.width - 3, P.height - 3], fill=(255, 255, 255), outline=OL, width=int(6 * u))
        dp.ellipse([P.width * 0.28, P.height * 0.12, P.width * 0.72, P.height * 0.85], fill=(255, 190, 200))
        P = P.rotate(-tilt, expand=True)
        im.alpha_composite(P, (int(ex - P.width / 2), int(10 * u - hop)))
    d = ImageDraw.Draw(im)
    d.ellipse([90 * u, 380 * u - hop, 350 * u, 690 * u - hop], fill=(255, 255, 255), outline=OL, width=int(7 * u))
    d.ellipse([100 * u, 200 * u - hop, 340 * u, 430 * u - hop], fill=(255, 255, 255), outline=OL, width=int(7 * u))
    eyes(d, 220 * u, 300 * u - hop, 28 * u, t, mood, 2.1, u)
    d.ellipse([205 * u, 345 * u - hop, 235 * u, 365 * u - hop], fill=(255, 130, 150))
    mouth(d, 220 * u, 385 * u - hop, 30 * u, talk, mood, u)
    for s in (-1, 1):
        ang = (-1.2 if mood == "shock" else 0.9) + (math.sin(t * 8) * 0.3 if talk > 0.1 else 0)
        ax, ay = 220 * u + s * 115 * u, 470 * u - hop
        bx, by = ax + s * math.cos(ang) * 90 * u, ay + math.sin(ang) * 90 * u
        d.line([(ax, ay), (bx, by)], fill=OL, width=int(30 * u)); d.line([(ax, ay), (bx, by)], fill=(255, 255, 255), width=int(20 * u))
    if hat: d.polygon([(170 * u, 215 * u - hop), (270 * u, 215 * u - hop), (230 * u, 90 * u - hop)], fill=(255, 200, 60), outline=OL, width=int(5 * u))
    return im.resize((w // S, h // S), Image.LANCZOS)

# ---------------- backgrounds ----------------
LEAVES = rng.random((60, 4)); SNOW = rng.random((200, 3)); PETALS = rng.random((50, 4))
def tree(d, x, y, s, crown, trunk=(110, 75, 45), cap=None):
    d.rectangle([x - 16 * s, y - 160 * s, x + 16 * s, y], fill=trunk)
    for dx, dy, r in ((0, -260, 110), (-80, -190, 85), (80, -190, 85)):
        d.ellipse([x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s], fill=crown)
        if cap: d.chord([x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r * 0.2) * s], 180, 360, fill=cap)

def hills(d, base_y, col, amp, freq, off):
    pts = [(0, H)] + [(x, base_y + math.sin(x * freq + off) * amp) for x in range(0, W + 20, 20)] + [(W, H)]
    d.polygon(pts, fill=col)

CACHE = {}
def bg(kind):
    if kind in CACHE: return CACHE[kind].copy()
    if kind == "bakery":
        im = Image.fromarray(grad((250, 225, 190), (235, 195, 150))).convert("RGBA"); d = ImageDraw.Draw(im)
        for sy in (420, 700):
            d.rectangle([60, sy, 1020, sy + 26], fill=(150, 100, 60))
            for k in range(6):
                x = 110 + k * 150
                d.ellipse([x, sy - 70, x + 120, sy + 4], fill=(215, 150, 70), outline=OL, width=4)
                for j in range(3): d.line([(x + 30 + j * 25, sy - 55), (x + 45 + j * 25, sy - 20)], fill=(250, 220, 160), width=5)
        d.rectangle([0, 1250, W, H], fill=(190, 130, 80)); d.rectangle([0, 1250, W, 1290], fill=(220, 170, 120))
        d.text((380, 140), "BAKERY", font=F(FB, 90), fill=(170, 100, 60))
    elif kind == "autumn":
        im = Image.fromarray(grad((250, 180, 110), (255, 225, 170))).convert("RGBA"); d = ImageDraw.Draw(im)
        hills(d, 1150, (210, 140, 70), 30, 0.005, 1)
        for x, s, c in ((120, 1.1, (220, 90, 40)), (420, 0.8, (240, 160, 50)), (900, 1.2, (200, 70, 40))): tree(d, x, 1260, s, c)
        d.rectangle([0, 1260, W, H], fill=(170, 120, 70)); d.polygon([(0, 1420), (W, 1360), (W, 1520), (0, 1600)], fill=(200, 160, 110))
    elif kind == "winter":
        im = Image.fromarray(grad((170, 200, 235), (230, 240, 250))).convert("RGBA"); d = ImageDraw.Draw(im)
        hills(d, 1150, (235, 242, 250), 30, 0.005, 2)
        for x, s in ((150, 1.1), (520, 0.8), (920, 1.2)): tree(d, x, 1260, s, (60, 110, 80), cap=(250, 252, 255))
        d.rectangle([0, 1260, W, H], fill=(245, 248, 252)); d.polygon([(0, 1420), (W, 1360), (W, 1520), (0, 1600)], fill=(225, 232, 245))
    elif kind == "spring":
        im = Image.fromarray(grad((120, 200, 250), (215, 240, 255))).convert("RGBA"); d = ImageDraw.Draw(im)
        hills(d, 1150, (130, 200, 100), 30, 0.005, 3)
        for x, s in ((150, 1.1), (520, 0.8), (920, 1.2)): tree(d, x, 1260, s, (255, 180, 210))
        d.rectangle([0, 1260, W, H], fill=(110, 185, 85)); d.polygon([(0, 1420), (W, 1360), (W, 1520), (0, 1600)], fill=(200, 175, 120))
        r2 = np.random.default_rng(8)
        for _ in range(60):
            x, y = r2.integers(0, W), r2.integers(1280, H)
            d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=[(255, 120, 150), (255, 230, 80), (190, 150, 255)][r2.integers(0, 3)])
    elif kind == "house":
        im = Image.fromarray(grad((130, 200, 250), (220, 240, 255))).convert("RGBA"); d = ImageDraw.Draw(im)
        d.ellipse([-200, 700, 1280, 1700], fill=(110, 185, 85), outline=OL, width=6)
        d.chord([560, 880, 860, 1240], 180, 360, fill=(140, 90, 50), outline=OL, width=8)
        d.rectangle([560, 1060, 860, 1260], fill=(140, 90, 50), outline=OL, width=8)
        d.ellipse([800, 1110, 830, 1140], fill=(250, 200, 60))
        for k in range(9):
            x = 80 + k * 110; y = 820 + math.sin(k * 0.7) * 30
            d.polygon([(x, y), (x + 70, y), (x + 35, y + 70)], fill=[(255, 90, 90), (255, 200, 60), (80, 170, 255)][k % 3], outline=OL)
        d.line([(60, 820), (1040, 820)], fill=OL, width=4)
        d.rectangle([0, 1260, W, H], fill=(110, 185, 85))
        d.rounded_rectangle([90, 900, 440, 1010], 14, fill=(255, 250, 235), outline=OL, width=6)
        d.text((112, 925), "HAPPY B-DAY!", font=F(FB, 48), fill=(220, 60, 90))
    CACHE[kind] = im
    return im.copy()

def particles(d, kind, t):
    if kind == "autumn":
        for x0, y0, sp, c in LEAVES:
            x = (x0 * W + math.sin(t * 2 + x0 * 10) * 60) % W; y = (y0 * H + t * (120 + sp * 120)) % H
            d.ellipse([x - 14, y - 8, x + 14, y + 8], fill=[(230, 100, 40), (250, 170, 50), (200, 70, 40)][int(c * 3)])
    elif kind == "winter":
        for x0, y0, sp in SNOW:
            x = (x0 * W + math.sin(t + x0 * 10) * 30) % W; y = (y0 * H + t * (90 + sp * 90)) % H; r = 4 + sp * 6
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    elif kind == "spring":
        for x0, y0, sp, c in PETALS:
            x = (x0 * W + t * 60) % W; y = (y0 * H * 0.7 + math.sin(t * 2 + x0 * 9) * 40 + t * 40) % (H * 0.7)
            d.ellipse([x - 9, y - 6, x + 9, y + 6], fill=(255, 190, 215))

def paste(img, sp, cx, cy): img.alpha_composite(sp, (int(cx - sp.width / 2), int(cy - sp.height / 2)))
def env_of(i, t):
    ln = LINES[i]
    if ln["start"] <= t < ln["start"] + ln["dur"]: return ln["env"][min(int((t - ln["start"]) * FPS), len(ln["env"]) - 1)]
    return 0.0

def calendar(d, text, a=1.0):
    d.rounded_rectangle([700, 230, 1000, 430], 22, fill=(255, 255, 255, int(235 * a)), outline=OL, width=6)
    d.rectangle([700, 230, 1000, 300], fill=(230, 60, 70, int(255 * a)))
    for x in (760, 940): d.ellipse([x - 12, 214, x + 12, 246], fill=OL)
    f = F(FB, 54 if len(text) < 8 else 42); tw = d.textlength(text, font=f); d.text((850 - tw / 2, 333), text, font=f, fill=(40, 30, 40))

def beat(i, t, lt):
    D = LINES[i]["dur"] + 0.28; u = min(1, lt / D); env = env_of(i, t)
    zoom, cx, cy = 1.0, W / 2, H / 2
    if i == 0:
        im = bg("bakery"); d = ImageDraw.Draw(im)
        paste(im, owl(t, size=0.85), 760, 1040)
        d.rectangle([520, 1180, 1080, 1260], fill=(160, 100, 60), outline=OL, width=6)
        cake_box(d, 640, 1180, 150, 1.0)
        paste(im, turtle(t, walking=lt < D * 0.8, box=False, size=0.8), lerp(-150, 260, ease(u * 1.2)), 1240)
        zoom = lerp(1.0, 1.06, u)
    elif i == 1:
        im = bg("bakery"); d = ImageDraw.Draw(im)
        paste(im, owl(t, talk=env, size=1.25), 640, 980)
        d.rectangle([300, 1180, 1080, 1260], fill=(160, 100, 60), outline=OL, width=6)
        cake_box(d, lerp(560, 420, ease(u)), 1180, 170, 1.0)
        paste(im, turtle(t, box=False, size=0.8), 210, 1240)
        zoom, cx, cy = 1.12, 520, 1000
    elif i == 2:
        im = bg("bakery"); paste(im, turtle(t, talk=env, mood="smug" if env < 0.1 and u > 0.6 else "happy", size=1.4), 520, 1150)
        zoom, cy = 1.12, 1050
    elif i in (3, 4, 5):
        kind = {3: "autumn", 4: "winter", 5: "spring"}[i]; im = bg(kind); d = ImageDraw.Draw(im, "RGBA")
        start = {3: 120, 4: 320, 5: 520}[i]
        paste(im, turtle(t, walking=True, snow=(i >= 4), size=0.95), start + lerp(0, 90, u), 1330)
        particles(d, kind, t)
        calendar(d, {3: "OCTOBER", 4: "JANUARY", 5: "APRIL"}[i])
        zoom = lerp(1.0, 1.04, u)
    elif i == 6:
        im = bg("house"); paste(im, bunny(t, talk=env, mood="shock", size=1.0, hat=True), 710, 1000)
        paste(im, turtle(t, walking=lt < 0.8, dusty=True, size=0.85, mood="happy"), lerp(160, 300, ease(u * 2)), 1300)
        zoom, cx, cy = 1.1, 560, 1050
    elif i == 7:
        im = bg("house"); paste(im, bunny(t, mood="shock", size=0.8), 820, 1050)
        paste(im, turtle(t, talk=env, mood="smug" if env < 0.08 else "happy", dusty=True, size=1.3), 420, 1200)
        zoom, cx, cy = 1.15, 500, 1050
    else:
        im = bg("house"); d = ImageDraw.Draw(im)
        paste(im, bunny(t, mood="happy", size=0.85), 760, 1050)
        paste(im, turtle(t, box=False, size=0.9, hat="party"), 330, 1290)
        cake_box(d, 560, 1330, 160, 1.0)
        for k in range(3): d.rectangle([520 + k * 30, 1180 - 40, 532 + k * 30, 1180], fill=(255, 255, 255)); d.ellipse([518 + k * 30, 1120 + math.sin(t * 9 + k) * 4, 534 + k * 30, 1142], fill=(255, 190, 60))
        calendar(d, "NEXT YEAR")
        zoom = lerp(1.06, 1.0, u)
    if zoom != 1.0:
        cw, ch = W / zoom, H / zoom
        x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    return im

_g = np.clip((np.arange(H) - 1380) / 300, 0, 1)[:, None] * 150
SHADE = Image.new("RGBA", (W, H), (10, 8, 20, 0)); SHADE.putalpha(Image.fromarray(np.broadcast_to(_g, (H, W)).astype(np.uint8)))
NAMECOL = {"owl": (250, 190, 80), "turtle": (140, 210, 110), "bunny": (255, 190, 210)}

def captions(im, i, t):
    ln = LINES[i]
    if t > ln["start"] + ln["dur"] + 0.25: return
    im.alpha_composite(SHADE); d = ImageDraw.Draw(im)
    narr = ln["who"] == "narr"; f = F(FI, 60) if narr else F(FB, 64)
    words = ln["text"].split(); k = min(len(words), int((t - ln["start"]) / max(ln["dur"], 0.1) * len(words)) + 1)
    rows, cur = [], []
    for w_ in words:
        if d.textlength(" ".join(cur + [w_]), font=f) > 940 and cur: rows.append(cur); cur = [w_]
        else: cur.append(w_)
    rows.append(cur); y = 1560
    if not narr:
        name = EP["cast"][ln["who"]]["name"]; fn = F(FB, 38); nw = d.textlength(name, font=fn) + 44
        d.rounded_rectangle([(W - nw) / 2, y - 76, (W + nw) / 2, y - 22], 27, fill=NAMECOL[ln["who"]], outline=(30, 25, 40), width=4)
        d.text(((W - nw) / 2 + 22, y - 71), name, font=fn, fill=(30, 25, 40))
    n = 0
    for r in rows:
        x = (W - d.textlength(" ".join(r), font=f)) / 2
        for w_ in r:
            n += 1; c = (255, 255, 255) if n <= k else (255, 255, 255, 110)
            if not narr and n == k: c = (255, 225, 90)
            d.text((x, y), w_, font=f, fill=c, stroke_width=8, stroke_fill=(20, 15, 30)); x += d.textlength(w_ + " ", font=f)
        y += 80

def frame(t):
    i = 0
    for j, ln in enumerate(LINES):
        if t >= ln["start"] - 0.15: i = j
    lt = t - LINES[i]["start"]; im = beat(i, t, lt)
    if i > 0 and lt < 0.25:
        im = Image.blend(beat(i - 1, t, t - LINES[i - 1]["start"]), im, max(0, (lt + 0.15) / 0.4))
    captions(im, i, t); d = ImageDraw.Draw(im)
    if t < 3.0:
        a = int(255 * min(1, t / 0.5) * (1 if t < 2.5 else (3.0 - t) / 0.5)); f = F(FB, 84)
        for r, s in enumerate(["The Slowest", "Delivery"]):
            tw = d.textlength(s, font=f); d.text(((W - tw) / 2, 150 + r * 100), s, font=f, fill=(255, 255, 255, a), stroke_width=10, stroke_fill=(30, 25, 50))
    if t > TOTAL - 1.4:
        f = F(FB, 54); s = "Follow StoryZone for more"; tw = d.textlength(s, font=f)
        d.text(((W - tw) / 2, 150), s, font=f, fill=(255, 255, 255), stroke_width=8, stroke_fill=(30, 25, 50))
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
