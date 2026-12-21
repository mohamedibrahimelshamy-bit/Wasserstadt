"""The river behind the painted Santa: assets/img/seasons/winter/santa-gone.webp.

The picture is as large as the Christmas photo and empty but for a patch over the painted Santa, filled in
from the water, the bank and the trees around him (the best matching bits of the photo, copied inwards from
the edge). site/santa.js lays it over the photo while he is out flying.

    pip install numpy opencv-python-headless pillow
    python3 _src/santa/photo.py assets/img/hero-winter-1536.webp assets/img/seasons/winter/santa-gone.webp
"""
import sys

import cv2
import numpy as np
from PIL import Image

im=np.array(Image.open(sys.argv[1]).convert('RGB'))[...,::-1].copy()  # 1536 x 1024, BGR
X0,Y0,X1,Y1=880,90,1500,380           # work area
A=im[Y0:Y1,X0:X1].copy()
hsv=cv2.cvtColor(A,cv2.COLOR_BGR2HSV)
b,g,r=[A[...,i].astype(int) for i in range(3)]
box=np.zeros(A.shape[:2],bool); box[164-Y0:292-Y0,1054-X0:1286-X0]=True
warm=((r-b)>8)&box
m=warm.astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((13,13),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(m)
m=np.isin(lab,[i for i in range(1,n) if st[i,4]>60]).astype(np.uint8)
# solid spans of the body (dark parts of Santa, between the legs)
poly=np.array([[1066,186],[1098,178],[1140,170],[1206,172],[1216,190],[1240,190],[1282,196],[1284,268],[1200,276],[1130,290],[1056,262],[1062,206]])-[X0,Y0]
cv2.fillPoly(m,[poly],1)
m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
H,W=m.shape; P=5
img=A.astype(np.float32); hole=m.astype(bool); C=(~hole).astype(np.float32)
# where patches may come from: near the bank and the trees above it, never lit windows
src_ok=(~cv2.dilate(m,np.ones((2*P+1,2*P+1),np.uint8)).astype(bool))
bright=(A.max(2)>150)|((r-b)>25)
src_ok&=cv2.boxFilter(bright.astype(np.float32),-1,(2*P+1,2*P+1))<0.05
src_ok[:P]=src_ok[-P:]=False; src_ok[:,:P]=src_ok[:,-P:]=False
gray=lambda I:cv2.cvtColor(I.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
rng=np.random.default_rng(4)
yy,xx=np.mgrid[0:H,0:W]
while hole.any():
    h8=hole.astype(np.uint8)
    front=np.argwhere((cv2.dilate((~hole).astype(np.uint8),np.ones((3,3),np.uint8))>0)&hole)
    G=gray(img); gx=cv2.Sobel(G,cv2.CV_32F,1,0); gy=cv2.Sobel(G,cv2.CV_32F,0,1)
    kn=~cv2.dilate(h8,np.ones((3,3),np.uint8)).astype(bool); gx=gx*kn; gy=gy*kn
    nx=cv2.Sobel(h8.astype(np.float32),cv2.CV_32F,1,0); ny=cv2.Sobel(h8.astype(np.float32),cv2.CV_32F,0,1)
    best=None
    for y,x in front:
        if not(P<=y<H-P and P<=x<W-P): continue
        s=np.s_[y-P:y+P+1,x-P:x+P+1]
        c=C[s].sum()/(2*P+1)**2
        g2=gx[s]**2+gy[s]**2; k=np.unravel_index(g2.argmax(),g2.shape)
        ix,iy=-gy[s][k],gx[s][k]; nn=np.hypot(nx[y,x],ny[y,x])+1e-6
        d=abs(ix*nx[y,x]+iy*ny[y,x])/nn/255+0.02
        if best is None or c*d>best[0]: best=(c*d,y,x,c)
    _,y,x,c=best
    s=np.s_[y-P:y+P+1,x-P:x+P+1]
    known=(~hole[s]).astype(np.float32)
    T=img[s]*known[...,None]
    D=cv2.matchTemplate(img*1.0,T,cv2.TM_SQDIFF,mask=np.repeat(known[...,None],3,2))
    D=D/known.sum()
    ok=src_ok[P:H-P,P:W-P]
    # stay at the same height relative to the bank (it falls 0.13 per pixel)
    rel=(yy-0.13*xx)[P:H-P,P:W-P]-(y-0.13*x)
    D=D+np.where(ok,0,1e9)+6*np.maximum(0,np.abs(rel)-8)**2/4+rng.random(D.shape)*4
    sy,sx=np.unravel_index(D.argmin(),D.shape); sy+=P; sx+=P
    S=img[sy-P:sy+P+1,sx-P:sx+P+1]; h=hole[s]
    img[s][h]=S[h]; C[s][h]=c*0.98; hole[s]=False
out=img.astype(np.uint8)
# a soft edge, and nothing else in the picture
soft=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),2.2)
full=np.zeros((*im.shape[:2],4),np.uint8)
full[Y0:Y1,X0:X1,:3]=out[...,::-1]
full[Y0:Y1,X0:X1,3]=np.clip(soft*255,0,255).round()
full[full[...,3]==0]=0
Image.fromarray(full).save(sys.argv[2],quality=88,method=6)
