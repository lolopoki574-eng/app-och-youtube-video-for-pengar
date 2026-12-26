"""synk.py FILE MIX.wav - is the sound in the finished file the approved mix, starting at the same moment? Prints the offset in ms and the likeness (1 = same)."""
import sys,subprocess,numpy as np
def rd(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,'f4')
a,b=rd(sys.argv[1]),rd(sys.argv[2]); n=min(len(a),len(b)); out=[]
for c in np.linspace(.12,.88,5):
    i=int(c*n); w=16000; x=a[i-w:i+w]; y=b[i-w:i+w]; F=np.fft.rfft(x-x.mean(),4*w)*np.conj(np.fft.rfft(y-y.mean(),4*w)); r=np.fft.irfft(F); k=int(np.argmax(np.abs(r))); k=k-4*w if k>2*w else k
    out.append((round(k/16,2),round(float(r.max()/np.sqrt((x*x).sum()*(y*y).sum()+1e-12)),3)))
print(sys.argv[1].split('/')[-1],'langd',round(len(a)/16000,2),round(len(b)/16000,2),'forskjutning ms/likhet:',out)
