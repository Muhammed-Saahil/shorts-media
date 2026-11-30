import numpy as np, soundfile as sf, json, sys
SR=24000; T=json.load(open('timeline.json'))['total']+1.0
mood=sys.argv[1] if len(sys.argv)>1 else 'warm'
t=np.arange(int(SR*T))/SR; out=np.zeros_like(t)
# soft piano-like arpeggio: C Am F G (warm) / Am F C G (emotional)
prog={'warm':[[60,64,67,72],[57,60,64,69],[53,57,60,65],[55,59,62,67]],'emotional':[[57,60,64,69],[53,57,60,65],[48,52,55,60],[55,59,62,67]]}[mood]
step=0.42; n=0; tt=0.0
while tt<T:
    ch=prog[int(tt/(step*8))%4]; note=ch[n%4]; f=440*2**((note-69)/12)
    i0=int(tt*SR); L=int(SR*1.8); seg=np.arange(min(L,len(t)-i0))/SR
    env=np.exp(-seg*2.2)*(1-np.exp(-seg*60))
    out[i0:i0+len(seg)]+=env*(np.sin(2*np.pi*f*seg)+0.3*np.sin(4*np.pi*f*seg)+0.1*np.sin(6*np.pi*f*seg))*0.12
    if n%8==0:
        bf=440*2**((ch[0]-12-69)/12); L2=min(int(SR*3.4),len(t)-i0); s2=np.arange(L2)/SR
        out[i0:i0+L2]+=np.exp(-s2*0.8)*np.sin(2*np.pi*bf*s2)*0.1
    n+=1; tt+=step
fade=np.minimum(1,np.minimum(t/1.0,(T-t)/1.5)); out*=fade
sf.write('music.wav',(out/np.abs(out).max()*0.25).astype(np.float32),SR); print('ok')
