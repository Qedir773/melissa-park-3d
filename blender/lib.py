# Modelləşdirmə köməkçiləri (Blender / bpy)
import bpy,bmesh,math,random,json,os
from mathutils import Vector,Matrix,noise
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TEX=ROOT+'/web/public/tex/'
PH=os.environ.get('PH','')
M=json.load(open(ROOT+'/web/public/materials.json')); H=2.8
OBJ=[]; COL=[]; LAMPS=[]; EMIT={}; WINS=[]; MIR=[]
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); OBJ.clear(); COL.clear(); LAMPS.clear(); WINS.clear(); MIR.clear()
    try: bpy.ops.preferences.addon_enable(module='io_scene_gltf2')
    except Exception: pass
    s=bpy.context.scene; s.render.engine='CYCLES'; s.view_settings.view_transform='AgX'
_m={}
def mat(n):
    m=bpy.data.materials.get(n)
    if m: return m
    d=M[n]; m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    c=d.get('color',[1,1,1]); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=d.get('rough',.6); b.inputs['Metallic'].default_value=d.get('metal',0)
    if d.get('map'):
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(TEX+d['map']+'.webp',check_existing=True)
        mp=nt.nodes.new('ShaderNodeMapping'); s=1/d.get('size',1); mp.inputs['Scale'].default_value=(s,s,s); uv=nt.nodes.new('ShaderNodeUVMap'); uv.uv_map='uv0'
        nt.links.new(uv.outputs[0],mp.inputs[0]); nt.links.new(mp.outputs[0],t.inputs[0]); mx=nt.nodes.new('ShaderNodeVectorMath'); mx.operation='MULTIPLY'; mx.inputs[1].default_value=c
        nt.links.new(t.outputs[0],mx.inputs[0]); nt.links.new(mx.outputs[0],b.inputs['Base Color'])
    if d.get('emit'): b.inputs['Emission Color'].default_value=(*d['emit'],1); b.inputs['Emission Strength'].default_value=0; EMIT[n]=d.get('estr',1)
    if d.get('glass'): b.inputs['Alpha'].default_value=.12
    if d.get('alpha'): b.inputs['Alpha'].default_value=d['alpha']
    return m
def link(me,name,mats,lm='L'):
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    for m in ([mats] if isinstance(mats,str) else mats): me.materials.append(mat(m))
    o['lm']=lm; OBJ.append(o); return o
def boxuv(me,rot=False,off=(0,0)):
    uv=me.uv_layers.get('uv0') or me.uv_layers.new(name='uv0')
    for p in me.polygons:
        n=p.normal; a=max(range(3),key=lambda i:abs(n[i])+(.001 if i==2 else 0))
        for l in p.loop_indices:
            c=me.vertices[me.loops[l].vertex_index].co; u,v=((c.y,c.z),(c.x,c.z),(c.x,c.y))[a]
            if rot: u,v=v,u
            uv.data[l].uv=(u+off[0],v+off[1])
def smooth(me,ang=35):
    for p in me.polygons: p.use_smooth=True
    me.set_sharp_from_angle(angle=math.radians(ang))
def bmobj(bm,name,m,lm='L',uv=True,rot=False,sm=None):
    me=bpy.data.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    if uv: boxuv(me,rot)
    if sm: smooth(me,sm)
    return link(me,name,m,lm)
def box(x0,y0,z0,x1,y1,z1,m,bev=0,col=False,lm='L',rot=False,name='b',seg=2,skip=''):
    x0,x1=sorted((x0,x1)); y0,y1=sorted((y0,y1)); z0,z1=sorted((z0,z1)); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector(((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0)))
    if skip:
        bm.normal_update(); d={'x':(-1,0,0),'X':(1,0,0),'y':(0,-1,0),'Y':(0,1,0),'z':(0,0,-1),'Z':(0,0,1)}
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if any(f.normal.dot(Vector(d[k]))>.9 for k in skip)],context='FACES')
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(bev,(x1-x0)*.49,(y1-y0)*.49,(z1-z0)*.49),segments=seg,profile=.5,affect='EDGES')
    if col: COL.append([x0,y0,x1,y1])
    return bmobj(bm,name,m,lm,rot=rot,sm=40 if bev else None)
def quad(pts,m,lm='L',rot=False,name='q'):
    me=bpy.data.meshes.new(name); me.from_pydata(pts,[],[list(range(len(pts)))]); me.update(); boxuv(me,rot); return link(me,name,m,lm)
def grid(nu,nv,f,m,closed=False,lm='L',thick=0,name='g',uvs=None,sm=60):
    vs=[Vector(f(i/(nu-(0 if closed else 1)) if closed else i/(nu-1),j/(nv-1))) for j in range(nv) for i in range(nu)]
    fs=[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv-1) for i in range(nu if closed else nu-1)]
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); me.update()
    if uvs:
        uv=me.uv_layers.new(name='uv0')
        for p in me.polygons:
            for l in p.loop_indices: k=me.loops[l].vertex_index; i=k%nu; i=nu if closed and i==0 and any(me.loops[q].vertex_index%nu==nu-1 for q in p.loop_indices) else i; uv.data[l].uv=(i/(nu if closed else nu-1)*uvs[0],(k//nu)/(nv-1)*uvs[1])
    else: boxuv(me)
    o=link(me,name,m,lm)
    if thick: md=o.modifiers.new('s','SOLIDIFY'); md.thickness=thick; md.offset=0; apply(o)
    smooth(o.data,sm); return o
def apply(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; return o
def lathe(prof,x,y,z,m,seg=28,lm='P'):
    return grid(seg,len(prof),lambda u,v:(x+prof[round(v*(len(prof)-1))][0]*math.cos(-u*2*math.pi),y+prof[round(v*(len(prof)-1))][0]*math.sin(-u*2*math.pi),z+prof[round(v*(len(prof)-1))][1]),m,closed=True,lm=lm,uvs=(1,1),sm=50)
def cyl(x,y,z0,z1,r,m,seg=24,lm='P',axis='z'):
    pr=[(0,0),(r*.96,0),(r,r*.04),(r,(z1-z0)-r*.04),(r*.96,z1-z0),(0,z1-z0)]; o=lathe(pr,0,0,0,m,seg,lm)
    R={'z':Matrix(),'x':Matrix.Rotation(math.pi/2,4,'Y'),'y':Matrix.Rotation(-math.pi/2,4,'X')}[axis]
    o.data.transform(Matrix.Translation({'z':(x,y,z0),'x':(z0,x,y),'y':(x,z0,y)}[axis])@R); return o
def tube(pts,r,m,seg=8,lm='P',bez=False):
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=max(1,seg//4); c.use_fill_caps=True; s=c.splines.new('NURBS' if bez else 'POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    if bez: s.use_endpoint_u=True; s.order_u=3; s.resolution_u=6
    o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); boxuv(me); smooth(me,50); me.materials.clear(); return link(me,'tube',m,lm)
def cushion(w,d,h,m,r=.05,puff=.03,n=12,wr=.004,seed=0,lm='L',pil=False):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=n,use_grid_fill=True); hw,hd,hh=w/2,d/2,h/2; r=min(r,hh*.98)
    for v in bm.verts:
        p=Vector((v.co.x*hw,v.co.y*hd,v.co.z*hh)); u,t=v.co.x,v.co.y
        if pil:
            e=max(0,(1-abs(u)**2.6))**.55*max(0,(1-abs(t)**2.6))**.55; pin=1-.06*(1-abs(u)**2)*(abs(t)**3)-.06*(1-abs(t)**2)*(abs(u)**3); q=Vector((u*hw*(1-.07*(1-t*t)*abs(u)**3),t*hd*(1-.07*(1-u*u)*abs(t)**3),v.co.z*hh*(.06+.94*e)))
        else:
            i=Vector((max(-hw+r,min(hw-r,p.x)),max(-hd+r,min(hd-r,p.y)),max(-hh+r,min(hh-r,p.z)))); k=p-i; q=i+(k.normalized()*r if k.length>1e-6 else k)
            q.z+=math.copysign(puff*(1-u**4)*(1-t**4),v.co.z)*(abs(v.co.z)>.5); q.y+=t*puff*.5*(1-u**4)*(1-v.co.z**2); q.x+=u*puff*.35*(1-t**4)*(1-v.co.z**2)
        q+=Vector(noise.noise_vector(q*7+Vector((seed*3.1,seed,0))))*wr*2; v.co=q
    return bmobj(bm,'cush',m,lm,sm=70)
def place(objs,x=0,y=0,z=0,rz=0,rx=0,ry=0,s=1,mirror=False):
    T=Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X')@Matrix.Rotation(ry,4,'Y')@Matrix.Scale(s,4)
    for o in objs: o.data.transform(T); o.data.update()
    return objs
class grp:  # with grp() as g: ... ; g.objs
    def __enter__(s): s.i=len(OBJ); s.c=len(COL); return s
    def __exit__(s,*a): s.objs=OBJ[s.i:]
    def put(s,**k): return place(s.objs,**k)
def fx(kind,p,u=(0,0,0),v=(0,0,0)):
    """canlı effekt nöqtəsi: p mövqe, u və v vektorları; yerləşdirmə çevrilmələri ilə birgə hərəkət edir"""
    me=bpy.data.meshes.new('fx'); P=Vector(p); me.from_pydata([P,P+Vector(u),P+Vector(v)],[],[]); o=bpy.data.objects.new('fx',me); o['fx']=kind; OBJ.append(o); return o
def fxtake():
    """işarələri OBJ-dən çıxar -> [növ,p,u,v]"""
    out=[]
    for o in [q for q in OBJ if q.get('fx')]: a,b,c=[q.co.copy() for q in o.data.vertices]; out.append([o['fx'],*[[round(float(k),4) for k in w] for w in(a,b-a,c-a)]]); OBJ.remove(o)
    return out
_ph={}
def ph(n,x,y,z,rz=0,s=1,pick=None,ratio=1,lm='P',tris=None,ov=None,ratio_leaf=None,no=()):
    """Poly Haven modeli; materiallar ph_<ad>_<mat> kimi ixrac olunur"""
    bf=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{PH}/mod/{n}/{n}.gltf'); new=[o for o in bpy.data.objects if o not in bf]; bpy.context.view_layer.update(); out=[]
    ms=sorted([o for o in new if o.type=='MESH'],key=lambda o:o.name)
    if pick is not None: ms=[ms[i] for i in pick]
    if no: ms=[o for o in ms if not any(q in o.data.materials[0].name for q in no)]
    for o in ms:
        me=o.data.copy(); me.transform(o.matrix_world)
        if me.uv_layers: 
            me.uv_layers[0].name='uv0'
            for u in list(me.uv_layers)[1:]: me.uv_layers.remove(u)
        bw=bmesh.new(); bw.from_mesh(me); ds=max((max(v.co[i] for v in bw.verts)-min(v.co[i] for v in bw.verts)) for i in range(3)); bmesh.ops.remove_doubles(bw,verts=bw.verts[:],dist=ds*2e-5); bw.to_mesh(me); bw.free(); smooth(me,50)
        q=bpy.data.objects.new('ph_'+n,me); bpy.context.scene.collection.objects.link(q); q['lm']=lm; q['ph']=n
        t=sum(len(p.vertices)-2 for p in me.polygons); rr=min(ratio,(tris/len(ms)/t) if tris else 1); rr=min(1,rr*(ratio_leaf if 'lea' in o.name else 1)) if ratio_leaf else rr
        if rr<1: md=q.modifiers.new('d','DECIMATE'); md.ratio=rr; apply(q)
        for i,mm in enumerate(q.data.materials):
            if ov: q.data.materials[i]=mat(ov)
            else: mm.name='ph_'+n+('_%d'%i if False else '_'+mm.name.replace('ph_'+n+'_','')) if not mm.name.startswith('ph_') else mm.name
        out.append(q); OBJ.append(q)
    for o in new: bpy.data.objects.remove(o,do_unlink=True)
    lo=Vector([min(v.co[i] for o in out for v in o.data.vertices) for i in range(3)]); hi=Vector([max(v.co[i] for o in out for v in o.data.vertices) for i in range(3)])
    for o in out: o.data.transform(Matrix.Translation((-(lo.x+hi.x)/2,-(lo.y+hi.y)/2,-lo.z)))
    return place(out,x,y,z,rz,s=s)
# ---------- memarlıq ----------
def wall(x0,y0,x1,y1,z0=0,z1=None,m='wall',ops=(),col=True,m2=None):
    """Ox boyu divar; ops=[(a,b,za,zb)] açılışlar uzun ox üzrə"""
    z1=H if z1 is None else z1; ax=0 if abs(x1-x0)>=abs(y1-y0) else 1; a0,a1=(x0,x1) if ax==0 else (y0,y1); a0,a1=min(a0,a1),max(a0,a1)
    def b(a,c,za,zb,cl):
        if c-a<1e-4 or zb-za<1e-4: return
        q=(a,y0,za,c,y1,zb) if ax==0 else (x0,a,za,x1,c,zb); box(*q,m,col=cl and col,name='wall')
        if zb>=z1-1e-4: p=(q[0],q[1],q[3],q[4]); quad([(p[0],p[1],z1+.002),(p[2],p[1],z1+.002),(p[2],p[3],z1+.002),(p[0],p[3],z1+.002)],'cut',lm='N')
    c=a0
    for o in sorted(ops):
        b(c,o[0],z0,z1,True); b(o[0],o[1],z0,o[2],o[2]>.3); b(o[0],o[1],o[3],z1,False); c=o[1]
    b(c,a1,z0,z1,True)
def floor(x0,y0,x1,y1,m,z=0,rot=False): return quad([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],m,rot=rot,name='floor')
def ceil(x0,y0,x1,y1,z=None,m='ceiling'):
    z=H if z is None else z; o=quad([(x0,y0,z),(x0,y1,z),(x1,y1,z),(x1,y0,z)],m,name='ceil'); o['ceil']=1; return o
def skirt(x0,y0,x1,y1,gaps=(),m='trim',h=.09,t=.014):
    """Otağın daxili perimetri üzrə plintus; gaps=[(tərəf,a,b)] tərəf: S,N,W,E"""
    for s,a0,a1 in(('S',x0,x1),('N',x0,x1),('W',y0,y1),('E',y0,y1)):
        c=a0
        for g in sorted([g for g in gaps if g[0]==s],key=lambda g:g[1])+[(s,a1,a1)]:
            if g[1]-c>.02:
                q={'S':(c,y0,g[1],y0+t),'N':(c,y1-t,g[1],y1),'W':(x0,c,x0+t,g[1]),'E':(x1-t,c,x1,g[1])}[s]; box(q[0],q[1],0,q[2],q[3],h,m,lm='L',skip='z')
            c=max(c,g[2])
def door(ax,c,a,b,th,hinge=0,open_=1.45,side=1,m='door',h=2.12,handle=True,leaf=True):
    """ax='x' divar X boyu (y=c mərkəz). a..b açılış. hinge 0=a,1=b. side: açılma istiqaməti"""
    t=th/2+.012; w=.07
    def bb(p0,p1,q0,q1,z0,z1,mm,bev=.004): 
        return box(p0,c+q0,z0,p1,c+q1,z1,mm,bev) if ax=='x' else box(c+q0,p0,z0,c+q1,p1,z1,mm,bev)
    for s in(-1,1):
        q=(t-.012-.002,t+.006) if s>0 else (-t-.006,-t+.014)
        bb(a-w+.012,a+.012,*q,0,h+w-.012,'doorframe'); bb(b-.012,b+w-.012,*q,0,h+w-.012,'doorframe'); bb(a+.012,b-.012,*q,h-.012,h+w-.012,'doorframe')
    bb(a,a+.02,-t+.01,t-.01,0,h,'doorframe',0); bb(b-.02,b,-t+.01,t-.01,0,h,'doorframe',0); bb(a+.02,b-.02,-t+.01,t-.01,h-.02,h,'doorframe',0)
    if not leaf: return None
    W=b-a-.05
    with grp() as g:
        box(0,-.02,.008,W,.02,h-.028,m,.003,rot=True)
        for k in(.32,.66): box(.0,-.0208,h*k,W,-.0195,h*k+.006,'black_metal'); box(.0,.0195,h*k,W,.0208,h*k+.006,'black_metal')
        for s in(-1,1): box(W-.075,s*.02,.98,W-.045,s*.028,1.06,'black_metal',.002,lm='P'); tube([(W-.06,s*.028,1.02),(W-.06,s*.062,1.02),(W-.19,s*.062,1.02)],.008,'black_metal')
    ang=open_*side*(1 if hinge==0 else -1)*(1 if ax=='x' else -1)
    if hinge: 
        for o in g.objs: o.data.transform(Matrix.Rotation(math.pi,4,'Z'))
    px=(b-.025 if hinge else a+.025); X,Y=(px,c+side*(th/2-.01)) if ax=='x' else (c+side*(th/2-.01),px)
    g.put(x=X,y=Y,rz=ang+(0 if ax=='x' else math.pi/2)); return g.objs
def window(ax,c,a,b,z0,z1,th,out,cols=3,trans=None,door_=None,sill=True,m='pvc',handle=True):
    WINS.append([ax,c,a,b,z0,z1,out]); """out=±1 çöl tərəf. trans: aşağı fiksə hündürlüyü. door_=(a,b) hissəsi döşəməyə qədər qapı"""
    f=.055; d=.07; q0,q1=(c-d/2,c+d/2); of=out*(th/2-.12); q0+=of;q1+=of
    def bb(p0,p1,z0,z1,mm=m,e=0,bev=.006,lm='L'): 
        return box(p0,q0-e,z0,p1,q1+e,z1,mm,bev,lm=lm) if ax=='x' else box(q0-e,p0,z0,q1+e,p1,z1,mm,bev,lm=lm)
    bb(a,a+f,z0,z1); bb(b-f,b,z0,z1); bb(a+f,b-f,z0,z0+f); bb(a+f,b-f,z1-f,z1); w=(b-a)/cols
    for i in range(1,cols): bb(a+i*w-.04,a+i*w+.04,z0+f,z1-f)
    bd=len(OBJ); isd=cols==1 and z0<.1 and b-a<1.2
    if trans: bb(a+f,b-f,z0+trans-.03,z0+trans+.03,e=.002)
    for i in range(cols):
        if cols>1 and i==cols//2: continue
        p0,p1=a+i*w+(f if i==0 else .04),a+(i+1)*w-(f if i==cols-1 else .04); zz=z0+(trans+.03 if trans else f); g=.045
        bb(p0,p0+g,zz,z1-f,e=.008); bb(p1-g,p1,zz,z1-f,e=.008); bb(p0+g,p1-g,zz,zz+g,e=.008); bb(p0+g,p1-g,z1-f-g,z1-f,e=.008)
        if handle:
            hx=p1-g/2 if i==0 else p0+g/2; hy=(q0 if out>0 else q1)-out*.008; zc=(zz+z1)/2-.1
            pts=[(hx,hy,zc),(hx,hy-out*.04,zc),(hx,hy-out*.04,zc-.12)] if ax=='x' else [(hy,hx,zc),(hy-out*.04,hx,zc),(hy-out*.04,hx,zc-.12)]; tube(pts,.008,'steel')
    y=c+of; g=quad([(a,y,z0),(b,y,z0),(b,y,z1),(a,y,z1)] if ax=='x' else [(y,a,z0),(y,b,z0),(y,b,z1),(y,a,z1)],'glass',lm='N',name='glass'); g['glass']=1
    if isd:
        for q in OBJ[bd:]: q['part']='bal:%s:%.3f:%.3f:%.3f:%d'%(ax,c+of,a,b,out)
    if sill: 
        i=c-out*(th/2+.05); o=c+of-out*d/2; s0,s1=sorted((i,o)); (box(a-.04,s0,z0-.030,b+.04,s1,z0+.008,'sill',.006) if ax=='x' else box(s0,a-.04,z0-.030,s1,b+.04,z0+.008,'sill',.006))
def curtain(ax,c,a,b,z0,z1,m='curtain',n=None,amp=.035,seed=1,lm='L',face=1):
    w=abs(b-a); n=n or max(3,int(w/.11)); r=random.Random(seed); ph_=[r.uniform(-.5,.5) for _ in range(n+2)]; am=[r.uniform(.7,1.2) for _ in range(n+2)]
    def f(u,v):
        k=u*n; i=min(int(k),n); s=math.sin(k*2*math.pi+ph_[i]*(1-v)*.6); y=c+amp*am[i]*s*(1-.35*v)+.012*noise.noise(Vector((u*5,v*3,seed))); x=a+(b-a)*u+.012*math.sin(k*4*math.pi)*(1-v*.5); z=z0+(z1-z0)*v
        return (x,y,z) if ax=='x' else (y,x,z)
    o=grid(n*10+1,7,f,m,lm=lm,uvs=(w*1.8,z1-z0),sm=80,name='curt')
    if (face if ax=='y' else -face)*(1 if b>a else -1)<0: o.data.flip_normals()   # üz otağa baxır
    return o
def lamp(kind,x,y,z,w,color=(1,.78,.56),size=.1,size2=None,rot=(0,0,0),spread=None):
    l=bpy.data.lights.new('L',kind); l.energy=w; l.color=color
    if kind=='AREA': l.shape='RECTANGLE' if size2 else 'DISK'; l.size=size; l.size_y=size2 or size; l.spread=spread or math.pi
    if kind=='POINT': l.shadow_soft_size=size
    if kind=='SPOT': l.spot_size=spread or 1.9; l.spot_blend=.8; l.shadow_soft_size=size
    o=bpy.data.objects.new('L',l); o.location=(x,y,z); o.rotation_euler=rot; bpy.context.scene.collection.objects.link(o); LAMPS.append(o); return o
def downlight(x,y,w=9,z=None,r=.045,spread=2.1):
    w*=2.2 if z is None else 1.4
    z=H if z is None else z; o=lathe([(r+.014,0),(r+.012,-.006),(r,-.004),(r-.004,.0)],x,y,z,'pvc',18,'P'); o['ceil']=1; o=lathe([(r-.004,-.001),(0,-.001)],x,y,z,'lampwarm',18,'N'); o['ceil']=1; lamp('SPOT',x,y,z-.02,w,size=.04,spread=spread)
