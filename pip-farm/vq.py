"""vowel quality of a sung line: for every syllable the dB between harmonics and the noise between them, and the deepest hole in the held part"""
import sys; sys.path.insert(0,'.'); import numpy as np,song
def vq(y,l,lead,tr,sr=48000):
    out=[]; y=np.asarray(y,'f8'); from sing import parse
    S=[s for s in parse(l['sing']) if not s['rest']]; X=[(w['w'],s,t,n) for w in l['words'] for s,t,n in w['syl']]
    e=np.sqrt(np.convolve(y**2,np.ones(720)/720,'same'))
    for k,(w,s,t,n) in enumerate(X):
        t0=lead+t-l['start']*song.Q; f=440*2**((S[k]['p'][0]+tr-69)/12); a,b=t0+.05,t0+max(.14,n-.13); R=[]
        for c in np.arange(a,b,.03):
            q=y[int((c-.025)*sr):int((c+.025)*sr)]; F=abs(np.fft.rfft(q*np.hanning(len(q)),1<<15))**2; fr=np.arange(len(F))*sr/(1<<15); best=-99
            for d in(-.4,-.2,0,.2,.4): g=f*2**(d/12); H=sum(F[(fr>g*(j-.12))&(fr<g*(j+.12))].sum() for j in range(1,9)); N=sum(F[(fr>g*(j+.38))&(fr<g*(j+.62))].sum() for j in range(1,9)); best=max(best,10*np.log10(H/max(N,1e-12)))
            R.append(best)
        v=e[int(a*sr):int(b*sr)]; hole=20*np.log10(v.min()/np.median(v)+1e-6) if len(v) else 0; out.append((w,s,round(float(np.median(R))),round(float(hole))))
    return out
def show(o): return f"klang {np.mean([x[2] for x in o]):4.1f} dB, sämsta hål {np.mean([min(x[3],0) for x in o]):5.1f} | "+' '.join(f"{x[0]}{x[2]}{'' if x[3]>-9 else '!'+str(x[3])}" for x in o)
if __name__=='__main__':
    import sing as sg,vocals; from singtest import hear
    L={l['id']:l for l in song.LINES}
    for v in sys.argv[2:]:
        for i in sys.argv[1].split(','):
            l=L[i]; voice,r,tr,rep,*mk=v.split('/'); vo=vocals.LEAD if voice=='L' else voice; y,lead=sg.sing(l['sing'],120,vo,float(r),tr=l['key']+float(tr),seed=1,vib=.24,rep=float(rep),mark=mk[0] if mk else ''); print(f"{i} {v:16}",show(vq(y,l,lead,l['key']+float(tr))),'|',hear(y,48000,1),flush=True)
