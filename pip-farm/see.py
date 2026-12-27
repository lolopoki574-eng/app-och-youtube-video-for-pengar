"""see.py OUT.png NAME [NAME..] : tone-maps raw plates for a look"""
import sys,numpy as np,cv2,os
def neu(c):
    c=np.maximum(c,0); x=c.min(-1,keepdims=True); of=np.where(x<.08,x-6.25*x*x,.04); c=c-of; p=c.max(-1,keepdims=True); d=.24; n=1-d*d/(p+d-.76); g=1-1/(.15*(p-n)+1); c2=c*(n/np.maximum(p,1e-6)); return np.where(p<.76,c,c2*(1-g)+n*g)
def s8(c): c=neu(c); c=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-5)**(1/2.4)-.055); return (np.clip(c,0,1)*255+.5).astype('u1')[...,::-1]
if __name__=='__main__':
    ims=[s8(np.load(f'plates/{n}.npz')['rgb'].astype('f4')[...,:3]*float(os.environ.get('EXP',1))) for n in sys.argv[2:]]; k=int(np.ceil(np.sqrt(len(ims)))); h,w=ims[0].shape[:2]; ims+=[np.zeros_like(ims[0])]*(-len(ims)%k); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(ims[i:i+k]) for i in range(0,len(ims),k)]))
