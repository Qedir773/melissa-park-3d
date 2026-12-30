# HDRI -> sqrt kodlu webp + günəşin azimutu
import bpy,numpy as np,json,os,sys
from PIL import Image
S=os.environ['PH']+'/hdr/'; O=sys.argv[1]; os.makedirs(O,exist_ok=True); J={}
for n,f in(('morning','qwantani_morning_puresky'),('noon','qwantani_noon_puresky'),('late','qwantani_late_afternoon_puresky'),('sunset','qwantani_sunset_puresky'),('dusk','qwantani_dusk_2_puresky'),('night','qwantani_night_puresky')):
    im=bpy.data.images.load(S+f+'_2k.hdr'); w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1,:,:3]
    L=a@[.2126,.7152,.0722]; up=L[:h//2]; i=np.unravel_index(up.argmax(),up.shape); th=(np.arange(h//2)+.5)/h*np.pi; dw=np.cos(np.pi/2-th)[:,None]*np.sin(th)[:,None]; 
    clip=np.percentile(up,99.2); cl=np.minimum(a,clip*1.6); E=(cl[:h//2]*(np.cos(th)*np.sin(th))[:,None,None]).sum((0,1))*(np.pi/h)*(2*np.pi/w); hor=cl[int(h*.44):h//2].mean((0,1)); mx=float(cl.max())
    # günəş ətrafını yumşalt, alt yarımkürə: üfüqün rəngi
    b=cl.copy(); b[h//2:]=b[h//2-2:h//2].mean(0)[None]; q=np.sqrt(np.clip(b/mx,0,1))*255+np.random.default_rng(0).uniform(-.5,.5,b.shape); Image.fromarray(np.clip(q,0,255).astype(np.uint8)[:h//2+32]).save(f'{O}/{n}.webp',quality=86,method=6)
    J[n]=dict(mx=mx,sun=[i[1]/w,1-i[0]/h],E=E.tolist(),hor=hor.tolist()); print(n,w,h,'E',E.round(2),'sun u',round(i[1]/w,3),'el',round(90-i[0]/h*180,1),'max',round(mx,1),'hor',hor.round(2),os.path.getsize(f'{O}/{n}.webp')//1024,'KB')
json.dump(J,open(O+'/sky.json','w'))
