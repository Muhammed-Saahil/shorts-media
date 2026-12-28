"""StoryZone voice track with Chatterbox (natural, expressive TTS with voice cloning).
Each cast entry: {"name", "ref": kokoro voice used to make a reference clip (or a wav path), "exag": 0.3-0.9, "cfg": 0.3-0.6}
Lines are split into sentences; natural gaps between sentences, longer on speaker change.
Output: voice.wav (24 kHz), l*.wav, timeline.json (same format as voices.py)."""
import json, sys, os, re, numpy as np, soundfile as sf, warnings
warnings.filterwarnings("ignore")
import torch, torchaudio
from chatterbox.tts import ChatterboxTTS
from kokoro_onnx import Kokoro

ep = json.load(open(sys.argv[1])); FPS = 30
REFTXT = "Hey, so I was walking home from school yesterday, and you will not believe what happened next. Honestly, it was the craziest thing ever."
REFD = "/home/claude/b3d/refs"; os.makedirs(REFD, exist_ok=True)
kk = None
def ref_wav(v):
    if v.endswith(".wav"): return v
    p = f"{REFD}/{v}.wav"
    if not os.path.exists(p):
        global kk
        kk = kk or Kokoro("/home/claude/tts/kokoro-fp16.onnx", "/home/claude/tts/voices.bin")
        s, sr = kk.create(REFTXT, voice=v, speed=1.0, lang="en-us"); sf.write(p, s, sr)
    return p

torch.set_num_threads(2)
m = ChatterboxTTS.from_pretrained(device="cpu"); SR = m.sr
hp = lambda x: torchaudio.functional.highpass_biquad(x, SR, 110.0)

def sentences(text):
    parts = re.findall(r"[^.!?]+(?:\.\.\.|[.!?]+)?", text)
    return [p.strip() for p in parts if re.search(r"[A-Za-z0-9]", p)]

def trim(s, thr=0.006):
    idx = np.where(np.abs(s) > thr)[0]
    if len(idx) == 0: return s
    return s[max(0, idx[0] - int(0.03 * SR)): min(len(s), idx[-1] + int(0.08 * SR))]

t = 0.3; out = [np.zeros(int(SR * 0.3), np.float32)]; meta = []; prev = None
for i, (who, text) in enumerate(ep["lines"]):
    c = ep["cast"][who]
    if prev is not None:
        g = 0.3 if who == prev else (0.45 if "narr" in (who, prev) else 0.55)
        out.append(np.zeros(int(SR * g), np.float32)); t += g
    pieces = []
    for j, snt in enumerate(sentences(text)):
        w = m.generate(snt, audio_prompt_path=ref_wav(c["ref"]), exaggeration=c.get("exag", 0.5), cfg_weight=c.get("cfg", 0.5))
        s = trim(hp(w)[0].numpy().astype(np.float32))
        if j: pieces.append(np.zeros(int(SR * (0.55 if snt.endswith("...") else 0.32)), np.float32))
        pieces.append(s)
    s = np.concatenate(pieces); s = s / (np.sqrt(np.mean(s ** 2)) + 1e-6) * 0.085
    sf.write(f"l{i}.wav", s, SR)
    dur = len(s) / SR; hop = SR // FPS
    env = [float(np.sqrt(np.mean(s[j:j + hop] ** 2))) for j in range(0, len(s), hop)]; mx = max(env) + 1e-6
    meta.append({"who": who, "text": text, "start": t, "dur": dur, "env": [e / mx for e in env]})
    out.append(s); t += dur; prev = who
    print("line", i, round(dur, 2), flush=True)
mix = np.concatenate(out + [np.zeros(int(SR * 0.6), np.float32)]); mix = mix / (np.abs(mix).max() + 1e-6) * 0.9
sf.write("voice.wav", mix, SR)
json.dump({"lines": meta, "total": t + 0.5}, open("timeline.json", "w"))
print(round(t, 2))
