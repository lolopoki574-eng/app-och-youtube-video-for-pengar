"""rutor.py LANG out.jpg t...  - finished film frames (rendered chunks + text), large, for close inspection"""
import sys,subprocess; from titles import *
lang,o=sys.argv[1:3]; q=[float(x) for x in sys.argv[3:]]; ims=[]
for t in q:
    c=int(t); i=round((t-c)*30); b=subprocess.run(['ffmpeg','-v','error','-i',f'raw/{c:03d}.mkv','-vf',f'select=eq(n\\,{i}),scale=in_color_matrix=bt709:in_range=tv:out_range=pc','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    if len(b)<1920*1080*3: print('saknas',t); continue
    ims.append(cv2.resize(overlay(np.frombuffer(b,np.uint8).reshape(-1,1080,1920,3)[0].copy(),t,lang),(960,540),interpolation=cv2.INTER_AREA))
while len(ims)%3: ims.append(ims[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(ims[k:k+3]) for k in range(0,len(ims),3)])[...,::-1],[1,90])
