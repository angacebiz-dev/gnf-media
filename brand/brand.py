from PIL import Image, ImageDraw, ImageFont, ImageFilter
M="/home/claude/gnf/fonts/fontsource-montserrat-5.3.0/package/files/"
BL=M+"montserrat-latin-900-normal.woff"; B7=M+"montserrat-latin-700-normal.woff"
Y=(250,212,92); W=(255,255,255)
bg=Image.open('/mnt/user-data/uploads/CGNF/ComfyUI_windows_portable/ComfyUI/output/gnf_brand/banner_00003_.png').convert('RGB')
def cover(w,h,cy=0.5):
    s=max(w/bg.width,h/bg.height); im=bg.resize((round(bg.width*s),round(bg.height*s)),Image.LANCZOS)
    x=(im.width-w)//2; y=int((im.height-h)*cy); return im.crop((x,y,x+w,y+h))
def text(d,xy,t,size,fill,font=BL,stroke=None,anchor='mm'):
    f=ImageFont.truetype(font,size); sw=stroke if stroke is not None else max(2,size//14)
    d.text(xy,t,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=(0,0,0))
    return f
def shade(im,box,alpha=110,blur=60):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle(box,radius=40,fill=alpha); m=m.filter(ImageFilter.GaussianBlur(blur))
    return Image.composite(Image.new('RGB',im.size,(0,0,0)),im,m)
def lockup(im,cx,cy,size,tag=True,tagsize=None):
    d=ImageDraw.Draw(im); f=ImageFont.truetype(BL,size)
    w1=d.textlength("GOD NO ",font=f); w2=d.textlength("FILTER",font=f); x0=cx-(w1+w2)/2
    sw=max(3,size//14)
    d.text((x0,cy),"GOD NO ",font=f,fill=W,anchor='lm',stroke_width=sw,stroke_fill=(0,0,0))
    d.text((x0+w1,cy),"FILTER",font=f,fill=Y,anchor='lm',stroke_width=sw,stroke_fill=(0,0,0))
    if tag:
        ts=tagsize or int(size*0.33)
        text(d,(cx,cy+size*0.95),"Bible stories. Real history. Real hope.",ts,W,font=B7,stroke=max(2,ts//10))
# YouTube 2560x1440, safe area 1546x423 centered (y 508-931)
yt=cover(2560,1440,0.55); yt=shade(yt,(507,520,2053,920),100,70); lockup(yt,1280,670,170,True,58); yt.save('gnf_banner_youtube.jpg',quality=93)
# Facebook cover 1640x624 (mobile shows center ~1230x624 crop / 640x360 scaled)
fb=cover(1640,624,0.6); fb=shade(fb,(300,140,1340,500),100,60); lockup(fb,820,280,120,True,44); fb.save('gnf_cover_facebook.jpg',quality=93)
# preview: YT as it shows on desktop (center 2560x423) and TV-safe; FB mobile crop
p=Image.new('RGB',(1640,1100),(30,30,30)); p.paste(yt.crop((0,508,2560,931)).resize((1640,271)),(0,0)); p.paste(fb,(0,300))
p.paste(fb.crop((205,0,1435,624)).resize((615,312)),(0,940-14) if False else (1025,940-150))
p.save('/tmp/brand_preview.jpg',quality=85)
print('ok')
