"""An actor: takes a pose (plain numbers) and hands the renderer matrices, eyes, lids, brows and a mouth."""
import numpy as np,pickle,os,math
from rend import ROOT,srgb,frame,R_
I4=np.eye(4)
def T(v): M=np.eye(4); M[:3,3]=v; return M
def M3(R,t=(0,0,0)): M=np.eye(4); M[:3,:3]=R; M[:3,3]=t; return M
def rx(a): return R_(0,a)
def ry(a): return R_(a,0)
def rz(a): return R_(0,0,a)
def arc(a,b):
    "smallest rotation that takes direction a to b"
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b
    if c<-.9999: u=np.cross(a,[0,1.,0]); u=np.cross(a,[1.,0,0]) if np.linalg.norm(u)<.1 else u; u/=np.linalg.norm(u); return 2*np.outer(u,u)-np.eye(3)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def axis(u,a): u=np.asarray(u,float); u=u/np.linalg.norm(u); K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def ik(S,Tg,L1,L2,hint):
    d=Tg-S; n=np.linalg.norm(d); n=max(n,1e-5); u=d/n; n2=min(max(n,abs(L1-L2)+.02),(L1+L2)*.998); a=(L1*L1-L2*L2+n2*n2)/(2*n2); h=math.sqrt(max(L1*L1-a*a,0)); p=np.asarray(hint,float); p=p-u*(p@u); p/=np.linalg.norm(p)+1e-9; return S+u*a+p*h,S+u*n2
FACE=dict(open=0.,wide=1.,smile=1.,lidu=.72,lidl=-.95,lash=1.,tilt=0.,look=(0.,0.),pup=1.,browh=.35,browt=0.,tongue=0.,puff=0.,blinkL=0.,blinkR=0.,happy=0.,round=0.,sulk=0.)
class Actor:
    def __init__(s,e,name,low=False):
        C=s.C=pickle.load(open(f"{ROOT}/mesh/{name}{'_low' if low else ''}.pkl",'rb')); s.name=name; s.tag=name+('_low' if low else ''); s.B=C['rig']['B']; s.ix=C['rig']['ix']; s.scale=C['scale']
        for i,p in enumerate(C['parts']): e.add(f'{s.tag}/{i}',p)
        s.J=np.array([b['j'] for b in s.B]); s.E=np.array([b['e'] for b in s.B]); s.par=[b['par'] for b in s.B]; s.eyeF=[]
        for y in C['eyes']: x=frame(-y['fw']); f=np.stack([x[:,0]*-1,-y['fw'],x[:,1]],1); f=f if np.linalg.det(f)>0 else f*[-1,1,1]; s.eyeF.append(f)
        s.h=C['q']['Hz']+.42; s.dR={}
        if name=='elephant': s.dR={f'trunk{i}':ry(q)@rx(w) for i,(q,w) in enumerate(((-.50,.0),(-.42,.05),(-.05,.05),(-.05,.0),(-.42,-.1),(-.62,-.1)))}
    def rest(s,n): return s.J[s.ix[n]]
    # ---- pose -> matrices in model space (feet at the origin, unscaled)
    def bones(s,p):
        n=len(s.B); W=[None]*n; R=[None]*n; O=[None]*n; ex=p.get('R',{}); W_=lambda i,o,r:(O.__setitem__(i,o),R.__setitem__(i,r)); ix=s.ix; J=s.J
        W_(0,J[0],np.eye(3)); sp=p.get('spine',(0,0,0)); hr=p.get('hiprot',(0,0,0)); hp=np.array(p.get('hip',(0,0,0)),float); Rh=rz(hr[2])@ry(hr[1])@rx(hr[0]); W_(1,J[1]+hp,Rh); Rc=Rh@rz(sp[2])@ry(sp[1])@rx(sp[0]); W_(2,O[1]+Rh@(J[2]-J[1]),Rc); hd=p.get('head',(0,0,0)); W_(3,O[2]+Rc@(J[3]-J[2]),Rc@rz(hd[0])@rx(hd[1])@ry(hd[2]))
        for side,t in((-1,'L'),(1,'R')):
            a,f,h=ix['arm'+t],ix['fore'+t],ix['hand'+t]; S=O[2]+Rc@(J[a]-J[2]); d0=(J[f]-J[a]); L1=np.linalg.norm(d0); L2=np.linalg.norm(J[h]-J[f]); d0=d0/L1; q=p.get('hand'+t); hint=p.get('elbow'+t,(side*.7,.55,-.55)); 
            if q is not None and p.get('inchest'): q=O[2]+Rc@(np.array(q,float)-J[2])          # hands that hold something follow the chest
            ar=p.get('arm'+t)
            if ar is not None: u0,u1=math.radians(ar[0]),math.radians(ar[1]); q2=S+Rc@np.array([side*math.sin(u0)*math.cos(u1),-math.sin(u1),-math.cos(u0)*math.cos(u1)])*(L1+L2)*ar[2]; k_=p.get('ik'+t,1. if q is not None else 0.); q=q2 if q is None else q2+(np.array(q,float)-q2)*k_
            if q is None: q=O[2]+Rc@(J[h]-J[2])
            q=np.array(q,float); mx=(L1+L2); v=q-S; l=np.linalg.norm(v); st=min(max(l/(mx*.99),1.),1.22)                              # arms may stretch a little, as in cartoons
            E,H=ik(S,q,L1*st,L2*st,hint); Ra=arc(Rc@d0,E-S)@Rc; Rf=arc(Ra@d0,H-E)@Ra; w=p.get('wrist'+t,(0,0)); fz=(H-E)/(np.linalg.norm(H-E)+1e-9); m0=np.array([d0[2]*side*side if side>0 else -d0[2],0,-abs(d0[0])])*[1,1,1]; m0=np.array([-side*abs(d0[2]),0,-abs(d0[0])]); m1=Rf@m0; I=Rc@np.array([-side,0,0]); u_=float(fz[2]); fw_=max(0.,float(-(Rc.T@fz)[1])); ou_=max(0.,float(side*(Rc.T@fz)[0]))
            want=I*(1.5*max(u_,0)+.8*max(-u_,0))+Rc@np.array([0,-1.,0])*(1-abs(u_))*ou_+np.array([0,0,1.])*fw_*1.2; want=want-fz*(want@fz); tw=0. if np.linalg.norm(want)<1e-4 else math.atan2(float(np.cross(m1,want)@fz),float(m1@want)); tw=tw*side; tw=(tw+2*math.pi) if tw<-.62*math.pi else tw; tw=(tw+p.get('twist'+t,0.))*side; Rd=axis(fz,tw)@Rf@axis([0,1,0],w[0]*side)@axis([1,0,0],w[1]); D=np.outer(d0,d0)*(st-1)+np.eye(3); W_(a,S,axis(E-S,tw*.18)@Ra@D); W_(f,E,axis(fz,tw*.58)@Rf@D); W_(h,H,Rd*p.get('handscale',1.))
            l_,k,g=ix['leg'+t],ix['shin'+t],ix['foot'+t]; P0=O[1]+Rh@(J[l_]-J[1]); fo=p.get('foot'+t,(0,0,0,0,0)); fo=tuple(fo)+(0,)*(5-len(fo)); A=J[g]+np.array(fo[:3]); La=np.linalg.norm(J[k]-J[l_]); Lb=np.linalg.norm(J[g]-J[k]); l=np.linalg.norm(A-P0); st=min(max(l/((La+Lb)*.995),1.),1.6); K,A=ik(P0,A,La*st,Lb*st,p.get('knee'+t,(side*.18,-1,.1))); u=(J[k]-J[l_])/La; Rl=arc(Rh@u,K-P0)@Rh; u2=(J[g]-J[k])/Lb; Rs=arc(Rl@u2,A-K)@Rl; W_(l_,P0,Rl@(np.outer(u,u)*(st-1)+np.eye(3))); W_(k,K,Rs@(np.outer(u2,u2)*(st-1)+np.eye(3))); W_(g,A,rz(fo[4]*1.)@rx(fo[3]))
        for i in range(16,n) if n>16 else []:
            q=s.par[i]; r=ex.get(s.B[i]['name'],s.dR.get(s.B[i]['name'])); W_(i,O[q]+R[q]@(J[i]-J[q]),R[q] if r is None else R[q]@(R_(*r) if isinstance(r,(tuple,list)) else r))
        s.O=O; s.Rw=R; return np.array([M3(R[i],O[i]-R[i]@J[i]) for i in range(n)])
    def root(s,p):
        k=s.scale*p.get('scale',1.); sq=p.get('sq',1.); w=1/math.sqrt(max(sq,.2)); cz=p.get('pivz',0.); return T((p.get('x',0),p.get('y',0),p.get('z',0)))@M3(rz(p.get('yaw',0)))@T((0,0,cz*k))@M3(ry(p.get('roll',0))@rx(p.get('pitch',0)))@T((0,0,-cz*k))@M3(np.diag([k*w,k*w,k*sq]))
    def draw(s,e,p,low=None,shadow=True,shells=None,face=None,hat=True,oc=True,only=None):
        C=s.C; F={**FACE,**(p.get('face') or {}),**(face or {})}; B=s.bones(p); G=s.root(p); BW=G@B; k=s.scale*p.get('scale',1.); s.BW=BW; s.G=G; ih=s.ix['head']; Hd=BW[ih]; W=lambda b,v:(BW[s.ix[b]]@np.array([*v,1.]))[:3]
        if oc:
            e.O+= [(*W(b,c),r*k) for b,c,r in C['occ']]; rh=s.C['q']['ra'][2]*1.25
            for t in'LR': h=s.B[s.ix['hand'+t]]; f=s.B[s.ix['fore'+t]]; g=s.B[s.ix['foot'+t]]; m=s.B[s.ix['shin'+t]]; e.O+=[(*W('hand'+t,(h['j']+h['e'])/2),rh*k),(*W('fore'+t,(f['j']+f['e'])/2),rh*.8*k),(*W('foot'+t,g['j']+[0,-.05,-.02]),.105*k),(*W('shin'+t,m['j']),m['r']*k)]
        mo=C.get('mouth'); mu=(0,0,0,0); mc=(0,0,0,.1); jaw=0.
        if mo: w=mo['w']*F['wide']; o=max(F['open'],0.); room=mo.get('room',.16); h=o*min(mo['w']*1.05,room*.80,.165); jaw=o*min(mo['w']*.42,room*.42,.070); mu=(w,h,mo['curve']*F['smile'],F['round']); mc=(*mo['c'],mo['w'])
        ck=C.get('cheek'); cav=None
        if mo and mu[1]>.012: cav=tuple(np.linalg.inv(Hd@T(np.array(mo['c'])+[0,.10,-(h+jaw*.85)*.40])@M3(np.diag([w*1.05,.21,(h+jaw*.85)*.95+.02]))).T.ravel())
        for i,q in enumerate(C['parts']):
            if only and q['name'] not in only: continue
            b=BW; key=q.get('key')
            if hat and p.get('hat') and (len(p['hat'])<3 or p['hat'][2]<.12) and q['name'].startswith('tuft') and q['name']!='tuft1': continue
            if key:
                r=None; pv=np.array(q.get('piv',(0,0,0)),float); a=F['open']
                if key=='beaku': r=M3(rx(-a*.30)@np.diag([1-.22*F['round'],1+.10*F['round'],1.]))
                elif key=='beakl': r=M3(rx(a*.66)@np.diag([1-.22*F['round'],1+.05*F['round'],1.]))
                elif key in p: r=M3(R_(p[key][0],p[key][1]))
                if r is not None: j=int(q['v'][0,15]); b=BW.copy(); b[j]=BW[j]@T(pv)@r@T(-pv)
            u={}; hdp=q['name']=='head'
            if cav and not hdp and not key: u['uCav']=cav
            if hdp and mo: u.update(uMo=mu,uMc=tuple(mo['c']),uLipC=tuple(srgb(mo.get('lip','8a2f35'))))
            if q['mat']=='cloth': u['uPat']=q.get('pat',0)
            if q['mat']=='fur': u['uDens']=q.get('dens',9.*(.8 if q['name'] in('wool','cap','sleeve','mane') else 1.)/ (1.))
            e.draw(f'{s.tag}/{i}',q['mat'],b,shadow,jaw if hdp else 0.,F['puff']*.03 if hdp else 0.,mc,k,u,shells=shells,cheek=ck if hdp else None,cen=G[:3,3])
        if only: return
        # inside of the mouth
        if mo and mu[1]>.012:
            c=np.array(mo['c']); w,h=mu[0],mu[1]; tot=h+jaw*.85; yy=lambda z:np.interp(-z,-mo['dz'],mo['dy']); e.draw('ball','bagi',Hd@T(c+[0,.125+max(yy(-h*.5),0),-tot*.40])@M3(np.diag([w*1.05,.135,tot*.70+.012])),False)
            if h>.012: lo=min(tot+.07,mo.get('room',.16)+.02); up=.12; e.draw('ball','bagi',Hd@T(c+[0,.17,(up-lo)/2])@M3(np.diag([w+.115,.03,(up+lo)/2])),False)        # a dark wall behind it all: from the side nothing but mouth is seen
            if F['open']>.16 and F['round']<.6 and mo['w']<.26: e.draw('ball','teeth',Hd@T(c+[0,.052+max(yy(h*.13),0),h*.13+.010+(mo['curve']*F['smile'])*.12])@M3(np.diag([w*.80,.056,.020+.022*min(F['open'],1.)])),False)
            tz=tot*(.84-.30*F['tongue']); e.draw('ball','tongue',Hd@T(c+[0,.108+max(yy(-h*.9),0)-.05*F['tongue'],-tz])@M3(rx(.25)@np.diag([w*.62,.085,tot*.34+.004])),False)
        if C.get('beak'):
            c=C['beak']['p']; a=F['open']
            if a>.03: e.draw('ball','bag',Hd@T(c+np.array([0,.035,-.004-a*.030]))@M3(np.diag([.100*(1-.2*F['round']),.115,.012+.060*a])),False); e.draw('ball','tongue',Hd@T(c+np.array([0,-.020,-.022-a*.062]))@M3(rx(a*.55)@np.diag([.058,.085,.012+.012*a])),False)
        # eyes
        lx,ly=F['look']; gz=np.array([math.sin(lx)*math.cos(ly),-math.cos(lx)*math.cos(ly),math.sin(ly)])
        for i,y in enumerate(C['eyes']):
            f=s.eyeF[i]; sd=y['side']; g=f.T@gz; la=(math.atan2(g[0],-g[1]),math.asin(np.clip(g[2],-1,1))); M=Hd@T(y['c'])@M3(f); bl=max(F['blinkL' if sd<0 else 'blinkR'],0.); hp=F['happy']; tu,tl=F['lidu']+.95*ly,F['lidl']+.55*ly; mt=.30*hp-.34*(1-hp); c=max(bl,hp); tu=tu*(1-c)+mt*c; tl=tl*(1-c)+(mt-.012)*c; ld=(tu,tl,F['tilt']*sd,0.); lc=y['lid']
            if s.name=='cow' and sd<0: lc=srgb('5b4a50')
            if c<.985: e.draw('ball','eye',M@M3(np.diag(y['R'])),False,u=dict(uLook=la,uIris=tuple(y['iris']),uLid=ld,uPup=F['pup'],uEsc=1.),oc=[])
            e.draw('ball','lid',M@M3(np.diag(y['R']*1.075)),False,u=dict(uLid=ld,uLash=F['lash']*(1.+.5*c),uLook=la),col=lc)
            if y['lash']:
                for k_ in range(y['lash']):
                    an=.55+.32*k_; el=tu+.05; x=sd*math.sin(an); q=np.array([x,-math.cos(an)*math.cos(el),math.cos(an)*math.sin(el)]); q=q/np.linalg.norm(q)*1.08*y['R']; dv=np.array([sd*(.55+.25*k_),-.55,.55-.16*k_+.4*(el-.5)]); fr=frame(dv); e.draw('ball','matte',M@T(q)@M3(fr@np.diag([.0085,.0085,.030])@np.eye(3))@T((0,0,.75)),False,col=(.02,.012,.014))
        br=C.get('brow')
        if br:
            for g in br['B']:
                h=np.clip(F['browh'],0,1.6); hh=np.interp(h,[0,1.6],[g['h'][0],g['h'][-1]]); pt=np.array([[np.interp(hh,g['h'],g['p'][:,j,a]) for a in range(3)] for j in(0,4,8)]); nn=np.array([np.interp(hh,g['h'],g['n'][:,4,a]) for a in range(3)]); nn/=np.linalg.norm(nn); xx=pt[2]-pt[0]; L=np.linalg.norm(xx)/2; xx/=2*L; zz=np.cross(xx,-nn); zz/=np.linalg.norm(zz); xx=np.cross(-nn,zz); f=np.stack([xx,-nn,zz],1); f=f if np.linalg.det(f)>0 else f*[-1,1,1]; r=br['r']
                e.draw('brow','matte',Hd@T(pt[1]+nn*.022)@M3(f)@M3(ry(g['side']*F['browt']))@M3(np.diag([L*.80,.085*r/.019,.085*r/.019*1.1])),False,col=srgb(br['col']))
        if p.get('hat') and s.name=='pip':
            ha=p['hat'] if isinstance(p['hat'],(tuple,list)) else (0,0,0); hM=Hd@T((0,.075+0,1.392+ha[2]))@M3(R_(ha[0],-.24+ha[1]))@M3(np.eye(3)*1.10); e.draw('hat','straw',hM,shadow); e.draw('hatu','straw',hM,False)
