"""One picture in full quality: still.py OUT.png BEAT [W H]"""
import sys,cv2; from sheet import *
if __name__=='__main__':
    W,H=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (1920,1080); S=Stage(W,H,1.5,10); im=frame_(S,float(sys.argv[2])); cv2.imwrite(sys.argv[1],im[...,::-1])
