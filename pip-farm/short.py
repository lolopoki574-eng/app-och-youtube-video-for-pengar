"""Upright Shorts: one verse, from the knocks to the last sound. First the picture:  film.py -v 15 16 .. 22  (pig) or 65 .. 72 (elephant).
short.py ANIMAL OUT.mp4 [SONG.wav]"""
import sys,os,subprocess,numpy as np,soundfile as sf,cv2; cv2.setNumThreads(1)
import scenes,overlay; from film import frames,tb; from overlay import glyph,blit,back,sm,WHITE,SUN; from story import V; from song import FPS,Q; from stage import OFF
W,H=1080,1920; HOOK=dict(pig=("WHO'S IN","THE MUD?"),elephant=("WHO'S AT","THE DOOR?"),cow=("WHO'S IN","THE BARN?"),sheep=("WHO'S IN","THE BUSH?"),frog=("WHO'S IN","THE POND?"),cat=("WHO'S IN","THE HAY?"),lion=("WHO'S IN","THE BUSH?"))
def hook(img,t,a):
    "the question that makes you stay, during the knocks"
    b=V[a]; t1=b+18.6
    if t>t1+.4: return
    for r,s in enumerate(HOOK[a]):
        x=0; f=overlay.font(132); w=[f.getlength(c) for c in s]; n=sum(w)
        for z in(0,1):
            x=0.
            for i,c in enumerate(s):
                if c!=' ': k=back((t-b-15.5+.45-.05*(i+r*5))/.42,1.8)*(1-sm(t1+.02*i,t1+.25+.02*i,t)); g=glyph(c,132,SUN if r else WHITE); blit(img,g[z],g[2],g[3],W/2-n/2+x+w[i]/2,1336+r*136-10*abs(np.sin((t+.12*i)*np.pi)),max(k,0.),1.,.03*np.sin((t+i*.4)*np.pi))
                x+=w[i]
if __name__=='__main__':
    a,out=sys.argv[1:3]; wav=sys.argv[3] if len(sys.argv)>3 else '_tmp/song.wav'; A,B=V[a]+15.5,V[a]+52; F=frames(A,B); idx={f:(i,k) for i,s in enumerate(scenes.SHOTS) for k,f in enumerate(frames(s[0],s[1])) if A<=tb(f)<B}
    P=[p for p in overlay.phrases() if p['a']<V[a]+51]; P[-1]['b']=V[a]+53; overlay.PH=P                # nothing of the next verse
    y,sr=sf.read(wav); t0,t1=F[0]/FPS,(F[-1]+1)/FPS; y=y[int(t0*sr):int(t1*sr)].copy(); n=int(.012*sr); m=int(.10*sr); y[:n]*=np.linspace(0,1,n)[:,None]; y[-m:]*=np.linspace(1,0,m)[:,None]; tmp=f'_tmp/short_{a}.wav'; sf.write(tmp,y,sr,subtype='PCM_24')
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',tmp,'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int','-c:v','libx264','-preset','slow','-crf','17','-profile:v','high','-pix_fmt','yuv420p','-g','48','-bf','2','-maxrate','24M','-bufsize','36M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','aac','-b:a','320k','-movflags','+faststart',out],stdin=subprocess.PIPE); cur=None
    for f in F:
        i,k=idx[f]
        if cur!=i: cur=i; r=subprocess.Popen(['ffmpeg','-v','fatal','-threads','1','-i',f'rawv/{i:03d}.mkv','-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
        b=r.stdout.read(W*H*3); assert len(b)==W*H*3,(i,k); im=np.frombuffer(b,'u1').reshape(H,W,3).copy(); t=tb(f); im=overlay.draw(im,t,vert=True); hook(im,t,a); p.stdin.write(im.tobytes())
    p.stdin.close(); assert p.wait()==0; print('klar',out,len(F),'bilder',round(len(F)/FPS,2),'s',os.path.getsize(out)//2**20,'MB')
