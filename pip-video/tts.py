import sys,wave,time,numpy as np,soundfile as sf,io
from lines import L
lang=sys.argv[1]; keys=sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2] else list(L); nt=int(sys.argv[3]) if len(sys.argv)>3 else 3
from paths import ROOT as R
def trim(a,sr,thr=.012,pad=.035):
    e=np.convolve(np.abs(a),np.ones(int(sr*.01))/int(sr*.01),'same'); i=np.where(e>thr*max(1e-6,np.abs(a).max())*1.6)[0]; return a[max(0,i[0]-int(sr*pad)):i[-1]+int(sr*(pad+.05))]
t=time.time()
if lang=='sv':
    from piper import PiperVoice, SynthesisConfig
    v=PiperVoice.load(f'{R}/dl/sv_alma/vits-piper-sv_SE-alma-medium/sv_SE-alma-medium.onnx')
    for k in keys:
        for n in range(nt):
            b=io.BytesIO(); w=wave.open(b,'wb'); v.synthesize_wav(L[k][0],w,syn_config=SynthesisConfig(length_scale=1.06+.05*(n==2),noise_scale=[.667,.55,.75][n%3],noise_w_scale=[.8,.6,.9][n%3])); w.close(); b.seek(0); a,sr=sf.read(b); sf.write(f'vo/raw/sv_{k}_{n}.wav',trim(a,sr),sr)
else:
    import sherpa_onnx; k0=f'{R}/dl/kokoro/kokoro-multi-lang-v1_0'
    tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=f'{k0}/model.onnx',voices=f'{k0}/voices.bin',tokens=f'{k0}/tokens.txt',data_dir=f'{k0}/espeak-ng-data',dict_dir=f'{k0}/dict',lexicon=f'{k0}/lexicon-us-en.txt'),num_threads=2)))
    for k in keys:
        for n in range(min(nt,2)):
            a=tts.generate(L[k][1],sid=3,speed=[.95,.88][n]); sf.write(f'vo/raw/en_{k}_{n}.wav',trim(np.array(a.samples),a.sample_rate),a.sample_rate)
print(lang,len(keys),'lines',round(time.time()-t,1),'s')
