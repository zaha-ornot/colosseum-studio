"""이음새 ±10 cm를 0.5 mm 간격으로 다시 재는 진단(LOD0): python3 tools/fb_seamdiag.py <칸 경계 번호...>"""
import bpy,os,sys,json,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));V={i['id']:i['value'] for i in json.load(open(R+'/reference/dimensions.json'))['items']}
AO,BO=V["outer_major"]/2,V["outer_minor"]/2;t=np.linspace(0,2*np.pi,40001);PER=np.hypot(*np.diff(np.c_[AO*np.cos(t),BO*np.sin(t)],axis=0).T).sum()
w=np.ones(80)*(PER-4*(V["entrance_w"]-V["arch_w"]))/80;w[::20]+=V["entrance_w"]-V["arch_w"];e0=np.r_[0,np.cumsum(w)]-w[0]/2;edge=lambda k:e0[k%80]+PER*(k//80)
def load(K,u,off=0):
    bpy.ops.wm.open_mainfile(filepath=f'{R}/build/fb_s{K:02d}_lod0.blend');r=[]
    for o in bpy.data.objects:
        if 'capital_L' in o.name or o.type!='MESH':continue
        n=o.name.split('_',1)[1]
        if n.startswith(('columns_L','pilasters')):continue
        m=o.data;v=np.empty(len(m.vertices)*3,'f');m.attributes['flat'].data.foreach_get('vector',v);v=v.reshape(-1,3).astype(float)+[off,0,0];m.calc_loop_triangles();f=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',f);f=f.reshape(-1,3);x=v[:,0][f];k=(x.min(1)<u+.3)&(x.max(1)>u-.3)
        if k.any():q,i=np.unique(f[k],return_inverse=True);r.append((n,v[q],i.reshape(-1,3)))
    return r
UF=np.arange(-.10,.1001,.0005)+.0003;ZF=np.arange(.055,49.6,.055)
for k in map(int,sys.argv[1:]):
    u=edge(k);K=(k-2)//5*5+2;g=load(K,u)
    if (k-2)%5==0:g+=load(K-5 if K>2 else 77,u,0 if K>2 else -PER)
    VV=[];FF=[];own=[];n=0
    for i,(nm,v,f) in enumerate(g):VV.append(v);FF.append(f+n);n+=len(v);own+=[i]*len(f)
    b=BVHTree.FromPolygons(np.concatenate(VV).tolist(),np.concatenate(FF).tolist(),all_triangles=True)
    thr=[];wide=[];nj=0
    for z in ZF:
        h=[b.ray_cast(Vector((u+x,-3,z)),Vector((0,1,0)),6.4) for x in UF];d=np.array([r[0].y if r[0] is not None else np.nan for r in h]);nan=np.isnan(d)
        if 33.76<z<33.9:continue
        def rr(o):
            e=np.flatnonzero(np.diff(np.r_[0,o.astype(int),0]));return list(zip(e[::2],e[1::2]))
        for a,c in rr(nan):thr.append((c-a)*.5)
        md=np.nanmedian(d)
        for a,c in rr(nan|(d-md>.03)):
            if (c-a)*.5>6:
                r=h[(a+c)//2];wide.append((round(z,2),(c-a)*.5,'u',round(float(UF[a]*1000)),'앞면 d',round(float(md),3),'속 d',None if r[0] is None else round(r[0].y,3),None if r[0] is None else g[own[r[2]]][0],'뚫린 폭',nan[a:c].sum()*.5))
    print('경계',k,'이음새' if (k-2)%5==0 else '비교','| 뚫린 줄',len(thr),'폭 중앙/최대 mm',(np.median(thr),max(thr)) if thr else '','| 6 mm 넘는 줄',wide)
