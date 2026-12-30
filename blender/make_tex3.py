# Bayır teksturaları: asfalt, səki, ot, rezin qranul, bordür, qabıq, yarpaq atlasları, nişanlar. İstifadə: make_tex3.py <PH> <FOL> [hissələr]
import sys; A_=sys.argv; PT3=A_[3] if len(A_)>3 else 'agprbls'; sys.argv=[A_[0],A_[1],'x','']
exec(open(__file__.replace('make_tex3','make_tex2')).read().split("\nif 'a' in PT")[0]) if 0 else None
import re
src=open(__file__.replace('make_tex3','make_tex2')).read(); i=re.search(r"^(if '?\w'? in PT|if 'a')",src,re.M).start(); exec(src[:i])
from PIL import ImageDraw,ImageFont,ImageFilter
FOL=A_[2]
def nmap(n,k='t2k',size=1024,q=86,name=None): save(load(n,'nor_gl',k),name or n,q,size)
if 'a' in PT3:   # asfalt: daş dənəli əsas + çatlı köhnə qat
    a=tone(load('asphalt_pit_lane',k='t2k'),.35,.80,.62); save(a,'asph',84,1024,True); nmap('asphalt_pit_lane',name='asph_n'); r=rmap(rough('asphalt_pit_lane','t2k'),'asph',.75,1.)
    b=tone(load('asphalt_02',k='t2k'),.2,1.15,.62); save(b,'asphc',84,1024,True); nmap('asphalt_02',name='asphc_n')
    setm('asphalt',(.080,.079,.079),.93,'asph','asph',1.1,('asph',r),2.6); setm('bike',(.23,.075,.055),.92,'asph','asph',.9,None,2.6)
if 'p' in PT3:   # səki daşları
    a=tone(load('pavement_03',k='t2k'),.75,1.05,.62); save(a,'pavb',84,1024,True); nmap('pavement_03',name='pavb_n'); r=rmap(rough('pavement_03','t2k'),'pavb',.7,1.); setm('pavers',(.27,.245,.225),.9,'pavb','pavb',1.3,('pavb',r),2.0)
    c=tone(load('concrete_floor_worn_001',k='t2k'),.4,1.5,.7); save(c,'curbc',82,512,True); nmap('concrete_floor_worn_001',size=512,name='curbc_n'); setm('curb',(.36,.355,.345),.9,'curbc','curbc',1.2,None,1.4)
if 'k' in PT3:   # səki: termo işlənmiş qranit 60x60, 2.4 m = 2048 px
    N=2048; rg=np.random.default_rng(9); from scipy import ndimage as nd
    def g_(s,seed): r=np.random.default_rng(seed).standard_normal((N,N)).astype(np.float32); r=nd.gaussian_filter(r,s,mode='wrap'); return r/r.std()
    f1,f2,f3,f4=g_(1.5,1),g_(2.6,2),g_(1.0,3),g_(26,4); h=.62+.022*f4+.045*g_(.6,5); h=np.where(f1>.95,h+.16,h); h=np.where(f2<-1.05,h-.20,h); h=np.where(f3<-1.7,h-.30,h)
    n=4; c=N//n; y,x=np.mgrid[0:N,0:N]; tid=(y//c)*n+x//c; tv=rg.normal(1,.055,n*n)[tid]; wx=rg.normal(0,.018,n*n)[tid]; e=np.minimum(np.minimum(x%c,c-1-x%c),np.minimum(y%c,c-1-y%c))+.9*g_(3,6); j=np.clip((e-1.6)/1.8,0,1); ch=np.clip(e/14,0,1)
    v=np.clip(h*tv*(.90+.10*ch),0,1.2); o=np.stack([v*(1+wx),v*.985,v*(.955-wx)],-1)*.56; o=o*j[...,None]+np.array([.16,.15,.135])*(1-j[...,None]); save(srgb(np.clip(o,0,1)),'paving',68,2048,True)
    H_=(j*.75+.05*f1*j+.04*f2*j+.10*rg.normal(0,1,n*n)[tid]*j).astype(np.float32); save(h2n(H_,1.4),'paving_n',84,1024); setm('paving',(.36,.352,.335),.88,'paving','paving',.9,None,2.4)
if 'g' in PT3:   # qazon: real ot foto + yaşıl tonlama
    g=lin(load('leafy_grass',k='t2k')); L=g@np.array([.21,.72,.07],np.float32); L/=L.mean(); u=np.clip((L-.25)/1.9,0,1)[...,None]; gr=(g[...,1]-g[...,0])/(g.sum(-1)+1e-4); gr=np.clip((gr-np.percentile(gr,5))/(np.percentile(gr,95)-np.percentile(gr,5)),0,1)[...,None]
    lo=np.array([.010,.026,.006]);md=np.array([.060,.125,.022]);hi=np.array([.21,.27,.075]); c=np.where(u<.5,lo+(md-lo)*u*2,md+(hi-md)*(u*2-1)); dry=np.array([.17,.135,.065])*(.35+1.3*u); k=.80+.20*gr; o=c*k+dry*(1-k); save(srgb(np.clip(o*1.0,0,1)),'lawn',84,1024,True); nmap('leafy_grass',name='lawn_n'); setm('grass',MEAN['lawn'],1.,'lawn','lawn',1.2,None,1.7)
if 'r' in PT3:   # rezin qranul (EPDM) örtük: Voronoy dənələri
    N=1024; rg=np.random.default_rng(4); from scipy.spatial import cKDTree; n=15000; p=rg.random((n,2))*N; pp=np.concatenate([p+[dx,dy] for dx in(-N,0,N) for dy in(-N,0,N)]); y,x=np.mgrid[0:N,0:N]; d,ix=cKDTree(pp).query(np.stack([x.ravel(),y.ravel()],1),k=2,workers=4); e=(d[:,1]-d[:,0]).reshape(N,N); ix=ix[:,0].reshape(N,N)%n
    v=rg.normal(1,.16,n); sp=rg.random(n); v=np.where(sp<.05,v*.45,np.where(sp>.95,v*1.55,v))[ix]; ed=np.clip(e/2.6,0,1); H_=ed**.6*(.7+.5*rg.random(n)[ix]); o=v*(.55+.45*ed)*(1+noise(N,2.6,5)*.05); save(srgb(np.clip(o*.42,0,1)),'epdm',80,1024,True); save(h2n(H_.astype(np.float32),1.6),'epdm_n',84,1024)
    for n_,c in(('rub_t',(.035,.20,.215)),('rub_b',(.40,.30,.185)),('pitch_g',(.045,.17,.062)),('pitch_r',(.29,.066,.042))): setm(n_,c,.95,'epdm','epdm',1.,None,.85 if 'rub' in n_ else 1.1)
if 'm' in PT3:   # ağac dibi torpaq/qabıq qırıntısı
    a=load('forrest_ground_01'); save(srgb(np.clip(lin(a)*np.array([.85,.80,.78])*.9,0,1)),'mulch',80,512,True); save(load('forrest_ground_01','nor_gl'),'mulch_n',80,512); setm('mulch',MEAN['mulch'],1.,'mulch','mulch',1.4,None,1.1,two=1)
if 'b' in PT3:   # qabıq
    for n_,k in(('oak','bark_willow_02'),('pine','pine_bark')): a=load(k); a=np.concatenate([a,a],1)[:,:a.shape[1]]; save(srgb(np.clip(lin(a)*(1.0 if n_=='oak' else 1.0),0,1)),'bark_'+n_,82,768); save(load(k,'nor_gl'),'bark_'+n_+'_n',82,768)
if 'l' in PT3:   # yarpaq atlasları
    for n_,f in(('a','tree_small_02'),('b','island_tree_01'),('c','fir_tree_01')): im=Image.open(f'{FOL}/{f}.png'); im.save(f'{T}fol_{n_}.webp',quality=82,alpha_quality=88,method=6,exact=True); print(n_,os.path.getsize(f'{T}fol_{n_}.webp')//1024,'KB')
if 's' in PT3:   # yol nişanları atlası 4x2 (512 px xana -> 256)
    C=256; at=Image.new('RGBA',(C*4,C*2)); S_=4
    fp='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; F=lambda s:ImageFont.truetype(fp,s) if os.path.exists(fp) else ImageFont.load_default(s)
    def cell(i,fn): im=Image.new('RGBA',(C*S_,C*S_)); fn(ImageDraw.Draw(im),C*S_); at.paste(im.resize((C,C),Image.LANCZOS),(i%4*C,i//4*C))
    W_,R_,B_,K_=(245,245,242,255),(192,20,28,255),(14,72,160,255),(18,18,20,255)
    def man(d,x,y,s,c):   # piyada fiquru
        d.ellipse((x-s*.09,y-s*.46,x+s*.09,y-s*.28),fill=c); w=int(s*.085)
        for q in(((0,-.25),(.0,.06)),((0,.04),(-.15,.24)),((-.15,.24),(-.22,.42)),((0,.04),(.14,.22)),((.14,.22),(.17,.42)),((0,-.22),(-.17,-.08)),((-.17,-.08),(-.13,.05)),((0,-.22),(.15,-.10)),((.15,-.10),(.24,-.13))): d.line([(x+a*s,y+b*s) for a,b in q],fill=c,width=w,joint='curve'); [d.ellipse((x+a*s-w/2,y+b*s-w/2,x+a*s+w/2,y+b*s+w/2),fill=c) for a,b in q]
    def ped(d,n): d.rounded_rectangle((8,8,n-8,n-8),60,fill=B_,outline=W_,width=18); d.polygon([(n*.5,n*.13),(n*.90,n*.84),(n*.10,n*.84)],fill=W_); man(d,n*.5,n*.56,n*.44,K_); [d.polygon([(n*(.24+k*.14),n*.80),(n*(.31+k*.14),n*.80),(n*(.33+k*.14),n*.745),(n*(.28+k*.14),n*.745)],fill=K_) for k in range(4)]
    def spd(t): 
        def f(d,n): d.ellipse((10,10,n-10,n-10),fill=R_); d.ellipse((n*.12,n*.12,n*.88,n*.88),fill=W_); d.text((n/2,n/2),t,fill=K_,font=F(int(n*.42)),anchor='mm')
        return f
    def park(d,n): d.rounded_rectangle((8,8,n-8,n-8),60,fill=B_,outline=W_,width=18); d.text((n/2,n/2),'P',fill=W_,font=F(int(n*.74)),anchor='mm')
    def stop(d,n): P=lambda r:[(n/2+r*math.cos(math.pi/8+k*math.pi/4),n/2+r*math.sin(math.pi/8+k*math.pi/4)) for k in range(8)]; d.polygon(P(n*.495),fill=W_); d.polygon(P(n*.47),fill=R_); d.text((n/2,n/2),'STOP',fill=W_,font=F(int(n*.25)),anchor='mm')
    def noent(d,n): d.ellipse((10,10,n-10,n-10),fill=R_); d.rectangle((n*.17,n*.41,n*.83,n*.59),fill=W_)
    def bump(d,n): d.polygon([(n*.5,n*.06),(n*.98,n*.90),(n*.02,n*.90)],fill=R_); d.polygon([(n*.5,n*.21),(n*.86,n*.83),(n*.14,n*.83)],fill=W_); d.pieslice((n*.30,n*.50,n*.70,n*.94),180,360,fill=K_); d.rectangle((n*.24,n*.71,n*.76,n*.76),fill=K_)
    def back(d,n): d.rectangle((0,0,n,n),fill=(128,130,133,255))
    def bikes(d,n):
        d.ellipse((10,10,n-10,n-10),fill=B_); w=int(n*.028)
        for x in(.30,.70): d.ellipse((n*(x-.13),n*.47,n*(x+.13),n*.73),outline=W_,width=w)
        for q in([(.30,.60),(.42,.40),(.62,.40),(.70,.60)],[(.42,.40),(.50,.60),(.62,.40)],[(.30,.60),(.50,.60)],[(.38,.345),(.46,.345)],[(.42,.40),(.40,.345)],[(.62,.40),(.60,.32),(.68,.32)]): d.line([(n*a,n*b) for a,b in q],fill=W_,width=w,joint='curve')
    import math
    for i,f in enumerate((ped,spd('20'),park,stop,noent,bump,bikes,back)): cell(i,f)
    at.save(T+'signs.webp',quality=90,method=6); M['signs']={'color':[1,1,1],'map':'signs','rough':.45,'size':1.,'cut':1}; M['zinc']={'color':[.47,.48,.49],'rough':.42,'metal':.55,'size':1.}; M['bin_g']={'color':[.028,.15,.062],'rough':.5,'size':1.}; M['bin_b']={'color':[.02,.085,.27],'rough':.5,'size':1.}; M['bin_y']={'color':[.62,.40,.03],'rough':.5,'size':1.}; M['rubber_k']={'color':[.022,.022,.023],'rough':.85,'size':1.}; M['rubber_y']={'color':[.60,.36,.02],'rough':.8,'size':1.}; M['drain']={'color':[.075,.073,.072],'rough':.6,'metal':.5,'size':1.}
[v.update(ns=.5) for v in M.values() if v.get('n')=='stucco'] # suvaq qabarıqlığı yaxından şişirdilmiş görünməsin
json.dump(M,open(MJ,'w'),separators=(',',':')); print('hazir',PT3)
