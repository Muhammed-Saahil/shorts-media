"""Upscale 12fps 3D frames to 1080x1920@24 and overlay reference-style captions."""
import json, os, subprocess, math, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 24
EP = json.load(open("ep.json")); TL = json.load(open("timeline.json")); LINES = TL["lines"]
SRC = sorted(f for f in os.listdir("frames2") if f.endswith(".jpg"))
NS = len(SRC); TOTAL = TL["total"] + 0.9
BOLD = "/usr/share/fonts/opentype/inter/Inter-Black.otf" if os.path.exists("/usr/share/fonts/opentype/inter/Inter-Black.otf") else "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
FW = ImageFont.truetype(BOLD, 104); FT = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf", 54)
TAGCOL = {"max": (60, 190, 90), "me": (230, 60, 70), "teacher": (150, 90, 220), "robot": (40, 160, 230)}
TAGNAME = {k: v["name"].upper() for k, v in EP["cast"].items()}
REACT = {2: ("STOLEN?!", (255, 80, 80)), 7: ("PLOT TWIST", (90, 220, 255)), 9: ("EXPOSED", (255, 220, 60))}

def words_at(t):
    for i, ln in enumerate(LINES):
        s, d = ln["start"], ln["dur"]
        if s <= t < s + d + 0.15:
            ws = EP["lines"][i][1].split(); wt = [len(w) + 2 for w in ws]; tot = sum(wt); acc = s
            for w, x in zip(ws, wt):
                acc += d * x / tot
                if t < acc: return i, w
            return i, ws[-1]
    return None, None

def outline_text(d, xy, s, f, fill, stroke=12, anchor="mm"):
    d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)

def tag(d, x, y, s, col):
    tw = d.textlength(s, font=FT); pad = 26
    d.rounded_rectangle([x - tw / 2 - pad, y - 44, x + tw / 2 + pad, y + 44], 22, fill=(15, 15, 18), outline=col, width=7)
    d.text((x, y), s, font=FT, fill=col, anchor="mm")

def overlay(im, t):
    d = ImageDraw.Draw(im)
    i, w = words_at(t)
    if w:
        w = w.strip(",.!?").upper() if w.strip(",.!?") else w
        sc = 1.0 + 0.12 * max(0, 1 - ((t * 10) % 1) * 4)
        f = ImageFont.truetype(BOLD, int(104 * min(1.0, 900 / max(1, FW.getlength(w)))))
        outline_text(d, (W / 2, 1180), w, f, (255, 255, 255))
        who = EP["lines"][i][0]
        if who != "narr": tag(d, W / 2, 330, TAGNAME[who], TAGCOL[who])
        if i in REACT and t - LINES[i]["start"] > 0.3:
            s, c = REACT[i]; outline_text(d, (W / 2, 480), s, ImageFont.truetype(BOLD, 120), c, 14)
    if t < 2.0:
        a = 255
        tag(d, W / 2, 200, "MY BEST FRIEND STOLE MY PROJECT", (255, 210, 60))
    if t > TOTAL - 1.2: outline_text(d, (W / 2, 200), "FOLLOW FOR MORE", ImageFont.truetype(BOLD, 84), (255, 255, 255))
    return im

if __name__ == "__main__":
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "v.tmp.mp4"], stdin=subprocess.PIPE)
    cache = {}
    for k in range(NS * 2):
        si = k // 2
        if si not in cache:
            cache.clear(); src = cv2.cvtColor(cv2.imread(f"frames2/{SRC[si]}"), cv2.COLOR_BGR2RGB)
            cache[si] = cv2.resize(src, (W, H), interpolation=cv2.INTER_LANCZOS4)
        im = Image.fromarray(cache[si]); overlay(im, k / FPS)
        p.stdin.write(np.asarray(im).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace("v.tmp.mp4", "v.mp4")
