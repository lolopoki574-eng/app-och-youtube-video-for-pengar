"""Direction: every scene is a pure function of local time -> actors, eggs, particles, camera."""
import math,numpy as np,soundfile as sf,functools
import tl; from tl import *
from engine import *
from paths import ROOT
PI=math.pi
c01=lambda x:0. if x<0 else 1. if x>1 else x
def sm(a,b,t): x=c01((t-a)/(b-a)); return x*x*(3-2*x)
def ln(a,b,t): return c01((t-a)/(b-a))
def eo(a,b,t): x=c01((t-a)/(b-a)); return 1-(1-x)**3
def back(a,b,t,s=1.9): x=c01((t-a)/(b-a)); return 1+(s+1)*(x-1)**3+s*(x-1)**2
def bump(a,b,t): return math.sin(PI*(t-a)/(b-a)) if a<t<b else 0.
def spr(t,t0,f=3.,d=6.): dt=t-t0; return math.exp(-d*dt)*math.cos(2*PI*f*dt) if dt>=0 else 0.
def sps(t,t0,f=3.,d=6.): dt=t-t0; return math.exp(-d*dt)*math.sin(2*PI*f*dt) if dt>=0 else 0.
def K(t,*p):
    if t<=p[0][0]: return p[0][1]
    for (a,u),(b,v) in zip(p,p[1:]):
        if t<=b: x=sm(a,b,t); return u+(v-u)*x
    return p[-1][1]
def H(*s): x=math.sin(sum(v*k for v,k in zip(s,(12.9898,78.233,37.719,4.137)))+1.31)*43758.5453; return x-math.floor(x)
def hop(t,t0,d,h,ant=.13,sq=.24):
    if ant<.05: ant=0.
    if t<t0-ant: return 0.,1.
    lo=1-sq*.8 if ant else 1.
    if t<t0: return 0.,1-sq*.8*sm(0,1,(t-t0+ant)/ant)
    if t<t0+d: u=(t-t0)/d; w=sm(0,.07,t-t0+.012); return 4*h*u*(1-u),lo*(1-w)+(1+.15*abs(1-2*u)**1.4)*w
    dt=t-t0-d; w=sm(0,.062,dt+.010); return 0.,1.13*(1-w)+(1-sq*math.exp(-8*dt)*math.cos(2*PI*2.9*dt))*w
def lerp(u,v,k): return [a+(b-a)*k for a,b in zip(u,v)]
def pose(**k):
    d=dict(x=0.,y=0.,z=0.,yaw=0.,pitch=0.,roll=0.,scale=1.,sq=1.,lean=[0.,0.],tw=0.,head=[0.,0.,0.],aL=[.35,.25,0.],aR=[.35,.25,0.],eyes=1.,happy=False,look=[0.,0.],mouth=0.,brow=[0.,0.],browup=0.,ear=[0.,0.],earb=[0.,0.],tuft=[0.,0.],tail=0.,trunk=[0.,-1.0],fL=[0.,0.,0.,0.],fR=[0.,0.,0.,0.],shadow=1.,cat_tail=[.5,.7],eyescale=1.,hat=None,ph=0.); d.update(k); return d
def dohop(p,t,*a,**k): z,s=hop(t,*a,**k); p['z']+=z; p['sq']*=s; return z
def blink(t,seed):
    n=int(t/2.6); r=1.
    for k in(n-1,n):
        tb=k*2.6+.5+1.7*H(seed,k); 
        for q in((tb,)+((tb+.26,) if H(seed,k,3)>.72 else ())): r*=1-.97*bump(q,q+.17,t)
    return r
@functools.lru_cache(None)
def envelope(n):
    a,sr=sf.read(f'{ROOT}/sfx/{n}.wav'); h=480; e=np.sqrt(np.add.reduceat(a**2,np.arange(0,len(a),h))/h); e=np.convolve(e,np.ones(3)/3,'same'); return np.r_[e/e.max(),0,0]
EV={}
for sc_,t_,n_,g_,p_ in F: EV.setdefault(sc_,[]).append((t_,n_))
def voice(sc,t,names):
    m=0.
    for t0,n in EV.get(sc,()):
        if t0-.02<=t<t0+2.4 and any(n.startswith(q) for q in names):
            e=envelope(n); i=(t-t0+.03)*100
            if 0<=i<len(e)-1: j=int(i); m=max(m,e[j]*(1-i+j)+e[j+1]*(i-j))
    return min(1.,m*1.15)
VO={'pig':('oink','oink1','oink2'),'cow':('moo',),'frog':('ribbit','croak'),'lion':('rawr',),'sheep':('baa',),'cat':('meow',),'elephant':('trumpet',)}
class Sc:
    def __init__(s): s.act=[]; s.eggs=[]; s.fx=[]; s.cam=dict(z=1.,at=None,off=(0,0),blur=0.); s.k={}; s.extra=[]
    def add(s,name,p): s.act.append((name,p)); return p
def dmix(p,t,steps,amp=1.,b0=0.,x=.11):
    """steps: [(start, style), ...] blended over 2x seconds around each change"""
    i=max([0]+[j for j,(a,_) in enumerate(steps) if t>=a]); A=pose(); dance(A,t,steps[i][1],amp,b0); near=None
    if i+1<len(steps) and steps[i+1][0]-t<x: near=(steps[i+1][1],sm(steps[i+1][0]-x,steps[i+1][0]+x,t))
    elif i>0 and t-steps[i][0]<x: near=(steps[i-1][1],1-sm(steps[i][0]-x,steps[i][0]+x,t))
    if near and near[0]!=steps[i][1]:
        B=pose(); dance(B,t,near[0],amp,b0); k=near[1]
        for a in('z','sq','roll','yaw'): A[a]+=(B[a]-A[a])*k
        for a in('aL','aR','head','fL','fR'): A[a]=lerp(A[a],B[a],k)
    for a in('z','roll','yaw'): p[a]+=A[a]
    p['sq']*=A['sq']; p['aL'],p['aR'],p['fL'],p['fR']=A['aL'],A['aR'],A['fL'],A['fR']; p['head']=[u+v for u,v in zip(p['head'],A['head'])]
def dance(p,t,st,amp=1.,b0=0.):
    b=t*2+b0; ph=b%1; sw=math.sin(PI*b); up=math.sin(PI*ph); k=int(math.floor(b))
    if st!=3: p['z']+=.12*amp*up; p['sq']*=1-.11*amp*math.cos(2*PI*ph)
    if st==0: p['roll']+=.13*amp*sw; p['aL']=[1.55+.95*sw,.25,0]; p['aR']=[1.55-.95*sw,.25,0]; p['head'][2]+=.10*sw
    elif st==1: p['yaw']+=.50*amp*sw; p['aL']=[1.15+.25*up,.5+.5*sw,0]; p['aR']=[1.15+.25*up,.5-.5*sw,0]; p['roll']+=.05*sw
    elif st==2: p['aL']=[.7+1.9*up,.2,0]; p['aR']=[.7+1.9*up,.2,0]; p['head'][1]+=.10*up
    elif st==3: s2=math.sin(PI*b/2); p['roll']+=.13*amp*s2; p['sq']*=1+.02*math.cos(PI*b); p['aL']=[.7+.25*s2,.35,0]; p['aR']=[.7-.25*s2,.35,0]; p['head'][2]+=.12*s2
    elif st==4: p['aL']=[2.35+.35*math.sin(2*PI*b),.15,0]; p['aR']=[2.35-.35*math.sin(2*PI*b),.15,0]; p['roll']+=.09*sw
    if st!=3: p['fL'][2]+=.05*max(0,sw)*amp; p['fR'][2]+=.05*max(0,-sw)*amp
def spin(p,t,t0,d=.5,h=.45,turns=1): z=dohop(p,t,t0,d,h); p['yaw']+=2*PI*turns*sm(t0,t0+d,t); return z
# ------------------------------------------------ particles
CC=['ff4d4d','ffb02e','ffe14a','4fd15c','3fa9ff','9b6bff','ff7ac0','ffffff']; CL=[srgb(c) for c in CC]
def confetti(s,t,t0,p,n=110,v=5.2,seed=0,cols=None,up=1.,life=3.2,size=.075,g=4.2,spread=1.):
    dt=t-t0
    if dt<0 or dt>life: return
    for i in range(n):
        a=2*PI*H(seed,i,1); e=(.25+1.1*H(seed,i,2)); sp=v*(.45+.75*H(seed,i,3)); vx,vy,vz=math.cos(a)*math.cos(e)*sp*spread,math.sin(a)*math.cos(e)*sp*.5,math.sin(e)*sp*up; k=2.1; d=(1-math.exp(-k*dt))/k; x=p[0]+vx*d; y=p[1]+vy*d; z=p[2]+vz*d-g*(dt-d)/k; x+=.10*math.sin(dt*5+i); 
        if z<.02: continue
        c=(cols or CL)[int(H(seed,i,4)*len(cols or CL))%len(cols or CL)]; sh=.75+.25*math.sin(dt*11+i); al=c01((life-dt)/.6); q=H(seed,i,5); s.fx.append(((x,y,z),size*(.7+.7*H(seed,i,6)),i+dt*(4+6*H(seed,i,7))*(1 if i%2 else -1),abs(math.cos(dt*(6+5*H(seed,i,8))+i))*.85+.15,7 if q<.55 else 8 if q<.8 else 13,(c[0]*sh,c[1]*sh,c[2]*sh,al),0.))
def burst(s,t,t0,p,n=14,spr_=1,col='ffe14a',v=3.,life=.75,size=.15,add=0.,seed=0):
    dt=t-t0
    if dt<0 or dt>life: return
    c=srgb(col); u=dt/life
    for i in range(n): a=2*PI*(i/n+.03*H(seed,i)); r=v*(1-math.exp(-4.2*dt))/4.2*2.0*(.8+.4*H(seed,i,2)); s.fx.append(((p[0]+math.cos(a)*r,p[1]-.25,p[2]+math.sin(a)*r-.5*dt*dt),size*(1-u)**.6*(.7+.6*H(seed,i,3)),a+dt*5,1.,spr_,(*c,1.),add))
def puffs(s,t,t0,p,n=9,size=.30,life=.9,seed=0,col='ffffff',v=1.5,rise=.45):
    dt=t-t0
    if dt<0 or dt>life: return
    c=srgb(col); u=dt/life
    for i in range(n): a=2*PI*(i/n)+H(seed,i); r=v*(1-math.exp(-4*dt))/4*2; s.fx.append(((p[0]+math.cos(a)*r,p[1]-.1+math.sin(a)*r*.4,p[2]+.12+abs(math.sin(a))*r*rise),size*(.5+.9*u)*(.7+.6*H(seed,i,2)),a+dt,1.,6,(*c,.85*(1-u)**1.3),0.))
def rays(s,t,t0,t1,p,size=2.2,col='fff2b0',al=.55,spd=.5):
    if t0<t<t1: k=min(sm(t0,t0+.2,t),1-sm(t1-.35,t1,t)); s.fx.append((p,size*(.7+.3*k),t*spd,1.,14,(*srgb(col),al*k),.85)); s.fx.append((p,size*.8,-t*spd*.6,1.,14,(*srgb(col),al*.6*k),.85)); s.fx.append((p,size*.9,0,1.,0,(*srgb(col),al*.8*k),.9))
def notes(s,t,t0,t1,p,seed=0,rate=2.,col=None):
    n0=int((max(t0,t-1.7)-t0)*rate); n1=int((min(t,t1)-t0)*rate) if t>t0 else -1
    for i in range(n0,n1+1):
        tb=t0+i/rate; dt=t-tb
        if 0<=dt<1.7: c=CL[(i+seed)%7]; u=dt/1.7; s.fx.append(((p[0]+(H(seed,i)-.5)*1.5+.25*math.sin(dt*4+i),p[1],p[2]+dt*.85),.20*min(1,dt*7)*(1-.35*u),.25*math.sin(dt*5+i),1.,3 if i%2 else 11,(*c,c01((1-u)*3)),0.))
def hearts(s,t,t0,p,n=5,seed=0):
    for i in range(n):
        dt=t-t0-i*.13
        if 0<=dt<1.4: u=dt/1.4; s.fx.append(((p[0]+(i-(n-1)/2)*.28+.07*math.sin(dt*6+i),p[1],p[2]+dt*.75),.15*min(1,dt*8),.2*math.sin(dt*5+i),1.,2,(*srgb('ff5f8f'),c01((1-u)*3)),0.))
def zzz(s,t,t0,t1,p,per=.85):
    n=int((t-t0)/per); fo=1-sm(t1,t1+.22,t)
    if fo<=0: return
    for i in range(max(0,n-3),n+1):
        tb=t0+i*per; dt=t-tb
        if 0<=dt<2.2 and tb<t1: u=dt/2.2; s.fx.append(((p[0]+.35*u+.10*math.sin(dt*3),p[1],p[2]+.95*u),.10+.13*u,.2*math.sin(dt*2.4),1.,4,(*srgb('dfe6ff'),fo*math.sin(PI*u)**.6),0.))
def bang(s,t,t0,p,d=.8,col='ff4d4d',size=.25,side=.74,dz=-.42):
    if t0<t<t0+d: s.fx.append(((p[0]+side,p[1]-.25,p[2]+dz+.05*sps(t,t0,4,4)),size*back(t0,t0+.16,t,3)*(1-sm(t0+d-.14,t0+d,t)),.12*math.sin(t*20)*math.exp(-(t-t0)*4),1.,15,(*srgb(col),1.),0.))
def feathers(s,t,t0,p,n=9,seed=0,vx=0.):
    for i in range(n):
        dt=t-t0-.02*i
        if 0<=dt<1.8: a=2*PI*H(seed,i); u=dt/1.8; s.fx.append(((p[0]+math.cos(a)*.7*(1-math.exp(-3*dt))+vx*dt+.12*math.sin(dt*5+i),p[1]-.2,p[2]+.55*(1-math.exp(-3*dt))*(.5+H(seed,i,2))-.35*dt*dt),.085,a+math.sin(dt*4+i),.8,9,(*srgb('ffd23a'),c01((1-u)*2.5)),0.))
def stars_round(s,t,t0,t1,p,r=.42):
    if t0<t<t1:
        k=min(sm(t0,t0+.15,t),1-sm(t1-.2,t1,t))
        for i in range(5): a=t*5+i*2*PI/5; s.fx.append(((p[0]+math.cos(a)*r,p[1]+math.sin(a)*r,p[2]+.05*math.sin(a*2)),.085*k,t*4,1.,1,(*srgb('ffe14a'),1.),0.))
def ambient(s,sc,t,T0):
    g=t+T0
    if sc=='purple':
        for i in range(26): x=(H(i,1)-.5)*8+.5*math.sin(g*.5+i); y=(H(i,2)-.3)*4; z=.3+2.4*H(i,3)+.25*math.sin(g*.8+i*2); a=max(0.,math.sin(g*(1.1+H(i,4))+i*1.7)); s.fx.append(((x,y,z),.075+.03*a,0,1.,0,(*srgb('d8ff8a'),.95*a),.9))
    elif sc=='pink':
        for i in range(34): per=6+3*H(i,1); u=((g+per*H(i,2))%per)/per; s.fx.append((((H(i,3)-.5)*8.5-1.2*u+.25*math.sin(g*1.6+i),(H(i,4)-.35)*4,3.3-3.3*u),.05+.02*H(i,5),g*1.5+i,.35+.6*abs(math.sin(g*2+i)),9,(*srgb('ffb9d8'),.95),0.))
    elif sc in('orange',):
        for i in range(18): u=((g*.09+H(i,2))%1); s.fx.append((((H(i,3)-.5)*8+.4*math.sin(g+i),(H(i,4)-.35)*4,.2+2.8*u),.035,0,1.,0,(*srgb('ffe9a8'),.8*math.sin(PI*u)),.7))
    else:
        for i in range(12): u=((g*.05+H(i,2))%1); s.fx.append((((H(i,3)-.5)*8.5+.7*math.sin(g*.6+i),(H(i,4)-.4)*4,.4+2.2*H(i,5)+.3*math.sin(g*.9+i)),.030,0,1.,0,(*srgb('fffbe0'),.7*math.sin(PI*u)),.6))
# ------------------------------------------------ shared pieces of an egg scene
XE=.75; HP=-1.12; KX=-.40
def enter(p,t,x1=HP,x0=-3.9):
    xs=[x0,x0+(x1-x0)*.36,x0+(x1-x0)*.70,x1]; ts=(.10,.50,.90); x=x0
    for i,a in enumerate(ts): x+=(xs[i+1]-xs[i])*ln(a,a+.34,t); dohop(p,t,a,.34,.34-.05*i,ant=.10,sq=.20)
    p['x']=x; f=1-sm(1.25,1.55,t); p['yaw']=1.05*f+.45*(1-f); a=f*(.9+.5*bump(.1,1.25,t)); p['aL']=[.35+a,.25,0]; p['aR']=[.35+a,.25,0]
def peck(t,ts,pre=.13,post=.20):
    v=0.
    for k in ts:
        if k-pre<t<=k: v=max(v,((t-k+pre)/pre)**2)
        elif k<t<k+post: v=max(v,(1-(t-k)/post)**1.5)
    return v
def knockpose(p,t,ts,x=KX,x0=HP,deep=.55):
    a=sm(ts[0]-.42,ts[0]-.12,t)*(1-sm(ts[-1]+.24,ts[-1]+.60,t)); p['x']+=(x-x0)*a; p['yaw']+=(1.30-p['yaw'])*a; k=peck(t,ts); p['pitch']+=(.16-(.16+deep)*k)*a; p['x']+=.10*k*a; p['aL']=[.35+.5*a,.25-.5*a,0]; p['aR']=[.35+.5*a,.25-.5*a,0]; p['eyes']*=1-.75*k*a; p['look'][0]+=.6*a; p['brow'][0]+=.16*a
def eggknock(e,t,ts,amp=.10):
    for k in ts: e['tilt'][0]+=amp*sps(t,k,3.6,7); e['sq']*=1-.05*spr(t,k,5,10)
def eggd(color,**k): d=dict(color=color,x=XE,y=0.,z=0.,scale=1.42,sq=1.,tilt=[0.,0.],yaw=0.,crack=0.,half=0,zc=.60,off=None,glow=0.,spin=(0.,0.),shadow=1.); d.update(k); return d
def rattle(e,t,ivs):
    for a,b,amp in ivs:
        if a<t<b: k=math.sin(PI*(t-a)/(b-a))**.5; e['tilt'][0]+=amp*k*math.sin(t*2*PI*7.5); e['z']+=.05*amp*8*k*abs(math.sin(t*2*PI*5)); e['sq']*=1+.05*k*math.sin(t*2*PI*7.5)
def crackv(t,*ks): return K(t,*[(a,v) for a,v in ks])
def shells(s,color,t,tp=8.,x=XE,scale=1.42,hatx=None,soft=False,vx=2.1):
    dt=t-tp
    if dt<0: return
    if dt<3.4:
        k=1-sm(2.9,3.4,dt); s.eggs.append(eggd(color,x=x,y=.10+.40*eo(.12,.85,dt),half=2,scale=scale*max(k,.01),sq=1-.16*spr(t,tp,3.4,5),tilt=[.05*sps(t,tp,2.6,4),0]))
    if hatx is None and dt<1.6:
        off=(vx*dt,.6*dt,(6.4*dt-4.9*dt*dt) if not soft else 1.6*dt+.5*dt*dt); s.eggs.append(eggd(color,x=x,y=.10,half=1,scale=scale,off=off,spin=(4.2*dt if not soft else .4*math.sin(dt*3),2.2*dt if not soft else 0.),shadow=0.))
def born(p,t,tp=8.,tl_=8.7,x=XE,y1=-.42,h=.62,scale=1.,turns=1):
    u=ln(tp,tl_,t); p['x']=x; p['y']=.10+(y1-.10)*u; p['scale']=scale*max(.05,.28+.72*back(tp+.03,tp+.46,t,1.4)) if t<tl_ else scale
    z,q=hop(t,tp,tl_-tp,h*(1),ant=.01); p['z']=z+.35*(1-u); p['sq']*=q; p['yaw']+=2*PI*turns*(eo(tp,tp+.42,t) if turns==1 else sm(tp,tl_-.15,t))
    a=1-sm(tl_+.95,tl_+1.35,t); p['aL']=[.35+2.1*a,.2,0]; p['aR']=[.35+2.1*a,.2,0]
def tada(p,t,a=8.75,b=9.8):
    if a<t<b+.3: k=sm(a,a+.12,t)*(1-sm(b,b+.3,t)); p['happy']=p['happy'] or (a+.35<t<b-.05); p['mouth']=max(p['mouth'],.65*k); p['head'][1]+=.10*k; p['roll']+=.06*k*math.sin((t-a)*9)
def shots(s,t,cuts):
    # cuts: (start, z0, z1, at0, at1, off) ; linear push inside a shot
    for i,c in enumerate(cuts):
        e=cuts[i+1][0] if i+1<len(cuts) else 99.
        if c[0]<=t<e: u=ln(c[0],min(e,c[0]+(c[6] if len(c)>6 else 4.)),t); u=u*u*(3-2*u); s.cam.update(z=c[1]+(c[2]-c[1])*u,at=tuple(np.array(c[3])+(np.array(c[4])-np.array(c[3]))*u),off=c[5]); s.cam['blur']=c01((s.cam['z']-1.08)/.5)*1.05; return
def shake(s,t,t0,amp,d=5.,f=11.):
    dt=t-t0
    if 0<=dt<1.4: k=amp*math.exp(-d*dt); o=s.cam.get('sh',(0,0)); s.cam['sh']=(o[0]+k*math.sin(dt*2*PI*f),o[1]+k*math.cos(dt*2*PI*f*.83+.6)); s.cam['z']*=1+.35*k
def popfx(s,t,tp,color,x=XE,soft=False):
    c=[srgb(q) for q in EGGS[color][:3]]+[srgb('ffffff'),srgb('ffe14a')]
    rays(s,t,tp,tp+1.5,(x,.9,1.05),2.3 if not soft else 2.0,al=.55 if not soft else .4); burst(s,t,tp,(x,-.2,1.0),16,1,'ffe14a',4.6,.8,.17); burst(s,t,tp+.03,(x,-.2,1.0),12,5,'ffffff',3.4,.9,.22,.8,3)
    if not soft: confetti(s,t,tp,(x,-.1,1.0),120,6.2,int(x*7)+len(color),c+CL[:7]); puffs(s,t,tp,(x,-.2,.15),10,.34); shake(s,t,tp,.035)
    else: burst(s,t,tp+.15,(x,-.2,1.2),20,5,'fff3c0',2.6,1.6,.16,.8,5)
def pipface(p,sc,t,seed=1):
    m=voice(sc,t,('p_',)); p['mouth']=max(p['mouth'],m); p['eyes']*=blink(t,seed)
def aniface(p,sc,t,name,seed):
    m=voice(sc,t,VO[name]); p['mouth']=max(p['mouth'],m); p['eyes']*=blink(t,seed); return m
def duet(s,sc,t,pip,ani,name,sp=0,sa=0,t0=12.,hits=(15.,15.45),amp=1.):
    """12-16 s: the hook. Two dancers, then the animal answers on the free beats."""
    if t<t0-.05: return
    k=sm(t0-.05,t0+.2,t)
    for p,st,b0 in((pip,sp,0.),(ani,sa,1.)):
        q=pose(); dmix(q,t,[(0,st),(14.,st if sp==3 else (1 if st==0 else 0))],amp*(1-sm(14.80,14.98,t)),b0)
        for a in('z','roll','yaw'): p[a]+=q[a]*k
        p['sq']*=1+(q['sq']-1)*k; p['aL']=[u+(v-u)*k for u,v in zip(p['aL'],q['aL'])]; p['aR']=[u+(v-u)*k for u,v in zip(p['aR'],q['aR'])]; p['head']=[u+v*k for u,v in zip(p['head'],q['head'])]; p['fL']=q['fL']; p['fR']=q['fR']
    if t>14.86:
        e=sm(14.86,15.04,t); pip['aL']=lerp(pip['aL'],[.85,.25,0],e); pip['aR']=lerp(pip['aR'],[.85,.25,0],e); pip['yaw']+=.35*e; pip['look'][0]=.8*e; ani['aL']=lerp(ani['aL'],[1.9,.3,0],e); ani['aR']=lerp(ani['aR'],[1.9,.3,0],e)
        for h in hits: dohop(ani,t,h,.32,.30,ant=.09)
        dohop(pip,t,15.5,.3,.22,ant=.09); 
    pip['happy']=pip['happy'] or 12.2<t<14.8; ani['happy']=ani['happy'] or (12.6<t<14.7 and name not in('sheep',))
    notes(s,t,12.05,14.9,(-.15,-.1,1.45),len(name),2.2)
CUTS=lambda ax=XE,az=.80:[(0.,1.0,1.10,(-.1,0,1.0),(-.1,0,.95),(0,0),1.9),(1.86,1.34,1.40,(.12,0,.78),(.12,0,.80),(0,.02),3.),(4.92,1.42,1.60,(-.22,0,.82),(-.14,0,.80),(0,.02),3.05),(7.97,1.0,1.06,(.1,0,1.02),(.1,0,1.0),(0,0),2.),(10.02,1.27,1.33,(-.12,-.2,az+.21),(-.08,-.2,az+.21),(0,0),1.8),(11.97,1.14,1.20,(-.12,0,.90),(-.12,0,.90),(0,.05),4.)]
def beatcam(s,t,a=12.,b=15.9,amp=.018):
    if a<t<b: s.cam['z']*=1+amp*math.exp(-6*((t*2)%1))
# ------------------------------------------------ scenes
def sc_red(t):
    s=Sc(); C='red'; pip=pose(); enter(pip,t); knockpose(pip,t,KN)
    if t<8: e=eggd(C,crack=crackv(t,(5.1,0),(5.3,.22),(5.95,.22),(6.15,.5),(6.95,.5),(7.2,1.))); eggknock(e,t,KN); rattle(e,t,((5.1,5.65,.06),(5.95,6.5,.09),(6.95,8.0,.13))); s.eggs.append(e)
    # listen, wonder
    k=sm(3.35,3.7,t)*(1-sm(4.95,5.1,t)); pip['roll']+=.20*k; pip['head'][2]+=.16*k; pip['look'][0]+=.9*sm(3.3,3.6,t)*(1-sm(8.2,8.4,t)); pip['browup']+=k; pip['aL']=[pip['aL'][0]+.75*k,.6*k+.25,0]; pip['aR']=[pip['aR'][0]+.75*k,.6*k+.25,0]
    dohop(pip,t,5.16,.26,.24); pip['x']-=.16*sm(5.16,5.4,t)*(1-sm(5.7,6.2,t)); lean=sm(5.7,6.2,t)*(1-sm(6.92,7.02,t)); pip['x']+=.34*lean; pip['pitch']-=.16*lean; pip['yaw']+=.45*lean; dohop(pip,t,7.0,.28,.30); pip['x']-=.10*sm(7.0,7.2,t)
    hide=sm(7.3,7.5,t)*(1-sm(8.0,8.14,t)); pip['aL']=[pip['aL'][0]*(1-hide)+.75*hide,.25+2.05*hide,.9*hide]; pip['aR']=[pip['aR'][0]*(1-hide)+.75*hide,.25+2.05*hide,.9*hide]; pip['eyescale']+=.12*(bump(5.1,6.9,t)>0)*1.
    if hide>.3: pip['eyes']=.05
    pop(s,t,C,pip)
    ani=pose(yaw=-.18); 
    if t>=8: born(ani,t); shells(s,C,t,hatx=1); tada(ani,t); m=aniface(ani,'red',t,'pig',3); ani['happy']=ani['happy'] or 10.7<t<11.2; ani['sq']*=1+.05*m; ani['head'][1]+=.12*m; ani['ear']=[.25*math.sin(t*14)*m,.25*math.sin(t*14)*m]; [dohop(ani,t,h,.26,.16,ant=.06) for h in(10.28,10.76)]
    # the lid lands on Pip
    if 8<=t<9.2: u=(t-8)/1.2; s.eggs.append(eggd(C,y=.0,half=1,x=XE,off=((pip['x']-XE)*u,-.0*u,9.05*u*1.2-6.28*(u*1.2)**2*1.0+u*(-.02)),spin=(-2*PI*u,0),shadow=0.,scale=1.42-(1.42-1.18)*u))
    if 9.2<=t<11.75: pip['hat']=(C,1.18,1.06,.10*math.sin(t*6)*math.exp(-(t-9.2)*2)+.06); pip['sq']*=1-.25*spr(t,9.2,3.1,7); pip['look'][1]+=.9*sm(9.25,9.4,t)*(1-sm(10.0,10.2,t)); pip['browup']+=sm(9.2,9.32,t)*(1-sm(11.6,11.74,t)); pip['eyes']*=1-.95*bump(9.18,9.4,t)
    pip['roll']+=.22*math.sin(t*2*PI*5)*bump(11.4,11.85,t)
    if 11.75<=t<12.7: d=t-11.75; s.eggs.append(eggd(C,half=1,x=pip['x'],scale=1.18,off=(-2.6*d,-.3*d,.38+4.5*d-4.9*d*d),spin=(-7*d,0),shadow=0.)); 
    if 10.2<t<11.3: pip['happy']=True
    dohop(pip,t,11.35,.3,.25); duet(s,'red',t,pip,ani,'pig'); pipface(pip,'red',t); s.add('pip',pip)
    if t>=8: s.add('pig',ani)
    c=CUTS(); shots(s,t,c); popfx(s,t,8.,C); beatcam(s,t); bang(s,t,5.16,(pip['x'],-.3,1.72),.6); return s
def pop(s,t,C,pip,x0=None):
    """Pip's reaction to any pop"""
    if t<8: return
    dohop(pip,t,8.0,.42,.42,ant=.01); k=sm(8.0,8.12,t)*(1-sm(8.8,9.3,t)); pip['pitch']+=.22*k; pip['aL']=lerp(pip['aL'],[2.25,.2,0],k); pip['aR']=lerp(pip['aR'],[2.25,.2,0],k); pip['mouth']=max(pip['mouth'],.7*sm(8.02,8.1,t)*(1-sm(8.9,9.2,t))); pip['eyescale']+=.14*sm(8.0,8.1,t)*(1-sm(9.6,9.9,t)); pip['look'][0]=.9*(1-sm(11.8,12.,t)); pip['browup']+=1.2*k; pip['yaw']+=(.62-.45)*sm(8.4,8.8,t)*(1-sm(11.7,12.,t))
def sc_blue(t):
    s=Sc(); C='blue'; pip=pose(); enter(pip,t); knockpose(pip,t,KN); BK=(4.,4.5,5.)
    if t<8:
        e=eggd(C,crack=crackv(t,(6.25,0),(6.4,.35),(7.05,.35),(7.25,1.))); eggknock(e,t,KN)
        for b in BK: dohop_e(e,t,b-.17,.17,.16); e['tilt'][0]-=.14*bump(b-.17,b+.10,t); e['sq']*=1-.10*spr(t,b,4,9)
        rattle(e,t,((6.25,6.6,.07),(6.6,7.0,.05),(7.05,8.0,.14))); s.eggs.append(e)
    dohop(pip,t,4.03,.40,.46,ant=.02); pip['x']-=.22*sm(4.03,4.4,t)*(1-sm(5.9,6.4,t)); k=sm(4.03,4.1,t)*(1-sm(5.0,5.2,t)); pip['eyescale']+=.20*k; pip['aL']=[pip['aL'][0]+1.8*bump(4.03,4.5,t),.25,0]; pip['aR']=[pip['aR'][0]+1.8*bump(4.03,4.5,t),.25,0]; pip['look'][0]+=.9*sm(3.3,3.6,t)*(1-sm(5.2,5.35,t)); pip['browup']+=k
    [pip.__setitem__('head',[pip['head'][0]+.0,pip['head'][1]-.10*bump(b,b+.25,t),pip['head'][2]]) for b in BK]
    # look at the audience: did you see that?
    q=sm(5.2,5.4,t)*(1-sm(6.1,6.3,t)); pip['yaw']+=(-.10-pip['yaw'])*q; pip['mouth']=max(pip['mouth'],.6*q); pip['aL']=[pip['aL'][0]+.9*q,.7*q+.25,0]; pip['aR']=[pip['aR'][0]+1.4*q,.4*q+.25,0]; pip['eyescale']+=.12*q; pip['browup']+=q; g=sm(6.4,6.8,t)*(1-sm(7.0,7.1,t)); pip['x']+=.25*g; pip['pitch']-=.18*g; pip['look'][0]+=.9*sm(6.2,6.4,t)*(1-sm(8,8.1,t)); dohop(pip,t,7.1,.24,.22); pip['roll']+=.16*sm(7.3,7.5,t)*(1-sm(7.9,8.0,t)); pop(s,t,C,pip)
    ani=pose(yaw=-.18)
    if t>=8:
        born(ani,t); shells(s,C,t); tada(ani,t); m=aniface(ani,'blue',t,'cow',5); w=sm(10.2,10.5,t)*(1-sm(11.9,12.15,t)); ani['head'][1]+=.26*w; ani['head'][0]-=.35*w; ani['yaw']-=.55*w; ani['sq']*=1+.07*w; ani['aL']=[.35+.5*w,.25-.6*w,0]; ani['aR']=[.35+.5*w,.25-.6*w,0]; ani['eyes']*=1-.9*w*(10.7<t<11.7); ani['mouth']=max(ani['mouth'],.75*w*(t<11.95))
        # the moo is a gale: Pip slides away
        pip['x']-=1.25*sm(10.35,11.6,t)*(1-sm(11.95,12.35,t)); pip['pitch']+=.42*w; pip['yaw']+=.35*w; pip['tuft']=[0,1.1*w+.25*w*math.sin(t*40)]; pip['aL']=[pip['aL'][0]+.8*w+.3*w*math.sin(t*37),.25-.9*w,0]; pip['aR']=[pip['aR'][0]+.8*w+.3*w*math.sin(t*41),.25-.9*w,0]
        if w>.2: pip['eyes']=min(pip['eyes'],.45); feathers(s,t,10.6,(pip['x'],0,.9),10,4,-1.6)
        for i in range(24):
            u=((t*1.9+H(i,3))%1)
            if w>.05: s.fx.append(((XE-.55-3.2*u,-.3+.3*H(i,1),.55+.75*H(i,2)+.05*math.sin(t*9+i)),.055+.045*H(i,4),0,7.5,0,(1,1,1,.85*w*math.sin(PI*u)),.25))
    duet(s,'blue',t,pip,ani,'cow',2,0,hits=(15.,)); pipface(pip,'blue',t,2); s.add('pip',pip)
    if t>=8: s.add('cow',ani)
    c=CUTS(); c[1]=(1.86,1.22,1.27,(-.05,0,.84),(-.14,0,.86),(0,.02),3.); c[2]=(5.18,1.30,1.55,(-.25,0,.82),(-.14,0,.80),(0,.02),2.7); c[4]=(10.02,1.12,1.14,(-.50,0,1.10),(-.72,0,1.10),(0,0),1.9); shots(s,t,c); popfx(s,t,8.,C); beatcam(s,t); bang(s,t,4.03,(pip['x'],-.3,1.95),.7); return s
def dohop_e(e,t,t0,d,h): z,q=hop(t,t0,d,h,ant=.06,sq=.12); e['z']+=z; e['sq']*=q
def sc_green(t):
    s=Sc(); C='green'; pip=pose(); enter(pip,t); xl=-2.55
    r=sm(1.7,2.0,t)*(1-sm(3.05,3.3,t)); pip['x']+=(KX-HP)*r; pip['yaw']+=(1.30-pip['yaw'])*r; pip['pitch']+=.42*sm(1.85,2.15,t)*(1-sm(2.16,2.3,t))
    fl=sm(2.2,2.38,t)*(1-sm(2.85,3.15,t)); pip['pitch']-=1.12*fl; pip['z']-=.10*fl; pip['aL']=[pip['aL'][0]+1.5*fl,.25,0]; pip['aR']=[pip['aR'][0]+1.5*fl,.25,0]; pip['x']+=.28*fl
    if t<8:
        x,z,tl0=XE,0.,0.
        if 2.2<=t<3.02: u=(t-2.2)/.82; x=XE+(xl-XE)*u; z=4*1.80*u*(1-u); tl0=-2*PI*u
        elif 3.02<=t<5.3: x=xl
        elif 5.3<=t<6.1: u=(t-5.3)/.8; x=xl+(XE-xl)*u; z=4*1.80*u*(1-u); tl0=2*PI*u
        e=eggd(C,x=x,z=z,crack=crackv(t,(6.1,0),(6.25,.4),(7.05,.4),(7.25,1.)))
        for a,b in((2.2,3.02),(5.3,6.1)): 
            _,q=hop(t,a,b-a,1.,ant=.22,sq=.30); e['sq']*=q
        if z>0: e['off']=(0,0,0); e['spin']=(tl0,0)
        tease=sm(3.4,3.6,t)*(1-sm(4.5,4.7,t)); e['tilt'][0]+=.16*tease*math.sin((t-3.4)*2*PI*2.2); e['z']+=.10*tease*abs(math.sin((t-3.4)*2*PI*2.2)); rattle(e,t,((7.05,8.,.14),(6.75,7.0,.05))); s.eggs.append(e); puffs(s,t,3.02,(xl,0,0),8,.22,.6,2); puffs(s,t,6.1,(XE,0,0),8,.22,.6,3)
    lk=sm(3.2,3.4,t)*(1-sm(4.72,4.85,t)); pip['yaw']+=(.15-.45+.55*math.sin((t-3.3)*2*PI*.72))*lk; pip['head'][0]+=.35*math.sin((t-3.3)*2*PI*.72)*lk; pip['look'][0]+=.9*math.sin((t-3.3)*2*PI*.72)*lk; pip['browup']+=lk; pip['aR']=[pip['aR'][0]+1.0*lk,.25+1.5*lk,.6*lk]
    tn=sm(4.8,4.95,t)*(1-sm(5.5,5.85,t)); pip['yaw']+=(-1.0-pip['yaw'])*tn; dohop(pip,t,4.88,.28,.34); pip['eyescale']+=.18*tn; pip['look'][0]-=.8*tn; pip['aL']=[pip['aL'][0]+1.4*tn,.25,0]; pip['aR']=[pip['aR'][0]+1.4*tn,.25,0]; up=bump(5.3,6.1,t); pip['head'][1]+=.35*up; pip['look'][1]+=.9*up
    dz=sm(6.05,6.2,t)*(1-sm(6.95,7.1,t)); pip['roll']+=.18*dz*math.sin(t*2*PI*1.3); pip['head'][2]+=.2*dz*math.sin(t*2*PI*1.3+.8); stars_round(s,t,6.12,7.05,(pip['x']+.05,0,1.42)); pip['look'][0]+=.9*sm(7.1,7.2,t)*(1-sm(8,8.1,t)); dohop(pip,t,7.12,.24,.22); pop(s,t,C,pip)
    ani=pose(yaw=-.15)
    if t>=8:
        born(ani,t,8.,9.15,h=3.5,turns=2); shells(s,C,t); tada(ani,t,9.2,10.2); m=aniface(ani,'green',t,'frog',7); ani['sq']*=1+.10*m; ani['scale']*=1+.05*m; ani['eyescale']+=.10*m; pip['head'][1]+=.38*bump(8.05,9.25,t); pip['look'][1]+=.9*bump(8.05,9.3,t); puffs(s,t,9.15,(XE,-.42,0),9,.24,.6,5); shake(s,t,9.15,.010)
        z1=dohop(pip,t,9.17,.24,.14,ant=.01)
        if t>11.9: ani['z']+=0.
    if 10.6<t<11.5: pip['happy']=True
    dohop(pip,t,11.6,.28,.24); duet(s,'green',t,pip,ani,'frog',0,2,amp=1.15); pipface(pip,'green',t,4); s.add('pip',pip)
    if t>=8: s.add('frog',ani)
    c=[(0.,1.0,1.06,(-.1,0,1.0),(-.1,0,.98),(0,0),1.9),(1.86,1.02,1.02,(-.45,0,1.02),(-.6,0,1.02),(0,0),1.2),(3.12,1.10,1.18,(-.85,0,.95),(-.85,0,.92),(0,.02),2.),(5.22,1.02,1.02,(-.5,0,1.02),(-.3,0,1.02),(0,0),1.),(6.2,1.36,1.58,(-.16,0,.82),(-.12,0,.80),(0,.02),1.8),(7.97,1.0,1.0,(.05,0,1.05),(.05,0,1.05),(0,0),2.),(9.95,1.24,1.29,(-.12,-.2,1.07),(-.08,-.2,1.07),(0,0),1.9),(11.97,1.10,1.16,(-.12,0,.95),(-.12,0,.95),(0,.04),4.)]; shots(s,t,c); popfx(s,t,8.,C); beatcam(s,t); bang(s,t,4.88,(pip['x'],-.3,1.8),.6); return s
def sc_orange(t):
    s=Sc(); C='orange'; pip=pose(); enter(pip,t); knockpose(pip,t,KN); k=sm(3.35,3.7,t)*(1-sm(4.4,4.5,t)); pip['roll']+=.16*k; pip['head'][2]+=.14*k; pip['browup']+=k; pip['look'][0]+=.9*sm(3.3,3.6,t)*(1-sm(6.6,6.7,t))
    fr=sm(4.5,4.62,t)*(1-sm(6.62,6.72,t)); pip['x']+=(-.28+.018*math.sin(t*2*PI*15))*fr; pip['roll']+=.035*math.sin(t*2*PI*14)*fr; pip['sq']*=1-.10*fr; pip['eyescale']+=.16*fr; pip['brow'][0]-=.38*fr; pip['aL']=[.55*fr+pip['aL'][0]*(1-fr),1.5*fr+.25,.7*fr]; pip['aR']=[.55*fr+pip['aR'][0]*(1-fr),1.5*fr+.25,.7*fr]; dohop(pip,t,4.48,.24,.26,ant=.02)
    ty=ln(6.72,7.55,t); out_=t>7.55 and t<9.15
    if 6.72<t<=7.55: pip['x']-=3.6*ty; pip['z']+=.9*math.sin(PI*c01(ty*1.05)); pip['pitch']+=2*PI*2*ty; q=sm(6.72,6.84,t); pip['aL']=lerp(pip['aL'],[2.2,.2,0],q); pip['aR']=lerp(pip['aR'],[2.2,.2,0],q)
    if t<8:
        g=sm(4.45,4.8,t)*(1-sm(6.1,6.4,t)); R=sm(6.45,6.75,t); e=eggd(C,crack=crackv(t,(5.55,0),(5.7,.3),(6.5,.3),(6.7,.7),(7.35,.7),(7.5,1.)),glow=.9*R); eggknock(e,t,KN); e['tilt'][0]+=.030*g*math.sin(t*2*PI*13)+.09*R*math.sin(t*2*PI*9); e['sq']*=1+.02*g*math.sin(t*2*PI*13)+.07*R*math.sin(t*2*PI*6.5); e['scale']*=1+.10*R*(.5+.5*math.sin(t*2*PI*3.2)); e['z']+=.05*R*abs(math.sin(t*2*PI*6)); s.eggs.append(e)
        if R>0:
            for i in range(22): u=((t*2.6+H(i,3))%1); a=2*PI*H(i,1); s.fx.append(((XE+math.cos(a)*(.7+2.6*u),-.2,.8+math.sin(a)*(.6+2.0*u)),.05+.05*u,a,7.,0,(*srgb('fff0c0'),.75*R*math.sin(PI*u)),.6))
    pop(s,t,C,pip) if t>9.15 else None
    ani=pose(yaw=-.30); LS=.74
    if t>=8:
        born(ani,t,h=.95,scale=LS); shells(s,C,t,vx=1.6); tada(ani,t,8.75,9.7); m=aniface(ani,'orange',t,'lion',9); w=sm(10.3,10.5,t)*(1-sm(11.45,11.6,t)); ani['aL']=[ani['aL'][0]*(1-w)+.75*w,ani['aL'][1]*(1-w)+1.75*w,0]; ani['aR']=[ani['aR'][0]*(1-w)+.75*w,ani['aR'][1]*(1-w)+1.75*w,0]; ani['pitch']-=.16*w; ani['roll']+=.09*w*math.sin(t*2*PI*2); ani['mouth']=max(ani['mouth'],.95*m); dohop(ani,t,10.52,.3,.22); ani['tail']=.5*math.sin(t*7)
    if t>=9.15: 
        pip=pose(yaw=.75); u=sm(9.15,9.6,t); pip['x']=-3.6+1.05*u+(HP+2.55)*sm(9.95,10.35,t); pip['roll']=.28*u*(1-sm(9.9,10.1,t)); [dohop(pip,t,a,.2,.14,ant=.06) for a in(9.95,10.17)]; pip['look']=[.9,0]; pip['browup']=1; j=sm(10.55,10.62,t)*(1-sm(10.95,11.2,t)); dohop(pip,t,10.58,.28,.28,ant=.02); pip['aL']=[.35+1.5*j,.25,0]; pip['aR']=[.35+1.5*j,.25,0]; pip['eyescale']+=.15*j
        if 11.2<t<12: pip['happy']=True; pip['roll']+=.10*math.sin(t*2*PI*5); pip['sq']*=1+.05*math.sin(t*2*PI*8); pip['aL']=[.9,.9,.5]; pip['aR']=[.9,.9,.5]
    duet(s,'orange',t,pip,ani,'lion',0,2); pipface(pip,'orange',t,6)
    if not out_: s.add('pip',pip)
    if t>=8: s.add('lion',ani)
    c=CUTS(az=.62); c[2]=(4.92,1.32,1.42,(.05,0,.80),(.10,0,.82),(0,.02),1.6); c.insert(3,(6.5,1.22,1.12,(.10,0,.90),(.05,0,.95),(0,0),1.4)); c[4]=(7.97,1.04,1.16,(.38,0,1.06),(.45,0,.92),(0,0),1.1); c.insert(5,(9.1,1.0,1.04,(-.45,0,.95),(-.35,0,.95),(0,0),1.)); c[6]=(10.3,1.30,1.36,(-.05,-.2,1.02),(-.02,-.2,1.02),(0,0),1.6); shots(s,t,c)
    if 6.5<t<8.0: k=.022*sm(6.5,6.8,t); s.cam['sh']=(k*math.sin(t*2*PI*12),k*math.cos(t*2*PI*9.3))
    popfx(s,t,8.,C); beatcam(s,t); bang(s,t,4.48,(pip['x'],-.3,1.8),.6); return s
def sc_purple(t):
    s=Sc(); C='purple'; pip=pose(); steps=[.35+.42*i for i in range(6)]; x=-3.7
    for i,a in enumerate(steps): x+=.45*sm(a,a+.30,t); z=bump(a,a+.30,t); f='fL' if i%2 else 'fR'; pip[f]=[0,0,.13*z,.3*z]; pip['roll']+=.07*z*(1 if i%2 else -1); pip['z']+=.03*z
    ti=1-sm(2.9,3.1,t); pip['x']=x; pip['yaw']=1.0*ti+.45*(1-ti); pip['sq']*=1+.05*ti; pip['aL']=[.35+.85*ti,.25,0]; pip['aR']=[.35+.85*ti,.25,0]; pip['look'][0]+=.7*ti
    sh=sm(3.0,3.2,t)*(1-sm(3.95,4.1,t)); pip['yaw']+=(-.05-pip['yaw'])*sh; pip['aR']=[pip['aR'][0]*(1-sh)+.55*sh,.25+1.75*sh,1.0*sh]; pip['browup']+=sh; pip['lean'][0]+=.10*sh; TP=(4.5,5.,5.5); knockpose(pip,t,TP,x=KX,x0=-1.0,deep=.26)
    if t<8:
        b1=bump(.25,2.1,t)+bump(2.55,4.4,t); e=eggd(C,crack=crackv(t,(6.55,0),(6.75,.4),(7.25,.4),(7.45,1.)),glow=.55*sm(7.3,7.9,t)); e['sq']*=1+.085*b1-.04*bump(2.1,2.55,t); e['scale']*=1+.045*b1; e['tilt'][0]+=.035*math.sin(t*PI*.95)*(1-sm(5.9,6.1,t)); eggknock(e,t,TP,.035); rattle(e,t,((6.55,6.9,.05),(7.25,8.,.05))); s.eggs.append(e); zzz(s,t,.2,5.2,(XE+.12,-.3,1.45))
    k=sm(6.0,6.2,t)*(1-sm(8.0,8.2,t)); pip['look'][0]+=.8*k; pip['head'][2]+=.14*k; pip['aL']=[pip['aL'][0]+.5*k,.25+1.0*k,.5*k]; pip['aR']=[pip['aR'][0]+.5*k,.25+1.0*k,.5*k]; pip['eyescale']+=.10*k
    if t>=8: pip['look'][0]=.9*(1-sm(11.8,12,t)); q=sm(8,8.3,t)*(1-sm(9.3,9.7,t)); pip['aL']=[.35+.8*q,.25+.6*q,0]; pip['aR']=[.35+.8*q,.25+.6*q,0]; pip['mouth']=max(pip['mouth'],.45*q); pip['eyescale']+=.12*q; pip['browup']+=q; pip['yaw']+=.18*sm(8.3,8.7,t)*(1-sm(11.7,12,t)); dohop(pip,t,10.42,.34,.36); dohop(pip,t,11.9,.28,.2)
    ani=pose(yaw=-.18)
    if t>=8:
        u=sm(8.0,8.95,t); ani.update(x=XE,y=.10-.52*u,z=.35*(1-u)+.55*bump(8.0,8.95,t),scale=.55+.45*back(8.,8.5,t,1.2)); shells(s,C,t,soft=True); aw=sm(10.12,10.22,t); sl=1-aw; m=aniface(ani,'purple',t,'sheep',11); ani['eyes']=ani['eyes']*aw+.04*sl; ani['head'][2]+=.16*sl*math.sin((t-8)*1.7); ani['head'][1]-=.14*sl; ani['sq']*=1+.03*sl*math.sin((t-8)*3.4); zzz(s,t,8.7,10.1,(XE+.1,-.6,1.4),.6); dohop(ani,t,10.14,.32,.32,ant=.02); ani['eyescale']+=.16*bump(10.1,10.6,t); ani['head'][1]+=.16*m; ani['ear']=[.3*bump(10.1,10.7,t),.3*bump(10.1,10.7,t)]; ani['aL']=[.35+1.3*bump(10.1,10.8,t),.25,0]; ani['aR']=[.35+1.3*bump(10.1,10.8,t),.25,0]
        ani['happy']=11.5<t<12.4
    duet(s,'purple',t,pip,ani,'sheep',3,3,hits=(15.,)); 
    if 12.4<t<14.8: ani['eyes']=.04 if 13.2<t<14.6 else ani['eyes']; pip['happy']=True
    pipface(pip,'purple',t,8); s.add('pip',pip)
    if t>=8: s.add('sheep',ani)
    c=[(0.,1.0,1.10,(-.1,0,1.05),(-.1,0,1.0),(0,0),2.9),(2.97,1.30,1.34,(-.05,0,.86),(.05,0,.84),(0,.05),3.),(5.9,1.36,1.62,(-.10,0,.82),(-.06,0,.82),(0,.03),2.1),(7.97,1.08,1.16,(.1,0,1.0),(.1,0,.95),(0,.03),2.),(10.02,1.28,1.34,(-.10,-.2,1.0),(-.06,-.2,1.0),(0,0),1.9),(11.97,1.14,1.22,(-.12,0,.92),(-.12,0,.92),(0,.05),4.)]; shots(s,t,c); popfx(s,t,8.,C,soft=True); bang(s,t,10.14,(XE+.1,-.6,1.85),.55,'ffe14a',.24); hearts(s,t,12.6,(-.15,-.2,1.45),5,3); return s
def sc_pink(t):
    s=Sc(); C='pink'; pip=pose(); enter(pip,t); TK=sm(4.45,4.6,t)*(1-sm(6.05,6.2,t))
    pip['look'][0]+=.8*sm(1.95,2.1,t)*(1-sm(8.,8.1,t)); pip['look'][1]+=.8*sm(2.0,2.1,t)*(1-sm(3.7,4.,t)); q=sm(2.05,2.2,t)*(1-sm(3.6,3.9,t)); pip['browup']+=q; pip['eyescale']+=.12*q; dohop(pip,t,2.08,.28,.26,ant=.02); pip['aR']=[pip['aR'][0]+1.15*q,.25+.6*q,0]; near=sm(3.85,4.35,t)*(1-sm(7.95,8.05,t)); pip['x']+=.40*near; pip['yaw']+=.45*near; [dohop(pip,t,a,.2,.10,ant=.05) for a in(3.9,4.15)]
    pip['happy']=4.6<t<6.1; pip['roll']+=.10*TK*math.sin(t*2*PI*5.5); pip['sq']*=1+.05*TK*math.sin(t*2*PI*8); pip['aL']=[pip['aL'][0]+(.7+.4*math.sin(t*31))*TK,.25,0]; pip['aR']=[pip['aR'][0]+(.7+.4*math.sin(t*33))*TK,.25,0]
    b=sm(6.25,7.1,t)*(1-sm(7.16,7.24,t)); pip['pitch']+=.38*b+.05*math.sin(t*2*PI*7)*b; pip['head'][1]+=.25*b; pip['sq']*=1+.10*b; pip['mouth']=max(pip['mouth'],.5*b)
    if 6.35<t<7.45: pip['eyes']=.05
    az=sm(7.16,7.26,t)*max(0.,1-max(0.,t-7.24)/.5); pip['pitch']-=.75*az; pip['sq']*=1-.16*az; pip['x']-=.18*sm(7.22,7.35,t)*(1-sm(7.95,8.05,t))
    if 7.22<=t<7.8:
        for i in range(26): d=t-7.22; sp=2.2+3.2*H(i,1); r=(1-math.exp(-3.5*d))/3.5*sp*1.5; a=(H(i,2)-.5)*.9; s.fx.append(((pip['x']+.55+r*math.cos(a),-.2,.72+r*math.sin(a)-.6*d*d),.05+.05*H(i,3),0,1.,12 if i%3 else 6,(*srgb('c9ecff'),c01((7.8-t)*4)),0.))
    if t<8:
        e=eggd(C,crack=crackv(t,(2.0,0),(2.05,.12),(7.25,.12),(7.4,.55),(7.55,.55),(7.7,1.))); w=sm(7.22,7.3,t); e['tilt'][0]+=.26*sps(t,7.22,2.2,1.6)*1.; e['yaw']=2*PI*eo(7.22,8.0,t); rattle(e,t,((2.0,2.25,.05),(7.6,8.,.12))); s.eggs.append(e)
        # the tail peeking out behind the egg
        g=back(2.0,2.3,t,2.6)*(1-sm(7.3,7.45,t))
        if g>.02: sw=math.sin(t*2*PI*1.1); bx=(-.55-.40*sw)*(1-TK)+(-1.55+.42*math.sin(t*2*PI*4.2))*TK; s.extra.append(('cat_tail',T(XE-.30,.16,.74)@Ry(-.55-.35*TK)@np.diag([g*1.05,g*1.05,g*1.15,1.]),(bx,-.35*TK),.85))
    pop(s,t,C,pip); ani=pose(yaw=-.18,cat_tail=[.9*math.sin(t*3.1)+.3,.8])
    if t>=8: born(ani,t); shells(s,C,t); tada(ani,t); m=aniface(ani,'pink',t,'cat',13); w=sm(10.2,10.35,t)*(1-sm(11.0,11.3,t)); ani['head'][1]+=.14*w; ani['head'][2]+=.14*w; ani['aR']=[ani['aR'][0]*(1-w)+.8*w,.25+1.9*w,0]; ani['eyes']*=1. if not 11.35<t<11.75 else 1.; ani['happy']=ani['happy'] or 11.3<t<11.9
    dohop(pip,t,11.36,.3,.25); duet(s,'pink',t,pip,ani,'cat',1,0); pipface(pip,'pink',t,10); s.add('pip',pip)
    if t>=8: s.add('cat',ani)
    c=CUTS(); c[1]=(1.92,1.24,1.30,(.05,0,.90),(.05,0,.88),(0,.03),2.); c[2]=(4.02,1.46,1.62,(.10,0,.82),(.10,0,.84),(0,.03),3.1); c.insert(3,(7.16,1.12,1.14,(.15,0,.95),(.2,0,.95),(0,0),.8)); shots(s,t,c); popfx(s,t,8.,C); shake(s,t,7.22,.012); beatcam(s,t); return s
def elephant_top(p,dx=0.): return p['scale']*1.355
def sc_yellow(t):
    s=Sc(); C='yellow'; pip=pose(); xs=(-4.4,-3.2,-2.0,-.95); ex,ey=.12,-.45; ts=(.25,.65,1.05); x=xs[0]
    for i,a in enumerate(ts): x+=(xs[i+1]-xs[i])*ln(a,a+.34,t); dohop(pip,t,a,.34,.30,ant=.10,sq=.2)
    pip['x']=x; pip['y']=-.2; f=1-sm(1.4,1.6,t); pip['yaw']=1.05*f+.35*(1-f); lk=sm(1.5,1.65,t)*(1-sm(2.85,3.0,t)); pip['head'][0]+=.55*math.sin((t-1.5)*2*PI*.75)*lk; pip['yaw']+=.25*math.sin((t-1.5)*2*PI*.75)*lk; pip['look'][0]+=.9*math.sin((t-1.5)*2*PI*.75)*lk; pip['browup']+=lk; pip['aR']=[pip['aR'][0]+.9*lk,.25+1.5*lk,.6*lk]
    dn=sm(3.15,3.4,t)*(1-sm(9.7,9.85,t)); dohop(pip,t,3.18,.26,.22,ant=.02); pip['x']+=.42*sm(3.55,3.95,t)*(1-sm(9.7,10.3,t)); pip['yaw']+=.45*dn; pip['pitch']-=.30*dn; pip['look'][0]+=.5*dn; pip['look'][1]-=.9*dn; pip['eyescale']+=.12*sm(3.2,3.3,t)*(1-sm(3.9,4.1,t)); wn=sm(4.0,4.2,t)*(1-sm(5.6,5.8,t)); pip['head'][2]+=.24*wn; pip['browup']+=wn; k=peck(t,(6.,6.5,7.),.13,.22); pip['pitch']-=.38*k; pip['x']+=.05*k; pip['eyes']*=1-.75*k
    au=sm(8.15,8.35,t)*(1-sm(9.55,9.65,t)); pip['yaw']+=(-.02-pip['yaw'])*au; pip['pitch']+=.30*au; pip['look']=[pip['look'][0]*(1-au),pip['look'][1]*(1-au)]; sg=bump(8.6,9.4,t); pip['aL']=[pip['aL'][0]+1.0*sg,.25+.5*sg,0]; pip['aR']=[pip['aR'][0]+1.0*sg,.25+.5*sg,0]; pip['browup']+=1.2*sg; pip['sq']*=1+.05*sg
    if 8.35<t<9.5: pip['eyes']=1-.95*(bump(8.75,8.9,t)+bump(9.1,9.25,t))
    fr=sm(9.65,9.8,t)*(1-sm(11.95,12.0,t)); pip['x']-=.95*sm(9.9,11.2,t); pip['x']+=.02*math.sin(t*2*PI*15)*fr; pip['roll']+=.04*math.sin(t*2*PI*13)*fr; pip['eyescale']+=.18*fr; pip['aL']=[pip['aL'][0]+.6*fr,.25+1.2*fr,.6*fr]; pip['aR']=[pip['aR'][0]+.6*fr,.25+1.2*fr,.6*fr]; pip['brow'][0]-=.38*fr; pip['look'][0]+=.7*fr; dohop(pip,t,9.66,.24,.25,ant=.02)
    G=sm(9.6,12.,t)**1.5
    if t<12:
        sc_=.30+.05*sm(9.6,9.8,t); 
        for a,v in((10.1,.20),(10.8,.34),(11.35,.62)): sc_+=v*back(a,a+.22,t,3.2)
        e=eggd(C,x=ex,y=ey,scale=sc_,crack=crackv(t,(11.3,0),(11.45,.5),(11.8,1.)),glow=1.2*sm(11.2,11.9,t)); dohop_e(e,t,3.0,.22,.16); 
        for a in(6.,6.5,7.): e['tilt'][0]+=.16*sps(t,a,4,7)
        e['tilt'][0]+=(.02+.10*G)*math.sin(t*2*PI*10)*sm(9.6,9.8,t); e['sq']*=1+(.02+.09*G)*math.sin(t*2*PI*7)*sm(9.6,9.8,t); e['z']+=.10*G*abs(math.sin(t*2*PI*5)); s.eggs.append(e); burst(s,t,3.0,(ex,ey-.1,.3),8,5,'ffffff',1.1,.6,.09,.8,2)
        for a in(10.1,10.8,11.35): puffs(s,t,a,(ex,ey,0),8,.20,.5,int(a*10))
    # ELEPHANT
    ES=1.95; el=pose(yaw=-.12,x=.35,y=.90); 
    if t>=12:
        u=ln(12,12.9,t); el['scale']=ES*max(.08,back(12.,12.45,t,1.5)*.90+.10*u); z,q=hop(t,12.,.9,.75,ant=.01,sq=.20); el['z']=z; el['sq']*=q; up=max(sm(13.2,13.45,t)*(1-sm(15.25,15.6,t)),sm(22.85,23.0,t)*(1-sm(23.6,23.8,t)),sm(26.85,27.,t)*(1-sm(27.9,28.,t))); m=aniface(el,'yellow',t,'elephant',15); el['trunk']=[.18*math.sin(t*3.0)*(1-up)+.10*math.sin(t*24)*up*m,-1.0+2.75*up+.12*math.sin(t*2.2)*(1-up)]; el['mouth']=max(el['mouth'],.85*up); el['head'][1]+=.16*up; fl=.35*math.sin(t*2*PI*2.6)*up+.10*math.sin(t*2.4); el['ear']=[.18+fl,-.18-fl]; el['aL']=[.35+1.2*bump(12.,13.1,t)+.6*up,.25,0]; el['aR']=[.35+1.2*bump(12.,13.1,t)+.6*up,.25,0]; el['happy']=(15.6<t<16.7) or 18.6<t<19.6
        shake(s,t,12.,.05,3.5); shake(s,t,12.9,.045,4.); puffs(s,t,12.9,(.35,.35,0),18,.50,1.0,7,v=4.2,rise=.10); notes(s,t,13.45,15.2,(.35,-1.0,2.3),5,5.)
        lu=sm(17.0,17.2,t)*(1-sm(18.3,18.5,t)); el['look'][1]+=1.*lu; el['head'][1]+=.06*lu; el['sq']*=1-.10*spr(t,17.76,3.,6); el['eyes']*=1-.95*bump(17.74,17.95,t)
        if t>20:
            b=t*2; sw=math.sin(PI*b); el['roll']+=.075*sw; el['fL'][2]+=.10*max(0,sw); el['fR'][2]+=.10*max(0,-sw); el['sq']*=1-.035*math.cos(2*PI*(b%1)); el['aL']=[1.1+.8*sw,.25,0]; el['aR']=[1.1-.8*sw,.25,0]; el['happy']=el['happy'] or 24.3<t<26.5; el['trunk'][0]+=.45*sw*(1-up); el['head'][2]+=.05*sw
        s.add('elephant',el)
        # Pip: launched, long pause, lands on the head
        if t<12.75: d=t-12.; pip['z']+=10.5*d+.2; pip['roll']+=9*d; pip['x']-=.4*d; pip['aL']=[2.4,.2,0]; pip['aR']=[2.4,.2,0]; pip['eyescale']+=.2; pip['mouth']=.8
        elif t<16.95: pip=None
        else:
            top=el['z']+el['scale']*1.37*el['sq']; pip=pose(yaw=-.05,x=el['x'],y=el['y']-.10,shadow=0.); u=ln(16.95,17.76,t)
            if t<17.76: pip['z']=top+5.2*(1-u*u); pip['roll']=math.sin(t*17)*.25; pip['aL']=[2.2+.4*math.sin(t*40),.2,0]; pip['aR']=[2.2+.4*math.sin(t*43),.2,0]; pip['mouth']=.7; pip['eyescale']=1.2
            else:
                k=1-sm(17.76,17.95,t); pip['aL']=lerp([.35,.25,0],[2.0,.2,0],k); pip['aR']=lerp([.35,.25,0],[2.3,.2,0],k); pip['eyescale']=1+.2*k; pip['z']=top-.05; pip['x']+=-math.sin(-el['roll'])*(top-.7)*1.0*1.; pip['sq']*=1-.34*spr(t,17.76,2.8,5.5); dz=sm(17.8,17.95,t)*(1-sm(18.7,18.9,t)); pip['roll']+=.14*dz*math.sin(t*2*PI*1.4); stars_round(s,t,17.8,18.85,(pip['x'],pip['y'],pip['z']+1.42),.40); pip['eyes']=.05 if t<17.95 else 1.; dohop(pip,t,19.42,.34,.42); 
                if 18.9<t: k=sm(18.9,19.1,t); pip['happy']=t<20; pip['aL']=lerp(pip['aL'],[2.2,.2,0],k); pip['aR']=lerp(pip['aR'],[2.2,.2,0],k)
                if t>19.9: q=pose(); dmix(q,t,[(0,2),(24.,0)],.8); k=sm(19.9,20.15,t); [pip.__setitem__(a,pip[a]+q[a]*k) for a in('z','roll','yaw')]; pip['sq']*=1+(q['sq']-1)*k; pip['aL']=lerp(pip['aL'],q['aL'],k); pip['aR']=lerp(pip['aR'],q['aR'],k); pip['happy']=21<t<23 or 24.5<t<27
                pip['roll']+=el['roll']*.8
    if pip is not None:
        pipface(pip,'yellow',t,12); s.add('pip',pip)
    c=[(0.,1.0,1.05,(-.3,0,1.35),(-.3,0,1.30),(0,0),1.9),(1.95,1.06,2.08,(-.3,0,1.25),(-.28,-.3,.80),(0,0),1.1),(3.9,2.08,2.20,(-.24,-.3,.80),(-.20,-.3,.74),(0,0),4.),(8.1,2.02,2.10,(-.34,-.3,.80),(-.34,-.3,.80),(0,0),1.5),(9.62,1.95,1.02,(-.30,-.3,.80),(-.15,0,1.45),(0,0),1.9),(12.,1.0,1.0,(.0,0,1.62),(.0,0,1.62),(0,0),1.),(13.3,1.06,1.14,(.15,0,1.65),(.2,0,1.7),(0,0),2.),(15.5,1.0,1.03,(.1,0,1.62),(.1,0,1.62),(0,0),2.),(18.25,1.10,1.15,(.30,.6,2.60),(.30,.6,2.60),(0,0),1.7),(19.97,1.0,1.02,(.1,0,1.62),(.1,0,1.62),(0,0),8.)]; shots(s,t,c)
    if t>=15.5:      # after this cut the pair stands a little smaller, so Pip's crest never leaves the frame up on the elephant
        for n,p in s.act:
            for q in('x','y','z','scale'): p[q]*=.93
    s.cam['blur']=c01((s.cam['z']-1.08)/.5)*1.0+c01((s.cam['z']-1.7)/.6)*.6
    if 9.6<t<12: k=.002+.022*G; s.cam['sh']=(k*math.sin(t*2*PI*11),k*math.cos(t*2*PI*9.1))
    if t>=12:
        rays(s,t,12.,14.2,(.35,1.6,1.9),4.6,al=.6); confetti(s,t,12.02,(.35,-.3,1.4),260,10.,77,None,1.05,4.2,.095,spread=1.2); burst(s,t,12.,(.35,-.6,1.6),22,1,'ffe14a',8.,1.,.28); s.k['flash']=(1,1,1,max(0.,1-(t-12.)/.28)*.95)
        if 0<=t-12.<1.5: d=t-12.; [s.eggs.append(eggd(C,x=.12,y=-.45,half=h,scale=1.45,off=(sx*3.4*d,-.4*d,(5.5 if h==1 else 3.2)*d-4.9*d*d),spin=(sx*6*d,2*d),shadow=0.)) for h,sx in((1,1),(2,-1))]
        if t>20:
            for b in range(20,28): shake(s,t,float(b),.0065,9.)
        confetti(s,t,20.,(-2.6,.3,.2),70,8.5,5,None,1.2,3.6,.08); confetti(s,t,24.,(3.0,.3,.2),70,8.5,6,None,1.2,3.6,.08); hearts(s,t,18.7,(.2,-.6,3.6),5,9)
    return s
ROW=[('pig',-3.62,-.45,1.),('cow',-2.42,-.25,1.),('frog',-1.36,-.62,.95),('lion',1.36,-.62,.86),('sheep',2.42,-.25,1.),('cat',3.62,-.45,1.)]
EPOS=(0.,1.15,1.78)
def cast(s,sc,t,fn,seed=0):
    el=pose(x=EPOS[0],y=EPOS[1],scale=EPOS[2]); el['ear']=[.18+.10*math.sin(t*2.4),-.18-.10*math.sin(t*2.4)]; el['trunk']=[.20*math.sin(t*2.),-1.0+.1*math.sin(t*2.6)]; fn(6,'elephant',el); aniface(el,sc,t,'elephant',31); s.add('elephant',el)
    for i,(n,x,y,k) in enumerate(ROW):
        p=pose(x=x,y=y,scale=k,yaw=-.07*x,cat_tail=[.6*math.sin(t*3)+.3,.7]); p['tail']=.4*math.sin(t*6+i); fn(i,n,p); aniface(p,sc,t,n,40+i); s.add(n,p)
    pip=pose(x=EPOS[0],y=EPOS[1]-.10,shadow=0.); fn(7,'pip',pip); top=el['z']+el['scale']*1.37*el['sq']; pip['z']+=top-.05; pip['roll']+=el['roll']*.8; pip['x']+=math.sin(el['roll'])*(top-.7); pipface(pip,sc,t,20); s.add('pip',pip); return el,pip
XC=[q[1] for q in ROW]+[0.]
def ctarget(t):
    x=XC[0]
    for j in range(1,7): x+=(XC[j]-XC[j-1])*sm(1.86+j,2.10+j,t)
    return x
def sc_count(t):
    s=Sc(); tx=ctarget(t); rin=sm(1.6,1.95,t)
    def fn(i,n,p):
        if i<7:
            t0=2.+i; u=t-t0; p['look']=[0,0]; dohop(p,t,t0,.42,.55 if n!='elephant' else .28,ant=.12); k=sm(t0-.02,t0+.1,t)*(1-sm(t0+.75,t0+1.,t)); p['aL']=[.35+2.0*k,.2,0]; p['aR']=[.35+2.0*k,.2,0]; p['mouth']=max(p['mouth'],.6*k); p['happy']=p['happy'] or (t0+.25<t<t0+.85)
            g=rin*(1-sm(t0-.16,t0+.02,t)); p['look'][0]=max(-1.,min(1.,(tx-p['x'])/1.6))*.9*g; p['head'][0]+=.3*p['look'][0]
            if n=='elephant': up=sm(8.05,8.2,t)*(1-sm(8.95,9.15,t)); p['trunk']=[0,-1.0+2.6*up]
        else:
            j=min(6,max(0,int(t-2+1e-6))); xj=XC[j]; g=rin*(1-sm(8.9,9.2,t)); p['head'][0]+=.16*tx*g; p['look'][0]=max(-1.,min(1.,.27*tx))*g
            if 2<=t<9: arm='aR' if xj>0 else 'aL'; k=bump(2.+j,2.+j+.9,t)**.6 if 2+j<t<2+j+.9 else 0.; p[arm]=[.35+1.1*k,.25,0]; p['sq']*=1-.08*spr(t,2.+j,3,7)*sm(2.+j,2.05+j,t); p['pitch']-=.10*k
        if t>9.2:
            q=pose(); dance(q,t,4 if i%2 else 2,1. if n!='elephant' else .45,i); k=sm(9.2,9.45,t); [p.__setitem__(a,p[a]+q[a]*k) for a in('z','roll')]; p['sq']*=1+(q['sq']-1)*k; p['aL']=lerp(p['aL'],q['aL'],k); p['aR']=lerp(p['aR'],q['aR'],k); p['happy']=9.5<t<11.6; p['mouth']=max(p['mouth'],.5*(9.5<t<11.6))
            if n=='elephant': p['trunk']=lerp(p['trunk'],[.4*math.sin(t*PI*2),1.2],k)
        elif t<1.9: p['sq']*=1-.05*math.cos(2*PI*((t*2)%1)); p['roll']+=.05*math.sin(PI*(t*2+i))
    cast(s,'count',t,fn); 
    for i in range(7):
        x,y=(ROW[i][1],ROW[i][2]) if i<6 else (0.,EPOS[1]); burst(s,t,2.+i,(x,y-.3,1.1 if i<6 else 2.3),12,1,'ffe14a',2.6 if i<6 else 4.4,.65,.13,0.,i)
    for i in range(4): confetti(s,t,9.45+i*.5,((-3.6,3.6,-1.8,1.8)[i],.8,.4),60,9.,20+i,None,1.2,3.6,.10)
    shots(s,t,[(0.,1.0,1.06,(0,0,1.62),(0,0,1.58),(0,0),2.),(2.,1.06,1.06,(-.25,0,1.58),(.25,0,1.58),(0,0),6.),(7.95,1.03,1.07,(0,0,1.70),(0,0,1.76),(0,0),1.3),(9.35,1.0,1.03,(0,0,1.66),(0,0,1.66),(0,0),3.)]); shake(s,t,8.42,.008); beatcam(s,t,9.4,11.8); return s
def sc_dance(t):
    s=Sc(); bar=int(t//2); seq=[0,2,1,4,0,1,2,4]
    def fn(i,n,p):
        q=pose(); dmix(q,t,[(2.*b,seq[(b+(i%2 if b in(2,5) else 0))%8]) for b in range(8)],(1. if n!='elephant' else .5)*(1 if n!='pip' else .8),i%2)
        for a in('z','roll','yaw'): p[a]+=q[a]*(1 if n!='elephant' or a!='yaw' else .4)
        p['sq']*=q['sq']; p['aL']=q['aL']; p['aR']=q['aR']; p['head']=[u+v for u,v in zip(p['head'],q['head'])]; p['fL']=q['fL']; p['fR']=q['fR']
        for b in(7,15):   # a jump and spin that closes each half
            if n!='pip' and n!='elephant' and not (n=='cow' and b==7): spin(p,t,b+.02+.06*(i%3),.5,.55)   # the cow is mooing on 7: it faces the camera while the others spin
        p['happy']=(t%4)>1.6 and (t%4)<3.2; who={'pig':(3.,3.45),'cat':(5.,),'cow':(7.,),'lion':(9.,),'frog':(11.,11.45),'sheep':(13.,),'elephant':(15.,)}.get(n,())
        for h in who: 
            k=sm(h-.14,h+.02,t)*(1-sm(h+.6,h+.75,t)); p['aL']=lerp(p['aL'],[2.3,.2,0],k); p['aR']=lerp(p['aR'],[2.3,.2,0],k); p['happy']=p['happy'] and k<.5
            if n not in('elephant',): dohop(p,t,h,.36,.42,ant=.09)
        if n=='elephant': up=sm(14.75,14.95,t); sw=math.sin(PI*t*2); p['trunk']=[.6*sw*(1-up),-1.0+2.75*up+.5*bump(0,14.7,t)*max(0,sw)*0]; p['ear']=[.18+.3*sw,-.18+.3*sw]; p['fL'][2]*=1.6; p['fR'][2]*=1.6
    cast(s,'dance',t,fn); L_,M_,R_=(-2.45,-.4,.85),(0,.6,1.75),(2.45,-.4,.85)
    shots(s,t,[(0.,1.0,1.05,(0,0,1.62),(0,0,1.60),(0,0),4.),(3.97,1.74,1.80,R_,(2.35,-.4,.85),(0,.04),2.),(5.97,1.74,1.80,L_,(-2.35,-.4,.85),(0,.04),2.),(7.97,1.28,1.36,(0,.6,2.0),(0,.6,2.05),(0,.02),2.),(9.97,1.0,1.05,(-.2,0,1.62),(.2,0,1.62),(0,0),2.),(11.97,1.74,1.80,(2.35,-.4,.85),R_,(0,.04),2.),(13.97,1.0,1.08,(0,0,1.62),(0,0,1.70),(0,0),2.)]); s.cam['blur']=c01((s.cam['z']-1.1)/.5)*1.0
    beatcam(s,t,0,15.9,.016); [notes(s,t,.1+.15*i,15.6,(x,-.6,1.6),i,1.1) for i,x in enumerate((-3.2,-1.6,1.6,3.2))]
    for k,(a,x) in enumerate(((0.,-4.2),(0.,4.2),(4.,-3.6),(6.,3.6),(8.,-3.2),(8.,3.2),(10.,-4.),(12.,3.8),(14.,-3.6),(14.,3.6),(14.,0.))): confetti(s,t,a,(x,.9,.2),70,9.5,30+k,None,1.25,3.8,.10)
    return s
def sc_outro(t):
    s=Sc()
    if t<5.0:
        def fn(i,n,p):
            q=pose(); dance(q,t,3,1. if n!='elephant' else .5,i); p['roll']+=q['roll']; p['sq']*=q['sq']; w=sm(.3,.6,t); p['aL']=[.6,.3,0]; p['aR']=[.35+(2.05+.38*math.sin(t*2*PI*2.1+i))*w,.25,0]; p['happy']=(1.+.15*i<t<2.4+.15*i); p['mouth']=max(p['mouth'],.45*sm(.4,.6,t)*(1-sm(2.2,2.5,t)))
            if n=='elephant': p['trunk']=[.5*math.sin(t*2*PI*1.1),-1.0+2.1*w]
        cast(s,'outro',t,fn); shots(s,t,[(0.,1.03,1.0,(0,0,1.62),(0,0,1.62),(0,0),4.6)]); hearts(s,t,1.,(-2.4,-.8,1.7),5,1); hearts(s,t,1.6,(2.4,-.8,1.7),5,2); s.k['set']='party'; return s
    s.k['set']='purple'; pip=pose(x=-.75,yaw=.1); C='rainbow'; EX=.70
    # calm: Pip hums, stretches; an egg drops in
    q=1-sm(5.5,5.7,t); pip['roll']+=.10*math.sin((t-5)*2*PI*.9)*q; pip['happy']=t<5.55; u=sm(5.55,5.7,t)*(1-sm(6.4,6.5,t)); pip['look'][1]+=.9*u; pip['look'][0]+=.6*u; pip['head'][1]+=.30*u; dohop(pip,t,6.36,.34,.42,ant=.01); k=sm(6.36,6.45,t)*(1-sm(7.0,7.2,t)); pip['aL']=[.35+1.7*k,.25,0]; pip['aR']=[.35+1.7*k,.25,0]; pip['eyescale']+=.16*sm(6.36,6.45,t)*(1-sm(8.2,8.4,t)); pip['look'][0]+=.9*sm(6.4,6.5,t)*(1-sm(8.5,8.6,t)); pip['yaw']+=.45*sm(6.5,6.7,t)*(1-sm(8.5,8.7,t)); pip['browup']+=k; g=sm(7.3,7.8,t)*(1-sm(8.4,8.6,t)); pip['x']+=.25*g; pip['pitch']-=.18*g
    a=sm(8.55,8.75,t)*(1-sm(9.3,9.4,t)); pip['yaw']+=(-.05-pip['yaw'])*a; pip['browup']+=1.2*a; pip['aL']=[pip['aL'][0]+.9*a,.7*a+.25,0]; pip['aR']=[pip['aR'][0]+.9*a,.7*a+.25,0]; pip['head'][2]+=.18*a
    fr=sm(9.4,9.5,t); pip['look'][0]+=.9*fr; pip['yaw']+=.35*fr; dohop(pip,t,9.42,.26,.28,ant=.02); pip['eyescale']+=.16*fr; dohop(pip,t,11.2,.36,.42,ant=.02); w=sm(11.2,11.3,t); pip['aL']=[pip['aL'][0]+1.9*w,.2,0]; pip['aR']=[pip['aR'][0]+1.9*w,.2,0]; pip['mouth']=max(pip['mouth'],.8*w)
    z=0 if t>=6.36 else 6.5*(1-ln(5.72,6.36,t)**2)
    if t>5.72:
        e=eggd(C,x=EX,z=z,crack=crackv(t,(9.35,0),(9.55,.4),(10.05,.4),(10.3,1.)),glow=1.3*sm(9.4,10.6,t),scale=1.35); e['sq']*=1-.30*spr(t,6.36,3.,6); dohop_e(e,t,6.5,.26,.22); rattle(e,t,((8.0,8.4,.05),(9.35,9.8,.09),(10.05,12.6,.11))); s.eggs.append(e); puffs(s,t,6.36,(EX,0,0),10,.28,.7,4,'cfd0ff')
        gl=sm(9.4,10.6,t)
        if gl>0:
            for j in range(3): s.fx.append(((EX,.5,.82),2.0+.5*j,t*(.4,-.3,.2)[j],1.,14,(*CL[int(t*3+j*2)%7]*.8+.1,.42*gl),.85))
            s.fx.append(((EX,.5,.82),1.9,0,1.,0,(*srgb('fff2b0'),.75*gl),.9)); [burst(s,t,b,(EX,-.2,.85),12,5,'ffffff',2.6,.9,.18,.8,int(b*7)) for b in(9.6,10.1,10.6,11.1)]
    bang(s,t,11.2,(pip['x'],-.3,1.95),1.3,'ffe14a',.28); pipface(pip,'outro',t,22); s.add('pip',pip); shots(s,t,[(5.,1.10,1.30,(-.05,0,.98),(-.02,0,.90),(0,.04),3.),(8.5,1.30,1.38,(-.05,0,.88),(-.05,0,.88),(0,.03),2.)]); shake(s,t,6.36,.014); return s
def sc_intro(t):
    s=Sc(); XS=dict(red=-3.62,blue=-2.42,green=-1.24,orange=1.24,purple=2.42,pink=3.62); pip=pose(y=-.35); order=list(EGGT)
    for i,(c,tl0) in enumerate(EGGT.items()):
        tiny=c=='yellow'; x,y=(.62,-1.35) if tiny else (XS[c],.05*(i%2)); fall=.46 if not tiny else .80
        if t<tl0-fall: continue
        u=ln(tl0-fall,tl0,t); e=eggd(c,x=x,y=y,scale=.30 if tiny else 1.25); e['z']=(0. if t>=tl0 else (6.6 if not tiny else 4.6)*(1-u*u)); e['sq']*=1.10 if t<tl0 else 1-.28*spr(t,tl0,3.2,6); h=.30 if not tiny else .22; z1,q1=hop(t,tl0+.07,.26,h,ant=.02,sq=.14); e['z']+=z1; e['sq']*=q1; e['tilt'][0]+=.12*sps(t,tl0,2.4,3.4)*(1 if i%2 else -1)
        if not tiny: puffs(s,t,tl0,(x,y,0),8,.22,.55,i)
        else: burst(s,t,tl0,(x,y-.1,.25),8,5,'ffffff',1.2,.6,.10,.8,1)
        w0=6.62+.12*i; e['tilt'][0]+=.13*sps(t,w0,3.4,2.6); e['z']+=.14*bump(w0,w0+.3,t)
        if 8<=t<13.5: b=(t*2+.0)%1; e['z']+=.15*math.sin(PI*b); e['sq']*=1-.09*math.cos(2*PI*b); e['tilt'][0]+=.10*math.sin(PI*(t*2+i))
        s.eggs.append(e)
        if not tiny and t<4.2: k=sm(tl0-.42,tl0-.25,t)*(1-sm(tl0+.02,tl0+.12,t)); pip['look'][1]+=.9*k; pip['look'][0]+=.25*x*k; pip['head'][1]+=.22*k; pip['head'][0]+=.13*x*k
        if not tiny: j=sm(tl0,tl0+.08,t)*(1-sm(tl0+.34,tl0+.46,t)); pip['yaw']+=.18*x*j; pip['look'][0]+=.3*x*j; dohop(pip,t,tl0+.02,.24,.14+.02*i,ant=.01,sq=.12); pip['aL']=[pip['aL'][0]+.7*bump(tl0,tl0+.34,t),.25,0]; pip['aR']=[pip['aR'][0]+.7*bump(tl0,tl0+.34,t),.25,0]
    k=sm(3.3,3.5,t)*(1-sm(3.95,4.0,t)); pip['look'][1]+=.9*k; pip['head'][1]+=.28*k; pip['look'][0]+=.3*k; d=sm(4.02,4.12,t)*(1-sm(4.75,4.95,t)); pip['look'][1]-=1.*d; pip['look'][0]+=.6*d; pip['head'][1]-=.22*d; pip['yaw']+=.35*d; pip['eyes']*=1-.9*bump(4.3,4.45,t)-0.; pip['browup']+=d
    for a in(5.0,5.45,5.95): dohop(pip,t,a,.32,.30)
    q=sm(4.95,5.1,t)*(1-sm(6.3,6.5,t)); pip['aL']=[pip['aL'][0]+1.8*q,.2,0]; pip['aR']=[pip['aR'][0]+1.8*q,.2,0]; pip['happy']=5.1<t<6.3; dohop(pip,t,7.22,.36,.50,ant=.02); f=sm(7.2,7.28,t)*(1-sm(7.75,7.9,t)); pip['eyescale']+=.2*f; pip['aL']=[pip['aL'][0]+1.6*f,.2,0]; pip['aR']=[pip['aR'][0]+1.6*f,.2,0]; pip['browup']+=f
    if 7.9<=t<12.7:
        q=pose(); dmix(q,t,[(0,0),(10.,2)],1.); k=sm(7.92,8.1,t)*(1-sm(12.35,12.65,t)); [pip.__setitem__(a,pip[a]+q[a]*k) for a in('z','roll','yaw')]; pip['sq']*=1+(q['sq']-1)*k; pip['aL']=lerp(pip['aL'],q['aL'],k); pip['aR']=lerp(pip['aR'],q['aR'],k); pip['head']=[u+v*k for u,v in zip(pip['head'],q['head'])]; pip['happy']=9<t<11.5
    g=sm(12.5,12.8,t); pip['yaw']-=.75*g; pip['look'][0]-=.8*g; pip['aL']=[pip['aL'][0]*(1-g)+1.45*g,.25,0]; pipface(pip,'intro',t,30); s.add('pip',pip)
    shots(s,t,[(0.,1.0,1.03,(0,0,1.62),(0,0,1.60),(0,0),3.2),(3.62,1.95,2.02,(.22,-.6,.72),(.22,-.6,.72),(0,.03),1.),(4.62,1.12,1.06,(0,0,1.40),(0,0,1.45),(0,0),3.),(7.97,1.0,1.03,(0,0,1.78),(0,0,1.78),(0,0),4.),(11.97,1.03,2.1,(0,0,1.72),(-3.0,0,.95),(0,0),1.9)]); s.cam['blur']=c01((s.cam['z']-1.1)/.6)
    burst(s,t,8.,(0,-.6,1.6),20,1,'ffe14a',7.,.9,.22); confetti(s,t,8.,(-3.2,.8,.3),80,9.,1,None,1.25,3.8,.10); confetti(s,t,8.,(3.2,.8,.3),80,9.,2,None,1.25,3.8,.10); beatcam(s,t,8,12.); bang(s,t,7.22,(pip['x'],-.6,1.95),.55); return s
SCN=dict(intro=sc_intro,red=sc_red,blue=sc_blue,green=sc_green,orange=sc_orange,purple=sc_purple,pink=sc_pink,yellow=sc_yellow,count=sc_count,dance=sc_dance,outro=sc_outro); SETOF=dict(intro='meadow',count='party',dance='party',outro='party')
# ------------------------------------------------ secondary motion + drawing
def follow(name,p,q,dt):
    """loose parts drag behind: q is the same actor dt earlier"""
    vx,vy,vz=(p['x']-q['x'])/dt,(p['y']-q['y'])/dt,(p['z']-q['z'])/dt
    if abs(vx)+abs(vz)>14: vx=vz=0.
    c,s=math.cos(p['yaw']),math.sin(p['yaw']); lx=vx*c+vy*s; ly=-vx*s+vy*c; dr=max(-6,min(6,(p['roll']-q['roll'])/dt)); cl=lambda v,m:max(-m,min(m,v)); f=1/max(.6,p['scale'])
    p['tuft'][0]+=cl(-.22*lx*f-.16*dr,1.1); p['tuft'][1]+=cl(-.22*ly*f,1.1); fl=cl(-vz*.17*f,.95); 
    for a in('aL','aR'): p[a]=[p[a][0]+(fl if fl>0 else fl*.35),*p[a][1:]]
    if name!='elephant': p['ear'][0]+=cl(-vz*.07*f,.45); p['ear'][1]+=cl(-vz*.07*f,.45); p['earb'][0]+=cl(-.12*lx*f-.10*dr,.6)
    else: p['ear'][0]+=cl(vz*.05-.05*dr,.4); p['ear'][1]+=cl(-vz*.05-.05*dr,.4); p['trunk'][0]+=cl(-.16*lx-.22*dr,.9)
    if name=='cat': p['cat_tail'][0]+=cl(-.2*lx-.2*dr,.8)
    if p['z']>.03: d=cl(p['z']*1.2,.35); p['fL'][3]-=d; p['fR'][3]-=d
def draw(e,s,s1,dt):
    prev={n:p for n,p in s1.act}
    for n,p in s.act:
        if n in prev: follow(n,p,prev[n],dt)
        k={a:p[a] for a in('x','y','z','yaw','pitch','roll','scale','sq','lean','tw','head','eyes','happy','look','mouth','brow','browup','ear','earb','tuft','tail','trunk','shadow','cat_tail','eyescale','hat')}; lk=k['look']; k['look']=(max(-1,min(1,lk[0])),max(-1,min(1,lk[1]))); k['eyes']=min(1.,max(0.,k['eyes'])); draw_char(e,n,arms=(p['aL'],p['aR']),feet=(p['fL'],p['fR']),smile=(n!='elephant' or p['trunk'][1]>.4),**k)
    for g in s.eggs: draw_egg(e,**g)
    for m,M,pb,L in s.extra: e.part(m,'fur',M,None,pb,L,0.,np.eye(4),False,fs=1.)
    s.fx.sort(key=lambda f:-f[0][1])
    for f in s.fx[:3900]: e.particle(*f)
def render_at(e,t,vert=False,only=None,pre=False):
    sc,lt=scene(t) if only is None else only; s=SCN[sc](lt); s1=SCN[sc](max(0.,lt-.05)); st=s.k.get('set',SETOF.get(sc,sc)); e.load_set(st,vert,pre); e.begin(); ambient(s,st,lt,tl.T[sc]); draw(e,s,s1,.05)
    c=s.cam; z=max(1.,c['z']); 
    if vert: z,c0=vcam(e,sc,lt,s)
    else: q=e.ndc(c['at']) if c['at'] is not None else (0,0); c0=(q[0]+c['off'][0]/z,q[1]+c['off'][1]/z)
    sh=c.get('sh',(0,0)); hv=math.sin(t*.9)*.0025
    return e.render(dict(z=z*1.012,c=(c0[0]+sh[0]/z+hv,c0[1]+sh[1]/z+hv*.6),blur=c['blur']),wind=(.18*math.sin(t*1.7),0,0),t=t,flash=s.k.get('flash',(0,0,0,0)),fgk=1-sm(1.16,1.46,z),extent=4.6 if st not in('meadow','party') else 5.6)
def vcam(e,sc,t,s): return 1.,(0,0)
