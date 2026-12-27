"""Looks a finished file over: size, length, number of pictures, loudness, black or frozen pictures, and that the sound lies where it should.
granska.py FILE.mp4 [SONG.wav [START-SECOND]]"""
import sys,subprocess,json,re,numpy as np
f=sys.argv[1]; r=lambda *a: subprocess.run(a,capture_output=True,text=True)
J=json.loads(r('ffprobe','-v','error','-count_packets','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_read_packets,duration,pix_fmt,color_space,sample_rate,channels,bit_rate:format=duration,size','-of','json',f).stdout); D=float(J['format']['duration'])
for s in J['streams']: print({k:v for k,v in s.items()})
print('längd',D,'s  storlek',round(int(J['format']['size'])/2**20,1),'MB')
P=[subprocess.Popen(['ffmpeg','-hide_banner','-nostats','-i',f,*a,'-f','null','-'],stderr=subprocess.PIPE,text=True) for a in (['-vn','-af','ebur128=peak=true'],['-an','-vf','scale=480:-2,blackdetect=d=0.08:pix_th=0.06,freezedetect=n=0.0008:d=0.45'])]
e=[p.communicate()[1] for p in P]; t=e[0][e[0].rfind('Summary'):]; print('ljudstyrka',re.search(r'I:\s+(-?[\d.]+) LUFS',t)[1],'LUFS  spann',re.search(r'LRA:\s+([\d.]+)',t)[1],' topp',re.search(r'Peak:\s+(-?[\d.]+)',t)[1],'dBTP')
print('svarta',re.findall(r'black_start:([\d.]+) black_end:([\d.]+)',e[1]),' stillastående',list(zip(re.findall(r'freeze_start: ([\d.]+)',e[1]),re.findall(r'freeze_duration: ([\d.]+)',e[1]))))
if len(sys.argv)>2:
    pcm=lambda *a: np.frombuffer(subprocess.run(['ffmpeg','-v','error',*a,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,'f4'); t0=float(sys.argv[3]) if len(sys.argv)>3 else 0.; a=pcm('-i',f); b=pcm('-ss',str(t0),'-t',str(D),'-i',sys.argv[2]); n=min(len(a),len(b)); L=1<<int(np.ceil(np.log2(2*n))); c=np.fft.irfft(np.fft.rfft(a[:n],L)*np.conj(np.fft.rfft(b[:n],L)),L); k=int(np.argmax(c)); k-=L if k>L//2 else 0; print('ljudets läge mot låten',round(k/8,2),'ms')
