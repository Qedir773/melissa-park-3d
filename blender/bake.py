# Lightmap: göy (gündüz), lampalar, günəş əksi. İstifadə: bake.py <səhnə> <ölçü> <nümunə> <çıxış qovluğu>
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from site_ import *; import lib,numpy as np
from mathutils.bvhtree import BVHTree
k=sys.argv[1]; RES=int(sys.argv[2]); SPP=int(sys.argv[3]); OUT=sys.argv[4]; os.makedirs(OUT,exist_ok=True)
T0=time.time(); log=lambda *a:print('##',k,round(time.time()-T0,1),*a,flush=True)
lib.reset(); info=SC[k](); info['fx']=lib.fxtake(); HH=info.get('H',H); sc=bpy.context.scene; log('qurulus',len(OBJ))
# --- siniflər
def dims(o): c=np.array([v.co for v in o.data.vertices]); return c.max(0)-c.min(0)
cls={'L':[],'P':[],'N':[]}
# metalda diffuz keçid 0 verir: bişirmə üçün bütün metallar (güzgüdən başqa) boz diffuz sayılır, parıltını brauzer hesablayır
for mt_ in bpy.data.materials:
    nd_=mt_.node_tree.nodes.get('Principled BSDF') if mt_.node_tree else None
    if nd_ and mt_.name!='mirror' and nd_.inputs['Metallic'].default_value>0: nd_.inputs['Metallic'].default_value=0; nd_.inputs['Roughness'].default_value=.6
def upright(o):
    """içi çölə çevrilmiş bağlı cismi düzəlt (işarəli həcm mənfidirsə üzləri çevir)"""
    me=o.data
    if o.get('ph') or o.get('ctx') or o.get('base') or o.get('plan') or o.get('nf') or len(me.polygons)<8: return 0   # nf: açıq qab, istiqaməti əllə verilib
    if me.materials and me.materials[0].name.split('.')[0]=='trim': return 0   # plintus/karniz açıq profildir, istiqaməti onsuz da düzdür
    me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); T=v[t.reshape(-1,3)].astype(float); T-=T.mean((0,1)); c=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); A=np.linalg.norm(c,axis=1).sum()/2; V=np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2])).sum()/6
    if V>-.003*A**1.5: return 0
    me.flip_normals(); return 1
fl=[o.name.split('.')[0]+':'+o.data.materials[0].name for o in OBJ if upright(o)]; log('cevrilen',len(fl),sorted(set(fl)))
if os.environ.get('PV')=='dry': sys.exit()
for i,o in enumerate(OBJ):
    n=o.data.materials[0].name; o['id']=i
    if o.get('ctx'): continue
    if n in('glass','cut','glass_bal','glass_sh') or o.get('base'): c='N'
    elif info.get('planar'): c='L' if o.get('plan') else 'P'
    elif o.get('ph') or o.name.split('.')[0] in('cush','cloth','curt','g','tube'): c='P'
    else: c='L' if dims(o).max()>.22 else 'P'
    cls[c].append(o)
# --- görünməyən üzlərin silinməsi
V=[];F=[];own=[]
for o in OBJ:
    if o.get('part') or o.get('ctx') or o.data.materials[0].name in('glass','cut','glass_sh','frost','tulle'): continue
    b=len(V); V+=[v.co.copy() for v in o.data.vertices]; 
    for p in o.data.polygons: F.append([b+i for i in p.vertices]); own.append(o['id'])
bvh=BVHTree.FromPolygons(V,F); rm=0; tot=0
for o in cls['L']:
    if o.get('part') or o.get('plan') or info.get('stack') is not None: continue
    bm=bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); dl=[]
    for f in bm.faces:
        tot+=1; c=f.calc_center_median(); hid=True
        for q in [c]+[c.lerp(v.co,.93) for v in f.verts]+[c.lerp(v.co,.5) for v in f.verts]:
            h=bvh.ray_cast(q+f.normal*.0004,f.normal,.022)
            if h[0] is None or own[h[2]]==o['id']: hid=False; break
        if hid or (f.normal.z<-.9 and c.z<.012): dl.append(f); rm+=1
    if dl: bmesh.ops.delete(bm,geom=dl,context='FACES'); bm.to_mesh(o.data)
    bm.free()
log('gizli uzler',rm,'/',tot)
def join(objs,name):
    objs=[o for o in objs if len(o.data.polygons)]; pn=[]
    for o in objs:
        me=o.data; n=len(me.polygons)
        for l in list(me.uv_layers):
            if l.name!='uv0': me.uv_layers.remove(l)
        a=me.attributes.new('src','INT','FACE'); a.data.foreach_set('value',[o['id']]*n)
        for an in [a.name for a in me.color_attributes]: me.color_attributes.remove(me.color_attributes[an])
    bpy.ops.object.select_all(action='DESELECT'); 
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.join(); j=objs[0]; j.name=name; return j
SRC={o['id']:dict(ceil=int(o.get('ceil',0)),part=o.get('part',''),mir=o.data.materials[0].name=='mirror',box=[*np.array([v.co for v in o.data.vertices]).min(0).tolist(),*np.array([v.co for v in o.data.vertices]).max(0).tolist()]) for o in OBJ if not o.get('ctx') and len(o.data.vertices)}
CTXO=[o for o in OBJ if o.get('ctx')]
LO=join(cls['L'],'LMAP') if cls['L'] else None; PO=join(cls['P'],'VLIT') if cls['P'] else None; NO=join(cls['N'],'NONE') if cls['N'] else None
log('birlesdi L',len(LO.data.polygons) if LO else 0,'P',len(PO.data.polygons) if PO else 0)
# --- lightmap UV: adalar -> proyeksiya -> rəf yığımı
lo=0
def planar(o):
    b=info['planar']; me=o.data; n=len(me.loops); vi=np.empty(n,np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)[vi]; l=me.uv_layers.new(name='lm'); l.data.foreach_set('uv',np.c_[(co[:,0]-b[0])/(b[2]-b[0]),(co[:,1]-b[1])/(b[3]-b[1])].astype(np.float32).ravel())
def atlas():
    global lo
    me=LO.data; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); isl=[]; IF=[]; done=[False]*len(bm.faces)
    for f0 in sorted(bm.faces,key=lambda f:-f.calc_area()):
        if done[f0.index]: continue
        st=[f0]; done[f0.index]=True; I=[]; n0=f0.normal.copy()
        while st:
            f=st.pop(); I.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if not done[g.index] and g.normal.dot(n0)>.62: done[g.index]=True; st.append(g)
        e=max(f0.edges,key=lambda e:e.calc_length()); t=(e.verts[1].co-e.verts[0].co).normalized(); b=n0.cross(t)
        P=[(l.index,l.vert.co.dot(t),l.vert.co.dot(b)) for f in I for l in f.loops]; P=np.array(P); u0,v0=P[:,1].min(),P[:,2].min(); P[:,1]-=u0; P[:,2]-=v0
        w,h=P[:,1].max(),P[:,2].max()
        if h>w: P[:,[1,2]]=np.c_[P[:,2],w-P[:,1]]; w,h=h,w   # fırlat
        z=np.mean([l.vert.co.z for f in I for l in f.loops]); k_=1.0
        if me.materials[f0.material_index].name in('facade','facade_dark','slab','balcony'): k_=.45
        if n0.z<-.5 and z<1.0: k_=.4
        IF.append((I,n0)); isl.append([P,w*k_,h*k_])
    # otaqlardan görünməyən adalar kiçik yer alır
    VP=[]
    for r in info['rooms']+([['lift',.2,-.6,1.5,.6]] if k=='X' else []):
        nx,ny=max(1,int((r[3]-r[1])/1.4)),max(1,int((r[4]-r[2])/1.4)); VP+=[Vector((r[1]+(r[3]-r[1])*(i+.5)/nx,r[2]+(r[4]-r[2])*(j+.5)/ny,z)) for i in range(nx) for j in range(ny) for z in(.55,1.6,HH-.25)]
    def seen(pts,n):
        for q in pts:
            q=q+n*.004
            for v in VP:
                d=v-q
                if d.dot(n)<=.001: continue
                L_=d.length; h=bvh.ray_cast(q,d/L_,L_)
                if h[0] is None: return True
        return False
    bm.faces.ensure_lookup_table(); lo_=0
    def weigh(I,n0):
        pts=[f.calc_center_median() for f in I[:4]]; f=I[0]; pts+=[f.calc_center_median().lerp(v.co,.8) for v in f.verts]; return 1.0 if seen(pts,n0) else .15
    PAD=2
    for q,(I,n0) in zip(isl,IF):
        k_=weigh(I,n0); lo_+=k_<1; q[1]*=k_; q[2]*=k_
    log('gorunmeyen adalar',lo_,'/',len(isl))
    def pack(d,assign=False):
        R=sorted(range(len(isl)),key=lambda i:-isl[i][2]); 
        x=y=0; H_=0; out=[]
        for i in R:
            w=max(2,int(np.ceil(isl[i][1]*d)))+2*PAD; h=max(2,int(np.ceil(isl[i][2]*d)))+2*PAD
            if w>RES: return None
            if x+w>RES: x=0; y+=H_; H_=0
            if y+h>RES-4: return None
            out.append((i,x,y,w,h)); x+=w; H_=max(H_,h)
        return out
    lo,hi=5,400
    for _ in range(16):
        m_=(lo+hi)/2
        if pack(m_): lo=m_
        else: hi=m_
    uvl=np.zeros((len(me.loops),2),np.float32); area=0
    for i,x,y,w,h in pack(lo):
        P,iw,ih=isl[i]; sx=(w-2*PAD)/max(P[:,1].max(),1e-6); sy=(h-2*PAD)/max(P[:,2].max(),1e-6); ix=P[:,0].astype(int); uvl[ix,0]=(x+PAD+P[:,1]*sx)/RES; uvl[ix,1]=(y+PAD+P[:,2]*sy)/RES; area+=w*h
    bm.free(); l=me.uv_layers.new(name='lm'); l.data.foreach_set('uv',uvl.ravel()); log('adalar',len(isl),'sixliq px/m',round(lo,1),'dolum',round(area/RES**2,2))
if info.get('planar'):
    planar(LO)
    if NO: planar(NO)
elif LO: atlas()
for dx,dy,dz in info.get('stack') or []:
    for q in [z for z in(LO,PO) if z]+[c for c in CTXO if c.data.materials[0].name=='black_glass']: d=bpy.data.objects.new('ctx',q.data); d.location=(dx,dy,dz); sc.collection.objects.link(d)
# --- bake hazırlığı
sc.render.engine='CYCLES'; cy=sc.cycles; cy.use_adaptive_sampling=False; cy.use_denoising=False; cy.max_bounces=8; cy.diffuse_bounces=6; cy.glossy_bounces=2; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=8; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('TH','4'))
if NO:
    for p in NO.data.polygons: pass
    NO.hide_render=True
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; g=nt.nodes.new('ShaderNodeTexGradient'); 
tc=nt.nodes.new('ShaderNodeTexCoord'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; mr.inputs[2].default_value=1; rp=nt.nodes.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=.0; e[0].color=(.20,.19,.175,1); e[1].position=1; e[1].color=(.60,.72,.95,1)
for ps,c in((.485,(.30,.285,.26,1)),(.505,(1.0,1.0,1.0,1)),(.62,(.92,.97,1.05,1))): q=e.new(ps); q.color=c
nt.links.new(tc.outputs['Generated'],sep.inputs[0]); nt.links.new(sep.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],rp.inputs[0]); nt.links.new(rp.outputs[0],bg.inputs[0])
PT=[]
for ax,c,a,b,z0,z1,o in WINS:
    l=bpy.data.lights.new('p','AREA'); l.shape='RECTANGLE'; l.size=b-a; l.size_y=z1-z0; l.cycles.is_portal=True; q=bpy.data.objects.new('p',l); y=c+o*.02; q.location=((a+b)/2,y,(z0+z1)/2) if ax=='x' else (y,(a+b)/2,(z0+z1)/2)
    d=Vector((0,-o,0)) if ax=='x' else Vector((-o,0,0)); q.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(q); PT.append(q)
SUN=[]
for cc,dy in(((1,0,0),1),((0,1,0),-1)):
    q=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); q.data.energy=1; q.data.color=cc; q.data.angle=.02; q.rotation_euler=Vector((.30,dy*.86,-.42)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(q); SUN.append(q)
E0=[o.data.energy for o in LAMPS]
def mode(m):
    bg.inputs[1].default_value=1.0 if m=='sky' else 0.0
    for q in PT: q.hide_render=m!='sky'
    for q in SUN: q.hide_render=m!='sun'
    for o,en in zip(LAMPS,E0): o.hide_render=m!='lamp'
    for n,en in EMIT.items():
        q=bpy.data.materials.get(n)
        if q: q.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=en if m=='lamp' else 0
def setimg(img):
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nd=m.node_tree.nodes.get('LMIMG') or m.node_tree.nodes.new('ShaderNodeTexImage'); nd.name='LMIMG'; nd.image=img; 
        for q in m.node_tree.nodes: q.select=False
        nd.select=True; m.node_tree.nodes.active=nd
for o in [z for z in(LO,PO) if z]: o.data.uv_layers['uv0'].active_render=True
def sel(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
import pyoidn
def denoise(a,mask):
    """kənarı genişləndir -> OIDN lightmap filtri"""
    h,w,_=a.shape; dv=pyoidn.Device() if hasattr(pyoidn,'Device') else None
    return oidn(a)
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from oidnlm import oidn,dilate
ATT={}
for m,r,s,pf in(('sky',RES,SPP,{'DIRECT','INDIRECT'}),('lamp',RES,int(SPP*1.25),{'DIRECT','INDIRECT'}),('sun',RES//2,SPP//2,{'INDIRECT'})):
    if m=='sun' and not WINS: continue
    mode(m); img=None
    if LO and not os.environ.get('PV'): img=bpy.data.images.new('lm_'+m,r,r,alpha=True,float_buffer=True); setimg(img); cy.samples=s; sel(LO); sc.render.bake.target='IMAGE_TEXTURES'; bpy.ops.object.bake(type='DIFFUSE',pass_filter=pf,uv_layer='lm',margin=0,use_clear=True,target='IMAGE_TEXTURES'); a=np.empty(r*r*4,np.float32); img.pixels.foreach_get(a); a=a.reshape(r,r,4); mask=a[...,3]>.5; a=a[...,:3]*np.pi; a[~mask]=0; a=np.nan_to_num(a,posinf=0,neginf=0); log(m,'lightmap ortuk',round(mask.mean(),2),'orta',a[mask].mean(0).round(3)); a=dilate(a,mask,4); a=oidn(a); a=dilate(a,mask,3); np.save(f'{OUT}/{k}_{m}.npy',a[::-1].astype(np.float16)); bpy.data.images.remove(img)
    if not PO: continue
    ca=PO.data.color_attributes.new('v_'+m,'FLOAT_COLOR','CORNER'); PO.data.color_attributes.active_color=ca; PO.data.color_attributes.render_color_index=list(PO.data.color_attributes).index(ca) if False else PO.data.color_attributes.render_color_index
    cy.samples=max(32,s); sel(PO); bpy.ops.object.bake(type='DIFFUSE',pass_filter=pf,target='VERTEX_COLORS'); log(m,'vertex')
# --- ixrac
def dump(o,tag):
    me=o.data; me.calc_loop_triangles(); nt=len(me.loop_triangles); L=np.empty(nt*3,np.int32); me.loop_triangles.foreach_get('loops',L); pi_=np.empty(nt,np.int32); me.loop_triangles.foreach_get('polygon_index',pi_)
    nl=len(me.loops); vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.empty(nl*3,np.float32); me.corner_normals.foreach_get('vector',no); no=no.reshape(-1,3); uv=np.empty(nl*2,np.float32); me.uv_layers['uv0'].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
    d=dict(pos=co[vi],nor=no,uv=uv,tri=L.reshape(-1,3),mat=np.array([p.material_index for p in me.polygons],np.int32)[pi_]); s=np.empty(len(me.polygons),np.int32); me.attributes['src'].data.foreach_get('value',s); d['src']=s[pi_]
    if 'lm' in me.uv_layers: q=np.empty(nl*2,np.float32); me.uv_layers['lm'].data.foreach_get('uv',q); d['lm']=q.reshape(-1,2)
    for m in('sky','lamp','sun'):
        c=me.color_attributes.get('v_'+m)
        if c: 
            q=np.empty(nl*4,np.float32); c.data.foreach_get('color',q); q=q.reshape(-1,4)[:,:3]*np.pi
            key=np.c_[vi,np.round(no*6).astype(np.int32)]; _,inv,cnt=np.unique(key,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel(); s_=np.zeros((len(cnt),3)); np.add.at(s_,inv,q); d['v_'+m]=(s_/cnt[:,None])[inv].astype(np.float32)
    np.savez(f'{OUT}/{k}_{tag}.npz',**d); return [m.name for m in me.materials]
MT={}
if os.environ.get('PV'): dump(PO,'P'); log('HAZIR'); sys.exit()   # yalnız kiçik əşyalar (təpə işığı)
if LO: MT['L']=dump(LO,'L')
if PO: MT['P']=dump(PO,'P')
if NO: MT['N']=dump(NO,'N')
json.dump(dict(mats=MT,src=SRC,info={q:info[q] for q in info if q not in('cams','stack')},cams=info['cams'],col=[[round(float(c),3) for c in r] for r in COL],wins=WINS,H=HH,dens=lo,xwin=XW.get(k,[])),open(f'{OUT}/{k}.json','w')); log('HAZIR')
