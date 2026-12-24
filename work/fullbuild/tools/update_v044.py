import json,os
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../reference/dimensions.json");d=json.load(open(p))
if d["version"]!="0.4.3": raise SystemExit("v0.4.3에서만 실행")
d["version"]="0.4.4";I={i["id"]:i for i in d["items"]}
d["sources"]["S26"]="검수자의 동쪽 항공사진 pa_veduta_aerea_est.jpg 대조 (docs/reviews/review_06.md)"
I["parapet"].update(value=.6,range=[0,1.3],src=["S25","S15","S24","S26"],note="S25 3층 약 0.7, S26은 거의 바닥 높이, S24 1.2~1.4(안쪽 면 가정)로 충돌. 검수자 권고 0.5~0.7")
e=I["entrance_w"];e["note"]=e.get("note","")+". 충돌: S25 정면 사진은 옆 아치의 약 1.3배(약 5.5 m). 2단계 전에 재확정. 바꾸면 pier_w도 다시 계산(약 2.49)"
e["grade"]="C";e["range"]=[4.4,5.6];e["src"]=e["src"]+["S25"]
for k in("ent1","ent2"):I[k]["src"].append("S26");I[k]["note"]+=". S26은 약 2.3~2.4로 S1을 지지: 2단계 전에 재확정"
I["win4"]["note"]=I["win4"].get("note","")+". 배열: 주출입구 칸(0,20,40,60)은 작은 창, 양옆 칸이 큰 창 (S25, S26)"
x=[i for i in d["items"] if i["grade"]=="X"][0]
n={k:None for k in x};n.update(id="entrance_porch",ko="주출입구 1층 돌출 현관",value=None,grade="X",src=["S25"],note="S25 모형에 있음. 크기 근거 미확정, 모델에 없음")
for k in x:
    if n[k] is None and k!="value":n[k]="2단계 전" if k not in("unit",) else x[k]
d["items"].append(n);print(x);print(n);print(e)
json.dump(d,open(p,"w"),ensure_ascii=False,indent=1)
