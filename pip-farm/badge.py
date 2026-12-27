"""The channel's badge: Pip looks out of a little red barn door. badge.py -> badge.png (transparent, 900 px high)"""
import sys; from view import *; from PIL import Image,ImageDraw,ImageFont,ImageFilter
from stage import Stage; import stage
FONT=ROOT+'/../pip-video/dl/font/expo-google-fonts-baloo-2-0.4.2/package/800ExtraBold/Baloo2_800ExtraBold.ttf'
def cut(name,pose,W=1000,H=1000,cy=.70,fov=9.2,look=(0,0),hat=(0,0,0),low=True,yaw=0.):
    "a character on nothing: drawn on black and on white, the difference is how much shows through"
    e=Engine(W,H,2.,12); ims=[]
    for bg in((0,0,0),(6.,6.,6.)):
        e.sets.pop('flat',None); e.flat(bg=bg); a=Actor(e,name,low=low); e.begin(); p=dict(pose); p['yaw']=yaw; p['hat']=hat; a.draw(e,p); h=a.h*a.scale; ims.append(e.render(cam=dict(pos=(0,-9,h*.62),look=(0,0,h*cy),fov=fov),ctr=(0,0,.7),extent=2.6,vig=0.,bloom=0.,sat=1.1,shadow=0.).astype('f4').copy())
    a=1-(ims[1]-ims[0]).min(-1)/255; a=np.clip(a*1.02-.01,0,1); c=np.where(a[...,None]>.02,ims[0]/np.maximum(a[...,None],.02),0); return np.dstack([np.clip(c,0,255),a*255]).astype('u1')
def text(im,xy,s,size,fill,stroke,sw,track=0.):
    d=ImageDraw.Draw(im); f=ImageFont.truetype(FONT,size); w=sum(f.getlength(c) for c in s)+track*(len(s)-1); 
    for k in(0,1):
        x=xy[0]-w/2
        for c in s: d.text((x,xy[1]),c,font=f,fill=stroke if k==0 else fill,stroke_width=sw if k==0 else 0,stroke_fill=stroke); x+=f.getlength(c)+track
if __name__=='__main__':
    N=1000; A=lambda c,a=255:(*[int(c[i:i+2],16) for i in(0,2,4)],a); im=Image.new('RGBA',(N,N)); d=ImageDraw.Draw(im); cx,cy,R=500,560,400
    d.ellipse([cx-R-34,cy-R-34,cx+R+34,cy+R+34],fill=A('3a1f6b')); d.ellipse([cx-R-20,cy-R-20,cx+R+20,cy+R+20],fill=A('ffffff'))
    disc=Image.new('L',(N,N)); ImageDraw.Draw(disc).ellipse([cx-R,cy-R,cx+R,cy+R],fill=255); door=Image.new('RGBA',(N,N),A('5cc8f2')); q=ImageDraw.Draw(door)
    for i in range(16):                                                             # sun rays
        a0,a1=math.radians(i*22.5),math.radians(i*22.5+11.25); q.polygon([(cx,cy-40),(cx+900*math.cos(a0),cy-40+900*math.sin(a0)),(cx+900*math.cos(a1),cy-40+900*math.sin(a1))],fill=A('86dbfb'))
    im.paste(door,(0,0),disc)
    pip=Image.fromarray(cut('pip',dict(armR=(150,16,1.10),armL=(40,30,.8),head=(0,.13,.07),face=dict(open=.55,browh=.95,look=(0,.10),lidu=1.0)),N,N,cy=.70,fov=8.6)); 
    sh=Image.new('RGBA',(N,N)); m=pip.split()[3]; k=.98; big=pip.resize((int(N*k),int(N*k)),Image.LANCZOS); off=(int(cx-N*k/2),int(20))
    lay=Image.new('RGBA',(N,N)); lay.paste(big,off,big); al=lay.split()[3]; ring=al.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.2)); white=Image.new('RGBA',(N,N),A('ffffff')); keep=Image.new('L',(N,N),255); ImageDraw.Draw(keep).rectangle([0,cy+40,N,N],fill=0); lower=Image.new('L',(N,N)); ImageDraw.Draw(lower).ellipse([cx-R,cy-R,cx+R,cy+R],fill=255); region=Image.fromarray(np.maximum(np.asarray(keep),np.asarray(lower)))
    im.paste(white,(0,0),Image.fromarray((np.asarray(ring,'f4')*np.asarray(region,'f4')/255).astype('u1'))); im.paste(lay,(0,0),Image.fromarray((np.asarray(al,'f4')*np.asarray(region,'f4')/255).astype('u1')))
    # ribbon with the name
    q=ImageDraw.Draw(im); y0,y1=690,955; q.rounded_rectangle([28,y0-14,N-28,y1+14],70,fill=A('3a1f6b')); q.rounded_rectangle([42,y0,N-42,y1],58,fill=A('ffffff')); q.rounded_rectangle([56,y0+14,N-56,y1-14],46,fill=A('e8322c'))
    text(im,(N/2,y0-22),'KNOCK KNOCK',114,A('ffffff'),A('7a0f16'),9,3); text(im,(N/2,738),'PIP!',172,A('ffdc3a'),A('7a0f16'),12,14)
    im.save(ROOT+'/badge.png'); print('ok')
