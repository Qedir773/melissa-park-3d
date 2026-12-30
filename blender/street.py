# Küçə avadanlığı: nişan, lyuk, su barmaqlığı, sürət yastığı, konteyner, zibil qutusu, dirəkcik, gül qabı
from bath import *
def sgnq(w,h,z,y,i,m='signs',back=False):
    """nişan lövhəsi: atlas xanası i (4x2); üz -Y"""
    P=[(-w/2,y,z-h/2),(w/2,y,z-h/2),(w/2,y,z+h/2),(-w/2,y,z+h/2)]; P=P[::-1] if back else P; o=quad(P,m,lm='P',name='g'); u0,v0=(i%4)/4,(i//4)/2; e=.002
    # flipY=false: v aşağıdan yuxarı ölçülür, atlas isə yuxarıdan; pack 1-v edir
    U=[(u0+e,1-(v0+.5-e)),(u0+.25-e,1-(v0+.5-e)),(u0+.25-e,1-(v0+e)),(u0+e,1-(v0+e))]; U=U[::-1] if back else U
    for l,uv in zip(range(4),U): o.data.uv_layers['uv0'].data[l].uv=uv
    return o
def sign(L,h=2.25):
    """dirək + lövhələr (atlas nömrələri aşağıdan yuxarı); üz -Y"""
    with grp() as g:
        top=h+.70*len(L); lathe([(.045,0),(.045,.012),(.030,.02),(.030,top),(0,top+.004)],0,0,0,'zinc',14); cyl(0,0,0,.05,.12,'curb',18)
        for k,i in enumerate(L):
            z=h+.33+k*.68; sgnq(.62,.62,z,-.040,i); sgnq(.62,.62,z,-.036,i,back=True); [box(-.20,-.036,z+q-.012,.20,-.028,z+q+.012,'zinc',0,lm='P') for q in(-.16,.16)]
    return g
def manhole(r=.33):
    """dəmir lyuk: həlqə, relyefli qapaq"""
    with grp() as g:
        lathe([(r+.10,.0),(r+.10,.004),(r+.012,.007),(r+.010,.001)],0,0,0,'curb',36); lathe([(r+.008,.001),(r+.008,.007),(r-.022,.0075),(r-.026,.003),(0,.003)],0,0,0,'drain',36)
        for i in range(-4,5):
            for j in range(-4,5):
                x,y=i*.062+(j%2)*.031,j*.056
                if x*x+y*y<(r-.055)**2: box(x-.020,y-.006,.0025,x+.020,y+.006,.0068,'drain',0,lm='P',rot=0)
    return g
def drain():
    """bordür yanı su barmaqlığı .62 x .36"""
    with grp() as g:
        box(-.31,-.18,0,.31,-.155,.008,'drain',0,lm='P'); box(-.31,.155,0,.31,.18,.008,'drain',0,lm='P'); box(-.31,-.155,0,-.285,.155,.008,'drain',0,lm='P'); box(.285,-.155,0,.31,.155,.008,'drain',0,lm='P'); quad([(-.285,-.155,.0015),(.285,-.155,.0015),(.285,.155,.0015),(-.285,.155,.0015)],'black_glass',lm='P',name='g')
        for i in range(11): x=-.252+i*.0504; box(x-.010,-.155,.002,x+.010,.155,.0075,'drain',0,lm='P')
    return g
def bump(w,seg=.5):
    """rezin sürət yastığı: Y boyu w, sarı-qara seqmentlər"""
    with grp() as g:
        n=max(1,round(w/seg)); k=w/n
        for i in range(n):
            y0=-w/2+i*k; m=('rubber_k','rubber_y')[i%2]; grid(9,2,lambda u,v,y0=y0:((u-.5)*.40,y0+.003+(k-.006)*v,.002+.052*math.sin(pi*u)**.75),m,lm='P',sm=40)
            for x in(-.12,.12): lathe([(.016,0),(.014,.004),(0,.0045)],x,y0+k/2,.040,'zinc',8)
    return g
def container(m,w=1.36,d=.86):
    """1100 litrlik plastik konteyner, qapaqlı, təkərli"""
    with grp() as g:
        def shell(u,v):
            P=[(.80,.18),(.82,.185),(.95,.78),(.965,.80),(1.,.80),(1.,.90),(.97,.905)]; k=round(v*6); s,z=P[k]; a=u*2*pi; c,q=math.cos(-a),math.sin(-a); e=.14; f=lambda t:math.copysign(abs(t)**e,t); return(f(c)*w/2*s,f(q)*d/2*s,z*1.1)
        grid(40,7,shell,m,closed=True,lm='P',sm=35); quad([(-w*.4,-d*.4,.198),(-w*.4,d*.4,.198),(w*.4,d*.4,.198),(w*.4,-d*.4,.198)],m,lm='P',name='g')
        grid(9,11,lambda u,v:((u-.5)*w*1.02,(v-.5)*d*1.04,1.00+.20*math.cos((v-.5)*pi)**.7*(1 if 0<u<1 else .999)),m,lm='P',thick=.014,sm=50)
        for s in(-1,1): quad([(s*w*.505,-d*.51,1.0),(s*w*.505,d*.51,1.0),(s*w*.505,d*.3,1.12),(s*w*.505,0,1.19),(s*w*.505,-d*.3,1.12)][::s],m,lm='P',name='g'); tube([(s*w*.50,-.12,.80),(s*w*.56,-.12,.80),(s*w*.56,.12,.80),(s*w*.50,.12,.80)],.014,'zinc',8)
        for i in range(5): x=-w*.36+i*w*.18; box(x-.012,-d*.488,.28,x+.012,-d*.40,.84,m,.004,lm='P',name='g')
        for x in(-.42,.42):
            for y in(-.28,.28): xl([(0,0),(.09,0),(.10,.008),(.10,.042),(.09,.05),(0,.05)],x-.025,y,.10,'rubber_k',18,'+x'); box(x-.035,y-.03,.10,x+.035,y+.03,.205,'zinc',.004,lm='P',name='g')
    return g
def litter():
    """həyət zibil qutusu: polad çərçivə, taxta rəndə"""
    with grp() as g:
        lathe([(.17,.10),(.175,.12),(.175,.80),(.16,.80),(.155,.14),(0,.13)],0,0,0,'black_metal',22); lathe([(.215,.80),(.218,.815),(.215,.83),(.15,.83),(.15,.815)],0,0,0,'black_metal',22)
        for i in range(14):
            a=i/14*2*pi; o=box(-.0185,-.009,.09,.0185,.009,.79,'wood_ext',.003,lm='P',name='g',rot=True); o.data.transform(TR(.196*math.cos(a),.196*math.sin(a),0)@RZ(a+pi/2))
        cyl(0,0,0,.10,.04,'black_metal',12); lathe([(.12,0),(.12,.008),(0,.009)],0,0,0,'black_metal',18)
    return g
def bollard(h=.85):
    with grp() as g: lathe([(.075,0),(.075,.01),(.055,.018),(.055,h-.05),(.050,h-.012),(.03,h),(0,h+.004)],0,0,0,'black_metal',18); lathe([(.0565,h-.22),(.0565,h-.14)],0,0,0,'mark_w',18); lathe([(.060,h-.075),(.060,h-.065)],0,0,0,'zinc',18)
    return g
def planter(w=1.3,d=.5,h=.48,seed=0):
    """beton gül qabı + torpaq"""
    with grp() as g:
        t=.05
        for q in((-w/2,-d/2,w/2,-d/2+t),(-w/2,d/2-t,w/2,d/2),(-w/2,-d/2+t,-w/2+t,d/2-t),(w/2-t,-d/2+t,w/2,d/2-t)): box(q[0],q[1],.03,q[2],q[3],h,'stone_wall',.008,lm='P',name='g')
        box(-w/2+.03,-d/2+.03,0,w/2-.03,d/2-.03,.03,'drain',0,lm='P'); grid(12,6,lambda u,v:(-w/2+t+(w-2*t)*u,-d/2+t+(d-2*t)*v,h-.05+.025*noise.noise((u*5,v*3,seed*1.7))),'mulch',lm='P')
    return g
def recyc(g0,items):
    """eyni modelin çoxlu nüsxəsi: g0 siyahısını kopyalayıb yerləşdir"""
    base=[(o.name.split('.')[0],o.data.copy(),dict(lm=o['lm'],ph=o.get('ph'))) for o in g0]; import bpy
    for o in g0: OBJ.remove(o); bpy.data.objects.remove(o)
    for x,y,z,rz,s in items:
        L=[]
        for n,me,p in base:
            q=bpy.data.objects.new(n,me.copy()); bpy.context.scene.collection.objects.link(q); q['lm']=p['lm']; 
            if p['ph']: q['ph']=p['ph']
            OBJ.append(q); L.append(q)
        place(L,x,y,z,rz,s=s)
