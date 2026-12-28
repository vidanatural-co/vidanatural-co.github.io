# uso: limpiar.py foto.jpg salida.jpg "x0,y0,x1,y1 ..." "x0,y0,x1,y1(frasco)"  -> foto del catalogo sin textos, 1080x1920; el frasco no se toca
import cv2,numpy as np,sys
from rembg import remove,new_session
a=cv2.imread(sys.argv[1]);g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
al=remove(a,session=new_session('isnet-general-use'),only_mask=True)
fx0,fy0,fx1,fy1=map(int,sys.argv[4].split(','));bot=np.zeros_like(al);bot[fy0:fy1,fx0:fx1]=al[fy0:fy1,fx0:fx1]
h=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,np.ones((17,17),np.uint8));m=np.zeros_like(g)
for b in sys.argv[3].split():
    x0,y0,x1,y1=map(int,b.split(','));m[y0:y1,x0:x1]=(h[y0:y1,x0:x1]>12)*255
m=cv2.dilate(m,np.ones((11,11),np.uint8))
full=cv2.bitwise_or(m,cv2.dilate((bot>20).astype(np.uint8)*255,np.ones((9,9),np.uint8)))
bl=cv2.GaussianBlur(cv2.inpaint(a,full,6,cv2.INPAINT_TELEA),(0,0),8)
k=cv2.GaussianBlur(cv2.dilate(m,np.ones((7,7),np.uint8)),(0,0),4).astype(np.float32)/255
k=(k*(1-bot.astype(np.float32)/255))[...,None]
r=(a*(1-k)+bl*k).astype(np.uint8);r=cv2.resize(r,(1080,1920),interpolation=cv2.INTER_CUBIC)
cv2.imwrite(sys.argv[2],cv2.addWeighted(r,1.5,cv2.GaussianBlur(r,(0,0),2),-.5,0),[1,94])
