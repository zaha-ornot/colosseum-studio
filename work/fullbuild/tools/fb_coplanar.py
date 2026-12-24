"""겹친 면 검사: python3 tools/fb_coplanar.py <blend 경로> [u0 u1] 
펼친 좌표에서 위에서 아래로, 앞에서 안쪽으로 광선을 쏘아 처음 맞은 면과 0.2 mm 안에 다른 물체의 면이 또 있는 곳을 찾는다.
두 면이 같은 자리에 있으면 Cycles에서 검은 띠, 언리얼에서 깜빡임이 된다."""
import bpy,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]);T=[]
for o in list(bpy.data.objects):
    if o.type!='MESH' or 'capital_L' in o.name or 'flat' not in o.data.attributes:continue
    m=o.data;n=len(m.vertices);f=np.empty(n*3,'f');m.attributes['flat'].data.foreach_get('vector',f);f=f.reshape(-1,3)
    lo,hi=f.min(0),f.max(0);m.calc_loop_triangles();t=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',t);t=t.reshape(-1,3);U=list(map(float,sys.argv[2:4])) or [lo[0]+3,lo[0]+13]
    p=f[t][:,:,0];t=t[(p.max(1)>=U[0]-.1)&(p.min(1)<=U[1]+.1)&(f[t][:,:,1].min(1)<3)]
    if not len(t):continue
    q,i=np.unique(t,return_inverse=True);T.append((o.name,BVHTree.FromPolygons(f[q].tolist(),i.reshape(-1,3).tolist(),all_triangles=True),lo,hi))
    bpy.data.objects.remove(o)
E_=2e-4;R={}
def probe(o,d,tag,mx):
    h=[]
    for n,b,lo,hi in T:
        r=b.ray_cast(o,d,mx)
        if r[0] is not None:h.append((r[3],n,r[1].dot(d)))
    h.sort()
    if not h:return 0
    if len(h)>1 and h[1][0]-h[0][0]<E_ and h[0][2]<-.9 and h[1][2]<-.9:
        p=o+d*h[0][0];k=(tag,*sorted((h[0][1].split('_',1)[-1] if h[0][1][:2]=='FB' else h[0][1],h[1][1].split('_',1)[-1] if h[1][1][:2]=='FB' else h[1][1])),round(p.z if tag=='위' else p.y,2));R.setdefault(k,[]).append(tuple(p))
    return 1
us=np.arange(U[0],U[1],.0731);N=0
for z in(1.5,12.9,24.7,34.5,36.6,46,48,52):   # 층마다 위에서 아래로
    for u in us:
        for d in np.arange(-.9,2.6,.0137 if z in(12.9,24.7) else .031):N+=probe(Vector((u,d,z)),Vector((0,0,-1)),'위',3.)
for z in np.arange(.3,51,.0373):   # 앞에서
    for u in us:N+=probe(Vector((u,-2.5,z)),Vector((0,1,0)),'앞',6.)
print('광선',N,'겹침',sum(map(len,R.values())))
for k,v in sorted(R.items(),key=lambda x:-len(x[1])):a=np.array(v);print(len(v),k,'u',a[:,0].min().round(2),a[:,0].max().round(2),'d',a[:,1].min().round(3),a[:,1].max().round(3),'z',a[:,2].min().round(4),a[:,2].max().round(4))
