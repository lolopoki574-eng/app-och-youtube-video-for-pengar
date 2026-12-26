import sys,numpy as np,soundfile as sf,pyloudnorm as pyln; from scipy import signal; from tl import *; from lines import L
from paths import ROOT as R
SR=48000; n=int((END+.0)*SR)
def place(buf,x,t,g=1.,pan=0.):
    i=int(t*SR); x=x[:max(0,n-i)]; a=(pan+1)*np.pi/4; buf[i:i+len(x),0]+=x*g*np.cos(a)*1.2; buf[i:i+len(x),1]+=x*g*np.sin(a)*1.2
def envf(x,att,rel,thr):  # smooth 0..1 activity
    h=480; e=np.sqrt(np.add.reduceat(x**2,np.arange(0,len(x),h))/h); on=(e>thr).astype(float); y=np.zeros_like(on); s=0
    for i,v in enumerate(on): s+=(v-s)*(h/SR/(att if v>s else rel)); y[i]=s
    return np.interp(np.arange(len(x)),np.arange(len(y))*h+h/2,np.clip(y,0,1))
def reverb(x,d=.55,hp=300,lpf=6500,seed=0):
    r=np.random.default_rng(seed); m=int(d*SR); t=np.arange(m)/SR; ir=r.normal(size=(m,2))*np.exp(-t*6.9/d)[:,None]; ir=signal.sosfilt(signal.butter(2,[hp,lpf],'bp',fs=SR,output='sos'),ir,axis=0); ir[:int(.012*SR)]=0; ir/=np.sqrt((ir**2).sum(0)); m1=x.mean(1) if x.ndim>1 else x; return np.stack([signal.fftconvolve(m1,ir[:,c])[:len(m1)] for c in(0,1)],1)
lang=sys.argv[1]; SHORT=next((a[6:] for a in sys.argv[2:] if a.startswith('short:')),None)
if SHORT: V=[(SHORT,.22,'title',1)]+[v for v in V if v[0]==SHORT and not v[2].startswith('c_')]; F=[q for q in F if q[0]==SHORT and not(q[2]=='whoosh' and q[1]>DUR[SHORT]-1)]      # a Short: one scene with its own opening line
G=dict(lead=2.2,harm=1.3,bass=1.3,perc=1.75,low=1.5)
mus=np.zeros((n,2))
for k,g in G.items(): a,_=sf.read(f'{R}/mus/{k}.wav'); a=a[:n]; mus[:len(a)]+=a*g
vo=np.zeros((n,2)); fx=np.zeros((n,2)); C={}
for sc,t,k,g in V:
    a,_=sf.read(f'{R}/vo/{lang}/{k}.wav'); t0=T[sc]+t
    if k=='knock':  # one word per knock, on the beat
        e=np.sqrt(np.convolve(a**2,np.ones(480)/480,'same')); on=e>.12*e.max(); d=np.diff(np.r_[0,on.astype(int),0]); S=[[i,j] for i,j in zip(np.where(d==1)[0],np.where(d==-1)[0])]; M=[S[0]]
        for s in S[1:]:
            if s[0]-M[-1][1]<.045*SR: M[-1][1]=s[1]
            else: M.append(s)
        M=[m for m in M if m[1]-m[0]>.07*SR]; 
        if len(M)>3: M=sorted(sorted(M,key=lambda m:-(e[m[0]:m[1]]**2).sum())[:3])
        assert len(M)==3,(lang,len(M))
        ends=[M[q+1][0]-500 if q+1<3 else len(a) for q in range(3)]
        for (i,j),kt,en in zip(M,KN,ends):
            w=a[max(0,i-900):en].copy(); e2=np.abs(w)>.01*np.abs(w).max(); w=w[:np.where(e2)[0][-1]+500]; w=w[:int(.60*SR)]; w[:200]*=np.linspace(0,1,200); w[-500:]*=np.linspace(1,0,500); place(vo,w,t0+(kt-KN[0])-.018+.03,g)
        continue
    place(vo,a,t0,g)
for sc,t,k,g,pan in F:
    if g<=0: continue
    if k not in C: C[k]=sf.read(f'{R}/sfx/{k}.wav')[0]
    place(fx,C[k],T[sc]+t,g*.62,pan*.7)
va=envf(vo.mean(1),.04,.28,.010); LA=int(.13*SR); va=np.maximum(va,np.r_[va[LA:],np.zeros(LA)]);   # the music steps back just before each word starts
fa=envf(fx.mean(1),.03,.25,.055)
duck=10**(-(7.5*va+3.2*fa*(1-va))/20); mus*=duck[:,None]; fx*=(10**(-2.5*va/20))[:,None]
voL=vo*1.55; m=mus*1.0+fx+voL+reverb(vo)*.085+reverb(fx,.8,250,7000,1)*.10
sos=signal.butter(2,32,'hp',fs=SR,output='sos'); m=signal.sosfilt(sos,m,axis=0)
if SHORT: m=m[int(T[SHORT]*SR):int((T[SHORT]+DUR[SHORT])*SR)]; m[:960]*=np.linspace(0,1,960)[:,None]; mus,fx,voL,va=[q[int(T[SHORT]*SR):int((T[SHORT]+DUR[SHORT])*SR)] for q in(mus,fx,voL,va)]
f=int((.35 if SHORT else 1.2)*SR); m[-f:]*=np.linspace(1,0,f)[:,None]**1.2
mt=pyln.Meter(SR); 
def limit(x,ceil=.86):
    pk=np.abs(signal.resample_poly(x,2,1,axis=0)).max(1).reshape(-1,2).max(1)[:len(x)]; g=np.minimum(1,ceil/np.maximum(pk,1e-9)); w=int(.004*SR); from scipy.ndimage import minimum_filter1d; g=minimum_filter1d(g,2*w+1); rel=np.exp(-1/(.09*SR)); g=signal.lfilter(np.hanning(2*w+1)/np.hanning(2*w+1).sum(),[1],np.pad(g,(w,w),'edge'))[2*w:]; return x*g[:,None]
for _ in range(4): l=mt.integrated_loudness(m); m=limit(m*10**((-14.0-l)/20))
print(lang,'LUFS',round(mt.integrated_loudness(m),2),'peak',round(float(np.abs(signal.resample_poly(m,4,1,axis=0)).max()),3))
if '-v' in sys.argv:
    r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
    for sc in ([SHORT] if SHORT else ORDER): a,b=(0,len(m)) if SHORT else (int(T[sc]*SR),int((T[sc]+DUR[sc])*SR)); print(f'{sc:7} mix {r(m[a:b]):.1f} music {r(mus[a:b]):.1f} fx {r(fx[a:b]):.1f} voice {r(voL[a:b]):.1f} | voice/(music+fx) when speaking {r(voL[a:b][va[a:b]>.6])-r((mus+fx)[a:b][va[a:b]>.6]):.1f} dB')
sf.write(f'{R}/out/audio_{lang}{"_"+SHORT if SHORT else ""}.wav',m.astype('f4'),SR,subtype='PCM_24')
