"""Original cartoon heads (drawn in code, no AI art) -> heads/<who>_<eyes>_<mouth>.png 900x1000 transparent"""
import asyncio, os, itertools
os.makedirs("heads", exist_ok=True)
O='stroke="#1b1210" stroke-width="13" stroke-linejoin="round" stroke-linecap="round"'
def curls(pts,c): return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" {O}/>' for x,y,r in pts)
def eye(cx,cy,kind,lash=False,s=1):
    if kind=="blink": e=f'<path d="M{cx-58} {cy} Q{cx} {cy+34} {cx+58} {cy}" fill="none" {O}/>'
    elif kind=="heart": e=f'<path transform="translate({cx},{cy}) scale(1.45)" d="M0 42 C-70 -8 -36 -58 0 -24 C36 -58 70 -8 0 42Z" fill="#e8364f" {O}/>'
    else:
        rx,ry,p,dx,dy=(62,72,24,0,4)
        if kind=="wide": rx,ry,p=(76,90,17)
        if kind=="side": dx=28
        if kind=="sad": dy=22
        if kind=="up": dy=-30
        e=f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#fff" {O}/><circle cx="{cx+dx}" cy="{cy+dy}" r="{p}" fill="#1b1210"/><circle cx="{cx+dx+8}" cy="{cy+dy-9}" r="7" fill="#fff"/>'
        if kind=="flat": e+=f'<path d="M{cx-72} {cy-84} H{cx+72} V{cy-10} H{cx-72}Z" fill="SKIN" stroke="none"/><path d="M{cx-66} {cy-10} H{cx+66}" {O}/>'
    if lash: e+=f'<path d="M{cx+(-1 if cx<450 else 1)*58} {cy-36} l{(-1 if cx<450 else 1)*34} -22" {O}/>'
    return e
def brow(cx,cy,kind,c,w=30):
    d={"n":(0,0),"angry":(26,-1),"sad":(-26,1),"up":(0,0)}[kind][0]; s=1 if cx<450 else -1; up=-34 if kind=="up" else 0
    return f'<path d="M{cx-62} {cy+up-(d*s)} L{cx+62} {cy+up+(d*s)}" stroke="#1b1210" stroke-width="{w+14}" stroke-linecap="round"/><path d="M{cx-62} {cy+up-(d*s)} L{cx+62} {cy+up+(d*s)}" stroke="{c}" stroke-width="{w-8}" stroke-linecap="round"/>'
def mouth(k,y=640,x=450):
    if k=="smile": return f'<path d="M{x-90} {y-10} Q{x} {y+85} {x+90} {y-10}" fill="none" {O}/>'
    if k=="frown": return f'<path d="M{x-75} {y+45} Q{x} {y-35} {x+75} {y+45}" fill="none" {O}/>'
    if k=="flat": return f'<path d="M{x-66} {y+12} H{x+66}" fill="none" {O}/>'
    if k=="open": return f'<path d="M{x-80} {y-18} Q{x} {y-34} {x+80} {y-18} Q{x+66} {y+92} {x} {y+92} Q{x-66} {y+92} {x-80} {y-18}Z" fill="#5b1420" {O}/><path d="M{x-62} {y-14} H{x+62} V{y+12} H{x-62}Z" fill="#fff"/><ellipse cx="{x}" cy="{y+70}" rx="38" ry="18" fill="#e2616f"/>'
    if k=="mid": return f'<ellipse cx="{x}" cy="{y+20}" rx="52" ry="34" fill="#5b1420" {O}/>'
    if k=="gasp": return f'<ellipse cx="{x}" cy="{y+40}" rx="62" ry="88" fill="#5b1420" {O}/>'
    if k=="grin": return f'<path d="M{x-110} {y-20} Q{x} {y+20} {x+110} {y-20} Q{x+80} {y+80} {x} {y+80} Q{x-80} {y+80} {x-110} {y-20}Z" fill="#fff" {O}/><path d="M{x-96} {y+26} Q{x} {y+48} {x+96} {y+26}" fill="none" stroke="#1b1210" stroke-width="7"/>'
def face(sk,w=250,h=300,cy=500): return f'<path d="M{450-w} {cy-90} C{450-w} {cy-330} {450+w} {cy-330} {450+w} {cy-90} C{450+w} {cy+150} {450+w*.55} {cy+h} 450 {cy+h} C{450-w*.55} {cy+h} {450-w} {cy+150} {450-w} {cy-90}Z" fill="{sk}" {O}/>'
def ears(sk,w=250): return f'<ellipse cx="{450-w}" cy="490" rx="44" ry="60" fill="{sk}" {O}/><ellipse cx="{450+w}" cy="490" rx="44" ry="60" fill="{sk}" {O}/>'
def nose(kind): return {"j":f'<path d="M438 500 Q400 588 462 584" fill="none" {O}/>',"l":f'<path d="M430 470 Q352 610 450 606 Q520 606 486 560" fill="#d99a6c" {O}/>',"r":f'<path d="M446 520 Q428 572 462 570" fill="none" {O}/>',"e":f'<path d="M440 510 Q412 578 466 574" fill="none" {O}/>'}[kind]
def tears(): return "".join(f'<path d="M{x} 560 C{x-34} 612 {x-26} 652 {x} 652 C{x+26} 652 {x+34} 612 {x} 560Z" fill="#6fc3f2" {O}/>' for x in(300,606))
def head(who,eyes,m,br="n",tear=False):
    if who=="jacob":
        sk,hc="#e2a877","#2c1c16"
        back=curls([(230,330,92),(670,330,92),(300,220,100),(450,170,112),(600,220,100),(205,440,70),(695,440,70)],hc)
        beard=f'<path d="M204 520 C214 700 300 850 450 856 C600 850 686 700 696 520 C660 600 610 604 566 590 Q450 540 334 590 C290 604 240 600 204 520Z" fill="{hc}" {O}/>'
        fr=curls([(330,268,66),(450,236,74),(570,268,66)],hc)+f'<path d="M200 330 Q450 250 700 330 L700 384 Q450 304 200 384Z" fill="#c9502f" {O}/>'
        s=back+ears(sk)+face(sk)+beard+f'<ellipse cx="450" cy="664" rx="126" ry="70" fill="{sk}"/>' + fr+nose("j"); el,er,ey,by,my,bc=340,560,462,366,650,hc
    if who=="laban":
        sk,hc="#d99a6c","#c9c4bb"
        beard=f'<path d="M190 500 C150 760 260 990 450 990 C640 990 750 760 710 500 C670 600 600 610 560 596 Q450 560 340 596 C300 610 230 600 190 500Z" fill="{hc}" {O}/><path d="M330 760 Q340 880 380 930 M450 790 V950 M570 760 Q560 880 520 930" fill="none" stroke="#8d877c" stroke-width="10" stroke-linecap="round"/>'
        tur=f'<path d="M168 372 C120 150 330 60 450 60 C570 60 780 150 732 372 Q450 262 168 372Z" fill="#3a6ea8" {O}/><path d="M200 300 Q420 120 660 120 M190 350 Q470 200 735 250 M300 120 Q480 180 720 330" fill="none" stroke="#f0c94a" stroke-width="22"/><path d="M168 372 C120 150 330 60 450 60 C570 60 780 150 732 372 Q450 262 168 372Z" fill="none" {O}/><circle cx="450" cy="290" r="36" fill="#e8364f" {O}/>'
        s=ears(sk)+face(sk,255,300)+beard+f'<ellipse cx="450" cy="676" rx="118" ry="62" fill="{sk}"/>'+tur+nose("l")+f'<path d="M450 628 C390 600 320 610 296 664 C350 660 410 668 450 648 C490 668 550 660 604 664 C580 610 510 600 450 628Z" fill="{hc}" {O}/>'; el,er,ey,by,my,bc=344,556,470,386,690,hc
    if who in("rachel","leah"):
        sk,hc,sc,sd=("#e8b48a","#3a2219","#d9405e","#f6c55a") if who=="rachel" else ("#e6b189","#8a4322","#2f9c8c","#f2e3b8")
        hair=f'<path d="M180 420 C130 700 160 880 250 930 L330 800 L330 420Z" fill="{hc}" {O}/><path d="M720 420 C770 700 740 880 650 930 L570 800 L570 420Z" fill="{hc}" {O}/>'
        scarf=f'<path d="M150 470 C100 160 300 90 450 90 C600 90 800 160 750 470 C740 400 700 330 640 300 Q450 210 260 300 C200 330 160 400 150 470Z" fill="{sc}" {O}/><path d="M262 292 Q450 200 638 292" fill="none" stroke="{sd}" stroke-width="20"/>'
        fringe=f'<path d="M256 312 Q450 226 644 312 Q610 380 560 330 Q470 400 420 320 Q340 400 256 312Z" fill="{hc}" {O}/>'
        s=hair+face(sk,226,276)+f'<circle cx="286" cy="590" r="38" fill="#e98d7b" opacity=".55"/><circle cx="614" cy="590" r="38" fill="#e98d7b" opacity=".55"/>'+fringe+scarf+nose("r" if who=="rachel" else "e"); el,er,ey,by,my,bc=350,550,474,372,650,hc
    lash=who in("rachel","leah"); w=16 if lash else (44 if who=="laban" else 32)
    s+=eye(el,ey,eyes,lash).replace("SKIN",sk)+eye(er,ey,eyes,lash).replace("SKIN",sk)
    if eyes!="heart" or 1: s+=brow(el,by,br,bc,w)+brow(er,by,br,bc,w)
    s+=mouth(m,my)+(tears() if tear else "")
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="1000" viewBox="0 0 900 1000">{s}</svg>'
WANT={"jacob":[("norm","n"),("blink","n"),("heart","up"),("wide","up"),("side","n"),("sad","angry"),("flat","n")],"laban":[("norm","n"),("blink","n"),("side","up"),("wide","up")],"rachel":[("norm","n"),("blink","n"),("side","up"),("heart","up")],"leah":[("norm","n"),("blink","n"),("sad","sad"),("wide","up"),("up","up")]}
MOUTHS=["smile","open","mid","flat","frown","gasp","grin"]
if __name__=="__main__":
    import subprocess
    for who,L in WANT.items():
        for e,br in L:
            for m in MOUTHS:
                for t in ((0,1) if e=="sad" and who=="leah" else (0,)):
                    subprocess.run(["rsvg-convert","-o",f"heads/{who}_{e}_{m}{'_t' if t else ''}.png"],input=head(who,e,m,br,t).encode(),check=True)
