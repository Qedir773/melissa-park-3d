# Avtomobillər: açıq lisenziyalı modelləri (README-də mənbələr) vahid formata gətirir.
# İstifadə: python cars.py <glb qovluğu> <çıxış qovluğu> [açarlar]
import warnings; warnings.simplefilter('ignore')
import bpy,sys,os,json,math,numpy as np,mathutils
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
IN,OUT=sys.argv[1:3]; ONLY=sys.argv[3:]
# sinif: rəng (xətti), kələ-kötürlük, metal, boya payı, işıq (0 yox, 1 arxa qırmızı, 2 ön ağ)
K=dict(paint=((1,1,1),.34,0,1,0),glass=((.010,.012,.014),.05,0,0,0),black=((.016,.016,.017),.6,0,0,0),gloss=((.008,.008,.009),.14,0,0,0),chrome=((.72,.73,.74),.14,1,0,0),
 rim=((.30,.31,.32),.30,.85,0,0),rimd=((.045,.046,.05),.32,.5,0,0),tyre=((.017,.017,.018),.86,0,0,0),lred=((.42,.010,.012),.10,0,0,1),lwhite=((.62,.65,.68),.10,.35,0,2),dark=((.006,.006,.007),.9,0,0,0),
 disc=((.35,.35,.36),.35,.9,0,0),cal=((.45,.02,.02),.4,0,0,0),amber=((.75,.22,.02),.15,0,0,0),white=((.8,.8,.8),.4,0,0,0),blue=((.02,.10,.42),.3,0,0,0))
# açar: fayl, ön tərəf, real uzunluq (m), material -> sinif ('-' atılır, 'tex' teksturadan rəng)
CARS=dict(
 X5M=dict(f='9b211d52',front='-Y',L=4.938,m={'Color_M08':'black','Grille1':'gloss','Marina':'paint','Color_A07':'lred','Grille2':'gloss','Interior':'dark','jean':'dark','Rims1':'rimd','Color_M02':'chrome','Windows':'glass','Tire':'tyre','_Rim':'rim','HeadLights_Glass':'-','UnderCarriage':'dark','Color_A08':'lred','Color_M01':'chrome','paint1Mt':'cal','Gainsboro':'rim','Rotor':'disc','WhiteSmoke':'white','_Coloured':'black','Color_I07':'blue','Black':'gloss','Lights':'-','Color_M03':'chrome','Charcoal':'black','Color_A05':'cal','MediumBlue':'blue','Color_I05':'blue','Color_H06':'blue','material':'-','Calliper':'cal'}),
 GLB=dict(f='8e541841',front='-Y',L=4.634,m={'black':'black','chrome':'chrome','carpain':'paint','_rim':'rimd','cleargl':'-','redglas':'lred','tire':'tyre','top_01':'glass','interio':'dark','disk':'cal','material_0':'disc','mirror':'chrome','Color_A07':'lred'}),
 ECL=dict(f='119c5e10',front='+Y',L=4.879,m={'mat_body':'paint','mat_salon':'dark','mat_wheels':'rim','mat_plastic':'black','mat_chrome':'chrome','mat_leather':'dark','mat_rubber':'black','mat_bottom':'dark','mat_inside':'dark','mat_tires':'tyre','mat_lights_glass':'tex:lamp','mat_lights':'tex:lamp','mat_brakes':'disc','mat_glass':'glass'}),
 M8=dict(f='e59dfecc',front='-X',L=4.867,m={'Rejilla':'gloss','Carrocera':'paint','Rueda_Dentro':'rim','Rueda_Fuera':'tyre','Suelo':'dark','CRISTAL':'glass','Embellecedores':'gloss','Retrovisor':'gloss','Morro':'gloss','Tubo':'chrome','Contorno':'gloss','Respirador':'gloss','Marca':'tex:','Luces':'tex:lamp','Manillar':'gloss','Oculto':'dark'}),
 GCL=dict(f='1a2a52b1',front='-Y',L=4.662,m={'Material.001':'paint','Material.006':'rim','Material.007':'tyre','Material.002':'chrome','Material.003':'black','Material.008':'black','Material.009':'dark','Material.015':'chrome','Material.014':'lwhite','Material.004':'glass','Material.012':'lred','Material.005':'-','Material.013':'lred'}),
 # Bu iki model üçün azad hazır model yoxdur: açıq krossover gövdəsi real ölçülərə gətirilir, ön/arxa hissə carskin.py-də yenidən qurulur
 UNIZ=dict(f='7674a3bd',front='-Y',L=4.730,m={'varnish':'paint','black_plastic':'black','chrome':'chrome','brakes':'cal','metal':'rim','metal_dark':'disc','wheel_rubber':'tyre','sits_leather':'dark','interior':'dark','panel':'dark','glass':'glass','brakelights_red':'lred','rearlights_white':'lwhite','front_lamps':'lwhite','back_blinkers':'amber','blinker_lamps':'amber','mirror':'chrome'}),
 SONG=dict(f='4602d4d1',front='+Y',L=4.775,m={'chrome':'chrome','M5_CarPaint':'paint','rimDark':'rimd','plasticblack':'black','grey':'black','Material_27':'amber','chromeBrushed':'rim','plasticGlossy':'gloss','tire_mat4':'tyre','leatherB':'dark','M5_WindowGlasses':'glass','white':'lwhite','silver':'chrome','M5_Brake':'cal','Black_Bottom':'dark','M5_RedLamp':'lred','Material_42':'glass','M5_Disc':'disc','plastic_int':'dark','M5_WhiteLight':'lwhite','M5_LampGlasses':'-','chrome2':'lred'}),
)
def load(f):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); P=[];N=[];M=[];U=[];names=[]; img={}
    for o in bpy.context.scene.objects:
        if o.type!='MESH': continue
        me=o.data; me.calc_loop_triangles(); W=np.array(o.matrix_world); nt=len(me.loop_triangles)
        if not nt: continue
        co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)@W[:3,:3].T+W[:3,3]
        nr=np.empty(len(me.loops)*3,np.float32); me.corner_normals.foreach_get('vector',nr); Q=np.linalg.inv(W[:3,:3]).T; nr=nr.reshape(-1,3)@Q.T; nr/=np.maximum(1e-9,np.linalg.norm(nr,axis=1,keepdims=True))
        lp=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get('loops',lp); vi=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get('vertices',vi); mi=np.empty(nt,np.int32); me.loop_triangles.foreach_get('material_index',mi)
        if np.linalg.det(W[:3,:3])<0: lp=lp.reshape(-1,3)[:,::-1].reshape(-1); vi=vi.reshape(-1,3)[:,::-1].reshape(-1)
        uv=np.zeros((len(me.loops),2),np.float32)
        if me.uv_layers: a=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',a); uv=a.reshape(-1,2)
        ms=[s.material.name if s.material else '-' for s in o.material_slots] or ['-']; ix=[]
        for n in ms:
            if n not in names:
                names.append(n); m=bpy.data.materials.get(n); q=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None) if m and m.use_nodes else None
                if q:
                    t=q.inputs['Base Color']; im=None; seen=[t]
                    while seen and im is None:
                        s=seen.pop()
                        for l in s.links:
                            if l.from_node.type=='TEX_IMAGE': im=l.from_node.image
                            else: seen+=[i for i in l.from_node.inputs if i.type in('RGBA','VECTOR')]
                    if im: a=np.empty(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(a); img[n]=a.reshape(im.size[1],im.size[0],4)[...,:3]
            ix.append(names.index(n))
        P.append(co[vi].reshape(-1,3,3)); N.append(nr[lp].reshape(-1,3,3)); U.append(uv[lp].reshape(-1,3,2)); M.append(np.array(ix)[np.clip(mi,0,len(ix)-1)])
    return np.concatenate(P),np.concatenate(N),np.concatenate(U),np.concatenate(M),names,img
def cls(n,m):
    b=None
    for k,v in m.items():
        if k in n and (b is None or len(k)>len(b[0])): b=(k,v)
    if b is None: print('  !! uygunsuz material',n); return 'black'
    return b[1]
def lamp(c):
    r,g,b=c
    if r>.25 and g<.12 and b<.12 or r>.06 and g<.02 and b<.02: return 'lred'
    if r>.5 and .1<g<.45 and b<.2: return 'amber'
    if max(c)>.3: return 'lwhite'
    return 'gloss'
def canon(P,N,front,L):
    a={'+X':0,'-X':math.pi,'+Y':-math.pi/2,'-Y':math.pi/2}[front]; R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); P=P@R.T; N=N@R.T
    lo,hi=P.reshape(-1,3).min(0),P.reshape(-1,3).max(0); s=L/(hi[0]-lo[0]); P=(P-np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]]))*s; return P,N
def visible(P,seed=1,dist=30):
    # çöldən görünən üzlər: hər üzdən yuxarı yarımkürəyə (bir az aşağı da) şüalar
    n=len(P); T=trimesh.Trimesh(P.reshape(-1,3),np.arange(n*3).reshape(-1,3),process=False); I=RayMeshIntersector(T); g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); ar=np.linalg.norm(g,axis=1); g/=np.maximum(ar,1e-12)[:,None]; rng=np.random.default_rng(seed); vp=np.zeros(n); vm=np.zeros(n); K_=72
    for i in range(K_):
        t=(i*.61803398875)%1*2*math.pi; z=-.10+1.08*((i+.5)/K_)**1.25; r=math.sqrt(max(0,1-z*z)); d=np.array([r*math.cos(t),r*math.sin(t),z]); w=rng.dirichlet((1,1,1),n); c=(P*w[:,:,None]).sum(1); s=np.sign(g@d); o=c+g*(s*2e-4)[:,None]
        free=~I.intersects_any(o,np.broadcast_to(d,(n,3))); vp+=free&(s>0); vm+=free&(s<0)
    return vp,vm,g
def finish(k,P,N,C,uv=None,cut=1):
    """C: üz üzrə (rgb,kk,metal,boya,işıq) massivi. Görünməyənləri atır, istiqaməti düzəldir, AO hesablayır, xam faylı yazır"""
    q=np.sort((P*2000).round().astype(np.int64)@np.array([1,1<<20,1<<40]),1); _,u=np.unique(q,axis=0,return_index=True); u.sort(); P,N,C=P[u],N[u],C[u]; uv=uv[u] if uv is not None else None  # ikiqat (arxalı-önlü) üzlər
    vp,vm,g=visible(P); keep=(vp+vm)>=cut; fl=vm>vp; print('  ucbucaq',len(P),'gorunen',keep.sum(),'cevrilen',(fl&keep).sum())
    P2=P[keep].copy(); N2=N[keep].copy(); C2=C[keep]; U2=(uv if uv is not None else np.zeros((len(P),3,2)))[keep].copy(); f=fl[keep]; g=g[keep].copy(); P2[f]=P2[f][:,::-1]; N2[f]=N2[f][:,::-1]; U2[f]=U2[f][:,::-1]; g[f]*=-1
    s=np.einsum('ijk,ik->ij',N2,g); N2[s<0]*=-1; s=np.abs(s); bad=s<.25; N2[bad]=np.broadcast_to(g[:,None],N2.shape)[bad]
    # AO: təpə üzrə kosinus paylanması ilə 48 şüa, yer müstəvisi daxil
    T=trimesh.Trimesh(np.concatenate([P[keep].reshape(-1,3),np.array([[-40,-40,0],[40,-40,0],[40,40,0],[-40,40,0]],float)]),np.concatenate([np.arange(len(P2)*3).reshape(-1,3),[[len(P2)*3,len(P2)*3+1,len(P2)*3+2],[len(P2)*3,len(P2)*3+2,len(P2)*3+3]]]),process=False); I=RayMeshIntersector(T)
    pn=np.concatenate([P2.reshape(-1,3).round(4),N2.reshape(-1,3).round(1)],1); _,ui,inv=np.unique(pn,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1); p=P2.reshape(-1,3)[ui]; n=N2.reshape(-1,3)[ui]; c=np.repeat(P2.mean(1),3,0)[ui]; sk=(C2[:,5]>.5)|(U2[:,0,0]>0); o=p+(c-p)*.04+n*np.where(np.repeat(sk,3)[ui],.028,.004)[:,None];  # boya: panel aralıqlarında ləkə yaranmasın
    ao=np.zeros(len(p)); a=np.where(np.abs(n[:,[2]])<.9,[[0,0,1.]],[[1.,0,0]]); t=np.cross(a,n); t/=np.linalg.norm(t,axis=1,keepdims=True); b=np.cross(n,t); S=48; gz=np.array([[-40,40]])
    for i in range(S):
        u1=(i+.5)/S; ph=2*math.pi*((i*.61803398875)%1); r=math.sqrt(u1); d=t*(r*math.cos(ph))+b*(r*math.sin(ph))+n*math.sqrt(1-u1); 
        h=np.full(len(p),np.inf); loc,ir,_=I.intersects_location(o,d,multiple_hits=False); h[ir]=np.linalg.norm(loc-o[ir],axis=1); gr=np.zeros(len(p),bool); gr[ir]=loc[:,2]<1e-3; ao+=np.where(np.isinf(h),1,np.where(gr,.32*np.minimum(1,h/.5),np.clip((h-.25)/1.2,0,.7)))
    ao=(ao/S)[inv].reshape(-1,3); write(k,P2,N2,C2,U2,ao)
def write(k,P,N,C,U,ao):
    rec=np.concatenate([P.reshape(-1,3),N.reshape(-1,3),np.repeat(C,3,0),ao.reshape(-1,1),U.reshape(-1,2)],1).astype('<f4'); key=np.concatenate([rec[:,:3].round(4),rec[:,3:6].round(2),rec[:,6:13].round(3),rec[:,14:].round(4)],1); _,ui,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)
    rec[ui].tofile(f'{OUT}/{k}.v'); inv.reshape(-1).astype('<u4').tofile(f'{OUT}/{k}.i'); lo,hi=P.reshape(-1,3).min(0),P.reshape(-1,3).max(0); json.dump(dict(k=k,nv=len(ui),ni=len(inv.reshape(-1)),lo=lo.tolist(),hi=hi.tolist()),open(f'{OUT}/{k}.json','w')); print(' ',k,'tepe',len(ui),'ucbucaq',len(P),'olcu',(hi-lo).round(3))
def arr(c): a,r,m,p,e=K[c]; return [*a,r,m,p,e]
def faces(P,U,M,names,img,mm,front_x=None):
    C=np.zeros((len(P),7)); keep=np.ones(len(P),bool)
    for i,n in enumerate(names):
        s=M==i; c=cls(n,mm)
        if c=='-': keep[s]=False; continue
        if c.startswith('tex') and n in img:
            im=img[n]; u=U[s].mean(1)%1; px=im[np.minimum((u[:,1]*im.shape[0]).astype(int),im.shape[0]-1),np.minimum((u[:,0]*im.shape[1]).astype(int),im.shape[1]-1)]
            C[s]=[arr(lamp(q)) if 'lamp' in c else [*q,.3,0,0,0] for q in px]
        else: C[s]=arr(c if not c.startswith('tex') else 'gloss')
    return C,keep
# nömrə lövhələrinin hündürlüyü (ön, arxa) və arxa y sürüşməsi
PL=dict(X5M=(.45,.80,0),GLB=(.47,.93,0),ECL=(.40,.80,0),M8=(.38,.74,0),GCL=(.60,.62,.42))
def extra(k,P,N,C):
    import carskin as cs
    U=np.zeros((len(P),3,2)); add=[]
    if k in cs.TILE:
        W,H={'UNIZ':(1.89,1.68),'SONG':(1.89,1.67)}[k]; r=P.reshape(-1,3); side=np.abs(r[(r[:,2]>.55)&(r[:,2]<.8)][:,1]).max(); q=np.array([1,W/2/side,H/(r[:,2].max())]); P=P*q; N=N/q; N/=np.linalg.norm(N,axis=2,keepdims=True)
        x=P.mean(1); bd=(C[:,4]>.3)&(((x[:,0]>1.75)&(x[:,2]<1.0))|((x[:,0]<-1.6)&(x[:,2]>.6)&(x[:,2]<1.20)&(np.abs(x[:,1])<.86))); P,N,C,U=P[~bd],N[~bd],C[~bd],U[~bd]  # köhnə loqo və xrom
        c=P.mean(1); G=np.array(arr('gloss')); pa=C[:,5]>.5; front=(c[:,0]>1.25)&(c[:,2]>.66)&(c[:,2]<1.12)&(np.abs(c[:,1])>.45); rear=(c[:,0]<-1.55)&(c[:,2]>.72)&(c[:,2]<1.175)&(np.abs(c[:,1])>.38); wh=c[:,2]>.75
        ty=(np.abs(C[:,0]-K['tyre'][0][0])<1e-4)&(np.abs(C[:,3]-K['tyre'][1])<1e-4); arch=np.zeros(len(P),bool)   # təkər taxçasının qara haşiyəsi boyanmasın
        for sx in(1,-1):
            q=P[ty&(c[:,0]*sx>0)].reshape(-1,3); xc=(q[:,0].min()+q[:,0].max())/2; zc=(q[:,2].min()+q[:,2].max())/2; R_=np.ptp(q[:,2])/2; arch|=(np.hypot(c[:,0]-xc,c[:,2]-zc)<R_+.20)&(np.abs(c[:,1])>.62); print('  teker',round(xc,2),round(zc,2),round(R_,2))
        C[front&~pa&wh&~arch]=arr('paint'); C[rear&~pa&~arch]=arr('paint')  # köhnə faraların yan hissəsi
        A=cs.shell(P,1,k); B=cs.shell(P,-1,k); ud=cs.under(P,A[3])|cs.under(P,B[3]); P,N,C,U=P[~ud],N[~ud],C[~ud],U[~ud]; add=[A[:3],B[:3]]
        if k=='UNIZ': # "üzən dam": arxa dirək qara
            pn,pd=(.16,0,1),.945; qn,qd=(-1,0,.55),1.73
            P,N,C,U=cs.cut(P,N,C,U,pn,pd); P,N,C,U=cs.cut(P,N,C,U,qn,qd); c=P.mean(1); d=(c@np.array(pn)>pd)&(c@np.array(qn)>qd)&(c[:,2]<1.47)&(np.abs(c[:,1])>.45)&(C[:,5]>.5); C[d]=G
    else:
        f,r,y=PL[k]; add=[cs.plate(P,k,1,f),cs.plate(P,k,-1,r,y0=y)]
        if k=='X5M': V,M=cs.rearglass(P,1.06,1.60,.74); print('  arxa suse',len(V)); P,N,C,U=np.concatenate([P,V]),np.concatenate([N,M]),np.concatenate([C,np.tile(arr('glass'),(len(V),1))]),np.concatenate([U,np.zeros((len(V),3,2))])
    for V,M,Q in add: P,N,C,U=np.concatenate([P,V]),np.concatenate([N,M]),np.concatenate([C,np.tile([1,1,1,.4,0,1,0],(len(V),1))]),np.concatenate([U,Q])
    return P,N,C,U
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    for k,d in CARS.items():
        if ONLY and k not in ONLY: continue
        print(k,flush=True); P,N,U,M,names,img=load(f"{IN}/{d['f']}.glb"); P,N=canon(P,N,d['front'],d['L']); C,keep=faces(P,U,M,names,img,d['m'])
        if k=='ECL': i=names.index('mat_lights_glass'); keep&=~((M==i)&(P[:,:,0].mean(1)>0))
        P,N,C,U=extra(k,P[keep],N[keep],C[keep]); finish(k,P,N,C,U)
