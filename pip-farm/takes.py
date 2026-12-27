"""Lets the lead singer sing every line in several ways and keeps, for each half of the line, the way a speech recogniser understands best.
takes.py run LOG id,id,..  -> _tmp/tk_ID.json for every line;  takes.py join -> takes.json (line -> what the singer reads)"""
import sys,os,json,re,time,numpy as np; import song,sing as sg,vocals; from vq import vq
from difflib import SequenceMatcher as SM
SND=('moo','oink','baa','ribbit','meow','roar','toot'); V_='ʌ'
fix=lambda s: re.sub(r'\s+',' ',re.sub(r"[^a-z ]",' ',s.lower().replace("mcdonald",'macdonald').replace('mac donald','macdonald').replace('mews','meows').replace('eieio','e i e i o').replace('eiei','e i e i').replace('moos','moo').replace('meows','meow').replace('oinks','oink').replace('roars','roar').replace('bah','baa').replace('ribbits','ribbit').replace('toots','toot').replace('noink','n oink').replace('the n oink','an oink').replace('a n oink','an oink').replace('and n oink','an oink').replace('toot-toot','toot toot').replace('merow','meow').replace('rawr','roar').replace('raw','roar'))); fix_=fix; fix=lambda s: re.sub(r'\b(ba|bah)\b','baa',re.sub(r'\b(baba|bahbah|baabaa)\b','baa baa',fix_(s))).split()
def owners(l):
    "for every token of the line: the word it belongs to (None = rest)"
    w=iter([(k,x['w']) for k,x in enumerate(l['words']) for _ in x['syl']]); return [None if t[0]=='-' else next(w) for t in l['sing'].split()]
def vow(t,v): a,b=t.split('@'); p=a.split('.'); p[1]=v; return '.'.join(p)+'@'+b
def way(l,first,second):
    "first / second: functions (word, index in the half, token) -> token"
    T=l['sing'].split(); O=owners(l); c=half(l); return ' '.join(t if o is None else (first(o[1],o[0],t) if o[0]<c else second(o[1],o[0]-c,t)) for t,o in zip(T,O))
def half(l): n=l['id'][-1]; return dict(zip('12345',(5,8 if l['id']!='f2' else 8,5 if l['sec']!='x' else 5,6,5)))[n]
rp=lambda r:lambda w,i,t:t+f'*{r}'
base=lambda w,i,t:t
def art(v,r=None): return lambda w,i,t: (vow(t,v)+(f'*{r}' if r else '')) if w=='a' else t
def snd(r,v=None): return lambda w,i,t: t+f'*{r}' if w in SND else (vow(t,v) if w=='a' and v else t)
def allv(r,v): return lambda w,i,t: (vow(t,v) if w=='a' else t)+f'*{r}'
def he(r,v): return lambda w,i,t: t+f'*{r}' if w=='he' else (vow(t,v) if w=='a' else t)
def eio(*h): return lambda w,i,t: h[i].split('*')[0]+'@'+t.split('@')[1]+('*'+h[i].split('*')[1] if '*' in h[i] else '')
OPEN=('a','an','he','moo','baa','meow')
def opn(r,v=None): return lambda w,i,t: ((vow(t,v) if w=='a' and v else t)+f'*{r}') if w in OPEN else t        # only sounds that end in a vowel need help to last
E=[('tätt',rp(.1)),('tätt 8',rp(.08)),('I tätt',eio('_.ˈi.','_.ˈI.*.1','_.ˈi.','_.ˈI.*.1','_.ˈO.*.1')),('tätt 9',rp(.09)),('tätt 11',rp(.11)),('bunden',eio('_.ˈi.','j.ˈI.','.ˈi.','j.ˈI.','.ˈO.')),('grund',base)]
A=[('öppna',opn(.1)),('grund',base),('öppna ʌ',opn(.1,V_)),('ʌ',art(V_)),('hålls',rp(-.09)),('ɐ',art('ɐ',-.1)),('öppna -',opn(-.1))]
M=[('öppna',opn(.1)),('öppna ʌ',opn(.1,V_)),('ljud -',snd(-.12,V_)),('öppna 8',opn(.08)),('tätt',rp(.1)),('ʌ',art(V_))]
def ways(l): n=l['id'][-1]; return (M,M) if n in'34' else (A,E)
def judge(l,s,y,lead):
    "how well a take is understood and how clean it is, for each half"
    from singtest import hear
    h=hear(y,48000,1); W=[x['w'].lower() for x in l['words']]; g=fix(h); c=half(l); hit=np.zeros(len(W))
    MB=SM(None,W,g,autojunk=False).get_matching_blocks(); X=[0,0]; pa=pb=0
    for b in MB: hit[b.a:b.a+b.size]=1; X[int(b.a>=c)]+=max(0,(b.b-pb)-(b.a-pa)); pa,pb=b.a+b.size,b.b+b.size
    q=vq(y,dict(l,sing=re.sub(r'\*-?[\d.]+','',s)),lead,l['key']); ix=[k for k,x in enumerate(l['words']) for _ in x['syl']]; R=[]
    for m in (lambda k:k<c),(lambda k:k>=c): z=[x for x,k in zip(q,ix) if m(k)]; R.append((100*np.mean([v for k,v in enumerate(hit) if m(k)]),float(np.mean([min(x[2],36) for x in z])),float(np.mean([min(0,x[3]+4) for x in z if x[0] not in('that','ribbit','cat')] or [0]))))
    R=[(r[0]-7*x,r[1],r[2]) for r,x in zip(R,X)]; return R,h
val=lambda r:r[0]+.6*r[1]+.9*r[2]
def sing(l,s,seed=1,**o): tr={}; y,lead=sg.sing(s,song.BPM,vocals.LEAD,1.30,tr=l['key'],seed=seed,vib=.24,trace=tr,**o); return y,lead,dict(beat=l['start'],lead=lead,trace=dict(on=tr['on'],F=tr['F'],tm=tr['tm'],E=tr['E']))
def splice(l,A_,B_):
    "first half of one take, second half of the other; they meet where the second half's first sound begins"
    y1,_,p1=A_; y2,lead,p2=B_; on=p2['trace']['on']; k=sum(len(x['syl']) for x in l['words'][:half(l)]); t=lead+min(on[k]['a'],p1['trace']['on'][k]['a'])-.012; n=int(t*48000); m=960; N=max(len(y1),len(y2)); y1,y2=[np.pad(y,(0,N-len(y))) for y in(y1,y2)]; w=np.clip((np.arange(N)-n)/m+.5,0,1); return (y1*np.cos(w*np.pi/2)+y2*np.sin(w*np.pi/2)).astype('f4')
if __name__=='__main__':
    import pickle
    L={l['id']:l for l in song.LINES}
    if sys.argv[1]=='join':
        import shutil,pickle
        for i,j in dict(pig1='cow1',sheep1='cow1',cat1='frog1',lion1='frog1',elephant1='frog1').items():      # the same line in the same key: the same take
            if os.path.exists(f'_tmp/tk_{j}.json'): shutil.copy(f'_tmp/tk_{j}.json',f'_tmp/tk_{i}.json'); shutil.copy(f'_tmp/best/{j}.npy',f'_tmp/best/{i}.npy'); pk=pickle.load(open(f'_tmp/best/{j}.pkl','rb')); pk['beat']=L[i]['start']; pickle.dump(pk,open(f'_tmp/best/{i}.pkl','wb'))
        R={i:json.load(open(f'_tmp/tk_{i}.json')) for i in L if os.path.exists(f'_tmp/tk_{i}.json')}; json.dump({i:v['sing'] for i,v in R.items()},open('takes.json','w'),indent=0,ensure_ascii=False); print(len(R),'rader, medel',round(np.mean([v['ok'] for v in R.values()])),'%'); sys.exit()
    sg.load(1); os.makedirs('_tmp/best',exist_ok=True); ST={}
    for i in sys.argv[2].split(','):
        l=L[i]
        if os.path.exists(f'_tmp/tk_{i}.json'): continue
        F,S=ways(l); kind=('M','M') if F is M else ('A','E'); o=lambda k,W: sorted(W,key=lambda w:-np.mean(ST.get((k,w[0]),[200-W.index(w)]))); F,S=o(kind[0]+'1',F),o(kind[1]+'2',S); best=[None,None]; cand=[[],[]]; t0=time.time(); log=[]; n=0
        while n<int(os.environ.get('MAX',7)):
            f=F[n] if n<len(F) else F[0] if best[0] is None else best[0][1]; s=S[n] if n<len(S) else best[1][1]; line=way(l,f[1],s[1]); T=sing(l,line); R,h=judge(l,line,T[0],T[1]); n+=1; log.append((f[0],s[0],round(R[0][0]),round(R[1][0]),round(val(R[0])),round(val(R[1])),h)); print(i,*log[-1],flush=True); ST.setdefault((kind[0]+'1',f[0]),[]).append(val(R[0])); ST.setdefault((kind[1]+'2',s[0]),[]).append(val(R[1]))
            for k,w in enumerate((f,s)):
                cand[k].append((val(R[k]),w,T))
                if best[k] is None or val(R[k])>best[k][0]: best[k]=(val(R[k]),w,T,R[k][0])
            if min(b[3] for b in best)>99 and min(b[0] for b in best)>112: break
        w=l['words']; top=[sorted(c,key=lambda q:-q[0])[:2] for c in cand]; whole=None
        for A_,B_ in [(0,0),(0,1),(1,0),(1,1)]:
            if A_>=len(top[0]) or B_>=len(top[1]): continue
            x,z=top[0][A_],top[1][B_]; s=way(l,x[1][1],z[1][1]); y=splice(l,x[2],z[2]) if x[2] is not z[2] else x[2][0]; R,h=judge(l,s,y,z[2][1]); ok=(R[0][0]*half(l)+R[1][0]*(len(w)-half(l)))/len(w); print('   ',i,'ihop',A_,B_,round(ok),h,flush=True)
            if whole is None or ok+.1*(val(R[0])+val(R[1]))>whole[0]: whole=(ok+.1*(val(R[0])+val(R[1])),ok,s,y,z[2][2],h,[x[1][0],z[1][0]])
            if ok>97: break
        _,ok,s,y,pk,h,nm=whole; np.save(f'_tmp/best/{i}.npy',y); pickle.dump(pk,open(f'_tmp/best/{i}.pkl','wb')); best=[(0,(nm[0],)),(0,(nm[1],))]
        json.dump(dict(sing=s,ok=ok,ways=[b[1][0] for b in best],heard=h,log=log),open(f'_tmp/tk_{i}.json','w'),ensure_ascii=False); print('==',i,round(ok),'%',[b[1][0] for b in best],h,round(time.time()-t0),'s',flush=True)
    print('klar',flush=True)
