"""All sound effects, 48 kHz mono float. CC0 recordings (ESC-50) or synthesised here."""
import numpy as np, soundfile as sf, subprocess, os, tempfile; from scipy import signal
from paths import ROOT as R
SR=48000; D=R+'/dl/esc/repo/audio/'; rng=np.random.default_rng(3)
def t_(d): return np.arange(int(d*SR))/SR
def env(d,pts): x=t_(d); return np.interp(x,[p[0] for p in pts],[p[1] for p in pts])
def fade(a,i=.004,o=.02): a=a.copy(); n,m=max(1,int(i*SR)),max(1,int(o*SR)); a[:n]*=np.linspace(0,1,n); a[-m:]*=np.linspace(1,0,m); return a
def nrm(a,p=.8): return a/max(1e-9,np.abs(a).max())*p
def bp(a,lo,hi,o=2): return signal.sosfiltfilt(signal.butter(o,[lo,min(hi,SR*.49)],'bp',fs=SR,output='sos'),a)
def lp(a,f,o=2): return signal.sosfiltfilt(signal.butter(o,f,'lp',fs=SR,output='sos'),a)
def hp(a,f,o=2): return signal.sosfiltfilt(signal.butter(o,f,'hp',fs=SR,output='sos'),a)
def noise(d): return rng.normal(size=int(d*SR))
def osc(f): return 2*np.pi*np.cumsum(np.broadcast_to(f,np.shape(f)))/SR
def res(x,f,bw):
    r=np.exp(-np.pi*bw/SR); return signal.lfilter([1-r],[1,-2*r*np.cos(2*np.pi*f/SR),r*r],x)
def sweep_res(x,fs,bw):  # time-varying two-pole resonator, block-wise
    y=np.zeros_like(x); z=np.zeros(2); B=256; r=np.exp(-np.pi*bw/SR)
    for i in range(0,len(x),B): f=fs[min(i,len(fs)-1)]; y[i:i+B],z=signal.lfilter([1-r],[1,-2*r*np.cos(2*np.pi*f/SR),r*r],x[i:i+B],zi=z)
    return y
def clip(f,a,b,denoise=0.):
    x,sr=sf.read(D+f+'.wav'); x=x.mean(1) if x.ndim>1 else x
    if denoise>0:
        F,T,Z=signal.stft(x,sr,nperseg=1024,noverlap=768); m=np.abs(Z); fl=np.percentile(m,12,axis=1,keepdims=True)*1.6; g=np.clip((m-fl*denoise)/np.maximum(m,1e-9),.03,1); g=signal.convolve2d(g,np.ones((3,3))/9,'same'); _,x=signal.istft(Z*g,sr,nperseg=1024,noverlap=768)
    x=x[int(a*sr):int(b*sr)]; return fade(signal.resample_poly(x,SR,sr),.008,.05)
def pitch(x,ratio):  # tape-style: slower + deeper when ratio<1
    n=int(len(x)/ratio); return np.interp(np.arange(n)*ratio,np.arange(len(x)),x)
def rb(x,semi=0,stretch=1.):  # rubberband: pitch without changing time
    with tempfile.TemporaryDirectory() as d: sf.write(d+'/a.wav',x,SR); subprocess.run(['rubberband','-q','-p',str(semi),'-t',str(stretch),d+'/a.wav',d+'/b.wav'],check=True,capture_output=True); return sf.read(d+'/b.wav')[0]
def cat_(*a,gap=.08): 
    o=[]; 
    for x in a: o+=[x,np.zeros(int(gap*SR))]
    return np.concatenate(o[:-1])
def mix(*xs):
    n=max(int(o*SR)+len(x) for x,o,g in xs); y=np.zeros(n)
    for x,o,g in xs: i=int(o*SR); y[i:i+len(x)]+=x*g
    return y
S={}
# ---- animals ----
o1=nrm(clip('2-158746-B-2',1.05,1.43,1.)); o2=nrm(clip('2-158746-A-2',3.35,3.74,1.)); o3=nrm(clip('2-158746-B-2',2.88,3.19,1.)); S['oink']=nrm(cat_(rb(o1,3),rb(o2,4),gap=.10)); S['oink1']=nrm(rb(o1,3)); S['oink2']=nrm(rb(o3,4))
m=clip('3-163727-A-3',0,1.98,.6); S['moo']=nrm(rb(m,2)); S['moo1']=nrm(fade(rb(m,3,.42),.01,.08))
S['meow']=nrm(clip('5-214759-A-5',.0,.78)); S['meow2']=nrm(clip('5-214759-A-5',4.18,4.88)); S['meow1']=nrm(rb(clip('5-214759-A-5',.0,.78),2,.62))
bb=clip('3-140199-A-8',3.2,5.0,.8); S['baa']=nrm(hp(bb,170)); S['baa1']=nrm(fade(hp(clip('3-140199-A-8',4.15,4.95,.8),170),.03,.12)); S['baa2']=nrm(clip('1-121951-A-8',.72,1.70,1.4))
S['giggle']=nrm(clip('4-164243-A-26',2.93,4.08,1.)); S['giggle2']=nrm(clip('4-164243-A-26',.10,1.40,1.))
def croak(f0,f1,fa,fb,d):
    x=t_(d); f=np.interp(x,[0,d],[f0,f1]); ph=np.cumsum(f)/SR; pul=np.zeros(len(x)); k=np.where(np.diff(np.floor(ph))>0)[0]; pul[k]=1+.2*rng.normal(size=len(k)); pul=np.convolve(pul,np.hanning(40),'same')+.02*rng.normal(size=len(x)); F1=np.interp(x,[0,d],fa); F2=np.interp(x,[0,d],fb); y=sweep_res(pul,F1,90)+.8*sweep_res(pul,F2,130)+.25*sweep_res(pul,F2*1.7,260); return nrm(y*env(d,[(0,0),(.015,1),(d*.75,.9),(d,0)]))
S['ribbit']=nrm(cat_(croak(62,74,(620,760),(1500,1750),.13),croak(86,112,(760,1050),(1900,2500),.17),gap=.035)); S['ribbit2']=nrm(cat_(S['ribbit'],S['ribbit'],gap=.16)); S['croak1']=nrm(croak(72,100,(650,950),(1600,2200),.19))
# lion: a dog bark slowed down and stretched + low pig grunt = classified as "Roar / Roaring cats"
def pad(x,n): return np.pad(x,(0,max(0,n-len(x))))[:n]
bk=nrm(rb(pitch(clip('4-207124-A-0',.62,.88),.38),0,1.8),1); pgr=nrm(pitch(clip('2-158746-A-2',.02,2.08),.6),1); n=int(1.75*SR); xx=np.arange(n)/SR
S['roar']=nrm(fade(np.tanh(nrm(pad(bk,n)+.5*pad(pgr,n)*np.interp(xx,[0,.2,1.2,1.75],[0,1,.8,0]),1)*1.6),.01,.25)); S['growl']=nrm(fade(lp(pitch(clip('2-158746-A-2',2.48,3.71),.62),900),.05,.3)); S['rawr']=nrm(fade(pitch(S['roar'],1.75),.01,.15)); S['rawr1']=nrm(fade(pitch(S['roar'],1.95)[:int(.42*SR)],.01,.12))
# elephant: a door creak, slowed, has the same harmonic stack as a trumpeting elephant
S['trumpet']=nrm(fade(np.tanh(nrm(pitch(clip('1-51805-D-33',.06,1.15),.75),1)*1.3),.01,.2)); S['trumpet1']=nrm(fade(pitch(clip('1-51805-D-33',.24,.80),.88),.012,.12)); S['trumpet2']=nrm(cat_(S['trumpet1'],nrm(fade(pitch(clip('1-51805-D-33',.06,1.15),.84),.01,.2)),gap=.05))
# ---- Pip's voice: soft chick peeps ----
def peep(d,pts,am=0.,h2=.22):
    x=t_(d); f=np.interp(x,[p[0]*d for p in pts],[p[1] for p in pts]); ph=osc(f); y=np.sin(ph)+h2*np.sin(2*ph+.4)+.08*np.sin(3*ph); y*=np.interp(x,[0,.14*d,.6*d,d],[0,1,.75,0])**1.2
    if am: y*=1+am*np.sin(2*np.pi*34*x)
    return nrm(y,.7)
chirp=lambda k=1.: peep(.095,[(0,2300*k),(.35,3350*k),(1,2500*k)])
S['p_happy']=cat_(chirp(1.),chirp(1.12),chirp(1.25),gap=.045); S['p_hi']=cat_(chirp(1.),chirp(1.2),gap=.05); S['p_ask']=cat_(chirp(.92),peep(.20,[(0,2100),(.5,2500),(1,3700)]),gap=.05); S['p_wow']=peep(.42,[(0,1900),(.4,3500),(1,2300)]); S['p_eek']=peep(.34,[(0,3000),(.15,4100),(1,3700)],.55); S['p_scared']=cat_(*[peep(.06,[(0,3300),(1,2700)]) for _ in range(7)],gap=.035); S['p_sad']=peep(.45,[(0,2900),(1,1800)]); S['p_whisper']=nrm(cat_(chirp(.8),chirp(.85),gap=.08),.35); S['p_song']=cat_(*[chirp(k) for k in(1.,1.12,1.26,1.5)],gap=.03)
S['p_giggle']=cat_(*[peep(.055,[(0,2700*k),(.4,3500*k),(1,2900*k)]) for k in(1,1.1,1.2,1.1,1.25,1.15,1.3,1.2)],gap=.045); S['p_fall']=peep(.8,[(0,3800),(1,1500)],.35)
# ---- cartoon effects ----
def tock(f=820,d=.11): x=t_(d); return nrm(np.sin(osc(np.full(len(x),f)*(1+.25*np.exp(-x*160))))*np.exp(-x*52)+.5*np.sin(osc(np.full(len(x),f*2.63)))*np.exp(-x*85)+.35*bp(rng.normal(size=len(x)),1200,6500)*np.exp(-x*240)+.35*np.sin(osc(np.full(len(x),190.)))*np.exp(-x*45))
S['knock']=tock(); S['knock2']=tock(560,.13); S['tink']=nrm(tock(2350,.13)+.5*np.pad(tock(3700,.10),(0,int(.13*SR)-int(.10*SR)))); S['tap']=nrm(tock(700,.08),.35)
def crack(n=7,d=.32,seed=0):
    r=np.random.default_rng(seed); y=np.zeros(int(d*SR)+4000)
    for i in range(n): j=int(r.uniform(0,.8)**1.3*d*SR); l=int(r.uniform(.004,.022)*SR); b=r.normal(size=l)*np.exp(-np.linspace(0,6,l)); y[j:j+l]+=b*r.uniform(.4,1.)
    return nrm(fade(bp(y,1300,9000)+.35*bp(y,350,1100),.001,.03))
for i,n in enumerate((5,8,12)): S[f'crack{i+1}']=crack(n,.2+.12*i,i)
x=t_(.16); S['pop']=nrm(np.sin(osc(300+1500*(x/.16)**1.6))*np.exp(-x*20)*np.minimum(1,x*900)+.3*bp(noise(.16),500,5000)*np.exp(-x*110)); x=t_(.09); S['pip']=nrm(np.sin(osc(500+1600*(x/.09)))*np.exp(-x*34))
def boing(f0=800,d=.8,dep=.25,w=7,dc=6): x=t_(d); f=f0*(1+.5*np.exp(-x*9))*(1+dep*np.sin(2*np.pi*w*x)*np.exp(-x*2.5)); ph=osc(f); return nrm(np.sin(ph)*np.exp(-x*dc)*np.minimum(1,x*500))
S['boing']=boing(); S['boing2']=boing(980,.7); S['boing3']=boing(640,.9)
def whoosh(d=.45,lo=300,hi=3800,up=True): n=noise(d); x=np.linspace(0,1,len(n)); f=lo*(hi/lo)**(x if up else 1-x); y=np.zeros(len(n)); y=sweep_res(n,f,650); return nrm(y*np.sin(np.pi*x)**1.4)
S['whoosh']=whoosh(); S['whoosh2']=whoosh(.6,250,2600,False); S['swish']=nrm(whoosh(.22,900,5000),.5)
x=t_(.85); S['fallw']=nrm(np.sin(osc(1750*np.exp(-x*1.35)*(1+.006*np.sin(2*np.pi*7*x))))*env(.85,[(0,0),(.05,.8),(.7,.9),(.85,0)]),.5); x=t_(.7); S['risew']=nrm(np.sin(osc(420*np.exp(x*2.1)*(1+.008*np.sin(2*np.pi*8*x))))*env(.7,[(0,0),(.05,.8),(.6,.9),(.7,0)]),.5)
def plop(f=420,d=.13): x=t_(d); return nrm(np.sin(osc(f*(1+1.6*(x/d)**1.4)))*np.exp(-x*22)*np.minimum(1,x*700))
S['plop']=plop(); S['thud']=nrm(np.sin(osc(55+70*np.exp(-t_(.32)*22)))*np.exp(-t_(.32)*11)+.25*lp(noise(.32),420)*np.exp(-t_(.32)*24)); S['boom']=nrm(np.sin(osc(38+75*np.exp(-t_(1.2)*9)))*np.exp(-t_(1.2)*3.6)+.45*lp(noise(1.2),300)*np.exp(-t_(1.2)*5)+.2*bp(noise(1.2),600,3000)*np.exp(-t_(1.2)*14))
d=2.6; x=t_(d); r1=lp(noise(d),110); S['rumble']=nrm((r1/r1.std()*.35+.35*np.sin(osc(np.full(len(x),47.)*(1+.1*np.sin(2*np.pi*5*x)))))*(1+.5*np.sin(2*np.pi*11*x))*np.interp(x,[0,d*.9,d],[.05,1,0]))
S['snore']=nrm(rb(clip('3-151557-B-28',1.38,3.2,.8),4)); S['snore']=nrm(fade(S['snore'],.08,.25)); S['whistle']=nrm(np.sin(osc(np.interp(t_(.75),[0,.15,.6,.75],[980,1050,640,600])*(1+.01*np.sin(2*np.pi*7*t_(.75)))))*env(.75,[(0,0),(.12,.7),(.55,.5),(.75,0)]),.4)
def bell(f,d,g=1.): x=t_(d); return g*(np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*6)+.18*np.sin(2*np.pi*f*5.4*x)*np.exp(-x*14))*np.exp(-x*(3.2/d*1.6))*np.minimum(1,x*900)
S['sparkle']=nrm(mix(*[(bell(1046.5*2**(n/12),.8),i*.045,.9-.05*i) for i,n in enumerate((0,4,7,12,16,19,24))]),.6); S['ding']=nrm(bell(1568,1.1)); S['pling']=nrm(bell(2093,.5),.6)
S['clap']=nrm(mix(*[(bp(noise(.05),900,4200)*np.exp(-t_(.05)*90),o,1.) for o in(0,.008,.017)])); S['step']=nrm(tock(300,.05),.3)
yy=bp(noise(1.2),1500,9000); S['shaker']=nrm(yy[:int(.07*SR)]*np.exp(-t_(.07)*55))
muf=lambda x,g=1.: nrm(fade(lp(x,520,3)+.12*x,.02,.08))
S['oinkm']=muf(S['oink']); S['moom']=muf(S['moo1']); S['croakm']=muf(S['ribbit2']); S['cricket']=nrm(fade(clip('4-163697-A-13',.6,1.55,.5),.05,.3))
S['sneeze']=nrm(mix((peep(.16,[(0,1900),(1,2600)]),0,.5),(peep(.18,[(0,2200),(1,3100)]),.2-.0,.6),(bp(noise(.22),1800,8500)*np.exp(-t_(.22)*16),.42,1.),(peep(.12,[(0,4000),(1,2100)]),.42,.6)))
if __name__=='__main__':
    for k,v in S.items(): sf.write(f'sfx/{k}.wav',fade(nrm(v,min(.9,np.abs(v).max())),.001,.01),SR)
    print(len(S),'sounds')
