"""Mouth shapes from the singer's own timing: open, wide and round, 96 values per second, for the lead voice and for every animal's own part."""
import numpy as np,pickle,glob,os,song; from song import Q,END
R=96; N=int(END*4*Q*R)+R; OFF=.02
# vowel: (open, wide, round) at the start and at the end of the sound
VOW={'O':((.72,.62,1.),(.34,.50,1.)),'æ':((.90,1.02,0),(.75,1.02,0)),'ɑ':((1.,.90,.1),(.85,.9,.1)),'ʌ':((.66,.86,.1),(.55,.86,.1)),'ə':((.46,.86,.1),(.36,.9,.05)),'i':((.40,1.12,0),(.36,1.14,0)),'I':((1.,.94,0),(.40,1.08,0)),'ɔ':((.86,.70,.7),(.74,.70,.7)),'ɪ':((.48,1.,0),(.42,1.02,0)),'ɛ':((.68,1.,0),(.58,1.,0)),'u':((.44,.50,1.),(.36,.46,1.)),'W':((1.,.92,0),(.40,.52,1.)),'Y':((.82,.66,.9),(.40,1.08,0)),'ɜ':((.50,.75,.5),(.44,.75,.5))}
CON=dict(m=(0,.92,0),b=(0,.92,0),p=(0,.92,0),f=(.10,.95,0),v=(.10,.95,0),n=(.24,1.,0),l=(.32,1.,0),t=(.20,1.,0),d=(.22,1.,0),k=(.34,1.,0),ɡ=(.34,1.,0),ŋ=(.30,1.,0),s=(.16,1.08,0),z=(.16,1.08,0),ʃ=(.24,.66,.8),h=(.40,.9,.1),w=(.22,.48,1.),ɹ=(.28,.66,.8),j=(.26,1.1,0),ð=(.18,1.,0),θ=(.18,1.,0))
def keys(tr,t0):
    K=[]; on=tr['on']
    for i,s in enumerate(on):
        a=s['a']; gap=i==0 or a-on[i-1]['e']>.10
        if gap: K+= [(t0+a-.13,(0,1.,0)),(t0+a-.05,(.18,.95,.1))]
        for c,l in s['cons']: 
            if c in CON: K.append((t0+a+l*.5,CON[c]))
            a+=l
        v=[x for x in s['v'] if x not in'ˈˌ']; A,B=VOW.get(v[0],VOW['ə']); 
        if len(v)>1: B=(max(B[0]*.72,.42),min(B[1],.72),.7)                         # an r-coloured end
        L=s['ve']-s['t']; K.append((t0+s['t']+min(.055,.3*L),A)); 
        if L>.22: K.append((t0+s['t']+L*.62,tuple(.8*np.array(A)+.2*np.array(B))))
        K.append((t0+s['ve']-min(.05,.2*L),B)); a=s['ve']
        for c,l in s['cod']:
            if c in CON: K.append((t0+a+l*.5,CON[c]))
            a+=l
        if i==len(on)-1 or on[i+1]['a']-s['e']>.10: K.append((t0+s['e']+.10,(0,1.,0)))
    return K
def curve(K,M,g=1.):
    K=sorted(K,key=lambda k:k[0]); t=np.array([k[0] for k in K]); t=np.maximum.accumulate(t+np.arange(len(t))*1e-5); y=np.array([k[1] for k in K],float); i0,i1=max(int((t[0]-.02)*R),0),min(int((t[-1]+.02)*R)+1,N); u=np.arange(i0,i1)/R
    for c in range(3): M[c,i0:i1]=np.interp(u,t,y[:,c])*(g if c==0 else 1)
def smooth(M):
    h=np.hanning(9)[1:-1]; h/=h.sum(); return np.stack([np.convolve(np.pad(m,3,'edge'),h,'valid') for m in M]).astype('f4')
def build():
    Z=lambda:np.stack([np.zeros(N),np.ones(N),np.zeros(N)]); O={'lead':Z()}
    for l in song.LINES: m=pickle.load(open(f"_tmp/vo/{l['id']}_lead.npy.pkl",'rb')); curve(keys(m['trace'],m['beat']*Q+OFF),O['lead'])
    for f in glob.glob('_tmp/vo/*_own_*.pkl'):
        a=os.path.basename(f).split('_own_')[1].split('.')[0]; m=pickle.load(open(f,'rb')); curve(keys(m['trace'],m['beat']*Q+OFF),O.setdefault(a,Z()),1.12)
    for k,b,_ in song.SPEECH:                                              # spoken words: follow the loudness
        y=np.load(f'_tmp/vo/say_{k}.npy'); h=48000//R; e=np.sqrt(np.add.reduceat(y.astype('f8')**2,np.arange(0,len(y),h))/h); e=np.convolve(np.pad(e,2,'edge'),np.ones(5)/5,'valid'); e/=np.percentile(e,96); i=int((b*Q-.03)*R); n=min(len(e),N-i); O['lead'][0,i:i+n]=np.maximum(O['lead'][0,i:i+n],np.clip(e[:n]*.95-.06,0,.9)); O['lead'][1,i:i+n]=.92
    return {k:smooth(v) for k,v in O.items()}
_L=None
def mouth(who,t):
    "t in seconds. The lips lead the sound by one frame."
    global _L
    if _L is None: _L=dict(np.load('_tmp/lips.npz'))
    M=_L[who]; x=max(0.,(t+.035)*R); i=min(int(x),M.shape[1]-2); f=x-i; return M[:,i]*(1-f)+M[:,i+1]*f
if __name__=='__main__': O=build(); np.savez('_tmp/lips.npz',**O); print({k:(v.shape,round(float((v[0]>.05).mean()),2)) for k,v in O.items()})
