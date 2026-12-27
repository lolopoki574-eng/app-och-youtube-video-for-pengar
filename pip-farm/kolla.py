"""Checks the song without ears: does a speech recogniser hear the words? usage: kolla.py SONG.wav [ids..]"""
import sys,re,numpy as np,soundfile as sf,song; from singtest import hear; from song import Q
from difflib import SequenceMatcher as SM
y,sr=sf.read(sys.argv[1],dtype='f4'); y=y.mean(1); ids=sys.argv[2:]; tot=[]
fix=lambda s: re.sub(r'\s+',' ',re.sub(r"[^a-z ]",' ',s.lower().replace("mcdonald",'macdonald').replace('mac donald','macdonald'))).split()
for l in song.LINES:
    if ids and l['id'] not in ids: continue
    a,b=l['words'][0]['t']-.15,l['words'][-1]['t']+l['words'][-1]['len']+.35; h=hear(y[int(a*sr):int(b*sr)],sr,2); w=[x['w'].lower() for x in l['words']]; g=fix(h); m=SM(None,w,g,autojunk=False); ok=sum(k.size for k in m.get_matching_blocks())/len(w); tot.append(ok); print(f"{l['id']:10} {ok*100:4.0f} % | {l['text']} | {h}",flush=True)
print('medel',round(100*np.mean(tot)),'%')
