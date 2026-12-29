"""Jacob, Rachel & Leah - cartoon heads on museum dolls (Dec 28 2026). python3 story.py --frames t1,t2 | --render"""
import json,math,sys,os,subprocess,random
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
W,H,FPS=1080,1920,30; G="/home/claude/gnf/"
M=G+"fonts/fontsource-montserrat-5.3.0/package/files/montserrat-latin-"
F=lru_cache(None)(lambda s,w=900:ImageFont.truetype(M+f"{w}-normal.woff",int(s)))
J=json.load(open("beats.json")); B=J["beats"]; DUR=J["dur"]; T={b["sc"]:b for b in B}
YEL=(255,226,74)
clamp=lambda x,a=0,b=1:max(a,min(b,x))
def pop(u): u=clamp(u); return 1+2.7*(u-1)**3+1.7*(u-1)**2 if u>0 else 0   # ease-out-back
# ---------- bodies
def hue(im,shift,sat=1.0,mask=None):
    a=im.getchannel(3); h,s,v=im.convert("RGB").convert("HSV").split(); h=np.asarray(h).astype(int); s0=np.asarray(s).astype(float)
    m=(h>120)&(h<185) if mask=="blue" else ((h<35)|(h>235))&(s0>70) if mask=="red" else np.ones_like(h,bool)
    h2=np.where(m,(h+shift)%256,h).astype(np.uint8); s2=np.where(m,np.clip(s0*sat,0,255),s0).astype(np.uint8)
    o=Image.merge("HSV",(Image.fromarray(h2),Image.fromarray(s2),v)).convert("RGB"); o.putalpha(a); return o
BODY={k:Image.open(f"body_{n}.png").convert("RGBA") for k,n in dict(jacob="cshep",jfine="cr2",laban="cg1",w="cm",goat="cr5").items()}
_g=BODY["goat"]; _a=_g.getchannel(3); _r=_g.convert("RGB").point(lambda v:int(255*(v/255)**.62)); _r.putalpha(_a); BODY["goat"]=_r
BODY["rachel"]=hue(hue(BODY["w"],100,1.35,"blue"),20,.55,"red"); BODY["leah"]=hue(hue(BODY["w"],-25,1.2,"blue"),18,.45,"red")
# neck point (fraction of body w,h) and head size vs body height
NECK=dict(jacob=(.655,.135),jfine=(.40,.135),laban=(.47,.185),rachel=(.46,.17),leah=(.46,.17))
HEAD=dict(jacob="jacob",jfine="jacob",laban="laban",rachel="rachel",leah="leah")
CHIN=dict(jacob=.80,laban=.80,rachel=.76,leah=.76)
@lru_cache(300)
def head_im(n,h): im=Image.open(f"heads/{n}.png"); return im.resize((int(h*.9),int(h)),Image.LANCZOS)
@lru_cache(120)
def body_im(k,h,flip): im=BODY[k]; im=im.resize((int(im.width*h/im.height),int(h)),Image.LANCZOS); return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
def loud(b,t):
    i=int((t-b["t"])*30); return b["env"][i] if 0<=i<len(b["env"]) else 0
def puppet(cv,k,x,y,h,t,eyes="norm",mouth="smile",talk=None,flip=False,tilt=0,hop=0,scale=1,hs=.52,tear=False,shadow=True,seed=0,headtilt=None):
    """x,y = feet centre; h = body height"""
    if scale<=.02: return
    h=int(h*scale/4)*4; y=y-abs(math.sin(hop*math.pi))*46*scale if hop else y
    bi=body_im(k,h,flip); nx,ny=NECK[k]; nx=1-nx if flip else nx
    who=HEAD[k]; 
    if talk is not None: a=loud(talk,t); mouth="open" if a>.2 else "mid" if a>.09 else ("smile" if mouth=="open" else mouth)
    if eyes in("norm","side","sad") and (t*1.0+seed*1.37)%3.1<.13 and not tear: eyes="blink"
    hh=int(h*hs/4)*4; hi=head_im(f"{who}_{eyes}_{mouth}{'_t' if tear else ''}",hh)
    pad=int(h*.45); L=Image.new("RGBA",(bi.width+2*pad,h+pad+20)); L.alpha_composite(bi,(pad,pad))
    ht=headtilt if headtilt is not None else 3.2*math.sin(t*2.6+seed)
    hr=hi.rotate(ht,resample=Image.BICUBIC,center=(hi.width/2,hi.height*CHIN[who]))
    L.alpha_composite(hr,(int(pad+nx*bi.width-hi.width/2),max(0,int(pad+ny*h-hi.height*CHIN[who]))))
    if tilt: L=L.rotate(tilt,resample=Image.BICUBIC,center=(L.width/2,L.height-10))
    px,py=int(x-pad-bi.width/2),int(y-h-pad)
    if shadow:
        sh=Image.new("L",(bi.width,60)); ImageDraw.Draw(sh).ellipse((bi.width*.12,12,bi.width*.88,48),fill=130); sh=sh.filter(ImageFilter.GaussianBlur(9)); cv.paste((0,0,0),(int(x-bi.width/2),int(y-34)),sh)
    cv.paste(L,(px,py),L)
def goat(cv,x,y,h,t,look=0,scale=1,flip=False,chew=True,tilt=0):
    if scale<=.02: return
    h=int(h*scale); im=BODY["goat"]; im=im.resize((int(im.width*h/im.height),h),Image.LANCZOS).copy(); d=ImageDraw.Draw(im); w=im.width
    # googly eyes
    for ex,ey,r in((.865,.10,.062),(.955,.105,.052)):
        r=r*h; cx,cy=ex*w,ey*h; d.ellipse((cx-r,cy-r,cx+r,cy+r),fill="white",outline=(27,18,16),width=max(3,int(r*.2))); px=cx+r*.38*math.cos(look); py=cy+r*.38*math.sin(look); q=r*.42; d.ellipse((px-q,py-q,px+q,py+q),fill=(27,18,16))
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    if tilt: im=im.rotate(tilt,resample=Image.BICUBIC,expand=True)
    cv.paste(im,(int(x-im.width/2),int(y-im.height)),im)
# ---------- backgrounds (public-domain paintings)
def mkbg(n,box=None,br=1.0,warm=None,blur=2.2):
    im=Image.open(G+f"im/{n}.jpg").convert("RGB")
    if box: im=im.crop([int(v*(im.width if i%2==0 else im.height)) for i,v in enumerate(box)])
    r=max((W*1.12)/im.width,(H*1.12)/im.height); im=im.resize((int(im.width*r),int(im.height*r)),Image.LANCZOS); x=(im.width-int(W*1.12))//2; y=(im.height-int(H*1.12))//2; im=im.crop((x,y,x+int(W*1.12),y+int(H*1.12))).filter(ImageFilter.GaussianBlur(blur))
    im=ImageEnhance.Brightness(im).enhance(br)
    if warm: im=Image.blend(im,Image.new("RGB",im.size,warm[0]),warm[1])
    return im
BG=dict(road=mkbg("newengland",(0,.0,.9,1),1.15),well=mkbg("shower",(0,0,.62,1),1.12),house=mkbg("turn",(.1,0,.75,1),1.08),field=mkbg("poppy",(.3,0,.75,1),1.08),night=mkbg("moonrise",(0,.05,1,1),.8,((20,20,70),.25)),feast=mkbg("moonrise",(0,.05,1,1),1.05,((190,90,20),.18)),dawn=mkbg("lark",(0,.12,.34,.5),1.3),gold=mkbg("newengland",(.05,.2,1,1),1.3,((255,190,90),.12)))
def bg(n,t,dx=0): im=BG[n]; mx,my=im.width-W,im.height-H; return im.crop((int(mx*(.5+.45*math.sin(t*.22+dx))),int(my*.5),int(mx*(.5+.45*math.sin(t*.22+dx)))+W,int(my*.5)+H))
# ---------- text
def pill(cv,txt,u,y=250,col=(12,12,16)):
    s=pop(u/.25)
    if s<=0: return
    f=F(74*s if s>.1 else 8); d=ImageDraw.Draw(cv,"RGBA"); w=d.textlength(txt,font=f); d.rounded_rectangle((W/2-w/2-44,y-62*s,W/2+w/2+44,y+62*s),30,fill=col+(215,)); d.text((W/2,y),txt,font=f,fill=YEL,anchor="mm")
def big(cv,txt,y,size,u,fill=(255,255,255),rot=0):
    s=pop(u/.22)
    if s<=.05: return
    L=Image.new("RGBA",(W,int(size*1.8))); ImageDraw.Draw(L).text((W/2,L.height/2),txt,font=F(size*s),fill=fill,anchor="mm",stroke_width=int(13*s),stroke_fill=(15,10,10)); L=L.rotate(rot,resample=Image.BICUBIC) if rot else L; cv.paste(L,(0,int(y-L.height/2)),L)
def chunks(tx):
    o,c=[],[]
    for w in tx.split():
        c.append(w)
        if len(c)>=3 or len(" ".join(c))>=13 or w[-1] in ".,?!": o.append(" ".join(c)); c=[]
    if c:o.append(" ".join(c))
    return o
CAPS=[]
for b in B:
    cs=chunks(b["text"]); wt=[len(c)+3+(4 if c[-1] in ".,?!" else 0) for c in cs]; a=b["t"]
    for c,w in zip(cs,wt): e=a+(b["end"]-b["t"])*w/sum(wt); CAPS.append((a,e,c,b)); a=e
def caption(cv,t):
    cur=[c for c in CAPS if c[0]-.03<=t<c[1]+.10]
    if not cur: return
    a,e,tx,b=cur[-1]; col=YEL if b["quote"] else {"n":(255,255,255),"jacob":(255,214,190),"laban":(190,220,255)}[b["who"]]; s=.86+.14*clamp((t-a+.03)/.08); size=96
    while F(size).getlength(tx)>960: size-=4
    d=ImageDraw.Draw(cv); d.text((W/2,1440),tx,font=F(size*s),fill=col,anchor="mm",stroke_width=12,stroke_fill=(15,10,10))
    if b["quote"] and b["sc"]!="leah" or b["sc"]=="leah": 
        r={"deal":"Genesis 29:18","years3":"Genesis 29:20","leah":"Genesis 29:25","mad":"Genesis 29:25","custom":"Genesis 29:26","saw":"Genesis 29:31"}.get(b["sc"])
        if r: d.text((W/2,1530),r,font=F(40,700),fill=YEL,anchor="mm",stroke_width=6,stroke_fill=(15,10,10))
# ---------- scenes
GY=1690
st=lambda n:T[n]["t"]
def flash(cv,u): return Image.blend(cv,Image.new("RGB",cv.size,(255,255,255)),clamp(1-u/.22)*.9) if 0<=u<.22 else cv
def heart(cv,x,y,s,a=1):
    d=ImageDraw.Draw(cv); p=[(x+s*16*math.sin(q)**3/16,y-s*(13*math.cos(q)-5*math.cos(2*q)-2*math.cos(3*q)-math.cos(4*q))/16) for q in np.linspace(0,2*math.pi,40)]; d.polygon(p,fill=(232,54,79)); d.line(p+[p[0]],fill=(27,18,16),width=7)
def scene(t):
    cur=[b for b in B if b["t"]-.12<=t]; b=cur[-1] if cur else B[0]; n=b["sc"]; u=t-b["t"]+.12; tb=t-b["t"]
    w=T
    if n in("rhyme1","rhyme2"):
        cv=bg("road",t); u0=t; d2=t-st("rhyme2")
        if n=="rhyme1":
            puppet(cv,"rachel",790,GY-20,960,t,"side" ,"smile",flip=True,scale=pop((u0-.45)/.3),seed=2)
            puppet(cv,"jacob",330,GY,1000,t,"heart" if u0>.9 else "norm","grin",scale=1,hop=clamp((u0-1.6)/.35),seed=1)
        else:
            puppet(cv,"leah",790,GY-20,960,t,"norm","smile",flip=True,scale=pop((d2-.15)/.28),seed=3)
            puppet(cv,"jacob",330,GY,1000,t,"wide" if d2>.55 else "heart","gasp" if d2>.55 else "grin",tilt=-7*clamp((d2-.55)/.15),seed=1,headtilt=-6 if d2>.55 else None)
        goat(cv,540,GY+90,300,t,look=t*2.2,scale=pop((u0-.2)/.3))
        return cv
    if n=="jacob":
        cv=bg("road",t,1); x=330+0*u; run=clamp((tb-(T["jacob"]["end"]-T["jacob"]["t"])+.55)/1.2)
        puppet(cv,"jacob",540+run*900,GY,1120,t,"side" if run<=0 else "wide","grin" if run<=0 else "gasp",tilt=-9*clamp(run*5)+(math.sin(t*26)*4 if run>0 else 0),hop=(t*4)%1 if run>0 else 0,seed=1)
        goat(cv,190,GY+70,330,t,look=0 if run>0 else -1.2); pill(cv,"JACOB",tb-.1)
        return cv
    if n in("well","well2","well3"):
        cv=bg("well",t); k=t-st("well2"); roll=clamp((k-.7)/1.3)
        puppet(cv,"rachel",815,GY-10,930,t,"side" if k<1.6 else "norm","smile",flip=True,scale=pop((t-st("well")-1.0)/.3),seed=2,hop=clamp((k-3.4)/.3) if k>3.4 else 0)
        cry=t>st("well3")-.75
        # well + stone
        d=ImageDraw.Draw(cv); d.ellipse((330,GY-40,640,GY+70),fill=(60,48,40),outline=(27,18,16),width=10); d.ellipse((370,GY-24,600,GY+44),fill=(18,14,20))
        sx=485-roll*400; r=115; ang=-roll*200
        s=Image.new("RGBA",(260,260)); sd=ImageDraw.Draw(s); sd.ellipse((15,15,245,245),fill=(150,140,128,255),outline=(27,18,16,255),width=11); [sd.line(p,fill=(100,92,84,255),width=8) for p in[(70,90,110,70),(150,170,190,150),(90,180,120,190)]]; s=s.rotate(-ang,resample=Image.BICUBIC); 
        jx=250 if roll<=0 else 250+roll*60
        eyes="heart" if t>st("well")+1.4 and roll<=0 else("norm" if not cry else "wide")
        puppet(cv,"jacob",jx,GY,1000,t,eyes,"grin" if not cry else "gasp",tilt=6*math.sin(roll*math.pi),seed=1)
        if cry: 
            for i in range(9):
                q=((t*1.5+i/9)%1); sgn=-1 if i%2 else 1; x0=jx+65+sgn*(70+q*210); y0=930+q*q*420; d.ellipse((x0-15,y0-22,x0+15,y0+22),fill=(111,195,242),outline=(27,18,16),width=5)
        cv.paste(s,(int(sx-130),int(GY-150)),s)
        if t>st("well")+1.35: pill(cv,"RACHEL",t-st("well")-1.35)
        if n=="well3": big(cv,"OUT LOUD.",420,130,tb,(111,195,242),-4)
        for i in range(3):
            q=(t*.7+i/3)%1
            if roll<=0 and t>st("well")+1.5: heart(cv,330+i*60+math.sin(t*3+i)*20,700-q*260,40+10*i)
        return cv
    if n in("laban","deal"):
        cv=bg("house",t); e=clamp((t-st("laban"))/.45); e=1-(1-e)**3
        puppet(cv,"laban",1500-e*750,GY,1130,t,"side" if n=="laban" and tb>2 else "norm","grin" if n=="deal" else "smile",flip=True,seed=4,hop=e if e<1 else 0)
        puppet(cv,"jacob",300,GY,1000,t,"heart" if n=="deal" else "norm","smile",talk=w["deal"] if n=="deal" else None,seed=1)
        goat(cv,560,GY+100,250,t,look=math.pi if n=="deal" else 0)
        if n=="laban": pill(cv,"LABAN",tb-.35)
        return cv
    if n in("years","years2","years3"):
        cv=bg("field",t); k=t-st("years"); tot=w["years3"]["end"]-st("years"); y=min(7,1+int(k/(tot*.72)*7)); 
        puppet(cv,"rachel",850,GY-30,760,t,"norm","smile",flip=True,seed=2)
        puppet(cv,"jacob",360,GY,1020,t,"heart","grin",tilt=7*math.sin(t*9),hop=(t*2.2)%1,seed=1)
        for i in range(y): goat(cv,120+i*140,GY+120-(i%2)*36,190,t+i,look=t*3+i,scale=1)
        big(cv,f"YEAR {y}",330,170,k-(y-1)*tot*.72/7+ .02,YEL,-3)
        return cv
    if n=="feast":
        cv=bg("feast",t); br=clamp((tb-3.0)/.7); br=1-(1-br)**3
        if tb>1.9: cv=Image.blend(cv,Image.new("RGB",cv.size,(12,12,40)),.55*clamp((tb-1.9)/.5))
        puppet(cv,"laban",1330-br*450,GY-40,1060,t,"side","grin",flip=True,seed=4)
        puppet(cv,"jfine",280,GY,1020,t,"heart","grin",hop=(t*1.9)%1 if tb<1.9 else 0,seed=1)
        # veiled bride: whole head covered
        x=1080-br*480
        if br>0:
            puppet(cv,"leah",x,GY+10,880,t,"norm","flat",flip=True,headtilt=0)
            v=Image.new("RGBA",(520,640)); vd=ImageDraw.Draw(v); vd.polygon([(260,14),(420,90),(480,330),(510,610),(420,585),(330,622),(250,588),(160,622),(80,585),(10,610),(40,330),(100,90)],fill=(247,240,232,255)); vd.line([(260,14),(420,90),(480,330),(510,610),(420,585),(330,622),(250,588),(160,622),(80,585),(10,610),(40,330),(100,90),(260,14)],fill=(27,18,16,255),width=12,joint="curve"); vd.line((190,120,150,540),fill=(205,196,186,255),width=8); vd.line((330,120,380,540),fill=(205,196,186,255),width=8)
            cv.paste(v,(int(x-240),GY-1140),v); big(cv,"?",int(GY-830),190,tb-3.6,YEL)
        if tb<2: pill(cv,"THE WEDDING",tb-.7)
        return cv
    if n=="morning":
        return Image.blend(bg("night",t),Image.new("RGB",(W,H),(6,6,20)),.6)
    if n in("leah","mad"):
        cv=bg("dawn",t); k=t-st("leah")
        z=1+.05*clamp(k/2.5)
        puppet(cv,"leah",770,GY-20,1040,t,"wide" if n=="mad" else "norm","flat" if n=="mad" else "smile",flip=True,seed=3,hop=clamp(k/.3) if n=="leah" else 0)
        sh=math.sin(t*50)*7 if .9<k<1.6 else 0
        puppet(cv,"jfine",300+sh,GY,1080,t,"wide" if n=="leah" else "sad","gasp" if n=="leah" else "frown",talk=w["mad"] if n=="mad" else None,tilt=-6 if n=="leah" and k>.9 else 0,seed=1,hs=.52+(.06 if n=="leah" and k>.9 else 0))
        goat(cv,560,GY+110,260,t,look=-1.57+math.sin(t*6))
        if k>1.25 and n=="leah": big(cv,"LEAH!",330,210,k-1.25,(255,255,255),-5)
        return flash(cv,k)
    if n=="irony":
        cv=bg("dawn",t,2); puppet(cv,"jfine",540,GY,1240,t,"flat" if tb>2.2 else "side","flat",seed=1,headtilt=-4*clamp((tb-2.2)/.3)); goat(cv,900,GY+90,330,t,look=math.pi,flip=True); 
        return cv
    if n in("custom","custom2"):
        cv=bg("house",t,2); puppet(cv,"laban",720,GY,1180,t,"up" if False else ("side" if n=="custom" else "norm"),"smile" if n=="custom" else "grin",talk=w["custom"] if n=="custom" else None,flip=True,seed=4)
        puppet(cv,"jfine",230,GY+20,960,t,"flat" if n=="custom2" else "sad","flat" if n=="custom2" else "frown",seed=1); goat(cv,480,GY+110,240,t,look=0 if n=="custom" else math.pi)
        return cv
    if n in("again","again2"):
        cv=bg("field",t,3); k=t-st("again2")
        puppet(cv,"rachel",840,GY-30,820,t,"norm","smile",flip=True,seed=2)
        puppet(cv,"jacob",350,GY,1040,t,"flat" if k>0 else "heart","flat" if k>0 else "grin",seed=1)
        if k>0:
            y=min(14,8+int(k/.17)); big(cv,f"YEAR {y}",330,170,.3,YEL,-3)
            for i in range(7): goat(cv,120+i*140,GY+120-(i%2)*36,190,t,look=t*3+i,scale=pop((k-i*.12)/.2))
        return cv
    if n in("skip","sad","saw"):
        cv=bg("night",t); k=t-st("saw"); s0=clamp((t-st("skip")-1.6)/.8)
        if n=="skip": 
            puppet(cv,"rachel",880,GY-60,700,t,"heart","smile",flip=True,seed=2); puppet(cv,"jacob",640,GY-60,760,t,"heart","grin",seed=1)
        puppet(cv,"leah",300+(240 if n!="skip" else 0),GY,1060,t,"up" if n=="saw" and k>1.2 else "sad","flat" if n=="saw" and k>1.2 else "frown",tear=not(n=="saw" and k>1.2) ,seed=3,headtilt=(-7 if not(n=="saw" and k>1.2) else 5))
        if n=="saw":   # light from above
            a=clamp(k/1.0)*.5; ov=Image.new("L",(W,H)); ImageDraw.Draw(ov).polygon([(430,0),(650,0),(960,H),(120,H)],fill=int(255*a)); ov=ov.resize((270,480)).filter(ImageFilter.GaussianBlur(16)).resize((W,H)); cv.paste((255,232,170),(0,0,W,H),ov)
            puppet(cv,"leah",540,GY,1060,t,"up" if k>1.2 else "sad","flat" if k>1.2 else "frown",tear=k<=1.2,seed=3,headtilt=5 if k>1.2 else -7,shadow=False)
        goat(cv,880 if n!="skip" else 560,GY+100,280,t,look=math.pi,flip=n!="skip")
        if n=="skip": pill(cv,"LEAH",tb-2.0)
        return cv
    if n in("sons","judah"):
        cv=bg("gold",t); k=t-st("sons"); puppet(cv,"leah",540,GY,1100,t,"norm" if k<2.6 else "wide","smile" if k<2.8 else "grin",seed=3)
        for i,(nm,at) in enumerate((("REUBEN",.5),("SIMEON",1.3),("LEVI",2.1),("JUDAH",3.0+1.0))):
            s=pop((k-at)/.25)
            if s>.05: d=ImageDraw.Draw(cv); x,y=(200,880,200,880)[i],(560,560,760,760)[i]; col=YEL if i==3 else (255,255,255); f=F(62*s); wd=f.getlength(nm); d.rounded_rectangle((x-wd/2-26,y-50*s,x+wd/2+26,y+50*s),24,fill=(12,12,16)); d.text((x,y),nm,font=f,fill=col,anchor="mm")
        goat(cv,190,GY+90,300,t,look=0)
        return cv
    if n=="line":
        cv=bg("gold",t,1); k=tb; puppet(cv,"leah",300,GY,900,t,"up","grin" if k>3.6 else "smile",seed=3)
        for i,(nm,at) in enumerate((("LEAH",.05),("JUDAH",.5),("DAVID",1.7),("JESUS",3.9))):
            s=pop((k-at)/.28); y=1210-i*265; x=560+i*90
            if i and k>at: d=ImageDraw.Draw(cv); d.line((x-90,y+265-70,x-14,y+72),fill=(27,18,16),width=22); d.line((x-90,y+265-70,x-14,y+72),fill=YEL,width=11)
            if s>.05: d=ImageDraw.Draw(cv); f=F((112 if i==3 else 80)*s); wd=f.getlength(nm); d.rounded_rectangle((x-wd/2-34,y-70*s,x+wd/2+34,y+70*s),30,fill=(12,12,16) if i<3 else (255,226,74),outline=(27,18,16),width=8); d.text((x,y),nm,font=f,fill=YEL if i<3 else (27,18,16),anchor="mm")
        return cv
    # end
    cv=bg("gold",t,2); k=t-st("end2")
    if n=="end1": puppet(cv,"leah",540,GY,1160,t,"norm","grin" if tb>1.1 else "smile",seed=3,hop=clamp((tb-1.1)/.3)); goat(cv,880,GY+90,300,t,look=math.pi,flip=True); return cv
    puppet(cv,"rachel",880,GY-90,760,t,"side","smile",flip=True,seed=2); puppet(cv,"jacob",205,GY-90,800,t,"heart" if k<2.4 else "norm","grin",seed=1)
    puppet(cv,"leah",540,GY,1060 if k>2.4 else 900,t,"norm" if k<4 else "blink","grin" if k>2.4 else "smile",seed=3,hop=clamp((k-2.4)/.3)); goat(cv,820,GY+110,230,t,look=t*3)
    return cv
def frame(t):
    cv=scene(t); caption(cv,t)
    d=ImageDraw.Draw(cv); d.text((W/2,1810),"@godnofilter",font=F(30,700),fill=(255,255,255),anchor="mm",stroke_width=3,stroke_fill=(0,0,0))
    return cv
if __name__=="__main__":
    if "--frames" in sys.argv:
        for x in sys.argv[-1].split(","): frame(float(x)).save(f"chk_{float(x):05.1f}.jpg",quality=88)
    elif "--chunk" in sys.argv:
        c,k=int(sys.argv[-2]),int(sys.argv[-1]); N=int(DUR*FPS); a,b=N*c//k,N*(c+1)//k
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",f"part{c}.mp4"],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); assert p.wait()==0; os.replace(f"part{c}.mp4",f"seg{c}.mp4"); print("ok",c)
