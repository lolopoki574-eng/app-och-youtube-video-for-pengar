"""2D layer: animated lettering per language, egg-shaped transitions, end card. Drawn on top of the finished 3D frames."""
import math,json,functools,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont
from anim import *
W,H=1920,1080; FONT=ROOT+'/dl/font/expo-google-fonts-fredoka-0.4.1/package/700Bold/Fredoka_700Bold.ttf'
rgb=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],'f4')
EC=dict(red='e5262c',blue='2766e8',green='2fae3e',orange='ff7d14',purple='7d3fe0',pink='ff5fa6',yellow='ffc211')
AC=dict(pig='ff6fa6',cow='4b4660',frog='35b944',lion='f5861c',sheep='8f7fe0',cat='4d4a92',elephant='4a86e6')
TX=dict(sv=dict(red='RÖTT',blue='BLÅTT',green='GRÖNT',orange='ORANGE',purple='LILA',pink='ROSA',yellow='GULT',pig='GRIS',cow='KO',frog='GRODA',lion='LEJON',sheep='FÅR',cat='KATT',elephant='ELEFANT',
  s_pig='NÖFF!',s_cow='MUUU!',s_frog='KVACK!',s_lion='RAWR!',s_sheep='BÄÄÄ!',s_cat='MJAU!',s_elephant='TUUUT!',knock='KNACK!',sneeze='ATJOO!',t1='VEM ÄR I',t2='ÄGGET?',friends='7 VÄNNER!',dance='NU DANSAR VI!',bye='HEJ DÅ!',end='VI SES SNART!'),
 en=dict(red='RED',blue='BLUE',green='GREEN',orange='ORANGE',purple='PURPLE',pink='PINK',yellow='YELLOW',pig='PIG',cow='COW',frog='FROG',lion='LION',sheep='SHEEP',cat='CAT',elephant='ELEPHANT',
  s_pig='OINK!',s_cow='MOOO!',s_frog='RIBBIT!',s_lion='RAWR!',s_sheep='BAAA!',s_cat='MEOW!',s_elephant='TOOOT!',knock='KNOCK!',sneeze='ACHOO!',t1="WHO'S IN",t2='THE EGG?',friends='7 FRIENDS!',dance='EVERYBODY DANCE!',bye='BYE BYE!',end='SEE YOU SOON!'))
MULTI=['e5262c','2766e8','2fae3e','ff7d14','7d3fe0','ff5fa6','ffc211']
@functools.lru_cache(None)
def font(size): return ImageFont.truetype(FONT,size)
@functools.lru_cache(4096)
def glyph(ch,size,col):
    f=font(size); pad=int(size*.30); w=int(math.ceil(f.getlength(ch))); asc,desc=f.getmetrics(); W_,H_=w+2*pad,asc+desc+2*pad
    def m(st=0,dy=0):
        im=Image.new('L',(W_,H_)); ImageDraw.Draw(im).text((pad,pad+dy),ch,font=f,fill=255,stroke_width=st,stroke_fill=255); return np.asarray(im,'f4')/255
    c=rgb(col); L=c@np.array([.3,.59,.11]); dark=c*(.42 if L>70 else .7)
    out=np.zeros((H_,W_,4),'f4')
    def over(a,cc):
        out[...,:3]=out[...,:3]*(1-a[...,None])+np.asarray(cc,'f4')*a[...,None]; out[...,3]=out[...,3]*(1-a)+a
    over(cv2.GaussianBlur(m(int(.12*size),int(.085*size)),(0,0),size*.035)*.42,(10,10,30))
    ex=np.zeros((H_,W_),'f4')
    for d in np.linspace(0,.055*size,5): ex=np.maximum(ex,m(int(.105*size),int(d)))
    over(ex,dark); over(m(int(.085*size)),(255,255,255)); back_=out.copy(); out[:]=0
    y=np.clip((np.arange(H_)-pad-asc*.25)/(asc*.75),0,1)[:,None,None]; g=(c+(255-c)*.30)*(1-y)+c*.96*y; over(m(),np.broadcast_to(g,(H_,W_,3)))
    # soft gloss on the upper half of each letter
    gl=np.clip(m()-m(0,int(.030*size)),0,1)*(np.arange(H_)<pad+asc*.72)[:,None]; over(cv2.GaussianBlur(gl,(0,0),1.2)*.55,(255,255,255))
    return back_,out,pad+w/2,pad+asc*.62
def blit(img,spr_,ax,ay,x,y,s=1.,rot=0.,al=1.):
    if s<=.01 or al<=.004: return
    h,w=spr_.shape[:2]; c,q=math.cos(rot)*s,math.sin(rot)*s; pts=np.array([[-ax,-ay],[w-ax,-ay],[-ax,h-ay],[w-ax,h-ay]]); px=pts@np.array([[c,q],[-q,c]])+[x,y]; x0,y0=np.maximum(np.floor(px.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(px.max(0)).astype(int)+2,[img.shape[1],img.shape[0]])
    if x1<=x0 or y1<=y0: return
    M=np.array([[c,-q,x-x0-c*ax+q*ay],[q,c,y-y0-q*ax-c*ay]]); r=cv2.warpAffine(spr_,M,(int(x1-x0),int(y1-y0)),flags=cv2.INTER_AREA if s<.6 else cv2.INTER_LINEAR); R=img[y0:y1,x0:x1]; R[:]=np.clip(R*(1-r[...,3:]*al)+r[...,:3]*al+.5,0,255).astype(np.uint8)
def word(img,txt,cols,size,cx,cy,t,t0,t1,rot=0.,stag=.045,wob=1.,scale=1.,grow=0.,shake=0.,out=.20):
    """letters pop in one by one with overshoot, bob on the beat, and pop out"""
    if t<t0 or t>t1+out+stag*len(txt)*.4: return
    f=font(size); tr=.045*size; tot=f.getlength(txt)+tr*(len(txt)-1); cs=[cols] if isinstance(cols,str) else cols; n=len(txt.replace(' ','')); j=0; cr,sr=math.cos(rot),math.sin(rot); L=[]
    for i,ch in enumerate(txt):
        if ch==' ': continue
        x=f.getlength(txt[:i])+tr*i+f.getlength(ch)/2-tot/2; dt=t-t0-j*stag; j+=1
        if dt<=0: continue
        k=back(0,.30,dt,2.3); q=sm(t1+(j-1)*stag*.4,t1+(j-1)*stag*.4+out,t); s=scale*k*(1-q)*(1+grow*((j-1)/(max(1,n-1))-.5)); b=.045*size*math.sin(2*PI*t+j*.75)*wob*min(1,dt*3); y=-b+(1-k)*size*.35; r=rot+.045*math.sin(2*PI*t+j*1.1)*wob+(1-min(1,dt/.3))*.35*(1 if j%2 else -1)
        if shake: x+=shake*size*math.sin(t*71+j*2.1); y+=shake*size*math.cos(t*63+j*1.7)
        L.append((ch,cs[(j-1)%len(cs)],cx+(x*cr-y*sr)*scale,cy+(x*sr+y*cr)*scale,s,r))
    for q in(0,1):          # all outlines first, then all faces, so neighbours never cover each other
        for ch,c,x,y,s,r in L: g=glyph(ch,size,c); blit(img,g[q],g[2],g[3],x,y,s,r)
# ---------------------------------------------------------------- egg shapes
TH=np.linspace(0,2*PI,181)
def eggpoly(cx,cy,s,rot=0.): x=.80*np.sin(TH)*(1-.17*np.cos(TH))*s; y=-np.cos(TH)*s; c,q=math.cos(rot),math.sin(rot); return np.stack([cx+x*c-y*q,cy+x*q+y*c],1)
def fill(img,P,col): cv2.fillPoly(img,[np.round(P*16).astype(np.int32)],col,cv2.LINE_AA,4)
@functools.lru_cache(None)
def paper(c1,c2):
    # polka-dot paper in the colour of the next egg
    a=np.empty((H,W,3),np.uint8); a[:]=rgb(c1); d=150
    for r in range(-1,H//d+2):
        for q in range(-1,W//d+2): cv2.circle(a,(int((q*d+(r%2)*d/2)*16),int(r*d*.86*16)),int(30*16),tuple(int(v) for v in rgb(c2)),-1,cv2.LINE_AA,4)
    return a
PAP=dict(red=('dd2a30','ea4a4c'),blue=('2f6dea','4c86f5'),green=('35b045','55c65f'),orange=('ff8420','ff9c45'),purple=('6d3bd0','8354e2'),pink=('ff66ab','ff82bd'),yellow=('ffc21a','ffd04d'),party=('19b9c4','3bcbd4'),dance=('ff5f8f','ff7da5'),bye=('ffb01f','ffc04a'),night=('3a2f9c','4a3fb2'))
OPEN=(1245,675)
WIPES=[(14,'red',(500,690),OPEN),(30,'blue',(1230,560),OPEN),(46,'green',(1230,560),OPEN),(62,'orange',(1230,560),OPEN),(78,'purple',(1230,640),OPEN),(94,'pink',(1230,600),OPEN),(110,'yellow',(1230,560),(1032,945)),(138,'party',(1000,600),(960,520)),(150,'dance',(960,520),(960,520)),(166,'bye',(960,520),(960,520)),(171,'night',(960,330),(690,640))]
def iris(img,pap,cx,cy,s,rot=0.):
    if s>2300: return img
    B=paper(*PAP[pap]).copy()
    if s<=1: return B
    fill(B,eggpoly(cx,cy+s*.02,s+20,rot),(255,255,255)); m=np.zeros((H,W),np.uint8); fill(m,eggpoly(cx,cy,s,rot),255); return cv2.convertScaleAbs(cv2.multiply(img.astype('f4'),cv2.merge([m]*3).astype('f4')/255)+cv2.multiply(B.astype('f4'),1-cv2.merge([m]*3).astype('f4')/255))
def wipes(img,t):
    for T0,pap,c,o in WIPES:
        if T0-.40<t<T0: u=ln(T0-.40,T0-.02,t); return iris(img,pap,*c,2300*(1-u)**1.9,.10*u)
        if T0<=t<T0+.46: u=ln(T0,T0+.46,t); return iris(img,pap,*o,2300*u**1.9 if u>0 else 0,-.10*(1-u))
    return img
# ---------------------------------------------------------------- camera projection (same maths as the 3D pass)
@functools.lru_cache(None)
def camset(st): return json.load(open(f'{ROOT}/plates/{st}.json'))['cam']
def project(st,cam,t,p):
    c=camset(st); V=lookat(c['pos'],c['look']); P=persp(c['fov'],W/H,.5,60); nd=lambda q:(lambda v:v[:2]/v[3])(P@V@np.array([*q,1.])); z=max(1.,cam['z']); q=nd(cam['at']) if cam['at'] is not None else np.zeros(2); sh=cam.get('sh',(0,0)); hv=math.sin(t*.9)*.0025; o=cam['off']; Z=z*1.012; C=np.clip([q[0]+o[0]/z+sh[0]/z+hv,q[1]+o[1]/z+sh[1]/z+hv*.6],-(1-1/Z),1-1/Z); n=(nd(p)-C)*Z; return (n[0]*.5+.5)*W,(.5-n[1]*.5)*H
HOOK=dict(red=(15.,15.45),blue=(15.,),green=(15.,15.47),orange=(15.,15.47),purple=(14.97,),pink=(15.,15.5))
def overlay(img,t,lang):
    """img: writable uint8 RGB frame"""
    sc,l=scene(t); X=TX[lang]; A=ANI.get(sc)
    if sc=='intro':
        word(img,X['t1'],MULTI[:4],200,960,140,l,8.0,12.0,stag=.05); word(img,X['t2'],MULTI[4:]+MULTI[:3],270,960,350,l,8.32,12.05,stag=.06)
    elif sc in EC and sc!='yellow':
        word(img,X[sc],EC[sc],190,530,158,l,.95 if sc!='purple' else 1.5,2.30 if sc!='purple' else 3.1)
        ks=() if sc in('green','pink') else (4.5,5.,5.5) if sc=='purple' else KN; pos=((1690,330,.10),(1660,470,-.08),(1700,610,.07)); small=sc=='purple'
        for (x,y,r),k in zip(pos,ks): word(img,X['knock'].lower() if small else X['knock'],'b9a4ff' if small else EC[sc],70 if small else 96,x-(30 if small else 0),y,l,k-.02,ks[-1]+.75,rot=r,stag=.012,wob=.4)
        if sc=='blue':
            for (x,y,r),k in zip(pos,(4.,4.5,5.)): word(img,X['knock'],'2766e8',104,x,y,l,k-.02,5.55,rot=-r,stag=.012,wob=.4)
        if sc=='orange': word(img,'ROAAAR!','d42a12',250,960,200,l,6.5,7.85,stag=.05,grow=.35,shake=.022)
        if sc=='pink': word(img,X['sneeze'],'35aee8',165,470,190,l,7.18,7.85,rot=-.10,stag=.03,shake=.012)
        word(img,X[A],AC[A],190,1330 if sc!='blue' else 1290,150+24*any(c in 'ÅÄÖ' for c in X[A]),l,9.05,11.70)
        if sc=='blue': word(img,X['s_cow'],AC['cow'],175,760,330,l,10.2,11.75,rot=.05,stag=.10,grow=-.35,shake=.010)
        elif sc=='orange': word(img,'rawr!',AC['lion'],84,968,330,l,10.55,11.35,rot=-.14,stag=.04)
        else: word(img,X['s_'+A],AC[A],150,590,175,l,10.25 if sc!='purple' else 10.4,11.35 if sc!='green' else 11.6,rot=-.09,stag=.035)
        for i,h in enumerate(HOOK[sc]): word(img,X['s_'+A],AC[A],150,(760,1200)[i] if len(HOOK[sc])>1 else 960,(170,215)[i],l,h-.02,15.62 if len(HOOK[sc])>1 else 15.55,rot=(-.09,.09)[i] if len(HOOK[sc])>1 else -.04,stag=.02)
    elif sc=='yellow':
        word(img,X['yellow'],EC['yellow'],130,1420,170,l,1.55,3.45)
        for (x,y,r),k in zip(((1350,650,.10),(1420,760,-.08),(1370,870,.06)),(6.,6.5,7.)): word(img,X['knock'].lower(),EC['yellow'],62,x,y,l,k-.02,7.65,rot=r,stag=.012,wob=.4)
        word(img,X['s_elephant'],AC['elephant'],165,330,270,l,13.4,15.1,rot=-.13,stag=.07,shake=.010); word(img,X['elephant'],AC['elephant'],215,980,175,l,15.6,16.75)
        word(img,X['s_elephant'],AC['elephant'],140,330,300,l,22.98,23.75,rot=-.12,stag=.03); word(img,X['s_elephant'],AC['elephant'],140,330,300,l,26.98,27.55,rot=-.12,stag=.03); word(img,X['s_elephant'],AC['elephant'],140,1590,300,l,27.45,27.6,rot=.12,stag=.02)
    elif sc=='count':
        cam=sc_count(l).cam
        for i in range(7):
            t0=2.+i; n,x,y,k=(ROW[i] if i<6 else ('elephant',1.45,EPOS[1],1.)); st_=sm(t0+.55,t0+.95,l); z=1.5*k+(1.02-.52*st_) if i<6 else 3.45
            if t0<=l<9.6: px,py=project('party',cam,l+tl.T[sc],(x,y-.3,z)); word(img,str(i+1),MULTI[[0,1,2,3,4,5,6][i]],230,px,py,l,t0-.02,9.12+.03*i,scale=1-.42*st_ if i<6 else 1-.25*st_)
        word(img,X['friends'],MULTI,185,960,955,l,9.45,11.45)
    elif sc=='dance':
        word(img,X['dance'],MULTI,150,960,965,l,.30,2.6,stag=.03); cam=sc_dance(l).cam
        for n,hs in dict(pig=(3.,3.45),cat=(5.,),cow=(7.,),lion=(9.,),frog=(11.,11.45),sheep=(13.,),elephant=(14.92,)).items():
            for j,h in enumerate(hs):
                if h-.05<l<h+1.: x,y,k=next(((a,b,c) for m,a,b,c in ROW if m==n),(1.75,EPOS[1],1.35)); px,py=project('party',cam,l+tl.T[sc],(x,y,1.55*k+.62)); w2=font(100).getlength(X['s_'+n])/2+40; tx=X['s_'+n]; word(img,tx,AC[n],100,min(max(px,w2),W-w2),max(py,95),l,h-.02,h+(.55 if len(hs)==1 else .36 if j==0 else .38-.0072*len(tx)),rot=(-.08,.08)[j],stag=.018,out=.20 if j==0 else .12)   # a second shout is gone before the cut that follows it
    elif sc=='outro':
        word(img,X['bye'],MULTI,185,960,955,l,.45,4.1)
    img=wipes(img,t)
    if sc=='outro' and l>11.5:
        u=ln(11.5,12.0,l); s=2300*(1-u)**2.2+290*(1-(1-u)**3)
        if l>12.30: s*=1-ln(12.30,12.40,l)
        img=iris(img,'bye',615,575,s,.05*math.sin(l*9)*(l<12.3)) if l<12.4 else paper(*PAP['bye']).copy()
        if l>12.3:
            word(img,X['end'],['ffffff'],1,0,0,0,1,2) if False else word(img,X['end'],MULTI[:3]+MULTI[4:6],215,960,420,l,12.38,99,stag=.022)
            for i,c in enumerate(MULTI):
                k=back(12.55+.05*i,12.85+.05*i,l,2.4) if l>12.55+.05*i else 0.
                if k>0: b=abs(math.sin(PI*(l*2+i*.18)))*16; X0=960+(i-3)*178; ro=.10*math.sin(2*PI*l+i); fill(img,eggpoly(X0,755-b,104*k,ro),(255,255,255)); fill(img,eggpoly(X0,752-b,90*k,ro),tuple(int(v) for v in rgb(c))); fill(img,eggpoly(X0-26*k,752-b-36*k,17*k,.5),(255,255,255))
    return img
