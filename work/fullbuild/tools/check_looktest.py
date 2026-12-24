"""정밀 모델의 실제 정점을 재서 치수표와 비교한다. python3 tools/check_looktest.py [blend이름]"""
import bpy,json,os,sys,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));bpy.ops.wm.open_mainfile(filepath=f"{R}/build/{(sys.argv[1:] or ['looktest'])[0]}.blend")
D=json.load(open(R+"/reference/dimensions.json"));V={i["id"]:i["value"] for i in D["items"]};Z=V["storey_levels"];O=json.load(open(R+"/reference/orders.json"));P=O["part_m"]
def fl(n):
    a=bpy.data.objects[n].data.attributes["flat"].data;v=np.empty(len(a)*3,"f");a.foreach_get("vector",v);return v.reshape(-1,3)
bad=0
def ok(n,got,want,tol=.03):
    global bad;g=abs(got-want)<=tol;bad+=not g;print("통과" if g else "실패",n,round(float(got),3),"기준",round(want,3))
for i in(1,2,3):
    e=fl(f"entab_L{i}");ok(f"{i}층 코니스 윗면",e[:,2].max(),Z[f"cor{i}"]);ok(f"{i}층 엔타블러처 밑면",e[:,2].min(),Z[f"L{i}_cap"])
    o=O[f"O{i}"];ok(f"{i}층 코니스 돌출",O["wall_setback_m"][i-1]-e[:,1].min(),(o["cornice"][0][1]+O["col_proj"][i-1]-30)*P)
    m=fl(f"mould_L{i}");w=fl(f"wall_L{i}");z0=[0,Z["L2_base"],Z["L3_base"]][i-1];zc=z0+1.5
    q=np.unique(np.round(w[(w[:,2]>z0+.3)&(w[:,2]<z0+3)&(w[:,1]<.7)][:,0],2));gaps=np.diff(q);g=gaps[gaps>3];ok(f"{i}층 아치 폭(중앙값, {len(g)}개)",np.median(g),V["arch_w"],.04)
    c=(q[:-1][gaps>3]+q[1:][gaps>3])/2;pk=[]
    for x in c:
        s=w[(abs(w[:,0]-x)<.06)&(w[:,2]>z0+4)];pk.append(s[:,2].min())
    ok(f"{i}층 아치 높이",np.median(pk)-z0,V[f"arch_h{i}"],.04)
    c=fl(f"columns_L{i}");s=c[(c[:,2]>z0+1)&(c[:,2]<z0+2)];ok(f"{i}층 기둥 돌출",O["wall_setback_m"][i-1]-s[:,1].min(),O["col_proj"][i-1]*P,.02)
w=fl("mould_L4");ok("4층 코니스 윗면",w[:,2].max(),Z["cor4"]);ok("4층 코니스 돌출",.58-w[:,1].min(),82.75*P);ok("벽 꼭대기",fl("top_wall")[:,2].max(),Z["top_wall"])
print("실패",bad);sys.exit(bool(bad))
