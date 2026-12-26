"""Puts the finished texts (pub/texter.json) into the publishing page sida/index.html."""
import json,re
k=json.load(open('pub/texter.json')); K={l:{a:v for a,v in d.items() if a!='tags'} for l,d in k.items()}
p='sida/index.html'; s=open(p).read(); s,n=re.subn(r'/\*KIT\*/.*?/\*END\*/',lambda m:'/*KIT*/'+json.dumps(K,ensure_ascii=False).replace('</','<\\/')+'/*END*/',s,flags=re.S); assert n==1; open(p,'w').write(s); print(len(s),list(K),list(K['sv']))
