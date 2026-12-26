import numpy as np, sys, cv2
def neutral(c):
    c=np.maximum(c,0); x=c.min(-1,keepdims=True); off=np.where(x<.08,x-6.25*x*x,.04); c=c-off; p=c.max(-1,keepdims=True); s=.8-.04; d=1-s; n=1-d*d/(p+d-s); t=c*n/np.maximum(p,1e-6); g=1-1/(.15*(p-n)+1); t=t*(1-g)+n*g; return np.where(p<s,c,t)
def oetf(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def show(a): return (oetf(neutral(a[...,:3].astype('f4')))*255+.5).astype('u1')
def comp(n,suffix=''):
    a=np.load(f'plates/{n}{suffix}.npy').astype('f4')[...,:3]; f=np.load(f'plates/{n}_fg{suffix}.npy').astype('f4'); h,w=a.shape[:2]; f=cv2.resize(f,(w,h)); f=cv2.GaussianBlur(f,(0,0),w/260); return a*(1-f[...,3:])+f[...,:3]
if __name__=='__main__':
    names=sys.argv[2:]; ims=[]
    for n in names:
        a=show(comp(n.replace('_pre',''),'_pre' if n.endswith('_pre') else '')); a=cv2.resize(a,(640,360),interpolation=cv2.INTER_AREA); cv2.putText(a,n,(8,22),0,.6,(255,255,255),2); ims.append(a)
    while len(ims)%3: ims.append(np.zeros_like(ims[0]))
    g=np.vstack([np.hstack(ims[i:i+3]) for i in range(0,len(ims),3)]); cv2.imwrite(sys.argv[1],g[...,::-1])
