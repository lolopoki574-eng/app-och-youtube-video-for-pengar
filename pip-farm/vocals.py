"""Sings every part of the song. usage: vocals.py K N  (does every N:th take, starting with K). Takes land in _tmp/vo, the lead's timing (for lip-sync) in _tmp/vo/*.pkl"""
import sys,os,json,shutil,pickle,hashlib,numpy as np; import song; from sing import *
import sing as sg
BPM=song.BPM; LEAD={'af_kore':.5,'af_aoede':.5}
# name: (voice, r, transpose, options)
CHOIR=dict(c1=('af_heart',1.28,0,{}),c2=('af_jessica',1.40,0,{}),c3=('af_nova',1.24,0,{}),c4=('am_puck',1.42,0,{}),c5=({'af_bella':.6,'af_heart':.4},1.34,0,{}),h1=({'af_kore':.5,'af_heart':.5},1.30,'h',{}),h2=('af_jessica',1.30,'h',{}))
ANIM=dict(cow=('am_michael',.90,-12,dict(vib=.3,scoop=1.6)),pig=('am_puck',1.12,0,dict(vib=.1,scoop=1.4)),sheep=('bf_isabella',1.20,0,dict(vib=.0,scoop=.6)),frog=('am_onyx',.92,-12,dict(vib=.1,scoop=2.)),cat=('af_aoede',1.46,0,dict(vib=.3,scoop=2.2)),lion=('am_fenrir',.86,-12,dict(vib=.2,scoop=2.2)),elephant=('bm_george',.90,-12,dict(vib=.3,scoop=1.2)))
MAJ=[0,2,4,5,7,9,11]
def third(n):
    "a third below in G major"
    m=midi(n); k=(m-67)%12; o=(m-67)//12
    if k not in MAJ: return m-3
    i=MAJ.index(int(k))-2; return 67+12*(o+(i//7))+MAJ[i%7]
def harm(s): return ' '.join(re.sub(r'@([^:]+):',lambda q:'@'+'/'.join(str(int(third(x))) for x in q[1].split('/'))+':',w) if '@' in w else w for w in s.split())
def midi_ok():
    global midi
import re
_m=sg.midi
def midi2(s):
    try: return float(s)
    except ValueError: return _m(s)
sg.midi=midi2; midi=midi2
def takes():
    T=[]; BEST=json.load(open('takes.json')) if os.path.exists('takes.json') else {}      # (file, line, voice, r, tr, options, first beat, trace?)
    for l in song.LINES:
        l=dict(l,sing=BEST.get(l['id'],l['sing'])); EIO=' '.join(l['sing'].split()[-5:])       # everybody sings it the way the lead was understood best (takes.py)
        T.append((l['id']+'_lead',l['sing'],LEAD,1.30,l['key'],dict(seed=1,vib=.24),l['start'],True)); T.append((l['id']+'_dbl',l['sing'],{'af_kore':.35,'af_aoede':.35,'af_heart':.3},1.33,l['key'],dict(seed=2,jit=.012,vib=.18),l['start'],False))
        k=l['key']; fin=l['sec']=='finale'
        if l['id'][-1]=='1' and not fin: parts=[(EIO,l['start']+8,'e')]
        elif l['id'][-1]=='2' and not fin: parts=[(EIO,l['start']+9,'e'),(' '.join(l['sing'].split()[7:-5]),l['start']+7,'n')]      # everybody calls out the animal's name
        elif l['id'][-1]=='4' and not fin: parts=[(' '.join(l['sing'].split()[8 if l['sec']=='frog' else 6:]),l['start']+4,'e')]
        elif fin and l['who']=='all': parts=[(l['sing'],l['start'],'a')]
        else: parts=[]
        for s,b,tag in parts:
            for n,(v,r,tr,o) in CHOIR.items():
                if tr=='h' and (tag=='n' or l['id'][-1]=='4'): continue
                T.append((f"{l['id']}{'n' if tag=='n' else ''}_{n}",harm(s) if tr=='h' else s,v,r,k,dict(seed=int(hashlib.md5((l['id']+n).encode()).hexdigest()[:6],16),jit=.014,vib=.16+.1*(n in('c1','c5')),**o),b,False))
            if fin:
                for n in('cow','frog','lion','elephant'): v,r,tr,o=ANIM[n]; T.append((f"{l['id']}_{n}",s,v,r,k+tr,dict(seed=5,jit=.014,**o),b,False))
        # the animal itself sings its own sound
        w=[x for x in l['words'] if x['w'] in('moo','oink','baa','ribbit','meow','roar','toot')]
        if w and l['id'][-1] in'34':
            who={'moo':'cow','oink':'pig','baa':'sheep','ribbit':'frog','meow':'cat','roar':'lion','toot':'elephant'}
            for a in sorted({who[x['w']] for x in w}):
                b0=l['start']; t=0.; out=[]; tk=l['sing'].split(); q=0.
                for z in tk:                                    # keep only the animal's own syllables, rests elsewhere
                    n=float(z.rsplit(':',1)[1].lstrip('~').split('*')[0]); wd=next((x for x in l['words'] if x['t']-1e-6<=(b0+q)*song.Q<x['t']+x['len']-1e-6),None); me=wd and who.get(wd['w'])==a; out.append(z if me else f'-:{n:g}'); q+=n
                m=[]                                            # join neighbouring rests
                for z in out:
                    if z[0]=='-' and m and m[-1][0]=='-': m[-1]=f"-:{float(m[-1][2:])+float(z[2:]):g}"
                    else: m.append(z)
                lead=float(m[0][2:]) if m[0][0]=='-' else 0.; m=m[1:] if m[0][0]=='-' else m; m=m[:-1] if m[-1][0]=='-' else m; v,r,tr,o=ANIM[a]; T.append((f"{l['id']}_own_{a}",' '.join(m),v,r,k+tr,dict(seed=3,**o),b0+lead,True))
    return T
SAY=dict(hi='həlˈO, fɹˈɛndz!',come='wˈɛlkəm tə mI fˈɑɹm!',sing='lˈɛts sˈɪŋ!',bye='bˈI bˈI, fɹˈɛndz!',who='hˌuz ðˈɛɹ?',wow='wˈW!',haha='hˈɑ hɑ hˈɑ!')
def say(k,r=1.28,slow=1.0):
    load(1); ids=[0]+[TOK[c] for c in SAY[k]]+[0]; st=style(LEAD); _,_,_,d=run(ids,st); d=np.maximum(1,np.round(d*r*slow)); a,f0,n,_=run(ids,st,d); a,_,_,_=run(ids,st,d,np.where(f0>0,1.06*(f0/1.0)**1.0,0),n); fq=Fraction(SR/(24000*r)).limit_denominator(400); return resample_poly(a.astype('f8'),fq.numerator,fq.denominator).astype('f4')
if __name__=='__main__':
    K,N=int(sys.argv[1]),int(sys.argv[2]); os.makedirs('_tmp/vo',exist_ok=True); load(1); T=takes(); print(len(T),'takes')
    if K==0:
        S_={k:say(k) for k in SAY}; [np.save(f'_tmp/vo/say_{k}.npy',y) for k,y in S_.items()]; json.dump({k:round(len(y)/48000,3) for k,y in S_.items()},open('say_len.json','w'))        # overlay.py lights up the spoken words with these lengths
    for i,(f,s,v,r,tr,o,b,tc) in enumerate(T):
        h=hashlib.md5(repr((s,v,r,tr,o,b)).encode()).hexdigest()[:10]; p=f'_tmp/vo/{f}.npy'; q=p+'.id'
        if i%N!=K: continue
        if f.endswith('_lead') and os.path.exists(b_:=f'_tmp/best/{f[:-5]}.npy'): shutil.copy(b_,p); shutil.copy(b_[:-3]+'pkl',p+'.pkl'); open(q,'w').write('best'); continue      # the chosen take
        if os.path.exists(q) and open(q).read()==h: continue
        tcx={} if tc else None; y,lead=sg.sing(s,BPM,v,r,tr=tr,trace=tcx,**o); np.save(p,y); pickle.dump(dict(beat=b,lead=lead,trace=None if tcx is None else dict(on=tcx['on'],F=tcx['F'],tm=tcx['tm'],E=tcx['E'])),open(p+'.pkl','wb')); open(q,'w').write(h)
