"""StoryZone character animator: cartoon fruit/animal characters with lip-sync, blinking, limbs, camera moves."""
import sys, json, math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FX = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
if not os.path.exists(FX): FX = FB
def F(p, s): return ImageFont.truetype(p, s)
TL = json.load(open("timeline.json")); EP = json.load(open("ep.json"))
LINES = TL["lines"]; TOTAL = TL["total"]
OUTLINE = (40, 24, 20)

# ---------- shading helpers ----------
def shaded(mask, base, hi, lo, light=(0.3, 0.25)):
    """Fill a mask with a soft radial-lit gradient + dark outline. mask: L image."""
    w, h = mask.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    lx, ly = light[0] * w, light[1] * h
    d = np.sqrt(((xx - lx) / w) ** 2 + ((yy - ly) / h) ** 2)
    k = np.clip(d / 0.85, 0, 1)[..., None]
    base = np.array(base, np.float32); hi = np.array(hi, np.float32); lo = np.array(lo, np.float32)
    col = np.where(k < 0.35, hi + (base - hi) * (k / 0.35), base + (lo - base) * ((k - 0.35) / 0.65))
    m = np.asarray(mask).astype(np.float32) / 255
    rgba = np.dstack([col, m * 255]).astype(np.uint8)
    body = Image.fromarray(rgba, "RGBA")
    ol = mask.filter(ImageFilter.MaxFilter(13))
    out = Image.new("RGBA", (w, h), OUTLINE + (0,)); out.putalpha(ol)
    out.alpha_composite(body)
    # specular blob
    sp = Image.new("L", (w, h), 0); ImageDraw.Draw(sp).ellipse([lx - w * 0.09, ly - h * 0.05, lx + w * 0.05, ly + h * 0.04], fill=150)
    sp = sp.filter(ImageFilter.GaussianBlur(w * 0.02))
    spec = Image.new("RGBA", (w, h), (255, 255, 255, 0)); spec.putalpha(Image.fromarray((np.asarray(sp) * m).astype(np.uint8)))
    out.alpha_composite(spec)
    return out

S2 = 2  # supersample factor for characters
BW, BH = 300 * S2, 300 * S2  # body canvas

def body_apple():
    m = Image.new("L", (BW, BH), 0); d = ImageDraw.Draw(m)
    d.ellipse([20, 70, BW // 2 + 30, BH - 20], fill=255); d.ellipse([BW // 2 - 30, 70, BW - 20, BH - 20], fill=255)
    d.ellipse([BW // 2 - 60, 50, BW // 2 + 60, 130], fill=0)
    b = shaded(m, (214, 38, 48), (255, 120, 110), (120, 10, 25))
    dd = ImageDraw.Draw(b)
    dd.line([(BW // 2, 110), (BW // 2 + 10, 30)], fill=(90, 55, 30), width=18)
    dd.ellipse([BW // 2 + 10, 20, BW // 2 + 120, 70], fill=(70, 170, 60), outline=OUTLINE, width=8)
    return b

def body_banana():
    m = Image.new("L", (BW, BH), 0); d = ImageDraw.Draw(m)
    d.ellipse([60, 0, BW - 60, BH], fill=255)
    d.ellipse([150, -40, BW + 60, BH - 40], fill=0)
    m = m.filter(ImageFilter.GaussianBlur(2)).point(lambda v: 255 if v > 128 else 0)
    b = shaded(m, (250, 214, 60), (255, 244, 150), (200, 150, 20), light=(0.25, 0.4))
    dd = ImageDraw.Draw(b)
    dd.rounded_rectangle([BW // 2 - 40, 0, BW // 2 - 4, 46], 10, fill=(110, 80, 40), outline=OUTLINE, width=6)
    dd.ellipse([BW // 2 - 30, BH - 46, BW // 2 + 6, BH - 14], fill=(90, 60, 30))
    return b

def body_berry():
    m = Image.new("L", (BW, BH), 0); d = ImageDraw.Draw(m)
    d.polygon([(30, 110), (BW - 30, 110), (BW // 2, BH - 20)], fill=255)
    d.ellipse([20, 60, BW - 20, 260], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(24)).point(lambda v: 255 if v > 128 else 0)
    b = shaded(m, (226, 40, 70), (255, 130, 140), (130, 10, 40))
    dd = ImageDraw.Draw(b)
    rng = np.random.default_rng(5)
    for _ in range(26):
        x, y = rng.integers(90, BW - 90), rng.integers(140, BH - 120)
        if np.asarray(m)[y, x] > 0: dd.ellipse([x - 7, y - 10, x + 7, y + 10], fill=(255, 225, 120))
    for a in range(-2, 3):
        cx = BW // 2 + a * 55
        dd.polygon([(cx - 40, 85), (cx + 40, 85), (cx + a * 10, 20)], fill=(60, 160, 60), outline=OUTLINE)
    return b

def body_lemon():
    m = Image.new("L", (BW, BH), 0); d = ImageDraw.Draw(m)
    d.ellipse([30, 50, BW - 30, BH - 20], fill=255)
    d.polygon([(BW // 2 - 30, 60), (BW // 2 + 30, 60), (BW // 2, 20)], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(10)).point(lambda v: 255 if v > 128 else 0)
    b = shaded(m, (250, 226, 60), (255, 250, 170), (200, 170, 20))
    dd = ImageDraw.Draw(b)  # detective hat
    dd.pieslice([BW // 2 - 150, 10, BW // 2 + 150, 190], 180, 360, fill=(120, 90, 60), outline=OUTLINE, width=8)
    dd.rounded_rectangle([BW // 2 - 190, 92, BW // 2 + 190, 120], 14, fill=(95, 70, 45), outline=OUTLINE, width=8)
    dd.line([(BW // 2 - 140, 80), (BW // 2 + 140, 80)], fill=(150, 115, 80), width=10)
    return b

BODIES = {"apple": body_apple, "banana": body_banana, "berry": body_berry, "lemon": body_lemon}
# face anchor (fraction of body canvas), eye spacing, colors of limbs
STYLE = {
    "apple": dict(face=(0.5, 0.58), es=0.13, limb=(120, 20, 30), eyes=1.0),
    "banana": dict(face=(0.45, 0.48), es=0.10, limb=(150, 110, 30), eyes=0.9),
    "berry": dict(face=(0.5, 0.52), es=0.12, limb=(140, 20, 40), eyes=1.0),
    "lemon": dict(face=(0.5, 0.6), es=0.12, limb=(160, 130, 20), eyes=0.95),
}
BODY_CACHE = {k: f() for k, f in BODIES.items()}

def mouth_env(who, t):
    for ln in LINES:
        if ln["who"] == who and ln["start"] <= t < ln["start"] + ln["dur"]:
            i = int((t - ln["start"]) * FPS)
            return ln["env"][min(i, len(ln["env"]) - 1)], True
    return 0.0, False

def speaker(t):
    cur = None
    for ln in LINES:
        if t >= ln["start"] - 0.15: cur = ln
    return cur

def limb(d, a, b, col, w):
    d.line([a, b], fill=OUTLINE, width=w + 10); d.line([a, b], fill=col, width=w)

def character(who, t, look_x, emotion, phase):
    """Return RGBA image (1x) of the character and its foot anchor offset."""
    st = STYLE[who]; env, talking = mouth_env(who, t)
    bob = math.sin(t * 2.2 + phase) * 6
    sq = 1 + (0.05 * env if talking else 0.015 * math.sin(t * 2.2 + phase))
    body = BODY_CACHE[who]
    bw, bh = int(BW / sq), int(BH * sq)
    bimg = body.resize((bw, bh), Image.BILINEAR)
    CW, CH = 560 * S2 // 2 * 2, 640 * S2 // 2 * 2
    CW, CH = 560 * S2, 620 * S2
    cv = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
    bx = (CW - bw) // 2; by = int(CH - 150 * S2 - bh + bob * S2)
    cx = CW // 2
    # legs + shoes (behind body)
    hipy = by + bh - 30 * S2; foot = CH - 30 * S2
    for s in (-1, 1):
        hx = cx + s * 45 * S2; fx = hx + s * 8 * S2
        limb(d, (hx, hipy), (fx, foot - 14 * S2), st["limb"], 16 * S2)
        d.ellipse([fx - 34 * S2 + s * 12 * S2, foot - 30 * S2, fx + 34 * S2 + s * 12 * S2, foot + 4 * S2], fill=(60, 40, 40), outline=OUTLINE, width=6)
    # arms
    shy = by + int(bh * 0.55)
    for s in (-1, 1):
        sx = cx + s * int(bw * 0.42)
        if talking and s == 1:
            ang = -0.9 - env * 0.9 + math.sin(t * 6) * 0.15
        else:
            ang = 1.15 + math.sin(t * 1.8 + phase + s) * 0.12
        if emotion == "point" and s == 1: ang = -0.15
        if emotion == "shrug": ang = -0.35
        L = 95 * S2
        ex = sx + s * math.cos(ang) * L; ey = shy + math.sin(ang) * L
        limb(d, (sx, shy), (ex, ey), st["limb"], 14 * S2)
        d.ellipse([ex - 22 * S2, ey - 22 * S2, ex + 22 * S2, ey + 22 * S2], fill=(255, 255, 255), outline=OUTLINE, width=8)
        if who == "lemon" and s == 1 and not talking:  # magnifying glass
            d.line([(ex, ey), (ex - 30 * S2, ey - 60 * S2)], fill=(90, 60, 40), width=14)
            d.ellipse([ex - 80 * S2, ey - 120 * S2, ex + 10 * S2, ey - 40 * S2], outline=(90, 60, 40), width=16, fill=(200, 230, 255, 90))
    cv.alpha_composite(bimg, (bx, by)); d = ImageDraw.Draw(cv)
    # face
    fx = bx + bw * st["face"][0]; fy = by + bh * st["face"][1]
    es = bw * st["es"]; er = 30 * S2 * st["eyes"]
    blink = (t * 1.0 + phase * 0.37) % 3.4 < 0.12
    lookdx = np.clip((look_x) / 400.0, -1, 1) * 10 * S2
    for s in (-1, 1):
        ex = fx + s * es
        if blink:
            d.line([(ex - er, fy), (ex + er, fy)], fill=OUTLINE, width=10)
        else:
            d.ellipse([ex - er, fy - er * 1.15, ex + er, fy + er * 1.15], fill=(255, 255, 255), outline=OUTLINE, width=8)
            pr = er * 0.5
            px, py = ex + lookdx, fy + (6 * S2 if emotion == "sad" else 0)
            d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(25, 20, 30))
            d.ellipse([px - pr * 0.3 + pr * 0.25, py - pr * 0.6, px + pr * 0.25, py - pr * 0.1], fill=(255, 255, 255))
        # eyebrows
        tilt = {"angry": 0.35, "worried": -0.35, "smug": 0.15}.get(emotion, 0.0) * s
        by0 = fy - er * 1.6
        d.line([(ex - er, by0 - tilt * er), (ex + er, by0 + tilt * er)], fill=OUTLINE, width=12)
    # mouth
    my = fy + er * 1.9; mw = er * 1.2
    if talking and env > 0.08:
        mh = er * (0.25 + env * 1.1)
        d.ellipse([fx - mw * 0.8, my - mh * 0.4, fx + mw * 0.8, my + mh], fill=(90, 20, 30), outline=OUTLINE, width=8)
        d.ellipse([fx - mw * 0.45, my + mh * 0.35, fx + mw * 0.45, my + mh * 0.9], fill=(240, 110, 120))
    else:
        if emotion in ("worried", "sad"):
            d.arc([fx - mw * 0.7, my, fx + mw * 0.7, my + er], 200, 340, fill=OUTLINE, width=10)
        else:
            d.arc([fx - mw * 0.8, my - er * 0.6, fx + mw * 0.8, my + er * 0.6], 20, 160, fill=OUTLINE, width=10)
    # blush
    for s in (-1, 1):
        d.ellipse([fx + s * es * 1.7 - 18 * S2, fy + er * 0.9, fx + s * es * 1.7 + 18 * S2, fy + er * 1.4], fill=(255, 120, 130, 90))
    return cv.resize((int(CW / S2 * 1.18), int(CH / S2 * 1.18)), Image.LANCZOS)

# ---------- background ----------
def kitchen():
    s = 2; w, h = W * s, H * s
    yy = np.linspace(0, 1, h)[:, None, None]
    wall = np.array((246, 226, 196)) * (1 - yy) + np.array((230, 196, 160)) * yy
    img = Image.fromarray(np.broadcast_to(wall, (h, w, 3)).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(img)
    # window
    d.rounded_rectangle([1150, 260, 2000, 1100], 40, fill=(150, 205, 240), outline=(255, 255, 255), width=40)
    d.ellipse([1600, 380, 1800, 580], fill=(255, 240, 170))
    d.line([(1575, 260), (1575, 1100)], fill=(255, 255, 255), width=30); d.line([(1150, 680), (2000, 680)], fill=(255, 255, 255), width=30)
    # tiles
    for y in range(1600, 2460, 120):
        for x in range(0, w, 120):
            d.rectangle([x + 4, y + 4, x + 116, y + 116], fill=(244, 248, 250) if (x // 120 + y // 120) % 2 else (225, 238, 244))
    # shelf + cookie jar
    d.rounded_rectangle([120, 1180, 980, 1220], 10, fill=(150, 100, 60))
    d.rounded_rectangle([240, 860, 520, 1180], 50, fill=(210, 235, 245, 200), outline=(120, 160, 180), width=12)
    d.rounded_rectangle([220, 820, 540, 880], 20, fill=(200, 120, 80), outline=OUTLINE, width=10)
    tw = d.textlength("COOKIES", font=F(FB, 46)); d.text((380 - tw / 2, 1000), "COOKIES", font=F(FB, 46), fill=(120, 80, 50))
    # counter
    d.rectangle([0, 2460, w, 2620], fill=(176, 120, 72)); d.rectangle([0, 2460, w, 2480], fill=(214, 160, 105))
    d.rectangle([0, 2620, w, h], fill=(120, 78, 46))
    for x in range(0, w, 270): d.line([(x, 2640), (x, h)], fill=(100, 64, 38), width=10)
    out = img.resize((W, H), Image.LANCZOS)
    # vignette
    v = Image.new("L", (W, H), 0); ImageDraw.Draw(v).ellipse([-300, -200, W + 300, H + 200], fill=255)
    v = v.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGBA", (W, H), (30, 15, 10, 255)); dark.putalpha(Image.eval(v, lambda a: int((255 - a) * 0.55)))
    out.alpha_composite(dark)
    return out
BG = kitchen()

POS = {"apple": 150, "banana": 405, "berry": 668, "lemon": 932}
FLOOR = 1250
PHASE = {"apple": 0.0, "banana": 1.7, "berry": 3.1, "lemon": 4.4}
EMO = {0: {"lemon": "smug"}, 1: {"apple": "angry"}, 2: {"banana": "neutral"}, 3: {"lemon": "smug", "berry": "worried"},
       4: {"berry": "worried"}, 5: {"lemon": "point", "berry": "worried"}, 6: {"berry": "angry", "banana": "worried"},
       7: {"banana": "shrug"}, 8: {"lemon": "smug"}}
COLORS = {"lemon": (250, 214, 60), "apple": (235, 70, 70), "banana": (250, 200, 60), "berry": (240, 80, 110)}

def caption(img, ln, t):
    d = ImageDraw.Draw(img)
    name = EP["cast"][ln["who"]]["name"]; col = COLORS[ln["who"]]
    f = F(FB, 66); fn = F(FB, 40)
    nw = d.textlength(name, font=fn) + 50
    d.rounded_rectangle([(W - nw) / 2, 1430, (W + nw) / 2, 1490], 30, fill=col, outline=OUTLINE, width=4)
    d.text(((W - nw) / 2 + 25, 1436), name, font=fn, fill=(40, 24, 20))
    words = ln["text"].split(); k = min(len(words), int((t - ln["start"]) / max(ln["dur"], 0.1) * len(words)) + 1)
    rows = []; cur = []
    for w_ in words:
        if d.textlength(" ".join(cur + [w_]), font=f) > 940 and cur: rows.append(cur); cur = [w_]
        else: cur.append(w_)
    rows.append(cur); y = 1520; n = 0
    for r in rows:
        x = (W - d.textlength(" ".join(r), font=f)) / 2
        for w_ in r:
            n += 1
            d.text((x, y), w_, font=f, fill=(255, 230, 90) if n == k else (255, 255, 255), stroke_width=8, stroke_fill=(30, 15, 10))
            x += d.textlength(w_ + " ", font=f)
        y += 84

def frame(t):
    sp = speaker(t); idx = LINES.index(sp) if sp else 0
    img = BG.copy()
    emo = EMO.get(idx, {})
    for who in ["apple", "banana", "berry", "lemon"]:
        x = POS[who]
        tgt = POS[sp["who"]] if sp and sp["who"] != who else (W / 2)
        ch = character(who, t, tgt - x, emo.get(who, "neutral"), PHASE[who])
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([x - 95, FLOOR - 18, x + 95, FLOOR + 14], fill=(60, 30, 20, 90))
        img.alpha_composite(sh)
        img.alpha_composite(ch, (int(x - ch.width / 2), int(FLOOR + 15 - ch.height)))
    # crumbs on strawberry after accusation
    if idx >= 5:
        d = ImageDraw.Draw(img)
        for i, (dx, dy) in enumerate([(-40, -300), (15, -270), (40, -330), (-10, -245), (25, -235)]):
            d.ellipse([POS["berry"] + dx - 8, FLOOR + dy - 6, POS["berry"] + dx + 8, FLOOR + dy + 6], fill=(170, 110, 50), outline=OUTLINE)
    # camera: ease toward speaker
    if sp:
        k = min(1, (t - sp["start"] + 0.15) / 0.5); k = k * k * (3 - 2 * k)
        prev = LINES[idx - 1] if idx > 0 else None
        cx0 = POS[prev["who"]] if prev else W / 2; cx1 = POS[sp["who"]]
        cx = cx0 + (cx1 - cx0) * k
        z = 1.42 if idx not in (0, 8) else 1.0
        cw, ch = W / z, H / z; cx = min(max(cx, cw / 2), W - cw / 2); cy = FLOOR - 250
        top = min(max(cy - ch * 0.55, 0), H - ch)
        img = img.crop((int(cx - cw / 2), int(top), int(cx + cw / 2), int(top + ch))).resize((W, H), Image.BILINEAR)
    d = ImageDraw.Draw(img)
    # header
    d.rounded_rectangle([W / 2 - 150, 70, W / 2 + 150, 130], 30, fill=(40, 24, 20, 200))
    tw = d.textlength("STORYZONE", font=F(FB, 36)); d.text(((W - tw) / 2, 80), "STORYZONE", font=F(FB, 36), fill=(255, 214, 90))
    if t < 3.2:
        a = min(1, t / 0.4) if t < 2.8 else max(0, (3.2 - t) / 0.4)
        f = F(FB, 78); words = EP["title"].upper().split(); rows = []; cur = []
        for w_ in words:
            if d.textlength(" ".join(cur + [w_]), font=f) > 960 and cur: rows.append(cur); cur = [w_]
            else: cur.append(w_)
        rows.append(cur)
        for i, r in enumerate(rows):
            ttl = " ".join(r); tw = d.textlength(ttl, font=f)
            d.text(((W - tw) / 2, 180 + i * 96), ttl, font=f, fill=(255, 255, 255, int(255 * a)), stroke_width=9, stroke_fill=(30, 15, 10))
    if sp and t < sp["start"] + sp["dur"] + 0.3: caption(img, sp, t)
    if t > LINES[-1]["start"]:
        f = F(FB, 92); tw = d.textlength("FOLLOW", font=f)
        d.text(((W - tw) / 2, 1780), "FOLLOW", font=f, fill=(255, 214, 90), stroke_width=9, stroke_fill=(30, 15, 10)) if False else None
    return img.convert("RGB")

def render(a, b, out):
    n0, n1 = round(a * FPS), round(b * FPS)
    tmp = out.replace(".mp4", ".tmp.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n0, n1): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)
    else: raise SystemExit("fail")

if __name__ == "__main__":
    if sys.argv[1] == "preview":
        ts = [1.0] + [ln["start"] + ln["dur"] * 0.5 for ln in LINES[1:8]]
        ims = [frame(t).resize((360, 640)) for t in ts]
        c = Image.new("RGB", (360 * 4, 640 * 2))
        for i, x in enumerate(ims): c.paste(x, ((i % 4) * 360, (i // 4) * 640))
        c.save("sheet.jpg", quality=85)
    else:
        part, parts = int(sys.argv[2]), int(sys.argv[3])
        seg = TOTAL / parts
        render(part * seg, TOTAL if part == parts - 1 else (part + 1) * seg, f"part{part}.mp4")
