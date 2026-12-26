# hi.py out.jpg "t,cx,cy" ... : crops (860x660) rendered straight from the current scene code at film quality, four workers
import sys; from multiprocessing import get_context
def work(q):
    from anim import render_at,Engine; import cv2,numpy as np; e=Engine(1920,1080,1.25,11); o=[]
    for i,a in q:
        t,cx,cy=map(float,a.split(',')); im=render_at(e,t).copy(); x=int(np.clip(cx-430,0,1060)); y=int(np.clip(cy-330,0,420)); c=im[y:y+660,x:x+860].copy(); cv2.putText(c,f'{t}',(8,650),0,.7,(255,255,255),2); o.append((i,c))
    return o
if __name__=='__main__':
    import cv2,numpy as np; A=list(enumerate(sys.argv[2:])); N=min(4,len(A))
    with get_context('spawn').Pool(N) as p: r=dict(sum(p.map(work,[A[k::N] for k in range(N)]),[]))
    ims=[r[i] for i in range(len(A))]
    while len(ims)%3: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(ims[i:i+3]) for i in range(0,len(ims),3)])[...,::-1],[1,86])
