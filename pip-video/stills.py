# stills.py out.png t1 t2 ...  -> contact sheet of frames (640x360 each)
import sys,cv2,numpy as np,time; from anim import *
e=Engine(960,540,1.25,10); ims=[]; ts=[float(x) for x in sys.argv[2:]]
for t in ts:
    im=render_at(e,t,pre='--pre' in sys.argv).copy(); im=cv2.resize(im,(640,360),interpolation=cv2.INTER_AREA); sc,lt=scene(t); cv2.putText(im,f'{sc} {lt:.2f}',(8,20),0,.55,(255,255,255),3); cv2.putText(im,f'{sc} {lt:.2f}',(8,20),0,.55,(0,0,0),1); ims.append(im)
while len(ims)%3: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(ims[i:i+3]) for i in range(0,len(ims),3)])[...,::-1])
