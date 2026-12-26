# continuity check: any actor/egg/camera value that jumps between two consecutive frames
import sys; from anim import *
TH=dict(x=.24,y=.24,z=.45,yaw=.85,pitch=.62,roll=.34,scale=.22,sq=.215,eyescale=.14,browup=.8); AT=1.0
w=lambda d:abs((d+PI)%(2*PI)-PI)
for sc in (sys.argv[1].split(',') if len(sys.argv)>1 else ORDER):
    n=int(DUR[sc]*30); P=None; out=[]
    for i in range(n):
        t=i/30; s=SCN[sc](t); A={k:p for k,p in s.act}; E={}
        for g in s.eggs: E.setdefault((g['color'],g['half']),g)
        if P:
            for k,p in A.items():
                q=P[0].get(k)
                if q is None: out.append((t,k,'appears')); continue
                for a,th in TH.items():
                    d=w(p[a]-q[a]) if a in('yaw','pitch','roll') else abs(p[a]-q[a])
                    if d>th: out.append((round(t,2),k,a,round(q[a],2),round(p[a],2)))
                for a in('aL','aR'):
                    for j in(0,1):
                        d=abs(p[a][j]-q[a][j])
                        if d>AT: out.append((round(t,2),k,a+str(j),round(q[a][j],2),round(p[a][j],2)))
                for j in(0,1,2):
                    if abs(p['head'][j]-q['head'][j])>.22: out.append((round(t,2),k,f'head{j}',round(q['head'][j],2),round(p['head'][j],2)))
            for k in P[0]:
                if k not in A: out.append((round(t,2),k,'VANISHES'))
            for k,g in E.items():
                q=P[1].get(k)
                if q:
                    for a,th in(('x',.25),('z',.95),('scale',.2),('sq',.2)):
                        if abs(g[a]-q[a])>th: out.append((round(t,2),'egg'+str(k),a,round(q[a],2),round(g[a],2)))
                    if abs(g['tilt'][0]-q['tilt'][0])>.2: out.append((round(t,2),'egg'+str(k),'tilt',round(q['tilt'][0],2),round(g['tilt'][0],2)))
        P=(A,E)
    print(f'== {sc}: {len(out)}'); 
    for o in out[:40]: print('  ',o)
