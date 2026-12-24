from ml import *;import bpy,bmesh,scipy.sparse as sp,scipy.sparse.linalg as sl_,scipy.sparse.csgraph as cg
from scipy.spatial import cKDTree
def mk(v,f,n='m'):
    m=bpy.data.meshes.new(n);m.vertices.add(len(v));m.vertices.foreach_set('co',np.asarray(v,'f').ravel());m.loops.add(3*len(f));m.loops.foreach_set('vertex_index',np.asarray(f,'i').ravel());m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,3*len(f),3,dtype='i'));m.update(calc_edges=True)
    o=bpy.data.objects.new(n,m);bpy.context.scene.collection.objects.link(o);return o
def ev(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());r=tri(e);bpy.data.objects.remove(o);return r
def clean(v,f):
    u=np.unique(f);m=np.zeros(len(v),int);m[u]=np.arange(len(u));return v[u],m[f]
def join(*p):
    V=[];F=[];n=0
    for v,f in p:V.append(v);F.append(f+n);n+=len(v)
    return np.concatenate(V),np.concatenate(F)
def adj(n,f):
    i=np.r_[f[:,0],f[:,1],f[:,2],f[:,1],f[:,2],f[:,0]];j=np.r_[f[:,1],f[:,2],f[:,0],f[:,0],f[:,1],f[:,2]];a=sp.csr_matrix((np.ones(len(i)),(i,j)),(n,n));a.data[:]=1;return a
def big(v,f):
    l=cg.connected_components(adj(len(v),f))[1];b=np.bincount(l).argmax();return clean(v,f[l[f[:,0]]==b])
def fill(v,f):
    o=mk(v,f);b=bmesh.new();b.from_mesh(o.data);e=[x for x in b.edges if x.is_boundary]
    r=bmesh.ops.holes_fill(b,edges=e,sides=0);bmesh.ops.triangulate(b,faces=r['faces']);b.to_mesh(o.data);b.free();r=tri(o);bpy.data.objects.remove(o);return r
def cut(v,f,p,n):
    """평면 p, 법선 n의 바깥(+n)을 잘라내고 뚜껑을 덮는다"""
    o=mk(v,f);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=p,plane_no=n,clear_outer=True);b.to_mesh(o.data);b.free();r=tri(o);bpy.data.objects.remove(o);return fill(*r)
def vox(v,f,h):
    o=mk(v,f);m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=h;m.adaptivity=0;return big(*ev(o))
def lap(v,f):
    A=adj(len(v),f);d=np.asarray(A.sum(1)).ravel();return sp.eye(len(v),format='csr')-sp.diags(1/np.maximum(d,1))@A,A
def fair(v,f,mask,k=2):
    """가려진 부분만 겹라플라시안으로 매끈하게 잇는다"""
    n=len(v);m=mask.copy()   # 메모리를 아끼려고 가려진 곳 둘레만 떼어 푼다
    for _ in range(k+1):m[f[m[f].any(1)].ravel()]=True
    id_=np.flatnonzero(m);r=-np.ones(n,int);r[id_]=np.arange(len(id_));V_=v;v=v[id_];ff=r[f[m[f].all(1)]];mask=mask[id_];L,_=lap(v,ff);Q=L
    for _ in range(k-1):Q=Q@L
    Q=Q.tocsr();i=np.flatnonzero(mask);o=np.flatnonzero(~mask);M=Q[i][:,i].tocsc();b=-(Q[i][:,o]@v[o]);S=sl_.splu(M);w=v.copy();w[i]=np.c_[tuple(S.solve(b[:,c]) for c in range(3))];V_=V_.copy();V_[id_]=w;return V_
def relax(v,f,w,n=10,l=.5):
    """가중 매끈하게(타우빈)"""
    L,_=lap(v,f)
    for _ in range(n):v=v-l*w[:,None]*(L@v);v=v+(l+.03)*w[:,None]*(L@v)
    return v
def dil(f,n,m,k):
    A=adj(n,f);m=m.astype(float)
    for _ in range(k):m=((A@m+m)>0).astype(float)
    return m>0
def rot(v,c,ax,deg,w=1.):
    ax=np.array(ax,float);ax/=np.linalg.norm(ax);a=np.radians(deg)*np.broadcast_to(w,len(v));p=v-c;k=np.cos(a)[:,None];s=np.sin(a)[:,None]
    return c+p*k+np.cross(ax,p)*s+ax*(p@ax)[:,None]*(1-k)
def ss(x,a,b):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def lod(v,f,n):
    o=mk(v,f);m=o.modifiers.new('d','DECIMATE');m.ratio=n/len(f);return ev(o)
