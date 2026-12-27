"""The stage: actors with lips, blinks and floppy ears, moving props, particles and cameras. scenes.py directs, this file does the work."""
import os,math,pickle,numpy as np
from actor import *; from rend import Engine,ROOT; from moves import *; import song,story,lips
from song import Q; OFF=.02
def V3(*a): return np.array(a,float)
def subdiv(v,f,L):
    "splits long edges, so that light and shadow can vary across big flat boards"
    for _ in range(14):
        e=np.stack([np.linalg.norm(v[f[:,(k+1)%3],:3]-v[f[:,k],:3],axis=1) for k in range(3)],1); k=e.argmax(1); b=e.max(1)>L
        if not b.any(): break
        a0,a1,a2=[f[np.arange(len(f)),(k+q)%3] for q in range(3)]; A,B,C=a0[b],a1[b],a2[b]; m=len(v)+np.arange(b.sum()); v=np.vstack([v,(v[A]+v[B])/2]); f=np.vstack([f[~b],np.stack([A,m,C],1),np.stack([m,B,C],1)])
    return v.astype('f4'),f.astype('i4')
COL=['f0453a','ffc928','3fa7f0','5cc24a','ff7ab8','a66bff']; BARN=(5.6,.92); LONG=dict(doorL=.22,doorR=.22,uke=.10,drum=.12,rotor=.35)
class Stage:
    def __init__(s,W=1920,H=1080,SS=1.5,shells=10,low=None):
        s.e=Engine(W,H,SS,shells); s.e.atlas(ROOT+'/../pip-video/sprites.png'); s.A={}; s.low=low; s.pr={}
        for n,L in pickle.load(open(ROOT+'/mesh/props.pkl','rb')).items():
            s.pr[n]=[]
            for i,(mat,v,f) in enumerate(L): v,f=subdiv(v,f,LONG.get(n,.3)); s.e.add(f'p/{n}/{i}',dict(v=v,f=f)); s.pr[n].append((f'p/{n}/{i}',mat))
        s.lt=pickle.load(open(ROOT+'/mesh/letters.pkl','rb')); [s.e.add(f'L/{c}/{k}',g[k]) for c,g in s.lt.items() for k in'ab']; s.suf=os.environ.get('SUF',''); lips.mouth('lead',0.)
        s.t=0.; s.asp=W/H; s.vert=H>W; s.vk=s.vk0=(1.75,.235,None,.74); s.vc=None; s.tx=0.       # upright pictures (Shorts): how much higher, how far up the middle lies, own x, how close the actors stand
    def actor(s,n,low=True):
        k=(n,low)
        if k not in s.A: s.A[k]=Actor(s.e,n,low=low)
        return s.A[k]
    def begin(s,setn,t): s.e.load(setn,s.suf); s.e.begin(); s.t=t; s.T=t*Q; s.cam_=s.e.S['cam']; s.set=setn; s.C=np.array(s.cam_['pos'],float)
    # ---- props and particles
    def prop(s,n,M=None,shadow=True,col=None,ao=None):
        for i,(k,m) in enumerate(s.pr[n]): s.e.draw(k,m,np.eye(4) if M is None else M,shadow,oc=ao,col=col.get(i) if isinstance(col,dict) else col)
    def ball(s,p,r,c,mat='gloss',R=None,shadow=True): M=T(p)@(np.eye(4) if R is None else M3(R))@M3(np.diag(np.broadcast_to(np.array(r,float),3))); s.e.draw('ball',mat,M,shadow,col=srgb(c) if isinstance(c,str) else c)
    def doors(s,aL,aR):
        z0=-.02; M=T((0,BARN[0],z0))@M3(np.eye(3)*BARN[1])
        for n,sd,a in(('doorL',-1,aL),('doorR',1,aR)): h=V3(sd*1.80,-.10,.04); s.prop(n,M@T(h)@M3(rz(sd*a))@T(-h))
    def pt(s,p,size,spr=0,col=(1,1,1),a=1.,rot=0.,flip=1.,add=0.): s.e.particle(p,size,rot,flip,spr,(*col,a),add)
    def burst(s,t0,p,n=26,kind='star',seed=0,v=1.,life=1.6,cols=None,size=.10,up=1.):
        "things that fly out from a point at beat t0; life in beats"
        u=(s.t-t0)*Q; L=life*Q
        if u<0 or u>L*1.3: return
        cols=cols or ['ffd23c','ff6f9f','6fd0ff','a6e35a','ffffff','ff9a3c']
        for i in range(n):
            a=tau*rnd('a',seed,i); e=.25+1.1*rnd('e',seed,i); sp=v*(1.7+2.2*rnd('v',seed,i)); d=V3(cos(a)*cos(e),sin(a)*cos(e)*.6-.25,sin(e)*up); k=2.6; l=L*(.65+.6*rnd('l',seed,i))
            if u>l: continue
            q=np.array(p)+d*sp*(1-math.exp(-k*u))/k+V3(0,0,-1.6*u*u*(1.6 if kind in('mud','drop') else .7)); al=min(1,(l-u)/(.35*l)); c=srgb(cols[int(rnd('c',seed,i)*len(cols))]); r=tau*rnd('r',seed,i)+u*(4*rnd('w',seed,i)-2); sz=size*(.6+.9*rnd('s',seed,i))
            if kind in('mud','drop'):                       # real little balls, stretched along their way
                if q[2]<p[2]-.16: continue
                vv=d*sp*math.exp(-k*u)+V3(0,0,-5.1*u); n_=np.linalg.norm(vv)+1e-6; st=1+min(.9,.28*n_); g=sz*.60*min(1,al*1.6); s.e.draw('drp','gloss',T(q)@M3(arc(np.array([0,0,1.]),vv))@M3(np.diag([g/st**.5,g/st**.5,g*st])),False,col=c); continue
            spr=dict(star=1,heart=2,mud=8,drop=12,leaf=9,petal=9,straw=9,conf=7,puff=6,spark=5,note=3 if i%2 else 11)[kind]; fl=1. if kind not in('conf','petal','leaf','straw') else (.25+.75*abs(cos(u*9+i)))*(.35 if kind=='straw' else 1.)
            g=sz*(1 if kind!='puff' else 1+1.4*u/l); q[2]=max(q[2],g*.72) if kind=='puff' else q[2]; s.pt(q,g,spr,c*(1.15 if kind in('star','spark') else 1.),al*(.70 if kind=='puff' else 1),r,fl)
    def rain(s,t0,t1,n=150,kind='conf',box=((-5,5),(-1,4),(0,5)),v=.75,seed=0,size=.085,cols=None):
        "falling confetti"
        cols=cols or ['f0453a','ffc928','3fa7f0','5cc24a','ff7ab8','a66bff']
        for i in range(n):
            b=t0+(t1-t0)*rnd('b',seed,i)-0.; u=(s.t-b)*Q; H=box[2][1]
            if u<0: continue
            z=H-v*u*(.7+.6*rnd('v',seed,i))
            if z<.03: z=.03
            x=box[0][0]+(box[0][1]-box[0][0])*rnd('x',seed,i)+.18*sin(u*2.2+i); y=box[1][0]+(box[1][1]-box[1][0])*rnd('y',seed,i); g=z<=.03; c=srgb(cols[i%len(cols)]); s.pt((x,y,z),size*(.7+.6*rnd('s',seed,i)),7 if kind=='conf' else 9,c,1.,rnd('r',seed,i)*tau+(0 if g else u*2),.3+.7*abs(cos(u*7+i)) if not g else .5)
    def notes(s,p,t0,n=5,seed=0,every=.5):
        for i in range(n):
            b=t0+i*every; u=(s.t-b)*Q
            if 0<u<1.5: c=srgb(['ff5a8a','ffb52e','3fa7f0','5cc24a','a66bff'][(i+seed)%5]); s.pt(np.array(p)+V3(.35*(rnd(seed,i)-.5)+.12*sin(u*4+i),-.1,.62*u),.13*back(u/.25),3 if i%2 else 11,c,cl((1.5-u)/.4),.25*sin(u*5+i))
    def word(s,text,p,h,t0,t1=None,cols=COL,stag=.11,beats=None,maxw=None,arc=0.,yaw=0.,tilt=0.,drop=0.,bob=1.,gap=.02,shadow=True,k0=0,grow=1.):
        "fat 3D letters. p: middle of the base line, h: height of a capital. They pop up one after another from beat t0 (or on the given beats) and shrink away at t1"
        W=[(s.lt[c]['w']*.66+.066 if c!=' ' else .20)+gap for c in text]; tot=sum(W); sz=h/.40
        if maxw: sz=min(sz,maxw/tot)
        if s.vert and s.vc:                                      # keep the word inside the narrow picture
            c_,f_,r_,w_=s.vc; r_=np.cross(f_,[0,0,1.]); r_/=np.linalg.norm(r_); p=np.array(p,float); a_=w_*((p-c_)@f_); sz=min(sz,1.80*a_/tot); l=(p-c_)@r_; m_=max(0.,.95*a_-tot*sz/2); p=p+r_*(cl(l,-m_,m_)-l)
        x=-tot/2; j=k0
        for i,c in enumerate(text):
            cx=x+W[i]/2; x+=W[i]
            if c==' ': continue
            ti=beats[i] if beats else t0+i*stag; u=s.t-ti; col=cols[j%len(cols)]; j+=1
            if u<0: continue
            k=back(u/.50,2.4) if drop==0 else 1.
            if t1 is not None: k*=1-sm(0,1,(s.t-t1-i*.03)/.35)
            if k<=.01: continue
            q=cx/(tot/2+1e-6); f=u/.55 if drop else 1.; fall=drop*(1-min(f,1.)**2) if f<1 else drop*.16*hop((u-.55)/.40) if u<.95 else 0.
            sq=1+.22*wob(u if not drop else u-.55,1.5,4.2); r=-q*arc*.55+.05*sin(pi*(s.t+i*.5))*bob+.10*wob(u,1.1,3.)*(1 if i%2 else -1); z=arc*sz*(1-q*q)*.42+(.030*sin(pi*s.t+i*.9)*bob)*sz+fall; sc=sz*k*grow
            M=T(np.array(p,float)+rz(yaw)@V3(cx*sz,0,z))@M3(rz(yaw)@rx(tilt)@ry(r))@M3(np.diag([sc/math.sqrt(sq),sc,sc*sq])); s.e.draw(f'L/{c}/a','gloss',M,shadow,col=srgb(col)); s.e.draw(f'L/{c}/b','gloss',M,False,col=(.96,.95,.93))
    def butterflies(s,n=3,seed=0,box=None,dy=0.,cols=('ff7ab8','ffc928','6fc0ff','ffffff')):
        y0=dict(mud=1.7,pond=1.6,meadow=2.9,sun=2.7,farm=2.2).get(s.set,2.8)+dy          # dy: further back, when somebody stands far away from the camera
        for i in range(n):
            sd=(-1)**(i+seed); box_=box or ((1.5*sd,3.6*sd),(y0-.6,y0+.9),(.55,1.35))       # always behind the actors
            a=[rnd('bf',seed,i,k) for k in range(6)]; T_=s.T; X=[(b[0]+b[1])/2+(b[1]-b[0])/2*(.75*sin(T_*(.32+.22*a[k])+a[k]*tau+k)+.25*sin(T_*(.9+.4*a[k+1])+k*2)) for k,b in enumerate(box_)]; d=.75*(.32+.22*a[0])*cos(T_*(.32+.22*a[0])+a[0]*tau)*sd; yaw=.75*math.tanh(d*9); w=.62*sin(T_*17+i*2)+.42; c=srgb(cols[(i+seed)%len(cols)]); X[2]+=.05*sin(T_*17+i*2+1.2); G=T(X)@M3(rz(yaw)@rx(1.0))@M3(np.eye(3)*1.6)
            s.e.draw('ball','matte',G@M3(np.diag([.010,.050,.010])),False,col=(.06,.04,.05))
            for sd in(-1,1): Mw=G@M3(ry(-sd*w)); s.e.draw('ball','matte',Mw@T((sd*.052,-.022,0))@M3(rz(sd*.5)@np.diag([.055,.040,.004])),False,col=c*1.25); s.e.draw('ball','matte',Mw@T((sd*.040,.030,0))@M3(rz(-sd*.5)@np.diag([.040,.030,.004])),False,col=c*.95+.12); s.e.draw('ball','matte',Mw@T((sd*.060,-.030,.004))@M3(np.diag([.018,.014,.003])),False,col=np.clip(c*.5+.6,0,1.3))
    def motes(s,n=40,seed=3,box=((-4,4),(-1,4),(.2,3.6)),col=(1.,.9,.6),size=.022,a=.7,glow=1.,rise=.05):
        "dust, pollen or fireflies that drift about"
        for i in range(n):
            r=[rnd('mo',seed,i,k) for k in range(5)]; q=[b[0]+(b[1]-b[0])*r[k] for k,b in enumerate(box)]; q[0]+=.35*sin(s.T*.4*(.5+r[3])+r[0]*9); q[2]=box[2][0]+((q[2]-box[2][0]+s.T*rise*(.5+r[4]))%(box[2][1]-box[2][0])); s.pt(q,size*(.6+.8*r[4]),0,col,a*(.45+.55*sin(s.T*(1.2+2*r[3])+r[1]*9)**2),add=glow)
    def shake(s,t0,amp=.05,d=3.5):
        u=(s.t-t0)*Q; return V3(0,0,0) if u<0 else V3(sin(u*61)*.8,0,sin(u*73+1))*amp*math.exp(-d*u*2)
    # ---- actors
    def singing(s,who,t):
        "which mouth curve somebody follows right now: the own part first, then the choir lines"
        T_=t*Q
        if who!='pip' and who in (lips._L or {}) and lips.mouth(who,T_)[0]>.03: return who
        if who=='pip': return 'lead'
        F=story.F
        if t>=F-1: return 'lead' if t<song.OUT*4 else ('lead' if t>song.OUT*4+7.9 else None)
        b=(t-song.T0*4)%(song.VB*4)
        return 'lead' if t>=song.T0*4 and (7.9<b<13.4 or 27.9<b<34 or 47.9<b<52) else None
    def perf(s,n,fn,x=0.,y=0.,yaw=0.,z=0.,sing='auto',look='cam',face=None,low=True,hat=None,scale=1.,spring=1.,sway=1.,draw=True,bodyx=1.,**kw):
        "fn: pose, or function of the beat. x, y, yaw place the actor."
        if s.vert: x=s.tx+(x-s.tx)*s.vk[3]
        a=s.actor(n,low); t=s.t; f=fn if callable(fn) else (lambda _t:fn); p=f(t); p={**p,**kw}
        px,py,pyaw=x+p.get('x',0)*bodyx,y+p.get('y',0),yaw+p.get('yaw',0); p['x'],p['y'],p['yaw']=px,py,pyaw; p['z']=z+p.get('z',0); p['scale']=scale*p.get('scale',1.)
        if hat is not None: p['hat']=hat
        F={**FD,**(face or {}),**(p.get('face') or {})}; T_=s.T; head=p.get('head',(0,0,0)); hr=p.get('hiprot',(0,0,0)); sp=p.get('spine',(0,0,0)); k=a.scale*p['scale']
        # ---- lips
        w=s.singing(n,t) if sing=='auto' else sing
        if w:
            o,wd,r=lips.mouth(w,T_)
            if o>.03 or F['open']<.05: g=1.05; F['open']=max(o*g,F['open']*.0 if o>.03 else F['open']); F['wide']=wd; F['round']=r; F['browh']=F['browh']+.35*o*(r*.6+.4)
        # ---- eyes: look at the camera (or at a point) as far as they can turn
        hz_=a.C['q']['Hz']*k+p['z']; L=s.look_ if look=='cam' else look
        if L is not None:
            d=np.array(L,float)-V3(px,py,hz_); ps=pyaw+hr[2]+sp[2]+head[0]; ya=math.atan2(d[0],-d[1])-ps; ya=(ya+pi)%tau-pi; pt_=math.atan2(d[2],math.hypot(d[0],d[1]))+hr[0]+sp[0]+head[1]; sc=saccade(n,T_,.5 if look=='cam' else .3); q=F['look']; F['look']=(cl(ya,-.46,.46)+q[0]+sc[0],cl(pt_,-.30,.30)+q[1]+sc[1])
        bl=blinks(n,T_);
        bl*=1-sm(1.0,1.25,F['browh'])
        if F['happy']<.3: F['blinkL']=max(F['blinkL'],bl); F['blinkR']=max(F['blinkR'],bl)
        p['face']=F
        # ---- floppy parts follow a little late
        dz=dr=dy=dp=0.
        if spring>0:
            W=[(i*.045,math.exp(-5.2*i*.045)*sin(15.5*i*.045)) for i in range(1,11)]; S=sum(w for _,w in W); g=lambda p:(p.get('z',0)+(p.get('hip',(0,0,0))[2])*k*1.6,p.get('hiprot',(0,0,0))[1]+p.get('spine',(0,0,0))[1]+(p.get('head',(0,0,0))[2] if len(p.get('head',()))>2 else 0),p.get('yaw',0)+p.get('hiprot',(0,0,0))[2]*.6+p.get('spine',(0,0,0))[2]*.6+p.get('head',(0,0,0))[0],p.get('hiprot',(0,0,0))[0]+p.get('spine',(0,0,0))[0]+p.get('head',(0,0,0))[1]); c0=g(f(t)); c=np.zeros(4)
            for tt,w in W: d=np.array(g(f(t-tt/Q)))-c0; d[2]=wrap(d[2]); c+=d*(w/S)          # a finished spin is no turn
            dz,dr,dy,dp=c*spring
        R=dict(p.get('R') or {}); s2=sin(pi*t-.9)*sway; e1,e2=cl(dz*3.2,-.75,.75),cl(dr*1.1,-.6,.6); J=lambda n_,r:R.__setitem__(n_,tuple(a+b for a,b in zip(R.get(n_,(0,0,0)),r)))
        if n in('cow','sheep'): J('earL',(e1+e2,-dy*.6,0)); J('earR',(-e1+e2,-dy*.6,0)); J('tipL',(e1*.9+e2*.6,0,0)); J('tipR',(-e1*.9+e2*.6,0,0))
        elif n in('pig','cat','lion'): J('earL',(e2+e1*.35,dp*.8+dz*1.2,0)); J('earR',(e2-e1*.35,dp*.8+dz*1.2,0)); J('tipL',(e2*1.1+e1*.3,dp*1.1-dz*2.6,0)); J('tipR',(e2*1.1-e1*.3,dp*1.1-dz*2.6,0))
        elif n=='elephant': fl=.10*sin(pi*t)*sway; J('earL',(e1*.4,0,-fl-.35*abs(dz)-dy*.5)); J('earR',(-e1*.4,0,fl+.35*abs(dz)-dy*.5)); J('tipL',(e1*.6,0,-fl*1.4-dy*.5)); J('tipR',(-e1*.6,0,fl*1.4-dy*.5))
        if n in('cow','cat','lion','elephant'):
            m=5 if n=='cat' else 4 if n=='lion' else 3
            for i in range(m): c=sin(pi*t-.55*i)*sway; J(f'tail{i}',(0,0,(.13+.03*i)*c+cl(dy,-.5,.5)*.5) if n!='cat' else (.10*c+e2*.4,0,(.16+.05*i)*c+cl(dy,-.5,.5)*.5))
        if n=='elephant':
            tk=p.get('trunk'); D=dict(rest=((-.50,.0),(-.42,.05),(-.05,.05),(-.05,.0),(-.42,-.1),(-.62,-.1)),up=((-.12,-.95),(-.08,-.62),(-.04,-.42),(0,-.34),(0,-.30),(0,-.24)),out=((0,-.85),(0,-.42),(0,-.10),(0,.05),(0,.1),(0,.1)),curl=((-.35,-.55),(-.3,-.45),(-.1,-.5),(0,-.6),(0,-.7),(0,-.7)),side=((.55,-.2),(.42,-.1),(.1,-.1),(.05,-.1),(.42,-.1),(.62,-.1)),down=((0,.10),(0,.05),(0,0),(0,-.05),(0,-.15),(0,-.2))); a0=D['rest']
            for q,w_ in (tk or {}).items(): a0=[tuple(u+(v-u)*w_ for u,v in zip(A,B)) for A,B in zip(a0,D[q])]
            for i,(q,w_) in enumerate(a0): c=.05*(1+.35*i)*sin(pi*t-.5*i)*sway; J(f'trunk{i}',(q+c+cl(dr,-.5,.5)*.35+cl(dy,-.5,.5)*.3,w_+.03*sin(tau*t-.6*i)*sway-cl(dz,-.2,.2)*.8,0))
        p['R']=R
        if n=='pip': p['tuft']=(cl(e2*1.2+dy*.4,-.6,.6),cl(dp*1.2-dz*2.4,-.6,.6))
        if n=='cow': p['bell']=(cl(dr*1.6+.10*sin(pi*t),-.6,.6),cl(dp*1.2+dz*1.5,-.5,.5))
        if n=='pig': p['ctail']=(cl(.25*sin(tau*t)*sway+e2,-.6,.6),0); p.setdefault('nose',(0,cl(dz*1.2,-.15,.15)))
        if draw: a.draw(s.e,p,hat=True)
        return a,p
    def hold_uke(s,p,a,t):
        "both hands on the instrument: hand targets in the body's own space, and the matrix that places it"
        u=sin(pi*t*2); return {**p,'inchest':True,'handL':(-.20,-.42,.52+.045*u),'handR':(.335,-.41,.640),'ikL':1.,'ikR':1.,'elbowL':(-.9,.25,-.5),'elbowR':(.9,.2,-.6),'armL':(40,40,.8),'armR':(40,40,.8)}
    def ukulele(s,a):
        "drawn on the chest of an actor that has just been drawn"
        B=a.BW[a.ix['chest']]; M=B@T((-.06,-.372,.545))@M3(ry(-.26)@rx(.10))@M3(np.eye(3)*1.02); s.prop('uke',M)
    # ---- camera
    def cam(s,tgt,H,fwd=0.,side=0.,up=0.,roll=0.,dof=None,foc=None):
        "looks at tgt with a picture that is H metres high there; fwd, side and up move the camera from the place it was painted from"
        c=s.cam_; p=np.array(c['pos'],float); f=np.array(c['look'],float)-p; f[2]=0; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1.]); pos=p+f*fwd+r*side+V3(0,0,up); H0=H; tgt=np.array(tgt,float)
        if s.vert: k_,m_,x_,_=s.vk; s.tx=float(tgt[0]); H=min(max(H*k_,3.4),6.6); tgt[2]=max(tgt[2]*.55,H*m_) if m_<.4 else m_; tgt[0]=tgt[0] if x_ is None else x_; fwd=min(fwd,1.2); pos=p+f*fwd+r*side*.5+V3(0,0,up)
        tgt,H=s.inside(pos,tgt,H); d=np.linalg.norm(np.array(tgt)-pos); s.look_=pos; s.vc=(pos,(tgt-pos)/d,r,H*s.asp/2/d); D=d if foc is None else np.linalg.norm(np.array(foc)-pos)
        if dof is None: dof=float(np.interp(H0,[1.2,2.2,3.4,5.2,7.5],[2.0,1.75,1.25,.7,.35]))
        return dict(cam=dict(pos=tuple(pos),look=tuple(tgt),fov=2*math.degrees(math.atan(H*s.asp/2/d)),roll=roll),dof=(D,dof,float(np.interp(H0,[1.5,5],[.10,.22])),0.),ctr=(tgt[0]*.8,1.,.7),extent=float(np.interp(H0,[1.5,3.5,6],[2.6,4.4,6.2])))
    def inside(s,pos,tgt,H,m=.985):
        "keeps the picture within what was painted: nudges the target, and makes the picture smaller where it is wider than the painting"
        c=s.cam_; p=np.array(c['pos'],float); F=np.array(c['look'],float)-p; F/=np.linalg.norm(F); R=np.cross(F,[0,0,1.]); R/=np.linalg.norm(R); U=np.cross(R,F); tx=math.tan(math.radians(c['fov'])/2); ty=tx*9/16
        sh=lambda lo,hi: (lo-hi)/2 if lo+hi>0 else lo if lo>0 else -hi if hi>0 else 0.
        for _ in range(12):
            f=tgt-pos; d=np.linalg.norm(f); f/=d; r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); h=H/2/d; w=h*s.asp; o=[-9.]*4
            for a in(-1,0,1):
                for b in(-1,1):
                    for k,q in((0,(a,b)),(1,(b,a))):
                        v=f+r*w*q[0]+u*h*q[1]; g=min(max(-pos[2]/v[2],2.),400.) if v[2]<-1e-3 else 400.
                        for g_ in((g,9.5) if g>9.5 else (g,)):
                            P=pos+v*g_-p; z=P@F; e=b*(P@U/(z*ty) if k==0 else P@R/(z*tx))-m; j=(0 if b<0 else 1)+2*k; o[j]=max(o[j],e)
            if max(o)<=1e-4: break
            D=np.linalg.norm(tgt-p); big=max(o[0]+o[1],o[2]+o[3],0.)/2
            if big>1e-5: H*=1-min(big*1.02,.25)
            tgt=tgt+V3(sh(o[2],o[3])*D*tx,0,sh(o[0],o[1])*D*ty)
        return tgt,H
    def rotor(s):
        P=dict(farm=((-17.5,40,-1.9),9.),yard=((-10.6,21,.43),7.6),eve=((-10.6,21,.43),7.6),meadow=((-1.6,25,2.4),8.2),sun=((-9,40,None),9.)).get(s.set)
        if not P: return
        (x,y,z),h=P; z=.9+1.2*max(0,(math.hypot(x/1.25,y-2)-15)/22)**2*3 if z is None else z; c=V3(x,y,z)+rz(.35)@V3(0,-.35,h+.38); s.prop('rotor',T(c)@M3(rz(.35)@ry(s.T*1.1))@M3(np.eye(3)*1.55),False)
