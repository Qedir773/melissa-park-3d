# UNI-Z və Song Plus üçün ön/arxa örtük: gövdənin səthindən hündürlük xəritəsi -> hamar qabıq -> planar tekstura (atlas).
# Dizaynlar istehsalçının açıq təsvirləri əsasında sərbəst çəkilib, zavod modeli deyil.
import numpy as np,math,os,trimesh
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy import ndimage as nd
from trimesh.ray.ray_pyembree import RayMeshIntersector
AW,AH=2048,1152; TW,TH=1024,496; SS=2; WY,Z0,WZ=2.0,.14,.97 # kafel: en 2 m, hündürlük .14-1.11 m
TILE=dict(UNIZ=((0,0),(1024,0)),SONG=((0,512),(1024,512))); PY=1024+4; PW,PH=256,54
PLATE=dict(UNIZ='10-UZ-000',SONG='77-BD-000',X5M='90-BM-000',M8='99-MM-000',ECL='10-ME-000',GLB='90-GL-000',GCL='77-GG-000')
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
for c in('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',):
    if os.path.exists(c): F=c
def plate_uv(k): i=list(PLATE).index(k); x,y=(i*(PW+8)+6)/AW,PY/AH; return x,1-(y+PH/AH),x+PW/AW,1-y
def plate_img(t):
    a=Image.new('RGB',(PW*4,PH*4),(236,237,238)); d=ImageDraw.Draw(a); d.rounded_rectangle((3,3,PW*4-4,PH*4-4),16,outline=(20,20,22),width=5); 
    for i,c in enumerate(((0,146,188),(224,28,58),(0,156,84))): d.rectangle((22,36+i*17,82,52+i*17),fill=c)
    d.text((26,104),'AZ',font=ImageFont.truetype(F,46),fill=(20,20,22)); f=ImageFont.truetype(F,176); w=d.textlength(t,font=f); d.text((118+(PW*4-140-w)/2,8),t,font=f,fill=(16,16,18)); return a.resize((PW,PH),Image.LANCZOS)
class Art: # bir kafel: rəng, kk, metal, boya qatları
    def __init__(s): s.z=(TW*SS,TH*SS); s.L=[Image.new(m,s.z,c) for m,c in(('RGB',(255,255,255)),('L',87),('L',0),('L',255))]; s.D=[ImageDraw.Draw(i) for i in s.L]
    def xy(s,p): return ((p[0]/WY+.5)*s.z[0],(1-(p[1]-Z0)/WZ)*s.z[1])
    def fill(s,f,st):
        for d,v in zip(s.D,(tuple(st[0]),int(st[1]*255),int(st[2]*255),int(st[3]*255))): f(d,v)
    def poly(s,P,st,mir=True):
        for sg in((1,-1) if mir else(1,)): q=[s.xy((x*sg,z)) for x,z in P]; s.fill(lambda d,v:d.polygon(q,fill=v),st)
    def line(s,P,w,st,mir=True):
        k=w/WY*s.z[0]
        for sg in((1,-1) if mir else(1,)):
            q=[s.xy((x*sg,z)) for x,z in P]
            def f(d,v): d.line(q,fill=v,width=max(1,round(k)),joint='curve'); [d.ellipse((a-k/2,b-k/2,a+k/2,b+k/2),fill=v) for a,b in(q[0],q[-1])]
            s.fill(f,st)
    def ell(s,c,rx,rz,st,mir=True):
        for sg in((1,-1) if mir else(1,)): a,b=s.xy((c[0]*sg,c[1])); X=rx/WY*s.z[0]; Y=rz/WZ*s.z[1]; s.fill(lambda d,v:d.ellipse((a-X,b-Y,a+X,b+Y),fill=v),st)
    def text(s,t,c,h,st,gap=0):
        f=ImageFont.truetype(F,int(h/WZ*s.z[1]*1.39)); W=sum(s.D[0].textlength(q,font=f) for q in t)+gap/WY*s.z[0]*(len(t)-1); x,y=s.xy(c); x-=W/2
        for q in t: s.fill(lambda d,v:d.text((x,y),q,font=f,fill=v,anchor='lm'),st); x+=s.D[0].textlength(q,font=f)+gap/WY*s.z[0]
    def grad(s,box,a,b): # şaquli qaraltma (dərinlik hissi)
        (x0,y1),(x1,y0)=s.xy(box[:2]),s.xy(box[2:]); x0,x1=sorted((int(x0),int(x1))); y0,y1=int(y0),int(y1); A=np.asarray(s.L[0]).astype(float); k=np.linspace(a,b,y1-y0)[:,None,None]; A[y0:y1,x0:x1]*=k; s.L[0]=Image.fromarray(A.clip(0,255).astype('uint8')); s.D[0]=ImageDraw.Draw(s.L[0])
    def plate(s,k,z,w=.52,h=.112):
        a=plate_img(PLATE[k]); (x0,y0),(x1,y1)=s.xy((-w/2,z+h/2)),s.xy((w/2,z-h/2)); b=tuple(map(int,(x0,y0,x1,y1))); s.poly([(-w/2-.012,z-h/2-.012),(w/2+.012,z-h/2-.012),(w/2+.012,z+h/2+.012),(-w/2-.012,z+h/2+.012)],BLK,False); s.L[0].paste(a.resize((b[2]-b[0],b[3]-b[1]),Image.LANCZOS),b[:2])
        for i,v in((1,110),(2,0),(3,0)): s.D[i].rectangle(b,fill=v)
    def out(s): return [i.resize((TW,TH),Image.LANCZOS) for i in s.L]
GLS=((12,13,15),.10,0,0); BLK=((20,20,21),.62,0,0); MSH=((9,9,10),.75,0,0); CHR=((218,221,224),.16,1,0); SAT=((150,153,157),.38,.9,0); DRL=((250,252,255),.12,0,0); LNS=((120,128,138),.06,.6,0); RED=((172,14,18),.10,0,0); RDB=((226,40,34),.10,0,0); RDD=((70,5,8),.10,0,0); AMB=((214,120,30),.14,0,0); PNT=((255,255,255),.34,0,1); GAP=((14,14,15),.8,0,0)
def uniz_front():
    a=Art(); a.line([(0,.925),(.45,.915),(.78,.865)],.006,GAP)
    # kapot kənarı ilə faraları birləşdirən qara zolaq, nazik "skyline" işıqlar
    a.poly([(.0,.885),(.50,.872),(.80,.842),(.955,.862),(.95,.80),(.80,.765),(.56,.795),(.50,.80),(0,.80)],GLS)
    for i in range(9): x=.56+i*.041; t=.05-.0035*i; z=.846-.0032*i-(.004 if i>5 else 0); a.poly([(x,z),(x+.028,z-.003),(x+.018,z-t),(x-.010,z-t+.003)],DRL if i%3!=2 else LNS)
    a.line([(.55,.862),(.80,.834),(.95,.852)],.009,DRL); a.line([(0,.872),(.50,.860)],.005,CHR)
    # nöqtə-matris barmaqlıq: mərkəzə doğru sıxlaşan romblar
    R=np.random.default_rng(4); dz=.034; dx=.052
    for r in range(13):
        z=.785-r*dz*.92
        for c in range(-12,13):
            x=(c+(r%2)*.5)*dx; e=max(abs(x)/(.60-.012*r),abs(z-.60)/.215); f=1-e
            if f<=0: continue
            k=min(1,.28+f*1.35); w,h=dx*.56*k,dz*.52*k*1.0; a.poly([(x-w,z),(x,z+h),(x+w,z),(x,z-h)],GLS,False); w*=.50;h*=.50; a.poly([(x-w,z),(x,z+h),(x+w,z),(x,z-h)],CHR if f>.12 else SAT,False)
    # yan Y-formalı qara əlavələr və yaxın işıq linzaları
    a.poly([(.62,.70),(.945,.745),(.95,.70),(.80,.62),(.93,.44),(.90,.36),(.74,.40),(.70,.58)],GLS); 
    for z,x in((.655,.775),(.60,.765)): a.poly([(x-.035,z-.020),(x+.030,z-.012),(x+.035,z+.022),(x-.030,z+.016)],LNS); a.ell((x,z+.002),.016,.016,DRL)
    a.line([(.93,.725),(.82,.635),(.915,.455)],.010,DRL); a.line([(.70,.58),(.74,.40)],.006,SAT)
    # alt hava girişi və müdafiə lövhəsi
    a.poly([(0,.375),(.58,.375),(.66,.30),(.60,.235),(0,.235)],MSH)
    for i in range(5): a.line([(0,.255+i*.024),(.60,.255+i*.024)],.005,((32,32,34),.5,0,0))
    a.poly([(0,.232),(.60,.232),(.70,.285),(.90,.33),(.92,.27),(.72,.205),(.62,.175),(0,.175)],SAT); a.poly([(0,.172),(.62,.172),(.92,.262),(.99,.20),(.99,.14),(0,.14)],BLK)
    # V loqo
    a.ell((0,.845),.052,.030,CHR,False); a.ell((0,.845),.045,.0245,((24,40,92),.2,.3,0),False); a.line([(-.026,.856),(0,.830),(.026,.856)],.0085,CHR,False)
    a.plate('UNIZ',.425); return a
def uniz_rear():
    a=Art(); a.line([(0,1.045),(.70,1.035),(.80,.98)],.006,GAP); a.line([(.745,.90),(.72,.62),(.60,.555),(0,.55)],.0065,GAP)
    # bütöv arxa işıq zolağı ("işıq qanadları")
    a.poly([(0,1.000),(.55,.995),(.99,1.035),(.99,.89),(.78,.905),(.56,.945),(0,.948)],GLS); a.poly([(0,.990),(.56,.986),(.99,1.020),(.99,.995),(.57,.966),(0,.970)],RED); a.line([(0,.980),(.56,.976),(.98,1.008)],.007,RDB)
    for i in range(6): x=.63+i*.055; a.poly([(x,.958+.004*i),(x+.040,.962+.004*i),(x+.022,.918-.002*i),(x-.014,.922-.002*i)],RDB if i%2 else RED)
    a.text('CHANGAN',(0,.905),.036,CHR,.035); a.text('UNI-Z',(-.56,.68),.036,CHR,.004); a.text('PHEV',(.58,.68),.030,CHR,.003)
    a.poly([(0,.86),(.335,.86),(.36,.80),(.335,.69),(0,.69)],((255,255,255),.42,0,1)); a.line([(.335,.862),(.362,.80),(.335,.688)],.004,GAP); a.line([(0,.862),(.335,.862)],.004,GAP); a.plate('UNIZ',.775)
    a.poly([(0,.50),(.74,.50),(.90,.56),(.99,.56),(.99,.14),(0,.14)],BLK); a.poly([(.76,.50),(.93,.56),(.93,.535),(.78,.455)],RED); a.line([(.80,.487),(.92,.545)],.006,RDB)
    a.poly([(0,.36),(.56,.36),(.70,.30),(.62,.215),(0,.215)],SAT); a.poly([(0,.33),(.46,.33),(.42,.24),(0,.24)],MSH)
    for i in range(6): a.poly([(.05+i*.075,.33),(.062+i*.075,.33),(.057+i*.070,.24),(.045+i*.070,.24)],BLK)
    for x in(.55,.655): a.poly([(x-.042,.300),(x+.042,.310),(x+.036,.236),(x-.036,.230)],CHR); a.poly([(x-.030,.288),(x+.030,.296),(x+.025,.247),(x-.026,.242)],MSH)
    return a
def song_front():
    a=Art(); a.line([(0,.945),(.42,.935),(.74,.895)],.006,GAP)
    # Seal tipli nazik fara + ikiqat U gündüz işığı
    a.poly([(.44,.872),(.62,.892),(.86,.918),(.99,.930),(.99,.845),(.88,.800),(.72,.800),(.56,.822)],GLS); 
    a.line([(.47,.868),(.66,.888),(.93,.914)],.010,DRL); a.line([(.60,.838),(.64,.822),(.74,.826),(.755,.866)],.011,DRL); a.line([(.785,.842),(.815,.822),(.905,.838),(.92,.880)],.011,DRL)
    for x,z in((.685,.855),(.855,.868)): a.ell((x,z),.028,.018,LNS); a.ell((x,z),.016,.011,DRL)
    a.poly([(.99,.84),(.88,.795),(.90,.775),(.99,.80)],GLS)
    # çərçivəsiz barmaqlıq: dörd üfüqi giriş
    for i,(z,w) in enumerate(((.775,.40),(.695,.52),(.615,.60),(.535,.64))):
        a.poly([(0,z+.028),(w-.02,z+.028),(w+.05,z+.004),(w-.03,z-.026),(0,z-.026)],GLS); a.line([(0,z-.024),(w-.035,z-.024),(w+.045,z+.002)],.007,CHR)
        for j in range(24): x=.02+j*.028; 
        for j in range(int(w/.03)): a.line([(.014+j*.03,z+.018),(.014+j*.03,z-.014)],.004,((38,39,42),.35,0,0))
    a.poly([(-.105,.905),(.105,.905),(.105,.855),(-.105,.855)],PNT,False); a.text('BYD',(0,.862),.042,CHR,.008)
    # yan hava pərdələri
    a.poly([(.78,.70),(.93,.745),(.95,.62),(.90,.42),(.80,.40),(.835,.56)],BLK); a.line([(.80,.695),(.855,.56),(.825,.415)],.009,CHR)
    # alt giriş
    a.poly([(0,.385),(.60,.385),(.68,.32),(.60,.245),(0,.245)],MSH)
    for i in range(5): a.line([(0,.268+i*.024),(.61,.268+i*.024)],.005,((34,34,36),.5,0,0))
    a.line([(.90,.335),(.70,.235),(.60,.222),(0,.222)],.022,SAT); a.poly([(0,.208),(.62,.208),(.78,.245),(.99,.32),(.99,.14),(0,.14)],BLK); a.plate('SONG',.455); return a
def song_rear():
    a=Art(); a.line([(.74,.93),(.735,.66),(.62,.575),(0,.57)],.0065,GAP)
    a.poly([(0,.998),(.60,1.002),(.99,1.02),(.99,.905),(.84,.895),(.60,.928),(0,.930)],RDD); a.line([(0,.986),(.62,.990),(.97,1.005)],.007,RDB)
    for i in range(44): x=.10+i*.02; t=.026 if x<.6 else .026+.05*(x-.6); a.line([(x,.975),(x+.006,.962-t*.55)],.0075,RED if i%2 else RDB)
    for i in range(3): a.line([(.70+i*.075,.968),(.755+i*.075,.945),(.70+i*.075,.918)],.010,RDB)
    a.poly([(-.095,.998),(.095,.998),(.095,.930),(-.095,.930)],GLS,False); a.text('BYD',(0,.964),.040,((255,120,110),.2,0,0),.008)
    a.text('SONG PLUS',(-.52,.72),.030,CHR,.004); a.text('DM-i',(.60,.72),.032,CHR,.003)
    a.poly([(0,.87),(.33,.87),(.36,.80),(.33,.705),(0,.705)],((255,255,255),.42,0,1)); a.line([(0,.872),(.33,.872),(.362,.80),(.33,.703)],.004,GAP); a.plate('SONG',.785)
    a.poly([(0,.47),(.62,.47),(.72,.52),(.99,.56),(.99,.14),(0,.14)],BLK); a.poly([(.80,.60),(.95,.64),(.95,.44),(.86,.40),(.83,.50)],GLS); a.line([(.82,.60),(.845,.50),(.87,.41)],.008,CHR); a.poly([(.865,.585),(.93,.602),(.93,.572),(.868,.560)],RED)
    a.poly([(0,.345),(.52,.345),(.62,.30),(.56,.225),(0,.225)],SAT); a.poly([(0,.322),(.45,.322),(.42,.245),(0,.245)],MSH); a.line([(0,.42),(.70,.42)],.006,CHR); return a
def atlas(OUT):
    A=Image.new('RGB',(AW,AH),(255,255,255)); B=Image.new('RGB',(AW,AH),(120,0,0))
    for k,(f,r) in dict(UNIZ=(uniz_front,uniz_rear),SONG=(song_front,song_rear)).items():
        for g,(x,y) in zip((f,r),TILE[k]): c,ro,me,pa=g().out(); A.paste(c,(x,y)); B.paste(Image.merge('RGB',(ro,me,pa)),(x,y))
    for i,k in enumerate(PLATE): A.paste(plate_img(PLATE[k]),(i*(PW+8)+6,PY)); B.paste((110,0,0),(i*(PW+8)+2,PY-4,i*(PW+8)+10+PW,PY+PH+4))
    A.save(f'{OUT}/CARS_a.webp',quality=90,method=6); B.save(f'{OUT}/CARS_b.webp',quality=88,method=6); return A,B
# ---- həndəsə
def field(I,sg,Y,Z): # sg=+1 ön, -1 arxa: xarici səthin sg*x dəyəri
    n=Y.size; o=np.stack([np.full(n,6.*sg),Y.ravel(),Z.ravel()],1); d=np.broadcast_to([-float(sg),0,0],(n,3)); loc,ir,_=I.intersects_location(o,d,multiple_hits=False); h=np.full(n,-9.); h[ir]=loc[:,0]*sg; return h.reshape(Y.shape)
def shell(P,sg,k,r=.30,off=.009):
    T=trimesh.Trimesh(P.reshape(-1,3),np.arange(len(P)*3).reshape(-1,3),process=False); I=RayMeshIntersector(T); st=.0125; ys=np.arange(-108,109)*st; zs=np.arange(.10,1.50,st); Y,Z=np.meshgrid(ys,zs); h=field(I,sg,Y,Z); far=h.max(); bad=(h<far-.62)|((Z<.46)&(h<far-.36))
    H=np.where(bad,far-1.6,h); 
    lo=int(round((.215-zs[0])/st)) # bamperin alt kənarı aşağı uzadılır
    for j in np.nonzero(np.abs(ys)<.93)[0]:
        g=np.nonzero(~bad[:int((.6-zs[0])/st),j])[0]
        if len(g): i=g[0]+1; H[lo-6:i,j]=H[i,j]-.30*st*(i-np.arange(lo-6,i))
    n=int(r/st)|1; C=nd.grey_closing(H,size=(n,n),mode='nearest'); C=np.maximum(C,H); C=nd.gaussian_filter(C,(1.6,2.2),mode='nearest'); C=(C+C[:,::-1])/2; gy=np.gradient(C,st,axis=1); gz=np.gradient(C,st,axis=0); nx=1/np.sqrt(1+gy**2+gz**2); ok=(nx>.30)&(C>far-.55)&(C-H<np.where(np.abs(Y)<.70,.6,np.where(np.abs(Y)<.80,.15,.035)))&(Z<1.10)&(Z>.213)&(np.abs(Y)<.985)
    lab,_=nd.label(ok); ok=lab==lab[int((.6-.1)/st),len(ys)//2]; ok=nd.binary_fill_holes(nd.binary_opening(ok,iterations=2)); Fs=nd.gaussian_filter(ok.astype(float),2.8)-.5; ok=Fs>0; ed=nd.distance_transform_edt(ok)*st; b_=np.clip(ed/.05,0,1); X=C+off*b_-.004*np.clip(1-ed/.03,0,1); M=nd.maximum_filter(H,5); X=np.where(ed>.03,nd.gaussian_filter(np.maximum(X,M+.007*b_),1.),X); X=np.where(ed>.03,np.maximum(X,nd.maximum_filter(H,3)+.004),X); G=nd.gaussian_filter(X,2.8); gy=np.gradient(G,st,axis=1); gz=np.gradient(G,st,axis=0); nx=1/np.sqrt(1+gy**2+gz**2)
    N=np.stack([nx*sg,-gy*nx,-gz*nx],-1); V=np.stack([X*sg,Y,Z],-1); u=(Y*sg/WY+.5); v=(Z-Z0)/WZ; tx,ty=TILE[k][0 if sg>0 else 1]; UV=np.stack([(tx+u*TW)/AW,1-(ty+(1-v)*TH)/AH],-1)
    a=ok[:-1,:-1]|ok[1:,:-1]|ok[:-1,1:]|ok[1:,1:]; i,j=np.nonzero(a); q=lambda M:np.concatenate([np.stack([M[i,j],M[i,j+1],M[i+1,j+1]],1),np.stack([M[i,j],M[i+1,j+1],M[i+1,j]],1)])
    A=np.concatenate([q(V),q(N),q(UV)],-1); f=q(Fs); full=(f>0).all(1); out=[A[full]]
    for t in np.nonzero(~full&(f>0).any(1))[0]:   # sərhəd üçbucaqları F=0 xətti üzrə hamar kəsilir
        r=[]
        for e in range(3):
            b=(e+1)%3
            if f[t,e]>0: r.append(A[t,e])
            if (f[t,e]>0)!=(f[t,b]>0): k_=f[t,e]/(f[t,e]-f[t,b]); r.append(A[t,e]+(A[t,b]-A[t,e])*k_)
        for e in range(1,len(r)-1): out.append(np.stack([r[0],r[e],r[e+1]])[None])
    A=np.concatenate(out); return A[...,:3],A[...,3:6],A[...,6:8],(X*sg,ed>.035,ys[0],zs[0],st,sg)
def under(P,g): # qabığın düz altında qalan köhnə üzlər
    X,ok,y0,z0,st,sg=g
    if P.ndim==3: return under(P[:,0],g)&under(P[:,1],g)&under(P[:,2],g)
    c=P; j=np.round((c[:,1]-y0)/st).astype(int); i=np.round((c[:,2]-z0)/st).astype(int); r=(i>=0)&(i<X.shape[0])&(j>=0)&(j<X.shape[1]); i=i.clip(0,X.shape[0]-1); j=j.clip(0,X.shape[1]-1); return r&ok[i,j]&((c[:,0]-X[i,j])*sg>-.07)
def cut(P,N,C,U,n,d): # üçbucaqları n·p=d müstəvisi üzrə bölür (rəng sərhədi düz alınsın)
    s=P@np.asarray(n,float)-d; mx=(s>1e-6).any(1)&(s<-1e-6).any(1); out=[[P[~mx]],[N[~mx]],[C[~mx]],[U[~mx]]]
    for t in np.nonzero(mx)[0]:
        for sg in(1,-1):
            q=[]
            for a in range(3):
                b=(a+1)%3; sa,sb=s[t,a]*sg,s[t,b]*sg
                if sa>=0: q.append((P[t,a],N[t,a],U[t,a]))
                if (sa>0)!=(sb>0) and abs(sa-sb)>1e-9 and sa*sb<0: k=sa/(sa-sb); q.append(tuple(M[t,a]+(M[t,b]-M[t,a])*k for M in(P,N,U)))
            for i in range(1,len(q)-1):
                for l,v in zip((0,1,3),range(3)): out[l].append(np.stack([q[0][v],q[i][v],q[i+1][v]])[None])
                out[2].append(C[t][None])
    return tuple(np.concatenate(o) for o in out)
def rearglass(P,z0,z1,w): # modeldə çatışmayan arxa şüşə: ətraf səthdən hamar davam
    T=trimesh.Trimesh(P.reshape(-1,3),np.arange(len(P)*3).reshape(-1,3),process=False); I=RayMeshIntersector(T); st=.02; Y,Z=np.meshgrid(np.arange(-w,w+.001,st),np.arange(z0,z1,st)); h=field(I,-1,Y,Z); C=nd.grey_closing(h,size=(1,2*int(w/st)+1),mode='nearest'); hole=h<C-.07; hole&=np.abs(Y)<w-.36*(Z-z0); hole=nd.binary_opening(hole,iterations=1); lb,_=nd.label(hole); hole=lb==lb[len(lb)//2,lb.shape[1]//2]; hole=nd.binary_dilation(hole,iterations=2); X=np.where(hole,C,h)
    for _ in range(4000): m=(np.roll(X,1,0)+np.roll(X,-1,0)+np.roll(X,1,1)+np.roll(X,-1,1))/4; X[1:-1,1:-1]=np.where(hole,m,X)[1:-1,1:-1]
    gy=np.gradient(X,st,axis=1); gz=np.gradient(X,st,axis=0); nx=1/np.sqrt(1+gy**2+gz**2); N=np.stack([-nx,-gy*nx,-gz*nx],-1); V=np.stack([-X,Y,Z],-1); a=hole[:-1,:-1]&hole[1:,:-1]&hole[:-1,1:]&hole[1:,1:]; i,j=np.nonzero(a); q=lambda M:np.concatenate([np.stack([M[i,j],M[i,j+1],M[i+1,j+1]],1),np.stack([M[i,j],M[i+1,j+1],M[i+1,j]],1)]); return q(V),q(N)
def plate(P,k,sg,z,w=.52,h=.112,y0=0):
    T=trimesh.Trimesh(P.reshape(-1,3),np.arange(len(P)*3).reshape(-1,3),process=False); I=RayMeshIntersector(T); Y,Z=np.meshgrid(np.linspace(y0-w/2,y0+w/2,9),np.linspace(z-h/2,z+h/2,5)); H=field(I,sg,Y,Z); lo,hi=np.percentile(H[:2],85),np.percentile(H[-2:],85); lo,hi=max(lo,hi-.05),max(hi,lo-.05); m=max(0,(H-np.linspace(lo,hi,5)[:,None]).max()); m=min(m,.03); x0,x1=lo+m+.006,hi+m+.006; u0,v0,u1,v1=plate_uv(k); l,r=(y0-w/2)*1,(y0+w/2)*1
    if sg<0: l,r=r,l
    A=[(x0*sg,l,z-h/2),(x0*sg,r,z-h/2),(x1*sg,r,z+h/2),(x1*sg,l,z+h/2)]; U=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]; n=np.array([sg*h,0,-(x1-x0)]); n/=np.linalg.norm(n); V=np.array([[A[0],A[1],A[2]],[A[0],A[2],A[3]]]); return V,np.broadcast_to(n,(2,3,3)).copy(),np.array([[U[0],U[1],U[2]],[U[0],U[2],U[3]]])
if __name__=='__main__':
    import sys; os.makedirs(sys.argv[1],exist_ok=True); atlas(sys.argv[1])[0].save(sys.argv[1]+'/a.png')
