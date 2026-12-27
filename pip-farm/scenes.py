"""The director: every shot of the film. All times are beats (half a second each)."""
from stage import *; from story import V,F,O,KN,HIT
AN=[a for a,_ in song.ANIMALS]; SND={k:v.upper() for k,v in song.ANIMALS}; SHOTS=[]
def shot(a,b,fn,*q): SHOTS.append((a,b,fn,q))
def kf(t,*K):
    "keyframes with soft starts and stops"
    if t<=K[0][0]: return K[0][1]
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<=b: return lerp(u,v,sm(a,b,t))
    return K[-1][1]
def ln(t,a,b,u,v): k=cl((t-a)/(b-a)); k=k+.10*sin(tau*k)/tau*-1; return lerp(u,v,k)       # an even move
JOY=dict(smile=1.12,browh=.75); SMI=dict(smile=1.05,browh=.5)
def mv(n,v,arms=True):
    "march with steps as long as the way the actor really covers in a beat"
    sc=dict(pip=.9,cow=1.06,pig=.94,sheep=.95,frog=.84,cat=.92,lion=1.1,elephant=1.42)[n]; return lambda t: march(t,min(v/(1.1*sc),.42),arms)
PADM=T((0,.02,1.33))@M3(rx(.05))@M3(np.diag([1.12,1.12,1.1]))
def ani(S,n,fn,**k):
    "an actor with the things that belong to it"
    pad=k.pop('pad',True); a,p=S.perf(n,fn,**k)
    if n=='frog' and pad: S.prop('pad',a.BW[a.ix['head']]@PADM,col={1:srgb('2f8d3c')})
    return a,p
def uker(S,fn,**k): a,p=S.perf('pip',lambda t: S.hold_uke(ev(fn,t),S.actor('pip'),t),hat=k.pop('hat',(0,0,0)),**k); S.ukulele(a); return a,p
def pip(S,fn,**k): return S.perf('pip',fn,hat=k.pop('hat',(0,0,0)),**k)
def tocam(t,b,y): return y*(1-.80*sm(b+18.35,b+18.95,t))      # after the knocks: turn to the viewers
def grip(a,side): B=a.B[a.ix['hand'+side]]; return (a.BW[a.ix['hand'+side]]@np.array([*(np.array(B['j'])*.35+np.array(B['e'])*.65),1.]))[:3]
def knockw(S,b,p,h=.20,txt='KNOCK!',dx=.50,dz=.42,sgn=1):
    if S.vert: p=(S.tx,p[1],1.66); dx=.10*sgn                     # above the head in the narrow picture
    for i,k in enumerate(KN): S.word(txt,(p[0]+sgn*(i-1)*dx,p[1],p[2]+i*dz),h,b+k,b+k+1.9 if not S.vert else b+18.42,stag=.015,k0=i*2,cols=[COL[(i*2)%6]],bob=.4)
def swing(S,t,ps,rest=(82,30,.62),hit=(96,14,1.05)): return lerp(rest,hit,pulse(t,ps,.20,.34))
# ================================================================ opening
def in_a(S,t):
    S.begin('farm',t); kw=S.cam((0,.6,kf(t,(-.5,2.55),(2.0,1.62),(5,1.50))),kf(t,(0,4.7),(2.4,4.0),(5,3.7)),fwd=kf(t,(0,0.),(5,1.)),foc=(0,0,1)); S.rotor(); S.butterflies(3,1)
    S.word('OLD MACDONALD',(0,3.0,2.62),.80,.25,maxw=7.3,stag=.08,arc=.35); S.word('HAD A FARM',(0,2.8,1.78),.76,1.35,maxw=5.6,stag=.07,k0=3)
    u=back((t-1.)/.7,2.); pip(S,seq((0,shock()),(1.45,lambda t: wave(t,'R')),xf=.4),x=0,y=-.6,z=-1.5*(1-u)+.25*hop((t-1.1)/.7),hat=None,face=JOY,scale=1.) if t>1 else None; S.burst(1.02,(0,-.7,.2),22,'leaf',3,.9,1.5,['8fd04a','5fb040','ffffff','ffd23c'],.09); return kw
def in_b(S,t):
    S.begin('farm',t); hz=max(0.,2.6*(1-((t-7.0)/1.6)**2)) if t<8.6 else .05*max(0,wob(t-8.6,1.2,3)); H=kf(t,(5,2.35),(7.2,1.95),(10,1.85)); kw=S.cam((0,0,kf(t,(5,.86),(7.3,.98),(8.8,.86))),H,fwd=2.6,side=ln(t,5,10,-.25,.25)); S.rotor(); S.butterflies(3,1)
    pres=lambda t: dict(armL=(98+8*sin(pi*t),10,1.12),armR=(98-8*sin(pi*t),10,1.12),hiprot=(0,.05*sin(pi*t),0),head=(.10*sin(pi*t),-.05,.10*sin(pi*t)),hip=(0,0,-.02*down(t)))
    up=lambda t: dict(armL=(60,30,.7),armR=(60,30,.7),head=(0,-.34,.05),spine=(-.05,0,0),face=dict(round=.6,open=.22,browh=1.4,lidu=1.15)); bo=lambda t: dict(armL=(75,20,.9),armR=(75,20,.9),head=(0,.10,.0),sq=1-.24*max(0,wob(t-8.6+.02,1.1,2.6)+.6*math.exp(-6*(t-8.6))),face=dict(open=.5,smile=1.1,browh=1.1)); gi=lambda t: dict(laugh(t),armR=(150,30,.80),armL=(60,16,.8))
    L=(0,-1.0,2.7) if 7.1<t<8.6 else 'cam'; pip(S,seq((4,pres),(7.0,up),(8.55,bo,.06),(9.15,gi)),x=0,y=0,hat=(.05*wob(t-8.6,1.1,2.),.10*wob(t-8.6,1.4,2.),hz) if t>7. else None,look=L,face=dict(smile=1.1)); S.burst(8.6,(0,-.2,1.35),12,'spark',5,.8,1.2); return kw
def in_c(S,t):
    S.begin('farm',t); kw=S.cam((0,0,ln(t,10,16,.92,.86)),ln(t,10,16,2.7,2.05),fwd=ln(t,10,16,1.6,2.8),side=.0); S.rotor(); S.butterflies(3,1)
    j=lambda t: jump(t,.22); sp=lambda t: {**spin(t,11.,2.2,2),'armL':(120,10,1.),'armR':(120,10,1.),'hip':(0,0,-.02)}; f=seq((9,j),(10.9,sp,.35),(13.2,lambda t: step(t,.4)))
    if t<13.2: pip(S,f,face=JOY)
    else: uker(S,f,face=dict(JOY,open=.45 if t<14 else 0.))
    S.burst(13.2,(0,-.3,.6),26,'spark',8,1.,1.6,size=.13); S.notes((.45,-.2,1.1),13.6,5,2); return kw
shot(0,5,in_a); shot(5,10,in_b); shot(10,16,in_c)
# ================================================================ line one: the parades and E I E I O
def eio(S,b,p,h=.60,t1=15.2,**k): S.word('EIEIO',p,h,0,b+t1,beats=[b+8+i for i in range(5)],gap=.10,**k); [S.burst(b+8+i,(p[0]+(i-2)*h*1.45,p[1]-.2,p[2]+h*.5),7,'spark',i,.6,1.1) for i in range(5)]
def p_cow1(S,t,b):
    S.begin('farm',t); x=ln(t,b,b+8,-2.7,.5); kw=S.cam((x*.72+.25,.35,1.02),2.75,fwd=2.2,side=x*.12); S.rotor(); S.butterflies(4,2); uker(S,plus(mv('pip',.40,False),head=(-.62,-.04,0)),x=x,y=.30,yaw=1.05,face=SMI); S.notes((x+.5,.0,1.2),b,8,1,1.); return kw
def p_cow2(S,t,b):
    S.begin('farm',t); kw=S.cam((0,.6,1.30),ln(t,b+8,b+16,3.25,2.95),fwd=2.0,side=ln(t,b+8,b+16,-.3,.3)); S.rotor(); eio(S,b,(0,2.3,1.62),.66,arc=.45); f=seq((b,lambda t: step(t,.8)),(b+12,lambda t: jump(t,.16)),(b+14,lambda t: step(t,.8))); uker(S,f,x=0,y=-.1,face=JOY); return kw
def p_pig1(S,t,b):
    S.begin('farm',t); x=ln(t,b,b+8,-1.9,1.3); kw=S.cam((x*.72-.2,.35,1.12),3.05,fwd=2.0,side=x*.12); S.rotor(); S.butterflies(4,3); pip(S,plus(mv('pip',.40),head=(-.50,-.04,0)),x=x,y=.15,yaw=1.05,face=SMI); ani(S,'cow',plus(mv('cow',.40),head=(-.55,-.04,0)),x=x-1.35,y=.55,yaw=1.05,face=JOY); return kw
def p_pig2(S,t,b):
    S.begin('farm',t); kw=S.cam((0,.7,1.42),ln(t,b+8,b+16,3.5,3.15),fwd=1.8,side=ln(t,b+8,b+16,.3,-.3)); S.rotor(); eio(S,b,(0,2.4,2.02),.58,drop=2.6); f=seq((b,lambda t: clap(t)),(b+12,disco)); pip(S,f,x=-.72,y=-.05,yaw=.08,face=JOY); ani(S,'cow',mir(f),x=.74,y=.25,yaw=-.08,face=JOY); return kw
def p_sheep1(S,t,b):
    S.begin('farm',t); y=ln(t,b,b+8,2.9,.3); fw=ln(t,b,b+8,3.,.5); kw=S.cam((.55,y,1.05),2.75,fwd=fw); S.rotor(); S.butterflies(4,4,dy=2.2)
    for n,dx,dy,d in(('cow',-1.05,.75,.0),('pig',1.05,.70,.0),('pip',0,0,0.)): (pip if n=='pip' else lambda S,f,**k: ani(S,n,f,**k))(S,dl(mv(n,.33),d),x=.55+dx,y=y+dy,face=JOY if n!='pip' else SMI)
    return kw
def p_sheep2(S,t,b):
    S.begin('farm',t); kw=S.cam((0,.7,1.40),ln(t,b+8,b+16,3.7,3.35),fwd=1.8,side=ln(t,b+8,b+16,-.3,.3)); S.rotor(); eio(S,b,(0,2.3,2.22),.60,arc=-.35)
    f=lambda t: jump(t,.26) if t<b+13 else clap(t)
    for n,x,d in(('cow',-1.25,.0),('pip',0,.0),('pig',1.25,.0)): (pip(S,f,x=x,y=.45,face=JOY) if n=='pip' else ani(S,n,f,x=x,y=.6,yaw=-.1*np.sign(x),face=JOY))
    return kw
def row(S,L,f,y=0.,dly=0.,face=JOY,yaw=.07):
    "a row of dancers: (name, x, y, mirrored?)"
    for i,q in enumerate(L):
        n,x=q[:2]; yy=q[2] if len(q)>2 else 0.; g=f[i] if isinstance(f,(list,tuple)) else f; g=dl(g,dly*i) if dly else g; g=mir(g) if len(q)>3 and q[3] else g; (pip(S,g,x=x,y=y+yy,yaw=-yaw*x,face=face) if n=='pip' else ani(S,n,g,x=x,y=y+yy,yaw=-yaw*x,face=face))
def p_frog1(S,t,b):
    S.begin('yard',t); S.doors(0,0); S.rotor(); kw=S.cam((0,1.,1.18),ln(t,b,b+8,3.6,3.2),fwd=ln(t,b,b+8,1.2,2.2),side=ln(t,b,b+8,.3,-.2)); row(S,(('cow',-1.95,.3),('pip',-.62,0),('pig',.68,0),('sheep',1.98,.3)),seq((b,lambda t: step(t,1.2)),(b+4,clap)),y=.8); return kw
def p_frog2(S,t,b):
    S.begin('yard',t); S.doors(0,0); S.rotor(); kw=S.cam((0,1.2,1.45),ln(t,b+8,b+16,3.9,3.5),fwd=1.6,side=ln(t,b+8,b+16,-.3,.3)); eio(S,b,(0,4.6,2.45),.74,arc=.3); row(S,(('cow',-1.85,.3),('pip',-.60,0),('pig',.66,0),('sheep',1.88,.3,1)),seq((b,twist),(b+12,lambda t: upsway(t))),y=.8); return kw
def maracas(S,a,t):
    for sd,k in(('L',0),('R',1)): p=grip(a,sd); S.prop('maraca',T(p)@M3(ry(.35*(1 if k else -1)+.35*sin(tau*2*t+k*pi))@rx(.35))@M3(np.eye(3)*1.7))
def shake_(t): s=sin(tau*2*t); d=down(t); x=snap(cos(pi*t)); return dict(hip=(.04*x,0,-.03*d),hiprot=(0,.06*x,.06*x),head=(0,-.03,.10*x),armL=(66+16*s,48,.72),armR=(66-16*s,48,.72),footL=(0,0,.05*max(0,sin(pi*t))),footR=(0,0,.05*max(0,-sin(pi*t))),sq=1-.03*d)
def drumming(t):
    l=abs(cos(pi*t))**.7; r=abs(sin(pi*t))**.7; d=down(t); return dict(hip=(0,0,-.03*d),spine=(.08,.03*(l-r),0),head=(0,.04*d,.08*sin(pi*t)),armL=(26+50*(1-l),56,.80),armR=(26+50*(1-r),56,.80),wristL=(0,0),wristR=(0,0),sq=1-.02*d)
def drumset(S,a,x,y,s=2.2): S.prop('drum',T((x,y-.62,0))@M3(np.eye(3)*s)); [S.prop('stick',T(grip(a,sd))@M3(rx(1.05+.3*(1-abs((cos if k==0 else sin)(pi*S.t))**.7))@ry(-.25 if k==0 else .25))@M3(np.eye(3)*1.7)) for k,sd in enumerate('LR')]
def band_(S,b,sh=0.):
    uker(S,lambda t: step(t,.6),x=sh,y=-.1,face=JOY); a,_=ani(S,'cow',shake_,x=-1.45,y=.35,yaw=.12,face=JOY); maracas(S,a,S.t); a,_=ani(S,'pig',drumming,x=1.5,y=.55,yaw=-.10,face=JOY); drumset(S,a,1.5-.05,.55); ani(S,'sheep',upsway,x=-2.8,y=.9,yaw=.2,face=JOY); ani(S,'frog',lambda t: jump(t,.2),x=2.75,y=.6,yaw=-.2,face=JOY)
def p_cat1(S,t,b): S.begin('farm',t); kw=S.cam((0,.4,1.10),ln(t,b,b+8,3.9,3.4),fwd=ln(t,b,b+8,.8,1.9),side=ln(t,b,b+8,-.35,.25)); S.rotor(); band_(S,b); S.notes((.6,-.2,1.3),b,8,3,1.); return kw
def p_cat2(S,t,b): S.begin('farm',t); kw=S.cam((0,.6,1.50),ln(t,b+8,b+16,3.7,3.4),fwd=1.5,side=ln(t,b+8,b+16,.3,-.3)); S.rotor(); eio(S,b,(0,2.5,2.12),.62,arc=.35); band_(S,b); return kw
def p_lion1(S,t,b):
    S.begin('farm',t); x=ln(t,b,b+8,-.6,3.2); kw=S.cam((x*.70-1.15,.35,1.12),3.35,fwd=1.4,side=x*.08-.1); S.rotor(); S.butterflies(3,6)
    for i,n in enumerate(('pip','cow','pig','sheep','frog','cat')):
        f=plus(dl(mv(n,.475,i==0),0),head=(-.45,-.03,0)); f=f if i==0 else fput(f,armL=(80,78,.86),armR=(80,78,.86)); xx=x-[0,1.05,2.12,3.15,4.10,5.0][i]; (pip(S,f,x=xx,y=.2,yaw=1.22,face=JOY) if n=='pip' else ani(S,n,f,x=xx,y=.30+.04*i,yaw=1.22,face=JOY))
    return kw
def p_lion2(S,t,b): S.begin('farm',t); kw=S.cam((0,.6,1.45),ln(t,b+8,b+16,4.2,3.8),fwd=1.2,side=ln(t,b+8,b+16,-.3,.3)); S.rotor(); eio(S,b,(0,2.7,2.25),.66,drop=2.4); row(S,(('cat',-2.65,.5),('cow',-1.55,.1),('pip',-.50,-.35),('pig',.62,-.25),('sheep',1.72,.1),('frog',2.75,.4)),seq((b,disco),(b+12,lambda t: jump(t,.22))),y=.4); return kw
def p_ele1(S,t,b): S.begin('farm',t); kw=S.cam((0,.7,1.22),ln(t,b,b+8,4.6,4.0),fwd=ln(t,b,b+8,.2,1.4),side=ln(t,b,b+8,.3,-.3)); S.rotor(); S.butterflies(4,7,dy=1.3); row(S,(('lion',-1.5,1.5),('cow',.05,1.7),('cat',1.55,1.5),('sheep',-2.35,.1),('pip',-.72,-.45),('pig',.80,-.35),('frog',2.2,.0)),seq((b,upsway),(b+4,clap)),y=.3,yaw=.05); return kw
def p_ele2(S,t,b): S.begin('farm',t); kw=S.cam((0,.7,1.65),ln(t,b+8,b+16,4.7,4.2),fwd=.9,side=ln(t,b+8,b+16,-.3,.3)); S.rotor(); eio(S,b,(0,3.1,2.62),.72,arc=.4); row(S,(('lion',-1.5,1.5),('cow',.05,1.7),('cat',1.55,1.5),('sheep',-2.35,.1),('pip',-.72,-.45),('pig',.80,-.35),('frog',2.2,.0)),seq((b,lambda t: jump(t,.24)),(b+12.5,twist)),y=.3,yaw=.05); return kw
for a in AN: n='ele' if a=='elephant' else a; shot(V[a],V[a]+8,globals()[f'p_{n}1'],V[a]); shot(V[a]+8,V[a]+15.5,globals()[f'p_{n}2'],V[a])
# ================================================================ line two: knock, wait, and out it comes
def world(S,t,b,a,A=None):
    "things that belong to a verse and stay for the rest of it"
def door_a(t,t1,op=1.95): return op*back((t-t1)/.42,1.9) if t>t1 else 0.
def dark(S,y=8.3): S.e.O.append((0,y,2.4,1.75)); S.e.O.append((0,y-.3,.6,1.2))
SURP=lambda t0: (lambda t: {**shock(),'z':.24*hop((t-t0)/.55)})
def hitword(S,b,a,p,h=.62,maxw=5.0,**k):
    if S.vert: p=(p[0],p[1],p[2]-.34)
    S.word(a.upper()+'!',p,h,b+HIT-.03,b+31.,stag=.07,maxw=maxw,arc=k.pop('arc',.25),k0=AN.index(a),**k)
def grow(t): return lambda x:0
def dancer(S,b,a,t,x,y,**k): return ani(S,a,SIG[a]([b+36,b+37,b+40,b+41,b+45,b+47,b+50,b+51]),x=x,y=y,**k)
# ---- cow: the barn doors
def cow_k(S,t,b):
    S.begin('yard',t); S.rotor(); w=sum(.035*wob(t-b-k,2.4,4) for k in KN); S.doors(w,w); kw=S.cam((-.25,4.9,1.06),ln(t,b+15.5,b+20,2.55,2.25),fwd=3.,side=.2)
    f=seq((b,lambda t: dict(armR=swing(S,t,[b+k for k in KN]),armL=(40,16,.8),head=(.62,-.02,.05),hip=(0,0,-.015*down(t)),spine=(0,.05*pulse(t,[b+k for k in KN]),0))),(b+18.45,lambda t: dict(think(t),armR=(46,20,.8),armL=(40,14,.85),head=(-.12,-.03,.08))))
    pip(S,f,x=-.62,y=4.72,yaw=tocam(t,b,.85),look='cam' if t>b+18.6 else (.2,5.5,1.),face=SMI); knockw(S,b,(.72,4.55,1.02),.24,dx=.12,dz=.40); return kw
def cow_a(S,t,b):
    S.begin('yard',t); S.rotor(); op=.52*sm(b+21.4,b+22.1,t)*(1-sm(b+24.1,b+24.35,t))+.03*wob(t-b-24.4,2.5,4)+.05*wob(t-b-25.0,2.2,1.5); S.doors(op,op*.9); dark(S); kw=S.cam((-.45,4.4,1.10),ln(t,b+20,b+25.5,3.1,2.5),fwd=ln(t,b+20,b+25.5,2.4,3.),side=.1)
    if op>.06: ani(S,'cow',lambda t: dict(head=(0,.02,.10*sin(pi*t*.5)),armL=(20,10,.9),armR=(20,10,.9)),x=.08+.18*sin(pi*(t-b-21.5)*.5),y=6.25,look=(-1.6,3.2,1.0) if t<b+23 else 'cam',face=dict(browh=1.,smile=1.1),sing=False)
    f=seq((b,lambda t: point('R',92,-24)),(b+22,shrug),(b+23.8,lambda t: dict(head=(.9,-.05,.05),armL=(44,16,.8),armR=(44,16,.8),spine=(0,.03,.1))),(b+24.7,lambda t: dict(shrug(t),head=(0,-.03,-.12)))); pip(S,f,x=-1.45,y=3.55,yaw=.22,face=dict(browh=.9)); return kw
def cow_h(S,t,b):
    S.begin('yard',t); S.rotor(); S.doors(door_a(t,b+25.83),door_a(t,b+25.88,1.9)); dark(S,8.6); sh=S.shake(b+26,.06); kw=S.cam(V3(.0,3.4,1.62)+sh,ln(t,b+25.5,b+31,4.5,3.9),fwd=ln(t,b+25.5,b+31,1.2,2.2)); hitword(S,b,'cow',(0,3.75,2.42),.84)
    q,k=arcjump(t,b+25.9,b+27.0,(0,6.5,0),(.62,2.7,0),.75); da=SIG['cow']([b+27.4]); fl=lambda t: dict(armL=(128,6,1.1),armR=(128,6,1.1),head=(0,-.12,0),footL=(-.08,.1,-.02,.5),footR=(.08,.1,-.02,.5),face=dict(open=.9,happy=0.,browh=1.3)); f=seq((b,fl),(b+27.0,lambda t: dict(da(t),sq=land(t,b+27.0,.24),face=dict(open=.95*(1-sm(b+28.2,b+28.7,t)),round=.8,browh=1.2,smile=1.1)),.12),(b+28.8,lambda t: step(t,1.2)))
    ani(S,'cow',f,x=q[0],y=q[1],z=q[2],face=JOY if t>b+28.8 else {}); g=seq((b,lambda t: dict(shrug(t))),(b+25.95,SURP(b+26),.12),(b+28.2,clap)); pip(S,g,x=-1.35,y=2.7,yaw=.35 if t<b+28 else .1,look=(.3,3.,1.2) if t<b+28 else 'cam',face=JOY if t>b+28.4 else {}); S.burst(b+26.0,(0,5.2,1.3),44,'star',11,1.5,2.4,size=.13); S.burst(b+26.05,(0,5.2,.5),26,'straw',12,1.2,2.,['efc04f','d9a63a'],.12); S.burst(b+27.0,(.62,2.5,.1),12,'puff',13,.6,1.1,['f3e6cc'],.12,.25); return kw
def cow_d(S,t,b):
    S.begin('yard',t); S.rotor(); S.doors(1.95,1.9); kw=S.cam((-.05,2.5,1.02),2.65,fwd=2.7,side=ln(t,b+31,b+35,.3,-.25)); g=seq((b,lambda t: upsway(t)),(b+32,lambda t: dict(spin(t,b+32,2.0,1),armL=(110,10,1.),armR=(110,10,1.))),(b+34,clap)); pip(S,g,x=-.78,y=2.35,face=JOY); ani(S,'cow',mir(seq((b,upsway),(b+32,lambda t: step(t,1.3)),(b+34,clap))),x=.68,y=2.6,face=JOY); S.motes(26,4,((-3,3),(1,4),(.2,2.6)),(1.,.95,.75),.02,.5); return kw
# ---- pig: the mud bath
PUD=(-.15,.80)
def bubble(S,t,t0,p,r=.16):
    u=(t-t0)/.62
    if 0<u<1: k=back(u*1.25,1.4); S.e.draw('ball','gloss',T((p[0],p[1],-.05))@M3(np.diag([r*k,r*k,r*.72*k])),False,col=srgb('6b4222'))
    if u>=1: S.burst(t0+.62,(p[0],p[1],.05),9,'mud',int(t0*7)%99,.55,.8,['5d3519','7a4a26'],.045,1.)
def splash(S,t0,p,n=60,v=1.5,seed=0,cols=('5d3519','6f4524','8a5a33'),size=.075,kind='mud'):
    S.burst(t0,p,n,kind,seed,v,1.9,cols,size,1.25)
def cukes(S,a,k=0.):
    "cucumber slices on the eyes; k>0 throws them off"
    H_=a.BW[a.ix['head']]
    for i,y in enumerate(a.C['eyes']): p=(H_@np.array([*(y['c']+y['fw']*(y['R'][1]*1.10)),1.]))[:3]; sd=y['side']; q=p+V3(sd*1.5*k,-.4*k,3.2*k-4.9*k*k); S.prop('cuke',T(q)@M3(a.G[:3,:3]/np.linalg.norm(a.G[:3,0]))@M3(rz(sd*.32)@rx(9*k)@np.eye(3)*1.55))
def mrings(S,t,p,s=.85,c='a87a4e'):
    "slow rings in the mud around something that sticks up"
    for i in range(3):
        u=(t*.5+i/3)%1.
        for k in range(26): a=k*tau/26; S.pt((p[0]+cos(a)*(.36+s*u*.7),p[1]+sin(a)*(.30+s*u*.62),-.030),.030*(1-.4*u),8,srgb(c),.55*(1-u),0,2.2)
PADC={1:srgb('2f8d3c')}
def pig_k(S,t,b):
    S.begin('mud',t); kw=S.cam((-1.72,2.3,1.12),ln(t,b+15.5,b+20,2.75,2.45),fwd=2.7,side=-.1); f=seq((b,lambda t: dict(armL=lerp((140,48,.66),(146,62,1.04),pulse(t,[b+k for k in KN],.20,.34)),armR=(36,14,.85),head=(-.30,-.10,-.05),hip=(0,0,-.015*down(t)))),(b+18.75,lambda t: dict(think(t),head=(.35,-.04,.08)))); pip(S,f,x=-2.32,y=2.38,yaw=-.80 if t<b+18.6 else -.80+.75*sm(b+18.6,b+19.1,t),look='cam' if t>b+18.7 else (-2.95,2.5,1.25),face=SMI); knockw(S,b,(-.62,2.6,1.18),.25,dx=.10,dz=.36); S.butterflies(2,8,dy=1.8); return kw
def pig_a(S,t,b):
    S.begin('mud',t); kw=S.cam((-.75,.85,.78),ln(t,b+20,b+25.5,2.9,2.45),fwd=2.8,side=ln(t,b+20,b+25.5,-.2,.2)); [bubble(S,t,b+x,(px,py),r) for x,px,py,r in((20.0,.2,.8,.17),(20.5,-.15,.6,.13),(21.8,.8,.9,.15),(22.2,.55,.7,.2),(24.0,-.1,.75,.2),(24.5,.15,.9,.16),(24.8,-.3,.8,.22),(25.0,.05,.65,.2))]
    up=sm(b+22.6,b+23.1,t)*(1-sm(b+24.9,b+25.3,t)); x=ln(t,b+22.6,b+25.2,1.15,-.15)
    if up>.02: a,p=ani(S,'pig',dict(head=(0,-.05,.08*sin(pi*t)),armL=(20,0,.8),armR=(20,0,.8)),x=x,y=.8,z=-1.45+.68*up+.02*sin(pi*t),sing=False,face=dict(blinkL=1.,blinkR=1.,smile=1.1)); cukes(S,a); mrings(S,t,(x,.8))
    f=seq((b,lambda t: listen(t)),(b+22.2,shrug),(b+24.6,lambda t: dict(head=(.45,.05,.1),armL=(60,30,.7),armR=(60,30,.7),spine=(.06,0,0)))); pip(S,f,x=-1.95,y=.05,yaw=.45,look=(.1,.8,0) if (t<b+22 or t>b+24.7) else 'cam',face=dict(browh=.9)); return kw
def pig_h(S,t,b):
    S.begin('mud',t); kw=S.cam(V3(-.35,.9,1.42)+S.shake(b+26,.05),ln(t,b+25.5,b+31,3.9,3.3),fwd=ln(t,b+25.5,b+31,1.4,2.3)); hitword(S,b,'pig',(-.15,3.0,2.10),.74); q,k=arcjump(t,b+25.82,b+27.05,(PUD[0],PUD[1],-1.45),(PUD[0],PUD[1],-.07),1.05); fl=lambda t: dict(armL=(140,6,1.1),armR=(140,6,1.1),head=(0,-.10,0),footL=(-.08,.08,-.02,.5),footR=(.08,.08,-.02,.5),yaw=tau*sm(b+25.9,b+27.0,t),face=dict(open=.9,happy=1.,browh=1.3)); f=seq((b,fl),(b+27.05,lambda t: dict(SIG['pig']([b+27.1,b+27.5])(t),sq=land(t,b+27.05,.24)),.12),(b+28.3,twist)); a,p=ani(S,'pig',f,x=q[0],y=q[1],z=q[2],face=JOY)
    if b+26.2<t<b+28.6: cukes(S,a,max(0.,(t-b-26.2)*Q))
    g=seq((b,shrug),(b+25.95,SURP(b+26),.12),(b+28.2,laugh)); pip(S,g,x=-1.95,y=.0,yaw=.45 if t<b+28 else .2,look=(-.2,.8,1.2) if t<b+28 else 'cam'); splash(S,b+25.9,(PUD[0],PUD[1],.05),80,1.55,21); splash(S,b+27.05,(PUD[0],PUD[1]-.1,.0),40,.9,22); return kw
def pig_d(S,t,b):
    S.begin('mud',t); kw=S.cam((-.95,.5,.92),2.55,fwd=2.7,side=ln(t,b+31,b+35,-.3,.25)); pip(S,seq((b,twist),(b+33,lambda t: jump(t,.22))),x=-1.80,y=-.10,face=JOY); ani(S,'pig',mir(twist),x=PUD[0],y=PUD[1],z=-.07,face=JOY); [splash(S,b+31+i,(PUD[0]+.25*(-1)**i,PUD[1]-.15,0),9,.55,30+i,size=.05) for i in range(4)]; S.butterflies(3,9); return kw
# ---- sheep: one of the white bushes
def bush_(S,t,b,x,y,sh=0.):
    "a sheep that pretends to be a bush: back to us, head pulled in"
    return ani(S,'sheep',dict(yaw=pi+.05*sin(t*37)*sh,hip=(0,0,-.10),sq=.86+.02*sin(t*41)*sh,head=(0,.55,0),spine=(.25,0,0),armL=(14,20,.7),armR=(14,20,.7),z=-.34),x=x,y=y,sing=False)
def sheep_k(S,t,b):
    S.begin('meadow',t); S.rotor(); kw=S.cam((-.05,2.5,.86),ln(t,b+15.5,b+20,2.45,2.15),fwd=3.,side=-.1); ks=[b+k for k in KN]; q=sum(wob(t-k,1.7,3.4) for k in ks); a,p=ani(S,'sheep',dict(yaw=pi,hip=(0,0,-.10),sq=.86-.10*q,head=(0,.55,0),spine=(.25,0,0),armL=(14,20,.7),armR=(14,20,.7),z=-.34),x=.42,y=2.62,sing=False)
    f=seq((b,lambda t: dict(armR=lerp((76,46,.62),(80,74,1.02),pulse(t,ks,.20,.30)),armL=(34,14,.85),head=(.10,.06,.05),hip=(0,0,-.015*down(t)))),(b+18.45,lambda t: dict(think(t),head=(-.16,-.04,.08)))); pip(S,f,x=-.62,y=2.45,yaw=tocam(t,b,1.10),look='cam' if t>b+18.6 else (.4,2.6,.7),face=SMI); knockw(S,b,(.62,2.2,.98),.23,txt='BOING!',dx=.12,dz=.34); [S.burst(k,(.1,2.4,.7),6,'puff',int(k),.5,1.,['ffffff'],.10) for k in ks]; S.butterflies(3,10); return kw
def sheep_a(S,t,b):
    S.begin('meadow',t); S.rotor(); kw=S.cam((-.25,2.2,.98),ln(t,b+20,b+25.5,2.95,2.5),fwd=2.8,side=ln(t,b+20,b+25.5,.2,-.1)); sh=max(sm(b+x-.1,b+x+.05,t)*(1-sm(b+x+.7,b+x+1.,t)) for x in(20.5,22.5,24.5)); x=.45+.62*sm(b+21.5,b+22.2,t)-1.0*sm(b+23.5,b+24.2,t); bush_(S,t,b,x,2.65,sh)
    f=seq((b,lambda t: dict(listen(t))),(b+21.4,lambda t: dict(shrug(t),head=(-.25,-.03,-.10))),(b+22.7,lambda t: dict(head=(.55,.02,.10),armL=(50,20,.8),armR=(50,20,.8),spine=(.05,0,.1))),(b+23.4,lambda t: dict(shrug(t),head=(-.25,-.03,.12))),(b+24.6,lambda t: dict(head=(.5,-.05,.05),armL=(70,20,.8),armR=(70,20,.8),face=dict(browh=1.4,open=.3,round=.6)))); pip(S,f,x=-1.25,y=1.95,yaw=.25,look=(x,2.6,.8) if (t<b+21.4 or b+22.7<t<b+23.4 or t>b+24.6) else 'cam',face=dict(browh=.9)); S.butterflies(3,10); return kw
def sheep_h(S,t,b):
    S.begin('meadow',t); S.rotor(); kw=S.cam((-.10,2.1,1.42),ln(t,b+25.5,b+31,3.9,3.3),fwd=ln(t,b+25.5,b+31,1.4,2.4)); hitword(S,b,'sheep',(0,4.2,2.10),.72,maxw=4.6); q,k=arcjump(t,b+25.9,b+27.1,(.07,2.6,-.34),(.45,2.0,0),1.0); fl=lambda t: dict(armL=(128,6,1.1),armR=(128,6,1.1),head=(0,-.10,0),yaw=pi+(tau+pi)*sm(b+25.9,b+27.0,t),footL=(-.08,.08,-.02,.5),footR=(.08,.08,-.02,.5),face=dict(open=.9,browh=1.3)); hid=dict(yaw=pi,hip=(0,0,-.10),sq=.80,head=(0,.55,0),spine=(.25,0,0),armL=(14,20,.7),armR=(14,20,.7)); f=seq((b,hid),(b+25.88,fl,.10),(b+27.1,lambda t: dict(SIG['sheep']([b+27.3])(t),sq=land(t,b+27.1,.24),face=dict(open=.8*(1-sm(b+28.1,b+28.5,t)),browh=1.2,smile=1.1)),.12),(b+28.6,upsway)); ani(S,'sheep',f,x=q[0],y=q[1],z=q[2],face=JOY if t>b+28.6 else {}); g=seq((b,lambda t: dict(armL=(70,20,.8),armR=(70,20,.8))),(b+25.95,SURP(b+26),.12),(b+28.2,clap)); pip(S,g,x=-1.10,y=1.75,yaw=.4 if t<b+28 else .1,look=(.3,2.2,1.2) if t<b+28 else 'cam',face=JOY if t>b+28.4 else {}); S.burst(b+25.92,(.07,2.5,.5),46,'petal',41,1.3,2.6,['ffffff','fff4f8','e8f4ff'],.10); S.burst(b+25.92,(.07,2.5,.3),16,'puff',42,.8,1.5,['ffffff'],.15); return kw
def sheep_d(S,t,b):
    S.begin('meadow',t); S.rotor(); kw=S.cam((-.15,1.9,1.0),2.55,fwd=2.8,side=ln(t,b+31,b+35,.3,-.25)); pip(S,seq((b,upsway),(b+32.5,lambda t: dict(hug(),hip=(.04*sin(pi*t),0,-.02*down(t)),head=(.25,0,.18),face=dict(happy=1.)))),x=-.62,y=1.75,yaw=.25,face=JOY); ani(S,'sheep',seq((b,mir(upsway)),(b+32.5,lambda t: dict(hug(),hip=(-.04*sin(pi*t),0,-.02*down(t)),head=(-.25,0,-.18),face=dict(happy=1.)))),x=.42,y=1.95,yaw=-.25,face=JOY); S.burst(b+32.6,(-.1,1.6,1.3),9,'heart',44,.45,3.0,['ff5a8a','ff8ab0'],.13,1.4); S.butterflies(4,11); return kw
for n,B in(('cow',V['cow']),('pig',V['pig']),('sheep',V['sheep'])): [shot(B+x,B+y,globals()[f'{n}_{k}'],B) for x,y,k in((15.5,20,'k'),(20,25.5,'a'),(25.5,31,'h'),(31,35,'d'))]
# ---- frog: under a lily pad
WZ=-.13; PADP=(.95,2.65)
def rod(S,p0,p1,r=1.6):
    "a stick from p0 to p1"
    p0,p1=np.array(p0,float),np.array(p1,float); d=p1-p0; L=np.linalg.norm(d); S.prop('stick',T(p0)@M3(arc(np.array([0,0,1.]),d)@np.diag([r,r,L/.27])))
def rings(S,t0,p,n=3,c='bfeef2',s=.9,L=1.6):
    for i in range(n):
        u=(S.t-t0-i*.25)/L
        if 0<u<1:
            for k in range(18): a=k*tau/18; S.pt((p[0]+cos(a)*s*u,p[1]+sin(a)*s*u*.9,WZ+.015),.035*(1-.4*u),8,srgb(c),.55*(1-u),0,1.8)
def frog_k(S,t,b):
    S.begin('pond',t); ks=[b+k for k in KN]; q=pulse(t,ks,.18,.30); bobz=sum(-.05*wob(t-k,1.3,2.) for k in ks); kw=S.cam((.22,1.9,.66),ln(t,b+15.5,b+20,2.75,2.45),fwd=2.7,side=.1); S.prop('pad',T((*PADP,WZ+bobz))@M3(rz(.4)@rx(.5*bobz))@M3(np.eye(3)*1.15))
    f=seq((b,lambda t: dict(armR=lerp((92,40,.80),(82,58,1.0),pulse(t,ks,.18,.30)),armL=(48,10,.85),spine=(.10+.06*pulse(t,ks,.18,.30),0,0),head=(-.50,.05,.04),hip=(0,0,-.015*down(t)))),(b+18.45,lambda t: dict(think(t),armR=(74,30,.7),head=(-.22,-.04,.08)))); a,p=pip(S,f,x=-.42,y=1.42,yaw=tocam(t,b,1.55),look='cam' if t>b+18.6 else (*PADP,.1),face=SMI); h=grip(a,'R'); tip=np.array([PADP[0]-.22,PADP[1]-.25,WZ+.10+.34*(1-q)+bobz]); tip=tip if t<b+18.7 else h+V3(.5,.1,.95); w=sm(b+18.6,b+19.0,t); e=np.array([PADP[0]-.22,PADP[1]-.25,WZ+.10+.34*(1-q)+bobz])*(1-w)+(h+V3(.35,.1,.95))*w; rod(S,h-(e-h)*.10,e)
    [rings(S,k,PADP) for k in ks]; [splash(S,k,(PADP[0]-.2,PADP[1]-.3,WZ+.05),8,.5,int(k),('cdf2f5','8fdbe6','ffffff'),.045,'drop') for k in ks]; knockw(S,b,(1.05,2.1,.92),.23,txt='PLOP!',dx=.12,dz=.33); S.butterflies(2,12); return kw
def frog_a(S,t,b):
    S.begin('pond',t); kw=S.cam((.05,1.8,.70),ln(t,b+20,b+25.5,3.0,2.55),fwd=2.7,side=ln(t,b+20,b+25.5,-.2,.15)); up=max(sm(b+x0,b+x0+.5,t)*(1-sm(b+x1,b+x1+.35,t)) for x0,x1 in((21.0,22.5),(23.4,25.0))); x=PADP[0]+(.55*sm(b+22.7,b+23.3,t)-.0); z=WZ-1.02+.34*up+.015*sin(pi*t); a,p=S.perf('frog',dict(head=(0,-.04,.07*sin(pi*t*.5)),armL=(18,0,.8),armR=(18,0,.8)),x=x,y=PADP[1],z=z,sing=False,look=(-1.2,1.3,1.) if t<b+23 else 'cam',face=dict(browh=.9)); M=a.BW[a.ix['head']]@PADM@M3(np.eye(3)*1.25); S.prop('pad',M,col={1:srgb('2f8d3c')})
    f=seq((b,lambda t: listen(t)),(b+22.0,shrug),(b+24.4,lambda t: dict(head=(.55,.05,.08),armL=(70,20,.8),armR=(70,20,.8),face=dict(browh=1.3,open=.3,round=.6)))); pip(S,f,x=-.95,y=1.05,yaw=.40,look=(x,2.6,0) if (t<b+21.9 or t>b+24.5) else 'cam',face=dict(browh=.9)); [rings(S,b+k,(x,PADP[1])) for k in(20.5,21.2,22.5,23.5,25.)]; [bubble_w(S,t,b+k,(PADP[0]+dx,PADP[1]-.35)) for k,dx in((20.5,-.1),(20.9,.12),(22.5,.0),(22.8,.3),(24.9,.45))]; S.butterflies(3,12); return kw
def bubble_w(S,t,t0,p):
    u=(t-t0)/.8
    if 0<u<1: S.pt((p[0],p[1],WZ+.04+.35*u),.05+.03*u,10,srgb('dff8fb'),.9)
FA=(.55,.80)
def frog_h(S,t,b):
    S.begin('pond',t); kw=S.cam((-.05,1.2,1.12),ln(t,b+25.5,b+31,3.7,3.15),fwd=ln(t,b+25.5,b+31,1.5,2.4)); hitword(S,b,'frog',(0,3.3,1.80),.74); q,k=arcjump(t,b+25.65,b+26.65,(1.5,PADP[1],WZ-1.0),(FA[0],FA[1],0),1.35); fl=lambda t: dict(armL=(140,4,1.12),armR=(140,4,1.12),head=(0,-.10,0),footL=(-.14,.08,-.08,.7),footR=(.14,.08,-.08,.7),sq=1.12,face=dict(open=.9,browh=1.35)); f=seq((b,fl),(b+26.65,lambda t: dict(SIG['frog']([b+27.1,b+27.55])(t),sq=land(t,b+26.65,.26) if t<b+27.0 else SIG['frog']([b+27.1,b+27.55])(t).get('sq',1.)),.10),(b+28.6,lambda t: step(t,1.1))); ani(S,'frog',f,x=q[0],y=q[1],z=q[2],face=JOY if t>b+28.6 else {})
    g=seq((b,lambda t: dict(armL=(70,20,.8),armR=(70,20,.8))),(b+25.8,SURP(b+25.9),.12),(b+28.2,clap)); pip(S,g,x=-.95,y=.75,yaw=.4 if t<b+28 else .1,look=(.5,1.2,.9) if t<b+28 else 'cam',face=JOY if t>b+28.4 else {}); splash(S,b+25.68,(1.5,PADP[1],WZ+.05),80,1.5,51,('cdf2f5','8fdbe6','ffffff'),.07,'drop'); rings(S,b+25.7,(1.5,PADP[1]),4,s=1.6,L=2.6); S.burst(b+26.65,(FA[0],FA[1]-.1,.1),9,'leaf',52,.6,1.2,['8fd04a','5fb040'],.07); return kw
def frog_d(S,t,b):
    S.begin('pond',t); kw=S.cam((-.18,.8,.90),2.5,fwd=2.7,side=ln(t,b+31,b+35,.3,-.25)); pip(S,seq((b,lambda t: jump(t,.22)),(b+33,clap)),x=-.85,y=.65,face=JOY); ani(S,'frog',dl(seq((b,lambda t: jump(t,.34)),(b+33,clap)),.5),x=FA[0]-.05,y=FA[1],face=JOY); S.butterflies(3,12); return kw
# ---- cat: in the hay
def tail_(S,x,y,z,k,yaw=0.): S.perf('cat',dict(yaw=pi+yaw,z=z),x=x,y=y,sing=False,look=None,draw=False); a=S.actor('cat'); p=dict(x=x,y=y,z=z,yaw=pi+yaw,scale=1.7,R={f'tail{i}':(.16*sin(pi*S.t*2-.6*i),0,.10*sin(pi*S.t*2-.6*i)) for i in range(5)}); a.draw(S.e,p,only=('tail',))
def hays(S,t0,p,n=14,v=.6,seed=0,L=1.3): S.burst(t0,p,n,'straw',seed,v,L,['f3c95a','e0ac3c','ffe08a'],.085)
def cat_k(S,t,b):
    S.begin('hay',t); ks=[b+k for k in KN]; kw=S.cam((-.05,2.7,1.02),ln(t,b+15.5,b+20,2.75,2.4),fwd=2.8,side=-.1); tail_(S,.55,2.35,.02+.10*sin(pi*t),1); f=seq((b,lambda t: dict(armR=lerp((86,50,.62),(84,70,1.02),pulse(t,ks,.20,.30)),armL=(34,14,.85),head=(-.26,.05,.05),hip=(0,0,-.015*down(t)))),(b+18.45,lambda t: dict(think(t),head=(-.16,-.04,.08)))); pip(S,f,x=-1.02,y=2.45,yaw=tocam(t,b,1.10),look='cam' if t>b+18.6 else (.2,2.9,.7),face=SMI); [hays(S,k,(-.45,2.45,.62),16,.7,int(k)) for k in ks]; knockw(S,b,(.45,2.0,1.335),.222,dx=.12,dz=.272); S.motes(46,5); return kw
def cat_a(S,t,b):
    S.begin('hay',t); kw=S.cam((.10,2.9,1.12),ln(t,b+20,b+25.5,3.2,2.75),fwd=2.7,side=ln(t,b+20,b+25.5,.2,-.1))
    if t<b+21.3: tail_(S,.55,2.35,.02-1.3*sm(b+21.0,b+21.3,t),1)
    if b+22.4<t<b+23.6: tail_(S,1.75,2.35,.0-1.3*(1-sm(b+22.5,b+22.8,t))-1.3*sm(b+23.2,b+23.5,t),1)
    up=sm(b+23.9,b+24.3,t)*(1-sm(b+25.15,b+25.4,t))
    if up>.02: ani(S,'cat',dict(head=(0,0,.06*sin(pi*t)),armL=(20,0,.8),armR=(20,0,.8)),x=.85,y=3.55,z=-.42+.58*up,sing=False,look=(-1.,2.,1.),face=dict(browh=1.))
    [hays(S,b+k,(x,2.9,z),14,.6,int(k*3)) for k,x,z in((21,.55,.9),(22.5,1.7,.85),(23.2,1.7,.85),(24.0,.85,1.3))]; f=seq((b,lambda t: dict(point('R',80,24))),(b+21.4,shrug),(b+22.7,lambda t: dict(point('R',84,20))),(b+23.6,lambda t: dict(shrug(t),head=(-.2,-.03,-.10)))); pip(S,f,x=-1.35,y=1.95,yaw=.35,look=(.6,3.,1.) if (t<b+21.4 or b+22.7<t<b+23.6) else 'cam',face=dict(browh=.9)); S.motes(46,5); return kw
CA=(.55,1.55)
def cat_h(S,t,b):
    S.begin('hay',t); kw=S.cam((-.12,2.1,1.42),ln(t,b+25.5,b+31,3.8,3.2),fwd=ln(t,b+25.5,b+31,1.4,2.4)); hitword(S,b,'cat',(0,3.6,2.18),.76); q,k=arcjump(t,b+25.7,b+26.95,(.95,3.6,-.2),(CA[0],CA[1],0),1.05); fl=lambda t: dict(armL=(120,20,1.1),armR=(120,20,1.1),head=(0,-.10,0),pitch=-tau*sm(b+25.75,b+26.85,t)*0.,yaw=tau*sm(b+25.8,b+26.8,t),footL=(-.10,.08,-.04,.6),footR=(.10,.08,-.04,.6),sq=1.08,face=dict(open=.85,browh=1.3)); f=seq((b,fl),(b+26.95,lambda t: dict(SIG['cat']([b+27.1])(t),sq=land(t,b+26.95,.24)),.12),(b+28.4,disco)); ani(S,'cat',f,x=q[0],y=q[1],z=q[2],face=JOY if t>b+28.4 else dict(open=.7*(1-sm(b+28.0,b+28.4,t))) if t>b+27 else {})
    g=seq((b,lambda t: dict(armL=(70,20,.8),armR=(70,20,.8))),(b+25.85,SURP(b+25.95),.12),(b+28.2,clap)); pip(S,g,x=-1.05,y=1.4,yaw=.4 if t<b+28 else .1,look=(.4,2.,1.3) if t<b+28 else 'cam',face=JOY if t>b+28.4 else {}); hays(S,b+25.72,(.95,3.2,1.0),110,1.5,61,3.0); S.burst(b+25.75,(.95,3.,1.0),16,'star',62,1.1,2.); hays(S,b+26.95,(CA[0],CA[1]-.1,.05),18,.6,63); S.motes(46,5); return kw
def cat_d(S,t,b):
    S.begin('hay',t); kw=S.cam((-.15,1.5,1.0),2.55,fwd=2.8,side=ln(t,b+31,b+35,.3,-.25)); pip(S,seq((b,disco),(b+33,lambda t: jump(t,.2))),x=-.80,y=1.35,face=JOY); ani(S,'cat',mir(seq((b,disco),(b+33,lambda t: jump(t,.24)))),x=CA[0],y=CA[1],face=JOY); S.motes(46,5); return kw
# ---- lion: one of the sunflowers
LP=(.75,2.35)
def leaves(S,t,sh=0.,part=0.):
    "stalks and small flowers in front of the lion; part>0 bends them aside"
    for i,(x,y,s,yw) in enumerate(((.52,2.02,1.0,.2),(.98,2.04,1.05,-.3),(.74,1.90,.80,.5))): sd=-1 if x<.75 else 1; S.prop('stem',T((x,y,0))@M3(ry(.03*sin(t*1.6+i)+.05*sh*sin(t*31+i)+sd*1.25*part)@rz(yw))@M3(np.eye(3)*s))
    for i,(x,y,s) in enumerate(((.16,1.88,.50),(1.36,1.90,.55))): S.prop('flower',T((x,y,0))@M3(ry(.03*sin(t*1.4+i*2)+.04*sh*sin(t*29+i)+(-1 if x<.75 else 1)*1.2*part))@M3(np.eye(3)*s))
def lion_hid(S,t,sh=0.,**k): return ani(S,'lion',dict(yaw=pi+.05*sh*sin(t*33),armL=(8,0,.7),armR=(8,0,.7),head=(0,.10,.04*sin(t*1.6)),z=.10,hip=(0,0,.0)),x=LP[0],y=LP[1],sing=False,**k)
def lion_k(S,t,b):
    S.begin('sun',t); S.rotor(); ks=[b+k for k in KN]; kw=S.cam((-.02,2.0,1.06),ln(t,b+15.5,b+20,2.75,2.4),fwd=3.,side=-.1); sh=pulse(t,ks,.05,.4); lion_hid(S,t,sh); leaves(S,t,sh); f=seq((b,lambda t: dict(armR=lerp((90,48,.62),(88,72,1.04),pulse(t,ks,.20,.30)),armL=(34,14,.85),head=(-.28,-.06,.05),hip=(0,0,-.015*down(t)))),(b+18.45,lambda t: dict(think(t),head=(-.16,-.04,.08)))); pip(S,f,x=-.52,y=1.75,yaw=tocam(t,b,1.15),look='cam' if t>b+18.6 else (.7,2.1,1.2),face=SMI); knockw(S,b,(-1.19,1.2,1.43),.20,dx=.0,dz=.245,sgn=-1); [S.burst(k,(.4,1.8,1.4),5,'petal',int(k),.4,2.,['ffc928','ffb300'],.07) for k in ks]; S.butterflies(3,14); return kw
def lion_a(S,t,b):
    S.begin('sun',t); S.rotor(); kw=S.cam((-.10,1.9,1.12)+S.shake(b+23.4,.02,1.2),ln(t,b+20,b+25.5,3.0,2.5),fwd=2.8,side=ln(t,b+20,b+25.5,.2,-.1)); sh=max(sm(b+21,b+21.1,t)*(1-sm(b+21.7,b+22.,t)),sm(b+23.4,b+23.5,t)*(1-sm(b+25,b+25.3,t))); lion_hid(S,t,sh); leaves(S,t,sh); f=seq((b,lambda t: listen(t)),(b+21.9,shrug),(b+23.5,lambda t: dict(head=(0,0,0),armL=(30,10,.8),armR=(30,10,.8),hip=(.008*sin(t*60),0,0),face=dict(browh=1.45,lidu=1.2,pup=.7,open=.0,smile=.1)),.15),(b+24.4,lambda t: dict(head=(.95*sm(b+24.4,b+25.2,t),0,0),armL=(40,30,.7),armR=(40,30,.7),hip=(.008*sin(t*60),0,0),face=dict(browh=1.45,lidu=1.2,pup=.7,smile=.1)),.2)); pip(S,f,x=-.95,y=1.40,yaw=.25,look=(.7,2.,1.3) if (t<b+21.9 or t>b+24.4) else 'cam',face=dict(browh=.9)); S.burst(b+23.4,(.75,1.8,1.5),10,'petal',70,.5,2.4,['ffc928','ffb300'],.07); S.butterflies(2,14); return kw
def windy(S,t,t0,t1,p,seed=0,n=40):
    "a roar you can see: petals and streaks that blow away from the mouth"
    for i in range(n):
        u=((t-t0)*1.7+rnd('wd',seed,i))%1.; a=sm(t0,t0+.15,t)*(1-sm(t1-.3,t1,t)); 
        if a>0 and t0<t<t1: c=['ffc928','ffe27a','ffffff','ffb300'][i%4]; S.pt((p[0]-(.5+3.4*u),p[1]-.9*u+.5*(rnd('wy',seed,i)-.5),p[2]+(rnd('wz',seed,i)-.5)*(.5+1.6*u)),.05+.04*rnd('ws',seed,i),9,srgb(c),a*(1-u)*1.2,t*9+i,.5)
def blown(t): s=sin(t*41); return dict(roll=-.32+.03*s,hip=(-.05,0,0),head=(0,-.05,-.18+.04*s),armL=(92+6*s,-20,1.05),armR=(100-6*s,-10,1.05),footR=(.03,0,.10,.3),face=dict(happy=1.,open=.35,wide=1.1,smile=.2,browh=.2))
LA=(.72,1.65)
def flyhat(S,t0,p0,v=(-2.6,-.3,2.6)):
    u=(S.t-t0)*Q
    if u<0: return
    q=np.array(p0)+np.array(v)*u+V3(0,0,-1.5*u*u); M=T(q)@M3(R_(u*2.2,-u*3.2,u*4.))@T((0,0,-.05))@M3(np.eye(3)*.99); S.e.draw('hat','straw',M,True); S.e.draw('hatu','straw',M,False)
def lion_h(S,t,b):
    S.begin('sun',t); S.rotor(); sk=.045*sm(b+26.95,b+27.1,t)*(1-sm(b+28.1,b+28.5,t)); kw=S.cam(V3(-.15,1.8,1.42)+V3(sk*sin(t*47),0,sk*sin(t*59)),ln(t,b+25.5,b+31,3.7,3.2),fwd=ln(t,b+25.5,b+31,1.5,2.4)); hitword(S,b,'lion',(0,3.3,2.14),.68); r=dict(growl(1.),face=dict(open=1.1,smile=.6,browh=.3,browt=-.35,wide=1.1)); f=seq((b,lambda t: dict(yaw=pi*(1-back((t-b-25.8)/.8,1.2)),armL=(100,20,.9),armR=(100,20,.9),z=.10+.25*hop((t-b-25.8)/.9),face=dict(browh=.6))),(b+26.75,lambda t: dict(growl(.3),spine=(-.12,0,0)),.2),(b+27.0,lambda t: r,.12),(b+28.4,lambda t: dict(shrug(t),face=dict(smile=1.2,browh=1.,open=.2,happy=.9)),.3),(b+29.4,clap)); k=sm(b+26.2,b+26.9,t); ani(S,'lion',f,x=LP[0]+(LA[0]-LP[0])*k,y=LP[1]+(LA[1]-LP[1])*k,face=JOY if t>b+29.4 else {}); leaves(S,t,0,sm(b+25.8,b+26.3,t)); hatoff=t>b+27.05
    g=seq((b,lambda t: dict(head=(.6,0,0),armL=(40,30,.7),armR=(40,30,.7),face=dict(browh=1.45,lidu=1.2,pup=.7))),(b+25.9,SURP(b+26),.12),(b+27.0,blown,.12),(b+28.5,lambda t: dict(shrug(t),head=(.1,0,.10),face=dict(browh=1.2,open=.4,round=.5)),.3),(b+29.4,clap)); pip(S,g,x=-1.0-.25*sm(b+27,b+27.6,t),y=1.35,yaw=.45 if t<b+28.4 else .15,look=(.6,1.7,1.3) if t<b+28.4 else 'cam',hat=None if hatoff else (0,0,0),face=JOY if t>b+29.4 else {}); hatoff and flyhat(S,b+27.05,(-1.0,1.3,1.32)); windy(S,t,b+27.0,b+28.5,(LA[0]-.2,1.2,1.35),71); S.burst(b+25.85,(.75,2.1,1.0),40,'petal',72,1.2,2.6,['ffc928','ffb300','7cc142'],.09); return kw
def lion_d(S,t,b):
    S.begin('sun',t); S.rotor(); leaves(S,t,0,1.); kw=S.cam((-.10,1.5,1.05),2.6,fwd=2.8,side=ln(t,b+31,b+35,.3,-.25)); g=seq((b,lambda t: dict(hug(),hip=(.04*sin(pi*t),0,-.02*down(t)),face=dict(happy=1.))),(b+33,lambda t: jump(t,.2))); pip(S,g,x=-.52,y=1.40,yaw=.15,face=JOY,hat=None if t<b+32.0 else (.04*wob(t-b-32.6,1.2,2.),0,max(0.,1.5*(1-((t-b-31.8)/.8)**2)) if t<b+32.6 else 0.)); ani(S,'lion',seq((b,lambda t: dict(hug(),hip=(-.04*sin(pi*t),0,-.02*down(t)),head=(-.12,0,-.12),face=dict(happy=1.))),(b+33,lambda t: jump(t,.2))),x=LA[0]-.05,y=LA[1],yaw=-.15,face=JOY); S.butterflies(3,14); return kw
# ---- elephant: something big behind the doors
def ele_k(S,t,b):
    S.begin('yard',t); S.rotor(); w=sum(.035*wob(t-b-k,2.4,4) for k in KN); S.doors(w,w); kw=S.cam((.25,4.9,1.10),ln(t,b+15.5,b+20,2.65,2.35),fwd=3.,side=-.2); f=seq((b,lambda t: dict(armL=swing(S,t,[b+k for k in KN]),armR=(40,16,.8),head=(-.62,-.02,-.05),hip=(0,0,-.015*down(t)))),(b+18.45,lambda t: dict(think(t),head=(.12,-.03,.08)))); pip(S,f,x=.66,y=4.72,yaw=tocam(t,b,-.85),look='cam' if t>b+18.6 else (-.2,5.5,1.),face=SMI); knockw(S,b,(-.72,4.55,1.02),.24,dx=.12,dz=.40,sgn=-1); return kw
def ele_a(S,t,b):
    S.begin('yard',t); S.rotor(); bs=[b+20,b+22,b+24]; bw=sum(.16*abs(wob(t-x,1.6,3.6)) for x in bs); op=.62*sm(b+22.5,b+22.9,t)*(1-sm(b+23.6,b+23.9,t)); S.doors(bw+op,bw*.9+op); dark(S); sh=sum((S.shake(x,.07) for x in bs),V3(0,0,0)); kw=S.cam(V3(-.25,4.2,1.34)+sh,ln(t,b+20,b+25.5,3.6,3.0),fwd=ln(t,b+20,b+25.5,2.,2.8)); ou=sm(b+22.6,b+22.95,t)*(1-sm(b+23.45,b+23.8,t))
    if op>.05: ani(S,'elephant',lambda t: dict(trunk=dict(out=1.),head=(0,.10,.05*sin(pi*t*2)),armL=(10,0,.8),armR=(10,0,.8)),x=0,y=6.45-.35*ou,sing=False,look=(-1.3,3.4,1.))
    hp=sum(.34*hop((t-x-.03)/.62) for x in bs); f=seq((b,lambda t: dict(armL=(92,10,1.),armR=(92,10,1.),face=dict(browh=1.35,open=.5,round=.6,lidu=1.1),head=(.25,-.05,0))),(b+21.0,lambda t: dict(shrug(t),face=dict(browh=1.1))),(b+21.95,lambda t: dict(armL=(92,10,1.),armR=(92,10,1.),face=dict(browh=1.35,open=.5,round=.6,lidu=1.1)),.1),(b+22.9,lambda t: dict(listen(t),face=dict(browh=1.))),(b+23.95,lambda t: dict(armL=(110,10,1.),armR=(110,10,1.),face=dict(browh=1.4,open=.6,round=.7,lidu=1.15)),.1)); pip(S,f,x=-1.35,y=3.35,yaw=.40,z=hp,look=(0,5.5,1.3) if not(b+21<t<b+21.9) else 'cam',hat=(0,.06*sin(t*9)*min(1,hp*6),.30*hp)); [S.burst(x,(dx,5.2,3.0),12,'puff',int(x)+k,.35,1.3,['e9d9bd'],.10,.0) for x in bs for k,dx in((0,-1.2),(1,1.2))]; [S.word('BOOM!',(1.0,4.2,1.35+.42*i),.30,x,x+1.7,stag=.02,k0=i,cols=[COL[(5,0,1)[i]]]) for i,x in enumerate(bs)]; return kw
EA=(.72,2.55)
def ele_h(S,t,b):
    S.begin('yard',t); S.rotor(); S.doors(door_a(t,b+25.83),door_a(t,b+25.88,1.9)); dark(S,8.8); sh=S.shake(b+26,.09)+S.shake(b+27,.05); kw=S.cam(V3(-.05,3.3,1.92)+sh,ln(t,b+25.5,b+31,5.0,4.3),fwd=ln(t,b+25.5,b+31,.8,1.9)); hitword(S,b,'elephant',(0,3.7,2.98),.70,maxw=5.6); k=sm(b+25.85,b+27.0,t); da=SIG['elephant']([b+27.35]); f=seq((b,lambda t: dict(march(t*2,.34),trunk=dict(out=.6))),(b+27.0,lambda t: dict(da(t),face=dict(open=.8,browh=1.3)),.2),(b+28.7,stomp)); a,p=ani(S,'elephant',f,x=EA[0]*k,y=6.8+(EA[1]-6.8)*k,face=JOY if t>b+28.7 else {})
    if b+27<t<b+29: tip=(a.BW[a.ix['trunk5']]@np.array([*a.B[a.ix['trunk5']]['e'],1.]))[:3]; [S.pt(tip+V3(-(.2+1.6*u)*cos(.5+.25*i),-.4*u,(.3+1.3*u)*sin(.7+.3*i)),.10+.10*u,3 if i%2 else 11,srgb(COL[i%6]),(1-u)*1.2,.3*sin(t*6+i)) for i in range(6) for u in [((t-b-27)*.9+i/6)%1.]]
    g=seq((b,lambda t: dict(armL=(92,10,1.),armR=(92,10,1.),face=dict(browh=1.35,open=.5,round=.6))),(b+25.95,SURP(b+26),.12),(b+27.6,lambda t: dict(head=(.3,-.16,.0),armL=(70,20,.8),armR=(70,20,.8),face=dict(open=.55,round=.4,browh=1.3))),(b+28.8,clap)); pip(S,g,x=-1.45,y=2.45,yaw=.45 if t<b+28.7 else .1,look=(.5,2.8,2.) if t<b+28.7 else 'cam',face=JOY if t>b+28.8 else {}); S.burst(b+26.0,(0,5.2,1.6),50,'star',81,1.6,2.5,size=.14); S.burst(b+26.0,(0,4.8,.1),20,'puff',82,1.2,1.4,['e9d9bd'],.16,.4); return kw
def ele_d(S,t,b):
    S.begin('yard',t); S.rotor(); S.doors(1.95,1.9); kw=S.cam((-.22,2.4,1.32),3.35,fwd=2.3,side=ln(t,b+31,b+35,.3,-.25)); ani(S,'elephant',stomp,x=EA[0],y=EA[1],yaw=-.08,face=JOY); pip(S,seq((b,upsway),(b+33,lambda t: jump(t,.26))),x=-1.12,y=2.1,yaw=.08,face=JOY); S.motes(26,4,((-3,3),(1,4),(.2,2.6)),(1.,.95,.75),.02,.5); return kw
for n,a in(('frog','frog'),('cat','cat'),('lion','lion'),('ele','elephant')): B=V[a]; [shot(B+x,B+y,globals()[f'{n}_{k}'],B) for x,y,k in((15.5,20,'k'),(20,25.5,'a'),(25.5,31,'h'),(31,35,'d'))]
# ================================================================ lines three and four: with a moo moo here
SETS=dict(cow='yard',pig='mud',sheep='meadow',frog='pond',cat='hay',lion='sun',elephant='yard'); CEN=dict(cow=(.0,2.4),pig=(-.10,.85),sheep=(0,1.9),frog=(0,.75),cat=(0,1.5),lion=(0,1.45),elephant=(0,2.4)); BIG=dict(cow=1.,pig=.92,sheep=.93,frog=.86,cat=.92,lion=1.06,elephant=1.42); ZZ=dict(pig=-.07)
def env(S,t,b,a):
    S.begin(SETS[a],t); S.rotor()
    if a in('cow','elephant'): S.doors(1.95,1.9); dark(S,8.8)
    elif a=='lion': leaves(S,t,0,1.)
    elif a=='cat': S.motes(46,5)
    if a not in('cat','cow','elephant'): S.butterflies(3,AN.index(a)+20)
def say_(S,b,a,k,p,h=.30,L=1.15,i=0,mw=1.45): S.word(SND[a]+'!',p,h*BIG[a]**.5,b+k-.04,b+k+L-.25,stag=.03,maxw=mw*BIG[a],k0=i*2+AN.index(a),cols=[COL[(i*2+AN.index(a))%6]],bob=.5,arc=.25)
def mooA(S,t,b,a):
    "close to the animal: with a moo moo here. Pip leans in from the side"
    env(S,t,b,a); cx,cy=CEN[a]; g=BIG[a]; ax=cx+.10*g; hz=1.10*g+ZZ.get(a,0); kw=S.cam((cx+.02,cy,hz*.93),ln(t,b+35,b+39.5,2.0,1.78)*g**.85,fwd=2.7,side=ln(t,b+35,b+39.5,-.2,.2)); dancer(S,b,a,t,ax,cy,z=ZZ.get(a,0),yaw=-.12,face=JOY)
    vz=.46*g if S.vert else 0.; say_(S,b,a,36,(ax-.94*g,cy-.45,hz+.20*g+vz),.28,i=0,mw=1.05); w_=a=='elephant' and not S.vert; say_(S,b,a,37,(ax+(.855 if w_ else .92)*g,cy-.45,hz+.12*g+vz),.28,i=1,mw=.92 if w_ else 1.05); u=back((t-b-37.7)/.6,1.6) if t>b+37.7 else 0.
    if u>.01: pip(S,lambda t: dict(roll=.30,head=(.25,0,-.10),armR=(100,40,1.),armL=(30,20,.8)),x=cx-1.95*g+.95*u*g**.6,y=cy-.35,z=0,face=dict(JOY,browh=1.1))
    return kw
MB=dict(cow=(.74,1.68),pig=(.45,1.64),sheep=(.66,1.64),cat=(.50,1.64),lion=(.80,1.72),elephant=(1.32,1.90),frog=(-1.55,1.30)); MB2=dict(frog=(1.64,1.42))       # where the sound words stand, clear of the heads
def mooB(S,t,b,a):
    "and a moo moo there: Pip copies the animal's move"
    env(S,t,b,a); cx,cy=CEN[a]; g=BIG[a]; hz=1.05*g; kw=S.cam((cx,cy,1.0*g**.7),ln(t,b+39.5,b+43.5,2.70,2.42)*g**.6,fwd=2.6,side=ln(t,b+39.5,b+43.5,.35,-.05)); d=.62+.28*(g-1)*1.6; dancer(S,b,a,t,cx-d,cy+.1,z=ZZ.get(a,0),yaw=.14,face=JOY); pip(S,SIG[a]([b+40,b+41]),x=cx+d+.05,y=cy-.15,z=0 if a!='pig' else -.05,yaw=-.14,face=JOY); V=S.vert; up=.26 if a=='elephant' else 0; x1,z1=(-.05,1.36*g**.8+.30*g+up) if V else MB[a]; x2,z2=(.20,1.74*g**.7+.30*g+up*.75) if V else MB2.get(a,(.20+.35*(g-1),1.74*g**.7+.04)); mw=1. if a=='frog' and not V else 1.45
    say_(S,b,a,40,(cx+x1,cy+.5,z1),.30,i=2,mw=mw); say_(S,b,a,41,(cx+x2,cy+.45,z2),.30,i=3,mw=mw); return kw
def inout(t,a,b,u=.80,v=.45): return popin((t-a)/u)*(1-sm(b,b+v,t)) if t>a else 0.
def mooC(S,t,b,a):
    "here a moo, there a moo: it turns up on one side and then on the other"
    env(S,t,b,a); cx,cy=CEN[a]; g=BIG[a]; W=2.35*g**.45; kw=S.cam((cx,cy,.98*g**.45),W,fwd=2.6); L=inout(t,b+44.38,b+45.80); R=inout(t,b+46.38,b+47.70); f=SIG[a]([b+45,b+47]); ed=W*16/18; [say_(S,b,a,k_,(cx+x_,cy+.35,1.55*g**.55+(.02 if a=='elephant' else .13)),.30,i=i_) for k_,x_,i_ in((45,-.08,4),(47,.08,5))]          # above Pip, where no head hides it
    hd=kf(t,(b+44.5,0.),(b+45.,-.75),(b+46.4,-.75),(b+46.95,.75),(b+48,.75)); sp=0.
    pv=lambda t: dict(head=(hd,-.03+.05*down(t),.05*sin(pi*t)),armL=(60 if hd<0 else 34,20,.8),armR=(60 if hd>0 else 34,20,.8),hip=(.04*sin(pi*t),0,-.02*down(t)),spine=(0,0,hd*.3),face=dict(browh=1.15 if abs(hd)>.6 and (t%2)<1.3 else .8,browt=.30*abs(hd),lidu=1.12))
    gust=lambda t,k: sm(k-.06,k+.22,t)*(1-sm(k+.55,k+1.0,t))
    pip(S,lay(lay(pv,mir(blown),lambda t: gust(t,b+45)),blown,lambda t: gust(t,b+47)) if a=='lion' else pv,x=cx,y=cy-.35,look=(cx+3*hd,cy-1.2,1.0) if abs(hd)>.3 else 'cam',face=JOY)
    for u,sd in((L,-1),(R,1)):
        if u<.01: continue
        if a=='pig': ani(S,a,f,x=cx+sd*1.15,y=cy+.15,z=-1.5+1.43*u,yaw=-.15*sd,face=JOY); splash(S,b+(44.65 if sd<0 else 46.65),(cx+sd*1.15,cy,.03),34,.9,60+sd)
        elif a=='sheep': ani(S,a,f,x=cx+sd*1.15,y=cy+.25,z=-1.55+1.55*u,yaw=-.15*sd,face=JOY); S.burst(b+(44.65 if sd<0 else 46.65),(cx+sd*1.15,cy,.1),14,'petal',60+sd,.8,1.3,['ffffff','8fd04a','5fb040'],.08)
        elif a=='frog': k=cl((t-(b+44.45 if sd<0 else b+46.45))/.55); ani(S,a,f,x=cx+sd*(2.9-1.80*k) if u>=0 and t<(b+45.85 if sd<0 else b+47.75) else cx+sd*(1.10+1.9*(1-u)),y=cy+.1,z=.75*hop(k),yaw=-.15*sd,face=JOY)
        elif a=='cat' and sd<0: ani(S,a,lambda t: dict(roll=pi+.10*sin(t*3),pivz=.7,armL=(150,20,1.),armR=(150,20,1.),head=(0,0,.1*sin(t*3))),x=cx-1.12,y=cy+.1,z=2.9-1.95*u,face=JOY)
        elif a=='elephant': ani(S,a,f,x=cx+sd*(3.6-1.75*u),y=cy+.5,yaw=-.45*sd,roll=.10*sd,face=JOY)
        else: ani(S,a,f,x=cx+sd*(2.75-1.62*u),y=cy+.1,yaw=-.22*sd,roll=.20*sd*(1 if u>.5 else .5),face=JOY)
    return kw
EV=dict(cow=((-2.35,2.9),(2.35,2.9),(1.30,1.3),(-1.35,1.25),(.0,4.3)),pig=((-1.35,.55),(1.35,.60),(-.75,1.75),(.85,1.80),(2.45,1.35)),sheep=((-2.25,2.6),(2.25,2.55),(1.25,1.0),(-1.30,1.0),(.15,3.5),(4.6,5.6)),frog=((-1.35,.35),(1.35,.40),(-2.35,1.0),(2.4,1.0),(.0,1.35)),cat=((-1.35,1.0),(1.35,1.0),(-2.4,1.9),(2.55,1.9),(.95,3.4,1.18)),lion=((-1.35,1.0),(1.35,1.0),(-2.25,2.3,.32),(2.45,2.3,.32),(.75,2.3,.25)),elephant=((-2.35,3.6),(2.35,3.6),(-1.55,1.4),(1.75,1.35)))
MD=dict(cow=((-1.12,1.75,2.13),(1.12,1.75,2.13)),cat=((-1.18,3.35,1.80),(-.90,3.35,2.32)),elephant=((-.04,2.3,2.13),(.04,2.3,2.65)))       # in the yard: in front of the open doors, and between the big heads
def mooD(S,t,b,a):
    "everywhere a moo moo: suddenly there are lots of them"
    env(S,t,b,a); cx,cy=CEN[a]; g=BIG[a]; kw=S.cam((cx,cy,1.18*g**.4),ln(t,b+48,b+52,3.7,3.35)*g**.42,fwd=ln(t,b+48,b+52,1.4,2.),side=ln(t,b+48,b+52,-.2,.2)); f=SIG[a]([b+50,b+51]); E=EV[a]
    for i,q in enumerate(E):
        t0=b+47.90+i*(.42 if len(E)<6 else .34); u=(t-t0)/.66
        if u<=0: continue
        z=q[2] if len(q)>2 else ZZ.get(a,0); zz=z-1.75*g*(1-popin(u)); ani(S,a,dl(f,.02*i),x=cx+q[0],y=cy-CEN[a][1]+q[1],z=zz,yaw=-.13*q[0],face=JOY,scale=1. if i<4 else .96); S.burst(t0+.05,(cx+q[0],q[1]-.25,z+.12),7,'mud' if a=='pig' else 'drop' if a=='frog' else 'star',90+i,.7,1.2,['5d3519','7a4a26'] if a=='pig' else ['cdf2f5','8fdbe6'] if a=='frog' else None,.07)
    pv=lambda t: dict(head=(.70*snap(sin(pi*(t-b-48)*.95)),-.02,.05*sin(pi*t)),armL=(80,20,.9),armR=(80,20,.9),spine=(0,0,.25*snap(sin(pi*(t-b-48)*.95))),face=dict(browh=1.35)); pip(S,seq((b,pv),(b+49.7,SIG[a]([b+50,b+51])) if a!='lion' else (b+49.8,lambda t: dict(armL=(120,40,.62),armR=(120,40,.62),head=(0,.05,.05*sin(t*40)),hip=(0,0,-.05),face=dict(happy=1.,open=.3)))),x=cx-.02,y=cy-.55 if a!='elephant' else cy-.9,face=JOY)
    for i,k in enumerate((50,51)): S.word(SND[a]+'!',MD[a][i] if a in MD and not S.vert else (cx+(-1.22,1.22)[i]*g**.4*(.12 if S.vert else 1),cy+1.9*g**.3,1.92*g**.62+(.54*i*g**.6 if S.vert else .30 if a=='lion' else 0)),.37 if a=='elephant' and not S.vert else .44,b+k-.04,b+52.2,stag=.03,maxw=2.0*g**.4,k0=i*3+AN.index(a),cols=[COL[(i*3+AN.index(a))%6]],arc=.25)
    if a=='elephant' and t>b+51.3:
        for i in range(90):
            v=(t-b-51.3)*Q*1.5-rnd('w',i)*.32
            if v>0: sd=-1 if i%2 else 1; S.pt((cx+sd*(1.15-1.15*v)+.18*(rnd('wx',i)-.5),cy-.9+.2*(rnd('wy',i)-.5),2.75+.9*v-3.9*v*v+.2*(rnd('wz',i)-.5)),.07+.05*rnd('ws',i),12,srgb('bfeaff'),.9)
    return kw
for a in AN: [shot(V[a]+x,V[a]+y,f,V[a],a) for x,y,f in((35,39.5,mooA),(39.5,43.5,mooB),(43.5,48,mooC),(48,52,mooD))]
# ================================================================ the party
P8=dict(elephant=(1.50,2.7),lion=(-1.32,2.55),cow=(-2.70,1.35),sheep=(2.85,1.30),pig=(-1.32,.60),cat=(1.42,.55),pip=(-.45,-.15),frog=(.55,-.10))
def party(S,f,who=None,face=JOY,dy=0.,**k):
    for n,(x,y) in P8.items():
        if who and n not in who: continue
        g=f.get(n) or f.get('*') if isinstance(f,dict) else f; (pip(S,g,x=x,y=y+dy,yaw=-.05*x,face=face,**k) if n=='pip' else ani(S,n,g,x=x,y=y+dy,z=.56 if n=='lion' and dy==0 else 0.,yaw=-.05*x,face=face,**k))      # the lion stands on something behind the pig, or nobody sees him
def eve(S,t,conf=True): S.begin('eve',t); S.doors(0,0); S.rotor(); S.motes(34,7,((-5,5),(-2,5),(.3,3.8)),(1.,.85,.35),.030,.9,1.); conf and S.rain(F-1,F+74,230,'conf',((-4.6,4.6),(-1.2,4.),(0,4.6)),.62,3)
def fA(S,t): eve(S,t); kw=S.cam((0,1.0,1.42),ln(t,F,F+4,4.9,4.4),fwd=ln(t,F,F+4,.2,1.4),side=ln(t,F,F+4,.35,0)); party(S,lambda t: clap(t)); return kw
def fB(S,t): eve(S,t); kw=S.cam((ln(t,F+4,F+8,-1.35,-.85),.9,1.16),2.9,fwd=2.3,side=-.2); party(S,lambda t: step(t,1.),('lion','cow','pig','pip','frog')); return kw
def fC(S,t): eve(S,t); kw=S.cam((0,1.1,1.75),ln(t,F+8,F+15,5.1,4.6),fwd=.9,side=ln(t,F+8,F+15,-.3,.3)); eio(S,F,(0,4.4,2.95),.84,arc=.35); party(S,seq((F,lambda t: jump(t,.24)),(F+12.4,upsway))); return kw
def fD(S,t): eve(S,t); x=ln(t,F+15,F+21.5,-1.5,1.7); kw=S.cam((x,.3,1.02),2.35,fwd=2.7,side=x*.12); party(S,dict(pip=lambda t: step(t,.8),cow=shake_,pig=clap,frog=lambda t: jump(t,.18),cat=disco,lion=clap,elephant=stomp,sheep=upsway)); return kw
def fE(S,t):
    eve(S,t); kw=S.cam((0,1.2,1.72),kf(t,(F+21.5,4.4),(F+22.3,5.1),(F+26,4.7)),fwd=1.); S.word('FRIENDS!',(0,4.4,2.92),.82,F+21.95,F+30.,stag=.07,maxw=6.0,arc=.35); party(S,seq((F,lambda t: dict(armL=(50,20,.8),armR=(50,20,.8),hip=(0,0,-.09*sm(F+21.3,F+21.9,t)))),(F+21.95,lambda t: jump(t,.34),.1),(F+23.95,upsway)))
    for sd in(-1,1): S.burst(F+22+(.1 if sd>0 else 0),(sd*3.4,.6,.6),60,'conf',70+sd,2.1,3.4,size=.11,up=1.5)
    return kw
def fF(S,t): eve(S,t); kw=S.cam((.0,1.0,1.30),ln(t,F+26,F+31,3.7,3.3),fwd=2.1,side=ln(t,F+26,F+31,.4,-.35),roll=.03*sin(pi*t)); party(S,twist); return kw
def star(S,t,b0,who,ks,x,y,H,f_others,snd,side=0.,others=None,z=1.05,zw=.84):
    "one of them in front, the others behind"
    eve(S,t); g=BIG[who]; kw=S.cam((x,y,z*g),H*g**.8,fwd=2.7,side=side); ani(S,who,SIG[who](ks),x=x,y=y,face=JOY); [S.word(snd+'!',(x+(-1 if i%2==0 else 1)*.94*g,y-.45,(zw+(.08 if zw>1 else -.07)*(i%2))*g),.28*g**.5,k-.04,k+.85,stag=.03,maxw=1.08*g,cols=[COL[(i*2+AN.index(who))%6]],arc=.25) for i,k in enumerate(ks)]; party(S,f_others,others,dy=1.2); return kw
def fG(S,t): return star(S,t,F+31,'cow',[F+32,F+33],0,-.3,2.0,clap,'MOO',ln(t,F+31,F+35.5,-.2,.2),('lion','pig','sheep','cat','elephant'),zw=1.24)
def fH(S,t): return star(S,t,F+35.5,'pig',[F+36,F+37],0,-.3,1.9,clap,'OINK',ln(t,F+35.5,F+40,.2,-.2),('lion','cow','sheep','cat','elephant'))
def fI(S,t): return star(S,t,F+40,'sheep',[F+41],-.1,-.3,1.95,clap,'BAA',.1,('lion','cow','cat','elephant'))
def fJ(S,t): return star(S,t,F+42,'frog',[F+43],.1,-.3,1.95,clap,'RIBBIT',-.1,('lion','cow','pig','elephant'),1.0)
def fK(S,t):
    eve(S,t); kw=S.cam((0,.6,1.10),ln(t,F+44,F+47.7,3.3,2.9),fwd=2.); f=SIG['cat']([F+46,F+47])
    for i,(x,y) in enumerate(((0,-.4),(-1.25,.3),(1.25,.3),(-2.3,1.2),(2.3,1.2))):
        u=(t-F-43.90-i*.38)/.66
        if u>0: ani(S,'cat',dl(f,.02*i),x=x,y=y,z=-1.7*(1-popin(u)),yaw=-.1*x,face=JOY); S.burst(F+44+i*.38,(x,y-.2,.1),7,'star',60+i,.7,1.2)
    [S.word('MEOW!',(x,1.9,1.95),.40,F+k-.04,F+k+1.2,stag=.03,maxw=2.0,cols=[COL[c]],arc=.25) for k,x,c in((46,-1.05,4),(47,1.05,1))]; return kw
def fL(S,t):
    k=F+48; eve(S,t); sk=.05*sm(k-.05,k+.05,t)*(1-sm(k+1.2,k+1.6,t)); g=1.06; kw=S.cam(V3(.15+sk*sin(t*47),-.2,1.10*g+sk*sin(t*59)),kf(t,(k-.3,2.3),(k+.15,1.62),(k+2,1.75)),fwd=2.7); ani(S,'lion',lay(lambda t: growl(.2),lambda t: dict(growl(1.),face=dict(open=1.15,smile=.6,browh=.3,browt=-.35,wide=1.12)),sm(k-.12,k+.05,t)*(1-sm(k+1.3,k+1.8,t))),x=.15,y=-.3); S.word('ROAR!',(.15,-1.05,.485),.262,k-.04,k+1.7,stag=.03,maxw=1.9,k0=1,arc=.25); windy(S,t,k,k+1.5,(-.1,-.9,1.25),75,50); party(S,lay(idle,blown,lambda t: sm(k-.06,k+.24,t)*(1-sm(k+1.35,k+1.85,t))),('cow','pig','sheep','cat'),dy=1.4); return kw
def fM(S,t):
    k=F+50; eve(S,t); g=1.42; kw=S.cam((0,.4,1.55),kf(t,(k-.3,3.5),(k+.15,2.7),(k+2,2.85)),fwd=2.4); a,p=ani(S,'elephant',SIG['elephant']([k+.1,k+.8]),x=.1,y=.3,face=dict(JOY)); S.word('TOOT!',(-1.37,-.45,2.02),.36,k-.04,k+1.7,stag=.03,maxw=1.5,k0=3,arc=.35); tip=(a.BW[a.ix['trunk5']]@np.array([*a.B[a.ix['trunk5']]['e'],1.]))[:3]; [S.pt(tip+V3((.2+1.5*u)*cos(1.2+.35*i),-.3*u,(.3+1.2*u)*sin(1.2+.35*i)),.11+.10*u,3 if i%2 else 11,srgb(COL[i%6]),(1-u)*1.2*sm(k,k+.2,t),.3*sin(t*6+i)) for i in range(6) for u in [((t-k)*.9+i/6)%1.]]; party(S,idle,('cow','lion','sheep','cat'),dy=1.6); return kw
def kick(t):
    k=int(math.floor(t))%2; p=t%1; h=hop(cl((p-.05)/.9)); s=1 if k else -1; d=down(t); r=dict(hip=(-.03*s*h,0,-.03*d),hiprot=(-.05*h,0,0),spine=(-.04*h,0,0),head=(0,-.03,.07*s*h),armL=(96,-4,1.0),armR=(96,-4,1.0),sq=1-.03*d); r['footR' if s>0 else 'footL']=(0,-.30*h,.26*h,-1.0*h); return r
def fN(S,t):
    eve(S,t); kw=S.cam((0,1.0,1.36),ln(t,F+52,F+60,4.6,4.1),fwd=ln(t,F+52,F+60,.9,1.9),side=ln(t,F+52,F+60,-.35,.35)); [S.prop(f'balloon{i}',T((x,3.6+.3*(i%2),1.9+.12*sin(t*.9+i)+.3*(i%3)))@M3(np.eye(3)*1.1)) for i,x in enumerate((-3.6,-2.9,2.8,3.5))]; party(S,seq((F,kick),(F+56,clap))); return kw
def fO(S,t): eve(S,t); kw=S.cam((0,1.1,1.78),ln(t,F+60,F+64,5.1,4.7),fwd=.9,side=ln(t,F+60,F+64,.3,-.1)); S.word('EIEIO',(0,4.4,2.95),.84,0,None,beats=[F+60+i for i in range(5)],gap=.10,arc=.35); party(S,lambda t: jump(t,.26)); return kw
def fP(S,t):
    eve(S,t); S.rain(F+63.6,F+69,260,'conf',((-4.6,4.6),(-1.4,3.6),(0,5.0)),1.1,9,.10); kw=S.cam((0,1.1,kf(t,(F+64,1.60),(F+71,1.85))),kf(t,(F+64,4.0),(F+71,5.0)),fwd=kf(t,(F+64,1.8),(F+71,.5))); sc=1+.10*sin(pi*t)*(1-sm(F+70,F+71,t)); S.word('EIEI',(-1.0,4.4,2.86),.84,F,None,gap=.10,arc=.10); S.word('O',(1.72,4.4,2.62),1.36*sc*kf(t,(F+64,.80),(F+66,1.)),F+63.9,None,k0=4,bob=1.)
    for i in range(12): u=max(0.,(t-F-64-.25*i)*Q); S.prop(f'balloon{i%6}',T((-4.2+8.4*rnd('bx',i),2.2+2.2*rnd('by',i),-.6+1.15*u+.05*sin(t+i)))@M3(np.eye(3)*1.15)) if u>0 and u<5 else None
    [S.burst(F+64+x,(sx,1.6,.5),50,'conf',80+i,2.1,4.,size=.11,up=1.5) for i,(x,sx) in enumerate(((0,-3.3),(.1,3.3),(3.5,3.2),(4.6,-3.2)))]; hold=lambda t: dict(armL=(140+4*sin(tau*t),8,1.12),armR=(140-4*sin(tau*t),8,1.12),head=(0,-.12,0),hip=(0,0,-.012*down(t)),sq=1.02); po=lambda t: dict(armL=(150,6,1.15),armR=(150,6,1.15),head=(0,-.08,0),z=.0,sq=land(t,F+71,.16),face=dict(open=.75,happy=0.,browh=1.2,smile=1.15)); party(S,seq((F,upsway),(F+66,hold),(F+70.1,lambda t: dict(hip=(0,0,-.10),armL=(40,30,.8),armR=(40,30,.8))),(F+70.70,po,.36))); return kw
for a,b,f in((0,4,fA),(4,8,fB),(8,15,fC),(15,21.5,fD),(21.5,26,fE),(26,31,fF),(31,35.5,fG),(35.5,39.9,fH),(39.9,42,fI),(42,44,fJ),(44,47.7,fK),(47.7,49.75,fL),(49.75,52,fM),(52,60,fN),(60,63.9,fO),(63.9,72,fP)): shot(F+a,F+b,f)
# ================================================================ good bye
def oA(S,t):
    eve(S,t); kw=S.cam((0,-.2,1.0),2.75,fwd=2.6)
    for n,x,y,k in(('cow',-1.75,.3,0),('cat',1.70,.3,1),('sheep',-.95,-.35,1.5),('frog',.98,-.40,2),('pig',.02,.15,3)): u=(t-O-k+.24)/.80; u>0 and ani(S,n,seq((0,lambda t: dict(armL=(120,10,1.),armR=(120,10,1.),head=(0,-.06,0),face=dict(open=.7,browh=1.2))),(O+k+.7,idle)),x=x,y=y,z=-1.75*(1-popin(u)),yaw=-.1*x,face=JOY)
    return kw
def oB(S,t):
    eve(S,t); ks=[O+5,O+6]; q=pulse(t,ks,.16,.26); u=back((t-O-4.05)/.55,1.4) if t>O+4.05 else 0.; party(S,idle,('cow','lion','sheep','cat','elephant','pig','frog'),dy=2.2); sh=sum((S.shake(k,.012,2.) for k in ks),V3(0,0,0)); kw=S.cam(V3(.04,-2.4,.93)+sh,1.42,fwd=2.4,dof=2.); ap,_=pip(S,seq((0,lambda t: dict(armR=lerp((128,62,.95),(118,84,1.75),q),armL=(30,16,.8),spine=(.10+.06*q,-.08,0),head=(-.12,-.05+.06*q,-.10),face=dict(browh=.95,open=.25 if t<O+6.4 else .0))),(O+6.75,laugh)),x=-.05,y=-2.4,z=-1.6*(1-u),look=S.C if False else 'cam',face=JOY)
    for i,k in enumerate(ks): v=(t-k)*Q; 0<v<.45 and [S.pt(grip(ap,'R')+V3(0,-.12,.02),.08+(.40+.22*j)*v,10,(1,1,1),.8*(1-v/.45)) for j in range(2)]
    S.word('KNOCK!',(-.80,-2.62,.60),.24,O+4.96,O+7.7,stag=.015,cols=[COL[0]],maxw=.70,yaw=.10); S.word('KNOCK!',(.84,-2.62,.60),.24,O+5.96,O+7.9,stag=.015,cols=[COL[2]],maxw=.70,yaw=-.10); return kw
def oC(S,t):
    eve(S,t); kw=S.cam((0,.9,1.30),ln(t,O+8,O+16,4.3,4.0),fwd=ln(t,O+8,O+16,1.4,1.9)); fs={n:dl((lambda s: lambda t: dict(wave(t,s),z=.0))('R' if i%2 else 'L'),.07*i) for i,n in enumerate(P8)}; fs['pip']=seq((0,lambda t: wave(t,'R')),(O+13.7,lambda t: dict(armR=(150,40,.62),armL=(44,14,.74),head=(0,-.03,.14),face=dict(blinkR=1.,smile=1.2,browh=.9))),(O+14.6,lambda t: wave(t*1.5,'R'))); party(S,fs); r=kf(t,(O+12.2,1.25),(O+13.5,.20),(O+14.45,.20),(O+14.75,.26),(O+15.35,0.)); x=P8['pip']; kw['iris']=None if t<O+12.2 else 'pip'; kw['_ir']=(r,(x[0],x[1],.98)); return kw
shot(O,O+4.05,oA); shot(O+4.05,O+8,oB); shot(O+8,O+16.01,oC)
def finish(S,kw):
    "numbers that need the camera: the closing circle"
    kw=dict(kw); ir=kw.pop('_ir',None)
    if kw.get('iris')=='pip':
        from rend import persp,lookat
        c=kw['cam']; q=persp(c['fov'],S.e.W/S.e.H,.5,1200.)@lookat(c['pos'],c['look'])@np.array([*ir[1],1.]); kw['iris']=(q[0]/q[3]*.5+.5,q[1]/q[3]*.5+.5,ir[0],1.)
    return kw
# upright pictures: (how much higher, middle, own x, how close the actors stand) for shots that need it
VK=dict(pig_k=(1.55,.235,-2.05,.74),pig_a=(1.75,.235,-1.0,.70),pig_h=(1.45,.235,-.78,.66),pig_d=(1.75,.235,-.93,.74))
SHOTS.sort(key=lambda s:s[0])
if __name__=='__main__':
    e=0.
    for a,b,f,q in SHOTS: abs(a-e)>1e-6 and print('glapp/overlapp',e,a,f.__name__); e=b
    print(len(SHOTS),'tagningar, slut',e,'slag')
