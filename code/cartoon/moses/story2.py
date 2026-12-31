"""Moses: five excuses - cartoon heads on museum figures (Dec 31 2026). cd mo; python3 story2.py --frames t1,t2 | --chunk c k"""
import sys,os,math,subprocess; sys.path.insert(0,"/home/claude/gnf/jl")
import story as s
from story import *
HEAD.update(moses="moses",aaron="aaron",pharaoh="pharaoh"); CHIN.update(moses=.74,aaron=.80,pharaoh=.78)
BODY.update(moses=BODY["jacob"],aaron=BODY["jfine"],pharaoh=BODY["laban"]); NECK.update(moses=NECK["jacob"],aaron=NECK["jfine"],pharaoh=NECK["laban"])
BG.update(desert=mkbg("newengland",(0,.0,.9,1),1.05,((230,170,90),.28)),fire=mkbg("moonrise",(0,.05,1,1),.75,((150,60,20),.25)),palace=mkbg("babylon",(0.05,.0,.7,1),1.15,((200,150,70),.22)))
OL=(27,18,16)
def flame(d,x,y,h,w,t,sd,col):
    p=[]
    for i in range(13):
        a=i/12; e=math.sin(a*math.pi); sway=math.sin(t*9+sd+a*5)*w*.12
        p.append((x-w/2*(e**.7)*(1-a*.1)+sway*a,y-h*a))
    q=[(2*x-px+math.sin(t*9+sd+(i/12)*5)*w*.24*(i/12),py) for i,(px,py) in enumerate(p)]
    d.polygon(p+q[::-1],fill=col,outline=None)
def bush(cv,x,y,sc,t,lit=1):
    L=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(L)
    if lit:
        gl=Image.new("L",(270,480)); ImageDraw.Draw(gl).ellipse(((x-520*sc)/4,(y-960*sc)/4,(x+520*sc)/4,(y+160*sc)/4),fill=150); gl=gl.filter(ImageFilter.GaussianBlur(22)).resize((W,H)); cv.paste((255,180,70),(0,0,W,H),gl.point(lambda v:int(v*(.8+.12*math.sin(t*11)))))
        for i,(dx,h,w) in enumerate(((-190,470,190),(190,500,190),(-90,640,240),(100,680,250),(0,780,280))): flame(d,x+dx*sc,y-40*sc,h*sc*(1+.07*math.sin(t*7+i*2)),w*sc,t,i*1.7,(232,82,28,255))
    for a,l in((-.62,330),(-.3,420),(0,460),(.32,410),(.64,320)):
        x2,y2=x+math.sin(a)*l*sc,y-math.cos(a)*l*sc; d.line((x,y,x2,y2),fill=OL,width=int(44*sc)); d.line((x,y,x2,y2),fill=(110,72,42),width=int(24*sc))
    for i,(dx,dy,r) in enumerate(((-250,-250,92),(250,-240,92),(-150,-360,104),(160,-370,104),(0,-440,116),(-90,-230,96),(100,-220,96),(0,-300,104))): d.ellipse((x+(dx-r)*sc,y+(dy-r)*sc,x+(dx+r)*sc,y+(dy+r)*sc),fill=(74,138,66) if i%2 else (94,160,78),outline=OL,width=int(11*sc))
    if lit:
        for i,(dx,h,w) in enumerate(((-150,330,120),(150,350,120),(-20,470,170),(70,300,110),(-90,290,110))): flame(d,x+dx*sc,y-70*sc,h*sc*(1+.1*math.sin(t*8+i*2.3)),w*sc,t,i*2.1+1,(255,190,52,235))
        for i,(dx,h,w) in enumerate(((-120,170,64),(130,180,64),(0,260,90))): flame(d,x+dx*sc,y-90*sc,h*sc,w*sc,t,i*1.3+2,(255,244,190,235))
    cv.paste(L,(0,0),L)
def staff(cv,x,y,h,a=0):
    d=ImageDraw.Draw(cv); x2,y2=x+math.sin(a)*h,y-math.cos(a)*h
    for w,c in((40,OL),(20,(150,98,52))): d.line((x,y,x2,y2),fill=c,width=w); d.arc((x2-52,y2-60,x2+52,y2+44),150,20,fill=c,width=w)
def snake(cv,x,y,L,t,sc=1,face=1):
    if sc<=.05: return
    d=ImageDraw.Draw(cv); P=[(x+face*(i/40*L)*sc,y-abs(math.sin(i/40*9-t*9))*46*sc-(max(0,i-32)/8)**1.4*150*sc) for i in range(41)]
    for w,c in((62,OL),(40,(92,176,80))): d.line(P,fill=c,width=int(w*sc),joint="curve"); [d.ellipse((px-w*sc/2,py-w*sc/2,px+w*sc/2,py+w*sc/2),fill=c) for px,py in P[::2]]
    for px,py in P[4:34:5]: d.ellipse((px-9*sc,py-12*sc,px+9*sc,py+6*sc),fill=(240,205,70))
    hx,hy=P[-1]; d.ellipse((hx-66*sc,hy-50*sc,hx+66*sc,hy+46*sc),fill=(92,176,80),outline=OL,width=int(11*sc))
    for o in(-24,26): d.ellipse((hx+(o-22)*sc,hy-68*sc,hx+(o+22)*sc,hy-22*sc),fill="white",outline=OL,width=int(8*sc)); d.ellipse((hx+(o+face*7-8)*sc,hy-52*sc,hx+(o+face*7+8)*sc,hy-36*sc),fill=OL)
    if (t*2)%1<.5: tx=hx+face*62*sc; d.line((tx,hy+14*sc,tx+face*52*sc,hy+18*sc),fill=(232,54,79),width=int(10*sc)); d.line((tx+face*52*sc,hy+18*sc,tx+face*76*sc,hy+4*sc),fill=(232,54,79),width=int(8*sc)); d.line((tx+face*52*sc,hy+18*sc,tx+face*76*sc,hy+34*sc),fill=(232,54,79),width=int(8*sc))
def tag(cv,i,x,y,u):
    q=pop(u/.22)
    if q<=.05: return
    d=ImageDraw.Draw(cv); f=F(62*q); tx=f"EXCUSE {i}"; w=f.getlength(tx); d.rounded_rectangle((x-w/2-28,y-50*q,x+w/2+28,y+50*q),24,fill=(232,54,79),outline=OL,width=8); d.text((x,y),tx,font=f,fill="white",anchor="mm")
def caption(cv,t):
    cur=[c for c in CAPS if c[0]-.03<=t<c[1]+.10]
    if not cur: return
    a,e,tx,b=cur[-1]; q=.86+.14*clamp((t-a+.03)/.08); size=96
    while F(size).getlength(tx)>960: size-=4
    d=ImageDraw.Draw(cv); d.text((W/2,1440),tx,font=F(size*q),fill=YEL if b["quote"] else (255,255,255),anchor="mm",stroke_width=12,stroke_fill=(15,10,10))
    if b["quote"]: d.text((W/2,1530),b["ref"],font=F(40,700),fill=YEL,anchor="mm",stroke_width=6,stroke_fill=(15,10,10))
MX,BX=300,800
def pair(cv,t,eyes,mouth,talk=None,sd=1,tilt=0,ht=None,mx=MX,b=1,stf=True,hop=0):
    if b: bush(cv,BX,GY-10,.86,t)
    if stf: staff(cv,mx+215,GY+20,900,.03)
    puppet(cv,"moses",mx,GY,1040,t,eyes,mouth,talk=talk,seed=sd,tilt=tilt,headtilt=ht,hop=hop)
def scene(t):
    cur=[b for b in B if b["t"]-.12<=t]; b=cur[-1] if cur else B[0]; n=b["sc"]; tb=t-b["t"]; w=T
    if n=="hook1":
        cv=bg("fire",t); pair(cv,t,"wide","gasp" if tb>.8 else "flat"); return cv
    if n=="hook2":
        cv=bg("fire",t); pair(cv,t,"side","grin",ht=6*math.sin(t*10))
        for i in range(5): tag(cv,i+1,(250,800,540,250,800)[i],(175,175,280,385,385)[i],tb-.5-i*.2)
        return cv
    if n=="moses":
        cv=bg("desert",t); staff(cv,790,GY+20,980,.04); puppet(cv,"moses",540,GY,1060,t,"norm" if tb<1.9 else "flat","smile" if tb<1.9 else "flat",seed=1)
        for i in range(4): goat(cv,(150,930,300,800)[i],GY+(60,70,130,140)[i],(250,250,230,230)[i],t+i,look=t*2+i,scale=pop((tb-2.0-i*.15)/.25))
        pill(cv,"MOSES",tb-.15)
        if tb>.95: big(cv,"80 YEARS OLD",405,104,tb-.95)
        return cv
    if n=="bush":
        cv=bg("fire",t); pair(cv,t,"wide","gasp",tilt=-5*clamp((tb-.3)/.2)); goat(cv,560,GY+120,230,t,look=0); return cv
    if n=="job":
        cv=bg("fire",t); pair(cv,t,"wide" if tb<1.9 else "sad","flat" if tb<1.9 else "gasp")
        if tb>1.75: big(cv,"GO TO PHARAOH.",330,108,tb-1.75,YEL)
        return cv
    if n in("x1","m1","a1","g1","x2","m2","g2","x4","m4","g4"):
        cv=bg("fire",t); i=1 if n in("x1","m1","a1","g1") else 2 if n in("x2","m2","g2") else 4; x0=w[f"x{i}"]["t"]; god=n[0] in "ga"
        pair(cv,t,"up" if god else {1:"sad",2:"side",4:"sad"}[i],"flat" if god else "smile" if i==2 else "frown",talk=w[n] if n[0]=="m" else None)
        tag(cv,i,540,270,t-x0)
        if n=="g2": big(cv,"I AM",400,170,tb-.05,YEL)
        if n=="g1": big(cv,"WITH YOU.",470,130,tb-.7,YEL)
        if n=="g4": big(cv,"I WILL HELP YOU.",440,96,tb-.1,YEL)
        return cv
    if n in("x3","m3"):
        cv=bg("fire",t); pair(cv,t,"side","frown",talk=w[n] if n=="m3" else None); tag(cv,3,540,270,t-w["x3"]["t"]); return cv
    if n in("st1","st2"):
        cv=bg("fire",t); k=t-w["st1"]["t"]; bush(cv,BX+60,GY-60,.7,t); fall=clamp((k-1.6)/.45); sn=t-w["st1"]["t"]-3.0
        if sn<0: staff(cv,MX+215+fall*60,GY+20+fall*60,900*(1-.12*fall),.03+fall*1.45)
        else: snake(cv,430,GY+110,430,t,sc=pop(sn/.3),face=-1 if n=="st2" else 1)
        puppet(cv,"moses",250,GY,1040,t,"wide" if sn>0 else "side","gasp" if sn>0 else "flat",seed=1,tilt=-6*clamp(sn/.2) if sn>0 else 0); return cv
    if n=="ran":
        cv=bg("desert",t,1); r=clamp(tb/1.3); snake(cv,-250+r*560,GY+60,420,t,face=1); puppet(cv,"moses",420+r*950,GY,1040,t,"wide","gasp",tilt=-10+math.sin(t*26)*4,hop=(t*4.5)%1,seed=1); big(cv,"HE RAN.",380,190,tb-.25,(255,255,255),-5); return cv
    if n=="tail":
        cv=bg("fire",t); k=tb; done=k>2.3
        if done: staff(cv,470,GY+20,900,.03)
        else: snake(cv,520,GY+70,430,t,face=1)
        puppet(cv,"moses",260,GY,1040,t,"wide" if not done else "blink","flat" if not done else "smile",seed=1,tilt=5*clamp((k-1.2)/.5) if not done else 0); 
        if 1.3<k<2.3: big(cv,"BY THE TAIL.",380,130,k-1.3)
        return flash(cv,k-2.3) if k>=2.3 else cv
    if n in("x5","m5"):
        cv=bg("fire",t); pair(cv,t,"flat" if n=="x5" else "sad","flat" if n=="x5" else "frown",talk=w["m5"] if n=="m5" else None); tag(cv,5,540,270,t-w["m5"]["t"]+.2)
        if n=="m5" and tb>.9: big(cv,"SOMEONE ELSE.",450,112,tb-.9)
        return cv
    if n=="ang":
        cv=bg("fire",t); sh=math.sin(t*46)*6 if tb<1.1 else 0; pair(cv,t,"wide" if tb<1.4 else "up","gasp" if tb<1.4 else "flat",mx=MX+sh,ht=-6); return cv
    if n=="aar":
        cv=bg("desert",t,2); e=1-(1-clamp((tb-.2)/.5))**3; staff(cv,520,GY+20,900,.03); puppet(cv,"aaron",1450-e*660,GY,1060,t,"norm","grin",flip=True,seed=4,hop=e if e<1 else (t*1.6)%1 if tb<1.6 else 0); puppet(cv,"moses",290,GY,1040,t,"side","smile",seed=1); pill(cv,"AARON",tb-.7); return cv
    if n=="ph":
        cv=bg("palace",t); puppet(cv,"pharaoh",800,GY,1180,t,"norm","flat",flip=True,seed=5,scale=pop((tb-1.7)/.3)); puppet(cv,"aaron",130,GY-50,820,t,"side","flat",seed=4); staff(cv,560,GY+20,940,.03); puppet(cv,"moses",340,GY,1060,t,"norm","open" if (t*5)%1<.5 and tb>1.9 else "smile",seed=1)
        if tb>1.8: pill(cv,"PHARAOH",tb-1.8)
        return cv
    if n=="free":
        cv=bg("gold",t); x=t*150%1400
        for i in range(4): puppet(cv,("rachel","jacob","leah","aaron")[i],120+i*190+tb*60,GY-170+(i%2)*20,560,t+i,"norm","grin",hop=(t*2+i*.3)%1,seed=i,shadow=False)
        for i in range(6): goat(cv,40+i*190+tb*70,GY+140-(i%2)*30,190,t+i,look=0)
        staff(cv,820+tb*60,GY+20,840,.05); puppet(cv,"moses",640+tb*60,GY,940,t,"norm","grin",hop=(t*2)%1,seed=1); big(cv,"FREE.",360,210,tb-1.1,YEL,-4); return cv
    if n=="end1":
        cv=bg("gold",t,1); staff(cv,760,GY+20,960,.03); puppet(cv,"moses",540,GY,1160,t,"norm","smile",seed=1); goat(cv,220,GY+100,280,t,look=0); return cv
    cv=bg("fire",t); k=t-w["end2"]["t"]; pair(cv,t,"up" if n=="end3" else "norm","smile" if n=="end2" else "grin")
    if n=="end2":
        for i in range(5): tag(cv,i+1,(250,800,540,250,800)[i],(175,175,280,385,385)[i],1-clamp((k-.9)*4))
    else: big(cv,"WITH YOU.",400,160,tb-.6,YEL)
    return cv
s.scene=scene; s.caption=caption
if __name__=="__main__":
    os.environ["x"]="1"
    if "--frames" in sys.argv:
        for x in sys.argv[-1].split(","): s.frame(float(x)).save(f"chk_{float(x):05.1f}.jpg",quality=88)
    else:
        c,k=int(sys.argv[-2]),int(sys.argv[-1]); N=int(DUR*FPS); a,b=N*c//k,N*(c+1)//k
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",f"part{c}.mp4"],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(s.frame(i/FPS).tobytes())
        p.stdin.close(); assert p.wait()==0; os.replace(f"part{c}.mp4",f"seg{c}.mp4"); print("ok",c)
