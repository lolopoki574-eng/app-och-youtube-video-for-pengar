"""2D layer on top of the finished 3D frames: the words of the song, the channel's badge and the bubbles that wipe from one verse to the next."""
import os,json,math,functools,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont
import song; from song import Q; from story import V,F,O
ROOT=os.path.dirname(os.path.abspath(__file__)); OFF=.02
FONT=ROOT+'/../pip-video/dl/font/expo-google-fonts-baloo-2-0.4.2/package/800ExtraBold/Baloo2_800ExtraBold.ttf'
sm=lambda a,b,x:(lambda u:u*u*(3-2*u))(min(1.,max(0.,(x-a)/(b-a))))
def back(u,s=1.9): u=min(1.,max(0.,u)); u-=1; return 1+(s+1)*u**3+s*u*u
rgb=lambda h:tuple(int(h[i:i+2],16) for i in(0,2,4))
WHITE,SUN,INK=rgb('ffffff'),rgb('ffdc3a'),rgb('3a1f6b')
# ---------------------------------------------------------------- phrases: (first beat, last beat, [(text, on, off)])
def phrases():
    P=[]
    for l in song.LINES:
        w=l['words']; n=l['id'][-1]; cut={'1':5,'2':8,'3':5,'4':6,'5':5}[n]; two=[w[:cut],w[cut:]]
        for k,part in enumerate(two):
            T=[]
            for i,x in enumerate(part):
                s=x['w']; s={'macdonald':'MacDonald'}.get(s,s); s=s[0].upper()+s[1:] if i==0 or s in('E','I','O') else s
                if i==len(part)-1: s+={'10':',','11':'!','20':',','21':'!','30':',','31':'!','40':',','41':'!','50':',','51':'!'}[n+str(k)]
                if n=='4' and k==0 and i==2: s+=','
                T.append([s,x['t']/Q,(x['t']+x['len'])/Q,k==1 and n in'125'])
            for a,b in zip(T,T[1:]): a[2]=b[1]
            P.append(dict(w=T,a=T[0][1]-.5,b=T[-1][2]+.45,eio=k==1 and n in'125',knock=n=='2' and k==0))
    say=json.load(open(ROOT+'/say_len.json')) if os.path.exists(ROOT+'/say_len.json') else {}
    for k,b,txt in song.SPEECH:
        ws=txt.split(); L=say.get(k,1.5)/Q; c=np.cumsum([0]+[len(x)+1 for x in ws]); P.append(dict(w=[[x,b+L*c[i]/c[-1],b+L*c[i+1]/c[-1],False] for i,x in enumerate(ws)],a=b-.35,b=b+L+.7,eio=False))
    P.sort(key=lambda p:p['a'])
    for p,q in zip(P,P[1:]): p['b']=min(p['b'],q['a']+.12)
    return P
@functools.lru_cache(None)
def font(s): return ImageFont.truetype(FONT,s)
@functools.lru_cache(4096)
def glyph(txt,size,col):
    "premultiplied word pictures: (outline with shadow, face), anchor x and y of the middle"
    f=font(size); pad=int(size*.42); w=int(math.ceil(f.getlength(txt))); a,d=f.getmetrics(); W_,H_=w+2*pad,a+d+2*pad
    def m(st=0,dy=0): im=Image.new('L',(W_,H_)); ImageDraw.Draw(im).text((pad,pad+dy),txt,font=f,fill=255,stroke_width=st,stroke_fill=255); return np.asarray(im,'f4')/255
    A=np.zeros((H_,W_,4),'f4')
    def over(L,al,c): al=al[...,None]; L[:]=L*(1-al)+np.concatenate([np.broadcast_to(np.asarray(c,'f4'),(H_,W_,3))*al,al],-1)
    over(A,cv2.GaussianBlur(m(int(.13*size),int(.07*size)),(0,0),size*.06)*.45,(10,4,30))
    for dy in range(0,int(.05*size)+1,2): over(A,m(int(.125*size),dy),INK)
    B=np.zeros((H_,W_,4),'f4'); y=np.clip((np.arange(H_)-pad-a*.30)/(a*.72),0,1)[:,None,None]; c=np.array(col,'f4'); k=c*np.array([1.,.84,.62],'f4') if col==SUN else c*np.array([.86,.91,1.],'f4'); over(B,m(),np.broadcast_to(c*(1-y)+k*y,(H_,W_,3)))
    return A,B,pad+w/2,pad+a*.66
def blit(img,s,ax,ay,x,y,k=1.,al=1.,rot=0.):
    if k<=.02 or al<=.004: return
    h,w=s.shape[:2]; c,q=math.cos(rot)*k,math.sin(rot)*k; H,W=img.shape[:2]; px=np.array([[-ax,-ay],[w-ax,-ay],[-ax,h-ay],[w-ax,h-ay]])@np.array([[c,q],[-q,c]])+[x,y]; x0,y0=np.maximum(np.floor(px.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(px.max(0)).astype(int)+2,[W,H])
    if x1<=x0 or y1<=y0: return
    r=cv2.warpAffine(s,np.array([[c,-q,x-x0-c*ax+q*ay],[q,c,y-y0-q*ax-c*ay]]),(int(x1-x0),int(y1-y0)),flags=cv2.INTER_AREA if k<.6 else cv2.INTER_LINEAR); R=img[y0:y1,x0:x1]; R[:]=np.clip(R*(1-r[...,3:]*al)+r[...,:3]*al+.5,0,255).astype('u1')
PH=None
def lyrics(img,t,cy=None,size=None,maxw=.80,wrap=False):
    "the line that is being sung; the word of the moment is yellow and jumps. wrap: two rows when one would get small"
    global PH; PH=PH or phrases(); H,W=img.shape[:2]; size=size or int(.070*H); cy=cy or H-int(.062*H)
    for p in PH:
        a0=p['a']+(.32 if wrap and p.get('knock') else 0.)               # in the narrow picture the three KNOCK! must be gone first
        if not a0<=t<=p['b']: continue
        f=font(size); sp=f.getlength(' ')*(1.45 if not p['eio'] else 1.45*2.9); T=p['w']; w_=[f.getlength(w[0]) for w in T]; wd=lambda a,b: sum(w_[a:b])+sp*(b-a-1); n=len(T); cut=n
        if wrap and wd(0,n)>maxw*W: cut=min(range(1,n),key=lambda c:max(wd(0,c),wd(c,n)))
        rows=[(0,cut)]+([(cut,n)] if cut<n else []); k0=min([1.18 if p['eio'] else 1.]+[maxw*W/wd(*r) for r in rows]); en=back((t-a0)/.42,1.6); ex=1-sm(p['b']-.22,p['b'],t); L=[]
        for r,(a,b) in enumerate(rows):
            x=0.; y=cy+(r-(len(rows)-1)/2)*size*1.12*k0; X={}
            for i in range(a,b): X[i]=x+w_[i]/2; x+=w_[i]+sp
            x-=sp
            for i in range(a,b):
                w=T[i]; on=w[1]-.04<=t<w[2]; u=(t-w[1]+.04); hop=math.sin(math.pi*min(1,max(0,u/.55)))*(.13 if on else 0); L.append((w[0],SUN if on else WHITE,W/2+(X[i]-x/2)*k0,y-hop*size+(1-en)*size*1.6,k0*(1+min(.12,.75*sp/w_[i])*sm(0,.12,u)*(1-sm(w[2]-w[1]-.05,w[2]-w[1]+.10,u)))))
                if p['eio'] and i<b-1: L.append(('-',WHITE,W/2+((X[i]+X[i+1])/2+(w_[i]-w_[i+1])/4-x/2)*k0,y+(1-en)*size*1.6,k0*.9))
        for z in(0,1):
            for s,c,px,py,k in L: g=glyph(s,size,c); blit(img,g[z],g[2],g[3],px,py,k,ex*min(1,en))
# ---------------------------------------------------------------- the badge
@functools.lru_cache(None)
def badge_(h): im=cv2.imread(ROOT+'/badge.png',-1); im=cv2.cvtColor(im,cv2.COLOR_BGRA2RGBA).astype('f4'); im[...,:3]*=im[...,3:]/255; im[...,3]/=255; k=h/im.shape[0]; return cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
def badge(img,t,al=1.,h=None,pos=None):
    if not os.path.exists(ROOT+'/badge.png') or al<=0: return
    H,W=img.shape[:2]; b=badge_(h or int(.150*H)); x,y=pos or (int(.020*W),H-b.shape[0]-int(.022*H)); blit(img,b,0,0,x,y,1.,al)
# ---------------------------------------------------------------- bubbles from verse to verse
WCOL=dict(cow=('e8322c','ff5a4e','ffe7d6'),pig=('ff7fb2','ff9ec6','ffd3e4'),sheep=('8f7fe0','b3a6f2','f3efff'),frog=('2fae5e','63d17e','cdf5b4'),cat=('ffab2e','ffc65c','ffe9ad'),lion=('ff8a1f','ffb02e','ffe07a'),elephant=('3f86ea','6cb0ff','cfe7ff'),finale=('ff5fa6','7d3fe0','ffd23c'))
WT=[(b,WCOL[a]) for a,b in V.items()]+[(F,WCOL['finale'])]
@functools.lru_cache(None)
def dots(W,H):
    d=W/9.5; r=np.random.default_rng(8); D=[]
    for j in range(-1,int(H/(d*.80))+2):
        for i in range(-1,11): D.append((i*d+(j%2)*d/2+r.uniform(-.10,.10)*d,j*d*.80+r.uniform(-.10,.10)*d,d*r.uniform(.80,1.0),r.random(),r.integers(3)))
    r.shuffle(D); return D
def wipe(img,t,A=.52,B=.60):
    for b,C in WT:
        u=t-b
        if not -A<u<B: continue
        H,W=img.shape[:2]; sh=4
        for x,y,R,q,c in dots(W,H):
            x_=int(x)/W; k=back(((u+A)-.16*x_-.10*q)/(A-.27),1.0) if u<0 else 1-sm(.10+.20*x_+.10*q,.10+.20*x_+.10*q+.24,u)
            if k<=.02: continue
            p=(int(x*2**sh),int(y*2**sh)); r_=R*k; col=rgb(C[int(c)]); cv2.circle(img,p,int(r_*2**sh),tuple(int(v*.80) for v in col),-1,cv2.LINE_AA,sh); cv2.circle(img,p,int(r_*.955*2**sh),col,-1,cv2.LINE_AA,sh); cv2.circle(img,(int((x-.36*r_)*2**sh),int((y-.40*r_)*2**sh)),int(r_*.13*2**sh),tuple(int(v+(255-v)*.62) for v in col),-1,cv2.LINE_AA,sh)
def draw(img,t,vert=False):
    "t in beats"
    if vert: H,W=img.shape[:2]; badge(img,t,h=int(.092*H),pos=(int(.035*W),int(.020*H))); lyrics(img,t,cy=int(.170*H),size=int(.050*H),maxw=.90,wrap=True); return img
    wipe(img,t); badge(img,t,al=min(sm(4.,4.6,t),1-sm(O+12,O+12.6,t)))
    lyrics(img,t); return img
if __name__=='__main__':
    for p in phrases()[:9]: print(round(p['a'],2),round(p['b'],2),' '.join(w[0] for w in p['w']))
