"""Singing voice: notes + sounds in, audio out. A syllable is written onset.vowel.coda in the model's own phonetic letters; the vowel starts on the beat."""
import numpy as np,onnxruntime as ort,re
from scipy.signal import resample_poly
from fractions import Fraction
D='dl/kokoro/kokoro-multi-lang-v1_0/'; SR=48000
VO='af_alloy af_aoede af_bella af_heart af_jessica af_kore af_nicole af_nova af_river af_sarah af_sky am_adam am_echo am_eric am_fenrir am_liam am_michael am_onyx am_puck am_santa bf_alice bf_emma bf_isabella bf_lily bm_daniel bm_fable bm_george bm_lewis'.split()
_V=None; _S=None; TOK={}
def load(th=4):
    global _V,_S
    if _S: return _S
    _V=np.fromfile(D+'voices.bin','f4').reshape(-1,510,1,256)
    for l in open(D+'tokens.txt',encoding='utf8'): a,b=l.rstrip('\n').rsplit(' ',1); TOK[a or ' ']=int(b)
    so=ort.SessionOptions(); so.intra_op_num_threads=th; so.log_severity_level=3; _S=ort.InferenceSession('_tmp/sing.onnx',so); return _S
def style(v,i=70):
    "voice name, or a blend such as {'af_sky':.5,'af_bella':.5}"
    load(); v={v:1.} if isinstance(v,str) else v; return sum(w*_V[VO.index(k),i] for k,w in v.items()).astype('f4')
def run(ids,st,d=None,f=None,n=None,want=('audio','f0_out','n_out','d_out')):
    z=np.zeros((1,1),'f4'); o=lambda x:(np.array([x is not None]),z if x is None else np.asarray(x,'f4').reshape(1,-1)); a,b,c=o(f),o(n),o(d)
    r=_S.run(list(want),dict(tokens=np.array([ids],'i8'),style=st,speed=np.array([1.],'f4'),use_f0=a[0],f0_in=a[1],use_n=b[0],n_in=b[1],use_d=c[0],d_in=c[1])); return [x.ravel() for x in r]
# natural lengths of consonants, in 25 ms steps at normal speed
CL=dict(p=3,t=3,k=3,b=2.4,d=2.2,ɡ=2.4,f=3.6,s=4,ʃ=4.2,θ=3.4,v=2.6,z=3.2,ð=2,h=2.4,m=2.8,n=2.6,ŋ=3,l=2.4,ɹ=2.4,w=2.6,j=2.2,ʧ=4.2,ʤ=3.6,ɾ=1.4,ʒ=3.4)
NOTE=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def midi(s):
    if not isinstance(s,str): return float(s)
    m=re.match(r'([A-G])([#b]?)(-?\d)',s); return NOTE[m[1]]+{'#':1,'b':-1,'':0}[m[2]]+12*(int(m[3])+1)
def parse(line):
    "line = '_ˈO.ld@G4:1 m.ə.k@G4:1 ... -:1' -> syllables; a leading _ starts a new word, - is a rest, ~ in front of the length detaches the note, *.1 after it writes the vowel again every .1 s, *-.09 once more .09 s before its end"
    out=[]
    for w in line.split():
        a,l=w.rsplit(':',1); 
        if a=='-': out.append(dict(rest=True,len=float(l))); continue
        s,p=a.split('@'); nw=s.startswith('_'); s=s.lstrip('_'); q=s.split('.'); q=[''] +q if len(q)==1 else q; q=(q+[''])[:3]
        l,*rp=l.split('*'); out.append(dict(rest=False,on=q[0],v=q[1],co=q[2],new=nw,p=[midi(x) for x in p.split('/')],len=float(l.lstrip('~')),det=l.startswith('~'),rep=float(rp[0]) if rp else None))
    return out
def cons(q,k):
    c=[];L=[]
    for x in q:
        if x=='`': L[-1]=1.05/40.
        else: c.append(x); L.append(CL.get(x,2.4)/40.*k)
    return c,L
def sing(line,bpm,voice='af_bella',r=1.25,tr=0.,seed=0,vib=.22,lead=.35,tail=.35,det=0.,jit=.008,scoop=.7,bright=0.,hold=.93,rep=0.,mark='',trace=None):
    """returns audio at 48 kHz and the time (s) in it where beat 0 of the line lies. r shifts the voice towards a smaller (younger) throat; pitch and tempo stay as written."""
    load(); rng=np.random.default_rng(seed); st=style(voice); S=parse(line); q=60./bpm; K=40.*r  # model steps per second of finished sound
    ev=[]; t=0.
    for s in S: s['t']=t; t+=s['len']*q
    end=t; on=[s for s in S if not s['rest']]
    for s in on: s['j']=rng.normal(0,jit)
    # build token list with target start times (seconds, finished time)
    seq=[('pad',0,-lead)]; marks=[]
    for i,s in enumerate(on):
        c,L=cons(s['on'],.92); prev=on[i-1] if i else None; t0=s['t']+s['j']; room=(t0-(prev['t']+prev['j'])) if prev else lead
        k=min(1.,.42*room/max(sum(L),1e-6)); L=[x*k for x in L]; a=t0-sum(L)
        s['a']=a; s['cons']=list(zip(c,L))
    for i,s in enumerate(on):
        nx=on[i+1] if i+1<len(on) else None; stop=s['t']+s['len']*q*(hold if not s['det'] else .62); 
        lim=nx['a'] if nx else 1e9; e=min(lim,s['t']+s['len']*q+0.02 if (nx and lim-(s['t']+s['len']*q)<.12 and not s['det']) else stop); e=min(e,lim)
        c,L=cons(s['co'],.85); v0=s['t']+s['j']; k=min(1.,.45*(e-v0)/max(sum(L),1e-6)); s['cod']=[(x,y*k) for x,y in zip(c,L)]; s['e']=e; s['ve']=e-sum(y for _,y in s['cod'])
    T=[]  # (token, start time)
    T.append(('$',-lead))
    for i,s in enumerate(on):
        a=s['a']; pe=on[i-1]['e'] if i else -lead+.05
        if i and a-pe>.045: T.append((',',pe)); T.append((' ',max(pe+.02,a-.03)))
        elif s['new'] and i: T.append((' ',a-.4/K))
        for c,l in s['cons']: T.append((c,a)); a+=l
        v=s['v']; v0=s['t']+s['j']; n=len(v.replace('ˈ','').replace('ˌ','')); 
        vs=[x for x in v if x not in'ˈˌ']; 
        if v[0] in'ˈˌ': T.append((v[0],v0)); v0+=1.2/K
        # a vowel written with two letters (ɑɹ) moves to the second one late in the note
        T.append((vs[0],v0)); 
        rep_=s['rep'] if s['rep'] is not None else rep
        if rep_:                                                    # a held vowel is written several times: the model lets one long letter glide into the next sound at once
            z=s['ve']-(len(vs)-1)*min(.09,.34*(s['ve']-v0)); w_=z-v0; m_=mark or vs[0]
            if rep_<0: H=[z+rep_] if w_>-rep_*1.9 else []
            elif mark: H=list(np.arange(v0+.075,z-.05,rep_))
            else: n_=int(w_/rep_); H=[v0+w_*h/(n_+1) for h in range(1,n_+1)]
            for h in H: T.append((m_,h))
        for h,x in enumerate(vs[1:]): T.append((x,s['ve']-(len(vs)-1-h)*min(.09,.34*(s['ve']-v0))))
        a=s['ve']
        for c,l in s['cod']: T.append((c,a)); a+=l
    le=on[-1]['e']; T.append(('.',le)); T.append(('$',le+tail*.5)); tot=le+tail
    fr=[int(round((x[1]+lead)*K)) for x in T]+[int(round((tot+lead)*K))]
    for i in range(1,len(fr)): fr[i]=max(fr[i],fr[i-1]+1)
    d=np.diff(fr); ids=[0 if x[0]=='$' else TOK[x[0]] for x in T]
    N=int(d.sum()); tm=(np.arange(2*N)+.5)/(2*K)-lead
    f0,en=run(ids,st,d,want=('f0_out','n_out'))                  # only the melody and loudness it would choose itself
    # melody
    P=np.zeros(2*N); cur=on[0]['p'][0]
    for i,s in enumerate(on):
        a=s['a'] if i else -9; b=on[i+1]['a'] if i+1<len(on) else 99; m=(tm>=a)&(tm<b); ps=s['p']; 
        if len(ps)==1: P[m]=ps[0]
        else:
            u=(tm-s['t'])/max(s['e']-s['t'],1e-3); P[m]=np.array(ps)[np.clip((u[m]*len(ps)).astype(int),0,len(ps)-1)]
    w=int(round(.055*2*K)); h=np.hanning(2*w+1); h/=h.sum(); P=np.convolve(np.pad(P,w,'edge'),h,'valid')
    dr=np.convolve(rng.normal(size=2*N+80),np.hanning(81)/np.hanning(81).sum(),'valid')[:2*N]; dr=np.resize(dr,2*N); P+=dr/max(dr.std(),1e-6)*.06
    voiced=np.zeros(2*N,bool)
    for i,s in enumerate(on):
        L=s['e']-s['t']; u=tm-s['t']; m=(tm>=s['a'])&(tm<s['e']); voiced|=m
        gap=i==0 or s['a']-on[i-1]['e']>.045
        if gap: P[m]-=scoop*np.exp(-np.clip(u[m]+.03,0,9)/.045)
        if L>.42: k=np.clip((u-.22)/.2,0,1)*np.clip((s['e']-tm)/.06,0,1)*m; P+=vib*k*np.sin(2*np.pi*5.6*np.clip(u-.22,0,9)+rng.uniform(0,.6))
        if i==len(on)-1 or on[i+1]['a']-s['e']>.045: P[m]-=.9*np.clip(1-(s['e']-tm[m])/.05,0,1)
    F=440*2**((P+tr+det-69)/12)/r; F=np.where(voiced,F,0.)
    # loudness: keep the model's own shape for consonants, lift and even out the vowels
    E=en.copy()
    for i,s in enumerate(on):
        m=(tm>=s['t'])&(tm<s['ve']); 
        if m.any(): E[m]=np.maximum(E[m],6.6)*.35+7.7*.65-.5*np.clip((tm[m]-s['t'])/max(s['ve']-s['t'],.05)-.5,0,1)
    k=np.hanning(5); k/=k.sum(); E=np.convolve(np.pad(E,2,'edge'),k,'valid'); E=np.where(voiced|(E<0),E,np.minimum(E,-6.)); E+=bright
    au,=run(ids,st,d,F,E,want=('audio',))
    fq=Fraction(SR/(24000*r)).limit_denominator(400); y=resample_poly(au.astype('f8'),fq.numerator,fq.denominator)
    if trace is not None: trace.update(tok=T,on=on,F=F*r,tm=tm,E=E)
    return y.astype('f4'),lead
