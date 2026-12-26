# usage: asr.py lang file...
import sys, sherpa_onnx, soundfile as sf, glob
import numpy as np
from paths import ROOT
D=ROOT+'/dl/asr/sherpa-onnx-whisper-turbo'
lang=sys.argv[1]
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f'{D}/turbo-encoder.int8.onnx',decoder=f'{D}/turbo-decoder.int8.onnx',tokens=f'{D}/turbo-tokens.txt',language=lang,task='transcribe',num_threads=4)
for f in sys.argv[2:]:
    a,sr=sf.read(f,dtype='float32'); a=a.mean(1) if a.ndim>1 else a
    a=np.concatenate([np.zeros(int(sr*.3),'f4'),a,np.zeros(int(sr*.5),'f4')])
    s=r.create_stream(); s.accept_waveform(sr,a); r.decode_stream(s); print(f.split('/')[-1], round(len(a)/sr-.8,2),'s |',s.result.text.strip(),flush=True)
