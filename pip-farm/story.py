"""What happens when, in beats. The mixer places the sound effects from here and the director places the pictures from the same list."""
import song; from song import T0,VB,FIN,OUT,END,Q
V={a:(T0+i*VB)*4 for i,(a,_) in enumerate(song.ANIMALS)}          # first beat of every verse
F=FIN*4; O=OUT*4; KN=(16,17,18); HIT=26
SFX=[]      # (beat, sound, gain dB, pan, speed)
def fx(b,k,g=0.,pan=0.,sp=1.): SFX.append((b,k,g,pan,sp))
# opening
fx(.0,'whoosh',-14,-.4); fx(1.0,'pop',-6); fx(1.05,'p_hi',-12,.2,1.05); fx(4.6,'whistle',-19,.2); fx(7.4,'fallw',-15,.1,1.2); fx(8.6,'boing2',-9); fx(9.4,'p_giggle',-13,.2); fx(13.2,'sparkle',-15)
# three knocks, each on the thing somebody is hiding in
K=dict(cow='knock',pig='knock',sheep='squeak',frog='drip',cat='rustle',lion='knockhi',elephant='knock')
for a,b in V.items():
    fx(b-.50,'whoosh',-17,-.3,1.1); fx(b+.12,'bubble',-19,.25,1.4)            # the bubbles that wipe in the verse
    for i,k in enumerate(KN): fx(b+k,K[a],-1.5 if K[a][:5]=='knock' else -4,-.12,(1.,1.03,.98)[i])
    fx(b+15.4,'whoosh',-20,.3); fx(b+24.8,'risew',-19,0,.95); fx(b+HIT+.05,'sparkle',-16,.2)
b=V['cow']; fx(b+18.9,'moom',-22,.1,1.1); fx(b+25.8,'whoosh2',-9); fx(b+26.0,'thud',-3); fx(b+26.15,'thud',-6,.4); fx(b+27.05,'moo1',-9,.1)
b=V['pig']; fx(b+20.5,'bubble',-9,.1); fx(b+22.5,'bubble',-7,.15,1.15); fx(b+24.3,'bubble',-6,.1,1.3); fx(b+25.95,'splash',-3,.05); fx(b+27.1,'oink1',-8,.1); fx(b+27.5,'oink2',-8,.1); fx(b+48,'splash',-10,-.2,1.3); fx(b+51.4,'splash',-9,.2,1.2)
b=V['sheep']; fx(b+20.5,'shaker',-6,.1); fx(b+22.5,'shaker',-5,.1,1.1); fx(b+24.5,'shaker',-4,.1,1.2); fx(b+25.95,'pop',0,.05,.8); fx(b+25.9,'boing',-8,.05); fx(b+27.1,'baa1',-10,.1)
b=V['frog']; fx(b+20.5,'bubble',-10,.2,1.2); fx(b+22.5,'bubble',-9,.2,1.3); fx(b+25.7,'splash',-8,.2,1.5); fx(b+25.8,'boing3',-8,.1); fx(b+26.6,'plop',-6,.1); fx(b+27.1,'ribbit',-6,.1); fx(b+27.5,'ribbit',-7,.1,1.08); [fx(b+x,'boing2',-17,p,1.15) for x,p in((45,-.4),(47,.4),(50,0),(51,0))]
b=V['cat']; fx(b+21,'rustle',-7,.2); fx(b+23,'rustle',-6,.2,1.1); fx(b+25.7,'rustle',-1,.1,.8); fx(b+25.8,'whoosh2',-9,.1); fx(b+27.1,'meow1',-8,.1)
b=V['lion']; fx(b+21,'rustle',-9,.2,1.2); fx(b+23.4,'growl',-19,.1,1.1); fx(b+25.8,'whoosh2',-9); fx(b+27.0,'rawr1',-6,.05); fx(b+51.2,'roar',-13,.0)
b=V['elephant']; [fx(b+x,'boom',-2,.1,s) for x,s in((20,1.),(22,1.06),(24,1.12))]; fx(b+22.6,'boing2',-12,.1,.8); fx(b+25.8,'whoosh2',-7); fx(b+26.0,'thud',0); fx(b+26.15,'boom',-2,.3,.9); fx(b+27.0,'trumpet1',-9,.1); fx(b+51.5,'splash',-7,0,1.)
for a,b in V.items():                                                        # little sounds for everybody who pops up
    if a!='frog': [fx(b+x,'whoosh2',-21,p,1.25) for x,p in((44.5,-.45),(46.5,.45))]
    n=dict(sheep=6,elephant=4).get(a,5); [fx(b+48.12+i*(.42 if n<6 else .34),'pop',-14,(-.35,.35,-.2,.2,0,.1)[i],1.+.09*i) for i in range(n)]
# party
fx(F-.6,'whoosh2',-13); fx(F+.12,'bubble',-19,.25,1.4); fx(F+14,'sparkle',-17); fx(F+22,'pop',-6,-.3); fx(F+22.1,'pop',-7,.3,1.2); fx(F+48.0,'rawr1',-5,.2); fx(F+50.0,'trumpet1',-5,-.2); fx(F+64,'pop',-3,-.4,.9); fx(F+64.1,'pop',-4,.4,1.1); fx(F+64.2,'sparkle',-10); fx(F+66,'whistle',-18,.3); fx(F+67.5,'pop',-8,.5,1.3); fx(F+68.6,'pop',-8,-.5,1.1); fx(F+71,'thud',-6)
[fx(F+44.12+i*.38,'pop',-14,(0,-.25,.25,-.4,.4)[i],1.+.09*i) for i in range(5)]; [fx(O+k+.06,'pop',-12,p,1.+.08*i) for i,(k,p) in enumerate(((0.,-.4),(1.,.4),(1.5,-.2),(2.,.2),(3.,0.)))]
fx(O+5,'glass',0); fx(O+6,'glass',0,0,1.03); fx(O+7.0,'p_giggle',-12,.1); fx(O+11.2,'giggle',-17,-.2); fx(O+13.6,'fallw',-20); fx(O+14.6,'pop',-9)
SFX.sort()
