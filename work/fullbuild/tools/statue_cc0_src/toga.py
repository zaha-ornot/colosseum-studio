from body import *;import sys,time
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
from mathutils.bvhtree import BVHTree;from mathutils import Vector
d=np.load('body.npz');bv,bf=d['v'],d['f']
def surf(v,f):
    T=BVHTree.FromPolygons(v.tolist(),f.tolist());
    def r(th,z,c=(0,0),rmin=.10):   # 밖에서 안으로 쏘아 반지름
        dr=Vector((np.cos(th),np.sin(th),0));o=Vector((c[0],c[1],z))+dr*1.;h=T.ray_cast(o,-dr,1.);return max(1-h[3],rmin) if h[0] is not None else rmin
    return r
def sheet_(sta,nu,nv,off,rfun,flare=.0,rf2=None,acc=True):
    """sta: (theta도, 윗선 z, 밑단 z, 덧 두께). 위 가장자리에서 아래로 늘어진 판. 몸 둘레의 볼록한 반지름을 쓴다"""
    from scipy.interpolate import PchipInterpolator as I
    S=np.array(sta,float);s=np.r_[0,np.cumsum(np.abs(np.diff(S[:,0]))+np.abs(np.diff(S[:,1]))*60)];t=np.linspace(0,s[-1],nu);th=np.radians(I(s,S[:,0])(t));zt=I(s,S[:,1])(t);zb=I(s,S[:,2])(t);ex=I(s,S[:,3])(t);V=np.zeros((nu,nv,3))
    for i in range(nu):
        zz=np.linspace(zt[i],zb[i],nv);r=np.array([(rf2 if rf2 and (-25<np.degrees(th[i])<70 or np.degrees(th[i])>304) else rfun)(th[i],z) for z in zz]);r=np.maximum.accumulate(r) if acc else r;r=np.maximum(r,np.convolve(np.pad(r,6,'edge'),np.ones(13)/13,'valid'));V[i]=np.c_[np.cos(th[i])*(r+off+ex[i]+flare*np.linspace(0,1,nv)),np.sin(th[i])*(r+off+ex[i]+flare*np.linspace(0,1,nv)),zz]
    # 둘레 방향으로 고르게
    for _ in range(9):
        W=V.copy();W[1:-1]=(V[:-2]+2*V[1:-1]+V[2:])/4;V=W
    L=np.r_[0,np.cumsum(np.maximum(np.linalg.norm(np.diff(V[:,nv//3],axis=0),axis=1),np.linalg.norm(np.diff(V[:,2*nv//3],axis=0),axis=1)))];tt=np.interp(np.linspace(0,L[-1],nu),L,np.arange(nu));i0=np.minimum(tt.astype(int),nu-2);fr=(tt-i0)[:,None,None];V=V[i0]*(1-fr)+V[i0+1]*fr
    F=[(i*nv+j,(i+1)*nv+j,(i+1)*nv+j+1,i*nv+j+1) for i in range(nu-1) for j in range(nv-1)];return V.reshape(-1,3),F,th
def sim(V,F,pin,col,frames,grow,bend=.6,mass=.4,thick=.006,q=7):
    m=bpy.data.meshes.new('c');m.from_pydata(V.tolist(),[],F);o=bpy.data.objects.new('c',m);sc.collection.objects.link(o);g=o.vertex_groups.new(name='p')
    for i in np.flatnonzero(pin>0):g.add([int(i)],float(pin[i]),'REPLACE')
    gs=o.vertex_groups.new(name='s');gr=np.broadcast_to(grow,len(V))
    c=o.modifiers.new('c','CLOTH');s=c.settings;s.quality=q;s.mass=mass;s.vertex_group_mass='p';s.pin_stiffness=5;s.bending_model='ANGULAR';s.tension_stiffness=25;s.compression_stiffness=25;s.shear_stiffness=8;s.bending_stiffness=bend;s.tension_damping=15;s.compression_damping=15;s.shear_damping=10;s.bending_damping=2;s.air_damping=2
    mx=gr.max();s.shrink_min=-mx;s.shrink_max=0.
    # 무게 0 = shrink_min, 1 = shrink_max
    for i in np.flatnonzero(gr<mx-1e-4):gs.add([int(i)],float(1-gr[i]/mx),'REPLACE')
    s.vertex_group_shrink='s';cs=c.collision_settings;cs.distance_min=thick;cs.use_self_collision=True;cs.self_distance_min=thick*.8;cs.collision_quality=3;cs.self_friction=4
    k=mk(*col,'k');k.modifiers.new('k','COLLISION');k.collision.thickness_outer=.006;k.collision.cloth_friction=6
    sc.frame_start=1;sc.frame_end=frames;c.point_cache.frame_end=frames;t=time.time()
    for fr in range(1,frames+1):sc.frame_set(fr)
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());w=np.empty(len(V)*3,'f');e.data.vertices.foreach_get('co',w);print('천',len(V),frames,round(time.time()-t,1),'초',flush=True);bpy.data.objects.remove(o);bpy.data.objects.remove(k);return w.reshape(-1,3).astype(float)
