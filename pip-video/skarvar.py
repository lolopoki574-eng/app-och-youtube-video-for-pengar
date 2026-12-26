"""skarvar.py FILE - finds sudden jumps between neighbouring frames in a finished film and says whether each is one of the intended cuts."""
import sys,subprocess,numpy as np
b=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-vf','scale=320:180:flags=area,format=gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,180,320).astype('f4')
d=np.abs(np.diff(b,axis=0)).mean((1,2)); o=[]
for i in range(3,len(d)-3):
    n=np.r_[d[i-3:i],d[i+1:i+4]]
    if d[i]>4.5 and d[i]>2.6*np.median(n)+1: o.append((round((i+1)/30,2),round(float(d[i]),1),round(float(np.median(n)),1)))
print('bildrutor',len(b)); print('hopp (tid, storlek, normal):',o)
s=[(c,round(float(d[c*30-1]),2),round(float(np.median(np.r_[d[c*30-4:c*30-1],d[c*30:c*30+3]])),2)) for c in (125,126,127,128,129,130,138,156,157,158,159)]; print('skarvar vid omgjorda delar (tid, skillnad, normal):',s)
