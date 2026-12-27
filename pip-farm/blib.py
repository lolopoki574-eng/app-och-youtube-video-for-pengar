"""Blender toolbox for the farm: everything is built from numbers, nothing is downloaded."""
import bpy,numpy as np,math,os,time,json
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; col=sc.collection
rng=np.random.default_rng(7); ROOT=os.path.dirname(os.path.abspath(__file__))
def seed(k): global rng; rng=np.random.default_rng(k); return rng
def S(h):
    if isinstance(h,str): h=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    else: return np.array(h,float)
    c=np.array(h,float); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
LAYER={}   # object name -> layer
CUR=['mid']
def reg(o,layer=None): LAYER[o.name]=layer or CUR[0]; return o
def mesh(name,V,Fs,C=None,mat=None,smooth=False,bevel=0,layer=None,seg=3):
    V=np.asarray(V,'f4'); Fs=[np.asarray(F,'i4') for F in ([Fs] if not isinstance(Fs,list) or np.ndim(Fs[0])==1 else Fs) if len(F)]; me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel())
    lp=np.concatenate([F.ravel() for F in Fs]); st=[];o=0
    for F in Fs: st.append(o+np.arange(0,F.size,F.shape[1])); o+=F.size
    st=np.concatenate(st).astype('i4'); me.loops.add(len(lp)); me.loops.foreach_set('vertex_index',lp); me.polygons.add(len(st)); me.polygons.foreach_set('loop_start',st)
    if C is not None:
        C=np.broadcast_to(np.asarray(C,'f4'),(len(V),3)); a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.hstack([C,np.ones((len(C),1),'f4')]).ravel())
    me.update(calc_edges=True); me.validate()
    if smooth or bevel: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    ob=bpy.data.objects.new(name,me); col.objects.link(ob); me.materials.append(mat or vc())
    if bevel: b=ob.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='ANGLE'; b.angle_limit=math.radians(40); b.harden_normals=True
    return reg(ob,layer)
def inst(ob,x,y,z,rz=0,s=1.,layer=None,rx=0,ry=0):
    n=bpy.data.objects.new(ob.name,ob.data); col.objects.link(n); n.location=(x,y,z); n.rotation_euler=(rx,ry,rz); n.scale=(s,)*3 if np.isscalar(s) else s
    for m in ob.modifiers:
        b=n.modifiers.new(m.name,m.type)
        for k in('width','segments','limit_method','angle_limit','harden_normals'): setattr(b,k,getattr(m,k))
    return reg(n,layer)
_M={}
def nodes(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); return m,nt,nt.nodes.new('ShaderNodeOutputMaterial')
def vc(rough=.6,spec=.3,trans=0.,coat=0.,grain=0.,gs=(3,3,30),bump=0.,var=0.,sheen=0.,emit=0.,metal=0.):
    "material that takes its colour from the mesh; grain = wood grain, var = large soft variation"
    k=('vc',rough,spec,trans,coat,grain,gs,bump,var,sheen,emit,metal)
    if k in _M: return _M[k]
    m,nt,out=nodes('vc'); N=nt.nodes.new; L=nt.links.new; at=N('ShaderNodeVertexColor'); at.layer_name='Col'; c=at.outputs[0]; p=N('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=rough; p.inputs['Specular IOR Level'].default_value=spec; p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=.12; p.inputs['Metallic'].default_value=metal
    if sheen: p.inputs['Sheen Weight'].default_value=sheen
    if grain or var or bump:
        tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=gs; L(tc.outputs['Object'],mp.inputs[0]); nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.; nz.inputs['Detail'].default_value=5; L(mp.outputs[0],nz.inputs[0]); mr=N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; a=grain or var; mr.inputs['To Min'].default_value=1-a; mr.inputs['To Max'].default_value=1+a*.6; L(nz.outputs[0],mr.inputs[0]); mu=N('ShaderNodeVectorMath'); mu.operation='SCALE'; L(c,mu.inputs[0]); L(mr.outputs[0],mu.inputs['Scale']); c=mu.outputs[0]
        if bump: bn=N('ShaderNodeBump'); bn.inputs['Strength'].default_value=bump; bn.inputs['Distance'].default_value=.02; L(nz.outputs[0],bn.inputs['Height']); L(bn.outputs[0],p.inputs['Normal'])
    L(c,p.inputs['Base Color'])
    if emit: L(c,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=emit
    if trans: t=N('ShaderNodeBsdfTranslucent'); L(c,t.inputs['Color']); mx=N('ShaderNodeMixShader'); mx.inputs[0].default_value=trans; L(p.outputs[0],mx.inputs[1]); L(t.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs[0])
    else: L(p.outputs[0],out.inputs[0])
    _M[k]=m; return m
WOOD=dict(rough=.62,spec=.25,grain=.16,gs=(2.2,2.2,.7),bump=.12); PAINT=dict(rough=.42,spec=.35,var=.05,gs=(1.4,1.4,1.4)); GLOSS=dict(rough=.22,spec=.5,coat=.5); LEAF=dict(rough=.5,spec=.25,trans=.42)
def emit(c,s):
    m,nt,out=nodes('em'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=[*S(c),1]; e.inputs[1].default_value=s; nt.links.new(e.outputs[0],out.inputs[0]); return m
def liquid(c,rough=.05,bump=.1,scale=2.2,spec=.7,c2=None,coat=.6):
    m,nt,out=nodes('liq'); N=nt.nodes.new; p=N('ShaderNodeBsdfPrincipled'); p.inputs['Base Color'].default_value=[*S(c),1]; p.inputs['Roughness'].default_value=rough; p.inputs['Specular IOR Level'].default_value=spec; p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=.03 if coat>.4 else .12; bn=N('ShaderNodeBump'); bn.inputs['Strength'].default_value=bump; nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nt.links.new(nz.outputs[0],bn.inputs['Height']); nt.links.new(bn.outputs[0],p.inputs['Normal'])
    if c2: cr=N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=[*S(c),1]; cr.color_ramp.elements[1].color=[*S(c2),1]; cr.color_ramp.elements[0].position=.35; cr.color_ramp.elements[1].position=.65; nt.links.new(nz.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],p.inputs['Base Color'])
    nt.links.new(p.outputs[0],out.inputs[0]); return m
def rot(ax,a):
    c,s=math.cos(a),math.sin(a); return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
def TM(t=(0,0,0),R=None,s=1.): M=np.eye(4); M[:3,:3]=(np.eye(3) if R is None else R)*s; M[:3,3]=t; return M
def ico(sub):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1); o=bpy.context.active_object; V=np.array([v.co for v in o.data.vertices]); F=np.array([p.vertices for p in o.data.polygons]); bpy.data.objects.remove(o); return V,F
ICO={k:ico(k) for k in(1,2,3,4,5)}
def noise(P,sd=0,oct=((1,.5),(2.1,.28),(4.3,.15),(8.7,.07))):
    r=np.random.default_rng(sd); s=np.zeros(len(P))
    for f,a in oct:
        for _ in range(3): d=r.normal(size=3); d/=np.linalg.norm(d); s+=a*np.sin(P@d*f*2+r.uniform(0,6.28))/1.7
    return s
class Acc:
    "collects simple solids and turns them into one object"
    def __init__(s,M=None): s.V=[];s.Q=[];s.T=[];s.C=[];s.n=0; s.M=np.eye(4) if M is None else M
    def add(s,V,Q=None,T=None,c='ffffff'):
        V=np.asarray(V,float); V=V@s.M[:3,:3].T+s.M[:3,3]; s.V.append(V); s.C.append(np.broadcast_to(S(c) if isinstance(c,str) else np.asarray(c,float),V.shape))
        if Q is not None and len(Q): s.Q.append(np.asarray(Q)+s.n)
        if T is not None and len(T): s.T.append(np.asarray(T)+s.n)
        s.n+=len(V); return s
    def hexa(s,P,c): return s.add(P,[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],None,c)
    def box(s,c0,sz,c,R=None):
        x,y,z=np.array(sz)/2; P=np.array([[-x,-y,-z],[x,-y,-z],[x,y,-z],[-x,y,-z],[-x,-y,z],[x,-y,z],[x,y,z],[-x,y,z]]); return s.hexa((P if R is None else P@np.asarray(R).T)+np.asarray(c0,float),c)
    def beam(s,a,b,w,t,c,up=(0,1,0)):
        "box from a to b, width w, thickness t (thickness lies along up)"
        a=np.array(a,float);b=np.array(b,float); z=b-a; L=np.linalg.norm(z); z/=L; y=np.array(up,float); y-=z*(y@z); y/=np.linalg.norm(y); x=np.cross(y,z); return s.box((a+b)/2,(w,t,L),c,np.stack([x,y,z],1))
    def tube(s,P,r,c,seg=12,cap=True):
        P=np.asarray(P,float); n=len(P); r=np.broadcast_to(r,n); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; ref=np.array([0,1.,0]) if abs(t[:,1]).max()<.9 else np.array([1.,0,0]); u=np.cross(t,ref); u/=np.linalg.norm(u,axis=1)[:,None]+1e-9; w=np.cross(t,u); a=np.linspace(0,2*np.pi,seg,endpoint=False)
        V=(P[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*w[:,None])).reshape(-1,3); I=np.arange(n*seg).reshape(n,seg); J=np.roll(I,-1,1); Q=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4); T=[]
        if cap: V=np.vstack([V,P[0],P[-1]]); T=[[n*seg,J[0][i],I[0][i]] for i in range(seg)]+[[n*seg+1,I[-1][i],J[-1][i]] for i in range(seg)]
        if not isinstance(c,str) and np.ndim(c)==2: c=np.repeat(np.asarray(c),seg,0); c=np.vstack([c,c[:1],c[-1:]]) if cap else c
        return s.add(V,Q,T,c)
    def cyl(s,a,b,r,c,seg=32,r2=None): return s.tube([a,b],[r,r if r2 is None else r2],c,seg)
    def lathe(s,prof,c,seg=40,at=(0,0,0),R=None,rib=0,ribn=9,sc=(1,1)):
        "profile [(r,z)..]"
        p=np.array(prof,float); a=np.linspace(0,2*np.pi,seg,endpoint=False); k=1-rib*(np.abs(np.cos(a*ribn/2))**8 if rib else 0); V=np.stack([p[:,0:1]*k*np.cos(a)*sc[0],p[:,0:1]*k*np.sin(a)*sc[1],np.repeat(p[:,1:2],seg,1)],-1).reshape(-1,3); V=(V if R is None else V@np.asarray(R).T)+np.asarray(at,float); n=len(p); I=np.arange(n*seg).reshape(n,seg); J=np.roll(I,-1,1); return s.add(V,np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4),None,np.repeat(np.array([S(x) if isinstance(x,str) else x for x in c]),seg,0) if isinstance(c,list) else c)
    def ell(s,c0,r,c,R=None,sub=3,wob=0.,sd=0):
        V,F=ICO[sub]; V=V*(1+wob*noise(V*2.2,sd))[:,None] if wob else V; V=V*np.asarray(r,float); return s.add((V if R is None else V@np.asarray(R).T)+np.asarray(c0,float),None,F,c)
    def torus(s,c0,R0,r0,c,R=None,n=40,m=14):
        a=np.linspace(0,2*np.pi,n,endpoint=False); b=np.linspace(0,2*np.pi,m,endpoint=False); A,B=np.meshgrid(a,b,indexing='ij'); V=np.stack([(R0+r0*np.cos(B))*np.cos(A),(R0+r0*np.cos(B))*np.sin(A),r0*np.sin(B)],-1).reshape(-1,3); V=(V if R is None else V@np.asarray(R).T)+np.asarray(c0,float); I=np.arange(n*m).reshape(n,m); return s.add(V,np.stack([I,np.roll(I,-1,0),np.roll(np.roll(I,-1,0),-1,1),np.roll(I,-1,1)],-1).reshape(-1,4),None,c)
    def ext(s,poly,d,c,M=None):
        "extrudes a convex-ish outline (x,z) by d along y"
        p=np.array(poly,float); n=len(p); V=np.vstack([np.stack([p[:,0],np.full(n,-d/2),p[:,1]],1),np.stack([p[:,0],np.full(n,d/2),p[:,1]],1),[[p[:,0].mean(),-d/2,p[:,1].mean()],[p[:,0].mean(),d/2,p[:,1].mean()]]]); j=(np.arange(n)+1)%n; i=np.arange(n)
        if M is not None: V=V@M[:3,:3].T+M[:3,3]
        return s.add(V,np.stack([i,j,j+n,i+n],1),np.vstack([np.stack([np.full(n,2*n),j,i],1),np.stack([np.full(n,2*n+1),i+n,j+n],1)]),c)
    def done(s,name,mat=None,bevel=0,smooth=False,layer=None,seg=3): return mesh(name,np.vstack(s.V),[np.vstack(x) for x in (s.Q,s.T) if x],np.vstack(s.C),mat,smooth,bevel,layer,seg)
# ---------- ground ----------
H=[lambda x,y:0.*x]
def hz(x,y): return float(H[0](np.array(float(x)),np.array(float(y))))
def ground(c1,c2,path=None,cp='d8b77c',ext=60,k=.52,near=14,gm=None):
    "path(x,y) -> 0..1 how much bare earth"
    xs=np.concatenate([np.linspace(-ext,-near-.3,60),np.linspace(-near,near,300),np.linspace(near+.3,ext,60)]); ys=np.concatenate([np.linspace(-near-4,near+6,330),np.linspace(near+6.4,ext+10,70)]); X,Y=np.meshgrid(xs,ys); V=np.stack([X,Y,H[0](X,Y)],-1).reshape(-1,3); w,h=len(xs),len(ys); I=np.arange(w*h).reshape(h,w); F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
    n=(.5+.5*noise(V*[.5,.5,0],3))[:,None]; C=(S(c1)*(1-n)+S(c2)*n)*k; fa=np.clip((V[:,1:2]-15)/9,0,1); st=(.5+.5*np.tanh(3*np.sin(V[:,0:1]*.55+V[:,1:2]*.12)))*.16+.84; C=C*(1-fa)+(S('5fae3c')*(1-n)+S('9ad654')*n)*.86*st*fa
    if path: q=path(V[:,0],V[:,1])[:,None]; m=(.5+.5*noise(V*[2.2,2.2,0],5))[:,None]; C=C*(1-q)+S(cp)*(.80+.28*m)*q; V[:,2]-=.035*q[:,0]*(1+.4*noise(V*[3,3,0],8))
    return mesh('ground',V,F,C,gm or vc(.92,.12),True)
def blades(n,lo,hi,hmin=.07,hmax=.17,xr=(-13,13),yr=(-8,20),w=.015,avoid=None,lean=.5,pow_=1.7,stage=None,hf=None,name='grass',tip=1.18,root=.5):
    x=rng.uniform(*xr,n*2); y=yr[0]+(yr[1]-yr[0])*rng.uniform(0,1,n*2)**pow_; cl=.5+.5*noise(np.stack([x*1.1,y*1.1,0*x],1),11); keep=rng.uniform(0,1,n*2)<.35+.65*cl; mu=np.ones(n*2)
    if avoid is not None: q=avoid(x,y); keep&=rng.uniform(0,1,n*2)>q*1.25; mu*=1-.6*q
    x,y,cl,mu=x[keep][:n],y[keep][:n],cl[keep][:n],mu[keep][:n]; m=len(x); hh=rng.uniform(hmin,hmax,m)*(.65+.65*cl)*mu
    if stage: d=np.hypot((x-stage[0])/stage[2],(y-stage[1])/stage[3]); hh*=.55+.45*np.clip((d-.8)/.5,0,1)
    if hf: hh*=hf(x,y)
    a=rng.uniform(0,2*np.pi,m); ln=rng.uniform(.1,lean,m)*hh; z=H[0](x,y); b=np.stack([x,y,z],1); side=np.stack([np.cos(a),np.sin(a),0*a],1); fw=np.stack([-np.sin(a),np.cos(a),0*a],1); up=np.array([0,0,1.]); ww=w*(.7+.6*rng.uniform(0,1,m))[:,None]*(1+.04*np.maximum(y,0))[:,None]
    P=[b-side*ww,b+side*ww,b+up*hh[:,None]*.5+fw*ln[:,None]*.35-side*ww*.8,b+up*hh[:,None]*.5+fw*ln[:,None]*.35+side*ww*.8,b+up*hh[:,None]+fw*ln[:,None]]; V=np.stack(P,1).reshape(-1,3); o=np.arange(m)[:,None]*5; F=np.concatenate([o+[0,1,3],o+[0,3,2],o+[2,3,4]]); mv=np.clip(rng.normal(.5,.25,m)+(cl-.5)*.6,0,1)[:,None]; base=S(lo)*(1-mv)+S(hi)*mv; C=np.stack([base*root,base*root,base*.85,base*.85,base*tip],1).reshape(-1,3); return mesh(name,V,F,C,vc(.5,.3,.42))
def scatter(n,xr,yr,ok=None,pw=1.):
    P=[];g=0
    while len(P)<n and g<n*60:
        g+=1; x=rng.uniform(*xr); y=yr[0]+(yr[1]-yr[0])*rng.uniform()**pw
        if ok is None or ok(x,y): P.append((x,y))
    return np.array(P).reshape(-1,2)
def flowers(P,cols,hs=(.2,.4),size=.08,petals=8,center='ffd23c',kind='daisy',stem='4c9a3a',name='fl',face=-.7,leaf=True):
    A=Acc(); 
    for x,y in P:
        h=rng.uniform(*hs); z=hz(x,y); s=size*rng.uniform(.78,1.25); l=rng.normal(0,.12,2)*h; top=np.array([x+l[0],y+l[1],z+h]); b=np.array([x,y,z-.02]); A.tube([b,(b+top)/2+[l[0]*.2,l[1]*.2,0],top],[.007+.010*h]*3,stem,5,False)
        if leaf:
            for q in range(2): a=rng.uniform(0,6.28); L=h*rng.uniform(.3,.5); d=np.array([math.cos(a),math.sin(a),0]); e=np.array([-d[1],d[0],0]); p=b+(top-b)*rng.uniform(.1,.4); A.add([p,p+d*L*.5+e*L*.13+[0,0,L*.35],p+d*L+[0,0,L*.45],p+d*L*.5-e*L*.13+[0,0,L*.35]],[[0,1,2,3]],None,S(stem)*rng.uniform(.9,1.25))
        nr=np.array([rng.normal(0,.3),face+rng.normal(0,.25),.75]); nr/=np.linalg.norm(nr); u=np.cross(nr,[0,0,1.]); u/=np.linalg.norm(u); v=np.cross(nr,u); c=S(cols[rng.integers(len(cols))])*rng.uniform(.88,1.1); off=rng.uniform(0,6.28)
        if kind=='tulip':
            for q in range(6): a=off+q*np.pi/3; d=math.cos(a)*u+math.sin(a)*v; e=np.cross([0,0,1.],d); k=1.25 if q%2 else 1.; A.add([top,top+d*s*.75+e*s*.5+[0,0,s*.7],top+d*s*.62*k+[0,0,s*1.9],top+d*s*.75-e*s*.5+[0,0,s*.7]],[[0,1,2,3]],None,np.stack([c*.7,c,c*1.15,c]))
            continue
        wd=.62 if kind=='daisy' else 1.05; cup=.16 if kind=='daisy' else .5
        for q in range(petals):
            a=off+q*2*np.pi/petals; d=math.cos(a)*u+math.sin(a)*v; e=-math.sin(a)*u+math.cos(a)*v; R=s; W=R*wd*(np.pi/petals)*1.15; p=[top+nr*.004,top+d*R*.45+e*W*.8+nr*R*cup*.4,top+d*R*.85+e*W*.62+nr*R*cup*.8,top+d*R*1.02+nr*R*cup,top+d*R*.85-e*W*.62+nr*R*cup*.8,top+d*R*.45-e*W*.8+nr*R*cup*.4]; A.add(p,None,[[0,1,2],[0,2,3],[0,3,4],[0,4,5]],np.stack([c*.72,c*.96,c*1.05,c*1.1,c*1.05,c*.96]))
        A.ell(top+nr*s*.1,(s*.30,s*.30,s*.22),center if kind=='daisy' else '2a1b2e',sub=2)
    return A.done(name,vc(.5,.25,.3))
# ---------- trees, bushes, hills, clouds ----------
def leafball(cs,rs,lo,hi,n,ls,sd,sq=.95,name='leaves',core=.86,z0=None,layer=None,fruit=None):
    "leaf canopy over a set of spheres"
    R=np.random.default_rng(sd); cs=np.asarray(cs,float); rs=np.asarray(rs,float); lo,hi=S(lo),S(hi); A=Acc(); zc=cs[:,2].mean() if z0 is None else z0
    for i,(c,r) in enumerate(zip(cs,rs)): A.ell(c,(r*core,r*core,r*core*sq),lo*.42,None,3,.06,sd+i)
    A.done(name+'_c',vc(.9,.1),0,True,layer); pk=R.choice(len(cs),n,p=rs**2/np.sum(rs**2)); d=R.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; P=cs[pk]+d*[1,1,sq]*(rs[pk]*R.uniform(.88,1.06,n))[:,None]; ins=np.zeros(n,bool)
    for i in range(len(cs)): ins|=np.linalg.norm((P-cs[i])/[1,1,sq],axis=1)<rs[i]*.84
    P,d=P[~ins],d[~ins]; m=len(P); nr=d+R.normal(0,.38,(m,3)); nr/=np.linalg.norm(nr,axis=1)[:,None]; t=np.cross(nr,R.normal(size=(m,3))); t/=np.linalg.norm(t,axis=1)[:,None]; b=np.cross(nr,t); L=(ls*R.uniform(.7,1.3,m))[:,None]
    V=np.stack([P-t*L,P-t*L*.1+b*L*.55-nr*L*.16,P+t*L*.6+b*L*.42-nr*L*.12,P+t*L*1.05-nr*L*.25,P+t*L*.6-b*L*.42-nr*L*.12,P-t*L*.1-b*L*.55-nr*L*.16],1).reshape(-1,3); o=np.arange(m)[:,None]*6; hh=np.clip((P[:,2]-zc)/(np.max(rs)*1.4)*.5+.5,0,1); f=np.clip(d[:,2]*.30+.28+hh*.42+R.normal(0,.13,m),0,1)[:,None]; C=lo*(1-f)+hi*f; C=np.stack([C*.8,C,C*1.05,C*1.08,C*1.05,C],1).reshape(-1,3); ob=mesh(name,V,[np.concatenate([o+[0,1,2,3],o+[0,3,4,5]])],C,vc(.42,.35,.42),False,0,layer)
    if fruit:
        A=Acc()
        for i in R.choice(m,min(fruit[1],m),replace=False):
            if d[i][1]<.15: p=P[i]+d[i]*.03; A.ell(p,(fruit[2],)*3,S(fruit[0])*R.uniform(.85,1.15),None,2)
        A.done(name+'_f',vc(**GLOSS),0,True,layer)
    return ob
def tree(x,y,h=3.2,r=1.25,lo='3f9a34',hi='a9e05a',trunk='8a5a34',n=26000,sd=1,ls=.075,fruit=None,layer=None):
    z=hz(x,y); R=np.random.default_rng(sd); A=Acc(); t=np.linspace(0,h*.86,12); bx=.12*np.sin(t*1.2+sd); P=np.stack([x+bx,y+0*t,z+t-.06],1); w=.14*h/3.2; A.tube(P,w*(1.55*np.exp(-t*2.4)+.9-.42*t/h),S(trunk),16)
    for q in range(4): a=R.uniform(0,6.28); t0=h*R.uniform(.5,.68); p0=np.array([x+.12*math.sin(t0*1.2+sd),y,z+t0]); p2=np.array([x+math.cos(a)*r*.7,y+math.sin(a)*r*.6,z+h+r*R.uniform(-.2,.2)]); u=np.linspace(0,1,7)[:,None]; A.tube((1-u)**2*p0+2*u*(1-u)*(p0+(p2-p0)*[.4,.4,.8])+u*u*p2,w*np.linspace(.55,.2,7),S(trunk)*1.05,8)
    for q in range(5): a=q*1.2566+R.uniform(0,.5); A.tube([[x+math.cos(a)*w*.8,y+math.sin(a)*w*.8,z+.14],[x+math.cos(a)*w*1.9,y+math.sin(a)*w*1.9,z+.02],[x+math.cos(a)*w*2.9,y+math.sin(a)*w*2.9,z-.06]],[w*.6,w*.42,w*.12],S(trunk)*.95,8)
    A.done('trunk',vc(.85,.15,grain=.22,gs=(9,9,1.4),bump=.35),0,True,layer); k=11; ph=np.arange(k)*2.4+R.uniform(0,.6,k); cs=np.stack([np.cos(ph)*R.uniform(.35,.72,k)*r,np.sin(ph)*R.uniform(.30,.66,k)*r,R.uniform(-.38,.58,k)*r],1); cs[0]=[0,0,.12*r]; rs=R.uniform(.42,.60,k)*r; rs[0]=.86*r; return leafball(cs+[x,y,z+h],rs,lo,hi,n,ls*(r/1.25)**.45,sd,.93,'tree',fruit=fruit,layer=layer)
def bush(x,y,r=.5,lo='3f9a34',hi='9fdc55',n=5000,sd=1,fl=None,ls=.05,layer=None):
    z=hz(x,y); R=np.random.default_rng(sd); k=6; cs=np.stack([R.uniform(-.9,.9,k)*r,R.uniform(-.4,.4,k)*r,R.uniform(.25,.62,k)*r],1); cs[0]=[0,0,.55*r]; return leafball(cs+[x,y,z],np.r_[.72,R.uniform(.38,.6,k-1)]*r,lo,hi,n,ls,sd,.9,'bush',fruit=fl,layer=layer)
def farhill(x,y,rx,ry,rz,c1,c2,sd=0,stripes=None,trees=0,tc='4fa63c',ts=(.7,1.3),haze=0.,hc='bfe3f5'):
    V0,F0=ICO[5]; V=V0*[rx,ry,rz]*(1+.03*noise(V0*2,sd))[:,None]+[x,y,0]; f=(.5+.5*noise(V0*3,sd+5))[:,None]; C=(S(c1)*(1-f)+S(c2)*f)*(.80+.34*np.clip(V0[:,2:],0,1)); hz_=S(hc)
    if stripes:
        a,w,ca,cb,x0,x1=stripes; q=V[:,0]*math.cos(a)+V[:,2]*2.2*math.sin(a); m=((V[:,0]-x>x0*rx)&(V[:,0]-x<x1*rx)&(V0[:,2]>.18))[:,None]; st=(.5+.5*np.sin(q*w))[:,None]; st=np.clip((st-.5)*3+.5,0,1); C=np.where(m,S(ca)*(1-st)+S(cb)*st,C)
    C=C*(1-haze)+hz_*haze; mesh('hill',V,F0,C,vc(1.,.05),True); R=np.random.default_rng(sd+77); A=Acc(); g=0
    while g<trees:
        u=R.uniform(-.8,.8); el=R.uniform(.25,.98); d=np.array([u,-math.sqrt(max(0,1-u*u))*math.cos(el*1.45),math.sin(el*1.45)]); d/=np.linalg.norm(d); p=np.array([x,y,0])+d*[rx,ry,rz]; g+=1
        for q in range(R.integers(1,4)):
            r=R.uniform(*ts); pp=p+[R.uniform(-1.6,1.6),R.uniform(-.6,.6),0]; dd=(pp-[x,y,0])/[rx,ry,rz]; rem=1-dd[0]**2-dd[1]**2
            if rem<=.02: continue
            pp[2]=rz*math.sqrt(rem); c=(S(tc)*R.uniform(.85,1.2))*(1-haze)+hz_*haze; W,FF=ICO[3]; W=W*(1+.12*noise(W*2.6,sd+g*7+q))[:,None]; cc=c*(.62+.62*np.clip(W[:,2:]*.5+.5,0,1)); A.add(W*r*[1,1,1.05]+pp+[0,0,r*1.25],None,FF,cc); A.tube([pp-[0,0,.2],pp+[0,0,r*.8]],[.10*r,.08*r],S('8a6a52')*(1-haze)+hz_*haze,7,False)
    if A.V: A.done('htree',vc(.95,.08),0,True)
SUN={}; CAM={}
def sun(az,el,E,c='fff0d2',ang=5):
    a,e=math.radians(az),math.radians(el); d=np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)]); l=bpy.data.lights.new('sun','SUN'); l.energy=E; l.color=S(c); l.angle=math.radians(ang); o=bpy.data.objects.new('sun',l); col.objects.link(o); o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler(); SUN.update(dir=d.tolist(),E=E,color=S(c).tolist(),name=o.name)
def lamp(p,E,c='ffcf8a',r=.15):
    l=bpy.data.lights.new('lamp','POINT'); l.energy=E; l.color=S(c); l.shadow_soft_size=r; o=bpy.data.objects.new('lamp',l); o.location=p; col.objects.link(o); return o
def area(p,look,E,sx,sy,c='ffffff'):
    l=bpy.data.lights.new('area','AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=E; l.color=S(c); o=bpy.data.objects.new('area',l); o.location=p; o.rotation_euler=(Vector(look)-Vector(p)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False; col.objects.link(o); return o
def sky(stops,k=1.):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; o=N('ShaderNodeOutputWorld'); b=N('ShaderNodeBackground'); b.inputs[1].default_value=k; tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); mr=N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-.10; mr.inputs['From Max'].default_value=.62; cr=N('ShaderNodeValToRGB'); e=cr.color_ramp.elements
    for i,(p,c) in enumerate(stops): el=e[i] if i<2 else e.new(p); el.position=p; el.color=[*S(c),1]
    L(tc.outputs['Generated'],sp.inputs[0]); L(sp.outputs[2],mr.inputs[0]); L(mr.outputs[0],cr.inputs[0]); L(cr.outputs[0],b.inputs[0]); L(b.outputs[0],o.inputs[0])
def cloudmat(c,shade):
    m,nt,out=nodes('cloud'); N=nt.nodes.new; L=nt.links.new; g=N('ShaderNodeNewGeometry'); d=N('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; l=np.array(SUN.get('dir',[.3,-.5,.8]))*[1,.6,1]+[0,-.15,.55]; l/=np.linalg.norm(l); d.inputs[1].default_value=l.tolist(); L(g.outputs['Normal'],d.inputs[0]); mr=N('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs['From Min'].default_value=-.85; mr.inputs['From Max'].default_value=.60; L(d.outputs['Value'],mr.inputs[0]); ao=N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=1.2; ao.samples=8; pw=N('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=.5; mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; L(ao.outputs['AO'],pw.inputs[0]); L(mr.outputs[0],mu.inputs[0]); L(pw.outputs[0],mu.inputs[1]); cr=N('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].color=[*S(shade),1]; e[1].color=[*S(c),1]; e[1].position=.9; L(mu.outputs[0],cr.inputs[0]); em=N('ShaderNodeEmission'); em.inputs[1].default_value=1.04; L(cr.outputs[0],em.inputs[0]); L(em.outputs[0],out.inputs[0]); return m
def cloud(x,y,z,s,sd,c='ffffff',shade='b4cdef',sq=.66):
    R=np.random.default_rng(sd); k=17; cx=np.linspace(-1.6,1.6,k)+R.normal(0,.07,k); rs=(.78-.36*np.abs(cx)/1.6)*R.uniform(.62,1.2,k); cz=rs*.55*R.uniform(.4,1.45,k); A=Acc()
    for i in range(k): V,F=ICO[4]; V=V*(1+.05*noise(V*2.2,sd+i))[:,None]*rs[i]+[cx[i],R.normal(0,.25),cz[i]]; V[:,2]=np.where(V[:,2]<-.05,-.05+(V[:,2]+.05)*.14,V[:,2]); A.add(V*[1,1,sq]*s+[x,y,z],None,F,'ffffff')
    o=A.done('cloud',cloudmat(c,shade),0,True,'sky'); o.visible_shadow=False; o.visible_diffuse=False; return o
def camera(pos,look,fov):
    c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); col.objects.link(o); o.location=pos; o.rotation_euler=(Vector(look)-Vector(pos)).to_track_quat('-Z','Y').to_euler(); c.sensor_fit='HORIZONTAL'; c.angle=math.radians(fov); c.clip_end=600; sc.camera=o; CAM.update(pos=list(map(float,pos)),look=list(map(float,look)),fov=fov); return o
def at(u,v,dist,asp=16/9):
    "point in the world for a place in the frame (-1..1)"
    f=np.array(CAM['look'],float)-np.array(CAM['pos'],float); f/=np.linalg.norm(f); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); up=np.cross(r,f); t=math.tan(math.radians(CAM['fov']/2)); return np.array(CAM['pos'])+dist*(f+r*u*t+up*v*t/asp)
def cl(u,v,s,sd,dist=90,**k): p=at(u,v,dist); return cloud(*p,s,sd,**k)
