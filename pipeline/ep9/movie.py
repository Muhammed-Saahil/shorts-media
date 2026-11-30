"""StoryZone episode: The Treasure Map (adventure/twist)."""
import sys, json, math, os, subprocess, importlib.util
import numpy as np
from PIL import Image, ImageDraw
spec = importlib.util.spec_from_file_location("m3", "/home/claude/ep3/movie.py"); m3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m3)

W, H, FPS = 1080, 1920, 30
F, FB, FI = m3.F, m3.FB, m3.FI
TL = json.load(open("timeline.json")); EP = json.load(open("ep.json"))
LINES = TL["lines"]; TOTAL = TL["total"] + 0.8
OL = (40, 35, 45)
lerp, ease, paste = m3.lerp, m3.ease, m3.paste
turtle, bunny = m3.turtle, m3.bunny

def grad(top, bot):
    yy = np.linspace(0, 1, H)[:, None, None]
    return np.broadcast_to(np.array(top) * (1 - yy) + np.array(bot) * yy, (H, W, 3)).astype(np.uint8)
def base(top, bot): return Image.fromarray(grad(top, bot)).convert("RGBA")

def env_of(i, t):
    ln = LINES[i]
    if ln["start"] <= t < ln["start"] + ln["dur"]: return ln["env"][min(int((t - ln["start"]) * FPS), len(ln["env"]) - 1)]
    return 0.0

def mapsheet(w, h, path_k=1.0, xmark=True):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 20, fill=(235, 215, 165), outline=(120, 85, 45), width=6)
    d.line([(w * 0.1, h * 0.3), (w * 0.9, h * 0.45)], fill=(90, 150, 220), width=14)
    for k in range(3): d.polygon([(w * (0.55 + k * 0.1), h * 0.85), (w * (0.6 + k * 0.1), h * 0.6), (w * (0.65 + k * 0.1), h * 0.85)], fill=(140, 120, 90), outline=(90, 70, 50))
    d.ellipse([w * 0.12, h * 0.6, w * 0.32, h * 0.8], fill=(60, 50, 50))
    pts = [(w * 0.15, h * 0.15), (w * 0.4, h * 0.38), (w * 0.22, h * 0.7), (w * 0.6, h * 0.62), (w * 0.8, h * 0.2)]
    n = max(2, int(len(pts) * path_k)); seg = pts[:n]
    for a, b in zip(seg, seg[1:]):
        for s in range(10):
            if s % 2 == 0: d.line([lerp(a[0], b[0], s / 10), lerp(a[1], b[1], s / 10), lerp(a[0], b[0], (s + 1) / 10), lerp(a[1], b[1], (s + 1) / 10)], fill=(150, 50, 40), width=6)
    if xmark:
        x, y = pts[-1]; r = w * 0.06
        d.line([(x - r, y - r), (x + r, y + r)], fill=(220, 40, 40), width=14); d.line([(x - r, y + r), (x + r, y - r)], fill=(220, 40, 40), width=14)
    return im

def house(d, cx, by, s=1.0):
    d.rectangle([cx - 180 * s, by - 260 * s, cx + 180 * s, by], fill=(240, 220, 190), outline=OL, width=max(2, int(8 * s)))
    d.polygon([(cx - 220 * s, by - 250 * s), (cx, by - 430 * s), (cx + 220 * s, by - 250 * s)], fill=(200, 80, 60), outline=OL)
    d.rectangle([cx - 50 * s, by - 150 * s, cx + 50 * s, by], fill=(130, 85, 50), outline=OL, width=max(2, int(6 * s)))
    for sx in (-1, 1): d.rectangle([cx + sx * 120 * s - 40 * s, by - 210 * s, cx + sx * 120 * s + 40 * s, by - 140 * s], fill=(180, 220, 245), outline=OL, width=max(2, int(5 * s)))

def beat(i, t, lt):
    D = LINES[i]["dur"] + 0.28; u = min(1, lt / D); env = env_of(i, t)
    zoom, cx, cy = 1.0, W / 2, H / 2
    if i == 0:
        im = base((90, 70, 60), (150, 110, 80)); d = ImageDraw.Draw(im, "RGBA")
        for k in range(6): d.line([(k * 220 - 100, 0), (k * 220 + 200, 600)], fill=(70, 50, 40), width=30)
        d.polygon([(380, 0), (700, 0), (900, 1300), (180, 1300)], fill=(255, 230, 150, 40))
        d.rectangle([0, 1300, W, H], fill=(110, 80, 60))
        for k in range(14): d.ellipse([120 + (k * 97) % 800, 1000 + (k * 53) % 250, 140 + (k * 97) % 800, 1020 + (k * 53) % 250], fill=(255, 255, 220, 120))
        d.rectangle([640, 1080, 980, 1320], fill=(150, 100, 60), outline=OL, width=6)
        paste(im, bunny(t, mood="happy", size=0.85, hat=False), 330, 1080)
        mp = mapsheet(560, 400).rotate(math.sin(t * 2) * 4, expand=True, resample=Image.BICUBIC)
        k = ease(lt / 1.5); paste(im, mp.resize((int(mp.width * (0.5 + 0.6 * k)), int(mp.height * (0.5 + 0.6 * k)))), lerp(700, 560, k), lerp(1100, 700, k))
        zoom = lerp(1.0, 1.08, u)
    elif i == 1:
        im = base((140, 200, 245), (230, 245, 220)); d = ImageDraw.Draw(im)
        d.rectangle([0, 1250, W, H], fill=(120, 190, 90)); house(d, 820, 1260, 0.8)
        paste(im, turtle(t, talk=0, box=False, size=0.6, mood="shock" if lt > 1.5 else "happy"), 760, 1350)
        paste(im, bunny(t, talk=env, mood="happy", size=1.15, hat=False), 360, 1060 - abs(math.sin(t * 6)) * 30)
        zoom, cy = 1.04, 1100
    elif i in (2, 3):
        im = base((120, 190, 245), (210, 235, 250)); d = ImageDraw.Draw(im)
        d.polygon([(0, 900), (0, 1920), (330, 1920), (300, 900)], fill=(110, 160, 80)); d.polygon([(1080, 900), (1080, 1920), (760, 1920), (790, 900)], fill=(110, 160, 80))
        d.rectangle([300, 900, 790, H], fill=(70, 140, 220))
        for k in range(12):
            yy = (k * 170 + t * 500) % 1100 + 900; xx = 320 + (k * 131) % 440
            d.arc([xx, yy, xx + 90, yy + 40], 200, 340, fill=(230, 245, 255), width=8)
        wob = math.sin(t * 7) * (4 if i == 2 else 9)
        log = Image.new("RGBA", (1000, 80), (0, 0, 0, 0)); ImageDraw.Draw(log).rounded_rectangle([0, 0, 999, 79], 40, fill=(140, 95, 55), outline=OL, width=6)
        log = log.rotate(wob, expand=True, resample=Image.BICUBIC); paste(im, log, 540, 1150)
        if i == 2:
            k = ease(u)
            paste(im, bunny(t, size=0.55, hat=False), lerp(80, 640, k), 950 + math.sin(t * 8) * 8)
            paste(im, turtle(t, walking=True, box=False, size=0.42), lerp(-80, 420, k), 1070)
        else:
            paste(im, turtle(t, talk=env, box=False, size=1.0, mood="shock" if lt > 2.2 else "happy"), 540 + wob * 4, 1000)
            zoom, cy = 1.15 if lt < 2.2 else 1.0, 1050
    elif i == 4:
        im = base((20, 18, 30), (45, 35, 50)); d = ImageDraw.Draw(im, "RGBA")
        for k in range(9): d.polygon([(k * 140 - 40, 0), (k * 140 + 30, 200 + (k % 3) * 80), (k * 140 + 100, 0)], fill=(60, 50, 65))
        d.rectangle([0, 1350, W, H], fill=(55, 45, 55))
        k = ease(u); lx = lerp(150, 850, k)
        lamp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lamp).ellipse([lx - 380, 700, lx + 380, 1500], fill=(255, 220, 130, 60)); im.alpha_composite(lamp)
        for k2 in range(4):
            if int(t * 1.3 + k2) % 4 != 0:
                ex, ey = 150 + k2 * 260, 400 + (k2 % 2) * 180
                d.ellipse([ex, ey, ex + 26, ey + 30], fill=(255, 240, 90)); d.ellipse([ex + 44, ey, ex + 70, ey + 30], fill=(255, 240, 90))
        paste(im, turtle(t, walking=True, box=False, size=0.45, mood="shock"), lx - 160, 1290)
        paste(im, bunny(t, size=0.55, hat=False, mood="shock"), lx + 40, 1150)
        f = F(FB, 90)
        for r in range(3):
            a = max(0, 1 - ((lt - r * 0.5) % 2.0)); d.text((300 + r * 140, 240 + r * 50), "echo...", font=F(FB, 60 - r * 12), fill=(255, 255, 255, int(200 * a)))
    elif i == 5:
        im = base((140, 200, 250), (250, 225, 190)); d = ImageDraw.Draw(im)
        d.polygon([(-100, 1920), (540, 700), (1180, 1920)], fill=(110, 175, 85), outline=OL)
        k = ease(u)
        paste(im, mapsheet(300, 220), 840, 300)
        paste(im, turtle(t, walking=True, box=False, size=0.4), lerp(130, 420, k), lerp(1650, 980, k))
        paste(im, bunny(t, size=0.45, hat=False), lerp(250, 610, k), lerp(1500, 860, k))
        d = ImageDraw.Draw(im); x, y = 540, 640; r = 40
        d.line([(x - r, y - r), (x + r, y + r)], fill=(220, 40, 40), width=16); d.line([(x - r, y + r), (x + r, y - r)], fill=(220, 40, 40), width=16)
        zoom = lerp(1.0, 1.2, k); cy = lerp(1200, 900, k)
    elif i == 6:
        im = base((140, 200, 250), (250, 225, 190)); d = ImageDraw.Draw(im)
        d.rectangle([0, 1100, W, H], fill=(120, 190, 90))
        k = ease(min(1, lt / 1.2))
        hs = lerp(0.35, 1.0, k); house(d, 600, lerp(1000, 1150, k), hs)
        paste(im, bunny(t, talk=env, mood="shock", size=0.7, hat=False), 230, 1130)
        paste(im, turtle(t, box=False, size=0.5, mood="shock"), 880, 1270)
        zoom = 1.0
    elif i == 7:
        im = base((140, 200, 250), (250, 225, 190)); d = ImageDraw.Draw(im)
        d.rectangle([0, 1250, W, H], fill=(170, 140, 110))
        d.rectangle([200, 300, 880, 1250], fill=(130, 85, 50), outline=OL, width=10); d.ellipse([780, 760, 820, 800], fill=(240, 200, 60))
        mat_y = lerp(1330, 1460, ease(min(1, lt / 1.0)))
        d.rounded_rectangle([180, mat_y, 900, mat_y + 160], 20, fill=(180, 60, 60), outline=OL, width=6)
        k = ease(min(1, max(0, (lt - 0.8) / 1.0)))
        note = Image.new("RGBA", (700, 460), (0, 0, 0, 0)); nd = ImageDraw.Draw(note)
        nd.rounded_rectangle([0, 0, 699, 459], 20, fill=(255, 250, 235), outline=OL, width=6)
        for r, s in enumerate(["Dear Bunny,", "The treasure is the trip.", "Carrot cake is in", "the oven.", "Love, Grandma"]):
            nd.text((40, 30 + r * 80), s, font=F(FI, 46), fill=(60, 50, 50))
        if k > 0: paste(im, note.resize((int(700 * (0.3 + 0.7 * k)), int(460 * (0.3 + 0.7 * k)))), 540, lerp(1400, 800, k))
        zoom = 1.0
    else:
        im = base((250, 210, 160), (240, 170, 120)); d = ImageDraw.Draw(im)
        d.rectangle([0, 1250, W, H], fill=(160, 110, 80))
        d.ellipse([300, 1080, 780, 1200], fill=(250, 250, 250), outline=OL, width=6)
        d.rectangle([380, 950, 700, 1130], fill=(220, 150, 80), outline=OL, width=6); d.rectangle([380, 950, 700, 990], fill=(255, 245, 230))
        d.polygon([(520, 950), (540, 900), (560, 950)], fill=(240, 130, 40))
        paste(im, bunny(t, mood="happy", size=0.8, hat=False), 200, 1060)
        paste(im, turtle(t, talk=env, box=False, size=0.75, mood="happy"), 860, 1220)
        dd = ImageDraw.Draw(im, "RGBA")
        for k in range(14):
            a = k / 14 * 6.28; r = 300 + lt * 200
            dd.rectangle([540 + math.cos(a) * r, 700 + math.sin(a) * r * 0.5 + lt * 150, 556 + math.cos(a) * r, 716 + math.sin(a) * r * 0.5 + lt * 150], fill=[(240, 80, 80, 220), (80, 180, 240, 220), (250, 210, 60, 220)][k % 3])
    if zoom != 1.0 or cx != W / 2:
        cw, ch = W / zoom, H / zoom
        x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    return im

m3.LINES = LINES; m3.EP = EP

def frame(t):
    i = 0
    for j, ln in enumerate(LINES):
        if t >= ln["start"] - 0.15: i = j
    lt = t - LINES[i]["start"]; im = beat(i, t, lt)
    if i > 0 and lt < 0.25 and i != 3: im = Image.blend(beat(i - 1, t, t - LINES[i - 1]["start"]), im, max(0, (lt + 0.15) / 0.4))
    m3.captions(im, i, t); d = ImageDraw.Draw(im)
    if t < 3.0:
        a = int(255 * min(1, t / 0.5) * (1 if t < 2.5 else (3.0 - t) / 0.5)); f = F(FB, 96)
        s = "The Treasure Map"; tw = d.textlength(s, font=f); d.text(((W - tw) / 2, 160), s, font=f, fill=(255, 255, 255, a), stroke_width=10, stroke_fill=(30, 25, 50))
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
