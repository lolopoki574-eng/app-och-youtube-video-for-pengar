"""Renderer on software OpenGL. Still pictures from Blender become a stage with depth, and the skinned characters are lit, shaded and hidden by it."""
import os; os.environ.setdefault('LP_NUM_THREADS','1')
import numpy as np,moderngl as mg,pickle,json,cv2,math
ROOT=os.path.dirname(os.path.abspath(__file__)); from models import srgb,frame,R_,ballg,tube,lathe,hat,xf,join
NB=34; NOCAV=(0.,)*16
VS_TF=f'''#version 330
in vec3 pos,nrm; in vec4 bi,bw; out vec3 wP,wN; uniform mat4 uB[{NB}]; uniform float uJaw,uPuff; uniform vec4 uMc; uniform vec2 uBend;
void main(){{ vec3 p=pos; if(uJaw!=0.){{ float w=smoothstep(uMc.z+.015,uMc.z-.075,p.z)*smoothstep(uMc.w*2.3,uMc.w*.6,abs(p.x))*smoothstep(uMc.y+.34,uMc.y+.08,p.y)*smoothstep(uMc.z-.34,uMc.z-.13,p.z); p.z-=uJaw*w; p.y-=uJaw*.12*w; }}
 if(uPuff!=0.){{ vec2 q=vec2(abs(p.x)-uMc.w*1.9,p.z-uMc.z-.03); p+=nrm*uPuff*exp(-dot(q,q)*70.)*smoothstep(uMc.y+.34,uMc.y+.10,p.y); }}
 mat4 M=uB[int(bi.x+.5)]*bw.x+uB[int(bi.y+.5)]*bw.y+uB[int(bi.z+.5)]*bw.z+uB[int(bi.w+.5)]*bw.w; wP=(M*vec4(p,1.)).xyz; vec3 a=M[0].xyz,b=M[1].xyz,c=M[2].xyz; wN=normalize(mat3(cross(b,c),cross(c,a),cross(a,b))*nrm); if(dot(a,cross(b,c))<0.) wN=-wN; }}'''
VS_LT='''#version 330
in vec3 wP,wN; in float ao; out vec4 lit; uniform sampler2DShadow uSM; uniform mat4 uL; uniform vec3 uSun,uSunC,uSH[9],uEye; uniform float uWrap,uRim,uSoft; uniform vec4 uOc[40]; uniform int uNO; uniform float uAmb; uniform vec3 uFill;
const vec2 PD[12]=vec2[](vec2(-.326,-.406),vec2(-.840,-.074),vec2(-.696,.457),vec2(-.203,.621),vec2(.962,-.195),vec2(.473,-.480),vec2(.519,.767),vec2(.185,-.893),vec2(.507,.064),vec2(.896,.412),vec2(-.322,-.933),vec2(-.792,-.598));
vec3 sh(vec3 n){ return uSH[0]+uSH[1]*n.y+uSH[2]*n.z+uSH[3]*n.x+uSH[4]*n.x*n.y+uSH[5]*n.y*n.z+uSH[6]*(3.*n.z*n.z-1.)+uSH[7]*n.x*n.z+uSH[8]*(n.x*n.x-n.y*n.y); }
void main(){ vec3 n=normalize(wN); vec4 q=uL*vec4(wP+n*.022,1.); vec3 s=q.xyz*.5+.5; float v=0.; for(int i=0;i<12;i++) v+=texture(uSM,vec3(s.xy+PD[i]*uSoft,s.z-.0011)); v/=12.;
 float o=1.; for(int i=0;i<uNO;i++){ vec3 d=uOc[i].xyz-wP; float l2=dot(d,d); float r=uOc[i].w; o*=1.-.62*clamp(dot(n,d)/sqrt(l2),0.,1.)*min(1.,r*r/l2); }
 float nl=dot(n,uSun); float w=clamp((nl+uWrap)/(1.+uWrap),0.,1.); w=w*w*(1.-uWrap*.35)+w*uWrap*.35; vec3 tint=mix(vec3(1.),vec3(1.10,.93,.86),smoothstep(.55,.0,w)*uWrap*1.4); float a=ao*o; vec3 V=normalize(uEye-wP); float f=pow(1.-max(dot(n,V),0.),3.2);
 vec3 amb=max(sh(n),vec3(.02))*uAmb; vec3 up=max(sh(normalize(n+vec3(0,0,.55))),vec3(.02))*uAmb; lit=vec4(uSunC*w*tint*v+amb*mix(a,1.,.10)+(up*.55+uSunC*.10*v)*f*uRim*mix(a,1.,.35)+uFill*(.35+.65*max(dot(n,V),0.))*mix(a,1.,.45),v); }'''
VS_M='''#version 330
in vec3 wP,wN,pos,cA,cB; in float mk,ao,fur; in vec4 lit; out vec3 vP,vN,vR,vA,vB; out vec4 vL; out float vM,vH,vF,vO; uniform mat4 uVP; uniform float uShells,uFS; uniform vec3 uWind;
void main(){ float h=uShells>0.?(float(gl_InstanceID)+1.)/uShells:0.; vec3 P=wP+(wN*h+(uWind+vec3(0,0,-.32))*h*h)*fur*uFS; vP=P;vN=wN;vR=pos;vA=cA;vB=cB;vL=lit;vM=mk;vH=h;vF=fur;vO=ao; gl_Position=uVP*vec4(P,1.); }'''
FC='''#version 330
in vec3 vP,vN,vR,vA,vB; in vec4 vL; in float vM,vH,vF,vO; out vec4 o; uniform vec3 uEye,uSun,uSunC,uCol; uniform float uUseCol,uT; uniform sampler2D uEnv; uniform sampler3D uNz; uniform vec4 uCk0,uCk1; uniform vec3 uCkC; uniform vec4 uMo; uniform vec3 uMc,uLipC; uniform float uCkA; uniform mat4 uCav;
bool cav(){ vec4 q=uCav*vec4(vP,1.); return dot(q.xyz,q.xyz)<q.w; }      // inside the mouth's hollow: nothing of the neck or the shirt may show there
vec3 env(vec3 r,float l){ float u=atan(r.x,r.y)/6.2831853+.5; float v=acos(clamp(r.z,-1.,1.))/3.14159265; return textureLod(uEnv,vec2(u,1.-v),l).rgb; }
vec3 alb(){ vec3 a=mix(vA,vB,smoothstep(-.035,.035,vM)); a=uUseCol>.5?uCol:a; if(uCk0.w>0.){ float k=exp(-pow(distance(vR,uCk0.xyz)/uCk0.w,2.)*1.7)+exp(-pow(distance(vR,uCk1.xyz)/uCk1.w,2.)*1.7); a=mix(a,uCkC,clamp(k,0.,1.)*uCkA); } return a; }
vec3 spec(vec3 n,vec3 V,float gl,float ks,float ek){ vec3 H=normalize(V+uSun); float s=pow(max(dot(n,H),0.),gl)*(gl+2.)*.04; float f=.04+.96*pow(1.-max(dot(n,V),0.),5.); return uSunC*s*ks*vL.w+env(reflect(-V,n),gl>120.?1.:3.)*f*ek; }
// the mouth is a shape in the face's own coordinates: negative inside, and mx says how far along the lip we are
float mth(out float mx,out vec2 q){ q=vec2(0); mx=2.; if(uMo.x<=0.||vR.y>uMc.y+.26) return 9.; q=vR.xz-uMc.xz; float u=q.x/uMo.x; mx=abs(u); float k=max(0.,1.-min(u*u,1.)); float pr=sqrt(k); float c=uMo.z*u*u*(1.-.8*uMo.w); float t=c+uMo.y*mix(.13,.42,uMo.w)*pr+.0015,b=c-uMo.y*mix(pow(k,.56),pr,uMo.w)-.0015; float d=max(b-q.y,q.y-t); float e=(mx-1.)*uMo.x; return mx>1.?length(vec2(e,abs(q.y-uMo.z))):max(d*mix(1.,.62,smoothstep(.45,1.,mx)),e); }
bool inside(){ return vH==0.&&uMo.x>0.&&uMo.y>.012&&dot(vN,uEye-vP)<0.&&distance(vR.xz,uMc.xz)<.42; }
vec3 bagc(){ return vec3(.17,.012,.020)*(vL.rgb*.3+.35); }
vec3 lip(vec3 a,float d,float mx){ float k=smoothstep(.016,.004,d); a=mix(a,uLipC,k*.92*smoothstep(1.35,1.0,mx)); return a*(1.-.20*smoothstep(.045,.0,d)); }
'''
FS={}
FS['fur']=FC+'''uniform float uDens; void main(){ if(cav()) discard; float al=1.; float mx; vec2 q; float d=mth(mx,q); if(d<0.&&uMo.y>.012) discard; if(inside()){ o=vec4(bagc(),1.); return; } float n=texture(uNz,vR*uDens).r; if(vH>0.){ float th=.10+.86*vH; al=smoothstep(th-.055,th+.075,n); if(al<.02||d<.02) discard; }
 vec3 a=alb(); if(vH==0.) a=lip(a,d,mx); float cl=texture(uNz,vR*2.3).r; float kf=clamp(vF/.040,0.,1.); float s=vF>.0008?mix(1.,mix(.66,1.12,vH)*(.92+.16*n),.35+.65*kf):1.; o=vec4(a*(.94+.12*cl)*vL.rgb*s*al,al); }'''
FS['skin']=FC+'''void main(){ if(cav()) discard; float mx; vec2 q; float d=mth(mx,q); if(d<0.&&uMo.y>.012) discard; if(inside()){ o=vec4(bagc(),1.); return; } vec3 a=lip(alb(),d,mx); a*=.96+.08*texture(uNz,vR*3.).r; vec3 n=normalize(vN); vec3 V=normalize(uEye-vP); if(dot(n,V)<0.) n=-n; o=vec4(a*vL.rgb+spec(n,V,30.,.42,.32),1.); }'''
FS['gloss']=FC+'''void main(){ vec3 n=normalize(vN); vec3 V=normalize(uEye-vP); if(dot(n,V)<0.) n=-n; o=vec4(alb()*vL.rgb+spec(n,V,90.,.75,.60),1.); }'''
FS['matte']=FC+'''void main(){ o=vec4(alb()*vL.rgb,1.); }'''
FS['metal']=FC+'''void main(){ vec3 n=normalize(vN); vec3 V=normalize(uEye-vP); if(dot(n,V)<0.) n=-n; vec3 a=alb(); vec3 r=reflect(-V,n); o=vec4(a*vL.rgb*.42+a*env(r,1.6)*.95*mix(vO,1.,.4)+uSunC*pow(max(dot(n,normalize(V+uSun)),0.),160.)*4.*vL.w,1.); }'''
FS['cloth']=FC+'''uniform int uPat; void main(){ if(cav()) discard; vec3 a=alb(); vec3 n=normalize(vN); vec3 V=normalize(uEye-vP); if(dot(n,V)<0.) n=-n; float an=atan(vR.x,-vR.y); vec3 w=abs(n);
 if(uPat==2){ vec2 g=vec2(an*4.6,vR.z*17.); g.x+=.5*mod(floor(g.y),2.); vec2 f=fract(g)-.5; a=mix(vB,vA,smoothstep(.20,.26,length(f*vec2(.82,1.)))); }
 else if(uPat==3){ float s=fract(an*3.2+vR.z*2.); a=mix(vA,vB,smoothstep(.0,.03,s-.62)*smoothstep(.0,.03,.92-s)); }
 else if(uPat==4){ float s=fract(vR.z*8.6+.12); a=mix(vA,vB,smoothstep(.0,.05,s-.50)*smoothstep(.0,.05,.96-s)); }
 float tw; if(uPat==1){ float u=(vR.x+vR.y+vR.z)*150.; tw=.90+.20*texture(uNz,vR*vec3(9.,9.,2.4)).r*.6+.07*sin(u); float e=abs(vM); a*=mix(1.,.94,smoothstep(.2,.0,e)); } else tw=.93+.05*sin(vR.x*210.)*sin(vR.z*210.)+.10*texture(uNz,vR*5.).r;
 float f=pow(1.-max(dot(n,V),0.),2.6); o=vec4(a*vL.rgb*tw+a*vL.rgb*f*.35,1.); }'''
FS['straw']=FC+'''void main(){ vec3 n=normalize(vN); vec3 V=normalize(uEye-vP); if(dot(n,V)<0.) n=-n; float r=length(vR.xy),an=atan(vR.y,vR.x); float bandz=step(.028,vR.z)*step(vR.z,.095)*step(r,.245); float k=vR.z<.026?r:vR.z*1.2; float ring=fract(k*30.); float wv=.5+.5*sin(an*80.+3.14159*floor(k*30.)); vec3 a=mix(vec3(.78,.50,.16),vec3(1.,.80,.36),.25+.55*wv*smoothstep(.0,.25,ring)*smoothstep(1.,.75,ring)+.2*texture(uNz,vR*6.).r); a=mix(a,vec3(.80,.045,.030),bandz); o=vec4(a*vL.rgb+spec(n,V,20.,.12,.1),1.); }'''
# eyes: unit ball, -y is forward
EYE='''uniform vec2 uLook; uniform vec3 uIris; uniform vec4 uLid; uniform float uPup,uEsc; vec3 dirv(vec2 a){ return vec3(sin(a.x)*cos(a.y),-cos(a.x)*cos(a.y),sin(a.y)); }
float phi(vec3 q){ float c=cos(uLid.z),s=sin(uLid.z); q=vec3(c*q.x+s*q.z,q.y,-s*q.x+c*q.z); return atan(q.z,-q.y); }
'''
FS['eye']=FC+EYE+'''void main(){ vec3 q=normalize(vR); if(q.y>.3) discard; vec3 g=dirv(uLook); float a=acos(clamp(dot(q,g),-1.,1.)); vec3 n=normalize(vN); vec3 V=normalize(uEye-vP); float ph=phi(q);
 float lum=dot(vL.rgb,vec3(.3,.55,.15)); vec3 L=mix(vL.rgb,vec3(lum),.55); vec3 sc=mix(vec3(.97,.965,.975),vec3(.93,.80,.78),smoothstep(.75,1.15,length(q.xz*vec2(1.,.8))/.9)*.7); float ir=.655*uEsc,pu=.375*uPup*uEsc;
 vec3 t=normalize(q-g*dot(q,g)+1e-5); vec3 ux=normalize(cross(g,vec3(0,0,1))); vec3 uz=cross(ux,g); float th=atan(dot(t,uz),dot(t,ux)); float st=texture(uNz,vec3(cos(th)*.9,sin(th)*.9,a*.35)).r; float dn=dot(t,uz)*a/ir;
 vec3 ic=uIris*(.62+.60*smoothstep(.55,-.9,dn))*(.80+.42*st)+uIris*uIris*1.1*smoothstep(.2,-1.,dn); ic=mix(ic,uIris*.16,smoothstep(ir*.80,ir*.985,a)); ic=mix(vec3(.006,.005,.008),ic,smoothstep(pu-.035,pu+.03,a)); vec3 c=mix(ic,sc,smoothstep(ir-.018,ir+.022,a));
 float sh=smoothstep(-.02,.42,uLid.x-ph)*.55+.45; sh*=smoothstep(-.02,.22,ph-uLid.y)*.35+.65; c*=(L*.92+.05)*sh; vec3 h1=normalize(g*.75+vec3(-.30,-.42,.42)),h2=normalize(g*.80+vec3(.27,-.42,-.30)); float k1=smoothstep(.985,.990,dot(q,h1)*1.0),k2=smoothstep(.9945,.9968,dot(q,h2)); float fr=.03+.6*pow(1.-max(dot(n,V),0.),4.); c+=env(reflect(-V,n),1.5)*fr*.5*sh; float ex=clamp(lum*1.1,.45,1.25); c=mix(c,vec3(1.18)*ex,max(k1,k2*.75)); o=vec4(c,1.); }'''
FS['lid']=FC+EYE+'''uniform float uLash; void main(){ vec3 q=normalize(vR); float ph=phi(q); float up=ph-uLid.x,lo=uLid.y-ph; if((up<0.&&lo<0.)||q.y>.35) discard; vec3 a=uCol; float w=.085*(.55+.45*smoothstep(1.,.3,abs(q.x)))*uLash; if(up>=0.) a=mix(vec3(.030,.014,.016),a*(1.-.22*smoothstep(.45,.0,up)),smoothstep(w*.75,w,up)); else a=mix(a*.62,a,smoothstep(.0,.07,lo)); o=vec4(a*vL.rgb,1.); }'''
FS['bag']=FC+'''void main(){ vec3 q=normalize(vR); float d=clamp(-q.y*.8+.35,0.,1.); vec3 c=mix(vec3(.10,.008,.014),vec3(.36,.035,.050),d*(.45+.55*smoothstep(.5,-.8,q.z))); o=vec4(c*(vL.rgb*.55+.25),1.); }'''
FS['bagi']=FS['bag'].replace('void main(){','void main(){ if(dot(normalize(vN),uEye-vP)>0.) discard;')      # hollow: only the far wall is drawn, so tongue and teeth show
FS['tongue']=FC+'''void main(){ vec3 n=normalize(vN); vec3 V=normalize(uEye-vP); float g=smoothstep(.13,.0,abs(vR.x))*smoothstep(-.2,.6,vR.z); vec3 a=vec3(.93,.235,.265)*(1.-.22*g); o=vec4(a*(vL.rgb*.62+.20)+spec(n,V,40.,.25,.25),1.); }'''
FS['teeth']=FC+'''void main(){ vec3 n=normalize(vN); vec3 V=normalize(uEye-vP); o=vec4(vec3(.97,.96,.93)*(vL.rgb*.62+.24)*(.86+.14*smoothstep(1.,-.6,vR.z))+spec(n,V,90.,.4,.4),1.); }'''
FS['tex']=FC+'''uniform sampler2D uTx; void main(){ vec4 t=texture(uTx,vA.xy); if(t.a<.5) discard; vec3 n=normalize(vN); vec3 V=normalize(uEye-vP); if(dot(n,V)<0.) n=-n; o=vec4(t.rgb*vL.rgb+spec(n,V,30.,.12,.12),1.); }'''
FS['water']=FC+'''void main(){ vec3 n=normalize(vN); vec3 V=normalize(uEye-vP); vec3 a=uCol; o=vec4(a*vL.rgb*.6+env(reflect(-V,n),1.)*(.10+.7*pow(1.-max(dot(n,V),0.),3.))+uSunC*pow(max(dot(n,normalize(V+uSun)),0.),200.)*6.,1.); }'''
VQ='#version 330\nin vec2 p; out vec2 uv; void main(){ uv=p*.5+.5; gl_Position=vec4(p,0,1); }'
VS_PL='''#version 330
in vec2 uv0; in float z0,zm; out vec2 uv; out float vm,vz; uniform mat4 uVP; uniform vec3 uC,uF,uRr,uU; void main(){ uv=uv0; vm=zm; vz=z0; vec2 n=uv0*2.-1.; gl_Position=uVP*vec4(uC+z0*(uF+uRr*n.x+uU*n.y),1.); }'''
FS_PL='''#version 330
in vec2 uv; in float vm,vz; layout(location=0) out vec4 o; uniform sampler2D uT,uZ,uS; uniform mat4 uVP; uniform vec3 uC,uF,uRr,uU; uniform float uCut,uNE; void main(){ if(uCut>0.){ float a=length(dFdx(uv)*vec2(1.7778,1.)),b=length(dFdy(uv)*vec2(1.7778,1.)); if(max(a,b)>uCut*min(a,b)) discard; } vec4 c=texture(uT,uv); float z=texture(uZ,uv).r; if(uNE>0.){ vec2 px=.75/vec2(textureSize(uZ,0)); float zn=min(min(texture(uZ,uv+vec2(px.x,0.)).r,texture(uZ,uv-vec2(px.x,0.)).r),min(texture(uZ,uv+vec2(0.,px.y)).r,texture(uZ,uv-vec2(0.,px.y)).r)); if(zn<z*.985) c=texelFetch(uT,ivec2(uv*vec2(textureSize(uT,0))),0); } if(c.a<.02) discard; if(z<vm || (vm<-.005 && (texture(uS,uv).g<.5 ? vz<z*(1.+vm) : vz>z*(1.-1.6*vm)))) discard; vec2 n=uv*2.-1.; vec4 q=uVP*vec4(uC+z*(uF+uRr*n.x+uU*n.y),1.); gl_FragDepth=clamp(q.z/q.w*.5+.5,0.,.9999999); o=vec4(c.rgb/max(c.a,.02),texture(uS,uv).r); }'''
FS_SH='''#version 330
in vec2 uv; out vec4 o; uniform sampler2D uD; uniform sampler2DShadow uSM; uniform mat4 uIV,uL; uniform vec4 uOc[96]; uniform int uNO; uniform float uSoft;
void main(){ float d=texture(uD,uv).r; vec4 q=uIV*vec4(vec3(uv,d)*2.-1.,1.); vec3 P=q.xyz/q.w; vec4 l=uL*vec4(P,1.); vec3 s=l.xyz*.5+.5; float v=1.; if(s.x>0.&&s.x<1.&&s.y>0.&&s.y<1.&&s.z<1.){ v=0.; ivec2 ip=ivec2(gl_FragCoord.xy)&3; float a=float((ip.x*5+ip.y*7+((ip.x^ip.y)&1)*3)&15)/16.*6.283; for(int i=0;i<20;i++){ float r=sqrt((float(i)+.5)/20.); float t=float(i)*2.39996+a; v+=texture(uSM,vec3(s.xy+vec2(cos(t),sin(t))*r*uSoft,s.z-.0016)); } v/=20.; }
 float k=1.; for(int i=0;i<uNO;i++){ vec3 e=uOc[i].xyz-P; float l2=dot(e,e),r=uOc[i].w; if(l2<r*r*30.) k*=1.-.72*clamp(e.z/sqrt(l2)*.62+.38,0.,1.)*min(1.,r*r/l2)*smoothstep(30.,9.,l2/(r*r)); } o=vec4(1.-v,k,0,1); }'''
FS_HB='''#version 330
in vec2 uv; out vec4 o; uniform sampler2D uT,uD; uniform vec2 uPx; void main(){ float d0=1.-texture(uD,uv).r; vec2 s=vec2(0); float w=0.; for(int i=0;i<4;i++) for(int j=0;j<4;j++){ vec2 p=uv+uPx*(vec2(i,j)-1.5); float d=1.-texture(uD,p).r; float k=exp(-abs(d/max(d0,1e-7)-1.)*60.)+1e-4; s+=k*texture(uT,p).rg; w+=k; } o=vec4(s/w,0,1); }'''
FS_CP='''#version 330
in vec2 uv; out vec4 o; uniform sampler2D uT,uB1,uB2,uH,uD; uniform vec4 uDof; uniform vec3 uSunK; uniform float uNear,uFar; uniform vec4 uKeep;
void main(){ float d=texture(uD,uv).r; float z=2.*uNear*uFar/(uFar+uNear-(d*2.-1.)*(uFar-uNear)); vec4 c=texture(uT,uv); vec4 b1=texture(uB1,uv),b2=texture(uB2,uv); float k=clamp(abs(1./z-1./uDof.x)*uDof.x-uDof.z,0.,1.)*uDof.y; vec3 r=k<1.?mix(c.rgb,b1.rgb,clamp(k,0.,1.)):mix(b1.rgb,b2.rgb,clamp(k-1.,0.,1.)); vec2 h=texture(uH,uv).rg; float f=mix(c.a,b1.a,clamp(k,0.,1.)); vec3 m=vec3(1.)-uSunK*f*h.r; o=vec4(r*max(m,vec3(.0))*h.g,1.); }'''
FS_BL='''#version 330
in vec2 uv; out vec4 o; uniform sampler2D uT; uniform vec2 uS; uniform float uTh; void main(){ vec4 s=vec4(0); float w=0.; for(int i=-6;i<=6;i++){ float g=exp(-float(i*i)/14.); vec4 c=texture(uT,uv+uS*float(i)); if(!(c.r+c.g+c.b+c.a<4000.&&c.r+c.g+c.b>-9.)) c=vec4(0); if(uTh>0.) c.rgb*=smoothstep(uTh,uTh+.35,max(c.r,max(c.g,c.b))); s+=c*g; w+=g; } o=s/w; }'''
VS_P='''#version 330
in vec2 q; in vec4 pS,rx,col; out vec2 uv; out vec4 vc; flat out float ad; uniform mat4 uV,uP; void main(){ vec2 c=q*vec2(rx.y,1.)*pS.w; float s=sin(rx.x),k=cos(rx.x); c=vec2(c.x*k-c.y*s,c.x*s+c.y*k); vec4 v=uV*vec4(pS.xyz,1.); v.xy+=c; gl_Position=uP*v; float i=rx.z; uv=(q*vec2(.5,-.5)+.5+vec2(mod(i,4.),floor(i/4.)))/4.; vc=col; ad=rx.w; }'''
FS_P='''#version 330
in vec2 uv; in vec4 vc; flat in float ad; out vec4 o; uniform sampler2D uAt; void main(){ vec4 t=texture(uAt,uv); float a=t.a*vc.a; if(a<.004) discard; o=vec4(t.rgb/max(t.a,1e-3)*vc.rgb*a,a*(1.-ad)); }'''
VS_FG='''#version 330
in vec2 p; out vec2 uv; uniform mat4 uVP; uniform vec3 uC,uF,uRr,uU; void main(){ uv=p*.5+.5; gl_Position=uVP*vec4(uC+2.4*(uF+uRr*p.x+uU*p.y),1.); }'''
FS_FG='#version 330\nin vec2 uv; out vec4 o; uniform sampler2D uT; uniform float uK; void main(){ o=texture(uT,uv)*uK; }'
FS_F='''#version 330
in vec2 uv; out vec4 o; uniform sampler2D uC,uG; uniform vec2 uPx; uniform float uExp,uVig,uBloom,uSat; uniform vec3 uGrade; uniform vec4 uFlash,uIris; uniform float uAsp;
vec3 neu(vec3 c){ c=max(c,0.); float x=min(c.r,min(c.g,c.b)); float of=x<.08?x-6.25*x*x:.04; c-=of; float p=max(c.r,max(c.g,c.b)); if(p<.76) return c; float d=.24; float n=1.-d*d/(p+d-.76); c*=n/p; float g=1.-1./(.15*(p-n)+1.); return mix(c,vec3(n),g); }
vec4 ok(vec2 p){ vec3 c=texture(uC,p).rgb; return (c.r+c.g+c.b<4000.&&c.r+c.g+c.b>-9.)?vec4(c,1.):vec4(0); }
void main(){ vec4 q4=ok(uv+uPx*vec2(.35,.15))+ok(uv+uPx*vec2(-.15,.35))+ok(uv+uPx*vec2(-.35,-.15))+ok(uv+uPx*vec2(.15,-.35)); if(q4.a<.5) q4=ok(uv+uPx*vec2(2.,0.))+ok(uv-uPx*vec2(2.,0.))+ok(uv+uPx*vec2(0.,2.))+ok(uv-uPx*vec2(0.,2.)); vec3 r=q4.rgb/max(q4.a,1.); r+=texture(uG,uv).rgb*uBloom; r*=uExp*uGrade; vec2 n=uv*2.-1.; float v=dot(n*.62,n*.62); r*=1.-uVig*v*v; float l=dot(r,vec3(.2126,.7152,.0722)); r=mix(vec3(l),r,uSat); r=mix(r,uFlash.rgb,uFlash.a); r=neu(r); r=mix(r*12.92,1.055*pow(max(r,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,r)); if(uIris.w>0.){ float d=length((uv-uIris.xy)*vec2(uAsp,1.)); r*=smoothstep(uIris.z+.004,uIris.z-.004,d); } float dz=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5; o=vec4(r+dz/255.,1.); }'''
def persp(fovx,asp,n,f): t=math.tan(math.radians(fovx)/2); P=np.zeros((4,4)); P[0,0]=1/t;P[1,1]=asp/t;P[2,2]=-(f+n)/(f-n);P[2,3]=-2*f*n/(f-n);P[3,2]=-1; return P
def lookat(e,c,u=(0,0,1)): e=np.array(e,float);f=np.array(c,float)-e;f/=np.linalg.norm(f);s=np.cross(f,u);s/=np.linalg.norm(s);u=np.cross(s,f);M=np.eye(4);M[0,:3]=s;M[1,:3]=u;M[2,:3]=-f;M[:3,3]=-M[:3,:3]@e;return M
def sh9(p):
    h,w=p.shape[:2]; v=(np.arange(h)+.5)/h; u=(np.arange(w)+.5)/w; th=np.pi*v; ph=(u-.5)*2*np.pi; S=np.sin(th)[:,None]; d=np.stack([S*np.sin(ph)[None],S*np.cos(ph)[None],np.broadcast_to(np.cos(th)[:,None],(h,w))],-1); dw=(2*np.pi/w)*(np.pi/h)*S; x,y,z=d[...,0],d[...,1],d[...,2]
    Y=[.282095*np.ones_like(x),.488603*y,.488603*z,.488603*x,1.092548*x*y,1.092548*y*z,.315392*(3*z*z-1),1.092548*x*z,.546274*(x*x-y*y)]; A=[np.pi]+[2*np.pi/3]*3+[np.pi/4]*5; k=[.282095]+[.488603]*3+[1.092548,1.092548,.315392,1.092548,.546274]
    return np.array([np.sum(p*(Y[i]*dw)[...,None],(0,1))*A[i]*k[i]/np.pi for i in range(9)])
def desat(c,k): l=(c*np.array([.2126,.7152,.0722])).sum(1,keepdims=True); return c*(1-k)+l*k
def brown(a,z,C0):
    "the puddle mirrors a lot of sky: make it chocolate"
    h,w=z.shape; F=np.array(C0['look'],float)-np.array(C0['pos'],float); F/=np.linalg.norm(F); R=np.cross(F,[0,0,1.]); R/=np.linalg.norm(R); U=np.cross(R,F); t=math.tan(math.radians(C0['fov'])/2); nx=(np.arange(w)+.5)/w*2-1; ny=1-(np.arange(h)+.5)/h*2
    P=[C0['pos'][i]+z*(F[i]+R[i]*t*nx[None]+U[i]*t*h/w*ny[:,None]) for i in range(3)]; x,y=(P[0]-.7)/3.05,(P[1]-.9)/1.58; an=np.arctan2(y,x); rr=1+.07*np.sin(an*3+1)+.05*np.sin(an*5); m=((np.hypot(x,y)<rr*1.02)&(np.abs(P[2]+.045)<.016)).astype('f4'); m=cv2.GaussianBlur(m,(0,0),1.2)[...,None]
    l=(a[...,:3]@np.array([.25,.65,.10],'f4'))[...,None]; b=a.copy(); b[...,:3]=a[...,:3]*(1-m)+m*(.30*a[...,:3]*np.array([1.1,.80,.55],'f4')+.70*l*np.array([1.32,.74,.40],'f4')); return b
def srgbf(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
# light on the characters per place: (sun desaturation, sun gain, bounce desaturation, bounce gain)
CHL=dict(hay=(.35,.62,.60,.62),eve=(.45,1.10,.55,1.18)); CH0=(0,1.0,.50,1.10)
VF='3f 3f 3f 3f 1f 1f 1f 4f 4f'; VN=['pos','nrm','cA','cB','mk','ao','fur','bi','bw']; SZ=[12,12,12,12,4,4,4,16,16]
def fmt(use): f=[];n=[]
def layout(names,use):
    f=[];n=[]
    for k,t,s in zip(VN,VF.split(),SZ):
        if k in use and k in names: f.append(t); n.append(k)
        else: f.append(f'{s}x')
    return ' '.join(f),n
def simple(g,c='ffffff',fur=0.):
    V,N,F,a=g; n=len(V); z=np.zeros((n,8),'f4'); z[:,4]=1; return dict(v=np.hstack([V,N,np.tile(srgb(c),(n,2)),np.full((n,1),-1.),a[:,None],np.full((n,1),fur),z]).astype('f4'),f=F.astype('i4'))
def grown(a,z,valid,K=131):
    "flowers on the ground: where they are, and the ground behind them, in depth and colour. Grass is left alone: it may stretch, nobody sees that"
    k=np.ones((K,K),'u1'); d=cv2.dilate(np.where(valid,z,0).astype('f4'),k); zc=cv2.erode(np.where(d>0,d,1e4).astype('f4'),k); zc=np.where(valid,np.maximum(zc,z),z); rgb=a[...,:3]; ch=rgb/(rgb.sum(-1)+1e-4)[...,None]; up=valid&(z<zc*.985)&(z<26)
    if not up.any(): return up,z,a
    gr=np.median(ch[up],0); odd=np.abs(ch-gr).sum(-1)>.27; M=up&odd; M=cv2.morphologyEx(M.astype('u1'),cv2.MORPH_OPEN,np.ones((3,3),'u1')); n,lab,st,_=cv2.connectedComponentsWithStats(M,connectivity=8); keep=np.zeros(n,'u1'); keep[1:]=(st[1:,4]>=14)&(st[1:,2]<190)&(st[1:,3]<190); M=keep[lab]
    M=(cv2.dilate(M,np.ones((5,5),'u1'))>0)&valid&(z<zc*.990); zc=np.where(M,zc,z); m=cv2.dilate(M.astype('u1'),np.ones((7,7),'u1'))>0; c=a.copy(); todo=m.copy(); no=(m|~valid).astype('u1')
    for r in(14,22,34,50,70,100,140):
        for dx,dy in((1,.1),(-1,-.1),(.8,.5),(-.8,.5),(.8,-.5),(-.8,-.5)):
            if not todo.any(): break
            T=np.float32([[1,0,round(dx*r)],[0,1,round(dy*r)]]); g=lambda im,b: cv2.warpAffine(im,T,(a.shape[1],a.shape[0]),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_CONSTANT,borderValue=b); ok=todo&(g(no,1)==0); c[ok]=g(a,0)[ok]; todo&=~ok
    q=cv2.GaussianBlur(c,(0,0),1.2); e=cv2.GaussianBlur(m.astype('f4'),(0,0),1.2)[...,None]; return M,zc.astype('f4'),c*(1-e)+q*e
def barnfloor(a,z,C0,l):
    "the yard: discs of the lawn lie in the barn, on top of its floor. Take them away, and let what is below the boards be dark"
    h,w=z.shape; F=np.array(C0['look'],float)-np.array(C0['pos'],float); F/=np.linalg.norm(F); R=np.cross(F,[0,0,1.]); R/=np.linalg.norm(R); U=np.cross(R,F); t=math.tan(math.radians(C0['fov'])/2); nx=(np.arange(w)+.5)/w*2-1; ny=1-(np.arange(h)+.5)/h*2
    P=[C0['pos'][i]+z*(F[i]+R[i]*t*nx[None]+U[i]*t*h/w*ny[:,None]) for i in range(3)]; m=(P[1]>5.62)&(P[1]<11.5)&(np.abs(P[0])<4.)&(P[2]<.12)&(a[...,3]>.5); a=a.copy(); z=z.copy()
    if l=='ground':
        for x0,x1,y0,y1,d in((798,834,1018,1084,40),(1486,1524,1013,1058,42)): a[y0:y1,x0:x1]=a[y0:y1,x0+d:x1+d]; z[y0:y1,x0:x1]=z[y0:y1,x0+d:x1+d]; m[y0:y1,x0:x1]=m[y0:y1,x0+d:x1+d]      # two flowers stand where the doors swing: grass there instead
        a[m]=(.012,.006,.003,1.); z[m]*=1.05; return a,z
    k=(m&(a[...,:3].sum(-1)<.004)).astype('u1'); k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((3,3),'u1')); k=cv2.dilate(k,np.ones((7,7),'u1'))&m.astype('u1')
    y0,y1=np.flatnonzero(k.any(1))[[0,-1]]+(-24,24); q=a[y0:y1,:,:3]; f=cv2.inpaint((np.sqrt(np.clip(q,0,1))*255+.5).astype('u1'),k[y0:y1],9,cv2.INPAINT_TELEA).astype('f4')/255; e=cv2.GaussianBlur(k[y0:y1].astype('f4'),(0,0),1.)[...,None]; a[y0:y1,:,:3]=q*(1-e)+cv2.GaussianBlur(f*f,(0,0),1.)*e; return a,z
def hayfix(a,z,l):
    "the hay barn: close the gaps between the boards (they shone blue and green), a real view behind the window, and no shovel that looks like a black box"
    a=a.copy(); z=z.copy()
    if l=='mid':
        a[430:836,890:972]=0; z[430:836,890:972]=1000.; q=a[430:884,1990:2072]; d=(q[...,3]>0)&(q[...,:3].sum(-1)<.07); d=cv2.dilate(d.astype('u1'),np.ones((3,3),'u1'))>0; q[d]=0; z[430:884,1990:2072][d]=1000.
        y0=1040; q=a[y0:]; k=((q[...,3]>.5)&(q[...,:3].sum(-1)<.05)).astype('u1'); f=cv2.inpaint((np.sqrt(np.clip(q[...,:3],0,1))*255+.5).astype('u1'),cv2.dilate(k,np.ones((3,3),'u1')),7,cv2.INPAINT_TELEA).astype('f4')/255; q[k>0,:3]=(.55*f*f)[k>0]; return a,z          # the straw lies in a black rim
    X0,X1,Y0,Y1=1512,1842,352,646; m=((z>16.6)|(a[...,3]<.5)|((a[...,2]>.62*a[...,0])&(a[...,2]>.02))); m[1010:]=False; m[Y0:Y1,X0:X1]=False; m=cv2.dilate(m.astype('u1'),np.ones((3,5),'u1'))>0; m[Y0:Y1,X0:X1]=False; s=m.copy(); s[Y0-2:Y1+2,1484:X0+2]=False; a[s]=(.036,.014,.007,1.); z[m]=16.40; a[Y0-4:Y1+4,1482:X0+2]=a[Y0-4:Y1+4,1446:X0-34]; z[Y0-4:Y1+4,1482:X0]=16.40
    f=np.zeros_like(a); f[1010:]=((a[1010:,:,1]>a[1010:,:,0]*.96)&(a[1010:,:,1]>.02))[...,None]; f=cv2.dilate(f[...,0],np.ones((3,3),'u1'))>0; a[f]=(.05,.02,.009,1.)
    a[430:836,893:967]=a[430:836,819:893]; h_,w_=Y1-Y0,X1-X0
    g=lambda k: np.load(f'{ROOT}/plates/yard_{k}.npz')['rgb'].astype('f4')[40:664,1060:1760]; S_,G=g('sky'),g('ground'); v=S_[...,:3]*(1-G[...,3:])+G[...,:3]; v=cv2.resize(v,(w_,h_),interpolation=cv2.INTER_AREA); v=cv2.GaussianBlur(v,(0,0),1.2)*1.12+.03; a[Y0:Y1,X0:X1,:3]=v; a[Y0:Y1,X0:X1,3]=1.; z[Y0:Y1,X0:X1]=18.6; return a,z
def sunfix(a,z):
    "the sunflower field: no small flowers where the actors stand, and none cut by the lower edge of the plate (they became long streaks)"
    a=a.copy(); z=z.copy()
    for x0,x1,y0,y1,d in((880,922,1050,1120,60),(643,707,1054,1128,-90),(722,766,1088,1138,60),(1174,1214,1058,1120,60),(212,302,1208,1296,400),(408,582,1208,1296,230),(1044,1216,1208,1296,-300),(1694,1772,1208,1296,-400),(1868,2192,1208,1296,-600)):
        r=16 if y1==1296 else 5; w=np.minimum(1,np.minimum(np.minimum(np.arange(x1-x0)+1,np.arange(x1-x0)[::-1]+1)[None],np.arange(y1-y0)[:,None]+1)/r)[...,None].astype('f4'); a[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-w)+a[y0:y1,x0+d:x1+d]*w; z[y0:y1,x0:x1]=z[y0:y1,x0+d:x1+d]
    return a,z
def rims(a,z,valid,box):
    "far things right beside a near one have got some of its colour: take the colour from a little further away"
    x0,x1,y0,y1=box; q=np.where(valid,z,1e4).astype('f4')[y0:y1,x0:x1]; n=cv2.erode(q,np.ones((7,7),'u1')); bad=(n<q/1.018)&(q<9e3); good=~bad&(q<9e3)&(cv2.dilate(np.where(q<9e3,q,0),np.ones((7,7),'u1'))<q*1.03); _,lab=cv2.distanceTransformWithLabels((~good).astype('u1'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); Y,X=np.mgrid[:q.shape[0],:q.shape[1]]; ly=np.zeros(lab.max()+1,'i4'); lx=ly.copy(); ly[lab[good]]=Y[good]; lx[lab[good]]=X[good]; sy,sx=ly[lab],lx[lab]; m=bad&(q[sy,sx]>q*.985)&(q[sy,sx]<q*1.15); a=a.copy(); c=a[y0:y1,x0:x1]; c[m]=c[sy,sx][m]; return a
BOX=dict(yard=(740,1610,440,1090))        # here everything goes on behind the edge (plate pixels), not only the crowns of trees
def behind(a,z,su,valid,D=120,r=1.10,box=None):
    "where something near hides something far in the same layer: the far thing goes on behind it, mirrored, so that no hole opens when the camera moves. Returns colour, depth and sun of that piece"
    k=2; h,w=z.shape; zs=np.where(valid,z,0).astype('f4')[::k,::k]; v=zs>0; best=np.full(zs.shape,1e6,'f4'); Y,X=np.mgrid[:zs.shape[0],:zs.shape[1]]; Qy,Qx=Y.copy(),X.copy(); lo,hi=np.percentile(zs[v],[.5,99.5])
    if hi<lo*1.15: return None
    for T_ in np.geomspace(lo*1.06,hi*.98,9):
        far=cv2.morphologyEx((v&(zs>T_*r**.5)).astype('u1'),cv2.MORPH_OPEN,np.ones((7,7),'u1'))>0; near=cv2.morphologyEx((v&(zs<T_/r**.5)).astype('u1'),cv2.MORPH_OPEN,np.ones((5,5),'u1'))>0          # cracks and twigs do not count
        if far.sum()<30 or near.sum()<30: continue
        d,lab=cv2.distanceTransformWithLabels((~far).astype('u1'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ly=np.zeros(lab.max()+1,'i4'); lx=ly.copy(); ly[lab[far]]=Y[far]; lx[lab[far]]=X[far]; m=near&(d<D/k)&(d<best); best[m]=d[m]; Qy[m]=ly[lab[m]]; Qx[m]=lx[lab[m]]
    M=best<1e5
    if not M.any(): return None
    up=lambda q: cv2.resize(q.astype('f4'),(w,h),interpolation=cv2.INTER_LINEAR); Mf=(cv2.resize(M.astype('u1'),(w,h),interpolation=cv2.INTER_NEAREST)>0)&valid; y,x=np.mgrid[:h,:w]; qy=cv2.resize(Qy.astype('f4'),(w,h),interpolation=cv2.INTER_NEAREST)*k; qx=cv2.resize(Qx.astype('f4'),(w,h),interpolation=cv2.INTER_NEAREST)*k
    c=np.zeros_like(a); zo=z.copy(); so=su.copy(); todo=Mf.copy(); zq=z[np.clip(qy,0,h-1).astype(int),np.clip(qx,0,w-1).astype(int)]
    for s_ in(1.,.6,.3,.1,0.):
        py=np.clip(qy+(qy-y)*s_+np.sign(qy-y)*3,0,h-1).astype(int); px=np.clip(qx+(qx-x)*s_+np.sign(qx-x)*3,0,w-1).astype(int); zp=z[py,px]; ok=todo&(~valid[py,px]|(np.abs(zp/zq-1)<.12)); c[ok]=a[py,px][ok]; zo[ok]=np.where(valid[py,px],zp,zq)[ok]; so[ok]=su[py,px][ok]; todo&=~ok
    c[todo]=0; gr=cv2.GaussianBlur(c,(0,0),4); gr=((gr[...,1]>1.12*gr[...,0])&(gr[...,1]>1.25*gr[...,2])&(gr[...,3]>.5)&Mf).astype('u1'); gr=cv2.morphologyEx(gr,cv2.MORPH_OPEN,np.ones((25,25),'u1')); gr=(cv2.dilate(gr,np.ones((9,9),'u1'))>0)&Mf
    if box: gr[box[2]:box[3],box[0]:box[1]]=(Mf&(c[...,3]>.4))[box[2]:box[3],box[0]:box[1]]
    c[~gr]=0; Mf=gr          # only the crowns of trees: a house or a sheep would look torn
    zd=cv2.dilate(np.where(Mf&(c[...,3]>.4),zo,0).astype('f4'),np.ones((13,13),'u1')); e=~Mf&valid&(zd>0)&(z>.90*zd); c[e]=a[e]
    if not Mf.any(): return None
    W_=cv2.GaussianBlur((best<D/k-9).astype('f4'),(0,0),4); c*=np.where(Mf,np.clip(up(W_)*1.6-.3,0,1),1.)[...,None]; return c,zo,so
class Engine:
    def __init__(s,W=1920,H=1080,SS=1.5,shells=10):
        s.W,s.H=W,H; s.sw,s.sh=int(W*SS)//2*2,int(H*SS)//2*2; s.N=shells; c=s.c=mg.create_standalone_context(backend='egl'); P=c.program
        s.tf=P(vertex_shader=VS_TF,varyings=['wP','wN']); s.lt=P(vertex_shader=VS_LT,varyings=['lit']); s.pd=P(vertex_shader='#version 330\nin vec3 wP; uniform mat4 uL; void main(){gl_Position=uL*vec4(wP,1.);}',fragment_shader='#version 330\nvoid main(){}')
        s.pr={k:P(vertex_shader=VS_M,fragment_shader=v) for k,v in FS.items()}; s.ppl=P(vertex_shader=VS_PL,fragment_shader=FS_PL); s.psh=P(vertex_shader=VQ,fragment_shader=FS_SH); s.pcp=P(vertex_shader=VQ,fragment_shader=FS_CP); s.phb=P(vertex_shader=VQ,fragment_shader=FS_HB); s.pbl=P(vertex_shader=VQ,fragment_shader=FS_BL); s.pp=P(vertex_shader=VS_P,fragment_shader=FS_P); s.pf=P(vertex_shader=VQ,fragment_shader=FS_F); s.pfg=P(vertex_shader=VS_FG,fragment_shader=FS_FG)
        s.q=c.buffer(np.array([-1,-1,1,-1,-1,1,1,1],'f4').tobytes()); s.vq={k:c.vertex_array(p,[(s.q,'2f','p')]) for k,p in dict(sh=s.psh,hb=s.phb,cp=s.pcp,bl=s.pbl,f=s.pf,fg=s.pfg).items()}
        def tx(w,h,n=4,t='f2',lin=True): x=c.texture((w,h),n,dtype=t); x.filter=(mg.LINEAR,mg.LINEAR) if lin else (mg.NEAREST,mg.NEAREST); x.repeat_x=x.repeat_y=False; return x
        s.dep=c.depth_texture((s.sw,s.sh)); s.dep.compare_func=''; s.dep.filter=(mg.NEAREST,mg.NEAREST); s.dep.repeat_x=s.dep.repeat_y=False; s.t1=tx(s.sw,s.sh); s.t2=tx(s.sw,s.sh); s.f1=c.framebuffer([s.t1],s.dep); s.f2=c.framebuffer([s.t2],s.dep); s.f2n=c.framebuffer([s.t2])
        s.hs=tx(W//2,H//2,2); s.fhs=c.framebuffer([s.hs]); s.hs2=tx(W//2,H//2,2); s.fhs2=c.framebuffer([s.hs2]); s.bx=[tx(W//2,H//2),tx(W//2,H//2),tx(W//4,H//4),tx(W//4,H//4),tx(W//4,H//4),tx(W//4,H//4)]; s.fbx=[c.framebuffer([t]) for t in s.bx]; s.out=c.framebuffer([c.texture((W,H),3)])
        s.sm=c.depth_texture((2560,2560)); s.sm.compare_func='<='; s.sm.filter=(mg.LINEAR,mg.LINEAR); s.sm.repeat_x=s.sm.repeat_y=False; s.fsm=c.framebuffer([],s.sm)
        r=np.random.default_rng(5); n=96; x=np.fft.fftn(r.normal(size=(n,n,n))); f=np.fft.fftfreq(n); k2=f[:,None,None]**2+f[None,:,None]**2+f[None,None,:]**2; x=np.real(np.fft.ifftn(x*np.exp(-k2*62)*(1-np.exp(-k2*160)))); o=np.argsort(x.ravel()); e=np.empty(n**3); e[o]=np.linspace(0,1,n**3); s.nz=c.texture3d((n,n,n),1,(e*255).astype('u1').tobytes()); s.nz.filter=(mg.LINEAR,mg.LINEAR)
        s.me={}; s.tex={}; b=ballg(56,36); s.add('ball',simple(b)); s.add('drp',simple(ballg(16,11))); g,u=hat(); s.add('hat',simple(g)); s.add('hatu',simple(u)); t=np.linspace(-1,1,14); s.add('brow',simple(tube(np.stack([t,0*t,.24*(1-t*t)-.12],1),.21*np.sqrt(np.clip(1-(t*.92)**2,.05,1)),10)))
        s.pbuf=c.buffer(reserve=6000*48); s.vpp=c.vertex_array(s.pp,[(s.q,'2f','q'),(s.pbuf,'4f 4f 4f/i','pS','rx','col')]); s.at=None; s.S=None; s.sets={}; s.begin()
    def atlas(s,path): at=cv2.cvtColor(cv2.imread(path,-1),cv2.COLOR_BGRA2RGBA).astype('f4')/255; at[...,:3]=srgbf(at[...,:3])*at[...,3:]; s.at=s.c.texture((at.shape[1],at.shape[0]),4,at.astype('f2').tobytes(),dtype='f2'); s.at.build_mipmaps(); s.at.filter=(mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR)
    def add(s,name,m): c=s.c; s.me[name]=dict(vb=c.buffer(m['v'].tobytes()),ib=c.buffer(m['f'].tobytes()),n=len(m['v']),pool=[],used=0)
    def image(s,name,im): t=s.c.texture((im.shape[1],im.shape[0]),4,np.ascontiguousarray(im[::-1]).astype('f2').tobytes(),dtype='f2'); t.build_mipmaps(); t.filter=(mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR); s.tex[name]=t
    # ------------------------------------------------ the stage
    def flat(s,sun=(-.55,-.62,.72),bg=(.55,.72,.86)):
        "a plain studio, for looking at characters"
        h,w=128,256; v=(np.arange(h)+.5)/h; p=np.where(v[:,None,None]<.5,np.array([.75,.95,1.25])*(1.1-.6*v[:,None,None]),np.array([.42,.44,.36])); p=np.broadcast_to(p,(h,w,3)).astype('f4').copy(); s.stage('flat',[],p,dict(dir=sun,color=[1,.93,.82],E=3.9),dict(pos=[0,-9,1.35],look=[0,0,.95],fov=32),(0,.95,.4,1.)); s.S['bg']=bg
    def stage(s,name,layers,probe,sun,cam,k):
        c=s.c; e=c.texture((probe.shape[1],probe.shape[0]),3,np.ascontiguousarray(np.roll(probe,0,1)[::-1]).astype('f2').tobytes(),dtype='f2',alignment=1); e.build_mipmaps(); e.filter=(mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR); e.repeat_x=True; e.repeat_y=False; d=np.array(sun['dir'],float); d/=np.linalg.norm(d)
        s.S=dict(name=name,L=layers,env=e,sh=desat(sh9(probe.astype('f8')),k[2])*k[3],sun=d,sunc=desat(np.array(sun['color'],float)[None],k[0])[0]*k[1]*sun['E']/np.pi,cam=cam,bg=None,fg=None); s.sets[name]=s.S
    def load(s,name,suf='',keep=2):
        if name in s.sets: s.S=s.sets[name]; return
        while len(s.sets)>=keep: k=next(iter(s.sets)); S=s.sets.pop(k); [l[n].release() for l in S['L'] for n in('t','z','s','vb','va','vb2','ib2','va2') if n in l]; S['env'].release(); S['fg'] and S['fg'].release()
        c=s.c; J=json.load(open(f'{ROOT}/plates/{name}{suf}.json')); L=[]; g=(481,271); u=np.stack(np.meshgrid(np.linspace(0,1,g[0]),np.linspace(0,1,g[1])),-1).reshape(-1,2).astype('f4'); I=np.arange(g[0]*g[1]).reshape(g[1],g[0]); F=np.concatenate([np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:]],-1).reshape(-1,3),np.stack([I[:-1,:-1],I[1:,1:],I[1:,:-1]],-1).reshape(-1,3)]).astype('i4'); ib=c.buffer(F.tobytes()); fg=None
        for l in('sky','ground','mid','near','fg'):
            f=f'{ROOT}/plates/{name}{suf}_{l}.npz'
            if not os.path.exists(f): continue
            Z=np.load(f); a=Z['rgb'].astype('f4'); h,w=a.shape[:2]
            if l=='fg':
                if a[...,3].max()<.02: continue
                b=cv2.GaussianBlur(cv2.copyMakeBorder(a,0,60,60,60,cv2.BORDER_REPLICATE),(0,0),w/210)[:-60,60:-60]; fg=c.texture((w,h),4,np.ascontiguousarray(b[::-1]).astype('f2').tobytes(),dtype='f2'); fg.repeat_x=fg.repeat_y=False; continue
            z=Z['z'].astype('f4'); al=a[...,3]
            if name=='mud' and l=='ground': a=brown(a,z,J['cam'])
            if name=='sun' and l=='ground': a,z=sunfix(a,z)
            if name=='hay' and l in('ground','mid'): a,z=hayfix(a,z,l)
            if name=='yard' and l in('ground','mid'): a,z=barnfloor(a,z,J['cam'],l)
            ms=(al>.02)&(z>=899);
            if l!='sky': z=np.where(ms,cv2.erode(z,np.ones((5,5),'u1')),z)
            tx=lambda im,n,t:(lambda q:(setattr(q,'filter',(mg.LINEAR,mg.LINEAR) if n!=1 or t=='f1' else (mg.NEAREST,mg.NEAREST)),setattr(q,'repeat_x',False),setattr(q,'repeat_y',False),q)[-1])(c.texture((w,h),n,np.ascontiguousarray(im[::-1]).tobytes(),dtype=t,alignment=1))
            su=(np.clip(Z['sun'].astype('f4')@np.array([.3,.5,.2],'f4'),0,1)*255).astype('u1'); su=cv2.bilateralFilter(cv2.medianBlur(su,5),9,45,4) if l!='sky' else su; valid=(al>.5)&(z<899); gz=z.copy(); gx=None
            if name in BOX and l=='mid': a=rims(a,z,valid,BOX[name])
            if l!='sky' and valid.any():                               # the grid needs a depth everywhere: take the nearest one that is real
                k=4; q=cv2.resize(np.where(valid,z,1e4),(w//k,h//k),interpolation=cv2.INTER_AREA); q=cv2.erode(np.where(valid,z,1e4).astype('f4'),np.ones((k*3,k*3),'u1'))[k//2::k,k//2::k]; bad=q>9e3
                if bad.any(): _,lab=cv2.distanceTransformWithLabels(bad.astype('u1'),cv2.DIST_L2,3,labelType=cv2.DIST_LABEL_PIXEL); vals=np.zeros(lab.max()+1,'f4'); vals[lab[~bad]]=q[~bad]; q=np.where(bad,vals[lab],q)
                gz=q
                qx=cv2.dilate(np.where(valid,z,0).astype('f4'),np.ones((k*3,k*3),'u1'))[k//2::k,k//2::k]; gx=np.where(qx>q,qx,q)
            zz=cv2.resize(gz,(g[0],g[1]),interpolation=cv2.INTER_NEAREST)[::-1].reshape(-1,1); fl=0*zz; far={}
            if l=='ground' and not os.environ.get('NOGROW'):            # flowers and grass are cut out exactly, and the ground behind them is drawn on its own
                M,zc,cl=grown(a,z,valid); fl=-.012*cv2.resize(cv2.dilate(M.astype('u1'),np.ones((19,19),'u1')),(g[0],g[1]),interpolation=cv2.INTER_NEAREST)[::-1].reshape(-1,1).astype('f4'); q=cv2.erode(np.where(valid,zc,1e4).astype('f4'),np.ones((5,5),'u1'))[k//2::k,k//2::k]; q=np.where(q>9e3,gz,q); zu=cv2.resize(q,(g[0],g[1]),interpolation=cv2.INTER_NEAREST)[::-1].reshape(-1,1); vu=c.buffer(np.hstack([u,zu,0*zu]).astype('f4').tobytes()); L.append(dict(t=tx(cl.astype('f2'),4,'f2'),z=tx(np.where(valid,zc*1.003,z).astype('f4'),1,'f4'),s=tx(su,1,'f1'),vb=vu,va=c.vertex_array(s.ppl,[(vu,'2f 1f 1f','uv0','z0','zm')],ib),name='under')); su=np.dstack([su,M.astype('u1')*255])
            if l=='mid' and not os.environ.get('NOBEH'):
                B_=behind(a,z,su,valid,box=BOX.get(name))
                if B_ is not None: cl,zc,sb=B_; vm_=(cl[...,3]>.4); q=cv2.erode(np.where(vm_,zc,1e4).astype('f4'),np.ones((k*3,k*3),'u1'))[k//2::k,k//2::k]; bad=q>9e3; _,lab=cv2.distanceTransformWithLabels(bad.astype('u1'),cv2.DIST_L2,3,labelType=cv2.DIST_LABEL_PIXEL); vals=np.zeros(lab.max()+1,'f4'); vals[lab[~bad]]=q[~bad]; q=np.where(bad,vals[lab],q); zu=cv2.resize(q,(g[0],g[1]),interpolation=cv2.INTER_NEAREST)[::-1].reshape(-1,1); vu=c.buffer(np.hstack([u,zu,0*zu]).astype('f4').tobytes()); L.append(dict(t=tx(cl.astype('f2'),4,'f2'),z=tx(np.where(vm_,zc*1.003,cv2.resize(q,(w,h),interpolation=cv2.INTER_NEAREST)*1.05).astype('f4'),1,'f4'),s=tx(sb,1,'f1'),vb=vu,va=c.vertex_array(s.ppl,[(vu,'2f 1f 1f','uv0','z0','zm')],ib),name='behind'))
            vb=c.buffer(np.hstack([u,zz,fl]).astype('f4').tobytes())
            if gx is not None and l in('mid','near'):                  # where something near hides something far: a second net on the far side, so that no hole opens along the edge
                zx=cv2.resize(gx,(g[0],g[1]),interpolation=cv2.INTER_NEAREST)[::-1].reshape(-1,1); e=(zx>zz*1.03)[:,0]; F2=F[e[F].any(1)]
                if len(F2): vb2=c.buffer(np.hstack([u,zx,np.where(e[:,None],.5*(zx+zz),zz*.985)]).astype('f4').tobytes()); ib2=c.buffer(F2.tobytes()); far=dict(vb2=vb2,ib2=ib2,va2=c.vertex_array(s.ppl,[(vb2,'2f 1f 1f','uv0','z0','zm')],ib2))
            L.append(dict(t=tx(a.astype('f2'),4,'f2'),z=tx(z,1,'f4'),s=tx(su,1 if su.ndim==2 else 2,'f1'),vb=vb,va=c.vertex_array(s.ppl,[(vb,'2f 1f 1f','uv0','z0','zm')],ib),name=l,**far))
        p=f'{ROOT}/plates/{name}{suf}_probe.npy'; p=np.load(p).astype('f4') if os.path.exists(p) else np.load(f'{ROOT}/plates/{name}_probe.npy').astype('f4'); s.stage(name,L,p,J['sun'],J['cam'],CHL.get(name,CH0)); s.S['fg']=fg
    # ------------------------------------------------ one frame
    def begin(s): s.L=[];s.O=[];s.P=[]; [m.update(used=0) for m in s.me.values()]
    def draw(s,mesh,mat,B,shadow=True,jaw=0.,puff=0.,mc=(0,0,0,.1),fs=0.,u=None,oc=None,shells=None,col=None,cheek=None,cen=(0,0,0)):
        m=s.me[mesh]
        if m['used']>=len(m['pool']): d=s.c.buffer(reserve=m['n']*24); l=s.c.buffer(reserve=m['n']*16); f,n=layout(['pos','nrm','bi','bw'],VN); f2,n2=layout(['ao'],VN); m['pool'].append(dict(d=d,l=l,tf=s.c.vertex_array(s.tf,[(m['vb'],f,*n)]),lt=s.c.vertex_array(s.lt,[(d,'3f 3f','wP','wN'),(m['vb'],f2,*n2)]),dp=s.c.vertex_array(s.pd,[(d,'3f 12x','wP')],m['ib']),mv={}))
        b=m['pool'][m['used']]; m['used']+=1
        if mat!='none' and mat not in b['mv']:
            pr=s.pr[mat]; nm=[n for n in pr if isinstance(pr[n],mg.Attribute)]; al=[]; f,n=layout(['pos','cA','cB','mk','ao','fur'],nm);
            if n: al.append((m['vb'],f,*n))
            q=[('3f' if 'wP' in nm else '12x','wP'),('3f' if 'wN' in nm else '12x','wN')]; al.append((b['d'],' '.join(x[0] for x in q),*[x[1] for x in q if x[1] in nm]));
            if 'lit' in nm: al.append((b['l'],'4f','lit'))
            b['mv'][mat]=s.c.vertex_array(pr,al,m['ib'])
        B=np.asarray(B,'f4'); B=B[None] if B.ndim==2 else B; s.L.append(dict(b=b,mat=mat,B=B,shadow=shadow,jaw=jaw,puff=puff,mc=mc,fs=fs,u=u or {},oc=oc,shells=shells,col=col,cheek=cheek,cen=np.array(cen,float)))
    def particle(s,p,size,rot=0,flip=1,spr=0,col=(1,1,1,1),add=0.): s.P.append((*p,size,rot,flip,spr,add,*col))
    def render(s,cam=None,wind=(0,0,0),exp=1.,flash=(0,0,0,0),fgk=1.,vig=.16,ctr=(0,0,.8),extent=4.6,shadow=1.,grade=(1,1,1),bloom=.10,dof=None,iris=None,sat=1.04,amb=1.,fill=.10):
        c=s.c; S=s.S; cam=cam or {}; C0=S['cam']; pos=np.array(cam.get('pos',C0['pos']),float); look=np.array(cam.get('look',C0['look']),float); fov=cam.get('fov',C0['fov']); V=lookat(pos,look);
        if cam.get('roll'): a=cam['roll']; q=np.eye(4); q[0,0]=q[1,1]=math.cos(a); q[0,1]=-math.sin(a); q[1,0]=math.sin(a); V=q@V
        near,far=.5,1200.; P=persp(fov,s.W/s.H,near,far); VP=P@V; sun=S['sun']; e=extent; ctr=np.array(ctr,float); Lv=lookat(ctr+sun*12,ctr); Lp=np.diag([1/e,1/e,-1/16.,1.]); Lp[2,3]=-12/16.; Lm=Lp@Lv; s.VP=VP
        def w4(pr,n,M):
            if n in pr: pr[n].write(np.asarray(M).T.astype('f4').tobytes())
        def st(pr,n,v):
            if n in pr: pr[n].value=v
        tf=s.tf; s.f2n.use()                                    # without a bound framebuffer nothing is computed
        for it in s.L: B=np.zeros((NB,4,4),'f4'); B[:len(it['B'])]=it['B']; tf['uB'].write(np.transpose(B,(0,2,1)).tobytes()); tf['uJaw'].value=it['jaw']; tf['uPuff'].value=it['puff']; tf['uMc'].value=tuple(it['mc']); it['b']['tf'].transform(it['b']['d'],mg.POINTS)
        c.enable(mg.DEPTH_TEST); c.disable(mg.CULL_FACE); c.disable(mg.BLEND); s.fsm.use(); s.fsm.clear(depth=1.); w4(s.pd,'uL',Lm); [it['b']['dp'].render() for it in s.L if it['shadow']]
        s.sm.use(0); lt=s.lt; lt['uSM'].value=0; w4(lt,'uL',Lm); st(lt,'uSun',tuple(sun)); st(lt,'uSunC',tuple(S['sunc'])); lt['uSH'].write(S['sh'].astype('f4').tobytes()); st(lt,'uEye',tuple(pos)); st(lt,'uSoft',.030/e); st(lt,'uAmb',amb); st(lt,'uFill',tuple(fill*np.array([1.,.965,.93])*float(np.mean(S['sunc'])))); O=np.array(s.O,'f4').reshape(-1,4)
        for it in s.L:
            if it['mat']=='none': continue
            f=it['mat']; lt['uWrap'].value={'fur':.42,'skin':.34,'lid':.42,'cloth':.25,'eye':.6,'straw':.3}.get(f,.18); lt['uRim'].value={'fur':.85,'skin':.55,'lid':.8,'cloth':.45}.get(f,.25); q=it['oc'] if it['oc'] is not None else O; q=np.asarray(q,'f4').reshape(-1,4)
            if len(q)>40: ce=it['B'][0][:3,3]; q=q[np.argsort(np.linalg.norm(q[:,:3]-ce,axis=1)-q[:,3])[:40]]
            lt['uNO'].value=len(q); a=np.zeros((40,4),'f4'); a[:len(q)]=q; lt['uOc'].write(a.tobytes()); it['b']['lt'].transform(it['b']['l'],mg.POINTS)
        # stage
        s.f1.use(); bg=S['bg'] or (.5,.7,.9); s.f1.clear(*bg,0.,depth=1.)
        def fr(pr): F=np.array(C0['look'],float)-np.array(C0['pos'],float); F/=np.linalg.norm(F); R=np.cross(F,[0,0,1.]); R/=np.linalg.norm(R); U=np.cross(R,F); t=math.tan(math.radians(C0['fov'])/2); st(pr,'uC',tuple(C0['pos'])); st(pr,'uF',tuple(F)); st(pr,'uRr',tuple(R*t)); st(pr,'uU',tuple(U*t*9/16)); w4(pr,'uVP',VP)
        if S['L']:
            fr(s.ppl); [st(s.ppl,n,i+1) for i,n in enumerate(('uT','uZ','uS'))]
            st(s.ppl,'uNE',1. if S['name'] in('yard','hay','sun') else 0.)
            for l in S['L']: st(s.ppl,'uCut',2.4 if l['name'] in('mid','near') else 0.); l['t'].use(1); l['z'].use(2); l['s'].use(3); l['va'].render(); 'va2' in l and l['va2'].render()
        c.disable(mg.DEPTH_TEST); s.fhs.use(); g=s.psh; s.dep.use(1); s.sm.use(0); st(g,'uD',1); st(g,'uSM',0); w4(g,'uIV',np.linalg.inv(VP)); w4(g,'uL',Lm); st(g,'uSoft',.050/e); q=O[:96]; a=np.zeros((96,4),'f4'); a[:len(q)]=q; g['uOc'].write(a.tobytes()); g['uNO'].value=len(q); s.vq['sh'].render(mg.TRIANGLE_STRIP); s.fhs2.use(); s.hs.use(0); s.dep.use(1); g=s.phb; st(g,'uT',0); st(g,'uD',1); st(g,'uPx',(2./s.W,2./s.H)); s.vq['hb'].render(mg.TRIANGLE_STRIP)
        def blur(src,i,j,sx,sy,th=0.):
            w,h=s.bx[i].size; s.pbl['uT'].value=0; s.pbl['uTh'].value=th; src.use(0); s.fbx[i].use(); s.pbl['uS'].value=(sx/w,0); s.vq['bl'].render(mg.TRIANGLE_STRIP); s.pbl['uTh'].value=0.; s.bx[i].use(0); s.fbx[j].use(); s.pbl['uS'].value=(0,sy/h); s.vq['bl'].render(mg.TRIANGLE_STRIP)
        dof=dof or (9.,0.,.25,0.)
        if dof[1]>0: blur(s.t1,0,1,.8,.8); blur(s.bx[1],2,3,1.3,1.3)
        s.f2n.use(); g=s.pcp; [t.use(i) for i,t in enumerate((s.t1,s.bx[1],s.bx[3],s.hs2,s.dep))]; [st(g,n,i) for i,n in enumerate(('uT','uB1','uB2','uH','uD'))]; st(g,'uDof',tuple(dof)); st(g,'uNear',near); st(g,'uFar',far); k=np.array(S['sunc']); st(g,'uSunK',tuple(np.clip(shadow*np.array([1.,.97,.90]),0,1))); s.vq['cp'].render(mg.TRIANGLE_STRIP)
        # characters
        s.f2.use(); c.enable(mg.DEPTH_TEST); s.nz.use(2); S['env'].use(3)
        for pr in s.pr.values(): w4(pr,'uVP',VP); st(pr,'uEye',tuple(pos)); st(pr,'uSun',tuple(sun)); st(pr,'uSunC',tuple(S['sunc'])); st(pr,'uNz',2); st(pr,'uEnv',3); st(pr,'uWind',tuple(wind)); st(pr,'uMo',(0,0,0,0)); st(pr,'uDens',9.); st(pr,'uLash',1.); st(pr,'uEsc',1.); st(pr,'uPup',1.)
        for it in s.L:
            if it['mat']=='none': continue
            pr=s.pr[it['mat']]; u=it['u']; st(pr,'uUseCol',1. if it['col'] is not None else 0.); it['col'] is not None and st(pr,'uCol',tuple(it['col'])); st(pr,'uShells',0.); st(pr,'uFS',0.); ck=it['cheek']; st(pr,'uCk0',(*ck['p'][0],ck['r']) if ck else (0,0,0,0)); st(pr,'uCk1',(*ck['p'][1],ck['r']) if ck else (0,0,0,0)); ck and st(pr,'uCkC',tuple(ck['col'])); ck and st(pr,'uCkA',ck.get('a',.60)); st(pr,'uMo',u.get('uMo',(0,0,0,0))); st(pr,'uDens',u.get('uDens',9.)); 'uCav' in u or st(pr,'uCav',NOCAV)
            for n,v in u.items():
                if n=='uTx': s.tex[v].use(5); st(pr,'uTx',5)
                else: st(pr,n,v)
            it['b']['mv'][it['mat']].render()
        fur=[it for it in s.L if it['mat']=='fur' and it['fs']>0 and (it['shells'] if it['shells'] is not None else s.N)>0]; fur.sort(key=lambda it:-np.linalg.norm(it['cen']-pos)); c.enable(mg.BLEND); c.blend_func=(mg.ONE,mg.ONE_MINUS_SRC_ALPHA); s.f2.depth_mask=False; pr=s.pr['fur']
        for it in fur:
            u=it['u']; ck=it['cheek']; n=it['shells'] if it['shells'] is not None else s.N; st(pr,'uUseCol',1. if it['col'] is not None else 0.); it['col'] is not None and st(pr,'uCol',tuple(it['col'])); st(pr,'uCk0',(*ck['p'][0],ck['r']) if ck else (0,0,0,0)); st(pr,'uCk1',(*ck['p'][1],ck['r']) if ck else (0,0,0,0)); ck and st(pr,'uCkC',tuple(ck['col'])); ck and st(pr,'uCkA',ck.get('a',.60)); st(pr,'uMo',u.get('uMo',(0,0,0,0))); st(pr,'uMc',u.get('uMc',(0,0,0))); st(pr,'uLipC',u.get('uLipC',(0,0,0))); st(pr,'uDens',u.get('uDens',9.)); st(pr,'uCav',u.get('uCav',NOCAV)); st(pr,'uShells',float(n)); st(pr,'uFS',it['fs']); it['b']['mv']['fur'].render(instances=n)
        s.f2.depth_mask=True
        c.enable(mg.BLEND); c.blend_func=(mg.ONE,mg.ONE_MINUS_SRC_ALPHA)
        if s.P: A=np.array(s.P[:6000],'f4'); s.pbuf.orphan(); s.pbuf.write(A.tobytes()); s.f2.depth_mask=False; s.at.use(4); g=s.pp; w4(g,'uV',V); w4(g,'uP',P); g['uAt'].value=4; s.vpp.render(mg.TRIANGLE_STRIP,instances=len(A)); s.f2.depth_mask=True
        c.disable(mg.DEPTH_TEST)
        if S['fg'] and fgk>0: s.f2n.use(); fr(s.pfg); S['fg'].use(1); st(s.pfg,'uT',1); st(s.pfg,'uK',fgk); s.vq['fg'].render(mg.TRIANGLE_STRIP)
        c.disable(mg.BLEND); blur(s.t2,2,3,1.,1.,.92); blur(s.bx[3],4,5,2.6,2.6); s.out.use(); f=s.pf; s.t2.use(0); s.bx[5].use(1); st(f,'uC',0); st(f,'uG',1); st(f,'uBloom',bloom); st(f,'uExp',exp); st(f,'uVig',vig); st(f,'uGrade',tuple(grade)); st(f,'uFlash',tuple(flash)); st(f,'uSat',sat); st(f,'uPx',(1./s.W,1./s.H)); st(f,'uIris',tuple(iris) if iris else (0,0,0,0)); st(f,'uAsp',s.W/s.H); s.vq['f'].render(mg.TRIANGLE_STRIP)
        return np.frombuffer(s.out.read(components=3,alignment=1),'u1').reshape(s.H,s.W,3)[::-1]
    def ndc(s,p): q=s.VP@np.array([*p,1.]); return q[:2]/q[3]
