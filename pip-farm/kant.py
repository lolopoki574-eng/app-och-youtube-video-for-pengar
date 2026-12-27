"kant.py K N [-v] [shots] : every fat word in every shot: does any letter stick out of the picture, and by how much?"
import sys,os; import numpy as np, scenes, stage, math, pickle; from sheet import *; from film import frames,tb
A_=[a for a in sys.argv[1:] if a!='-v']; VV='-v' in sys.argv; W,H=(1080,1920) if VV else (1920,1080); S=Stage(W//20,H//20,1.,1); D=pickle.load(open('mesh/letters.pkl','rb')); BB={}; REC=[]; CUR=[None]
def bb(c):
    if c not in BB: v=np.asarray(D[c]['b']['v'],float)[:,:3]; BB[c]=(v.min(0),v.max(0))
    return BB[c]
def draw(n,mat,M=None,*a,**k):
    if isinstance(n,str) and n.startswith('L/') and n.endswith('/b'): REC.append((CUR[0],n[2:-2],np.array(M)))
S.e.render=lambda **k: None; S.e.draw=draw; wd=S.word
def word(text,p,h,t0,t1=None,**k): CUR[0]=(text,round(float(t0),2)); return wd(text,p,h,t0,t1,**k)
S.word=word; K,N_=int(A_[0]),int(A_[1])
for i,(a,b,fn,q) in enumerate(scenes.SHOTS):
    if i%N_!=K or len(A_)>2 and str(i) not in A_[2].split(','): continue
    F=frames(a,b); S.vk=scenes.VK.get(fn.__name__+(':'+q[1] if len(q)>1 and isinstance(q[1],str) else ''),S.vk0); S.look_=np.array([0,-9.6,1.8]); fn(S,tb(F[0]),*q); O={}
    for m,f in enumerate(F):
        if m%int(os.environ.get("STEG","3")): continue
        REC.clear(); t=tb(f); kw=finish(S,fn(S,t,*q)); c=np.array(kw['cam']['pos'],float); l=np.array(kw['cam']['look'],float)-c; l/=np.linalg.norm(l); r=np.cross(l,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,l); w=math.tan(math.radians(kw['cam']['fov'])/2)
        for key,ch,M in REC:
            lo,hi=bb(ch); P=np.array([[x,y,z,1.] for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])])@M.T; d=P[:,:3]-c; z=d@l; X=W/2+(d@r)/z/w*W/2; Y=H/2-(d@u)/z/w*W/2
            o=dict(v=-X.min(),h=X.max()-W,upp=-Y.min(),ner=Y.max()-H)
            for k_,v in o.items():
                if v>3: e=O.setdefault((key,k_),[0,0,'']); e[1]+=1; e[0]=max(e[0],v); e[2]=''.join(sorted(set(e[2]+ch)))
    for (key,k_),(v,n,ch) in O.items(): print(f'{i:03d} {fn.__name__:9} {str(q)[:26]:26} {key[0]!r:16} vid {key[1]:7} {k_:4} {v:5.0f} punkter utanför, {n} bokstavsbilder, {ch}',flush=True)
print('klar',K,flush=True)
