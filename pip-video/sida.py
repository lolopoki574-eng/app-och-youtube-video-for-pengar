"""Puts the finished texts (pub/texter.json, and the farm film's ../pip-farm/leverans/old-macdonald-texter.txt) into the publishing page sida/index.html."""
import json,re
k=json.load(open('pub/texter.json')); K={l:{a:v for a,v in d.items() if a!='tags'} for l,d in k.items()}
T={}; 
for b in re.split(r'^=== ',open('../pip-farm/leverans/old-macdonald-texter.txt').read(),flags=re.M)[1:]: h,t=b.split(' ===\n',1); T[h]=t.strip()
NY=dict(title=T['TITLE'],description=T['DESCRIPTION'],tags=T['TAGS'],shorts=dict(pig=dict(title=T['SHORT 1 (pig): TITLE'],description=T['SHORT 1: DESCRIPTION']),elephant=dict(title=T['SHORT 2 (elephant): TITLE'],description=T['SHORT 2: DESCRIPTION'])))
J=lambda o: json.dumps(o,ensure_ascii=False).replace('</','<\\/'); p='sida/index.html'; s=open(p).read()
for a,b,o in(('KIT','END',K),('NY','SLUT',NY)): s,n=re.subn(rf'/\*{a}\*/.*?/\*{b}\*/',lambda m:f'/*{a}*/{J(o)}/*{b}*/',s,flags=re.S); assert n==1
open(p,'w').write(s); print(len(s),list(K),list(K['sv']),list(NY))
