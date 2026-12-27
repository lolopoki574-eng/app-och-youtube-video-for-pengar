"""Voices, band and effects to one song. usage: mix.py [OUT.wav]   Reads _tmp/tr (band.py), _tmp/vo (vocals.py) and ../pip-video/sfx; the times come from song.py and story.py."""
import sys,os,glob,pickle,hashlib,numpy as np,soundfile as sf,pyloudnorm as pyln; from scipy import signal; from scipy.ndimage import minimum_filter1d
import song,story; from song import Q,END; SR=48000; N=int((END*4*Q+1.2)*SR); OFF=.02; SFXD='../pip-video/sfx/'
db=lambda x:10**(x/20)
def lvl(x): return 20*np.log10(np.sqrt((np.asarray(x,'f8')**2).mean())+1e-9)
def eq(x,*st):
    "('hp',f) ('lp',f) ('pk',f,gain dB,q) ('ls',f,g) ('hs',f,g)"
    for k,*a in st:
        if k in('hp','lp'): x=signal.sosfilt(signal.butter(2,a[0],k,fs=SR,output='sos'),x,axis=0).astype('f4'); continue
        f,g=a[:2]; A=10**(g/40); w=2*np.pi*f/SR; c,s_=np.cos(w),np.sin(w)
        if k=='pk': al=s_/(2*a[2]); b=[1+al*A,-2*c,1-al*A]; d=[1+al/A,-2*c,1-al/A]
        else:
            al=s_/2*np.sqrt(2); r=2*np.sqrt(A)*al; m=1 if k=='ls' else -1
            b=[A*((A+1)-m*(A-1)*c+r),m*2*A*((A-1)-m*(A+1)*c),A*((A+1)-m*(A-1)*c-r)]; d=[(A+1)+m*(A-1)*c+r,-m*2*((A-1)+m*(A+1)*c),(A+1)+m*(A-1)*c-r]
        x=signal.lfilter(np.array(b)/d[0],np.array(d)/d[0],x,axis=0)
    return x.astype('f4')
def envl(x,att=.004,rel=.12,h=48):
    m=np.abs(x).max(1) if x.ndim>1 else np.abs(x); m=np.maximum.reduceat(m,np.arange(0,len(m),h)); a,r=np.exp(-h/SR/att),np.exp(-h/SR/rel); y=np.empty(len(m)); s=0.
    for i,v in enumerate(m): s=v+(s-v)*(a if v>s else r); y[i]=s
    return np.interp(np.arange(len(x),dtype='f8'),np.arange(len(y))*h+h/2,y).astype('f4')
def comp(x,thr,ratio,att=.006,rel=.12,mk=0.,knee=6.):
    e=20*np.log10(envl(x,att,rel)+1e-9); o=e-thr; g=np.where(o<-knee/2,0,np.where(o>knee/2,o*(1/ratio-1),(1/ratio-1)*(o+knee/2)**2/(2*knee))); g=db(g+mk).astype('f4'); return x*(g[:,None] if x.ndim>1 else g)
def rev(x,d=.9,hp=350,lpf=6500,pre=.018,seed=0):
    r=np.random.default_rng(seed); m=int(d*SR); t=np.arange(m)/SR; ir=r.normal(size=(m,2))*np.exp(-t*6.9/d)[:,None]*np.minimum(1,t/.02)[:,None]; ir=signal.sosfilt(signal.butter(2,[hp,lpf],'bp',fs=SR,output='sos'),ir,axis=0); ir/=np.sqrt((ir**2).sum(0)); x=np.repeat(x[:,None],2,1) if x.ndim==1 else x; p=int(pre*SR); y=np.stack([signal.fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in(0,1)],1); return np.vstack([np.zeros((p,2)),y[:-p]]).astype('f4')
def put(buf,x,t,g=1.,pan=0.):
    i=int(round(t*SR)); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; a=(pan+1)*np.pi/4; w=np.array([np.cos(a),np.sin(a)],'f4')*1.414*g; buf[i:i+len(x)]+=x[:,None]*w
def take(f): m=pickle.load(open(f+'.pkl','rb')); return np.load(f).astype('f4'),m['beat']*Q-m['lead']+OFF
def norm(x,t=-20.):
    "same loudness for every take, measured where it sounds"
    k=x[np.abs(x)>.02*np.abs(x).max()]; return x*db(t-lvl(k))
def lim(x,ceil):
    pk=np.abs(signal.resample_poly(x,4,1,axis=0)).max(1).reshape(-1,4).max(1)[:len(x)]; g=np.minimum(1,ceil/np.maximum(pk,1e-9)); w=int(.003*SR); g=minimum_filter1d(g,2*w+1); h=np.hanning(2*w+1); h/=h.sum(); g=np.minimum(g,signal.lfilter([1-np.exp(-1/(.06*SR))],[1,-np.exp(-1/(.06*SR))],g-1)+1); return x*signal.fftconvolve(np.pad(g,w,'edge'),h,'valid')[:,None]
# ---- effects that the first film did not have
def noise(n,seed): return np.random.default_rng(seed).normal(size=n)
def made(k):
    t=lambda d:np.arange(int(d*SR))/SR
    if k=='squeak': u=t(.20); f=np.where(u<.09,620+4200*u,1000-3600*(u-.09)); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-((u-.09)/.055)**2); y+=.35*np.sin(4*np.pi*np.cumsum(f)/SR)*np.exp(-((u-.09)/.045)**2); z=signal.sosfilt(signal.butter(2,240,'lp',fs=SR,output='sos'),noise(len(u),4))*np.exp(-u/.03)*9; return .5*y+z*.35
    if k=='drip': u=t(.22); f=430+900*(1-np.exp(-u/.035)); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-u/.045)*np.minimum(1,u/.002); z=signal.sosfilt(signal.butter(2,[700,3200],'bp',fs=SR,output='sos'),noise(len(u),2))*np.exp(-u/.012); return y+z*.6
    if k=='bubble': y=np.zeros(int(.55*SR)); r=np.random.default_rng(3); [y.__setitem__(slice(i:=int(q*SR),i+len(z:=(lambda u,f0:np.sin(2*np.pi*np.cumsum(f0*(1+2.2*u/.09))/SR)*np.sin(np.pi*np.clip(u/.09,0,1)))(t(.09),r.uniform(190,420)))),y[i:i+len(z)]+z*r.uniform(.5,1)) for q in np.sort(r.uniform(0,.42,7))]; return y*.6
    if k=='splash':
        u=t(1.15); n=noise(len(u),7); a=signal.sosfilt(signal.butter(2,[500,5200],'bp',fs=SR,output='sos'),n)*np.exp(-u/.17)*np.minimum(1,u/.008); b=signal.sosfilt(signal.butter(2,[1800,8200],'bp',fs=SR,output='sos'),noise(len(u),8))*np.exp(-((u-.20)/.16)**2)*.45; c=np.sin(2*np.pi*np.cumsum(170*np.exp(-u/.10)+60)/SR)*np.exp(-u/.08)*1.1; r=np.random.default_rng(9); y=a*1.1+b+c*.6
        for q in r.uniform(.18,.95,16): v=t(.06); f0=r.uniform(700,2100); z=np.sin(2*np.pi*np.cumsum(f0*(1+.8*v/.06))/SR)*np.exp(-v/.016); i=int(q*SR); y[i:i+len(z)]+=z*.16*r.uniform(.4,1)
        return y
    if k=='rustle': u=t(.34); e=np.zeros(len(u)); r=np.random.default_rng(6); [e.__iadd__(np.exp(-np.clip(u-q,0,9)/.018)*(u>=q)*r.uniform(.4,1)) for q in r.uniform(0,.20,13)]; return signal.sosfilt(signal.butter(2,[1900,9000],'bp',fs=SR,output='sos'),noise(len(u),5))*e*np.exp(-u/.14)
    if k=='glass':
        a=sf.read(SFXD+'knock.wav')[0]; u=t(.30); y=np.zeros(len(u)); y[:len(a)]+=a*.9; return y+sum(g*np.sin(2*np.pi*f*u)*np.exp(-u/d) for f,g,d in((1180,.20,.045),(2310,.13,.030),(3520,.08,.022),(330,.35,.05)))*np.minimum(1,u/.001)
_S={}
def snd(k,sp=1.):
    if (k,sp) not in _S:
        if k=='knockhi': y=snd('knock2',1.35)
        else: y=made(k) if not os.path.exists(SFXD+k+'.wav') else sf.read(SFXD+k+'.wav')[0]; y=y/np.abs(y).max()
        if sp!=1: y=signal.resample(y,int(len(y)/sp))
        _S[k,sp]=np.asarray(y,'f4')
    return _S[k,sp]
def main(out,lyr=True,stems=False):
    Z=lambda:np.zeros((N,2),'f4'); lead,dbl,cho,own,fin,say,fx=[Z() for _ in range(7)]
    L={l['id']:l for l in song.LINES}; PAN=dict(c1=-.55,c2=.60,c3=-.25,c4=.35,c5=.05,h1=-.75,h2=.75); HP=dict(cow=.12,pig=.12,sheep=.12,frog=.12,cat=.12,lion=.12,elephant=.12)
    for f in sorted(glob.glob('_tmp/vo/*.npy')):
        n=os.path.basename(f)[:-4]
        if n.startswith('say_'): continue
        i,p=n.split('_',1)
        nm=i not in L and i[:-1] in L                  # the called-out animal name
        if i not in L and not nm: continue
        y,t=take(f); y=norm(y)
        if p=='lead': put(lead,y,t)
        elif p=='dbl': put(dbl,y,t+.011,1.,.18)
        elif p in PAN: put(cho,y,t+.004*(ord(p[1])-48),db(-3 if p[0]=='h' else 5 if nm else 0),PAN[p])
        elif p.startswith('own_'):
            a=p[4:]
            if a=='sheep': u=np.arange(len(y))/SR; y=y*(1-.42*(.5+.5*np.sin(2*np.pi*8.2*u)))*1.2      # bleat
            put(own,y,t,1.,HP[a])
        else: put(fin,y,t,1.,dict(cow=-.5,frog=.5,lion=-.2,elephant=.25)[p])
    for k,b,_ in song.SPEECH: y=norm(np.load(f'_tmp/vo/say_{k}.npy'),-19); put(say,y,b*Q-.03)
    lead=comp(eq(lead,('hp',150),('pk',330,-2.0,1.),('pk',3200,2.2,.9),('hs',9000,1.5)),-22,3.,.005,.10,3.); say=comp(eq(say,('hp',150),('pk',3200,2.,.9)),-22,3.,.005,.10,3.)
    dbl=eq(dbl,('hp',220),('pk',3000,1,.9)); cho=comp(eq(cho,('hp',230),('pk',420,-2,1.),('pk',2800,1.5,.9),('lp',11000)),-16,2.5,.01,.15); own=comp(eq(own,('hp',90),('pk',2600,2.5,.9)),-22,3.,.005,.10,3.); fin=eq(fin,('hp',110),('pk',2500,1.5,.9))
    o=envl(own,.02,.15); s=np.clip(o/.05,0,1)[:,None]; DB,CH,FI=[float(v) for v in os.environ.get('LAY','-13,-11.5,-15').split(',')]; vo=lead*(1-.30*s)*db(0)+dbl*db(DB)+say*db(0.5)+own*db(-.8)+cho*db(CH)+fin*db(FI); vo+=rev(lead+say*.6+own*.8,.85)*.085+rev(cho+fin*.5,1.1,seed=2)*.10
    for b,k,g,p,sp in story.SFX: put(fx,snd(k,sp),b*Q+OFF-(.0 if k not in('risew',) else .0),db(g-(1.5 if k in('knock','knockhi','squeak','drip','rustle','glass') else 6.5)),p*.8)
    fx+=rev(fx,.9,300,7000,seed=3)*.10
    # band: gain (dB) per track, plus tone
    G=dict(strum=1.5,bass=1.5,kick=3.0,piano=0,pizz=1,tubas=-1,vpizz=2,bsn=2,tuba=1,crash=-2,tpt=1.5,xylo=4,glock=2,snare=8,tbn=2,tom=4,shk=9,shku=9,clap=11,cajl=9,cowb=6,sroll=6,wood=10,hatc=12,harm=4,marimba=3,clar=3,flute=2,tri=8,bongh=5,bongl=5,guiro=8,tamb=8,tpts=0,tbns=-1)
    key=hashlib.md5((repr(sorted(G.items()))+str(max(os.path.getmtime(f) for f in glob.glob('_tmp/tr/*.npy')))+'v1').encode()).hexdigest()[:10]; kf='_tmp/band_mix.npy'; have=os.path.exists(kf+'.id') and open(kf+'.id').read()==key; mus=np.load(kf) if have else Z(); rm=None if have else Z()
    for f in ([] if have else sorted(glob.glob('_tmp/tr/*.npy'))):
        k=os.path.basename(f)[:-4]; y=np.load(f)[:N]; y=np.vstack([y,np.zeros((N-len(y),2),'f4')]) if len(y)<N else y; y=y*db(G.get(k,0))
        if k=='bass': y=comp(eq(y,('hp',38),('pk',90,2,.8),('pk',900,2.,.8)),-24,3,.01,.12,2)
        elif k=='kick': y=eq(y,('pk',65,2.5,.9),('pk',3000,3,.8),('lp',9000))
        elif k in('strum','piano'): y=eq(y,('hp',170),('pk',2600,-1.5,.8))
        elif k in('shk','shku','hatc','tamb','clap'): y=eq(y,('hp',500))
        elif k in('xylo','glock','marimba'): y=eq(y,('hp',220),('pk',2800,-1,.8))
        elif k in('tpt','tbn','tpts','tbns'): y=eq(y,('hp',110),('pk',2800,-2,.8))
        mus+=y.astype('f4')
        if k not in('bass','kick','tuba','tubas'): rm+=(y*.8).astype('f4')
    if not have: mus+=rev(rm,1.0,250,7500,seed=5)*.075; np.save(kf,mus.astype('f4')); open(kf+'.id','w').write(key)
    del rm; print('band',round(lvl(mus[8*SR:60*SR]),1),'voice',round(lvl(vo[8*SR:60*SR]),1),'fx',round(lvl(fx),1),flush=True)
    e=envl(vo,.03,.22); d=np.clip(e/.09,0,1); mus=eq(mus,('pk',2600,-3.0,.7))*db(-2.6*d)[:,None]
    # the arrangement grows from verse to verse, the voice must stay in front: ride the band, and step aside for the animal's name
    pts=[(0,-1.5),(song.T0*4,-1.5)]+[(b_+x,g) for (a_,b_),g in zip(story.V.items(),(-2.3,-2.3,-2.8,-3.2,-3.3,-3.4,-4.2)) for x in(1,51)]+[(story.F+1,-4.2),(story.O-1,-4.2),(story.O,-2.5)]; ride=np.interp(np.arange(N)/SR/Q,[p[0] for p in pts],[p[1] for p in pts]).astype('f4'); u=np.arange(N,dtype='f4')/SR/Q
    for b_ in [v+26 for v in story.V.values()]+[story.F+22]: ride-=4.0*np.clip((u-b_-.28)/.12,0,1)*np.clip((b_+1.9-u)/.4,0,1)
    mus*=db(ride)[:,None]
    m=vo*db(2.6)+mus*db(-8.3)+fx; m=eq(m,('hp',30)); m=comp(m,-14,1.8,.02,.18,0.); mt=pyln.Meter(SR)
    n1=int(.9*SR); m[-n1:]*=np.linspace(1,0,n1)[:,None]**1.3
    for _ in range(4): l=mt.integrated_loudness(m); m=lim(m*db(-14.0-l),db(-1.35))
    pk=np.abs(signal.resample_poly(m,4,1,axis=0)).max(); print('LUFS',round(mt.integrated_loudness(m),2),'topp dB',round(20*np.log10(pk),2),'sekunder',round(len(m)/SR,2),flush=True); sf.write(out,m.astype('f4'),SR,subtype='PCM_24')
    if stems: sf.write(out[:-4]+'_vox.wav',(vo*.8).astype('f4'),SR); sf.write(out[:-4]+'_mus.wav',(mus*.8).astype('f4'),SR)
    vo*=db(2.6); mus*=db(-8.3); r=lambda a,b:[float(round(lvl(x[int(a*Q*SR):int(b*Q*SR)]),1)) for x in(vo,mus,fx)]
    for a,bb in story.V.items(): print(f'{a:9} rad1 {r(bb,bb+13)} knack {r(bb+16,bb+19)} träff {r(bb+26,bb+28)} läte {r(bb+36,bb+43)} (röst, band, effekt)')
    print('final',r(story.F,story.F+13),r(story.F+52,story.F+71))
if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else '_tmp/song.wav',stems='stems' in sys.argv)
