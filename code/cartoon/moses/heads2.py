import sys,subprocess; sys.path.insert(0,"/home/claude/gnf/jl")
import heads as h
from heads import *
def head2(who,eyes,m,br):
    if who=="moses":
        sk,hc="#d9a074","#ece7dd"
        back=curls([(222,360,80),(678,360,80),(205,450,66),(695,450,66)],hc)
        cloth=f'<path d="M150 560 C96 220 250 70 450 70 C650 70 804 220 750 560 C742 660 760 760 790 830 L664 800 C700 600 690 420 640 330 Q450 220 260 330 C210 420 200 600 236 800 L110 830 C140 760 158 660 150 560Z" fill="#b5793f" {O}/><path d="M200 250 Q450 60 700 250 M176 350 Q200 280 240 250 M724 350 Q700 280 660 250" fill="none" stroke="#f3dcae" stroke-width="20"/><path d="M222 330 Q450 200 678 330 L684 384 Q450 262 216 384Z" fill="#6d3f22" {O}/>'
        beard=f'<path d="M198 510 C170 760 250 960 450 998 C650 960 730 760 702 510 C660 604 604 606 562 592 Q450 552 338 592 C296 606 240 604 198 510Z" fill="{hc}" {O}/><path d="M340 760 Q350 870 400 940 M450 780 V960 M560 760 Q550 870 500 940" fill="none" stroke="#a9a294" stroke-width="10" stroke-linecap="round"/>'
        s=back+ears(sk)+face(sk,246,300)+beard+f'<ellipse cx="450" cy="672" rx="122" ry="66" fill="{sk}"/>'+cloth+nose("l").replace("#d99a6c",sk)+f'<path d="M450 626 C392 600 330 610 306 660 C356 656 412 664 450 646 C488 664 544 656 594 660 C570 610 508 600 450 626Z" fill="{hc}" {O}/>'
        el,er,ey,by,my,bc,w=344,556,470,382,686,hc,42
    if who=="aaron":
        sk,hc="#cf9568","#6b5a4c"
        beard=f'<path d="M204 520 C214 690 300 830 450 836 C600 830 686 690 696 520 C660 600 610 604 566 590 Q450 540 334 590 C290 604 240 600 204 520Z" fill="{hc}" {O}/>'
        tur=f'<path d="M180 380 C130 170 320 90 450 90 C580 90 770 170 720 380 Q450 270 180 380Z" fill="#f4ead6" {O}/><path d="M210 300 Q430 140 660 150 M200 355 Q470 215 722 262" fill="none" stroke="#cdbb95" stroke-width="16"/>'
        s=ears(sk)+face(sk)+beard+f'<ellipse cx="450" cy="664" rx="126" ry="70" fill="{sk}"/>'+tur+nose("j"); el,er,ey,by,my,bc,w=342,558,466,376,650,hc,34
    if who=="pharaoh":
        sk,hc="#c98a58","#1c1512"
        nem=f'<path d="M150 470 C90 180 280 70 450 70 C620 70 810 180 750 470 C780 640 830 780 850 930 L640 930 C690 700 690 460 640 330 Q450 250 260 330 C210 460 210 700 260 930 L50 930 C70 780 120 640 150 470Z" fill="#2f63b0" {O}/>'+"".join(f'<path d="{p}" fill="none" stroke="#f3c53c" stroke-width="24"/>' for p in("M170 330 Q450 90 730 330","M250 190 Q450 90 650 190","M126 560 L214 540","M106 680 L222 660","M84 800 L236 780","M774 560 L686 540","M794 680 L678 660","M816 800 L664 780"))+f'<path d="M236 340 Q450 230 664 340 L668 388 Q450 282 232 388Z" fill="#f3c53c" {O}/><path d="M450 300 C400 250 420 180 450 160 C480 180 500 250 450 300Z" fill="#3fa06a" {O}/>'
        s=ears(sk)+nem+face(sk,232,290).replace(O,O)+f'<path d="M236 340 Q450 230 664 340 L668 388 Q450 282 232 388Z" fill="#f3c53c" {O}/><path d="M450 300 C400 250 420 180 450 160 C480 180 500 250 450 300Z" fill="#3fa06a" {O}/>'+nose("j")+f'<path d="M418 780 L482 780 L470 940 Q450 962 430 940Z" fill="#2f63b0" {O}/><path d="M424 830 H476 M428 880 H472" stroke="#f3c53c" stroke-width="16"/>'
        el,er,ey,by,my,bc,w=346,554,474,386,650,hc,22
    s+=eye(el,ey,eyes).replace("SKIN",sk)+eye(er,ey,eyes).replace("SKIN",sk)+brow(el,by,br,bc,w)+brow(er,by,br,bc,w)+mouth(m,my)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="1000" viewBox="0 0 900 1000">{s}</svg>'
W={"moses":[("norm","n"),("blink","n"),("wide","up"),("side","up"),("sad","sad"),("flat","n"),("up","up")],"aaron":[("norm","n"),("blink","n"),("side","up")],"pharaoh":[("norm","angry"),("blink","angry"),("wide","up"),("flat","n"),("side","angry")]}
for who,L in W.items():
    for e,b in L:
        for m in MOUTHS: subprocess.run(["rsvg-convert","-o",f"heads/{who}_{e}_{m}.png"],input=head2(who,e,m,b).encode(),check=True)
print("heads ok")
