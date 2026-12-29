import cv2,numpy as np,sys
from PIL import Image
for n in sys.argv[1:]:
    im=cv2.imread(f"../im/{n}.jpg"); r=1100/im.shape[0]; im=cv2.resize(im,None,fx=r,fy=r,interpolation=cv2.INTER_AREA); h,w=im.shape[:2]
    # first guess: far from the grey vertical backdrop (its colour per row taken from the borders)
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(np.float32)
    bgL=np.concatenate([lab[:,:12],lab[:,-12:]],1).mean(1,keepdims=True); d=np.abs(lab-bgL); chroma=np.hypot(d[...,1],d[...,2])
    m=np.full((h,w),cv2.GC_PR_BGD,np.uint8); m[(chroma>7)|(d[...,0]>38)]=cv2.GC_PR_FGD; m[chroma>16]=cv2.GC_FGD
    m[:,:int(.04*w)]=0; m[:,int(.96*w):]=0; m[:int(.05*h)]=0; m[int(.97*h):]=0
    b=np.zeros((1,65));f=np.zeros((1,65)); cv2.grabCut(im,m,None,b,f,6,cv2.GC_INIT_WITH_MASK)
    a=np.where((m==1)|(m==3),255,0).astype(np.uint8)
    k,l,s,_=cv2.connectedComponentsWithStats(a); keep=1+np.argmax(s[1:,4]); a=np.where(l==keep,255,0).astype(np.uint8)
    a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); a=cv2.erode(a,np.ones((3,3),np.uint8)); a=cv2.GaussianBlur(a,(3,3),0)
    o=np.dstack([cv2.convertScaleAbs(im,alpha=1.25,beta=8),a]); ys,xs=np.where(a>40); o=o[ys.min():ys.max()+1,xs.min():xs.max()+1]
    cv2.imwrite(f"body_{n}.png",o); print(n,o.shape)
