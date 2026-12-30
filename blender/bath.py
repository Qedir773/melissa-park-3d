# Sanitar qovşaq avadanlığı (mərkəz döşəmədə, arxa +Y, üz -Y) və interyer detalları
from furn import *
RX=lambda a:Matrix.Rotation(a,4,'X'); RY=lambda a:Matrix.Rotation(a,4,'Y'); RZ=lambda a:Matrix.Rotation(a,4,'Z'); TR=lambda *p:Matrix.Translation(p)
def xl(prof,x,y,z,m,seg=28,to='-y',lm='P'):
    """istənilən oxa yönəlmiş fırlanma cismi: prof=[(r,h)], h oxu to istiqamətində"""
    o=lathe(prof,0,0,0,m,seg,lm); o.data.transform(TR(x,y,z)@{'-y':RX(pi/2),'+y':RX(-pi/2),'+x':RY(pi/2),'-x':RY(-pi/2),'-z':RX(pi),'+z':RX(0)}[to]); return o
def pathtube(P,r,m,seg=8,n=64,vs=1.):
    """hamar əyri boru (Catmull-Rom), uv uzunluq boyu metr"""
    P=[Vector(p) for p in P]; Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; pts=[]
    for k in range(n+1):
        t=k/n*(len(P)-1); i=min(int(t),len(P)-2); f=t-i; a,b,c,d=Q[i:i+4]; pts.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3))
    L=sum((pts[i+1]-pts[i]).length for i in range(n)); T=[(pts[min(i+1,n)]-pts[max(i-1,0)]).normalized() for i in range(n+1)]; u=Vector((0,0,1)) if abs(T[0].z)<.8 else Vector((1,0,0)); F=[]
    for t in T: u=(u-t*u.dot(t)).normalized(); F.append((u.copy(),t.cross(u)))
    return grid(seg+1,n+1,lambda a,v:tuple(pts[round(v*n)]+(F[round(v*n)][0]*math.cos(-a*2*pi)+F[round(v*n)][1]*math.sin(-a*2*pi))*r),m,uvs=(2*pi*r*vs,L*vs),sm=80,name='tube')
def rbox(x0,y0,z0,x1,y1,z1,m,b=.004,**k): return box(x0,y0,z0,x1,y1,z1,m,b,lm='P',name='g',seg=3,**k)
def rb2(x0,y0,z0,x1,y1,z1,m,b): return box(x0,y0,z0,x1,y1,z1,m,b,lm='P',name='g',seg=1 if b<.01 else 2)
def bottles(L,z=0):
    """L=[(x,y,növ)]: şampun, gel, sabunqabı"""
    for x,y,k in L:
        if k==0: lathe([(0,0),(.029,0),(.032,.004),(.032,.15),(.028,.165),(.013,.172),(.013,.18),(.015,.181),(.015,.20),(0,.202)],x,y,z,'plast_teal',20); lathe([(.0325,.045),(.0325,.125)],x,y,z,'paper',20)
        elif k==1: lathe([(0,0),(.026,0),(.028,.004),(.028,.12),(.024,.135),(.011,.142),(.011,.15),(0,.15)],x,y,z,'plast_amber',20); lathe([(.0125,.15),(.0125,.165),(.004,.166),(.004,.185),(0,.186)],x,y,z,'plast_black',12); rbox(x-.007,y-.035,z+.180,x+.007,y+.007,z+.189,'plast_black',.002); lathe([(.0285,.03),(.0285,.095)],x,y,z,'paper',20)
        elif k==2: lathe([(0,0),(.022,0),(.024,.003),(.021,.13),(.021,.155),(.0,.157)],x,y,z,'plastic_white',18)
        elif k==3: rbox(x-.034,y-.018,z,x+.034,y+.018,z+.14,'plastic_white',.012); rbox(x-.013,y-.010,z+.14,x+.013,y+.010,z+.165,'plast_teal',.004); rbox(x-.026,y-.0186,z+.035,x+.026,y-.0178,z+.11,'accent',.0)
def towel(w,h,m,y=0,z=0,back=None,seed=0,t=.007):
    """dirəkdən asılmış dəsmal: dirək (y,z), ön uzunluq h, arxa back"""
    back=back or h*.72; r=random.Random(seed); ph_=r.uniform(0,6); L=h+back+.05
    def f(u,v):
        s=v*L; x=(u-.5)*w; q=.004*math.sin(u*9+ph_)+.003*math.sin(u*21+ph_*2)
        if s<back: return(x*(1-.02*(back-s)),y+.017+q*(back-s)/back*1.5,z-back+s)
        if s<back+.05: a=(s-back)/.05*pi; return(x,y+.017*math.cos(a),z+.017*math.sin(a))
        d=s-back-.05; return(x*(1-.03*d),y-.017-abs(q)*d*3-.006*d,z-d)
    o=grid(15,30,f,m,thick=t,uvs=(w,L),sm=80,name='cloth'); d=h-.07; return o
def screen(L,h=1.95,open_=0.):
    """sürüşən duş arakəsməsi: X boyu -L/2..L/2, y=0 (ön -Y); alüminium profil, 6 mm şüşə, rolik, tutacaq"""
    a,b=-L/2,L/2; z0=.055; zt=z0+h
    rbox(a,-.022,z0-.006,b,.022,z0+.022,'alu',.004); rbox(a,-.024,zt-.045,b,.024,zt,'alu',.006); rbox(a,-.006,zt-.054,b,.006,zt-.044,'plast_black',0)
    for x in(a+.013,b-.013): rbox(x-.015,-.022,z0,x+.015,.022,zt,'alu',.005)
    m=.0; za,zb=z0+.024,zt-.048
    for i,(p,q,y) in enumerate(((a+.028,m+.02,.011),(m-.02-open_,b-.028-open_,-.011))):
        for d in(-.003,): g=quad([(p,y+d,za),(q,y+d,za),(q,y+d,zb),(p,y+d,zb)],'glass_sh',lm='N',name='glass'); g['glass']=1
        for x in(p,q): rbox(x-.0015,y-.0035,za,x+.0015,y+.0035,zb,'glass_edge',0)
        # tutqun üfüqi zolaqlar (kabina şüşəsinin zavod naxışı)
        z=.62
        for k,t in enumerate((.012,.022,.034,.048,.062,.074,.062,.048,.034,.022,.012)):
            grid(9,2,lambda u,v,z=z,t=t:(p+.004+(q-p-.008)*u,y-.0045,z+t*v),'frost',name='g'); z+=t+.022
    e=m-.02-open_; rbox(e-.006,-.017,za,e+.004,-.005,zb,'silicone',.002)
    for x in(e+.12,b-.15-open_):
        xl([(0,0),(.017,0),(.019,.003),(.019,.008),(.012,.011),(0,.012)],x,-.013,zb-.03,'chrome',20); xl([(0,0),(.012,0),(.013,.004),(0,.006)],x,-.013,za+.03,'chrome',16)
    x=e+.075
    for s in(-1,1):
        y=-.0145 if s<0 else -.0075
        pathtube([(x,y,.92),(x,y+s*.030,.925),(x,y+s*.038,.945),(x,y+s*.038,1.07),(x,y+s*.038,1.195),(x,y+s*.030,1.215),(x,y,1.22)],.0075,'chrome',10,40)
        for z in(.92,1.22): xl([(0,0),(.013,0),(.013,.004),(.0,.005)],x,y,z,'chrome',16,'-y' if s<0 else '+y')
def mixer_bar(y,z=1.02):
    """termostatik divar smesiteli, y=divar səthi"""
    c=y-.062
    for s in(-1,1):
        xl([(0,0),(.034,0),(.034,.004),(.028,.012),(.015,.016),(.015,.045),(0,.045)],s*.075,y,z,'chrome',28); xl([(0,0),(.0195,0),(.0195,.085),(0,.085)],s*.075-.0425,c,z,'chrome',24,'+x')
        d='+x' if s>0 else '-x'; xl([(0,0),(.0165,0),(.0165,.006),(.0225,.009),(.0245,.014),(.0245,.05),(.0225,.055),(0,.056)],s*.135,c,z,'chrome',28,d)
        for k in range(14): a=k/14*2*pi; rbox(s*.155-.013,-.0012,-.0012,s*.155+.013,.0012,.0012,'chrome',0).data.transform(TR(0,c+.0245*math.cos(a),z+.0245*math.sin(a)))
        xl([(0,0),(.006,0),(.006,.001),(0,.001)],s*.1405,c-.0255,z+.0,'play_red' if s>0 else 'plast_black',10)
    xl([(0,0),(.021,0),(.021,.21),(0,.21)],-.105,c,z,'chrome',28,'+x'); return c
def shower(w,d,glass='y',tray='acryl',m='chrome',wall_='kitkat',open_=0.):
    """duş kabinəsi; smesitel arxa (+Y) divarda. glass: y=ön, x=qərb, X=şərq tərəfdə şüşə"""
    with grp() as g:
        t=.035; box(-w/2,-d/2,0,w/2,d/2,.030,tray,.0,lm='L',name='tray')
        for q in((-w/2,-d/2,w/2,-d/2+t),(-w/2,d/2-t,w/2,d/2),(-w/2,-d/2+t,-w/2+t,d/2-t),(w/2-t,-d/2+t,w/2,d/2-t)): rbox(q[0],q[1],.025,q[2],q[3],.056,tray,.008)
        nx=int((w-.22)/.045)
        for i in range(nx): x=-w/2+.11+i*(w-.22)/(nx-1); rbox(x-.005,-d/2+.10,.0295,x+.005,-d/2+.10+(d-.36),.0318,tray,.001)
        X=0; Y=d/2-.13; lathe([(.060,.0305),(.058,.0345),(.050,.0350),(.046,.0335),(0,.0335)],X,Y,0,m,32)
        for i in range(-2,3): l=.036*math.sqrt(max(0,1-(i/3.1)**2)); rbox(X-l,Y+i*.0145-.0022,.0334,X+l,Y+i*.0145+.0022,.0342,'plast_black',0)
        # smesitel, dirək, yağış başlığı
        y=d/2-.001; c=mixer_bar(y); xl([(0,0),(.012,0),(.012,1.10),(0,1.10)],0,c,1.03,m,20,'+z') if 0 else None
        pathtube([(0,c,1.035),(0,c,1.6),(0,c,2.02),(0,c-.012,2.09),(0,c-.06,2.125),(0,c-.16,2.13),(0,c-.30,2.13)],.0115,m,14,70)
        xl([(0,0),(.026,0),(.026,.004),(.013,.010),(.013,.052),(0,.052)],0,y,1.93,m,22); lathe([(0,.0),(.0165,.0),(.0165,.05),(0,.05)],0,c,1.905,m,18)
        yh=c-.30; lathe([(.0,.050),(.014,.050),(.015,.030),(.022,.022),(.112,.014),(.120,.010),(.120,.002),(.116,.0),(.112,.0)],0,yh,2.075,m,48); o=lathe([(.1125,.0005),(0,.0005)],0,yh,2.075,'nozzle',48); boxuv(o.data)
        fx('sh',(0,yh,2.074),(.112,0,0),(0,0,-2.04))
        # əl duşu: sürgü tutacaq, başlıq, spiral şlanq
        zs=1.58; rbox(-.021,c-.022,zs-.022,.021,c+.018,zs+.022,m,.006); xl([(0,0),(.012,0),(.013,.018),(0,.019)],.021,c,zs,m,16,'+x')
        with grp() as hs:
            lathe([(0,-.12),(.0095,-.12),(.0105,-.10),(.0115,-.02),(.013,.03),(.015,.06),(.0,.065)],0,0,0,m,18); xl([(.0,.012),(.030,.011),(.049,.003),(.052,-.006),(.050,-.012),(.046,-.013)],0,-.004,.085,m,32,'+y'); q=xl([(.0465,.0130),(0,.0130)],0,-.004,.085,'nozzle',32); boxuv(q.data)
        hs.put(x=0,y=c-.040,z=zs+.0,rx=-.32)
        pathtube([(0,c+.004,zs-.118),(.004,c+.012,zs-.19),(.045,c-.01,1.25),(.105,c-.03,.93),(.13,c-.035,.76),(.10,c-.03,.665),(.045,c-.02,.70),(.012,c-.004,.85),(.0,c,.999)],.0068,'hose',10,120)
        # künc rəfi
        sx=-1 if ('X' in glass or 'x' not in glass) else 1; x0=sx*(w/2-.005)
        for z in(1.18,1.50):
            pathtube([(x0,y-.20,z+.03),(x0-sx*.09,y-.17,z+.03),(x0-sx*.17,y-.09,z+.03),(x0-sx*.20,y-.004,z+.03)],.0032,m,6,20)
            for k in range(7): f=k/6; tube([(x0-sx*(.005+.19*f),y-.004,z),(x0-sx*(.005+.19*f),y-.20*math.sqrt(max(.02,1-f*f)),z)],.0022,m,5)
            pathtube([(x0,y-.20,z),(x0-sx*.09,y-.17,z),(x0-sx*.17,y-.09,z),(x0-sx*.20,y-.004,z)],.0032,m,6,20)
        with grp() as bt: bottles([(x0-sx*.05,y-.05,0),(x0-sx*.12,y-.045,1)],1.184); bottles([(x0-sx*.05,y-.05,2),(x0-sx*.115,y-.04,3)],1.504)
        # şüşə tərəflər
        for k,L in(('y',w),('x',d),('X',d)):
            if k in glass:
                with grp() as s: screen(L-(.02 if len(glass)>1 else 0),open_=open_)
                s.put(**{'y':dict(y=-d/2+.022),'x':dict(x=-w/2+.022,rz=-pi/2),'X':dict(x=w/2-.022,rz=pi/2)}[k])
    return g
def cistern(w,tile,h=1.16):
    """kafelli quraşdırma qutusu + daş rəf"""
    box(-w/2,0,0,w/2,.17,h,tile,0); box(-w/2-.002,-.012,h,w/2+.002,.17,h+.02,'quartz',.003)
def toilet(tile='bath_grey',w=.56,shelf=True,bidet=1,hold=1):
    with grp() as g:
        cistern(w,tile)
        rbox(-.123,-.011,.93,.123,0,1.09,'alu',.005); rbox(-.112,-.0165,.942,.016,-.009,1.078,'chrome',.004); rbox(.021,-.0165,.942,.112,-.009,1.078,'chrome',.004)
        # çanaq
        def f(u,v):
            a=u*2*pi; prof=[(.18,.095),(.45,.10),(.66,.135),(.84,.215),(.95,.31),(1,.375),(1.,.395),(.985,.402),(.86,.402),(.83,.395),(.80,.35),(.62,.25),(.40,.19),(.0,.175)]; k=v*(len(prof)-1); i=min(int(k),len(prof)-2); t=k-i; r=prof[i][0]*(1-t)+prof[i+1][0]*t; z=prof[i][1]*(1-t)+prof[i+1][1]*t
            c,s=math.cos(-a),math.sin(-a); y=-.285+r*.275*s*(1 if s<0 else .98); x=r*.183*math.copysign(abs(c)**.80,c); return(x,min(y,-.004),z)
        grid(48,40,f,'ceramic',closed=True,sm=70)
        def ring(H,m,sx=1.,hole=0.):
            def q(u,v):
                P=[(.995,H[0]),(1.012,H[0]+.003),(1.015,(H[0]+H[1])/2),(1.008,H[1]-.004),(.985,H[1])]+([(.62,H[1]),(.60,H[1]-.004),(.60,H[0])] if hole else [(.7,H[1]+.003),(.0,H[1]+.005)])
                i=round(v*(len(P)-1)); r,z=P[i]; a=-u*2*pi; c,s=math.cos(a),math.sin(a); return(r*.186*math.copysign(abs(c)**.80,c),min(-.285+r*.279*s,-.045),z)
            grid(48,8 if hole else 7,q,m,closed=True,sm=40)
        ring((.406,.422),'acryl',hole=1); ring((.426,.444),'acryl')
        for s in(-1,1): xl([(0,0),(.011,0),(.011,.055),(0,.055)],s*.075-.0275,-.032,.430,'chrome',16,'+x')
        if hold: g2=paperholder(.78); place(g2.objs,w/2+.06,.168)
        if bidet:
            X=-w/2-.075; Y=.169
            rbox(X-.028,Y-.010,.735,X+.028,Y,.815,'chrome',.004); xl([(0,0),(.017,0),(.017,.03),(.0,.032)],X,Y-.008,.775,'chrome',20); tube([(X,Y-.032,.775),(X,Y-.075,.80)],.005,'chrome',10)
            with grp() as bs: lathe([(0,-.09),(.0085,-.09),(.010,-.03),(.0125,.015),(.0165,.030),(.0165,.036),(0,.037)],0,0,0,'chrome',18); rbox(-.006,-.022,-.05,.006,-.010,.012,'chrome',.002)
            bs.put(x=X+.052,y=Y-.045,z=.80,rx=.25); rbox(X+.040,Y-.05,.772,X+.064,Y,.79,'chrome',.003)
            pathtube([(X+.052,Y-.022,.71),(X+.056,Y-.03,.62),(X+.045,Y-.05,.46),(X+.015,Y-.055,.40),(X-.005,Y-.05,.47),(X-.002,Y-.022,.62),(X,Y-.018,.735)],.0062,'hose',8,70)
        lathe([(0,0),(.046,0),(.048,.005),(.048,.20),(.046,.205),(.036,.206),(.0,.206)],-w/2-.075,.09,0,'steel',28); lathe([(.009,.205),(.007,.23),(.0065,.36),(.010,.375),(.010,.40),(0,.403)],-w/2-.075,.09,0,'steel',14)
        if shelf: plant_s(-w/2+.12,.08,1.18); bottles([(w/2-.10,.085,1),(w/2-.18,.09,2)],1.18)
    return g
def plant_s(x,y,z): return ph('potted_plant_04',x,y,z,1.3,s=.62,tris=1500)
def vanity(w=.6,d=.46,top='quartz',front='walnut',mirror_h=.85,cup=1,siphon=1):
    with grp() as g:
        # asma dolab: yan lövhələr, 2 siyirtmə, kölgə boşluğu
        box(-w/2,-d/2+.022,.40,w/2,d/2,.785,front,.002,rot=True); 
        for z0,z1 in((.402,.575),(.597,.768)): box(-w/2+.001,-d/2,z0,w/2-.001,-d/2+.020,z1,front,.002,rot=True)
        for z in(.576,.769): rbox(-w/2+.002,-d/2+.004,z,w/2-.002,-d/2+.022,z+.019,'plast_black',0)
        box(-w/2-.006,-d/2-.012,.786,w/2+.006,d/2,.812,top,.003)
        # düzbucaqlı keramik rakovina
        W,D,H0=min(.52,w-.10),.34,.115; cy=-.035; z=.812
        def bowl(u,v):
            P=[(.90,0),(.97,.006),(1.,.03),(1.,H0-.004),(.992,H0),(.955,H0),(.947,H0-.004),(.93,.05),(.86,.026),(.55,.018),(.14,.014),(.09,.012)]; k=round(v*(len(P)-1)); r,h=P[k]; a=-u*2*pi; c,s=math.cos(a),math.sin(a); e=.20 if r>.5 else .20+.8*(.5-r)/.5; q=lambda t:math.copysign(abs(t)**(e if e<1 else 1),t); n=max(abs(q(c)),abs(q(s))); return(q(c)*W/2*r,cy+q(s)*D/2*r,z+h)
        grid(64,12,bowl,'ceramic',closed=True,sm=38); lathe([(0,.0145),(.020,.0145),(.024,.0125),(.036,.0120)],0,cy,z,'chrome',28); lathe([(0,.0185),(.017,.0185),(.019,.0165),(.019,.0145)],0,cy,z,'chrome',24)
        xl([(0,0),(.010,0),(.011,.002),(.007,.003),(0,.0005)],0,cy+D/2*.94,z+.078,'chrome',18)
        # təkqollu hündür smesitel
        fy=d/2-.055; lathe([(0,0),(.026,0),(.026,.004),(.021,.007),(.0205,.20),(.022,.212),(.022,.245),(.019,.250),(0,.251)],0,fy,z,'chrome',28); pathtube([(0,fy-.012,z+.165),(0,fy-.06,z+.172),(0,fy-.115,z+.170),(0,fy-.140,z+.163)],.0125,'chrome',14,20); lathe([(.0095,0),(.0105,.012),(0,.013)],0,fy-.135,z+.142,'steel',16)
        fx('tap',(0,fy-.135,z+.140),(.0085,0,0),(0,0,-.124))
        with grp() as lv: rbox(-.0075,-.095,-.0035,.0075,.004,.0035,'chrome',.003)
        lv.put(x=0,y=fy-.008,z=z+.252,rx=-.20)
        # işıqlı güzgü
        z0=1.16; box(-w/2+.02,d/2-.032,z0,w/2-.02,d/2-.014,z0+mirror_h,'mirror',.002); box(-w/2+.040,d/2-.014,z0+.02,w/2-.040,d/2-.004,z0+mirror_h-.02,'led',lm='N')
        lamp('AREA',0,d/2-.02,z0+mirror_h+.03,9,size=w,size2=.03,rot=(-.5,0,0)); lamp('AREA',0,-d/2+.25,z0+mirror_h/2,9,size=w*.8,size2=mirror_h*.8,rot=(-pi/2,0,0)); LAMPS[-1].location.y=d/2-.04
        # sifon
        if siphon: pass
        # üstlük əşyaları: maye sabun, fırça stəkanı, dəsmal halqası
        sx=1 if cup>0 else -1; bottles([(sx*(w/2-.045),d/2-.075,1)],z)
        X=-sx*(w/2-.045); lathe([(0,0),(.028,0),(.030,.003),(.033,.095),(.031,.095),(.028,.006),(0,.006)],X,d/2-.075,z,'ceramic',24)
        for k,(m_,a) in enumerate((('plast_teal',.22),('play_red',-.25))):
            with grp() as tb: rbox(-.004,-.0025,0,.004,.0025,.165,m_,.002); rbox(-.0055,-.009,.166,.0055,-.0025,.19,'plastic_white',.001)
            tb.put(x=X+(.008 if a<0 else -.008),y=d/2-.075,z=z+.008,ry=a,rz=.5*k)
    return g
def towelring(m='towel_w',h=.42,w=.26,z=1.18):
    """arxa +Y divar"""
    with grp() as g: xl([(0,0),(.022,0),(.022,.005),(.010,.010),(.008,.055),(0,.056)],0,0,z,'chrome',20); tube([(-w/2-.02,-.05,z),(w/2+.02,-.05,z)],.007,'chrome',12); towel(w,h,m,-.05,z+.004,seed=3)
    return g
def towelrail(w=.5,h=1.0,z=.75,t1='towel_g',t2='towel_w'):
    """xrom dəsmalqurudan (nərdivan tipli), arxa +Y divar"""
    with grp() as g:
        for s in(-1,1):
            xl([(0,0),(.015,0),(.015,h),(0,h+.004)],s*w/2,-.075,z,'chrome',18,'+z')
            for q in(.08,h-.08): xl([(0,0),(.022,0),(.022,.005),(.009,.009),(.009,.062),(0,.062)],s*w/2,0,z+q,'chrome',16)
        zs=[.06,.105,.15,.195,.34,.385,.43,.475,.62,.665,.71,.86,.905,.95]
        for q in zs:
            if q<h: xl([(0,0),(.0095,0),(.0095,w-.02),(0,w-.02)],-w/2+.01,-.075,z+q,'chrome',12,'+x')
        for s in(-1,1): lathe([(0,-.05),(.012,-.05),(.014,-.03),(.014,0),(0,0)],s*w/2,-.075,z,'chrome',16)
        towel(w*.80,.56,t1,-.075,z+h-.05+.004,seed=1,t=.009); towel(w*.55,.34,t2,-.075-.034,z+.475+.012,back=.10,seed=5,t=.008)
    return g
def bathmat(w=.75,d=.48,m='mat_teddy'):
    with grp() as g: c=cushion(w,d,.028,m,.012,.004,12,.002,4,lm='P'); place([c],0,0,.017)
    return g
def vent(x,y,z=None,s=.16,ceil=True):
    """tavan havalandırma barmaqlığı"""
    z=H if z is None else z
    L=[rbox(x-s/2,y-s/2,z-.012,x+s/2,y+s/2,z-.001,'plastic_white',.004)]+[rbox(x-s/2+.018,y-s/2+.022+i*.0165,z-.0135,x+s/2-.018,y-s/2+.029+i*.0165,z-.0115,'plast_black',0) for i in range(7)]
    for o in L: o['ceil']=1
def pbin(x,y,h=.27,r=.105):
    """pedallı zibil qabı"""
    with grp() as g: lathe([(0,0),(r-.004,0),(r,.006),(r,.02),(r-.003,.024),(r-.003,h),(r,h+.003),(r,h+.018),(r*.86,h+.040),(r*.4,h+.052),(0,h+.055)],0,0,0,'steel',40); lathe([(r+.001,.0),(r+.001,.022)],0,0,0,'plast_black',32); rbox(-.028,-r-.032,.012,.028,-r+.004,.020,'steel',.003)
    return g.put(x=x,y=y)
def radiator(n=9,h=.58,z=.10):
    """alüminium seksiyalı radiator, arxa +Y divar; termostat başlıqlı"""
    k=.08; w=n*k
    with grp() as g:
        for i in range(n):
            a=-w/2+i*k; rb2(a+.002,-.100,z+.03,a+k-.002,-.086,z+h-.035,'enamel',.006); rb2(a+.010,-.086,z+.02,a+k-.010,-.030,z+h-.02,'enamel',0); rb2(a+.004,-.096,z+h-.045,a+k-.004,-.028,z+h,'enamel',.012); rb2(a+.004,-.090,z,a+k-.004,-.034,z+.04,'enamel',.012)
            for q in(.018,.040,.062): rbox(a+q-.004,-.082,z+h-.006,a+q+.004,-.044,z+h+.0008,'plast_black',0)
        for zz in(z+.035,z+h-.035): xl([(0,0),(.019,0),(.019,.03),(.012,.032),(.012,.075),(0,.075)],w/2,-.06,zz,'steel',18,'+x')
        X=w/2+.085; xl([(0,0),(.014,0),(.014,.03),(.020,.034),(.022,.045),(.022,.09),(.018,.098),(0,.10)],X-.02,-.06,z+h-.035,'plastic_white',22,'+x')
        for zz in(z+.035,z+h-.035): pathtube([(X-.02,-.06,zz),(X-.012,-.045,zz),(X-.010,-.02,zz),(X-.010,0,zz)],.009,'enamel',10,16); xl([(.010,0),(.021,0),(.021,.004),(.010,.005)],X-.010,0,zz,'plastic_white',18)
    return g
def mould(x0,y0,x1,y1,prof,z=0,m='trim',gaps=(),ceil=False,step=.35,flat=''):
    """divar boyu profil (plintus, karniz): prof=[(çıxıntı,hündürlük)...]; künclər 45°"""
    for s,a0,a1,P,D in(('S',x0,x1,lambda t,o:(t,y0+o),1),('N',x0,x1,lambda t,o:(t,y1-o),-1),('W',y0,y1,lambda t,o:(x0+o,t),-1),('E',y0,y1,lambda t,o:(x1-o,t),1)):
        c=a0
        for q in sorted([q for q in gaps if q[0]==s],key=lambda q:q[1])+[(s,a1,a1)]:
            if q[1]-c>.02:
                A,B,e0,e1=c,q[1],c<=a0+1e-6 and s+'0' not in flat,q[1]>=a1-1e-6 and s+'1' not in flat; n=max(1,round((B-A)/step)); vs=[];fs=[]; K=len(prof)
                for i in range(n+1):
                    for o,h in prof: t=A+(B-A)*i/n; t+=(o if e0 and i==0 else 0)-(o if e1 and i==n else 0); p=P(t,o); vs.append((p[0],p[1],z+h))
                for i in range(n):
                    for j in range(K-1): f=(i*K+j,(i+1)*K+j,(i+1)*K+j+1,i*K+j+1); fs.append(f if D>0 else f[::-1])
                if not e0: f=tuple(range(K)); fs.append(f if D>0 else f[::-1])
                if not e1: f=tuple(n*K+j for j in range(K)); fs.append(f[::-1] if D>0 else f)
                import bpy; me=bpy.data.meshes.new('g'); me.from_pydata(vs,[],fs); me.update(); boxuv(me); smooth(me,25); o=link(me,'g',m,'P')
                if ceil: o['ceil']=1
            c=max(c,q[2])
SKP=[(.016,0),(.016,.056),(.0145,.061),(.010,.063),(.0095,.069),(.0075,.076),(.003,.080),(0,.080)]
CNP=[(0,-.085),(.006,-.085),(.008,-.076),(.018,-.070),(.026,-.054),(.040,-.036),(.058,-.024),(.066,-.014),(.074,-.012),(.076,-.002),(.080,0)]
def cornice(*r,gaps=(),z=None,flat=''): mould(*r,CNP,H if z is None else z,'trim',gaps,True,.30,flat)
def paper(ax,c,a,b,s,m,z0=.08,z1=None):
    """divar kağızı: divardan 2 mm; s = otağa tərəf (+1/-1)"""
    z1=(H-.0) if z1 is None else z1; k=c+s*.002; n=max(1,round((b-a)/1.2))
    P=[(a,k,z0),(b,k,z0),(b,k,z1),(a,k,z1)] if ax=='x' else [(k,a,z0),(k,b,z0),(k,b,z1),(k,a,z1)]
    if (s>0)==(ax=='x'): P=P[::-1]
    return quad(P,m,name='paper')
def rswitch(x,y,z,ax,s,n=1):
    """açar: çərçivə + klaviş"""
    for i in range(n):
        o=i*.082
        with grp() as g: rbox(-.041,-.009,-.041,.041,0,.041,'plastic_white',.004); rbox(-.031,-.0125,-.031,.031,-.008,.031,'acryl',.003).data.transform(RX(.03)); rbox(-.012,-.0132,-.0275,.012,-.0122,-.0255,'plast_teal',0)
        g.put(x=x+(o if ax=='x' else 0),y=y+(o if ax=='y' else 0),z=z,rz={('x',-1):0,('x',1):pi,('y',1):pi/2,('y',-1):-pi/2}[(ax,s)])
def rsocket(x,y,z,ax,s,n=1):
    """rozetka: çərçivə, girdə yuva, 2 deşik, torpaq kontaktı"""
    for i in range(n):
        o=i*.082
        with grp() as g:
            rbox(-.041,-.008,-.041,.041,0,.041,'plastic_white',.004); xl([(.0,.0085),(.0185,.0085),(.0195,.0125),(.0225,.0135),(.030,.0135),(.031,.008)],0,0,0,'acryl',28)
            for q in(-1,1): xl([(0,.0092),(.0028,.0092)],q*.0095,0,0,'plast_black',10); rbox(-.003,-.0125,q*.0165-.001,.003,-.0085,q*.0165+.001,'brass',0)
        g.put(x=x+(o if ax=='x' else 0),y=y+(o if ax=='y' else 0),z=z,rz={('x',-1):0,('x',1):pi,('y',1):pi/2,('y',-1):-pi/2}[(ax,s)])
def paperholder(z=.95):
    with grp() as g:
        rbox(-.03,-.008,z-.03,.03,0,z+.03,'chrome',.004); pathtube([(0,-.008,z),(0,-.055,z),(.02,-.065,z),(.075,-.065,z),(.14,-.065,z)],.006,'chrome',10,30); xl([(.021,0),(.052,0),(.054,.003),(.054,.097),(.052,.10),(.021,.10)],.025,-.065,z-.012,'paper',32,'+x'); xl([(.0205,0),(.0205,.1)],.025,-.065,z-.012,'book1',20,'+x'); grid(5,8,lambda u,v:(.026+.098*u,-.065-.0545+.012*math.sin(v*2.),z-.012-.10*v),'paper',thick=.0012,uvs=(.1,.1),name='cloth')
    return g
_skirt=skirt; _socket=socket
def skirt(x0,y0,x1,y1,gaps=(),m='trim',**k): return mould(x0,y0,x1,y1,SKP,0,m,gaps) if m=='trim' and not k else _skirt(x0,y0,x1,y1,gaps,m,**k)
def socket(x,y,z,ax,s,n=1): (rswitch if z>.8 else rsocket)(x,y,z,ax,s,n)
def door(ax,c,a,b,th,hinge=0,open_=1.45,side=1,m='door',h=2.12,handle=True,leaf=True):
    """filyonqalı emal qapı: profilli çərçivə, 2 panel, həlqəli dəstək, kilid"""
    t=th/2+.012; w=.072
    def bb(p0,p1,q0,q1,z0,z1,mm,bev=.004,**k): return box(p0,c+q0,z0,p1,c+q1,z1,mm,bev,**k) if ax=='x' else box(c+q0,p0,z0,c+q1,p1,z1,mm,bev,**k)
    for s in(-1,1):
        q=(t-.014,t+.004) if s>0 else (-t-.004,-t+.014); e=(t+.0035,t+.011) if s>0 else (-t-.011,-t-.0035)
        bb(a-w+.012,a+.012,*q,0,h+w-.012,'doorframe'); bb(b-.012,b+w-.012,*q,0,h+w-.012,'doorframe'); bb(a+.012,b-.012,*q,h-.012,h+w-.012,'doorframe')
        for r,v in(((a-w+.020,a-w+.042),(0,h+w-.020)),((b+w-.042,b+w-.020),(0,h+w-.020)),((a-w+.042,b+w-.042),(h+w-.042,h+w-.020))): bb(*r,*e,*v,'doorframe',.003,name='g')
    bb(a,a+.02,-t+.01,t-.01,0,h,'doorframe',0); bb(b-.02,b,-t+.01,t-.01,0,h,'doorframe',0); bb(a+.02,b-.02,-t+.01,t-.01,h-.02,h,'doorframe',0)
    if not leaf: return None
    W=b-a-.05
    with grp() as g:
        box(0,-.02,.008,W,.02,h-.028,m,.003,rot=True)
        for s in(-1,1):
            f=lambda v:sorted((s*.0198,s*v))
            for z0,z1 in((.16,.80),(.98,1.94)):
                x0,x1=.105,W-.105; k=.026
                for q in((x0,z0,x1,z0+k),(x0,z1-k,x1,z1),(x0,z0+k,x0+k,z1-k),(x1-k,z0+k,x1,z1-k)): y=f(.0275); box(q[0],y[0],q[1],q[2],y[1],q[3],m,.0035,name='g',lm='P',rot=q[3]-q[1]>q[2]-q[0])
                y=f(.0235); box(x0+k+.035,y[0],z0+k+.035,x1-k-.035,y[1],z1-k-.035,m,.003,name='g',lm='P',rot=True)
            hx=W-.052; d='+y' if s>0 else '-y'
            for z,ky in((1.02,0),(.94,1)): xl([(0,0),(.025,0),(.0255,.004),(.024,.0075),(.010,.009),(.0,.009)],hx,s*.0198,z,'steel',28,d)
            rbox(hx-.002,min(s*.028,s*.0293),.930,hx+.002,max(s*.028,s*.0293),.944,'plast_black',0); pathtube([(hx,s*.028,1.02),(hx,s*.052,1.02),(hx-.012,s*.063,1.02),(hx-.05,s*.066,1.021),(hx-.10,s*.064,1.020),(hx-.135,s*.060,1.018)],.0085,'steel',12,26)
        for z in(.22,1.88):   # menteşələr
            for s in(-1,1): lathe([(0,0),(.006,.0),(.007,.003),(.007,.075),(.006,.078),(0,.078)],-.004,s*.019,z,'steel',12)
    ang=open_*side*(1 if hinge==0 else -1)*(1 if ax=='x' else -1)
    if hinge:
        for o in g.objs: o.data.transform(Matrix.Rotation(math.pi,4,'Z'))
    px=(b-.025 if hinge else a+.025); X,Y=(px,c+side*(th/2-.01)) if ax=='x' else (c+side*(th/2-.01),px)
    g.put(x=X,y=Y,rz=ang+(0 if ax=='x' else math.pi/2)); return g.objs
def fruit(x,y,z):
    ph('wooden_bowl_01',x,y,z,0,s=1.0,tris=900)
    for i,(a,r) in enumerate(((0,.05),(2.1,.055),(4.2,.05),(1,.0))): ph('food_apple_01',x+r*math.cos(a),y+r*math.sin(a),z+(.035 if i<3 else .085),a*1.7,s=.95,tris=260)
def kettle(x,y):
    """müasir elektrik çaydanı: polad gövdə, qara tutacaq, altlıq"""
    lathe([(0,0),(.078,0),(.080,.004),(.080,.014),(.074,.020),(0,.020)],x,y,0,'plast_black',36); lathe([(.070,.021),(.0745,.024),(.0735,.10),(.066,.175),(.0585,.205),(.0565,.208)],x,y,0,'steel',40); lathe([(.0575,.206),(.0575,.214),(.050,.220),(.018,.224),(.016,.236),(.012,.240),(0,.240)],x,y,0,'plast_black',36)
    fx('stm',(x-.075,y,.205),(.03,0,0),(0,0,.4))
    pathtube([(x+.050,y,.205),(x+.095,y,.208),(x+.122,y,.185),(x+.124,y,.13),(x+.112,y,.075),(x+.074,y,.050)],.0095,'plast_black',12,34)
    with grp() as sp: xl([(.022,0),(.017,.020),(.012,.034),(.0095,.033),(.0,.02)],0,0,0,'steel',20,'-x')
    sp.put(x=x-.056,y=y,z=.182,ry=.5); rbox(x+.118,y-.006,.150,x+.134,y+.006,.170,'plast_teal',.002)
def ktop(k=0):
    """mətbəx dəzgahı əşyaları (yerli koordinat: 0,0 dəzgahın arxa kənarı, üz -Y)"""
    with grp() as g:
        if k==0: kettle(0,-.16)
        elif k==1:
            ph('wooden_cutting_board',0,-.17,0,.12,s=1.0,tris=300); ph('food_apple_01',-.08,-.15,.03,1,s=.9,tris=260); ph('food_apple_01',.02,-.19,.03,2,s=.9,tris=260)
        elif k==2: ph('pot_enamel_01',0,-.0,0,.6,s=1.0,tris=2000); fx('pot',(0,0,.16),(.08,0,0),(0,0,.5))
        elif k==3:
            for i,(h,r) in enumerate(((.19,.052),(.155,.047),(.125,.043))): lathe([(0,0),(r,0),(r+.002,.004),(r+.002,h),(r,h+.002),(0,h+.002)],i*.112,-.075,0,'ceramic',30); lathe([(r+.003,h+.001),(r+.003,h+.016),(r-.004,h+.020),(0,h+.020)],i*.112,-.075,0,'oak',30)
        elif k==4:
            lathe([(0,0),(.052,0),(.055,.004),(.058,.15),(.055,.15),(.051,.008),(0,.008)],0,-.08,0,'ceramic',30)
            for i in range(5): a=i*1.26; tube([(.018*math.cos(a),-.08+.018*math.sin(a),.012),(.052*math.cos(a),-.08+.052*math.sin(a),.29+.02*(i%3))],.0045,'oak' if i%2 else 'steel',8); xl([(0,0),(.022,.0),(.024,.006),(.018,.012),(0,.013)],.054*math.cos(a),-.08+.054*math.sin(a),.31+.02*(i%3),'oak' if i%2 else 'steel',14)
    return g
_kitchen=kitchen
def kitchen(w,d=.6,items=(),**k):
    g=_kitchen(w,d,**k)
    for q in items: o=ktop(q[0]); place(o.objs,q[1],q[2] if len(q)>2 else d/2-.02,.90); g.objs+=o.objs
    return g
def lowrad(n=14): return radiator(n,.27,.05)
