# foto del catalogo -> misma foto sin los textos (el frasco no se toca)
import cv2,numpy as np
from rembg import remove,new_session
a=cv2.imread('../probioticos.jpg');g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
al=remove(a,session=new_session('isnet-general-use'),only_mask=True)
bot=np.zeros_like(al);bot[205:650,150:392]=al[205:650,150:392]
h=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,np.ones((17,17),np.uint8));m=np.zeros_like(g)
for x0,y0,x1,y1 in [(20,50,510,170),(10,225,170,425),(370,225,535,395)]: m[y0:y1,x0:x1]=(h[y0:y1,x0:x1]>12)*255
m=cv2.dilate(m,np.ones((11,11),np.uint8))
full=cv2.bitwise_or(m,cv2.dilate((bot>20).astype(np.uint8)*255,np.ones((9,9),np.uint8)))
bg=cv2.inpaint(a,full,6,cv2.INPAINT_TELEA);bl=cv2.GaussianBlur(bg,(0,0),8)
k=cv2.GaussianBlur(cv2.dilate(m,np.ones((7,7),np.uint8)),(0,0),4)
k=(k.astype(np.float32)/255*(1-bot.astype(np.float32)/255))[...,None]
r=(a*(1-k)+bl*k).astype(np.uint8)[:690]
r=cv2.resize(r,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);r=cv2.addWeighted(r,1.5,cv2.GaussianBlur(r,(0,0),2),-.5,0)
cv2.imwrite('foto.jpg',r,[1,94])
