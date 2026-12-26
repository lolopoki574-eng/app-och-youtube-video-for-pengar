# show.py WORKER [dir] [first last]  - renders one-second chunks of the 3D film (no text); any number of workers share the queue
import sys,os,subprocess,time; from anim import *
w=sys.argv[1]; D=sys.argv[2] if len(sys.argv)>2 else 'raw'; a,b=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (0,END); os.makedirs(D,exist_ok=True); e=Engine(1920,1080,1.25,11); FPS=30
for c in range(a,b):
    out=f'{D}/{c:03d}.mkv'
    if os.path.exists(out): continue
    try: open(out+'.lock','x').close()
    except FileExistsError: continue
    T0=time.time(); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','9','-pix_fmt','yuv444p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-threads','1',out+'.tmp.mkv'],stdin=subprocess.PIPE)
    for i in range(FPS): p.stdin.write(render_at(e,c+i/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(out+'.tmp.mkv',out); os.remove(out+'.lock'); print(w,c,round(time.time()-T0,1),flush=True)
print('KLAR',w,flush=True)
