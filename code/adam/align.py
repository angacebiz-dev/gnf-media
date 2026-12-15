import json, re, subprocess, sys, numpy as np, soundfile as sf
sys.path.insert(0,'.'); from shots import S
secs=json.load(open('sections.json'))
SR=44100; GAP=0.9; out=[]; t=0.0; beats=[]
def pauses(f):
    r=subprocess.run(['ffmpeg','-i',f,'-af','silencedetect=noise=-38dB:d=0.18','-f','null','-'],capture_output=True,text=True).stderr
    st=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',r)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',r)]
    return [((a+b)/2, b-a) for a,b in zip(st,en)]
for s in secs:
    f=f"vo/{s['name'].lower()}.mp3"
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-ar',str(SR),'-ac','1','/tmp/s.wav'],check=True)
    a,_=sf.read('/tmp/s.wav',dtype='float32')
    nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-int(.05*SR)):nz[-1]+int(.35*SR)]
    sf.write('/tmp/s2.wav',a,SR); dur=len(a)/SR
    P=[p for p in pauses('/tmp/s2.wav') if 0.3<p[0]<dur-0.3]
    lines=s['text'].split('\n'); L=[len(x) for x in lines]; tot=sum(L)
    bounds=[0.0]; c=0; used=set()
    for n in L[:-1]:
        c+=n; est=dur*c/tot
        cand=sorted([(abs(p[0]-est)-p[1]*0.8, i, p[0]) for i,p in enumerate(P) if i not in used and abs(p[0]-est)<2.2 and p[0]>bounds[-1]+0.6])
        if cand: used.add(cand[0][1]); bounds.append(cand[0][2])
        else: bounds.append(max(est,bounds[-1]+0.8))
    bounds.append(dur)
    for i,k in enumerate(range(s['a'],s['b']+1)):
        key,raw=S[k-1][0],S[k-1][1]
        m=re.match(r'^(.*?)\s*— (Genesis [\d:\-]+)$',raw)
        beats.append(dict(sec=s['name'],text=(m.group(1) if m else raw),ref=(m.group(2) if m else None),t=round(t+bounds[i],3),end=round(t+bounds[i+1],3),img=dict(key=key,new=True)))
    out.append(a); t+=dur
    out.append(np.zeros(int(SR*GAP),np.float32)); t+=GAP
    print(f"{s['name']:9} {dur:5.1f}s pauses {len(P)} lines {len(lines)}")
out.append(np.zeros(int(SR*1.5),np.float32))
sf.write('voice_raw.wav',np.concatenate(out),SR)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','voice_raw.wav','-af','loudnorm=I=-16:TP=-1.5:LRA=7','-ar','44100','voice.wav'],check=True)
json.dump(beats,open('beats.json','w'),indent=1,ensure_ascii=False)
print('total',round(t,1),'beats',len(beats)); print(' '.join(f"{b['img']['key']}:{b['end']-b['t']:.1f}" for b in beats))
