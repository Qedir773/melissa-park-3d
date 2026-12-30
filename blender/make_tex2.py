# İkinci tekstura dəsti: boya, divar kağızı, iri kafel, mozaika, dəsmal, tül, 2K parket. İstifadə: make_tex2.py <PH>
import numpy as np,json,os,sys
from PIL import Image
PH=sys.argv[1]; PT=sys.argv[3] if len(sys.argv)>3 else 'abcdef'  # hissələr
T='web/public/tex/'; MJ='web/public/materials.json'; M=json.load(open(MJ))
def load(n,m='Diffuse',k='tex'): return np.asarray(Image.open(f'{PH}/{k}/{n}/{m}.jpg').convert('RGB'),np.float32)/255
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4); srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-6,None)**(1/2.4)-.055)
MEAN={}
def save(a,n,q=86,size=None,mean=False):
    a=np.clip(a,0,1); a=a if a.ndim==3 else np.repeat(a[...,None],3,2); im=Image.fromarray((a*255+.5).astype(np.uint8)); im=im.resize((size,size),Image.LANCZOS) if size else im; im.save(f'{T}{n}.webp',quality=q,method=6)
    if mean: MEAN[n]=lin(np.asarray(im,np.float32)/255).mean((0,1))
def tone(a,sat=.0,con=1.,mean=.72):
    """parlaqlığı normallaşdır: orta xətti dəyər=mean, rəng materialdan gəlir"""
    l=lin(a); g=l@np.array([.21,.72,.07],np.float32); b=g[...,None]+(l-g[...,None])*sat; b=b/b.mean((0,1)); b=1+(b-1)*con; return srgb(np.clip(b*mean,0,1))
def rmap(a,n,lo=.55,hi=1.,size=512):
    """kələ-kötürlük: 5-95% aralığı lo..hi; materialda rough=hədəf/orta"""
    g=a[...,1] if a.ndim==3 else a; p,q=np.percentile(g,(4,96)); g=np.clip((g-p)/max(q-p,1e-3),0,1)*(hi-lo)+lo; save(g,n+'_r',80,size); return float(g.mean())
def setm(n,col,rough,map=None,nn=None,ns=1.,r=None,size=1.,**k):
    d={}; d['color']=[round(float(c/m),4) for c,m in zip(col,MEAN.get(map,(1,1,1)) if map else (1,1,1))]
    if map: d['map']=map
    if nn: d['n']=nn; d['ns']=ns
    if r: d['r']=r[0]; d['rough']=round(min(1.,rough/r[1]),3)
    else: d['rough']=rough
    d['size']=size; d.update(k); M[n]=d
def rough(n,k='tex'): return load(n,'arm',k)[...,1] if os.path.exists(f'{PH}/{k}/{n}/arm.jpg') else load(n,'Rough',k)[...,0]
def noise(N,beta,seed,ax=1.,ay=1.):
    r=np.random.default_rng(seed); f=np.fft.fftfreq(N)*N; fx,fy=np.meshgrid(f*ax,f*ay); k=np.sqrt(fx**2+fy**2); k[0,0]=1; s=np.fft.fft2(r.standard_normal((N,N)))*k**(-beta/2); s[0,0]=0; z=np.fft.ifft2(s).real; return (z/z.std()).astype(np.float32)
def h2n(H,s):
    gx=(np.roll(H,1,1)-np.roll(H,-1,1))*s; gy=(np.roll(H,-1,0)-np.roll(H,1,0))*s; n=np.dstack([gx,gy,np.ones_like(H)]); n/=np.linalg.norm(n,axis=-1,keepdims=True); return n*.5+.5
def warp(z,dx,dy):
    from scipy.ndimage import map_coordinates; N=z.shape[0]; y,x=np.mgrid[0:N,0:N].astype(np.float32); return map_coordinates(z,[y+dy,x+dx],order=1,mode='grid-wrap')
def ridge(N,beta,seed,w,wa): z=warp(noise(N,beta,seed),noise(N,3.,seed+50)*wa,noise(N,3.,seed+51)*wa); return np.exp(-np.abs(z)/w)
def stone(N,base,dark,vein,seed,cl=.5,amt=1.):
    """cilalı daş/çini: buludlu fon + iti damar şəbəkəsi + incə dənə"""
    b,d,v=[np.array(q,np.float32) for q in(base,dark,vein)]; y,x=np.mgrid[0:N,0:N].astype(np.float32)/N; w1,w2,w3=[noise(N,b_,seed+i) for i,b_ in enumerate((3.6,3.2,2.9))]; fine=noise(N,2.3,seed+9); c=np.clip(.5+w2*.20*cl+noise(N,2.3,seed+11)*.13*cl,0,1)[...,None]; o=b*c+d*(1-c)
    m=lambda i,o_,g:np.clip(noise(N,3.2,seed+i)*g+o_,0,1); p=np.pi
    A=np.sin((x*2+y*4)*p+w1*1.6+w2*.6+fine*.11); B=np.sin((x*3-y*1)*p*2+w2*1.8+w3*.75+fine*.13); C=np.sin((x*5+y*4)*p*2+w3*2.2+fine*.22); D=np.sin((x*7-y*6)*p*2+w1*2.4+w3*1.3+fine*.3)
    for q,wd,pw,g,ms in((A,.24,1.1,.40,m(20,.45,.5)),(A,.016,.75,.95,m(20,.5,.5)),(B,.016,.8,.75,m(22,.3,.5)),(C,.018,.9,.5,m(23,.2,.45)),(D,.014,.9,.35,m(24,.15,.45))): k=np.clip(np.exp(-(np.abs(q)/wd)**pw)*ms*g*amt,0,1)[...,None]; o=o*(1-k)+v*k
    k=np.clip(np.exp(-(np.abs(np.roll(B,37,0))/.02)**.8)*m(25,.1,.45)*.45,0,1)[...,None]; o=o*(1-k)+d*.62*k
    o*=1+noise(N,.9,seed+7)[...,None]*.016; return np.clip(o,0,1)
def tiles(src,N,nx,ny,grout,mm,size,seed=0,off=0.,bev=5):
    """nx×ny plitə, dərz mm (size metr / N piksel); hündürlük, dərz maskası"""
    r=np.random.default_rng(seed); o=np.zeros((N,N,3),np.float32); H=np.zeros((N,N),np.float32); G=np.zeros((N,N),np.float32); h=N//ny; w=N//nx; S=src.shape[0]; g=max(2.,mm/1000/size*N)/2
    for j in range(ny):
        for i in range(nx):
            x,y=r.integers(0,S,2); t=np.roll(src,(-y,-x),(0,1))[:h,:w]; t=t[:,::-1] if r.random()<.5 else t; t=t[::-1] if r.random()<.5 else t; yy,xx=np.mgrid[0:h,0:w]; e=np.minimum(np.minimum(xx,w-1-xx),np.minimum(yy,h-1-yy)).astype(np.float32)-g
            a=np.clip(e+.5,0,1); q=t*(1+r.normal()*.030)*(1-.10*np.exp(-np.clip(e,0,None)/bev))[...,None]; X=int(i*w+(j%2)*off*w); ix=(np.arange(w)+X)%N; o[j*h:j*h+h,ix]=q*a[...,None]+np.array(grout,np.float32)*(1-a[...,None]); H[j*h:j*h+h,ix]=1-np.exp(-np.clip(e,0,None)/(bev*.45)); G[j*h:j*h+h,ix]=1-a
    return o,H,G
def tileset(n,o,H,G,N,col=None,hn=2.2,rg=.62,rt=.13,nsize=1024,q=86):
    save(o,n,q,None,True); save(h2n(H+noise(N,2.4,8)*.004-G*.15,hn),n+'_n',88,nsize); R=rt*(1+.35*np.clip(noise(N,2.8,3),-1,1))*(1-G)+rg*G; save(np.clip(R,.05,1),n+'_r',84,512)
P=print
# --- divar boyası, tavan
if 'a' in PT:
    a=load('painted_plaster_wall'); from scipy.ndimage import gaussian_filter as gf_; q=tone(a,0,.55); l=q.mean(2); l=l.mean()+(l-gf_(l,10,mode='wrap'))*.62+(gf_(l,60,mode='wrap')-l.mean())*.15; save(np.repeat(l[...,None],3,2),'paint',84,None,True); save(load('painted_plaster_wall','nor_gl'),'paint_n',88,768); r=rmap(rough('painted_plaster_wall'),'paint',.8,1.); W=('paint','paint'); 
    setm('wall',(.80,.785,.76),.9,'paint','paint',.75,('paint',r),1.35); setm('wall_accent',(.42,.405,.385),.9,'paint','paint',.8,('paint',r),1.35); setm('ceiling',(.89,.89,.88),.95,'paint','paint',.4,('paint',r),1.8)
# --- divar kağızları: jakkard naxışlı və kətan fakturalı
if 'b' in PT:
    a=load('floral_jacquard'); save(tone(a,0,.50),'wallp1',86,None,True); save(load('floral_jacquard','nor_gl'),'wallp1_n',88,1024); r=rmap(rough('floral_jacquard'),'wallp1',.6,1.); setm('wallp1',(.60,.55,.485),.75,'wallp1','wallp1',.9,('wallp1',r),1.05); setm('wallp3',(.33,.37,.385),.72,'wallp1','wallp1',.9,('wallp1',r),1.05)
    a=load('rough_linen'); s=np.clip(noise(1024,1.6,77,1.,14.)*.05+1,0,2)[...,None]; save(tone(a,0,.7)[:1024,:1024]*s,'wallp2',86,None,True); save(load('rough_linen','nor_gl'),'wallp2_n',88,768); r=rmap(rough('rough_linen'),'wallp2',.7,1.); setm('wallp2',(.62,.585,.53),.9,'wallp2','wallp2',.8,('wallp2',r),.62); setm('wallp4',(.47,.445,.415),.9,'wallp2','wallp2',.8,('wallp2',r),.62)
# --- parket 2K
if 'c' in PT:
    a=load('laminate_floor_02',k='t2k'); g=a@np.array([.3,.59,.11],np.float32); m=g.mean(); b=(g[...,None]+(a-g[...,None])*.22)/m; b=(1+(b-1)*1.35)*np.array((.45,.432,.415),np.float32); save(b,'floor_grey',84,2048,True); save(load('laminate_floor_02','nor_gl','t2k'),'floor_grey_n',84,1536); r=rmap(rough('laminate_floor_02','t2k'),'floor_grey',.6,1.,1024); d=M['floor_wood']; setm('floor_wood',(.262,.245,.225),.36,'floor_grey','floor_grey',.9,('floor_grey',r),1.5,probe=1)
# --- hamam kafeli 60x120 (dərz 2.5 mm)
if 'd' in PT:
    N=2048; st=stone(N,(.735,.655,.575),(.60,.505,.42),(.93,.885,.82),141,1.1); o,H,G=tiles(st,N,1,2,(.60,.55,.49),2.5,1.2,5); tileset('marble_brown',o,H,G,N); setm('bath_brown',tuple(MEAN['marble_brown']),1.,'marble_brown','marble_brown',1.,('marble_brown',1.),1.2,probe=1)
    st=stone(N,(.70,.70,.695),(.565,.57,.575),(.91,.905,.89),171,1.1); o,H,G=tiles(st,N,1,2,(.52,.52,.515),2.5,1.2,9); tileset('marble_grey',o,H,G,N); setm('bath_grey',tuple(MEAN['marble_grey']),1.,'marble_grey','marble_grey',1.,('marble_grey',1.),1.2,probe=1)
    # döşəmə kafeli: tutqun 30x30 daş
    st=stone(N,(.52,.47,.425),(.40,.355,.315),(.66,.61,.55),201,1.3); o,H,G=tiles(st,N,4,4,(.40,.37,.335),3,1.2,3); tileset('bfloor_b',o,H,G,N,rt=.38,rg=.85); setm('bath_floor_b',tuple(MEAN['bfloor_b']),1.,'bfloor_b','bfloor_b',1.,('bfloor_b',1.),1.2,probe=1)
    st=stone(N,(.42,.425,.43),(.30,.305,.31),(.58,.58,.57),231,1.3); o,H,G=tiles(st,N,4,4,(.33,.33,.33),3,1.2,3); tileset('bfloor_g',o,H,G,N,rt=.38,rg=.85); setm('bath_floor_g',tuple(MEAN['bfloor_g']),1.,'bfloor_g','bfloor_g',1.,('bfloor_g',1.),1.2,probe=1)
    # mozaika: 2x14.5 sm "kit-kat" (duş divarı)
    gl=np.clip(np.array((.86,.835,.79),np.float32)*(1+noise(1008,2.6,61)*.02)[...,None],0,1); o,H,G=tiles(gl,1008,24,4,(.62,.59,.54),2.2,.58,4,bev=7); 
    tileset('kitkat',o,H,G,1008,hn=2.6,rt=.10,rg=.7); setm('kitkat',(.66,.61,.53),1.,'kitkat','kitkat',1.,('kitkat',1.),.58,probe=1); setm('kitkat_d',(.13,.15,.155),1.,'kitkat','kitkat',1.,('kitkat',1.),.58,probe=1)
# --- parçalar
if 'e' in PT:
    a=load('terry_cloth'); save(tone(a,0,1.3),'terry',84,512,True); save(load('terry_cloth','nor_gl'),'terry_n',88,512); setm('towel_w',(.80,.785,.755),1.,'terry','terry',1.4,None,.30,two=1); setm('towel_g',(.30,.345,.35),1.,'terry','terry',1.4,None,.30,two=1)
    a=load('curly_teddy_natural'); save(tone(a,0,1.2),'teddy',84,512,True); save(load('curly_teddy_natural','nor_gl'),'teddy_n',88,512); setm('mat_teddy',(.60,.57,.52),1.,'teddy','teddy',1.6,None,.35)
    a=load('brown_leather'); save(tone(a,.3,1.1),'leather',84,512,True); save(load('brown_leather','nor_gl'),'leather_n',88,512)
# --- metal, plastik və s.
if 'f' in PT:
    setm('alu',(.74,.75,.76),.30,metal=1,probe=1,studio=1); setm('chrome',(.88,.885,.89),.07,metal=1,probe=1,studio=1); M['steel']['studio']=1; M['brass']['studio']=1
    setm('glass_sh',(.80,.90,.88),.03,glass=1,probe=1); setm('frost',(.86,.90,.89),.55,alpha=.62,two=1); setm('glass_edge',(.22,.46,.40),.12,probe=1); setm('tulle',(.90,.89,.87),1.,alpha=.38,two=1,map=None)
    setm('acryl',(.90,.90,.89),.14,probe=1); setm('ceramic',(.88,.88,.87),.08,probe=1); setm('paper',(.86,.855,.84),1.,'terry','terry',.35,None,.12); setm('plast_teal',(.06,.30,.32),.3,probe=1); setm('plast_amber',(.42,.17,.03),.18,probe=1); setm('plast_black',(.025,.025,.027),.35); setm('silicone',(.70,.71,.70),.5); setm('enamel',(.86,.86,.855),.28,probe=1)
    # başlıq gözcükləri, şlanq, etiket
    y,x=np.mgrid[0:256,0:256]/256.; f=np.minimum(np.hypot((x*16)%1-.5,(y*16)%1-.5),9); d=np.clip((f-.20)*8,0,1); save(np.repeat((.16+.62*d)[...,None],3,2),'nozzle',88,None,True); save(h2n((1-d).astype(np.float32),2.),'nozzle_n',90); setm('nozzle',(.42,.42,.42),.3,'nozzle','nozzle',1.,None,.16,metal=.6,probe=1)
    v=np.repeat((.5+.5*np.sin(np.arange(256)/256*2*np.pi*8))[:,None],256,1); save(np.repeat((.35+.6*v)[...,None],3,2),'hose',88,None,True); setm('hose',(.62,.63,.64),.22,'hose',None,1.,None,.032,metal=1,probe=1,studio=1)
json.dump(M,open(MJ,'w'),separators=(',',':'))
s=Image.new('RGB',(5*400,3*400))
for i,n in enumerate(['paint','wallp1','wallp2','floor_grey','marble_brown','marble_grey','bfloor_b','bfloor_g','kitkat','terry','teddy','paint_n','marble_brown_n','kitkat_n','marble_brown_r']): s.paste(Image.open(f'{T}{n}.webp').convert('RGB').resize((396,396),Image.LANCZOS),(i%5*400,i//5*400))
s.save(sys.argv[2],quality=88); P({n:os.path.getsize(f'{T}{n}.webp')//1024 for n in('paint','paint_n','wallp1','wallp1_n','wallp2','wallp2_n','floor_grey','floor_grey_n','floor_grey_r','marble_brown','marble_brown_n','marble_grey','bfloor_b','bfloor_g','kitkat','terry','teddy')})
