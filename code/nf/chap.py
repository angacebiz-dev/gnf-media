import json,subprocess,glob,sys
sp=json.load(open(sys.argv[1])); ps=sorted(glob.glob(sys.argv[2]+'/p*.mp4'))
t=0; out=[]
for i,(s,p) in enumerate(zip(sp['segments'],ps)):
    d=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p],capture_output=True,text=True).stdout)
    k=s['card']
    if i==0: out.append("0:00 Intro")
    elif not s.get('say') and k.get('title'): out.append(f"{int(t//60)}:{int(t%60):02d} {k['title'].title()}")
    t+=d
print("\n".join(out)); print(round(t,1), len(ps), len(sp['segments']))
