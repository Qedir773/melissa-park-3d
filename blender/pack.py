# npz -> qruplar (material, tavan, hissə, otaq) -> qablaşdırma üçün xam bufer + lightmap webp. İstifadə: pack.py <bake> <raw> <web/public/m> [səhnələr]
import sys,json,os,re,numpy as np; from PIL import Image
B,RAW,OUT=sys.argv[1:4]; KS=sys.argv[4:] or 'A B C S E F X SEC END GND GEND ROOF SITE'.split()
RT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M=json.load(open(RT+'/web/public/materials.json')); PH=os.environ['PH']; os.makedirs(RAW,exist_ok=True); os.makedirs(OUT,exist_ok=True)
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
PHM={}
_av={}
def avg(p):
    if p not in _av: _av[p]=lin(np.asarray(Image.open(p).convert('RGB').resize((64,64)))/255.).mean((0,1))
    return _av[p]
def phmat(n):
    """ph_<model>_<mat> -> teksturalar"""
    if n in PHM: return PHM[n]
    for mod in sorted(os.listdir(PH+'/mod'),key=len,reverse=True):
        if n.startswith('ph_'+mod+'_') or n=='ph_'+mod:
            g=json.load(open(f'{PH}/mod/{mod}/{mod}.gltf')); mn=n[len('ph_'+mod+'_'):]
            for m in g['materials']:
                if m['name']==mn or m['name'].replace('ph_'+mod+'_','')==mn:
                    tx=lambda r: None if not r else g['images'][g['textures'][r['index']].get('source',0)]['uri']
                    pb=m.get('pbrMetallicRoughness',{}); d=dict(cut=m.get('alphaMode')in('MASK','BLEND') or 'opacity' in str(tx(pb.get('baseColorTexture'))),two=bool(m.get('doubleSided')),rf=pb.get('roughnessFactor',1),mf=pb.get('metallicFactor',1),col=pb.get('baseColorFactor',[1,1,1,1])[:3])
                    os.makedirs(RT+'/web/public/ph',exist_ok=True)
                    for key,r in(('map',pb.get('baseColorTexture')),('n',m.get('normalTexture')),('orm',pb.get('metallicRoughnessTexture'))):
                        u=tx(r)
                        if not u: continue
                        fn=os.path.splitext(os.path.basename(u))[0]; im=Image.open(f'{PH}/mod/{mod}/{u}'); sz=1024 if key=='map' and mod in('pachira_aquatica_01','mid_century_lounge_chair') else 512
                        im=im.convert('RGBA' if key=='map' and d['cut'] else 'RGB').resize((sz,sz),Image.LANCZOS); im.save(f'{RT}/web/public/ph/{fn}.webp',quality=82 if key=='map' else 78); d[key]=fn
                        if key=='map': d['avg']=[float(x) for x in avg(f'{PH}/mod/{mod}/{u}')*np.array(d['col'])]
                    PHM[n]=d; return d
    print('PH tapilmadi',n); return None
from scipy.ndimage import uniform_filter
def fill(a):
    """boş teksellərə qonşu orta rəngi (push-pull)"""
    w=(a.sum(-1)>0).astype(np.float32); lv=[(a*w[...,None],w)]
    while lv[-1][1].shape[0]>1:
        c,m=lv[-1]; h=m.shape[0]//2; c2=c[:h*2,:h*2].reshape(h,2,h,2,-1).sum((1,3)); m2=m[:h*2,:h*2].reshape(h,2,h,2).sum((1,3)); k=np.maximum(m2,1e-6); lv.append((c2/k[...,None]*(m2>0)[...,None],(m2>0).astype(np.float32)))
        lv[-1]=(lv[-1][0],lv[-1][1])
    up=lv[-1][0]
    for c,m in lv[-2::-1]:
        u=np.repeat(np.repeat(up,2,0),2,1); u=uniform_filter(u,(3,3,1),mode='nearest'); u=np.pad(u,((0,max(0,m.shape[0]-u.shape[0])),(0,max(0,m.shape[1]-u.shape[1])),(0,0)),mode='edge')[:m.shape[0],:m.shape[1]]; up=np.where(m[...,None]>0,c,u)
    return up
def smooth(d,it=10):
    """küncdə hesablanan işığın səs-küyünü səth boyunca hamarla (normal fərqinə görə çəkili)"""
    pos=d['pos']; tri=d['tri']; nor=d['nor']; o=np.asarray(d['src'])
    if len(o)==len(tri):
        vo=np.zeros(len(pos),np.int64); vo[tri.ravel()]=np.repeat(o,3)
    else: vo=o
    key=np.c_[np.round(pos*2500).astype(np.int64),np.round(nor*2.2).astype(np.int64),vo]; _,f,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); n=len(f); cnt=np.bincount(inv,minlength=n).astype(np.float64)
    N=np.stack([np.bincount(inv,nor[:,c],n) for c in range(3)],1); N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]; P=pos[f]
    t=inv[tri]; e=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); e=e[e[:,0]!=e[:,1]]; e=np.unique(np.sort(e,1),axis=0); a,b=e.T; L=np.linalg.norm(P[a]-P[b],axis=1); w=np.clip((N[a]*N[b]).sum(1),0,1)**4*np.exp(-L/.12); W=np.bincount(a,w,n)+np.bincount(b,w,n)
    out={}
    for m in('v_sky','v_lamp','v_sun'):
        if m not in d: continue
        v=np.asarray(d[m],np.float64); q=np.stack([np.bincount(inv,v[:,c],n)/cnt for c in range(v.shape[1])],1)
        for _ in range(it): q=np.stack([(q[:,c]*(.35+0*W)+np.bincount(a,w*q[b,c],n)+np.bincount(b,w*q[a,c],n))/(.35+W) for c in range(q.shape[1])],1)
        out[m]=q[inv].astype(np.float32)
    return out
def grow(m,e):
    from scipy.ndimage import maximum_filter
    mx_=maximum_filter(e,17)
    for _ in range(6): m=m|(binary_dilation(m)&(e<.5*mx_))
    return m
def islands(d,H):
    """dar adalar (qapı/pəncərə çərçivələri): uzununa hamarlama üçün sahələr"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    lm=d['lm']; tri=d['tri']; _,inv=np.unique(np.round(lm*H*8).astype(np.int64),axis=0,return_inverse=True); inv=inv.ravel(); t=inv[tri]; n=inv.max()+1; i=np.r_[t[:,0],t[:,1]]; j=np.r_[t[:,1],t[:,2]]; nc,lb=connected_components(coo_matrix((np.ones(len(i)),(i,j)),shape=(n,n)),directed=False)
    L=lb[inv]; x=lm[:,0]*H; y=(1-lm[:,1])*H; lo=np.full((nc,2),1e9); hi=np.full((nc,2),-1e9); np.minimum.at(lo,L,np.c_[x,y]); np.maximum.at(hi,L,np.c_[x,y]); return lo,hi
def dead(d,e,H,steel=-1):
    """bütövlükdə qaranlıq adalar -> 3D-də ən yaxın işıqlı səthlər"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
    lm=d['lm']; tri=d['tri']; _,inv=np.unique(np.round(lm*H*8).astype(np.int64),axis=0,return_inverse=True); inv=inv.ravel(); t=inv[tri]; n=inv.max()+1; i=np.r_[t[:,0],t[:,1]]; j=np.r_[t[:,1],t[:,2]]; nc,lb=connected_components(coo_matrix((np.ones(len(i)),(i,j)),shape=(n,n)),directed=False)
    T=lb[t[:,0]]; P=d['pos'][tri].mean(1); N=d['nor'][tri].mean(1); uv=lm[tri].mean(1); X=np.clip((uv[:,0]*H).astype(int),0,H-1); Y=np.clip(((1-uv[:,1])*H).astype(int),0,H-1); a=lm[tri]*H; u_=a[:,1]-a[:,0]; v_=a[:,2]-a[:,0]; ar=np.abs(u_[:,0]*v_[:,1]-u_[:,1]*v_[:,0])/2
    v=e[Y,X]; W=np.bincount(T,ar,nc)+1e-9; m=np.bincount(T,ar*v,nc)/W; x=lm[tri][:,:,0]*H; y=(1-lm[tri][:,:,1])*H; lit=(v>.05)&(ar>20); kd=cKDTree(np.c_[P,N*.6][lit]); LX_,LY_=X[lit],Y[lit]; out=[]
    if steel>=0:   # lift qapıları: bütün polad lövhələr eyni işıq (yarısı qaranlıq qalmasın)
        st=(d['mat']==steel)&(np.abs(N[:,2])<.3); cs=np.unique(T[st&(ar>60)]); L_=[]
        for c in cs:
            s=T==c; ce=(P[s]*ar[s,None]).sum(0)/ar[s].sum(); no=(N[s]*ar[s,None]).sum(0)/ar[s].sum()
            if no[0]>-.8: continue
            _,q=kd.query(np.r_[ce+[-.02,0,0],no*.6],k=30); q=q[d['mat'][lit][q]!=steel][:10]; L_.append((s,ce,c,q))
        if L_:
            qa=np.concatenate([l[3] for l in L_])
            for s,ce,c,_ in L_: out.append((int(np.floor(y[s].min())),int(np.ceil(y[s].max())),int(np.floor(x[s].min())),int(np.ceil(x[s].max())),LY_[qa],LX_[qa],ce,W[c]))
        m[cs]=1
    for c in np.where((m<.02)&(W>1.5))[0]:
        s=T==c; q0=e[max(0,int(y[s].min())):int(np.ceil(y[s].max())),max(0,int(x[s].min())):int(np.ceil(x[s].max()))]
        if W[c]<=300:   # kiçik gizli üz: yalnız öz teksellərinə bax
            q1=e[int(np.ceil(y[s].min()-.3)):int(np.floor(y[s].max()+.3)),int(np.ceil(x[s].min()-.3)):int(np.floor(x[s].max()+.3))]; q0=q1 if q1.size else q0
            if np.median(q0)>.022: continue
        elif q0.size==0 or (q0>.022).mean()>.04: continue
        ce=(P[s]*ar[s,None]).sum(0)/ar[s].sum(); no=(N[s]*ar[s,None]).sum(0)/ar[s].sum(); _,q=kd.query(np.r_[ce,no*.6],k=10); out.append((int(np.floor(y[s].min())),int(np.ceil(y[s].max())),int(np.floor(x[s].min())),int(np.ceil(x[s].max())),LY_[q],LX_[q],ce,W[c]))
    return out
def thin(a,isl,W=15):
    from scipy.ndimage import gaussian_filter1d
    H=a.shape[0]; k=0
    for (x0,y0),(x1,y1) in zip(*isl):
        w,h=x1-x0,y1-y0
        if W<min(w,h)<=W*4.6 and max(w,h)<=W*12:
            X0,X1,Y0,Y1=int(np.floor(x0)),int(np.ceil(x1)),int(np.floor(y0)),int(np.ceil(y1)); q=a[Y0:Y1,X0:X1]
            if q.size:
                g_=gaussian_filter1d(gaussian_filter1d(q,W*.17,axis=0,mode='nearest'),W*.17,axis=1,mode='nearest'); a[Y0:Y1,X0:X1]=g_
            continue
        if min(w,h)>W or max(w,h)<3: continue
        X0,X1,Y0,Y1=int(np.floor(x0)),int(np.ceil(x1)),int(np.floor(y0)),int(np.ceil(y1)); ax=1 if w>=h else 0; p=a[Y0:Y1,X0:X1]
        if p.size==0: continue
        m=p.shape[1-ax]; c=np.sort(p,axis=1-ax); c=c[m//4:max(m//4+1,m-m//4)] if ax==1 else c[:,m//4:max(m//4+1,m-m//4)]; c=c.mean(1-ax,keepdims=True); c=gaussian_filter1d(c,5 if max(w,h)>24 else 2,axis=ax,mode='nearest')
        a[max(0,Y0-1):Y1+1,max(0,X0-1):X1+1]=np.pad(np.repeat(c,m,1-ax),((min(1,Y0),1),(min(1,X0),1),(0,0)),mode='edge')[:a[max(0,Y0-1):Y1+1].shape[0],:a[0,max(0,X0-1):X1+1].shape[0]]; k+=1
    return k
def inner(a,isl,sc,a0,e):
    """boş teksellər əvvəlcə öz adasının içindən dolur (qonşu adanın işığı sızmasın)"""
    from scipy.ndimage import distance_transform_edt as edt
    for (x0,y0),(x1,y1) in zip(*isl):
        w=(slice(int(y0/sc),int(np.ceil(y1/sc))),slice(int(x0/sc),int(np.ceil(x1/sc)))); q=a[w]
        if q.size==0: continue
        z=q.sum(-1)==0
        if z.all(): b=e[w]; ok=b>=max(.03,.6*float(b.max())); q[ok]=np.maximum(a0[w][ok],2e-5); z=~ok   # tam örtülmüş nazik ada: öz işıqlı teksellərindən
        if z.any() and not z.all(): ix=edt(z,return_indices=True)[1]; q[...]=q[ix[0],ix[1]]
def texmap(d,H):
    """hər teksel üçün dünya mövqeyi və normalı (L sinfi)"""
    PM=np.full((H,H,3),np.nan,np.float32); NM=np.zeros((H,H,3),np.float32); t=d['tri']; U=np.stack([d['lm'][t][:,:,0]*H,(1-d['lm'][t][:,:,1])*H],-1)-.5; X=d['pos'][t]; N=d['nor'][t].mean(1)
    for u,x,n in zip(U,X,N):
        x0,y0=np.maximum(np.floor(u.min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(u.max(0)).astype(int)+1,H)
        den=(u[1,1]-u[2,1])*(u[0,0]-u[2,0])+(u[2,0]-u[1,0])*(u[0,1]-u[2,1])
        if abs(den)<1e-9 or x1<=x0 or y1<=y0: continue
        gx=np.arange(x0,x1)[None,:]; gy=np.arange(y0,y1)[:,None]; a=((u[1,1]-u[2,1])*(gx-u[2,0])+(u[2,0]-u[1,0])*(gy-u[2,1]))/den; b=((u[2,1]-u[0,1])*(gx-u[2,0])+(u[0,0]-u[2,0])*(gy-u[2,1]))/den; c=1-a-b; ep=.05*max(np.hypot(*(u[1]-u[0])),np.hypot(*(u[2]-u[1])),np.hypot(*(u[0]-u[2])))/abs(den); m=(a>-ep)&(b>-ep)&(c>-ep)
        if m.any(): PM[y0:y1,x0:x1][m]=(a[...,None]*x[0]+b[...,None]*x[1]+c[...,None]*x[2])[m]; NM[y0:y1,x0:x1][m]=n
    return PM,NM
def rim(a,PM):
    """adalararası tekselə ən yaxın öz teksel (kənar hamarlanması qonşu adanı oxumasın)"""
    from scipy.ndimage import distance_transform_edt as edt
    g=np.isnan(PM[...,0]); d,ix=edt(g,return_indices=True); w=g&(d<4); o=a.copy(); o[w]=a[ix[0][w],ix[1][w]]; return o
def gap(a,PM,sc):
    """yarım ölçülü xəritə: adalararası tekselə qonşuların tündü (günəş ağ xətt kimi sızmasın)"""
    from scipy.ndimage import minimum_filter
    h=a.shape[0]; v=~np.isnan(PM[...,0]); im=v[:h*sc,:h*sc].reshape(h,sc,h,sc).all((1,3)); b=np.where(im[...,None],a,np.inf); mn=minimum_filter(b,(3,3,1),mode='nearest'); g=~im&np.isfinite(mn[...,0]); a=a.copy(); a[g]=mn[g]; return a
def outr(p,rooms,e=.015):
    """nöqtə heç bir otağın daxilində deyil"""
    return np.min([np.max([r[1]-p[...,0],p[...,0]-r[3],r[2]-p[...,1],p[...,1]-r[4]],axis=0) for r in rooms],axis=0)>e
def trims(D,mats,rooms,PM,NM,LMS):
    """tərsinə çevrilmiş plintus/karniz: üzü otağa çevir, işığı ən yaxın divardan götür"""
    from scipy.spatial import cKDTree
    ti=[i for i,n in enumerate(mats) if n.split('.')[0]=='trim']; f=np.nonzero(np.isin(D['mat'],ti))[0]
    if not len(f): return 0
    t=D['tri'][f]; X=D['pos'][t]; g=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); g/=np.maximum(np.linalg.norm(g,axis=1),1e-12)[:,None]; c=X.mean(1); h=g*np.array([1,1,0]); h/=np.maximum(np.linalg.norm(h,axis=1),1e-9)[:,None]; up=np.abs(g[:,2])>=.97; bad=np.zeros(len(f),bool)
    for w in(.05,.08,.10,.13): bad|=outr(c+h*w,rooms)&~outr(c-h*w,rooms)&~up   # nazik arakəsmədə uzaq nöqtə qonşu otağa düşür
    bad|=up&(((c[:,2]>2)&(g[:,2]>0))|((c[:,2]<.2)&(g[:,2]<0)))
    v=np.unique(t[bad]); fb=np.isin(t,v).any(1); fb=f[fb]; v=np.unique(D['tri'][fb]); D['tri'][fb]=D['tri'][fb][:,::-1]; D['nor'][v]*=-1
    ok=~np.isnan(PM[...,0])&(LMS['lamp'].max(-1)+LMS['sky'].max(-1)>.03); ok&=~outr(np.nan_to_num(PM)+NM*.03,rooms); iy,ix=np.nonzero(ok); s=slice(None,None,5); iy,ix=iy[s],ix[s]; kd=cKDTree(np.c_[PM[iy,ix],NM[iy,ix]*.12]); n=D['nor'][v].copy(); n[:,2]*=.25; n/=np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]
    _,q=kd.query(np.c_[D['pos'][v]+n*.05,n*.12],k=8)
    for m in LMS:
        if 'v_'+m in D: r=LMS[m]; k_=PM.shape[0]//r.shape[0]; D['v_'+m][v]=np.median(r[iy[q]//k_,ix[q]//k_],axis=1)[:,:D['v_'+m].shape[1]]
    return len(fb)
def octq(n): return np.clip(np.round(n*127),-127,127).astype(np.int8)
def apart(D,step=.0008,r=.02):
    """eyni müstəvidə üst-üstə düşən üzləri aralayır: kiçik üz normal boyunca 0.8 mm qalxır (titrəmənin qarşısı)"""
    X=[];S_=[];W=[];Q=[]
    for ci,d in enumerate(D):
        X.append(d['pos'][d['tri']]); S_.append(np.asarray(d['src'])); W.append(np.full(len(d['tri']),ci)); Q.append(np.arange(len(d['tri'])))
    X,S_,W,Q=map(np.concatenate,(X,S_,W,Q)); n=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); ar=np.linalg.norm(n,axis=1)/2; n=n/np.maximum(ar*2,1e-12)[:,None]; tot=0
    for ax in range(3):
        u=[i for i in range(3) if i!=ax]
        for sg in(1,-1):
            I=np.where((n[:,ax]*sg>.9995)&(ar>2e-4))[0]; h=X[I][:,:,ax].mean(1); o=np.argsort(h); I=I[o]; h=h[o]
            for G in np.split(I,np.where(np.diff(h)>.0004)[0]+1):
                ss=np.unique(S_[G])
                if len(ss)<2: continue
                q=X[G][:,:,u]; lo=q.min((0,1)); sh=((q.max((0,1))-lo)/r).astype(int)+2; bm={}
                if sh[0]*sh[1]>6e6: continue
                for g,t in zip(G,q):
                    a0=((t.min(0)-lo)/r).astype(int); a1=((t.max(0)-lo)/r).astype(int)+1; A,C=np.meshgrid((np.arange(a0[0],a1[0])+.5)*r+lo[0],(np.arange(a0[1],a1[1])+.5)*r+lo[1],indexing='ij')
                    e=[(t[(i+1)%3,0]-t[i,0])*(C-t[i,1])-(t[(i+1)%3,1]-t[i,1])*(A-t[i,0]) for i in range(3)]; c=(e[0]>-1e-9)&(e[1]>-1e-9)&(e[2]>-1e-9)|(e[0]<1e-9)&(e[1]<1e-9)&(e[2]<1e-9)
                    if not c.any(): continue
                    b=bm.setdefault(int(S_[g]),np.zeros(sh,bool)); b[a0[0]:a1[0],a0[1]:a1[1]]|=c
                L=np.full(sh,-1,np.int8)
                for s_ in sorted(bm,key=lambda z:-bm[z].sum()):
                    b=bm[s_]; w=L[b]; v=int(w.max())+1 if (w>=0).sum()>2 else 0; L[b]=np.maximum(L[b],v)
                    if v:
                        for g in G[S_[G]==s_]: d=D[W[g]]; d.setdefault('_mv',{}).update({int(j):(ax,sg*step*v) for j in d['tri'][Q[g]]}); tot+=1
    for d in D:
        for j,(ax,v) in d.pop('_mv',{}).items(): d['pos'][j,ax]+=v
    return tot
def lines(Q):
    """hər ox boyu düz xətlərdə duran təpələr: açar -> sıralanmış mövqelər"""
    out=[]
    for ax in range(3):
        u=[i for i in range(3) if i!=ax]; k=Q[:,u[0]].astype(np.int64)*65536+Q[:,u[1]]; o=np.lexsort((Q[:,ax],k)); kk=k[o]; uk,st=np.unique(kk,return_index=True); out.append((uk,np.r_[st,len(kk)],Q[o,ax].astype(np.int64)))
    return out
def tjoin(d,Q,LN,mn=40):
    """T-birləşmələr: başqa üzün təpəsi tilin ortasına düşürsə üçbucağı orada böl (çat və əsmə qalmasın)"""
    tri=d['tri']; nt=len(tri); nv=len(d['pos']); va=[a for a in d if isinstance(d[a],np.ndarray) and d[a].ndim>=1 and len(d[a])==nv and a!='tri' and d[a].dtype.kind=='f']; ta=[a for a in d if isinstance(d[a],np.ndarray) and len(d[a])==nt and a not in va and a!='tri']
    todo={}; E=Q[tri].astype(np.int64)
    for e in range(3):
        a,b=E[:,e],E[:,(e+1)%3]; df=np.abs(a-b)
        for ax in range(3):
            u=[i for i in range(3) if i!=ax]; I=np.where((df[:,u[0]]==0)&(df[:,u[1]]==0)&(df[:,ax]>mn))[0]
            if not len(I): continue
            uk,st,ps=LN[ax]; k=a[I][:,u[0]]*65536+a[I][:,u[1]]; j=np.searchsorted(uk,k); lo=np.minimum(a[I,ax],b[I,ax]); hi=np.maximum(a[I,ax],b[I,ax])
            for t,g,l,h in zip(I,j,lo,hi):
                z=ps[st[g]:st[g+1]]; z=z[(z>l+3)&(z<h-3)]
                if len(z): z=np.unique(z); z=z[np.r_[True,np.diff(z)>2]]; todo.setdefault(int(t),{})[e]=(ax,z)
    if not todo: return 0
    nV={a:[] for a in va}; nQ=[]; T=[]; tt=[]; base=nv; tot=0; keep=np.ones(nt,bool)
    def new(i,j,f,q):
        nonlocal base
        for a in va: g=lambda x:d[a][x] if x<nv else nV[a][x-nv]; nV[a].append(np.asarray(g(i)*(1-f)+g(j)*f,d[a].dtype))
        nQ.append(q); base+=1; return base-1
    for t,ed in todo.items():
        poly=[]
        for e in range(3):
            i,j=int(tri[t,e]),int(tri[t,(e+1)%3]); poly.append((i,e))
            if e in ed:
                ax,z=ed[e]; a,b=int(Q[i,ax]),int(Q[j,ax]); z=z if b>a else z[::-1]
                for p in z: q=Q[i].copy(); q[ax]=p; poly.append((new(i,j,(p-a)/(b-a),q),e))
        # çoxbucaqlı -> üçbucaqlar: hər dəfə düz xətt üstündə olmayan ən kök qulaq
        gq=lambda x:(Q[x] if x<nv else nQ[x-nv]).astype(float); L=[p[0] for p in poly]; X={x:gq(x) for x in L}; keep[t]=False
        nrm=np.cross(X[int(tri[t,1])]-X[int(tri[t,0])],X[int(tri[t,2])]-X[int(tri[t,0])])
        while len(L)>3:
            best=-1;bi=0
            for i in range(len(L)):
                a,b,c=X[L[i-1]],X[L[i]],X[L[(i+1)%len(L)]]; A=float(np.dot(np.cross(b-a,c-b),nrm)); m=max(((a-b)**2).sum(),((b-c)**2).sum(),((c-a)**2).sum()); s_=A/m if A>1e-6*abs(float(nrm@nrm)) *1e-3 else -1
                if s_>best: best=s_;bi=i
            if best<=0: break
            T.append((L[bi-1],L[bi],L[(bi+1)%len(L)])); tt.append(t); L.pop(bi)
        T.append(tuple(L[:3])); tt.append(t); tot+=1
    for a in va: d[a]=np.concatenate([d[a],np.array(nV[a],d[a].dtype).reshape(-1,*d[a].shape[1:])]) if nV[a] else d[a]
    d['_q']=np.concatenate([Q,np.array(nQ,Q.dtype).reshape(-1,3)]) if nQ else Q
    for a in ta: d[a]=np.concatenate([d[a][keep],d[a][np.array(tt)]])
    d['tri']=np.concatenate([tri[keep],np.array(T,tri.dtype)]); return tot
for k in KS:
    J=json.load(open(f'{B}/{k}.json')); src={int(a):b for a,b in J['src'].items()}; mx={}
    GD={c:dict(np.load(f'{B}/{k}_{c}.npz')) for c in 'LP' if c in J['mats']}
    # E dəhlizində 2E mənzilinin qapı təbəqəsi öz yerinə (8.35 -> 8.30); taxta damarı qapı boyunca şaquli getsin
    for q_ in [i for i,v in src.items() if v['part'].startswith('leaf:x:8.350')]:
        src[q_]['part']=src[q_]['part'].replace('8.350','8.300')
        for z_ in GD.values(): z_['pos'][np.unique(z_['tri'][z_['src']==q_]),1]-=.05
    for c_,g_ in GD.items():
        nm_=[q.split('.')[0] for q in J['mats'][c_]]; tall=np.array([i for i,v in src.items() if v['box'][5]-v['box'][2]>.9 or k in 'FE'])
        t_=g_['tri'][np.isin(g_['mat'],[i for i,q in enumerate(nm_) if q=='door_entry'])|(np.isin(g_['mat'],[i for i,q in enumerate(nm_) if q=='walnut'])&np.isin(g_['src'],tall))]
        if len(t_):
            sw=np.zeros(len(g_['pos']),bool); p_,w_=g_['pos'][t_],g_['uv'][t_]; e1,e2=p_[:,1,2]-p_[:,0,2],p_[:,2,2]-p_[:,0,2]; u1,u2=w_[:,1]-w_[:,0],w_[:,2]-w_[:,0]; du=np.abs(e1*u2[:,1]-e2*u1[:,1]); dv=np.abs(e1*u2[:,0]-e2*u1[:,0]); sw[t_[dv<du]]=True
            print(k,c_,'cevrilen damar tepe',int(sw.sum()),'/',len(np.unique(t_))); g_['uv'][sw]=g_['uv'][sw][:,::-1]
    if k in 'ABCSEFX': print(k,'aralanan ucbucaq',apart(list(GD.values())))
    msk=None; isl=None
    if os.path.exists(f'{B}/{k}_sky.npy'):
        from scipy.ndimage import binary_dilation,binary_opening
        e=np.load(f'{B}/{k}_sky.npy').astype(np.float32).max(-1)+(np.load(f'{B}/{k}_lamp.npy').astype(np.float32).max(-1) if os.path.exists(f'{B}/{k}_lamp.npy') else 0)
        dl=dict(np.load(f'{B}/{k}_L.npz')); isl=islands(dl,e.shape[0]) if k!='SITE' else None; PN=texmap(dl,e.shape[0]) if k in 'ABCSEF' else None
        if PN and k in 'ABCS':   # divarın otaqdan kənarda qalan hissəsinə çöl işığı düşür: görünmür, sıfırlansın
            RM=J['info']['rooms']; ou=outr(np.nan_to_num(PN[0])+PN[1]*.02,RM)&(np.abs(PN[1][...,2])<.3)&~np.isnan(PN[0][...,0]); no_=0
            for (x0,y0),(x1,y1) in zip(*isl):
                w=(slice(int(y0),int(np.ceil(y1))),slice(int(x0),int(np.ceil(x1)))); o_=ou[w]
                if o_.any() and ((~o_)&~np.isnan(PN[0][w][...,0])).sum()>6: e[w][o_]=0; no_+=1
        dk=e<(.022 if k in 'ABCSEFX' else .008); dk=binary_opening(dk,np.ones((3,3))); msk=dk|binary_dilation(dk,iterations=1); msk=grow(msk,e) if k in 'ABCSEFX' else msk;  DD=dead(dl,e,e.shape[0],J['mats']['L'].index('steel') if k in 'FX' and 'steel' in J['mats']['L'] else -1) if k in 'ABCSEFX' else []; PN=texmap(dl,e.shape[0]) if k in 'ABCSEF' else None
        if k=='SITE':   # binanın altındakı qaranlıq piksellər divar dibinə sızmasın
            from PIL import ImageDraw
            H=e.shape[0]; L_=dl['lm']; kx,ky=(np.linalg.lstsq(np.c_[dl['pos'][:,c],np.ones(len(L_))],L_[:,c],rcond=None)[0] for c in(0,1)); im=Image.new('1',(H,H)); dr=ImageDraw.Draw(im)
            for b in json.load(open(f'{OUT}/../world.json'))['blocks']: dr.polygon([((x*kx[0]+kx[1])*H,(1-(y*ky[0]+ky[1]))*H) for x,y in b['pts']],fill=1)
            ic=np.asarray(im); m_=ic&(e<.12); msk=msk|(grow(m_|(dk&ic),e)&ic); msk|=binary_dilation(msk&ic)&ic; print('SITE bina alti',int(ic.sum()),int((msk&ic).sum()))
        if PN and k in 'ABCS':
            LMS={m:np.load(f'{B}/{k}_{m}.npy').astype(np.float32) for m in('sky','lamp','sun') if os.path.exists(f'{B}/{k}_{m}.npy')}; print(k,'otaqdan kenar ada',no_,'cevrilen plintus/karniz',trims(GD['P'],J['mats']['P'],RM,*PN,LMS))
        if k=='B': g_=GD['L']['pos']; g_[(g_[:,0]<.001)&(np.abs(g_[:,1]-6.45)<.002),1]=6.53   # divar ucu qonşu C dəhlizinə 3 sm girirdi
        if k=='B':   # mətbəx dolabının qarşısında artıq qalmış plintus
            g_=GD['P']; c_=g_['pos'][g_['tri']].mean(1); n_=len(g_['tri']); r_=np.isin(g_['mat'],[i for i,q in enumerate(J['mats']['P']) if q.split('.')[0]=='trim'])&(np.abs(c_[:,0]-.63)<.03)&(c_[:,2]<.1)&(c_[:,1]>8.5)
            P_=np.nan_to_num(PN[0],nan=9.); msk|=(np.abs(P_[...,0]-.63)<.030)&(P_[...,2]<.02)&(P_[...,1]>8.5)&(P_[...,1]<14.65)
            for q in list(g_): g_[q]=g_[q][~r_] if len(g_[q])==n_ and q not in('pos','nor','uv') else g_[q]
        print(k,'qaranliq ada',len(DD),[(q[6].round(1).tolist(),int(q[7])) for q in DD[:12]])
    for m in('sky','lamp','sun'):
        f=f'{B}/{k}_{m}.npy'
        if os.path.exists(f):
            a=np.load(f).astype(np.float32); sc_=len(msk)//len(a); a0=a.copy(); es=e[::sc_,::sc_] if k!='SITE' else None; a=np.where((es>=.03)[...,None],np.maximum(a,2e-5),a) if es is not None else a; a[msk[::sc_,::sc_]]=0
            for q in DD: a[q[0]//sc_:q[1]//sc_+1,q[2]//sc_:q[3]//sc_+1]=np.maximum(np.median(a0[q[4]//sc_,q[5]//sc_],axis=0)*.8,1e-4)
            p=a[a.sum(-1)>0]; hi=float(np.percentile(p,99.7 if m!='lamp' else 99.4)) if len(p) else 1.; hi=max(hi,1e-3); hi=min(hi,4.2) if m=='lamp' and k in 'ABCSEFX' else hi; mx[m]=hi; inner(a,isl,sc_,a0,es) if isl is not None else 0; a=fill(a); nt_=thin(a,[i/sc_ for i in isl],24//sc_) if isl is not None else 0
            if PN: a=gap(a,PN[0],sc_) if sc_>1 else rim(a,PN[0])
            q=np.sqrt(np.clip(a/hi,0,1)); q[:4 if m!='sun' else 2]=1
            rng=np.random.default_rng(1); q=np.clip(q*255+rng.uniform(-.5,.5,q.shape),0,255); Image.fromarray(np.round(q).astype(np.uint8)).save(f'{OUT}/{k}_{m}.webp',quality=95 if m!='sun' else 88,method=6)
    if 'sky' not in mx:
        P=np.load(f'{B}/{k}_P.npz')
        for m in('sky','lamp'): mx[m]=float(max(1e-3,np.percentile(P['v_'+m],99.5)))
    H_=next((np.load(f'{B}/{k}_{m}.npy',mmap_mode='r').shape[0] for m in('sky',) if os.path.exists(f'{B}/{k}_{m}.npy')),64)
    rooms=J['info']['rooms']; G={}; bufs=[]
    J['info'].setdefault('fx',[])
    for v_ in src.values():   # işıq açarları: klavişdəki nazik zolaq (24 x 2 x 1 mm)
        b_=v_['box']; d_=sorted(b_[i+3]-b_[i] for i in range(3))
        if abs(d_[2]-.024)<.002 and d_[0]<.002 and d_[1]<.0045 and b_[2]>.8: J['info']['fx'].append(['sw',[round((b_[i]+b_[i+3])/2,3) for i in range(3)],[0,0,0],[0,0,0]])
    allp=np.concatenate([(GD.get(c) or np.load(f'{B}/{k}_{c}.npz'))['pos'] for c in J['mats']]); lo=allp.min(0)-.001; ext=(allp.max(0)-lo+.002)
    QA={c:np.round((np.asarray((GD.get(c) or np.load(f'{B}/{k}_{c}.npz'))['pos'])-lo)/ext*65535).astype(np.uint16) for c in J['mats']} if k in 'ABCSEFX' else {}; LN=lines(np.concatenate([QA[c] for c in QA if c!='N'])) if QA else None
    for c,mats in J['mats'].items():
        mats=['lacq_w' if k in('B','C') and n_=='walnut' else n_ for n_ in mats]
        d=GD.get(c) or dict(np.load(f'{B}/{k}_{c}.npz')); d.update(smooth(d) if c=='P' and len(d['pos'])<900000 else {}); nb=len(d['tri']); print(k,c,'T-birlesme',tjoin(d,QA[c],LN),nb,'->',len(d['tri'])) if LN is not None and c!='N' else None; tri=d['tri']; pos=d['pos']; nt=len(tri)
        nl=len(pos); sky=np.full((nl,4),255,np.uint8); lam=np.full((nl,4),255,np.uint8)
        if c=='P':
            for nm,arr,ch in(('sky',sky,slice(0,3)),('lamp',lam,slice(0,3))): 
                if 'v_'+nm in d: arr[:,ch]=np.round(np.sqrt(np.clip(d['v_'+nm]/mx[nm],0,1))*255)
            if 'v_sun' in d and 'sun' in mx: s=np.round(np.sqrt(np.clip(d['v_sun']/mx['sun'],0,1))*255); sky[:,3]=s[:,0]; lam[:,3]=s[:,1]
        lm=d['lm'].copy() if 'lm' in d else np.tile(np.array([[.5,1-2/H_]],np.float32),(nl,1)); lm[:,1]=1-lm[:,1]
        cen=pos[tri].mean(1); rid=np.zeros(nt,np.int32)
        if len(rooms)>1:
            dist=np.stack([np.maximum(np.maximum(r[1]-cen[:,0],cen[:,0]-r[3]),0)+np.maximum(np.maximum(r[2]-cen[:,1],cen[:,1]-r[4]),0) for r in rooms],1); rid=dist.argmin(1)
        nm=[re.sub(r'\.\d{3}$','',m) for m in mats]; ms=max(src)+1; pl=['']; ca=np.zeros(ms,np.int64); pa=np.zeros(ms,np.int64)
        for q_,v_ in src.items():
            ca[q_]=v_['ceil']
            if v_['part'] not in pl: pl.append(v_['part'])
            pa[q_]=pl.index(v_['part'])
        un=sorted(set(nm)); mi=np.array([un.index(m) for m in nm]); pr=np.array([bool(M.get(m,{}).get('probe') or m=='mirror') for m in nm]); r_=np.where(pr[d['mat']]&(len(rooms)>1),rid,-1)
        code=((mi[d['mat']]*2+ca[d['src']])*len(pl)+pa[d['src']])*64+r_+1; uc,ki=np.unique(code,return_inverse=True); ki=ki.ravel(); uq={}
        for gi,cd in enumerate(uc): r=int(cd%64)-1; cd//=64; uq[(un[int(cd//len(pl)//2)],int(cd//len(pl)%2),pl[int(cd%len(pl))],r)]=gi
        for q,gi in uq.items():
            t=tri[ki==gi]; u=np.unique(t); inv=np.full(nl,-1); 
            sz=M.get(q[0],{}).get('size',1) if not q[0].startswith('ph_') else 1; uv=d['uv'][u]/(1 if q[0].startswith('art') else sz); uv=np.c_[uv[:,0],1-uv[:,1]]; uv=uv-np.floor(uv.min(0))
            P16=d['_q'][u] if '_q' in d else np.round((pos[u]-lo)/ext*65535).astype(np.uint16); u0=uv.min(0); us=np.maximum(uv.max(0)-u0,1e-6); U=np.round((uv-u0)/us*65535).astype(np.uint16); L=np.round(np.clip(lm[u],0,1)*65535).astype(np.uint16); N=octq(d['nor'][u])
            V=np.zeros(len(u),dtype=[('p','<u2',4),('n','i1',4),('u','<u2',2),('l','<u2',2),('s','u1',4),('m','u1',4)]); V['p'][:,:3]=P16; V['n'][:,:3]=N; V['u']=U; V['l']=L; V['s']=sky[u]; V['m']=lam[u]
            by=V.view(np.uint8).reshape(len(V),-1); _,first,iv=np.unique(by,axis=0,return_index=True,return_inverse=True); iv=iv.ravel(); inv[u]=iv; idx=inv[t].astype(np.uint32); idx=idx[(idx[:,0]!=idx[:,1])&(idx[:,1]!=idx[:,2])&(idx[:,0]!=idx[:,2])]
            if len(idx): G.setdefault(q,[]).append((by[first],idx,u0,us))
    out=[]; blob=bytearray()
    for q,L_ in G.items():
        if len(L_)>1:   # eyni material L və P siniflərində: uv kvantını uyğunlaşdır
            u0=np.min([l[2] for l in L_],0); u1=np.max([l[2]+l[3] for l in L_],0); us=u1-u0; vv=[];ii=[];b=0
            for v,i,a,s in L_: v=v.copy(); w=v[:,12:16].copy().view('<u2').astype(np.float64)/65535*s+a; v[:,12:16]=np.round((w-u0)/us*65535).astype('<u2').view(np.uint8).reshape(-1,4); vv.append(v); ii.append(i+b); b+=len(v)
            v=np.concatenate(vv); i=np.concatenate(ii)
        else: v,i,u0,us=L_[0]
        m=q[0]; e=dict(m=m,c=q[1],p=q[2],r=q[3],nv=len(v),ni=int(i.size),vo=len(blob),u0=[float(x) for x in u0],us=[float(x) for x in us]); blob+=v.tobytes(); e['io']=len(blob); blob+=i.astype('<u4').tobytes()
        if m.startswith('ph_'): z=phmat(m); a=z['avg'] if z and 'avg' in z else [.5,.5,.5]
        else: z=M[m]; a=(avg(f"{RT}/web/public/tex/{z['map']}.webp") if z.get('map') else np.ones(3))*np.array(z['color'])
        e['a']=[round(float(x),4) for x in a]; out.append(e)
    mir=[]
    if 'L' in J['mats']:
        for s in src.values():
            if s['mir']: mir.append([round(x,4) for x in s['box']])
    json.dump(dict(k=k,lo=lo.tolist(),ext=ext.tolist(),mx=mx,g=out,mir=mir,info=J['info'],col=J['col'],wins=J['wins'],H=J['H'],xwin=J.get('xwin',[])),open(f'{RAW}/{k}.json','w')); open(f'{RAW}/{k}.bin','wb').write(blob)
    print(k,'qrup',len(out),'ucbucaq',sum(e['ni'] for e in out)//3,'tepe',sum(e['nv'] for e in out),'xam MB',round(len(blob)/1e6,2),{a:round(b,2) for a,b in mx.items()},flush=True)
json.dump(PHM,open(f'{RAW}/ph_{KS[0]}.json','w'))
