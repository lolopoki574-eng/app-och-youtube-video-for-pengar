"""The score. 120 beats per minute and 24 frames per second, so one beat is exactly 12 frames. Everything else (voices, band, picture) reads its times from here."""
BPM=120; Q=60/BPM; BAR=4*Q; FPS=24
# word -> syllables as onset.vowel.coda (Kokoro's phonetic letters; ` = short, unreleased)
W=dict(old=['.ˈO.ld`'],macdonald=['m.ˌæ.k`','d.ˈɑ.n','.ə.ld`'],had=['h.ˈæ.d'],a=['.ˈʌ.'],farm=['f.ˈɑː.ɹm'],E=['.ˈi.'],I=['.ˈI.'],O=['.ˈO.'],on=['.ˈɔ.n'],that=['ð.ˈæ.t'],he=['h.ˈi.'],some=['s.ˈʌ.m'],an=['.ˈæ.n'],
 cow=['k.ˈW.'],pig=['p.ˈɪ.ɡ'],sheep=['ʃ.ˈi.p'],frog=['fɹ.ˈɑ.ɡ'],cat=['k.ˈæ.t'],lion=['l.ˈI.','j`.ə.n'],elephant=['.ˈɛ.','l.ə.','f.ə.nt'],friends=['fɹ.ˈɛ.ndz'],
 moo=['m.ˈu.'],oink=['.ˈY.ŋk'],baa=['b.ˈɑː.'],ribbit=['ɹ.ˈɪ.','b.ɪ.t'],meow=['mj.ˈW.'],roar=['ɹ.ˈɔɹ.'],toot=['t.ˈu.t'],here=['h.ˈɪɹ.'],there=['ð.ˈɛɹ.'],everywhere=['.ˈɛ.v`','ɹ.i.','w.ˌɛɹ.'])
W['with']=['w.ɪ.']; W['and']=['.ˈæ.nd`']
ANIMALS=[('cow','moo'),('pig','oink'),('sheep','baa'),('frog','ribbit'),('cat','meow'),('lion','roar'),('elephant','toot')]
KEY=dict(cow=-2,pig=-2,sheep=-2,frog=0,cat=0,lion=0,elephant=0,finale=1)
VB=13; T0=4; FIN=T0+7*VB; OUT=FIN+18; END=OUT+4      # bars
def line(words,start):
    "words: 'word@note(/note..):beats' in the key of G. Returns the singer's string and the words with their beats"
    s='';ws=[];t=start; link=''
    for x in words.split():
        a,l=x.rsplit(':',1)
        if a=='-': s+=f'-:{l} '; t+=float(l); continue
        w,n=a.split('@'); y=W[w.lower() if w.lower() in W else w]; n=n.split('/'); L=[float(v) for v in l.split('+')]
        if len(L)<len(y): L=[L[0]/len(y)]*len(y)
        if len(n)<len(y): n=n+[n[-1]]*(len(y)-len(n))
        if w=='a' or (w=='an' and sum(L)<.9): y=['.ə.']        # a full vowel here was heard as 'had it up for fun'
        if link: y=[link+y[0]]+y[1:]                            # 'an oink' is sung 'a noink', 'with a' is sung 'wi tha'
        lk0,link=link,dict(an='n',with_='ð').get('with_' if w=='with' else w,'')
        ws.append(dict(w=w,t=t*Q,len=sum(L)*Q,syl=[(y[i],t*Q+sum(L[:i])*Q,L[i]*Q) for i in range(len(y))]))
        for i,v in enumerate(y): s+=f"{'_' if i==0 and not lk0 else ''}{v}@{n[i]}:{L[i]:g} "
        t+=sum(L)
    return s,ws
def an(w): return 'an' if w[0] in'aeio' else 'a'
OLD='old@G4:1 macdonald@G4/G4/D4:1+1+1 had@E4:1 a@E4:1 farm@D4:2 '
EIO='E@B4:1 I@B4:1 E@A4:1 I@A4:1 O@G4:%g'
LINES=[]    # dict(id, sec, key, start beat, words, who)
def add(id,sec,start,words,who='lead',text=None): s,ws=line(words,start); LINES.append(dict(id=id,sec=sec,key=KEY[sec],start=start,sing=s,words=ws,who=who,text=text or ' '.join(x['w'] for x in ws)))
SONG=[('lead',0)]
for i,(an_,snd) in enumerate(ANIMALS):
    b=(T0+i*VB)*4; k=an_; A=an(an_); S=an(snd); name={'lion':'lion@D4:1+.68','elephant':'elephant@D4:.5+.5+.68'}.get(an_,an_+'@D4:1.68')+' -:.32'      # a breath, or 'cow E' turns into 'cow-weed'
    add(f'{k}1',k,b,OLD+EIO%2.6); add(f'{k}2',k,b+19,f'and@D4:1 on@G4:1 that@G4:1 farm@G4:1 he@D4:1 had@E4:1 {A}@E4:1 {name} '+EIO%2.4)
    add(f'{k}3',k,b+35,f'with@D4:.5 {S}@D4:.5 {snd}@G4:1 {snd}@G4:1 here@G4:1 and@D4:.5 {S}@D4:.5 {snd}@G4:1 {snd}@G4:1 there@G4:1.5')
    add(f'{k}4',k,b+44,f'here@G4:.5 {S}@G4:.5 {snd}@G4:1 there@G4:.5 {S}@G4:.5 {snd}@G4:1 everywhere@G4:.5+.5+.5 {S}@G4:.5 {snd}@G4:1 {snd}@G4:1')
b=FIN*4
add('f1','finale',b,OLD+EIO%2.6,'all'); add('f2','finale',b+15,'and@D4:1 on@G4:1 that@G4:1 farm@G4:1 he@D4:1 had@E4:1 some@E4:1 friends@D4:2 '+EIO%2.4,'all')
add('f3','finale',b+31,'with@D4:.5 a@D4:.5 moo@G4:1 moo@G4:1 here@G4:1 and@D4:.5 an@D4:.5 oink@G4:1 oink@G4:1 there@G4:1.5'); add('f4','finale',b+40,'here@G4:.5 a@G4:.5 baa@G4:1 there@G4:.5 a@G4:.5 ribbit@G4:1 everywhere@G4:.5+.5+.5 a@G4:.5 meow@G4:1 meow@G4:1')
add('f5','finale',b+52,OLD+'E@B4:1 I@B4:1 E@A4:1 I@A4:1 O@G4:7','all')
SPEECH=[('hi',.0*4+1.5,'Hello, friends!'),('come',1*4+1.,'Welcome to my farm!'),('sing',2*4+2.,"Let's sing!"),('bye',OUT*4+8.,'Bye bye, friends!')]
if __name__=='__main__':
    print('bars',END,'sec',END*BAR,'frames',int(END*BAR*FPS)); [print(l['id'],l['start'],l['key'],l['text']) for l in LINES[:4]+LINES[-5:]]
