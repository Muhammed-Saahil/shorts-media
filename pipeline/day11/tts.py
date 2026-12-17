import sys, json, soundfile as sf, numpy as np
from kokoro_onnx import Kokoro
k=Kokoro('/home/claude/tts/kokoro.onnx','/home/claude/tts/voices.bin')
cfg=json.load(open(sys.argv[1])); out=sys.argv[2]
durs=[]; allw=[]
gap=np.zeros(int(24000*0.25),dtype=np.float32)
for i,l in enumerate(cfg['lines']):
    s,sr=k.create(l,voice=cfg['voice'],speed=cfg['speed'],lang='en-us')
    s=np.concatenate([s.astype(np.float32),gap]); allw.append(s); durs.append(len(s)/sr)
sf.write(out+'.wav',np.concatenate(allw),24000)
json.dump(durs,open(out+'_durs.json','w')); print(durs, sum(durs))
