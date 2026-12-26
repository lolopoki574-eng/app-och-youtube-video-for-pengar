import numpy as np, cv2, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from paths import ROOT
S=256;K=4; A=Image.new('RGBA',(S*4,S*4),(0,0,0,0)); F=ROOT+'/dl/font/expo-google-fonts-baloo-2-0.4.2/package/800ExtraBold/Baloo2_800ExtraBold.ttf'
def cell(i,fn):
    im=Image.new('RGBA',(S*K,S*K),(255,255,255,0)); fn(im,ImageDraw.Draw(im)); im=im.resize((S,S),Image.LANCZOS); A.paste(im,((i%4)*S,(i//4)*S))
def soft(p,mx=1.):
    y,x=np.mgrid[0:S,0:S]; r=np.hypot(x-S/2+.5,y-S/2+.5)/(S/2); a=np.clip(1-r,0,1)**p*mx; im=np.full((S,S,4),255,'u1'); im[...,3]=a*255; return Image.fromarray(im)
def star(cx,cy,R,r,n=5,rot=-90): return [(cx+(R if k%2==0 else r)*math.cos(math.radians(rot+k*180/n)),cy+(R if k%2==0 else r)*math.sin(math.radians(rot+k*180/n))) for k in range(2*n)]
C=S*K
A.paste(soft(1.6),(0,0))                                                   #0 soft glow
def rstar(im,d): p=star(C/2,C/2+20,C*.40,C*.20); d.polygon(p,fill=(255,255,255,255)); d.line(p+[p[0],p[1]],fill=(255,255,255,255),width=90,joint='curve'); [d.ellipse([x-45,y-45,x+45,y+45],fill=(255,255,255,255)) for x,y in p]
cell(1,rstar)                                                              #1 rounded star
def heart(im,d): t=np.linspace(0,2*np.pi,200); d.polygon([(C/2+C*.026*16*math.sin(a)**3,C*.47-C*.026*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))) for a in t],fill=(255,255,255,255))
cell(2,heart)                                                              #2 heart
def note(im,d): d.ellipse([C*.18,C*.62,C*.46,C*.84],fill='white'); d.rectangle([C*.40,C*.16,C*.46,C*.74],fill='white'); d.polygon([(C*.40,C*.16),(C*.78,C*.30),(C*.80,C*.52),(C*.72,C*.42),(C*.46,C*.34)],fill='white')
cell(3,note)                                                               #3 note
def zed(im,d): d.text((C/2,C*.52),'Z',font=ImageFont.truetype(F,int(C*.95)),fill='white',anchor='mm')
cell(4,zed)                                                                #4 Z
def spark(im,d): d.polygon(star(C/2,C/2,C*.49,C*.075,4),fill='white')
cell(5,spark); g=soft(3.0,.55); base=A.crop((S,S,2*S,2*S)); g.alpha_composite(base); A.paste(g,(S,S)) #5 sparkle
def puff(im,d):
    for x,y,r in((.5,.55,.27),(.3,.6,.19),(.7,.6,.20),(.42,.4,.18),(.62,.42,.17)): d.ellipse([C*(x-r),C*(y-r),C*(x+r),C*(y+r)],fill='white')
cell(6,puff); p=A.crop((2*S,S,3*S,2*S)).filter(ImageFilter.GaussianBlur(9)); A.paste(p,(2*S,S))        #6 puff
cell(7,lambda im,d:d.rounded_rectangle([C*.2,C*.3,C*.8,C*.7],60,fill='white'))  #7 confetti rect
cell(8,lambda im,d:d.ellipse([C*.12,C*.12,C*.88,C*.88],fill='white'))            #8 disc
def petal(im,d): d.ellipse([C*.30,C*.10,C*.70,C*.90],fill='white')
cell(9,petal)                                                              #9 petal/feather
def ring(im,d): d.ellipse([C*.06,C*.06,C*.94,C*.94],outline='white',width=60)
cell(10,ring)                                                              #10 ring
def note2(im,d): [d.ellipse([C*x,C*.64,C*(x+.24),C*.84],fill='white') for x in(.12,.60)]; [d.rectangle([C*x,C*.22,C*(x+.055),C*.75],fill='white') for x in(.305,.785)]; d.polygon([(C*.305,C*.22),(C*.84,C*.14),(C*.84,C*.30),(C*.305,C*.38)],fill='white')
cell(11,note2)                                                             #11 double note
def drop(im,d): d.ellipse([C*.28,C*.42,C*.72,C*.88],fill='white'); d.polygon([(C*.5,C*.08),(C*.70,C*.55),(C*.30,C*.55)],fill='white')
cell(12,drop)                                                              #12 drop
def tri(im,d): d.polygon([(C*.12,C*.2),(C*.9,C*.32),(C*.42,C*.88)],fill='white')
cell(13,tri)                                                               #13 shard
def ray(im,d):
    for k in range(12): a=k*math.pi/6; d.polygon([(C/2,C/2),(C/2+C*.5*math.cos(a-.10),C/2+C*.5*math.sin(a-.10)),(C/2+C*.5*math.cos(a+.10),C/2+C*.5*math.sin(a+.10))],fill='white')
cell(14,ray); q=np.array(A.crop((2*S,3*S,3*S,4*S))).astype('f4'); y,x=np.mgrid[0:S,0:S]; r=np.hypot(x-S/2,y-S/2)/(S/2); q[...,3]*=np.clip(1-r,0,1)**.8; A.paste(Image.fromarray(q.astype('u1')),(2*S,3*S)) #14 burst rays
def bang(im,d): d.text((C/2,C*.52),'!',font=ImageFont.truetype(F,int(C*1.0)),fill='white',anchor='mm')
cell(15,bang)                                                              #15 !
A.save(ROOT+'/sprites.png')
