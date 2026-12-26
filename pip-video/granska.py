"""granska.py FILE out.jpg [step] [cols] - checks a finished film: stream data, black or frozen stretches, loudness, and a contact sheet of the finished picture."""
import sys,subprocess,re,json,os,numpy as np,cv2
f,o=sys.argv[1:3]; step=float(sys.argv[3]) if len(sys.argv)>3 else 2.; cols=int(sys.argv[4]) if len(sys.argv)>4 else 10
q=json.loads(subprocess.run(['ffprobe','-v','error','-count_packets','-show_entries','stream=codec_name,profile,width,height,r_frame_rate,nb_read_packets,duration,bit_rate,pix_fmt,color_space,color_range,sample_rate,channels:format=duration,size,bit_rate','-of','json',f],capture_output=True,text=True).stdout)
for s in q['streams']: print({k:v for k,v in s.items()})
print('MB',round(int(q['format']['size'])/1e6,1),'Mbit/s',round(int(q['format']['bit_rate'])/1e6,1),'s',q['format']['duration'])
def ff(*a):
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-threads','2','-i',f,*a,'-f','null','-'],capture_output=True,text=True); assert r.returncode==0,r.stderr[-800:]; return r.stderr
e=ff('-an','-vf','scale=iw/4:-2,blackdetect=d=0.1:pix_th=0.06,freezedetect=n=-62dB:d=0.5')+ff('-vn','-af','ebur128=peak=true')
print('svart/fryst:',re.findall(r'black_start\S+ black_end\S+|freeze_start: \S+|freeze_end: \S+',e) or 'inget'); print('LUFS',re.findall(r'I:\s+(-?[\d.]+) LUFS',e)[-1],'topp',re.findall(r'Peak:\s+(-?[\d.]+) dBFS',e)[-1])
s=q['streams'][0]; W,H=int(s['width']),int(s['height']); w=256 if W>H else 180; h=round(w*H/W/2)*2
b=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',f"select='not(mod(n\\,{round(step*30)}))',scale={w}:{h}:flags=area",'-vsync','0','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout,np.uint8).reshape(-1,h,w,3).copy()
for i,a in enumerate(b): cv2.putText(a,f'{i*step:.1f}',(4,h-6),0,.4,(0,0,0),3,16); cv2.putText(a,f'{i*step:.1f}',(4,h-6),0,.4,(255,255,255),1,16)
n=-(-len(b)//cols)*cols; b=np.concatenate([b,np.zeros((n-len(b),h,w,3),np.uint8)]); cv2.imwrite(o,b.reshape(-1,cols,h,w,3).swapaxes(1,2).reshape(-1,cols*w,3),[1,88]); print('rutor',n,'->',o)
