import sys; from titles import *
def scene_thumb(e,v=0):
    s=Sc(); st='yellow' if v==0 else 'red'
    e.load_set(st); e.begin(); k=1.32 if st=='yellow' else 1.
    X=1.28*k; ES=1.62*k
    # small friends peeking in the background would steal focus: one chick, one egg, one surprise
    el=pose(x=X,y=.02,z=.50*k,scale=1.36*k,yaw=-.30,shadow=0.); el['trunk']=[-1.05,-.10]; el['mouth']=.8; el['ear']=[.35,-.35]; el['look']=[-.5,-.1]; el['aL']=[1.9,.7,0]; el['aR']=[1.7,.3,0]; el['eyescale']=1.12; el['hat']=('pink',1.05,1.30,.16); el['head']=[-.12,.06,-.05]
    pip=pose(x=-1.40*k,y=-.35,z=.0,scale=1.12*k,yaw=.55,shadow=.9); pip['mouth']=1.; pip['aL']=[2.35,.2,0]; pip['aR']=[2.1,.3,0]; pip['eyescale']=1.24; pip['look']=[.75,.25]; pip['browup']=1.5; pip['tuft']=[.12,0]; pip['pitch']=.10; pip['roll']=-.05
    c=[srgb(q) for q in EGGS['pink'][:3]]+[srgb('ffffff')]
    rays(s,1.,0.,9.,(X,1.6,1.25*k),4.6*k,al=.62); confetti(s,.42,0.,(X,.6,1.3*k),90,6.5*k,3,c+CL[:7],1.05,3.2,.10*k,spread=1.2); burst(s,.30,0.,(X,.55,1.35*k),16,1,'ffe14a',6.4*k,.95,.22*k); burst(s,.22,0.,(X,.5,1.35*k),12,5,'ffffff',7.*k,.9,.26*k,.8,3)
    for n,p in(('elephant',el),('pip',pip)):
        kw={a:p[a] for a in('x','y','z','yaw','pitch','roll','scale','sq','lean','tw','head','eyes','happy','look','mouth','brow','browup','ear','earb','tuft','tail','trunk','shadow','cat_tail','eyescale','hat')}; draw_char(e,n,arms=(p['aL'],p['aR']),feet=(p['fL'],p['fR']),**kw)
    draw_egg(e,'pink',x=X,y=-.10,z=.0,scale=ES*1.12,half=2,tilt=(-.04,0),zc=.60)
    s.fx.sort(key=lambda f:-f[0][1])
    for f in s.fx: e.particle(*f)
    c0=e.ndc((0,0,1.60*k if st=='yellow' else 1.45)); return e.render(dict(z=1.02 if st!='yellow' else 1.06,c=(0,c0[1]),blur=1.0),t=1.,vig=.10,fgk=.0,extent=4.6)
def sunburst(e,c,z,A='12aebb',B='2cc6d0',G='bff3f2',rays=14,rot=.11,cy=.12,n=3600):
    """plain turquoise rays instead of the set, drawn in the camera's own crop so that they stay round"""
    y,x=np.mgrid[1:-1:n*1j,-1:1:n*1j].astype('f4'); u=(x-c[0])*z; v=(y-c[1])*z-cy; r=np.hypot(u,v); k=np.clip(np.sin((np.arctan2(v,u)+rot)*rays)*r*n/(rays*4.4*z)+.5,0,1)[...,None]; g=np.exp(-(r/.62)**2)[...,None]*.80
    im=(srgb(A)*(1-k)+srgb(B)*k)*(1-g)+srgb(G)*g; e.S=dict(e.S)
    def tex(i): t=e.c.texture((i.shape[1],i.shape[0]),i.shape[2],np.ascontiguousarray(i[::-1]).astype('f2').tobytes(),dtype='f2',alignment=1); t.repeat_x=t.repeat_y=False; return t
    t=tex(im); e.S.update(a0=t,a1=t,a2=t,fg=tex(np.zeros((4,4,4),'f4')))
def icon(e,z=3.95,edge=.017):
    """channel picture: Pip waves from a red shell. Few shapes, plain background and a white edge, so that it still reads as a 24 px circle"""
    def shot(**k):
        e.load_set('yellow'); c=tuple(e.ndc((-.03,0,1.285))); sunburst(e,c,z,**k); e.begin()
        draw_char(e,'pip',z=.41,roll=.06,scale=1.12,mouth=1.1,eyescale=1.2,browup=1.,brow=(.12,.12),look=(0,.1),tuft=(.10,0),arms=((2.5,.35),(1.0,1.3))); draw_egg(e,'red',y=-.02,z=-.05,scale=1.76,half=2,tilt=(-.03,0),zc=.505)
        im=e.render(dict(z=z,c=c,blur=0.),t=1.,vig=0.,fgk=0.,shadow=0.,exp=1.06).copy(); return im,cv2.resize(np.frombuffer(e.col.read(),'f2').reshape(e.sh,e.sw,4)[::-1][...,3].astype('f4').clip(0,1),(e.W,e.H),interpolation=cv2.INTER_AREA)
    im,a=shot(); w,_=shot(A='ffffff',B='ffffff',G='ffffff'); n=e.W; r=int(round(edge*n)); m=cv2.GaussianBlur(cv2.dilate((a>.35).astype('f4'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))),(0,0),n/900)
    d=int(.012*n); sh=.38*cv2.GaussianBlur(np.vstack([np.zeros((d,n),'f4'),m[:-d]]),(0,0),.018*n)[...,None]; a=a[...,None]; m=np.maximum(np.clip((m[...,None]-.5)*1.6+.5,0,1),a); w=w+(1-a)*(255-w[a[...,0]==0].mean(0)); return np.clip(w*m+(im*(1-sh)+np.array([6,70,84])*sh)*(1-m),0,255).astype('u1')
def banner(e):
    """2560x1440; title and main figures lie inside YouTube's safe area (middle 1546x423), two more friends just outside it"""
    e.load_set('party'); e.begin()
    for i,(n,x,y,k) in enumerate((('elephant',-1.70,.30,.74),('cow',1.80,.25,.68),('frog',-2.72,-.05,.62),('sheep',2.74,-.05,.66),('pig',-2.10,-.20,.64),('lion',1.36,-.10,.62),('cat',2.16,-.25,.64),('pip',-1.24,-.35,.68))):
        q=pose(x=x,y=y,scale=k,yaw=(.42 if x<0 else -.42) if n=='pip' else (.22 if x<0 else -.22)); q['aL']=[1.9 if i%2 else .8,.25,0]; q['aR']=[.8 if i%2 else 1.9,.25,0]; q['mouth']=.6; q['trunk']=[-.35,.9]; q['cat_tail']=[.4,.7]
        if n=='pip': q['aL']=[2.2,.2,0]; q['aR']=[2.3,.2,0]; q['mouth']=.9
        draw_char(e,n,arms=(q['aL'],q['aR']),feet=(q['fL'],q['fR']),**{a:q[a] for a in('x','y','z','yaw','roll','scale','mouth','trunk','cat_tail')})
    c=e.ndc((0,0,1.05)); return e.render(dict(z=1.25,c=(0,c[1]),blur=.5),t=1.,vig=0.,fgk=0.,extent=5.2)
def banner_finish(im,lang,dy):
    H_,W_=im.shape[:2]; o=np.zeros_like(im); o[:H_-dy]=im[dy:]; o[H_-dy:]=im[-1]
    X=np.linspace(0,W_,200); base=992+16*np.sin(X/W_*2*PI*7); m=lambda off:np.vstack([np.stack([X,base+off],1),[[W_,H_+9],[0,H_+9]]])
    pp=paper(*PAP['party']); pp=cv2.resize(pp,(W_,H_)); fill(o,m(-14),(255,255,255)); q=np.zeros((H_,W_),np.uint8); fill(q,m(0),255); o=np.where(q[...,None]>127,pp,o).copy()
    X_=TX[lang]; cx=1290; word(o,X_['t1'],MULTI[:4],120 if lang=='sv' else 116,cx,625,1.5,0.,9.,wob=.45); word(o,X_['t2'],MULTI[4:]+MULTI[:3],150 if lang=='sv' else 128,cx,780,1.5,0.,9.,wob=.45); return o
if __name__=='__main__':
    v=int(sys.argv[1]); fin='--final' in sys.argv; Q=dict(SS=2.,shells=18) if fin else dict(SS=1.,shells=9)
    if v<2:
        e=Engine(1920,1080,**Q); base=scene_thumb(e,v).copy()
        for lang in('sv','en'):
            im=base.copy(); X=TX[lang]; word(im,X['t1'],MULTI[:4],178,585,128,1.5,0.,9.,wob=.55); word(im,X['t2'],MULTI[4:]+MULTI[:3],252 if lang=='sv' else 222,590,322,1.5,0.,9.,wob=.55); cv2.imwrite(f'pub/miniatyr-{lang}.jpg',im[...,::-1],[1,93])
    elif v==2: e=Engine(1600,1600,**Q); cv2.imwrite('pub/kanalbild.png',cv2.resize(icon(e),(800,800),interpolation=cv2.INTER_AREA)[...,::-1])
    else: e=Engine(2560,1440,**(dict(SS=1.5,shells=16) if fin else dict(SS=1.,shells=9))); B=banner(e).copy(); np.save(ROOT+'/_tmp/banner_raw.npy',B); [cv2.imwrite(f'pub/kanalbanner-{l}.jpg',banner_finish(B,l,150)[...,::-1],[1,92]) for l in('sv','en')]
