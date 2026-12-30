# F blokun məkanları: A=96.6 m², B=77.8 m², C=49.7 m², S=30 m² smart, E=mərtəbə holu, F=foye, X=lift kabinəsi
from decor import *
import lib
N_,E_,S_,W_=0,-pi/2,pi,pi/2   # arxası şimal/şərq/cənub/qərbə
WZ=(.32,2.5)
def ext(ax,c,a,b,out,ops=(),fm='facade',z1=None):
    for d0,d1,m in((0,.2,'wall'),(.2,.35,fm)):
        p,q=sorted((c+out*d0,c+out*d1)); (wall(a,p,b,q,m=m,ops=ops,z1=z1) if ax=='x' else wall(p,a,q,b,m=m,ops=ops,z1=z1))
    p,q=sorted((c+out*.01,c+out*.35)); box(*((a,p,-.2,b,q,.0) if ax=='x' else (p,a,-.2,q,b,.0)),fm,0,skip='Z')
    for o in ops:   # eyvan qapısının astanası
        if o[2]<.1: p,q=sorted((c+out*.0,c+out*.352)); box(*((o[0],p,-.03,o[1],q,.006) if ax=='x' else (p,o[0],-.03,q,o[1],.006)),'sill',.002)
def win(ax,c,a,b,out,cols=3,curt=True,seed=1,full=False,cm='curtain'):
    window(ax,c+out*.175,a,b,WZ[0],WZ[1],.35,out,cols,trans=.55)
    if curt:
        k=c-out*.19; w=.42; q=(a-.40,b+.40); tube([(q[0],k,2.665),(q[1],k,2.665)] if ax=='x' else [(k,q[0],2.665),(k,q[1],2.665)],.011,'alu',12)
        for i,(p,q) in enumerate(((a-.30,a+.36),(b-.36,b+.30))): curtain(ax,c-out*.125,p,q,.02,2.66,'tulle',amp=.018,n=9,seed=seed+i+40,face=-out)
        for i,(p,q) in enumerate(((a-.32,a-.32+w),(b+.32-w,b+.32))): curtain(ax,k,p,q,.02,2.655,cm,seed=seed+i,face=-out)
def balcdoor(ax,c,da,db,wa,wb,out):
    """balkon qapısı (döşəmədən) + yan pəncərə"""
    window(ax,c+out*.175,da,db,.02,WZ[1],.35,out,1,trans=.75,sill=False); window(ax,c+out*.175,wa,wb,.75,WZ[1],.35,out,1)
def balcony(x0,x1,y,out,d=1.55,sides='xX',m='facade_dark'):
    y0=y+out*.35; y1=y0+out*d; a,b=sorted((y0,y1)); box(x0,a,-.2,x1,b,-.021,'slab',0); floor(x0,a,x1,b,'balcony',-.02); t=.12
    p,q=sorted((y1,y1-out*t)); box(x0,p,-.2,x1,q,1.02,m,.006,col=True); box(x0,p+.03,1.02,x1,q-.03,1.06,'pvc',.006); tube([(x0+.03,(p+q)/2,1.17),(x1-.03,(p+q)/2,1.17)],.016,'steel')
    for i in range(int((x1-x0)/.8)+1): xx=x0+.05+i*(x1-x0-.1)/int((x1-x0)/.8); tube([(xx,(p+q)/2,1.05),(xx,(p+q)/2,1.17)],.01,'steel',6)
    if 'x' in sides: box(x0,a,-.2,x0+t,b,1.02,m,.006,col=True); 
    if 'X' in sides: box(x1-t,a,-.2,x1,b,1.02,m,.006,col=True)
    o=quad([(x0,a,H+.0),(x0,b,H+.0),(x1,b,H+.0),(x1,a,H+.0)],'slab'); o['ceil']=1
    o=lathe([(.09,0),(.08,-.03),(0,-.045)],(x0+x1)/2,(y0+y1)/2,H,'lampwarm',20,'N'); o['ceil']=1; lamp('POINT',(x0+x1)/2,(y0+y1)/2,H-.1,9,size=.06)
def tiles(x0,y0,x1,y1,m,gaps=(),t=.01,h=None):
    h=H if h is None else h
    for s,ax,a0,a1,c,o in(('S','x',x0,x1,y0,1),('N','x',x0,x1,y1,-1),('W','y',y0,y1,x0,1),('E','y',y0,y1,x1,-1)):
        ops=[(g[1],g[2],0,2.12) for g in gaps if g[0]==s]; p,q=sorted((c,c+o*t)); (wall(a0,p,a1,q,m=m,ops=ops,col=False,z1=h) if ax=='x' else wall(p,a0,q,a1,m=m,ops=ops,col=False,z1=h))
def cove(x0,y0,x1,y1,w=.38,d=.11,watt=11):
    z=H-d; L=[]
    for q in((x0,y0,x1,y0+w),(x0,y1-w,x1,y1),(x0,y0+w,x0+w,y1-w),(x1-w,y0+w,x1,y1-w)): L.append(box(q[0],q[1],z,q[2],q[3],H-.002,'ceiling',0,skip='Z'))
    e=.03; xa,ya,xb,yb=x0+w,y0+w,x1-w,y1-w
    for q in((xa,ya,xb,ya+.012),(xa,yb-.012,xb,yb),(xa,ya,xa+.012,yb),(xb-.012,ya,xb,yb)): L.append(box(q[0],q[1],z+.012,q[2],q[3],z+.026,'led',0,lm='N'))
    for o in L: o['ceil']=1
    for x,y,sx,sy in(((xa+xb)/2,ya+.04,xb-xa,.03),((xa+xb)/2,yb-.04,xb-xa,.03),(xa+.04,(ya+yb)/2,.03,yb-ya),(xb-.04,(ya+yb)/2,.03,yb-ya)): lamp('AREA',x,y,z+.03,watt*max(sx,sy)/3,size=sx,size2=sy,rot=(pi,0,0))
def dset(x,y,w,d,rz=0,n=6,m='cream',ends=True,top='quartz',seed=0,sides=(-1,1)):
    table(w,d,top=top).put(x=x,y=y,rz=rz); r=random.Random(seed+int(x*10)); P=[]
    k=(n-(2 if ends else 0))//len(sides)
    for i in range(k):
        for s in sides: P.append((-w/2+w*(i+.5)/k,s*(d/2+.17),0 if s>0 else pi))
    if ends: P+=[(-w/2-.17,0,pi/2),(w/2+.17,0,-pi/2)]
    c,s=math.cos(rz),math.sin(rz)
    for px,py,a in P: chair(m).put(x=x+c*px-s*py,y=y+s*px+c*py,rz=rz+a+r.uniform(-.09,.09))
    COL.append([x-(w/2 if rz==0 else d/2),y-(d/2 if rz==0 else w/2),x+(w/2 if rz==0 else d/2),y+(d/2 if rz==0 else w/2)])
def deco_table(x,y,z,v='ceramic_vase_02',rz=0): ph(v,x,y,z,rz,s=.8,tris=1500)
def bedset(x,y,rz,w=1.6,gap=.42,ns=(1,1),seed=2,throw='dark_fabric'):
    """x,y: başlığın divara söykəndiyi nöqtə"""
    L=2.05; c,s=math.cos(rz),math.sin(rz); f=lambda a,b:(x+c*a-s*b,y+s*a+c*b); p=f(0,-L/2-.07); bed(w,L,seed=seed,throw=throw).put(x=p[0],y=p[1],rz=rz); a=f(-w/2-.08,0); b=f(w/2+.08,-L-.07); COL.append([min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])])
    for k,sx in zip(ns,(-1,1)):
        if k: q=f(sx*(w/2+.12+.25),-.225); nightstand().put(x=q[0],y=q[1],rz=rz); lamp('POINT',q[0],q[1],.86,7,size=.07); COL.append([q[0]-.22,q[1]-.22,q[0]+.22,q[1]+.22])
    q=f(w/2+.25,-.33); books(q[0],q[1],.5,.4+rz,2,seed)
def blk(x0,y0,x1,y1): COL.append([x0,y0,x1,y1])

def A():
    ext('x',0,-.1,6.1,-1,[(.72,1.72,.75,2.5),(1.74,2.64,0,2.5),(3.59,5.57,*WZ)]); ext('x',14.58,3.07,6.1,1,[(3.5,5.2,*WZ)]); ext('x',16.1,-.1,3.22,1,[(.58,2.34,*WZ)])
    wall(2.87,14.58,3.07,16.1); wall(3.07,14.93,3.22,16.1,m='facade'); wall(-.1,0,0,5.75); wall(6.0,0,6.1,14.58); wall(2.87,0,2.96,5.75)
    D=2.12; wall(-.3,5.75,6.0,5.82,ops=[(1.83,2.71,0,D),(3.1,3.97,0,D)]); wall(-.3,5.82,-.2,6.48); wall(-.3,8.14,-.2,8.65); wall(-1.97,6.48,-.2,6.58); wall(-1.97,8.04,-.2,8.14); wall(-1.97,6.58,-1.87,8.04,ops=[(6.93,7.93,0,D)])
    wall(4.11,5.82,4.21,10.14,ops=[(6.33,7.06,0,D),(8.94,9.67,0,D)]); wall(4.21,7.83,6.0,7.91); wall(4.11,10.14,6.0,10.24); wall(-.3,8.65,4.11,8.79,ops=[(1.83,2.7,0,D),(3.1,4.0,0,D)]); wall(2.87,8.79,2.95,14.58); wall(-.1,8.79,0,16.1)
    box(5.22,7.91,0,6.0,8.65,H,'wall',col=True)
    for r in((0,0,2.87,5.75),(2.96,0,6,5.75),(-.2,5.82,4.11,8.65),(-1.87,6.58,-.2,8.04),(0,8.79,2.87,16.1),(2.95,8.79,4.11,10.24),(2.95,10.24,6,14.58)): floor(*r,'floor_wood',rot=True); ceil(*r)
    for a,b,y0,y1 in((1.83,2.71,5.75,5.82),(3.1,3.97,5.75,5.82),(1.83,2.7,8.65,8.79),(3.1,4.0,8.65,8.79)): floor(a,y0,b,y1,'floor_wood',rot=True)
    floor(4.11,6.33,4.21,7.06,'bath_floor_b'); floor(4.11,8.94,4.21,9.67,'bath_floor_b'); floor(-1.97,6.93,-1.87,7.93,'marble_black'); floor(1.74,-.35,2.64,0,'sill',.0)
    for r in((4.21,5.82,6,7.83),(4.21,7.91,6,10.14)): floor(*r,'bath_floor_b'); ceil(*r)
    paper('x',7.82,5.12,5.99,-1,'kitkat',.05); paper('x',10.13,5.21,5.99,-1,'kitkat',.05)
    tiles(4.21,5.82,6,7.83,'bath_brown',[('W',6.33,7.06)]); tiles(4.21,7.91,6,10.14,'bath_brown',[('W',8.94,9.67)]); box(5.21,7.92,0,5.99,8.66,H-.001,'bath_brown',0)
    # qapılar
    door('x',5.785,1.83,2.71,.07,1,side=-1); door('x',5.785,3.1,3.97,.07,0,side=-1); door('x',8.72,1.83,2.7,.14,1,side=1); door('x',8.72,3.1,4.0,.14,0,side=1,open_=1.5); door('y',4.16,6.33,7.06,.1,0,side=-1,open_=1.5); door('y',4.16,8.94,9.67,.1,1,side=-1,open_=1.5)
    door('y',-1.92,6.93,7.93,.1,leaf=False); leaf('y',-1.97,6.93,7.93,1)
    # pəncərələr
    win('x',0,3.59,5.57,-1,seed=3); balcdoor('x',0,1.74,2.64,.72,1.72,-1); win('x',14.58,3.5,5.2,1,seed=7); win('x',16.1,.58,2.34,1,seed=11); balcony(-.1,3.1,0,-1); dryer().put(x=2.30,y=-1.22,z=-.02); ph('potted_plant_02',.28,-1.52,-.02,1,s=.9,tris=2200); slippers(1.95,-.62,.2)
    for a in(('y',2.96,0,5.75,1),('y',6.0,0,5.75,-1)): paper(*a,'wallp2',z1=H-.11)
    paper('y',0,8.79,16.1,1,'wallp3'); paper('y',2.87,8.79,16.1,-1,'wallp4'); paper('y',6.0,10.24,14.58,-1,'wallp1'); paper('y',2.87,0,5.75,-1,'wallp2')
    cornice(2.96,0,6,5.75,z=H-.11); cornice(0,0,2.87,5.75); cornice(0,8.79,2.87,16.1); cornice(-.2,5.82,4.11,8.65,gaps=[('W',6.58,8.04)]); cornice(2.95,10.24,6,14.58,gaps=[('S',2.95,4.11)],flat='W0'); cornice(2.95,8.79,4.11,10.24,gaps=[('N',2.95,4.11)],flat='W1E1')
    lowrad().put(x=4.58,y=0,rz=S_); lowrad(12).put(x=1.46,y=16.1); lowrad(12).put(x=4.35,y=14.58); radiator(10,.50,.12).put(x=1.18,y=0,rz=S_)
    # plintus
    skirt(2.96,0,6,5.75,[('N',3.03,4.04)]); skirt(.62,0,2.87,5.75,[('S',.6,2.7),('N',1.76,2.78)]); skirt(-.2,5.82,4.11,8.65,[('S',1.76,2.78),('S',3.03,4.04),('S',-.2,1.26),('N',-.2,1.26),('N',1.76,2.77),('N',3.03,4.07),('E',6.26,7.13),('E',8.6,8.7),('W',5.8,8.7)]); skirt(-1.87,6.58,-.2,8.04,[('E',6.5,8.1),('W',6.86,8.0)]); skirt(0,8.79,2.87,16.1,[('S',1.76,2.77),('S',0,1.5)]); skirt(2.95,10.24,6,14.58,[('S',2.95,6)])
    # mətbəx (planda: qərb divarı)
    kitchen(5.6,top='granite',sink=2.0,hob=-.85,fridge=(-2.8,-2.2),wm=1.0,up=(-2.2,2.8),low='oak',items=((2,-1.0,.13),(1,-.12),(0,.42),(3,.88),(4,1.42))).put(x=.305,y=2.87,rz=W_); LAMPS[-1].location=(.06,3.2,1.43); LAMPS[-1].rotation_euler=(0,0,pi/2); blk(0,.05,.64,5.7); rack().put(x=.30,y=5.41,z=.90,rz=W_); oventowel().put(x=.636,y=2.33,z=.735,rz=W_)
    dset(2.40,2.70,1.45,.8,pi/2,4,sides=(1,),top='oak'); pendant(2.35,2.7,1.62,24); fruit(2.4,2.5,.75); ph('potted_plant_04',2.45,3.05,.75,1,tris=2500)
    # qonaq otağı
    sofa(2.15,.95).put(x=5.49,y=1.93,rz=E_); blk(5.0,.85,6,3.0); rug(1.9,2.7).put(x=4.4,y=1.9); coffee(1.15,.6).put(x=4.28,y=1.9,rz=pi/2); blk(3.98,1.32,4.58,2.48); books(4.25,2.15,.36,1.4,3,4); deco_table(4.33,1.62,.36,'ceramic_vase_01')
    tvunit(2.2).put(x=3.17,y=2.0,rz=W_); blk(2.96,.9,3.39,3.1); dset(4.95,4.72,1.4,.75,0,6); pendant(4.95,4.72,1.62,26); ph('ceramic_vase_04',4.95,4.72,.75,tris=1500); plant(3.36,.42,1.5,3,rz=1)
    remote(4.42,2.32,.36,.5); magazine(4.10,1.78,.36,1.35,'art4'); mug(4.12,2.28,.36,'ceramic',2.4); wclock().put(x=2.965,y=4.35,z=1.92,rz=W_)
    frame(1.2,.64,'art3').put(x=5.995,y=1.93,z=1.75,rz=E_); floorlamp().put(x=5.72,y=.42); lamp('POINT',5.72,.42,1.45,14,size=.1); ac().put(x=4.6,y=5.745,z=2.36)
    cove(2.96,0,6,5.75)
    for x,y in((3.15,1.0),(3.15,3.0),(5.8,1.0),(5.8,3.0),(3.15,5.0),(5.8,5.0)): downlight(x,y,6,H-.11)
    for x,y in((1.4,.9),(1.4,4.6),(1.4,2.7)): downlight(x,y,10)
    # hol
    wardrobe(1.45,2.62,.6,mir=True).put(x=.525,y=8.345,rz=N_); blk(-.2,8.04,1.25,8.65); wardrobe(1.45,2.62,.56,m='walnut').put(x=.525,y=6.105,rz=S_); blk(-.2,5.82,1.25,6.4)
    for x,y in((-1.1,7.27),(.5,7.27),(2.0,7.27),(3.4,7.27)): downlight(x,y,10)
    hooks(4).put(x=-1.02,y=8.035); shoes(-1.35,7.90,0,'book2'); shoes(-.95,7.89,0,'cream',.86); umbrella(-.36,7.92); doormat().put(x=-1.42,y=7.40,rz=pi/2)
    frame(.5,.7,'art2').put(x=3.0-.05,y=0,z=0) if 0 else None; frame(.55,.55,'art4').put(x=4.105,y=8.0,z=1.6,rz=E_)
    # sanitar qovşaqlar
    for y0,y1,ty,tr,vy,vr,sh,gl,hd in((5.83,7.82,7.645,0,6.07,S_,(5.56,7.205,.86,1.21),'xy',0),(7.92,10.13,8.095,S_,9.89,N_,(5.6,9.395,.78,1.46),'x',1)):
        toilet('bath_brown',hold=hd).put(x=4.72,y=ty,rz=tr); vanity(.72 if vr==S_ else .7,front='walnut').put(x=4.62,y=vy,rz=vr); shower(sh[2],sh[3],gl).put(x=sh[0],y=sh[1]); downlight(4.75,(y0+y1)/2,20); downlight(5.6,sh[1],15); blk(4.21,min(vy-.24,vy),5.0,vy+.24); blk(sh[0]-sh[2]/2,sh[1]-sh[3]/2,6,sh[1]+sh[3]/2); blk(4.45,ty-.3,5.0,ty+.3); vent(4.95,(y0+y1)/2-.35)
    paperholder(.82).put(x=4.225,y=7.36,rz=W_); towelrail().put(x=5.985,y=6.22,rz=E_); towelrail(.46,t1='towel_w',t2='towel_g').put(x=4.225,y=8.46,rz=W_); bathmat(.7,.45).put(x=4.86,y=6.86,rz=pi/2); bathmat(.8,.46).put(x=4.93,y=9.32,rz=pi/2); pbin(5.30,6.02); pbin(5.05,8.10)
    ph('wicker_basket_01',5.70,6.12,.012,0,s=1.0,tris=2600); [xl([(0,0),(.045,0),(.047,.004),(.047,.24),(.045,.244),(0,.244)],5.60+i*.095,6.00,.075+.0*i,'towel_w' if i%2 else 'towel_g',20,'+y') for i in range(3)]
    # yataq otaqları
    slippers(1.05,11.72,-1.5); bedset(.02,12.77,W_,seed=2); wardrobe(1.7,2.62,.6).put(x=.86,y=9.1,rz=S_); blk(0,8.79,1.72,9.42); tvwall(1.25,1.1).put(x=2.86,y=12.77,rz=E_); frame(.95,.95,'art1').put(x=.012,y=12.77,z=1.75,rz=W_)
    table(1.1,.55,top='walnut').put(x=.31,y=15.15,rz=pi/2); blk(0,14.6,.6,15.7); chair().put(x=.82,y=15.1,rz=-pi/2+.3); ph('desk_lamp_arm_01',.2,14.8,.75,.8,s=.62,tris=3000,ov='black_metal'); plant(2.45,15.6,1.35,3,rz=2); rug(1.6,2.4).put(x=1.75,y=12.77)
    for x,y in((1.4,9.9),(1.4,11.4),(1.4,14.2),(1.4,15.5)): downlight(x,y,8)
    bedset(5.98,12.6,E_,seed=5,throw='accent'); wardrobe(1.75,2.62,.6,mir=True).put(x=5.1,y=10.55,rz=S_); blk(4.2,10.24,6,10.86); tvwall(1.1,1.1).put(x=2.96,y=12.6,rz=W_); plant(3.32,14.15,1.2,1,rz=1); frame(1.2,.64,'art3').put(x=5.988,y=12.6,z=1.75,rz=E_)
    for x,y in((3.6,9.5),(4.3,11.4),(4.3,13.7)): downlight(x,y,8)
    ac().put(x=3.02,y=11,z=2.36,rz=W_); ac().put(x=2.86,y=10.6,z=2.36,rz=E_)
    socket(2.965,3.35,.3,'y',1,3); socket(5.995,.62,.3,'y',-1,2); socket(.004,11.55,.62,'y',1,2); socket(.004,13.98,.62,'y',1,2); socket(5.995,11.4,.62,'y',-1,2); socket(5.995,13.8,.62,'y',-1,2); socket(2.94,5.40,1.05,'y',-1) if 0 else None; socket(2.92+.04,5.4,1.05,'y',1); socket(4.105,7.5,1.05,'y',-1); socket(1.62,8.645,1.05,'x',-1)
    return dict(cams=[((5.6,5.3,1.5),(3.6,1.0,1.0),20),((3.2,.5,1.5),(5.4,4.4,.9),20),((2.6,.45,1.55),(.9,4.6,1.0),18),((2.5,15.6,1.55),(.7,11.6,.8),18),((3.2,14.2,1.5),(5.5,11.6,.8),18),((3.9,6.1,1.55),(-1.3,7.8,1.2),17),((4.35,7.0,1.55),(5.8,6.4,1.1),14)],entry=[-1.4,7.4,-pi/2],door=[-1.92,6.93,7.93,'y'],
      rooms=[['living',2.96,0,6,5.75],['kitchen',0,0,2.87,5.75],['hall',-1.87,5.82,4.11,8.65],['wc',4.21,5.82,6,7.83],['wc',4.21,7.91,6,10.14],['bed',2.95,8.79,6,14.58],['bed',0,8.79,2.87,16.1],['balcony',0,-1.9,2.9,-.35]])

def B():
    D=2.12
    ext('x',0,3.09,6.68,-1,[(3.61,6.1,*WZ)]); ext('x',14.64,-.1,6.68,1,[(.65,1.6,.75,2.5),(1.62,2.52,0,2.5),(3.61,6.1,*WZ)])
    wall(6.58,0,6.68,14.64); wall(-.1,8.5,0,14.64); wall(2.88,8.5,3.0,14.64); wall(-.1,8.37,6.58,8.5,ops=[(1.86,2.76,0,D),(3.1,4.0,0,D)]); wall(-.1,6.53,0,8.37,ops=[(6.69,7.6,0,D)]); wall(-.1,6.48,3.19,6.58); wall(3.09,0,3.19,6.45); wall(3.19,6.45,4.25,6.55,ops=[(3.25,4.15,0,D)]); wall(4.25,6.03,4.37,8.37,ops=[(7.12,7.9,0,D)]); wall(4.25,6.03,6.58,6.14)
    for r in((0,8.5,2.88,14.64),(3,8.5,6.58,14.64),(0,6.55,4.25,8.37),(3.19,0,6.58,6.03),(3.19,6.03,4.25,6.45),(3.25,6.45,4.15,6.55)): floor(*r,'floor_wood',rot=True); ceil(*r)
    for a,b in((1.86,2.76),(3.1,4.0)): floor(a,8.37,b,8.5,'floor_wood',rot=True)
    floor(4.25,7.12,4.37,7.9,'bath_floor_g'); floor(-.1,6.69,0,7.6,'marble_black'); floor(1.62,14.64,2.52,14.99,'sill')
    floor(4.37,6.14,6.58,8.37,'bath_floor_g'); paper('x',6.15,4.38,6.03,1,'kitkat',.05); ceil(4.37,6.14,6.58,8.37); tiles(4.37,6.14,6.58,8.37,'bath_grey',[('W',7.12,7.9)]); box(6.03,6.14,0,6.58,6.97,H-.001,'bath_grey',col=True)
    door('x',8.435,1.86,2.76,.13,1,side=1); door('x',8.435,3.1,4.0,.13,0,side=1); door('x',6.5,3.25,4.15,.1,0,side=-1,open_=1.5); door('y',4.31,7.12,7.9,.12,1,side=-1,open_=1.5); door('y',-.05,6.69,7.6,.1,leaf=False); leaf('y',-.1,6.69,7.6,1)
    win('x',0,3.61,6.1,-1,seed=3); win('x',14.64,3.61,6.1,1,seed=5); balcdoor('x',14.64,1.62,2.52,.65,1.6,1); balcony(-.1,3.1,14.64,1); dryer().put(x=.72,y=15.95,z=-.02); ph('potted_plant_02',2.72,16.2,-.02,1,s=.9,tris=2200); slippers(1.85,15.3,.2)
    for a in(('y',3.0,8.5,14.64,1),('y',6.58,8.5,14.64,-1)): paper(*a,'wallp2',z1=H-.11)
    paper('y',6.58,0,6.03,-1,'wallp1'); paper('y',3.19,0,6.03,1,'wallp4')
    cornice(3,8.5,6.58,14.64,z=H-.11); cornice(0,8.5,2.88,14.64); cornice(3.19,0,6.58,6.03,gaps=[('N',3.19,4.25)]); cornice(0,6.58,4.25,8.37,gaps=[('S',3.19,4.25)])
    lowrad().put(x=4.85,y=14.64); lowrad().put(x=4.85,y=0,rz=S_); radiator(9,.50,.12).put(x=1.14,y=14.64)
    skirt(3,8.5,6.58,14.64,[('S',3.03,4.07)]); skirt(.62,8.5,2.88,14.64,[('S',1.79,2.83),('N',.6,2.6),('W',8.5,14.64)]); skirt(0,6.55,4.25,8.37,[('N',1.79,2.83),('N',3.03,4.07),('N',0,1.42),('S',0,4.22),('E',7.05,7.97),('W',6.62,7.67)]); skirt(0,6.58,3.19,8.37,[('N',0,3.2),('E',6.5,8.4),('W',6.5,8.4)]); skirt(3.19,0,6.58,6.03,[('N',3.19,6.58)])
    kitchen(6.0,sink=-2.0,hob=.35,fridge=(2.4,3.0),wm=-1.2,up=(-3.0,2.4),front='kitchen_white',low='oak_g',bs='kitkat',items=((2,.20,.13),(4,-.18),(1,1.25),(3,1.7),(0,-.55))).put(x=.305,y=11.55,rz=W_); LAMPS[-1].location=(.06,11.25,1.43); LAMPS[-1].rotation_euler=(0,0,pi/2); blk(0,8.5,.64,14.6); rack().put(x=.30,y=8.92,z=.90,rz=W_); oventowel().put(x=.636,y=11.90,z=.735,rz=W_)
    dset(2.42,10.95,1.45,.8,pi/2,4,sides=(1,)); pendant(2.36,10.95,1.62,24); fruit(2.42,10.75,.75)
    sofa(2.2,.95,seed=4).put(x=6.08,y=12.6,rz=E_); blk(5.6,11.5,6.58,13.7); rug(2.0,2.8).put(x=4.85,y=12.6); coffee(1.15,.7).put(x=4.75,y=12.55,rz=pi/2); blk(4.4,11.97,5.1,13.12); books(4.72,12.8,.36,1.7,3,2); deco_table(4.8,12.3,.36,'ceramic_vase_02')
    tvunit(2.4,tv=1.55).put(x=3.21,y=12.55,rz=W_); blk(3,11.35,3.43,13.75); dset(4.92,9.95,1.5,.85,0,6,seed=3); pendant(4.6,9.95,1.62,18); pendant(5.25,9.95,1.62,18); ph('ceramic_vase_01',4.92,9.95,.75,tris=1500); plant(6.2,14.2,1.55,3,rz=3); plant(6.2,8.95,1.1,1)
    remote(4.60,12.92,.36,.4); magazine(4.92,12.55,.36,1.5,'art1'); mug(4.55,12.18,.36,'ceramic',2.); wclock().put(x=3.005,y=10.10,z=1.92,rz=W_)
    frame(1.2,.64,'art3').put(x=6.572,y=12.6,z=1.75,rz=E_); floorlamp().put(x=6.3,y=11.2); lamp('POINT',6.3,11.2,1.45,14,size=.1); cove(3,8.5,6.58,14.64); ac().put(x=5.4,y=8.505,z=2.36,rz=S_)
    for x,y in((3.2,9.2),(3.2,11.4),(3.2,13.9),(6.4,9.2),(6.4,11.4),(6.4,13.9)): downlight(x,y,6,H-.11)
    for x,y in((1.5,9.4),(1.5,11.),(1.5,13.6)): downlight(x,y,10)
    wardrobe(1.38,2.62,.42,mir=True).put(x=.70,y=8.155); blk(0,7.95,1.39,8.37)
    for x,y in((.8,7.2),(2.3,7.2),(3.7,7.3)): downlight(x,y,10)
    hooks(4).put(x=.72,y=6.585,rz=S_); shoes(.45,6.74,pi,'book2'); shoes(.86,6.75,pi,'cream',.86); doormat().put(x=.36,y=7.15,rz=pi/2); umbrella(1.17,6.70)
    frame(.55,.75,'art2').put(x=1.9,y=6.588,z=1.6,rz=S_); frame(.55,.75,'art1').put(x=2.6,y=6.588,z=1.6,rz=S_)
    toilet().put(x=6.405,y=7.6,rz=E_); towelrail().put(x=6.08,y=8.355); pbin(5.72,8.12); bathmat().put(x=5.2,y=7.34); vent(5.5,7.55); ph('wicker_basket_01',6.18,8.17,.012,0,s=.95,tris=2600); blk(5.9,7.3,6.58,7.9); vanity(.8).put(x=5.15,y=8.12,rz=N_); blk(4.75,7.88,5.55,8.37); shower(1.64,.84,'y').put(x=5.2,y=6.57,rz=S_); blk(4.37,6.14,6.03,6.99); downlight(5.2,7.5,17); downlight(5.2,6.6,12)
    slippers(5.45,3.12,1.6); bedset(6.56,2.04,E_,seed=8,w=1.7); wardrobe(2.3,2.62,.6,mir=True,n=4).put(x=5.41,y=5.71); blk(4.25,5.4,6.58,6.03); tvwall(1.25,1.1).put(x=3.2,y=2.04,rz=W_); plant(3.5,.42,1.5,3); frame(.95,.95,'art4').put(x=6.568,y=2.04,z=1.75,rz=E_); rug(1.7,2.5).put(x=4.75,y=2.04)
    ph('mid_century_lounge_chair',3.75,4.6,0,2.2,s=.8,tris=5000); blk(3.35,4.2,4.15,5.0)
    for x,y in((4.6,.9),(4.6,3.2),(4.6,4.8),(3.7,6.1)): downlight(x,y,8)
    ac().put(x=3.2,y=4.0,z=2.36,rz=W_); socket(4.245,6.9,1.05,'y',-1); socket(3.005,9.0,1.05,'y',1); socket(3.005,11.0,.3,'y',1,3); socket(6.575,14.3,.3,'y',-1,2); socket(6.575,.85,.62,'y',-1,2); socket(6.575,3.25,.62,'y',-1,2)
    return dict(cams=[((3.25,8.75,1.5),(5.7,13.0,.9),18),((6.1,14.1,1.5),(4.0,9.6,.9),18),((2.6,14.2,1.55),(.9,10,1.0),17),((3.4,.5,1.5),(6.2,4.0,.8),18),((4.0,7.0,1.55),(0,7.7,1.2),16),((4.55,8.2,1.6),(6.2,6.7,1.0),14)],entry=[.5,7.15,-pi/2],door=[-.05,6.69,7.6,'y'],
      rooms=[['living',3,8.5,6.58,14.64],['kitchen',0,8.5,2.88,14.64],['hall',0,6.58,4.25,8.37],['wc',4.37,6.14,6.58,8.37],['bed',3.19,0,6.58,6.45],['balcony',0,14.99,3,16.5]])

def C():
    D=2.12
    ext('x',0,2.97,6.8,-1,[(3.53,6.3,*WZ)]); wall(-.1,1.55,2.97,1.70,ops=[(.2,1.2,.75,2.5),(1.22,2.12,0,2.5)],m='facade'); wall(-.1,1.70,2.97,1.72,ops=[(.2,1.2,.75,2.5),(1.22,2.12,0,2.5)])
    wall(-.1,-.35,0,1.55,m='facade'); wall(2.88,-.35,2.97,1.55,m='facade'); wall(-.1,1.72,0,7.98); wall(6.7,0,6.8,7.98); wall(2.97,0,3.1,5.68); box(3.1,5.1,0,3.3,5.68,H,'wall',col=True); box(3.1,0,0,3.3,.45,H,'wall',col=True); wall(2.88,1.72,2.97,5.68)
    wall(-.1,7.98,6.8,8.08,ops=[(3.3,4.3,0,D)]); wall(-.1,5.68,4.58,5.77,ops=[(1.98,2.85,0,D),(3.35,4.25,0,D)]); wall(1.6,5.77,1.7,7.98,ops=[(5.98,6.78,0,D)]); wall(4.48,5.77,4.58,7.98)
    for r in((0,1.72,2.88,5.68),(3.1,0,6.7,5.68),(1.7,5.77,4.48,7.98),(4.58,5.68,6.7,7.98)): floor(*r,'floor_wood',rot=True); ceil(*r)
    for a,b in((1.98,2.85),(3.35,4.25)): floor(a,5.68,b,5.77,'floor_wood',rot=True)
    floor(1.6,5.98,1.7,6.78,'bath_floor_g'); floor(3.3,7.98,4.3,8.08,'marble_black'); floor(1.22,1.55,2.12,1.72,'sill')
    floor(0,5.77,1.6,7.98,'bath_floor_g'); paper('x',7.97,.3,1.59,-1,'kitkat',.05); ceil(0,5.77,1.6,7.98); tiles(0,5.77,1.6,7.98,'bath_grey',[('E',5.98,6.78)]); box(0,7.42,0,.3,7.98,H-.001,'bath_grey',col=True)
    door('x',5.725,1.98,2.85,.09,1,side=-1); door('x',5.725,3.35,4.25,.09,0,side=-1); door('y',1.65,5.98,6.78,.1,0,side=1,open_=1.5); door('x',8.03,3.3,4.3,.1,leaf=False); leaf('x',8.08,3.3,4.3,-1)
    win('x',0,3.53,6.3,-1,seed=3); window('x',1.63,1.22,2.12,.02,2.5,.17,-1,1,trans=.75,sill=False); window('x',1.63,.2,1.2,.75,2.5,.17,-1,1,sill=False); balcony(-.1,2.97,-.0-.35+1.90,-1,d=1.55,sides='') if 0 else loggia()
    paper('y',6.7,0,5.68,-1,'wallp2',z1=H-.11); paper('y',3.1,.45,5.1,1,'wallp2',z1=H-.11); paper('y',0,1.72,5.68,1,'wallp1'); paper('y',2.88,1.72,5.68,-1,'wallp4')
    cornice(0,1.72,2.88,5.68); cornice(1.7,5.77,4.48,7.98)
    lowrad().put(x=4.9,y=0,rz=S_); radiator(9,.50,.12).put(x=.66,y=1.72,rz=S_)
    skirt(3.1,0,6.7,5.68,[('N',3.28,4.32),('N',4.58,6.7)]); skirt(0,1.72,2.88,5.68,[('S',.2,2.15),('N',1.91,2.88),('N',0,1.5)]); skirt(1.7,5.77,4.48,7.98,[('S',1.91,2.92),('S',3.28,4.32),('W',5.91,6.85),('N',3.23,4.37),('N',1.7,2.7)])
    kitchen(2.1,hob=.12,fridge=(-1.05,-.45),up=(-.45,1.05),low='oak',bs='kitkat',items=((2,-.03,.13),(4,-.28),(3,.62))).put(x=5.64,y=7.675); LAMPS[-1].location=(5.95,7.92,1.43); blk(4.58,7.34,6.7,7.98); kitchen(1.62,sink=.1,uppers=False,oven=False,wm=-.55,low='oak',bs='kitkat',items=((0,-.5),)).put(x=6.395,y=6.545,rz=E_); blk(6.06,5.73,6.7,7.4); rack(.38,.29).put(x=6.41,y=5.95,z=.90,rz=E_)
    dset(5.45,4.2,1.45,.85,0,6,seed=1); pendant(5.1,4.2,1.62,18); pendant(5.8,4.2,1.62,18); deco_table(5.45,4.2,.75,'ceramic_vase_01')
    remote(4.86,2.42,.36,.5); mug(4.84,1.70,.36,'ceramic',2.2); wclock(.14).put(x=3.105,y=1.02,z=1.95,rz=W_); sofa(2.15,.95,seed=9).put(x=6.2,y=2.05,rz=E_); blk(5.72,.95,6.7,3.15); rug(1.9,2.6).put(x=5.05,y=2.05); coffee(1.1,.65).put(x=5.0,y=2.05,rz=pi/2); blk(4.68,1.5,5.32,2.6); books(5.0,2.3,.36,1.3,3,6); deco_table(5.05,1.8,.36,'ceramic_vase_04')
    tvunit(2.2,tv=1.4).put(x=3.31,y=2.4,rz=W_); blk(3.1,1.3,3.53,3.5); plant(3.62,.5,1.5,3); frame(1.2,.64,'art3').put(x=6.692,y=2.05,z=1.75,rz=E_); floorlamp().put(x=6.42,y=.5); lamp('POINT',6.42,.5,1.45,14,size=.1); cove(3.1,0,6.7,5.68); ac().put(x=3.105,y=4.4,z=2.36,rz=W_)
    for x,y in((3.4,1),(3.4,3),(6.5,1),(6.5,3),(6.5,5.0)): downlight(x,y,6,H-.11)
    for x,y in((5.3,6.5),(3.9,6.7),(2.6,6.7)): downlight(x,y,9)
    wardrobe(.96,2.62,.6,mir=True).put(x=2.2,y=7.675); blk(1.7,7.35,2.69,7.98); frame(.5,.68,'art2').put(x=4.475,y=6.6,z=1.6,rz=E_); hooks(3,.42,0).put(x=2.98,y=7.975); shoes(3.03,7.84,0,'book2'); doormat(.72,.42).put(x=3.8,y=7.70)
    toilet(hold=0).put(x=.175,y=6.68,rz=W_); paperholder(.82).put(x=1.585,y=6.96,rz=E_); towelring().put(x=.012,y=6.02,rz=W_); vent(.9,6.35); bathmat(.7,.42).put(x=1.0,y=6.86); pbin(1.42,5.93); blk(0,6.4,.6,6.95); vanity(.62,.42).put(x=.62,y=5.99,rz=S_); blk(.3,5.77,.95,6.22); shower(1.27,.86,'y').put(x=.955,y=7.54,rz=N_); blk(.3,7.1,1.6,7.98); downlight(.9,6.6,17); downlight(.95,7.5,12)
    bedset(.02,3.35,W_,seed=6,w=1.5); wardrobe(1.5,2.62,.58).put(x=.76,y=5.38); blk(0,5.07,1.52,5.68); tvwall(1.1,1.1).put(x=2.87,y=3.35,rz=E_); frame(.95,.95,'art4').put(x=.012,y=3.35,z=1.75,rz=W_)
    for x,y in((1.5,2.4),(1.5,4.4)): downlight(x,y,8)
    curtain('x',1.86,.02,.42,.02,2.7,seed=21); curtain('x',1.86,2.28,2.7,.02,2.7,seed=23); ac().put(x=2.87,y=4.9,z=2.36,rz=E_); socket(3.27,5.09,1.05,'x',-1)
    return dict(cams=[((3.6,5.4,1.5),(5.9,1.0,.9),18),((3.6,.6,1.5),(5.9,5.8,1.0),18),((2.6,1.95,1.5),(.6,4.6,.8),16),((4.2,6.0,1.55),(2.1,7.6,1.2),15),((1.4,5.95,1.6),(.5,7.6,1.0),14)],entry=[3.8,7.45,0],door=[8.03,3.3,4.3,'x'],
      rooms=[['living',3.1,0,6.7,5.68],['kitchen',4.58,5.68,6.7,7.98],['hall',1.7,5.77,4.48,7.98],['wc',0,5.77,1.6,7.98],['bed',0,1.72,2.88,5.68],['balcony',0,0,2.88,1.55]])
LGD=(1.22,2.12)
def loggia():
    box(0,-.35,-.2,2.88,1.55,-.021,'slab',0); floor(-.02,-.35,2.90,1.57,'balcony',-.02); [box(*q,'balcony',.002,lm='L') for q in((-.02,-.21,-.03,.014,1.57,.075),(2.866,-.21,-.03,2.90,1.57,.075),(-.02,1.536,-.03,LGD[0],1.57,.075),(LGD[1],1.536,-.03,2.90,1.57,.075))]; o=quad([(0,-.35,H),(0,1.55,H),(2.88,1.55,H),(2.88,-.35,H)],'slab'); o['ceil']=1; box(0,-.35,-.02,2.88,-.21,1.02,'facade_dark',.006,col=True); box(0,-.33,1.02,2.88,-.23,1.06,'pvc',.006); tube([(.03,-.28,1.17),(2.85,-.28,1.17)],.016,'steel')
    o=lathe([(.09,0),(.08,-.03),(0,-.045)],1.44,.6,H,'lampwarm',20,'N'); o['ceil']=1; lamp('POINT',1.44,.6,H-.1,9,size=.06); ph('outdoor_table_chair_set_01',1.5,.62,-.02,pi/2,s=.92,tris=3500)

def S():
    """30 m² smart: plan dərc olunmayıb, düzüm layihə fərziyyəsidir"""
    D=2.12; W=4.77; ext('x',0,-.1,W+.1,-1,[(1.1,3.67,*WZ)]); wall(-.1,0,0,6.48); wall(W,0,W+.1,6.48); wall(-.1,6.48,W+.1,6.58,ops=[(2.1,3.0,0,D)]); wall(0,4.4,1.75,4.48); wall(1.75,4.4,1.85,6.48,ops=[(5.2,5.95,0,D)])
    floor(0,0,W,4.4,'floor_wood',rot=True); floor(1.85,4.4,W,6.48,'floor_wood',rot=True); ceil(0,0,W,4.4); ceil(1.85,4.4,W,6.48); ceil(1.75,4.4,1.85,4.48); floor(0,4.48,1.75,6.48,'bath_floor_g'); paper('x',6.47,0.01,1.74,-1,'kitkat',.05); paper('y',0,0,4.4,1,'wallp1'); cornice(0,0,W,4.4,gaps=[('N',1.85,W)]); lowrad().put(x=2.4,y=0,rz=S_); ceil(0,4.48,1.75,6.48); tiles(0,4.48,1.75,6.48,'bath_grey',[('E',5.2,5.95)]); floor(1.75,5.2,1.85,5.95,'bath_floor_g'); floor(2.1,6.48,3,6.58,'marble_black')
    door('y',1.8,5.2,5.95,.1,0,side=1,open_=1.5); door('x',6.53,2.1,3,.1,leaf=False); leaf('x',6.58,2.1,3,-1); win('x',0,1.1,3.67,-1,seed=3); skirt(0,0,W,4.4,[('N',1.7,W)])
    kitchen(2.0,hob=.65,sink=-.55+.0,oven=True,low='oak',bs='kitkat',items=((2,.5,.13),(3,.10),(0,-.12))).put(x=W-.305,y=5.4,rz=E_); LAMPS[-1].location=(W-.06,5.4,1.43); LAMPS[-1].rotation_euler=(0,0,pi/2); blk(W-.64,4.4,W,6.48)
    bedset(.02,1.75,W_,seed=4,w=1.5); wardrobe(1.5,2.62,.58).put(x=.8,y=4.1); blk(0,3.8,1.6,4.4); tvwall(1.1,1.1).put(x=W-.005,y=1.6,rz=E_); dset(W-.45,3.35,.8,.7,pi/2,2,ends=False,sides=(1,)); pendant(W-.5,3.35,1.62,18); frame(.95,.95,'art1').put(x=.012,y=1.75,z=1.75,rz=W_); plant(W-.4,.45,1.4,3); wclock(.14).put(x=W-.004,y=3.95,z=1.95,rz=E_); hooks(3,.42,0).put(x=3.35,y=6.475); shoes(3.36,6.33,0,'book2'); doormat(.72,.42).put(x=2.55,y=6.20)
    toilet().put(x=.175,y=5.0,rz=W_); towelring().put(x=.80,y=4.492,rz=S_); vent(.9,4.95); bathmat(.7,.42).put(x=1.0,y=5.42); blk(0,4.7,.6,5.3); vanity(.6,.42).put(x=1.3,y=4.7,rz=S_); blk(1.0,4.48,1.6,4.92); shower(1.73,.8,'y').put(x=.875,y=6.07); blk(0,5.67,1.75,6.48)
    for x,y in((1.6,1),(3.2,1),(3.2,3),(1.9,3),(2.9,5.4)): downlight(x,y,8)
    downlight(.9,5.2,16); ac().put(x=W-.005,y=2.6,z=2.36,rz=E_)
    return dict(cams=[((4.3,4.2,1.5),(1.2,.8,.8),17)],entry=[2.55,6.0,0],door=[6.53,2.1,3.0,'x'],rooms=[['living',0,0,W,4.4],['hall',1.85,4.4,W,6.48],['wc',0,4.48,1.75,6.48]])
LY=(9.45,11.35,13.25); LX=16.5
def liftdoors(H0,z=2.15,f=.03):
    for i,y in enumerate(LY):
        w=.5; 
        for q in((y-w-.09,0,y-w,z+.09),(y+w,0,y+w+.09,z+.09),(y-w,z,y+w,z+.09)): box(LX-f,q[0],q[1],LX+.1,q[2],q[3],'steel',.003)
        box(LX-.012,y+w+.2,1.0,LX,y+w+.29,1.3,'black_glass',.004); lathe([(0,0),(.018,0),(.016,.004),(0,.005)],0,0,0,'led',16,'N').data.transform(Matrix.Translation((LX-.013,y+w+.245,1.12))@Matrix.Rotation(-pi/2,4,'Y')); box(LX-.02,y-.13,z+.16,LX,y+.13,z+.26,'black_glass',.004)
def leaf(ax,c,a,b,side,m='door_entry',rev=False):
    """giriş qapısının yarım qatı (hərəkətli); side: c-dən otağa tərəf"""
    q=sorted((c,c+side*.026)); W=(a+.0185,b-.0185); n=len(OBJ)
    box(*((W[0],q[0],.002,W[1],q[1],2.102) if ax=='x' else (q[0],W[0],.002,q[1],W[1],2.102)),m,.002,lm='P',rot=True)
    o=c+side*.026
    for z0,z1 in((.16,.92),(1.10,1.96)):
        k=.1; r=((W[0]+k,o,z0,W[1]-k,o+side*.006,z1) if ax=='x' else (o,W[0]+k,z0,o+side*.006,W[1]-k,z1)); box(*r,m,.005,lm='P',rot=False)
    hx=a+.09 if rev else b-.09; hd=-.13 if not rev else .13; P=lambda u,v,z:((u,o+side*v,z) if ax=='x' else (o+side*v,u,z))
    p=[P(hx-.025,.0,.93),P(hx+.025,.01,1.2)]; box(*p[0],*p[1],'black_metal',.004,lm='P'); tube([P(hx,.01,1.06),P(hx,.055,1.06),P(hx+hd,.055,1.06)],.010,'black_metal')
    for x in OBJ[n:]: x['part']='leaf:%s:%.3f:%.3f:%.3f'%(ax,c,a,b)
def liftleaf():
    for i,y in enumerate(LY):
        for k,(a,b) in enumerate(((y-.5,y-.002),(y+.002,y+.5))): o=box(LX+.03,a,.004,LX+.055,b,2.148,'steel',.002,lm='P'); o['part']='lift%d:%d'%(i,k)
def core():
    q=[(16.6,8.35),(22.36,8.35),(22.36,14.58),(16.6,14.58)]; quad([(x,y,H+.003) for x,y in q],'cut',lm='N'); box(-.11,-.35,0,0,14.93,H,'cut',0,lm='N')
    for d0,d1,m in((0,.2,'wall'),(.2,.35,'facade')): wall(16.6,14.58+d0,22.56,14.58+d1,m=m,ops=[(18.9,20.1,.75,2.5)])
    window('x',14.755,18.9,20.1,.75,2.5,.35,1,2)
def Eh():
    D=2.12; ops=[(9.28,10.28,0,D)]
    wall(6.78,6.58,20.69,6.68,ops=[(6.99,7.99,0,D),(12.69,13.59,0,D),(17.96,18.96,0,D)]); wall(6.78,6.68,6.88,8.25,ops=[(6.69,7.6,0,D)]); wall(20.59,6.68,20.69,8.25,ops=[(6.93,7.93,0,D)]); wall(6.78,8.25,13.78,8.35,ops=ops); wall(16.5,8.25,20.69,8.35,ops=[(18.6,19.5,0,D)]); wall(13.68,8.35,13.78,14.58)
    wall(LX,8.35,LX+.1,14.58,ops=[(y-.5,y+.5,0,2.15) for y in LY]); ext('x',14.58,13.68,16.6,1,[(14.25,16.05,*WZ)]); window('x',14.755,14.25,16.05,*WZ,.35,1,3,trans=.55)
    for r in((6.88,6.68,20.59,8.25),(13.78,8.25,16.5,14.58)): floor(*r,'marble_floor'); ceil(*r)
    for y in LY: floor(LX,y-.5,LX+.12,y+.5,'steel',.001)
    # divar bəzəyi: lift divarında mərmər, digərlərində boya + taxta panel
    wall(LX-.012,8.35,LX-.0,14.58,m='marble_wall',ops=[(y-.5,y+.5,0,2.15) for y in LY],col=False); liftdoors(H)
    for i in range(24): y=8.6+i*.24; box(13.78,y,.1,13.805,y+.17,H-.12,'walnut',.003,rot=True)
    skirt(6.88,6.68,20.59,8.25,[('S',6.88,8.07),('S',12.61,13.67),('S',17.89,19.03),('N',9.2,10.36),('N',13.7,16.6),('N',18.5,19.6),('W',6.6,7.7),('E',6.8,8.0)])
    for a,b in((6.99,7.99),(12.69,13.59),(17.96,18.96)): door('x',6.63,a,b,.1,leaf=False); floor(a,6.58,b,6.68,'marble_black'); leaf('x',6.58,a,b,1,rev=a>17)
    door('x',8.3,9.28,10.28,.1,leaf=False); floor(9.28,8.25,10.28,8.35,'marble_black'); door('y',6.83,6.69,7.6,.1,leaf=False); door('y',20.64,6.93,7.93,.1,leaf=False); floor(6.78,6.69,6.88,7.6,'marble_black'); floor(20.59,6.93,20.69,7.93,'marble_black'); leaf('x',8.30,9.28,10.28,-1,rev=True); leaf('y',6.78,6.69,7.6,1); leaf('y',20.69,6.93,7.93,-1); liftleaf(); core()
    with grp() as g: door('x',8.3,18.6,19.5,.1,0,open_=0,side=-1,m='door')
    box(18.75,8.225,2.25,19.35,8.245,2.4,'green_exit',.003,lm='N'); plant(16.1,14.15,1.6,3,pr=.2); plant(14.15,14.15,1.3,1,pr=.2)
    for i in range(8): x=7.7+i*1.72; hall_light(x-.55,7.42,x+.55,7.48,9)
    for y in(9.4,11.3,13.2): hall_light(14.55,y-.03,15.75,y+.03,11)
    frame(1.2,.64,'art3').put(x=11.6,y=8.245,z=1.55); ph('security_camera_01',13.95,8.5,H-.32,2.4,s=.5,tris=800)
    for q in((11.6,6.685,1),(9.2,6.685,1),(17.0,6.685,1)): lathe([(0,0),(.07,0),(.075,.09),(0,.095)],q[0],q[1]+.03,1.75,'shade',20,'N'); lamp('POINT',q[0],q[1]+.18,1.85,5,size=.05)
    return dict(cams=[((14.1,8.0,1.55),(16.2,13.0,1.2),16),((19.8,7.5,1.55),(8,7.4,1.2),20)],entry=[15.2,11.3,pi],rooms=[['corr',6.88,6.68,20.59,8.25],['corr',13.78,8.25,16.5,14.58]])
def Foy():
    HF=3.9; W=lambda *a,**k:wall(*a,z1=HF,**k)
    x0,x1=6.88,16.5
    # cənub: tam şüşə giriş
    W(x0-.1,-.35,7.3,0,m='marble_wall'); W(16.1,-.35,x1+.1,0,m='marble_wall'); W(7.3,-.35,16.1,0,m='black_metal',ops=[(7.3,16.1,0,3.3)])
    f=.05
    for x in(7.3,9.0,10.7,12.7,14.4,16.05): box(x,-.2,0,x+f,-.12,3.3,'black_metal',.004)
    for z in(0,2.4,3.25): 
        for a,b in((7.35,10.7),(10.75,12.7),(12.75,16.05)): 
            if z==0 and a==10.75: continue
            box(a,-.195,z,b,-.125,z+f,'black_metal',.003)
    for a,b in((7.35,10.7),(12.75,16.05)): q=quad([(a,-.16,0),(b,-.16,0),(b,-.16,3.3),(a,-.16,3.3)],'glass',lm='N'); q['glass']=1; COL.append([a,-.2,b,-.12])
    q=quad([(10.75,-.16,2.4),(12.7,-.16,2.4),(12.7,-.16,3.3),(10.75,-.16,3.3)],'glass',lm='N'); q['glass']=1
    W(x0-.1,0,x0,8.2,m='wall'); W(x0,8.2,10.2,8.3); W(10.1,8.3,10.2,14.58); W(x1,0,x1+.1,14.58,ops=[(y-.5,y+.5,0,2.15) for y in LY]); 
    wall(10.1,14.58,10.63,14.63,m='wall',z1=HF)   # qonşu vitrinin qarşısına çıxmasın
    for d0,d1,m in((0,.2,'wall'),(.2,.35,'facade')): wall(10.63,14.58+d0,x1+.1,14.58+d1,m=m,z1=HF,ops=[(11.2,15.5,.45,3.2)])
    window('x',14.755,11.2,15.5,.45,3.2,.35,1,5,trans=.7); WINS.append(['x',-.17,7.35,16.05,.05,3.25,-1])
    floor(x0,0,x1,8.2,'marble_floor'); floor(10.2,8.2,x1,14.58,'marble_floor'); ceil(x0,0,x1,8.2,HF); ceil(10.2,8.2,x1,14.58,HF); floor(7.3,-.35,16.1,0,'marble_black',.001)
    for y in LY: floor(LX,y-.5,LX+.12,y+.5,'steel',.001)
    liftleaf()
    # qərb divarı: mərmər + taxta reykalar; şərq: mərmər
    box(x0,0,0,x0+.03,8.2,HF-.0,'marble_wall',0); 
    W(x1-.03,0,x1,14.58,m='marble_wall',ops=[(y-.5,y+.5,0,2.15) for y in LY],col=False); liftdoors(HF,f=.046)
    box(x0+.03,8.12,0,10.2,8.2,HF,'black_metal',0)
    for i in range(27): x=x0+.05+i*.122; box(x,8.06,.0,x+.07,8.12,HF-.15,'walnut',.004,rot=True)
    box(10.2,8.3,0,10.23,14.58,HF,'marble_wall',0)
    box(10.17,8.06,0,10.23,8.31,HF,'walnut',.004,rot=True)
    # resepsiya
    box(7.7,6.0,0,10.0,6.12,1.08,'marble_black',.006); box(7.7,6.12,0,7.82,6.9,1.08,'marble_black',.006); box(9.88,6.12,0,10.0,6.9,1.08,'marble_black',.006); box(7.66,5.96,1.08,10.04,6.36,1.12,'marble_wall',.006); box(7.82,6.3,.70,9.88,6.9,.74,'walnut',.004,rot=True); box(7.72,5.985,.06,9.98,6.0,.075,'led',0,lm='N'); lamp('AREA',8.85,5.95,.1,8,size=2.2,size2=.05,rot=(-1.2,0,0)); blk(7.66,5.9,10.04,6.95)
    for i in range(16): box(7.78+i*.139,5.978,.1,7.84+i*.139,6.0,1.05,'walnut',.003,rot=True)
    with grp() as g: box(-.27,-.012,.12,.27,.012,.46,'black_glass',.004); box(-.03,.0,.0,.03,.03,.14,'black_metal'); box(-.12,-.08,0,.12,.08,.01,'black_metal')
    g.put(x=8.7,y=6.5,z=.74,rz=pi+.15); ph('ceramic_vase_01',9.7,6.15,1.12,tris=1500); chair('dark_fabric').put(x=8.8,y=7.35)
    # oturma guşəsi
    rug(3.4,2.6).put(x=9.1,y=2.6); sofa(2.3,.95,seed=12).put(x=7.45,y=2.6,rz=W_); blk(6.9,1.45,7.95,3.75); ph('mid_century_lounge_chair',10.15,1.75,0,-.35-pi/2,s=.85,tris=6000); ph('mid_century_lounge_chair',10.15,3.45,0,-pi/2+.35,s=.85,tris=6000); blk(9.7,1.3,10.6,2.2); blk(9.7,3,10.6,3.9); ph('coffee_table_round_01',8.85,2.6,0,0,s=.8,tris=3000); blk(8.4,2.15,9.3,3.05); ph('potted_plant_04',8.85,2.65,.39,tris=2500); books(9.05,2.45,.39,.5,3,8)
    frame(1.6,.85,'art3').put(x=x0+.032,y=2.6,z=2.0,rz=W_)
    # poçt qutuları
    for i in range(7):
        for j in range(6): a=10.9+i*.0; box(10.231,9.0+i*.36,.75+j*.17,10.25,9.35+i*.36,.915+j*.17,'steel' ,.002); box(10.25,9.03+i*.36,.875+j*.17,10.252,9.2+i*.36,.885+j*.17,'black_metal',lm='P')
    box(10.23,8.97,.70,10.247,11.55,1.80,'black_metal',0)
    table(1.4,.4,top='marble_black').put(x=10.5,y=13.0,rz=pi/2); blk(10.2,12.2,10.75,13.8); ph('ceramic_vase_02',10.48,12.7,.75,s=1.1,tris=1500); ph('ceramic_vase_03',10.48,13.2,.75,s=1.0,tris=1500)
    for x,y,h,k in((7.35,.6,2.3,3),(16.05,.6,2.3,3),(7.35,5.1,1.8,3),(15.9,14.1,2.0,3),(10.7,14.15,1.7,1)): plant(x,y,h,k,pr=.26,ph_h=.5,rz=x,tris=10000); blk(x-.25,y-.25,x+.25,y+.25)
    # tavan: asma panellər və işıqlar
    for y in(1.6,3.2,4.8,6.4): 
        o=box(11.05,y-.03,HF-.02,x1-.55,y+.03,HF-.001,'led',0,lm='N'); o['ceil']=1; lamp('AREA',(11.05+x1-.55)/2,y,HF-.03,34,size=4.9,size2=.06)
    for y in(9.45,11.35,13.25): o=box(11.2,y-.03,HF-.02,x1-.55,y+.03,HF-.001,'led',0,lm='N'); o['ceil']=1; lamp('AREA',13.6,y,HF-.03,30,size=4.7,size2=.06)
    # üzük çilçıraqlar
    for r,z,cx,cy in((.85,2.75,9.0,2.6),(.6,3.05,9.0,2.6),(.38,3.3,9.0,2.6)):
        for m,r0,r1,z0,z1,l in(('brass',r-.02,r+.02,z,z+.045,'L'),('led',r-.016,r+.016,z-.004,z-.001,'N')):
            o=grid(72,5,lambda u,v,r0=r0,r1=r1,z0=z0,z1=z1:(lambda a,p:(cx+p[0]*math.cos(a),cy+p[0]*math.sin(a),p[1]))(-u*2*pi,[(r0,z0),(r1,z0),(r1,z1),(r0,z1),(r0,z0)][round(v*4)]),m,closed=True,lm='P' if l=='L' else 'N',sm=30); o['ceil']=1
        for k in range(3): a=k*2*pi/3+r; tube([(cx+r*math.cos(a),cy+r*math.sin(a),z+.04),(cx,cy,HF-.02)],.0018,'black_metal',4)
        lamp('POINT',cx,cy,z-.12,30*r,size=.35)
    for x,y in((7.5,1.2),(7.5,4.0),(8.2,7.4),(9.5,7.4),(7.6,5.8)): downlight(x,y,16,HF,r=.055)
    lamp('AREA',8.5,7.95,HF-.1,16,size=3.2,size2=.08,rot=(-.35,0,0)); o=box(x0+.05,7.9,HF-.03,10.1,7.94,HF-.001,'led',0,lm='N'); o['ceil']=1
    ph('security_camera_01',16.2,8.6,HF-.35,-2.2,s=.6,tris=800)
    box(12.0-.9,.05,.0,12.0+.65,1.35,.012,'rubber',.004)
    return dict(cams=[((13.8,.8,1.6),(8.6,6.2,1.4),16),((15.6,7.2,1.6),(8.0,1.8,1.3),16),((10.8,7.4,1.6),(16.0,13.4,1.5),16),((11.7,-3.2,1.7),(11.7,6,1.7),18)],entry=[11.7,1.2,0],rooms=[['foyer',x0,0,x1,8.2],['foyer',10.2,8.2,x1,14.58]],H=HF)
def Lift():
    """kabinə: x 0..1.6 (qapı x=0), y -0.8..0.8"""
    h=2.3; box(1.6,-.8,0,1.63,.8,h,'steel',0); box(0,-.83,0,1.6,-.8,h,'walnut',0); box(0,.8,0,1.6,.83,h,'walnut',0); floor(0,-.8,1.6,.8,'marble_black'); o=ceil(0,-.8,1.6,.8,h,'steel'); box(1.585,-.72,.95,1.6,.72,h-.12,'mirror',.002)
    box(-.03,-.8,0,.02,-.5,h,'steel',0); box(-.03,.5,0,.02,.8,h,'steel',0); box(-.03,-.5,2.15,.02,.5,h,'steel',0); tube([(1.55,-.6,.9),(1.55,.6,.9)],.018,'chrome'); tube([(.3,-.76,.9),(1.4,-.76,.9)],.018,'chrome')
    box(.12,.785,.85,.34,.8,1.75,'black_glass',.004)
    for i in range(20): lathe([(0,0),(.014,0),(.013,.004),(0,.005)],0,0,0,'chrome',14).data.transform(Matrix.Translation((.17+(i%3)*.06,.785,.95+(i//3)*.075))@Matrix.Rotation(pi/2,4,'X'))
    for x in(.45,1.15): o=box(x-.05,-.6,h-.012,x+.05,.6,h-.002,'led',0,lm='N'); lamp('AREA',x,0,h-.03,13,size=.1,size2=1.2)
    return dict(cams=[((.15,.3,1.6),(1.5,-.3,1.1),12)],entry=[.8,0,0],rooms=[],H=h)
SC={'A':A,'B':B,'C':C,'S':S,'E':Eh,'F':Foy,'X':Lift}
