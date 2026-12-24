import json,os
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../reference/dimensions.json");d=json.load(open(p))
if d["version"]!="0.4.2": raise SystemExit("v0.4.2에서만 실행")
d["version"]="0.4.3";I={i["id"]:i for i in d["items"]}
d["sources"]["S25"]="Lucangeli 1:60 완전체 모형의 공원 공식 사진 (reference/lucangeli_model/). S15와 같은 사람의 작업이므로 S15와 독립된 자료로 세지 않는다"
d["pixels"]["S25_front"]={"photo":"Colosseo-Lucangeli-restauro-2.jpg 원본 4000x6000","unit":"원본 px (y)","base":4750,"cor1":3932,"L2_base":3768,"cor2":2988,"L3_base":2818,"cor3":2042,"L4_ledge":1858,"L4_cap":1145,"cor4":938,"mast_top":612,"corbel_top":1362,"parapet3_top":2738,"note":"정면 사진이라 원근 오차 있음. 48.5 맞춤: 10.4/12.5/22.4/24.6/34.5/36.8/45.9, 돛대 끝 52.6, 받침 윗면 43.1"}
def up(id,**k):I[id].update(k)
s=I["storey_levels"];s["src"].append("S25");s["note"]+=". 완전체 모형 S25 정면 비율 10.4/12.5/22.4/24.6/34.5/36.8도 범위 안"
up("statues",src=["S1","S15","S18","S25"],note="S25: 사두마차 받침은 2층 주출입구 아치(모형에서 확인한 1곳), 그 위 3층에는 조각상. 개별 모습은 근거 없음")
up("mast",src=["S15","S25"],note=I["mast"]["note"]+". S25 돛대 끝 52.6 m")
up("statue_h",ko="조각상 (받침 높이, 몸 높이)",value=[1.15,2.3],range=[[.9,1.4],[2.0,2.7]],src=["S25"],note="모형 정면 사진에서 환산")
up("color",src=["S7","S1","S25"],note=I["color"]["note"]+". S25는 상부 열주 뒷벽이 붉은색")
up("vomitoria",src=["S9","S15","S25"],note="S25 전경·내부 사진에 둘레 방향 배치가 보임. 1b에서는 자리표시 없이 비워 두고, 2단계 전에 사진에서 세어 넣는다")
d["items"].append(dict(id="parapet",ko="2·3층 아치 난간벽 윗면 (회랑 바닥에서)",value=1.2,unit="m",grade="C",range=[.9,1.5],src=["S25","S15","S24"],note="S15 본문 'guernite di parapetti', S25 모형, S24 HBIM 개구부 아래 끝 25.6~25.8(바닥 24.40+1.2~1.4). 두께는 가정"))
json.dump(d,open(p,"w"),ensure_ascii=False,indent=1)
