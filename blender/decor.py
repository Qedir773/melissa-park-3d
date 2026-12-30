# Canlı və incə detallar: kondisioner, polad rakovina, divar saatı, asılqan, ayaqqabılar, qabqurudan, dəsmal, pult
from bath import *
import furn
def extr(P,x0,x1,m,bev=.0,sm=35,lm='P',cap=True,name='g'):
    """YZ profilinin X boyu uzadılması; P=[(y,z)] saat əqrəbinin əksinə (+X-dən baxanda)"""
    bm=bmesh.new(); a=[bm.verts.new((x0,y,z)) for y,z in P]; b=[bm.verts.new((x1,y,z)) for y,z in P]; n=len(P)
    for i in range(n): j=(i+1)%n; bm.faces.new((a[i],b[i],b[j],a[j]))
    if cap: bm.faces.new(a); bm.faces.new(b[::-1])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if bev: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if abs(e.verts[0].co.x-e.verts[1].co.x)<1e-6],offset=bev,segments=2,profile=.5,affect='EDGES',clamp_overlap=True)
    return bmobj(bm,name,m,lm,sm=sm)
def arc(cx,cz,r,a0,a1,n=6): return [(cx+r*math.cos(a0+(a1-a0)*i/n),cz+r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]
def oval(a,p): return math.copysign(abs(a)**p,a)
NAC=[0]
def ac(w=.86):
    """split kondisionerin daxili bloku: qabarıq panel, hava yarığı, açılan pərdə (hissə lv), içəridə qanadlar, üst barmaqlıq. Arxası y=0, üz -Y"""
    k=NAC[0]; NAC[0]+=1; a,b=-w/2,w/2; h=.295; d=.205
    with grp() as g:
        # arxa gövdə: üstdə hava girişi, altda çıxış yuvası
        B=[(0,h-.004),(0,.012),(-.05,.0),(-.082,.002),(-.098,.028),(-.150,.062),(-d+.018,.080),(-d+.010,h-.030)]+arc(-d+.040,h-.032,.030,pi,pi/2,5)+[(-.03,h-.001)]
        extr(B,a+.006,b-.006,'acryl',.004)
        # qabarıq ön panel: 3 mm irəli, yan kənarları yumru
        F=[(-d+.022,h-.006)]+[(-d+.034-.046*math.sin(t*pi/2)**.8-.004*math.sin(t*pi),h-.006-(h-.082)*t) for t in[i/12 for i in range(13)]]
        F=[(y-.002,z) for y,z in F]; F+=[(F[-1][0]+.010,F[-1][1]-.004),(-d+.040,F[-1][1]+.004),(-d+.040,h-.012)]
        extr(F,a,b,'acryl',.007)
        for s in(-1,1): extr([(-.004,.016),(-.050,.004),(-.080,.006),(-.100,.034),(-.150,.068),(-d+.020,.086),(-d+.024,h-.032),(-.150,h-.006),(-.004,h-.006)],s*(w/2-.007),s*(w/2+.001),'plastic_white',.003)
        # üst barmaqlıq
        for i in range(9): y=-.030-i*.0155; rbox(a+.03,y-.0025,h-.001,b-.03,y+.0025,h+.0035,'plastic_white',0)
        for i in range(7): x=a+.03+i*(w-.06)/6; rbox(x-.003,-.158,h-.001,x+.003,-.026,h+.002,'plastic_white',0)
        # çıxış yuvası: tünd daxil, barabanın qabırğaları, şaquli qanadlar
        extr([(-.146,.066),(-.100,.031),(-.084,.0045),(-.080,.030),(-.092,.062),(-.120,.082)],a+.050,b-.050,'plast_black',0)
        for i in range(14): x=a+.085+i*(w-.17)/13; q=extr([(-.138,.0585),(-.106,.0300),(-.098,.042),(-.126,.069)],x-.0009,x+.0009,'plast_black',0)
        extr([(-.092,.0225),(-.0965,.0290),(-.0935,.0300),(-.0895,.0235)],a+.052,b-.052,'plastic_white',0)
        # nazik dərzlər, LED yeri, möhür
        rbox(a+.004,-d+.004,.0835,b-.004,-d+.012,.0855,'plast_black',0)
        for i in range(5): rbox(b-.075+i*.006,-d-.0145,.1005,b-.072+i*.006,-d-.0136,.1035,'plast_black',0)
        rbox(a+.05,-d-.0142,.112,a+.112,-d-.0136,.1205,'plast_teal',0)
        # drenaj/mis boru üçün örtük: gövdədən divara
        fx('ac:%d'%k,(b-.185,-d-.0160,.118),(.090,0,0),(0,0,.052)); fx('acv',(a+.048,-.150,.0665),(w-.096,0,0),(0,-.0,1.))
        with grp() as lv:   # qapaq: üst kənarından fırlanır
            extr([(-.1515,.0650),(-.1535,.0610),(-.1330,.0430),(-.1130,.0270),(-.1005,.0200),(-.0975,.0215),(-.1100,.0300),(-.1300,.0470),(-.1490,.0650)],a+.047,b-.047,'acryl',.001,sm=60)
            for s in(-1,1): rbox(s*(w/2-.050)-.002,-.150,.0605,s*(w/2-.050)+.002,-.138,.0665,'plastic_white',0)
        for o in lv.objs: o['part']='lv:%d'%k
    return g
# ---------- mətbəx rakovinası
def sink_(cx,cy,W,D,zt):
    """paslanmayan polad rakovina: yumru künclər, kənar flanş, daşma dəliyi, süzgəc, qövs kran"""
    P=[(1.064,.0),(1.066,.0022),(1.050,.0032),(1.008,.0024),(.985,-.002),(.970,-.012),(.955,-.10),(.940,-.150),(.900,-.176),(.80,-.186),(.45,-.189),(.16,-.192),(.125,-.194)]
    def f(u,v):
        k=round(v*(len(P)-1)); r,h=P[k]; a=u*2*pi; e=.16 if r>.5 else .16+.84*(.5-r)/.5; q=lambda t:oval(t,e if e<1 else 1); c,s=math.cos(a),math.sin(a); m=max(abs(q(c)),abs(q(s)),1e-6)
        x,y=q(c),q(s); pw=30 if r>1 else 12 if r>.98 else 7; L=(abs(x)**pw+abs(y)**pw)**(1/pw) if r>.5 else 1.; x,y=(x/L,y/L); x=max(-1,min(1,x)); y=max(-1,min(1,y))
        return (cx+x*(W/2-(1-r)*min(W,D)*.5),cy+y*(D/2-(1-r)*min(W,D)*.5),zt+h) if r>.5 else (cx+x*r*D*.62,cy+y*r*D*.62,zt+h)
    grid(64,len(P),f,'steel',closed=True,sm=40,uvs=(1.2,.4))['nf']=1
    lathe([(.045,-.1925),(.045,-.1895),(.040,-.1875),(.034,-.1895),(.032,-.1925),(0,-.1935)],cx,cy,zt,'chrome',30)
    for i in range(6): a=i*pi/3; cyl(cx+.018*math.cos(a),cy+.018*math.sin(a),zt-.1935,zt-.1925,.0042,'plast_black',10)
    xl([(0,0),(.013,0),(.014,.002),(.009,.0035),(0,.001)],cx,cy+D/2-.020,zt-.045,'chrome',18)
    # qövs kran: gövdə, linglə qarışdırıcı, çıxarılan başlıq
    fy=cy+D/2+.055; lathe([(0,0),(.027,0),(.027,.005),(.0225,.008),(.0215,.115),(.0235,.120),(.0235,.150),(.0190,.156),(.0135,.160),(.0125,.185)],cx,fy,zt,'chrome',30)
    pathtube([(cx,fy,zt+.180),(cx,fy,zt+.300),(cx,fy-.018,zt+.372),(cx,fy-.070,zt+.415),(cx,fy-.135,zt+.405),(cx,fy-.180,zt+.350),(cx,fy-.192,zt+.290)],.0115,'chrome',16,56)
    lathe([(.0125,.050),(.0150,.046),(.0165,.004),(.0150,.0),(.0105,.0),(.0100,.006),(0,.006)],cx,fy-.1945,zt+.245,'chrome',24)
    xl([(0,0),(.0125,0),(.0125,.026),(.010,.030),(0,.030)],cx+.020,fy,zt+.135,'chrome',20,'+x')
    with grp() as lv: rbox(-.004,-.006,0,.004,.006,.095,'chrome',.003)
    lv.put(x=cx+.046,y=fy,z=zt+.135,ry=.55); fx('tap',(cx,fy-.1945,zt+.246),(.0095,0,0),(0,0,-.430))
    # maye sabun, süngər, qab-qacaq qurudan
    lathe([(0,0),(.030,0),(.032,.004),(.032,.105),(.026,.120),(.011,.126),(.011,.138),(0,.138)],cx-.31,cy+D/2+.050,zt,'plast_amber',28); lathe([(.0045,.138),(.0045,.165),(.010,.167),(.010,.175),(0,.176)],cx-.31,cy+D/2+.050,zt,'plast_black',16); rbox(cx-.314,cy+D/2+.005,zt+.167,cx-.306,cy+D/2+.050,zt+.174,'plast_black',.002)
    rbox(cx-.255,cy+D/2+.030,zt,cx-.165,cy+D/2+.088,zt+.028,'play_yel',.006); rbox(cx-.255,cy+D/2+.030,zt+.028,cx-.165,cy+D/2+.088,zt+.036,'plast_teal',.003)
furn.SINK[0]=sink_
def rack(w=.40,d=.30):
    """qabqurudan: məftil çərçivə, boşqablar, stəkanlar"""
    with grp() as g:
        rbox(-w/2-.01,-d/2-.01,0,w/2+.01,d/2+.01,.012,'plastic_white',.006)
        for z in(.030,.085): pathtube([(-w/2,-d/2,z),(w/2,-d/2,z),(w/2,d/2,z),(-w/2,d/2,z),(-w/2,-d/2,z)],.0032,'chrome',6,80) if 0 else [tube([(a,b,z),(c,e,z)],.0032,'chrome',6) for a,b,c,e in((-w/2,-d/2,w/2,-d/2),(w/2,-d/2,w/2,d/2),(w/2,d/2,-w/2,d/2),(-w/2,d/2,-w/2,-d/2))]
        for i in range(11): x=-w/2+.03+i*(w-.06)/10; tube([(x,-d/2,.085),(x,-d/2+.02,.030),(x,d/2-.02,.030),(x,d/2,.085)],.0022,'chrome',5)
        for i in range(5):
            with grp() as p: xl([(0,0),(.055,0),(.075,.006),(.108,.016),(.110,.0185),(.076,.0095),(0,.0045)],0,0,0,'ceramic',36,'+x')
            p.put(x=-w/2+.052+i*.036,y=.01,z=.138,ry=-.16)
        for i in range(2): lathe([(0,.095),(.030,.095),(.034,.090),(.037,.004),(.035,.0),(.032,.004),(.029,.086),(0,.088)],w/2-.075,-.07+i*.10,.034,'ceramic',26)
    return g
def oventowel(w=.34,h=.46):
    with grp() as g: grid(16,12,lambda u,v:(-w/2+w*u+.004*math.sin(v*5+u*9),-.010-.006*math.sin(u*pi*3)*(1-v)*.8,-h*(1-v)),'towel_g',thick=.006,uvs=(w,h),name='cloth',lm='P'); grid(16,6,lambda u,v:(-w/2+w*u,.010,-h*.42*(1-v)),'towel_g',thick=.006,uvs=(w,.2),name='cloth',lm='P'); grid(16,7,lambda u,v:(-w/2+w*u,-.010*math.cos(v*pi),.0095*math.sin(v*pi)),'towel_g',thick=.006,uvs=(w,.03),name='cloth',lm='P')
    return g
def wclock(r=.155,m='black_metal',face='plastic_white'):
    """divar saatı: halqa, siferblat, bölgülər; əqrəbləri tətbiq fırladır. Arxası y=0, üz -Y"""
    with grp() as g:
        xl([(r-.012,.006),(r-.010,.030),(r-.004,.036),(r,.034),(r+.002,.026),(r,.0)],0,0,0,m,56); xl([(r-.011,.012),(0,.012)],0,0,0,face,56)
        for i in range(60):
            a=i*pi/30; L=.020 if i%15==0 else .014 if i%5==0 else .005; t=.0030 if i%15==0 else .0020 if i%5==0 else .0007
            with grp() as q: rbox(-t,-.0135,r-.022-L,t,-.0118,r-.022,'plast_black',0)
            q.put(ry=a)
        fx('clk',(0,-.0150,0),(r-.026,0,0),(0,0,r-.026))
    return g
def shoe(m='plast_black',sole='plastic_white',s=1):
    """idman ayaqqabısı: uzunluğu 28 sm, burnu -Y"""
    with grp() as g:
        L=.285
        def prof(t): w=.040+.012*math.sin(min(1,t*1.5)*pi/2)-.0*t; w=(.036+.015*math.sin(pi*min(1,max(0,(1-t)*1.25))**.8)) ; return w*(1-max(0,(t-.0))*0)*(math.sqrt(max(0,1-((abs(t-.5)*2)**7))))
        def sol(u,v): a=u*2*pi; t=.5+.5*math.cos(a); y=L/2-L*(1-t); w=prof(1-t); x=w*(1 if math.sin(a)>0 else -1)*(1 if abs(math.sin(a))>.02 else 0); return (x*(1+.03*math.sin(v*pi)),y,.026*v)
        grid(40,4,sol,sole,closed=True,sm=50)
        def up(u,v):
            a=u*2*pi; t=.5+.5*math.cos(a); y=L/2-L*(1-t); w=prof(1-t)*.97; sx=(1 if math.sin(a)>0 else -1)*(1 if abs(math.sin(a))>.02 else 0); H_=.052+.050*max(0,min(1,(t-.30)/.35)); k=v; x=sx*w*(1-.62*k**2.2); y2=y*(1-.10*k)+(.018*k if t<.5 else -.004*k); return (x,y2,.024+H_*math.sin(k*pi/2))
        grid(40,8,up,m,closed=True,sm=60)
        for i in range(4): y=-.012+i*.022; tube([(-.020,y,.083+i*.0075),(0,y-.004,.090+i*.0075),(.020,y,.083+i*.0075)],.0022,sole,5)
    place(g.objs,s=s); return g
def shoes(x,y,rz=0,m='plast_black',s=1,gap=.115):
    for q in(-1,1): shoe(m,'plastic_white' if m!='book1' else 'book2',s).put(x=x+math.cos(rz)*q*gap/2,y=y+math.sin(rz)*q*gap/2,rz=rz+q*.05)
def doormat(w=.75,d=.45):
    with grp() as g: box(-w/2,-d/2,.001,w/2,d/2,.012,'dark_fabric',.004,lm='P',name='g'); [box(-w/2+.05,-d/2+.05+i*.05,.0118,w/2-.05,-d/2+.062+i*.05,.0135,'cream',.001,lm='P',name='g') for i in range(int((d-.08)/.05))]
    return g
def hooks(n=4,w=.62,coat=1):
    """divar asılqanı: taxta lövhə, metal qarmaqlar, palto, şərf və çanta. Arxası y=0"""
    with grp() as g:
        box(-w/2,-.018,1.66,w/2,0,1.76,'oak',.004,lm='P',name='g',rot=True); X=[-w/2+.08+i*(w-.16)/(n-1) for i in range(n)]
        for x in X: xl([(0,0),(.013,0),(.013,.004),(0,.005)],x,-.018,1.715,'black_metal',16); pathtube([(x,-.020,1.715),(x,-.055,1.700),(x,-.075,1.715),(x,-.082,1.740)],.0042,'black_metal',8,18); xl([(0,-.004),(.0065,-.003),(.0065,.003),(0,.004)],x,-.083,1.742,'black_metal',12)
        if coat:
            def cl(cx,wt,wb,h,m,seed,dy=.055):
                r=random.Random(seed); p1,p2=r.uniform(0,6),r.uniform(0,6)
                def f(u,v):
                    a=u*2*pi; k=1-v; w_=(wt+(wb-wt)*min(1,k*1.4))/2; sh=max(0,1-k*7); x=math.cos(-a)*w_*(1-.86*sh**1.3); y=-.012-dy*(1-.75*sh)*(.5+.5*math.sin(a))-.010*math.sin(x*38+p1+k*2)*min(1,k*3)*(math.sin(a)>.1); z=1.715-h*k+.012*math.sin(x*21+p2)*(k>.95); return (cx+x+.010*math.sin(k*4+p1),min(-.004,y),z)
                grid(56,18,f,m,closed=True,sm=75,uvs=(w_u(wb),h),lm='P',name='cloth')
            cl(X[0],.30,.46,.98,'dark_fabric',3,.105); cl(X[1]+.10,.26,.38,.74,'accent',7,.085)
            # şərf
            for s,hh in((-1,.70),(1,.56)): grid(8,14,lambda u,v:(X[3]+s*.032-.034+.068*u,-.035-.020*(s>0)-.006*math.sin(u*7+v*5),1.728-hh*(1-v)),'towel_g',thick=.010,uvs=(.07,hh),name='cloth',lm='P')
        else:
            with grp() as bag: grid(28,10,lambda u,v:(math.cos(-u*2*pi)*(.14+.02*(1-v)),-.055+math.sin(-u*2*pi)*(.042+.012*(1-v)),1.12+.30*v),'cream',closed=True,sm=60,uvs=(.8,.3),name='cloth',lm='P'); pathtube([(-.09,-.055,1.41),(-.07,-.055,1.60),(0,-.058,1.712),(.07,-.055,1.60),(.09,-.055,1.41)],.0065,'cream',8,30)
            bag.put(x=X[1])
    return g
def w_u(w): return w*2.2
def umbrella(x,y,m='book2'):
    lathe([(0,0),(.085,0),(.088,.004),(.092,.42),(.086,.42),(.080,.010),(0,.010)],x,y,0,'black_metal',30); lathe([(.004,.05),(.010,.10),(.030,.45),(.036,.62),(.022,.70),(.007,.74),(.006,.80),(0,.80)],x+.02,y,0,m,16); pathtube([(x+.02,y,.78),(x+.02,y,.88),(x+.045,y,.915),(x+.07,y,.89),(x+.07,y,.86)],.0075,'walnut',8,24)
def remote(x,y,z,rz=0):
    with grp() as g: rbox(-.021,-.080,0,.021,.080,.017,'plast_black',.005); [rbox(-.013+i*.010,-.05+j*.015,.0165,-.007+i*.010,-.043+j*.015,.0182,'pot',.0) for i in range(3) for j in range(6)]; rbox(-.006,.055,.0165,.006,.064,.0185,'play_red',0)
    return g.put(x=x,y=y,z=z,rz=rz)
def mug(x,y,z,m='ceramic',rz=0):
    lathe([(0,0),(.034,0),(.039,.004),(.040,.090),(.0385,.092),(.0365,.088),(.035,.008),(0,.008)],x,y,z,m,28); lathe([(.0358,.070),(0,.070)],x,y,z,'soil',22); c,s=math.cos(rz),math.sin(rz); pathtube([(x+c*.038,y+s*.038,z+.075),(x+c*.064,y+s*.064,z+.070),(x+c*.066,y+s*.066,z+.040),(x+c*.038,y+s*.038,z+.022)],.0050,m,8,20)
def magazine(x,y,z,rz=0,m='art2'):
    with grp() as g:
        box(-.105,-.145,0,.105,.145,.006,'plastic_white',.001,lm='P',name='g'); o=quad([(-.105,-.145,.0066),(.105,-.145,.0066),(.105,.145,.0066),(-.105,.145,.0066)],m,lm='P',name='g')
        for l,uv in zip(range(4),((0,0),(1,0),(1,1),(0,1))): o.data.uv_layers['uv0'].data[l].uv=uv
    return g.put(x=x,y=y,z=z,rz=rz)
def dryer(w=1.05,d=.52,h=.98):
    """eyvanda qatlanan paltar qurudan və üstündə dəsmallar"""
    with grp() as g:
        for s in(-1,1): tube([(s*w/2,-d/2,.02),(s*w/2,d/2*.75,h)],.008,'plastic_white',8); tube([(s*w/2,d/2,.02),(s*w/2,-d/2*.75,h)],.008,'plastic_white',8); tube([(s*w/2,-d/2*.75-.12,h),(s*w/2,d/2*.75+.12,h)],.008,'plastic_white',8)
        for i in range(9): y=-d/2*.75-.12+i*(d*.75+.24)/8; tube([(-w/2,y,h),(w/2,y,h)],.0032,'steel',6)
        for y,x0,ww,hh,m in((-.30,-.46,.40,.46,'towel_w'),(-.05,-.10,.52,.52,'towel_g'),(.19,-.44,.36,.38,'linen')):
            for s in(-1,1): grid(14,9,lambda u,v:(x0+ww*u,y+s*(.007+.004*math.sin(u*11+v*3)*(1-v)),h+.004-hh*(1 if s<0 else .82)*(1-v)),m,thick=.005,uvs=(ww,hh),name='cloth',lm='P')
            grid(14,4,lambda u,v:(x0+ww*u,y-.007*math.cos(v*pi),h+.004+.005*math.sin(v*pi)),m,thick=.005,uvs=(ww,.02),name='cloth',lm='P')
    return g
def slippers(x,y,rz=0,m='accent'):
    for q in(-1,1):
        with grp() as g:
            grid(24,3,lambda u,v:(math.cos(-u*2*pi)*.046*(1 if math.sin(-u*2*pi)<0 else .9),math.sin(-u*2*pi)*.135,.004+.020*v),'dark_fabric',closed=True,sm=40,name='g',lm='P'); grid(24,2,lambda u,v:(math.cos(-u*2*pi)*.046*(1 if math.sin(-u*2*pi)<0 else .9)*(1-v),math.sin(-u*2*pi)*.135*(1-v),.024),'linen',closed=True,sm=40,name='g',lm='P'); grid(14,8,lambda u,v:(-.047+.094*u,-.115+.125*v,.022+.045*math.sin(u*pi)**.7*(.45+.55*v)),m,thick=.006,sm=60,name='cloth',lm='P')
        g.put(x=x+math.cos(rz)*q*.062,y=y+math.sin(rz)*q*.062,rz=rz+q*.09)
def door_stop(x,y): lathe([(0,0),(.020,0),(.021,.004),(.019,.030),(.012,.036),(0,.037)],x,y,0,'steel',20)
