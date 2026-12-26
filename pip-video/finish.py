"""finish.py KIND LANG PART NPARTS   KIND = film | yellow | orange. Decodes the 3D chunks, draws the text layer, encodes one segment of the final picture."""
import sys,os,subprocess,time; import short; from titles import *
kind,lang,part,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); film=kind=='film'; W_,H_=(1920,1080) if film else (1080,1920); N=END if film else DUR[kind]; D='raw' if film else f'raw_{kind}'
CRF=sys.argv[5] if len(sys.argv)>5 else '17'
def chunk(c):
    b=subprocess.run(['ffmpeg','-v','error','-i',f'{D}/{c:03d}.mkv','-vf','scale=in_color_matrix=bt709:in_range=tv:out_range=pc','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout; a=np.frombuffer(b,np.uint8).reshape(-1,H_,W_,3); assert len(a)==30,(c,len(a)); return a
if __name__=='__main__':
    os.makedirs('seg',exist_ok=True); o=f'seg/{kind}_{lang}_{part}.mp4'; a,b=N*part//n,N*(part+1)//n; T0=time.time()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W_}x{H_}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int','-c:v','libx264','-preset','medium','-crf',CRF,'-profile:v','high','-pix_fmt','yuv420p','-g','30','-bf','2','-x264-params','aq-mode=3:open-gop=0','-maxrate','24M','-bufsize','36M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-threads','1','-video_track_timescale','15360',o],stdin=subprocess.PIPE)
    for c in range(a,b):
        for i,im in enumerate(chunk(c)): im=im.copy(); t=c+i/30; p.stdin.write((overlay(im,t,lang) if film else short.overlayV(im,kind,t,lang)).tobytes())
    p.stdin.close(); assert p.wait()==0; print(kind,lang,part,f'{b-a}s',round(time.time()-T0,1),'s',round(os.path.getsize(o)/1e6,1),'MB',flush=True)
