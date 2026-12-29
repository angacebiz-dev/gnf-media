from PIL import Image
C=dict(basket=None,vgapples=None,bibleold=None,anna=(.02,.03,.98,.98),hjonah=(.02,.20,.97,.97),pjonah=(.03,.03,.96,.96),magi1=(.12,.12,.88,.92),magi2=(.36,.02,1,.98),magi4=(.0,.03,.62,.62),
pauljor=(.0,.03,.98,.97),paulsol=(.03,.12,.97,.95),samhon=(0,.05,1,.95),samrij=(0,0,1,.62),peace=None,sheep=(.02,.02,.97,.96),noahcast=(.02,.05,.97,.93),noahcor=(0,0,1,.94),noahrem=(.03,.03,.96,.96),
coin=None,tribute=(.04,.05,.96,.95),mread=None,mvouet=None,mbol=(.03,.03,.97,.96),franklin=(.03,.03,.97,.97),samdec=None,samar1=(0,0,1,.8),wreck2=None,shower=None,moonrise=None,jobsp=(0,0,1,.62),wreck=(.03,.03,.97,.96),stormj=(.01,.01,.99,.99),newengland=None)
for k,b in C.items():
    im=Image.open(f"im/{k}.jpg").convert("RGB")
    if b: im=im.crop((int(b[0]*im.width),int(b[1]*im.height),int(b[2]*im.width),int(b[3]*im.height)))
    if k=="stormj": im=im.point(lambda v:min(255,int((v/255)**.75*255)))
    im.thumbnail((2400,2400)); 
    if im.width<1600: im=im.resize((1600,int(im.height*1600/im.width)),Image.LANCZOS)
    im.save(f"wb/p/{k}.jpg",quality=93)
