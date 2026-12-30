# Microsoft Rocketbox avatarları (MIT) -> sıx paket: həndəsə + sümük + animasiya. İşlətmə: people.py <rocketbox> <çıxış qovluğu>
import bpy,sys,os,json,numpy as np
from mathutils import Matrix,Vector
from PIL import Image
SRC,OUT=sys.argv[1],sys.argv[2]; os.makedirs(OUT,exist_ok=True); Image.MAX_IMAGE_PIXELS=None
AV=[('Adults/Male_Adult_02','m'),('Adults/Male_Adult_08','m'),('Adults/Male_Adult_10','m'),('Adults/Female_Adult_01','f'),('Adults/Female_Adult_09','f'),('Adults/Female_Adult_14','f'),('Children/Male_Child_01','m'),('Children/Female_Child_01','f')]
X='Assets/Animations/all_animations_max_motextr_xy/';ST='Assets/Animations/all_animations_max_motextr_static/'
AN=[('mw',X+'m_walk_neutral_01.max.fbx',0,1,0),('fw',X+'f_walk_neutral_01.max.fbx',0,1,0),('mi',ST+'m_idle_neutral_01.max.fbx',0,3,48),('fi',ST+'f_idle_neutral_01.max.fbx',0,3,48),('ms',ST+'m_sit_chair_idle_neutral_01.max.fbx',60,3,48),('fs',ST+'f_sit_chair_idle_neutral_01.max.fbx',60,3,48),('mp',ST+'m_cell_phone_talk_01.max.fbx',60,3,48)]
def rd(p): bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.join(SRC,p))
KEEP=lambda n: not any(k in n for k in ('Eye','Mouth','Masseter','Caninus','Lip','lip','Cheek','brow','Nose','Jaw','Tongue','Nub','Footsteps')) and n!='Bip01'
rd('Assets/Avatars/'+AV[0][0]+'/Export/'+AV[0][0].split('/')[1]+'.fbx'); A0=next(o for o in bpy.data.objects if o.type=='ARMATURE'); BN=[b.name for b in A0.data.bones if KEEP(b.name)]; print(len(BN),BN)
meta={'bones':BN,'an':[],'av':[]}; blob=bytearray()
def put(a): 
    o=len(blob); b=a.tobytes(); blob.extend(b); blob.extend(b'\0'*(-len(b)%4)); return o
def arm_world(o): # yalnız armatur obyektinin fırlanması və miqyası (m)
    return o.matrix_world.copy()
for k,p,s0,stp,n in AN:
    rd(p); o=next(o for o in bpy.data.objects if o.type=='ARMATURE'); sc=bpy.context.scene; f0,f1=map(int,o.animation_data.action.frame_range); fr=list(range(f0,f1+1)) if not n else [f0+s0+i*stp for i in range(n)]; Q=[];Pv=[]
    for f in fr:
        sc.frame_set(f); W=o.matrix_world; q=[]
        for b in BN:
            m=(W@o.pose.bones[b].matrix) if b in o.pose.bones else (W@o.pose.bones['Bip01 Head'].matrix); q.append(list(m.to_quaternion()))
        Q.append(q); Pv.append(list((W@o.pose.bones['Bip01 Pelvis'].matrix).translation))
    Q=np.array(Q); Pv=np.array(Pv)
    for i in range(1,len(Q)): Q[i]*=np.where((Q[i]*Q[i-1]).sum(-1,keepdims=True)<0,-1,1)
    print(k,f0,f1,len(fr),'pelvis',Pv.min(0).round(3),Pv.max(0).round(3),'uc',np.abs(Q[0]-Q[-1]).max().round(3))
    meta['an'].append({'k':k,'n':len(fr),'fps':30/stp,'q':put((Q*32767).round().astype('<i2')),'p':put(Pv.astype('<f4'))})
def tex(d,pat):
    f=[q for q in os.listdir(d) if q.endswith(pat)]; return Image.open(os.path.join(d,f[0])) if f else None
for p,g in AV:
    nm=p.split('/')[1]; rd('Assets/Avatars/'+p+'/Export/'+nm+'.fbx'); arm=next(o for o in bpy.data.objects if o.type=='ARMATURE'); me=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices)); W=arm.matrix_world
    import re
    for b in arm.data.bones:   # uşaq modellərində skelet adı fərqlidir (BipNN)
        q=re.sub(r'^Bip\d+','Bip01',b.name)
        if q!=b.name: b.name=q
    print([b.name for b in arm.data.bones][:4])
    rest=[W@arm.data.bones[b].matrix_local if b in arm.data.bones else None for b in BN]; par=[]
    for b in BN:
        q=arm.data.bones.get(b); q=q and q.parent
        while q and q.name not in BN: q=q.parent
        par.append(BN.index(q.name) if q else -1)
    M=me.matrix_world; md=me.data; md.calc_loop_triangles(); V=np.array([M@v.co for v in md.vertices]); vg={g_.index:g_.name for g_ in me.vertex_groups}
    def anc(n):
        b=arm.data.bones.get(n)
        while b and b.name not in BN: b=b.parent
        return BN.index(b.name) if b else 0
    ix=np.zeros((len(V),4),'u1');wt=np.zeros((len(V),4))
    for i,v in enumerate(md.vertices):
        a={}
        for e in v.groups:
            j=anc(vg[e.group]); a[j]=a.get(j,0)+e.weight
        t=sorted(a.items(),key=lambda q:-q[1])[:4]; s=sum(w for _,w in t) or 1
        for c,(j,w) in enumerate(t): ix[i,c]=j; wt[i,c]=w/s
    uv=md.uv_layers.active.data; N=md.corner_normals; mats=[m.name for m in md.materials]; key={};P=[];Nn=[];UV=[];IX=[];WT=[];I=[]; R3=M.to_3x3().inverted().transposed()
    RC=[('body',0,0,2/3,1),('head',2/3,0,1/3,.5),('opacity',2/3,.5,1/3,.5)]; ur=[9,-9]
    for t in md.loop_triangles:
        r=next((q for q in RC if q[0] in mats[t.material_index]),RC[0])
        for l,vi in zip(t.loops,t.vertices):
            u=uv[l].uv; ur=[min(ur[0],u.x,u.y),max(ur[1],u.x,u.y)]; ux=u.x%1 if not 0<=u.x<=1 else u.x; uy=u.y%1 if not 0<=u.y<=1 else u.y
            n=(R3@N[l].vector).normalized(); a=(vi,round(ux,4),round(uy,4),r[0],round(n.x,1),round(n.y,1),round(n.z,1))
            if a not in key: key[a]=len(P); P.append(V[vi]); Nn.append(n[:]); UV.append((r[1]+ux*r[3],1-(r[2]+(1-uy)*r[4]))); IX.append(ix[vi]); WT.append(wt[vi])
            I.append(key[a])
    P=np.array(P);lo,hi=P.min(0),P.max(0); w8=np.round(np.array(WT)*255).astype(int); w8[:,0]+=255-w8.sum(1); rm=np.array([list(r.to_quaternion())+list(r.translation) if r else [1,0,0,0,0,0,0] for r in rest])
    vb=np.zeros(len(P),dtype=[('p','<u2',3),('x','<u2'),('n','i1',4),('uv','<u2',2),('i','u1',4),('w','u1',4)]); vb['p']=np.round((P-lo)/(hi-lo)*65535); vb['n'][:,:3]=np.round(np.array(Nn)*127); vb['uv']=np.round(np.clip(np.array(UV),0,1)*65535); vb['i']=np.array(IX); vb['w']=np.clip(w8,0,255)
    meta['av'].append({'k':nm,'g':g,'nv':len(P),'ni':len(I),'lo':lo.tolist(),'hi':hi.tolist(),'par':par,'v':put(vb),'ix':put(np.array(I,'<u4')),'rest':put(rm.astype('<f4'))}); print(nm,len(P),len(I)//3,'boy',round(hi[2]-lo[2],3),lo.round(3),'uv',np.round(ur,3),mats)
    d=os.path.join(SRC,'Assets/Avatars',p,'Textures'); C=Image.new('RGBA',(1536,1024),(0,0,0,255)); C2=Image.new('RGB',(768,512),(128,128,255))
    for pat,x,y,s in (('body_color.tga',0,0,1024),('head_color.tga',1024,0,512),('opacity_color.tga',1024,512,512)):
        im=tex(d,pat)
        if im: C.paste(im.convert('RGBA' if 'opac' in pat else 'RGB').resize((s,s),Image.LANCZOS),(x,y))
    for pat,x,y,s in (('body_normal.tga',0,0,512),('head_normal.tga',512,0,256)):
        im=tex(d,pat)
        if im: C2.paste(im.convert('RGB').resize((s,s),Image.LANCZOS),(x,y))
    i=len(meta['av'])-1; C.save(f'{OUT}/P{i}.webp',quality=82,method=6,alpha_quality=80); C2.save(f'{OUT}/P{i}_n.webp',quality=80,method=6); print(os.path.getsize(f'{OUT}/P{i}.webp'),os.path.getsize(f'{OUT}/P{i}_n.webp'))
open(OUT+'/people.bin','wb').write(blob); json.dump(meta,open(OUT+'/people.json','w')); print(len(blob))
