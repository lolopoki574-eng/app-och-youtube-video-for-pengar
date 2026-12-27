"""Pictures for the channel page in the look of the farm film: kanal.py -> leverans/ny-kanalbanner.jpg (2560x1440, everything important inside the 1546x423 that phones show) and leverans/ny-kanalbild.png"""
import sys,math,cv2; from view import *; from PIL import Image,ImageDraw,ImageFont,ImageFilter; from badge import text,FONT
A=lambda c,a=255:(*[int(c[i:i+2],16) for i in(0,2,4)],a); V=2.75; P=1100                          # V units high in P pixels
WOW=dict(open=.95,smile=1.15,browh=1.15,wide=1.05,lidu=1.12); GLAD=dict(open=.8,smile=1.2,browh=1.0,lidu=1.1)
up=lambda l,r,h=0.: dict(armL=(l,14,1.05),armR=(r,14,1.05),head=(0,-.02,h))
CAST=dict(sheep=(up(140,60,.05),WOW,(0,0,0)),cow=(up(40,140,-.04),GLAD,(0,0,0)),lion=(up(140,140,.04),GLAD,(0,0,0)),pig=(up(140,50,.06),WOW,(0,0,0)),pip=(up(136,136,0.),WOW,(0,0,0)),frog=(up(60,140,-.05),WOW,(0,0,0)),elephant=(dict(up(120,120,.03),trunk=dict(side=.75)),dict(GLAD,lidu=1.5,browh=1.3),(0,0,0)),cat=(up(60,144,-.06),GLAD,(0,0,0)))
CAST['pip icon']=(dict(up(28,124,.06),head=(.0,-.02,.05)),dict(open=.85,smile=1.25,browh=1.05,wide=1.1,lidu=1.08),(0,0,0))
def cuts():
    "every character on nothing: drawn on black and on white, the difference is how much shows through"
    e=Engine(P,P,1.75,8); R={}
    for n,(p,f,hat) in CAST.items():
        a=Actor(e,n.split()[0],low=True); ims=[]
        for bg in((0,0,0),(6.,6.,6.)):
            e.sets.pop('flat',None); e.flat(bg=bg); e.begin(); q=dict(p,face=f,hat=hat); a.draw(e,q); ims.append(e.render(cam=dict(pos=(0,-9,1.15),look=(0,0,V/2-.15),fov=math.degrees(2*math.atan(V/2/9))),ctr=(0,0,.9),extent=2.8,vig=0.,bloom=0.).astype('f4'))
        m=np.clip((1-(ims[1]-ims[0]).min(-1)/255)*1.02-.01,0,1); c=np.where(m[...,None]>.02,ims[0]/np.maximum(m[...,None],.02),0); R[n]=(Image.fromarray(np.dstack([np.clip(c,0,255),m*255]).astype('u1')),a.h*a.scale); print(n,round(R[n][1],2),flush=True)
    return R
def put(im,c,x,feet,k):
    "x and the ground in pixels, k pixels per unit"
    z=k*V/P; w=c.resize((int(P*z),int(P*z)),Image.LANCZOS); im.alpha_composite(w,(int(x-P*z/2),int(feet-P*z*(V-.15*1.)/V))) if x-P*z/2>=0 else None
if __name__=='__main__':
    R=cuts()
    from sheet import Stage,finish,sm; S=Stage(1920,1080,1.25,4); S.look_=np.array([0,-7.,1.5]); S.begin('farm',402.55); kw=S.cam((.0,1.2,1.75),4.6,fwd=.8,dof=1.3); S.rotor(); kw=finish(S,kw); kw.update(sat=1.14,exp=1.05,vig=.04); bg=S.e.render(**kw).copy()
    W,H=2560,1440; im=Image.fromarray(cv2.GaussianBlur(cv2.resize(bg,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),1.6)).convert('RGBA')
    ROW=[('sheep',592,1.0),('cow',772,1.0),('pig',944,1.02),('lion',1108,.96),('pip',1294,1.16),('elephant',1552,.80),('frog',1738,1.08),('cat',1926,1.0)]; y0,y1=768,918
    for n,x,s in sorted(ROW,key=lambda r:dict(lion=0,elephant=0,pip=9).get(r[0],5)): k=205*s; put(im,R[n][0],x,548+k*R[n][1]*1.0,k)
    B=3; L=Image.new('RGBA',(W*B,900*B)); d=ImageDraw.Draw(L); box=lambda x0,y0,x1,y1,r,c: d.rounded_rectangle([x0*B,(y0-500)*B,x1*B,(y1-500)*B],r*B,fill=A(c))          # drawn big and made smaller: smooth edges
    for x in(690,1870): box(x-34,y1-20,x+34,1290,16,'3a1f6b'); box(x-24,y1-20,x+24,1280,12,'b9743c'); box(x-24,y1-20,x-8,1280,10,'d18f52')
    box(516,y0-12,2044,y1+12,58,'3a1f6b'); box(528,y0,2032,y1,48,'ffffff'); box(540,y0+12,2020,y1-12,38,'e8322c'); box(556,y0+18,2004,y0+34,8,'f4655c'); im.alpha_composite(L.resize((W,900),Image.LANCZOS),(0,500))
    f=ImageFont.truetype(FONT,150); a,b='KNOCK KNOCK ','PIP!'; t=6; la=sum(f.getlength(c)+t for c in a); lb=sum(f.getlength(c)+t for c in b); x=1280-(la+lb)/2; text(im,(x+la/2,y0-44),a,150,A('ffffff'),A('7a0f16'),10,t); text(im,(x+la+lb/2,y0-44),b,150,A('ffdc3a'),A('7a0f16'),10,t)
    o=im.convert('RGB'); o.save('leverans/ny-kanalbanner.jpg',quality=93,subsampling=0); print(o.size)
    # the round picture: Pip on sun rays
    N=1600; q=Image.new('RGBA',(N,N),A('5cc8f2')); d=ImageDraw.Draw(q)
    for i in range(16): a0,a1=math.radians(i*22.5+5),math.radians(i*22.5+16.25); d.polygon([(800,840),(800+1800*math.cos(a0),840+1800*math.sin(a0)),(800+1800*math.cos(a1),840+1800*math.sin(a1))],fill=A('86dbfb'))
    c,h=R['pip icon']; k=1130; z=k*V/P; w=c.resize((int(P*z),int(P*z)),Image.LANCZOS); lay=Image.new('RGBA',(N,N)); lay.paste(w,(int(742-P*z/2),int(200+k*(h+.06)-P*z*(V-.15)/V)),w); al=lay.split()[3]
    ring=al.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(2)); q.paste(Image.new('RGBA',(N,N),A('ffffff')),(0,0),ring); q.alpha_composite(lay); q.convert('RGB').resize((800,800),Image.LANCZOS).save('leverans/ny-kanalbild.png'); print('klar')
