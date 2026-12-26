# colour-themed worlds. Characters stand around x=-1.2 (Pip) and x=+0.75 (egg), y=0
def day_sky(top='3f9be8',mid='8fd0f7',low='e4f6ff',s=1.0): sky([(0,low),(1,top),(.18,'d3effc'),(.45,mid)],s)
def bg_hills(c1,c2,far1,far2,tr=None):
    t=srgb(tr) if tr else srgb(far1)*.62; tn=srgb(tr) if tr else srgb(c1)*.62
    hill_trees(-16,30,17,9,3.1,13,t,1); hill_trees(13,34,20,10,3.9,15,t,2,(.6,1.1)); hill_trees(-2,42,26,10,4.5,17,t*1.12,3,(.7,1.2)); hill_trees(26,24,13,8,2.6,8,tn,4); hill_trees(-28,23,13,8,2.4,8,tn,5)
    hill(-16,30,17,9,3.1,srgb(far1),srgb(far2),1); hill(13,34,20,10,3.9,srgb(far1),srgb(far2),2); hill(-2,42,26,10,4.5,srgb(far1)*1.1,srgb(far2)*1.12,3); hill(26,24,13,8,2.6,srgb(c1),srgb(c2),4); hill(-28,23,13,8,2.4,srgb(c1),srgb(c2),5)
def s_red():
    day_sky(); sun(38,42,4.2); camera(**STD); bg_hills('6fbf4a','93d45c','8ccf86','a9dc97')
    ground(*G('4c9a30','63b03c')); grass(300000,*G('55a836','a4dc50'))
    P=scatter_xy(330,(-9,9),(-2.6,13),1.9,bias=1.3); flowers(P,['ee2f2a','f04438','e3241f'],(.24,.46),.115,5,kind='poppy',name='pop'); flowers(scatter_xy(90,(-9,9),(-2.8,9),1.9),['ffffff','fff6e0'],(.14,.26),.06,8,name='dai')
    # barn
    bx,by,bz=3.9,13.5,float(H(np.array(3.9),np.array(13.5))); box(bx,by,bz+1.1,3.0,2.6,2.3,'c8332b',.18,.04,name='barn')
    R=bpy.data.objects.new('r',None); 
    for s in(-1,1):
        o=box(bx,by,bz+2.62,1.85,3.0,.14,'6b4038',.18,.03,name='roof'); o.rotation_euler=(0,s*.62,.18); o.location=(bx+s*.74*math.cos(.18),by+s*.74*math.sin(.18),bz+2.72)
    from mathutils import Vector
    V=np.array([[-1.5,-1.3,2.2],[1.5,-1.3,2.2],[0,-1.3,3.27],[-1.5,1.3,2.2],[1.5,1.3,2.2],[0,1.3,3.27]]); c,s=math.cos(.18),math.sin(.18); V=np.stack([V[:,0]*c-V[:,1]*s+bx,V[:,0]*s+V[:,1]*c+by,V[:,2]+bz],1); mk_mesh('gable',V,[[0,1,2],[5,4,3]],None,False,mat_plain('barn2',srgb('c8332b')))
    def loc(x,z): return (bx+x*c+1.33*s,by+x*s-1.33*c,bz+z)
    box(*loc(0,.75),1.15,.06,1.5,'ffffff',.18,.02,name='w'); box(*loc(0,.75),1.0,.09,1.35,'a92a24',.18,.02,name='d'); 
    for sg in(-1,1): o=box(*loc(0,.75),1.55,.11,.09,'ffffff',.18,.01,name='w'); o.rotation_euler=(0,sg*.93,.18)
    box(*loc(0,2.45),.55,.08,.5,'ffffff',.18,.02,name='w'); box(*loc(0,2.45),.42,.11,.37,'4a2f3a',.18,.02,name='d')
    fence(-9,1.6,8.2); tree(-6.2,9.5,3.2,1.5,seed=4); tree(7.9,10.5,3.4,1.6,seed=9); tree(-9.6,13,3.6,1.7,seed=12)
    cl(-.30,.72,2.5,1); cl(.12,.52,1.7,2,56); cl(.93,.80,2.2,3)
def s_blue():
    sky([(0,'eafaff'),(1,'1f77e0'),(.16,'bfe6ff'),(.45,'5fb4fa')],1.0); sun(-36,44,4.3); camera(**STD)
    hill(-15,40,16,8,6.6,srgb('7ea6e0'),srgb('95b8ea'),1); hill(4,46,19,8,8.6,srgb('86abe6'),srgb('a3c4f2'),2); hill(22,42,15,8,6.2,srgb('7ea6e0'),srgb('95b8ea'),3); 
    for x,y,rz,k in((4,45.2,8.95,2),(-15,39.2,6.95,1),(22,41.2,6.55,3)): 
        V0,F0=ICO4; m=V0[:,2]>.80+.045*np.sin(np.arctan2(V0[:,1],V0[:,0])*9+k); idx=np.where(m)[0]; mp=-np.ones(len(V0),int); mp[idx]=np.arange(len(idx)); Fk=np.array([mp[f] for f in F0 if m[f].all()]); rr={4:19,-15:16,22:15}[x]; mk_mesh('snow',V0[idx]*[rr,8,rz]+[x,y,0],Fk,None,True,mat_plain('snow',srgb('ffffff'),.9,.1,.25))
    hill(-24,26,14,8,2.3,srgb('58b06a'),srgb('74c67c'),5); hill(22,27,16,8,2.5,srgb('58b06a'),srgb('74c67c'),6); hill_trees(-24,26,14,8,2.3,12,srgb('3f8f58'),5,(.6,1.0),True); hill_trees(22,27,16,8,2.5,14,srgb('3f8f58'),6,(.6,1.0),True)
    ground(*G('469636','5cab42')); grass(300000,*G('4ea43e','99da5e'))
    P=scatter_xy(420,(-9,9),(-2.7,13),1.9,bias=1.25); flowers(P,['3d6df2','5b8cff','2f57d8','7fb0ff'],(.2,.42),.085,7,center='ffe27a',name='corn'); flowers(scatter_xy(90,(-9,9),(-2.8,9),1.9),['ffffff'],(.14,.26),.06,8,name='dai')
    fence(-9,9,7.6); pine(-7.4,11,4.2,seed=3); pine(-5.6,13.2,3.5,seed=4); pine(-9.6,12.4,5,seed=5); pine(7.2,11.6,4.4,seed=6); pine(9.3,13.4,5.2,seed=7)
    for x,y in((4.6,5.6),(5.5,6.1)): 
        bpy.ops.mesh.primitive_cylinder_add(radius=.5,depth=.8,location=(x,y,float(H(np.array(x),np.array(y)))+.5),rotation=(math.pi/2,0,.5),vertices=48); o=bpy.context.active_object; b=o.modifiers.new('b','BEVEL'); b.width=.06; b.segments=3; o.data.materials.append(mat_plain('hay',srgb('e6bd57'),.95))
    cl(-.42,.80,2.0,1,44); cl(.62,.84,2.2,2,44); cl(.16,.52,1.25,5,40)
def pond(x,y,cx=.6,cy=6.4,rx=6.2,ry=2.9): return ((x-cx)/rx)**2+((y-cy)/ry)**2<1+.08*np.sin(np.arctan2(y-cy,x-cx)*5)
def s_green():
    global H; H0=H; CLOUD_SHADE[0]='a4d3de'
    H=lambda x,y:H0(x,y)*np.clip((np.hypot(x,(y-6)*.9)-6.5)/5,0,1)-.32*np.clip((1.12-(((x-.6)/6.2)**2+((y-6.4)/2.9)**2))*4,0,1)
    sky([(0,'f2ffe0'),(1,'37a6d8'),(.16,'d6f6d0'),(.45,'8fdcd6')],1.0); sun(34,46,4.2,'fff6d0'); camera(pos=(0,-7.6,1.95),look=(0,0,.95),fov=40); bg_hills('4fae52','6fc65e','86cf94','a5dda6')
    ground(*G('3f8f30','55a63a')); grass(300000,*G('469c39','97d850'),avoid=pond)
    m,nt,out=nodes('water'); p=nt.nodes.new('ShaderNodeBsdfPrincipled'); p.inputs['Base Color'].default_value=list(srgb('2f9fa6'))+[1]; p.inputs['Roughness'].default_value=.06; p.inputs['Specular IOR Level'].default_value=.7
    bn=nt.nodes.new('ShaderNodeBump'); bn.inputs['Strength'].default_value=.10; nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; nt.links.new(nz.outputs[0],bn.inputs['Height']); nt.links.new(bn.outputs[0],p.inputs['Normal']); nt.links.new(p.outputs[0],out.inputs[0])
    mk_mesh('water',[[-9,1,-.07],[10,1,-.07],[10,12,-.07],[-9,12,-.07]],[[0,1,2,3]],None,False,m)
    for q in range(26):
        while True:
            x,y=rng.uniform(-5,6.2),rng.uniform(3.9,8.9)
            if pond(np.array(x),np.array(y),rx=5.6,ry=2.4): break
        r=rng.uniform(.22,.48); a=np.linspace(.35,2*np.pi-.35,30)+rng.uniform(0,6.28); V=np.vstack([[x,y,-.045],np.stack([x+r*np.cos(a),y+r*np.sin(a),np.full(30,-.035)],1)]); c=srgb('4fae3f')*rng.uniform(.8,1.25); mk_mesh('pad',V,[[0,i,i+1] for i in range(1,30)],np.vstack([c*.75,np.broadcast_to(c,(30,3))]),False,mat_leaf('pad',.2,.35))
        if q%4==0:
            for ring,(rr,zz,k) in enumerate(((.17,.02,9),(.12,.09,7),(.06,.14,5))):
                Vs=[];Fs=[]
                for j in range(k):
                    a=j*6.283/k+ring*.4; d=np.array([math.cos(a),math.sin(a),0]); e=np.array([-d[1],d[0],0]); b=np.array([x,y,-.02]); n0=len(Vs); Vs+= [b,b+d*rr*.6+e*.05+[0,0,zz*.6],b+d*rr*1.15+[0,0,zz*1.3+.05],b+d*rr*.6-e*.05+[0,0,zz*.6]]; Fs.append([n0,n0+1,n0+2,n0+3])
                mk_mesh('lotus',Vs,Fs,np.broadcast_to(srgb(['ff9fcf','ffc4e2','fff0b0'][ring]),(len(Vs),3)),False,mat_leaf('lotus',.4,.5))
    for q in range(42):
        side=rng.choice([-1,1]); x=.6+side*rng.uniform(3.4,6.4); y=rng.uniform(5.2,9.6); h=rng.uniform(.9,1.7); z=-.1; ln=rng.normal(0,.1)
        V=np.array([[x-.02,y,z],[x+.02,y,z],[x+.02+ln,y,z+h],[x-.02+ln,y,z+h]]); mk_mesh('reed',V,[[0,1,2,3]],np.broadcast_to(srgb('6ea545'),V.shape),False,mat_leaf('reed',.3)); mk_mesh('cat',ICO3[0]*[.055,.055,.17]+[x+ln,y,z+h+.08],ICO3[1],None,True,mat_plain('cat',srgb('7b4a2a'),.95))
        for k in range(4):
            a=rng.uniform(-.5,.5); hh=h*rng.uniform(.5,1.1); o=(-.045,-.022,.022,.045)[k]; V=np.array([[x-.03,y+o,z],[x+.03,y+o,z],[x+a*.5+.02,y+o*1.4,z+hh*.6],[x+a*.5-.02,y+o*1.4,z+hh*.6],[x+a*1.2,y+o*2,z+hh]])      # each blade gets its own depth: blades in one plane shade each other black
            mk_mesh('rl',V,[[0,1,2],[0,2,3],[3,2,4]],np.broadcast_to(srgb('5b9e3c')*rng.uniform(.8,1.2),V.shape),False,mat_leaf('reed',.4))
    flowers(scatter_xy(150,(-9,9),(-2.8,3),1.9),['ffffff','fff27a','c9f27a'],(.14,.3),.065,7,name='dai'); rocks([(-3.6,3.3),(-3.0,3.05),(4.4,3.2),(5.0,3.5),(3.9,2.95)],.22,.5,'8e9a8e')
    tree(-6.8,11,3.3,1.7,'3c9a44','8fd866',seed=4); tree(7.8,11.5,3.5,1.8,'3c9a44','8fd866',seed=9); tree(-10.5,13,3.8,1.9,'3c9a44','8fd866',seed=12); tree(2.5,15,3.4,1.6,'48a84c','9fe070',seed=15)
    cl(-.38,.74,2.4,1); cl(.72,.78,2.3,2)
def s_orange():
    CLOUD_SHADE[0]='f0a58c'; global GROUND_K; GROUND_K=.72
    sky([(0,'ffe9a8'),(1,'e0709c'),(.14,'ffd98a'),(.36,'ffb27a'),(.62,'f58f86')],1.0,('fff0d6','d9cdea'),.85); sun(150,17,2.0,'ffc27a',5); 
    l=bpy.data.lights.new('fill','SUN'); l.energy=2.9; l.color=srgb('ffe6c4'); l.angle=.5; o=bpy.data.objects.new('fill',l); col.objects.link(o)
    a,e=math.radians(40),math.radians(38); d=np.array([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)]); from mathutils import Vector; o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler(); SUN.update(dir=d.tolist(),E=2.9,color=srgb('ffe6c4').tolist())
    camera(**STD); hill(-16,38,20,9,2.7,srgb('d08a58'),srgb('e0a066'),1); hill(15,42,24,9,3.4,srgb('d59668'),srgb('e6ab74'),2)
    ground(*G('c08f3a','d2a548')); grass(300000,*G('c99a36','f7dc78'),hmin=.09,hmax=.24,stage=.45); flowers(scatter_xy(120,(-9,9),(-2.6,8),1.9),['ff7a2e','ff9b3d','ffb74a'],(.2,.38),.09,7,center='7a3a1e',name='or')
    mk_mesh('sun',ICO4[0]*5.6+[-9.5,80,8.8],ICO4[1],None,True,mat_emit('sund',srgb('ffe9a0'),2.6))
    tree(5.7,9.5,3.0,1.9,'7b8a33','b9b34a','6b452c',15000,'acacia',.09,3); tree(-6.6,13,3.4,2.2,'7b8a33','b9b34a','6b452c',15000,'acacia',.09,5); tree(13,21,3.8,2.5,'8a8a3a','c4b450','6b452c',9000,'acacia',.11,8); tree(1.4,24,3.4,2.2,'8a8a3a','c4b450','6b452c',9000,'acacia',.11,11)
    rocks([(-4.7,6.6),(-5.5,7.0),(-4.9,7.4),(6.9,5.9)],.4,.95,'c17a52',3,.7)
    cl(.42,.80,2.6,2,62,'ffe0c0',.45,.36); cl(-.86,.52,2.2,4,64,'ffd2b4',.45,.34)
def s_purple():
    CLOUD_SHADE[0]='6257b8'
    sky([(0,'a98be6'),(1,'1d1658'),(.13,'7d62cf'),(.42,'43318f')],1.0,('a9a2ee','8d9df2'),.62); sun(-42,46,2.6,'cfd8ff',5); camera(**STD); bg_hills('4a3f9a','5a4db0','5a4fb4','6a5fc6')
    ground(*G('2b5f73','347286')); grass(300000,*G('2f7083','6cc0b4')); P=scatter_xy(420,(-9,9),(-2.7,12),1.9,bias=1.25); flowers(P,['a66bff','c08aff','8a4df0','e0b0ff'],(.24,.46),.08,6,center='ffe9a0',stemc='3f5a8f',name='lav')
    mk_mesh('moon',ICO4[0]*2.9+ndc(-.36,.66,70),ICO4[1],None,True,mat_emit('moon',srgb('fff3c9'),1.9))
    Vs=[];Fs=[]; 
    for q in range(520):
        th=rng.uniform(-.7,.7); ph=rng.uniform(.03,.60); d=np.array([math.sin(th)*math.cos(ph),math.cos(th)*math.cos(ph),math.sin(ph)]); r=rng.choice([.07,.12,.21],p=[.6,.3,.1]); Fs.append(ICO2[1]+len(Vs)*len(ICO2[0])); Vs.append(ICO2[0]*r+d*120)
    mk_mesh('stars',np.vstack(Vs),np.vstack(Fs),None,False,mat_emit('star',srgb('fff6d8'),5))
    tree(-6.2,9.8,3.3,1.6,'2e3f8e','6f78d8','4a3a6a',seed=4); tree(7.4,10.6,3.5,1.7,'2e3f8e','6f78d8','4a3a6a',seed=9); pine(-9.6,13,5,'2a3c84','5c6fd0',seed=5); pine(9.9,14,5.4,'2a3c84','5c6fd0',seed=6); pine(3.2,17,4,'2a3c84','5c6fd0',seed=7)
    for x,y in((-3.5,3.2),(-3.9,2.7),(4.2,3.4),(4.6,2.8),(3.9,2.6)):
        r=rng.uniform(.14,.26); z=float(H(np.array(x),np.array(y))); V0,F0=ICO3; mk_mesh('st',V0*[r*.3,r*.3,r*.8]+[x,y,z+r*.6],F0,None,True,mat_plain('st',srgb('e8dcff'),.6,.3,.35)); V=V0*[r,r,r*.7]; V[:,2]=np.where(V[:,2]<0,V[:,2]*.1,V[:,2]); mk_mesh('cp',V+[x,y,z+r*1.15],F0,None,True,mat_plain('cp',srgb('6ff0ff'),.4,.4,1.6))
    cl(-.02,.60,2.0,1,60,'a79df0',.22,.40); cl(.80,.40,1.9,3,62,'9d92ea',.2,.38); fence(-9,-3.4,6.6,'8f8ad6'); fence(4.8,9,6.6,'8f8ad6')
def s_pink():
    CLOUD_SHADE[0]='d9b9dc'
    sky([(0,'fff2f6'),(1,'7fb8f2'),(.16,'ffdcea'),(.45,'c9cdf8')],1.0); sun(40,44,4.0,'fff0dc'); camera(**STD); bg_hills('8fcf78','a8dc88','b9dcae','cbe6bb')
    ground(*G('5da943','74bd52')); grass(300000,*G('66b44a','b2e472')); flowers(scatter_xy(330,(-9,9),(-2.7,12),1.9,bias=1.25),['ff7ab8','ff9ccc','ffc2df','ff5fa6'],(.2,.42),.09,6,name='pk'); flowers(scatter_xy(70,(-9,9),(-2.8,8),1.9),['ffffff'],(.14,.26),.06,8,name='dai')
    for x,y,h,r,s in((-4.9,7.2,3.3,1.75,3),(5.6,7.8,3.5,1.85,6),(-9,12,3.8,2.0,8),(9.8,13,3.9,2.1,10),(1.2,16,3.6,1.9,14)): tree(x,y,h,r,'f06aa8','ffd0e4','7a4a3a',19000,'round',.095,s)
    # fallen petals
    n=2600; x=rng.normal(0,5,n); y=rng.uniform(-3,11,n); a=rng.uniform(0,6.28,n); L=.035*rng.uniform(.7,1.4,n); t=np.stack([np.cos(a),np.sin(a),rng.normal(0,.3,n)],1)*L[:,None]; b=np.stack([-np.sin(a),np.cos(a),rng.normal(0,.3,n)],1)*L[:,None]*.7; P=np.stack([x,y,H(x,y)+rng.uniform(.05,.12,n)],1); V=np.stack([P-t,P+b,P+t,P-b],1).reshape(-1,3); mk_mesh('pet',V,np.arange(n*4).reshape(-1,4),np.repeat(srgb('ffb3d3')*rng.uniform(.85,1.1,(n,1)),4,0),False,mat_leaf('pet',.3))
    fence(-2.6,3.4,9.0,'ffffff',.6); cl(-.34,.70,2.2,1,54,'fff4f8'); cl(.34,.62,1.9,2,56,'fff4f8')
def sunflowers(P,hs=(.9,1.5),size=.3):
    flowers(P,['ffc91f','ffd63d','ffbb12'],hs,size,17,center='5b3418',kind='daisy',stemc='5a9a35',name='sunf')
    Vs=[];Fs=[]
    for x,y in P:
        z=float(H(np.array(x),np.array(y)))
        for q in range(4):
            a=rng.uniform(0,6.28); h=rng.uniform(.25,.75); d=np.array([math.cos(a),math.sin(a),0]); e=np.array([-d[1],d[0],0]); b=np.array([x,y,z+h]); n0=len(Vs); Vs+=[b,b+d*.13+e*.08+[0,0,.05],b+d*.3+[0,0,-.02],b+d*.13-e*.08+[0,0,.05]]; Fs.append([n0,n0+1,n0+2,n0+3])
    mk_mesh('sfl',Vs,Fs,np.broadcast_to(srgb('5fa83a'),(len(Vs),3)),False,mat_leaf('sfl',.35))
def s_yellow():
    CLOUD_SHADE[0]='b4cdee'
    sky([(0,'fff7d8'),(1,'3d9df0'),(.15,'fff0b8'),(.42,'9fd8fb')],1.0); sun(36,46,4.3,'fff0c8'); camera(**BIG); bg_hills('8cc84e','a9d860','a6d68e','bfe2a0')
    ground(*G('5fa534','78b940')); grass(300000,*G('66b03a','bce65a'))
    sunflowers(np.vstack([scatter_xy(75,(-10,-3.3),(1.6,10),0),scatter_xy(75,(3.3,10),(1.6,10),0),scatter_xy(60,(-9,9),(9,14),0)])); flowers(scatter_xy(220,(-9,9),(-3.4,8),2.5),['ffe23d','fff07a','ffffff'],(.14,.3),.07,7,center='ff9d2e',name='yl')
    tree(-9,13,3.6,1.8,seed=4); tree(9.5,13.5,3.8,1.9,seed=9); cl(-.46,.66,3.0,1); cl(.30,.80,2.7,2); cl(.62,.34,1.9,3)
FC=['ee3b34','3d78f2','ffc928','37b34a','ff8a2b','9b5cf0','ff7ab8','ffffff']
def meadow_base():
    bg_hills('6fc04a','95d65c','8ccf86','a9dc97'); ground(*G('4c9a30','63b03c')); grass(360000,*G('55a836','aae252'),hmin=.08,hmax=.19,xr=(-15,15),yr=(-9.5,20))
    flowers(scatter_xy(560,(-12,12),(-7,14),3.4,avoid=lambda x,y:(np.abs(x)<5.2)&(y>-3.0)&(y<1.6),bias=1.15),FC,(.18,.4),.085,7,name='mix')
    mushrooms([(-6.3,1.9),(-6.7,1.4),(6.5,2.0),(6.1,2.4)]); tree(-7.6,7.4,3.5,1.7,seed=4); tree(8.3,7.9,3.7,1.8,seed=9); tree(-11.8,11,4,2,seed=12); tree(12.6,12,4,2,seed=16); tree(2.8,17.5,3.4,1.6,seed=21); pine(-4.6,15,4,seed=3); pine(-2.9,16.4,3.3,seed=8)
def s_meadow():
    day_sky(); sun(36,44,4.3); camera(**WIDE); meadow_base(); cl(-.22,.62,3.0,1,60); cl(.42,.80,2.9,2,60); cl(.70,.42,2.0,3,62)
def s_party():
    CLOUD_SHADE[0]='bccbee'
    sky([(0,'fff0d0'),(1,'4a8fe8'),(.15,'ffe2c0'),(.42,'a9d2fa')],1.0); sun(36,42,4.2,'ffeac2'); camera(**WIDE); meadow_base(); cl(-.70,.40,2.0,1,62); cl(.66,.44,2.2,3,62)
    # rainbow
    cols=['ff5a52','ff9a3d','ffe04a','5fd163','4aa8ff','9a6bff']
    for i,c in enumerate(cols):
        R1=21-i*.95; R0=R1-.95; a=np.linspace(-.05,np.pi+.05,120); V=np.vstack([np.stack([r*np.cos(a),np.full(120,58.),r*np.sin(a)-1.5],1) for r in(R0,R1)]); m,nt,out=nodes('rb'); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=list(srgb(c))+[1]; e.inputs[1].default_value=1.0; t=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.62; nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs[0]); mk_mesh('rb',V,[[j,j+1,121+j,120+j] for j in range(119)],None,False,m)
    # bunting between poles
    for x in(-6.4,6.4):
        bpy.ops.mesh.primitive_cylinder_add(radius=.07,depth=4.6,location=(x,2.6,2.2)); bpy.context.active_object.data.materials.append(mat_plain('pole',srgb('fff3e0'),.5)); mk_mesh('ball',ICO3[0]*.17+[x,2.6,4.6],ICO3[1],None,True,mat_plain('ball',srgb('ffc928'),.3,.5))
    for row,(sag,z0) in enumerate(((.95,4.45),)):
        n=22; xs=np.linspace(-6.4,6.4,n+1); zf=lambda x:z0-sag*(1-(x/6.4)**2)
        for i in range(n):
            xm=(xs[i]+xs[i+1])/2; V=np.array([[xs[i]+.04,2.6,zf(xs[i])],[xs[i+1]-.04,2.6,zf(xs[i+1])],[xm,2.52,zf(xm)-.52]]); mk_mesh('flag',V,[[0,2,1]],np.broadcast_to(srgb(FC[i%7]),(3,3)),False,mat_leaf('flag',.45,.6))
        V=[];F=[]
        for i,x in enumerate(np.linspace(-6.4,6.4,60)): V+=[[x,2.6,zf(x)+.015],[x,2.6,zf(x)-.015]]
        mk_mesh('rope',V,[[2*i,2*i+1,2*i+3,2*i+2] for i in range(59)],np.broadcast_to(srgb('ffffff'),(len(V),3)),False,mat_leaf('rope',0))
SETS=dict(red=s_red,blue=s_blue,green=s_green,orange=s_orange,purple=s_purple,pink=s_pink,yellow=s_yellow,meadow=s_meadow,party=s_party)
