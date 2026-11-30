"""StoryZone episode: The Rooster Who Overslept (funny)."""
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
ALARM_T = LINES[7]["start"] + 1.4
def grad(top, bot):
    yy = np.linspace(0, 1, H)[:, None, None]
    return np.broadcast_to(np.array(top) * (1 - yy) + np.array(bot) * yy, (H, W, 3)).astype(np.uint8)

def canvas(wu, hu, size):
    w, h = int(wu * size * S), int(hu * size * S); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); return im, ImageDraw.Draw(im), w / wu
def done(im, tilt=0, flip=False):
    out = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    if flip: out = out.transpose(Image.FLIP_LEFT_RIGHT)
    return out.rotate(tilt, resample=Image.BICUBIC, expand=True) if tilt else out

def zzz(d, x, y, t, u):
    for k in range(3):
        p = (t * 0.6 + k / 3) % 1.0
        f = F(FB, int((30 + k * 10) * u)); d.text((x + p * 60 * u, y - p * 120 * u), "z", font=f, fill=(255, 255, 255, int(255 * (1 - p))))

def rooster(t, talk=0.0, mood="happy", size=1.0, sleeping=False, tilt=0):
    im, d, u = canvas(420, 520, size)
    for k, c in enumerate([(40, 110, 60), (200, 70, 40), (230, 160, 40)]):
        d.pieslice([10 * u + k * 15 * u, 120 * u, 220 * u, 360 * u], 150 + k * 20, 260 + k * 10, fill=c, outline=OL, width=int(5 * u))
    for s in (-1, 1): d.line([(210 * u + s * 30 * u, 400 * u), (210 * u + s * 40 * u, 500 * u)], fill=(240, 170, 40), width=int(12 * u))
    d.ellipse([90 * u, 210 * u, 340 * u, 420 * u], fill=(250, 250, 245), outline=OL, width=int(7 * u))
    hx, hy = 290 * u, 170 * u + (math.sin(t * 2) * 4 * u if not sleeping else 30 * u)
    d.ellipse([hx - 75 * u, hy - 75 * u, hx + 75 * u, hy + 75 * u], fill=(250, 250, 245), outline=OL, width=int(7 * u))
    for k in range(3): d.ellipse([hx - 60 * u + k * 38 * u, hy - 115 * u, hx - 10 * u + k * 38 * u, hy - 60 * u], fill=(230, 40, 50), outline=OL, width=int(5 * u))
    op = 0.3 + talk * 1.2
    d.polygon([(hx + 55 * u, hy - 5 * u), (hx + 120 * u, hy + 5 * u), (hx + 55 * u, hy + 15 * u)], fill=(250, 180, 40), outline=OL)
    d.polygon([(hx + 55 * u, hy + 18 * u), (hx + 110 * u, hy + 22 * u + op * 25 * u), (hx + 55 * u, hy + 30 * u + op * 20 * u)], fill=(240, 150, 30), outline=OL)
    d.ellipse([hx + 30 * u, hy + 35 * u, hx + 65 * u, hy + 85 * u], fill=(230, 40, 50), outline=OL, width=int(4 * u))
    if sleeping:
        d.arc([hx - 5 * u, hy - 25 * u, hx + 45 * u, hy + 5 * u], 200, 340, fill=OL, width=int(7 * u)); zzz(d, hx - 60 * u, hy - 90 * u, t, u)
    else:
        r = 20 * u * (1.4 if mood == "shock" else 1)
        d.ellipse([hx + 20 * u - r, hy - 20 * u - r, hx + 20 * u + r, hy - 20 * u + r], fill=(255, 255, 255), outline=OL, width=int(5 * u))
        d.ellipse([hx + 26 * u - r * 0.45, hy - 20 * u - r * 0.45, hx + 26 * u + r * 0.45, hy - 20 * u + r * 0.45], fill=(20, 20, 25))
    return done(im, tilt)

def cow(t, talk=0.0, size=1.0, sleepy=False):
    im, d, u = canvas(560, 460, size)
    for x in (110, 170, 380, 440): d.rectangle([x * u, 330 * u, (x + 40) * u, 450 * u], fill=(250, 250, 250), outline=OL, width=int(5 * u))
    d.rounded_rectangle([60 * u, 170 * u, 470 * u, 360 * u], 80 * u, fill=(250, 250, 250), outline=OL, width=int(7 * u))
    for cx, cy, r in ((160, 230, 45), (330, 290, 55), (400, 210, 30)): d.ellipse([(cx - r) * u, (cy - r) * u, (cx + r) * u, (cy + r) * u], fill=(40, 40, 45))
    hx, hy = 470 * u, 170 * u + math.sin(t * 1.5) * 4 * u
    for s in (-1, 1): d.polygon([(hx + s * 50 * u, hy - 70 * u), (hx + s * 90 * u, hy - 120 * u), (hx + s * 70 * u, hy - 60 * u)], fill=(240, 230, 200), outline=OL)
    d.ellipse([hx - 85 * u, hy - 90 * u, hx + 85 * u, hy + 90 * u], fill=(250, 250, 250), outline=OL, width=int(7 * u))
    d.ellipse([hx - 70 * u, hy + 20 * u, hx + 70 * u, hy + 100 * u], fill=(250, 180, 190), outline=OL, width=int(6 * u))
    for s in (-1, 1): d.ellipse([hx + s * 30 * u - 9 * u, hy + 50 * u, hx + s * 30 * u + 9 * u, hy + 66 * u], fill=(150, 80, 90))
    eyes(d, hx, hy - 25 * u, 18 * u, t, "smug" if sleepy else "happy", 2.0, u)
    if talk > 0.08: d.ellipse([hx - 25 * u, hy + 80 * u, hx + 25 * u, hy + (90 + talk * 30) * u], fill=(110, 35, 45), outline=OL)
    return done(im)

def pig(t, talk=0.0, size=1.0):
    im, d, u = canvas(480, 420, size)
    for x in (110, 170, 300, 360): d.rectangle([x * u, 300 * u, (x + 40) * u, 400 * u], fill=(245, 170, 180), outline=OL, width=int(5 * u))
    d.ellipse([60 * u, 150 * u, 420 * u, 340 * u], fill=(250, 180, 190), outline=OL, width=int(7 * u))
    d.arc([20 * u, 170 * u, 80 * u, 230 * u], 0, 300, fill=OL, width=int(6 * u))
    hx, hy = 380 * u, 170 * u + math.sin(t * 4) * 6 * u
    for s in (-1, 1): d.polygon([(hx + s * 40 * u, hy - 60 * u), (hx + s * 80 * u, hy - 100 * u), (hx + s * 70 * u, hy - 30 * u)], fill=(240, 150, 165), outline=OL)
    d.ellipse([hx - 90 * u, hy - 80 * u, hx + 90 * u, hy + 90 * u], fill=(250, 180, 190), outline=OL, width=int(7 * u))
    d.ellipse([hx - 40 * u, hy + 10 * u, hx + 40 * u, hy + 60 * u], fill=(240, 140, 160), outline=OL, width=int(5 * u))
    for s in (-1, 1): d.ellipse([hx + s * 15 * u - 7 * u, hy + 28 * u, hx + s * 15 * u + 7 * u, hy + 44 * u], fill=(120, 60, 70))
    eyes(d, hx, hy - 30 * u, 16 * u, t, "happy", 1.1, u)
    if talk > 0.08: d.ellipse([hx - 22 * u, hy + 62 * u, hx + 22 * u, hy + (70 + talk * 26) * u], fill=(110, 35, 45), outline=OL)
    for k in range(4): d.ellipse([90 * u + k * 70 * u, 300 * u, 120 * u + k * 70 * u, 320 * u], fill=(120, 85, 55))
    return done(im)

def mouse(t, talk=0.0, size=1.0, mood="happy"):
    im, d, u = canvas(320, 320, size)
    d.line([(60 * u, 260 * u), (20 * u, 200 * u + math.sin(t * 4) * 15 * u), (40 * u, 140 * u)], fill=(200, 150, 160), width=int(8 * u))
    d.ellipse([60 * u, 170 * u, 240 * u, 300 * u], fill=(170, 170, 180), outline=OL, width=int(6 * u))
    hx, hy = 200 * u, 150 * u
    for s in (-1, 1): d.ellipse([hx + s * 55 * u - 45 * u, hy - 110 * u, hx + s * 55 * u + 45 * u, hy - 20 * u], fill=(170, 170, 180), outline=OL, width=int(6 * u))
    for s in (-1, 1): d.ellipse([hx + s * 55 * u - 28 * u, hy - 92 * u, hx + s * 55 * u + 28 * u, hy - 38 * u], fill=(250, 190, 200))
    d.ellipse([hx - 70 * u, hy - 60 * u, hx + 70 * u, hy + 70 * u], fill=(180, 180, 190), outline=OL, width=int(6 * u))
    eyes(d, hx, hy - 5 * u, 15 * u, t, mood, 0.9, u)
    d.ellipse([hx - 10 * u, hy + 25 * u, hx + 10 * u, hy + 40 * u], fill=(240, 120, 140))
    mouth(d, hx, hy + 52 * u, 18 * u, talk, mood, u)
    return done(im)

def car(t, alarm=False):
    im, d, u = canvas(700, 360, 1.0)
    bounce = math.sin(t * 40) * 6 * u if alarm else 0
    d.rounded_rectangle([20 * u, 140 * u + bounce, 680 * u, 280 * u + bounce], 40 * u, fill=(220, 60, 60), outline=OL, width=int(8 * u))
    d.polygon([(160 * u, 140 * u + bounce), (240 * u, 50 * u + bounce), (480 * u, 50 * u + bounce), (560 * u, 140 * u + bounce)], fill=(200, 50, 50), outline=OL)
    d.polygon([(190 * u, 135 * u + bounce), (250 * u, 70 * u + bounce), (350 * u, 70 * u + bounce), (350 * u, 135 * u + bounce)], fill=(180, 220, 245))
    d.polygon([(370 * u, 135 * u + bounce), (370 * u, 70 * u + bounce), (470 * u, 70 * u + bounce), (530 * u, 135 * u + bounce)], fill=(180, 220, 245))
    on = alarm and int(t * 6) % 2 == 0
    for x in (40, 640): d.ellipse([(x - 22) * u, 170 * u + bounce, (x + 22) * u, 210 * u + bounce], fill=(255, 230, 80) if on else (240, 230, 200), outline=OL)
    for x in (170, 530): d.ellipse([(x - 60) * u, 230 * u, (x + 60) * u, 350 * u], fill=(40, 40, 45)); d.ellipse([(x - 25) * u, 265 * u, (x + 25) * u, 315 * u], fill=(170, 170, 180))
    return done(im)

def farm(sky_top, sky_bot, sun=None):
    im = Image.fromarray(grad(sky_top, sky_bot)).convert("RGBA"); d = ImageDraw.Draw(im)
    if sun: d.ellipse(sun, fill=(255, 220, 120))
    d.polygon([(0, 1150), (300, 1000), (650, 1120), (1080, 980), (1080, 1300), (0, 1300)], fill=(120, 185, 90))
    d.rectangle([620, 760, 1000, 1150], fill=(190, 60, 50), outline=OL, width=8); d.polygon([(600, 770), (810, 600), (1020, 770)], fill=(150, 40, 40), outline=OL)
    d.rectangle([740, 950, 880, 1150], fill=(240, 230, 210), outline=OL, width=6); d.line([(740, 950), (880, 1150)], fill=OL, width=6); d.line([(880, 950), (740, 1150)], fill=OL, width=6)
    d.rectangle([0, 1250, W, H], fill=(140, 200, 100))
    for x in range(0, W, 120): d.rectangle([x + 10, 1150, x + 30, 1290], fill=(220, 190, 140), outline=OL, width=3)
    d.rectangle([0, 1180, W, 1200], fill=(220, 190, 140)); d.rectangle([0, 1240, W, 1260], fill=(220, 190, 140))
    return im

def sleepers(im, t, x0=60, y=1380, n=3):
    d = ImageDraw.Draw(im, "RGBA")
    for k in range(n):
        x = x0 + k * 140
        for j in range(5): d.ellipse([x + (j % 3) * 30, y + (j // 3) * 25 - 30, x + (j % 3) * 30 + 70, y + (j // 3) * 25 + 30], fill=(250, 250, 250), outline=(200, 200, 205))
        d.ellipse([x + 90, y - 10, x + 140, y + 40], fill=(50, 50, 60)); d.arc([x + 100, y + 5, x + 130, y + 25], 200, 340, fill=(250, 250, 250), width=4)
        zzz(d, x + 110, y - 40, t + k, 1.0)

def env_of(i, t):
    ln = LINES[i]
    if ln["start"] <= t < ln["start"] + ln["dur"]: return ln["env"][min(int((t - ln["start"]) * FPS), len(ln["env"]) - 1)]
    return 0.0

def beat(i, t, lt):
    D = LINES[i]["dur"] + 0.28; u = min(1, lt / D); env = env_of(i, t)
    zoom, cx, cy = 1.0, W / 2, H / 2
    if i in (0, 1):
        k = ease(u) if i == 0 else 1
        im = farm((lerp(60, 130, k), lerp(70, 200, k), lerp(130, 250, k)), (255, 200, 150), sun=(400, lerp(1100, 700, k), 600, lerp(1300, 900, k)))
        paste(im, rooster(t, talk=env, size=0.85 if i == 0 else 1.1), 300 if i == 0 else 420, 1050 if i == 0 else 1000)
        if i == 1:
            dd = ImageDraw.Draw(im, "RGBA")
            for r in range(3):
                rr = 120 + ((t * 300 + r * 120) % 360)
                dd.arc([560 - rr, 900 - rr, 560 + rr, 900 + rr], 300, 60, fill=(255, 255, 255, 150), width=8)
            zoom, cx, cy = 1.1, 480, 980
        else: zoom = lerp(1.0, 1.05, u)
    elif i == 2:
        im = Image.fromarray(grad((140, 190, 240), (250, 225, 190))).convert("RGBA"); d = ImageDraw.Draw(im)
        d.rectangle([140, 700, 940, 1300], fill=(170, 110, 70), outline=OL, width=8); d.polygon([(100, 710), (540, 420), (980, 710)], fill=(130, 80, 50), outline=OL)
        d.ellipse([360, 900, 720, 1250], fill=(60, 40, 30))
        d.rectangle([0, 1300, W, H], fill=(140, 200, 100))
        paste(im, rooster(t, sleeping=True, size=0.8), 540, 1080)
        d.rounded_rectangle([700, 200, 1000, 400], 22, fill=(255, 255, 255), outline=OL, width=6); d.rectangle([700, 200, 1000, 270], fill=(230, 60, 70))
        tw = d.textlength("MONDAY", font=F(FB, 52)); d.text((850 - tw / 2, 300), "MONDAY", font=F(FB, 52), fill=(40, 30, 40))
        zoom = lerp(1.0, 1.15, u); cy = 1000
    elif i == 3:
        im = farm((130, 200, 250), (230, 240, 255), sun=(800, 200, 960, 360)); sleepers(im, t, 60, 1400, 2)
        paste(im, cow(t, talk=env, size=1.1), 640, 1150); zoom, cx, cy = 1.1, 560, 1150
    elif i == 4:
        im = farm((130, 200, 250), (230, 240, 255), sun=(800, 200, 960, 360)); d = ImageDraw.Draw(im)
        d.ellipse([150, 1250, 950, 1550], fill=(130, 90, 60)); sleepers(im, t, 620, 1600, 3)
        paste(im, cow(t, size=0.55, sleepy=True), 180, 1110)
        paste(im, pig(t, talk=env, size=1.2), 540, 1250 + math.sin(t * 8) * 10)
        zoom, cy = 1.05, 1200
    elif i == 5:
        im = farm((130, 200, 250), (230, 240, 255), sun=(800, 200, 960, 360)); sleepers(im, t, 40, 1420, 3)
        paste(im, cow(t, size=0.5, sleepy=True), 880, 1110); paste(im, pig(t, size=0.5), 700, 1350)
        paste(im, mouse(t, size=0.5), lerp(-60, 540, ease(u)), 1520)
        zoom = lerp(1.0, 1.25, ease(u)); cx, cy = lerp(540, 540, u), lerp(960, 1350, u)
    elif i == 6:
        im = farm((130, 200, 250), (230, 240, 255)); paste(im, mouse(t, talk=env, size=1.4, mood="smug" if env < 0.08 else "happy"), 540, 1100)
        zoom, cy = 1.1, 1050
    elif i == 7:
        alarm = t > ALARM_T
        im = farm((130, 200, 250), (230, 240, 255)); d = ImageDraw.Draw(im)
        d.rectangle([0, 1300, W, H], fill=(170, 160, 150))
        paste(im, car(t, alarm), 540, 1350)
        mx = lerp(300, 470, ease(min(1, lt / 1.2))); my = 1250 - math.sin(min(1, lt / 1.2) * math.pi) * 200
        paste(im, mouse(t, size=0.4, mood="smug"), mx, my)
        if alarm:
            fl = int(t * 6) % 2
            im.alpha_composite(Image.new("RGBA", (W, H), (255, 60, 40, 70) if fl else (255, 220, 60, 50)))
            d = ImageDraw.Draw(im); f = F(FB, 110); s = "WEE-OO!"
            tw = d.textlength(s, font=f); d.text(((W - tw) / 2 + math.sin(t * 50) * 10, 560), s, font=f, fill=(255, 255, 255), stroke_width=10, stroke_fill=(200, 30, 30))
            zoom, cx, cy = 1.0, 540 + math.sin(t * 60) * 8, 960
        else: zoom, cy = lerp(1.0, 1.08, u), 1150
    else:
        im = Image.fromarray(grad((140, 190, 240), (250, 225, 190))).convert("RGBA"); d = ImageDraw.Draw(im)
        d.rectangle([140, 700, 940, 1300], fill=(170, 110, 70), outline=OL, width=8); d.polygon([(100, 710), (540, 420), (980, 710)], fill=(130, 80, 50), outline=OL)
        d.rectangle([0, 1300, W, H], fill=(140, 200, 100))
        jump = abs(math.sin(min(lt, 1.2) * 4)) * 200 * max(0, 1 - lt / 1.5)
        paste(im, rooster(t, talk=env, mood="shock", size=1.15, tilt=math.sin(t * 20) * 6 * max(0, 1 - lt)), 540, 1000 - jump)
        dd = ImageDraw.Draw(im, "RGBA")
        for k in range(12):
            a = k / 12 * 6.28; r = 200 + lt * 300
            fx, fy = 540 + math.cos(a) * r, 950 + math.sin(a) * r * 0.6 + lt * 200
            dd.ellipse([fx - 18, fy - 8, fx + 18, fy + 8], fill=(255, 255, 255, max(0, int(255 * (1 - lt / 2)))))
        im.alpha_composite(Image.new("RGBA", (W, H), (255, 80, 60, int(40 * (int(t * 6) % 2)))))
        zoom, cy = 1.08, 980
    if zoom != 1.0 or cx != W / 2:
        cw, ch = W / zoom, H / zoom
        x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    return im

m3.LINES = LINES; m3.EP = EP; m3.NAMECOL.update({"rooster": (250, 250, 245), "cow": (230, 230, 235), "pig": (250, 180, 190), "mouse": (190, 190, 200)})

def frame(t):
    i = 0
    for j, ln in enumerate(LINES):
        if t >= ln["start"] - 0.15: i = j
    lt = t - LINES[i]["start"]; im = beat(i, t, lt)
    if i > 0 and lt < 0.25 and i != 1: im = Image.blend(beat(i - 1, t, t - LINES[i - 1]["start"]), im, max(0, (lt + 0.15) / 0.4))
    m3.captions(im, i, t); d = ImageDraw.Draw(im)
    if t < 3.0:
        a = int(255 * min(1, t / 0.5) * (1 if t < 2.5 else (3.0 - t) / 0.5)); f = F(FB, 84)
        for r, s in enumerate(["The Rooster Who", "Overslept"]):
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
        ts = [ln["start"] + ln["dur"] * 0.6 for ln in LINES]; ts[7] = ALARM_T + 0.3
        ims = [frame(t).resize((216, 384)) for t in ts]
        c = Image.new("RGB", (216 * 5, 384 * 2))
        for k, x in enumerate(ims): c.paste(x, ((k % 5) * 216, (k // 5) * 384))
        c.save("sheet.jpg", quality=85)
    elif sys.argv[1] == "alarm":
        import soundfile as sf
        SR = 24000; T = TOTAL + 1; out = np.zeros(int(SR * T), np.float32); i0 = int(ALARM_T * SR); n = int(SR * (TOTAL - ALARM_T))
        tt = np.arange(n) / SR; fr = np.where((tt * 3).astype(int) % 2 == 0, 880.0, 660.0)
        ph = np.cumsum(fr) / SR * 2 * np.pi; sig = np.sign(np.sin(ph)) * 0.08 * np.minimum(1, tt * 8)
        out[i0:i0 + n] = sig; sf.write("alarm.wav", out, SR); print("ok")
    else:
        part, parts = int(sys.argv[2]), int(sys.argv[3]); seg = TOTAL / parts
        render(part * seg, TOTAL if part == parts - 1 else (part + 1) * seg, f"part{part}.mp4")
