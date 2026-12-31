import json,numpy as np,soundfile as sf,subprocess,re
src=open("/home/claude/gnf/jl/sound.py").read()
a=src[:src.index("quiet=(")].replace("bpm 126","bpm 118").replace("60/126","60/118").replace("tune=[74,None,72,74,77,None,76,74,72,None,71,72,74,None,69,None,74,None,77,79,81,None,79,77,76,None,73,76,74,None,None,None]","tune=[69,None,74,None,77,76,74,None,76,None,72,None,74,None,None,None,69,None,74,None,79,77,76,None,74,None,73,None,74,None,None,None]")
b=src[src.index("mus=mus[:N]"):src.index("P(.35,420)")]
exec(a)
quiet=(T["ang"]["t"]-.1,T["aar"]["t"]+.6); t=0;i=0; hush=[(T["g1"]["t"]-.1,T["g1"]["end"]),(T["g2"]["t"]-.2,T["g2"]["end"]+.2),(T["st2"]["t"]-.1,T["ran"]["t"]),(T["m5"]["end"]-.05,T["ang"]["t"]+.1)]
while t<D:
    q=quiet[0]<=t<quiet[1]; ch=prog[(i//8)%4]
    if not any(x<=t<y for x,y in hush):
        if q:
            if i%4==0: put(mus,pluck([50,53,46,48][(i//8)%4],2.4,.5,.5),t); put(mus,pluck([74,72,70,72][(i//8)%4],2.4,.25),t+bt/2)
        else:
            if i%2==0: put(mus,pluck(ch[0] if i%4==0 else ch[1],.7,.55),t)
            else: [put(mus,pluck(n,.35,.24),t+j*.012) for j,n in enumerate(ch[1:])]
            n=tune[i%32]
            if n: put(mus,pluck(n,.7,.42),t)
    t+=bt/2; i+=1
exec(b)
# crackling fire under the bush scenes
fire=np.zeros(N); c=np.convolve(rng.normal(0,1,N),np.ones(60)/60,"same")*.55
for q in rng.integers(0,N-900,int(D*9)): fire[q:q+700]+=rng.normal(0,1,700)*np.exp(-np.arange(700)/90)*rng.uniform(.1,.55)
fire+=c; m=np.ones(N)
for x,y in((T["moses"]["t"]-.1,T["bush"]["t"]-.1),(T["ran"]["t"]-.1,T["tail"]["t"]-.1),(T["aar"]["t"]-.1,T["end2"]["t"]-.1)): m[int(x*SR):int(y*SR)]=0
fx[:N]+=fire*m*.13
for i in range(5): P(g("hook2")+.5+i*.2,480+i*70,.5)
Th(g("hook1")+.75,.6); P(g("moses")+.1); P(g("moses")+.95,600); [P(g("moses")+2+i*.15,420+i*40,.35) for i in range(4)]; Bl(T["moses"]["end"],.25); Th(g("job")+1.75,.7)
for x in("x1","x2","x3","x4"): P(g(x),620,.5)
Th(g("g2")+.05,1.0); [put(fx,pluck(n,2.6,.4),g("g2")+.05+j*.05) for j,n in enumerate((50,57,62,66))]
Wh(g("st1")+1.6,.45,.4); Th(g("st1")+2.0,.6); P(g("st1")+3.0,900,.5); Wh(g("st1")+3.1,.3,.8); Wh(g("ran")-.05,.6,.9); [Th(g("ran")+j*.16,.35) for j in range(6)]
P(g("tail")+1.3,500); P(g("tail")+2.3,900,.6); P(g("m5")-.15,620); Th(g("m5")+.9,.7); Th(g("ang")+.05,1.0); Wh(g("aar")+.2,.4,.6); P(g("aar")+.7); Th(g("ph")+1.7,.9); P(g("ph")+1.8)
[put(fx,pluck(n,2.4,.4),g("free")+1.1+j*.06) for j,n in enumerate((62,66,69,74,78))]; Bl(T["free"]["end"],.25)
for i in range(5): P(g("end2")+.95+i*.05,900-i*90,.35)
[put(fx,pluck(n,2.6,.4),g("end3")+.6+j*.06) for j,n in enumerate((62,66,69,74,78))]
exec(src[src.index('sf.write("mus.wav"'):src.index('; print("mix ok"')])
print("mix ok",D)
