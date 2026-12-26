"""Shared timeline (seconds). 120 BPM: beat .5 s, bar 2 s. Everything in picture and sound reads from here."""
T=dict(intro=0,red=14,blue=30,green=46,orange=62,purple=78,pink=94,yellow=110,count=138,dance=150,outro=166); END=180
ORDER=list(T); DUR={k:(T[ORDER[i+1]] if i+1<len(ORDER) else END)-T[k] for i,k in enumerate(ORDER)}
ANI=dict(red='pig',blue='cow',green='frog',orange='lion',purple='sheep',pink='cat',yellow='elephant')
EGGT=dict(red=.5,blue=1.,green=1.5,orange=2.,purple=2.5,pink=3.,yellow=4.)      # intro landings
KN=[2.,2.5,3.]
# narrator: (scene, local time, key, gain)
V=[('intro',4.6,'look',1),('intro',8.05,'title',1.3),('intro',11.95,'go',1),
 ('red',.7,'c_red',1),('red',2.,'knock',1),('red',3.75,'who',1),('red',8.95,'a_pig',1),('red',12.35,'h_pig',1),
 ('blue',.7,'c_blue',1),('blue',2.,'knock',1),('blue',5.45,'back',1),('blue',8.95,'a_cow',1),('blue',12.45,'h_cow',1),
 ('green',.7,'c_green',1),('green',3.25,'where',1),('green',6.35,'who',1),('green',9.3,'a_frog',1),('green',12.35,'h_frog',1),
 ('orange',.7,'c_orange',1),('orange',2.,'knock',1),('orange',3.7,'who',1),('orange',5.0,'what',1),('orange',8.9,'a_lion',1),('orange',12.4,'h_lion',1),
 ('purple',1.25,'c_purple',.85),('purple',3.05,'sleep',.8),('purple',4.5,'knock',.55),('purple',8.95,'a_sheep',.9),('purple',12.5,'h_sheep',.9),
 ('pink',.7,'c_pink',1),('pink',2.5,'tail',1),('pink',8.95,'a_cat',1),('pink',12.45,'h_cat',1),
 ('yellow',.9,'c_yellow',1),('yellow',4.1,'mouse',1),('yellow',6.,'knock',.95),('yellow',7.75,'who',1),('yellow',15.55,'a_elephant',1),('yellow',18.5,'big',1),('yellow',20.3,'h_elephant',1),
 ('count',.2,'count',1),*[('count',2.+i,f'n{i+1}',1) for i in range(7)],('count',9.45,'friends',1),
 ('dance',.1,'dance',1.5),('outro',.25,'bye',1),('outro',7.1,'more',1)]
# sound effects: (scene, local time, name, gain, pan)
F=[]
def f(sc,t,n,g=.5,pan=0.): F.append((sc,t,n,g,pan))
px=dict(red=-.7,blue=-.5,green=-.25,orange=.25,purple=.5,pink=.7,yellow=.1)
for k,t in EGGT.items():
    if k!='yellow': f('intro',t,'plop',.55,px[k]); f('intro',t,'thud',.22,px[k])
f('intro',3.18,'fallw',.28,.1); f('intro',4.0,'tink',.5,.1); f('intro',1.12,'p_hi',.35); f('intro',2.62,'p_wow',.30); f('intro',5.95,'p_happy',.42); f('intro',6.75,'giggle',.34,.3); f('intro',7.25,'p_eek',.34); f('intro',8.0,'sparkle',.35); f('intro',13.55,'whoosh',.4)
def enter(sc): 
    for t in(.12,.52,.92): f(sc,t+.38,'step',.4,-.4)
def wob(sc,ts):
    for t,n,g in ts: f(sc,t,n,g,.25)
def pop(sc,t=8.,g=1.): f(sc,t,'pop',.7*g,.1); f(sc,t,'crack3',.45*g,.1); f(sc,t+.02,'sparkle',.42*g,0); f(sc,t+.7,'plop',.35*g,.2)
def end(sc,d): f(sc,d-.42,'whoosh',.36)
knock=lambda sc,ts,n='knock',g=.6:[f(sc,t,n,g,.1) for t in ts]
enter('red'); knock('red',KN); wob('red',[(5.15,'crack1',.34),(6.0,'crack2',.36),(7.0,'crack3',.40)]); f('red',5.6,'oinkm',.42,.25); f('red',4.75,'p_ask',.34,-.3); f('red',7.35,'p_wow',.28,-.3); pop('red'); f('red',10.25,'oink',.62,.2); f('red',11.35,'p_happy',.36,-.3); f('red',14.98,'oink1',.55,.2); f('red',15.42,'oink2',.55,.2); end('red',16)
enter('blue'); knock('blue',KN); knock('blue',(4.,4.5,5.),'knock2',.7); f('blue',4.08,'p_eek',.34,-.3); wob('blue',[(6.3,'crack1',.32),(7.1,'crack3',.40)]); f('blue',6.55,'moom',.40,.25); f('blue',7.5,'p_ask',.3,-.3); pop('blue'); f('blue',10.2,'moo',.62,.2); f('blue',10.35,'p_fall',.26,-.4); f('blue',14.98,'moo1',.55,.2); end('blue',16)
enter('green'); f('green',2.2,'boing',.42,0.); f('green',2.42,'p_eek',.28,-.2); f('green',3.02,'plop',.5,-.5); f('green',4.85,'p_wow',.32,-.2); f('green',5.3,'boing2',.42,0.); f('green',6.1,'plop',.5,.3); wob('green',[(6.12,'crack1',.32),(7.1,'crack3',.40)]); f('green',6.95,'croakm',.4,.25); pop('green'); f('green',8.05,'boing',.34,.2); f('green',9.15,'plop',.5,.2); f('green',10.55,'ribbit2',.60,.2); f('green',11.6,'p_happy',.34,-.3); f('green',14.98,'ribbit',.55,.2); f('green',15.45,'ribbit',.55,.2); end('green',16)
enter('orange'); knock('orange',KN); f('orange',4.45,'growl',.55,.2); f('orange',4.95,'p_scared',.30,-.3); wob('orange',[(5.6,'crack1',.32),(6.6,'crack2',.4),(7.4,'crack3',.45)]); f('orange',6.5,'roar',.80,.1); f('orange',6.75,'p_fall',.30,-.4); pop('orange'); f('orange',10.55,'rawr',.44,.2); f('orange',11.5,'p_giggle',.34,-.3); f('orange',14.98,'rawr1',.46,.2); f('orange',15.45,'rawr1',.46,.2); end('orange',16)
f('purple',.25,'snore',.30,.25); f('purple',2.95+.9,'snore',.0,.25); [f('purple',t,'step',.25,-.35) for t in(.6,1.1,1.6,2.1,2.6)]; [f('purple',t,'tap',.55,.1) for t in(4.5,5.,5.5)]; f('purple',2.55,'snore',.26,.25); f('purple',6.15,'whistle',.22,.2); wob('purple',[(6.6,'crack1',.24),(7.3,'crack2',.26)]); f('purple',6.4,'p_whisper',.3,-.3); pop('purple',8.,.6); f('purple',8.0,'sparkle',.4); f('purple',10.15,'pling',.32,.2); f('purple',10.4,'baa',.52,.2); f('purple',11.9,'p_happy',.26,-.3); f('purple',14.95,'baa2',.42,.2); end('purple',16)
enter('pink'); f('pink',2.0,'pip',.5,.2); f('pink',2.05,'crack1',.25,.2); f('pink',4.55,'p_giggle',.36,-.2); f('pink',5.4,'p_giggle',.34,-.2); f('pink',6.25,'p_ask',.36,-.2); f('pink',6.8,'sneeze',.5,-.15); wob('pink',[(7.27,'crack2',.38),(7.6,'crack3',.38)]); f('pink',7.2,'whoosh',.34,.2); pop('pink'); f('pink',10.25,'meow',.55,.2); f('pink',11.35,'p_happy',.34,-.3); f('pink',14.98,'meow1',.5,.2); f('pink',15.48,'meow1',.5,.2); end('pink',16)
y='yellow'; [f(y,t,'step',.35,-.4) for t in(.5,.9,1.3)]; f(y,3.0,'pip',.4,.1); f(y,3.25,'p_wow',.32,-.2); f(y,5.3,'p_ask',.32,-.2); knock(y,(6.,6.5,7.),'tink',.55); f(y,8.7,'cricket',.20,.3); f(y,9.6,'rumble',.75,0); f(y,10.2,'p_scared',.30,-.3); [f(y,t,'crack1',.3,.1) for t in(10.1,10.8)]; f(y,11.35,'crack3',.45,.1); f(y,12.,'boom',.95,0); f(y,12.,'pop',.6,0); f(y,12.02,'crack3',.5,.1); f(y,12.1,'risew',.34,-.1); f(y,12.9,'thud',.9,.1); f(y,12.9,'boom',.55,0); f(y,13.35,'trumpet2',.62,.1); f(y,16.95,'fallw',.36,0); f(y,17.78,'boing2',.42,0); f(y,17.76,'plop',.5,0); f(y,19.45,'p_happy',.40,0)
for t in(20,21,22,23,24,25,26,27): f(y,t,'thud',.42,.1)
f(y,22.98,'trumpet1',.44,.1); f(y,26.98,'trumpet1',.44,.1); f(y,27.45,'trumpet1',.40,.1); end(y,28)
for i,n in enumerate(('oink1','moo1','ribbit','rawr1','baa2','meow1','trumpet1')): f('count',2.32+i,n,.30,(-.7,-.45,-.2,.2,.45,.7,0)[i])
f('count',10.55,'giggle',.35); f('count',10.6,'p_song',.36); [f('count',9.5+.25*i,'clap',.35,(-1)**i*.4) for i in range(8)]; end('count',12)
D='dance'; f(D,2.98,'oink1',.5,-.6); f(D,3.42,'oink2',.5,-.6); f(D,6.98,'moo1',.52,-.4); f(D,10.98,'ribbit',.5,-.2); f(D,11.45,'ribbit',.5,-.2); f(D,8.98,'rawr1',.42,.3); f(D,4.98,'meow1',.42,.6); f(D,12.98,'baa2',.36,.4); f(D,14.9,'trumpet2',.44,0); f(D,1.4,'p_song',.34); [f(D,t,'p_hi',.28) for t in(5.9,9.9,13.9)]; end(D,16)
o='outro'; f(o,2.4,'p_happy',.4); f(o,3.0,'oink2',.24,-.5); f(o,3.3,'ribbit',.24,-.2); f(o,3.6,'meow1',.24,.5); f(o,4.55,'whoosh2',.32); f(o,5.55,'fallw',.34,.1); f(o,6.35,'plop',.6,.2); f(o,6.35,'thud',.3,.2); f(o,6.5,'p_wow',.36,-.2); f(o,8.75,'p_ask',.36,-.2); f(o,9.4,'crack1',.34,.2); f(o,10.1,'crack2',.38,.2); f(o,10.5,'sparkle',.45,.2); f(o,11.2,'p_eek',.34,-.1); f(o,11.55,'whoosh2',.36); f(o,12.35,'pop',.5)
def scene(t):
    k=[x for x in ORDER if T[x]<=t+1e-9][-1]; return k,t-T[k]
