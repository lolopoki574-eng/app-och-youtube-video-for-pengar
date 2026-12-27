"""Contact sheets: sheet.py OUT.jpg FROM TO [STEP]   (beats) or a list of single beats  t1,t2,.."""
import sys,os,time,cv2; import scenes; from scenes import *
def find(t):
    for a,b,fn,q in scenes.SHOTS:
        if a<=t<b: return a,b,fn,q
def frame_(S,t,**o): a,b,fn,q=find(t); S.vk=scenes.VK.get(fn.__name__+(':'+q[1] if len(q)>1 and isinstance(q[1],str) else ''),S.vk0); S.look_=getattr(S,'look_',np.array([0,-9.6,1.8])); fn(S,t,*q); kw=finish(S,fn(S,t,*q)); kw.update(o); return S.e.render(**kw)
if __name__=='__main__':
    W=int(os.environ.get('PW',480)); H=W*9//16 if 'VERT' not in os.environ else W*16//9; S=Stage(W,H,float(os.environ.get('SS',1.25)),int(os.environ.get('SH',6))); c=int(os.environ.get('COLS',4)); L=[]
    if ',' in sys.argv[2] or len(sys.argv)==3: ts=[float(x) for x in sys.argv[2].split(',')]
    else:
        a,b=float(sys.argv[2]),float(sys.argv[3]); ts=[]
        for A,B,fn,q in scenes.SHOTS:
            if B<=a or A>=b: continue
            n=int(sys.argv[4]) if len(sys.argv)>4 else 4; ts+=[A+(B-A)*(i+.5)/n for i in range(n)]
    for t in ts:
        t0=time.time(); im=frame_(S,t)[...,::-1].copy(); r=find(t); cv2.putText(im,f'{t:.1f} {r[2].__name__}'+(f' +{t-r[3][0]:.1f}' if r[3] else ''),(6,16),0,.45,(0,0,0),3); cv2.putText(im,f'{t:.1f} {r[2].__name__}'+(f' +{t-r[3][0]:.1f}' if r[3] else ''),(6,16),0,.45,(255,255,255),1); L.append(im); print(f'{t:.1f}',round(time.time()-t0,2),end=' ',flush=True)
    while len(L)%c: L.append(np.zeros_like(L[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(L[i:i+c]) for i in range(0,len(L),c)]),[1,88]); print()
