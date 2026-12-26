# pass.py LANG out_prefix t0 t1 step : low-resolution pass through the whole film with text, four workers, contact sheets of 48 frames
import sys; from multiprocessing import get_context
def work(q):
    lang,ts=q; from titles import overlay,W,H; from anim import render_at,Engine; from tl import scene; import cv2; e=Engine(960,540,1.0,6); o=[]
    for t in ts: im=overlay(cv2.resize(render_at(e,t),(W,H)),t,lang); im=cv2.resize(im,(400,225),interpolation=cv2.INTER_AREA); s,l=scene(t); cv2.putText(im,f'{t:.1f} {s} {l:.1f}',(5,219),0,.42,(0,0,0),3); cv2.putText(im,f'{t:.1f} {s} {l:.1f}',(5,219),0,.42,(255,255,255),1); o.append((t,im))
    return o
if __name__=='__main__':
    import cv2,numpy as np; lang,out=sys.argv[1:3]; a,b,s=map(float,sys.argv[3:6]); ts=[round(x,3) for x in np.arange(a,b,s)]
    with get_context('spawn').Pool(4) as p: r=dict(sum(p.map(work,[(lang,ts[k::4]) for k in range(4)]),[]))
    N=36
    for i in range(0,len(ts),N):
        q=[r[t] for t in ts[i:i+N]]
        while len(q)%6: q.append(np.zeros_like(q[0]))
        cv2.imwrite(f'{out}{i//N}.jpg',np.vstack([np.hstack(q[j:j+6]) for j in range(0,len(q),6)])[...,::-1],[1,84])
