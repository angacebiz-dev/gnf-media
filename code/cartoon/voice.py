import json,numpy as np,soundfile as sf,sys
sys.path.insert(0,"/home/claude/gnf"); import os; os.chdir("/home/claude/gnf"); import bsb
from kokoro_onnx import Kokoro
k=Kokoro("models/kokoro-v1.0.onnx","models/voices-v1.0.bin")
N,J,L=("am_michael",1.08),("am_puck",1.05),("bm_george",1.0)
# scene, speaker, text, bible ref (quote is checked), pause after
S=[("rhyme1",N,"Seven years for Rachel. He said, I'll wait.",None,.12),
("rhyme2",N,"He woke up next to Leah. One night too late.",None,.45),
("jacob",N,"This is Jacob. He fooled his blind father, took his brother's blessing, and ran.",None,.3),
("well",N,"He gets to his uncle's town, and sees Rachel.",None,.15),
("well2",N,"So he rolls the stone off the well by himself. Then he kisses her, and cries.",None,.1),
("well3",N,"Out loud.",None,.35),
("laban",N,"This is her father, Laban. He asks Jacob, what do you want for wages?",None,.2),
("deal",J,"I will serve you seven years for your younger daughter Rachel.","Genesis 29:18",.3),
("years",N,"Seven. Years.",None,.15),
("years2",N,"And the Bible says",None,.05),
("years3",N,"it seemed but a few days because of his love for her.","Genesis 29:20",.35),
("feast",N,"Finally, the wedding. Big party. It gets dark. Laban brings out the bride.",None,.45),
("morning",N,"And then...",None,.35),
("leah",N,"When morning came, there was Leah!","Genesis 29:25",.55),
("mad",J,"What have you done to me? Why have you deceived me?",None,.25),
("irony",N,"The man who fooled his father in the dark just got fooled in the dark.",None,.4),
("custom",L,"It is not our custom here to give the younger daughter in marriage before the older.","Genesis 29:26",.3),
("custom2",N,"Would've been nice to know. Seven years ago.",None,.35),
("again",N,"He gets Rachel too. One week later. The price?",None,.2),
("again2",N,"Seven more years.",None,.45),
("skip",N,"But here's the part people skip. Nobody asked Leah how she felt.",None,.35),
("sad",N,"She knew she wasn't the one he wanted.",None,.45),
("saw",N,"The LORD saw that Leah was unloved.",None,.45),
("sons",N,"And God gave her a son. Then another. Then another.",None,.15),
("judah",N,"The fourth one, she named Judah.",None,.3),
("line",N,"And from Judah's family came King David. And from David's family came Jesus.",None,.45),
("end1",N,"Nobody picked Leah. God did.",None,.4),
("end2",N,"Seven years for Rachel. He said, I'll wait. But God saw Leah, and He's never late.",None,.6)]
assert bsb.check("What have you done to me?...Why have you deceived me?","Genesis 29:25")[0]
assert bsb.check("the LORD saw that Leah was unloved","Genesis 29:31")[0]
out=[];t=.15;out.append(np.zeros(int(24000*t),np.float32));B=[]
for sc,(v,sp),tx,ref,g in S:
    if ref: ok,p,f=bsb.check(tx,ref); assert ok,(tx,p,f)
    a,_=k.create(tx.replace("LORD","Lord"),voice=v,speed=sp,lang="en-gb" if v[0]=="b" else "en-us"); a=a.astype(np.float32); z=np.where(np.abs(a)>.01)[0]; a=a[max(0,z[0]-300):z[-1]+1200]
    a=a/np.abs(a).max()*.85; d=len(a)/24000; env=[float(np.sqrt(np.mean(a[i:i+800]**2))) for i in range(0,len(a),800)]
    B.append(dict(sc=sc,who={"am_michael":"n","am_puck":"jacob","bm_george":"laban"}[v],text=tx,t=t,end=t+d,quote=bool(ref) or sc in("mad","saw"),env=env)); out+= [a,np.zeros(int(24000*g),np.float32)]; t+=d+g
out.append(np.zeros(12000,np.float32)); sf.write("jl/voice.wav",np.concatenate(out),24000); json.dump(dict(dur=t+.5,beats=B),open("jl/beats.json","w"),indent=1); print(round(t+.5,1)); [print(round(b["t"],2),b["sc"],b["text"][:40]) for b in B]
