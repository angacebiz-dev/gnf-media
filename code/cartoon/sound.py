import json,numpy as np,soundfile as sf,subprocess
J=json.load(open("beats.json")); D=J["dur"]; T={b["sc"]:b for b in J["beats"]}; SR=44100; N=int(D*SR); rng=np.random.default_rng(4)
def pluck(m,d=.9,v=1,br=.5):
    f=440*2**((m-69)/12); p=int(SR/f); buf=rng.uniform(-1,1,p); buf=np.convolve(buf,np.ones(3)/3,"same"); n=int(d*SR); o=np.empty(n)
    for i in range(0,n,p):
        k=min(p,n-i); o[i:i+k]=buf[:k]; buf=.996*(br*buf+(1-br)*np.roll(buf,1))
    return o*v*np.minimum(1,np.arange(n)[::-1]/800)
mus=np.zeros(N+SR*2)
def put(b,x,t):
    i=int(t*SR)
    if 0<=i<len(b): k=min(len(x),len(b)-i); b[i:i+k]+=x[:k]
# bouncy lute in D dorian, 2/4, bpm 126 ; own tune
bt=60/126; prog=[[50,57,62,65],[48,55,60,64],[50,57,62,65],[45,57,61,64]]; tune=[74,None,72,74,77,None,76,74,72,None,71,72,74,None,69,None,74,None,77,79,81,None,79,77,76,None,73,76,74,None,None,None]
quiet=(T["skip"]["t"]-.2,T["sons"]["t"]-.1); t=0;i=0
while t<D:
    q=quiet[0]<=t<quiet[1]; ch=prog[(i//8)%4]; hush=T["morning"]["t"]-.1<=t<T["leah"]["t"]+.25
    if not hush:
        if q:
            if i%4==0: put(mus,pluck([50,53,46,48][(i//8)%4],2.4,.5,.5),t); put(mus,pluck([74,72,70,72][(i//8)%4],2.4,.25),t+bt/2)
        else:
            if i%2==0: put(mus,pluck(ch[0] if i%4==0 else ch[1],.7,.55),t)
            else: [put(mus,pluck(n,.35,.24),t+j*.012) for j,n in enumerate(ch[1:])]
            n=tune[i%32]
            if n: put(mus,pluck(n,.7,.42),t)
    t+=bt/2; i+=1
mus=mus[:N]; mus/=np.abs(mus).max()
fx=np.zeros(N+SR*2)
def P(t,f=520,v=.5): n=int(.09*SR); x=np.arange(n)/SR; put(fx,np.sin(2*np.pi*(f+f*3*x/.09)*x)*np.exp(-x*38)*v,t)
def Wh(t,v=.35,d=.35): n=int(d*SR); x=rng.normal(0,1,n); x=np.convolve(x,np.ones(14)/14,"same"); put(fx,x*np.sin(np.pi*np.arange(n)/n)**2*v*2,t)
def Th(t,v=.9): n=int(.4*SR); x=np.arange(n)/SR; put(fx,np.sin(2*np.pi*(110*np.exp(-x*14)+42)*x)*np.exp(-x*11)*v,t)
def Bl(t,v=.3): # goat bleat
    n=int(.55*SR); x=np.arange(n)/SR; f=420+35*np.sin(2*np.pi*11*x); s=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*(.6+.4*np.sin(2*np.pi*11*x)); s=np.convolve(s,np.ones(9)/9,"same"); put(fx,s*np.sin(np.pi*x/.55)**.6*v*.5,t)
g=lambda n:T[n]["t"]
P(.35,420); P(.55); Wh(1.7,.25); P(g("rhyme2")+.2,600); Th(g("rhyme2")+.6)
P(g("jacob")+.1); Wh(T["jacob"]["end"]-.55,.5,.6); P(g("well")+1.05,600); P(g("well")+1.4); Wh(g("well2")+.7,.4,1.0); Th(g("well2")+2.0,.7); P(g("well3"),700)
Wh(g("laban")); Th(g("laban")+.4,.6); P(g("laban")+.45)
k0=g("years"); tot=T["years3"]["end"]-k0
for y in range(7): P(k0+y*tot*.72/7,400+y*60,.45)
P(g("feast")+.75); Wh(g("feast")+3.0,.4,.7); P(g("feast")+3.65,700); Th(g("leah")+.03,1.0); Th(g("leah")+.95,.8); P(g("leah")+1.3,500); Wh(g("mad")-.05,.3); Bl(T["mad"]["end"]+.02)
Bl(T["irony"]["end"]+.02,.32); Wh(g("custom")-.1,.3); Bl(T["custom2"]["end"]-.02,.3); P(g("again")+.1); Th(g("again2"),.8)
for y in range(7): P(g("again2")+y*.17,480+y*50,.4)
for o in(.5,1.3,2.1,4.0): P(g("sons")+o,520+o*60)
for o in(.05,.5,1.7): P(g("line")+o,500+o*80)
[put(fx,pluck(n,2.2,.4),g("line")+3.9+j*.06) for j,n in enumerate((62,66,69,74,78))]
P(g("end1")+1.1,700); P(g("end2")+2.45,700); [put(fx,pluck(n,2.5,.35),T["end2"]["end"]+.02+j*.05) for j,n in enumerate((62,69,74,78))]
sf.write("mus.wav",mus*.5,SR); sf.write("fx.wav",np.clip(fx[:N],-1,1)*.8,SR)
subprocess.run(["ffmpeg","-y","-loglevel","error","-i","voice.wav","-i","mus.wav","-i","fx.wav","-filter_complex","[0:a]aresample=44100,volume=1.0,asplit[v][k];[1:a]volume=0.34[m];[m][k]sidechaincompress=threshold=0.05:ratio=4:attack=15:release=250[md];[2:a]volume=0.55[f];[v][md][f]amix=inputs=3:duration=longest:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=9[a]","-map","[a]","-ar","48000","-t",str(D),"mix.wav"],check=True); print("mix ok",D)
