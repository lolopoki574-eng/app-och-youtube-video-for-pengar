"""Renders the film, shot by shot, without text: film.py [-s SET,SET] [-v] [NAME ...]
Start it as many times as there are processors to use; every process takes the next shot nobody has taken. raw/NNN.mkv is one finished shot.
-v = upright (1080x1920) for Shorts, into rawv/. NAME = only shots whose number or function has that name (they are made again)."""
import sys,os,time,subprocess,cv2; os.environ.setdefault('LP_NUM_THREADS','1')
import scenes; from scenes import *; from song import FPS,END,BAR
N=int(round(END*BAR*FPS)); tb=lambda f:max(0.,(f/FPS-OFF)/Q)
def frames(a,b): return [f for f in range(N) if a<=tb(f)<b]
def setof(S,s):
    "which place a shot is in: run it once without drawing"
    a,b,fn,q=s; r=[]; S.begin=lambda n,t:(r.append(n),(_ for _ in ()).throw(StopIteration))[0]
    try: fn(S,a+.01,*q)
    except StopIteration: pass
    del S.begin; return r[0]
def enc(path,W,H): return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','9','-pix_fmt','yuv444p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-threads','1','-f','matroska',path],stdin=subprocess.PIPE)
if __name__=='__main__':
    A=sys.argv[1:]; V_='-v' in A; A=[a for a in A if a!='-v']; sets=None
    if A[:1]==['-s']: sets=A[1].split(','); A=A[2:]
    D='rawv' if V_ else 'raw'; os.makedirs(D,exist_ok=True); W,H=(1080,1920) if V_ else (1920,1080); S=Stage(W,H,1.5,10)
    P={i:setof(S,s) for i,s in enumerate(scenes.SHOTS)}; T=[i for i in range(len(scenes.SHOTS)) if (not sets or P[i] in sets) and (not A or str(i) in A or scenes.SHOTS[i][2].__name__ in A)]
    T.sort(key=lambda i:(list(dict.fromkeys(P.values())).index(P[i]),i))
    for i in T:
        o=f'{D}/{i:03d}'
        if os.path.exists(o+'.mkv') and not A: continue
        try: os.close(os.open(o+'.lock',os.O_CREAT|os.O_EXCL|os.O_WRONLY))
        except FileExistsError:
            try:
                if os.path.getsize(o+'.lock')==0: continue                  # somebody is working on it
                os.rename(o+'.lock',f'{o}.{os.getpid()}'); os.remove(f'{o}.{os.getpid()}'); os.close(os.open(o+'.lock',os.O_CREAT|os.O_EXCL|os.O_WRONLY))      # was put on hold: take it over
            except (FileNotFoundError,FileExistsError): continue
        try:
            a,b,fn,q=scenes.SHOTS[i]; F_=frames(a,b); S.vk=scenes.VK.get(fn.__name__+(':'+q[1] if len(q)>1 and isinstance(q[1],str) else ''),S.vk0); t0=time.time(); p=enc(o+'.tmp',W,H); S.look_=np.array([0,-9.6,1.8]); fn(S,tb(F_[0]),*q)      # once without drawing, so that the eyes know where the camera is
            for f in F_: t=tb(f); p.stdin.write(S.e.render(**finish(S,fn(S,t,*q))).tobytes())
            p.stdin.close(); assert p.wait()==0; os.replace(o+'.tmp',o+'.mkv'); print(f'{i:03d} {fn.__name__:9} {P[i]:7} {len(F_)} bilder {time.time()-t0:.0f} s ({(time.time()-t0)/len(F_):.2f} s/bild)',flush=True)
        finally: os.path.exists(o+'.lock') and os.remove(o+'.lock')
    print('klar',flush=True)
