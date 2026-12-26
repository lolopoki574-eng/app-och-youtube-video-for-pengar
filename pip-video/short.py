"""Vertical 9:16 Shorts from the same scenes, with their own camera and lettering.
short.py stills SCENE LANG out.jpg t...   |   short.py render SCENE WORKER   |   overlayV used by finish.py"""
import sys,os,subprocess,time,anim; from titles import *; import titles
VW,VH=1080,1920
VCUT=dict(yellow=[(0.,1.0,1.03,(0,0,1.78),(0,0,1.74),1.9),(1.95,1.05,1.95,(-.2,0,1.5),(-.46,-.3,1.02),1.1),(3.9,1.95,2.08,(-.40,-.3,1.02),(-.36,-.3,.98),4.),(8.1,1.92,2.0,(-.42,-.3,1.0),(-.42,-.3,1.0),1.5),(9.62,1.85,1.02,(-.36,-.3,1.0),(0,0,1.72),1.9),(12.,1.0,1.0,(0,0,1.78),(0,0,1.78),1.),(13.3,1.02,1.06,(.1,0,1.75),(.12,0,1.75),2.),(15.5,1.0,1.03,(.1,0,1.75),(.1,0,1.75),2.),(18.25,1.12,1.18,(.3,.6,2.35),(.3,.6,2.35),1.7),(19.97,1.0,1.05,(.1,0,1.75),(.1,0,1.75),8.)],
 orange=[(0.,1.0,1.03,(0,0,1.10),(-.05,0,1.10),1.9),(1.86,1.10,1.14,(.12,0,1.12),(.14,0,1.12),3.),(4.92,1.0,1.04,(-.12,0,1.08),(-.12,0,1.08),1.6),(6.5,1.22,1.12,(.40,0,1.05),(.30,0,1.06),1.4),(7.97,1.0,1.05,(.1,0,1.2),(.1,0,1.15),1.1),(9.1,1.0,1.03,(-.1,0,1.1),(-.1,0,1.1),1.),(10.3,1.10,1.15,(-.05,-.2,1.05),(-.05,-.2,1.05),1.6),(11.97,1.02,1.06,(-.08,0,1.08),(-.08,0,1.08),4.)])
KS=dict(yellow=1.,orange=.88)
def vcam_(e,sc,t,s):
    C=VCUT[sc]; i=max(j for j,c in enumerate(C) if t>=c[0]-1e-9); a=C[i]; u=ln(a[0],a[0]+a[5],t); u=u*u*(3-2*u); z=a[1]+(a[2]-a[1])*u; at=[p+(q-p)*u for p,q in zip(a[3],a[4])]; s.cam['blur']=c01((z-1.08)/.5)*1.05+c01((z-1.7)/.6)*.5
    if 12<=t<15.9 or 20<=t: z*=1+.014*math.exp(-6*((t*2)%1))
    s.cam['z']=z; return z,tuple(e.ndc(at))
_draw=anim.draw
def scaled(s,k):
    for n,p in s.act:
        for a in('x','y','z','scale'): p[a]*=k
    for g in s.eggs:
        for a in('x','y','z','scale'): g[a]*=k
        if g.get('off') is not None: g['off']=tuple(v*k for v in g['off'])
    s.fx=[((f[0][0]*k,f[0][1]*k,f[0][2]*k),f[1]*k,*f[2:]) for f in s.fx]
SCN_=dict(sc=None,l=0.)
def keep(s,l):      # Pip backs away less far, so he stays inside the narrow frame
    for n,p in s.act:
        if n=='pip' and SCN_['sc']=='yellow' and 9<l<11.99: p['x']=max(p['x'],-1.36+.02*math.sin(l*2*PI*15))
        if n=='pip' and SCN_['sc']=='orange' and 3.3<l<6.72: p['x']=max(p['x'],-1.10+.018*math.sin(l*2*PI*15)*(4.5<l<6.6))
def draw_(e,s,s1,dt):
    k=KS[SCN_['sc']]; keep(s,SCN_['l']); keep(s1,SCN_['l']-dt)
    if k!=1: scaled(s,k); scaled(s1,k)
    _draw(e,s,s1,dt)
anim.vcam=vcam_; anim.draw=draw_
def frame(e,sc,l): SCN_.update(sc=sc,l=l); return anim.render_at(e,tl.T[sc]+l,vert=True)
VT=dict(sv=(('VEM ÄR I',165),('DET LILLA',150),('ÄGGET?',215)),en=(("WHO'S IN",165),('THE TINY',160),('EGG?',250)))
VL=dict(sv=(('VEM ÄR I',175),('ÄGGET?',240)),en=(("WHO'S IN",175),('THE EGG?',205)))
def overlayV(img,sc,l,lang):
    X=TX[lang]; M=540
    if sc=='yellow':
        for i,(w,z) in enumerate(VT[lang]): word(img,w,(MULTI[i*2:]+MULTI[:i*2]) if i!=1 else ['ffc211'],z,M,330+(0,175,385)[i],l,.10+.22*i,2.62,stag=.03)
        for (x,y,r),k in zip(((925,1030,.10),(915,1135,-.08),(930,1240,.06)),(6.,6.5,7.)): word(img,X['knock'].lower(),EC['yellow'],74,x,y,l,k-.02,7.65,rot=r,stag=.012,wob=.4)
        word(img,'BOOM!','ff7d14',290,M,330,l,12.02,13.0,stag=.02,shake=.012); word(img,X['s_elephant'],AC['elephant'],210,M,430,l,13.4,15.15,rot=-.08,stag=.07,shake=.010); word(img,X['elephant'],AC['elephant'],205 if lang=='sv' else 175,M,450,l,15.6,16.85)
        for h,x,y,r in((22.98,268,420,-.12),(26.98,268,420,-.12),(27.45,812,400,.12)): word(img,X['s_elephant'],AC['elephant'],108,x,y,l,h,min(h+.75,27.7),rot=r,stag=.03)
    else:
        for i,(w,z) in enumerate(VL[lang]): word(img,w,MULTI[i*3:]+MULTI[:i*3],z,M,300+215*i,l,.08+.2*i,1.72,stag=.03)
        for (x,y,r),k in zip(((290,560,-.09),(560,440,.05),(800,590,.09)),KN): word(img,X['knock'],EC['orange'],118,x,y,l,k-.02,3.7,rot=r,stag=.012,wob=.4)
        word(img,'ROAAAR!','d42a12',215,M,470,l,6.5,7.85,stag=.05,grow=.30,shake=.022); word(img,X['lion'],AC['lion'],250,M,420,l,9.05,11.7); word(img,'rawr!',AC['lion'],105,560,700,l,10.55,11.4,rot=-.12,stag=.04)
        for h,x,y,r in((15.,300,440,-.1),(15.47,775,600,.1)): word(img,X['s_lion'],AC['lion'],140,x,y,l,h-.02,15.72,rot=r,stag=.02)
    return img
if __name__=='__main__':
    mode,sc=sys.argv[1:3]
    if mode=='stills':
        lang,out=sys.argv[3:5]; e=Engine(540,960,1.25,9); ims=[]
        for t in map(float,sys.argv[5:]): im=cv2.resize(frame(e,sc,t),(VW,VH)); im=cv2.resize(overlayV(im,sc,t,lang),(320,569),interpolation=cv2.INTER_AREA); cv2.putText(im,f'{t:.2f}',(6,560),0,.5,(255,255,255),1); ims.append(im)
        while len(ims)%6: ims.append(np.zeros_like(ims[0]))
        cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+6]) for i in range(0,len(ims),6)])[...,::-1],[1,88])
    else:
        w=sys.argv[3]; D=f'raw_{sc}'; os.makedirs(D,exist_ok=True); e=Engine(VW,VH,1.25,11)
        for c in range(DUR[sc]):
            o=f'{D}/{c:03d}.mkv'
            if os.path.exists(o): continue
            try: open(o+'.lock','x').close()
            except FileExistsError: continue
            T0=time.time(); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{VW}x{VH}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','9','-pix_fmt','yuv444p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-threads','1',o+'.tmp.mkv'],stdin=subprocess.PIPE)
            for i in range(30): p.stdin.write(frame(e,sc,c+i/30).tobytes())
            p.stdin.close(); assert p.wait()==0; os.rename(o+'.tmp.mkv',o); os.remove(o+'.lock'); print(w,sc,c,round(time.time()-T0,1),flush=True)
