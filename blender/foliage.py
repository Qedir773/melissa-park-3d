# Real ağac modellərindən (Poly Haven, CC0) budaq kartları: foliage.py <ph> <çıxış.png> <model> [uzunluq] [radius] [kart ölçüsü] [toxum]
# modelin tacının kənarından 4 budaq ucu kəsilir, bərabər işıqda (AO ilə) ortoqrafik çəkilir, 2x2 atlas alınır
import sys,json,os,math,numpy as np,bpy
from mathutils import Matrix,Vector
PH,OUT,N=sys.argv[1:4]; L=float(sys.argv[4]) if len(sys.argv)>4 else 1.; RD=float(sys.argv[5]) if len(sys.argv)>5 else .42; PX=int(sys.argv[6]) if len(sys.argv)>6 else 512; rng=np.random.default_rng(int(sys.argv[7]) if len(sys.argv)>7 else 1)
D=f'{PH}/mod/{N}'; g=json.load(open(f'{D}/{N}.gltf')); BF=[np.memmap(f'{D}/{b["uri"]}',np.uint8,'r') for b in g['buffers']]
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); t=CT[a['componentType']]; c=NC[a['type']]; st=v.get('byteStride',0); sz=np.dtype(t).itemsize*c
    if st and st!=sz: return np.lib.stride_tricks.as_strided(np.frombuffer(BF[v['buffer']],t,offset=o,count=(a['count']-1)*st//np.dtype(t).itemsize+c),(a['count'],c),(st,np.dtype(t).itemsize))
    return np.frombuffer(BF[v['buffer']],t,offset=o,count=a['count']*c).reshape(-1,c)
nd=[n for n in g['nodes'] if 'mesh' in n][0]; PR=[]
for p in g['meshes'][nd['mesh']]['primitives']:
    P=np.asarray(acc(p['attributes']['POSITION']),float); P=np.stack([P[:,0],-P[:,2],P[:,1]],1); U=np.asarray(acc(p['attributes']['TEXCOORD_0']),float); I=acc(p['indices']).reshape(-1,3).astype(np.int64); PR.append((P,U,I,g['materials'][p['material']]))
print([(q[3]['name'],len(q[2]),q[3].get('alphaMode')) for q in PR],flush=True)
leaf=max((q for q in PR if any(k in q[3]['name'] for k in('leaves','twig')) or len(PR)==1),key=lambda q:len(q[2])); LC=leaf[0][leaf[2][:,0]]
lo,hi=np.percentile(LC,1,0),np.percentile(LC,99,0); C=(lo+hi)/2; C[2]=lo[2]+(hi[2]-lo[2])*.4; h=hi[2]-lo[2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=False; sc.cycles.transparent_max_bounces=40; sc.render.film_transparent=True; sc.render.resolution_x=sc.render.resolution_y=PX; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=1.25
MT={}
def mat(m):
    if m['name'] in MT: return MT[m['name']]
    q=bpy.data.materials.new(m['name']); q.use_nodes=True; n=q.node_tree; n.nodes.clear(); o=n.nodes.new('ShaderNodeOutputMaterial'); im=n.nodes.new('ShaderNodeTexImage'); t=g['images'][g['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['uri']; im.image=bpy.data.images.load(f'{D}/{t}')
    d=n.nodes.new('ShaderNodeBsdfDiffuse'); tr=n.nodes.new('ShaderNodeBsdfTranslucent'); mx=n.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.35; ta=n.nodes.new('ShaderNodeBsdfTransparent'); m2=n.nodes.new('ShaderNodeMixShader')
    for s in(d,tr): n.links.new(im.outputs[0],s.inputs[0])
    n.links.new(d.outputs[0],mx.inputs[1]); n.links.new(tr.outputs[0],mx.inputs[2]); n.links.new(ta.outputs[0],m2.inputs[1]); n.links.new(mx.outputs[0],m2.inputs[2])
    A=[f for f in os.listdir(f'{D}/textures') if 'alpha' in f and any(x in f for x in(m['name'].split('_')[-1],))]
    if m.get('alphaMode') in('MASK','BLEND'): n.links.new(im.outputs[1],m2.inputs[0])
    else: m2.inputs[0].default_value=1
    n.links.new(m2.outputs[0],o.inputs[0]); MT[m['name']]=q; return q
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=L*1.06; T=[]
from PIL import Image
def cand():
    for _ in range(4000):
        p=LC[rng.integers(len(LC))]; d=p-C; r=np.linalg.norm(d/np.maximum((hi-lo)/2,.01))
        if r<.80 or p[2]<lo[2]+h*.25: continue
        a=d/np.linalg.norm(d); a[2]=a[2]*.5+.12; a/=np.linalg.norm(a); t=p; b=p-a*L; k=(LC-b)@a; s=np.linalg.norm(LC-b-k[:,None]*a,axis=1); inn=(k>0)&(k<L*1.0)&(s<RD); 
        yield inn.sum()/max(1,((k>L)&(k<L*1.4)&(s<RD)).sum()*4+30),b,a
G=sorted((q for q,_ in zip(cand(),range(40))),key=lambda q:-q[0]); K=0; SEL=[]
for sc_,b,a in G:
    if any(np.linalg.norm(b-t)<L*.6 for t in T): continue
    T.append(b); sd=np.cross(a,[0,0,1.]); sd/=np.linalg.norm(sd); up=np.cross(sd,a); vd=sd*math.cos(1.1)+up*math.sin(1.1); x=np.cross(a,vd); OB=[]
    for P,U,I,m in PR:
        if m['name'] in(N,) and len(PR)>1 or 'trunk' in m['name'] or 'bark' in m['name']: continue
        c=P[I[:,0]]-b; k=c@a; dv=c@vd; sx=c@x; an=np.arctan2(k/L-.55,sx/(RD*2)); wv=1+.16*np.sin(an*5+K*2.1)+.10*np.sin(an*11+K)+.05*np.sin(an*23); s=(((k/L-.53)/.50)**2+(sx/(L*.50))**2<wv**2)&(np.abs(dv)<RD*.5)&(k>0)&(k<L*1.02)&(np.abs(sx)<L*.52)|(np.abs(sx)<L*.035)&(k>0)&(k<L*.3)&(np.abs(dv)<RD*.3); J=I[s]
        if not len(J): continue
        u,inv=np.unique(J,return_inverse=True); me=bpy.data.meshes.new('m'); me.from_pydata(P[u].tolist(),[],inv.reshape(-1,3).tolist()); uv=me.uv_layers.new(); q=U[J].reshape(-1,2).copy(); q[:,1]=1-q[:,1]; uv.data.foreach_set('uv',q.astype(np.float32).ravel()); me.materials.append(mat(m)); o=bpy.data.objects.new('m',me); sc.collection.objects.link(o); OB.append(o)
    cc=b+a*L*.5+vd*3; M=Matrix((x,a,vd)).transposed().to_4x4(); M.translation=Vector(cc); cam.matrix_world=M; sc.render.filepath=OUT+f'.{K}.png'; bpy.ops.render.render(write_still=True); im=Image.open(OUT+f'.{K}.png').copy(); SEL.append((float((np.asarray(im)[...,3]>110).mean()),im)); os.remove(OUT+f'.{K}.png')
    for o in OB: bpy.data.objects.remove(o)
    K+=1
    if K==int(os.environ.get('NC',14)): break
from scipy import ndimage as nd_
SEL.sort(key=lambda q:-q[0]); at=Image.new('RGBA',(PX*2,PX*2))
for i,(c,im) in enumerate(SEL[:4]):
    a=np.asarray(im).astype(np.float32).copy(); lb,n=nd_.label(a[...,3]>60); sz=nd_.sum(np.ones_like(lb),lb,range(n+1)); a[...,3]*=sz[lb]>PX*PX*.0012   # tək qalan qırıntılar
    e=np.ones((PX,PX),np.float32); q=PX//32; r=np.minimum.reduce([np.arange(PX)[None]*e,(PX-1-np.arange(PX))[None]*e,np.arange(PX)[:,None]*e]); a[...,3]*=np.clip(r/q,0,1)
    m=a[...,3]>40; ix=nd_.distance_transform_edt(~m,return_indices=True)[1]; a[...,:3]=a[ix[0],ix[1],:3]*1.; at.paste(Image.fromarray(a.astype(np.uint8),'RGBA'),((i%2)*PX,i//2*PX))
at.save(OUT); print(N,'kart',K,'ortuk',[round(c,2) for c,_ in SEL])
