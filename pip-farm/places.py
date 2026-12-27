def base(c1,c2,g1,g2,path=None,cp='dfbd82',n=400000,avoid=None,stage=(0,0,4.2,3.2),hh=(.07,.17),yr=(-9,24)):
    CUR[0]='ground'; ground(c1,c2,path,cp); blades(n,g1,g2,*hh,(-14,14),yr,avoid=avoid or path,stage=stage)
def sprinkle(ok,cols=(('ffffff','fff3cf'),('ff6f9f','f9544f'),('6d8bf5','8fb0ff')),n=(220,60,60),yr=(-4.5,14)):
    flowers(scatter(n[0],(-9.5,9.5),yr,ok,1.2),cols[0],(.12,.24),.055,10,name='dai'); flowers(scatter(n[1],(-9.5,9.5),yr,ok,1.2),cols[1],(.16,.30),.06,8,name='f2'); flowers(scatter(n[2],(-9.5,9.5),yr,ok,1.2),cols[2],(.16,.30),.05,6,name='f3')
def dayclouds(k=0): CUR[0]='mid'; cl(-.70+.1*k,.74,6.0,1+k); cl(-.10-.2*k,.93,4.2,2+k); cl(.62,.80-.1*k,5.4,3+k); cl(1.02,.42,3.8,6+k)
def s_farm():
    "the whole farm seen from a rise: opening shot and parades"
    seed(21); CUR[0]='far'; daysky(); sun(-42,42,4.4); camera((0,-10.5,2.15),(0,4,1.75),46)
    road=lambda x,y: np.clip((1.05+.12*np.sin(x*.8+1)-abs(y-.35-.25*np.sin(x*.45)))/.40,0,1); rx=lambda y:1.5+4.6*np.sin(np.clip((y-1)/26,0,1)*4.2)*np.clip((y-1)/9,0,1); road2=lambda x,y: np.clip((.95-.012*np.clip(y,0,40)-abs(x-rx(y)))/.40,0,1)*np.clip((y-.6)/.8,0,1)*np.clip((30-y)/2,0,1); path=lambda x,y: np.maximum(road(x,y),road2(x,y))
    H[0]=lambda x,y: -1.9*np.clip((y-3.5)/16,0,1)**1.3+.02*np.sin(x*1.3)*np.sin(y*.9)*np.clip((y-2)/4,0,1)
    base('4f9f32','6ab83f','4fa536','a6df55',path,'e2c086',420000,yr=(-9,30),stage=(0,.3,9,1.6)); farhills(); ok=lambda x,y: path(np.array(x),np.array(y))<.02
    sprinkle(ok,yr=(-4.5,11)); CUR[0]='mid'; barn(3.2,31,-.18,1.12,0.,False); silo(9.9,34.5,1.7,8.6); house(-9.5,35,.38,1.5); windpump(-17.5,40,9.,False); tractor(-2.6,25.5,.35,1.1)
    for i,(x,y,h,r) in enumerate(((-7.6,9.5,3.0,1.45),(8.8,10.5,3.2,1.6),(-14,24,4.2,2.2),(15.5,27,4.4,2.3),(-3.6,33,4.0,2.0),(17,42,4.6,2.6),(-22,36,4.6,2.6),(-11.4,14.5,3.2,1.6))): tree(x,y,h,r,'3a9636','9bda59',n=20000,sd=20+i,fruit=('e8322c',36,.085) if i in(0,1) else None)
    for x,y,a in((-6.4,21,.5),(-8.6,19.5,.2),(9.4,20,-.4),(11.6,22,.2)): roundbale(x,y,a,.85,1.15)
    A=Acc()
    for i in range(9):                                                             # small sheep and cows far away give the picture life
        x,y=rng.uniform(-13,-4.5) if i<5 else rng.uniform(9,14),rng.uniform(23,30); z=hz(x,y); A.ell((x,y,z+.55),(.55,.38,.38),'fbf8f0' if i%2 else 'f4f4f4',sub=3,wob=.12,sd=i); A.ell((x-.55,y-.05,z+.72),(.19,.15,.18),'4a3b3a' if i%2 else 'e9b9a8')
        for q in(-.3,.3): A.tube([[x+q,y-.12,z],[x+q,y-.12,z+.3]],.06,'4a3b3a',8)
    A.done('herd',vc(.8,.15),0,True); CUR[0]='near'; fence([(-13,2.55),(-6.5,2.45),(-.6,2.5)]); fence([(3.9,2.5),(8,2.5),(13.5,2.6)]); dayclouds(); fgplants(['f8544c','ffffff','ffd23c'])
def puddle(x,y,cx=.7,cy=.9,rx=3.0,ry=1.55): a=np.arctan2((y-cy)/ry,(x-cx)/rx); return np.hypot((x-cx)/rx,(y-cy)/ry)-(1+.07*np.sin(a*3+1)+.05*np.sin(a*5))
def s_mud():
    seed(31); CUR[0]='far'; daysky(); sun(38,44,4.4); camera((0,-10.2,1.78),(0,1.6,1.72),42); mud=lambda x,y: np.clip((.30-puddle(x,y))/.22,0,1)
    H[0]=lambda x,y: .012*np.sin(x*1.7)*np.sin(y*1.3)-.16*np.clip((.02-puddle(x,y))*5,0,1)+.05*np.clip(1-abs(puddle(x,y)-.12)/.14,0,1)+1.2*np.clip((np.hypot(x/1.25,y-2)-14)/22,0,1)**2*3
    base('4f9f32','6ab83f','4fa536','a6df55',mud,'7a5232',400000,avoid=mud,stage=(0,-.5,4.2,2.6)); farhills(seed_=2); a=np.linspace(0,2*np.pi,90,endpoint=False); rr=1+.07*np.sin(a*3+1)+.05*np.sin(a*5); V=np.vstack([[.7,.9,-.045],np.stack([.7+3.05*rr*np.cos(a),.9+1.58*rr*np.sin(a),np.full(90,-.045)],1)]); mesh('mud',V,[[0,i+1,(i+1)%90+1] for i in range(90)],None,liquid('5d3519',.24,.45,1.5,.34,'754725',.25))
    ok=lambda x,y: puddle(np.array(x),np.array(y))>.35 and not(abs(x)<2.6 and -3.4<y<0); sprinkle(ok); CUR[0]='mid'; shed(-4.7,5.0,.34,1.12); trough(4.3,2.9,-.32); signpost(-3.35,2.75,'MUD\nSPA',.14,1.25,1.15); duck(-1.95,1.75,.5,1.15,z=-.04); duck(3.05,1.35,2.6,.8,z=-.04); barrel(-6.6,4.4); bucket(-2.7,2.2,'f2688f'); pumpkin(5.7,3.6,.26); pumpkin(6.15,3.2,.19,'f79a2a'); stones([(3.95,.15),(4.25,.45),(-2.6,.1),(-2.95,.55),(3.4,2.75),(-1.1,2.95)],.10,.22,sd=3)
    tree(-9.6,9.4,3.5,1.7,sd=41); tree(9.4,9.0,3.5,1.7,sd=42,fruit=('e8322c',46,.085)); tree(5.4,14.5,3.6,1.7,'358f3a','8fd158',sd=43)
    for i,(x,y,r) in enumerate(((-7.6,6.4,.5),(2.4,7.0,.42),(7.2,6.6,.5),(-2.4,7.1,.40))): bush(x,y,r,n=3000,sd=50+i,fl=(('ff7fae','ffffff','ffd84a')[i%3],34,.035))
    CUR[0]='far'; barn(12.5,33,-.42,1.,0.,False,'mid'); silo(17.6,35,layer='mid'); CUR[0]='near'; fence([(-13,7.7),(-6,7.6),(0,7.7),(6,7.6),(13,7.8)],'rail','b98a58',1.0); dayclouds(1); fgplants(['ff7ab8','ffffff','ffd23c'])
def s_meadow():
    seed(41); CUR[0]='far'; daysky(); sun(-36,46,4.4); camera((0,-10.0,1.62),(0,1.8,1.85),42); H[0]=lambda x,y: 2.4*np.clip((y-2.2)/15,0,1)**1.5+.35*np.clip((abs(x)-5)/8,0,1)**2+.012*np.sin(x*1.7)*np.sin(y*1.3)
    path=lambda x,y: 0.*x; base('55a637','70bd45','55aa38','b0e35c',None,n=430000,avoid=lambda x,y:0.*x,hh=(.06,.15)); farhills(seed_=4); ok=lambda x,y: not(abs(x)<3.2 and -3.4<y<1.6)
    flowers(scatter(620,(-10,10),(-4.5,17),ok,1.1),['ffffff','fffaf0'],(.12,.26),.062,11,name='dai'); flowers(scatter(120,(-10,10),(-4,16),ok,1.1),['ffd23c','ffe06a'],(.12,.24),.05,8,name='but'); flowers(scatter(90,(-10,10),(-4,16),ok,1.1),['b48cff','c9a6ff'],(.16,.30),.05,6,name='vio')
    CUR[0]='mid'
    for i,(x,y,r) in enumerate(((-3.0,3.3,.86),(-5.3,4.6,.75),(3.6,3.5,.90),(6.2,4.9,.78))): z=hz(x,y); R=np.random.default_rng(i); cs=np.stack([R.uniform(-.8,.8,6)*r,R.uniform(-.35,.35,6)*r,R.uniform(.3,.72,6)*r],1); cs[0]=[0,0,.6*r]; leafball(cs+[x,y,z],np.r_[.78,R.uniform(.42,.6,5)]*r,'efeee6','ffffff',5200,.055,60+i,.92,'snowbush'); leafball(cs+[x,y,z-.03],np.r_[.76,R.uniform(.40,.58,5)]*r,'3f9a34','9fdc55',1700,.055,80+i,.92,'snowleaf')
    tree(-7.6,6.8,3.9,1.95,sd=44,n=34000); swing(-6.5,6.5,4.6); tree(9.2,9.6,3.5,1.7,sd=45,fruit=('e8322c',46,.085)); tree(3.4,16.5,3.4,1.6,'358f3a','8fd158',sd=46); mushrooms([(4.9,2.2),(5.15,2.45),(-4.4,2.4),(-6.9,3.6)],sd=2); stones([(5.5,2.0),(-4.9,1.9)],.14,.26,sd=5); CUR[0]='far'; windpump(-1.6,25,8.2,False,'mid'); house(13.5,30,-.35,1.2,'mid'); CUR[0]='near'; stonewall([(-13,8.6),(-7,8.2),(-2.6,8.4)],.8); stonewall([(-.4,8.4),(5,8.2),(13,8.8)],.8); fence([(-2.6,8.4),(-.4,8.4)],'rail3','b98a58',.85); dayclouds(2); fgplants(['ffffff','ffffff','ffd23c'])
def pnd(x,y,cx=.2,cy=4.9,rx=6.6,ry=3.3): a=np.arctan2((y-cy)/ry,(x-cx)/rx); return np.hypot((x-cx)/rx,(y-cy)/ry)-(1+.05*np.sin(a*3+.5)+.035*np.sin(a*5+1))
def s_pond():
    seed(51); CUR[0]='far'; daysky(); sun(36,46,4.4); camera((0,-9.6,2.05),(0,2.2,1.45),42); H[0]=lambda x,y: .012*np.sin(x*1.7)*np.sin(y*1.3)-.42*np.clip(-pnd(x,y)*3.2+.15,0,1)+1.5*np.clip((np.hypot(x/1.2,y-3)-12)/20,0,1)**2*3
    sand=lambda x,y: np.clip(1-abs(pnd(x,y)+.02)/.07,0,1)*.9; av=lambda x,y: np.maximum((pnd(x,y)<.0)*1.,sand(x,y)*.7); base('4a9a34','62b240','4aa038','9ddc57',sand,'cdb27a',400000,avoid=av); farhills(seed_=6); CUR[0]='ground'; mesh('water',[[-9,.4,-.13],[9.4,.4,-.13],[9.4,9.4,-.13],[-9,9.4,-.13]],[[0,1,2,3]],None,liquid('2ba0b4',.045,.10,1.7,.75,'38b4bd'))
    inp=lambda x,y,m: pnd(np.array(x),np.array(y))<m; P=scatter(30,(-5.8,6.2),(2.3,7.6),lambda x,y: inp(x,y,-.16) and not(abs(x-.9)<1.0 and abs(y-2.75)<.7)); lilypads(P,3,-.12,.34); ok=lambda x,y: not inp(x,y,.10) and not(abs(x)<3.2 and -3.4<y<1.3); sprinkle(ok,(('ffffff','fff3cf'),('ffd23c','ffe06a'),('b48cff','8fb0ff')))
    CUR[0]='mid'; reeds([(p[0],p[1]) for p in scatter(150,(-7.4,-4.6),(2.2,7.6),lambda x,y: abs(pnd(np.array(x),np.array(y)))<.16)],(.7,1.5),1); reeds([(p[0],p[1]) for p in scatter(130,(4.6,7.6),(2.6,7.8),lambda x,y: abs(pnd(np.array(x),np.array(y)))<.16)],(.7,1.5),2); reeds([(p[0],p[1]) for p in scatter(150,(-6,6),(7.2,8.9),lambda x,y: abs(pnd(np.array(x),np.array(y))-.02)<.10)],(.6,1.2),3)
    a=np.linspace(0,2*np.pi,64); sp=[(.2+6.75*(1+.05*np.sin(q*3+.5)+.035*np.sin(q*5+1))*np.cos(q)+rng.normal(0,.10),4.9+3.42*(1+.05*np.sin(q*3+.5)+.035*np.sin(q*5+1))*np.sin(q)+rng.normal(0,.08)) for q in a if not(4.35<q<5.1)]; stones(sp[::1],.10,.26,'b3b0b8',4)
    J=Acc(); dv=np.array([-.42,.907]); sv=np.array([.907,.42]); o=np.array([4.1,.9]); R=np.random.default_rng(3)
    for i in range(13): p=o+dv*(i*.27); J.box((p[0],p[1],.17),(1.15,.245,.055),S('c59a63')*R.uniform(.85,1.12),rz(math.atan2(sv[1],sv[0])))
    for i in(0,5,11):
        for sd in(-1,1): p=o+dv*(i*.27)+sv*sd*.54; J.tube([[*p,-.4],[*p,.62 if sd>0 else .34]],.062,'a9794a',12)
    J.done('jetty',vc(**WOOD),.012); bucket(4.55,.25,'f2688f'); tree(-8.8,8.8,3.8,1.9,sd=52,n=32000); tree(8.9,9.6,3.7,1.8,sd=53); tree(1.4,14.5,3.4,1.6,'358f3a','8fd158',sd=54); tree(-3.6,15.5,3.8,1.8,'358f3a','8fd158',sd=55); mushrooms([(-4.9,.6),(-5.2,.35),(5.9,.9)],sd=4)
    for i,(x,y,r) in enumerate(((-6.9,1.9,.5),(7.2,1.7,.5),(5.2,9.6,.5),(-1.2,9.9,.42))): bush(x,y,r,n=3000,sd=70+i,fl=(('ff7fae','ffffff','ffd84a')[i%3],34,.035))
    barn(-12.5,35,.42,1.,0.,False); silo(-7.4,37); CUR[0]='near'; dayclouds(3); fgplants(['ff9ccb','ffffff','ffd23c'],('3f9434','97d957'))
def s_hay():
    "inside the barn"
    seed(61); global PROBE; PROBE=(0,-.6,1.2); CUR[0]='far'; sky([(0,'fff1d6'),(1,'9fd2f5'),(.3,'dff0fb')],1.0); sun(-26,29,6.4,'ffdfa8',3); camera((0,-9.8,1.85),(0,2,1.95),42); R=np.random.default_rng(2); H[0]=lambda x,y:0.*x; CUR[0]='ground'; F=Acc()
    for i in range(34):
        x=-7.4+i*.44; y0=-13.; k=0
        while y0<7: L=R.uniform(2.2,4.2); F.box((x,y0+L/2,-.03),(.425,L-.02,.06),S('cf9b60')*R.uniform(.80,1.12)); y0+=L
    F.done('floor',vc(**WOOD),.008); W=Acc(); wc=S('c98850')
    for i in range(38): x=-7.2+i*.385; W.box((x,6.6+R.normal(0,.012),3.4),(.355 if i%5==2 else .381,.07,6.8),wc*R.uniform(.74,1.12)) if not(1.9<x<3.9) else (W.box((x,6.6,1.0),(.355,.07,2.0),wc*R.uniform(.74,1.12)),W.box((x,6.6,5.2),(.355,.07,3.2),wc*R.uniform(.74,1.12)))
    for sd in(-1,1):
        for i in range(38): W.box((sd*7.35,-7.6+i*.385,3.4),(.07,.355,6.8),wc*R.uniform(.74,1.12))
    W.done('wall',vc(.65,.2,grain=.2,gs=(3,3,.5),bump=.2),.01); B=Acc()                    # posts, beams and braces
    for x in(-4.9,0.,4.9): B.box((x,6.35,3.2),(.30,.34,6.4),S('8d5a30')*R.uniform(.9,1.1)) if x else None
    for x in(-4.9,4.9): B.box((x,1.2,3.3),(.32,.32,6.6),S('8d5a30')*R.uniform(.9,1.1)); B.beam((x,1.2,3.6),(x-np.sign(x)*1.3,1.2,4.75),.2,.2,S('85552d'))
    for y in(1.2,6.2): B.box((0,y,4.85),(14.6,.30,.34),S('8d5a30')*R.uniform(.9,1.1))
    for i in range(12): B.box((-6.6+i*1.2,3.0,5.12),(.16,8.,.20),S('7d4f2a')*R.uniform(.85,1.1))
    B.done('beams',vc(**WOOD),.03); Lf=Acc()
    for i in range(18): Lf.box((-7.2+.20+i*.24,5.2,3.05),(.225,2.7,.07),S('b0713f')*R.uniform(.8,1.1))
    Lf.box((-5.1,3.86,2.98),(4.4,.14,.24),'8d5a30'); Lf.done('loft',vc(**WOOD),.01); CUR[0]='mid'; La=Acc()                          # ladder to the loft
    for sd in(-1,1): La.beam((-3.35+sd*.27,2.95,0),(-3.35+sd*.27,3.80,3.55),.09,.06,'d3a366',up=(0,1,0))
    for i in range(9): f=(i+.7)/9.6; La.tube([[-3.63,2.95+.85*f,3.55*f],[-3.07,2.95+.85*f,3.55*f]],.028,'c4935a',8)
    La.done('ladder',vc(**WOOD),.01); Wn=Acc()                                          # window with a view
    for x in(1.98,2.9,3.82): Wn.box((x,6.52,2.8),(.12,.14,1.75),WHITE)
    for z in(1.98,2.80,3.62): Wn.box((2.9,6.50,z),(1.95,.16,.12),WHITE)
    Wn.done('window',vc(**PAINT),.015); CUR[0]='far'; sky_=mesh('view',[[-1,9,-1],[7,9,-1],[7,9,7],[-1,9,7]],[[0,1,2,3]],None,emit('8fd2fa',1.5)); farhill(2.6,8.8,4.5,.8,2.5,'6dbb4a','93d65c',5); CUR[0]='mid'
    haypile(1.0,3.7,1.9,1.35,30000,3,ry=.75); haypile(-5.6,5.3,1.5,.7,9000,4); haypile(5.6,5.0,1.7,.9,14000,5); CUR[0]='mid'
    for x,y,z,a in((-5.9,2.7,.31,0),(-6.0,2.1,.31,.05),(-5.95,2.45,.92,-.05),(-6.3,1.1,.31,.4),(-6.3,4.9,3.42,0),(-5.2,4.8,3.42,.1),(-5.8,4.85,4.03,.05),(-4.1,4.9,3.42,-.08),(5.7,2.6,.31,.0),(5.9,2.0,.31,-.1),(6.3,2.35,.92,.08),(5.9,3.4,.31,.05),(6.0,3.1,.92,0),(6.1,2.7,1.53,.05),(4.75,2.9,.31,.35)): bale(x,y,z,a,abs_=True)
    loosestraw(2600,(-6.8,6.8),(-6,6)); lantern(-1.75,1.0,3.35,E=70); lantern(3.1,1.0,3.45,E=70); A=Acc(); A.tube([[-1.75,1.0,3.94],[-1.75,1.0,4.70]],.012,'39424f',6); A.tube([[3.1,1.0,4.04],[3.1,1.0,4.70]],.012,'39424f',6); A.done('hang',vc(.4),0,True); barrel(4.1,5.6); barrel(-4.2,4.7,.31,.78,c='a5683a'); milkcan(-3.95,3.55); yarn(-2.25,1.9,.24,'ff6fa3'); yarn(3.35,1.75,.20,'58b7f0'); yarn(3.80,2.05,.15,'ffc928'); crate(-2.75,4.4,.1,None); T=Acc()
    for x,k in((4.35,0),(4.75,1),(-1.2,2)): T.tube([[x,6.42,.9+.5*(k==2)],[x+.02,6.42,3.1]],.026,'d3a366',8); T.box((x,6.42,.75+.5*(k==2)),(.34 if k else .26,.04,.34 if k else .10),'7d8792')
    t=np.linspace(0,2*np.pi*4,90); T.tube(np.stack([-2.25+(.22+.012*t/6)*np.cos(t),6.40-.004*t,2.65+(.27+.012*t/6)*np.sin(t)],1),.020,'e3c995',8,False); T.done('tools',vc(**WOOD),0,True)
    CUR[0]='mid'; fr=Acc(); [fr.box((sd*6.4,-7.6,3.4),(2.4,.2,6.8),'9a6236') for sd in(-1,1)]; fr.box((0,-.3,6.95),(14.8,14.6,.1),'9a6236'); o=fr.done('front',vc(.7)); LAYER[o.name]='none'; area((1.5,-8.5,6.0),(0,2,1.5),620,8,3,'ffeed6'); CAM['fgnone']=1
def s_sun():
    seed(71); CUR[0]='far'; daysky(); sun(-38,42,4.5,'ffeecb'); camera((0,-9.8,1.62),(0,1.8,1.80),42); H[0]=lambda x,y: .012*np.sin(x*1.7)*np.sin(y*1.3)+.9*np.clip((y-3)/14,0,1)**1.4+1.2*np.clip((np.hypot(x/1.25,y-2)-15)/22,0,1)**2*3
    path=lambda x,y: np.clip((1.55+.14*np.sin(x*.9)-abs(y+.55))/.45,0,1); soil=lambda x,y: np.maximum(path(x,y),.55*((y>1.4)&(y<15))); base('4f9f32','6ab83f','4fa536','a6df55',soil,'d9b277',360000,avoid=lambda x,y: np.maximum(path(x,y),.35*((y>1.4)&(y<15)))); farhills(seed_=8); ok=lambda x,y: path(np.array(x),np.array(y))<.02 and y<1.6; sprinkle(ok,n=(120,40,40),yr=(-6,1.5)); stones(scatter(90,(-8,8),(-2,1),lambda x,y: path(np.array(x),np.array(y))>.5),.012,.032,'cdb591',3,.45)
    CUR[0]='mid'; V_=[sunflower(500+3*i,500,rng.uniform(1.35,1.75),rng.uniform(.34,.44),i+1,layer='none') for i in range(9)]; xs=np.arange(-11,11.1,.82)
    for r in range(11):
        y=2.05+r*.86
        for x in xs+(.41 if r%2 else 0):
            x_=x+rng.normal(0,.10); y_=y+rng.normal(0,.10)
            if r<3 and abs(x_-.75)<(.98 if r<2 else .5): continue
            if abs(x_+3.75)<.75 and r<2: continue
            i=int(rng.integers(9)); o=V_[i]; s=rng.uniform(.86,1.12)*(1+.02*r); n=inst(o,x_-(500+3*i)*s,y_-500*s,hz(x_,y_)-hz(500+3*i,500)*s,0,s,layer='mid' if r<4 else 'mid')
    for o in V_: o.hide_render=True; bpy.data.objects.remove(o)
    scarecrow(-3.75,2.1,.12); crate(4.6,1.45,.2,'ffd23a',n=16); bucket(-5.3,1.35,'4f9fd8'); tree(-10.4,12.5,3.8,1.9,sd=72); tree(10.8,13.4,3.8,1.9,sd=73); barn(9.5,38,-.30,1.05,0.,False); silo(15,40); windpump(-9,40,9.,False); CUR[0]='near'; dayclouds(4); fgplants(['ffd23c','ffb80f','ffffff'],hmul=1.05)
PLACES=dict(yard=s_yard,eve=s_yard,farm=s_farm,mud=s_mud,meadow=s_meadow,pond=s_pond,hay=s_hay,sun=s_sun)
