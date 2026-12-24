from geo import *
import sys;NM,OUTN=sys.argv[1:3]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=D+'keijiro_ThreeDScans/'+NM+'.fbx');o=[o for o in bpy.data.objects if o.type=='MESH'][0];m=o.data
v,f=tri(o);M=np.array(o.matrix_world)[:3,:3];v=v@M.T;li=np.empty(len(f)*3,'i');m.loop_triangles.foreach_get('loops',li);uv=np.empty(len(m.loops)*2,'f');m.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)[li].reshape(-1,3,2).astype(float)
v-=[(v[:,0].min()+v[:,0].max())/2,(v[:,1].min()+v[:,1].max())/2,v[:,2].min()];v/=v[:,2].max()
u,i=np.unique(np.round(v,7),axis=0,return_inverse=True);print('용접',len(v),len(u));f=i.ravel()[f];v=u;k=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0]);f=f[k];uv=uv[k]
def vn(v,f):
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);N=np.zeros_like(v);[np.add.at(N,f[:,j],n) for j in range(3)];return N/(np.linalg.norm(N,axis=1)[:,None]+1e-20)
N=vn(v,f)
for _ in range(3):
    e=np.sort(np.r_[f[:,:2],f[:,1:],f[:,[2,0]]],1);u,i=np.unique(e,axis=0,return_inverse=True);i=i.ravel()+len(v);n=len(f);a,b,c=i[:n],i[n:2*n],i[2*n:]
    v=np.r_[v,(v[u[:,0]]+v[u[:,1]])/2];Nn=N[u[:,0]]+N[u[:,1]];N=np.r_[N,Nn/(np.linalg.norm(Nn,axis=1)[:,None]+1e-20)]
    A,B,C=uv[:,0],uv[:,1],uv[:,2];ab,bc,ca=(A+B)/2,(B+C)/2,(C+A)/2
    f=np.r_[np.c_[f[:,0],a,c],np.c_[a,f[:,1],b],np.c_[c,b,f[:,2]],np.c_[a,b,c]];uv=np.r_[np.stack([A,ab,ca],1),np.stack([ab,B,bc],1),np.stack([ca,bc,C],1),np.stack([ab,bc,ca],1)]
print(len(v),len(f))
im=np.asarray(Image.open(D+'keijiro_ThreeDScans/'+NM+'_normals.png').convert('RGB')).astype(float)/255*2-1;H,W=im.shape[:2];print(im.shape,im.reshape(-1,3).mean(0))
c=uv.mean(1);t=im[np.clip(((1-c[:,1]%1)*H).astype(int),0,H-1),np.clip((c[:,0]%1*W).astype(int),0,W-1)]
P=v[f];e1,e2=P[:,1]-P[:,0],P[:,2]-P[:,0];d1,d2=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0];r=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0];r=np.where(np.abs(r)<1e-14,1e-14,r)[:,None]
T=(e1*d2[:,1:]-e2*d1[:,1:])/r;Bt=(e2*d1[:,:1]-e1*d2[:,:1])/r;n=N[f].mean(1);n/=np.linalg.norm(n,axis=1)[:,None]
T-=n*(T*n).sum(1)[:,None];T/=np.linalg.norm(T,axis=1)[:,None]+1e-20;s=np.sign((np.cross(n,T)*Bt).sum(1))[:,None];Bt=np.cross(n,T)*s
G=T*t[:,:1]+Bt*t[:,1:2]+n*t[:,2:];G/=np.linalg.norm(G,axis=1)[:,None]+1e-20
fn=np.cross(e1,e2);fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-20;print('처음 법선 차',np.degrees(np.arccos(np.clip((fn*G).sum(1),-1,1))).mean())
v0=v.copy();cnt=np.bincount(f.ravel(),minlength=len(v))[:,None]
for k in range(40):
    P=v[f];c=P.mean(1);dl=np.zeros_like(v)
    for j in range(3):np.add.at(dl,f[:,j],G*((c-P[:,j])*G).sum(1)[:,None])
    v=v+dl/cnt
P=v[f];fn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-20;print('끝 법선 차',np.degrees(np.arccos(np.clip((fn*G).sum(1),-1,1))).mean(),'이동 최대',np.linalg.norm(v-v0,axis=1).max())
np.savez(OUTN,v=v,f=f)
