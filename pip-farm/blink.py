"blink.py K N [DIR] : looks in the finished shots for things that flash or vanish in one single picture. Prints shot, picture, place and strength."
import sys,glob,subprocess,numpy as np,os
K,N=int(sys.argv[1]),int(sys.argv[2]); D=sys.argv[3] if len(sys.argv)>3 else 'raw'; W,H=(320,180) if D=='raw' else (180,320); R=[]
for f in sorted(glob.glob(D+'/*.mkv'))[K::N]:
    b=subprocess.run(['ffmpeg','-v','error','-threads','1','-i',f,'-vf',f'scale={W}:{H}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; a=np.frombuffer(b,'u1').reshape(-1,H,W,3).astype('f4')
    T=lambda x: x.mean(-1).reshape(len(x),H//20,20,W//20,20).mean((2,4)); d1=T(abs(a[1:-1]-a[:-2])); d2=T(abs(a[2:]-a[1:-1])); d3=T(abs(a[2:]-a[:-2])); s=np.minimum(d1,d2)-d3; k=np.argsort(-s.reshape(len(s),-1).max(1))[:2]
    for i in k: y,x=np.unravel_index(s[i].argmax(),s[i].shape); R.append((float(s[i].max()),os.path.basename(f)[:3],int(i+1),(int(x*20+10)*6,int(y*20+10)*6)))
    j=abs(a[1:]-a[:-1]).mean((1,2,3)); R.append((-1.,os.path.basename(f)[:3],'medel',round(float(j.mean()),2),'max',round(float(j.max()),1),'vid',int(j.argmax()+1)))
for r in sorted([r for r in R if r[0]>=0],reverse=True)[:14]: print(*r)
