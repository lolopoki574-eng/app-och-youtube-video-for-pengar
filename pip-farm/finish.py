"""Puts words, badge and wipes on top of the shots and packs the film: finish.py K N | finish.py join OUT.mp4 [SONG.wav]"""
import sys,os,subprocess,glob,numpy as np; import cv2; cv2.setNumThreads(1)
import scenes,overlay; from film import frames,tb,N; from song import FPS
W,H=1920,1080; C=4*FPS                                  # pieces of four seconds, each a closed group of pictures
def where(): return {f:(i,k) for i,s in enumerate(scenes.SHOTS) for k,f in enumerate(frames(s[0],s[1]))}
class Reader:
    def __init__(s): s.i=None
    def get(s,i,k):
        if s.i!=i or k<s.k: s.i=i; s.k=-1; s.p=subprocess.Popen(['ffmpeg','-v','error','-threads','1','-i',f'raw/{i:03d}.mkv','-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
        while s.k<k: b=s.p.stdout.read(W*H*3); s.k+=1
        assert len(b)==W*H*3,(i,k); return np.frombuffer(b,'u1').reshape(H,W,3).copy()
if __name__=='__main__':
    if sys.argv[1]=='join':
        L=sorted(glob.glob('done/*.mp4')); assert len(L)==(N+C-1)//C,len(L); open('done/list.txt','w').write(''.join(f"file '{os.path.basename(f)}'\n" for f in L)); wav=sys.argv[3] if len(sys.argv)>3 else '_tmp/song.wav'
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','done/list.txt','-i',wav,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','384k','-ar','48000','-t',f'{N/FPS}','-movflags','+faststart','-metadata','title=Old MacDonald Had a Farm | Knock Knock Pip',sys.argv[2]],check=True); print('klar',sys.argv[2],os.path.getsize(sys.argv[2])//2**20,'MB'); sys.exit()
    K,M=int(sys.argv[1]),int(sys.argv[2]); os.makedirs('done',exist_ok=True); X=where(); R=Reader()
    for c in range((N+C-1)//C):
        o=f'done/{c:03d}.mp4'; F_=range(c*C,min(N,c*C+C)); src=max(os.path.getmtime(f'raw/{X[f][0]:03d}.mkv') if os.path.exists(f'raw/{X[f][0]:03d}.mkv') else 9e18 for f in F_)
        if c%M!=K or src>9e17 or os.path.exists(o) and os.path.getmtime(o)>max(src,os.path.getmtime('overlay.py')): continue
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int','-c:v','libx264','-preset','slow','-crf','16','-profile:v','high','-pix_fmt','yuv420p','-g','48','-bf','2','-x264-params','aq-mode=3:open-gop=0','-maxrate','28M','-bufsize','42M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-threads','1','-f','mp4',o+'.tmp'],stdin=subprocess.PIPE)
        for f in F_: p.stdin.write(overlay.draw(R.get(*X[f]),tb(f)).tobytes())
        p.stdin.close(); assert p.wait()==0; os.replace(o+'.tmp',o); print(c,'ok',flush=True)
