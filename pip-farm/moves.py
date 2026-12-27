"""Dance steps and gestures. Every move is a function of the beat, so any frame can be drawn on its own. Arms: (angle, forward, reach) with 0 down, 90 out, 180 up."""
import math,numpy as np,zlib
pi=math.pi; tau=2*pi; cos,sin=math.cos,math.sin
def cl(x,a=0.,b=1.): return a if x<a else b if x>b else x
def sm(a,b,x): t=cl((x-a)/(b-a)); return t*t*(3-2*t)
def snap(x,k=2.): return math.tanh(k*x)/math.tanh(k)
def back(x,c=1.7): x=cl(x); return 1+(c+1)*(x-1)**3+c*(x-1)**2
def popin(x,s=.10): x=cl(x); return sm(0,.58,x)*(1+s)-s*sm(.55,1,x)      # comes in fast but with a soft start, goes a little too far and settles
def wrap(a): return (a+pi)%tau-pi
def out(x,k=3): return 1-(1-cl(x))**k
def hop(p): p=cl(p); return 4*p*(1-p)
def wob(x,f=2.2,d=3.): return 0. if x<0 else sin(tau*f*x)*math.exp(-d*x)
def pulse(t,ts,up=.10,dn=.55): return max([0.]+[sm(-up,0,t-a)*(1-sm(.12,dn,t-a)) for a in ts])
def rnd(*k):
    h=zlib.crc32(repr(k).encode()); h^=h>>15; h=h*0x2c1b3c6d&0xffffffff; h^=h>>12; h=h*0x297a2d39&0xffffffff; h^=h>>15; return h/4294967296.
DEF=dict(sq=1.,scale=1.,armL=(38.,12.,.92),armR=(38.,12.,.92))
FD=dict(open=0.,wide=1.,smile=1.,lidu=.72,lidl=-.95,lash=1.,tilt=0.,look=(0.,0.),pup=1.,browh=.35,browt=0.,tongue=0.,puff=0.,blinkL=0.,blinkR=0.,happy=0.,round=0.)
def lerp(a,b,w):
    if isinstance(a,(tuple,list)) or isinstance(b,(tuple,list)):
        a=a if isinstance(a,(tuple,list)) else (a,)*len(b); b=b if isinstance(b,(tuple,list)) else (b,)*len(a); n=max(len(a),len(b)); a=tuple(a)+(0.,)*(n-len(a)); b=tuple(b)+(0.,)*(n-len(b)); return tuple(x+(y-x)*w for x,y in zip(a,b))
    return a+(b-a)*w
def mix(a,b,w,D=DEF):
    if w<=0: return a
    if w>=1: return b
    o={}
    for k in set(a)|set(b):
        u,v=a.get(k),b.get(k)
        if k=='face': o[k]=mix(u or {},v or {},w,FD)
        elif k in('R','trunk'): o[k]=mix(u or {},v or {},w,{})
        elif k in('hat','low','noik') or isinstance(u,(str,bool)) or isinstance(v,(str,bool)): o[k]=v if w>.5 else u
        elif u is None and v is None: o[k]=None
        elif k in('handL','handR','handM') and (u is None or v is None): o[k]=u if v is None else v
        elif k=='yaw': o[k]=(v or 0.)-wrap((v or 0.)-(u or 0.))*(1-w)              # the short way round, so a finished spin is not unwound
        else: d=D.get(k,0.); o[k]=lerp(d if u is None else u,d if v is None else v,w)
    return o
def add(p,**k):
    "adds to what is there (numbers and tuples); face and R are merged"
    o=dict(p)
    for n,v in k.items():
        if n in('face','R'): o[n]={**(o.get(n) or {}),**v}
        elif n in('hat',) or isinstance(v,(str,bool)): o[n]=v
        elif isinstance(v,tuple): u=o.get(n,DEF.get(n,0.)); u=u if isinstance(u,tuple) else (u,)*len(v); m=max(len(u),len(v)); u=u+(0.,)*(m-len(u)); w=v+(0.,)*(m-len(v)); o[n]=tuple(a+b for a,b in zip(u,w))
        else: o[n]=o.get(n,DEF.get(n,0.))*v if n in('sq','scale') else o.get(n,0.)+v
    return o
def put(p,**k):
    "replaces"
    o=dict(p)
    for n,v in k.items(): o[n]={**(o.get(n) or {}),**v} if n in('face','R') else v
    return o
# ------------------------------------------------------------ dance
def down(t): return (.5+.5*cos(tau*t))                                  # 1 on the beat
def idle(t,ph=0.):
    d=down(t); s=sin(pi*t+ph); return dict(hip=(.012*s,0,-.020*d),hiprot=(0,.02*s,0),spine=(0,-.02*s,0),head=(.03*s,.03*d-.02,.05*sin(pi*t+ph-.5)),armL=(34+4*s,12,.93),armR=(34-4*s,12,.93),sq=1-.018*d)
def step(t,k=1.):
    s=snap(cos(pi*t)); d=down(t); l=sin(pi*t); return dict(x=.075*s*k,hip=(.045*s*k,0,-.030*d),hiprot=(0,.05*s,-.16*s),spine=(0,-.09*s,.05*s),head=(.05*s,.05*d-.03,.11*snap(cos(pi*t-.35))),armL=(46-30*s,22+14*d,.90),armR=(46+30*s,22+14*d,.90),footL=(0,0,.075*max(0,l)**1.5),footR=(0,0,.075*max(0,-l)**1.5),sq=1-.035*d+.015)
def upsway(t,k=1.):
    s=snap(cos(pi*t)); d=down(t); l=sin(pi*t); return dict(x=.05*s*k,hip=(.05*s,0,-.030*d),hiprot=(0,.06*s,0),spine=(0,.05*s,0),head=(0,-.06+.04*d,.13*snap(cos(pi*t-.3))),armL=(148-26*s,16,1.06),armR=(148+26*s,16,1.06),footL=(0,0,.05*max(0,l)),footR=(0,0,.05*max(0,-l)),sq=1.01-.035*d)
def clap(t,rate=1):
    s=snap(sin(pi*t)); d=down(t); c=abs(sin(pi*t*rate))**.8; return dict(hip=(.04*s,0,-.032*d),hiprot=(0,.05*s,0),spine=(.05*d,-.04*s,0),head=(0,.03,.10*s),armL=(8+44*c,66-16*c,.86),armR=(8+44*c,66-16*c,.86),footL=(0,0,.05*max(0,s)),footR=(0,0,.05*max(0,-s)),sq=1-.03*d)
def twist(t):
    s=snap(cos(pi*t),2.6); d=down(t); return dict(hip=(.03*s,0,-.045-.018*d),hiprot=(0,0,.42*s),spine=(0,.03*s,-.52*s),head=(.12*s,.02,.06*s),armL=(74,38-34*s,.74),armR=(74,38+34*s,.74),sq=1-.02*d)
def jump(t,h=.24,up=1.):
    p=t%1; a=cl((p-.10)/.80); z=h*hop(a); g=1-hop(a)**.5; land=max(sm(.16,0,p),sm(.88,1,p)); return dict(z=z,hip=(0,0,-.055*land),head=(0,.06*land-.10*(1-g),.05*sin(pi*t)),armL=(62+86*(1-g)*up,16,1.),armR=(62+86*(1-g)*up,16,1.),footL=(0,.02,-.05*(1-g),.35*(1-g)),footR=(0,.02,-.05*(1-g),.35*(1-g)),sq=1+.07*(1-g)-.11*land,pivz=0.)
def disco(t):
    k=int(math.floor(t/2))%2; u=(t%2); w=back(sm(0,.42,u),1.2); s=1 if k else -1; d=down(t); hi=(152,14,1.12); lo=(58,24,.62); A=lerp(lo,hi,w); B=lerp(hi,lo,w); pr=dict(hip=(.07*s*w,0,-.03*d),hiprot=(0,.10*s*w,.10*s),spine=(0,.05*s,.10*s),head=(.16*s*w,-.10*w,.08*s),sq=1-.028*d); pr['armR' if s>0 else 'armL']=A; pr['armL' if s>0 else 'armR']=B; pr['footL' if s>0 else 'footR']=(0,.03,.035*w,.25*w); return pr
def flap(t):
    s=sin(tau*2*t); d=down(t); x=snap(cos(pi*t)); return dict(hip=(.03*x,0,-.05*d),hiprot=(.05*d,.06*x,.08*x),spine=(.08*d,0,0),head=(0,.12*d-.06,.06*x),armL=(76+26*s,2,.66),armR=(76+26*s,2,.66),footL=(0,0,.05*max(0,sin(pi*t))),footR=(0,0,.05*max(0,-sin(pi*t))),sq=1-.04*d)
def spin(t,t0,L=2.,turns=1): u=cl((t-t0)/L); e=u*u*(3-2*u); return dict(yaw=tau*turns*e,z=.10*sin(pi*u))
def march(t,S=.20,arms=True):
    "in place or forward: one step per beat with a little hop"
    k=int(math.floor(t))%2; p=t%1; z=.075*hop(cl((p-.08)/.84)); land=max(sm(.2,0,p),sm(.9,1,p)); q=sin(pi*p); sw=cos(pi*t); f=lambda up:(0,-S*(.9*sin(pi*(p-.15)) if up else -.55*(p*2-1)),.13*q if up else 0.,(-.45*q if up else .30*sm(.6,1,p))); s=1 if k else -1
    P=dict(z=z,hip=(0,0,-.025*land),hiprot=(0,.05*s*q,.14*sw),spine=(.02,-.03*s*q,-.18*sw),head=(0,.05*land-.04,.07*sin(pi*t)),footL=f(k==0),footR=f(k==1),sq=1+.025*q-.045*land)
    if arms: P.update(armL=(26,38*sw,.90),armR=(26,-38*sw,.90))
    return P
def runp(t,S=.24):
    a=tau*t; f=lambda ph:(0,-S*sin(a+ph),.10*max(0.,cos(a+ph)),-.5*max(0,cos(a+ph))); return dict(z=.045*abs(sin(a)),hip=(0,0,-.01),hiprot=(.10,0,.14*sin(a)),spine=(.10,0,-.20*sin(a)),head=(0,-.08,.04*sin(a)),footL=f(0),footR=f(pi),armL=(34,-44*sin(a),.84),armR=(34,44*sin(a),.84),sq=1+.02*cos(2*a))
STEPS=[step,clap,upsway,twist,disco,jump,flap]
# ------------------------------------------------------------ gestures
def wave(t,side='R'):
    s=sin(tau*t); d=down(t); o='L' if side=='R' else 'R'; k=1 if side=='R' else -1; return {'hip':(.02*k,0,-.018*d),'hiprot':(0,.05*k,0),'spine':(0,-.03*k,0),'head':(0,-.04,.10*k+.03*s),'arm'+side:(140+20*s,16,1.12),'arm'+o:(44,14,.74),'sq':1-.02*d}
def shrug(t): d=down(t); return dict(hip=(0,0,-.02*d),spine=(-.03,0,0),head=(0,-.03,.16),armL=(74,38,.72),armR=(74,38,.72),wristL=(-.5,-.5),wristR=(-.5,-.5),sq=1-.015*d)
def listen(t): return dict(hip=(.03,0,0),hiprot=(.02,.08,-.1),spine=(.10,.10,-.12),head=(-.35,.02,.22),armR=(150,34,.80),armL=(52,18,.66))
def think(t): return dict(spine=(.02,.04,0),head=(.10,-.10,.12+.03*sin(pi*t)),armR=(42,74,.66),armL=(34,58,.60),hip=(0,0,-.012*down(t)))
def point(side,ang=95,fwd=28,rest=(44,16,.72)): o='L' if side=='R' else 'R'; k=1 if side=='R' else -1; return {'arm'+side:(ang,fwd,1.10),'arm'+o:rest,'spine':(0,.05*k,.12*k),'head':(.30*k,0,.06*k)}
def shock(): return dict(z=.0,hip=(0,.03,.01),spine=(-.14,0,0),head=(0,-.10,0),armL=(118,20,1.05),armR=(118,20,1.05),sq=1.05,face=dict(open=.85,round=.75,wide=.72,browh=1.35,lidu=1.15,lidl=-1.25,pup=.78))
def laugh(t): s=abs(sin(tau*1.5*t)); return dict(hip=(0,0,-.03*s),spine=(-.10+.09*s,0,0),head=(0,-.12+.08*s,.05*sin(pi*t)),armL=(28,62,.60),armR=(28,62,.60),sq=1-.025*s,face=dict(open=.78+.14*s,happy=1.,browh=.95,smile=1.1))
def hug(): return dict(armL=(84,48,.92),armR=(84,48,.92),spine=(.05,0,0),head=(0,0,.14))
def uke(t,on=True):
    "hands on a ukulele held in front of the tummy; the scene draws the instrument from the same numbers"
    s=abs(sin(pi*t*2)); return dict(_uke=1.,strum=s)
def growl(k): return dict(spine=(.10*k,0,0),hiprot=(.05*k,0,0),hip=(0,-.05*k,-.03*k),head=(0,-.12*k,0),armL=(118,44,.90),armR=(118,44,.90),wristL=(0,.5*k),wristR=(0,.5*k),face=dict(open=.35+.85*k,smile=.55,browh=.20,browt=-.42*k,lidu=.72+.2*k,wide=1.12))
# ------------------------------------------------------------ faces
def blinks(name,t):
    "t in seconds. Eyes close for a moment every few seconds, not at the same time for everybody"
    k=int(t//2.6); v=0.
    for j in(k-1,k):
        t0=2.6*j+.3+1.9*rnd('b',name,j); u=t-t0
        if rnd('c',name,j)<.88: v=max(v,sm(-.02,.055,u)*(1-sm(.09,.22,u)))
    return v
def saccade(name,t,k=1.):
    j=int(t//1.3); f=lambda j:(.10*(rnd('x',name,j)-.5),.06*(rnd('y',name,j)-.5)); a,b=f(j),f(j+1); w=sm(.0,.07,t-1.3*j-1.23); return ((a[0]+(b[0]-a[0])*w)*k,(a[1]+(b[1]-a[1])*w)*k)

# ------------------------------------------------------------ putting moves together
ev=lambda f,t: f(t) if callable(f) else dict(f)
def seq(*L,xf=.35):
    "a chain of moves: (from beat, move[, length of the cross-fade])"
    def f(t):
        i=max([0]+[j for j,q in enumerate(L) if t>=q[0]]); a=L[i][0]; p=ev(L[i][1],t); w=L[i][2] if len(L[i])>2 else xf
        return mix(ev(L[i-1][1],t),p,sm(0,1,(t-a)/w)) if i and w>0 and t<a+w else p
    return f
def lay(f,g,w): return lambda t: mix(ev(f,t),ev(g,t),w(t) if callable(w) else w)
def plus(f,**k): return lambda t: add(ev(f,t),**{n:(v(t) if callable(v) else v) for n,v in k.items()})
def fput(f,**k): return lambda t: put(ev(f,t),**{n:(v(t) if callable(v) else v) for n,v in k.items()})
def dl(f,d): return lambda t: ev(f,t-d)
def mirror(p):
    o={}
    for k,v in p.items():
        n=k
        if k[-1] in'LR' and k[:-1] in('arm','hand','elbow','wrist','twist','foot','knee','ik'): n=k[:-1]+('R' if k[-1]=='L' else 'L')
        if k[:-1] in('hand','elbow','knee','foot') and v is not None: v=(-v[0],*v[1:4],*[-q for q in v[4:]]) if k[:-1]=='foot' else (-v[0],*v[1:])
        elif k in('x','yaw','roll'): v=-v
        elif k=='hip': v=(-v[0],*v[1:])
        elif k in('hiprot','spine'): v=(v[0],-v[1],-v[2])
        elif k=='head': v=(-v[0],v[1],-v[2]) if len(v)>2 else (-v[0],v[1])
        o[n]=v
    return o
def mir(f): return lambda t: mirror(ev(f,t))
def arcjump(t,t0,t1,p0,p1,h):
    "flies from p0 to p1 between two beats: position, and how far through it is"
    k=cl((t-t0)/(t1-t0)); return tuple(a+(b-a)*k for a,b in zip(p0,p1))[:2]+(p0[2]+(p1[2]-p0[2])*k+h*hop(k),),k
def land(t,t1,d=.16): u=t-t1; return 1. if u<0 else 1-d*math.exp(-u*5.)*cos(u*9.)
# ------------------------------------------------------------ every animal's own move on its own sound. PS: the beats of the sound
def s_cow(PS):
    def f(t): q=pulse(t,PS,.28,.85); return mix(step(t,.5),dict(hip=(0,-.03,-.02),spine=(.20,0,0),head=(0,-.30,.10*sin(pi*t)),armL=(60,64,.64),armR=(60,64,.64),sq=1.03,face=dict(browh=1.15)),q)
    return f
def s_pig(PS):
    def f(t): q=pulse(t,PS,.24,.62); j=abs(sin(tau*2*t)); return mix(twist(t),dict(z=.05*j,hip=(0,0,-.05),spine=(.18,0,0),head=(0,-.20+.12*j,.06),armL=(62,26,.60),armR=(62,26,.60),sq=.955,nose=(0,-.22),face=dict(puff=.7,browh=1.,happy=.0)),q)
    return f
def s_sheep(PS):
    def f(t): q=pulse(t,PS,.24,.75); sh=sin(t*Q_*tau*8.5); return mix(upsway(t),dict(hip=(0,-.02,-.01),spine=(.12,0,0),head=(.02*sh,-.14,.055*sh),armL=(72+5*sh,46,.70),armR=(72-5*sh,46,.70),sq=1.03+.012*sh,face=dict(wide=1.1,browh=1.25)),q)
    return f
def s_frog(PS):
    def f(t):
        b=step(t,.4); c=max([0.]+[sm(-.30,-.02,t-p)*(1-sm(.20,.34,t-p)) for p in PS]); z=max([0.]+[.36*hop((t-p-.26)/.52) for p in PS]); up=max([0.]+[sm(.12,.46,t-p)*(1-sm(.58,.94,t-p)) for p in PS]); b=mix(b,dict(hip=(0,0,-.13),spine=(.12,0,0),head=(0,-.10,0),armL=(28,30,.84),armR=(28,30,.84),sq=.86,footL=(-.05,0,0),footR=(.05,0,0),face=dict(puff=1.,browh=.9)),c); b=mix(b,dict(hip=(0,0,.02),head=(0,-.10,0),armL=(142,8,1.08),armR=(142,8,1.08),footL=(-.10,.05,-.09,.6),footR=(.10,.05,-.09,.6),sq=1.12,face=dict(browh=1.3)),up); b['z']=b.get('z',0)+z; return b
    return f
def s_cat(PS):
    def f(t): q=pulse(t,PS,.27,.80); w=sin(tau*2*t); return mix(disco(t),dict(hip=(.05,0,-.01),hiprot=(0,.12,.16),spine=(.04,-.10,-.10),head=(.04,-.05,.22),armR=(126,48,.66),wristR=(0,-.35+.55*w),armL=(40,30,.72),sq=1.01,face=dict(happy=.0,browh=1.1,wide=1.05)),q)
    return f
def s_lion(PS):
    def f(t): q=pulse(t,PS,.28,.80); return mix(clap(t),growl(1.),q)
    return f
def stomp(t):
    s=snap(cos(pi*t)); d=down(t); l=sin(pi*t); return dict(x=.05*s,hip=(.05*s,0,-.035*d),hiprot=(0,.07*s,-.10*s),spine=(0,-.05*s,0),head=(.04*s,.03*d,.07*s),armL=(44-20*s,18,.92),armR=(44+20*s,18,.92),footL=(0,-.03,.12*max(0,l)**1.3),footR=(0,-.03,.12*max(0,-l)**1.3),sq=1-.03*d,trunk=dict(side=.35+.35*s,curl=.25+.2*s))
def s_elephant(PS):
    def f(t): q=pulse(t,PS,.28,.80); return mix(stomp(t),dict(hip=(0,.02,0),spine=(-.10,0,0),head=(0,-.24,0),armL=(108,12,1.),armR=(108,12,1.),sq=1.035,trunk=dict(up=1.),R=dict(earL=(0,0,-.55),earR=(0,0,.55)),face=dict(browh=1.2)),q)
    return f
Q_=.5; SIG=dict(cow=s_cow,pig=s_pig,sheep=s_sheep,frog=s_frog,cat=s_cat,lion=s_lion,elephant=s_elephant)
