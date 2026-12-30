# Teksturaların hazırlanması: Poly Haven (CC0) şəkilləri + prosedur mərmər
import numpy as np, os, sys
from PIL import Image, ImageFilter
PH=sys.argv[1]; OUT='web/public/tex'; rng=np.random.default_rng(7)
def load(n,m='Diffuse'): return np.asarray(Image.open(f'{PH}/tex/{n}/{m}.jpg').convert('RGB'),np.float32)/255
def save(a,n,q=88,size=None):
    im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); 
    if size: im=im.resize((size,size),Image.LANCZOS)
    im.save(f'{OUT}/{n}.webp',quality=q,method=6)
def tint(a,col,sat=.15,con=1.):
    g=a@np.array([.3,.59,.11],np.float32); m=g.mean(); g3=g[...,None]
    b=(g3+(a-g3)*sat)/m; b=1+(b-1)*con; return b*np.array(col,np.float32)
def orm(n,out,rmul=1.,radd=0.,size=512):
    p=f'{PH}/tex/{n}/arm.jpg'
    if os.path.exists(p): a=load(n,'arm')
    else: r=load(n,'Rough')[...,:1]; a=np.concatenate([np.ones_like(r),r,np.zeros_like(r)],-1)
    a=a.copy(); a[...,1]=np.clip(a[...,1]*rmul+radd,.04,1); a[...,2]=0; save(a,out+'_orm',82,size)
def nrm(n,out,size=1024): save(load(n,'nor_gl'),out+'_n',90,size)
def noise(N,beta,seed,ax=1.,ay=1.):
    r=np.random.default_rng(seed); f=np.fft.fftfreq(N)*N; fx,fy=np.meshgrid(f*ax,f*ay); k=np.sqrt(fx**2+fy**2); k[0,0]=1
    s=np.fft.fft2(r.standard_normal((N,N)))*k**(-beta/2); s[0,0]=0; z=np.fft.ifft2(s).real; return z/z.std()
def samp(z,dx,dy):
    N=z.shape[0]; y,x=np.mgrid[0:N,0:N]; x=(x+dx)%N; y=(y+dy)%N; x0=x.astype(int);y0=y.astype(int);fx=x-x0;fy=y-y0;x1=(x0+1)%N;y1=(y0+1)%N
    return (z[y0%N,x0%N]*(1-fx)+z[y0%N,x1]*fx)*(1-fy)+(z[y1,x0%N]*(1-fx)+z[y1,x1]*fx)*fy
def marble(N,base,vein,vein2,seed,amt=1.,cloud=.03):
    y,x=np.mgrid[0:N,0:N].astype(np.float32)/N; t=2*np.pi
    w1,w2,w3=[noise(N,b,seed+i) for i,b in enumerate((3.6,3.2,2.9))]; fine=noise(N,2.3,seed+9)
    m=lambda i,o,g:np.clip(noise(N,3.4,seed+i)*g+o,0,1)
    a=np.sin((x*2+y*3)*np.pi+w1*1.5+w2*.55+fine*.10); b=np.sin((x*3-y*1)*np.pi*2+w2*1.7+w3*.7+fine*.12); c=np.sin((x*5+y*4)*np.pi*2+w3*2.1+fine*.2)
    v1=np.exp(-(np.abs(a)/.020)**.75)*m(20,.45,.5); soft=np.exp(-(np.abs(a)/.22)**1.1)*m(21,.35,.45)
    v2=np.exp(-(np.abs(b)/.022)**.8)*m(22,.2,.5); v3=np.exp(-(np.abs(c)/.03)**.9)*m(23,.05,.45)
    base,vein,vein2=[np.array(q,np.float32) for q in(base,vein,vein2)]; o=base*(1+cloud*noise(N,3.,seed+30)[...,None]*.8)
    for k,col,g in((soft,vein,.42),(v1,vein,.95),(v2,vein2,.6),(v3,vein,.4)): k=np.clip(k*g*amt,0,1)[...,None]; o=o*(1-k)+col*k
    return np.clip(o,0,1)
def slabs(src,N,nx,ny,joint,jw=2,seed=0):
    r=np.random.default_rng(seed); o=np.zeros((N,N,3),np.float32); H=np.ones((N,N),np.float32); w,h=N//nx,N//ny; S=src.shape[0]
    for j in range(ny):
        for i in range(nx):
            x,y=r.integers(0,S,2); t=np.roll(src,(-y,-x),(0,1))[:h,:w]
            if r.random()<.5: t=t[:,::-1]
            if r.random()<.5: t=t[::-1]
            o[j*h:j*h+h,i*w:i*w+w]=t*(1+r.normal()*.012)
    for i in range(nx): o[:,i*w:i*w+jw]=joint; H[:,i*w:i*w+jw]=0
    for j in range(ny): o[j*h:j*h+jw]=joint; H[j*h:j*h+jw]=0
    return o,H
def h2n(H,s):
    gx=(np.roll(H,1,1)-np.roll(H,-1,1))*s; gy=(np.roll(H,-1,0)-np.roll(H,1,0))*s; n=np.dstack([gx,gy,np.ones_like(H)]); n/=np.linalg.norm(n,axis=-1,keepdims=True); return n*.5+.5
# parket: planlardakı boz palıd
a=load('laminate_floor_02'); save(tint(a,(.43,.42,.415),.12,1.25),'floor_grey',90); nrm('laminate_floor_02','floor_grey'); orm('laminate_floor_02','floor_grey',.8,-.02)
# mərmərlər
cal=marble(2048,(.90,.892,.878),(.50,.485,.47),(.66,.58,.47),11,.9); s,H=slabs(cal,2048,2,2,(.72,.71,.69),3,3); save(s,'marble_white',88); save(cal,'marble_slab',86,1024)
Hn=h2n(H,1.2); save(Hn,'tile2_n',90,1024)
em=marble(2048,(.45,.385,.335),(.74,.68,.60),(.24,.19,.16),41,.75,.07); s,H=slabs(em,1024,2,4,(.36,.31,.27),2,5); save(s,'marble_brown',86); save(h2n(H,1.2),'tile24_n',90,512)
gr=marble(2048,(.60,.60,.595),(.80,.79,.77),(.38,.38,.39),71,.6,.06); s,H=slabs(gr,1024,2,4,(.46,.46,.46),2,9); save(s,'marble_grey',86)
dk=marble(1024,(.055,.055,.06),(.55,.47,.36),(.30,.28,.26),91,.55,.1); save(dk,'marble_black',86)
q=np.clip(.80+noise(1024,.4,5)[...,None]*.022+noise(1024,2.8,6)[...,None]*.012,0,1)*np.array((1,.99,.97)); save(q,'quartz',84,512)
g=np.clip(.36+noise(1024,.5,15)[...,None]*.075,.05,1)*np.array((1.02,1,.98)); save(g,'granite',84,512)
# taxta, parça
a=np.rot90(load('natural_walnut_veneer')); save(tint(a,(.235,.145,.09),.35,1.15),'walnut',88); save(np.rot90(load('natural_walnut_veneer','nor_gl')),'walnut_n',86,512); orm('natural_walnut_veneer','walnut',.75)
a=load('oak_veneer_01'); save(tint(a,(.52,.385,.26),.7,.9),'oak',88); nrm('oak_veneer_01','oak',512); orm('oak_veneer_01','oak',.85)
a=load('poly_wool_herringbone'); save(tint(a,(.50,.48,.455),.1,1.1),'fabric_grey',86,768); nrm('poly_wool_herringbone','fabric',768)
a=load('rough_linen'); save(tint(a,(.74,.70,.635),.02,1.4),'linen',86,768); nrm('rough_linen','linen',768); save(tint(a,(.075,.07,.068),.02,1.4),'linen_dark',84,512)
# fasad
a=load('white_stucco_02'); save(tint(a,(.80,.79,.775),.15,.8),'stucco',84); nrm('white_stucco_02','stucco'); orm('white_stucco_02','stucco')
a=load('brushed_concrete'); save(tint(a,(.5,.49,.47),.2,.8),'concrete',84); nrm('brushed_concrete','concrete',768)
# beton/daş örtük: açıq bej panel (aşağı mərtəbələr)
tr=np.clip(.93+noise(1024,2.2,31)*.035+noise(1024,.6,32)*.018,0,1.1)[...,None]*np.array((.715,.60,.475)); s,H=slabs(tr,1024,2,4,(.44,.36,.28),3,2); save(s,'cladding',86); save(h2n(H,1.5),'cladding_n',88,512)
# həyət
a=load('granite_tile_03'); save(tint(a,(.50,.485,.465),.25,.9),'paving',86); nrm('granite_tile_03','paving'); orm('granite_tile_03','paving')
a=load('concrete_pavers_02'); save(tint(a,(.46,.41,.37),.5,.85),'pavers',86); nrm('concrete_pavers_02','pavers')
a=load('clean_asphalt'); save(tint(a,(.115,.117,.12),.2,1.2),'asphalt',84); nrm('clean_asphalt','asphalt')
a=load('grass_ground'); save(tint(a,(.29,.36,.17),.75,1.15),'grass',84); nrm('grass_ground','grass',768)
print({f:os.path.getsize(f'{OUT}/{f}')//1024 for f in sorted(os.listdir(OUT))}, sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT))//1024)
s=Image.new('RGB',(8*200,4*200)); fs=[f for f in sorted(os.listdir(OUT)) if '_n' not in f and '_orm' not in f]
for i,f in enumerate(fs): s.paste(Image.open(f'{OUT}/{f}').resize((198,198)),(i%8*200,i//8*200))
s.save(sys.argv[2]); print(fs)
