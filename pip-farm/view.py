"""Looks at characters: view.py OUT.png POSE NAME[,NAME..]  (POSE: rest, wave, sing, faces)"""
import sys,time; from actor import *; from rend import Engine; import cv2
def poses(k,s):
    R=s.rest; L=-1
    if k=='rest': return dict(face=dict())
    if k=='wave': hR=s.rest('armR')+np.array([.20,-.10,.30]); hL=s.rest('armL')+np.array([-.05,-.16,-.24]); return dict(handR=hR,handL=hL,elbowR=(1,.2,-.4),hiprot=(0,.06,0),spine=(0,-.05,0),head=(.0,-.04,.09),face=dict(open=.75,browh=.9,look=(.05,0)),hat=False)
    if k=='sing': return dict(handR=s.rest('armR')+np.array([.13,-.2,.12]),handL=s.rest('armL')+np.array([-.13,-.2,.12]),head=(.35,-.08,0),yaw=.15,face=dict(open=.35,wide=.62,round=1.,browh=1.1,smile=.2,look=(-.2,.1)))
    if k=='happy': return dict(handR=s.rest('armR')+np.array([.12,-.1,.33]),handL=s.rest('armL')+np.array([-.12,-.1,.33]),face=dict(open=.95,happy=1.,browh=1.2),hip=(0,0,-.03),hat=True)
    if k=='side': return dict(yaw=1.0,face=dict(open=.4))
    if k=='back': return dict(yaw=2.6)
if __name__=='__main__':
    out,ps,names=sys.argv[1],sys.argv[2].split(','),sys.argv[3].split(','); W,H=int(os.environ.get('VW',560)),int(os.environ.get('VH',640)); e=Engine(W,H,1.5,10); e.flat(); rows=[]; sc=float(os.environ.get('Z',1.))
    for pn in ps:
        row=[]
        for n in names:
            t=time.time(); a=Actor(e,n,low='LOWM' in os.environ); e.begin(); p=poses(pn,a); a.draw(e,p); h=a.h*a.scale; fov=2*math.degrees(math.atan((h*.62/sc)*W/H/9)); im=e.render(cam=dict(pos=(0,-9,h*.62),look=(0,0,h*(.52 if sc<1.2 else .66)),fov=fov),ctr=(0,0,.7),extent=2.6).copy(); row.append(im)
        rows.append(np.hstack(row))
    cv2.imwrite(out,np.vstack(rows)[...,::-1]); print('ok',round(time.time()-t,2))
