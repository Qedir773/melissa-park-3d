# Mebel və avadanlıq (mərkəz: döşəmədə, arxa tərəf +Y)
from lib import *
pi=math.pi
def sofa(w=2.2,d=.95,m='sofa',pil=('linen','accent'),chaise=0,seed=1):
    with grp() as g:
        n=2 if w<2.5 else 3; aw=.16; iw=w-2*aw; cw=iw/n
        box(-w/2+.02,-d/2+.04,.13,w/2-.02,d/2,.29,m,.025)
        for s in(-1,1):
            c=cushion(aw,d-.02,.46,m,.05,.008,8,.002,seed+s); place([c],s*(w/2-aw/2),0,.36)
            for y in(-d/2+.1,d/2-.08): box(s*(w/2-.12)-.02,y-.02,0,s*(w/2-.12)+.02,y+.02,.135,'black_metal',lm='P')
        c=cushion(iw+.02,.2,.55,m,.05,.004,8,.002,seed+5); place([c],0,d/2-.1,.44)
        for i in range(n):
            x=-iw/2+cw*(i+.5); c=cushion(cw-.008,d-.2,.19,m,.055,.018,12,.004,seed+i*7); place([c],x,-.09,.375)
            c=cushion(cw-.02,.19,.46,m,.07,.03,12,.006,seed+i*11+3); place([c],x,d/2-.27,.67,rx=-.2)
        for k,(pm,px,rz) in enumerate(((pil[0],-iw/2+.24,.25),(pil[1],-iw/2+.58,-.12),(pil[0],iw/2-.27,-.3))):
            c=cushion(.47,.47,.17,pm,n=11,pil=True,wr=.006,seed=seed+k); place([c],px,-.03+.02*k,.68,rz=rz,rx=pi/2-.38)
    return g
def rug(w,d,m='rug'):
    with grp() as g: box(-w/2,-d/2,.001,w/2,d/2,.014,m,.006)
    return g
def coffee(w=1.1,d=.6,h=.36,top='marble_slab_t'):
    with grp() as g:
        box(-w/2,-d/2,h-.03,w/2,d/2,h,'quartz',.008)
        for s in(-1,1): 
            x=s*(w/2-.12); r=.011
            tube([(x,-d/2+.07,h-.04),(x,-d/2+.07,.012),(x,d/2-.07,.012),(x,d/2-.07,h-.04)],r,'black_metal')
        tube([(-w/2+.12,0,.012),(w/2-.12,0,.012)],.011,'black_metal')
    return g
def books(x,y,z,rz=0,n=3,seed=0):
    r=random.Random(seed)
    with grp() as g:
        c=0
        for i in range(n):
            t=r.uniform(.018,.032); w=r.uniform(.2,.25); 
            with grp() as b: box(-w/2,-.085,c,w/2,.085,c+t,('book1','book2','book3')[(i+seed)%3],.003,lm='P'); box(-w/2+.006,-.087,c+.003,w/2+.0015,.08,c+t-.003,'plastic_white',lm='P')
            b.put(rz=r.uniform(-.15,.15)); c+=t
    return g.put(x=x,y=y,z=z,rz=rz)
def table(w,d,h=.75,top='quartz',leg='black_metal'):
    with grp() as g:
        box(-w/2,-d/2,h-.028,w/2,d/2,h,top,.006); box(-w/2+.08,-d/2+.08,h-.06,w/2-.08,d/2-.08,h-.028,leg)
        for s in(-1,1):
            x=s*(w/2-.17); tube([(x,-d/2+.1,h-.05),(x+s*.05,-d/2+.13,.01),(x+s*.05,d/2-.13,.01),(x,d/2-.1,h-.05)],.016,leg)
    return g
def chair(m='cream',leg='black_metal'):
    """Bir parça qabıqlı stul, üz -Y"""
    P=[(-.22,.462),(-.205,.478),(-.12,.472),(0,.455),(.10,.45),(.165,.475),(.20,.545),(.222,.64),(.245,.74),(.262,.82),(.262,.845)]
    def f(u,v):
        k=v*(len(P)-1); i=min(int(k),len(P)-2); t=k-i; y=P[i][0]*(1-t)+P[i+1][0]*t; z=P[i][1]*(1-t)+P[i+1][1]*t; s=u*2-1; w=.225+.02*math.sin(v*pi)-.03*max(0,v-.75)*4*.6-.02*max(0,.15-v)*6
        b=max(0,min(1,(v-.45)*2.2)); return (s*w*(1-.12*b*abs(s)**2),y-b*.085*abs(s)**2.2,z+(.055*(1-b)+.0*b)*abs(s)**2.6)
    with grp() as g:
        o=grid(15,23,f,m,thick=.034,sm=80); md=o.modifiers.new('b','BEVEL'); md.width=.011; md.segments=2; md.limit_method='ANGLE'; apply(o); smooth(o.data,80)
        for sx in(-1,1):
            for y0,y1 in((-.10,-.21),(.12,.23)): tube([(sx*.12,y0,.44),(sx*.205,y1,.004)],.0095,leg)
        box(-.15,-.13,.425,.15,.15,.437,leg,lm='P')
    return g
def tvunit(w=1.8,m='walnut',tv=1.45,z=1.02):
    with grp() as g:
        box(-w/2,-.2,.17,w/2,.2,.50,m,.004,rot=True)
        for i in range(3): a=-w/2+.012+i*(w-.024)/3; box(a+.003,-.217,.182,a+(w-.024)/3-.003,-.2,.488,m,.003,rot=True)
        for s in(-1,1): box(s*(w/2-.2)-.015,-.15,0,s*(w/2-.2)+.015,.15,.17,'black_metal',lm='P')
        if tv: h=tv*.5625; fx('tv',(-tv/2+.012,.1635,z+.012),(tv-.024,0,0),(0,0,h-.024)); box(-tv/2,.165,z,tv/2,.2,z+h,'black_glass',.004); box(-tv/2,.158,z-.012,tv/2,.2,z+.002,'black_metal',lm='P'); box(-.46,-.09,.50,.46,.0,.555,'dark_fabric',.012,lm='P',name='g'); box(w/2-.42,-.08,.50,w/2-.22,.06,.528,'black_glass',.004,lm='P',name='g')
    return g
def tvwall(tv=1.2,z=1.15):
    with grp() as g: h=tv*.5625; fx('tv',(-tv/2+.012,-.0465,z+.012),(tv-.024,0,0),(0,0,h-.024)); box(-tv/2,-.045,z,tv/2,-.008,z+h,'black_glass',.004); box(-tv/2+.2,-.01,z+.1,tv/2-.2,0,z+h-.1,'black_metal',lm='P')
    return g
def nightstand(lamp_=True,w=.45,m='walnut'):
    with grp() as g:
        box(-w/2,-.2,.12,w/2,.2,.5,m,.005,rot=True); box(-w/2+.012,-.215,.135,w/2-.012,-.2,.305,m,.003,rot=True); box(-w/2+.012,-.215,.315,w/2-.012,-.2,.485,m,.003,rot=True)
        for z in(.292,.472): box(-.06,-.222,z,.06,-.214,z+.008,'brass',lm='P')
        for sx in(-1,1):
            for sy in(-1,1): box(sx*(w/2-.03)-.012,sy*.17-.012,0,sx*(w/2-.03)+.012,sy*.17+.012,.12,'black_metal',lm='P')
        if lamp_:
            lathe([(0,.5),(.06,.5),(.062,.508),(.02,.516),(.028,.56),(.052,.62),(.05,.66),(.022,.71),(.009,.73),(.009,.80)],0,.02,0,'ceramic'); lathe([(.10,.74),(.128,.74),(.104,.93),(.1,.93),(.124,.742)],0,.02,0,'shade',28,'N'); g.lamp=1
    return g
def bed(w=1.6,L=2.05,cloth=True,m='sofa',seed=2,throw='dark_fabric'):
    import bpy
    with grp() as g:
        # başlıq: şaquli yumşaq panellər
        n=8; ww=w+.24; 
        for i in range(n): c=cushion(ww/n-.003,.085,.98,m,.03,.01,6,.001,i); place([c],-ww/2+ww/n*(i+.5),L/2+.01,.60)
        box(-w/2-.05,-L/2,.09,w/2+.05,L/2,.31,m,.03); 
        for s in(-1,1): box(s*(w/2-.15)-.03,-L/2+.1,0,s*(w/2-.15)+.03,-L/2+.16,.1,'black_metal',lm='P')
        c=cushion(w-.03,L-.05,.24,'bed_white',.06,.008,10,.002,3); place([c],0,0,.41)
        for sx in(-1,1):
            c=cushion(.7,.48,.19,'bed_white',n=12,pil=True,wr=.012,seed=seed+sx); place([c],sx*w*.245,L/2-.24,.66,rx=.62)
            c=cushion(.62,.44,.17,'linen',n=12,pil=True,wr=.011,seed=seed+sx+4); place([c],sx*w*.225,L/2-.43,.655,rx=.75)
        c=cushion(.5,.3,.15,throw,n=11,pil=True,wr=.007,seed=9); place([c],0,L/2-.66,.655,rx=.85)
    if cloth:
        sc=bpy.context.scene; T=[]; raw=[]
        def sim(w2,l2,y0,z0,mt,q=.16,nx=46,ny=40,th=.022,fr=34):
            bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=nx,y_segments=ny,size=.5)
            for v in bm.verts: v.co=Vector((v.co.x*w2,v.co.y*l2+y0,z0+.012*noise.noise(v.co*6)))
            me=bpy.data.meshes.new('cl'); bm.to_mesh(me); bm.free(); boxuv(me); o=link(me,'cloth',mt); c=o.modifiers.new('c','CLOTH'); s=c.settings; s.quality=6; s.mass=q; s.bending_stiffness=.9; s.tension_stiffness=18; s.compression_stiffness=18; c.collision_settings.distance_min=.008; c.collision_settings.use_self_collision=False
            sc.frame_start=1; sc.frame_end=fr; c.point_cache.frame_end=fr
            for f in range(1,fr+1): sc.frame_set(f)
            apply(o); md=o.modifiers.new('ss','SMOOTH'); md.iterations=2; md.factor=.4; apply(o); raw.append(o.data.copy()); md2=o.modifiers.new('s','SOLIDIFY'); md2.thickness=th; md2.offset=1; apply(o); smooth(o.data,85); sc.frame_set(1); return o
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); 
        for v in bm.verts: v.co=Vector((v.co.x*(w+.02),v.co.y*(L-.02),.27+v.co.z*.54+0))
        bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.05,segments=3,affect='EDGES'); me=bpy.data.meshes.new('col'); bm.to_mesh(me); bm.free(); co=bpy.data.objects.new('col',me); sc.collection.objects.link(co); co.modifiers.new('k','COLLISION'); co.collision.thickness_outer=.01; co.collision.cloth_friction=20
        with grp() as g2:
            d=sim(w+.62,1.42,-.36,.60,'bed_white'); 
        with grp() as g3:   # pled: yorğanın öz səthindən kəsilir, ona görə heç vaxt altına düşmür
            bm=bmesh.new(); bm.from_mesh(raw[0]); bm.normal_update(); up=sum(f.normal.z*f.calc_area() for f in bm.faces)
            for co_,no_ in(((0,-.98,0),(0,-1,0)),((0,-.42,0),(0,1,0))): bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co_,plane_no=no_,clear_outer=True)
            if up<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
            bm.normal_update(); N={v:v.normal.copy() for v in bm.verts}
            for v,n in N.items(): v.co+=n*(.026+.004*noise.noise(v.co*9))
            me=bpy.data.meshes.new('cl'); bm.to_mesh(me); bm.free(); boxuv(me); o=link(me,'cloth',throw); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.012; md.offset=1; apply(o); smooth(o.data,85)
        bpy.data.objects.remove(co); g.objs+=g2.objs+g3.objs
    return g
def wardrobe(w,h=2.6,d=.6,m='kitchen_white',mir=False,n=None):
    """arxa +Y, üz -Y; hündür dolab"""
    n=n or max(1,round(w/.5))
    with grp() as g:
        box(-w/2,-d/2+.02,0,w/2,d/2,h,'walnut',0,rot=True); k=w/n
        for i in range(n):
            a=-w/2+i*k; mm='mirror' if mir and i==n//2 else m; box(a+.0015,-d/2,.06,a+k-.0015,-d/2+.02,h-.002,mm,.0015)
            s=1 if i%2==0 else -1; hx=a+k-.035 if s>0 else a+.035; box(hx-.006,-d/2-.022,.95,hx+.006,-d/2-.012,1.25,'black_metal',lm='P'); 
            for z in(.97,1.22): box(hx-.004,-d/2-.014,z,hx+.004,-d/2,z+.01,'black_metal',lm='P')
        box(-w/2,-d/2+.03,0,w/2,-d/2+.035,.06,'black_metal')
    return g
SINK=[None]
def kitchen(w,d=.6,uppers=True,top='quartz',sink=None,hob=None,fridge=None,oven=True,up=(None,None),front='kitchen_white',side=None,wm=None,low=None,bs=None):
    """Xətti mətbəx: arxa +Y (divar), x: -w/2..w/2; fridge: soyuducu (x0,x1); sink/hob: x mərkəz"""
    a,b=-w/2,w/2; yb=d/2; yf=-d/2; lf=low or front
    def hnd(x,z,l=.09):
        box(x-l,yf-.026,z,x+l,yf-.018,z+.008,'black_metal',.002,lm='P',name='g'); [box(x+q*(l-.012)-.004,yf-.019,z+.001,x+q*(l-.012)+.004,yf+.001,z+.007,'black_metal',lm='P',name='g') for q in(-1,1)]
    with grp() as g:
        s0,s1=(a,b)
        if fridge:
            f0,f1=fridge; box(f0,yf+.02,0,f1,yb,2.3,front,0); box(f0+.002,yf,.08,f1-.002,yf+.02,.88,front,.002); box(f0+.002,yf,.884,f1-.002,yf+.02,2.298,front,.002)
            for z0,z1 in((.55,.86),(.92,1.3)): xx=f1-.05 if f0<=a+.01 else f0+.05; box(xx-.006,yf-.024,z0,xx+.006,yf-.012,z1,'black_metal',lm='P')
            if f0<=a+.01: s0=f1
            else: s1=f0
        box(s0,yf+.06,.0,s1,yf+.07,.1,'black_metal')
        if sink is None: box(s0,yf+.022,.1,s1,yb,.86,lf,0)
        else:   # dolab: rakovinanın yeri boşdur
            kx0,kx1,ky0,ky1=sink-.275,sink+.275,yf+.07,yf+.50; box(s0,yf+.022,.1,s1,yb,.66,lf,0)
            for q in((s0,yf+.022,kx0,yb),(kx1,yf+.022,s1,yb),(kx0,yf+.022,kx1,ky0),(kx0,ky1,kx1,yb)): box(q[0],q[1],.66,q[2],q[3],.86,lf,0)
        cuts=[]; 
        n=max(1,round((s1-s0)/.6)); k=(s1-s0)/n
        for i in range(n):
            x0=s0+i*k; xm=x0+k/2; 
            if oven and hob is not None and x0<=hob<x0+k: box(x0+.004,yf-.002,.27,x0+k-.004,yf+.022,.845,'black_glass',.004); tube([(x0+.07,yf-.03,.725),(x0+k-.07,yf-.03,.725)],.007,'steel'); [tube([(q,yf,.725),(q,yf-.03,.725)],.006,'steel') for q in(x0+.09,x0+k-.09)]; box(x0+.004,yf-.004,.765,x0+k-.004,yf,.845,'steel',.002,lm='P',name='g'); box(xm-.055,yf-.005,.785,xm+.055,yf-.003,.825,'black_glass',lm='P',name='g'); [box(q-.017,yf-.020,.788,q+.017,yf-.003,.822,'steel',.006,lm='P',name='g') for q in(x0+.075,x0+.13,x0+k-.075,x0+k-.13)]; box(x0+.002,yf,.105,x0+k-.002,yf+.022,.265,lf,.002); hnd(xm,.235); continue
            if wm is not None and x0<=wm<x0+k:
                box(x0+.004,yf-.004,.03,x0+k-.004,yf+.022,.845,'plastic_white',.004); q=lathe([(.0,.004),(.13,.012),(.145,.018),(.175,.02),(.19,.012),(.192,0)],0,0,0,'steel',32); q.data.transform(Matrix.Translation((xm,yf-.003,.42))@Matrix.Rotation(pi/2,4,'X')); q=lathe([(.0,.0225),(.13,.021),(.135,.018)],0,0,0,'black_glass',32); q.data.transform(Matrix.Translation((xm,yf-.003,.42))@Matrix.Rotation(pi/2,4,'X')); box(x0+.03,yf-.007,.74,x0+k-.03,yf-.003,.82,'black_glass',lm='P'); fx('wm',(xm,yf-.0275,.42),(.128,0,0),(0,0,.128)); continue
            if i%2==1: 
                for z0,z1 in((.105,.35),(.354,.60),(.604,.845)): (box(x0+.002,yf,z0,x0+k-.002,yf+.022,z1,lf,.002),hnd(xm,z1-.035))
            else: box(x0+.002,yf,.105,x0+k-.002,yf+.022,.845,lf,.002); hnd(xm,.81)
        # dəzgah üstü (lavabo üçün kəsik)
        zt=.90
        if sink is not None:
            sx0,sx1,sy0,sy1=sink-.255,sink+.255,yf+.09,yf+.48
            for q in((s0,yf-.015,sx0,yb),(sx1,yf-.015,s1,yb),(sx0,yf-.015,sx1,sy0),(sx0,sy1,sx1,yb)): box(q[0],q[1],.862,q[2],q[3],zt,top,0)
            SINK[0](sink,(sy0+sy1)/2,sx1-sx0,sy1-sy0,zt)
        else: box(s0,yf-.015,.862,s1,yb,zt,top,.002)
        box(s0,yb-.014,zt,s1,yb-.002,zt+.55,bs or top,0)
        if hob is not None:
            box(hob-.29,yf+.05,zt,hob+.29,yb-.06,zt+.006,'black_glass',.002)
            for hx,hy,r in((-.15,-.1,.085),(.15,-.1,.07),(-.15,.13,.07),(.15,.13,.085)): lathe([(r,.0068),(r-.004,.0072),(r-.008,.0068)],hob+hx,hy,zt,'steel',28)
        if uppers:
            u0,u1=(up[0] if up[0] is not None else s0),(up[1] if up[1] is not None else s1); zu=1.45; box(u0,yb-.33,zu,u1,yb,2.3,front,0); n=max(1,round((u1-u0)/.6)); k=(u1-u0)/n
            for i in range(n):
                x0=u0+i*k; box(x0+.002,yb-.352,zu-.01,x0+k-.002,yb-.332,2.298,front,.002)
            box(u0+.02,yb-.06,zu-.012,u1-.02,yb-.045,zu-.004,'led',lm='N'); lamp('AREA',(u0+u1)/2,yb-.06,zu-.02,5*(u1-u0),size=u1-u0-.04,size2=.02); g.lamps=[LAMPS[-1]]
            if hob is not None: box(hob-.28,yb-.4,zu-.03,hob+.28,yb-.05,zu-.012,'steel',.003)
    return g
def toilet():
    with grp() as g:
        box(-.26,.0,0,.26,.16,1.14,'kitchen_white',.002); box(-.12,-.006,.92,.12,0,1.06,'chrome',.003,lm='P')
        def f(u,v):
            a=u*2*pi; prof=[(.30,.10),(.62,.16),(.86,.27),(.98,.36),(1,.40),(.97,.408),(.80,.402),(.74,.36),(.45,.24),(.0,.2)]; k=v*(len(prof)-1); i=min(int(k),len(prof)-2); t=k-i; r=prof[i][0]*(1-t)+prof[i+1][0]*t; z=prof[i][1]*(1-t)+prof[i+1][1]*t
            c,s=math.cos(-a),math.sin(-a); y=-.27+r*.27*s*(1 if s<0 else .95); x=r*.18*math.copysign(abs(c)**.85,c); return(x,min(y,-.002),z)
        grid(36,24,f,'ceramic',closed=True,lm='P',sm=60)
        def q(u,v): a=-u*2*pi; r=[1.01,1.02,1.0,.9,0][round(v*4)]; z=[.41,.425,.437,.442,.444][round(v*4)]; c,s=math.cos(a),math.sin(a); return(r*.182*math.copysign(abs(c)**.85,c),min(-.27+r*.272*s,-.01),z)
        grid(36,5,q,'plastic_white',closed=True,lm='P',sm=50)
    return g
def vanity(w=.6,d=.46,top='quartz',front='walnut',mirror_h=.8):
    with grp() as g:
        box(-w/2,-d/2,.42,w/2,d/2,.80,front,.004,rot=True); box(-w/2+.004,-d/2-.018,.425,w/2-.004,-d/2,.60,front,.003,rot=True); box(-w/2+.004,-d/2-.018,.606,w/2-.004,-d/2,.785,front,.003,rot=True); box(-w/2-.005,-d/2-.02,.80,w/2+.005,d/2,.825,top,.003)
        lathe([(0,.03),(.10,.034),(.165,.07),(.188,.125),(.195,.128),(.198,.122),(.18,.06),(.13,.004),(0,0)],0,-.03,.825,'ceramic',36); fy=d/2-.06; tube([(0,fy,.825),(0,fy,1.05),(0,fy-.02,1.08),(0,fy-.13,1.08)],.012,'chrome',12); tube([(0,fy,1.05),(.0,fy+.01,1.12)],.006,'chrome')
        box(-w/2+.02,d/2-.03,1.12,w/2-.02,d/2-.012,1.12+mirror_h,'mirror',.002); box(-w/2+.035,d/2-.012,1.135,w/2-.035,d/2-.004,1.105+mirror_h,'led',lm='N'); lamp('AREA',0,d/2-.02,1.12+mirror_h+.03,9,size=w,size2=.03,rot=(-.5,0,0)); lamp('AREA',0,-d/2+.25,1.12+mirror_h/2,9,size=w*.8,size2=mirror_h*.8,rot=(-pi/2,0,0)); LAMPS[-1].location.y=d/2-.04
        lathe([(0,0),(.032,0),(.034,.01),(.034,.12),(.012,.135),(.012,.16),(0,.162)],w/2-.09,d/2-.1,.825,'black_metal')
    return g
def shower(w,d,glass='y',tray='ceramic',m='chrome'):
    """künc duşu, arxa +Y; şüşə arakəsmə"""
    with grp() as g:
        box(-w/2,-d/2,0,w/2,d/2,.035,tray,.008); cyl(0,0,.034,.037,.05,'chrome'); y=d/2-.03; tube([(0,y,1.0),(0,y,2.12),(0,y-.03,2.16),(0,y-.36,2.16)],.011,m,12); lathe([(0,.02),(.03,.02),(.12,.008),(.125,0),(0,0)],0,y-.36,2.13,m,32); box(-.12,y-.03,1.0,.12,y+.02,1.05,m,.01,lm='P'); tube([(.1,y-.03,1.0),(.17,y-.07,.75),(.2,y-.05,1.0),(.16,y-.03,1.5)],.006,m,8,bez=True); cyl(.16,y-.05,1.48,1.56,.02,m)
        if 'y' in glass: q=quad([(-w/2,-d/2+.01,.035),(w/2,-d/2+.01,.035),(w/2,-d/2+.01,2.0),(-w/2,-d/2+.01,2.0)],'glass',lm='N'); box(-w/2,-d/2,1.995,w/2,-d/2+.02,2.01,m,lm='P'); box(-.01-w/2,-d/2,.035,-w/2+.01,-d/2+.02,2.0,m,lm='P')
        if 'x' in glass: q=quad([(-w/2+.01,-d/2,.035),(-w/2+.01,d/2,.035),(-w/2+.01,d/2,2.0),(-w/2+.01,-d/2,2.0)],'glass',lm='N'); box(-w/2,-d/2,1.995,-w/2+.02,d/2,2.01,m,lm='P')
        if 'X' in glass: q=quad([(w/2-.01,-d/2,.035),(w/2-.01,d/2,.035),(w/2-.01,d/2,2.0),(w/2-.01,-d/2,2.0)],'glass',lm='N'); box(w/2-.02,-d/2,1.995,w/2,d/2,2.01,m,lm='P')
    return g
def pendant(x,y,z=1.62,w=26,kind=0,ceil_z=None):
    cz=H if ceil_z is None else ceil_z; o=cyl(x,y,cz-.025,cz,.05,'black_metal'); o['ceil']=1; o=tube([(x,y,z+.2),(x,y,cz-.02)],.0025,'black_metal',4); o['ceil']=1
    if kind==0: q=[lathe([(.012,.24),(.02,.235),(.024,.2),(.15,.06),(.175,.0),(.17,.0),(.145,.058),(.02,.19)],x,y,z,'black_metal',36),lathe([(.0,.03),(.035,.045),(.045,.08),(.035,.115),(0,.13)],x,y,z,'lampwarm',18,'N')]
    else: q=[lathe([(0,0),(.06,.012),(.11,.05),(.13,.11),(.11,.17),(.06,.205),(.02,.215)],x,y,z,'lampwarm',28,'N')]
    for o in q: o['ceil']=1
    lamp('SPOT' if kind==0 else 'POINT',x,y,z+.05,w,size=.05,spread=2.5)
def floorlamp(h=1.62):
    with grp() as g: cyl(0,0,0,.02,.14,'black_metal'); tube([(0,0,.02),(0,0,h-.12)],.009,'black_metal'); lathe([(.16,h-.24),(.19,h-.24),(.15,h+.04),(.146,h+.04),(.186,h-.238)],0,0,0,'shade',30,'N')
    return g
def plant(x,y,h=1.35,kind=3,pr=.17,ph_h=.32,rz=0,tris=9000,m='pot'):
    lathe([(0,0),(pr*.72,0),(pr*.78,.01),(pr,ph_h-.01),(pr,ph_h),(pr-.018,ph_h),(pr-.024,ph_h-.04)],x,y,0,m,30); lathe([(pr-.02,ph_h-.045),(0,ph_h-.035)],x,y,0,'soil',18); s=(h-ph_h)/{0:1.2,1:.8,2:1.2,3:1.9}[kind]; return ph('pachira_aquatica_01',x,y,ph_h-.05,rz,s=s,pick=[kind,kind+4],tris=3200,ratio_leaf={0:4.,1:3,2:6,3:8.5}[kind])
def ac(w=.85):
    with grp() as g: box(-w/2,-.2,0,w/2,0,.29,'plastic_white',.03,seg=3); box(-w/2+.05,-.203,.03,w/2-.05,-.15,.045,'black_metal',lm='P')
    return g
def frame(w,h,m,x0=0): 
    with grp() as g:
        t=.018
        for q in((-w/2,-h/2,w/2,-h/2+t),(-w/2,h/2-t,w/2,h/2),(-w/2,-h/2+t,-w/2+t,h/2-t),(w/2-t,-h/2+t,w/2,h/2-t)): box(q[0],-.028,q[1],q[2],0,q[3],'black_metal',0,lm='P')
        o=quad([(-w/2+t,-.01,-h/2+t),(w/2-t,-.01,-h/2+t),(w/2-t,-.01,h/2-t),(-w/2+t,-.01,h/2-t)],m); 
        for l,uv in zip(range(4),((0,0),(1,0),(1,1),(0,1))): o.data.uv_layers['uv0'].data[l].uv=uv
    return g
def socket(x,y,z,ax,s,n=1):
    for i in range(n):
        o=i*.082; (box(x+o-.04,y,z-.04,x+o+.04,y+s*.008,z+.04,'plastic_white',.003,lm='P') if ax=='x' else box(x,y+o-.04,z-.04,x+s*.008,y+o+.04,z+.04,'plastic_white',.003,lm='P'))
def hall_light(x0,y0,x1,y1,w=20):
    o=box(x0,y0,H-.012,x1,y1,H-.001,'led',0,lm='N'); o['ceil']=1; lamp('AREA',(x0+x1)/2,(y0+y1)/2,H-.02,w,size=x1-x0,size2=y1-y0)
