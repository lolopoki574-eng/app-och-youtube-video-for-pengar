import sys,soundfile as sf,numpy as np,sherpa_onnx; from tl import *; from paths import ROOT; D=ROOT+'/dl/asr/sherpa-onnx-whisper-turbo'; lang=sys.argv[1]
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f'{D}/turbo-encoder.int8.onnx',decoder=f'{D}/turbo-decoder.int8.onnx',tokens=f'{D}/turbo-tokens.txt',language=lang,task='transcribe',num_threads=2)
a,sr=sf.read(f'out/audio_{lang}.wav',dtype='float32'); a=a.mean(1)
for sc in (sys.argv[2].split(',') if len(sys.argv)>2 else ORDER):
    x=a[int(T[sc]*sr):int((T[sc]+DUR[sc])*sr)]; s=r.create_stream(); s.accept_waveform(sr,x); r.decode_stream(s); print(f'{sc:7}',s.result.text.strip(),flush=True)
