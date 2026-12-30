import numpy as np
from PIL import Image,ImageDraw,ImageFilter
O='web/public/tex/'; 
def paper(w,h,c,s): r=np.random.default_rng(s); a=np.ones((h,w,3))*np.array(c)+r.normal(0,3,(h,w,1)); return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def grain(im,s): a=np.asarray(im,float)+np.random.default_rng(s).normal(0,4,(im.height,im.width,1)); return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def poly(d,c,cx,cy,rx,ry,s,sc=1):
    r=np.random.default_rng(s); t=np.linspace(0,2*np.pi,200); k=1+sum(r.uniform(-.12,.12)*np.sin(i*t+r.uniform(0,6)) for i in range(2,5)); d.polygon([(float(cx+rx*q*np.cos(a)),float(cy+ry*q*np.sin(a))) for a,q in zip(t,k)],fill=c)
w,h=560,800; im=paper(w*2,h*2,(232,226,214),1); d=ImageDraw.Draw(im); poly(d,(178,120,82),700,560,300,280,2); poly(d,(62,66,64),480,980,250,330,5); poly(d,(208,186,154),760,1130,240,220,9); d.arc((250,250,900,1350),200,420,fill=(40,38,36),width=7); grain(im.resize((w,h),1),3).save(O+'art1.webp',quality=86)
im=paper(w*2,h*2,(238,233,224),4); d=ImageDraw.Draw(im)
for i in range(9): d.arc((160+i*42,500+i*42,960-i*42,1300-i*42),180,360,fill=(120+i*8,88+i*9,66+i*10),width=22); d.line((171+i*42,900,171+i*42,1360),fill=(120+i*8,88+i*9,66+i*10),width=22); d.line((949-i*42,900,949-i*42,1360),fill=(120+i*8,88+i*9,66+i*10),width=22)
d.ellipse((700,190,900,390),fill=(196,150,104)); grain(im.resize((w,h),1),5).save(O+'art2.webp',quality=86)
# Xəzər sahili: qat-qat mənzərə
W,Hh=1200,640; a=np.zeros((Hh,W,3)); r=np.random.default_rng(8); y=np.linspace(0,1,Hh)[:,None]; a[:]=(np.array((222,214,202))*(1-y)+np.array((196,170,146))*y)[:,None,:].reshape(Hh,1,3)
x=np.arange(W)
for i,(b,c) in enumerate(((.42,(172,160,150)),(.53,(134,134,134)),(.64,(96,104,108)),(.77,(62,72,78)),(.9,(38,44,48)))):
    l=b+sum(r.uniform(.004,.03)/k*np.sin(x/W*2*np.pi*k*r.uniform(.6,1.3)+r.uniform(0,6)) for k in range(1,9)); m=(np.linspace(0,1,Hh)[:,None]>l[None]); a[m]=c
grain(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1)),7).save(O+'art3.webp',quality=86)
im=paper(800,800,(226,221,212),6); d=ImageDraw.Draw(im); poly(d,(58,60,60),330,430,190,250,12); poly(d,(190,146,104),520,340,150,150,13); d.line((110,690,690,610),fill=(40,38,36),width=5); d.ellipse((560,520,640,600),fill=(150,72,48)); grain(im,9).resize((600,600)).save(O+'art4.webp',quality=86)
