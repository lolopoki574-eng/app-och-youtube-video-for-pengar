"""The eight friends, modelled as distance fields and turned into skinned meshes. usage: models.py NAME [fine|low]
A character faces -y, stands on z=0 and rests with its arms out and down. Side -1 is the viewer's left."""
import numpy as np,sys,os,pickle,time
from skimage.measure import marching_cubes
def srgb(h):
    if not isinstance(h,str): return np.asarray(h,float)
    c=np.array([int(h[i:i+2],16)/255 for i in(0,2,4)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
A_=lambda *a: np.array(a,float)
def ell(P,c,r): q=P-np.array(c,float); r=np.array(r,float); a=np.linalg.norm(q/r,axis=-1); b=np.linalg.norm(q/(r*r),axis=-1); return a*(a-1)/np.maximum(b,1e-6)
def sph(P,c,r): return np.linalg.norm(P-np.array(c,float),axis=-1)-r
def cap(P,a,b,ra,rb=None):
    a=np.array(a,float);b=np.array(b,float);rb=ra if rb is None else rb;pa=P-a;ba=b-a;h=np.clip((pa@ba)/(ba@ba),0,1); return np.linalg.norm(pa-h[...,None]*ba,axis=-1)-(ra+(rb-ra)*h)
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k): return -smin(-a,-b,k)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def R_(ry=0.,rx=0.,rz=0.):
    cy,sy,cx,sx,cz,sz=np.cos(ry),np.sin(ry),np.cos(rx),np.sin(rx),np.cos(rz),np.sin(rz); return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def loc(P,c,R): return (P-np.array(c,float))@R          # world -> local of a frame with axes R
LOD=float(os.environ.get('LOD',1.))
def iso(f,lo,hi,h,ao=True,proj=2):
    h=h*LOD; lo=np.array(lo,float);hi=np.array(hi,float);n=np.ceil((hi-lo)/h).astype(int)+1; ax=[(lo[i]+h*np.arange(n[i])).astype('f4') for i in range(3)]
    # coarse pass first: only cells near the surface are evaluated finely
    k=4; cx=[a[::k] if (len(a)-1)%k==0 else np.r_[a[::k],a[-1]] for a in ax]; G=np.stack(np.meshgrid(*cx,indexing='ij'),-1); Dc=f(G); D=np.empty(n,'f4'); ix=[np.minimum(np.arange(n[i])//k,len(cx[i])-1) for i in range(3)]; D[:]=Dc[np.ix_(*ix)]; near=np.abs(D)<h*k*2.4
    I=np.argwhere(near); B=200000
    for s in range(0,len(I),B): j=I[s:s+B]; D[tuple(j.T)]=f(np.stack([ax[0][j[:,0]],ax[1][j[:,1]],ax[2][j[:,2]]],-1))
    V,F,_,_=marching_cubes(D,0.,spacing=(h,)*3); V=V+lo; e=1.5e-3; g=lambda V:np.stack([f(V+np.eye(3)[i]*e)-f(V-np.eye(3)[i]*e) for i in range(3)],-1)
    N=g(V); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    for _ in range(proj): V=V-N*np.clip(f(V),-h,h)[:,None]*.8
    N=g(V); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); fl=np.einsum('ij,ij->i',fn,N[F].mean(1))<0; F=F.copy(); F[fl]=F[fl][:,::-1]
    a=np.ones(len(V))
    if ao:
        for d,w in((.03,.30),(.08,.35),(.18,.40)): a*=1-w*(1-np.clip(f(V+N*d)/d,0,1))
    return V,N,F,a
def tube(P,r,seg=12,capn=5):
    P=np.array(P,float);n=len(P);r=np.broadcast_to(r,n).astype(float);t=np.gradient(P,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; Q=[];R=[];T=[];X=[]
    for k in range(capn,0,-1): a=k/capn*np.pi/2; Q.append(P[0]-t[0]*r[0]*np.sin(a));R.append(r[0]*np.cos(a));T.append(t[0]);X.append(-np.sin(a))
    for i in range(n): Q.append(P[i]);R.append(r[i]);T.append(t[i]);X.append(0)
    for k in range(1,capn+1): a=k/capn*np.pi/2; Q.append(P[-1]+t[-1]*r[-1]*np.sin(a));R.append(r[-1]*np.cos(a));T.append(t[-1]);X.append(np.sin(a))
    Q=np.array(Q);R=np.maximum(R,1e-4);T=np.array(T); u=np.cross(T[0],[0,1.,0]); u=np.cross(T[0],[1.,0,0]) if np.linalg.norm(u)<.1 else u; u/=np.linalg.norm(u); a=np.linspace(0,2*np.pi,seg,endpoint=False);V=[];N=[]
    for i in range(len(Q)): u=u-T[i]*(u@T[i]); u/=np.linalg.norm(u); w=np.cross(T[i],u); d=np.cos(a)[:,None]*u+np.sin(a)[:,None]*w; V.append(Q[i]+d*R[i]); N.append(d*np.sqrt(max(0,1-X[i]**2))+T[i]*X[i])
    V=np.vstack(V);N=np.vstack(N);m=len(Q); I=np.arange(m*seg).reshape(m,seg);J=np.roll(I,-1,1); a0,a1,b0,b1=I[:-1].ravel(),J[:-1].ravel(),I[1:].ravel(),J[1:].ravel(); F=np.concatenate([np.stack([a0,a1,b1],1),np.stack([a0,b1,b0],1)]); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); fl=np.einsum('ij,ij->i',fn,N[F].mean(1))<0; F[fl]=F[fl][:,::-1]; return V,N,F,np.ones(len(V))
def lathe(prof,seg=48,wav=None):
    p=np.array(prof,float);a=np.linspace(0,2*np.pi,seg,endpoint=False); t=np.gradient(p,axis=0); nr,nz=t[:,1],-t[:,0]; V=[];N=[]
    for (r,z),x,y in zip(p,nr,nz): q=z if wav is None else z+wav(a,r); V.append(np.stack([r*np.cos(a),r*np.sin(a),np.broadcast_to(q,a.shape)],1)); N.append(np.stack([x*np.cos(a),x*np.sin(a),0*a+y],1))
    V=np.vstack(V);N=np.vstack(N);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; m=len(p);I=np.arange(m*seg).reshape(m,seg);J=np.roll(I,-1,1);a0,a1,b0,b1=I[:-1].ravel(),J[:-1].ravel(),I[1:].ravel(),J[1:].ravel();F=np.concatenate([np.stack([a0,a1,b1],1),np.stack([a0,b1,b0],1)]);fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);fl=np.einsum('ij,ij->i',fn,N[F].mean(1))<0;F[fl]=F[fl][:,::-1];return V,N,F,np.ones(len(V))
def xf(g,c=(0,0,0),R=None,s=1.):
    V,N,F,a=g; s=np.broadcast_to(np.array(s,float),3); V=V*s; N=N/s; N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    if R is not None: V=V@np.asarray(R).T; N=N@np.asarray(R).T
    if np.prod(s)<0: F=F[:,::-1]
    return V+np.array(c,float),N,F,a
def join(*g):
    V,N,F,a=[],[],[],[];o=0
    for v,n,f,x in g: V.append(v);N.append(n);F.append(f+o);a.append(x);o+=len(v)
    return np.vstack(V),np.vstack(N),np.vstack(F),np.concatenate(a)
# ---------------------------------------------------------------- skeleton
class Rig:
    """bones: name -> (parent, joint, end, radius). Weights fall off with the distance to each bone."""
    def __init__(s): s.B=[];s.ix={}
    def bone(s,n,par,a,b,r): s.ix[n]=len(s.B); s.B.append(dict(name=n,par=-1 if par is None else s.ix[par],j=np.array(a,float),e=np.array(b,float),r=r)); return s.ix[n]
    def w(s,V,names,tau=.035):
        ids=[s.ix[n] for n in names]; D=np.stack([cap(V,s.B[i]['j'],s.B[i]['e']+1e-6,s.B[i]['r']) for i in ids],1); q=np.exp(-np.clip((D-D.min(1,keepdims=True))/tau,0,40)); k=min(4,len(ids)); o=np.argsort(-q,1)[:,:k]; w=np.take_along_axis(q,o,1); w[w<.02]=0; w/=w.sum(1,keepdims=True); bi=np.array(ids)[o]; bi=np.pad(bi,((0,0),(0,4-k))); w=np.pad(w,((0,0),(0,4-k))); return bi.astype('f4'),w.astype('f4')
    def one(s,V,n): bi=np.zeros((len(V),4),'f4'); bi[:,0]=s.ix[n]; w=np.zeros((len(V),4),'f4'); w[:,0]=1; return bi,w
    def chain(s,V,names,axis,tau=None):
        "weights along a chain of bones, by the coordinate `axis(V)` measured at each joint"
        t=axis(V); jt=np.array([axis(s.B[s.ix[n]]['j'][None])[0] for n in names]); q=np.interp(t,jt+np.r_[np.diff(jt),jt[-1]-jt[-2]]*.0,np.arange(len(names))); a=np.clip(np.floor(q).astype(int),0,len(names)-1); b=np.minimum(a+1,len(names)-1); f=ss(.0,1.,q-a); id_=np.array([s.ix[n] for n in names]); bi=np.zeros((len(V),4),'f4'); w=np.zeros((len(V),4),'f4');
        # joint k bends everything after it: weight of bone k grows around its joint
        bi[:,0]=id_[np.maximum(a-(q-a<.5),0)]; bi[:,1]=id_[np.clip(a+(q-a>=.5),0,len(names)-1)]; u=np.where(q-a<.5,q-a+.5,q-a-.5); w[:,1]=ss(0,1,u); w[:,0]=1-w[:,1]; return bi,w
PARTS={}
def part(C,name,g,rig,bind,mat,cA,cB=None,mask=None,fur=0.,ao=None,**o):
    V,N,F,a=g; n=len(V); cA=cA(V,N) if callable(cA) else np.broadcast_to(srgb(cA),(n,3)); cB=cA if cB is None else (cB(V,N) if callable(cB) else np.broadcast_to(srgb(cB),(n,3))); mk=mask(V,N) if mask is not None else np.full(n,-1.); fu=fur(V,N) if callable(fur) else np.full(n,fur); a=a if ao is None else a*ao(V,N); mk=np.broadcast_to(np.asarray(mk,float),n); fu=np.broadcast_to(np.asarray(fu,float),n)
    bi,bw=bind if isinstance(bind,tuple) else rig.one(V,bind)
    C['parts'].append(dict(name=name,mat=mat,v=np.hstack([V,N,cA,cB,mk[:,None],a[:,None],fu[:,None],bi,bw]).astype('f4'),f=F.astype('i4'),**o))
def anchor(f,x,z,y0=-1.4):
    p=np.array([x,y0,z],float)
    for _ in range(90):
        d=float(f(p[None])[0]); p[1]+=d*.8
        if abs(d)<4e-4: break
    e=1e-3;n=np.array([float(f((p+np.eye(3)[i]*e)[None])[0]-f((p-np.eye(3)[i]*e)[None])[0]) for i in range(3)]);return p,n/np.linalg.norm(n)
SQ2=np.array([np.cos(np.radians(48)),0,-np.sin(np.radians(48))])
def body(C):
    """torso, arms with hands and legs with feet from a table of measures; returns the rig and the distance functions"""
    q=C['q']; rg=Rig(); hz,nz=q['hip'],q['neck']; cz=(hz+nz)/2+.03
    rg.bone('root',None,(0,0,0),(0,0,.01),.01); rg.bone('hips','root',(0,0,hz),(0,0,hz-.06),q['tr']); rg.bone('chest','hips',(0,0,cz-.03),(0,0,nz-.06),q['tr']); rg.bone('head','chest',(0,q.get('ny',0),nz),(0,q.get('ny',0),q['Hz']),q['hr'])
    J={}
    for s,t in((-1,'L'),(1,'R')):
        d=SQ2*[s,1,1]; m=np.array([-s*np.sin(np.radians(48)),0,-np.cos(np.radians(48))]); S=np.array([s*q['sx'],q.get('sy',0),q['sz']]); E=S+d*q['L1']; W=E+d*q['L2']; ra=q['ra']
        rg.bone('arm'+t,'chest',S,E,ra[0]); rg.bone('fore'+t,'arm'+t,E,W,ra[1]); rg.bone('hand'+t,'fore'+t,W,W+d*q['hs']*.13,ra[2]*1.15); J['hand'+t]=(W,d,m)
        Hp=np.array([s*q['lx'],q.get('ly',0),q['lz']]); An=np.array([s*q['lx']*q.get('lsp',1.08),q.get('ly',0),q['az']]); K=(Hp+An)/2+[0,-.012,0]; rl=q['rl']; rg.bone('leg'+t,'hips',Hp,K,rl[0]); rg.bone('shin'+t,'leg'+t,K,An,rl[1]); rg.bone('foot'+t,'shin'+t,An,An+[0,-.10,-.03],rl[1]*1.05)
    def torso(P):
        d=np.full(P.shape[:-1],9.,'f4')
        for i,(c,r) in enumerate(q['torso']): d=ell(P,c,r) if i==0 else smin(d,ell(P,c,r),.14)
        return d
    def legs(P,feet=True):
        d=np.full(P.shape[:-1],9.,'f4')
        for t in'LR': a,b,c=(rg.B[rg.ix[n+t]] for n in('leg','shin','foot')); d=np.minimum(d,smin(cap(P,a['j'],a['e'],q['rl'][0],q['rl'][1]),cap(P,b['j'],b['e'],q['rl'][1],q['rl'][1]*.96),.03))
        return d
    def feet(P): return np.minimum(q['foot'](P,rg.B[rg.ix['footL']]['j'],-1),q['foot'](P,rg.B[rg.ix['footR']]['j'],1))
    def arms(P):
        d=np.full(P.shape[:-1],9.,'f4')
        for t in'LR': a,b=(rg.B[rg.ix[n+t]] for n in('arm','fore')); d=np.minimum(d,smin(cap(P,a['j'],a['e'],q['ra'][0],q['ra'][1]),cap(P,b['j'],b['e'],q['ra'][1],q['ra'][2]),.03))
        return d
    def hands(P): return np.minimum(q['hand'](P,*J['handL'],-1),q['hand'](P,*J['handR'],1))
    C['rig']=rg; C['fn']=dict(torso=torso,legs=legs,feet=feet,arms=arms,hands=hands); return rg,torso,legs,feet,arms,hands
BONES=['hips','chest','armL','foreL','handL','armR','foreR','handR','legL','shinL','footL','legR','shinR','footR']; CORE=['hips','chest','legL','shinL','legR','shinR']
def hand(s=1.,rf=.034,lf=.088,fan=19,n=3,tip=None,thumb=True):
    def f(P,W,d,m,side):
        Q=np.stack([(P-W)@d,P[...,1]-W[1],(P-W)@m],-1); D=ell(Q,(.058*s,0,0),(.082*s,.056*s,.074*s))
        for k in(np.arange(n)-(n-1)/2): a=np.radians(k*fan); b=A_(.080*s,0,k*.046*s); e=b+A_(np.cos(a),-.06,np.sin(a))*lf*s; D=smin(D,cap(Q,b,e,rf*s,rf*s*.97),.013*s); D=smin(D,sph(Q,e,tip*s),.02) if tip else D
        if thumb: D=smin(D,cap(Q,A_(.025,-.012,.045)*s,A_(.078,-.035,.128)*s,rf*s*1.02,rf*s*.97),.020*s)
        return D
    return f
def shoe(r=(.098,.150,.078),dy=-.050,toes=0,groove=.010,h=.0):
    def f(P,A,side):
        c=A_(A[0],A[1]+dy,r[2]*.80+h); D=smax(ell(P,c,r),-P[...,2]+h,.022)
        for k in(np.arange(toes)-(toes-1)/2): D=smax(D,-cap(P,c+[k*r[0]*.62*1.,-r[1]*.99,-r[2]*.55],c+[k*r[0]*.54,-r[1]*.66,r[2]*.66],groove),.014)
        return D
    return f
def webfoot(P,A,side):
    c=A_(A[0],A[1]-.05,.03); D=ell(P,c+[0,.02,.015],(.085,.11,.055))
    for a in(-.62,0,.62): e=c+[np.sin(a)*.16+side*.012,-np.cos(a)*.17,0]; D=smin(D,cap(P,c,e,.045,.036),.045); D=smin(D,sph(P,e,.045),.03)
    return smax(D,-P[...,2],.012)
def birdfoot(P,A,side):
    c=A_(A[0],A[1]-.02,.036); D=ell(P,c,(.066,.075,.045))
    for a in(-.62,0,.62): e=c+[np.sin(a)*.15+side*.01,-np.cos(a)*.155,-.004]; D=smin(D,cap(P,c,e,.036,.034),.035)
    D=smin(D,cap(P,c,c+[0,.10,-.004],.034,.028),.03); return smax(D,-P[...,2],.01)
# ---------------------------------------------------------------- faces
def face(C,f,eye,mouth,brow=None,cheek=None,cheekcol='ff7f8e',ca=.60):
    """f: distance to the head without sockets, in model space. eye=(x,z,R(3),out) mouth=(z,halfwidth)"""
    x,z,R,out=eye['x'],eye['z'],np.array(eye['R'],float)*eye.get('big',1.07),eye.get('out',.36); E=[]
    for s in(-1,1):
        p,n=anchor(f,s*x,z); fw=n*eye.get('turn',.45)+A_(0,-1,0)*(1-eye.get('turn',.45)); fw/=np.linalg.norm(fw); c=p-n*R[1]*(1-out*1.0); E.append(dict(c=c,R=R,fw=fw,side=s,iris=srgb(eye['iris']),lid=srgb(eye['lid']),lash=eye.get('lash',0),p=p,n=n))
    C['eyes']=E
    if mouth: p,n=anchor(f,0,mouth['z']); dz=np.linspace(.03,-.22,11); C['mouth']=dict(c=p,n=n,room=room(f,p),dz=dz,dy=np.array([anchor(f,0,mouth['z']+q)[0][1] for q in dz])-p[1],**{k:v for k,v in mouth.items() if k!='z'})
    if brow:
        B=[]
        for e in E:
            hs=np.linspace(R[2]*.95,R[2]*1.75,7); xs=np.linspace(-1,1,9)*brow.get('w',.105); g=[[anchor(f,e['side']*x+u,z+h) for u in xs] for h in hs]; B.append(dict(h=hs,x=xs,p=np.array([[a[0] for a in r] for r in g]),n=np.array([[a[1] for a in r] for r in g]),side=e['side']))
        C['brow']=dict(B=B,**brow)
    if cheek: C['cheek']=dict(p=[anchor(f,s*cheek[0],cheek[1])[0] for s in(-1,1)],r=cheek[2],col=srgb(cheekcol),a=ca)
    def g(P):
        d=f(P)
        for e in E: d=smax(d,-ell(P,e['c'],e['R']*1.015),.020)
        return d
    def bald(V,k0=1.10,k1=1.75):
        "0 near an eye .. 1 away from it"
        return np.min([ss(k0,k1,np.linalg.norm((V-e['c'])/e['R'],axis=1)) for e in E],0)
    return g,bald
def room(f,p):
    "how far below the mouth the chin turns away"
    q=p+[0,.10,0]; z=q[2]
    while z>p[2]-.40 and float(f(np.array([[q[0],q[1],z]]))[0])<0: z-=.004
    return p[2]-z
def hfade(V,p,r0,r1): return ss(r0,r1,np.linalg.norm(V-np.array(p),axis=1))
BX=lambda C,m=.12:((-C['q'].get('hw',.62),-.72,C['q']['Hz']-.60),(C['q'].get('hw',.62),.62,C['q']['Hz']+.72))
# ---------------------------------------------------------------- clothes: the body's own surface moved out a little and cut
def bib(C,torso,legs,z0,z1,top,wx,off=.020,leg=.105,strap=True):
    "dungarees: trousers below z1 (hem at `leg`), a bib up to `top` and straps over the shoulders"
    q=C['q']; core=lambda P:smin(torso(P),legs(P),.045)
    def f(P):
        d=core(P)-off; tr=np.maximum(P[...,2]-z1,leg-P[...,2]); bb=np.maximum(np.maximum(np.abs(P[...,0])-wx*(1-.35*ss(z1,top,P[...,2])),P[...,2]-top),P[...,1]+.02); reg=smin(tr,bb,.05); return smax(d,reg,.016)
    def st(P):
        d=np.full(P.shape[:-1],9.,'f4'); X=np.abs(P[...,0]); t=torso(P)-off*.95; w=np.abs(X-wx*.72-.05*np.abs(P[...,1])*0)-.030; return smax(smax(t,-(torso(P)-off*.95+.030),.01),np.maximum(w,np.maximum(z1-.02-P[...,2],-9)),.010)
    return (lambda P:np.minimum(f(P),st(P))) if strap else f
def band(torso,z0,z1,off=.02,slope=0.): return lambda P: smax(torso(P)-off,np.abs(P[...,2]-(z0+z1)/2-slope*P[...,1])-(z1-z0)/2,.014)
def shirt(C,rg,torso,z0,off=.024,sl=.80):
    q=C['q']
    def f(P):
        d=smax(torso(P)-off,z0-P[...,2],.016)
        for t in'LR': b=rg.B[rg.ix['arm'+t]]; L=np.linalg.norm(b['e']-b['j']); u=(b['e']-b['j'])/L; h=smax(cap(P,b['j']-u*.02,b['j']+u*(L*sl+.09),q['ra'][0]*1.10+off,q['ra'][1]*1.22+off),(P-b['j'])@u-L*sl,.014); d=smin(d,h,.055)
        return d
    return f
def flower(c,n,s=1.,k=6):
    F=frame(n); pet=lambda P:(lambda Q:np.min([ell(loc(Q,(.052*np.cos(a),.052*np.sin(a),.006),np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1.]])),(0,0,0),(.044,.027,.014)) for a in np.arange(k)*2*np.pi/k],0))(P); G=iso(pet,(-.11,-.11,-.03),(.11,.11,.04),.0062); return xf(G,c,F,s),xf(ballg(20,14),np.array(c)+np.array(n)*.012*s,F,(.026*s,.026*s,.018*s))
def scarf(c,R,r,squash=1.25): return lambda P: np.sqrt((np.sqrt(((P[...,0]-c[0])/R[0])**2+((P[...,1]-c[1])/R[1])**2)-1)**2*(min(R)**2)+((P[...,2]-c[2]-.10*(P[...,1]-c[1]))/squash)**2)-r
def bow(c,s=1.,R=None):
    def f(P):
        Q=(P-np.array(c))/s; Q=Q if R is None else Q@R; X=np.abs(Q[...,0]); K=np.stack([X,Q[...,1],Q[...,2]],-1); d=ell(K,(.10,0,0),(.085,.045,.070)); d=smax(d,-ell(K,(.115,-.045,0),(.040,.022,.040)),.02); d=smin(d,sph(Q,(0,-.012,0),.038),.012); return d*s
    return f
def ring_balls(c,r,n,seed_=0): i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=np.pi*(1+5**.5)*i; return np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1)*r+c
# ---------------------------------------------------------------- the cast
def start(name,scale,**q): return dict(name=name,scale=scale,q=q,parts=[],eyes=[],occ=[])
HB=.0100
def pip():
    C=start('pip',.90,hip=.34,neck=.70,Hz=1.06,hr=.40,tr=.25,sx=.245,sz=.635,L1=.180,L2=.160,hs=1.,ra=(.070,.066,.058),lx=.125,lz=.24,az=.05,rl=(.040,.036),torso=[((0,.01,.45),(.305,.285,.29)),((0,.01,.62),(.20,.19,.16))],hand=None,foot=birdfoot,hw=.60)
    def wing(P,W,d,m,s):
        Q=np.stack([(P-W)@d,P[...,1]-W[1],(P-W)@m],-1); D=ell(Q,(.045,0,.004),(.095,.040,.078))
        for k,L in((-1,.120),(0,.148),(1,.118)): a=np.radians(k*21); b=A_(.055,0,k*.040); D=smin(D,cap(Q,b,b+A_(np.cos(a),0,np.sin(a))*L*.78,.036,.027),.020)
        return D
    C['q']['hand']=wing; rg,to,le,fe,ar,ha=body(C); Y='ffcf1f'
    head=lambda P: smin(smin(ell(P,(0,0,1.09),(.425,.405,.385)),ell(P,(-.17,-.13,.965),(.225,.225,.19)),.16),ell(P,(.17,-.13,.965),(.225,.225,.19)),.16)
    g,bald=face(C,head,dict(x=.186,z=1.130,R=(.120,.115,.144),iris='5b3416',lid='ffd024',out=.40),None,dict(w=.085,r=.017,col='8a5312'),(.315,.965,.105),'ff8a4a'); bp,_=anchor(head,0,.960); C['mouth']=None; C['beak']=dict(p=bp)
    lo,hi=BX(C); f0=lambda V,N:.038*(.12+.88*bald(V))*(.25+.75*hfade(V,bp,.09,.22))*(.55+.45*ss(.84,1.05,V[:,2]+.6*np.maximum(V[:,1]+.1,0))); G=iso(g,lo,hi,HB); part(C,'head',G,rg,'head','fur',lambda V,N:srgb(Y)*(1+.07*ss(1.1,1.45,V[:,2]))[:,None]*(1+.03*ss(1.05,.8,V[:,2]))[:,None]*[1,.992,.95],'fff0a0',None,f0)
    pants=lambda P: smin(cap(P,(-.128,0,.26),(-.135,0,.165),.092,.088),cap(P,(.128,0,.26),(.135,0,.165),.092,.088),.02); dg=bib(C,to,pants,.2,.44,.60,.150,.030,.150)
    b=lambda P: smin(smin(to(P),ar(P),.06),ha(P),.03); G=iso(b,(-.72,-.42,.10),(.72,.45,.88),HB); part(C,'body',G,rg,rg.w(G[0],['hips','chest','armL','foreL','handL','armR','foreR','handR']),'fur',Y,'fff0a0',lambda V,N:-ell(V,(0,-.28,.55),(.19,.15,.20))*3,lambda V,N:.034*(.7+.3*ss(.62,.40,np.abs(V[:,0])))*ss(-.004,.035,dg(V)))
    lg=lambda P: smin(le(P),fe(P),.035); G=iso(lg,(-.36,-.30,-.02),(.36,.22,.34),.0085); part(C,'legs',G,rg,rg.w(G[0],['legL','shinL','footL','legR','shinR','footR'],.02),'gloss','ff8f1c',cB='ffb050',mask=lambda V,N:-1+0*V[:,0])
    d=dg; G=iso(d,(-.42,-.40,.08),(.42,.42,.86),.0088); part(C,'dungarees',G,rg,rg.w(G[0],CORE,.045),'cloth','3f7fd6','2f66b8',lambda V,N:np.where((V[:,2]<.185)|((V[:,1]<-.02)&(V[:,2]>.575)),1.,-1.),pat=1)
    pk=lambda P: smax(to(P)-.042,np.maximum(np.maximum(np.abs(P[...,0])-.080,np.abs(P[...,2]-.495)-.055),P[...,1]+.02),.014); G=iso(pk,(-.12,-.36,.40),(.12,-.1,.58),.0075); part(C,'pocket',G,rg,'chest','cloth','5a95e6',pat=1)
    for s in(-1,1): p,n=anchor(lambda P:to(P)-.030,s*.098,.575); part(C,'button',xf(lathe([(0,.012),(.016,.012),(.022,.006),(.023,0)],20),p,frame(n)),rg,'chest','gloss','ffd23a')
    sc=scarf((0,0,.735),(.205,.195),.052,1.0); kn=lambda P: smin(smin(sc(P),ell(P,(0,-.225,.700),(.050,.045,.050)),.02),np.minimum(ell(loc(P,(-.052,-.250,.625),R_(.42,.12)),(0,0,0),(.048,.020,.075)),ell(loc(P,(.052,-.250,.625),R_(-.42,.12)),(0,0,0),(.048,.020,.075))),.02); G=iso(kn,(-.34,-.36,.50),(.34,.34,.86),.0088); part(C,'bandana',G,rg,'chest','cloth','e8372c','ffffff',pat=2)
    # beak in two halves, tail and crest
    bz=.958; by=bp[1]
    def bk(up):
        s=1 if up else -1
        def h(P): Q=P.copy(); Q=Q-A_(0,by+.02,0); t=np.clip(-Q[...,1]/(.160 if up else .130),0,1); r=(.108 if up else .093)*(1-t**1.7)+.010; d=np.sqrt((Q[...,0]/1.18)**2+((Q[...,2]-(.018*t if up else 0))/(.92 if up else .80))**2)-r; d=smax(d,-Q[...,1]-(.154 if up else .124),.035); d=smax(d,Q[...,1]-.075,.02); return smax(d*.8,-s*Q[...,2]+(.0 if up else .0),.012)
        return iso(h,(-.2,by-.22,-.14),(.2,by+.12,.16),.0068)
    for up,n in((True,'beaku'),(False,'beakl')): V,N,F,a=bk(up); part(C,n,(V+[0,0,bz],N,F,a),rg,'head','gloss',lambda V,N:srgb('ff9a1f' if up else 'f5820f')*(1+.12*ss(bz,bz+.10,V[:,2]))[:,None],key=n,piv=(0,by+.055,bz))
    t=np.linspace(0,1,14); prof=.044*np.sqrt(np.clip(1-t**2.2,.02,1));
    for i,(x,ry,rx,L) in enumerate(((-.045,-.50,-.05,.20),(0,-.05,-.22,.27),(.048,.42,-.05,.21))): G=xf(tube(np.stack([0*t,-.10*t*t,L*t-.05],1),prof,12),(x,-.06,1.465),R_(ry,rx)); part(C,f'tuft{i}',G,rg,'head','fur',Y,fur=.026,key='tuft',piv=(x,-.06,1.44))
    G=xf(tube(np.stack([0*t,.20*t,.13*t*t],1),.085*np.sqrt(np.clip(1-t**2,.03,1)),12),(0,.25,.40)); part(C,'tail',G,rg,'hips','fur',Y,fur=.034)
    C['occ']=[('head',(0,0,1.07),.36),('chest',(0,0,.50),.25)]; return C
def frame(n,up=(0,0,1)):
    "rotation whose local z axis points along n"
    z=np.array(n,float);z/=np.linalg.norm(z);x=np.cross(up,z);x=np.cross([1.,0,0],z) if np.linalg.norm(x)<.05 else x;x/=np.linalg.norm(x);return np.stack([x,np.cross(z,x),z],1)
def limbs_mesh(C,rg,to,le,fe,ar,ha,lo=(-.80,-.46,-.02),hi=(.80,.46,.95),h=HB,k=.07): b=lambda P: smin(smin(smin(smin(to(P),ar(P),k),ha(P),.03),le(P),.05),fe(P),.03); G=iso(b,lo,hi,h); return G,rg.w(G[0],BONES),b
def handmask(rg,V,off=0.):
    m=np.full(len(V),-1.)
    for t in'LR': b=rg.B[rg.ix['hand'+t]]; d=(b['e']-b['j'])/np.linalg.norm(b['e']-b['j']); u=(V-b['j'])@d+off; near=np.linalg.norm(V-b['j'],axis=1)<.34; m=np.where(near&(np.sign(V[:,0])==np.sign(b['j'][0])),np.maximum(m,u*6),m)
    return m
def paw_ears(C,rg,shape,c,R,mat,colr,inner,mask,fur,box,L=.3,h=.0095):
    for s,t in((-1,'L'),(1,'R')):
        G=iso(shape,*box,h); M=np.asarray(R(1)); V,N,F,a=xf(G,c,M);
        if s<0: V=V*[-1,1,1]; N=N*[-1,1,1]; F=F[:,::-1]
        ax=M@A_(0,0,1.); ax=ax*[s,1,1]; p=A_(*c)*[s,1,1]; rg.bone('ear'+t,'head',p,p+ax*L*.45,.05); rg.bone('tip'+t,'ear'+t,p+ax*L*.45,p+ax*L,.05); mk=(lambda G0: (lambda V_,N_: mask(G0)))(G[0])
        part(C,'ear'+t,(V,N,F,a),rg,rg.chain(V,['ear'+t,'tip'+t],lambda X:(X-p)@ax),mat,colr[0 if s<0 else 1] if isinstance(colr,tuple) else colr,inner,mk,fur)
def cow():
    C=start('cow',1.06,hip=.36,neck=.76,Hz=1.12,hr=.42,tr=.27,sx=.265,sz=.66,L1=.21,L2=.20,hs=1.1,ra=(.078,.072,.066),lx=.145,lz=.30,az=.085,rl=(.098,.088),torso=[((0,.01,.49),(.315,.275,.31)),((0,.0,.66),(.215,.19,.17))],hand=hand(1.12),foot=shoe((.112,.145,.090)),hw=.66)
    rg,to,le,fe,ar,ha=body(C); muz=lambda P: ell(P,(0,-.335,.965),(.285,.205,.178))
    head=lambda P: smin(smin(ell(P,(0,.0,1.17),(.415,.395,.395)),ell(P,(0,-.06,1.02),(.37,.33,.25)),.14),muz(P),.075)
    g,bald=face(C,head,dict(x=.172,z=1.205,R=(.122,.115,.146),iris='6b3d1c',lid='faeae0',out=.40,lash=3),dict(z=.905,w=.135,curve=.045),dict(w=.090,r=.019,col='4a3a40'),(.330,1.045,.105),'ff8f98')
    np_=[anchor(head,s*.105,1.030)[0] for s in(-1,1)]; g2=lambda P: smax(smax(g(P),-ell(P,np_[0],(.036,.045,.026)),.016),-ell(P,np_[1],(.036,.045,.026)),.016)
    patch=lambda V: np.max([-ell(V,(-.30,-.20,1.33),(.27,.32,.26)),-ell(V,(.32,.22,1.12),(.26,.32,.34)),-ell(V,(-.05,.42,1.02),(.27,.24,.27))],0)*3.; mz=lambda V: ss(.030,-.012,muz(V))
    colr=lambda V,N: srgb('fff8ee')*(1-mz(V)[:,None])+srgb('ffb7ab')*mz(V)[:,None]*(1-.62*np.max([ss(.040,.020,np.linalg.norm((V-p)*[1,.6,1.3],axis=1)) for p in np_],0))[:,None]
    lo,hi=BX(C); G=iso(g2,lo,hi,HB); part(C,'head',G,rg,'head','fur',colr,'4a3b40',lambda V,N:np.where(mz(V)>.02,-1,patch(V)),lambda V,N:.020*(.1+.9*bald(V))*(1-.92*mz(V)))
    G,w,_=limbs_mesh(C,rg,to,le,fe,ar,ha); hm=lambda V,N:handmask(rg,V,-.005); bp=lambda V:np.max([-ell(V,(.30,-.10,.44),(.21,.26,.20)),-ell(V,(-.27,.16,.60),(.20,.26,.20)),-ell(V,(-.50,0,.40),(.10,.2,.10))],0)*3.; sh=lambda V: ss(.165,.150,V[:,2])*(np.abs(V[:,0])<.36)
    part(C,'body',G,rg,w,'fur',lambda V,N:(lambda a,b: srgb('fff8ee')*(1-a)*(1-b)+srgb('ffc3b2')*a*(1-b)+srgb('6b5157')*b)(ss(-.05,.05,hm(V,N))[:,None],sh(V)[:,None]),'4a3b40',lambda V,N:np.where((hm(V,N)>-.12)|(sh(V)>.01),-1,bp(V)),lambda V,N:.018*(1-ss(-.2,.0,hm(V,N)))*(1-sh(V)))
    ef=lambda P: smax(ell(P,(0,0,.15),(.088,.042,.175)),-ell(P,(0,-.055,.16),(.052,.030,.115)),.016)
    paw_ears(C,rg,ef,(.375,.02,1.275),lambda s:R_(1.36,.10),'fur',('4a3b40','fff8ee'),'ffb7ab',lambda V:(-ell(V,(0,-.045,.16),(.056,.032,.120)))*5,lambda V,N:.018,((-.13,-.09,-.07),(.13,.09,.36)),.32)
    t=np.linspace(0,1,14)
    for s in(-1,1): G=xf(tube(np.stack([s*(.085*np.sin(t*1.7)),0*t,.19*t-.05],1),.058*(1-t)**.7+.020,16),(s*.205,.01,1.515),R_(s*.30,0)); part(C,'horn',G,rg,'head','gloss','f6e2b8','d9b98a',lambda V,N:np.sin(V[:,2]*95)-.7)
    tf=lambda P: smin(smin(ell(P,(0,-.02,1.555),(.135,.13,.080)),ell(P,(-.075,-.17,1.50),(.055,.075,.075)),.05),ell(P,(.045,-.19,1.495),(.060,.080,.085)),.05); G=iso(tf,(-.22,-.32,1.36),(.22,.16,1.68),.0095); part(C,'hair',G,rg,'head','fur','4a3b40',fur=.040)
    sc=scarf((0,0,.785),(.215,.200),.036,1.15); G=iso(sc,(-.32,-.32,.68),(.32,.32,.88),.0085); part(C,'collar',G,rg,'chest','cloth','e8372c',pat=0); p,n=anchor(head,.285,1.385); fl,fc=flower(p+n*.022,n,1.35); part(C,'daisy',fl,rg,'head','cloth','fff36b',pat=0); part(C,'daisyc',fc,rg,'head','matte','ff9a2f')
    bell=join(lathe([(.0,.075),(.030,.072),(.045,.055),(.052,.020),(.070,-.020),(.076,-.030),(.070,-.034),(0,-.030)],36),xf(ballg(20,14),(0,0,-.040),None,(.022,.022,.022)),xf(tube([[-.02,0,.07],[-.018,0,.10],[.018,0,.10],[.02,0,.07]],.008,8),(0,0,0))); part(C,'bell',xf(bell,(0,-.262,.685),None,1.15),rg,'chest','metal','ffc42e',key='bell',piv=(0,-.24,.78))
    tail(C,rg,(0,.27,.40),[(0,.10,-.02),(0,.17,-.12),(0,.20,-.26)],.022,'fff8ee',.006,tuft=('4a3b40',.055,.032)); C['occ']=[('head',(0,0,1.15),.37),('chest',(0,0,.53),.26)]; return C
_BG={}
def ballg(nu=40,nv=26):
    if (nu,nv) not in _BG:
        u,v=np.meshgrid(np.linspace(0,2*np.pi,nu),np.linspace(0,np.pi,nv)); P=np.stack([np.sin(v)*np.cos(u),np.sin(v)*np.sin(u),np.cos(v)],-1).reshape(-1,3); I=np.arange(nu*nv).reshape(nv,nu); a,b,c,d=I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[:-1,1:].ravel(),I[1:,1:].ravel(); F=np.concatenate([np.stack([a,b,c],1),np.stack([b,d,c],1)]); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); fl=np.einsum('ij,ij->i',fn,P[F].mean(1))<0; F[fl]=F[fl][:,::-1]; _BG[nu,nv]=(P,P.copy(),F,np.ones(len(P)))
    return _BG[nu,nv]
def tail(C,rg,p0,off,r,colr,fur,tuft=None,seg=26,taper=.8,mask=None,cB=None):
    "a chain of bones along p0, p0+off[0], .. with a tube around it"
    P=np.array([p0]+[np.array(p0)+o for o in off],float); n=len(P)-1; nm=[]
    for i in range(n): rg.bone(f'tail{i}','hips' if i==0 else f'tail{i-1}',P[i],P[i+1],r); nm.append(f'tail{i}')
    t=np.linspace(0,n,seg); from_=np.stack([np.interp(t,np.arange(n+1),P[:,k]) for k in range(3)],1)
    for _ in range(4): from_[1:-1]=(from_[:-2]+2*from_[1:-1]+from_[2:])/4
    V,N,F,a=tube(from_,r*np.linspace(1,taper,seg),12); idx=np.concatenate([np.zeros(5*12),np.repeat(np.linspace(0,n-1e-3,seg),12),np.full(5*12,n-1e-3)]); k=np.clip((idx-.5),0,n-1); a0=np.floor(k).astype(int); f=ss(0,1,k-a0); ids=np.array([rg.ix[x] for x in nm]); bi=np.zeros((len(V),4),'f4'); w=np.zeros((len(V),4),'f4'); bi[:,0]=ids[a0]; bi[:,1]=ids[np.minimum(a0+1,n-1)]; w[:,1]=f; w[:,0]=1-f; part(C,'tail',(V,N,F,a),rg,(bi,w),'fur' if fur else 'skin',colr,cB,(lambda V_,N_: mask(idx/n)) if mask else None,fur)
    if tuft: d=P[-1]-P[-2]; d/=np.linalg.norm(d); c=P[-1]+d*tuft[1]*.6; Rm=frame(d,(1,0,0)); G=iso(lambda Q: ell(Q,(0,0,0),(tuft[1],tuft[1],tuft[1]*1.5)),(-.14,-.14,-.18),(.14,.14,.18),.0095); part(C,'tuft',xf(G,c,Rm),rg,nm[-1],'fur',tuft[0],fur=tuft[2])
def pig():
    C=start('pig',.94,hip=.34,neck=.72,Hz=1.07,hr=.42,tr=.30,sx=.285,sz=.62,L1=.200,L2=.185,hs=1.05,ra=(.082,.076,.068),lx=.155,lz=.27,az=.080,rl=(.100,.092),torso=[((0,.0,.46),(.355,.325,.315)),((0,.0,.63),(.23,.21,.17))],hand=hand(1.08),foot=shoe((.112,.140,.086)),hw=.64)
    rg,to,le,fe,ar,ha=body(C); pc='ffa9bf'
    head=lambda P: smin(smin(ell(P,(0,0,1.12),(.435,.405,.390)),ell(P,(-.20,-.12,.99),(.235,.235,.20)),.16),ell(P,(.20,-.12,.99),(.235,.235,.20)),.16)
    g,bald=face(C,head,dict(x=.198,z=1.175,R=(.114,.110,.136),iris='3f6fb5',lid='ff9ab4',out=.40),dict(z=.882,w=.140,curve=.050),dict(w=.085,r=.018,col='c25f7f'),(.325,1.000,.120),'ff5f8a')
    lo,hi=BX(C); sp,_=anchor(head,0,1.020); G=iso(g,lo,hi,HB); part(C,'head',G,rg,'head','fur',lambda V,N:srgb(pc)*(1+.05*ss(1.1,1.5,V[:,2]))[:,None],'ffd0dc',lambda V,N:-1+0*V[:,0],lambda V,N:.013*(.1+.9*bald(V)))
    sn=lambda P: smax(np.sqrt((P[...,0]/1.24)**2+P[...,2]**2)-.112,np.abs(P[...,1])-.085,.045); s2=lambda P: smax(smax(sn(P),-ell(P,(-.050,-.092,.004),(.021,.030,.034)),.014),-ell(P,(.050,-.092,.004),(.021,.030,.034)),.014); G=xf(iso(s2,(-.18,-.12,-.15),(.18,.12,.15),.0072),(0,sp[1]-.015,1.020),R_(0,.06),(.94,.95,.94)); part(C,'snout',G,rg,'head','skin',lambda V,N:srgb('ff8dab')*(1-.6*np.max([ss(.034,.018,np.linalg.norm((V-A_(s*.050,sp[1]-.10,1.024))*[1.3,.5,.85],axis=1)) for s in(-1,1)],0))[:,None],key='nose',piv=(0,sp[1],1.020))
    G,w,_=limbs_mesh(C,rg,to,le,fe,ar,ha); hm=lambda V:handmask(rg,V,.0); boot=lambda V: V[:,2]<.20
    part(C,'body',G,rg,w,'fur',lambda V,N:(srgb(pc)*(1-ss(-.1,.1,hm(V))[:,None])+srgb('ff8dab')*ss(-.1,.1,hm(V))[:,None])*(1-ss(.232,.215,V[:,2])*(np.abs(V[:,0])<.36))[:,None]+srgb('35b065')*(ss(.232,.215,V[:,2])*(np.abs(V[:,0])<.36))[:,None],'ffd3de',lambda V,N:-ell(V,(0,-.30,.44),(.23,.17,.22))*3,lambda V,N:.013*(1-ss(-.1,.1,hm(V)))*ss(0,.03,shirt(C,rg,to,.335)(V))*np.where((V[:,2]<.25)&(np.abs(V[:,0])<.36),0,1))
    wl=lambda P: smax(np.minimum(smin(cap(P,(-.165,0,.24),(-.167,0,.09),.128,.108),fe(P)-.020,.05),smin(cap(P,(.165,0,.24),(.167,0,.09),.128,.108),fe(P)-.020,.05)),np.maximum(P[...,2]-.235,-P[...,2]),.014); G=iso(wl,(-.36,-.28,-.02),(.36,.22,.28),.0088); part(C,'boots',G,rg,rg.w(G[0],['shinL','footL','shinR','footR'],.03),'gloss','35b065','ffd23a',lambda V,N:np.where((V[:,2]>.200)|(V[:,2]<.026),1.,-1.))
    tri=lambda P: smax(np.maximum(np.abs(P[...,0])-.150*np.clip(1-np.clip(P[...,2]/.34,0,1)**1.3,0,1)-.012,np.abs(P[...,1])-.040*(1-.55*np.clip(P[...,2]/.34,0,1))),P[...,2]-.31,.06)*.85-.014; ef=lambda P: (lambda Q: smax(smax(tri(Q),-(Q[...,2]+.05),.03),-ell(Q,(0,-.062,.10),(.080,.034,.140)),.018))(np.stack([P[...,0],P[...,1]+1.35*np.clip(P[...,2]-.10,0,1)**2*2.2,P[...,2]+.25*np.clip(P[...,2]-.10,0,1)],-1)); paw_ears(C,rg,ef,(.262,-.015,1.415),lambda s:R_(.42,.10,-.20),'fur',pc,'ff7d9f',lambda V:(-ell(np.stack([V[:,0],V[:,1]+1.35*np.clip(V[:,2]-.10,0,1)**2*2.2,V[:,2]+.25*np.clip(V[:,2]-.10,0,1)],-1),(0,-.050,.10),(.085,.034,.145)))*5,.010,((-.19,-.24,-.08),(.19,.10,.36)),.32)
    sf=shirt(C,rg,to,.335); G=iso(sf,(-.56,-.42,.28),(.56,.42,.84),.0088); part(C,'shirt',G,rg,rg.w(G[0],['hips','chest','armL','armR'],.035),'cloth','3aa7e0','ffffff',pat=4)
    t=np.linspace(0,2.4*np.pi,46); q=t/t[-1]; G=tube(np.stack([.060*np.cos(t)-.060*(1-q),.02+.17*q,.060*np.sin(t)+.02],1),np.linspace(.030,.016,46),10); part(C,'tail',xf(G,(0,.29,.42)),rg,'hips','skin','ff9ab4',key='ctail',piv=(0,.30,.42)); C['occ']=[('head',(0,0,1.09),.38),('chest',(0,0,.49),.29)]; return C
def wool(c,r,n,rb,cond=lambda c:True,k=.030):
    B=[b for b in ring_balls(np.array(c),np.array(r),n) if cond(b)]
    def f(P):
        d=ell(P,c,np.array(r)*.98)
        for b in B: d=smin(d,sph(P,b,rb),k)
        return d
    return f
def sheep():
    C=start('sheep',.95,hip=.36,neck=.74,Hz=1.09,hr=.38,tr=.32,sx=.325,sz=.61,L1=.200,L2=.190,hs=1.,ra=(.080,.070,.062),lx=.145,lz=.26,az=.075,rl=(.078,.072),torso=[((0,.0,.49),(.31,.29,.29)),((0,.0,.66),(.20,.19,.15))],hand=hand(1.02),foot=shoe((.092,.125,.078)),hw=.66)
    rg,to,le,fe,ar,ha=body(C); sk='f7cfae'
    head=lambda P: smin(smin(ell(P,(0,-.03,1.12),(.375,.365,.375)),ell(P,(0,-.16,.985),(.285,.25,.185)),.15),ell(P,(0,-.27,.985),(.185,.155,.125)),.08)
    g,bald=face(C,head,dict(x=.158,z=1.130,R=(.114,.110,.138),iris='4b8a3f',lid='f2bfa2',out=.40,lash=3),dict(z=.925,w=.110,curve=.04),dict(w=.080,r=.016,col='b98a6a'),(.270,.990,.100),'ff7f8e')
    lo,hi=BX(C); G=iso(g,lo,hi,HB); part(C,'head',G,rg,'head','fur',sk,'fbe3cd',lambda V,N:-ell(V,(0,-.36,.985),(.17,.14,.11))*3,lambda V,N:.007*(.1+.9*bald(V)))
    cp=wool((0,.05,1.16),(.425,.385,.390),130,.088,lambda b:(b[2]>1.355-.0*abs(b[0])) or (b[1]>.10 and b[2]>.86) or (abs(b[0])>.30 and b[2]>1.18 and b[1]>-.12)); eyecut=lambda P: smax(cp(P),-(ell(P,(0,-.30,1.10),(.330,.30,.245))),.05); G=iso(eyecut,(-.66,-.52,.62),(.66,.66,1.74),.0115); part(C,'cap',G,rg,'head','fur',lambda V,N:srgb('fffaf0')*(.97+.03*ss(1.,1.5,V[:,2]))[:,None],fur=.024)
    wl=wool((0,.01,.49),(.375,.345,.335),150,.088,lambda b:b[2]>.18); G=iso(wl,(-.60,-.56,.06),(.60,.58,.98),.0115); part(C,'wool',G,rg,rg.w(G[0],['hips','chest'],.06),'fur','fffaf0',fur=.024)
    G,w,_=limbs_mesh(C,rg,to,le,fe,ar,ha); hf=lambda V: ss(.115,.100,V[:,2])*(np.abs(V[:,0])<.34); part(C,'body',G,rg,w,'fur',lambda V,N:srgb(sk)*(1-hf(V)[:,None])+srgb('8a5f4c')*hf(V)[:,None],fur=lambda V,N:.007*(1-hf(V)))
    for t in'LR':
        a,b=rg.B[rg.ix['arm'+t]],rg.B[rg.ix['fore'+t]]; B=[a['j']+(b['e']-a['j'])*u for u in(.05,.30,.55,.78)]; dr=(b['e']-a['j']); dr/=np.linalg.norm(dr); e1=np.array([0,1.,0]); e2=np.cross(dr,e1); bl=[c+(np.cos(q)*e1+np.sin(q)*e2)*.052 for i,c in enumerate(B) for q in np.arange(4)*1.571+i*.78]
        def sl(P,bl=bl,a=a,b=b):
            d=cap(P,a['j'],a['j']+(b['e']-a['j'])*.8,.078)
            for c in bl: d=smin(d,sph(P,c,.066),.024)
            return d
        c=(a['j']+b['e'])/2; G=iso(sl,c-[.30,.20,.30],c+[.30,.20,.30],.0110); part(C,'sleeve',G,rg,rg.w(G[0],['arm'+t,'fore'+t],.03),'fur','fffaf0',fur=.022)
    ef=lambda P: smax(ell(P,(0,0,.14),(.078,.038,.165)),-ell(P,(0,-.050,.15),(.044,.026,.110)),.014); paw_ears(C,rg,ef,(.355,-.03,1.215),lambda s:R_(1.78,.12),'fur',sk,'ffa9a6',lambda V:(-ell(V,(0,-.040,.15),(.048,.028,.114)))*5,.007,((-.12,-.08,-.06),(.12,.08,.34)),.30)
    np0,_=anchor(head,0,1.045); part(C,'nose',xf(nosegeo(),(0,np0[1]-.012,1.047),None,.80),rg,'head','gloss','e58079'); sc=scarf((0,-.01,.800),(.285,.285),.060,1.0); kn=lambda P: smin(sc(P),smin(ell(loc(P,(.135,-.400,.650),R_(-.20,-.12)),(0,0,0),(.062,.030,.145)),ell(P,(.100,-.345,.765),(.060,.055,.060)),.02),.02); G=iso(kn,(-.42,-.50,.46),(.42,.40,.93),.0092); part(C,'scarf',G,rg,'chest','cloth','a36be0','ffe27a',pat=3)
    b=bow((.215,-.20,1.555),1.25,R_(.28,.35)); G=iso(b,(-.02,-.36,1.38),(.48,-.05,1.74),.0080); part(C,'bow',G,rg,'head','cloth','ff6fae','ffffff',pat=2); C['occ']=[('head',(0,0,1.12),.38),('chest',(0,0,.50),.33)]; return C
def nosegeo(): return iso(lambda P: smax(smin(ell(P,(0,0,.006),(.070,.048,.040)),ell(P,(0,-.004,-.022),(.036,.036,.030)),.03),P[...,2]-.030,.018),(-.10,-.07,-.07),(.10,.07,.05),.0058)
def frog():
    C=start('frog',.84,hip=.33,neck=.63,Hz=.92,hr=.38,tr=.25,sx=.245,sz=.555,L1=.20,L2=.19,hs=1.,ra=(.062,.055,.050),lx=.150,lz=.25,az=.065,rl=(.078,.060),torso=[((0,.0,.43),(.285,.265,.275)),((0,.0,.57),(.20,.18,.14))],hand=hand(1.0,.026,.082,24,3,.040),foot=webfoot,hw=.72)
    rg,to,le,fe,ar,ha=body(C); gc='66cf3d'; eb=[(s*.245,-.085,1.185) for s in(-1,1)]
    head=lambda P: smin(smin(smin(ell(P,(0,0,.965),(.520,.430,.320)),ell(P,(0,-.08,.855),(.455,.375,.205)),.10),sph(P,eb[0],.190),.09),sph(P,eb[1],.190),.09)
    g,bald=face(C,head,dict(x=.248,z=1.215,R=(.146,.140,.156),iris='e08a1a',lid='58c02f',out=.52,turn=.30),dict(z=.905,w=.275,curve=.085),dict(w=.095,r=.018,col='3f8f24'),(.385,.930,.100),'ff8f86',.34)
    lo,hi=BX(C); sp=[(-.14,.20,1.22),(.10,.30,1.17),(.33,.24,1.03),(-.34,.26,1.03),(0,.41,1.00),(-.17,.38,.86),(.22,.37,.85)]; spot=lambda V:np.max([ss(.060,.040,np.linalg.norm(V-np.array(p),axis=1)) for p in sp],0)
    G=iso(g,lo,hi,HB); part(C,'head',G,rg,'head','skin',lambda V,N:srgb(gc)*(1-.28*spot(V))[:,None]*(1+.10*ss(.95,1.25,V[:,2]))[:,None],'e6f7a6',lambda V,N:-smin(ell(V,(0,-.33,.775),(.40,.22,.115)),V[:,2]-.72,.05)*3)
    G,w,_=limbs_mesh(C,rg,to,le,fe,ar,ha,k=.05); part(C,'body',G,rg,w,'skin',gc,'e6f7a6',lambda V,N:-ell(V,(0,-.24,.44),(.215,.16,.235))*3)
    for s in(-1,1): p,n=anchor(head,s*.040,1.045); part(C,'nostril',xf(ballg(16,10),p,None,(.011,.008,.012)),rg,'head','matte','3c8a1f')
    b=bow((0,-.255,.655),1.10,R_(0,.10)); G=iso(b,(-.24,-.34,.54),(.24,-.17,.77),.0075); part(C,'bowtie',G,rg,'chest','cloth','e8372c','ffffff',pat=2); co=scarf((0,0,.665),(.190,.182),.026,1.2); G=iso(co,(-.28,-.28,.58),(.28,.28,.74),.0085); part(C,'collar',G,rg,'chest','cloth','ffffff'); C['occ']=[('head',(0,0,.95),.38),('chest',(0,0,.45),.24)]; return C
def cat():
    C=start('cat',.92,hip=.36,neck=.73,Hz=1.08,hr=.40,tr=.22,sx=.225,sz=.635,L1=.205,L2=.200,hs=1.,ra=(.066,.060,.056),lx=.120,lz=.28,az=.070,rl=(.080,.072),torso=[((0,.0,.48),(.255,.235,.300)),((0,.0,.65),(.18,.17,.15))],hand=hand(1.0),foot=shoe((.092,.140,.074),toes=2),hw=.64)
    rg,to,le,fe,ar,ha=body(C); kc='565a7d'; mu=lambda P: smin(ell(P,(-.072,-.375,.985),(.112,.098,.086)),ell(P,(.072,-.375,.985),(.112,.098,.086)),.045)
    head=lambda P: smin(smin(smin(ell(P,(0,0,1.12),(.440,.400,.375)),ell(P,(-.20,-.10,1.0),(.23,.23,.19)),.15),ell(P,(.20,-.10,1.0),(.23,.23,.19)),.15),mu(P),.055)
    g,bald=face(C,head,dict(x=.180,z=1.130,R=(.124,.115,.140),iris='57b84a',lid='4a4e70',out=.40,lash=2),dict(z=.915,w=.120,curve=.045),dict(w=.080,r=.016,col='2f3250'),(.315,1.000,.095),'9a6f94')
    wh=lambda V:np.max([-ell(V,(0,-.42,.965),(.235,.22,.150)),-ell(V,(0,-.46,1.17),(.050,.25,.24)),-ell(V,(0,-.30,.84),(.26,.24,.12))],0)*4; lo,hi=BX(C); G=iso(g,lo,hi,HB); np0,_=anchor(head,0,1.045); part(C,'head',G,rg,'head','fur',kc,'ffffff',lambda V,N:wh(V),lambda V,N:.022*(.1+.9*bald(V))*(.35+.65*hfade(V,(0,-.44,.98),.10,.2)))
    G,w,_=limbs_mesh(C,rg,to,le,fe,ar,ha); hm=lambda V:handmask(rg,V,.015); part(C,'body',G,rg,w,'fur',kc,'ffffff',lambda V,N:np.max([hm(V),(.150-V[:,2])*6*(np.abs(V[:,0])<.33)-(np.abs(V[:,0])>=.33)*9,-ell(V,(0,-.24,.50),(.155,.15,.24))*3],0),lambda V,N:.018*(1-.5*ss(0,.2,hm(V))))
    def ce(P): w=.158*(1-np.clip(P[...,2]/.31,0,1)**1.15)+.016; d=np.maximum(np.abs(P[...,0])-w,np.abs(P[...,1])-.040*(1-.5*np.clip(P[...,2]/.3,0,1))); d=smax(d,P[...,2]-.275,.05); d=smax(d*.85,-P[...,2]-.07,.02)-.014; return smax(d,-ell(P,(0,-.060,.10),(.085*1.,.034,.150)),.016)
    paw_ears(C,rg,ce,(.262,-.015,1.395),lambda s:R_(.32,-.02,-.10),'fur',kc,'ff9db4',lambda V:(-ell(V,(0,-.050,.10),(.090,.036,.155)))*5,.012,((-.23,-.10,-.12),(.23,.10,.34)),.30); part(C,'nose',xf(nosegeo(),(0,np0[1]-.010,1.050),None,.62),rg,'head','gloss','ff7f9c'); t=np.linspace(0,1,10)
    for s in(-1,1):
        for dz,a in((.030,.20),(-.004,.0),(-.038,-.20)): part(C,'whisk',xf(tube(np.stack([.27*t,0*t,-.03*t*t],1),np.linspace(.0062,.0026,10),6,2),(s*.150,-.425,.985+dz),None,(1,1,1)) if s>0 else mir(xf(tube(np.stack([.27*t,0*t,-.03*t*t],1),np.linspace(.0062,.0026,10),6,2),(.150,-.425,.985+dz),R_(-a,0,.25))),rg,'head','matte','ffffff') if s<0 else part(C,'whisk',xf(tube(np.stack([.27*t,0*t,-.03*t*t],1),np.linspace(.0062,.0026,10),6,2),(.150,-.425,.985+dz),R_(-a,0,.25)),rg,'head','matte','ffffff')
    tail(C,rg,(0,.21,.30),[(0,.13,-.03),(0,.25,.04),(0,.33,.18),(0,.36,.34),(0,.35,.50)],.046,kc,.022,seg=34,taper=.92,mask=lambda u:(u-.80)*8,cB='ffffff'); sc=scarf((0,0,.755),(.185,.178),.030,1.2); G=iso(sc,(-.28,-.28,.66),(.28,.28,.84),.0085); part(C,'collar',G,rg,'chest','cloth','ffb52e'); b=bow((0,-.225,.735),1.15,R_(0,.12)); G=iso(b,(-.26,-.34,.60),(.26,-.12,.86),.0078); part(C,'bow',G,rg,'chest','cloth','ffb52e','ffffff',pat=2); C['occ']=[('head',(0,0,1.10),.38),('chest',(0,0,.50),.21)]; return C
def mir(g): V,N,F,a=g; return V*[-1,1,1],N*[-1,1,1],F[:,::-1],a
def lion():
    C=start('lion',1.10,hip=.37,neck=.77,Hz=1.13,hr=.40,tr=.26,sx=.265,sz=.67,L1=.215,L2=.205,hs=1.1,ra=(.078,.072,.066),lx=.140,lz=.30,az=.080,rl=(.094,.086),torso=[((0,.0,.50),(.300,.270,.315)),((0,.0,.68),(.21,.19,.16))],hand=hand(1.12),foot=shoe((.112,.160,.088),toes=2,groove=.012),hw=.60)
    rg,to,le,fe,ar,ha=body(C); lc='ffbf45'; mu=lambda P: smin(smin(ell(P,(-.085,-.370,1.015),(.132,.115,.104)),ell(P,(.085,-.370,1.015),(.132,.115,.104)),.045),ell(P,(0,-.30,.925),(.130,.12,.075)),.04)
    head=lambda P: smin(smin(ell(P,(0,0,1.165),(.415,.385,.375)),ell(P,(0,-.07,1.045),(.375,.32,.22)),.14),mu(P),.055)
    g,bald=face(C,head,dict(x=.168,z=1.185,R=(.116,.110,.138),iris='6b3d1c',lid='f0a42e',out=.40),dict(z=.930,w=.140,curve=.05),dict(w=.088,r=.022,col='b3541a'),(.305,1.050,.105),'ff8a5a')
    mz=lambda V: -np.min([ell(V,(-.085,-.39,1.015),(.140,.13,.112)),ell(V,(.085,-.39,1.015),(.140,.13,.112)),ell(V,(0,-.33,.925),(.150,.14,.090))],0)*4; lo,hi=BX(C); np0,_=anchor(head,0,1.095); G=iso(g,lo,hi,HB); part(C,'head',G,rg,'head','fur',lc,'fff0cf',lambda V,N:mz(V),lambda V,N:.018*(.1+.9*bald(V))*(.35+.65*hfade(V,(0,-.44,1.0),.10,.2)))
    def mane(P):
        d=np.full(P.shape[:-1],9.,'f4')
        for i in range(17): a=2*np.pi*i/17+.1; u=np.array([np.cos(a),0,np.sin(a)]); c=A_(0,.035,1.16)+u*[.465,1,.455]; d=smin(d,cap(P,c-u*.02,c+u*.115+[0,-.03,0],.108,.050),.045)
        for i in range(13): a=2*np.pi*i/13; u=np.array([np.cos(a),0,np.sin(a)]); c=A_(0,.23,1.15)+u*[.39,1,.39]; d=smin(d,cap(P,c,c+u*.10+[0,.05,0],.125,.070),.06)
        for i in range(8): a=2*np.pi*i/8; u=np.array([np.cos(a),0,np.sin(a)]); d=smin(d,sph(P,A_(0,.36,1.13)+u*.20,.15),.07)
        d=smin(d,ell(P,(0,.32,1.12),(.30,.17,.30)),.08); return smax(d,-ell(P,(0,-.17,1.15),(.375,.36,.36)),.05)
    G=iso(mane,(-.74,-.26,.46),(.74,.66,1.86),.0135); ang=lambda V: np.arctan2(V[:,2]-1.16,V[:,0]); part(C,'mane',G,rg,'head','fur',lambda V,N:srgb('c9601a')*(.92+.16*ss(.9,1.6,V[:,2]))[:,None],'f08f2c',lambda V,N:(np.cos((ang(V)-.1)*17)-.45)*.7,.055,key='mane')
    paw_ears(C,rg,lambda P: smax(ell(P,(0,0,.07),(.108,.050,.110)),-ell(P,(0,-.055,.078),(.064,.030,.066)),.016),(.325,-.07,1.505),lambda s:R_(.55,.05,-.10),'fur',lc,'ffdca6',lambda V:(-ell(V,(0,-.045,.078),(.068,.032,.070)))*5,.016,((-.16,-.10,-.08),(.16,.10,.22)),.18)
    G,w,_=limbs_mesh(C,rg,to,le,fe,ar,ha); hm=lambda V:handmask(rg,V,.01); part(C,'body',G,rg,w,'fur',lc,'fff0cf',lambda V,N:np.max([hm(V),-ell(V,(0,-.27,.48),(.20,.16,.24))*3],0),lambda V,N:.016*(1-.5*ss(0,.2,hm(V)))); part(C,'nose',xf(nosegeo(),(0,np0[1]-.016,1.100),None,1.0),rg,'head','gloss','7a3b2a')
    tail(C,rg,(0,.24,.32),[(0,.14,-.02),(0,.28,.05),(0,.38,.19),(0,.43,.36)],.030,lc,.012,tuft=('c9601a',.070,.036),seg=30); sc=scarf((0,-.01,.790),(.225,.215),.050,1.0); kn=lambda P: smin(smin(sc(P),ell(P,(0,-.255,.755),(.050,.045,.050)),.02),np.minimum(ell(loc(P,(-.055,-.275,.670),R_(.38,.10)),(0,0,0),(.050,.022,.090)),ell(loc(P,(.055,-.275,.670),R_(-.38,.10)),(0,0,0),(.050,.022,.090))),.02); G=iso(kn,(-.36,-.40,.52),(.36,.34,.92),.0088); part(C,'bandana',G,rg,'chest','cloth','2f9e5b','fff3c4',pat=2); C['occ']=[('head',(0,.05,1.13),.46),('chest',(0,0,.54),.25)]; return C
def elephant():
    C=start('elephant',1.42,hip=.40,neck=.83,Hz=1.21,hr=.44,tr=.36,sx=.345,sz=.71,L1=.220,L2=.200,hs=1.15,ra=(.112,.104,.096),lx=.200,lz=.33,az=.10,rl=(.140,.132),torso=[((0,.02,.54),(.415,.380,.365)),((0,.0,.74),(.27,.25,.18))],hand=hand(1.25,.040,.052,17),foot=shoe((.150,.175,.105),dy=-.035),hw=.62)
    rg,to,le,fe,ar,ha=body(C); ec='8fb0e6'
    head=lambda P: smin(smin(smin(ell(P,(0,0,1.26),(.420,.405,.400)),ell(P,(-.19,-.10,1.12),(.225,.24,.20)),.16),ell(P,(.19,-.10,1.12),(.225,.24,.20)),.16),ell(P,(0,-.32,1.175),(.150,.13,.135)),.10)
    g,bald=face(C,head,dict(x=.205,z=1.305,R=(.108,.104,.130),iris='5b3416',lid='7c9ed8',out=.40),dict(z=.985,w=.120,curve=.04),dict(w=.080,r=.017,col='4f6fa8'),(.330,1.130,.105),'ff8fa6')
    lo,hi=BX(C); G=iso(g,lo,hi,HB); part(C,'head',G,rg,'head','fur',lambda V,N:srgb(ec)*(1+.06*ss(1.2,1.6,V[:,2]))[:,None],'b9d0f5',lambda V,N:-1+0*V[:,0],lambda V,N:.006*(.1+.9*bald(V)))
    G,w,_=limbs_mesh(C,rg,to,le,fe,ar,ha,(-.96,-.52,-.02),(.96,.52,1.05),.0112,.09); part(C,'body',G,rg,w,'fur',ec,'c2d7f8',lambda V,N:-ell(V,(0,-.34,.52),(.27,.20,.27))*3,.006)
    for s in(-1,1):
        for k in(-1,0,1): p=A_(s*.200*1.08+k*.078,-.035-.168+abs(k)*.030,.052); part(C,'nail',xf(ballg(18,12),p,None,(.032,.018,.030)),rg,'footL' if s<0 else 'footR','gloss','fff0dc')
    # trunk: a tube on six bones, hanging in front of the mouth in rest
    b,_=anchor(head,0,1.205); P=np.array([[0,b[1]+.10,1.21],[0,b[1]-.02,1.175],[0,b[1]-.105,1.075],[0,b[1]-.135,.950],[0,b[1]-.135,.825],[0,b[1]-.155,.710],[0,b[1]-.205,.625]]); n=len(P)-1; nm=[]
    for i in range(n): rg.bone(f'trunk{i}','head' if i==0 else f'trunk{i-1}',P[i],P[i+1],.09); nm.append(f'trunk{i}')
    m=72; t=np.linspace(0,n,m); Q=np.stack([np.interp(t,np.arange(n+1),P[:,k]) for k in range(3)],1)
    for _ in range(30): Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4
    u=t/n; rr=.128*(1-.50*u)+.0055*np.abs(np.sin(u*34))*(1-.4*u); rr[-4:]*=np.array([1.02,1.06,1.10,1.08]); V,N,F,a=tube(Q,rr,24,6); ix=np.concatenate([np.zeros(6*24),np.repeat(np.linspace(0,n-1e-3,m),24),np.full(6*24,n-1e-3)]); k=np.clip(ix-.5,0,n-1); a0=np.floor(k).astype(int); f=ss(0,1,k-a0); ids=np.array([rg.ix[x] for x in nm]); bi=np.zeros((len(V),4),'f4'); w=np.zeros((len(V),4),'f4'); bi[:,0]=ids[a0]; bi[:,1]=ids[np.minimum(a0+1,n-1)]; w[:,1]=f; w[:,0]=1-f; tipm=ix>n-.02; part(C,'trunk',(V,N,F,a),rg,(bi,w),'fur',lambda V_,N_:srgb(ec)*(1-.10*(np.repeat(np.r_[np.zeros(6),np.abs(np.sin(u*34))<.35,np.zeros(6)],24))[:,None]),'ffb7c9',lambda V_,N_:np.where(np.arange(len(V))>=(6+m+3)*24,1.,-1.),.004)
    def ear(P):
        X,Z=P[...,0],P[...,2]; d=(np.sqrt(((X-.27)/.30)**2+((Z-.02)/.35)**2)-1)*.29; d=smin(d,(np.sqrt(((X-.24)/.20)**2+((Z+.23)/.23)**2)-1)*.19,.09); y=P[...,1]-.06*np.sin(X*4.6)-.03*np.sin(Z*5); return smax(d,np.abs(y)-.034+.010*ss(.0,-.12,d),.035)
    er=lambda V:-(np.sqrt(((V[:,0]-.28)/.225)**2+((V[:,2]+.0)/.285)**2)-1)*1.4
    for s,t in((-1,'L'),(1,'R')):
        G=iso(ear,(-.10,-.16,-.56),(.66,.18,.44),.0125); M=R_(0,0,-.42); V,N,F,a=xf(G,(.335,.06,1.265),M); im=np.where(N[:,1]<-.2,er(G[0]),-1.);
        if s<0: V=V*[-1,1,1];N=N*[-1,1,1];F=F[:,::-1]
        ax=(M@A_(1.,0,0))*[s,1,1]; p=A_(s*.335,.06,1.265); rg.bone('ear'+t,'head',p,p+ax*.24,.05); rg.bone('tip'+t,'ear'+t,p+ax*.24,p+ax*.5,.05); part(C,'ear'+t,(V,N,F,a),rg,rg.chain(V,['ear'+t,'tip'+t],lambda X:(X-p)@ax),'fur',ec,'ffb7c9',(lambda q:(lambda V_,N_:q))(im),.006)
    q=np.linspace(0,1,14)
    for s in(-1,1): part(C,'tusk',xf(tube(np.stack([s*.03*q,-.15*q,.10*q*q-.02],1),.036*(1-q)**.6+.012,14),(s*.135,-.335,1.045)),rg,'head','gloss','fff6e0')
    for x,r in((-.035,-.40),(0,.0),(.035,.40)): part(C,'hair',xf(tube(np.stack([0*q,-.05*q*q,.17*q-.02],1),.022*(1-q)+.007,8),(x,-.04,1.645),R_(r,0)),rg,'head','matte','5f80b8')
    sf=shirt(C,rg,to,.40,.026,.86); G=iso(sf,(-.72,-.48,.34),(.72,.50,.96),.0105); part(C,'shirt',G,rg,rg.w(G[0],['hips','chest','armL','armR'],.045),'cloth','ffb52e','fff6e0',pat=4)
    t=np.linspace(0,1,12); tail(C,rg,(0,.37,.44),[(0,.09,-.05),(0,.14,-.17),(0,.15,-.29)],.022,ec,.004,tuft=('5f80b8',.036,.022)); C['occ']=[('head',(0,0,1.24),.38),('chest',(0,0,.58),.36)]; return C
CAST=dict(pip=pip,cow=cow,pig=pig,sheep=sheep,frog=frog,cat=cat,lion=lion,elephant=elephant)
def hat():
    "straw hat, worn by Pip; origin at the middle of the band"
    w=lambda a,r:.020*np.sin(a*3+.6)*np.clip((r-.20)/.2,0,1)+.012*np.sin(a*7)*np.clip((r-.24)/.2,0,1); P=[(.455,-.012),(.462,-.004),(.455,.006),(.36,.004),(.27,.012),(.236,.030),(.232,.09),(.222,.16),(.19,.205),(.12,.222),(.06,.212),(0,.206)]; g=lathe(P[::-1]+[(0,.196)] if False else P,72,w); u=lathe([(.455,-.012),(.36,-.010),(.27,-.004),(.225,.02),(.21,.15),(0,.19)],72,w); return g,u
if __name__=='__main__':
    n=sys.argv[1]; low=len(sys.argv)>2 and sys.argv[2]=='low'; LOD=1.65 if low else 1.; globals()['LOD']=LOD; t=time.time(); os.makedirs('mesh',exist_ok=True); C=CAST[n](); C.pop('fn',None); C['rig']=dict(B=C['rig'].B,ix=C['rig'].ix); C['q']={k:v for k,v in C['q'].items() if not callable(v)}; pickle.dump(C,open(f"mesh/{n}{'_low' if low else ''}.pkl",'wb')); print(n,'low' if low else 'fine','verts',sum(len(p['v']) for p in C['parts']),'parts',len(C['parts']),'bones',len(C['rig']['B']),f'{time.time()-t:.0f}s',flush=True)
