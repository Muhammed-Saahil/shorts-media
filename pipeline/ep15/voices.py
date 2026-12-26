import json, sys, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro('/home/claude/tts/kokoro.onnx', '/home/claude/tts/voices.bin')
ep = json.load(open(sys.argv[1])); SR = 24000; FPS = 30
segs = []; meta = []; t = 0.35
pad0 = np.zeros(int(SR * 0.35), np.float32)
out = [pad0]
for i, (who, text) in enumerate(ep["lines"]):
    c = ep["cast"][who]
    s, sr = k.create(text, voice=c["voice"], speed=c["speed"], lang="en-us")
    sf.write(f"l{i}.wav", s, sr)
    p = c.get("pitch", 1.0)
    if abs(p - 1) > 0.01:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"l{i}.wav", "-af", f"asetrate={int(SR*p)},aresample={SR},atempo={1/p:.4f}", f"p{i}.wav"], check=True)
        s, _ = sf.read(f"p{i}.wav", dtype="float32")
    s = s.astype(np.float32)
    # loudness normalize
    s = s / (np.sqrt(np.mean(s**2)) + 1e-6) * 0.08
    dur = len(s) / SR
    hop = SR // FPS
    env = [float(np.sqrt(np.mean(s[j:j+hop]**2))) for j in range(0, len(s), hop)]
    m = max(env) + 1e-6
    meta.append({"who": who, "text": text, "start": t, "dur": dur, "env": [e / m for e in env]})
    gap = 0.28
    out += [s, np.zeros(int(SR * gap), np.float32)]
    t += dur + gap
mix = np.concatenate(out)
mix = mix / (np.abs(mix).max() + 1e-6) * 0.9
sf.write("voice.wav", mix, SR)
json.dump({"lines": meta, "total": t + 0.5}, open("timeline.json", "w"))
print(round(t, 2))
