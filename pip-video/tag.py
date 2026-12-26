import sys,sherpa_onnx,soundfile as sf,numpy as np
from paths import ROOT
D=ROOT+'/dl/tag/sherpa-onnx-ced-small-audio-tagging-2024-04-19'
t=sherpa_onnx.AudioTagging(sherpa_onnx.AudioTaggingConfig(model=sherpa_onnx.AudioTaggingModelConfig(ced=f'{D}/model.int8.onnx',num_threads=2),labels=f'{D}/class_labels_indices.csv',top_k=5))
for f in sys.argv[1:]:
    a,sr=sf.read(f,dtype='float32'); a=a.mean(1) if a.ndim>1 else a; 
    if len(a)<sr*1.0: a=np.concatenate([a,np.zeros(int(sr*1.0)-len(a),'f4')])
    s=t.create_stream(); s.accept_waveform(sr,a/max(1e-6,np.abs(a).max())*.5); r=t.compute(s); print(f"{f.split('/')[-1]:18}",' | '.join(f'{x.name} {x.prob:.2f}' for x in r))
