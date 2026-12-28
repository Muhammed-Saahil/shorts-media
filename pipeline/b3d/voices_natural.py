"""Natural dialogue voice track for StoryZone.
- fp16 Kokoro model (less robotic than int8), no pitch shifting
- each line split into sentences/clauses; real pauses after commas, sentence ends and "..."
- longer pause when the speaker changes, short breath before replies
- slight per-character speed variation, gentle fade on every clip
Usage: python3 voices_natural.py ep.json   ->  l*.wav, voice.wav, timeline.json"""
import json, sys, re, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

k = Kokoro("/home/claude/tts/kokoro-fp16.onnx", "/home/claude/tts/voices.bin")
ep = json.load(open(sys.argv[1])); SR = 24000; FPS = 30
PAUSE = {",": 0.18, ";": 0.25, ":": 0.25, ".": 0.38, "!": 0.36, "?": 0.42, "...": 0.6, "—": 0.3}
GAP_SAME, GAP_CHANGE, GAP_NARR = 0.35, 0.6, 0.5

def chunks(text):
    parts = re.split(r"(\.\.\.|[.!?,;:—])", text)
    out = []; cur = ""
    for p in parts:
        if p is None or p == "": continue
        if p in PAUSE:
            cur += p if p != "—" else ","
            out.append((cur.strip(), PAUSE[p])); cur = ""
        else: cur += p
    if cur.strip(): out.append((cur.strip(), 0.0))
    return [(c, g) for c, g in out if re.search(r"[A-Za-z0-9]", c)]

def trim(s, thr=0.004):
    idx = np.where(np.abs(s) > thr)[0]
    if len(idx) == 0: return s
    a = max(0, idx[0] - int(0.02 * SR)); b = min(len(s), idx[-1] + int(0.06 * SR)); return s[a:b]

def fade(s, ms=12):
    n = int(SR * ms / 1000); w = np.linspace(0, 1, n, dtype=np.float32)
    s = s.copy(); s[:n] *= w; s[-n:] *= w[::-1]; return s

t = 0.3; out = [np.zeros(int(SR * 0.3), np.float32)]; meta = []; prev = None
for i, (who, text) in enumerate(ep["lines"]):
    c = ep["cast"][who]
    if prev is not None:
        g = GAP_SAME if who == prev else (GAP_NARR if "narr" in (who, prev) else GAP_CHANGE)
        out.append(np.zeros(int(SR * g), np.float32)); t += g
    pieces = []
    for j, (txt, pause) in enumerate(chunks(text)):
        s, _ = k.create(txt, voice=c["voice"], speed=c.get("speed", 1.0), lang=c.get("lang", "en-us"))
        s = fade(trim(s.astype(np.float32)))
        pieces.append(s)
        if j < len(chunks(text)) - 1: pieces.append(np.zeros(int(SR * pause), np.float32))
    s = np.concatenate(pieces)
    s = s / (np.sqrt(np.mean(s ** 2)) + 1e-6) * 0.085
    sf.write(f"l{i}.wav", s, SR)
    dur = len(s) / SR; hop = SR // FPS
    env = [float(np.sqrt(np.mean(s[j:j + hop] ** 2))) for j in range(0, len(s), hop)]; m = max(env) + 1e-6
    meta.append({"who": who, "text": text, "start": t, "dur": dur, "env": [e / m for e in env]})
    out.append(s); t += dur; prev = who
mix = np.concatenate(out + [np.zeros(int(SR * 0.6), np.float32)])
mix = mix / (np.abs(mix).max() + 1e-6) * 0.9
sf.write("voice.wav", mix, SR)
json.dump({"lines": meta, "total": t + 0.5}, open("timeline.json", "w"))
print(round(t, 2))
