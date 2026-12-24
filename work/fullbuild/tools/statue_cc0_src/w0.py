from geo import *;import sys
bpy.ops.wm.read_factory_settings(use_empty=True)
d=np.load('at0.npz');v,f=clean(d['v'],d['f']);b=~np.isfinite(v).all(1);print('nan',b.sum())
# 금과 구멍 메우기: 매끈하게 한 면보다 안으로 팬 좁은 홈만 채운다(겉옷 넓은 면과 등)
L,A=lap(v,f)
def vn(v,f):
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);N=np.zeros_like(v);[np.add.at(N,f[:,j],n) for j in range(3)];return N/(np.linalg.norm(N,axis=1)[:,None]+1e-20)
x,y,z=v.T;R=ss(z,.255,.275)*(1-ss(z,.575,.60))*(1-ss(x,.0,.02))*(y<.02);R=np.maximum(R,ss(z,.24,.26)*(1-ss(z,.70,.73))*(y>.02)*(x>-.13)*.9);R=np.maximum(R,ss(z,.86,.88)*(y>-.01)*.8)   # 앞 겉옷, 등, 투구 뒤
R=np.maximum(R,(1-ss(z,.20,.23))*(x>.015)*(y<.0)*(z>.045))
v0=v.copy();N=vn(v,f)
for _ in range(5):
    s=v.copy()
    for _ in range(40):s=s-.6*(L@s)
    h=((s-v)*N).sum(1);v=v+N*(R*np.clip(h-.00012,0,.006))[:,None]
s=v.copy()
for _ in range(12):s=s-.6*(L@s)
v=v+(R*.75)[:,None]*(s-v);print('메움 최대',np.linalg.norm(v-v0,axis=1).max())
v,f=vox(v,f,.0009);np.savez('W0.npz',v=v,f=f);print('W0',len(f))
