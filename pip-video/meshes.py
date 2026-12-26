"""SDF-modelled plush characters -> triangle meshes with colour, mask, AO and fur length."""
import numpy as np, sys, pickle, time
from skimage.measure import marching_cubes
def srgb(h):
    c=np.array([int(h[i:i+2],16)/255 for i in (0,2,4)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def ell(P,c,r):
    q=(P-np.array(c)); r=np.array(r,float); a=np.linalg.norm(q/r,axis=-1); b=np.linalg.norm(q/(r*r),axis=-1); return a*(a-1)/np.maximum(b,1e-6)
def sph(P,c,r): return np.linalg.norm(P-np.array(c),axis=-1)-r
def cap(P,a,b,ra,rb):
    a=np.array(a,float);b=np.array(b,float);pa=P-a;ba=b-a;h=np.clip((pa@ba)/(ba@ba),0,1); return np.linalg.norm(pa-h[...,None]*ba,axis=-1)-(ra+(rb-ra)*h)
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k): return -smin(-a,-b,k)
def ss(e0,e1,x): t=np.clip((x-e0)/(e1-e0),0,1); return t*t*(3-2*t)
def rotz(P,a): c,s=np.cos(a),np.sin(a); return np.stack([P[...,0]*c-P[...,1]*s,P[...,0]*s+P[...,1]*c,P[...,2]],-1)
def rotx(P,a): c,s=np.cos(a),np.sin(a); return np.stack([P[...,0],P[...,1]*c-P[...,2]*s,P[...,1]*s+P[...,2]*c],-1)
def roty(P,a): c,s=np.cos(a),np.sin(a); return np.stack([P[...,0]*c+P[...,2]*s,P[...,1],-P[...,0]*s+P[...,2]*c],-1)
def mesh(f,lo,hi,h,colA,colB=None,mask=None,fur=0.,furf=None,colf=None,ao=True):
    lo=np.array(lo,float);hi=np.array(hi,float); n=np.ceil((hi-lo)/h).astype(int)+1
    ax=[lo[i]+h*np.arange(n[i]) for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).astype('f4')
    D=f(G); V,F,_,_=marching_cubes(D,0.0,spacing=(h,h,h)); V=V+lo; e=1.5e-3
    N=np.stack([f(V+np.eye(3)[i]*e)-f(V-np.eye(3)[i]*e) for i in range(3)],-1); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    # consistent winding (outward)
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); flip=np.einsum('ij,ij->i',fn,N[F].mean(1))<0; F[flip]=F[flip][:,::-1]
    A=np.ones(len(V))
    if ao:
        for d,w in((.05,.35),(.12,.4),(.26,.45)): A*=1-w*(1-np.clip(f(V+N*d)/d,0,1))
    cA=np.broadcast_to(srgb(colA),V.shape).copy() if isinstance(colA,str) else colA(V,N)
    if colf is not None: cA=colf(V,N,cA)
    cB=np.broadcast_to(srgb(colB),V.shape) if colB else cA
    M=mask(V) if mask is not None else np.full(len(V),-1.)
    L=np.full(len(V),fur) if furf is None else furf(V,N)
    vb=np.hstack([V,N,cA,cB,M[:,None],A[:,None],L[:,None]]).astype('f4'); return dict(v=vb,f=F.astype('i4'))
def anchor(f,x,z,y0=-1.6):
    p=np.array([x,y0,z],float)
    for _ in range(80):
        d=float(f(p[None])[0]); p[1]+=d*.8
        if abs(d)<5e-4: break
    e=1e-3; n=np.array([float(f((p+np.eye(3)[i]*e)[None])[0]-f((p-np.eye(3)[i]*e)[None])[0]) for i in range(3)]); n/=np.linalg.norm(n); return p,n
def frame_from(p,n,s=(1,1,1),roll=0,up=(0,0,1)):
    """matrix: local -Y -> n, local Z -> up"""
    y=-np.array(n); u=np.array(up,float); x=np.cross(y,u); x/=np.linalg.norm(x); z=np.cross(x,y); c,sn=np.cos(roll),np.sin(roll); x,z=x*c+z*sn,z*c-x*sn
    M=np.eye(4); M[:3,0]=x*s[0]; M[:3,1]=y*s[1]; M[:3,2]=z*s[2]; M[:3,3]=p; return M
def T(x,y,z): M=np.eye(4); M[:3,3]=(x,y,z); return M
def fade_eyes(V,pts,L,r0=.075,r1=.15,lo=.15):
    d=np.min([np.linalg.norm((V-np.array(p))*np.array([1,.6,.85]),axis=1) for p in pts],0); return L*(lo+(1-lo)*ss(r0,r1,d))

# ---- shared small meshes ----
def tube(path,rad,seg=12,capn=5):
    path=np.array(path,float); n=len(path); rad=np.broadcast_to(rad,n); t=np.gradient(path,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; ref=np.array([0,1.,0]); V=[];N=[]
    # rounded caps by extra rings
    P=[];R=[];Tn=[]
    for k in range(capn,0,-1): a=k/capn*np.pi/2; P.append(path[0]-t[0]*rad[0]*np.sin(a)); R.append(rad[0]*np.cos(a)); Tn.append(t[0])
    for i in range(n): P.append(path[i]);R.append(rad[i]);Tn.append(t[i])
    for k in range(1,capn+1): a=k/capn*np.pi/2; P.append(path[-1]+t[-1]*rad[-1]*np.sin(a)); R.append(rad[-1]*np.cos(a)); Tn.append(t[-1])
    P=np.array(P);R=np.maximum(np.array(R),1e-4);Tn=np.array(Tn); a=np.linspace(0,2*np.pi,seg,endpoint=False)
    for i in range(len(P)):
        u=np.cross(Tn[i],ref); u/=np.linalg.norm(u)+1e-9; w=np.cross(Tn[i],u); d=np.cos(a)[:,None]*u+np.sin(a)[:,None]*w; V.append(P[i]+d*R[i]); sl=0
        ax=0 if capn<i<len(P)-capn-1 else (-1 if i<=capn else 1)*abs(np.sin((capn-i if i<=capn else i-(len(P)-capn-1))/capn*np.pi/2)); nn=d*np.sqrt(max(0,1-ax*ax))+Tn[i]*ax; N.append(nn/np.linalg.norm(nn,axis=1)[:,None])
    V=np.vstack(V);N=np.vstack(N); m=len(P); F=[]
    for i in range(m-1):
        for j in range(seg): a0=i*seg+j;a1=i*seg+(j+1)%seg;b0=a0+seg;b1=a1+seg; F+=[[a0,a1,b1],[a0,b1,b0]]
    F=np.array(F); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); flip=np.einsum('ij,ij->i',fn,N[F].mean(1))<0; F[flip]=F[flip][:,::-1]; return V,N,F
def pack(V,N,F,c,cB=None,M=None,L=0.,A=None):
    cA=np.broadcast_to(srgb(c) if isinstance(c,str) else c,V.shape); cb=cA if cB is None else np.broadcast_to(srgb(cB),V.shape); n=len(V)
    return dict(v=np.hstack([V,N,cA,cb,(np.full(n,-1.) if M is None else M)[:,None],(np.ones(n) if A is None else A)[:,None],np.full((n,1),L)]).astype('f4'),f=np.asarray(F).astype('i4'))
def uv_sphere(nu=40,nv=24):
    u,v=np.meshgrid(np.linspace(0,2*np.pi,nu),np.linspace(0,np.pi,nv)); P=np.stack([np.sin(v)*np.cos(u),np.sin(v)*np.sin(u),np.cos(v)],-1).reshape(-1,3); I=np.arange(nu*nv).reshape(nv,nu); a,b,c,d=I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[:-1,1:].ravel(),I[1:,1:].ravel(); F=np.concatenate([np.stack([a,b,c],1),np.stack([b,d,c],1)])
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); fl=np.einsum('ij,ij->i',fn,P[F].mean(1))<0; F[fl]=F[fl][:,::-1]; return P,F
def shared():
    S={}; P,F=uv_sphere(); S['ball']=pack(P,P,F,'ffffff')
    a=np.linspace(np.radians(18),np.radians(162),26); S['arc']=pack(*tube(np.stack([np.cos(a),0*a,np.sin(a)-.5],1),.17,10),'241a1e')      # ^ eye / smile when flipped
    a=np.linspace(np.radians(200),np.radians(340),26); S['smile']=pack(*tube(np.stack([np.cos(a),0*a,np.sin(a)+.6],1),.11,10),'3a2226')
    S['brow']=pack(*tube(np.stack([np.linspace(-1,1,12),0*np.zeros(12),.22*(1-np.linspace(-1,1,12)**2)],1),np.concatenate([np.linspace(.10,.19,6),np.linspace(.19,.11,6)]),10),'4a2f22')
    # open mouth: D-shape, unit half-width 1, height 1 downwards, slightly domed
    nr,na=10,48; V=[];N=[]
    for i in range(nr+1):
        r=i/nr
        for j in range(na):
            t=2*np.pi*j/na; x=np.cos(t); z=np.sin(t); z=z*.16 if z>0 else z; V.append([x*r,-.10*(1-r*r),z*r]); N.append([.25*x*r,-1,.2*z*r])
    V=np.array(V);N=np.array(N);N/=np.linalg.norm(N,axis=1)[:,None]; F=[]
    for i in range(nr):
        for j in range(na): a0=i*na+j;a1=i*na+(j+1)%na; F+=[[a0,a0+na,a1+na],[a0,a1+na,a1]]
    S['mouth']=pack(V,N,F,'ffffff'); return S
def egg_mesh(nu=128,nv=96):
    t=np.linspace(0,np.pi,nv); z=.5*(1-np.cos(t)); r=.385*np.sin(t)*(1+.17*np.cos(t)); a=np.linspace(0,2*np.pi,nu); V=np.stack([np.outer(r,np.cos(a)),np.outer(r,np.sin(a)),np.outer(z,np.ones(nu))],-1).reshape(-1,3)
    dr=np.gradient(r,t);dz=np.gradient(z,t); N=np.stack([np.outer(dz,np.cos(a)),np.outer(dz,np.sin(a)),np.outer(-dr,np.ones(nu))],-1).reshape(-1,3); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; N[:nu]=[0,0,-1]; N[-nu:]=[0,0,1]
    I=np.arange(nu*nv).reshape(nv,nu); a0,b0,c0,d0=I[:-1,:-1].ravel(),I[1:,:-1].ravel(),I[:-1,1:].ravel(),I[1:,1:].ravel(); F=np.concatenate([np.stack([a0,c0,b0],1),np.stack([b0,c0,d0],1)]); return pack(V,N,F,'ffffff')
H=.0165
def arm(col,L=.30,r0=.078,r1=.105,fur=.026,paw=None,h=.015):
    f=lambda P: cap(P,(0,0,0),(0,0,-L),r0,r1); m=(lambda V:-(V[:,2]+L*.72)*4) if paw else None
    return mesh(f,(-.16,-.16,-L-.16),(.16,.16,.14),h,col,paw,m,fur)
def foot(col,r=(.125,.17,.085),fur=.018,pad=None,h=.015):
    f=lambda P: smax(ell(P,(0,-.05,.055),r),-P[...,2]+.0,.03); return mesh(f,(-.18,-.27,-.03),(.18,.17,.17),h,col,None,None,fur)
def chibi(head=(.50,.45,.43),hz=.93,torso=(.36,.32,.38),tz=.39,k=.2,extra=None):
    def f(P):
        d=smin(ell(P,(0,0,hz),head),ell(P,(0,.02,tz),torso),k); return extra(P,d) if extra else d
    return f
LO,HI=(-.75,-.75,-.08),(.75,.75,1.6)

def build():
    C={}
    def char(name,f,parts,eyes,height,neck=(.52,.72),cheeks=None,cheekcol='ff8f9c',**kw): C[name]=dict(parts=parts,eyes=eyes,height=height,neck=neck,cheeks=cheeks or [],cheekcol=srgb(cheekcol),**kw)
    def eyepair(f,x,z,s,**kw): 
        out=[]
        for sg in(-1,1):
            p,n=anchor(f,sg*x,z); bh=np.linspace(s[2]*1.05,s[2]*1.42+.13,9); B_=[anchor(f,sg*x,z+h) for h in bh]      # brow rail: points on the head above the eye
            out.append(dict(p=p+n*.012,n=n,s=s,side=sg,bh=bh,bp=np.array([b[0] for b in B_]),bn=np.array([b[1] for b in B_]),**kw))
        return out
    P=dict  # part record: mesh, mat, attach, M (rest matrix), key (animated joint), L (bend length)
    # ---------------- PIP the chick ----------------
    def f(Q): return smin(ell(Q,(0,0,.86),(.445,.415,.40)),ell(Q,(0,.03,.52),(.47,.44,.41)),.30)
    ey=eyepair(f,.185,.93,(.088,.05,.118)); pts=[e['p'] for e in ey]+[anchor(f,0,.80)[0]]
    bw=[anchor(f,e['side']*.185+dx,.93+.118*1.42+dh)[0] for e in ey for dx in(-.045,0,.045) for dh in(0,.045)]      # short fur under the eyebrows
    body=mesh(f,LO,HI,H,'ffc81e','fff0a6',lambda V:-ell(V,(0,-.32,.42),(.27,.24,.30))*3,.05,lambda V,N:fade_eyes(V,bw,fade_eyes(V,pts,np.full(len(V),.052),.09,.17,.12),.03,.085,.42),lambda V,N,c:c*(1+.10*ss(.5,1.2,V[:,2]))[:,None])
    bp,bn=anchor(f,0,.80)
    def bk(up):
        s=1 if up else -1
        def g(Q): q=Q.copy(); taper=np.clip((-q[...,1])/.24,0,1); r=.115*(1-taper**1.5)+.012; d=np.sqrt((q[...,0]/1.25)**2+(q[...,2]-s*.012-(.02*taper if up else 0))**2)-r; d=smax(d,-q[...,1]-.235,.03); d=smax(d,q[...,1]-.08,.02); return smax(d*.8,-s*q[...,2],.012)
        return mesh(g,(-.2,-.3,-.16),(.2,.12,.16),.0085,'ff8a1a' if up else 'f4780f',None,None,0)
    def wing(Q):
        d=ell(Q,(0,0,-.17),(.055,.145,.21))
        for y,z,r in((-.075,-.335,.062),(.0,-.375,.066),(.075,-.34,.06)): d=smin(d,ell(Q,(0,y,z),(.042,r,.095)),.045)
        return d
    wm=mesh(wing,(-.12,-.24,-.52),(.12,.24,.1),.0125,'ffc01a',None,None,.034)
    def ft(Q):
        d=ell(Q,(0,-.01,.035),(.075,.085,.045))
        for x,y in((-.085,-.13),(0,-.165),(.085,-.13)): d=smin(d,cap(Q,(x*.25,-.02,.035),(x,y,.03),.034,.036),.03)
        d=smin(d,cap(Q,(0,.03,.04),(0,.03,.30),.034,.032),.04); return smax(d,-Q[...,2],.01)
    fm=mesh(ft,(-.17,-.25,-.02),(.17,.13,.36),.0115,'ff8a1a',None,None,0,lambda V,N:ss(.065,.10,V[:,2])*ss(-.10,-.05,V[:,1]))      # last: no highlight on the ankle under the fur
    tuft=pack(*tube(np.stack([0*np.linspace(0,1,14),.0*np.linspace(0,1,14),np.linspace(-.04,.25,14)],1),.040*np.sqrt(np.clip(1-np.linspace(0,1,14)**2.2,.02,1)),12),'ffc81e',L=.03)
    tail=pack(*tube(np.stack([0*np.linspace(0,1,12),np.linspace(-.05,.2,12),np.linspace(0,.12,12)],1),.075*np.sqrt(np.clip(1-np.linspace(0,1,12)**2,.03,1)),12),'ffc01a',L=.035)
    tp=[P(mesh='pip_tuft',mat='fur',attach='head',M=T(x,.0,1.225)@M2(ry,rx),key='tuft',L=.25) for x,ry,rx in((-.045,-.45,0),(0,0,-.12),(.045,.45,.0))]
    char('pip',f,[P(mesh='pip_body',mat='fur',attach='auto',M=np.eye(4)),P(mesh='pip_beaku',mat='gloss',attach='head',M=T(0,bp[1]+.035,.815)@M2(0,.02),key='beaku'),P(mesh='pip_beakl',mat='gloss',attach='head',M=T(0,bp[1]+.035,.808),key='beakl'),
        P(mesh='pip_wing',mat='fur',attach='body',M=T(-.445,.02,.72),key='armL'),P(mesh='pip_wing',mat='fur',attach='body',M=T(.445,.02,.72),key='armR'),P(mesh='pip_foot',mat='gloss',attach='root',M=T(-.17,.0,0),key='footL'),P(mesh='pip_foot',mat='gloss',attach='root',M=T(.17,.0,0),key='footR'),P(mesh='pip_tail',mat='fur',attach='body',M=T(0,.42,.40),key='tail')]+tp,
        ey,1.27,(.55,.86),[(-.315,-.33,.775),(.315,-.33,.775)],'ff8a5a',brow=True,beak=True,mouthp=(np.array([0,bp[1]-.02,.81]),bn),browcol='7a4a12')
    M_=dict(pip_body=body,pip_beaku=bk(True),pip_beakl=bk(False),pip_wing=wm,pip_foot=fm,pip_tuft=tuft,pip_tail=tail)
    def limbs(n,arms=.335,az=.60,fx=.165,ay=-.02): return [P(mesh=f'{n}_arm',mat='fur',attach='body',M=T(-arms,ay,az),key='armL'),P(mesh=f'{n}_arm',mat='fur',attach='body',M=T(arms,ay,az),key='armR'),P(mesh=f'{n}_foot',mat='fur',attach='root',M=T(-fx,-.05,0),key='footL'),P(mesh=f'{n}_foot',mat='fur',attach='root',M=T(fx,-.05,0),key='footR')]
    B=lambda n:P(mesh=f'{n}_body',mat='fur',attach='auto',M=np.eye(4))
    # ---------------- PIG ----------------
    f=chibi(); ey=eyepair(f,.205,.985,(.066,.042,.09)); sp,sn=anchor(f,0,.86); mp=anchor(f,0,.70); pts=[e['p'] for e in ey]
    M_['pig_body']=mesh(f,LO,HI,H,'ffa3bb','ffd0db',lambda V:-ell(V,(0,-.27,.36),(.235,.20,.25))*3,.022,lambda V,N:fade_eyes(V,pts,np.full(len(V),.022),.07,.12)); 
    sf=lambda Q: smax(np.sqrt((Q[...,0]/1.22)**2+Q[...,2]**2)-.135,np.abs(Q[...,1])-.075,.05); M_['pig_snout']=mesh(sf,(-.24,-.15,-.2),(.24,.15,.2),.011,'ff86a6',None,None,0)
    ef=lambda Q: smax(ell(Q,(0,0,.12),(.125,.045,.19)),-(Q[...,2]+.02),.03); M_['pig_ear']=mesh(ef,(-.18,-.1,-.06),(.18,.1,.36),.0125,'ff9ab4','ff7a9d',lambda V:(-ell(V,(0,-.045,.12),(.075,.035,.125)))*3,.012)
    a=np.linspace(0,2.6*np.pi,60); M_['pig_tail']=pack(*tube(np.stack([.055*np.cos(a),.02+.16*a/a[-1],.055*np.sin(a)],1),np.linspace(.028,.018,60),10),'ff9ab4')
    M_['pig_arm']=arm('ffa3bb',paw='f07c9c'); M_['pig_foot']=foot('f58ba8')
    dot=[P(mesh='ball',mat='matte',attach='head',M=T(sx*.055,sp[1]-.105,.865)@np.diag([.026,.016,.040,1]),col=srgb('b94a6a')) for sx in(-1,1)]
    char('pig',f,[B('pig'),P(mesh='pig_snout',mat='skin',attach='head',M=T(0,sp[1]-.03,.862),key='nose')]+dot+[P(mesh='pig_ear',mat='fur',attach='head',M=T(-.27,-.06,1.23)@M2(-.42,.55),key='earL',L=.3),P(mesh='pig_ear',mat='fur',attach='head',M=T(.27,-.06,1.23)@M2(.42,.55),key='earR',L=.3),P(mesh='pig_tail',mat='skin',attach='body',M=T(0,.32,.42),key='tail')]+limbs('pig'),ey,1.36,cheeks=[(-.335,-.31,.83),(.335,-.31,.83)],cheekcol='ff5f86',mouthp=mp,mouthw=.125)
    # ---------------- COW ----------------
    def cx(Q,d): return smin(d,ell(Q,(0,-.36,.80),(.275,.17,.185)),.07)
    f=chibi(extra=cx); ey=eyepair(f,.20,1.05,(.066,.042,.092)); pts=[e['p'] for e in ey]; mp=anchor(f,0,.72)
    def patch(V): return np.max([-ell(V,(-.27,-.22,1.10),(.235,.30,.235)),-ell(V,(.30,.25,.62),(.24,.28,.30)),-ell(V,(-.30,.22,.35),(.22,.24,.20)),-ell(V,(.05,.42,1.12),(.26,.25,.24)),-ell(V,(.30,-.12,.22),(.13,.2,.13))],0)*3
    muz=lambda V:ss(.03,-.03,ell(V,(0,-.40,.80),(.285,.20,.19)))
    M_['cow_body']=mesh(f,LO,HI,H,'fff6ea','3b3540',lambda V:np.where(muz(V)>.02,-1,patch(V)),.026,lambda V,N:fade_eyes(V,pts,np.full(len(V),.026),.07,.12)*(1-.75*muz(V)),lambda V,N,c:c*(1-muz(V)[:,None])+srgb('ffb9ae')*muz(V)[:,None])
    ef=lambda Q: ell(Q,(0,0,.14),(.085,.04,.17)); M_['cow_ear']=mesh(ef,(-.13,-.08,-.06),(.13,.08,.34),.0115,'3b3540','ffb9ae',lambda V:-ell(V,(0,-.04,.14),(.05,.03,.115))*3,.02)
    M_['cow_ear2']=mesh(ef,(-.13,-.08,-.06),(.13,.08,.34),.0115,'fff6ea','ffb9ae',lambda V:-ell(V,(0,-.04,.14),(.05,.03,.115))*3,.02)
    M_['cow_horn']=pack(*tube(np.stack([.07*np.linspace(0,1,14)**2,0*np.linspace(0,1,14),np.linspace(-.05,.15,14)],1),np.linspace(.055,.022,14),14),'f1dcb0')
    M_['cow_tuft']=mesh(lambda Q:smin(ell(Q,(0,0,0),(.14,.12,.08)),smin(sph(Q,(-.07,-.07,-.02),.06),sph(Q,(.06,-.08,-.03),.06),.03),.05),(-.2,-.2,-.14),(.2,.18,.13),.0125,'3b3540',None,None,.05)
    M_['cow_arm']=arm('fff6ea',paw='4a4148'); M_['cow_foot']=foot('4a4148')
    nos=[P(mesh='ball',mat='matte',attach='head',M=T(sx*.10,anchor(f,sx*.10,.86)[0][1]-.004,.86)@np.diag([.030,.014,.024,1]),col=srgb('b8625f')) for sx in(-1,1)]
    char('cow',f,[B('cow')]+nos+[P(mesh='cow_ear',mat='fur',attach='head',M=T(-.40,.02,1.13)@M2(-1.28,.2),key='earL',L=.3),P(mesh='cow_ear2',mat='fur',attach='head',M=T(.40,.02,1.13)@M2(1.28,.2),key='earR',L=.3),P(mesh='cow_horn',mat='gloss',attach='head',M=T(-.20,.0,1.32)@np.diag([-1,1,1,1.])@M2(.35,0)),P(mesh='cow_horn',mat='gloss',attach='head',M=T(.20,.0,1.32)@M2(.35,0)),P(mesh='cow_tuft',mat='fur',attach='head',M=T(0,-.06,1.355))]+limbs('cow'),ey,1.4,cheeks=[(-.40,-.22,.90),(.40,-.22,.90)],mouthp=mp,mouthw=.115)
    # ---------------- FROG ----------------
    def fx(Q,d):
        for s in(-1,1): d=smin(d,sph(Q,(s*.25,-.10,1.27),.165),.07)
        return d
    f=chibi(head=(.54,.46,.36),hz=.92,torso=(.38,.34,.37),extra=fx); ey=eyepair(f,.25,1.29,(.093,.05,.108)); mp=anchor(f,0,.835)
    M_['frog_body']=mesh(f,LO,HI,H,'5fc93f','dff5a0',lambda V:-smin(ell(V,(0,-.30,.36),(.27,.22,.31)),ell(V,(0,-.42,.70),(.36,.16,.13)),.12)*3,.0,None,lambda V,N,c:c*(1-.30*np.max([ss(.05,.03,np.linalg.norm(V-np.array(p),axis=1)) for p in((-.12,.28,1.18),(.16,.33,1.10),(0,.44,.95),(.33,.25,.98),(-.33,.27,1.0),(.22,.30,.5),(-.18,.33,.52))],0))[:,None])
    M_['frog_arm']=arm('5fc93f',.32,.062,.085,0); M_['frog_arm']['v'][:,14]=0
    def ff(Q):
        d=ell(Q,(0,0,.045),(.10,.12,.055))
        for x in(-.11,0,.11): d=smin(d,sph(Q,(x,-.17+abs(x)*.35,.04),.05),.06)
        return smax(d,-Q[...,2],.01)
    M_['frog_foot']=mesh(ff,(-.2,-.26,-.02),(.2,.16,.13),.0115,'57bd38')
    nos=[P(mesh='ball',mat='matte',attach='head',M=T(sx*.045,anchor(f,sx*.045,1.0)[0][1]-.002,1.0)@np.diag([.012,.008,.012,1]),col=srgb('2f7a20')) for sx in(-1,1)]
    fl=[dict(p,mat='skin') for p in limbs('frog')]
    char('frog',f,[dict(B('frog'),mat='skin')]+nos+fl,ey,1.42,cheeks=[(-.38,-.27,.93),(.38,-.27,.93)],cheekcol='ff9c6e',mouthp=mp,mouthw=.20)
    # ---------------- LION ----------------
    def lx(Q,d): return smin(smin(d,ell(Q,(-.085,-.40,.83),(.125,.12,.105)),.05),ell(Q,(.085,-.40,.83),(.125,.12,.105)),.05)
    f=chibi(head=(.46,.43,.41),extra=lx); ey=eyepair(f,.185,1.0,(.066,.042,.09)); pts=[e['p'] for e in ey]; mp=(lambda q:(q[0]+np.array([0,-.012,0]),np.array([0,-.93,-.36])))(anchor(f,0,.768))
    mz=lambda V:-np.minimum(ell(V,(-.085,-.43,.83),(.135,.14,.115)),ell(V,(.085,-.43,.83),(.135,.14,.115)))*4
    M_['lion_body']=mesh(f,LO,HI,H,'f7b23e','ffeac0',lambda V:np.maximum(mz(V),-ell(V,(0,-.27,.36),(.225,.2,.25))*3),.024,lambda V,N:fade_eyes(V,pts+[mp[0]],np.full(len(V),.024),.07,.13))
    def mane(Q):
        d=np.full(Q.shape[:-1],9.)
        for i in range(15): a=2*np.pi*i/15+.1; d=smin(d,ell(Q,(.485*np.cos(a),.03,.485*np.sin(a)*.95),(.15,.17,.15)),.07)
        for i in range(11): a=2*np.pi*i/11; d=smin(d,ell(Q,(.36*np.cos(a),.24,.36*np.sin(a)),(.17,.17,.17)),.08)
        d=smin(d,ell(Q,(0,.30,0),(.3,.17,.3)),.08); return smax(d,-ell(Q,(0,-.16,-.02),(.40,.36,.36)),.05)
    M_['lion_mane']=mesh(mane,(-.72,-.22,-.72),(.72,.58,.72),.0195,'c25a16','e8842a',lambda V:(np.sin(np.arctan2(V[:,2],V[:,0])*15+1.2)-.2)*.6,.085)
    M_['lion_ear']=mesh(lambda Q:ell(Q,(0,0,.06),(.105,.05,.105)),(-.15,-.09,-.07),(.15,.09,.2),.0115,'f7b23e','ffd9a0',lambda V:-ell(V,(0,-.05,.06),(.06,.03,.06))*3,.02)
    M_['nose']=mesh(lambda Q:smax(ell(Q,(0,0,0),(.066,.045,.046)),Q[...,2]-.022,.02),(-.1,-.07,-.07),(.1,.07,.05),.0065,'7a3b2a')
    M_['lion_arm']=arm('f7b23e',paw='ffeac0'); M_['lion_foot']=foot('f3aa36')
    z=np.linspace(0,1,30); M_['lion_tail']=pack(*tube(np.stack([0*z,.5*z,.30*z*z],1),np.linspace(.035,.026,30),10),'f7b23e',L=.012); M_['lion_tip']=mesh(lambda Q:ell(Q,(0,.05,.03),(.075,.11,.075)),(-.12,-.1,-.08),(.12,.2,.14),.0125,'c25a16',None,None,.05)
    char('lion',f,[B('lion'),P(mesh='lion_mane',mat='fur',attach='head',M=T(0,.07,.95),key='mane'),P(mesh='lion_ear',mat='fur',attach='head',M=T(-.31,-.105,1.36)@M2(-.5,.1),key='earL',L=.2),P(mesh='lion_ear',mat='fur',attach='head',M=T(.31,-.105,1.36)@M2(.5,.1),key='earR',L=.2),P(mesh='nose',mat='gloss',attach='head',M=T(0,anchor(f,0,.90)[0][1]-.02,.905)),P(mesh='lion_tail',mat='fur',attach='body',M=T(0,.28,.25),key='tail'),P(mesh='lion_tip',mat='fur',attach='body',M=T(0,.78,.55),key='tail')]+limbs('lion'),ey,1.45,cheeks=[(-.33,-.30,.86),(.33,-.30,.86)],mouthp=mp,mouthw=.125)
    # ---------------- SHEEP ----------------
    n=95; i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=np.pi*(1+5**.5)*i; sd=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1)
    def wool(Q):
        d=ell(Q,(0,.03,.42),(.40,.36,.37))
        for s in sd[::1]:
            c=s*np.array([.415,.375,.385])+[0,.03,.42]
            if c[2]>.03: d=smin(d,sph(Q,c,.093),.035)
        return d
    M_['sheep_wool']=mesh(wool,(-.62,-.58,-.06),(.62,.62,.92),.0185,'fffaf0',None,None,.032)
    def hw(Q):
        d=np.full(Q.shape[:-1],9.); 
        for s in sd:
            c=s*np.array([.40,.40,.37])+[0,.06,.98]
            if (c[2]>1.12) or (c[1]>.12 and c[2]>.74): d=smin(d,sph(Q,c,.115),.04)
        return smin(d,ell(Q,(0,.10,1.0),(.37,.33,.36)),.05)
    M_['sheep_cap']=mesh(hw,(-.62,-.45,.55),(.62,.68,1.6),.0185,'fffaf0',None,None,.034)
    f=chibi(head=(.42,.40,.37),hz=.94,torso=(.30,.27,.34),extra=lambda Q,d:smin(d,ell(Q,(0,-.30,.82),(.20,.16,.15)),.09)); ey=eyepair(f,.175,.97,(.066,.042,.09)); mp=anchor(f,0,.755)
    M_['sheep_body']=mesh(f,LO,HI,H,'f3c9ab',None,None,.010); ef=lambda Q: ell(Q,(0,0,.13),(.075,.038,.16)); M_['sheep_ear']=mesh(ef,(-.12,-.08,-.06),(.12,.08,.32),.0115,'f3c9ab','ffa9a6',lambda V:-ell(V,(0,-.04,.13),(.042,.03,.105))*3,.012)
    M_['sheep_arm']=arm('fffaf0',paw='f3c9ab',fur=.03); M_['sheep_foot']=foot('e8b999',fur=.01)
    char('sheep',f,[B('sheep'),P(mesh='sheep_wool',mat='fur',attach='body',M=np.eye(4)),P(mesh='sheep_cap',mat='fur',attach='head',M=np.eye(4)),P(mesh='nose',mat='gloss',attach='head',M=T(0,anchor(f,0,.865)[0][1]-.012,.87)@np.diag([.72,.8,.8,1]),col=srgb('d9786f')),P(mesh='sheep_ear',mat='fur',attach='head',M=T(-.36,-.02,1.06)@M2(-1.75,.15),key='earL',L=.3),P(mesh='sheep_ear',mat='fur',attach='head',M=T(.36,-.02,1.06)@M2(1.75,.15),key='earR',L=.3)]+limbs('sheep',arms=.40,az=.58),ey,1.45,cheeks=[(-.30,-.28,.84),(.30,-.28,.84)],mouthp=mp,mouthw=.08)
    # ---------------- CAT (tuxedo) ----------------
    def kx(Q,d):
        d=smin(smin(d,ell(Q,(-.075,-.40,.82),(.11,.10,.085)),.05),ell(Q,(.075,-.40,.82),(.11,.10,.085)),.05); return d
    f=chibi(head=(.50,.44,.41),extra=kx); ey=eyepair(f,.21,.985,(.088,.045,.105),iris=srgb('a6e04a')); pts=[e['p'] for e in ey]; mp=(lambda q:(q[0]+np.array([0,-.012,0]),np.array([0,-.94,-.34])))(anchor(f,0,.778))
    wh=lambda V:np.max([-ell(V,(0,-.46,.80),(.22,.22,.15)),-ell(V,(0,-.52,.98),(.055,.25,.22)),-ell(V,(0,-.29,.36),(.225,.22,.29))],0)*3.5
    M_['cat_body']=mesh(f,LO,HI,H,'4a4a66','ffffff',wh,.026,lambda V,N:fade_eyes(V,pts+[mp[0]],np.full(len(V),.026),.09,.14))
    def ce(Q): 
        w=.155*(1-np.clip(Q[...,2]/.30,0,1))+.018; d=np.maximum(np.abs(Q[...,0])-w,np.abs(Q[...,1]+.0)-.035*(1-.5*np.clip(Q[...,2]/.3,0,1))); d=smax(d,Q[...,2]-.27,.04); return smax(d*.8,-Q[...,2]-.06,.02)-.012
    M_['cat_ear']=mesh(ce,(-.22,-.09,-.12),(.22,.09,.33),.0105,'4a4a66','ff9db4',lambda V:np.where(V[:,1]<-.02,(.095*(1-np.clip(V[:,2]/.24,0,1))-np.abs(V[:,0]))*8,-1),.014)
    z=np.linspace(0,1,40); M_['cat_tail']=pack(*tube(np.stack([0*z,0*z,.85*z],1),.055+.012*np.sin(z*3),14),'4a4a66','ffffff',(np.concatenate([np.repeat(np.concatenate([np.zeros(5),z,np.ones(5)]),14)])-.80)*6,L=.028)
    M_['cat_arm']=arm('4a4a66',paw='ffffff'); M_['cat_foot']=foot('ffffff'); M_['whisk']=pack(*tube(np.stack([np.linspace(0,.30,10),0*np.linspace(0,1,10),-.03*np.linspace(0,1,10)**2],1),np.linspace(.0065,.003,10),6),'ffffff')
    wk=[P(mesh='whisk',mat='matte',attach='head',M=T(s*.15,-.47,.83+dz)@np.diag([s,1,1,1.])@M2(-a,0),col=srgb('ffffff')) for s in(-1,1) for dz,a in((.035,.16),(.0,-.02),(-.035,-.2))]
    char('cat',f,[B('cat'),P(mesh='nose',mat='gloss',attach='head',M=T(0,anchor(f,0,.87)[0][1]-.014,.875)@np.diag([.7,.8,.75,1]),col=srgb('ff7f9c')),P(mesh='cat_ear',mat='fur',attach='head',M=T(-.275,-.0,1.245)@M2(-.30,.05),key='earL',L=.3),P(mesh='cat_ear',mat='fur',attach='head',M=T(.275,-.0,1.245)@M2(.30,.05),key='earR',L=.3),P(mesh='cat_tail',mat='fur',attach='body',M=T(0,.30,.20)@M2(0,-1.2),key='tail',L=.85)]+wk+limbs('cat'),ey,1.55,cheeks=[(-.35,-.29,.83),(.35,-.29,.83)],mouthp=mp,mouthw=.108)
    # ---------------- ELEPHANT ----------------
    f=chibi(head=(.47,.44,.43),hz=.95,torso=(.42,.38,.40),tz=.40,k=.22); ey=eyepair(f,.225,1.03,(.060,.040,.085)); pts=[e['p'] for e in ey]; mp=anchor(f,0,.70)
    M_['elephant_body']=mesh(f,LO,HI,H,'86a7dc','b9d0f2',lambda V:-ell(V,(0,-.33,.36),(.27,.2,.27))*3,.011,lambda V,N:fade_eyes(V,pts,np.full(len(V),.011),.07,.11))
    z=np.linspace(0,1,64); rr=.128*(1-.52*z)+.008*np.sin(z*60)*(1-z*.3); rr[-3:]*=1.06; M_['trunk']=pack(*tube(np.stack([0*z,0*z,.72*z-.06],1),rr,20),'86a7dc',L=.006)
    def eear(Q): 
        d=np.sqrt((Q[...,0]-.24)**2/.27**2+(Q[...,2]+.02)**2/.33**2)-1; d=d*.27; d=smin(d,np.sqrt((Q[...,0]-.20)**2/.18**2+(Q[...,2]+.24)**2/.20**2)*.18-.18,.08); return smax(d,np.abs(Q[...,1]-.05*np.sin(Q[...,0]*5))-.032,.035)
    M_['elephant_ear']=mesh(eear,(-.1,-.14,-.55),(.6,.16,.42),.0145,'86a7dc','ffb7c9',lambda V:np.where(V[:,1]<.05*np.sin(V[:,0]*5),-(np.sqrt((V[:,0]-.25)**2/.19**2+(V[:,2]+.04)**2/.25**2)-1)*1.2,-1),.010)
    M_['tusk']=pack(*tube(np.stack([0*np.linspace(0,1,14),-.13*np.linspace(0,1,14),.10*np.linspace(0,1,14)**2-.02],1),np.linspace(.036,.016,14),12),'fff6e0')
    M_['elephant_arm']=arm('86a7dc',.30,.10,.125,.011); M_['elephant_foot']=foot('7d9dd2',(.155,.19,.10),.008)
    M_['hair']=pack(*tube(np.stack([0*np.linspace(0,1,10),0*np.linspace(0,1,10),np.linspace(-.02,.15,10)],1),np.linspace(.020,.007,10),8),'5f80b8')
    tpnt,tn=anchor(f,0,.86); nails=[P(mesh='ball',mat='gloss',attach='root',M=T(s*.18+dx,-.05-.235+abs(dx)*.35,.045)@np.diag([.032,.018,.026,1]),col=srgb('fff0dc'),key='footL' if s<0 else 'footR') for s in(-1,1) for dx in(-.075,0,.075)]
    char('elephant',f,[B('elephant'),P(mesh='trunk',mat='fur',attach='head',M=T(0,tpnt[1]+.07,.86)@M2(0,1.75),key='trunk',L=.72),P(mesh='elephant_ear',mat='fur',attach='head',M=T(-.36,.05,1.04)@np.diag([-1,1,1,1.]),key='earL',flip=True),P(mesh='elephant_ear',mat='fur',attach='head',M=T(.36,.05,1.04),key='earR')]+[P(mesh='hair',mat='matte',attach='head',M=T(x,-.02,1.36)@M2(r,0)) for x,r in((-.03,-.35),(0,0),(.03,.35))]+limbs('elephant',arms=.40,az=.60,fx=.18)+nails,ey,1.38,cheeks=[(-.33,-.32,.88),(.33,-.32,.88)],mouthp=mp,mouthw=.10)
    M_.update(shared()); M_['egg']=egg_mesh(); return dict(chars=C,mesh=M_)
def M2(ry,rx,rz=0):
    cy,sy,cx,sx,cz,sz=np.cos(ry),np.sin(ry),np.cos(rx),np.sin(rx),np.cos(rz),np.sin(rz); Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);Rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);Rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]); M=np.eye(4);M[:3,:3]=Rz@Ry@Rx; return M
if __name__=='__main__':
    t=time.time(); D=build(); pickle.dump(D,open('mesh/chars.pkl','wb')); print('meshes',len(D['mesh']),'verts',sum(len(m['v']) for m in D['mesh'].values()),'time',round(time.time()-t,1))
    for k,m in D['mesh'].items():
        if len(m['v'])>9000: print('  ',k,len(m['v']),len(m['f']))
