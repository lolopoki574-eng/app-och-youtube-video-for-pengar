"""Blender/Cycles: one colour-themed world per egg. usage: plates.py SET [preview|final] [vertical]"""
import bpy, numpy as np, math, sys, time, os, json
SET=sys.argv[1]; MODE=sys.argv[2] if len(sys.argv)>2 else 'preview'; VERT='vertical' in sys.argv
rng=np.random.default_rng(abs(hash(SET))%1000 if False else sum(map(ord,SET)))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; col=sc.collection
ROOT=os.path.dirname(os.path.abspath(__file__)); OUT=ROOT+'/plates'; os.makedirs(OUT,exist_ok=True)

# ---------- helpers ----------
def srgb(h):
    if isinstance(h,str): h=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    c=np.array(h,float); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def mk_mesh(name,V,F,C=None,smooth=False,mat=None):
    V=np.asarray(V,'f4'); F=np.asarray(F,'i4'); k=F.shape[1]
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F))
    me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype='i4'))
    if C is not None:
        C=np.asarray(C,'f4'); C=np.hstack([C,np.ones((len(C),1),'f4')]) if C.shape[1]==3 else C
        a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',C.ravel())
    me.update(calc_edges=True); me.validate()
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    o=bpy.data.objects.new(name,me); col.objects.link(o)
    if mat: me.materials.append(mat)
    return o
def nodes(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); return m,nt,out
def mat_leaf(name,trans=.35,rough=.6,sheen=0):
    m,nt,out=nodes(name); at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='Col'
    p=nt.nodes.new('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=rough
    p.inputs['Specular IOR Level'].default_value=.25
    t=nt.nodes.new('ShaderNodeBsdfTranslucent'); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=trans
    nt.links.new(at.outputs[0],p.inputs['Base Color']); nt.links.new(at.outputs[0],t.inputs['Color'])
    nt.links.new(p.outputs[0],mx.inputs[1]); nt.links.new(t.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0]); return m
def mat_plain(name,c,rough=.7,spec=.3,emit=0,metal=0,coat=0):
    m,nt,out=nodes(name); p=nt.nodes.new('ShaderNodeBsdfPrincipled'); c=list(c)+[1]
    p.inputs['Base Color'].default_value=c; p.inputs['Roughness'].default_value=rough; p.inputs['Specular IOR Level'].default_value=spec
    p.inputs['Coat Weight'].default_value=coat
    if emit: p.inputs['Emission Color'].default_value=c; p.inputs['Emission Strength'].default_value=emit
    nt.links.new(p.outputs[0],out.inputs[0]); return m
def mat_emit(name,c,s):
    m,nt,out=nodes(name); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=list(c)+[1]; e.inputs[1].default_value=s
    nt.links.new(e.outputs[0],out.inputs[0]); return m
def rand_rot(n,maxtilt):
    a=rng.uniform(0,2*np.pi,n); t=rng.uniform(0,maxtilt,n); return a,t
def ico(sub=3):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1); o=bpy.context.active_object
    V=np.array([v.co for v in o.data.vertices]); F=np.array([p.vertices for p in o.data.polygons]); bpy.data.objects.remove(o); return V,F
ICO3=ico(3); ICO4=ico(4); ICO2=ico(2)
def vnoise(P,seed=0):
    # cheap smooth pseudo-noise from sines, ~[-1,1]
    r=np.random.default_rng(seed); s=np.zeros(len(P))
    for f,a in((1,.5),(2.1,.28),(4.3,.15),(8.7,.07)):
        for _ in range(3):
            d=r.normal(size=3); d/=np.linalg.norm(d); s+=a*np.sin(P@d*f*2+r.uniform(0,6.28))/1.7
    return s
def blob_cluster(cs,rs,disp=.06,seed=0,sub=4,flat=None):
    Vs=[];Fs=[];n=0; V0,F0=ICO4 if sub==4 else ICO3
    for i,(c,r) in enumerate(zip(cs,rs)):
        V=V0*(1+disp*vnoise(V0*2.2,seed+i))[:,None]*r+c
        if flat is not None: V[:,2]=np.where(V[:,2]<flat,flat+(V[:,2]-flat)*.12,V[:,2])
        Vs.append(V);Fs.append(F0+n);n+=len(V)
    return np.vstack(Vs),np.vstack(Fs)

# ---------- terrain ----------
FLAT_Y=5.0
def H(x,y):
    """ground height; flat on stage"""
    d=np.clip((y-FLAT_Y)/9,0,1); d=d*d*(3-2*d)
    side=np.clip((np.abs(x)-6.5)/9,0,1); side=side*side*(3-2*side)
    return d*(.30+.26*np.sin(x*.23+1.3)+.16*np.sin(x*.43+y*.2))+side*.45*(1+.5*np.sin(y*.3+x*.1))+.018*np.sin(x*1.7)*np.sin(y*1.3)
GROUND_K=.50
def ground(c1,c2,soil=None,ext=46):
    xs=np.concatenate([np.linspace(-ext,-12,50),np.linspace(-11.8,11.8,180),np.linspace(12,ext,50)]); ys=np.concatenate([np.linspace(-14,14,220),np.linspace(14.3,ext,60)])
    X,Y=np.meshgrid(xs,ys); Z=H(X,Y); V=np.stack([X,Y,Z],-1).reshape(-1,3); w,h=len(xs),len(ys)
    I=np.arange(w*h).reshape(h,w); F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
    n=.5+.5*vnoise(V*np.array([.5,.5,0]),3); C=(c1*(1-n[:,None])+c2*n[:,None])*GROUND_K
    return mk_mesh('ground',V,F,C,True,mat_leaf('ground',0,.95))
def grass(n,c_lo,c_hi,hmin=.07,hmax=.17,xr=(-13,13),yr=(-7,20),w=.016,avoid=None,stage=.55,lean=.45,name='grass',ymul=None):
    x=rng.uniform(*xr,n*2); y=yr[0]+(yr[1]-yr[0])*rng.uniform(0,1,n*2)**1.7
    # denser near camera, clumpy
    cl=.5+.5*vnoise(np.stack([x*1.1,y*1.1,0*x],1),11); keep=rng.uniform(0,1,n*2)<.25+.75*cl
    if avoid is not None: keep&=~avoid(x,y)
    x,y,cl=x[keep][:n],y[keep][:n],cl[keep][:n]; m=len(x)
    dist=np.hypot(x,y*1.0); st=np.clip((dist-1.6)/2.2,0,1); hh=rng.uniform(hmin,hmax,m)*(stage+(1-stage)*st)*(.7+.6*cl)
    if ymul is not None: hh*=ymul(x,y)
    a=rng.uniform(0,2*np.pi,m); ln=rng.uniform(.1,lean,m)*hh; z=H(x,y)
    b=np.stack([x,y,z],1); side=np.stack([np.cos(a),np.sin(a),0*a],1); fw=np.stack([-np.sin(a),np.cos(a),0*a],1); up=np.array([0,0,1.])
    ww=w*(.7+.6*rng.uniform(0,1,m))[:,None]*(1+.035*np.maximum(y,0))[:,None]
    P=[b-side*ww,b+side*ww,b+up*hh[:,None]*.5+fw*ln[:,None]*.35-side*ww*.8,b+up*hh[:,None]*.5+fw*ln[:,None]*.35+side*ww*.8,b+up*hh[:,None]+fw*ln[:,None]]
    V=np.stack(P,1).reshape(-1,3); o=np.arange(m)[:,None]*5
    F=np.concatenate([o+[0,1,3],o+[0,3,2],o+[2,3,4]]); mixv=np.clip(rng.normal(.5,.25,m)+(cl-.5)*.5,0,1)[:,None]
    base=c_lo*(1-mixv)+c_hi*mixv; C=np.stack([base*.55,base*.55,base*.85,base*.85,base*1.15],1).reshape(-1,3)
    return mk_mesh(name,V,F,C,False,mat_leaf(name,.4,.55))
def scatter_xy(n,xr,yr,minr=2.4,avoid=None,bias=1.0):
    P=[]
    while len(P)<n:
        x=rng.uniform(*xr); y=yr[0]+(yr[1]-yr[0])*rng.uniform()**bias
        if (abs(x)<minr*1.25 and -3.4<y<1.6): continue
        if avoid is not None and avoid(np.array([x]),np.array([y]))[0]: continue
        P.append((x,y))
    return np.array(P)
def flowers(P,cols,hs=(.22,.42),size=.085,petals=6,center='ffd34d',kind='daisy',stemc='4c9a3a',name='fl'):
    Vs=[];Fs=[];Cs=[];n=0; cc=srgb(center); sc_=srgb(stemc)
    def add(V,F,C):
        nonlocal n
        Vs.append(V);Fs.append(np.asarray(F)+n);Cs.append(np.broadcast_to(C,V.shape) if np.ndim(C)==1 else C);n+=len(V)
    for (x,y) in P:
        h=rng.uniform(*hs); z=H(np.array(x),np.array(y)); s=size*rng.uniform(.75,1.3); lean=rng.normal(0,.12,2)*h
        top=np.array([x+lean[0],y+lean[1],z+h]); base=np.array([x,y,z]); w=.009+.012*h
        for q in range(3):
            a0=q*2.094; a1=a0+2.094; d0=np.array([math.cos(a0),math.sin(a0),0])*w; d1=np.array([math.cos(a1),math.sin(a1),0])*w
            add(np.array([base+d0,base+d1,top+d1*.7,top+d0*.7]),[[0,1,2],[0,2,3]],sc_)
        # facing: up and a bit toward camera
        nrm=np.array([rng.normal(0,.3),-.75+rng.normal(0,.25),.75]); nrm/=np.linalg.norm(nrm)
        u=np.cross(nrm,[0,0,1.]); u/=np.linalg.norm(u); v=np.cross(nrm,u); c=srgb(cols[rng.integers(len(cols))])*rng.uniform(.85,1.12)
        k=petals; off=rng.uniform(0,6.28)
        wd=.52 if kind=='daisy' else 1.0; cup=.18 if kind=='daisy' else .5
        for q in range(k):
            a=off+q*2*np.pi/k; d=math.cos(a)*u+math.sin(a)*v; e=-math.sin(a)*u+math.cos(a)*v; R=s; W=R*wd*(np.pi/k)*1.15
            pts=[top+nrm*.004,top+d*R*.45+e*W*.8+nrm*R*cup*.4,top+d*R*.85+e*W*.62+nrm*R*cup*.8,top+d*R*1.02+nrm*R*cup,top+d*R*.85-e*W*.62+nrm*R*cup*.8,top+d*R*.45-e*W*.8+nrm*R*cup*.4]
            C=np.stack([c*.7,c*.95,c*1.05,c*1.1,c*1.05,c*.95]); add(np.array(pts),[[0,1,2],[0,2,3],[0,3,4],[0,4,5]],C)
        V0,F0=ICO2; add(V0*s*(.3 if kind=='daisy' else .24)*np.array([1,1,.8])+top+nrm*s*.1,F0,cc if kind=='daisy' else srgb('2a1b2e'))
    return mk_mesh(name,np.vstack(Vs),np.vstack(Fs),np.vstack(Cs),False,mat_leaf(name,.3,.5))
def tree(x,y,h=3.2,r=1.25,cl='4faa3c',ch='a6dd52',trunk='7a4d2c',leaves=16000,kind='round',lsize=.1,seed=1,name='tree'):
    z=float(H(np.array(x),np.array(y))); R=np.random.default_rng(seed)
    # trunk
    n=14; hs=np.linspace(0,h*(.98 if kind=='acacia' else .78),9); V=[]      # the flat acacia crown sits higher, so its trunk has to reach into it
    for i,t in enumerate(hs):
        rr=.13*h/3.2*(1.5*np.exp(-t*2.2)+.85-.35*t/h); a=np.linspace(0,2*np.pi,n,endpoint=False); bx=.10*math.sin(t*1.1+seed)
        V.append(np.stack([x+bx+rr*np.cos(a),y+rr*np.sin(a),np.full(n,z+t-.05)],1))
    V=np.vstack(V); F=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(8) for j in range(n)]
    tc=srgb(trunk); mk_mesh(name+'_t',V,F,np.broadcast_to(tc,V.shape)*(.85+.3*R.random((len(V),1))),True,mat_leaf('trunk',0,.9))
    if kind=='acacia': k=9; cs=np.stack([R.uniform(-1.25,1.25,k)*r,R.uniform(-.8,.8,k)*r,R.uniform(-.06,.16,k)*r],1)+[x,y,z+h]; rs=R.uniform(.38,.62,k)*r; sq=.42
    if kind=='acacia':      # boughs that fan out from the trunk into the crown
        B=np.random.default_rng(seed+90); order=np.argsort(cs[:,0]); a=np.linspace(0,2*np.pi,9,endpoint=False)
        for q,i in enumerate((order[1],order[k//3],order[2*k//3],order[-2])):
            t0=h*(.50+.07*q); p0=np.array([x+.10*math.sin(t0*1.1+seed),y,z+t0-.05]); p2=cs[i]-[0,0,.10*r]; p1=p0+(p2-p0)*[.38,.38,.80]; u=np.linspace(0,1,9)[:,None]; P=(1-u)**2*p0+2*u*(1-u)*p1+u*u*p2; T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
            N=np.cross(T,[0,1.,0]); N/=np.linalg.norm(N,axis=1)[:,None]; M=np.cross(T,N); w=.13*h/3.2*(.60-.34*u); V=(P[:,None]+w[:,None]*(np.cos(a)[None,:,None]*N[:,None]+np.sin(a)[None,:,None]*M[:,None])).reshape(-1,3)
            mk_mesh(name+'_b',V,[[f*9+j,f*9+(j+1)%9,(f+1)*9+(j+1)%9,(f+1)*9+j] for f in range(8) for j in range(9)],np.broadcast_to(srgb(trunk),V.shape)*(.85+.3*B.random((len(V),1))),True,mat_leaf('trunk',0,.9))
    else: 
        k=8; ph=R.uniform(0,6.28,k); cs=np.stack([np.cos(ph)*R.uniform(.25,.75,k)*r,np.sin(ph)*R.uniform(.25,.7,k)*r,R.uniform(-.45,.6,k)*r],1); cs[0]=[0,0,.1*r]; cs=cs+[x,y,z+h]; rs=R.uniform(.5,.72,k)*r; rs[0]=.85*r; sq=.92
    core=[];
    Vc,Fc=blob_cluster(cs,rs*.88,.05,seed,3); Vc[:,2]=(Vc[:,2]-(z+h))*sq+z+h
    lo,hi=srgb(cl),srgb(ch); mk_mesh(name+'_c',Vc,Fc,np.broadcast_to(lo*.45,Vc.shape),True,mat_leaf('core',0,.9))
    pick=R.choice(k,leaves,p=rs**2/np.sum(rs**2)); d=R.normal(size=(leaves,3)); d/=np.linalg.norm(d,axis=1)[:,None]
    Pn=cs[pick]+d*rs[pick][:,None]*R.uniform(.9,1.1,leaves)[:,None]
    ins=np.zeros(leaves,bool)
    for i in range(k): ins|=(np.linalg.norm(Pn-cs[i],axis=1)<rs[i]*.86)
    Pn,d=Pn[~ins],d[~ins]; Pn[:,2]=(Pn[:,2]-(z+h))*sq+z+h; m=len(Pn)
    nr=d+R.normal(0,.45,(m,3)); nr/=np.linalg.norm(nr,axis=1)[:,None]; t=np.cross(nr,R.normal(size=(m,3))); t/=np.linalg.norm(t,axis=1)[:,None]; b=np.cross(nr,t); L=lsize*R.uniform(.7,1.3,m)[:,None]*(r/1.25)**.5
    V=np.stack([Pn-t*L,Pn+b*L*.55+nr*L*.1,Pn+t*L,Pn-b*L*.55+nr*L*.1],1).reshape(-1,3); F=np.arange(m*4).reshape(-1,4)
    f=np.clip((d[:,2]*.45+.5)+R.normal(0,.16,m),0,1)[:,None]; C=np.repeat(lo*(1-f)+hi*f,4,0); mk_mesh(name+'_l',V,F,C,False,mat_leaf('leaves',.45,.55))
def pine(x,y,h=3,cl='2f7d4a',ch='6cc06a',seed=1):
    z=float(H(np.array(x),np.array(y))); R=np.random.default_rng(seed); Vs=[];Fs=[];Cs=[];n0=0
    for q in range(4):
        r=h*.30*(1-q*.2); zb=z+h*(.16+q*.2); ht=h*.36; a=np.linspace(0,2*np.pi,36,endpoint=False)
        for (rr,zz) in [(r*.2,zb+.02),(r,zb),(r*.97,zb+ht*.1),(r*.55,zb+ht*.5),(r*.12,zb+ht*.95),(0.001,zb+ht)]:
            wob=1+.09*np.sin(a*9+q)+.03*R.normal(size=36); Vs.append(np.stack([x+rr*wob*np.cos(a),y+rr*wob*np.sin(a),np.full(36,zz)+(.04*np.sin(a*9+q) if rr==r else 0)],1)); f=(zz-z)/h; Cs.append(np.broadcast_to(srgb(cl)*(1-f)+srgb(ch)*f,(36,3)))
        for i in range(5):
            for j in range(36): Fs.append([n0+i*36+j,n0+i*36+(j+1)%36,n0+(i+1)*36+(j+1)%36,n0+(i+1)*36+j])
        n0+=6*36
    mk_mesh('pine',np.vstack(Vs),Fs,np.vstack(Cs),True,mat_leaf('pine',.1,.8))
    a=np.linspace(0,2*np.pi,10,endpoint=False); rr=h*.045; V=np.vstack([np.stack([x+rr*np.cos(a),y+rr*np.sin(a),np.full(10,zz)],1) for zz in(z-.05,z+h*.25)]); mk_mesh('ptr',V,[[j,(j+1)%10,10+(j+1)%10,10+j] for j in range(10)],np.broadcast_to(srgb('6b4426'),V.shape),True,mat_leaf('trunk',0,.9))
CLOUD_SHADE=['a9c6ee']
def mat_cloud(c,shade):
    # art-directed: lit side / shaded side from the sun direction, soft creases. No green bounce from the hills.
    m,nt,out=nodes('cloudm'); g=nt.nodes.new('ShaderNodeNewGeometry'); d=nt.nodes.new('ShaderNodeVectorMath'); d.operation='DOT_PRODUCT'; L=np.array(SUN.get('dir',[.3,-.5,.8]))*[1,.6,1]+[0,-.15,.55]; L/=np.linalg.norm(L); d.inputs[1].default_value=L.tolist(); nt.links.new(g.outputs['Normal'],d.inputs[0])
    mr=nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs['From Min'].default_value=-.75; mr.inputs['From Max'].default_value=.62; nt.links.new(d.outputs['Value'],mr.inputs[0])
    ao=nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.9; ao.samples=8; mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; pw=nt.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=.55; nt.links.new(ao.outputs['AO'],pw.inputs[0]); nt.links.new(mr.outputs[0],mu.inputs[0]); nt.links.new(pw.outputs[0],mu.inputs[1])
    cr=nt.nodes.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].color=list(srgb(shade))+[1]; e[1].color=list(srgb(c)*1.0)+[1]; e[1].position=.92; nt.links.new(mu.outputs[0],cr.inputs[0]); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value=1.04; nt.links.new(cr.outputs[0],em.inputs[0]); nt.links.new(em.outputs[0],out.inputs[0]); return m
def cloud(x,y,z,s,seed,c='ffffff',emit=.35,sq=.62):
    R=np.random.default_rng(seed); k=13; cx=np.linspace(-1.5,1.5,k)+R.normal(0,.08,k); rs=(.75-.34*np.abs(cx)/1.5)*R.uniform(.72,1.2,k)
    cs=np.stack([cx,R.normal(0,.22,k),rs*.55*R.uniform(.4,1.3,k)],1); V,F=blob_cluster(cs,rs,.045,seed,4,flat=-.05); V=V*[1,1,sq]*s+[x,y,z]
    o=mk_mesh('cloud',V,F,None,True,mat_cloud(c,CLOUD_SHADE[0])); o.visible_shadow=False; o.visible_diffuse=False
def hill_trees(x,y,rx,ry,rz,n,c,seed,size=(.55,1.0),pine_=False):
    R=np.random.default_rng(seed+77); V0,F0=ICO3; Vs=[];Fs=[];Cs=[];k=0; Tv=[];Tf=[];Tc=[];tk=0
    for q in range(n):
        u=R.uniform(-.75,.75); el=R.uniform(.30,.98); d=np.array([u,-math.sqrt(max(0,1-u*u))*math.cos(el*1.45),math.sin(el*1.45)]); d/=np.linalg.norm(d); p=np.array([x,y,0])+d*[rx,ry,rz]
        if p[2]<.35: continue
        r=R.uniform(*size); t=R.uniform(.85,1.12)
        if pine_: Z=V0[:,2]; w=np.clip(1-(Z+1)/2,0,1)**.8; V=np.stack([V0[:,0]/np.maximum(np.hypot(V0[:,0],V0[:,1]),1e-3)*w*.62,V0[:,1]/np.maximum(np.hypot(V0[:,0],V0[:,1]),1e-3)*w*.62,(Z+1)*1.05],1)*r+p+[0,0,r*.25]
        else: V=V0*(1+.10*vnoise(V0*2.4,seed+q))[:,None]*r*[1,1,.95]+p+[0,0,r*1.35]
        f=np.clip(V0[:,2:]*.5+.5,0,1); Vs.append(V);Fs.append(F0+k);k+=len(V); Cs.append(c*t*(.62+.62*f)); a=np.linspace(0,2*np.pi,8,endpoint=False); 
        T=np.vstack([np.stack([p[0]+.10*r*np.cos(a),p[1]+.10*r*np.sin(a),np.full(8,zz)],1) for zz in(p[2]-.2,p[2]+r*.8)]); Tv.append(T); Tf+=[[tk+j,tk+(j+1)%8,tk+8+(j+1)%8,tk+8+j] for j in range(8)]; tk+=16
    if Vs: mk_mesh('ht',np.vstack(Vs),np.vstack(Fs),np.vstack(Cs),True,mat_leaf('ht',0,.95)); mk_mesh('htt',np.vstack(Tv),Tf,np.broadcast_to(srgb('8a6a52'),(tk,3)),True,mat_leaf('htt',0,.95))
def hill(x,y,rx,ry,rz,c1,c2,seed=0,n_tuft=0):
    V0,F0=ICO4; V=V0*np.array([rx,ry,rz])*(1+.03*vnoise(V0*2,seed))[:,None]+[x,y,0]; f=(.5+.5*vnoise(V0*3,seed+5))[:,None]; g=np.clip(V0[:,2:],0,1); C=(c1*(1-f)+c2*f)*(.75+.4*g)
    return mk_mesh('hill',V,F0,C,True,mat_leaf('hill',0,1))
def box(cx,cy,cz,sx,sy,sz,c,rz=0,bev=.02,rough=.7,name='box'):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(cx,cy,cz),rotation=(0,0,rz)); o=bpy.context.active_object; o.scale=(sx,sy,sz)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; o.data.materials.append(mat_plain(name,srgb(c),rough)); return o
def rocks(P,smin,smax,c='9a96a0',seed=0,squash=.65):
    for i,(x,y) in enumerate(P):
        s=rng.uniform(smin,smax); V0,F0=ICO4; V=V0*(1+.22*vnoise(V0*1.3,seed+i)+.05*vnoise(V0*5,seed+i+50))[:,None]*s*[1,1,squash]+[x,y,H(np.array(x),np.array(y))+s*.2]; cc=srgb(c)*rng.uniform(.85,1.1); f=(.5+.5*vnoise(V0*4,i))[:,None]
        mk_mesh('rock',V,F0,cc*(.8+.4*f),True,mat_leaf('rock',0,.85))
def mushrooms(P,cap='e2453c',s=(.12,.22)):
    for x,y in P:
        r=rng.uniform(*s); z=float(H(np.array(x),np.array(y))); V0,F0=ICO3
        mk_mesh('stem',V0*[r*.33,r*.33,r*.75]+[x,y,z+r*.55],F0,None,True,mat_plain('stem',srgb('fff1dc'),.7))
        V=V0*[r,r,r*.72]; V[:,2]=np.where(V[:,2]<0,V[:,2]*.12,V[:,2]); mk_mesh('cap',V+[x,y,z+r*1.05],F0,None,True,mat_plain('cap',srgb(cap),.35,.5,0,0,.4))
        for q in range(9):
            a=rng.uniform(0,6.28); e=rng.uniform(.25,1.35); d=np.array([math.cos(a)*math.sin(e),math.sin(a)*math.sin(e),math.cos(e)]); mk_mesh('dot',ICO2[0]*r*rng.uniform(.1,.17)*[1,1,.6]+d*[r,r,r*.72]+[x,y,z+r*1.05],ICO2[1],None,True,mat_plain('dot',srgb('ffffff'),.6))
def fence(x0,x1,y,c='ffffff',h=.75):
    n=int(abs(x1-x0)/.42); 
    for i in range(n+1):
        x=x0+(x1-x0)*i/n; z=float(H(np.array(x),np.array(y))); box(x,y,z+h/2,.13,.05,h+rng.uniform(-.03,.03),c,rng.normal(0,.03),.03,name='fence')
    for q in(.3,.68): 
        for i in range(n):
            xa=x0+(x1-x0)*(i+.5)/n; z=float(H(np.array(xa),np.array(y))); box(xa,y+.05,z+h*q,.46,.04,.09,c,0,.015,name='fence')
def sky(stops,strength=1.0,amb=None,ambs=1.0):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputWorld'); b=nt.nodes.new('ShaderNodeBackground'); b.inputs[1].default_value=strength
    tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-.12; mr.inputs['From Max'].default_value=.75
    cr=nt.nodes.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements
    for i,(p,c) in enumerate(stops):
        el=e[i] if i<2 else e.new(p); el.position=p; el.color=list(srgb(c))+[1]
    nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],b.inputs[0])
    if amb is None: nt.links.new(b.outputs[0],o.inputs[0]); return
    b2=nt.nodes.new('ShaderNodeBackground'); b2.inputs[1].default_value=ambs; c2=nt.nodes.new('ShaderNodeValToRGB'); c2.color_ramp.elements[0].color=list(srgb(amb[0]))+[1]; c2.color_ramp.elements[1].color=list(srgb(amb[1]))+[1]; nt.links.new(mr.outputs[0],c2.inputs[0]); nt.links.new(c2.outputs[0],b2.inputs[0])
    lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); nt.links.new(b2.outputs[0],mx.inputs[1]); nt.links.new(b.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
SUN={}
def sun(az,el,E,c='fff1d6',ang=4):
    """az: degrees, 0 = from camera, + = from the right; el elevation"""
    a,e=math.radians(az),math.radians(el); d=np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)])
    l=bpy.data.lights.new('sun','SUN'); l.energy=E; l.color=srgb(c); l.angle=math.radians(ang); o=bpy.data.objects.new('sun',l); col.objects.link(o)
    from mathutils import Vector; o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler(); SUN.update(dir=d.tolist(),E=E,color=srgb(c).tolist())
CAM={}
def camera(pos,look,fov):
    from mathutils import Vector
    c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); col.objects.link(o); o.location=pos; o.rotation_euler=(Vector(look)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    c.sensor_fit='HORIZONTAL'; c.angle=math.radians(fov); c.clip_end=400; sc.camera=o; CAM.update(pos=list(pos),look=list(look),fov=fov)
STD=dict(pos=(0,-7.6,1.42),look=(0,0,1.12),fov=40)
WIDE=dict(pos=(0,-12.6,2.05),look=(0,0,1.62),fov=42)
BIG=dict(pos=(0,-9.6,1.25),look=(0,0,1.78),fov=44)
G=lambda a,b:(srgb(a),srgb(b))
def tans():
    t=math.tan(math.radians(CAM['fov']/2)); return (t*9/16,t) if VERT else (t,t*9/16)
def ndc(u,v,dist):
    f=np.array(CAM['look'],float)-np.array(CAM['pos'],float); f/=np.linalg.norm(f); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); up=np.cross(r,f); tx,ty=tans(); return np.array(CAM['pos'])+dist*(f+r*u*tx+up*v*ty)
def cl(u,v,s,seed,dist=52,c='ffffff',emit=.35,sq=.62):
    # position in the frame; in vertical framing the sky area is taller
    x,y,z=ndc(u,v,dist); cloud(x,y,z,s,seed,c,emit,sq)

exec(open(ROOT+'/sets.py').read())
SETS[SET]()
FGC=dict(red=['ee2f2a','f04438','ffffff'],blue=['3d6df2','7fb0ff','ffffff'],green=['fff27a','ffffff','9be36a'],orange=['ff7a2e','ffb74a','ffd86a'],purple=['a66bff','e0b0ff','c08aff'],pink=['ff7ab8','ffc2df','ffffff'],yellow=['ffc91f','fff07a','ffffff'],meadow=['ee3b34','3d78f2','ffc928','ff7ab8'],party=['ee3b34','3d78f2','ffc928','ff7ab8'])[SET]
FGG=dict(orange=('c98a2c','f7cf62'),purple=('2d6a7e','62b3ac')).get(SET,('4f9f33','a2dc50'))
main_objs=[o for o in bpy.data.objects if o.type=='MESH']
def make_fg():
    cy=CAM['pos'][1]; cz=CAM['pos'][2]; hw,hv=tans(); D=2.6; y0=cy+D; bot=cz+(CAM['look'][2]-cz)*D/abs(cy)-hv*D
    global H; H_=H; H=lambda x,y: 0*x+bot-.10
    for s in(-1,1):
        X=s*rng.uniform(.62,1.12,260)*hw*D; X=np.concatenate([X,s*rng.uniform(.9,1.2,240)*hw*D]); Y=y0+rng.uniform(-.25,.35,len(X)); m=len(X); edge=np.clip((np.abs(X)/(hw*D)-.6)/.5,0,1)
        hh=(.10+.34*edge**1.4)*rng.uniform(.7,1.25,m); a=rng.uniform(-.5,.5,m)-s*.25; b=np.stack([X,Y,np.full(m,bot-.12)],1); ww=.011; up=np.array([0,0,1.]); fw=np.stack([np.sin(a),0*a,0*a],1); sd=np.array([1.,0,0])*ww
        P=[b-sd,b+sd,b+up*hh[:,None]*.55+fw*hh[:,None]*.3-sd*.85,b+up*hh[:,None]*.55+fw*hh[:,None]*.3+sd*.85,b+up*hh[:,None]+fw*hh[:,None]*.9]; V=np.stack(P,1).reshape(-1,3); o=np.arange(m)[:,None]*5; F=np.concatenate([o+[0,1,3],o+[0,3,2],o+[2,3,4]]); c0,c1=srgb(FGG[0]),srgb(FGG[1]); mv=rng.uniform(0,1,m)[:,None]; c=c0*(1-mv)+c1*mv; C=np.stack([c*.5,c*.5,c*.9,c*.9,c*1.2],1).reshape(-1,3); mk_mesh('fg',V,F,C,False,mat_leaf('fg',.4,.5))
        k=7; P=np.stack([s*rng.uniform(.74,1.08,k)*hw*D,y0+rng.uniform(-.15,.25,k)],1); flowers(P,FGC,(.16,.40),.055,7 if SET!='red' else 5,kind='poppy' if SET=='red' else 'daisy',name='fgf')
    H=H_
make_fg(); fg_objs=[o for o in bpy.data.objects if o.type=='MESH' and o not in main_objs]
for o in fg_objs: o.hide_render=True

# ---------- render ----------
if VERT:
    CAM_=CAM.copy(); c=sc.camera.data; c.sensor_fit='VERTICAL'
W,Hh=(2400,1350) if not VERT else (1188,2112)
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=6; cy.diffuse_bounces=3; cy.glossy_bounces=2; cy.transmission_bounces=3; cy.transparent_max_bounces=6; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=6; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.03
sc.render.film_transparent=False; sc.view_settings.view_transform='Raw' if 'Raw' in [v.name for v in type(sc.view_settings).bl_rna.properties['view_transform'].enum_items] else sc.view_settings.view_transform
sc.render.threads_mode='AUTO'
im=sc.render.image_settings
try: im.media_type='IMAGE'
except Exception: pass
im.file_format='OPEN_EXR'; im.color_mode='RGBA'; im.color_depth='16'
def render(path,w,h,spp):
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.resolution_percentage=100; cy.samples=spp; sc.render.filepath=path; t=time.time(); bpy.ops.render.render(write_still=True)
    i=bpy.data.images.load(path); a=np.empty(w*h*4,'f4'); i.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1]; bpy.data.images.remove(i); print(f'[{SET}] {os.path.basename(path)} {w}x{h} {spp}spp {time.time()-t:.1f}s',flush=True); return a
tag=SET+('_v' if VERT else '')
if MODE=='preview': a=render(f'{OUT}/{tag}_pre.exr',W//4,Hh//4,20); np.save(f'{OUT}/{tag}_pre.npy',a.astype('f2'))
else:
    a=render(f'{OUT}/{tag}.exr',W,Hh,int(os.environ.get('SPP',72))); np.save(f'{OUT}/{tag}.npy',a.astype('f2'))
if True:
    for o in main_objs: o.hide_render=True
    for o in fg_objs: o.hide_render=False
    sc.render.film_transparent=True; f=render(f'{OUT}/{tag}_fg.exr',(W//2 if MODE!='preview' else W//4),(Hh//2 if MODE!='preview' else Hh//4),24); np.save(f'{OUT}/{tag}_fg'+('_pre' if MODE=='preview' else '')+'.npy',f.astype('f2')); sc.render.film_transparent=False
    for o in main_objs: o.hide_render=False
    for o in fg_objs: o.hide_render=True
    if VERT: json.dump(dict(sun=SUN,cam=CAM,vert=VERT,w=W,h=Hh),open(f'{OUT}/{tag}.json','w')); sys.exit()
    # environment probe at stage for lighting the characters
    c=bpy.data.cameras.new('p'); o=bpy.data.objects.new('p',c); col.objects.link(o); o.location=(0,0,.9); o.rotation_euler=(math.pi/2,0,0); c.type='PANO'
    for holder in (c,getattr(c,'cycles',None)):
        try: holder.panorama_type='EQUIRECTANGULAR'; break
        except Exception: pass
    sc.camera=o; p=render(f'{OUT}/{SET}_probe.exr',256,128,48); np.save(f'{OUT}/{SET}_probe.npy',p.astype('f2'))
json.dump(dict(sun=SUN,cam=CAM,vert=VERT,w=W,h=Hh),open(f'{OUT}/{tag}.json','w'))
