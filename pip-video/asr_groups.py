# asr_groups.py lang pattern  -> transcribes all lines, joined in groups under 26 s. pattern e.g. 'vo/raw/sv_{k}_0.wav'
import sys,numpy as np,soundfile as sf,sherpa_onnx; from lines import L; from paths import ROOT
lang,pat=sys.argv[1:3]; nt=int(sys.argv[3]) if len(sys.argv)>3 else 2; D=ROOT+'/dl/asr/sherpa-onnx-whisper-turbo'
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f'{D}/turbo-encoder.int8.onnx',decoder=f'{D}/turbo-decoder.int8.onnx',tokens=f'{D}/turbo-tokens.txt',language=lang,task='transcribe',num_threads=nt)
G=[];cur=[];ks=[];d=0
for k in L:
    a,sr=sf.read(pat.format(k=k),dtype='float32'); a=a.mean(1) if a.ndim>1 else a
    if d+len(a)/sr+.7>25: G.append((ks,np.concatenate(cur),sr)); cur=[];ks=[];d=0
    cur+=[a,np.zeros(int(sr*.7),'f4')]; ks.append(k); d+=len(a)/sr+.7
G.append((ks,np.concatenate(cur),sr))
for ks,a,sr in G:
    s=r.create_stream(); s.accept_waveform(sr,a); r.decode_stream(s); print('·',' / '.join(L[k][0 if lang=="sv" else 1] for k in ks)); print('  =>',s.result.text.strip(),flush=True)
