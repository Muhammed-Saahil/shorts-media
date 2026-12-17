"""StoryZone episode: Don't Drift Away (fun fact)."""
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

def otter(t, talk=0.0, mood="happy", size=1.0, flip=False, sleep=False, kelp=False, paw_out=0.0, bob=0.0):
    im, d, u = canvas(620, 360, size)
    body = (140, 95, 60); cream = (235, 210, 175)
    d.polygon([(40 * u, 200 * u), (130 * u, 170 * u), (130 * u, 230 * u)], fill=body, outline=OL)
    d.ellipse([90 * u, 130 * u, 470 * u, 270 * u], fill=body, outline=OL, width=int(6 * u))
    d.ellipse([170 * u, 150 * u, 420 * u, 250 * u], fill=(170, 125, 85))
    for k in (0, 1):
        fx = 110 * u + k * 30 * u; d.ellipse([fx - 30 * u, 100 * u, fx + 20 * u, 150 * u], fill=(110, 75, 45), outline=OL, width=int(4 * u))
    hx, hy = 500 * u, 170 * u
    d.ellipse([hx - 95 * u, hy - 85 * u, hx + 95 * u, hy + 85 * u], fill=body, outline=OL, width=int(6 * u))
    d.ellipse([hx - 70 * u, hy - 50 * u, hx + 70 * u, hy + 75 * u], fill=cream)
    for s_ in (-1, 1): d.ellipse([hx + s_ * 80 * u - 20 * u, hy - 85 * u, hx + s_ * 80 * u + 20 * u, hy - 45 * u], fill=body, outline=OL, width=int(4 * u))
    d.ellipse([hx - 18 * u, hy + 5 * u, hx + 18 * u, hy + 28 * u], fill=(50, 35, 35))
    for s_ in (-1, 1):
        for k in range(2): d.line([(hx + s_ * 25 * u, hy + 30 * u + k * 10 * u), (hx + s_ * 80 * u, hy + 22 * u + k * 16 * u)], fill=(80, 60, 50), width=int(2 * u))
    if sleep:
        for s_ in (-1, 1): d.arc([hx + s_ * 35 * u - 18 * u, hy - 35 * u, hx + s_ * 35 * u + 18 * u, hy - 5 * u], 20, 160, fill=OL, width=int(5 * u))
        d.arc([hx - 15 * u, hy + 35 * u, hx + 15 * u, hy + 55 * u], 20, 160, fill=OL, width=int(4 * u))
    else:
        eyes(d, hx, hy - 25 * u, 15 * u, t, mood, 1.2, u); mouth(d, hx, hy + 50 * u, 24 * u, talk, mood, u)
    px = 400 * u + paw_out * 160 * u; py = 150 * u - paw_out * 10 * u
    d.ellipse([px - 28 * u, py - 22 * u, px + 28 * u, py + 22 * u], fill=(110, 75, 45), outline=OL, width=int(4 * u))
    d.ellipse([350 * u, 175 * u, 400 * u, 215 * u], fill=(110, 75, 45), outline=OL, width=int(4 * u))
    if kelp:
        for k in range(3):
            x0 = 180 * u + k * 90 * u
            d.line([(x0, 110 * u), (x0 + 30 * u, 290 * u)], fill=(60, 140, 70), width=int(22 * u))
    return done(im, bob, flip)

def sea(t, top=(120, 190, 245), bot=(200, 230, 250), water=(40, 120, 190), night=False):
    im = base(top, bot); d = ImageDraw.Draw(im, "RGBA")
    if night:
        for k in range(70):
            x, y = (k * 211) % W, (k * 137) % 900; d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 230, int(150 + 100 * math.sin(t * 2 + k))))
        d.ellipse([780, 160, 920, 300], fill=(250, 245, 220))
    else:
        d.ellipse([760, 180, 920, 340], fill=(255, 225, 120))
    d.rectangle([0, 1050, W, H], fill=water)
    for k in range(14):
        yy = 1060 + k * 60; ph = t * 1.5 + k
        pts = [(x, yy + math.sin(x * 0.012 + ph) * 10) for x in range(0, W + 40, 40)]
        d.line(pts, fill=(255, 255, 255, 70), width=5)
    return im

def wave_y(x, t): return 1050 + math.sin(x * 0.012 + t * 1.5) * 10

def kelp_forest(d, t):
    for k in range(7):
        x = 60 + k * 160
        pts = [(x + math.sin(t + k + j * 0.4) * 25, 1920 - j * 90) for j in range(10)]
        d.line(pts, fill=(60, 140, 70), width=24)

def env_of(i, t):
    ln = LINES[i]
    if ln["start"] <= t < ln["start"] + ln["dur"]: return ln["env"][min(int((t - ln["start"]) * FPS), len(ln["env"]) - 1)]
    return 0.0

def beat(i, t, lt):
    D = LINES[i]["dur"] + 0.28; u = min(1, lt / D); env = env_of(i, t)
    zoom, cx, cy = 1.0, W / 2, H / 2
    b = math.sin(t * 1.5) * 4
    if i == 0:
        im = sea(t); d = ImageDraw.Draw(im); kelp_forest(d, t)
        paste(im, otter(t, size=0.75, bob=b), 320, 1010 + math.sin(t * 1.5) * 10)
        paste(im, otter(t, size=0.75, bob=-b, flip=True), 760, 1030 + math.sin(t * 1.5 + 1) * 10)
        zoom = lerp(1.0, 1.1, ease(u)); cy = 1050
    elif i == 1:
        im = sea(t, (30, 40, 90), (110, 100, 150), (25, 60, 110), night=True)
        paste(im, otter(t, talk=env, size=1.0, bob=b), 290, 1030)
        paste(im, otter(t, size=0.8, sleep=True, flip=True, bob=-b), 850, 1060)
        zoom, cy = 1.08, 1050
    elif i == 2:
        im = sea(t, (30, 40, 90), (110, 100, 150), (25, 60, 110), night=True)
        k = ease(u)
        paste(im, otter(t, size=0.65, sleep=True, bob=b), lerp(420, 120, k), 1050 + math.sin(t * 1.5) * 10)
        paste(im, otter(t, size=0.65, sleep=True, flip=True, bob=-b), lerp(660, 980, k), 1060)
        d = ImageDraw.Draw(im)
        for s_ in (-1, 1):
            x = 540 + s_ * (60 + 200 * k); d.line([(x, 900), (x + s_ * 80, 900)], fill=(255, 255, 255), width=8)
            d.polygon([(x + s_ * 100, 900), (x + s_ * 75, 880), (x + s_ * 75, 920)], fill=(255, 255, 255))
        zoom = lerp(1.0, 0.95 if False else 1.0, k)
    elif i == 3:
        im = sea(t)
        paste(im, otter(t, talk=env, mood="shock", size=1.3, bob=math.sin(t * 6) * 6), 540, 1030)
        d = ImageDraw.Draw(im)
        for k in range(3): d.text((150 + k * 300, 560 + (k % 2) * 60), "?", font=F(FB, 120), fill=(255, 255, 255), stroke_width=8, stroke_fill=OL)
    elif i == 4:
        im = sea(t, (250, 200, 150), (250, 230, 200)); d = ImageDraw.Draw(im)
        k = ease(u)
        paste(im, otter(t, size=0.6, bob=b), lerp(100, 450, k), 1040)
        paste(im, otter(t, size=0.6, flip=True, bob=-b), lerp(1000, 640, k), 1050)
        if k > 0.9:
            d.polygon([(540, 880), (500, 840), (520, 820), (540, 840), (560, 820), (580, 840)], fill=(240, 80, 120))
    elif i == 5:
        im = sea(t, (250, 170, 120), (250, 210, 170), (40, 100, 160)); d = ImageDraw.Draw(im); kelp_forest(d, t)
        paste(im, otter(t, talk=env, size=1.1, bob=b), 320, 1030)
        paste(im, otter(t, size=0.7, flip=True, bob=-b), 880, 1060)
        zoom, cy = 1.05, 1030
    elif i == 6:
        im = sea(t, (30, 40, 90), (110, 100, 150), (25, 60, 110), night=True); d = ImageDraw.Draw(im); kelp_forest(d, t)
        k = ease(min(1, lt / 2.5))
        paste(im, otter(t, size=0.8, kelp=k > 0.3, paw_out=ease(min(1, max(0, (lt - 3.0) / 1.0))), bob=b), 290, 1040)
        paste(im, otter(t, size=0.8, flip=True, kelp=k > 0.3, paw_out=ease(min(1, max(0, (lt - 3.0) / 1.0))), bob=-b), 790, 1045)
        zoom, cy = lerp(1.0, 1.12, k), 1040
    elif i == 7:
        im = sea(t, (30, 40, 90), (110, 100, 150), (25, 60, 110), night=True); d = ImageDraw.Draw(im); kelp_forest(d, t)
        paste(im, otter(t, size=1.0, sleep=True, kelp=True, paw_out=1.0, bob=b), 250, 1040)
        paste(im, otter(t, talk=env, size=1.0, flip=True, kelp=True, paw_out=1.0, bob=-b), 830, 1045)
        dd = ImageDraw.Draw(im, "RGBA")
        for k in range(3):
            p = (lt * 0.5 + k / 3) % 1.0; dd.text((280 + p * 60, 780 - p * 200), "z", font=F(FB, 60 + k * 10), fill=(255, 255, 255, int(255 * (1 - p))))
        zoom, cy = 1.1, 1040
    else:
        im = base((120, 190, 245), (40, 120, 190)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([90, 520, 990, 1050], 50, fill=(255, 250, 235), outline=OL, width=8)
        f = F(FB, 86); s_ = "TRUE FACT"; tw = d.textlength(s_, font=f); d.text(((W - tw) / 2, 560), s_, font=f, fill=(40, 120, 190))
        for r, s_ in enumerate(["Sea otters wrap up in", "kelp, and sometimes", "hold paws, so they", "don't drift apart."]):
            f = F(FB, 54); tw = d.textlength(s_, font=f); d.text(((W - tw) / 2, 690 + r * 75), s_, font=f, fill=(50, 40, 40))
        paste(im, otter(t, size=0.7, sleep=True, kelp=True, paw_out=1.0, bob=b), 330, 1250)
        paste(im, otter(t, size=0.7, sleep=True, kelp=True, paw_out=1.0, flip=True, bob=-b), 750, 1255)
    if zoom != 1.0 or cx != W / 2:
        cw, ch = W / zoom, H / zoom
        x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
        im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
    return im

m3.LINES = LINES; m3.EP = EP; m3.NAMECOL.update({"ollie": (200, 150, 100), "mo": (240, 190, 140)})

def frame(t):
    i = 0
    for j, ln in enumerate(LINES):
        if t >= ln["start"] - 0.15: i = j
    lt = t - LINES[i]["start"]; im = beat(i, t, lt)
    if i > 0 and lt < 0.25: im = Image.blend(beat(i - 1, t, t - LINES[i - 1]["start"]), im, max(0, (lt + 0.15) / 0.4))
    m3.captions(im, i, t); d = ImageDraw.Draw(im)
    if t < 3.0:
        a = int(255 * min(1, t / 0.5) * (1 if t < 2.5 else (3.0 - t) / 0.5)); f = F(FB, 84)
        for r, s in enumerate(["Don't Drift", "Away"]):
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
