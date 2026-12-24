"""조각상 배치 검사(메시 없이 80칸 차례와, statues_cc0.blend의 크기). python3 tools/check_statues.py"""
import bpy,sys,os,json,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+"/tools");import statues
bpy.ops.wm.open_mainfile(filepath=R+"/build/statues_cc0.blend");F=0
def ok(n,c,m=""):
    global F;F+=not c;print("통과" if c else "실패",n,m)
N=sorted(o.name for o in bpy.data.objects if o.name.startswith("statue_") and not o.name.endswith(("_low","pedestal")))
for n in N:
    for q in(n,n+"_low"):
        o=bpy.data.objects[q];v=np.empty(len(o.data.vertices)*3,"f");o.data.vertices.foreach_get("co",v);v=v.reshape(-1,3);ed={};nt=sum(p.loop_total-2 for p in o.data.polygons)
        a=np.empty(len(o.data.loops),"i");o.data.loops.foreach_get("edge_index",a);c=np.bincount(a);h=v[np.hypot(v[:,0],v[:,1])<.20][:,2].max();ok(q,abs(v[:,2].min())<.002 and abs(h-2.3)<.02 and np.ptp(v[:,2])<3.2 and (c>=2).all(),f"키 {h:.2f}, 크기 {np.ptp(v,axis=0).round(2)}, 앞 끝 {v[:,1].min():.2f}, 삼각형 {nt}"+f", 열린 모서리 {int((c==1).sum())}")
bpy.ops.wm.read_factory_settings(use_empty=True)
L=statues.build(0,79);G={(i,k):n for i,k,n,_ in L};ok("2층 76, 3층 80",sum(i==2 for i,_ in G)==76 and sum(i==3 for i,_ in G)==80,len(L))
ok("6종 이상, 남녀 섞임",len(N)>=6 and {statues.SEX.get(n[-1]) for n in N}>={"m","w"},N)
ok("이웃한 5칸 안에 같은 상이 없음(79번과 0번 사이 포함)",all(G.get((i,(k+d)%80))!=n for (i,k),n in G.items() for d in(1,2,3,4)))
ok("위아래와 대각선이 같은 상이 아님",all(G.get((3,(k+d)%80))!=n for (i,k),n in G.items() if i==2 for d in(-1,0,1)))
ok("닮은 두 상이 나란하지 않음",all(G.get((i,(k+1)%80),"_")[-1]!=statues.TWIN.get(n[-1]) for (i,k),n in G.items()))
import collections;print("  종류별",dict(collections.Counter(G.values())));ok("메시는 한 번씩만",len({o.data.name for o in bpy.data.objects})==len(N)+1,len(bpy.data.objects))
o=bpy.data.objects["X_pedestal_L2_10"];bpy.context.view_layer.update();x=np.array(o.matrix_world);r=np.hypot(x[0,3],x[1,3]);ok("앞(-Y)이 바깥",(-(x[0,1]*x[0,3]+x[1,1]*x[1,3])/r)>.95);print("실패",F);sys.exit(bool(F))
