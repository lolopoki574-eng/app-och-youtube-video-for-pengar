# voproc.py lang [k:n ...]  raw takes -> livelier voice (Praat PSOLA), 48 kHz, levelled
import sys,numpy as np,soundfile as sf,parselmouth; from parselmouth.praat import call; from scipy import signal; from lines import L
def process(a,sr,st,rng,floor=90,ceil=480):
    a=a/np.abs(a).max()*.8; s=parselmouth.Sound(np.concatenate([np.zeros(int(.12*sr)),a*np.r_[np.linspace(0,1,int(.018*sr)),np.ones(len(a)-int(.018*sr))],np.zeros(int(.08*sr))]).astype('f8'),sr)
    m=call(s,'To Manipulation',.008,floor,ceil); pt=call(m,'Extract pitch tier'); n=call(pt,'Get number of points')
    if n>2:
        f=[call(pt,'Get value at index',i+1) for i in range(n)]; md=float(np.median(f)); call(pt,'Formula',f'{md*2**(st/12)} * (self/{md})^{rng}'); call([pt,m],'Replace pitch tier'); s=call(m,'Get resynthesis (overlap-add)')
    y=s.values[0]; y=signal.resample_poly(y,48000,sr) if sr!=48000 else y; sr=48000
    y=signal.sosfilt(signal.butter(3,105,'hp',fs=sr,output='sos'),y)
    # presence bell + soft de-harsh
    def bell(x,f0,g,q):
        A=10**(g/40);w=2*np.pi*f0/sr;al=np.sin(w)/(2*q);b=[1+al*A,-2*np.cos(w),1-al*A];c=[1+al/A,-2*np.cos(w),1-al/A];return signal.lfilter(np.array(b)/c[0],np.array(c)/c[0],x)
    y=bell(y,3300,2.0,.9); y=bell(y,260,-1.5,.9)
    env=np.sqrt(signal.sosfiltfilt(signal.butter(2,18,'lp',fs=sr,output='sos'),y**2).clip(1e-9)); ref=np.percentile(env,92); g=np.where(env>ref*.5,(env/(ref*.5))**(-.35),1.); y=y*g
    act=np.abs(y)>.05*np.abs(y).max(); r=np.sqrt(np.mean(y[act]**2)); y=y/r*.13; y=np.tanh(y*1.1)/1.1
    e=np.abs(signal.sosfiltfilt(signal.butter(2,30,'lp',fs=sr,output='sos'),np.abs(y))); i=np.where(e>.006)[0]; a0,a1=max(0,i[0]-2400),min(len(y),i[-1]+3600); y=y[a0:a1]; f=900; y[:f]*=np.linspace(0,1,f); y[-1400:]*=np.linspace(1,0,1400); return y.astype('f4')
if __name__=='__main__':
    lang=sys.argv[1]; pick=dict(x.split(':') for x in sys.argv[2:]); P=dict(sv=(2.2,1.28),en=(.9,1.15))[lang]
    for k in L:
        n=pick.get(k,'0'); a,sr=sf.read(f'vo/raw/{lang}_{k}_{n}.wav'); st,rg=P
        if k in('sleep',) or (k in('c_purple','a_sheep','h_sheep')): st-=.8
        sf.write(f'vo/{lang}/{k}.wav',process(a,sr,st,rg),48000)
    print(lang,'ok')
