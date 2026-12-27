"""The picture people press on: thumb.py [OUT.jpg [variant [W]]]   Drawn on the same stage as the film, a little closer and a little brighter."""
import sys,cv2,numpy as np; from sheet import *; import overlay
WOW=dict(open=.95,smile=1.15,browh=1.15,wide=1.05,lidu=1.12,lidl=-1.0); GLAD=dict(open=.85,smile=1.2,browh=.95,lidu=1.08)
up=lambda l=138,r=138: dict(armL=(l,14,1.05),armR=(r,14,1.05),head=(0,-.06,0))
def three(S,t):
    "Pip in front with the ukulele, the cow and the pig beside him, the big ones behind"
    S.begin('farm',t); kw=S.cam((.0,.2,1.48),3.02,fwd=2.0,dof=1.15); S.rotor()
    S.word('EIEIO',(-.02,1.0,2.24),.50,0,None,beats=[-9]*5,gap=.12,arc=.36,bob=0)
    ani(S,'elephant',lambda _: dict(up(112,112),trunk=dict(side=.9),head=(0,.0,.05)),x=.80,y=1.35,yaw=-.06,face=dict(GLAD,lidu=1.62,browh=1.35),sing=False,scale=.90); ani(S,'lion',lambda _: dict(up(140,150),head=(0,-.03,-.04)),x=-.78,y=1.15,yaw=.06,face=GLAD,sing=False,scale=1.10)
    ani(S,'cow',lambda _: dict(up(150,46),head=(0,-.04,.08)),x=-1.66,y=.10,yaw=.18,face=WOW,sing=False,scale=1.02); ani(S,'pig',lambda _: dict(up(124,150),head=(0,-.04,-.08)),x=1.66,y=.05,yaw=-.18,face=WOW,sing=False,scale=1.06)
    uker(S,lambda _: dict(head=(0,-.05,.04)),x=0,y=-1.0,face=WOW,sing=False,scale=1.16); return kw
def knock(S,t):
    "Pip at the barn door, and somebody very big looks out"
    S.begin('yard',t); S.doors(1.95,1.9); dark(S,8.6); kw=S.cam((0,3.0,1.30),2.75,fwd=2.6,dof=1.0)
    ani(S,'elephant',lambda _: dict(up(104,104),trunk=dict(side=.0,up=.75),head=(0,-.04,.06)),x=.62,y=3.6,yaw=-.06,face=WOW,sing=False); ani(S,'pig',lambda _: up(60,150),x=2.05,y=2.3,yaw=-.22,face=GLAD,sing=False)
    pip(S,lambda _: dict(armL=(128,14,1.08),armR=(118,14,1.08),head=(.05,-.04,-.08)),x=-1.12,y=1.55,yaw=.16,face=dict(open=.95,round=.7,wide=.8,browh=1.4,lidu=1.15,lidl=-1.2),sing=False,scale=1.16); ani(S,'cow',lambda _: up(150,60),x=-2.25,y=2.7,yaw=.24,face=GLAD,sing=False); return kw
def make(f,W=1920,SS=2.,sh=12,word=None):
    H=W*9//16; S=Stage(W,H,SS,sh); S.look_=np.array([0,-7.,1.5]); t=402.55; f(S,t); kw=finish(S,f(S,t)); kw.update(sat=1.16,exp=1.06,vig=.06); im=S.e.render(**kw).copy()
    overlay.badge(im,99.,h=int(.27*H),pos=(int(.018*W),H-int(.27*H)-int(.025*H))); return im
if __name__=='__main__':
    o=sys.argv[1] if len(sys.argv)>1 else 'leverans/old-macdonald-miniatyr.jpg'; v=sys.argv[2] if len(sys.argv)>2 else 'three'; W=int(sys.argv[3]) if len(sys.argv)>3 else 1920; im=make(globals()[v],W,2. if W>1000 else 1.5,12 if W>1000 else 8)
    if W>1280: im=cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA)
    cv2.imwrite(o,im[...,::-1],[1,94]); print(o,im.shape)
