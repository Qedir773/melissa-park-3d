# Bloklar (seksiya yerləşməsi), şəhər binaları və yollar -> world.json, city.bin
import json,math,random,numpy as np,shapely,os
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
RT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BL=json.load(open(RT+'/data/blocks.json')); CTX=json.load(open(RT+'/data/ctx.json')); SJ=json.load(open(RT+'/data/site.json')); random.seed(3)
SL=28.87; OUT=[]
for b in BL:
    P=Polygon(b['pts'])
    if b['name'][0]=='F': d=dict(o=SJ['O'],a=SJ['FA'],sx=1,sy=1,n=3,yo=0)
    else:
        r=P.minimum_rotated_rectangle; c=list(r.exterior.coords)[:4]; e=[(c[i],c[(i+1)%4]) for i in range(4)]; e.sort(key=lambda q:-math.dist(*q)); (p,q)=e[0]; L=math.dist(p,q); W=r.area/L
        # -Y (ön) tərəf solda: X istiqaməti cənuba
        if q[1]>p[1]+.01: p,q=q,p
        ex=((q[0]-p[0])/L,(q[1]-p[1])/L); ey=(-ex[1],ex[0]); cx,cy=r.centroid.x,r.centroid.y; n=max(1,math.ceil(L/SL-.36)); sx=L/(n*SL); sy=W*1.0/18.58; o=(cx-ex[0]*L/2-ey[0]*7.44*sy,cy-ex[1]*L/2-ey[1]*7.44*sy); d=dict(o=[round(v,3) for v in o],a=math.atan2(ex[1],ex[0]),sx=round(sx,4),sy=round(sy,4),n=n)
    c=P.centroid; OUT.append(dict(k=b['name'][0],fl=b['floors'],c=[round(c.x,1),round(c.y,1)],pts=b['pts'],**d)); print(b['name'],{k:v for k,v in d.items()})
R=Polygon(SJ['region']); BU=unary_union([Polygon(b['pts']).buffer(4) for b in BL]); from shapely.prepared import prep; bu=prep(BU); rg=prep(R)
A=[]; nb=0; big=0
for q in CTX['B']:
    p=Polygon(q['p'])
    if not p.is_valid: p=p.buffer(0)
    if p.is_empty or p.geom_type!='Polygon' or bu.intersects(p): continue
    p=p.simplify(.6); a=p.area; c=p.centroid
    if a<14 or math.hypot(c.x,c.y+110)>1500: continue
    if rg.contains(c): continue
    h=q['h'] or (q['n']*3.1+1 if q['n'] else None)
    if not h: mr=p.minimum_rotated_rectangle; cc=list(mr.exterior.coords); l=max(math.dist(cc[0],cc[1]),math.dist(cc[1],cc[2])); r=random.random(); h=3.6+r*3.2 if a<170 else (6+r*7 if a<420 else (14+r*3 if a<900 else (15.5+(r>.45)*12.4+r*2 if l>38 else 9+r*10)))
    co=list(p.exterior.coords)[:-1]
    if not p.exterior.is_ccw: co=co[::-1]
    if len(co)>24: co=list(p.simplify(2).exterior.coords)[:-1]; co=co if p.exterior.is_ccw else co[::-1]
    if len(co)<3: continue
    A+=[len(co),int(h*10)]; [A.extend((int(round(x*10)),int(round(y*10)))) for x,y in co]; nb+=1
W={'motorway':16,'trunk':16,'primary':14,'secondary':11,'tertiary':9,'residential':6.5,'living_street':5.5,'service':4.6,'unclassified':6.5}; RD=[]; nr=0; disc=Point(0,-110).buffer(2900)
holes=R
for q in CTX['S']:
    if q['c'] not in W or len(q['p'])<2: continue
    l=LineString(q['p']).intersection(disc).difference(R)
    for g in (l.geoms if hasattr(l,'geoms') else [l]):
        if g.geom_type!='LineString' or g.length<4: continue
        c=list(g.simplify(.5).coords); RD+=[len(c),int(W[q['c']]*10)]; [RD.extend((int(round(x*10)),int(round(y*10)))) for x,y in c]; nr+=1
# park/çəmən ağacları (uzaq)
T=[]; LP=[]
for q in CTX['L']:
    p=Polygon(q['p']) if len(q['p'])>3 else None
    if p is None or not p.is_valid or q['c'] not in('park','grass','recreation_ground','meadow','greenfield','school','kindergarten','hospital'): continue
    p=p.intersection(Point(0,-110).buffer(1500)).difference(R)
    if p.is_empty: continue
    n=min(420,int(p.area/(110 if q['c'] in('park','grass') else 500))); x0,y0,x1,y1=p.bounds; k=0; pp=prep(p)
    while n and k<n*6: 
        k+=1; x,y=random.uniform(x0,x1),random.uniform(y0,y1)
        if pp.contains(Point(x,y)): T.append((x,y)); n-=1
for i in range(1500): 
    a=random.uniform(0,6.283); r=random.uniform(120,1400); T.append((r*math.cos(a),-110+r*math.sin(a)))
bt=shapely.STRtree([Polygon([(A_) for A_ in q['p']]) for q in CTX['B']]); T=[t for t in T if not rg.contains(Point(t)) and len(bt.query(Point(t).buffer(1.5),predicate='intersects'))==0]; random.shuffle(T); T=T[:3600]
TT=[v for t in T for v in(int(t[0]*10),int(t[1]*10))]
hd=np.array([len(A),len(RD),len(TT),nb,nr],np.int32); np.r_[hd.view(np.int16),np.array(A,np.int16),np.array(RD,np.int16),np.array(TT,np.int16)].astype(np.int16).tofile(RT+'/web/data/city.bin')
json.dump(dict(blocks=OUT,site=SJ),open(RT+'/web/public/world.json','w'),separators=(',',':')); print('binalar',nb,'yollar',nr,'agac',len(T),os.path.getsize(RT+'/web/data/city.bin')//1024,'KB','site agac',len(SJ['trees']),'masin',len(SJ['cars']),'fener',len(SJ['lamps']))
