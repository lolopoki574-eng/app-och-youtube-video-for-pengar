"""Original score. Mini MIDI writer -> FluidSynth (FluidR3_GM, MIT licence) stems. 120 BPM; times in beats, 1 beat = .5 s."""
import struct,subprocess,sys,os,numpy as np,random; from tl import T,DUR,END
from paths import ROOT as R
os.makedirs(R+'/mus',exist_ok=True); TPQ=480; rnd=random.Random(7)
N={n:i for i,n in enumerate(['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B'])}
def p(s):  # 'E5' -> midi
    o=int(s[-1]); return 12*(o+1)+N[s[:-1]]
CH={'':(0,4,7),'m':(0,3,7),'7':(0,4,7,10),'dim':(0,3,6),'sus':(0,5,7),'6':(0,4,7,9),'aug':(0,4,8)}
class Stem:
    def __init__(s,name): s.name=name; s.ev=[]; s.ch={}; s.n=0
    def inst(s,prog,vol=100,pan=64,rev=30):
        k=(prog,vol,pan)
        if k in s.ch: return s.ch[k]
        c=s.n+(1 if s.n>=9 else 0); s.n+=1; assert c<16,(s.name,'channels'); s.ch[k]=c
        for b in (bytes([0xC0|c,prog]),bytes([0xB0|c,7,vol]),bytes([0xB0|c,10,pan]),bytes([0xB0|c,91,rev]),bytes([0xB0|c,93,0])): s.ev.append((0,0,b))
        return c
    def note(s,c,t,d,n,v):
        h=rnd.randint(-5,5); a=max(0,int(t*TPQ)+h); b=max(a+20,int((t+d)*TPQ)+h); v=max(1,min(127,int(v+rnd.randint(-5,5)))); s.ev.append((a,2,bytes([0x90|c,n,v]))); s.ev.append((b,1,bytes([0x80|c,n,0])))
    def save(s):
        d=b'\x00\xff\x51\x03'+struct.pack('>I',500000)[1:]; t=0
        def vl(n):
            o=[n&127]; n>>=7
            while n: o.insert(0,(n&127)|128); n>>=7
            return bytes(o)
        for k,_,b in sorted(s.ev,key=lambda e:(e[0],e[1])): d+=vl(k-t)+b; t=k
        d+=vl(max(0,int(END*2*TPQ)-t))+b'\xff\x2f\x00'; f=f'{R}/mus/{s.name}'; open(f+'.mid','wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,TPQ)+b'MTrk'+struct.pack('>I',len(d))+d)
        subprocess.run(['fluidsynth','-ni','-r','48000','-g','0.55','-o','synth.reverb.room-size=0.45','-o','synth.reverb.level=0.35','-F',f+'.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',f+'.mid'],check=True,capture_output=True)
lead,harm,bass,perc,low=[Stem(x) for x in('lead','harm','bass','perc','low')]
KICK,SNARE,CLAP,HH,OH,CRASH,RIDE,TAMB,COW,SHAK,TRI,WBH,WBL,BONH,BONL,CONH,CONL,SPL=36,38,39,42,46,49,51,54,56,82,81,76,77,60,61,63,64,55
def dr(t,n,v): perc.ev.append((max(0,int(t*TPQ)+rnd.randint(-3,3)),2,bytes([0x99,n,int(min(127,v))]))); perc.ev.append((int((t+.2)*TPQ),1,bytes([0x89,n,0])))
def chord(root,q='',lo=52):
    r=N[root]; ns=[(r+i)%12 for i in CH[q]]; out=[]; n=lo
    while len(out)<len(ns):
        if n%12 in ns and n%12 not in [o%12 for o in out]: out.append(n)
        n+=1
    return sorted(out)
def tr(n,k): return n+k
# ---- the hook (original): two-bar phrases. (beat, dur, note)
A=[(0,.5,'G4'),(.5,.5,'G4'),(1,.5,'C5'),(1.5,.5,'C5'),(2,.5,'D5'),(2.5,.5,'C5'),(3,1,'E5'),(4,.5,'D5'),(4.5,.5,'C5'),(5,.5,'A4'),(5.5,.5,'G4')]      # leaves beats 6-7 for the animal!
B=[(0,.5,'E5'),(.5,.5,'E5'),(1,.5,'F5'),(1.5,.5,'E5'),(2,.5,'D5'),(2.5,.5,'C5'),(3,1,'A4'),(4,.5,'B4'),(4.5,.5,'C5'),(5,1,'D5')]
Cc=[(0,.5,'G4'),(.5,.5,'G4'),(1,.5,'C5'),(1.5,.5,'C5'),(2,.5,'D5'),(2.5,.5,'E5'),(3,1,'F5'),(4,.5,'E5'),(4.5,.5,'D5'),(5,.5,'B4'),(5.5,.75,'C5')]
CA=[('C','',0,2),('F','',2,2),('C','',4,1),('G','',5,1),('C','',6,2)]; CB=[('F','',0,2),('A','m',2,2),('G','',4,4)]; CC_=[('C','',0,2),('F','',2,2),('G','7',4,1.5),('C','',5.5,2.5)]
def hook(t,k,ph,ins,v=92,oct_=0,band=True,harmo=None,drums='full',lo=52):
    for c,dv,o in ins:
        for b,d,n in ph: lead.note(c,t+b,d*.9,p(n)+k+o,v+dv)
    for (rt,q,b,d) in {id(A):CA,id(B):CB,id(Cc):CC_}[id(ph)]:
        ns=[n+k for n in chord(rt,q,lo)]
        if harmo:
            for c,style,hv in harmo:
                if style=='off':
                    x=b
                    while x<b+d-.01:
                        for n in ns: harm.note(c,x+.5,.32,n,hv)
                        x+=1
                elif style=='strum':
                    x=b
                    while x<b+d-.01:
                        for j,n in enumerate(ns+[ns[0]+12]): harm.note(c,x+.012*j,.42,n,hv+6); harm.note(c,x+.5+.010*(3-j),.28,n,hv-10)
                        x+=1
                elif style=='pad':
                    for n in ns: harm.note(c,b,d,n,hv)
                elif style=='arp':
                    x=b;j=0;a=ns+[ns[0]+12,ns[-1],ns[1]]
                    while x<b+d-.01: harm.note(c,x,.45,a[j%len(a)],hv); x+=.5; j+=1
        if band:
            r=N[rt]+k; r=36+(r%12); r=r if r<46 else r-12; x=b
            while x<b+d-.01: bass.note(BS,x,.42,r if int(round((x-b)))%2==0 else r+7 if r+7<50 else r-5,92); x+=1
    if drums=='full':
        for i in range(8):
            dr(t+i,KICK if i%2==0 else SNARE,84 if i%2==0 else 66)
            if i%2: dr(t+i,CLAP,86)
            dr(t+i+.5,HH,48); dr(t+i,SHAK,46); dr(t+i+.5,SHAK,40)
        dr(t+6.5,TAMB,60); dr(t+7,TAMB,66)
BS=bass.inst(32,104,64,10); TUBA=bass.inst(58,104,64,18); UB=bass.inst(33,92,64,8)
glock=lead.inst(9,92,72,45); xyl=lead.inst(13,96,52,30); fl=lead.inst(73,84,80,40); mb=lead.inst(10,104,64,60); whis=lead.inst(78,70,60,40); clar=lead.inst(71,88,48,35); tpt=lead.inst(56,84,58,35); fid=lead.inst(110,80,76,35); cel=lead.inst(8,100,70,55); mar=lead.inst(12,104,50,30); vib=lead.inst(11,90,70,45); steel=lead.inst(114,84,72,35)
pizz=harm.inst(45,104,56,35); gtr=harm.inst(24,92,76,25); acc=harm.inst(21,70,50,30); strs=harm.inst(48,72,64,50); trem=harm.inst(44,84,64,45); harp=harm.inst(46,98,70,50); banjo=harm.inst(105,80,84,20); uk=harm.inst(25,84,46,25); brs=harm.inst(61,86,60,35); koto=harm.inst(107,84,80,30); kal=harm.inst(108,104,46,30); pad=harm.inst(89,60,64,50)
timp=low.inst(47,112,64,35); cb=low.inst(43,96,64,30); ohit=low.inst(55,96,64,35)
def bt(sc,s): return (T[sc]+s)*2
def roll(t,d,v0,v1,note=SNARE,step=.125):
    n=int(d/step)
    for i in range(n): dr(t+i*step,note,v0+(v1-v0)*i/n)
def tim(t,d,n,v0,v1):
    k=int(d/.125)
    for i in range(k): low.note(timp,t+i*.125,.14,n,v0+(v1-v0)*i/k)
def stab(t,rt,q,k,d=.6,v=100,ins=(('b',0),)):
    for n in chord(rt,q,55): harm.note(brs,t,d,n+k,v); harm.note(pizz,t,.4,n+k,v-10)
def fill(t):  # last beat before a transition
    for i,n in enumerate((SNARE,SNARE,45,43)): dr(t+i*.25,n,62+9*i)
def vamp(t,k,bars,c,v=66,pat=0,ch=(('C',''),('F',''))):
    for b in range(bars):
        rt,q=ch[b%len(ch)]; ns=[n+k for n in chord(rt,q,55)]; r=36+((N[rt]+k)%12); r=r if r<46 else r-12
        for i in range(4):
            bass.note(BS,t+b*4+i,.35,r if i%2==0 else r+7 if r+7<50 else r-5,70)
            for n in ns: harm.note(c,t+b*4+i+.5,.25,n,v)
        dr(t+b*4+1,WBH,44); dr(t+b*4+3,WBH,44); dr(t+b*4+3.5,WBL,38); [dr(t+b*4+i*.5,SHAK,30+8*(i%2)) for i in range(8)]
def echo_(t,k,c,v=70):  # small quotation of the hook under the colour line
    for b,d,n in((0,.5,'G4'),(.5,.5,'G4'),(1,.5,'C5'),(1.5,.5,'C5'),(2,.5,'D5'),(2.5,.5,'C5'),(3,.8,'E5')): lead.note(c,t+b,d*.8,p(n)+k,v)
def tension(t,k,beats,v=1.,minor=True,snare=True):
    for i,(rt,q) in enumerate((('A','m'),('F',''),('D','m'),('G','7'))[:max(1,int(beats/2))]):
        for n in chord(rt,q,57): harm.note(trem,t+i*2,2,n+k,int((54+10*i)*v))
        low.note(cb,t+i*2,.8,36+((N[rt]+k)%12)-(12 if (N[rt]+k)%12>7 else 0),int((70+8*i)*v)); low.note(cb,t+i*2+1,.6,36+((N[rt]+k)%12)-(12 if (N[rt]+k)%12>7 else 0),int((62+8*i)*v))
    if snare: roll(t+beats-3.5,3.2,22,int(84*v)); tim(t+beats-3.5,3.2,43+k%5,30,int(92*v))
def reveal(t,k,v=1.):  # 4 bars... 8 beats: bright hit + space for the name and the animal
    dr(t,CRASH,int(104*v)); dr(t,KICK,int(110*v)); low.note(timp,t,1.2,36+(k%12 if k%12<8 else k%12-12),int(110*v)); stab(t,'C','',k,1.2,int(108*v)); stab(t+1.5,'F','',k,.3,int(86*v)); stab(t+2,'G','',k,.8,int(92*v)); stab(t+3,'C','6',k,.6,int(80*v))
    for i,n in enumerate(('C5','E5','G5','C6')): lead.note(glock,t+i*.25,.5,p(n)+k,int(92*v))
    for i in range(4,8):
        ns=[n+k for n in chord('C' if i<6 else 'F','',55)]
        for n in ns: harm.note(pizz,t+i+.5,.25,n,int(62*v))
        bass.note(BS,t+i,.35,36+(k%12 if k%12<8 else k%12-12)+(5 if i>=6 else 0),int(72*v)); dr(t+i+.5,SHAK,36)
def egg(sc,k,leadc,harmc,vc=None,tens=True):
    t=bt(sc,0); vamp(t,k,2,vc or pizz); echo_(t+4,k,leadc[0][0],64); 
    if tens: tension(t+8,k,8)
    reveal(t+16,k); hook(t+24,k,A,leadc,92,harmo=harmc); fill(t+30.9)
# ---- INTRO: seven eggs land on a rising scale
sc7=['C5','D5','E5','F5','G5','A5','B5']; ts=[.5,1,1.5,2,2.5,3,4]
for n,s in zip(sc7,ts):
    b=bt('intro',s); q=p(n); lead.note(glock,b,1.4,q+(12 if s==4 else 0),100 if s<4 else 78); 
    if s<4: lead.note(mar,b,.5,q-12,98); harm.note(pizz,b,.4,q-24,86); harm.note(pizz,b,.4,q-12,80); dr(b,KICK,58)
t0=bt('intro',4.5); vamp(t0,0,1,pizz,60); [dr(t0+4+i,WBH,46) for i in(0,1,2)]
for i,n in enumerate(('G4','A4','B4')): harm.note(pizz,t0+4+i,.4,p(n),72)
roll(bt('intro',7.25),1.4,30,78); t1=bt('intro',8); dr(t1,CRASH,104); L1=[(glock,-6,12),(xyl,0,0),(fl,-10,12),(tpt,-16,0)]; H1=[(gtr,'strum',62),(acc,'off',56),(strs,'pad',44)]
hook(t1,0,A,L1,94,harmo=H1); stab(t1+6,'G','7',0,.4,84); stab(t1+7,'G','7',0,.4,90); vamp(t1+8,0,1,uk,64,ch=(('C',''),)); fill(t1+11)
# ---- EGGS
egg('red',0,[(fid,-8,0),(xyl,-4,0),(glock,-14,12)],[(banjo,'arp',84),(gtr,'strum',56),(acc,'off',52)],banjo)
egg('blue',2,[(whis,0,0),(xyl,-8,0),(glock,-14,12)],[(gtr,'strum',66),(uk,'off',56)],gtr); [dr(bt('blue',12)+i,COW,40) for i in range(0,8,2)]
# green: bouncy marimba, breaks where the egg hops
t=bt('green',0); vamp(t,5,2,mar if False else pizz); echo_(t,5,mar,66); 
for i,n in enumerate(('C4','E4','G4','C5','E5','G5')): lead.note(mar,t+4.4+i*.14,.2,p(n)+5,80); lead.note(mar,t+10.6+i*.14,.2,p(n)+7,80)
[lead.note(clar,t+b,.35,p(n)+5,74) for b,n in((6.5,'G4'),(7,'F4'),(7.5,'E4'),(8,'D4'),(9,'C4'))]; roll(t+13,2.7,24,82); tim(t+13,2.7,43,30,92); [harm.note(trem,t+12.2,3.6,n+5,60) for n in chord('G','7',55)]
reveal(t+16,5); hook(t+24,5,A,[(steel,0,0),(mar,2,0),(glock,-14,12)],92,harmo=[(uk,'strum',60),(pizz,'off',58)]); [dr(t+24+i*.5,(BONH,BONL,BONL,BONH)[i%4],54) for i in range(12)]; fill(t+30.9)
# orange: savanna. Dark middle part, long silence-breaking roar
t=bt('orange',0); vamp(t,7,2,kal,86); [dr(t+i*.5,(CONL,CONH,CONH,CONL,CONH,CONH,CONL,CONH)[i%8],50) for i in range(16)]; echo_(t+4,7,fl,64)
for i,(rt,q) in enumerate((('E','m'),('E','m'),('C','m'),('D','dim'))): [harm.note(trem,t+8+i*2,2,n,58+9*i) for n in chord(rt,q,52)]; low.note(cb,t+8+i*2,1.7,(28,28,36,38)[i],86)
tim(t+11,4.6,40,30,112); roll(t+12.8,2.9,24,92); reveal(t+16,7); hook(t+24,7,A,[(fl,0,0),(kal if False else mar,0,0),(glock,-14,12)],92,harmo=[(kal,'arp',90),(gtr,'strum',56)]); [dr(t+24+i*.5,(CONL,CONH,CONH,CONL)[i%4],58) for i in range(12)]; fill(t+30.9)
# purple: lullaby, music box, no drums
t=bt('purple',0)
def lull(t,k,ch,v=66):
    for i,(rt,q) in enumerate(ch):
        a=[n+k for n in chord(rt,q,55)]; seq=[a[0]-12,a[0],a[1],a[2],a[1]+12 if len(a)>1 else a[1],a[2],a[1],a[0]]
        for j,n in enumerate(seq): harm.note(harp,t+i*4+j*.5,1.1,n,v-8*(j%2))
        [harm.note(strs,t+i*4,4,n,34) for n in a]; bass.note(UB,t+i*4,3.2,36+((N[rt]+k)%12) if (N[rt]+k)%12<9 else 24+((N[rt]+k)%12),54)
lull(t,0,(('C',''),('F',''),('A','m'),('G','')),62)
for b,d,n in((0,1,'E5'),(1,1,'G5'),(2,2,'E5'),(4,1,'F5'),(5,1,'A5'),(6,2,'F5'),(8,1,'E5'),(9,1,'C5'),(10,2,'E5'),(12,1,'D5'),(13,1,'B4'),(14,1.6,'D5')): lead.note(mb,t+b,d,p(n)+12,74); lead.note(cel,t+b,d,p(n),42)
harm.note(harp,t+15.6,.3,p('G4'),50); [harm.note(harp,t+15.0+i*.075,1.2,p(n),44+4*i) for i,n in enumerate(('C4','E4','G4','C5','E5','G5','C6','E6','G6','C7'))]; dr(t+16,TRI,60); lull(t+16,0,(('C',''),('F','')),64); [lead.note(mb,t+16+b,1.5,p(n)+12,74) for b,n in((0,'G5'),(1,'C6'),(2,'E6'),(4,'D6'),(6,'C6'))]
lull(t+24,0,(('C',''),('G','')),66); [lead.note(c,t+24+b,d*.95,p(n)+o,v) for b,d,n in A for c,o,v in((mb,24,80),(cel,12,56),(fl,12,40))]; [dr(t+24+i,SHAK,30) for i in range(8)]; [dr(t+24+i,TRI,34) for i in(1,3,5)]; roll(t+30.6,1.3,14,50,SPL if False else SHAK,.125)
# pink: sneaky cat
t=bt('pink',0)
for i,n in enumerate((36,38,40,41,43,45,43,41, 36,38,40,41,43,41,40,38)): bass.note(BS,t+i*.5*1.0+0 if False else t+i,.6,n+5-(12 if n+5>47 else 0),84)
for b in range(4):
    for i in(1,3): dr(t+b*4+i,HH,50); dr(t+b*4+i,CLAP,30); [harm.note(pizz,t+b*4+i,.25,n+5,66) for n in chord(('C','C','F','G')[b],('6','6','','7')[b],55)]
    dr(t+b*4+2.67,HH,34); dr(t+b*4+.0,KICK,44)
for b,d,n in((0,.5,'G4'),(.67,.3,'Ab4'),(1,.5,'A4'),(2,.5,'C5'),(2.67,.3,'A4'),(3,.7,'G4'),(4,.5,'E4'),(4.67,.3,'F4'),(5,.8,'F#4'),(6.67,.3,'E4'),(7,.7,'G4'),(8,.6,'A4'),(8.67,.3,'Ab4'),(9,.6,'A4'),(9.67,.3,'Ab4'),(10,.6,'A4'),(11,.8,'C5')): lead.note(clar,t+b,d*.85,p(n)+5,80)
roll(t+12.4,1.2,20,70); roll(t+14,1.8,30,84); tim(t+14,1.8,41,40,92); reveal(t+16,5); hook(t+24,5,A,[(clar,2,0),(vib,0,0),(glock,-14,12)],92,harmo=[(koto,'arp',80),(gtr,'strum',58)]); fill(t+30.9)
# yellow: tiny -> gigantic
t=bt('yellow',0)
for b in range(3):
    for i in range(4): harm.note(pizz,t+b*4+i+.5,.2,p(('G5','E5','G5','E5')[i])+3,48); bass.note(BS,t+b*4+i,.25,39 if i%2==0 else 34,50)
    dr(t+b*4+1,TRI,30); dr(t+b*4+3,TRI,30)
for b,d,n in A: lead.note(mb,t+4+b,d*.9,p(n)+27,70)
for b,n in((0,'G5'),(1,'E5'),(2,'C5'),(3,'G4')): lead.note(cel,t+b,.6,p(n)+15,60)
[lead.note(mb,t+12+i,.5,p('G5')+15,62) for i in range(3)]        # ... then nothing (comic silence 15.5-19 beats)
for i,(rt,q) in enumerate((('C','m'),('Ab',''),('F','m'),('G','7'))): [harm.note(trem,t+19.2+i*1.15,1.2,n+3-12*(i<2),40+18*i) for n in chord(rt,q,55)]
tim(t+19.2,4.6,39,24,122); roll(t+20.5,3.4,16,112); [low.note(cb,t+19.2+i*.5,.45,27+i//2,62+6*i) for i in range(9)]
t+=24; dr(t,CRASH,120); dr(t,57,112); dr(t,KICK,122); low.note(ohit,t,1.4,51,118); low.note(timp,t,1.4,39,122); [harm.note(brs,t,1.4,n+3,112) for n in chord('C','',50)+chord('C','',62)]; dr(t+1.8,KICK,118); low.note(timp,t+1.8,1.4,39,118); bass.note(TUBA,t+1.8,1.2,27,120)
[harm.note(strs,t+3,4,n+3,52) for n in chord('C','',55)]; [harm.note(strs,t+7,3,n+3,52) for n in chord('F','',55)]
for i in range(4): bass.note(TUBA,t+4+i*2,.6,(39,34,32,34)[i]-0,88)
[lead.note(whis,t+9.9+i*.25,.25,p(n)+3,52) for i,n in enumerate(('C6','B5','A5','G5','F5','E5','D5'))]
for i in range(4): bass.note(TUBA,t+12+i,.5,(39,34)[i%2],96); dr(t+12+i,KICK,80); [harm.note(brs,t+12+i+.5,.22,n+3,66) for n in chord('C','',55)]
fill(t+15); M=[(tpt,4,0),(clar,-6,0),(xyl,-8,12),(glock,-14,12)]
for j,ph in enumerate((A,Cc)):
    tt=t+16+j*8; hook(tt,3,ph,M,96,band=False,harmo=[(brs,'off',74),(acc,'off',56)]); 
    for i in range(8): bass.note(TUBA,tt+i,.6,((39,34) if (i//2)%2==0 else (32,34) if j==0 else (32,34))[i%2],100); dr(tt+i,41,58)
fill(t+30.9)
# ---- COUNT: one chord and one bell note per number, climbing the scale from the intro
t=bt('count',0); vamp(t,0,1,uk,62,ch=(('C',''),))
for i,(n,(rt,q)) in enumerate(zip(sc7,(('C',''),('D','m'),('E','m'),('F',''),('G',''),('A','m'),('G','7')))):
    b=t+4+i*2; lead.note(glock,b,1.6,p(n),104); lead.note(xyl,b,.5,p(n),96); lead.note(xyl,b+1,.3,p(n),62); [harm.note(pizz,b,.4,x,80) for x in chord(rt,q,55)]; [harm.note(gtr,b+.5+.012*j,.4,x,58) for j,x in enumerate(chord(rt,q,52))]; [harm.note(strs,b,2,x,40+3*i) for x in chord(rt,q,55)]; bass.note(BS,b,.8,36+N[rt] if N[rt]<8 else 24+N[rt],86); bass.note(BS,b+1,.5,36+N[rt] if N[rt]<8 else 24+N[rt],66); dr(b,KICK,74); dr(b+1,CLAP,62+4*i); [dr(b+j*.5,SHAK,40) for j in range(4)]
roll(t+16,1.9,30,90); b=t+18; dr(b,CRASH,110); lead.note(glock,b,2,p('C6'),108); hook(b-.0,0,[(0,.5,'C5'),(.5,.5,'E5'),(1,.5,'G5'),(1.5,1.5,'C6')] if False else A,[(tpt,0,0),(xyl,0,12)],0 if True else 92,harmo=None,band=False,drums=None) if False else None
for i,(rt,q) in enumerate((('C',''),('F',''),('G',''))): stab(b+i*2,rt,q,0,1.0,92); bass.note(BS,b+i*2,.8,(36,41,43)[i],92); dr(b+i*2,KICK,84); dr(b+i*2+1,SNARE,64); dr(b+i*2+1,CLAP,80); [dr(b+i*2+j*.5,SHAK,44) for j in range(4)]
for x,n in((0,'C5'),(.5,'E5'),(1,'G5'),(2,'A5'),(3,'C6'),(4,'B5'),(4.5,'A5'),(5,'G5')): lead.note(xyl,b+x,.45,p(n),88); lead.note(fl,b+x,.45,p(n),66)
fill(t+22.9)
# ---- DANCE: full chorus A B A C
t=bt('dance',0); dr(t,CRASH,112); Ld=[(tpt,-6,0),(xyl,0,0),(glock,-10,12),(fl,-12,12),(fid,-18,0)]; Hd=[(gtr,'strum',66),(acc,'off',62),(banjo,'arp',62),(strs,'pad',46)]
for j,ph in enumerate((A,B,A,Cc)): hook(t+j*8,0,ph,Ld,98,harmo=Hd); dr(t+j*8,CRASH if j in(0,2) else SPL,84)
for i in range(32): dr(t+i+.5,TAMB,42)
fill(t+30.9)
# ---- OUTRO
t=bt('outro',0); hook(t,0,A,[(mb,0,12),(glock,-16,12),(fl,-14,12)],84,harmo=[(harp,'arp',74),(strs,'pad',46)],drums=None); [dr(t+i,SHAK,34) for i in range(8)]
[harm.note(pizz,t+10+i,.3,p(n),60) for i,n in enumerate(('C4','G4'))]; dr(t+12.7,KICK,70)
for i in range(4): bass.note(BS,t+16+i*2,.4,36,60); harm.note(pizz,t+17+i*2,.3,p('Eb4'),54); harm.note(pizz,t+17+i*2,.3,p('G4'),54)
roll(t+20,2.2,14,70); [harm.note(trem,t+20,2.3,n,52) for n in chord('G','7',55)]; [lead.note(glock,t+21+i*.12,1,p(n),60+4*i) for i,n in enumerate(('G5','B5','D6','F6','G6'))]
[harm.note(pizz,t+22.4,.4,n,90) for n in chord('G','7',55)]; dr(t+22.4,SPL,80)
for b,n in((23.4,'G4'),(23.9,'A4'),(24.4,'B4'),(24.9,'C5')): lead.note(xyl,t+b,.4,p(n),90); harm.note(pizz,t+b,.3,p(n)-12,84)
[harm.note(pizz,t+24.9,.5,n,92) for n in chord('C','',48)]; bass.note(BS,t+24.9,.6,36,96); dr(t+24.9,KICK,88)
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex: list(ex.map(lambda s:s.save(),(lead,harm,bass,perc,low)))
    import soundfile as sf
    for s in(lead,harm,bass,perc,low): a,sr=sf.read(f'{R}/mus/{s.name}.wav'); print(s.name,'channels',s.n,'dur',round(len(a)/sr,1),'peak',round(float(np.abs(a).max()),2),'rms',round(float(np.sqrt((a**2).mean())),3))
