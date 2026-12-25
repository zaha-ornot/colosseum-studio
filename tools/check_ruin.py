"""닳은 유적판 자동 점검. python3 tools/check_ruin.py [lt_aged]
가늘고 긴 면(가장 긴 모서리가 격자의 5배 초과), 구역 경계가 아닌 열린 모서리, 떨어진 작은 조각, 다시 짠 범위에 남은 원래 면을 센다."""
import bpy,sys,os,numpy as np
from scipy import sparse
import scipy.sparse.csgraph
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bpy.ops.wm.open_mainfile(filepath=f"{R}/build/{sys.argv[1] if len(sys.argv)>1 else 'lt_aged'}.blend")
bad=0;lo=np.full(3,9e9);hi=-lo;tot=dict(면=0,깨진좌표=0,긴면=0,열림=0,조각=0)
for o in bpy.data.objects:
    if not o.name.startswith("ruin_"):continue
    m=o.data;n=len(m.vertices);p=np.empty(n*3,"f");m.attributes["flat"].data.foreach_get("vector",p);p=p.reshape(-1,3);f=np.empty(len(m.loops),"i");m.loops.foreach_get("vertex_index",f);f=f.reshape(-1,4)
    e=np.concatenate([f[:,[a,(a+1)%4]] for a in range(4)]);l=np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1);vx=np.median(l);L=l.reshape(4,-1).max(0)
    k=np.sort(e,1);u,c=np.unique(k[:,0].astype("i8")*n+k[:,1],return_counts=True);q=u[c==1];v=p[np.r_[q//n,q%n]];a,b=p.min(0),p.max(0);t=2.6*vx;   # 이음매는 깎이면서 몇 cm 밀린다
    # 열린 모서리 가운데 구역 이음매(만들 때 깎기 전 자리로 적어 둔 표시)가 아닌 것만 구멍이다
    sm_=np.empty(n,"f");m.attributes["seam"].data.foreach_get("value",sm_);inn=((sm_[q//n]<.5)|(sm_[q%n]<.5)).sum()
    g=sparse.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n));_,lab=sparse.csgraph.connected_components(g,directed=False);sz=np.bincount(lab);w=np.unique(lab[(p[:,0]<a[0]+t)|(p[:,0]>b[0]-t)|(p[:,2]<a[2]+t)|(p[:,2]>b[2]-t)|(p[:,1]>2.6)]);sm=np.ones(len(sz),bool);sm[w]=0;sm&=sz<400
    r=dict(깨진좌표=int((~np.isfinite(p)).any(1).sum()),긴면=int((L>5*vx).sum()),열림=int(inn),조각=int(sm.sum()));tot["면"]+=len(f)
    for x in r:tot[x]+=r[x]
    if r['긴면']:h=np.nonzero(L>5*vx)[0];print('  긴 면',(L[h]/vx).round(1)[:5],p[f[h,0]].round(2)[:5].tolist())
    if any(r.values()):print(o.name,f"격자 {vx*100:.1f} cm u {a[0]:.1f}~{b[0]:.1f} z {a[2]:.1f}~{b[2]:.1f}",r)
    lo=np.minimum(lo,a);hi=np.maximum(hi,b)
left=0
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ruin_") or not o.data.attributes.get("flat") or o.name.split("_L")[0] not in("wall","columns","capitals","mould","entab","dado","corridor_out") or o.name[-1] not in "123":continue
    m=o.data;v=np.empty(len(m.vertices)*3,"f");m.attributes["flat"].data.foreach_get("vector",v);v=v.reshape(-1,3);lt=np.empty(len(m.polygons),"i");m.polygons.foreach_get("loop_total",lt);lv=np.empty(len(m.loops),"i");m.loops.foreach_get("vertex_index",lv)
    if not len(lt):continue
    c=np.add.reduceat(v[lv],np.r_[0,np.cumsum(lt)[:-1]],axis=0)/lt[:,None];z=((c>lo+.3)&(c<hi-.3))[:,[0,2]].all(1)&(c[:,1]<2.6);left+=int(z.sum())
    if z.any():print("남은 원래 면",o.name,int(z.sum()))
tot["남은 원래 면"]=left;print(tot,f"범위 u {lo[0]:.1f}~{hi[0]:.1f} z {lo[2]:.1f}~{hi[2]:.1f}");print("실패",sum(v for k,v in tot.items() if k!="면"))
