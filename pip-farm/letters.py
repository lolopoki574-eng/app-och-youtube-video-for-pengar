"""Fat, glossy 3D letters for the words that pop up on the farm. Each letter: the coloured front and a white backing that is a little larger. -> mesh/letters.pkl"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,pickle; from PIL import ImageFont
FONT=os.path.abspath('../pip-video/dl/font/expo-google-fonts-baloo-2-0.4.2/package/800ExtraBold/Baloo2_800ExtraBold.ttf'); f=bpy.data.fonts.load(FONT); pf=ImageFont.truetype(FONT,1000); OUT={}
def glyph(ch,off,ext,bev,res=3):
    c=bpy.data.curves.new('t','FONT'); c.body=ch; c.font=f; c.size=1.; c.align_x='CENTER'; c.offset=off; c.extrude=ext; c.bevel_depth=bev; c.bevel_resolution=res; c.resolution_u=5; o=bpy.data.objects.new('t',c); bpy.context.scene.collection.objects.link(o); dg=bpy.context.evaluated_depsgraph_get(); m=o.evaluated_get(dg).to_mesh(); m.calc_loop_triangles()
    n=len(m.loops); V=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',V); V=V.reshape(-1,3); li=np.empty(n,'i4'); m.loops.foreach_get('vertex_index',li); T=np.empty(len(m.loop_triangles)*3,'i4'); m.loop_triangles.foreach_get('loops',T); T=T.reshape(-1,3)
    # smooth over the rounded edge, sharp nowhere: average the face normals by area at each corner, but only between faces that differ less than 50 degrees
    P=V[li]; a,b,c_=P[T[:,0]],P[T[:,1]],P[T[:,2]]; fn=np.cross(b-a,c_-a); A=np.linalg.norm(fn,axis=1); ok=A>1e-10; T,fn,A=T[ok],fn[ok],A[ok]; un=fn/A[:,None]; k=np.round(P*20000).astype('i8'); _,inv=np.unique(k,axis=0,return_inverse=True); inv=inv.ravel(); N=np.zeros((len(P),3)); by={}
    for t in range(len(T)):
        for q in T[t]: by.setdefault(inv[q],[]).append(t)
    nv=[];nf=[];idx={}
    for t in range(len(T)):
        r=[]
        for q in T[t]:
            g=[s for s in by[inv[q]] if un[s]@un[t]>.64]; nn=sum(fn[s] for s in g); nn=nn/np.linalg.norm(nn); key=(inv[q],*np.round(nn*40).astype(int)); 
            if key not in idx: idx[key]=len(nv); p=P[q]; nv.append((p[0],-p[2],p[1],nn[0],-nn[2],nn[1]))      # text lies in x-y and looks along +z: stand it up so that it faces -y
            r.append(idx[key])
        nf.append(r)
    bpy.data.objects.remove(o); return np.array(nv,'f4'),np.array(nf,'i4')
def pack(v,f): n=len(v); z=np.zeros((n,8),'f4'); z[:,4]=1; w=np.ones((n,6),'f4'); return dict(v=np.hstack([v,w,np.full((n,1),-1.),np.ones((n,1)),np.zeros((n,1)),z]).astype('f4'),f=f)
for ch in sorted(set("ABCDEFGHIJKLMNOPQRSTUVWXYZ!'&?")):
    v,fc=glyph(ch,-.004,.060,.030); b,bf=glyph(ch,.050,.022,.020,2); b[:,1]+=.045; b[:,2]=np.clip(b[:,2],v[:,2].min()-.055,v[:,2].max()+.055); OUT[ch]=dict(a=pack(v,fc),b=pack(b,bf),w=pf.getlength(ch)/1000.); print(ch,len(v),len(fc),len(b),round(OUT[ch]['w'],2),np.round(v[:,:3].min(0),2),np.round(v[:,:3].max(0),2))
pickle.dump(OUT,open('mesh/letters.pkl','wb'))
