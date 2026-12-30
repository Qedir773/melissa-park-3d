"""qoz üzlük (Poly Haven black_walnut_veneer_02, CC0): damar şaquli, orta rəng köhnə ilə eyni qalır ki, hesablanmış işıq dəyişməsin
   işlətmə: python -I make_wood.py <yüklənmiş qovluq> <web/public>"""
import sys,json,os,numpy as np; from PIL import Image
D,W=sys.argv[1:3]; n='black_walnut_veneer_02'; T=f'{W}/tex/'
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); srg=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,0)**(1/2.4)-.055)
old=lin(np.asarray(Image.open(T+'walnut.webp').convert('RGB'),np.float32)/255).mean((0,1))
a=lin(np.rot90(np.asarray(Image.open(f'{D}/{n}.jpg').convert('RGB'),np.float32)/255)); m=a.mean((0,1)); a=m*(a/m)**1.25   # damar bir az tünd
a=np.clip(a,0,1); new=a.mean((0,1)); q=srg(a)*255; Image.fromarray(np.clip(q+np.random.default_rng(1).uniform(-.5,.5,q.shape),0,255).round().astype(np.uint8)).save(T+'walnut.webp',quality=90,method=6)
r=np.asarray(Image.open(f'{D}/{n}_nor.jpg').convert('RGB').resize((768,768),Image.LANCZOS),np.float32)/127.5-1; r=np.rot90(r); r=np.stack([-r[...,1],r[...,0],r[...,2]],-1); r/=np.linalg.norm(r,axis=-1,keepdims=True); Image.fromarray(((r+1)*127.5).round().astype(np.uint8)).save(T+'walnut_n.webp',quality=90,method=6)
M=json.load(open(f'{W}/materials.json')); k=old/new
for q,v in M.items():
    if v.get('map')=='walnut': v['color']=[round(float(c*z),4) for c,z in zip(v['color'],k)]; print(q,v['color'],v.get('ns'),v['size'])
json.dump(M,open(f'{W}/materials.json','w'),separators=(',',':')); print('orta',old.round(4),new.round(4),os.path.getsize(T+'walnut.webp')//1024,'KB')
