"""Things on the farm. Every function takes a place and builds one finished object (or a few)."""
from blib import *
import blib
def rz(a): return rot('z',a)
def BM(x,y,z,a=0.,s=1.): return TM((x,y,z),rz(a),s)
WHITE='fbf6ea'; RED='c8281f'; WOODC='b98a58'
# ---------------- barn ----------------
def roofz(x,eave=3.9,w=4.2,kx=2.75,kz=6.0,top=7.2):
    x=abs(x); return top+(kz-top)*x/kx if x<kx else kz+(eave-kz)*(x-kx)/(w-kx)
DOOR_W=1.80; DOOR_H=3.35
def barn(x,y,a=0.,s=1.,door=0.,inside=True,layer=None,detail=True,red=RED,doors=True):
    R=np.random.default_rng(3); M=BM(x,y,hz(x,y)-.02,a,s); w,dp=4.2,8.6; rc=S(red)
    A=Acc(M); n=26; xs=np.linspace(-w,w,n+1)                                      # front of upright planks, cut out for the doors
    for i in range(n):
        x0,x1=xs[i]+.006,xs[i+1]-.006; z0=DOOR_H if (x0+x1)/2>-DOOR_W and (x0+x1)/2<DOOR_W else 0.; c=rc*R.uniform(.86,1.12); f=R.normal(0,.006)
        for za in ([z0] if True else []): A.hexa([[x0,-.05+f,za],[x1,-.05+f,za],[x1,.05,za],[x0,.05,za],[x0,-.05+f,roofz(x0)],[x1,-.05+f,roofz(x1)],[x1,.05,roofz(x1)],[x0,.05,roofz(x0)]],c)
    for sd in(-1,1):                                                             # long sides
        for i in range(24): y0,y1=dp*i/24+.006,dp*(i+1)/24-.006; A.box((sd*w,(y0+y1)/2,1.95),(.10,y1-y0,3.9),rc*R.uniform(.86,1.12))
    for i in range(n): x0,x1=xs[i]+.006,xs[i+1]-.006; A.hexa([[x0,dp-.05,0],[x1,dp-.05,0],[x1,dp+.05,0],[x0,dp+.05,0],[x0,dp-.05,roofz(x0)],[x1,dp-.05,roofz(x1)],[x1,dp+.05,roofz(x1)],[x0,dp+.05,roofz(x0)]],rc*.55*R.uniform(.86,1.12))
    A.done('barn',vc(.55,.28,grain=.14,gs=(3,3,.6),bump=.10),.012*s,layer=layer,seg=2)
    T=Acc(M); tr=S(WHITE); P=[(-w,3.9),(-2.75,6.0),(0,7.2),(2.75,6.0),(w,3.9)]       # white trim
    for sd in(-1,1): T.box((sd*(w-.10),-.09,1.95),(.30,.12,3.9),tr); T.box((sd*(DOOR_W+.13),-.10,DOOR_H/2+.06),(.26,.14,DOOR_H+.12),tr)
    T.box((0,-.11,DOOR_H+.26),(2*DOOR_W+.86,.18,.28),tr); T.box((0,-.13,DOOR_H+.44),(2*DOOR_W+1.05,.24,.08),tr); T.box((0,-.085,3.98),(2*w,.09,.16),tr) if False else None
    Q=np.array(P,float); d=np.diff(Q,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; nn=np.stack([-d[:,1],d[:,0]],1); mt=np.vstack([nn[:1],(nn[:-1]+nn[1:])/(1+(nn[:-1]*nn[1:]).sum(1))[:,None],nn[-1:]]); Q[0]-=d[0]*.42; Q[-1]+=d[-1]*.42
    for i in range(4):
        o0,o1,i0,i1=Q[i]+mt[i]*.27,Q[i+1]+mt[i+1]*.27,Q[i]-mt[i]*.10,Q[i+1]-mt[i+1]*.10; T.hexa([[i0[0],-.60,i0[1]],[i1[0],-.60,i1[1]],[i1[0],-.44,i1[1]],[i0[0],-.44,i0[1]],[o0[0],-.60,o0[1]],[o1[0],-.60,o1[1]],[o1[0],-.44,o1[1]],[o0[0],-.44,o0[1]]],tr)
    lz=4.95                                                                        # hay loft hatch
    T.box((0,-.09,lz),(1.62,.12,1.5),tr); T.done('trim',vc(**PAINT),.018*s,layer=layer)
    B=Acc(M); B.box((0,-.13,lz),(1.32,.10,1.2),S('3a2016')); B.done('hatch',vc(.8,.1),0,layer=layer)
    T=Acc(M)
    for sd in(-1,1): T.beam((-.62,-.19,lz-sd*.56),(.62,-.19,lz+sd*.56),.13,.05,tr);
    T.box((0,-.19,lz),(.12,.05,1.2),tr);
    for sd in(-1,1): T.box((0,-.205,lz+sd*.56),(1.32,.05,.12),tr); T.box((sd*.6,-.215,lz),(.12,.05,1.235),tr)
    T.done('trim2',vc(**PAINT),.012*s,layer=layer)
    if detail:
        G=Acc(M); G.beam((0,.2,6.55),(0,-1.15,6.55),.16,.16,S('8a5a34'),up=(0,0,1)); G.tube([[0,-1.0,6.47],[0,-1.0,5.95]],.022,'d9c08a',8); G.torus((0,-1.0,5.86),.10,.028,'6b6f78',rot('x',math.pi/2)); G.done('hoist',vc(**WOOD),.012*s,layer=layer)
    F=Acc(M); q=0                                                                   # roof: rows of shingles
    for (xa,za),(xb,zb) in zip(P[:-1],P[1:]):
        up=za<zb; lo_=(xa,za) if up else (xb,zb); hi_=(xb,zb) if up else (xa,za); d=np.array([hi_[0]-lo_[0],0,hi_[1]-lo_[1]]); Ls=np.linalg.norm(d); d/=Ls; nrm=np.array([-d[2],0,d[0]]); nrm*=np.sign(nrm[2]); rows=max(4,int(round(Ls/.34))); cols=26
        for i in range(rows):
            for j in range(-1,cols):
                yy=-.42+(dp+.9)*(j+.5*(i%2)+.5)/cols;
                if yy<-.40 or yy>dp+.42: continue
                c=S('6d5160')*R.uniform(.78,1.22)*[1,.96,.98]; p=np.array([lo_[0],yy,lo_[1]])+d*(i+.42)*Ls/rows+nrm*(.115); F.box(p,(Ls/rows*1.30,(dp+.9)/cols*.955,.055),c,np.stack([d*1.,np.array([0,1.,0]),np.cross(d,[0,1.,0])],1)@rot('y',.10*(1 if up else 1)))
    F.beam((0,-.46,7.36),(0,dp+.46,7.36),.34,.10,S('5b4150'),up=(0,0,1)); F.done('roof',vc(.75,.2,var=.10,gs=(4,4,4)),.012*s,layer=layer,seg=2)
    if inside:
        I=Acc(M);
        for i in range(12): I.box((-w+.35+i*.70,dp/2,-.0),(.68,dp-.1,.06),S('a9794a')*R.uniform(.8,1.1))
        for yy in(1.6,4.2,6.8):
            for sd in(-1,1): I.box((sd*2.35,yy,1.9),(.24,.24,3.8),S('9a6a40')*R.uniform(.9,1.1)); I.beam((sd*2.35,yy,3.0),(sd*1.3,yy,3.75),.16,.16,S('8d6038'))
            I.box((0,yy,3.85),(8.2,.24,.26),S('94643a'))
        I.done('inside',vc(**WOOD),.02*s,layer=layer); Q=(M@np.array([0,3.6,2.9,1]))[:3]; lamp(Q,190*s*s,'ffc67a',.25)
        for (hx,hy,hzz,ha) in((-3.1,2.6,.32,0),(-3.0,2.7,.95,.15),(-3.2,4.0,.32,-.1),(3.1,2.9,.32,.1),(3.15,4.2,.32,0),(3.0,3.5,.95,-.1),(-1.0,7.4,.32,0),(.6,7.5,.32,.1),(-.2,7.45,.95,0)): p=(M@np.array([hx,hy,hzz,1]))[:3]; bale(*p,a+ha,s,layer=layer,abs_=True)
    if doors:
        for sd in(-1,1): bdoor(M,sd,door,s,layer)
    return M
def bdoor(M,sd,ang,s=1.,layer=None,red='d2382c'):
    "one leaf, hinged at the outer edge; ang in degrees, opens towards the viewer"
    R=np.random.default_rng(8+sd); D=Acc(M@TM((sd*DOOR_W,-.10,.04),rz(sd*math.radians(ang)))); W=DOOR_W-.02; Hh=DOOR_H-.08; rc=S(red); n=7
    for i in range(n): x0,x1=W*i/n+.004,W*(i+1)/n-.004; D.box((-sd*(x0+x1)/2,0,Hh/2),(x1-x0,.07,Hh),rc*R.uniform(.88,1.1))
    D.done('door',vc(.5,.3,grain=.12,gs=(3,3,.6),bump=.1),.010*s,layer=layer,seg=2); T=Acc(M@TM((sd*DOOR_W,-.10,.04),rz(sd*math.radians(ang)))); tr=S(WHITE)
    for z in(.11,Hh/2,Hh-.11): T.box((-sd*W/2,-.056,z),(W-.404,.05,.20),tr)
    for x in(.10,W-.10): T.box((-sd*x,-.055,Hh/2),(.20,.05,Hh),tr)
    for za,zb in((.2,Hh/2-.1),(Hh/2+.1,Hh-.2)): T.beam((-sd*.24,-.049,za+.03),(-sd*(W-.24),-.049,zb-.03),.15,.040,tr)
    T.done('doortrim',vc(**PAINT),.014*s,layer=layer); G=Acc(M@TM((sd*DOOR_W,-.10,.04),rz(sd*math.radians(ang))));
    for z in(.5,2.8): G.box((-sd*.22,-.085,z),(.46,.02,.07),'3c3f47')
    G.torus((-sd*(W-.26),-.12,1.62),.085,.02,'e0b040',rot('x',math.pi/2)); G.ell((-sd*(W-.26),-.10,1.71),(.04,.04,.04),'e0b040'); G.done('hinge',vc(.3,.5,metal=.6),.006*s,layer=layer)
def lantern(x,y,z,layer=None,E=30,s=1.):
    A=Acc(); A.lathe([(0,.02),(.13,.02),(.13,.06),(.10,.08)],'39424f',20,(x,y,z),sc=(s,s)); A.lathe([(.11,.33),(.13,.34),(.05,.46),(.02,.50),(0,.50)],'39424f',20,(x,y,z));
    for k in range(4): a=k*math.pi/2+.4; A.tube([[x+.115*math.cos(a),y+.115*math.sin(a),z+.05],[x+.115*math.cos(a),y+.115*math.sin(a),z+.35]],.009,'39424f',6)
    A.torus((x,y,z+.55),.06,.012,'39424f',rot('x',math.pi/2),20,8); A.done('lantern',vc(.35,.5,metal=.5),0,True,layer); G=Acc(); G.lathe([(0,.08),(.09,.08),(.10,.2),(.09,.33),(0,.33)],'ffd98f',20,(x,y,z)); G.done('glow',emit('ffcb70',5.),0,True,layer)
    if E: lamp((x,y-.25,z+.2),E,'ffc070',.12)
def silo(x,y,r=1.5,h=7.6,layer=None):
    z=hz(x,y); A=Acc(); n=15; prof=[];c=[]
    for i in range(n): z0=h*i/n; prof+=[(r,z0+.02),(r*1.012,z0+.06),(r*1.012,z0+h/n-.06),(r,z0+h/n-.02)]; k=S('dfe6ea')*(1. if i%2 else .93); c+=[k*.8,k,k,k*.8]
    A.lathe(prof,c,64,(x,y,z)); t=np.linspace(0,np.pi/2,14); A.lathe([(r*1.05*math.cos(a),h+.05+r*.92*math.sin(a)) for a in t],[S('c94a3c')*(.86+.2*(i%2)) for i in range(14)],64,(x,y,z)); A.lathe([(r*1.06,h-.05),(r*1.09,h-.02),(r*1.09,h+.10),(r*1.05,h+.12)],'f4f1e8',64,(x,y,z)); A.ell((x,y,z+h+r*.92+.12),(.12,.12,.16),'f4f1e8')
    for sd in(-1,1): A.tube([[x+sd*.2,y-r-.08,z],[x+sd*.2,y-r-.08,z+h]],.028,'9aa3ad',8)
    for i in range(int(h/.36)): A.tube([[x-.2,y-r-.08,z+.2+i*.36],[x+.2,y-r-.08,z+.2+i*.36]],.022,'9aa3ad',8)
    A.done('silo',vc(.38,.45),0,True,layer)
def windpump(x,y,h=7.,rotor=True,layer=None,s=1.):
    z=hz(x,y); A=Acc(BM(x,y,z,0.35,s)); b=1.05; t=.16
    for sx in(-1,1):
        for sy in(-1,1): A.beam((sx*b,sy*b,0),(sx*t,sy*t,h),.09,.09,'f2ede0')
    for i in range(6):
        f0=i/6; f1=(i+1)/6; w0=b+(t-b)*f0; w1=b+(t-b)*f1
        for sg in(-1,1):
            A.beam((-w0,sg*w0,h*f0),(w0,sg*w0,h*f0),.05,.05,'f2ede0'); A.beam((sg*w0,-w0,h*f0),(sg*w0,w0,h*f0),.05,.05,'f2ede0',up=(1,0,0)); A.beam((-w0,sg*w0,h*f0),(w1,sg*w1,h*f1),.04,.04,'e6dfcf')
    A.box((0,0,h+.05),(.5,.5,.10),'d9553f'); A.box((0,.65,h+.35),(.06,1.1,.10),'cfd6dc'); A.ext([(-.0,-.42),(.95,-.52),(.75,0),(.95,.52),(0,.42)],.04,'d9553f',TM((0,1.05,h+.38),rot('z',math.pi/2))); A.done('pump',vc(**PAINT),.008*s,layer=layer); c=np.array([x,y,z])+rz(.35)@np.array([0,-.35,h+.38])*s
    if rotor: windrotor(c,.35,1.55*s,0.,layer)
    return c
def windrotor(c,a,r,ang,layer=None):
    A=Acc(TM(c,rz(a)@rot('y',ang),r)); n=16
    for i in range(n):
        q=2*np.pi*i/n; R=rot('y',q); w0,w1=.055,.17; P=np.array([[-w0,-.03,.22],[w0,.03,.22],[w1,.07,1.],[-w1,-.07,1.]]); P2=P+[0,.012,0]; A.hexa((np.vstack([P,P2]))@R.T,S('d9553f') if i%4==0 else S('f7f3ea'))
    for rr in(.42,.86): A.torus((0,.06,0),rr,.012,'b9c0c8',rot('x',math.pi/2),48,8)
    A.ell((0,-.02,0),(.10,.08,.10),'d9553f'); A.done('rotor',vc(**PAINT),0,layer=layer)
def house(x,y,a=0.,s=1.,layer=None):
    M=BM(x,y,hz(x,y)-.05,a,s); A=Acc(M); A.box((0,0,1.4),(4.6,3.6,2.8),'fff3d6'); A.ext([(-2.3,2.8),(2.3,2.8),(0,4.7)],3.6,'fff3d6'); A.box((1.3,.5,4.5),(.5,.5,1.4),'c0654e'); A.done('house',vc(**PAINT),.03*s,layer=layer); T=Acc(M);
    for sd in(-1,1): T.beam((sd*2.7,0,2.45),(0,0,4.88),4.3,.16,S('4f7fb8'),up=(sd*.6,0,.8))
    T.done('hroof',vc(.6,.2,var=.1),.03*s,layer=layer); D=Acc(M); D.box((0,-1.84,.95),(.95,.1,1.9),'4f7fb8')
    for sx in(-1.45,1.45): D.box((sx,-1.84,1.5),(.95,.08,.95),'ffffff'); D.box((sx,-1.87,1.5),(.78,.08,.78),'9fd3ee'); D.box((sx,-1.9,1.5),(.06,.08,.8),'ffffff'); D.box((sx,-1.9,1.5),(.8,.08,.06),'ffffff'); D.box((sx,-1.98,.95),(1.05,.25,.16),'b5653f')
    D.box((0,-1.84,3.6),(.7,.08,.7),'ffffff'); D.box((0,-1.87,3.6),(.52,.08,.52),'9fd3ee'); D.done('hdet',vc(**PAINT),.02*s,layer=layer)
def tractor(x,y,a=0.,s=1.,body='2f7fd6',wheel='f2c230',layer=None):
    M=BM(x,y,hz(x,y),a,s); A=Acc(M); b=S(body)                                          # nose points to -x
    A.box((-.95,0,1.02),(1.55,.72,.62),b); A.box((-.95,0,1.36),(1.50,.62,.10),b*1.05); A.box((.40,0,.92),(1.25,.86,.40),b*.92); A.box((.92,0,1.25),(.24,.8,.55),b); A.done('tr',vc(**GLOSS),.075*s,layer=layer,seg=4); B=Acc(M)
    B.box((-1.75,0,1.02),(.07,.60,.50),'3b4350');
    for i in range(5): B.box((-1.80,0,.82+i*.10),(.05,.52,.035),'d9dee4')
    B.box((-.5,0,.62),(2.6,.34,.24),'3b4350'); B.box((-1.35,0,.55),(.16,1.12,.12),'3b4350'); B.box((.62,0,1.24),(.44,.56,.12),'3a3230'); B.box((.84,0,1.52),(.12,.56,.52),'3a3230'); B.tube([[-.45,.0,1.34],[-.10,0,1.66]],.028,'3b4350',10); B.torus((-.06,0,1.70),.21,.028,'2a2d33',rot('y',-.72)); B.tube([[-1.15,.26,1.4],[-1.15,.26,2.05]],.05,'5a626e',14); B.tube([[-1.15,.26,2.0],[-1.15,.26,2.12]],.065,'3b4350',14); B.done('trd',vc(.4,.4),.02*s,layer=layer)
    for sd in(-1,1):
        L=Acc(M); L.ell((-1.76,sd*.26,1.30),(.06,.10,.10),'fff6d0'); L.done('light',vc(**GLOSS),0,True,layer)
        for (wx,wr,ww,wy) in((.62,.80,.36,.72),(-1.35,.46,.22,.62)):
            W=Acc(M@TM((wx,sd*wy,wr),rot('x',math.pi/2))); W.torus((0,0,0),wr*.76,wr*.245,'2c2f36',None,56,16); n=20 if wr>.6 else 16
            for i in range(n): q=2*np.pi*i/n; W.box((wr*.985*math.cos(q),wr*.985*math.sin(q),0),(.055*wr/.8+.02,.10*wr/.8,ww*.95),'24272d',rz(q)@rot('x',.35*(1 if i%2 else -1)))
            W.done('tyre',vc(.8,.2),.008*s,True,layer); Wc=Acc(M@TM((wx,sd*wy,wr),rot('x',math.pi/2))); Wc.lathe([(0,.09),(wr*.16,.09),(wr*.18,.05),(wr*.50,.03),(wr*.58,.10),(wr*.62,.10),(wr*.62,-.10),(wr*.58,-.10),(wr*.5,-.03),(wr*.18,-.05),(wr*.16,-.09),(0,-.09)],wheel,36);
            for i in range(6): q=i*np.pi/3; Wc.ell((wr*.34*math.cos(q),wr*.34*math.sin(q),0),(.035,.035,.07),'ffffff',sub=2)
            Wc.done('rim',vc(**GLOSS),0,True,layer)
        F=Acc(M); t=np.linspace(-.15,np.pi*.80,12); wy=.72; V=[]
        for q in t: V+=[[.62+.93*math.cos(q),sd*(wy-.24),.80+.93*math.sin(q)],[.62+.93*math.cos(q),sd*(wy+.24),.80+.93*math.sin(q)],[.62+.98*math.cos(q),sd*(wy+.24),.80+.98*math.sin(q)],[.62+.98*math.cos(q),sd*(wy-.24),.80+.98*math.sin(q)]]
        I=np.arange(48).reshape(12,4); J=np.roll(I,-1,1); F.add(V,np.vstack([np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4),[I[0]],[I[-1][::-1]]]),None,b); F.done('fender',vc(**GLOSS),.015*s,layer=layer)
# ---------------- straw ----------------
STRAW=('d8a93c','f6da7a')
def strands(P,N,L,lay=.8,w=.006,c=STRAW,R=None,name='straw',layer=None,droop=.0):
    "loose straws lying along a surface"
    R=R or rng; P=np.asarray(P,float); N=np.asarray(N,float); m=len(P); t=np.cross(N,R.normal(size=(m,3))); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; d=t*lay+N*(1-lay); d+=R.normal(0,.12,(m,3)); d/=np.linalg.norm(d,axis=1)[:,None]; b=np.cross(d,N); b/=np.linalg.norm(b,axis=1)[:,None]+1e-9; L=(L*R.uniform(.5,1.4,m))[:,None]; q=P+N*.004; e=q+d*L; e[:,2]-=droop*L[:,0]; mdl=(q+e)/2+N*L*.10; V=np.stack([q-b*w,q+b*w,mdl+b*w,mdl-b*w,e+b*w*.7,e-b*w*.7],1).reshape(-1,3); o=np.arange(m)[:,None]*6; c0,c1=S(c[0]),S(c[1]); f=R.uniform(0,1,m)[:,None]; C=np.repeat((c0*(1-f)+c1*f)*R.uniform(.8,1.15,(m,1)),6,0); return mesh(name,V,[np.concatenate([o+[0,1,2,3],o+[3,2,4,5]])],C,vc(.6,.25,.25),False,0,layer)
def bale(x,y,z=.33,a=0.,s=1.,layer=None,abs_=False,n=1500):
    "small square bale with two strings"
    M=TM((x,y,z if abs_ else hz(x,y)+z*s),rz(a),s); w,d,h=1.16,.62,.60; A=Acc(M); g=9; R=np.random.default_rng(int(abs(x*31+y*17+z*7))+1)
    for i in range(g): A.box((-w/2+w*(i+.5)/g,0,0),(w/g*1.01,d*R.uniform(.955,1.0),h*R.uniform(.955,1.0)),S('dcae48')*R.uniform(.85,1.1))
    A.done('bale',vc(.85,.12,var=.22,gs=(9,9,9),bump=.5),.03*s,layer=layer); T=Acc(M)
    for k in(-.27,.27): T.tube([[k,-d/2-.012,-h/2-.012],[k,d/2+.012,-h/2-.012],[k,d/2+.012,h/2+.012],[k,-d/2-.012,h/2+.012],[k,-d/2-.012,-h/2-.012]],.011,'b5482f',6)
    T.done('string',vc(.6,.2),0,True,layer); f=R.integers(0,6,n); u=R.uniform(-.5,.5,(n,2)); ax=f//2; sg=(f%2)*2-1; P=np.zeros((n,3));N=np.zeros((n,3)); dim=np.array([w,d,h])
    for k in range(3): m=ax==k; o=[j for j in range(3) if j!=k]; P[m,k]=sg[m]*dim[k]/2; N[m,k]=sg[m]; P[np.ix_(m,o)]=u[m]*dim[o]
    strands(P@M[:3,:3].T+M[:3,3],N@rz(a).T,.13*s,.88,.0055*s,R=R,layer=layer)
def roundbale(x,y,a=0.,r=.72,w=1.05,layer=None):
    z=hz(x,y); R=np.random.default_rng(int(abs(x*13+y*29))+3); Rm=rz(a)@rot('x',math.pi/2); A=Acc(TM((x,y,z+r*.97),Rm)); p=[(0,-w/2)]+[(r*(1-i/9),-w/2+.018*(i%2)) for i in range(8,-1,-1)]; p=[(0,-w/2+.02)]+[(r*i/9,-w/2+.022*(i%2)) for i in range(1,10)]; prof=p+[(r,-w/2+.05),(r*1.01,0),(r,w/2-.05)]+[(q,-zz) for q,zz in p[::-1]]; A.lathe(prof,[S('d9a93f')*(.82 if i%2 else 1.06) for i in range(len(prof))],64); A.done('rbale',vc(.85,.12,var=.2,gs=(10,10,10),bump=.5),0,True,layer)
    n=5200; t=R.uniform(0,2*np.pi,n); side=R.random(n)<.62; rr=np.where(side,r,r*np.sqrt(R.uniform(0,1,n))); zz=np.where(side,R.uniform(-w/2,w/2,n),np.where(R.random(n)<.5,-w/2,w/2)); P=np.stack([rr*np.cos(t),rr*np.sin(t),zz],1); N=np.where(side[:,None],np.stack([np.cos(t),np.sin(t),0*t],1),np.stack([0*t,0*t,np.sign(zz)],1)); strands(P@Rm.T+[x,y,z+r*.97],N@Rm.T,.13,.90,.0055,R=R,layer=layer)
def haypile(x,y,r=1.6,h=.9,n=22000,sd=1,layer=None,ry=.7):
    R=np.random.default_rng(sd); V0,F0=ICO[5]; m=V0[:,2]>-.12; f=lambda D:(1+.14*noise(D*1.7,sd)+.05*noise(D*5,sd+1)); V=V0*f(V0)[:,None]*[r,r*ry,h]; V[:,2]=np.maximum(V[:,2],-.05); mesh('hay',V+[x,y,hz(x,y)],F0,S('cf9d38')*.8,vc(.9,.1,var=.25,gs=(8,8,8),bump=.5),True,0,layer)
    d=R.normal(size=(n,3)); d[:,2]=abs(d[:,2])*1.0; d/=np.linalg.norm(d,axis=1)[:,None]; P=d*f(d)[:,None]*[r,r*ry,h]; N=d/[r,r*ry,h]; N/=np.linalg.norm(N,axis=1)[:,None]; strands(P+[x,y,hz(x,y)],N,.20,.80,.0065,R=R,layer=layer,droop=.25)
def loosestraw(n,xr,yr,layer=None,z=.012,L=.14):
    P=np.stack([rng.uniform(*xr,n),rng.uniform(*yr,n)],1); P=np.column_stack([P,H[0](P[:,0],P[:,1])+z+rng.uniform(0,.02,n)]); strands(P,np.tile([0,0,1.],(n,1)),L,.97,.0055,layer=layer)
# ---------------- small things ----------------
def fence(P,kind='picket',c=WHITE,h=.82,layer='near',gap=.30):
    "along a line of points"
    P=np.array(P,float); R=np.random.default_rng(len(P)*7+int(abs(P[0,0]*3))); A=Acc(); cc=S(c)
    for a,b in zip(P[:-1],P[1:]):
        L=np.hypot(*(b-a)); n=max(1,int(round(L/(gap if kind=='picket' else 1.75)))); an=math.atan2(b[1]-a[1],b[0]-a[0])
        if kind=='picket':
            for i in range(n):
                p=a+(b-a)*(i+.5)/n; z=hz(*p); w=.125; hh=h*R.uniform(.97,1.03); M=TM((p[0],p[1],z),rz(an+R.normal(0,.02))@rot('y',R.normal(0,.015))); A.ext([(-w/2-.02,0),(w/2+.02,0),(w/2+.02,hh-.10),(0,hh+.04),(-w/2-.02,hh-.10)],.035,cc*R.uniform(.95,1.03),M)
            for q in(.28,.66):
                for i in range(n): p0=a+(b-a)*i/n; p1=a+(b-a)*(i+1)/n; o=np.array([-math.sin(an),math.cos(an)])*.035; A.beam((*(p0+o),hz(*p0)+h*q),(*(p1+o),hz(*p1)+h*q),.09,.035,cc*.96,up=(-math.sin(an),math.cos(an),0))
        else:
            for i in range(n+1): p=a+(b-a)*i/n; z=hz(*p); r=.075; A.tube([[p[0],p[1],z-.05],[p[0]+R.normal(0,.01),p[1],z+h*.55],[p[0],p[1],z+h*1.12]],[r*1.08,r,r*.96],cc*R.uniform(.85,1.1),12)
            for q in((.36,.80) if kind=='rail' else (.24,.55,.88)):
                for i in range(n): p0=a+(b-a)*i/n; p1=a+(b-a)*(i+1)/n; e=np.array([math.cos(an),math.sin(an)])*.12; A.tube([[*(p0-e),hz(*p0)+h*q+R.normal(0,.02)],[*((p0+p1)/2),(hz(*p0)+hz(*p1))/2+h*q+R.normal(0,.015)],[*(p1+e),hz(*p1)+h*q+R.normal(0,.02)]],[.048,.054,.046],cc*R.uniform(.85,1.1),10)
    A.done('fence',vc(**PAINT) if kind=='picket' else vc(**WOOD),.010 if kind=='picket' else 0,kind!='picket',layer)
def barrel(x,y,r=.34,h=.86,layer=None,c='b0763f',z=None):
    z=hz(x,y) if z is None else z; A=Acc(); t=np.linspace(0,1,13); A.lathe([(0,.02)]+[(r*(.80+.22*math.sin(math.pi*q)),h*q) for q in t]+[(r*.72,h-.02),(r*.70,h-.05),(0,h-.05)],[S(c)*.8]+[S(c)*(.92+.1*math.sin(q*9)) for q in t]+[S(c)*.85,S(c)*.6,S(c)*.7],48,(x,y,z),rib=.02,ribn=16);
    for q in(.10,.30,.70,.90): rr=r*(.80+.22*math.sin(math.pi*q))+.012; A.lathe([(rr,h*q-.03),(rr+.012,h*q-.025),(rr+.012,h*q+.025),(rr,h*q+.03)],'4a505c',48,(x,y,z))
    A.done('barrel',vc(**WOOD),0,True,layer)
def milkcan(x,y,s=1.,layer=None,c='d5dde3',z=None):
    A=Acc(TM((x,y,hz(x,y) if z is None else z),None,s)); A.lathe([(0,0),(.20,0),(.215,.02),(.215,.46),(.20,.52),(.12,.62),(.11,.70),(.14,.73),(.15,.76),(.15,.80),(.05,.83),(0,.83)],c,40); A.torus((0,0,.10),.215,.012,c); A.torus((0,0,.44),.215,.012,c)
    for sd in(-1,1): A.tube([[sd*.19,0,.54],[sd*.27,0,.60],[sd*.24,0,.70],[sd*.13,0,.68]],.016,c,8)
    A.done('can',vc(.22,.6,metal=.75),0,True,layer)
def pumpkin(x,y,r=.26,c='f08a1c',layer=None,z=None):
    z=hz(x,y) if z is None else z; A=Acc(); t=np.linspace(-np.pi/2,np.pi/2,18); A.lathe([(r*math.cos(q)**.8*(1.) if abs(math.cos(q))>1e-3 else 0,r*.78+r*.78*math.sin(q)-(.10*r if q>1.3 else 0)) for q in t],[S(c)*(.78+.28*(i/17)) for i in range(18)],60,(x,y,z),rib=.13,ribn=10); A.tube([[x,y,z+r*1.4],[x+.01,y,z+r*1.7],[x+.05,y-.02,z+r*1.95]],[r*.14,r*.10,r*.12],'6f8a3a',10); A.done('pumpkin',vc(.35,.4,coat=.25),0,True,layer)
def crate(x,y,a=0.,fill='e23b2e',s=1.,layer=None,z=None,n=22,r=.075):
    z=hz(x,y) if z is None else z; A=Acc(TM((x,y,z),rz(a),s)); w,d,h=.72,.48,.36; R=np.random.default_rng(int(abs(x*9+y*5))+2)
    for i in range(3):
        for sd in(-1,1): A.box((0,sd*d/2,.07+i*.12),(w,.025,.10),S('c99a62')*R.uniform(.88,1.1)); A.box((sd*w/2,0,.07+i*.12),(.025,d,.10),S('c99a62')*R.uniform(.88,1.1))
    for sx in(-1,1):
        for sy in(-1,1): A.box((sx*(w/2-.03),sy*(d/2-.03),h/2),(.05,.05,h),'b58550')
    A.box((0,0,.02),(w,d,.03),'b58550'); A.done('crate',vc(**WOOD),.006*s,layer=layer)
    if fill:
        F=Acc(TM((x,y,z),rz(a),s))
        for i in range(n): F.ell((R.uniform(-.27,.27),R.uniform(-.16,.16),h-.05+R.uniform(0,.10)),(r,r,r*.93),S(fill)*R.uniform(.8,1.2),sub=3)
        F.done('fruit',vc(**GLOSS),0,True,layer)
def bucket(x,y,c='4f9fd8',r=.17,h=.30,layer=None,z=None):
    z=hz(x,y) if z is None else z; A=Acc(); A.lathe([(0,.01),(r*.75,.01),(r,h),(r*1.06,h),(r*1.06,h+.02),(r*.96,h+.02),(r*.72,.04),(0,.04)],c,36,(x,y,z)); A.tube([[x+r*math.cos(q),y-.02,z+h+r*.9*math.sin(q)] for q in np.linspace(0,np.pi,14)],.009,'d5dde3',8); A.done('bucket',vc(.3,.5),0,True,layer)
def wateringcan(x,y,a=0.,c='4aa6a0',s=1.,layer=None,z=None):
    A=Acc(TM((x,y,hz(x,y) if z is None else z),rz(a),s)); A.lathe([(0,0),(.17,0),(.18,.02),(.165,.30),(.15,.33),(.08,.34),(0,.34)],c,36); A.tube([[-.15,0,.10],[-.30,0,.24],[-.42,0,.38]],[.035,.028,.024],c,12); A.tube([[-.40,0,.36],[-.47,0,.43]],[.03,.075],c,16); A.tube([[.0+.20*math.cos(q),0,.27+.22*math.sin(q)] for q in np.linspace(-.9,2.4,14)],.016,c,8); A.done('wcan',vc(.3,.5,coat=.3),0,True,layer)
def signpost(x,y,text,a=0.,h=1.15,w=1.25,layer='near',c='d6a263',tc='5a3218',size=.24):
    z=hz(x,y); M=TM((x,y,z),rz(a)); A=Acc(M); A.box((0,.05,h/2),(.12,.10,h),S(c)*.85); n=max(2,text.count('\n')+2)
    for i in range(n): A.box((.01*(-1)**i,-.03,h-.10-i*.20+(n-2)*.0),(w*(1-.02*(i%2)),.05,.19),S(c)*(1.05-.07*(i%2)))
    A.done('sign',vc(**WOOD),.018,layer=layer); f=bpy.data.curves.new('t','FONT'); f.body=text; f.font=font(); f.size=size; f.align_x='CENTER'; f.align_y='CENTER'; f.extrude=.012; f.bevel_depth=.004; f.space_line=.85; o=bpy.data.objects.new('text',f); col.objects.link(o); p=M@np.array([0,-.062,h-.10-(n-1)*.10,1]); o.location=p[:3]; o.rotation_euler=(math.pi/2,0,a); m=bpy.data.materials.new('tm'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=[*S(tc),1]; f.materials.append(m); reg(o,layer)
_F=[]
def font():
    if not _F:
        import glob; g=[p for p in glob.glob(ROOT+'/dl/font/**/*.ttf',recursive=True) if 'Fredoka' in p and ('600' in p or 'SemiBold' in p)] or glob.glob(ROOT+'/dl/font/**/*.ttf',recursive=True); _F.append(bpy.data.fonts.load(sorted(g)[0]))
    return _F[0]
def stones(P,smin,smax,c='a8a6ad',sd=0,squash=.66,layer=None):
    A=Acc(); R=np.random.default_rng(sd+1)
    for i,(x,y) in enumerate(P):
        s=R.uniform(smin,smax); V0,F0=ICO[3]; V=V0*(1+.20*noise(V0*1.3,sd+i)+.04*noise(V0*5,sd+i+50))[:,None]*s*[1,1,squash]+[x,y,hz(x,y)+s*.18]; f=(.5+.5*noise(V0*4,i))[:,None]; A.add(V,None,F0,S(c)*R.uniform(.85,1.12)*(.82+.36*f))
    A.done('stone',vc(.85,.15,bump=.3,gs=(9,9,9),var=.08),0,True,layer)
def stonewall(P,h=.62,c='b3aeb0',sd=1,layer='near'):
    A=Acc(); R=np.random.default_rng(sd); P=np.array(P,float)
    for a,b in zip(P[:-1],P[1:]):
        L=np.hypot(*(b-a)); u=(b-a)/L; rows=3
        for r in range(rows):
            t=-.1+R.uniform(0,.15)
            while t<L: w=R.uniform(.26,.46); p=a+u*(t+w/2); V0,F0=ICO[3]; k=h/rows; Rm=rz(math.atan2(u[1],u[0])+R.normal(0,.08)); V=np.sign(V0)*np.abs(V0)**.82*(1+.10*noise(V0*1.4,int(R.integers(9999))))[:,None]*[w*.50,.20,k*.56]; A.add(V@Rm.T+[p[0],p[1],hz(*p)+k*(r+.5)],None,F0,S(c)*R.uniform(.80,1.15)*[1,R.uniform(.96,1.02),R.uniform(.94,1.04)]); t+=w*.94
    A.done('wall',vc(.85,.15,bump=.3,gs=(9,9,9),var=.10),0,True,layer)
def sunflower(x,y,h=1.7,r=.36,sd=1,face=-1.0,layer=None,lean=0.):
    R=np.random.default_rng(sd); z=hz(x,y); A=Acc(); top=np.array([x+lean,y-.06,z+h]); b=np.array([x,y,z-.03]); t=np.linspace(0,1,8)[:,None]; P=b+(top-b)*t+np.array([.05*math.sin(sd),0,0])*np.sin(t*math.pi); A.tube(P,np.linspace(.045,.032,8)*(h/1.7)**.5,'5f9a34',10); g=S('4f9a32')
    for q in range(6):
        f=.18+q*.12; p=b+(top-b)*f; a=q*2.4+R.uniform(0,.5); d=np.array([math.cos(a),math.sin(a)*.8,.15]); e=np.array([-math.sin(a),math.cos(a),0]); L=r*R.uniform(1.0,1.4); W=L*.42; k=np.array([p,p+d*L*.35+e*W*.8+[0,0,.10*L],p+d*L*.72+e*W*.6+[0,0,.06*L],p+d*L*1.05-[0,0,.18*L],p+d*L*.72-e*W*.6+[0,0,.06*L],p+d*L*.35-e*W*.8+[0,0,.10*L],p+d*L*.35+[0,0,.02*L],p+d*L*.72-[0,0,.03*L]]); A.add(k,[[0,6,1,1],[1,6,7,2]] and None,[[0,6,1],[1,6,7],[1,7,2],[2,7,3],[0,5,6],[5,4,7],[5,7,6],[4,3,7]],g*R.uniform(.85,1.25))
    n=np.array([R.normal(0,.16),face,.30+R.normal(0,.12)]); n/=np.linalg.norm(n); u=np.cross(n,[0,0,1.]); u/=np.linalg.norm(u); v=np.cross(u,n); c0=top+n*.03
    for ring,(k,rr,wd,cup,cc) in enumerate(((17,1.0,.20,-.02,'ffb80f'),(17,.90,.19,.12,'ffd12b'))):
        for q in range(k):
            a=2*np.pi*(q+.5*ring)/k+R.normal(0,.05); d=math.cos(a)*u+math.sin(a)*v; e=-math.sin(a)*u+math.cos(a)*v; L=r*rr*R.uniform(.92,1.08); W=r*wd; cp=cup*r; i0=c0+n*.012*ring; C=S(cc)*R.uniform(.9,1.1); A.add([i0+d*r*.34,i0+d*L*.62+e*W+n*cp*.6,i0+d*L+n*cp,i0+d*L*.62-e*W+n*cp*.6,i0+d*L*.62+n*(cp*.6-.02*r)],None,[[0,1,4],[1,2,4],[2,3,4],[3,0,4]],np.stack([C*[.9,.72,.5],C,C*1.08,C,C*.92]))
    A.add((lambda V:V)(ICO[3][0]*[r*.44,r*.44,r*.17]@np.stack([u,v,n],1).T+c0+n*.02),None,ICO[3][1],'5b3015'); m=110; ph=np.arange(m)*2.39996; rr=r*.42*np.sqrt((np.arange(m)+.5)/m)
    for q in range(m): p=c0+n*(.02+r*.17*math.sqrt(max(0,1-(rr[q]/(r*.44))**2)))+u*rr[q]*math.cos(ph[q])+v*rr[q]*math.sin(ph[q]); A.ell(p,(r*.030,)*3,'8a5420' if rr[q]>r*.26 else '3f2210',sub=1)
    return A.done('sunfl',vc(.5,.25,.28),0,True,layer)
def corn(x,y,h=1.9,sd=1,layer=None):
    R=np.random.default_rng(sd); z=hz(x,y); A=Acc(); A.tube([[x,y,z],[x+.03,y,z+h*.6],[x,y,z+h]],[.035,.028,.012],'7fae3f',8)
    for q in range(9): f=.12+q*.09; a=q*2.6+R.uniform(0,.6); d=np.array([math.cos(a),math.sin(a),0]); e=np.array([-d[1],d[0],0]); L=h*.38*R.uniform(.8,1.1); p=np.array([x,y,z+h*f]); t=np.linspace(0,1,6); A.add(np.vstack([np.stack([p+d*L*k+[0,0,L*(.75*k-1.15*k*k)]+sg*e*.045*(1-k**2) for k in t]) for sg in(-1,1)]),[[i,i+1,i+7,i+6] for i in range(5)],None,S('5fa83a')*R.uniform(.85,1.25))
    for q in range(2): a=R.uniform(2.6,6.8); p=np.array([x+.06*math.cos(a),y+.06*math.sin(a),z+h*(.42+.16*q)]); A.ell(p+[0,0,.08],(.05,.05,.13),'ffd23a'); A.ell(p+[0,.015,.02],(.055,.055,.10),'8fc24a')
    return A.done('corn',vc(.5,.25,.3),0,True,layer)
def reeds(P,h=(.7,1.3),sd=1,layer=None,cat=.35):
    A=Acc(); R=np.random.default_rng(sd)
    for x,y in P:
        z=hz(x,y); hh=R.uniform(*h); l=R.normal(0,.12,2)*hh
        if R.random()<cat: top=np.array([x+l[0]*.5,y+l[1]*.5,z+hh]); A.tube([[x,y,z],top],[.012,.008],'7da24a',6); A.tube([top-[0,0,.24],top-[0,0,.22],top-[0,0,.05],top-[0,0,.03]],[.012,.036,.036,.012],'7a4a26',10)
        else:
            a=R.uniform(0,6.28); d=np.array([math.cos(a),math.sin(a),0]); e=np.array([-d[1],d[0],0]); t=np.linspace(0,1,6); q=np.array([x,y,z]); A.add(np.vstack([np.stack([q+[l[0]*k*k,l[1]*k*k,hh*k]+sg*e*.017*(1-k**2.2) for k in t]) for sg in(-1,1)]),[[i,i+1,i+7,i+6] for i in range(5)],None,np.concatenate([np.stack([S('4f9438')*(.55+.6*k) for k in t])]*2)*R.uniform(.85,1.2))
    A.done('reed',vc(.5,.25,.3),0,True,layer)
def lilypads(P,sd=1,z=-.05,flower=.25,layer=None):
    A=Acc(); R=np.random.default_rng(sd); B=Acc()
    for x,y in P:
        r=R.uniform(.24,.50); a=np.linspace(.30,2*np.pi-.30,34)+R.uniform(0,6.28); c=S('4fae45')*R.uniform(.82,1.25); V=np.vstack([[x,y,z+.012],np.stack([x+r*.55*np.cos(a),y+r*.55*np.sin(a),np.full(34,z+.015)],1),np.stack([x+r*np.cos(a),y+r*np.sin(a),np.full(34,z+.035)],1)]); A.add(V,[[1+i,35+i,36+i,2+i] for i in range(33)],[[0,1+i,2+i] for i in range(33)],np.vstack([[c*.7],np.tile(c*.95,(34,1)),np.tile(c*1.12,(34,1))]))
        if R.random()<flower:
            for ring,(k,L,up) in enumerate(((9,.17,.35),(8,.14,.75),(6,.10,1.4))):
                for q in range(k): t=2*np.pi*(q+.5*ring)/k; d=np.array([math.cos(t),math.sin(t),up]); d/=np.linalg.norm(d); e=np.array([-math.sin(t),math.cos(t),0]); p=np.array([x+r*.1,y,z+.05]); pc=S('ff9ccb' if ring else 'ffc4e2'); B.add([p,p+d*L*.55+e*L*.28,p+d*L*1.1+[0,0,.02],p+d*L*.55-e*L*.28],[[0,1,2,3]],None,np.stack([pc*.9,pc,pc*1.1,pc]))
            B.ell((x+r*.1,y,z+.12),(.035,.035,.045),'ffd23a')
    A.done('pad',vc(.32,.4,.15),0,True,layer)
    if B.V: B.done('lotus',vc(.4,.3,.35),0,False,layer)
def mushrooms(P,c='e2453c',s=(.10,.18),sd=1,layer=None):
    A=Acc(); R=np.random.default_rng(sd)
    for x,y in P:
        r=R.uniform(*s); z=hz(x,y); A.ell((x,y,z+r*.55),(r*.34,r*.34,r*.75),'fff1dc'); V,F=ICO[4]; V=V*[r,r,r*.74]; V[:,2]=np.where(V[:,2]<0,V[:,2]*.12,V[:,2]); A.add(V+[x,y,z+r*1.05],None,F,c)
        for q in range(10): a=R.uniform(0,6.28); e=R.uniform(.2,1.35); d=np.array([math.cos(a)*math.sin(e),math.sin(a)*math.sin(e),math.cos(e)]); A.ell(d*[r,r,r*.74]+[x,y,z+r*1.05],(r*.13,r*.13,r*.08),'ffffff',sub=2)
    A.done('mush',vc(.32,.45,coat=.3),0,True,layer)
def bunting(a,b,sag=.5,n=14,cols=('f0453a','ffc928','3fa7f0','5cc24a','ff7ab8'),size=.26,layer='near'):
    a,b=np.array(a,float),np.array(b,float); t=np.linspace(0,1,40)[:,None]; P=a+(b-a)*t; P[:,2]-=sag*4*(t*(1-t))[:,0]; A=Acc(); A.tube(P,.010,'fff6e6',6); d=(b-a)/np.linalg.norm(b-a)
    for i in range(n): q=(i+.5)/n; p=a+(b-a)*q-[0,0,sag*4*q*(1-q)]; w=size*.52; A.add([p-d*w,p+d*w,p+[0,-.03,-size*1.15]],None,[[0,2,1]],cols[i%len(cols)])
    return A.done('bunt',vc(.7,.2,.35),0,False,layer)
def lights(a,b,sag=.6,n=12,layer='near',s=2.4,cols=('ffd070',)):
    a,b=np.array(a,float),np.array(b,float); t=np.linspace(0,1,40)[:,None]; P=a+(b-a)*t; P[:,2]-=sag*4*(t*(1-t))[:,0]; A=Acc(); A.tube(P,.012,'3b3340',6); A.done('wire',vc(.6),0,True,layer); pts=[]
    for k,c in enumerate(cols):
        B=Acc();
        for i in range(n):
            if i%len(cols)==k: q=(i+.5)/n; p=a+(b-a)*q-[0,0,sag*4*q*(1-q)+.07]; B.ell(p,(.052,.052,.066),c,sub=2); pts.append(p)
        if B.V: B.done('bulb',emit(c,s),0,True,layer)
    return pts
def balloon(x,y,z,c,r=.26,layer=None):
    A=Acc(); A.ell((x,y,z),(r,r,r*1.18),c,sub=4); A.lathe([(0,.03),(.012,.02),(.03,-.03)],c,12,(x,y,z-r*1.18)); A.done('ball',vc(.18,.6,coat=.6),0,True,layer); B=Acc(); B.tube([[x,y,z-r*1.2],[x+.03,y,z-r*2.2],[x-.02,y,z-r*3.4]],.005,'ffffff',5); B.done('cord',vc(),0,True,layer)

def shed(x,y,a=0.,s=1.,c='e79aa6',roof='3f9aa8',layer=None,name=None):
    "the pig's own little house"
    M=BM(x,y,hz(x,y)-.02,a,s); R=np.random.default_rng(5); A=Acc(M); w,d,h=1.25,1.9,1.35; n=11; xs=np.linspace(-w,w,n+1); top=lambda q:h+.95*(1-abs(q)/w)
    for i in range(n):
        x0,x1=xs[i]+.005,xs[i+1]-.005; m=(x0+x1)/2; z0=0 if abs(m)>.52 else 1.02+.30*math.sqrt(max(0,1-(m/.60)**2)); cc=S(c)*R.uniform(.88,1.08); A.hexa([[x0,-.04,z0],[x1,-.04,z0],[x1,.04,z0],[x0,.04,z0],[x0,-.04,top(x0)],[x1,-.04,top(x1)],[x1,.04,top(x1)],[x0,.04,top(x0)]],cc)
    for sd in(-1,1):
        for i in range(9): A.box((sd*w,d*(i+.5)/9,h/2),(.08,d/9-.01,h),S(c)*R.uniform(.88,1.08))
    [A.hexa([[x0,d-.03,0],[x1,d-.03,0],[x1,d+.03,0],[x0,d+.03,0],[x0,d-.03,top(x0)-.06],[x1,d-.03,top(x1)-.06],[x1,d+.03,top(x1)-.06],[x0,d+.03,top(x0)-.06]],S('2a1a14')) for x0,x1 in((-w,0),(0,w))]; A.done('shed',vc(.55,.28,grain=.14,gs=(3,3,.6),bump=.1),.012*s,layer=layer); T=Acc(M); t=np.linspace(0,np.pi,12); P=[[-.60,-.07,0],[-.60,-.07,1.02]]+[[-.60*math.cos(q),-.07,1.02+.33*math.sin(q)] for q in t[1:-1]]+[[.60,-.07,1.02],[.60,-.07,0]]
    T.tube(P,.055,WHITE,10); T.done('arch',vc(**PAINT),0,True,layer); F=Acc(M)
    for sd in(-1,1):
        dv=np.array([-sd*w,0,.95]); L=np.linalg.norm(dv); dv/=L; nn=np.array([sd*.95,0,w]); nn/=np.linalg.norm(nn)
        for i in range(6):
            for j in range(10):
                yy=-.28+(d+.5)*(j+.5*(i%2)+.25)/10; p=np.array([sd*(w+.20),yy,h-.14])+dv*(i+.5)*(L+.26)/6+nn*.07; F.box(p,((L+.26)/6*1.3,(d+.5)/10*.95,.045),S(roof)*R.uniform(.8,1.2),np.stack([dv,[0,1.,0],np.cross(dv,[0,1.,0])],1))
    F.beam((0,-.32,h+1.08),(0,d+.24,h+1.08),.2,.08,S(roof)*.8,up=(0,0,1)); F.done('sroof',vc(.6,.25,var=.1),.01*s,layer=layer)
def trough(x,y,a=0.,s=1.,layer=None,fill=('e23b2e','ffd23a','f08a1c')):
    M=BM(x,y,hz(x,y),a,s); A=Acc(M); R=np.random.default_rng(4)
    for sd in(-1,1): A.box((0,sd*.30,.34),(1.7,.05,.34),S('b98a58')*R.uniform(.9,1.1),rot('x',-sd*.28)); A.box((sd*.84,0,.34),(.06,.62,.36),'a9794a'); A.box((sd*.62,0,.10),(.10,.66,.20),'94673c')
    A.box((0,0,.20),(1.7,.44,.05),'a9794a'); A.done('trough',vc(**WOOD),.015,layer=layer); F=Acc(M)
    for i in range(46): r=R.uniform(.06,.10); F.ell((R.uniform(-.74,.74),R.uniform(-.24,.24),.40+R.uniform(0,.10)),(r,r,r*.92),S(fill[R.integers(len(fill))])*R.uniform(.85,1.15))
    F.done('food',vc(**GLOSS),0,True,layer)
def duck(x,y,a=0.,s=1.,layer=None,z=None):
    M=BM(x,y,hz(x,y) if z is None else z,a,s); A=Acc(M); A.ell((0,0,.13),(.19,.14,.13),'ffd21f',sub=4); A.ell((.17,0,.20),(.08,.07,.07),'ffd21f',rot('y',-.6)); A.ell((-.10,0,.31),(.105,.10,.10),'ffd21f',sub=4); A.ell((-.205,0,.295),(.055,.055,.022),'ff8a1c'); 
    for sd in(-1,1): A.ell((-.175,sd*.052,.335),(.016,.016,.022),'1c1a22')
    A.done('duck',vc(.15,.6,coat=.6),0,True,layer)
def swing(x,y,ztop,layer=None):
    A=Acc(); 
    for sd in(-1,1): A.tube([[x+sd*.30,y,ztop],[x+sd*.31,y,.62]],.017,'e3c995',8)
    A.done('rope',vc(.9),0,True,layer); B=Acc(); B.box((x,y,.60),(.80,.26,.05),'c4603a'); B.done('seat',vc(**PAINT),.015,layer=layer)
def scarecrow(x,y,a=0.,layer=None):
    M=BM(x,y,hz(x,y),a); A=Acc(M); A.tube([[0,0,0],[0,0,1.9]],.045,'a9743f',10); A.tube([[-.95,0,1.42],[.95,0,1.42]],.036,'a9743f',10); A.done('sc1',vc(**WOOD),0,True,layer); B=Acc(M); B.ell((0,0,1.12),(.30,.20,.42),'4f7fd0',sub=4); B.tube([[-.80,0,1.40],[-.35,0,1.42],[0,0,1.36],[.35,0,1.42],[.80,0,1.40]],[.13,.12,.15,.12,.13],'4f7fd0',16)
    for q in(-.18,.18): B.box((q,-.205,1.02),(.16,.03,.16),'ffd23a',rot('z',.12*np.sign(q)))
    B.ell((0,0,.72),(.29,.20,.12),'8a5a34'); B.done('sc2',vc(.85,.1,var=.06),0,True,layer); C=Acc(M); C.ell((0,-.02,1.84),(.25,.23,.25),'f3cf8e',sub=4); 
    for sd in(-1,1): C.ell((sd*.09,-.235,1.88),(.030,.02,.036),'2a1b1e'); C.ell((sd*.15,-.205,1.79),(.045,.02,.035),'f29a8a')
    C.ell((0,-.25,1.82),(.028,.04,.024),'f08a1c'); t=np.linspace(-1,1,9); C.tube([[.10*q,-.232-.012*(1-q*q),1.735+.035*q*q] for q in t],.010,'5a3218',6); C.lathe([(.46,1.99),(.45,2.02),(.21,2.05),(.19,2.24),(.12,2.30),(0,2.31)],'e2b551',36); C.lathe([(.215,2.05),(.21,2.11)],'d8412f',36); C.done('sc3',vc(.8,.15,var=.08),0,True,layer)
    P=[];N=[];r=np.random.default_rng(6)
    for (px,dx) in((-.82,-1),(.82,1)): 
        for i in range(60): P.append([px,r.normal(0,.05),1.40+r.normal(0,.05)]); N.append([dx,r.normal(0,.3),r.normal(-.2,.4)])
    for i in range(110): q=r.choice([r.uniform(-3.6,-2.45),r.uniform(-.7,.5)]); P.append([.20*math.cos(q),.18*math.sin(q),2.0]); N.append([math.cos(q)*.6,math.sin(q)*.6,-1.])
    P=np.array(P)@M[:3,:3].T+M[:3,3]; N=np.array(N)@M[:3,:3].T; N/=np.linalg.norm(N,axis=1)[:,None]; strands(P,N,.24,.18,.008,R=r,layer=layer)
def yarn(x,y,r,c,layer=None,z=None):
    z=hz(x,y) if z is None else z; A=Acc(); R=np.random.default_rng(int(r*1000)); A.ell((x,y,z+r),(r*.94,)*3,S(c)*.8,sub=3)
    for q in range(34): ax=R.normal(size=3); ax/=np.linalg.norm(ax); u=np.cross(ax,[0,0,1.]); u/=np.linalg.norm(u); v=np.cross(ax,u); of=R.uniform(-.5,.5); rr=r*math.sqrt(1-of*of); t=np.linspace(0,2*np.pi,30); A.tube([np.array([x,y,z+r])+ax*of*r+u*rr*math.cos(k)+v*rr*math.sin(k) for k in t],r*.055,S(c)*R.uniform(.85,1.15),6,False)
    A.done('yarn',vc(.9,.1,sheen=.4),0,True,layer)
