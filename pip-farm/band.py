"""The band: real recorded instruments (CC0) playing an arrangement written against song.py. Every sample is tuned by measuring it."""
import numpy as np,glob,re,os,pickle,soundfile as sf
from scipy.signal import resample
import song; from song import Q,T0,VB,FIN,OUT,END
SR=48000; V='inst/vcsl/'; O='inst/vsco/'; ID=V+'Idiophones/Struck Idiophones/'; MB=V+'Membranophones/Struck Membranophones/'
NOTE=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def mid(s): m=re.match(r'([A-G])([#b]?)(-?\d)',s); return NOTE[m[1]]+{'#':1,'b':-1,'':0}[m[2]]+12*(int(m[3])+1)
DYN=dict(ppp=0,pp=1,p=2,soft=2,mp=3,med=4,medium=4,mf=4,f=5,loud=6,ff=6,fff=7)
SETS=dict(strum=(V+'Chordophones/Composite Chordophones/Strumstick/Finger/*Main*',1),xylo=(ID+'Xylophone/Medium Mallets/*',1),xyloh=(ID+'Xylophone/Hard Mallets/*',1),marimba=(ID+'Marimba/*',1),glock=(ID+'Glockenspiel/*',1),bass=(O+'Strings/Solo Contrabass/Pizz/*',1),pizz=(O+'Strings/Violin Section/Pizz/*',1),spic=(O+'Strings/Violin Section/Spic/*',1),vspic=(O+'Strings/Viola Section/spic/*',1),vpizz=(O+'Strings/Viola Section/pizz/*',1),cspic=(O+'Strings/Cello Section/spic/*',1),
 tpt=(O+'Brass/Trumpet/stac/*',1),tpts=(O+'Brass/Trumpet/susvib/*',1),tuba=(O+'Brass/Tuba/stac/*',1),tubas=(O+'Brass/Tuba/sus/*',1),tbn=(O+'Brass/Tenor Trombone/stac/*',1),tbns=(O+'Brass/Tenor Trombone/sus/*',1),clar=(O+'Woodwinds/Clarinet/stac/*',1),clars=(O+'Woodwinds/Clarinet/sus/*',1),bsn=(O+'Woodwinds/Bassoon/stac/*',1),flute=(O+'Woodwinds/Flute/stac/*',1),piano=(O+'Keys/Upright Nr1/*',0),harm=(V+'Aerophones/Free Aerophones/Harmonica-Hohner-Special20-C/Sustains/Normal/*',1))
DR=dict(kick=MB+'Bass Drum 2/bassdrum_hit_*',cajl=ID+'Cajon/Cajon_hit1_*',cajh=ID+'Cajon/Cajon_hit3_*',snare=MB+'Snare Drum, Modern 1/*HitSN*',sroll=MB+'Snare Drum, Modern 1/*rollSN*',clap=ID+'Claps/Clap_rr*',shk=ID+'Shaker, Small/Mid_ShakerHighFaster_Down*',shku=ID+'Shaker, Small/Mid_ShakerHighFaster_Up*',tamb=ID+'Tambourine 1/Tamb1_Hit*',tambr=ID+'Tambourine 1/Tamb1_Roll*',wood=ID+'Woodblock/wood_click*',cowb=ID+'Cowbells/Cowbell1_Normal*',claves=ID+'Claves/*Hit*',guiro=ID+'Guiro/Guiro_Med*',guiroh=ID+'Guiro/Guiro_Hit*',hatc=ID+'Hi-Hat Cymbal/HiHat_HitC*',hato=ID+'Hi-Hat Cymbal/HiHat_HitO*',crash=ID+'Suspended Cymbal 1/susCymb1_hit_[fm]*',bongh=MB+'Bongos/BongoH_Hit1*',bongl=MB+'Bongos/BongoL_Hit1*',tom=MB+'Tom 1/Mallet/*',slap=ID+'Slapstick/*',tri=ID+'Triangles/*Hit*',ratch=ID+'Ratchet/*')
def layer(f):
    b=os.path.basename(f)[:-4]; m=re.search(r'_v(?:l)?(\d)',b)
    if m: return int(m[1])
    for t in re.split(r'[_ ]',b.lower()):
        t=re.sub(r'\d+$','',t)
        if t in DYN: return DYN[t]
    return 4
def ld(f):
    y,sr=sf.read(f,always_2d=True,dtype='f4'); y=y[:,:2] if y.shape[1]>1 else np.repeat(y,2,1)
    e=abs(y).max(1); i=int(np.argmax(e>.06*e.max())); y=y[max(0,i-int(.003*sr)):]; y=y[:int(sr*5)]
    k=int(.002*sr); y[:k]*=np.linspace(0,1,k)[:,None]; return y,sr
def tune(y,sr,m):
    "cents the recording lies above note m"
    x=y.mean(1)[int(.03*sr):int(.55*sr)]; n=len(x)
    if n<2000: return 0.
    S=abs(np.fft.rfft(x*np.hanning(n),1<<18)); f=np.arange(len(S))*sr/(1<<18); f0=440*2**((m-69)/12); c=[];w=[]
    for h in(1,2,3):
        b=(f>f0*h*.965)&(f<f0*h*1.035)
        if b.any(): j=np.argmax(S[b]); c.append(1200*np.log2(f[b][j]/(f0*h))); w.append(S[b][j])
    c=np.array(c);w=np.array(w); return float(c[np.argmax(w)]) if len(c) else 0.
_I={};_N={}
def inst(k):
    if k in _I: return _I[k]
    g,o=SETS[k]; L=[]
    for f in sorted(glob.glob(glob.escape(os.path.dirname(g))+'/'+os.path.basename(g))):
        m=re.search(r'_([A-G]#?-?\d)(?=[_.])',f)
        if f.endswith('.wav') and m: L.append((mid(m[1])+12*o,layer(f),f))
    assert L,k; _I[k]=L; return L
_TU={}
def note(k,m,dur,vel,rng,rel=.09):
    L=inst(k); ns=sorted({x[0] for x in L},key=lambda a:(abs(a-m),a)); n0=ns[0]; c=[x for x in L if x[0]==n0]; ly=sorted({x[1] for x in c}); l=ly[min(len(ly)-1,int(vel*len(ly)))]; c=[x for x in c if x[1]==l]; f=c[int(rng.integers(len(c)))][2]
    key=(f,m)
    if key not in _N:
        y,sr=ld(f)
        if f not in _TU: _TU[f]=tune(y,sr,n0)
        t=np.clip(_TU[f],-60,60); r=2**((m-n0-t/100)/12); n=int(len(y)*SR/sr/r); _N[key]=resample(y,n,axis=0).astype('f4'); _N[key]/=max(np.sqrt((_N[key][:int(.25*SR)]**2).mean())*4,1e-6)   # same level for every key
    y=_N[key]; n=min(len(y),int((dur+rel*5)*SR)); y=y[:n].copy(); a=int(dur*SR)
    if n>a: y[a:]*=np.exp(-np.arange(n-a)/(rel*SR))[:,None]
    return y*(vel**1.4)
def drum(k,vel,rng,dur=2.5):
    if k not in _I: g=DR[k]; _I[k]=[(layer(f),f) for f in sorted(glob.glob(glob.escape(os.path.dirname(g))+'/'+os.path.basename(g))) if f.endswith('.wav')]; assert _I[k],k
    L=_I[k]; ly=sorted({x[0] for x in L}); l=ly[min(len(ly)-1,int(vel*len(ly)))]; c=[x for x in L if x[0]==l]; f=c[int(rng.integers(len(c)))][1]
    if f not in _N: y,sr=ld(f); y=resample(y,int(len(y)*SR/sr),axis=0) if sr!=SR else y; _N[f]=(y/abs(y).max()*.9).astype('f4')
    y=_N[f][:int(dur*SR)].copy(); k=min(len(y),int(.05*SR)); y[-k:]*=np.linspace(1,0,k)[:,None]; return y*(vel**1.3)
CH={'I':(0,4,7),'IV':(5,9,0),'V7':(7,11,2,5),'V':(7,11,2),'vi':(9,0,4),'ii':(2,5,9),'sus':(7,0,2,5),'I7':(0,4,7,10),'II7':(2,6,9,0),'iv':(5,8,0)}
class Band:
    def __init__(s,seed=1): s.T={}; s.r=np.random.default_rng(seed); s.n=int((END*4*Q+3)*SR)
    def put(s,tr,beat,y,g=1.,pan=0.,hum=.004):
        if tr not in s.T: s.T[tr]=np.zeros((s.n,2),'f4')
        i=int((beat*Q+s.r.normal(0,hum)+.02)*SR); i=max(i,0); j=min(i+len(y),s.n); a=(pan+1)*np.pi/4; s.T[tr][i:j]+=y[:j-i]*g*np.array([np.cos(a),np.sin(a)],'f4')*1.414
    def nt(s,k,beat,m,beats,vel=.6,pan=0.,tr=None,rel=.09,g=1.): s.put(tr or k,beat,note(k,m,beats*Q,float(np.clip(vel*(1+s.r.normal(0,.05)),.05,1)),s.r,rel),g,pan)
    def dr(s,k,beat,vel=.6,pan=0.,dur=2.5,tr=None,g=1.): s.put(tr or k,beat,drum(k,float(np.clip(vel*(1+s.r.normal(0,.06)),.05,1)),s.r,dur),g,pan,.003)
    def pc(s,ton,ch,lo,hi,mx=9): p=[(ton+x)%12 for x in CH[ch]]; return [m for m in range(lo,hi+1) if m%12 in p][:mx]
    def strum(s,b,ton,ch,vel=.55,up=False,dur=.9,pan=-.35,k='strum'):
        n=s.pc(ton,ch,55,74); n=n[-4:] if up else n[:5]; n=n[::-1] if up else n
        for i,m in enumerate(n): s.put(k,b+i*.026,note(k,m,dur*Q,vel*(1-.06*i),s.r,.06),1.,pan,.0015)
    def bassn(s,b,ton,ch,vel=.7,fifth=False,dur=.9,tuba=False):
        r=(ton+CH[ch][0])%12; m=28+(r-4)%12
        if fifth: r5=(ton+CH[ch][2 if ch!='sus' else 0])%12; m=28+(r5-4)%12
        s.nt('bass',b,m,dur,vel,0.); 
        if tuba: s.nt('tuba',b,m+12 if m<34 else m,.55,vel*.8,.12)
def arrange():
    B=Band(); G=67
    def ton(sec): return G+song.KEY[sec]
    # chord per half bar for the two sung lines
    LN=['I','I','IV','I','I','V7','I','I']
    def groove(b,t,chs,lvl=1.,drums=True,feat=None,strum=True,tuba=False,swing=0.):
        "one bar: two chords"
        a,c=chs; same=a==c
        B.bassn(b,t,a,.72*lvl,dur=.95,tuba=tuba); B.bassn(b+2,t,c,.66*lvl,fifth=same,dur=.95,tuba=tuba)
        if strum:
            for x,ch,v,u in((1,a,.62,0),(1.5,a,.36,1),(2.5,c,.30,1),(3,c,.62,0),(3.5,c,.38,1)): B.strum(b+x,t,ch,v*lvl,bool(u),.45)
            n=B.pc(t,a,52,66); B.put('strum',b,note('strum',n[0],.9*Q,.55*lvl,B.r),1.,-.35); n=B.pc(t,c,52,66); B.put('strum',b+2,note('strum',n[1 if same else 0],.9*Q,.5*lvl,B.r),1.,-.35)
        for x,ch in((1,a),(3,c)):
            for i,m in enumerate(B.pc(t,ch,60,73)[:4]): B.nt('piano',b+x,m,.35,.42*lvl,.38)
        if drums:
            B.dr('kick',b,.62*lvl); B.dr('kick',b+2,.55*lvl); B.dr('cajl',b,.6*lvl,g=.7); B.dr('cajl',b+2,.55*lvl,g=.7)
            for x in(1,3): B.dr('snare',b+x,.42*lvl); B.dr('clap',b+x,.55*lvl,.15)
            for i in range(8): B.dr('shk' if i%2==0 else 'shku',b+i*.5,(.55 if i%4==2 else .36)*lvl,.45)
    def mel(l,k,octv=12,vel=.42,pan=.25,upto=None,rel=.35,g=1.):
        from sing import parse
        t=l['start']
        for s in parse(l['sing']):
            if not s['rest'] and (upto is None or t-l['start']<upto): B.nt(k,t,int(s['p'][0])+l['key']+octv,min(s['len'],1.5),vel,pan,rel=rel,g=g)
            t+=s['len']
    L={l['id']:l for l in song.LINES}
    def fill(b,t,k='xylo',vel=.6,pan=-.2,octv=0,pat=((0,0),(.5,4),(1,7),(1.5,12))): [B.nt(k,b+x,t+n+octv,.5,vel,pan,rel=.2) for x,n in pat]
    def hit(b,t,big=1.):
        B.dr('crash',b,.75*big,-.2,3.); B.dr('kick',b,.95); B.dr('snare',b,.8)
        for m in(t,t+4,t+7): B.nt('tpt',b,m,.8,.72*big,.2); 
        for m in(t-12,t-5): B.nt('tbn',b,m,.8,.75*big,-.2)
        B.nt('tuba',b,t-24,.9,.8*big); B.nt('bass',b,28+(t-4)%12,1.2,.9)
    def build(b,t,n=6):
        for i in range(n*2): x=i/(n*2-1); B.nt('pizz',b+i*.5,t+[0,4,7,12][i%4],.4,.35+.4*x,-.3,rel=.12); B.nt('vpizz',b+i*.5,t-12+[0,7][i%2],.4,.35+.35*x,.3,rel=.12)
        for i in range(8): B.dr('snare',b+n-2+i*.25,.18+.45*i/8)
    # ---------- intro ----------
    t=ton('cow'); 
    for bar,chs in((1,('I','I')),(2,('IV','I')),(3,('V7','V7'))): groove(bar*4,t,chs,.8)
    for x,n,l in((4,4,1),(5,4,1),(6,2,1),(7,2,1),(8,0,1.6),(10,-3,.5),(10.5,0,.5),(11,2,1)): B.nt('harm',x,t+n,l*.95,.6,.1,rel=.05)
    fill(12,t+7,'xylo',.55,pat=((0,0),(.5,4),(1,7),(1.5,9))); [B.dr('wood',14+i*.5,.6) for i in range(4)]; B.dr('sroll',14,.4,dur=1.1); B.dr('crash',4,.6,-.2)
    # ---------- verses ----------
    for vi,(an,snd) in enumerate(song.ANIMALS):
        b=(T0+vi*VB)*4; t=ton(an); lv=.9+.02*vi; first=vi==0
        for i in range(4): groove(b+i*4,t,(LN[i*2],LN[i*2+1]),lv*(.95 if i<3 else .85),tuba=an in('cow','elephant'))
        B.dr('crash',b,.5,-.2); mel(L[an+'1'],'glock',12,.34); 
        if vi>=2: mel(L[an+'1'],'pizz' if vi%2==0 else 'flute',12 if vi%2 else 0,.36,-.3)
        fill(b+13.5,t,'xylo',.5,pat=((0,7),(.5,9),(1,12)))
        # break: three knocks alone, then the pick-up
        B.dr('hatc',b+19,.3,.2); B.nt('bass',b+19,28+(t+7-4)%12,.9,.6)
        # question: "and on that farm he had a ..."
        groove(b+20,t,('I','I'),.62,drums=False,strum=True); build(b+20,t,6); B.bassn(b+24,t,'IV',.6); B.strum(b+25,t,'IV',.45); hit(b+26,t,.9+.015*vi)
        for i in(7,8): groove(b+i*4,t,(LN[(i-5)*2],LN[(i-5)*2+1]),lv*1.02,tuba=an in('cow','elephant'))
        mel({**L[an+'2'],'sing':EIO_(an),'start':b+28},'glock',12,.36); fill(b+33.5,t,'xylo',.5,pat=((0,12),(.5,7),(1,4)))
        # the animal's own part
        for i,chs in enumerate((('I','I'),('I','I'),('I','vi'),('IV','sus'))): groove(b+36+i*4,t,chs,lv*.98,tuba=an in('cow','elephant'))
        q=b+36
        if an=='cow':
            for x in(0,1,4,5,9,11,14,15): B.dr('cowb',q+x,.5,.3); B.nt('tubas',q+x,t-24+(0 if x%2==0 else -5),.7,.65,.1)
        if an=='pig':
            for i,x in enumerate((0,.5,1,1.5,4,4.5,5,5.5,9,9.5,11,11.5,14,14.5,15,15.5)): B.nt('bsn',q+x,t-12+[0,-1,0,4][i%4],.4,.62,-.15); 
            for x in(2.5,3.5,6.5,7.5): B.dr('wood',q+x,.6,.3)
        if an=='sheep':
            for i in range(32): B.nt('pizz',q+i*.5,t+[0,4,7,12,7,4,7,4][i%8]+(0 if i<24 else 0),.4,.40,.3,rel=.12)
            for x in(0,4,8,12): B.dr('tri',q+x,.35,.4)
        if an=='frog':
            for i in range(32): B.nt('marimba',q+i*.5,t-12+[0,7,12,7,4,7,12,16][i%8],.4,.5,.25,rel=.2)
            for x in range(4): [B.dr('bongh' if i%3 else 'bongl',q+x*4+i*.5,.5,-.3) for i in range(8)]; B.dr('guiro',q+x*4+2,.5,.35,.5)
        if an=='cat':
            for i,x in enumerate((0,.5,1,2.5,3,4,4.5,5,6.5,7,8,9,10,11,12,12.5,13,13.5,14,14.5,15)): B.nt('clar',q+x,t+[7,9,10,12,10,9,7,6,5,4,3,4][i%12]-12,.4,.55,-.25)
            for x in range(16): B.dr('hatc',q+x+.5,.4,.3)
        if an=='lion':
            for x in range(4): [B.dr('tom',q+x*4+i,v) for i,v in((0,.8),(.5,.5),(1,.65),(2,.8),(2.5,.5),(3,.65),(3.5,.55))]
            for x in(0,1,4,5,9,11,14,15): [B.nt('tbn',q+x,t-12+n,.6,.7,-.2) for n in(0,7)]
        if an=='elephant':
            for x in(0,1,4,5,9,11,14,15): [B.nt('tpt',q+x,t+n,.55,.66,.2) for n in(0,4,7)]
            for x in range(4): [B.dr('snare',q+x*4+i*.5,.35+.25*(i%4==0)) for i in range(8)]
        B.dr('sroll',q+14,.45,dur=1.0); [B.dr('tom',q+14+i*.5,.5+.08*i) for i in range(4)]
    # ---------- finale ----------
    b=FIN*4; t=ton('finale'); B.dr('crash',b,.85,-.2,3.)
    def full(i,chs,lv=1.05): groove(b+i*4,t,chs,lv,tuba=True); [B.dr('tamb',b+i*4+x,.5,-.4) for x in(1,3)]; [B.nt('pizz',b+i*4+x*.5,B.pc(t,chs[x//4],t-3,t+9)[x%3],.4,.36,-.4,rel=.1) for x in range(8)]
    for i in range(4): full(i,(LN[i*2],LN[i*2+1]))
    mel(L['f1'],'glock',12,.42); mel(L['f1'],'tpts',0,.36,.2,rel=.08); fill(b+13.5,t,'xylo',.6,pat=((0,7),(.5,9),(1,12)))
    groove(b+16,t,('I','I'),.8); build(b+16,t,6); B.bassn(b+20,t,'IV',.7); B.strum(b+21,t,'IV',.5); hit(b+22,t,1.); full(6,('I','V7')); full(7,('I','I')); mel({**L['f2'],'sing':EIO_('x'),'start':b+24},'glock',12,.42)
    for i,chs in((8,('I','I')),(9,('I','I')),(10,('I','vi')),(11,('IV','sus'))): full(i,chs,1.02)
    # stop-time for the lion and the elephant
    for x in(0,2): hit(b+48+x,t,.95); 
    [B.dr('tom',b+51+i*.25,.6+.1*i) for i in range(4)]
    for i in range(4): full(13+i,(LN[i*2],LN[i*2+1]),1.12)
    mel(L['f5'],'glock',12,.45,upto=12); mel(L['f5'],'tpts',0,.42,.2,upto=12,rel=.08); B.dr('crash',b+52,.8,-.2,3.); e=b+64
    hit(e,t,1.); [B.nt('piano',e,m,6,.6,.2,rel=.3) for m in(t-12,t-5,t,t+4,t+7)]; [B.nt(k,e,t+n,6.5,.55,p,rel=.15) for k,n,p in(('tpts',0,.2),('tpts',4,.3),('tbns',-12,-.2),('tbns',-5,-.3),('tubas',-24,0))]; B.dr('sroll',e+4,.6,dur=2.0); [B.nt('glock',e+i*.5,t+[0,4,7,12,16,19,24][i%7],1.5,.4,.3,rel=.4) for i in range(12)]; hit(e+7,t,1.)
    # ---------- outro: shave and a haircut ... knock knock ----------
    o=OUT*4
    for x,n in((0,0),(1,-5),(1.5,-5),(2,-3),(3,-5)):
        for k,oc,v,p in(('strum',0,.8,-.3),('xylo',0,.7,.2),('piano',-12,.6,.3),('tuba',-24,.7,0),('clar',0,.5,-.1)): B.nt(k,o+x,t+n+oc,.6,v,p,rel=.12)
    for x in(5,6): hit(o+x,t if x==6 else t+7-12+12,.45) if x==6 else None
    for bar,chs in((2,('I','IV')),(3,('I','I'))):
        if bar==2: groove(o+8,t,chs,.7)
    for x,n in((8,16),(9,14),(10,12),(11,9),(12,7)): B.nt('glock',o+x,t+n,2,.4,.3,rel=.5)
    B.strum(o+12,t,'I',.7,dur=3.); B.nt('bass',o+12,28+(t-4)%12,3,.8); [B.nt('piano',o+12,m,3,.5,.2,rel=.4) for m in(t-12,t-5,t,t+4)]; [B.nt('glock',o+13+i*.25,t+[12,16,19,24][i%4],1,.3,.3,rel=.4) for i in range(4)]
    return B.T
def EIO_(k): return '.i.@B4:1 .I.@B4:1 .i.@A4:1 .I.@A4:1 .O.@G4:2.4'
if __name__=='__main__':
    import time; a=time.time(); T=arrange(); os.makedirs('_tmp/tr',exist_ok=True)
    for k,y in T.items(): np.save(f'_tmp/tr/{k}.npy',y)
    print(len(T),'tracks',round(time.time()-a),'s'); print({k:round(20*np.log10(max(np.sqrt((y[int(8*SR):int(60*SR)]**2).mean()),1e-9)),1) for k,y in T.items()})
