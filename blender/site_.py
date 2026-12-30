# Həyət və küçələr (dünya koordinatları: x şərq, y şimal, metr)
from scenes import *
from ext import *
from street import *
import shapely
from shapely.geometry import Polygon,LineString,Point,box as SB,MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
BL=json.load(open(ROOT+'/data/blocks.json')); CTX=json.load(open(ROOT+'/data/ctx.json'))
O=Vector((61.14,-74.02)); EX=Vector((-11.21,-85.65)).normalized(); EY=Vector((-EX.y,EX.x))
FA=math.atan2(EX.y,EX.x)
def LW(X,Y): p=O+EX*X+EY*Y; return (p.x,p.y)
def LP(P): return Polygon([LW(*p) for p in P])
def LB(x0,y0,x1,y1): return LP([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
SITE_J={}
def polys(g): return [] if g.is_empty else [q for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and q.area>.02]
def poly(g,z,m,simp=.03):
    vs=[];fs=[]
    for q in polys(g.simplify(simp)):
        for t in shapely.constrained_delaunay_triangles(q).geoms:
            c=list(t.exterior.coords)[:3]; 
            if Polygon(c).exterior.is_ccw is False: c=c[::-1]
            b=len(vs); vs+=[(p[0],p[1],z) for p in c]; fs.append((b,b+1,b+2))
    if not fs: return None
    me=bpy.data.meshes.new(m); me.from_pydata(vs,[],fs); me.update(); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.001); bm.to_mesh(me); bm.free(); boxuv(me); o=link(me,m,m); o['plan']=1; return o
def edge(g,z0,z1,m,flip=False):
    vs=[];fs=[];uv=[]
    for q in polys(g):
        for r in [q.exterior,*q.interiors]:
            c=list(r.coords); c=c if (r.is_ccw)==(r is q.exterior) else c[::-1]; s=0
            for a,b in zip(c,c[1:]):
                l=math.dist(a,b); n=max(1,int(l/3)); 
                for i in range(n):
                    p=[a[k]+(b[k]-a[k])*i/n for k in(0,1)]; q2=[a[k]+(b[k]-a[k])*(i+1)/n for k in(0,1)]; k=len(vs); vs+=[(*p,z0),(*q2,z0),(*q2,z1),(*p,z1)]; fs.append((k,k+1,k+2,k+3) if not flip else (k+3,k+2,k+1,k)); uv+=[(s+l*i/n,z0),(s+l*(i+1)/n,z0),(s+l*(i+1)/n,z1),(s+l*i/n,z1)]
                s+=l
    if not fs: return
    me=bpy.data.meshes.new('e'); me.from_pydata(vs,[],fs); me.update(); u=me.uv_layers.new(name='uv0'); 
    for p in me.polygons:
        for l in p.loop_indices: u.data[l].uv=uv[me.loops[l].vertex_index]
    o=link(me,'g',m,'P'); return o
def putw(g,X,Y,z=0,rz=0): p=LW(X,Y); return g.put(x=p[0],y=p[1],z=z,rz=FA+rz)
def bench():
    with grp() as g:
        for i in range(4): box(-.8,-.22+i*.115,.42,.8,-.12+i*.115,.455,'wood_ext',.004,lm='P')
        for i in range(3): box(-.8,.25+i*.035,.55+i*.125,.8,.275+i*.035,.65+i*.125,'wood_ext',.004,lm='P')
        for s in(-.62,.62): tube([(s,-.2,0),(s,-.2,.41),(s,.22,.41),(s,.34,.92)],.018,'black_metal',6); tube([(s,.2,.41),(s,.26,0)],.018,'black_metal',6)
    return g
GL=[]
def lampost(h=4.6,two=True):
    with grp() as g:
        lathe([(.13,0),(.13,.1),(.07,.2),(.05,.9),(.042,h),(0,h)],0,0,0,'black_metal',10)
        for s in((-1,1) if two else (0,)):
            if two: tube([(0,0,h-.35),(s*.3,0,h-.12),(s*.42,0,h-.02)],.02,'black_metal',6)
            q=grid(12,7,lambda u,v,s=s:(s*.42+.17*math.sin(pi*v)*math.cos(-2*pi*u),.17*math.sin(pi*v)*math.sin(-2*pi*u),h+.15-.17*math.cos(pi*v)),'lamp_globe',closed=True,sm=80)
    return g
def roadlamp(h=8.5):
    with grp() as g: lathe([(.11,0),(.10,1),(.06,h),(0,h)],0,0,0,'black_metal',8); tube([(0,0,h-.2),(0,.5,h+.15),(0,1.9,h+.25)],.035,'black_metal',6); box(-.13,1.5,h+.2,.13,2.2,h+.28,'black_metal',.01); box(-.11,1.55,h+.185,.11,2.15,h+.199,'lamp_globe',lm='P')
    return g
def SITE():
    random.seed(5); blocks=[Polygon(b['pts']) for b in BL]; BU=unary_union(blocks)
    R=Polygon([(-62,-8),(-52,-52),(-60,-120),(-52,-140),(-24,-205),(-8,-285),(22,-290),(58,-250),(98,-262),(118,-212),(135,-150),(134,-62),(118,-54),(62,-44),(40,40),(-20,46),(-52,40)]).buffer(6)
    st=[]
    for q in CTX['S']:
        if q['s']=='road' and q['c'] in('service','living_street','residential','tertiary','secondary') and len(q['p'])>1:
            l=LineString(q['p']); 
            if l.intersects(R): st.append(l.buffer(3.1,cap_style='flat',join_style='round'))
    # daxili küçələr
    r1=LineString([LW(-9,28.3),LW(92,28.3),LW(104,27),LW(118,20),LW(138,14)]).buffer(3.4,cap_style='flat'); north=LineString([(-44,-51.5),(-20,-55),(27,-57.5),(60,-62),(113,-69.5),(126,-70)]).buffer(3.4,cap_style='round')
    west=LineString([(-8,-57),(-12,-130),(-16,-188),(-10,-240),(4,-285)]).buffer(3.0)
    south=LineString([LW(118,20),LW(140,13.5),LW(150,-14),LW(152,-33)]).buffer(3.2); sw=LineString([LW(152,-33),(-12,-215)]).buffer(3.0) 
    roads=unary_union(st+[r1,north,west,south]).buffer(2).buffer(-2).intersection(R)-BU.buffer(2.6)
    park_=unary_union([LB(4+i*24,20.4,24+i*24,24.9) for i in range(4)]+[LB(2+i*26,31.7,24+i*26,36.4) for i in range(4)]+[LB(-17.0,-26,-14.7,22)])   # qərb küçəsində uzununa dayanacaq cibi
    roads=roads-park_; bike=LB(-6,37.0,96,39.0)-roads
    plaza=unary_union([LB(-3,-17.8,90,-13.2)]+[LB(6+i*28.87,-14,17+i*28.87-.0,-3) for i in range(3)]+[LB(28.87*i+9.5,-31,28.87*i+13.5,-14) for i in range(3)]+[Point(LW(43.3,-15.5)).buffer(8.5,64)])
    walk=(BU.buffer(3.4,join_style='mitre')|plaza|LB(-8,39.6,100,45)|roads.buffer(1.9)|LB(92.5,-18,137.5,17.2)).intersection(R)-roads-park_-bike-BU
    pitch=LB(95,-10,135,10); PR=LB(98,-7.6,132,7.6); play=unary_union([Point(LW(20+4*math.cos(a),-23.8+2.2*math.sin(a))).buffer(4.2) for a in(0,2.1,4.2)]); play2=Point(LW(67,-23.6)).buffer(5.6,48)
    walk=walk-pitch-play-play2; lawn=R-roads-park_-bike-walk-pitch-play-play2-BU
    ZC=[(.1,2.0),(24.7,2.8),(50.95,2.1)]   # piyada keçidləri (X mərkəz, en)
    path=unary_union([LB(c-w/2,18.6,c+w/2,25.0) for c,w in ZC]+[LB(c-w/2,31.6,c+w/2,37.1) for c,w in ZC])-roads-park_-BU
    pad=LB(-8.6,33.4,-3.0,36.0)-roads-park_-bike; walk=(walk|path|pad)-park_-roads; lawn=lawn-path-pad
    ZW,ZL=.12,.15
    poly(roads,0,'asphalt'); poly(park_,.02,'pavers'); poly(bike,.06,'bike'); poly(plaza.intersection(walk),ZW,'paving'); poly(walk-plaza,ZW,'pavers'); poly(lawn,ZL,'grass'); edge(lawn,ZW-.02,ZL,'curb'); poly(((lawn.buffer(.09)-lawn)&walk)-play-play2,ZW+.022,'curb'); poly(pitch-PR,ZW,'pitch_g'); poly(PR,ZW,'pitch_r'); poly(play,ZW,'rub_t'); poly(play2,ZW,'rub_b'); 
    low=roads|park_; bs=poly(R-low,ZW-.015,'curb'); bs['base']=1; bs=poly(low&R,-.012,'curb'); bs['base']=1; rb=edge(low.buffer(.0),0,ZW+.02,'curb'); rb['base']=1
    # döşəmə ətrafı bordür (yol kənarı)
    ramp=unary_union([LB(c-w/2-.1,24.4,c+w/2+.1,32.2) for c,w in ZC]); cb=(roads.buffer(.16)-roads-park_).intersection(R); poly(cb-ramp,ZW+.025,'curb'); poly(cb&ramp,ZW-.02,'curb')
    tact=unary_union([LB(c-w/2,24.05,c+w/2,24.65)|LB(c-w/2,31.95,c+w/2,32.55) for c,w in ZC])&walk; poly(tact,ZW+.012,'tactile')
    # yol nişanları
    M=[]; 
    zz=unary_union([LB(c-w/2-.5,24.5,c+w/2+.5,32) for c,w in ZC])
    for i in range(0,24): M.append(LB(-6+i*4.2,28.24,-6+i*4.2+2,28.36))
    for y in(25.2,31.45): M.append(LB(-6,y-.05,97,y+.05))
    M=[unary_union(M)-zz]
    for c,w in ZC:   # zebra: zolaqlar hərəkət istiqamətinə paralel
        for k in range(7): M.append(LB(c-w/2,25.02+k*.95,c+w/2,25.02+k*.95+.48))
        M+=[LB(c-w/2-1.35,25.25,c-w/2-1.0,28.2),LB(c+w/2+1.0,28.4,c+w/2+1.35,31.4)]
    def arrow(x,y,d): M.append(LP([(x,y-.07),(x+d*1.5,y-.07),(x+d*1.5,y-.26),(x+d*2.5,y),(x+d*1.5,y+.26),(x+d*1.5,y+.07),(x,y+.07)][::d]))
    for x in(9,38,66,88): arrow(x,26.75,1); arrow(x+3,29.9,-1)
    for l in(north,west):   # digər küçələrin ox xətti
        c=l.centroid; 
    for q in([(-44,-51.5),(-20,-55),(27,-57.5),(60,-62),(113,-69.5),(126,-70)],[(-8,-57),(-12,-130),(-16,-188),(-10,-240),(4,-285)]):
        l=LineString(q)
        for i in range(int(l.length/5)): a=l.interpolate(i*5+3.5); b=l.interpolate(i*5+5.5); M.append(LineString([a,b]).buffer(.06,cap_style='flat'))
    poly(unary_union(M).intersection(roads),.012,'mark_w')
    pk=[LB(4+i*24+j*2.5-.05,20.4,4+i*24+j*2.5+.05,24.9) for i in range(4) for j in range(9)]+[LB(2+i*26+j*2.45-.05,31.7,2+i*26+j*2.45+.05,36.4) for i in range(4) for j in range(10)]; poly(unary_union(pk).intersection(park_),.032,'mark_w')
    poly(LB(-6,37.95,96,38.05).intersection(bike),.07,'mark_w')
    # futbol xətləri
    ln=[]; f=lambda a,b,c,d:ln.append(LB(a,b,c,d)); f(98,-7.6,132,-7.52); f(98,7.52,132,7.6); f(98,-7.6,98.08,7.6); f(131.92,-7.6,132,7.6); f(114.96,-7.6,115.04,7.6); ln.append(Point(LW(115,0)).buffer(2.5,48)-Point(LW(115,0)).buffer(2.42,48))
    for x,s in((98,1),(132,-1)): h=Point(LW(x,0)).buffer(5,48).intersection(PR); ln.append(h-Point(LW(x,0)).buffer(4.92,48))
    poly(unary_union(ln),ZW+.012,'mark_w',.01)
    # qapılar, hasar, tribunalar
    for x,s in((98,-1),(132,1)):
        for q in([(x,-1.5,ZW),(x,-1.5,2.1),(x,1.5,2.1),(x,1.5,ZW)],[(x,-1.5,2.1),(x+s*.8,-1.5,ZW)],[(x,1.5,2.1),(x+s*.8,1.5,ZW)]): tube([(*LW(a,b),c) for a,b,c in q],.04,'ext_white',6)
    for y,s in((11.3,1),(-11.3,-1)):
        for r in range(4):
            c=LW(115,y+s*r*.85); 
            with grp() as g: box(-15,-.42,0 if r==0 else ZW,15,.42,.25+r*.38,'curb',lm='L')
            g.put(x=c[0],y=c[1],rz=FA)
            with grp() as g:
                for i in range(52): x=-14.7+i*.57; box(x,-.2,.0,x+.46,.2,.05,'seat_blue',lm='P'); box(x,s*.14 if s>0 else -.2,.04,x+.46,.2 if s>0 else -.14,.34,'seat_blue',lm='P')
            g.put(x=c[0],y=c[1],z=.27+r*.38,rz=FA)
    for i in range(17):
        x=93.8+i*2.65
        for y in(-15.6,15.6): p=LW(x,y); cyl(p[0],p[1],ZW,3.4,.03,'black_metal',6)
    for y in(-15.6,15.6):
        for z in(.5,1.4,2.4,3.35): a,b=LW(93.8,y),LW(136.2,y); tube([(*a,z),(*b,z)],.014,'black_metal',4)
    LMP=[]
    def lp(X,Y,kind=0,rz=0,z=ZW,wd=None):
        p=wd or LW(X,Y); 
        if BU.buffer(1).contains(Point(p)): return
        g=(lampost() if kind==0 else roadlamp()); g.put(x=p[0],y=p[1],z=z,rz=FA+rz); 
        if kind==0: lamp('POINT',p[0],p[1],z+4.75,150,(1,.80,.55),.25); LMP.append([p[0],p[1],z+4.75,1])
        else: q=Vector((0,1.85)); q.rotate(Matrix.Rotation(FA+rz,2)); lamp('SPOT',p[0]+q.x,p[1]+q.y,z+8.6,620,(1,.78,.50),.2,spread=2.5); LMP.append([p[0]+q.x,p[1]+q.y,z+8.65,2])
    for x in(.2,15.4,30.6,48.6,61,76.2,90.5): lp(x,-12.6,0)
    for x in(4.8,20,35.5,51,65.6,80.8): lp(x,-18.4,0)
    for i in range(6): lp(2+i*17.5,19.4,1); lp(10+i*17.5,36.7,1,pi)
    for x in(94,115,136): lp(x,17.2,1,pi); lp(x,-17.2,1,0)
    for q in blocks:
        r=q.buffer(5.5); L=r.exterior.length; n=int(L/24)
        for i in range(n):
            p=r.exterior.interpolate((i+.3)/n,True)
            if roads.buffer(.5).contains(p) or park_.contains(p) or bike.contains(p) or not R.contains(p) or any(math.dist((p.x,p.y),l[:2])<11 for l in LMP): continue
            lp(0,0,0,wd=(p.x,p.y))
    for l in [north,west]:
        c=l.exterior
        for i in range(int(c.length/30)):
            p=c.interpolate(i*30); 
            if any(math.dist((p.x,p.y),q[:2])<14 for q in LMP) or roads.contains(p.buffer(.3)) and False or BU.buffer(2).contains(p) : continue
            lp(0,0,0,wd=(p.x,p.y))
    # yol avadanlığı
    for X,Y in((7.2,27.1),(21.3,29.6),(35.5,27.4),(47.0,29.9),(63.1,26.9),(80.2,29.4)): putw(manhole(),X,Y,.004,random.uniform(0,3))
    for q in((-36,-52.6),(3,-56.4),(44,-59.6),(92,-66.8),(-9.7,-84),(-13.6,-150),(-14.4,-205)): manhole().put(x=q[0],y=q[1],z=.004,rz=random.uniform(0,3))
    for i in range(5): putw(drain(),4+i*21.3,25.10,.004); putw(drain(),14+i*21.3,31.52,.004)
    for X in(43.5,71.5): putw(bump(6.7),X,28.3,.004)
    for X,Y,L,a in((23.0,24.35,(0,),-pi/2),(26.6,32.25,(0,),pi/2),(49.4,24.35,(0,),-pi/2),(52.6,32.25,(0,),pi/2),(-1.6,24.35,(1,5),-pi/2),(42.6,24.3,(5,),-pi/2) if 0 else (-1.3,32.25,(0,),pi/2),(74.0,24.3,(2,),0),(25.6,37.05,(2,),0),(91.5,32.2,(1,),pi/2),(95.5,39.35,(6,),pi/2),(-6.4,39.35,(6,),-pi/2)): putw(sign(L),X,Y,ZW,a)
    for i,m in enumerate(('bin_g','bin_b','bin_y')): putw(container(m),-7.75+i*1.75,34.9,ZW,pi+random.uniform(-.04,.04))
    with grp() as g:
        box(-2.85,.72,0,2.85,.80,1.55,'stone_wall',.004); box(-2.85,-.7,0,-2.77,.72,1.55,'stone_wall',.004); box(2.77,-.7,0,2.85,.72,1.55,'stone_wall',.004); [box(-2.9+q[0],q[1],1.55,-2.9+q[2],q[3],1.60,'curb',.004) for q in((0,.68,5.8,.84),(0,-.74,.17,.68),(5.63,-.74,5.8,.68))]
    putw(g,-6.0,34.75,ZW,pi) if 0 else putw(g,-6.0,35.05,ZW,0)
    for c,w in ZC:
        for X in(c-w/2-.35,c+w/2+.35): [putw(bollard(),X,Y,ZW) for Y in(24.45,32.15)]
    for i in range(12):
        X=1+i*7.6
        if abs(X-43.3)<9: continue
        putw(litter(),X+1.35,-18.15,ZW); 
        if i%2: putw(litter(),X+4.3,-12.85,ZW)
    FLW=[]   # gül kolları: [x,y,z,növ] -> brauzerdə kart kimi çəkilir
    for i,(X,Y) in enumerate(((13.6,-13.5),(9.4,-13.5),(42.4,-5.0),(38.2,-5.0),(71.3,-5.0),(67.0,-5.0),(31.5,-13.9),(55.2,-13.9),(31.5,-17.2),(55.2,-17.2))):
        putw(planter(seed=i),X,Y,ZW)
        for q in range(9): FLW.append([*LW(X-.52+q*.13+random.uniform(-.03,.03),Y+random.uniform(-.13,.13)),ZW+.41,0 if q%3 else 1])
    c=LW(43.3,-15.5)
    for r,n,k in((2.15,46,0),(1.86,38,0),(1.58,28,1),(1.34,24,1),(.82,18,0),(.52,12,1),(.2,5,1)):
        for j in range(n): a=j/n*2*pi+r+random.uniform(-.05,.05); q=r+random.uniform(-.06,.06); FLW.append([c[0]+q*math.cos(a),c[1]+q*math.sin(a),ZW+(.38 if r>1.2 else .73),k])
    for X,Y,a in((91.5,-3.6,0),(-3.4,16.5,pi/2),(60.5,16.8,0)): p=LW(X,Y); ph('utility_box_01',p[0],p[1],ZL-.02,FA+a,tris=1400)
    for X,Y in((-3.2,24.0),(76.0,37.0) if 0 else (72.3,24.0)): p=LW(X,Y); ph('fire_hydrant',p[0],p[1],ZW,FA,tris=2600,pick=[0,2,4,6,8])
    # skamyalar
    for i in range(12):
        X=1+i*7.6
        if abs(X-43.3)<9: continue
        putw(bench(),X,-18.1,ZW,pi); putw(bench(),X+3,-12.9,ZW,0)
    # dairəvi meydanın mərkəzi: su/çiçək halqası
    c=LW(43.3,-15.5)
    for r,h0,m in((2.6,.5,'stone_wall'),(1.2,.85,'stone_wall')):
        o=lathe([(r,0),(r,h0-.02),(r-.02,h0),(r-.23,h0),(r-.25,h0-.02),(r-.25,h0-.12)],c[0],c[1],ZW,m,72,'P')
        for d in o.data.uv_layers['uv0'].data: d.uv=(d.uv[0]*2*pi*r,d.uv[1]*(h0+.4))
        lathe([(r-.24,h0-.1),(0,h0-.1)],c[0],c[1],ZW,'mulch',36,'P')
    # qazebo
    for X,Y in((56,-24.5),(33.6,-7.2)):
        with grp() as g:
            for a in(-1.7,1.7):
                for b in(-1.7,1.7): box(a-.08,b-.08,0,a+.08,b+.08,2.5,'wood_dark',.01)
            for a in(-1.7,1.7): box(-2.1,a-.06,2.5,2.1,a+.06,2.68,'wood_dark'); box(a-.06,-2.1,2.68,a+.06,2.1,2.82,'wood_dark')
            for k in range(9):
                t=k/9; r=2.5*(1-t); z=2.8+t*1.15; 
                for q in((-r,-r,r,-r+.1),(-r,r-.1,r,r),(-r,-r+.1,-r+.1,r-.1),(r-.1,-r+.1,r,r-.1)): box(q[0],q[1],z,q[2],q[3],z+.09,'wood_dark',lm='P')
            box(-1.5,1.2,.4,1.5,1.6,.45,'wood_ext'); box(-1.5,-1.2,.4,-1.1,1.2,.45,'wood_ext'); box(1.1,-1.2,.4,1.5,1.2,.45,'wood_ext'); floor(-2,-2,2,2,'wood_ext',.03)
        putw(g,X,Y,ZL); lamp('POINT',*LW(X,Y),2.6,60,(1,.8,.55),.1)
    # oyun meydançası: qüllə, sürüşkən, yelləncək
    with grp() as g:
        for sx in(-1,1):
            for sy in(-1,1): box(sx*.75-.06,sy*.75-.06,0,sx*.75+.06,sy*.75+.06,2.9,'wood_ext',.01)
        box(-.8,-.8,1.35,.8,.8,1.43,'wood_ext'); 
        for s in(-1,1): 
            for i in range(6): box(-.7+i*.26,s*.75-.02,1.45,-.58+i*.26,s*.75+.02,2.15,('play_red','play_yel')[i%2],.005)
            quad([(-1,s*1.0,2.75),(1,s*1.0,2.75),(1,0,3.6),(-1,0,3.6)][::s],'play_red'); quad([(-1,s*1.0,2.74),(1,s*1.0,2.74),(1,0,3.59),(-1,0,3.59)][::-s],'play_red')
        grid(9,24,lambda u,v:(.8+3.0*v+.0,-.36+.72*u,1.45*(1-v)**1.25*(1)+.18+.22*abs(2*u-1)**3),'play_grey',thick=.03,lm='P'); 
        for i in range(6): box(-.8-.28*(6-i),-.4,.0,-.8-.28*(5-i),.4,.22*(i+1),'wood_ext')
        for y in(-2.6,-5.0): tube([(-1.2,y,0),(0,y,2.4),(1.2,y,0)],.05,'play_red',8)
        tube([(0,-2.6,2.4),(0,-5.0,2.4)],.05,'play_red',8)
        for y in(-3.3,-4.3): 
            for x in(-.0,): tube([(x,y-.2,2.4),(x,y-.2,.5)],.01,'black_metal',4); tube([(x,y+.2,2.4),(x,y+.2,.5)],.01,'black_metal',4); box(x-.12,y-.25,.47,x+.12,y+.25,.51,'play_yel',.01)
    putw(g,18,-23.2,ZW,.3)
    with grp() as g:   # ağac qüllə (render)
        for i,(x,y) in enumerate(((0,0),(2.6,.4))):
            for sx in(-.6,.6):
                for sy in(-.6,.6): box(x+sx-.06,y+sy-.06,0,x+sx+.06,y+sy+.06,3.4-i*.7,'wood_ext',.01)
            for z in(1.2,1.6,2.0,2.4): box(x-.66,y-.68,z,x+.66,y-.62,z+.14,'wood_ext'); box(x-.66,y+.62,z,x+.66,y+.68,z+.14,'wood_ext')
            box(x-.66,y-.66,1.1,x+.66,y+.66,1.18,'wood_ext'); box(x-.8,y-.8,3.4-i*.7,x+.8,y+.8,3.5-i*.7,'wood_ext')
        box(.6,.0,1.12,2.0,.6,1.18,'wood_ext')
        grid(9,30,lambda u,v:(-1.0-1.25*math.sin(v*4.4)-.36*(2*u-1)*math.sin(v*4.4),-1.4+1.25*(1-math.cos(v*4.4))*.0-1.6*math.cos(v*4.4)*1-.36*(2*u-1)*math.cos(v*4.4)+1.6,1.3*(1-v)+.15+.2*abs(2*u-1)**3),'play_grey',thick=.03,lm='P')
    putw(g,67,-23.6,ZW,-.4)
    # yaşıl hasarlar (kəsilmiş kol)
    HG=[]
    def hedge(X0,Y0,X1,Y1,h=.75,w=.6):
        n=int(math.dist((X0,Y0),(X1,Y1))/.35)+2; a=Vector(LW(X0,Y0)); b=Vector(LW(X1,Y1)); d=(b-a).normalized(); s=Vector((-d.y,d.x)); pr=[(-1,0),(-1.05,.5),(-.9,.94),(-.4,1.02),(.4,1.02),(.9,.94),(1.05,.5),(1,0)]
        def f(u,v): p=pr[round(u*7)]; c=a+(b-a)*v; q=Vector((c.x+s.x*p[0]*w/2,c.y+s.y*p[0]*w/2,ZL+p[1]*h)); return q+Vector(noise.noise_vector(q*3.1))*.07+Vector(noise.noise_vector(q*9))*.035
        grid(8,n,f,'hedge',lm='P',sm=60); HG.append([round(q,2) for q in(a.x,a.y,b.x,b.y,h,w)])
        for v,k in((0,1),(1,-1)): P=[f(i/7,v) for i in range(8)]; me=bpy.data.meshes.new('g'); me.from_pydata(P,[],[tuple(range(8))[::k]]); me.update(); boxuv(me); link(me,'g','hedge','P')
    for i in range(3):
        X=i*28.87
        for a,b in((-.5,5.3),(17.8,25.5)): hedge(X+a,-4.6,X+b,-4.6)
    hedge(0,40.0-.6,96,39.4,.8,.5)
    for i in range(3): hedge(28.87*i+15,-19.6,28.87*i+27,-19.6,.55,.5) if i!=1 else None
    # terras: alçaq daş divar + şüşə məhəccər
    for X0,X1 in((47.5,63.5),(-2,8.5),(75,90)):
        n=8
        with grp() as g: box(0,-.15,0,X1-X0,.15,.5,'stone_wall',lm='L')
        putw(g,X0,-30.2,ZL-.1)
        with grp() as g:
            m=max(1,round((X1-X0)/1.5)); k=(X1-X0)/m
            for i in range(m): q=quad([(i*k+.03,0,0),((i+1)*k-.03,0,0),((i+1)*k-.03,0,.95),(i*k+.03,0,.95)],'glass_bal',lm='N')
            for i in range(m+1): box(i*k-.02,-.02,-.05,i*k+.02,.02,.98,'steel',lm='P')
            box(0,-.025,.97,X1-X0,.025,1.01,'steel',lm='P')
        putw(g,X0,-30.2,ZL+.4)
    # ağaclar (yerləşmə): növ 0 enliyarpaq,1 küknar/sərv,2 çəhrayı,3 kol
    T=[]; ok=lambda p,r=1.2:lawn.contains(Point(p).buffer(r)) and BU.distance(Point(p))>3.0 and all(math.dist(p,t[:2])>2.6 for t in T) and min(math.dist(p,LW(*q)) for q in((56,-24.5),(33.6,-7.2)))>4.2 and all(math.dist(p,q[:2])>1.7 for q in LMP)
    def tr(p,k,s): 
        if ok(p): T.append([round(p[0],2),round(p[1],2),k,round(s*random.uniform(.85,1.15),2),round(random.uniform(0,6.28),2)])
    for i in range(18):
        tr(LW(-1+i*5.4,-11.4),0 if i%3 else 2,.75); tr(LW(1+i*5.4,-20.6),1 if i%2 else 0,.8)
    for i in range(15): tr(LW(2+i*6.2,-8),(1,3,3,0)[i%4],.6)
    for i in range(13): tr(LW(2+i*7.4,-28),(0,1,2,1)[i%4],.85)
    for i in range(16): tr(LW(-2+i*6.3,18.3),(2,0)[i%2],.62)
    bx=lawn.bounds; k=0
    while k<900:
        k+=1; p=(random.uniform(bx[0],bx[2]),random.uniform(bx[1],bx[3])); lx,ly=(Vector(p)-O).dot(EX),(Vector(p)-O).dot(EY)
        if -4<lx<92 and -31<ly<0 and random.random()<.8: continue
        if random.random()<.72: tr(p,random.choice((0,0,1,1,2,3,3)),random.uniform(.65,1.05))
    MU=[]
    for x,y,kd,sc_,r in T: R0=(.62 if kd!=3 else .5)*(.8+.35*sc_); MU.append(Polygon([(x+R0*(1+.13*math.sin(3*a+r)+.08*math.sin(7*a+r*2))*math.cos(a),y+R0*(1+.13*math.sin(3*a+r)+.08*math.sin(7*a+r*2))*math.sin(a)) for a in [k/20*2*pi for k in range(20)]]))
    poly(unary_union(MU)&lawn,ZL+.012,'mulch',.004)
    # qazon maskası (brauzerdəki 3D ot üçün): 1 piksel = 0.125 m
    from PIL import Image as IM_,ImageDraw as ID_
    b=R.bounds; k_=8; im=IM_.new('L',(int((b[2]-b[0])*k_)+1,int((b[3]-b[1])*k_)+1)); d_=ID_.Draw(im)
    DK=unary_union([Polygon([tuple(LW(x+a,y+b))[:2] for a,b in((-2.12,-2.12),(2.12,-2.12),(2.12,2.12),(-2.12,2.12))]) for x,y in((56,-24.5),(33.6,-7.2))])   # altan döşəmələri: ot çıxmasın
    for q in polys(lawn.buffer(-.10)-unary_union(MU)-DK):
        d_.polygon([((x-b[0])*k_,(b[3]-y)*k_) for x,y in q.exterior.coords],fill=255); [d_.polygon([((x-b[0])*k_,(b[3]-y)*k_) for x,y in r_.coords],fill=0) for r_ in q.interiors]
    im.save(ROOT+'/web/public/tex/lawn_mask.png',optimize=True)
    for x,y,kd,s,r in T:
        if kd==3: continue
        h=6.5*s; o=grid(8,6,lambda u,v:(x+(1.9*s if kd!=1 else 1.2*s*(1-v*.8)+.1)*math.sin(pi*max(.02,min(.98,v)))*math.cos(-2*pi*u),y+(1.9*s if kd!=1 else 1.2*s*(1-v*.8)+.1)*math.sin(pi*max(.02,min(.98,v)))*math.sin(-2*pi*u),(1.9*s if kd!=1 else .3)+v*(3.6*s if kd!=1 else h)),'treectx',closed=True,lm='P'); ctxo([o])
    # maşınlar
    CR=[]
    for i in range(4):
        for j in range(8):
            if random.random()<.72: p=LW(4+i*24+j*2.5+1.25,22.7+random.uniform(-.25,.25)); CR.append([round(p[0],2),round(p[1],2),.02,round(FA+pi/2*(1 if random.random()<.6 else -1)+random.uniform(-.04,.04),3),random.randrange(8)])
        for j in range(8):
            if random.random()<.66: p=LW(2+i*26+j*2.45+1.22,34.1+random.uniform(-.25,.25)); CR.append([round(p[0],2),round(p[1],2),.02,round(FA+pi/2*(1 if random.random()<.5 else -1)+random.uniform(-.04,.04),3),random.randrange(8)])
    for i in range(8):   # hərəkət zolağında dayanan maşın yoxdur: oradan canlı trafik keçir
        if i not in(2,5): p=LW(-15.8+random.uniform(-.08,.08),-23+i*6+random.uniform(-.2,.2)); CR.append([round(p[0],2),round(p[1],2),.02,round(FA+pi/2*(1 if i%4 else -1)+random.uniform(-.02,.02),3),random.randrange(8)])
    for l in(north,):
        c=l.buffer(-1.42).exterior
        for i in range(int(c.length/9)):
            a,b=c.interpolate(i*9),c.interpolate(i*9+.5); rz=math.atan2(b.y-a.y,b.x-a.x); u=Vector((math.cos(rz),math.sin(rz))); v=Vector((-u.y,u.x)); fp=Polygon([(a.x+u.x*q+v.x*w,a.y+u.y*q+v.y*w) for q,w in((-2.45,-.95),(2.45,-.95),(2.45,.95),(-2.45,.95))])
            if random.random()<.55 and BU.distance(fp)>1.6 and fp.intersection(roads).area>.93*fp.area and not any(math.dist((a.x,a.y),q[:2])<6.2 for q in CR): CR.append([round(a.x,2),round(a.y,2),0,round(rz,3),random.randrange(8)])
    for x,y,z,a,_ in CR:
        with grp() as g: box(-2.1,-.85,.22,2.1,.85,.9,'black_glass'); box(-1.6,-.7,.9,1.1,.7,1.4,'black_glass')
        g.put(x=x,y=y,z=z,rz=a); ctxo(g.objs)
    # bloklar (kölgə və əks üçün)
    for b,q in zip(BL,blocks):
        h=4.2+3*(b['floors']-1); q=q.simplify(.5); vs=[(*p,z) for z in(0,h) for p in list(q.exterior.coords)[:-1]]; n=len(vs)//2; me=bpy.data.meshes.new('blk'); me.from_pydata(vs,[],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]); me.update(); me.uv_layers.new(name='uv0'); ctxo([link(me,'blk','ext_light')])
        # mağaza vitrinlərinin işığı
        c=q.exterior
        for i in range(int(c.length/11)): p=c.interpolate(i*11+5); d=Vector((p.x-q.centroid.x,p.y-q.centroid.y)); e=c.interpolate(i*11+5.2); t=Vector((e.x-p.x,e.y-p.y)).normalized(); nn=Vector((t.y,-t.x)); nn=nn if nn.dot(d)>0 else -nn; l=lamp('AREA',p.x+nn.x*.8,p.y+nn.y*.8,2.6,120,(1,.86,.68),5,1.6,rot=(0,0,0)); l.rotation_euler=Vector((nn.x,nn.y,-.55)).to_track_quat('-Z','Y').to_euler()
    b=R.bounds; json.dump(dict(trees=T,cars=CR,hedges=HG,flw=[[round(q,2) for q in f] for f in FLW],lamps=LMP,region=[[round(a,2) for a in p] for p in R.exterior.coords],O=[*O],FA=FA,pitch=LW(115,0),bounds=[round(q,3) for q in R.bounds],view=dict(plaza=LW(43.3,-15.5))),open(ROOT+'/data/site.json','w'))
    import bmesh
    for o in OBJ:
        mn=o.data.materials[0].name.split('.')[0] if o.data.materials else ''
        if mn in('hedge','stone_wall','black_metal','lamp_globe','curb') and not o.get('plan') and not o.get('base') and not o.get('ctx'):
            bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
            ce=sum((v.co for v in bm.verts),Vector((0,0,0)))/max(1,len(bm.verts)); u=sum(f.normal.z*f.calc_area() for f in bm.faces)
            if abs(u)<.03*sum(f.calc_area() for f in bm.faces): u=sum((f.calc_center_median()-ce).dot(f.normal)*f.calc_area() for f in bm.faces)
            if u<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
            bm.to_mesh(o.data); bm.free()
    return dict(cams=[((*LW(-10,-15.5),7),(*LW(50,-15.5),3),20),((*LW(150,-60),60),(*LW(60,0),5),24)],rooms=[],H=6,planar=[b[0],b[1],b[2],b[3]])
SC.update({'SEC':SEC,'END':END,'GND':GND,'GEND':GEND,'ROOF':ROOF,'SITE':SITE}) if 'SC' in globals() else None
