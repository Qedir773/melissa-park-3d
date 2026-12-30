# Fasad modulları (28.87 m seksiya): SEC mərtəbə qabığı, END yan divar, GND birinci mərtəbə, ROOF dam
from furn import *
SL=28.87; FH=3.0
XW={}   # modul -> pəncərə siyahısı [x0,y,z0,w,h,çöl(±1),sütun,friz]
def ctxo(objs):
    for o in objs: o['ctx']=1
def seg(k,y,x0,x1,out,cat,ops=(),z0=-.2,z1=2.8,rev=.2):
    """fasad müstəvisi; ops: (a,b,za,zb,sütun,friz) pəncərə"""
    P=lambda a,b,c,d,m:quad([(a,y,c),(b,y,c),(b,y,d),(a,y,d)] if out<0 else [(b,y,c),(a,y,c),(a,y,d),(b,y,d)],m)
    c=x0
    for o in sorted(ops):
        a,b,za,zb=o[:4]
        if a>c: P(c,a,z0,z1,cat)
        if za>z0: P(a,b,z0,za,cat)
        if zb<z1: P(a,b,zb,z1,cat)
        i=y-out*rev; s=lambda p:quad(p,'ext_rev')
        s([(a,y,za),(a,i,za),(a,i,zb),(a,y,zb)][::-out]); s([(b,y,za),(b,i,za),(b,i,zb),(b,y,zb)][::out]); s([(a,y,zb),(a,i,zb),(b,i,zb),(b,y,zb)][::-out]); s([(a,y,za),(a,i,za),(b,i,za),(b,y,za)][::out])
        ctxo([quad([(a,i,za),(b,i,za),(b,i,zb),(a,i,zb)],'black_glass')]); XW.setdefault(k,[]).append([round(v,3) for v in(a,i,za,b-a,zb-za,out,o[4],o[5])]); c=b
    if c<x1: P(c,x1,z0,z1,cat)
def side(x,ya,yb,cat,face,z0=-.2,z1=2.8): 
    a,b=sorted((ya,yb)); quad([(x,a,z0),(x,b,z0),(x,b,z1),(x,a,z1)] if face>0 else [(x,b,z0),(x,a,z0),(x,a,z1),(x,b,z1)],cat)
def side_(x,yf,yb,face,t=.12):
    """lociyanın yan divarı: qalınlıqlı (iki üst-üstə düşən üz işığı sıfırlayırdı); yf ön kənar"""
    side(x+face*t,yf,yb,'ext_light',face); a,b=sorted((x,x+face*t)); f=-1 if yf<yb else 1
    quad([(a,yf,-.2),(b,yf,-.2),(b,yf,2.8),(a,yf,2.8)] if f<0 else [(b,yf,-.2),(a,yf,-.2),(a,yf,2.8),(b,yf,2.8)],'ext_light'); c,d=sorted((yf,yb)); quad([(a,c,-.2),(a,d,-.2),(b,d,-.2),(b,c,-.2)],'ext_light')
def rail(x0,x1,y,t=.0):
    box(x0,y-.02,1.15,x1,y+.02,1.19,'ext_rail'); n=max(2,round((x1-x0)/1.0)); [box(x0+.05+i*(x1-x0-.1)/n-.012,y-.012,1.02,x0+.05+i*(x1-x0-.1)/n+.012,y+.012,1.15,'ext_rail') for i in range(n+1)]
def loggia_(k,x0,x1,yf,yb,out,win_,door_):
    """yf fasad müstəvisi, yb arxa divar"""
    seg(k,yb,x0,x1,out,'ext_light',[(*win_,.75,2.5,1,0),(*door_,.02,2.5,1,.73)],rev=.1); side(x0,yf,yb,'ext_light',1); side(x1,yf,yb,'ext_light',-1)
    a,b=sorted((yf,yb)); quad([(x0,a,0),(x1,a,0),(x1,b,0),(x0,b,0)],'ext_floor'); quad([(x0,a,2.8),(x0,b,2.8),(x1,b,2.8),(x1,a,2.8)],'ext_slab')
    q=sorted((yf,yf-out*.14)); box(x0,q[0],-.2,x1,q[1],1.02,'ext_par',skip='zxX'); rail(x0+.02,x1-.02,yf-out*.07); lamp('POINT',(x0+x1)/2,(yf+yb)/2,2.68,9,size=.06)
def balc_(x0,x1,y,out,d=1.55):
    y1=y+out*d; a,b=sorted((y,y1)); quad([(x0,a,0),(x1,a,0),(x1,b,0),(x0,b,0)],'ext_floor'); q=sorted((y1,y1-out*.12)); w='yY'; ya,yb=sorted((y,y1-out*.12)); box(x0,q[0],-.2,x1,q[1],1.02,'ext_par',skip='z'); box(x0,ya,-.2,x0+.12,yb,1.02,'ext_par',skip='z'+w); box(x1-.12,ya,-.2,x1,yb,1.02,'ext_par',skip='z'+w); rail(x0+.02,x1-.02,y1-out*.06)
    quad([(x0,a,2.8),(x0,b,2.8),(x1,b,2.8),(x1,a,2.8)],'ext_slab'); lamp('POINT',(x0+x1)/2,(y+y1)/2,2.68,9,size=.06)
def acu(x,y,out,z=.35): ph('exterior_aircon_unit',x,y+out*.22,z,0 if out<0 else pi,s=.85,tris=500,no=('rusted','unit_02'))
def SEC():
    k='SEC'; W=(.32,2.5,3,.55)
    seg(k,-.35,0,3.59,-1,'ext_light',[(.58,3.07,*W)]); side_(3.59,-1.85,-.35,-1); loggia_(k,3.59,6.57,-1.85,.05,-1,(3.89,4.89),(4.91,5.81)); seg(k,-1.85,6.57,10.49,-1,'ext_light',[(7.22,9.99,*W)]); side(10.49,-1.85,-.35,'ext_light',1)
    seg(k,-.35,10.49,15.46,-1,'ext_taupe',[(11.69,14.26,*W)]); side(15.46,-1.85,-.35,'ext_light',-1); seg(k,-1.85,15.46,19.38,-1,'ext_light',[(15.96,18.73,*W)]); loggia_(k,19.38,22.36,-1.85,.05,-1,(21.06,22.06),(20.14,21.04)); side_(22.36,-1.85,-.35,1)
    seg(k,-.35,22.36,28.87,-1,'ext_taupe',[(23.38,24.38,.75,2.5,1,0),(24.40,25.30,.02,2.5,1,.73),(26.25,28.23,*W)]); balc_(22.56,25.76,-.35,-1)
    seg(k,14.99,0,6.78,1,'ext_taupe',[(.58,3.07,*W),(4.16,5.06,.02,2.5,1,.73),(5.08,6.03,.75,2.5,1,0)]); balc_(3.58,6.77,14.99,1); side(6.78,14.99,16.73,'ext_light',-1); seg(k,16.73,6.78,10.70,1,'ext_light',[(7.28,10.05,*W)]); loggia_(k,10.70,13.68,16.73,14.83,1,(12.38,13.38),(11.46,12.36)); side_(13.68,16.73,14.93,1)
    seg(k,14.93,13.68,22.56,1,'ext_taupe',[(14.25,16.05,*W),(18.9,20.1,.75,2.5,2,0)]); side(22.56,14.93,16.45,'ext_light',-1); seg(k,16.45,22.56,25.88,1,'ext_light',[(23.24,25.0,*W)]); side(25.88,14.93,16.45,'ext_light',1); seg(k,14.93,25.88,28.87,1,'ext_light',[(26.16,27.86,*W)])
    # kondisioner blokları tətbiqdə ayrıca qoyulur (web/src/facade.js)
    return dict(cams=[((-4,-22,1.5),(12,0,1.4),26),((36,38,3),(16,14,1.4),30)],rooms=[],H=2.8,stack=[(0,0,3),(0,0,-3),(0,0,6),(0,0,-6),(SL,0,0),(-SL,0,0)])
def END():
    quad([(0,14.99,-.2),(0,-.35,-.2),(0,-.35,2.8),(0,14.99,2.8)],'ext_end'); 
    return dict(cams=[],rooms=[],H=2.8,stack=[(0,0,3),(0,0,-3)])
def GND():
    """h=4.2: mağaza vitrinləri + şüşə giriş (qərb), arxa çıxış (şərq)"""
    k='GND'; h=4.0
    def shop(a,b,y,out):
        n=max(1,round((b-a)/1.6)); seg(k,y,a-.3,b+.3,out,'ext_stone',[(a,b,.12,3.15,n,0)],0,h,rev=.35); q=sorted((y,y+out*.09)); box(a-.05,q[0],3.28,b+.05,q[1],3.86,'shop_sign'); lamp('AREA',(a+b)/2,y+out*.35,3.2,14,size=b-a,size2=.1)
    for a,b in((.35,6.45),(16.95,22.3),(22.9,28.5)): shop(a,b,-.35,-1)
    quad([(0,-.35,0),(.05,-.35,0),(.05,-.35,h),(0,-.35,h)],'ext_stone'); quad([(28.8,-.35,0),(28.87,-.35,0),(28.87,-.35,h),(28.8,-.35,h)],'ext_stone'); quad([(6.75,-.35,0),(6.78,-.35,0),(6.78,-.35,h),(6.75,-.35,h)],'ext_stone'); quad([(16.6,-.35,0),(16.65,-.35,0),(16.65,-.35,h),(16.6,-.35,h)],'ext_stone')
    # giriş portalı (foye üçün açılış)
    for x0,x1 in((6.78,7.3),(16.1,16.6)): quad([(x0,-.365,0),(x1,-.365,0),(x1,-.365,h),(x0,-.365,h)],'marble_wall')
    quad([(7.3,-.365,3.3),(16.1,-.365,3.3),(16.1,-.365,h),(7.3,-.365,h)],'marble_wall'); box(8.9,-2.6,3.42,14.5,-.35,3.6,'ext_dark'); quad([(8.95,-2.55,3.415),(8.95,-.36,3.415),(14.45,-.36,3.415),(14.45,-2.55,3.415)],'ext_slab')
    for y in(-2.2,-1.4,-.7): box(9.4,y-.02,3.40,14.0,y+.02,3.414,'led',lm='N'); lamp('AREA',11.7,y,3.39,26,size=4.6,size2=.05)
    ctxo([quad([(7.3,-.16,0),(16.1,-.16,0),(16.1,-.16,3.3),(7.3,-.16,3.3)],'black_glass')])
    # yuxarı konsolların altı və sütunlar
    # 2-ci mərtəbə eyvanlarının altı (SEC plitəsi yalnız yuxarı mərtəbənin altını bağlayır)
    quad([(22.56,-1.90,h),(22.56,-.35,h),(25.76,-.35,h),(25.76,-1.90,h)],'ext_slab'); quad([(3.58,14.99,h),(3.58,16.54,h),(6.78,16.54,h),(6.78,14.99,h)],'ext_slab')
    for x0,x1 in((3.59,10.49),(15.46,22.36)): quad([(x0,-1.85,h-.001),(x0,-.35,h-.001),(x1,-.35,h-.001),(x1,-1.85,h-.001)],'ext_slab')
    for x in(3.8,6.75,10.28,15.67,18.9,22.15): box(x-.2,-1.82,0,x+.2,-1.42,h,'ext_stone')
    for a,b in((.35,6.45),(7.1,10.6)): shop(a,b,14.99,1)
    shop(23.0,28.5,14.93,1); quad([(10.9,14.99,0),(10.9,14.93,0),(10.9,14.93,h),(10.9,14.99,h)],'ext_stone'); seg(k,14.93,10.9,22.7,1,'ext_stone',[(11.2,15.5,.45,3.2,5,.7),(18.7,20.3,.0,2.3,2,0)],0,h); quad([(6.80,14.99,0),(6.75,14.99,0),(6.75,14.99,h),(6.80,14.99,h)],'ext_stone')
    quad([(6.78,14.99,h),(13.68,14.99,h),(13.68,16.73,h),(6.78,16.73,h)][::-1],'ext_slab'); quad([(22.56,14.93,h),(25.88,14.93,h),(25.88,16.45,h),(22.56,16.45,h)][::-1],'ext_slab')
    for x,y in((7.0,16.5),(10.2,16.5),(13.4,16.5),(22.8,16.2),(25.6,16.2)): box(x-.2,y-.2,0,x+.2,y+.2,h,'ext_stone')
    g=floor(-6,-9,SL+6,24,'ext_floor',z=-.002); ctxo([g]); ctxo([quad([(0,-1.85,4.01),(0,16.7,4.01),(SL,16.7,4.01),(SL,-1.85,4.01)],'ext_slab')])
    return dict(cams=[((2,-15,1.8),(13,0,2.0),22),((34,34,3),(14,14,2),28)],rooms=[],H=h,stack=[(SL,0,0),(-SL,0,0)])
def GEND():
    quad([(0,14.99,0),(0,-.35,0),(0,-.35,4.0),(0,14.99,4.0)],'ext_stone'); g=floor(-9,-6,0,21,'ext_floor',z=-.002); ctxo([g]); return dict(cams=[],rooms=[],H=4.0)
def ROOF():
    y0,y1=-.35,14.99; floor(0,y0,SL,y1,'ext_roof'); 
    for x0,x1,a,b in((3.47,10.49,-1.85,-.35),(15.46,22.48,-1.85,-.35),(6.78,13.80,y1,16.73),(22.56,25.88,14.93,16.45)): floor(x0,a,x1,b,'ext_roof')
    def par(xa,ya,xb,yb):
        # künclərdə qutular kəsişmir (eyni müstəvidə iki üz = titrəmə)
        a,b=sorted((xa,xb)); c,d=sorted((ya,yb)); cl=lambda v,e:min(SL-e,max(e,v))
        for r,z0,z1,m,sk,e in((.12,-.2,1.05,'ext_light','z',.22),(.2,1.05,1.17,'ext_white','',.01)):
            if b-a>.001: box(cl(a-r,e),c-r,z0,cl(b+r,e),d+r,z1,m,skip=sk)
            else: box(a-r,c+r,z0,b+r,d-r,z1,m,skip=sk+'yY')
    W=[(0,-.23),(3.59,-.23),(3.59,-1.73),(10.37,-1.73),(10.37,-.23),(15.58,-.23),(15.58,-1.73),(22.36,-1.73),(22.36,-.23),(SL,-.23)]; E=[(0,14.87),(6.9,14.87),(6.9,16.61),(13.68,16.61),(13.68,14.81),(22.68,14.81),(22.68,16.33),(25.76,16.33),(25.76,14.81),(SL,14.81)]
    for Q in(W,E):
        for p,q in zip(Q,Q[1:]): par(*p,*q)
    for xa in(0,SL-.22): box(xa,y0,-.2,xa+.22,y1,1.05,'ext_light',skip='z'); box(xa-(.05 if xa else 0),y0-.02,1.05,xa+(.22 if xa else .27),y1+.02,1.15,'ext_white')
    box(13.7,6.4,0,22.5,14.7,3.3,'ext_light'); box(13.4,6.1,3.3,22.8,15.0,3.5,'ext_light'); floor(13.55,6.25,22.65,14.85,'ext_roof',3.503); box(15,6.36,.05,16,6.42,2.1,'ext_dark'); box(14.9,6.34,2.1,16.1,6.42,2.2,'ext_white')
    for x in(18.2,20.6): box(x,6.36,2.2,x+1.1,6.42,2.8,'ext_white'); box(x+.06,6.35,2.26,x+1.04,6.37,2.74,'ext_dark')   # maşın otağının pəncərəsi
    ladder=[(17.1,6.3,.3),(17.1,6.3,3.9),(17.55,6.3,3.9),(17.55,6.3,.3)]; tube(ladder,.018,'ext_rail',6)
    for k in range(12): tube([(17.1,6.3,.5+k*.27),(17.55,6.3,.5+k*.27)],.011,'ext_rail',5)
    # ağ perqola (renderdəki kimi)
    for x0,x1 in((3.7,10.4),(15.6,22.3)):
        for x in(x0,(x0+x1)/2,x1): 
            for y in(-1.72,2.2): box(x-.14,y-.14,1.0,x+.14,y+.14,3.5,'ext_white')
        for y in(-1.72,2.2): box(x0-.3,y-.12,3.5,x1+.3,y+.12,3.78,'ext_white')
        for i in range(8): x=x0+i*(x1-x0)/7; box(x-.05,-2.0,3.78,x+.05,2.5,3.96,'ext_white')
    for i,(x,y) in enumerate(((25,5),(26.4,5),(25,7),(2.0,6),(2.0,8))):   # dam kondisionerləri: gövdə, ızqaralı ventilyator, ayaq
        box(x-.45,y-.35,.15,x+.45,y+.35,1.0,'ext_white',.02); lathe([(.30,0),(.30,.03),(.27,.035),(.27,.012),(0,.012)],x,y,1.0,'ext_dark',20); [tube([(x,y,1.034),(x+.28*math.cos(a*pi/4),y+.28*math.sin(a*pi/4),1.034)],.006,'ext_rail',4) for a in range(8)]; box(x-.40,y-.36,.25,x+.40,y-.351,.9,'ext_dark')
        for a in(-.38,.38): box(x+a-.05,y-.4,0,x+a+.05,y+.4,.15,'ext_slab')
    _o0=set(bpy.data.objects)
    # su çəni: polad silindr, qurşaqlar, dayaq
    for x,y in((8.3,8.3),(9.7,8.3),(8.3,9.7),(9.7,9.7)): box(x-.06,y-.06,0,x+.06,y+.06,.42,'ext_rail')
    box(8.1,8.1,.42,9.9,9.9,.50,'ext_rail'); lathe([(.84,.50),(.84,1.0),(.865,1.02),(.84,1.04),(.84,1.6),(.865,1.62),(.84,1.64),(.84,2.2),(.80,2.27),(.30,2.42),(.28,2.50),(0,2.50)],9,9,0,'steel',28); tube([(9.88,9,.62),(10.2,9,.62),(10.2,9,.08),(13.65,9,.08)],.04,'ext_rail',8)
    # havalandırma bacaları: suvaqlı şaxta, metal papaq
    for x,y,w,d,h in((5.6,10.6,1.2,.6,1.25),(11.4,12.2,.7,.7,1.05),(24.6,11.2,1.2,.6,1.25),(12.0,3.6,.7,.7,1.05),(19.4,3.4,1.2,.6,1.25),(3.0,12.6,.6,.6,.95)):
        box(x-w/2,y-d/2,0,x+w/2,y+d/2,h,'ext_light')
        for a in(-1,1):
            for b in(-1,1): box(x+a*(w/2-.06)-.02,y+b*(d/2-.06)-.02,h,x+a*(w/2-.06)+.02,y+b*(d/2-.06)+.02,h+.2,'ext_rail')
        box(x-w/2-.1,y-d/2-.1,h+.2,x+w/2+.1,y+d/2+.1,h+.25,'ext_rail',.01)
    for x,y in((4.4,4.6),(20.6,4.9),(26.6,9.4),(10.9,6.2)): lathe([(.055,0),(.055,.62),(.10,.64),(.10,.74),(0,.80)],x,y,0,'ext_rail',12)
    # peyk antenaları və dirək antenası
    for i,(x,y) in enumerate(((1.0,3.2),(27.6,3.4),(27.4,12.4),(12.6,6.9),(1.2,10.4))):
        with grp() as g: lathe([(.02,0),(.02,.75),(0,.75)],0,0,0,'ext_rail',8); lathe([(0,0),(.16,.012),(.30,.045),(.42,.095),(.425,.10),(.41,.10),(.29,.055),(.15,.02),(0,.008)],0,0,0,'ext_white',24); OBJ[-1].data.transform(Matrix.Translation((0,-.05,.78))@Matrix.Rotation(math.radians(62),4,'X')); tube([(0,-.10,.62),(0,-.52,.86)],.009,'ext_rail',5); box(-.025,-.58,.83,.025,-.50,.91,'ext_white')
        g.put(x=x,y=y,rz=(.5,-.3,.2,1.0,.1)[i])
    tube([(21.8,8,3.5),(21.8,8,7.2)],.03,'ext_rail',8)
    for z,l in((6.9,.9),(6.6,1.1),(6.3,1.3)): tube([(21.8-l/2,8,z),(21.8+l/2,8,z)],.012,'ext_rail',5)
    # kabel lotku və gediş plitələri
    box(2.95,4.0,.10,3.15,12.0,.16,'ext_rail'); [box(2.98,4.0+k*1.6,0,3.12,4.12+k*1.6,.10,'ext_slab') for k in range(6)]
    for k in range(18): box(4.6+k*.62,7.25,.0,5.1+k*.62,7.75,.04,'ext_slab')
    for o in set(bpy.data.objects)-_o0:
        if max(o.dimensions)<1.35 and o.get('lm')=='L': o['lm']='P'   # xırda hissələr təpə işığı ilə
    lamp('POINT',18,4.5,2.8,30,size=.2)
    return dict(cams=[((-12,-24,14),(14,5,0),28)],rooms=[],H=4,stack=[(SL,0,0),(-SL,0,0)])
