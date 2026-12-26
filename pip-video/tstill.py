# tstill.py LANG out.jpg t...  : text layer on rendered chunks (or a quick 3D frame when the chunk is missing)
import sys,subprocess,os; from titles import *
lang,out=sys.argv[1:3]; ts=[float(x) for x in sys.argv[3:]]; ims=[]; e=None
for t in ts:
    c=int(t); f=f'raw/{c:03d}.mkv'
    if os.path.exists(f): im=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',f'{int((t-c)*30)/30:.4f}','-i',f,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(H,W,3).copy()
    else:
        if e is None: e=Engine(960,540,1.0,5)
        im=cv2.resize(render_at(e,t),(W,H))
    ims.append(cv2.resize(overlay(im,t,lang),(640,360),interpolation=cv2.INTER_AREA)); sc,l=scene(t); cv2.putText(ims[-1],f'{sc} {l:.2f}',(6,352),0,.45,(0,0,0),3); cv2.putText(ims[-1],f'{sc} {l:.2f}',(6,352),0,.45,(255,255,255),1)
while len(ims)%3: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+3]) for i in range(0,len(ims),3)])[...,::-1],[1,88])
