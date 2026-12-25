"""가벼운 관중석(cavea_light.py)을 룩 테스트 관중석(build_arena.py의 같은 부분, 원래 Stones)과 견준다. python3 tools/check_cavea_light.py
위에서 내리 쏜 광선 6만 개의 높이 차와, 출입구 48곳이 앞에서 볼 때 열려 있는지(어두운 통로까지 닿는지)를 본다."""
import bpy,os,sys,math,json,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+"/tools");import cavea_light as C
NM=["podium_est","cavea_core","vomitoria_est","podium_stairs_est","seats_est","baltei_est"];F=0
def ok(n,c,m=""):
    global F;F+=not c;print("통과" if c else "실패",n,m,flush=True)
def tree(names):
    V=[];P=[];n=0
    for k in names:
        me=bpy.data.objects[k].data;v=np.empty(len(me.vertices)*3,"f");me.vertices.foreach_get("co",v);me.calc_loop_triangles();t=np.empty(len(me.loop_triangles)*3,"i");me.loop_triangles.foreach_get("vertices",t);V.append(v.reshape(-1,3));P.append(t.reshape(-1,3)+n);n+=len(V[-1])
    V=np.concatenate(V);P=np.concatenate(P);print("삼각형",len(P));return BVHTree.FromPolygons(V.tolist(),P.tolist())
bpy.ops.wm.open_mainfile(filepath=R+"/build/blockout.blend");G=C.build(R);A=tree(NM);AP=tree(NM+["vomitoria_passage"]);r=np.random.default_rng(1);pe=G["pe"];L=float(G["ss"][-1])
Q=[Vector(pe(np.array([u]),-x,60.)[0]) for u,x in zip(r.uniform(0,L,60000),r.uniform(.3,45,60000))]
def down(b):
    o=[]
    for q in Q:h=b.ray_cast(q,Vector((0,0,-1)));o.append(h[0].z if h[0] else np.nan)
    return np.array(o)
a=down(A);n=0;bad=[]
for q in G["OPS"]:   # 출입구 앞 6 m, 문턱 위 1.6 m에서 안쪽으로
    _,xe,z,ze,_=C.cavea_inner(G,q);d=[]
    for f in(-.6,0,.6):
        p=Vector(pe(np.array([q["u"]+f*q["hw"]]),-(q["xn"]-6),q["zf"]+3.2)[0]);e=Vector(pe(np.array([q["u"]+f*q["hw"]]),-(xe+.3),(z+ze)/2)[0]);h=AP.ray_cast(p,(e-p).normalized());d.append((h[0]-p).length-(e-p).length if h[0] else 99)
    if max(d)<-.05:bad.append((q["name"],q["k"],round(max(d),2)))
ok("출입구 48곳이 끝벽 자리 너머까지 열림",len(G["OPS"])==48 and not bad,bad[:6])
S=open(R+"/tools/build_arena.py").read()
keep=C.light;C.light=lambda B,g:B   # 원래 Stones로
for k in NM+["vomitoria_passage"]:bpy.data.objects.remove(bpy.data.objects[k])
bpy.ops.outliner.orphans_purge(do_recursive=True);C.build(R);B=tree(NM);b=down(B);d=a-b;m=~np.isnan(d);q=np.abs(d[m])
ok("높이 차: 가운데값 2 cm, 95% 6 cm 안",np.median(q)<.02 and np.quantile(q,.95)<.06,f"가운데값 {np.median(q)*1000:.1f} mm, 95% {np.quantile(q,.95)*1000:.0f} mm, 20 cm 넘는 광선 {(q>.2).mean()*100:.2f}% (단 모서리에서는 이음 자리와 닳음 때문에 한 단 높이가 난다)")
for i in np.nonzero(np.isnan(a)!=np.isnan(b))[0]:print("  한쪽만 빈 광선",Q[i][:2],"가벼운 판",a[i],"원래",b[i],"옆 5 mm",[(lambda h:h[0].z if h[0] else None)(B.ray_cast(Q[i]+Vector((x,y,0)),Vector((0,0,-1)))) for x,y in((.005,0),(0,.005))])
ok("한쪽만 빈 광선 없음",(np.isnan(a)!=np.isnan(b)).sum()==0,int((np.isnan(a)!=np.isnan(b)).sum()))
print("실패",F)
