import json,numpy as np,soundfile as sf,sys,os
sys.path.insert(0,"/home/claude/gnf"); os.chdir("/home/claude/gnf"); import bsb
from kokoro_onnx import Kokoro
k=Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
N,M=("am_michael",1.07),("bm_george",1.02)
S=[("hook1",N,"God gave Moses a job.",None,.12),("hook2",N,"Moses gave God five excuses.",None,.4),
("moses",N,"This is Moses. He's eighty years old. He's a shepherd.",None,.25),
("bush",N,"And there's a bush on fire that won't burn up.",None,.3),
("job",N,"God speaks to him from the fire. Go to Pharaoh. Bring My people out of Egypt.",None,.3),
("x1",N,"Excuse one.",None,.12),("m1",M,"Who am I, that I should go to Pharaoh?","Exodus 3:11",.25),
("a1",N,"And God said,",None,.05),("g1",N,"I will surely be with you.","Exodus 3:12",.35),
("x2",N,"Excuse two. What if they ask Your name?",None,.12),("m2",M,"What should I tell them?","Exodus 3:13",.25),
("g2",N,"I AM WHO I AM.","Exodus 3:14",.45),
("x3",N,"Excuse three.",None,.12),("m3",M,"What if they do not believe me?","Exodus 4:1",.25),
("st1",N,"So God has him throw his staff on the ground. It turns into a snake.",None,.15),("st2",N,"And Moses?",None,.2),("ran",N,"He ran from it.","Exodus 4:3",.5),
("tail",N,"Then God tells him to pick it up. By the tail.",None,.45),
("x4",N,"Excuse four.",None,.12),("m4",M,"I am slow of speech and tongue.","Exodus 4:10",.25),
("g4",N,"I will help you as you speak, and I will teach you what to say.","Exodus 4:12",.35),
("x5",N,"He's out of excuses. So he finally says it.",None,.3),("m5",M,"Please, Lord, send someone else.","Exodus 4:13",.5),
("ang",N,"God was angry. But He didn't pick someone else.",None,.25),("aar",N,"He sent Moses' brother to go with him.",None,.4),
("ph",N,"And the man who couldn't talk went and stood in front of Pharaoh.",None,.25),("free",N,"And God's people walked out free.",None,.45),
("end1",N,"God didn't pick Moses because he was ready.",None,.25),("end2",N,"Five excuses. One answer.",None,.2),("end3",N,"I will surely be with you.","Exodus 3:12",.5)]
out=[np.zeros(3600,np.float32)];t=.15;B=[]
for sc,(v,sp),tx,ref,g in S:
    if ref:
        ok,p,f=bsb.check(tx.rstrip(".?!"),ref)
        if not ok: ok,p,f=bsb.check(tx.rstrip(".?!")[0].lower()+tx.rstrip(".?!")[1:],ref)
        assert ok,(tx,p,f)
    a,_=k.create(tx.replace("I AM WHO I AM","I am, who I am"),voice=v,speed=sp,lang="en-gb" if v[0]=="b" else "en-us"); a=a.astype(np.float32); z=np.where(np.abs(a)>.01)[0]; a=a[max(0,z[0]-300):z[-1]+1200]
    a=a/np.abs(a).max()*.85; d=len(a)/24000; env=[float(np.sqrt(np.mean(a[i:i+800]**2))) for i in range(0,len(a),800)]
    B.append(dict(sc=sc,who="n" if v[0]=="a" else "moses",text=tx,ref=ref,t=t,end=t+d,quote=bool(ref),env=env)); out+=[a,np.zeros(int(24000*g),np.float32)]; t+=d+g
out.append(np.zeros(12000,np.float32)); sf.write("mo/voice.wav",np.concatenate(out),24000); json.dump(dict(dur=t+.5,beats=B),open("mo/beats.json","w"),indent=1); print(round(t+.5,1)); [print(round(b["t"],2),b["sc"],b["text"][:50]) for b in B]
