"""치수표의 산술 일관성 점검. 도면 측정 자체를 재현하지는 않는다(픽셀 판독값은 dimensions.json의 pixels)."""
import json,math,os
d=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../reference/dimensions.json")))
I={i["id"]:i for i in d["items"]};v={k:i["value"] for k,i in I.items()};bad=[]
def ok(n,c):
    print(("통과 " if c else "실패 ")+n)
    if not c:bad.append(n)
a,b=v["outer_major"]/2,v["outer_minor"]/2
P=math.pi*(3*(a+b)-math.sqrt((3*a+b)*(a+3*b)))
ok(f"외곽 둘레 {P:.1f} m, Golvin 539.4와 1% 이내",abs(P/539.4-1)<.01)
print(f"     아치+기둥 80칸 = {80*(v['arch_w']+v['pier_w']):.1f} m, 잔차 {P-80*(v['arch_w']+v['pier_w']):.1f} m (넓은 출입구 4곳 등에 배분)")
s=d["pixels"]["S8"];k=s["corr_H"]/v["corr_H"]
for n,q in(("장축",(s["major"],0)),("단축",(s["minor"],1))):
    m=(q[0][1]-q[0][0])/k;r=I["hypogeum"]["range"][q[1]];ok(f"지하 벽 {n} 실측 {m:.1f} m가 범위 {r} 안",r[0]<=m<=r[1])
m=(s["deck_end"]-s["major"][0])/k;r=I["deck"]["range"];ok(f"복원 바닥 길이 {m:.1f} m가 범위 {r} 안",r[0]<=m<=r[1])
for j in(0,1):
    r=I["podium_face"]["range"][j];ok(f"포디움 앞면 {v['podium_face'][j]} m가 지하벽+1.0 m 범위 {r} 안",r[0]<=v["podium_face"][j]<=r[1])
ok("차양 받침 240 = 80칸 x 3",v["corbels"]==v["bays"]*3);ok("복도 1+14 = 9+6",1+14==9+6==v["corr_n"])
srcs=set(d["sources"]);ok("모든 항목의 출처가 목록에 있음",all(set(i["src"])<=srcs for i in d["items"]))
ok("A등급은 출처 2개 이상",all(len(i["src"])>1 for i in d["items"] if i["grade"]=="A"))
ok("값 없는 항목은 모두 X등급",all(i["grade"]=="X" for i in d["items"] if i["value"] is None))
ok("C등급은 모두 범위 보유",all("range" in i or "range_deg" in i for i in d["items"] if i["grade"]=="C"))
ok("X등급은 모두 해결 시점 보유",all("resolve" in i for i in d["items"] if i["grade"]=="X"))
for j in(0,1):
    g=(v["podium_face"][j]-v["hypogeum"][j])/2;r=I["hypogeum"]["range"][j]
    ok(f"포디움선-지하벽 간격 {g:.2f} m = floor_gap, 지하벽 {v['hypogeum'][j]} m가 실측 범위 안",abs(g-v["floor_gap"])<.01 and r[0]<=v["hypogeum"][j]<=r[1])
from collections import Counter;print("등급별 항목 수:",dict(sorted(Counter(i["grade"] for i in d["items"]).items())))
raise SystemExit(bool(bad))
