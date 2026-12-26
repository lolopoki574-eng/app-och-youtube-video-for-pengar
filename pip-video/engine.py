"""Small deferred-free plush renderer on software OpenGL. Deterministic: frame = f(scene description)."""
import os; os.environ.setdefault('LP_NUM_THREADS','1')
import numpy as np, moderngl, pickle, json, cv2, math
from meshes import M2,T,frame_from,srgb
from paths import ROOT as R
GLSL_TF='''#version 330
in vec3 pos; in vec3 nrm; out vec3 wP; out vec3 wN;
uniform mat4 uPart,uRoot; uniform vec2 uPB; uniform float uPBL; uniform float uHW,uN0,uN1,uSq,uHgt,uTw,uSign,uIsRoot; uniform vec2 uLean; uniform mat3 uHead; uniform vec3 uPiv; uniform vec2 uShift;
vec3 bend(vec3 p,vec2 a,float L){ float th=length(a); if(th<1e-4||L<=0.) return p; vec2 d=a/th; vec2 e=vec2(-d.y,d.x); float s=clamp(p.z/L,0.,1.); float R=L/th; float an=th*s; float pd=dot(p.xy,d),pe=dot(p.xy,e); float ex=p.z-L*s; float x=R*(1.-cos(an))+pd*cos(an)+ex*sin(an); float z=R*sin(an)-pd*sin(an)+ex*cos(an); return vec3(d*x+e*pe,z);}
vec3 X(vec3 p){
  p=(uPart*vec4(bend(p,uPB,uPBL),1.)).xyz;
  if(uIsRoot<.5){
    float w=uHW<0.?smoothstep(uN0,uN1,p.z):uHW; vec3 q=uHead*(p-uPiv)+uPiv; p=mix(p,q,w);
    float t=uTw*clamp(p.z/uHgt,0.,1.); p.xy=mat2(cos(t),sin(t),-sin(t),cos(t))*p.xy;
    float k=1./sqrt(uSq); float low=mix(k,mix(k,1.,.35),clamp(p.z/uHgt,0.,1.)); p=vec3(p.xy*low,p.z*uSq);
    p=bend(p,uLean,uHgt);
  }
  return (uRoot*vec4(p,1.)).xyz; }
void main(){ vec3 n=normalize(nrm); vec3 t=normalize(cross(n,abs(n.z)<.9?vec3(0,0,1):vec3(1,0,0))); vec3 b=cross(n,t); float e=.004; vec3 P=X(pos); vec3 a=X(pos+t*e)-P,c=X(pos+b*e)-P; wP=P; wN=normalize(cross(a,c))*uSign; }'''
GLSL_LIT='''#version 330
in vec3 wP; in vec3 wN; in float ao; out vec4 lit;
uniform sampler2DShadow uSM; uniform mat4 uL; uniform vec3 uSun,uSunC,uSH[9],uEye; uniform float uWrap,uRimK;
const vec2 PD[12]=vec2[](vec2(-.326,-.406),vec2(-.840,-.074),vec2(-.696,.457),vec2(-.203,.621),vec2(.962,-.195),vec2(.473,-.480),vec2(.519,.767),vec2(.185,-.893),vec2(.507,.064),vec2(.896,.412),vec2(-.322,-.933),vec2(-.792,-.598));
vec3 sh(vec3 n){ return max(uSH[0]+uSH[1]*n.y+uSH[2]*n.z+uSH[3]*n.x+uSH[4]*n.x*n.y+uSH[5]*n.y*n.z+uSH[6]*(3.*n.z*n.z-1.)+uSH[7]*n.x*n.z+uSH[8]*(n.x*n.x-n.y*n.y),vec3(0)); }
void main(){ vec3 n=normalize(wN); vec4 q=uL*vec4(wP+n*.045+uSun*.02,1.); vec3 s=q.xyz*.5+.5; float v=0.; for(int i=0;i<12;i++) v+=texture(uSM,vec3(s.xy+PD[i]*.0052,s.z-.0012)); v/=12.;
  float d=dot(n,uSun); float w=clamp((d+uWrap)/(1.+uWrap),0.,1.); vec3 V=normalize(uEye-wP); float f=1.-clamp(dot(n,V),0.,1.); float g=mix(.62,1.,smoothstep(0.,.42,wP.z)); float A=ao*g;
  vec3 am=sh(n); vec3 rim=(sh(normalize(n+vec3(0,0,.6)))*.55+uSunC*.16*clamp(d+.5,0.,1.))*f*f*f*uRimK; lit=vec4(am*A+uSunC*w*w*mix(1.,1.15,w)*v*mix(A,1.,.5)+rim*A,v); }'''
VS_MAIN='''#version 330
in vec3 wP; in vec3 wN; in vec4 lit; in vec3 pos; in vec3 nrm; in vec3 cA; in vec3 cB; in float mk; in float fur;
uniform mat4 uVP; uniform float uShells,uFS; uniform vec3 uWind; uniform vec2 uZc; uniform float uZ;
out vec3 vP,vN,vR,vA,vB; out vec4 vL; out float vM,vH,vF;
void main(){ float h=uShells>0.?(float(gl_InstanceID)+1.)/uShells:0.; vec3 P=wP+(wN*h+(uWind+vec3(0,0,-.35))*h*h)*fur*uFS; vP=P;vN=wN;vR=pos;vA=cA;vB=cB;vL=lit;vM=mk;vH=h;vF=fur; vec4 c=uVP*vec4(P,1.); c.xy=(c.xy-uZc*c.w)*uZ; gl_Position=c; }'''
FS_COMMON='''#version 330
in vec3 vP,vN,vR,vA,vB; in vec4 vL; in float vM,vH,vF; out vec4 o;
uniform vec3 uEye,uSun,uSunC,uCol; uniform float uUseCol,uTime,uFade; uniform sampler2D uEnv; uniform vec4 uCk0,uCk1; uniform vec3 uCkC;
vec3 env(vec3 r,float l){ float u=atan(r.x,r.y)/6.2831853+.5; float v=acos(clamp(r.z,-1.,1.))/3.14159265; return textureLod(uEnv,vec2(u,1.-v),l).rgb; }
float ssf(float a,float b,float x){ return smoothstep(a,b,x); }
vec3 albedo(){ vec3 a=mix(vA,vB,smoothstep(-.035,.035,vM)); return uUseCol>.5?uCol:a; }
vec3 spec(vec3 n,vec3 V,float gl,float ks,float envk){ vec3 H=normalize(V+uSun); float s=pow(max(dot(n,H),0.),gl)*(gl+2.)*.04; float f=.04+.96*pow(1.-max(dot(n,V),0.),5.); return uSunC*s*ks*vL.w+env(reflect(-V,n),gl>120.?1.:3.)*f*envk; }
'''
FS={}
FS['fur']=FS_COMMON+'''uniform sampler3D uNz; uniform float uDens;
void main(){ vec3 q=vR*uDens; float n=texture(uNz,q).r; if(vH>0.){ float th=.12+.86*vH; if(n<th) discard; }
 vec3 a=albedo(); if(uCk0.w>0.){ float k=exp(-pow(distance(vR,uCk0.xyz)/uCk0.w,2.)*1.6)+exp(-pow(distance(vR,uCk1.xyz)/uCk1.w,2.)*1.6); a=mix(a,uCkC,clamp(k,0.,1.)*.62); }
 float cl=texture(uNz,vR*2.3).r; float kf=clamp(vF/.045,0.,1.); float sh=(vF>.0005)?mix(1.,mix(.60,1.12,vH)*(.90+.20*n),.30+.70*kf):1.; sh*=mix(.94,1.,kf); o=vec4(a*(.93+.14*cl)*vL.rgb*sh,1.)*uFade; }'''
FS['skin']=FS_COMMON+'''uniform sampler3D uNz; void main(){ vec3 a=albedo(); if(uCk0.w>0.){ float k=exp(-pow(distance(vR,uCk0.xyz)/uCk0.w,2.)*1.6)+exp(-pow(distance(vR,uCk1.xyz)/uCk1.w,2.)*1.6); a=mix(a,uCkC,clamp(k,0.,1.)*.55); }
 vec3 n=normalize(vN); if(!gl_FrontFacing&&dot(n,uEye-vP)<0.) n=-n; vec3 V=normalize(uEye-vP); o=vec4(a*vL.rgb+spec(n,V,38.,.55,.35),1.)*uFade; }'''
FS['gloss']=FS_COMMON+'''void main(){ vec3 n=normalize(vN); vec3 V=normalize(uEye-vP); o=vec4(albedo()*vL.rgb+spec(n,V,90.,.8,.6)*(1.-clamp(vF,0.,1.)),1.)*uFade; }'''
FS['matte']=FS_COMMON+'''void main(){ o=vec4(albedo()*vL.rgb,1.)*uFade; }'''
FS['eye']=FS_COMMON+'''uniform vec3 uIris; uniform float uHasIris; uniform vec2 uLook;
void main(){ vec3 n=normalize(vN); vec3 V=normalize(uEye-vP); vec3 q=normalize(vR); vec2 e=q.xz-uLook*.30; vec3 c=vec3(.010,.008,.012); float r=length(e*vec2(1.,.92));
 if(uHasIris>.5){ vec3 ir=uIris*(.55+.65*smoothstep(.75,-.6,q.z))*(vL.rgb*.55+.35); c=mix(c,ir,smoothstep(.46,.50,length(e*vec2(1.25,.80)))); c=mix(c,vec3(.01),smoothstep(.90,.95,length(q.xz))); } else c+=vec3(.10,.065,.05)*smoothstep(.1,-.95,q.z)*smoothstep(.96,.5,length(q.xz));
 float h1=smoothstep(.30,.255,length((q.xz-vec2(-.33,.40))*vec2(1.,.88))); float h2=smoothstep(.150,.115,length(q.xz-vec2(.36,-.38))); if(q.y>0.){h1=0.;h2=0.;}
 c+=env(reflect(-V,n),2.)*.05; o=vec4(mix(c,vec3(1.25),max(h1,h2*.8)),1.)*uFade; }'''
FS['mouth']=FS_COMMON+'''void main(){ vec2 q=vR.xz; vec3 c=mix(vec3(.20,.018,.03),vec3(.36,.035,.05),smoothstep(-.2,-1.,q.y)); float t=length((q-vec2(0.,-1.02))*vec2(1.05,1.25)); c=mix(vec3(.95,.23,.28),c,smoothstep(.66,.70,t)); float te=smoothstep(-.02,.05,q.y)*step(abs(q.x),.62); c=mix(c,vec3(.95),te*uCol.x); o=vec4(c*(vL.rgb*.8+.12),1.)*uFade; }'''
FS['egg']=FS_COMMON+'''uniform vec3 uC1,uC2,uC3; uniform int uPat; uniform float uCrack,uGlow; uniform int uHalf; uniform float uZc0;
float tri(float x){ return abs(fract(x)-.5)*2.; } float hs(float n){ return fract(sin(n*91.7)*4373.5); }
void main(){ float a=atan(vR.x,-vR.y); float z=vR.z; float id=floor(a*2.0690); float jag=.052*(tri(a*2.0690)-.5)*2.+.020*(tri(a*4.7746+.3)-.5); float zc=uZc0+jag; 
 if(uHalf==1&&z<zc) discard; if(uHalf==2&&z>zc) discard;
 vec3 n=normalize(vN); vec3 V=normalize(uEye-vP); bool back=dot(n,V)<0.; vec3 c=uC1; float w=.018;
 if(uPat==0){ float y=z*5.2+.13*sin(a*5.); float s=fract(y); c=mix(uC1,uC2,smoothstep(.0,w*3.,s-.42)*smoothstep(.0,w*3.,.86-s)); float d=length(vec2(fract(a*1.9099+.5*floor(y))-.5,(s-.64)*1.0)); c=mix(c,uC3,1.-smoothstep(.13,.17,d)); }
 else if(uPat==1){ vec2 g=vec2(a*1.2732,z*5.6); g.x+=.5*mod(floor(g.y),2.); vec2 f=fract(g)-.5; float sq=max(sin(z*3.1416),.2); float d=length(f*vec2(sq*1.05,1.)); c=mix(uC2,uC1,smoothstep(.27,.31,d)); c=mix(uC3,c,smoothstep(.12,.155,d)); }
 else if(uPat==2){ float y=z*4.6+.20*(tri(a*1.2732)-.5)*2.; float s=fract(y); c=mix(uC1,uC2,smoothstep(0.,.05,s-.30)*smoothstep(0.,.05,.66-s)); c=mix(c,uC3,smoothstep(0.,.04,s-.76)*smoothstep(0.,.04,.90-s)); }
 else if(uPat==3){ vec2 g=vec2(a*1.1141,z*4.4); g.x+=.5*mod(floor(g.y),2.); vec2 f=(fract(g)-.5)*vec2(max(sin(z*3.1416),.25)*1.25,1.35); float an=atan(f.x,f.y); float rr=.30*(.62+.38*cos(an*5.)*.9); float d=length(f)-rr; c=mix(uC2,uC1,smoothstep(-.015,.02,d)); }
 else if(uPat==4){ vec2 g=vec2(a*1.1141,z*4.2); g.x+=.5*mod(floor(g.y),2.); vec2 f=(fract(g)-.5)*vec2(max(sin(z*3.1416),.25)*1.5,1.5); f.y=f.y*1.05+.02; f.x=abs(f.x); float h=(f.x*f.x+f.y*f.y-.085); float d=h*h*h-f.x*f.x*f.y*f.y*f.y*1.6; c=mix(uC2,uC1,smoothstep(-.0002,.0002,d)); }
 else if(uPat==5){ float y=z*5.+.0*a; float s=fract(y); c=mix(uC1,uC2,smoothstep(0.,.05,s-.5)*smoothstep(0.,.05,.96-s)); vec2 g=vec2(a*1.9099,z*5.); vec2 f=fract(g)-vec2(.5,.24); c=mix(uC3,c,smoothstep(.10,.13,length(f*vec2(max(sin(z*3.1416),.25)*1.1,1.)))); }
 else { vec2 g=vec2(a*1.9099,z*8.); g.x+=.5*mod(floor(g.y),2.); vec2 f=fract(g)-.5; c=mix(uC2,uC1,smoothstep(.13,.2,length(f*vec2(max(sin(z*3.1416),.25),1.)))); }
 float e=abs(z-zc); if(uCrack>0.&&uHalf==0){ float da=abs(a)/3.14159; float on=smoothstep(uCrack+.02,uCrack-.02,da); float br=0.; for(int i=0;i<5;i++){ float fi=float(i); float a0=(hs(fi+3.)-.5)*2.2; float dir=hs(fi+9.)>.5?1.:-1.; float zz=(z-zc)*dir; float aa=a0+zz*(hs(fi)-.5)*2.+.05*(tri(zz*9.)-.5); br=max(br,step(0.,zz)*step(zz,.20*uCrack)*smoothstep(.022,.010,abs(a-aa)*max(sin(z*3.1416),.3))); } float ln=max(smoothstep(.0085,.0045,e),br)*on; c=mix(c,vec3(.10,.06,.08),ln); c+=uGlow*vec3(1.,.8,.35)*smoothstep(.05,.0,e)*on; }
 if(uHalf>0) c=mix(vec3(1.,.97,.9),c,smoothstep(.012,.016,e)); if(back) c=vec3(.93,.86,.74)*.8;
 vec3 col=c*vL.rgb; if(!back) col+=spec(n,V,150.,1.1,1.05); o=vec4(col,1.)*uFade; }'''
VS_Q='''#version 330
in vec2 p; out vec2 uv; void main(){ uv=p*.5+.5; gl_Position=vec4(p,0,1); }'''
FS_GS='''#version 330
in vec2 uv; out vec4 o; uniform sampler2DShadow uSM; uniform mat4 uL; uniform vec4 uRg; uniform vec3 uSun; uniform vec4 uB[16]; uniform int uNB;
void main(){ vec2 g=mix(uRg.xy,uRg.zw,uv); vec4 q=uL*vec4(g,0.,1.); vec3 s=q.xyz*.5+.5; float v=0.; float a=fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.2)))*43758.5)*6.283; for(int i=0;i<24;i++){ float r=sqrt((float(i)+.5)/24.); float t=float(i)*2.39996+a; v+=texture(uSM,vec3(s.xy+vec2(cos(t),sin(t))*r*.0105,s.z-.001)); } v/=24.; float c=0.; for(int i=0;i<uNB;i++){ vec2 d=(g-uB[i].xy)/uB[i].z; c=max(c,uB[i].w*exp(-dot(d,d)*1.9)); } o=vec4(1.-v,c,0,1); }'''
VS_G='''#version 330
in vec2 p; out vec2 uv; uniform mat4 uVP; uniform vec4 uRg; uniform vec2 uZc; uniform float uZ; void main(){ uv=p*.5+.5; vec4 c=uVP*vec4(mix(uRg.xy,uRg.zw,uv),0.,1.); c.xy=(c.xy-uZc*c.w)*uZ; gl_Position=c; }'''
FS_G='''#version 330
in vec2 uv; out vec4 o; uniform sampler2D uT; uniform float uSK; uniform vec3 uTint; void main(){ vec2 s=texture(uT,uv).rg; float e=smoothstep(0.,.08,uv.x)*smoothstep(0.,.08,1.-uv.x)*smoothstep(0.,.08,uv.y)*smoothstep(0.,.08,1.-uv.y); float a=(1.-(1.-s.r*uSK)*(1.-s.g*.84))*e; o=vec4(uTint*a,a); }'''
VS_P='''#version 330
in vec2 q; in vec4 pS; in vec4 rx; in vec4 col; out vec2 uv; out vec4 vc; flat out float ad; uniform mat4 uV,uP; uniform vec2 uZc; uniform float uZ;
void main(){ vec2 c=q*vec2(rx.y,1.)*pS.w; float s=sin(rx.x),k=cos(rx.x); c=vec2(c.x*k-c.y*s,c.x*s+c.y*k); vec4 v=uV*vec4(pS.xyz,1.); v.xy+=c; vec4 cl=uP*v; cl.xy=(cl.xy-uZc*cl.w)*uZ; gl_Position=cl; float i=rx.z; uv=(q*vec2(.5,-.5)+.5+vec2(mod(i,4.),floor(i/4.)))/4.; vc=col; ad=rx.w; }'''
FS_P='''#version 330
in vec2 uv; in vec4 vc; flat in float ad; out vec4 o; uniform sampler2D uAt; void main(){ vec4 t=texture(uAt,uv); float a=t.a*vc.a; if(a<.004) discard; o=vec4(t.rgb/max(t.a,1e-3)*vc.rgb*a,a*(1.-ad)); }'''
FS_F='''#version 330
in vec2 uv; out vec4 o; uniform sampler2D uC,uA0,uA1,uA2,uFG; uniform vec2 uZc; uniform float uZ,uBl,uFgK,uVig,uExp,uRoll,uAsp; uniform vec2 uPx; uniform vec4 uFlash; uniform vec3 uGrade;
vec3 neu(vec3 c){ c=max(c,0.); float x=min(c.r,min(c.g,c.b)); float of=x<.08?x-6.25*x*x:.04; c-=of; float p=max(c.r,max(c.g,c.b)); if(p<.76) return c; float d=.24; float n=1.-d*d/(p+d-.76); c*=n/p; float g=1.-1./(.15*(p-n)+1.); return mix(c,vec3(n),g); }
void main(){ vec2 n=uv*2.-1.; vec2 m=n/uZ+uZc; vec2 pu=clamp(m*.5+.5,vec2(.001),vec2(.999)); vec3 a0=texture(uA0,pu).rgb,a1=texture(uA1,pu).rgb,a2=texture(uA2,pu).rgb; vec3 b=uBl<1.?mix(a0,a1,uBl):mix(a1,a2,clamp(uBl-1.,0.,1.));
 vec4 c=.25*(texture(uC,uv+uPx*vec2(.35,.15))+texture(uC,uv+uPx*vec2(-.15,.35))+texture(uC,uv+uPx*vec2(-.35,-.15))+texture(uC,uv+uPx*vec2(.15,-.35))); vec3 r=b*(1.-c.a)+c.rgb;
 float z2=1.+(uZ-1.)*1.7; vec2 f=(n/z2+uZc*1.5)*.5+.5; if(uFgK>0.&&f.x>0.&&f.x<1.&&f.y>0.&&f.y<1.){ vec4 g=texture(uFG,f)*uFgK; r=r*(1.-g.a)+g.rgb; }
 r*=uExp*uGrade; float v=dot(n*vec2(.62,.62),n*vec2(.62,.62)); r*=1.-uVig*v*v; r=mix(r,uFlash.rgb,uFlash.a); r=neu(r); r=mix(r*12.92,1.055*pow(max(r,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,r)); float dz=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5; o=vec4(r+dz/255.,1.); }'''
def persp(fovx,asp,n,f,vert=False):
    t=math.tan(math.radians(fovx)/2); tx,ty=(t/asp**-1,t) if vert else (t,t/asp)
    if vert: tx=t*asp
    P=np.zeros((4,4)); P[0,0]=1/tx;P[1,1]=1/ty;P[2,2]=-(f+n)/(f-n);P[2,3]=-2*f*n/(f-n);P[3,2]=-1; return P
def lookat(e,c,u=(0,0,1)):
    e=np.array(e,float);f=np.array(c,float)-e;f/=np.linalg.norm(f);s=np.cross(f,u);s/=np.linalg.norm(s);u=np.cross(s,f);M=np.eye(4);M[0,:3]=s;M[1,:3]=u;M[2,:3]=-f;M[:3,3]=-M[:3,:3]@e;return M
def sh9(p):
    h,w=p.shape[:2]; v=(np.arange(h)+.5)/h; u=(np.arange(w)+.5)/w; th=np.pi*v; ph=(u-.5)*2*np.pi; S=np.sin(th)[:,None]; d=np.stack([S*np.sin(ph)[None],S*np.cos(ph)[None],np.broadcast_to(np.cos(th)[:,None],(h,w))],-1); dw=(2*np.pi/w)*(np.pi/h)*S; x,y,z=d[...,0],d[...,1],d[...,2]
    Y=[.282095*np.ones_like(x),.488603*y,.488603*z,.488603*x,1.092548*x*y,1.092548*y*z,.315392*(3*z*z-1),1.092548*x*z,.546274*(x*x-y*y)]; A=[np.pi]+[2*np.pi/3]*3+[np.pi/4]*5; k=[.282095]+[.488603]*3+[1.092548,1.092548,.315392,1.092548,.546274]
    return np.array([np.sum(p*(Y[i]*dw)[...,None],(0,1))*A[i]*k[i]/np.pi for i in range(9)])
# character light per world: (sun desaturation, sun gain, bounce desaturation, bounce gain) - keeps Pip yellow in the sunset and bright at night
CHL=dict(orange=(.62,1.20,.62,1.12),purple=(.70,1.62,.50,1.62),party=(.18,1.04,.50,1.04),yellow=(.18,1.04,.50,1.04))
def desat(c,k):
    # white fur should stay white: pull the coloured bounce light (green lawn) towards neutral
    l=(c*np.array([.2126,.7152,.0722])).sum(1,keepdims=True); return c*(1-k)+l*k
class Engine:
    def __init__(s,W=1920,Hh=1080,SS=1.5,shells=13):
        s.W,s.H=W,Hh; s.sw,s.sh=int(W*SS)//2*2,int(Hh*SS)//2*2; s.N=shells; c=s.c=moderngl.create_standalone_context(backend='egl'); D=pickle.load(open(f'{R}/mesh/chars.pkl','rb')); s.ch=D['chars']
        s.tf=c.program(vertex_shader=GLSL_TF,varyings=['wP','wN']); s.lt=c.program(vertex_shader=GLSL_LIT,varyings=['lit']); s.pd=c.program(vertex_shader='#version 330\nin vec3 wP; uniform mat4 uL; void main(){gl_Position=uL*vec4(wP,1.);}',fragment_shader='#version 330\nvoid main(){}')
        s.pr={k:c.program(vertex_shader=VS_MAIN,fragment_shader=v) for k,v in FS.items()}; s.gs=c.program(vertex_shader=VS_Q,fragment_shader=FS_GS); s.gd=c.program(vertex_shader=VS_G,fragment_shader=FS_G); s.pp=c.program(vertex_shader=VS_P,fragment_shader=FS_P); s.pf=c.program(vertex_shader=VS_Q,fragment_shader=FS_F)
        s.q=c.buffer(np.array([-1,-1,1,-1,-1,1,1,1],'f4').tobytes()); s.vgs=c.vertex_array(s.gs,[(s.q,'2f','p')]); s.vgd=c.vertex_array(s.gd,[(s.q,'2f','p')]); s.vpf=c.vertex_array(s.pf,[(s.q,'2f','p')])
        s.st={}
        for k,m in D['mesh'].items(): s.st[k]=dict(vb=c.buffer(m['v'].tobytes()),ib=c.buffer(m['f'].tobytes()),n=len(m['v']),pool=[],used=0)
        s.sm=c.depth_texture((2048,2048)); s.sm.compare_func='<='; s.sm.filter=(moderngl.LINEAR,moderngl.LINEAR); s.sm.repeat_x=s.sm.repeat_y=False; s.fsm=c.framebuffer([],s.sm)
        s.col=c.texture((s.sw,s.sh),4,dtype='f2'); s.col.filter=(moderngl.LINEAR,moderngl.LINEAR); s.col.repeat_x=s.col.repeat_y=False; s.fb=c.framebuffer([s.col],c.depth_renderbuffer((s.sw,s.sh)))
        s.gt=c.texture((640,320),2,dtype='f1'); s.gt.filter=(moderngl.LINEAR,moderngl.LINEAR); s.gt.repeat_x=s.gt.repeat_y=False; s.fg=c.framebuffer([s.gt]); s.out=c.framebuffer([c.texture((W,Hh),3)])
        r=np.random.default_rng(5); n=96; x=np.fft.fftn(r.normal(size=(n,n,n))); f=np.fft.fftfreq(n); k2=f[:,None,None]**2+f[None,:,None]**2+f[None,None,:]**2; x=np.real(np.fft.ifftn(x*np.exp(-k2*62)*(1-np.exp(-k2*160)))); o=np.argsort(x.ravel()); e=np.empty(n**3); e[o]=np.linspace(0,1,n**3); s.nz=c.texture3d((n,n,n),1,(e*255).astype('u1').tobytes()); s.nz.filter=(moderngl.LINEAR,moderngl.LINEAR)
        at=cv2.imread(f'{R}/sprites.png',cv2.IMREAD_UNCHANGED); at=cv2.cvtColor(at,cv2.COLOR_BGRA2RGBA).astype('f4')/255; at[...,:3]=srgbf(at[...,:3])*at[...,3:]; s.at=c.texture((at.shape[1],at.shape[0]),4,at.astype('f2').tobytes(),dtype='f2'); s.at.build_mipmaps(); s.at.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR)
        s.pbuf=c.buffer(reserve=4000*48); s.vpp=c.vertex_array(s.pp,[(s.q,'2f','q'),(s.pbuf,'4f 4f 4f/i','pS','rx','col')]); s.sets={}; s.cur=None
    def load_set(s,name,vert=False,pre=False):
        key=name+('_v' if vert else ''); 
        if key in s.sets: s.S=s.sets[key]; return
        sf='_pre' if pre else ''; a=np.load(f'{R}/plates/{key}{sf}.npy').astype('f4')[...,:3]; f=np.load(f'{R}/plates/{key}_fg{sf}.npy').astype('f4'); p=np.load(f'{R}/plates/{name}_probe.npy').astype('f4')[...,:3]; J=json.load(open(f'{R}/plates/{key}.json')); c=s.c; h,w=a.shape[:2]
        def tex(im,mm=False): t=c.texture((im.shape[1],im.shape[0]),im.shape[2],np.ascontiguousarray(im[::-1]).astype('f2').tobytes(),dtype='f2',alignment=1); t.repeat_x=t.repeat_y=False; t.filter=(moderngl.LINEAR,moderngl.LINEAR); 
        def tex(im,mm=False):
            t=c.texture((im.shape[1],im.shape[0]),im.shape[2],np.ascontiguousarray(im[::-1]).astype('f2').tobytes(),dtype='f2',alignment=1); t.repeat_x=t.repeat_y=False; t.filter=(moderngl.LINEAR,moderngl.LINEAR)
            if mm: t.build_mipmaps(); t.filter=(moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR); t.repeat_x=True
            return t
        b1=cv2.GaussianBlur(a,(0,0),w/420); b2=cv2.resize(cv2.GaussianBlur(a,(0,0),w/150),(w//2,h//2),interpolation=cv2.INTER_AREA); fb=cv2.GaussianBlur(cv2.copyMakeBorder(f,0,40,40,40,cv2.BORDER_REPLICATE),(0,0),max(w,h)/420)[:-40,40:-40]
        sun=np.array(J['sun']['dir']); s.sets[key]=s.S=dict(a0=tex(a),a1=tex(b1),a2=tex(b2),fg=tex(fb),env=tex(np.roll(p,0,1),True),sh=desat(sh9(p),CHL.get(name,(0,1,.5,1))[2])*CHL.get(name,(0,1,.5,1))[3],sun=sun/np.linalg.norm(sun),sunc=desat(np.array(J['sun']['color'])[None],CHL.get(name,(0,1,.5,1))[0])[0]*CHL.get(name,(0,1,.5,1))[1]*J['sun']['E']/np.pi,cam=J['cam'],vert=vert,ground=a[int(h*.80):int(h*.92),w//3:2*w//3].mean((0,1)))
    def ndc(s,p):
        V=lookat(s.S['cam']['pos'],s.S['cam']['look']); P=persp(s.S['cam']['fov'],s.W/s.H,.5,60,s.S['vert']); q=P@V@np.array([*p,1.]); return q[:2]/q[3]
    # ---- description helpers ----
    def begin(s): s.L=[]; s.B=[]; s.P=[]; [m.update(used=0) for m in s.st.values()]
    def part(s,mesh,mat,M,D=None,pb=(0,0),pbl=0.,hw=0.,root=None,isroot=False,**kw):
        m=s.st[mesh]
        if m['used']>=len(m['pool']):
            d=s.c.buffer(reserve=m['n']*24); l=s.c.buffer(reserve=m['n']*16); sv=(m['vb'],'3f 3f 60x' if 0 else '3f 3f 36x','pos','nrm'); m['pool'].append(dict(d=d,l=l,tf=s.c.vertex_array(s.tf,[(m['vb'],'3f 3f 36x','pos','nrm')]),lt=s.c.vertex_array(s.lt,[(d,'3f 3f','wP','wN'),(m['vb'],'52x 1f 4x','ao')]),dp=s.c.vertex_array(s.pd,[(d,'3f 12x','wP')],m['ib']),mv={}))
        b=m['pool'][m['used']]; m['used']+=1
        if mat not in b['mv']:
            pr=s.pr[mat]; names=[n for n in pr if isinstance(pr[n],moderngl.Attribute)]; al=[]
            def fmt(items):
                f=[];nm=[]
                for t,n,sz in items:
                    if n in names: f.append(t);nm.append(n)
                    else: f.append(f'{sz}x')
                return ' '.join(f),nm
            f,nm=fmt([('3f','pos',12),('3f','nrm',12),('3f','cA',12),('3f','cB',12),('1f','mk',4),('1f','ao_',4),('1f','fur',4)]); al.append((m['vb'],f,*nm))
            f,nm=fmt([('3f','wP',12),('3f','wN',12)]); al.append((b['d'],f,*nm))
            if 'lit' in names: al.append((b['l'],'4f','lit'))
            b['mv'][mat]=s.c.vertex_array(pr,[a for a in al if len(a)>2],m['ib'])
        s.L.append(dict(b=b,n=m['n'],mat=mat,M=M,D=D or {},pb=pb,pbl=pbl,hw=hw,root=root if root is not None else np.eye(4),isroot=isroot,kw=kw))
    def blob(s,x,y,r,k): s.B.append((x,y,r,k))
    def particle(s,p,size,rot=0,flip=1,spr=0,col=(1,1,1,1),add=0.): s.P.append((*p,size,rot,flip,spr,add,*col))
    def render(s,cam=None,wind=(0,0,0),t=0.,exp=1.,flash=(0,0,0,0),fgk=1.,vig=.20,extent=4.6,shadow=.60,grade=(1,1,1)):
        c=s.c; s.fb.use(); S=s.S; cam=cam or {}; z=cam.get('z',1.); zc=cam.get('c',(0,0)); bl=cam.get('blur',0.)
        # keep the crop inside the plate
        zc=(float(np.clip(zc[0],-(1-1/z),1-1/z)),float(np.clip(zc[1],-(1-1/z),1-1/z)))
        V=lookat(S['cam']['pos'],S['cam']['look']); P=persp(S['cam']['fov'],s.W/s.H,.5,60,S['vert']); VP=P@V; sun=S['sun']; Lv=lookat(np.array([0,0,.8])+sun*12,(0,0,.8)); e=extent; Lp=np.diag([1/e,1/e,-1/14.,1.]); Lp[2,3]=-12/14.; Lm=Lp@Lv
        w4=lambda pr,n,M: pr[n].write(np.asarray(M).T.astype('f4').tobytes()) if n in pr else None
        def st(pr,n,v):
            if n in pr: pr[n].value=v
        tf=s.tf
        for it in s.L:
            D=it['D']; w4(tf,'uPart',it['M']); w4(tf,'uRoot',it['root']); tf['uPB'].value=tuple(it['pb']); tf['uPBL'].value=it['pbl']; tf['uHW'].value=it['hw']; tf['uIsRoot'].value=1. if it['isroot'] else 0.; nk=D.get('neck',(.5,.7)); tf['uN0'].value=nk[0]; tf['uN1'].value=nk[1]; tf['uSq'].value=D.get('sq',1.); tf['uHgt'].value=D.get('h',1.4); tf['uTw'].value=D.get('tw',0.); tf['uLean'].value=tuple(D.get('lean',(0,0))); w4(tf,'uHead',D.get('head',np.eye(3))); tf['uPiv'].value=(0,0,(nk[0]+nk[1])/2); tf['uSign'].value=float(np.sign(np.linalg.det(it['M'][:3,:3])*np.linalg.det(it['root'][:3,:3])) or 1.)
            it['b']['tf'].transform(it['b']['d'],moderngl.POINTS)
        c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.CULL_FACE); s.fsm.use(); s.fsm.clear(depth=1.); w4(s.pd,'uL',Lm)
        for it in s.L:
            if not it['kw'].get('noshadow'): it['b']['dp'].render()
        s.sm.use(0); lt=s.lt; lt['uSM'].value=0; w4(lt,'uL',Lm); lt['uSun'].value=tuple(sun); lt['uSunC'].value=tuple(S['sunc']); lt['uSH'].write(S['sh'].astype('f4').tobytes()); lt['uEye'].value=tuple(S['cam']['pos'])
        for it in s.L: lt['uWrap'].value=.45 if it['mat']=='fur' else .18; lt['uRimK'].value=.9 if it['mat']=='fur' else .25; it['b']['lt'].transform(it['b']['l'],moderngl.POINTS)
        rg=(-extent,-2.6,extent,2.6); s.fg.use(); c.disable(moderngl.DEPTH_TEST); g=s.gs; g['uSM'].value=0; w4(g,'uL',Lm); g['uRg'].value=rg; st(g,'uSun',tuple(sun)); B=(s.B+[(0,0,1,0)]*16)[:16]; g['uB'].write(np.array(B,'f4').tobytes()); g['uNB'].value=min(len(s.B),16); s.vgs.render(moderngl.TRIANGLE_STRIP)
        s.fb.use(); s.fb.clear(0,0,0,0,1.); c.enable(moderngl.BLEND); c.blend_func=(moderngl.ONE,moderngl.ONE_MINUS_SRC_ALPHA); s.gt.use(1); g=s.gd; w4(g,'uVP',VP); g['uRg'].value=rg; g['uZc'].value=zc; g['uZ'].value=z; g['uT'].value=1; g['uSK'].value=shadow; g['uTint'].value=tuple(np.array(S['ground'])*.10); s.vgd.render(moderngl.TRIANGLE_STRIP)
        c.enable(moderngl.DEPTH_TEST); s.nz.use(2); S['env'].use(3)
        for pr in s.pr.values():
            w4(pr,'uVP',VP); st(pr,'uZc',zc); st(pr,'uZ',z); st(pr,'uEye',tuple(S['cam']['pos'])); st(pr,'uSun',tuple(sun)); st(pr,'uSunC',tuple(S['sunc'])); st(pr,'uNz',2); st(pr,'uEnv',3); st(pr,'uWind',tuple(wind)); st(pr,'uFade',1.)
        for it in s.L:
            pr=s.pr[it['mat']]; k=it['kw']; st(pr,'uUseCol',1. if 'col' in k else 0.); st(pr,'uCol',tuple(k.get('col',(0,0,0)))); st(pr,'uShells',0.); st(pr,'uFS',0.); ck=k.get('cheeks'); st(pr,'uCk0',tuple(ck[0])+(k.get('ckr',.105),) if ck else (0,0,0,0)); st(pr,'uCk1',tuple(ck[1])+(k.get('ckr',.105),) if ck else (0,0,0,0)); st(pr,'uCkC',tuple(k.get('ckc',(1,.3,.3)))); st(pr,'uDens',k.get('dens',9.))
            for u,v in k.get('u',{}).items(): st(pr,u,v)
            va=it['b']['mv'][it['mat']]; va.render()
            if it['mat']=='fur' and k.get('fs',0)>0: st(pr,'uShells',float(s.N)); st(pr,'uFS',k['fs']); va.render(instances=s.N)
        if s.P:
            A=np.array(s.P[:4000],'f4'); s.pbuf.orphan(); s.pbuf.write(A.tobytes()); s.fb.depth_mask=False; s.at.use(4); g=s.pp; w4(g,'uV',V); w4(g,'uP',P); g['uZc'].value=zc; g['uZ'].value=z; g['uAt'].value=4; s.vpp.render(moderngl.TRIANGLE_STRIP,instances=len(A)); s.fb.depth_mask=True
        c.disable(moderngl.BLEND); c.disable(moderngl.DEPTH_TEST); s.out.use(); f=s.pf; s.col.use(0); S['a0'].use(1); S['a1'].use(2); S['a2'].use(3); S['fg'].use(4)
        for i,n in enumerate(('uC','uA0','uA1','uA2','uFG')): f[n].value=i
        st(f,'uZc',zc); st(f,'uZ',z); st(f,'uBl',bl); st(f,'uFgK',fgk); st(f,'uVig',vig); st(f,'uExp',exp); st(f,'uPx',(1./s.W,1./s.H)); st(f,'uFlash',tuple(flash)); st(f,'uGrade',tuple(grade)); s.vpf.render(moderngl.TRIANGLE_STRIP)
        return np.frombuffer(s.out.read(components=3,alignment=1),'u1').reshape(s.H,s.W,3)[::-1]
def srgbf(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def Rx(a): return M2(0,a)
def Ry(a): return M2(a,0)
def Rz(a): return M2(0,0,a)
def draw_char(e,name,x=0,y=0,z=0,yaw=0,pitch=0,roll=0,scale=1.,sq=1.,lean=(0,0),tw=0.,head=(0,0,0),arms=((.35,.25),(.35,.25)),eyes=1.,happy=False,look=(0,0),mouth=0.,smile=True,brow=(0,0),ear=(0,0),earb=(0,0),tuft=(0,0),tail=0.,trunk=(0,-1.0),feet=((0,0,0,0),(0,0,0,0)),shadow=1.,browup=0.,cat_tail=(0.5,.7),eyescale=1.,blobr=.56,hat=None,nomouth=False):
    C=e.ch[name]; hd=(Rz(head[0])@Rx(-head[1])@Ry(head[2]))[:3,:3]; D=dict(neck=C['neck'],sq=sq,h=C['height'],tw=tw,lean=lean,head=hd); cz=.5*C['height']*scale
    root=T(x,y,z)@T(0,0,cz)@Rz(yaw)@Rx(-pitch)@Ry(roll)@T(0,0,-cz)@np.diag([scale]*3+[1.]); fs=scale
    e.blob(x,y,blobr*scale*(1+z*.5),.95*shadow*max(0,1-z*.75))
    for p in C['parts']:
        M=p['M']; k=p.get('key'); pb=(0,0); L=p.get('L',0.); J=np.eye(4)
        if hat and k=='tuft': continue
        if k in('armL','armR'): i=0 if k=='armL' else 1; a=arms[i]; J=Ry((1 if i==0 else -1)*a[0])@Rx(-a[1])@Rz((a[2] if len(a)>2 else 0.)*(1 if i==0 else -1))
        elif k in('footL','footR'): f=feet[0 if k=='footL' else 1]; J=np.eye(4); M=T(f[0],f[1],f[2])@T(*p['M'][:3,3])@Rx(f[3])@T(*(-p['M'][:3,3]))@p['M']
        elif k in('earL','earR'):
            i=0 if k=='earL' else 1
            if name=='elephant': J=Rz(ear[i]*(1. if i==1 else 1.))
            else: J=Ry((1 if i==1 else -1)*ear[i]); pb=(earb[0],earb[1])
        elif k=='beaku': J=Rx(-mouth*.30)
        elif k=='beakl': J=Rx(mouth*.62)
        elif k=='tuft': pb=tuft
        elif k=='tail': 
            if name=='cat': pb=cat_tail
            else: J=Rz(tail)
        elif k=='trunk': pb=trunk
        kw=dict(fs=fs) if p['mat']=='fur' else {}
        if p['mesh'] in('sheep_wool','sheep_cap'): kw['dens']=6.
        if p['mesh']=='lion_mane': kw['dens']=6.5
        if 'col' in p: kw['col']=p['col']
        if p['attach']=='auto' and C['cheeks']: kw.update(cheeks=C['cheeks'],ckc=C['cheekcol'])
        e.part(p['mesh'],p['mat'],M@J,D,pb,L,{'auto':-1.,'head':1.,'body':0.,'root':0.}[p['attach']],root,p['attach']=='root',**kw)
    if hat:
        cc,hs,hz,ht=hat; a_,b_,c_,pt=EGGS[cc]; e.part('egg','egg',T(0,.02,hz)@Ry(ht)@T(0,0,-.60*hs)@np.diag([hs*.86,hs*.86,hs,1.]),D,hw=1.,root=root,u=dict(uC1=tuple(srgb(a_)),uC2=tuple(srgb(b_)),uC3=tuple(srgb(c_)),uPat=pt,uCrack=0.,uHalf=1,uZc0=.60,uGlow=0.))
    for ey in C['eyes']:
        sx=ey['s']; o=max(0.,eyes if np.isscalar(eyes) else eyes[0 if ey['side']<0 else 1]); up=np.array([0,0,1.]); r=np.cross(ey['n'],up)*-1; r/=np.linalg.norm(r); pos=ey['p']+np.array([1.,0,0])*look[0]*.022+up*look[1]*.022
        if happy or o<.18: M=frame_from(pos+ey['n']*.022+up*(.0 if happy else -.02),ey['n'],(sx[0]*1.02,.09,sx[0]*(1.0 if happy else -.85))); e.part('arc','matte',M,D,hw=1.,root=root,noshadow=True)
        else: M=frame_from(pos,ey['n'],(sx[0]*eyescale*(1+.10*(1-min(o,1))),sx[1]*eyescale,sx[2]*eyescale*min(o,1.3))); e.part('ball','eye',M,D,hw=1.,root=root,noshadow=True,u=dict(uHasIris=1. if 'iris' in ey else 0.,uIris=tuple(ey.get('iris',(0,0,0))),uLook=tuple(look)))
        if C.get('brow'):
            bh=sx[2]*1.42+.045*min(browup,1.6); bp=np.array([np.interp(bh,ey['bh'],ey['bp'][:,i]) for i in range(3)]); bn=np.array([np.interp(bh,ey['bh'],ey['bn'][:,i]) for i in range(3)])+ey['n']*.35; bn/=np.linalg.norm(bn)
            M=frame_from(bp+bn*.040+(pos-ey['p'])+np.array([ey['side']*-.004,0,0]),bn,(.062,.055,.095),roll=ey['side']*(brow[0])+brow[1]); e.part('brow','matte',M,D,hw=1.,root=root,noshadow=True,col=srgb(C.get('browcol','5a3a20')))
    p,n=C['mouthp']
    if C.get('beak'):
        if mouth>.04: e.part('ball','matte',T(0,p[1]+.045,p[2]-.012-mouth*.028)@np.diag([.098,.095,.02+.055*mouth,1.]),D,hw=1.,root=root,noshadow=True,col=(.42,.03,.045))
    else:
        w=C.get('mouthw',.09)
        if mouth>.07: e.part('mouth','mouth',frame_from(p+n*.028+np.array([0,0,.012]),n,(w*(.75+.35*mouth),.3,w*(.35+1.15*mouth))),D,hw=1.,root=root,noshadow=True,col=(0.,0,0))
        elif smile: e.part('smile','matte',frame_from(p+n*.030,n,(w*.95,.12,w*.72)),D,hw=1.,root=root,noshadow=True)
EGGS=dict(red=('e5262c','ff8f86','fff3df',0),blue=('2766e8','8cc0ff','ffffff',1),green=('2fae3e','b6ee6a','fff9c9',2),orange=('ff7d14','ffc24a','fff1cf',3),purple=('7d3fe0','c79bff','ffe98a',3),pink=('ff5fa6','ffc4de','ffffff',4),yellow=('ffc814','fff0a0','ffffff',6),rainbow=('ff5fa6','ffe14a','4ac3ff',2))
def draw_egg(e,color,x=0,y=0,z=0,scale=1.42,sq=1.,tilt=(0,0),yaw=0.,crack=0.,half=0,zc=.60,shadow=1.,off=None,glow=0.,spin=(0,0)):
    a,b,c,p=EGGS[color]; root=T(x,y,z)@Rx(tilt[1])@Ry(tilt[0])@Rz(yaw)@np.diag([scale*.86]*2+[scale,1.]); 
    if off is not None: root=T(*off)@T(x,y,z+scale*.75)@Rx(spin[1])@Ry(spin[0])@T(0,0,-scale*.75)@Rz(yaw)@np.diag([scale*.86]*2+[scale,1.])
    if half!=1: e.blob(x,y,.40*scale*(1+z*.5),.9*shadow*max(0,1-z*.75))
    e.part('egg','egg',np.eye(4),dict(sq=sq,h=1.),root=root,u=dict(uC1=tuple(srgb(a)),uC2=tuple(srgb(b)),uC3=tuple(srgb(c)),uPat=p,uCrack=crack,uHalf=half,uZc0=zc,uGlow=glow))
