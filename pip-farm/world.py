"""One farm, seven places. usage: world.py SET [preview|final] [layers..]   Renders each place in depth layers so that the camera can move in the finished picture."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from blib import *
import blib; from props import *
SET=sys.argv[1]; MODE=sys.argv[2] if len(sys.argv)>2 else 'preview'; ONLY=sys.argv[3:]
def blend(a,b,t): return S(a)*(1-t)+S(b)*t
def daysky(k=1.): sky([(0,'eef9ff'),(1,'2b86e0'),(.14,'cfecfd'),(.42,'74bdf5')],k)
def ell_path(cx,cy,rx,ry,soft=.35): return lambda x,y: np.clip((1-np.hypot((x-cx)/rx,(y-cy)/ry))/soft+.15*np.sin(x*3.1+y*2.3)*.6,0,1)
def farhills(day=True,seed_=0,haze=.18,patch=True):
    hc='cfeaf7' if day else 'f3b6a0'; g=[('74c05a','98d763'),('6dbb62','8fd070'),('7fc36a','a7db78')]
    farhill(-34,74,40,16,13.5,*g[1],2+seed_,None,9,'58ac46',(1.2,2.1),haze+.04,hc); farhill(30,80,46,18,16,*g[2],3+seed_,(0.25,1.35,'d9cf6a','8cc65a',-.35,.30) if patch else None,9,'58ac46',(1.2,2.1),haze+.08,hc)
    farhill(2,58,34,14,7.6,*g[0],4+seed_,(-.2,1.7,'e9d36c','a6cf5a',-.62,-.12) if patch else None,8,'4fa63c',(1.0,1.7),haze-.05,hc); farhill(-36,48,26,12,6.6,*g[0],5+seed_,None,8,'479f38',(.9,1.6),max(haze-.12,0),hc); farhill(38,50,26,12,7.4,*g[1],6+seed_,(.35,1.9,'cfe07a','79bd50',-.7,.0) if patch else None,8,'479f38',(.9,1.6),max(haze-.12,0),hc)
def fgplants(cols,g=('4a9a34','a5de54'),dens=1.,kind='daisy',side=(-1,1),hmul=1.):
    "large soft plants right in front of the lens, in the lower corners"
    CUR[0]='fg'; D=2.4; t=math.tan(math.radians(CAM['fov']/2)); f=np.array(CAM['look'])-np.array(CAM['pos']); f/=np.linalg.norm(f); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); up=np.cross(r,f); o=np.array(CAM['pos'])+D*f; H0=H[0]; A=Acc()
    for s in side:
        n=int(230*dens); u=s*rng.uniform(.66,1.16,n); e=np.clip((abs(u)-.62)/.5,0,1); base=o+r*(u*t*D)[:,None]-up*(t*9/16*D*1.12)+f*rng.uniform(-.3,.4,n)[:,None]; hh=(.10+.42*e**1.3)*rng.uniform(.6,1.25,n)*hmul; a=rng.uniform(-.5,.5,n)-s*.28
        for i in range(n): c=blend(*g,rng.uniform()); d=up*hh[i]+r*math.sin(a[i])*hh[i]*.7; w=r*.012; b=base[i]; A.add([b-w,b+w,b+d*.55+w*.9-r*math.sin(a[i])*hh[i]*.12,b+d*.55-w*.9-r*math.sin(a[i])*hh[i]*.12,b+d],[[0,1,2,3]],[[3,2,4]],np.stack([c*.5,c*.5,c*.95,c*.95,c*1.2]))
        k=int(8*dens)
        for i in range(k):
            u=s*rng.uniform(.74,1.06); b=o+r*u*t*D-up*(t*9/16*D*1.1)+f*rng.uniform(-.2,.3); h=rng.uniform(.18,.46)*hmul; top=b+up*h+r*rng.normal(0,.03); A.tube([b,(b+top)/2,top],.008,'4c9a3a',6,False); c=S(cols[rng.integers(len(cols))]); R=.062*rng.uniform(.8,1.25); nr=-f*.8+up*.55; nr/=np.linalg.norm(nr); p1=np.cross(nr,up); p1/=np.linalg.norm(p1); p2=np.cross(nr,p1); m=5 if kind=='poppy' else 9
            for q in range(m): an=2*np.pi*q/m; d=math.cos(an)*p1+math.sin(an)*p2; e_=-math.sin(an)*p1+math.cos(an)*p2; W=R*(1.0 if kind=='poppy' else .62)*np.pi/m*1.15; A.add([top,top+d*R*.6+e_*W,top+d*R*1.05,top+d*R*.6-e_*W],[[0,1,2,3]],None,np.stack([c*.75,c,c*1.1,c]))
            A.ell(top+nr*R*.12,(R*.3,)*3,'ffd23c' if kind!='poppy' else '2a1b2e',sub=2)
    A.done('fg',vc(.5,.25,.4)); CUR[0]='mid'
# ---------------- places ----------------
DOOR=float(os.environ.get('DOOR',0)); EVE=SET=='eve'
def s_yard():
    seed(11); CUR[0]='far'
    if EVE: sky([(0,'ffd9a0'),(1,'5a5fc0'),(.12,'ffb98a'),(.30,'f79aa0'),(.60,'9f86d2')],.95); sun(52,17,3.6,'ffb469',5)
    else: daysky(); sun(-40,44,4.4)
    camera((.45,-10.6,1.72),(0,2.4,2.18),43)
    path=lambda x,y: np.clip((1.75+.10*np.clip(5.6-y,0,20)+.18*np.sin(y*1.1)+.12*np.sin(y*2.7+1)-abs(x-.10*np.sin(y*.6)))/.55,0,1)*np.clip((5.9-y)/.5,0,1)
    H[0]=lambda x,y: .85*np.clip((np.hypot(x/1.25,y-2)-13)/22,0,1)**2*4+.012*np.sin(x*1.7)*np.sin(y*1.3)
    CUR[0]='ground'; ground('4f9f32','6ab83f',path,'dfbd82'); blades(420000,'4fa536','a6df55',.07,.17,(-14,14),(-9,24),avoid=lambda x,y:np.maximum(path(x,y),((abs(x)<4.0)&(y>5.5)&(y<13.6))*1.),stage=(0,0,4.2,3.4)); farhills(not EVE); 
    pb=scatter(150,(-3.4,3.4),(-8,5.4),lambda x,y:path(np.array(x),np.array(y))>.55); stones(pb,.012,.034,'cdb591',3,.45)
    ok=lambda x,y: path(np.array(x),np.array(y))<.02 and not(abs(x)<4.4 and y>5.2) and not(abs(x)<3.4 and -3.5<y<3)
    flowers(scatter(230,(-9.5,9.5),(-4.5,14),ok,1.2),['ffffff','fff3cf'],(.12,.24),.055,10,name='dai'); flowers(scatter(70,(-9.5,9.5),(-4,12),ok,1.2),['ff6f9f','ff94bb','f9544f'],(.16,.30),.06,8,name='pinkf'); flowers(scatter(60,(-9.5,9.5),(-4,12),ok,1.2),['6d8bf5','8fb0ff'],(.16,.30),.05,6,name='bluef')
    CUR[0]='mid'; barn(0,5.6,0.,.92,0,doors=not(os.environ.get('NODOOR') or MODE=='final')); lantern(-2.30,5.22,2.12,E=0 if not EVE else 45); lantern(2.30,5.22,2.12,E=0 if not EVE else 45); A=Acc()
    for sd in(-1,1): A.tube([[sd*2.30,5.54,2.80],[sd*2.30,5.32,2.84],[sd*2.30,5.22,2.72]],.018,'39424f',8)
    A.done('hook',vc(.4,.5,metal=.5),0,True); silo(6.3,10.2); tractor(-6.1,5.3,.42); 
    bale(3.25,4.75,.31,.10); bale(4.45,4.95,.31,-.06); bale(3.85,4.80,.92,.05); bale(5.6,4.75,.31,.5); barrel(-3.45,4.85); barrel(-4.15,5.05,.30,.76,c='a5683a'); milkcan(-2.80,4.70); milkcan(-2.45,4.95,.82); crate(2.62,4.30,-.15); pumpkin(4.95,4.05,.27); pumpkin(5.42,3.80,.20,'f79a2a'); pumpkin(4.55,3.78,.17,'ffb347'); bucket(-2.95,4.10,'4f9fd8')
    P=Acc(); P.beam((2.70,5.30,.0),(2.86,5.50,1.75),.045,.045,'a9743f'); P.beam((2.62,4.42,.52),(3.35,4.42,.62),.03,.03,'6b7480',up=(0,1,0)) if False else None; P.done('fork',vc(**WOOD),.01)
    for i,(x,y,r) in enumerate(((-3.0,5.42,.34),(-3.9,5.5,.36),(4.6,5.5,.34),(5.6,5.7,.42),(-5.0,5.9,.42))): bush(x,y,r,n=2600,sd=i+3,fl=(('ff7fae','ffffff','ffd84a')[i%3],34,.035))
    tree(-9.4,9.0,3.6,1.75,sd=4); tree(10.2,8.2,3.3,1.65,sd=9,fruit=('e8322c',46,.085)); tree(-13.6,14,3.8,1.9,'358f3a','8fd158',sd=12); tree(14.2,15.5,4.0,2.0,'358f3a','8fd158',sd=15)
    CUR[0]='far'; windpump(-10.6,21,7.6,rotor=False); house(13.0,27,-.35,1.25)
    CUR[0]='near'; fence([(-13,6.4),(-8.6,6.2),(-5.2,6.2)]); fence([(5.2,6.4),(8.6,6.3),(13.5,6.6)]) 
    if EVE:
        CUR[0]='near'; PO=[(-6.2,-.4),(6.2,-.4)]; Pp=Acc()
        for x,y in PO: Pp.tube([[x,y,0],[x,y,4.1]],.06,'a9743f',12)
        Pp.done('pole',vc(**WOOD),0,True); cs=('ffcf6a','ff8a7a','ffd98f','8fd6ff')
        for (x,y) in PO: lights((x,y,4.0),(math.copysign(3.6,x),5.3,4.15),.55,11,cols=cs)
        lights((-6.2,-.4,4.0),(6.2,-.4,4.0),.85,18,cols=cs); CUR[0]='mid'; lights((-3.7,5.2,3.78),(3.7,5.2,3.78),.22,16,cols=('ffd070',)); bunting((-3.6,5.2,3.95),(0,5.1,6.1),.25,12); bunting((0,5.1,6.1),(3.6,5.2,3.95),.25,12)
        for i,(x,y,z) in enumerate(((-4.4,3.4,2.5),(-4.8,3.5,3.0),(-4.1,3.5,3.15),(4.6,3.3,2.4),(5.0,3.4,2.95),(4.3,3.4,3.1))): balloon(x,y,z,('f0453a','ffc928','3fa7f0','5cc24a','ff7ab8','a66bff')[i])
    CUR[0]='mid'
    if EVE: cl(-.55,.62,5.2,1,c='ffd9c2',shade='c98ab0'); cl(.40,.80,4.4,2,c='ffd2c0',shade='b782b4'); cl(.86,.48,3.4,5,c='ffd9c2',shade='c98ab0')
    else: cl(-.66,.72,6.4,1); cl(-.18,.94,4.0,2); cl(.60,.86,5.6,3); cl(.95,.45,3.8,6)
    fgplants(['f8544c','ffffff','ffd23c'],kind='daisy')
def S_all(): return dict(yard=s_yard,eve=s_yard)
exec(open(ROOT+'/places.py').read()) if os.path.exists(ROOT+'/places.py') else None
(globals().get('PLACES') or S_all()).get(SET,s_yard)()
# ---------------- render ----------------
import OpenEXR
OUT=ROOT+'/plates'; os.makedirs(OUT,exist_ok=True); PRE=MODE!='final'
W=int(os.environ.get('RW',2560 if not PRE else 960)); Hh=W*9//16; SPP=int(os.environ.get('SPP',64 if not PRE else 14))
sc.render.engine='CYCLES'; cy=sc.cycles; cy.device='CPU'; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=5; cy.diffuse_bounces=3; cy.glossy_bounces=2; cy.transmission_bounces=2; cy.transparent_max_bounces=6; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.sample_clamp_indirect=5; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.035 if not PRE else .1
sc.view_settings.view_transform='Raw'; sc.render.use_persistent_data=True; sc.render.threads_mode='FIXED' if os.environ.get('THR') else 'AUTO'
if os.environ.get('THR'): sc.render.threads=int(os.environ['THR'])
vl=sc.view_layers[0]; vl.use_pass_z=True; vl.lightgroups.add(name='sun'); bpy.data.objects[SUN['name']].lightgroup='sun'
im=sc.render.image_settings
try: im.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'
def shoot(path,w,h,spp):
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.resolution_percentage=100; cy.samples=spp; sc.render.filepath=path; t=time.time(); bpy.ops.render.render(write_still=True); f=path if os.path.exists(path) else path+'.exr'
    c={k:v for q in OpenEXR.File(f,separate_channels=True).parts for k,v in q.channels.items()}; g=lambda s:next((np.asarray(v.pixels,'f4') for k,v in c.items() if k.endswith(s)),None)
    rgb=np.stack([g('Combined.'+k) for k in'RGBA'],-1); z=g('Depth.Z'); z=g('Depth.V') if z is None else z; z is None and print('   channels',sorted(c),flush=True); z=np.full(rgb.shape[:2],1e4,'f4') if z is None else z; sn=np.stack([g('Combined_sun.'+k) if g('Combined_sun.'+k) is not None else 0*z for k in'RGB'],-1); os.remove(f); print(f'[{SET}] {os.path.basename(path)} {w}x{h} {spp}spp {time.time()-t:.0f}s',flush=True); return rgb,z,sn
objs=[o for o in bpy.data.objects if o.type in('MESH','FONT')]; tag=SET+('_pre' if PRE else '')+os.environ.get('TAG','')
def only(L):
    for o in objs: l=LAYER.get(o.name,'mid'); l='ground' if l=='far' else l; o.visible_camera=l in L; o.hide_render=(l=='fg')!=('fg' in L)
if 'flat' in ONLY or (PRE and not ONLY):       # quick look: everything in one picture
    only(('sky','ground','mid','near')); sc.render.film_transparent=False; a,z,s=shoot(f'{OUT}/{tag}.exr',W,Hh,SPP); np.savez(f'{OUT}/{tag}.npz',rgb=a[...,:3].astype('f2'))
else:
    for L in [l for l in (ONLY or ('sky','ground','mid','near','fg')) if l!='probe']:
        only((L,)); sc.render.film_transparent=L!='sky'; k=1 if L!='fg' else 2; a,z,s=shoot(f'{OUT}/{tag}_{L}.exr',W//k,Hh//k,SPP if L not in('sky','fg') else max(12,SPP//3)); np.savez(f'{OUT}/{tag}_{L}.npz',rgb=a.astype('f2'),z=np.where(a[...,3]>.5,np.minimum(z,900),900).astype('f4'),sun=np.clip(s/np.maximum(a[...,:3],1e-3),0,1).astype('f2'))
if (not PRE and not ONLY) or 'probe' in ONLY:                                          # light from every direction, seen from the stage
    c=bpy.data.cameras.new('p'); o=bpy.data.objects.new('p',c); col.objects.link(o); o.location=globals().get('PROBE',(0,0,1.)); o.rotation_euler=(math.pi/2,0,0); c.type='PANO'
    for h in(c,getattr(c,'cycles',None)):
        try: h.panorama_type='EQUIRECTANGULAR'; break
        except Exception: pass
    sc.camera=o; only(('sky','ground','mid','near')); sc.render.film_transparent=False; bpy.data.objects[SUN['name']].hide_render=False; a,z,s=shoot(f'{OUT}/{tag}_probe.exr',256,128,48); np.save(f'{OUT}/{tag}_probe.npy',a[...,:3].astype('f2'))
json.dump(dict(sun=SUN,cam=CAM,w=W,h=Hh),open(f'{OUT}/{tag}.json','w')); print('klart',flush=True)
