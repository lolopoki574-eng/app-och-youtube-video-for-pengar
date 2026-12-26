# crops.py out.jpg "t,cx,cy" ...  : full-resolution crops (900x700 around cx,cy) from rendered chunks
import sys,subprocess,numpy as np,cv2; ims=[]
for a in sys.argv[2:]:
    t,cx,cy=map(float,a.split(',')); c=int(t); im=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{int((t-c)*30)/30:.4f}','-i',f'raw/{c:03d}.mkv','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(1080,1920,3); x=int(np.clip(cx-430,0,1920-860)); y=int(np.clip(cy-330,0,1080-660)); q=im[y:y+660,x:x+860].copy(); cv2.putText(q,f'{t}',(8,650),0,.7,(255,255,255),2); ims.append(q)
while len(ims)%3: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(ims[i:i+3]) for i in range(0,len(ims),3)])[...,::-1],[1,86])
