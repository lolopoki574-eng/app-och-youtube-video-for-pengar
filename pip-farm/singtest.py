"""Checks sung lines without ears: pitch error per note, breathiness, and what a speech recogniser hears."""
import numpy as np,parselmouth,sherpa_onnx,sys
from scipy.signal import resample_poly
A='dl/asr/sherpa-onnx-whisper-turbo'; _R=None
def hear(y,sr=48000,th=2):
    global _R
    if _R is None: _R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f'{A}/turbo-encoder.int8.onnx',decoder=f'{A}/turbo-decoder.int8.onnx',tokens=f'{A}/turbo-tokens.txt',language='en',task='transcribe',num_threads=th)
    s=_R.create_stream(); s.accept_waveform(sr,np.asarray(y,'f4')); _R.decode_stream(s); return s.result.text.strip()
def pitch(y,line,bpm,o,tr=0.,sr=48000):
    from sing import parse
    p=parselmouth.Sound(np.asarray(y,'f8'),sr); f=p.to_pitch_ac(time_step=.005,pitch_floor=110,pitch_ceiling=1100,very_accurate=False); ft=f.xs(); fv=f.selected_array['frequency']; h=p.to_harmonicity_cc(.01,110); hv=h.values[0]; ht=h.xs()
    q=60./bpm; t=o; out=[]
    for s in parse(line):
        L=s['len']*q
        if not s['rest']:
            m=(ft>t+.35*min(L,.6))&(ft<t+.75*min(L,.6)); v=fv[m]; v=v[v>0]; T=440*2**((s['p'][len(s['p'])//2]+tr-69)/12)
            hm=hv[(ht>t+.1)&(ht<t+min(L,.6)*.8)]; hm=hm[hm>-100]
            out.append((s['on']+s['v'],None if len(v)<3 else round(1200*np.log2(np.median(v)/T)),round(float(np.median(hm)),0) if len(hm) else None))
        t+=L
    return out

def subharm(y,line,bpm,o,tr=0.,sr=48000):
    """dB between the energy on the wanted harmonics and halfway between them (an octave slip or a creaky note gives a low value)"""
    from sing import parse
    q=60./bpm; t=o; out=[]
    for s in parse(line):
        L=s['len']*q
        if not s['rest']:
            a=int((t+.3*min(L,.5))*sr); n=int(.45*min(L,.5)*sr); w=np.asarray(y[a:a+n],'f8')*np.hanning(n); S=abs(np.fft.rfft(w,1<<16))**2; f=np.arange(len(S))*sr/65536; T=440*2**((s['p'][len(s['p'])//2]+tr-69)/12); H=lambda k:S[(f>T*k*.975)&(f<T*k*1.025)].sum()
            out.append(round(10*np.log10(sum(H(k) for k in range(1,6))/max(sum(H(k+.5) for k in range(0,5)),1e-12))))
        t+=L
    return out
