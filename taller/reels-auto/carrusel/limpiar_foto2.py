import cv2,numpy as np,sys
from rembg import remove,new_session
S=new_session('isnet-general-use')
def go(src,dst,text,full,frasco):
    a=cv2.imread(src);g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY);H,W=g.shape
    al=remove(a,session=S,only_mask=True);bot=np.zeros_like(al)
    for x0,y0,x1,y1 in frasco: bot[y0:y1,x0:x1]=al[y0:y1,x0:x1]
    h=np.maximum(cv2.morphologyEx(g,cv2.MORPH_TOPHAT,np.ones((19,19),np.uint8)),cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,np.ones((19,19),np.uint8)))
    m=np.zeros_like(g)
    for b in text: m[b[1]:b[3],b[0]:b[2]]=(h[b[1]:b[3],b[0]:b[2]]>9)*255
    m=cv2.dilate(m,np.ones((13,13),np.uint8))
    for b in full: m[b[1]:b[3],b[0]:b[2]]=255
    b8=(bot>20).astype(np.uint8)*255
    M=cv2.bitwise_or(m,cv2.dilate(b8,np.ones((11,11),np.uint8)))
    # relleno suave: difusion en piramide con solo los pixeles conocidos
    w=(M==0).astype(np.float32);num=a.astype(np.float32)*w[...,None];out=np.zeros_like(num);res=np.ones_like(w)
    for s in (4,8,16,32,64,120):
        N=cv2.GaussianBlur(num,(0,0),s);D=cv2.GaussianBlur(w,(0,0),s);c=np.clip((D-.08)/.25,0,1)*res
        out+=(N/np.maximum(D,1e-4)[...,None])*c[...,None];res-=c
    out+=(N/np.maximum(D,1e-4)[...,None])*res[...,None]
    out=cv2.GaussianBlur(out,(0,0),5)+np.random.default_rng(1).normal(0,1.2,a.shape)
    k=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5),np.uint8)),(0,0),3).astype(np.float32)/255
    k=(k*(1-bot.astype(np.float32)/255))[...,None]
    r=np.clip(a*(1-k)+out*k,0,255).astype(np.uint8);r=cv2.resize(r,(1080,1920),interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(dst,cv2.addWeighted(r,1.4,cv2.GaussianBlur(r,(0,0),2),-.4,0),[1,94])
go('cat_ashwagandha.jpg','fa.jpg',[(20,195,192,585),(180,200,235,280),(338,200,535,365),(425,385,520,460),(368,460,535,645),(40,590,102,648)],[(50,20,490,178),(85,800,455,890),(210,895,330,940)],[(171,362,370,690),(203,300,338,364)])
go('cat_blue-line.jpg','fb.jpg',[(5,395,186,515),(350,535,535,632),(325,105,540,375)],[(300,28,540,100),(85,712,455,792),(90,845,462,912)],[(185,175,355,700)])
from PIL import Image
o=Image.new('RGB',(1100,960))
for i,f in enumerate(('fa.jpg','fb.jpg')): o.paste(Image.open(f).resize((540,960)),(i*560,0))
o.save('limpias.jpg')
