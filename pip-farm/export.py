"""Moving props: built with the same tools as the places, then stored as plain meshes for the renderer. -> mesh/props.pkl   Each prop: list of (material, vertices, faces)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from blib import *
import blib,pickle; from props import *
H[0]=lambda x,y:0.*x; CUR[0]='mid'; LAYER.clear() if hasattr(LAYER,'clear') else None; OUT={}
MAT=dict(door='matte',doortrim='matte',hinge='metal',rotor='matte',sunfl='matte',pad='skin',lotus='matte',wood='gloss',dark='gloss',str='metal',hay='matte',cloth='matte',baln='gloss',string='matte',mic='metal',gold='metal')
def grab(name,fn,mat=None):
    old=set(bpy.data.objects); fn(); L=[]; dg=bpy.context.evaluated_depsgraph_get()
    for o in [o for o in bpy.data.objects if o not in old]:
        if o.type!='MESH': continue
        e=o.evaluated_get(dg); m=e.to_mesh(); m.calc_loop_triangles(); nl=len(m.loops); V=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',V); V=V.reshape(-1,3); li=np.empty(nl,'i4'); m.loops.foreach_get('vertex_index',li); N=np.empty(nl*3,'f4'); m.corner_normals.foreach_get('vector',N); N=N.reshape(-1,3); T=np.empty(len(m.loop_triangles)*3,'i4'); m.loop_triangles.foreach_get('loops',T); T=T.reshape(-1,3)
        ca=m.color_attributes[0] if len(m.color_attributes) else None; C=np.ones((nl,3),'f4')*.8
        if ca is not None: q=np.empty(len(ca.data)*4,'f4'); ca.data.foreach_get('color',q); q=q.reshape(-1,4)[:,:3]; C=q if len(q)==nl else q[li]
        M=np.array(o.matrix_world); P=V[li]@M[:3,:3].T+M[:3,3]; N=N@np.linalg.inv(M[:3,:3]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        k=np.round(np.hstack([P*4000,N*60,C*200])).astype('i8'); _,ix,inv=np.unique(k,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); P,N,C=P[ix],N[ix],C[ix]; T=inv[T]; z=np.zeros((len(P),8),'f4'); z[:,4]=1
        L.append((mat or MAT.get(o.name.split('.')[0],'matte'),np.hstack([P,N,C,C,np.full((len(P),1),-1.),np.ones((len(P),1)),np.zeros((len(P),1)),z]).astype('f4'),T.astype('i4'))); print(name,o.name,L[-1][0],len(P),len(T)); e.to_mesh_clear(); bpy.data.objects.remove(o)
    OUT[name]=L
for sd,n in((-1,'doorL'),(1,'doorR')): grab(n,lambda:bdoor(np.eye(4),sd,0.,.92))
grab('rotor',lambda:windrotor((0,0,0),0.,1.,0.))
grab('flower',lambda:sunflower(0,0,1.62,.36,3,-1.))
def pad():
    lilypads([(0,0)],5,0.,1.,None)
grab('pad',pad)
def stem():
    "stalk and leaves that stand in front of the lion"
    A=Acc(); t=np.linspace(0,1,10)[:,None]; P=np.array([0,0,-.03])+np.array([.03,0,.86])*t+np.array([.05,0,0])*np.sin(t*3.1); A.tube(P,np.linspace(.060,.050,10),'5f9a34',12); g=S('58ab35')
    for q,(z,a,L) in enumerate(((.22,-.25,.62),(.34,np.pi+.2,.66),(.55,.1,.55),(.66,np.pi-.15,.50))):
        d=np.array([math.cos(a),-.25,.42]); d/=np.linalg.norm(d); e=np.array([0,-.35,1.]); e-=d*(e@d); e/=np.linalg.norm(e); n=np.cross(d,e); u=np.linspace(0,1,9); W=L*.30*np.sin(np.pi*u**.75)**.8+.004; ce=np.array([.03*z,0,z])+d*u[:,None]*L-np.array([0,0,1.])*(u**2.4*L*.42)[:,None]
        V=np.vstack([ce-e*W[:,None]*.9+n*.02*0,ce+n*(-.030*np.sin(np.pi*u))[:,None],ce+e*W[:,None]]); I=np.arange(27).reshape(3,9); A.add(V,np.concatenate([np.stack([I[k,:-1],I[k,1:],I[k+1,1:],I[k+1,:-1]],1) for k in(0,1)]),None,np.vstack([np.tile(g*(.9+.1*q%2),(9,1)),np.tile(g*.62,(9,1)),np.tile(g*1.12,(9,1))]))
    A.done('sunfl',vc(.5,.25,.28),0,True)
grab('stem',stem)
def uke():
    "a small ukulele: the body lies in the x-z plane, the neck points along +x, the front faces -y"
    A=Acc(); n=64; a=np.linspace(0,2*np.pi,n,endpoint=False); r=lambda a:1.; X=np.cos(a); Z=np.sin(a); w=np.where(X<.18,1.,1.)
    out=np.stack([.21*X*1.0-.02,.150*Z*(1.10-.34*np.exp(-((X-.22)/.30)**2)-.22*np.clip(X,0,1))],1)
    for y0,y1,c,k in((-.045,.045,'a8602a',1.),(-.052,-.045,'e9a552',.985),(.045,.050,'8f4f22',.985)): V=np.vstack([np.stack([out[:,0]*k,np.full(n,y0),out[:,1]*k],1),np.stack([out[:,0]*k,np.full(n,y1),out[:,1]*k],1),[[-.02,y0,0],[-.02,y1,0]]]); j=(np.arange(n)+1)%n; i=np.arange(n); A.add(V,np.stack([i,j,j+n,i+n],1),np.vstack([np.stack([np.full(n,2*n),j,i],1),np.stack([np.full(n,2*n+1),i+n,j+n],1)]),c)
    A.torus((-.02+.05,-.053,0),.050,.007,'5b2f14',rot('x',math.pi/2),32,8); A.cyl((.03,-.0535,0),(.03,-.050,0),.047,'2a1408',32); A.box((-.135,-.060,0),(.018,.012,.10),'5b2f14'); A.box((.345,-.052,0),(.36,.030,.046),'8a4c22'); A.box((.345,-.069,0),(.36,.006,.044),'3a1d0e')
    for q in range(6): A.box((.20+.052*q,-.0735,0),(.005,.004,.042),'e6d7b0')
    A.box((.565,-.050,0),(.10,.028,.075),'a8602a')
    for sx in(-1,1):
        for q in(0,1): A.ell((.545+.042*q,-.050,sx*.050),(.011,.011,.016),'fff3d6',sub=2)
    A.done('wood',vc(.3,.5),.004,True)
    B=Acc(); [B.tube([[-.135,-.068,z*1.2],[.545,-.076,z]],.0022,'f7f3ea',6) for z in(-.015,-.005,.005,.015)]; B.done('string',vc(.3,.5),0,True)
grab('uke',uke)
def shaker():
    A=Acc(); A.ell((0,0,.10),(.062,.062,.072),'ff5a4e'); A.torus((0,0,.10),.062,.008,'ffd23c',None,30,8); A.tube([[0,0,-.09],[0,0,.05]],.018,'d9a05b',12); A.done('wood',vc(.3,.5),0,True)
grab('maraca',shaker)
def drum():
    A=Acc(); A.lathe([(0,0),(.20,0),(.205,.01),(.205,.20),(.20,.21)],'e8372c',48); A.lathe([(.198,.208),(.12,.212),(0,.213)],'fff6e3',48); [A.torus((0,0,z),.207,.012,'ffd23c',None,48,8) for z in(.012,.200)]
    for q in range(8): t=q*math.pi/4; A.beam((.212*math.cos(t),.212*math.sin(t),.02),(.212*math.cos(t+.39),.212*math.sin(t+.39),.19),.012,.012,'fff6e3',up=(math.cos(t),math.sin(t),0)); 
    A.done('wood',vc(.3,.5),0,True)
grab('drum',drum)
def stick(): A=Acc(); A.tube([[0,0,-.02],[0,0,.24]],[.011,.008],'e2b06a',10); A.ell((0,0,.25),(.017,.017,.022),'fff3d6',sub=2); A.done('wood',vc(.3,.5),0,True)
grab('stick',stick)
for i,c in enumerate(('f0453a','ffc928','3fa7f0','5cc24a','ff7ab8','a66bff')): grab(f'balloon{i}',lambda:balloon(0,0,0,c))
def cuke():
    A=Acc(); A.cyl((0,-.010,0),(0,.010,0),.098,'3f9a3a',36); A.cyl((0,-.0125,0),(0,-.009,0),.088,'dff2b0',36)
    for q in range(7): t=q*2*math.pi/7; A.ell((.045*math.cos(t),-.0125,.045*math.sin(t)),(.008,.003,.016),'f7fbdc',rot('y',math.pi/2-t),sub=2)
    A.done('wood',vc(.3,.5),0,True)
grab('cuke',cuke)
def hayclump(sd):
    R=np.random.default_rng(sd); A=Acc()
    for i in range(170): p=R.normal(0,1,3); p/=np.linalg.norm(p); p=p*[.24,.20,.11]*R.uniform(.5,1.); p[2]=abs(p[2]); d=np.cross(p/[.24,.2,.11],R.normal(0,1,3)); d/=np.linalg.norm(d); L=R.uniform(.07,.15); A.beam(p-d*L/2,p+d*L/2,.010,.006,S('efc04f')*R.uniform(.75,1.2),up=(.3,.5,.8))
    A.ell((0,0,.02),(.20,.16,.09),'c9932f',sub=3,wob=.1); A.done('hay',vc(.7,.1),0)
grab('hay',lambda:hayclump(1))
pickle.dump(OUT,open('mesh/props.pkl','wb')); print('props',len(OUT),sum(len(p[1]) for L in OUT.values() for p in L))
