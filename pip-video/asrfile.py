# asrfile.py LANG FILE [from to ...]  - speech recognition on any audio/video file (decoded to 48 kHz mono), whole file or given spans
import sys,subprocess,numpy as np,sherpa_onnx; from paths import ROOT; D=ROOT+'/dl/asr/sherpa-onnx-whisper-turbo'; lang,f=sys.argv[1:3]; q=[float(x) for x in sys.argv[3:]]
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f'{D}/turbo-encoder.int8.onnx',decoder=f'{D}/turbo-decoder.int8.onnx',tokens=f'{D}/turbo-tokens.txt',language=lang,task='transcribe',num_threads=2)
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,'f4'); n=len(a)/48000
for t0,t1 in (zip(q[::2],q[1::2]) if q else [(0,n)]):
    s=r.create_stream(); s.accept_waveform(48000,a[int(t0*48000):int(t1*48000)]); r.decode_stream(s); print(f'{lang} {f.split("/")[-1]} {t0:.1f}-{t1:.1f}:',s.result.text.strip(),flush=True)
