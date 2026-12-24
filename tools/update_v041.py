import json,os
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../reference/dimensions.json");d=json.load(open(p))
if d["version"]!="0.4.0": raise SystemExit("v0.4.0에서만 실행")
d["version"]="0.4.1";S=d["sources"];I={i["id"]:i for i in d["items"]}
S["S21"]="외벽 사진 3장 동시 역산 (tools/photo_joint.py; pa_colosseo_esterno, ar_esterno1, pa_COLOSSEO-5). rms 1.6/0.9/1.1 px"
S["S22"]="공원 HBIM 측량 단면 그림과 전체 그림 (reference/drawings/pa_BIM_slice.jpg, photos/pa_HBIM-3D.png)"
S["S23"]="완전체 축소 모형 사진 (reference/drawings/net_Sect.jpg), 원전 미상"
def up(id,**k):
    I[id].pop("tol",None)
    for a,b in k.items():I[id][a]=b
def add(id,ko,value,unit,grade,src,note="",**k):
    e=dict(id=id,ko=ko,value=value,unit=unit,grade=grade,src=src,note=note,**k);d["items"].append(e);I[id]=e
up("outer_major",note=I["outer_major"]["note"]+". 적용 면: 외벽 기둥(pier) 벽면. 반기둥과 코니스는 이보다 바깥으로 나온다")
up("outer_minor",note=I["outer_minor"]["note"]+". 적용 면은 장축과 같음")
up("storey_levels",value={"L1_cap":8.15,"cor1":10.5,"L2_base":12.6,"L2_cap":20.3,"cor2":22.4,"L3_base":24.35,"L3_cap":32.35,"cor3":34.3,"L4_ledge":36.6,"L4_cap":46.37,"cor4":48.5,"floor2":12.78,"floor3":24.40,"floor4":32.53},
 range={"L1_cap":[7.5,8.9],"cor1":[9.4,10.8],"L2_base":[11.8,13.1],"L2_cap":[19.2,20.9],"cor2":[21.6,23.0],"L3_base":[23.4,24.9],"L3_cap":[31.1,32.9],"cor3":[33.6,34.9],"L4_ledge":[36.2,37.1],"L4_cap":[45.6,46.6],"cor4":[48.0,49.0],"floor2":[12.3,13.1],"floor3":[23.9,24.9],"floor4":[32.0,33.0]},
 src=["S21","S9","S1","S15","S16"],note="코니스와 받침 윗선은 사진 3장 역산(48.5 맞춤: 10.31/12.09/22.03/23.77/33.88/36.66)과 단면도(10.63/12.76/22.64/24.32/34.31/36.83)의 사이. 기둥머리는 코니스에서 S1 엔타블러처를 뺀 값(3층은 S9). floor*는 회랑 바닥으로 S9에서만 나온다. 사진 역산의 절대 최고 높이는 46.8±0.8 m로 문헌 48.5보다 3.5% 낮아 미해결. S16(사진 1장)은 S21로 대체",resolve="2단계 외벽 칸 제작 전 정밀화")
up("attic1",value=2.1,grade="C",range=[1.7,2.4],src=["S1","S9","S21"],note="S1 'of the same height'(2.35), S9 2.13, S21 1.78로 충돌")
up("attic3",value=2.3,grade="C",range=[2.1,2.85],src=["S1","S9","S21"],note="S1 2.10, S9 2.52, S21 2.78로 충돌")
up("ent2",note="코니스-기둥머리 차이로 적용")
up("amb1",value=5.1,grade="C",range=[5.0,5.8],src=["S15","S9","S1"],note="S15 22.5팔모=5.03, S9 5.0~5.2, S1 5.80으로 충돌")
up("color",grade="C",src=["S7","S1"],range="자료 충돌: 좌석을 S7은 트래버틴, S1·S15·S18은 대리석으로 적음",note="S7에 흰색과 붉은색 기술. 채색 범위와 색은 미확정. 붉은 복도는 언론 보도로만 알려져 원문 미보관")
up("portico_col",value=[6.9,8.36,0.89],grade="C",range=[[6.0,7.2],[7.0,9.1],[0.8,1.0]],note="S17 '기둥 약 7 m'는 몸통인지 전체인지 밝히지 않음. 나머지는 S9")
up("seat",value={"m1":[0.40,0.71],"m2_lower":[0.44,0.63],"m2_upper":[0.44,0.62],"m2_summum":[0.45,0.55]},grade="C",range=[[0.38,0.47],[0.53,0.75]],note="구역별 (높이, 깊이)는 S9. S15의 가장 편한 좌석은 높이 0.41, 깊이 최대 0.73")
up("statues",value={"statues":156,"quadrigas":4},note="S1·S15. 주출입구 4곳은 조각상 대신 사두마차(S15). S15 본문의 위치가 2·3층 중 어디인지는 분명하지 않음. 개별 모습은 근거 없음")
up("cavea_rows",value={"podium":5,"m1":8,"m2_lower":8,"m2_upper":5,"m2_summum":9,"ligneis":11},range={"podium":[5,5],"m1":[8,12],"m2_lower":[8,10],"m2_upper":[5,7],"m2_summum":[7,9],"ligneis":[11,11]},note="통로(praecinctio)를 뺀 앉는 단 수. S9 기준. S18: 1구역 8, 목조 11. S1 약 20/16, S20 12/19/7은 세는 구역이 다름")
up("vaults",value={"L1_outer":[5.1,11.4],"L1_second":[4.5,11.2],"L1_inner4":[3.0,3.8]},unit="m (폭, 높이)",range={"L1_outer":[[5.0,5.8],[11.0,12.0]],"L1_second":[[4.4,5.0],[11.0,12.0]],"L1_inner4":[[2.8,3.4],[3.6,6.0]]},note="S15 p.9-10 원값(넷째 13.5x17팔모)과 S9. 방사 계단은 S15 p.11 개수만 있음")
up("podium_h",range=[3.0,4.2],note="S9 3.75(난간 윗면 4.41), S1 약 4, S18 3.6, S7 약 3. S15의 23팔모=5.14는 외딴값이라 제외")
up("podium_step",range=[[0.7,1.05],[1.3,1.7]])
up("entrance_w",note=I["entrance_w"]["note"]+". 충돌: S1은 단축 두 곳만 더 넓다고 하고 S15는 네 곳 모두라고 함")
up("velarium",value={"sails":40,"length":44.7,"outer_w":11.6},unit="폭/m",range={"sails":[40,240],"length":[30,50],"outer_w":[2,12]},note="Lucangeli의 구상: 길이 200팔모, 바깥 폭 52팔모, 아레나 위는 열림. 천의 형태를 보여 주는 유물 근거는 없음")
up("cunei",note="검수자도 확인 못 함(S20 검색 인용)")
add("fence","아레나 울타리와 뒤 통로",None,"","X",["S1","S18","S19"],"포디움 앞에 맹수를 막는 울타리와 통로가 있었다. 위치·높이·모양 수치 없음",resolve="2단계 아레나 진입 전. Beste·Rea 논문 필요")
add("arena_gates","아레나 문(장축 양 끝)",None,"","X",["S18","S1"],"서: Porta Triumphalis, 동: Libitinaria(S18). 크기 없음",resolve="2단계 아레나 진입 전")
g="S9 눈읽기 또는 제작자 가정. 2단계에서 근거를 확보하기 전에는 확정하지 않음"
for a in [("col_r","외벽 반기둥 반지름",.45,[.4,.5]),("wall2_t","둘째 벽 두께",2.0,[1.8,2.1]),("win4","4층 큰 창 (폭, 아래 높이, 위 높이)",[1.5,39.55,42.22],[[1.2,1.9],[39.2,39.9],[41.8,42.6]]),("win4s","4층 작은 창 (폭, 높이)",[1.0,1.2],[[.8,1.3],[.9,1.5]]),("corbel_z","돛대 받침 (아래, 위 높이, 돌출)",[42.6,43.3,.85],[[42.1,43.1],[42.8,43.8],[.7,1.0]]),("shield_d","청동 방패 지름",2.0,[1.0,2.5]),("cor_over","코니스 돌출(벽면 기준)",1.1,[.9,1.4]),("cippus","경계석 (폭, 두께, 높이)",[.55,.35,1.75],[[.4,.8],[.25,.6],[1.2,2.0]])]:
    add(a[0],a[1],a[2],"m","C",["S9","S11"],g,range=a[3])
# 상단 보간 3단을 실측으로 교체
P=d["pixels"]["S9_intact"]["polyline"];HX,VZ=54.2/1079,48.5/981
P[:]=[q for q in P if not (1160<q[0]<1195 and 405<q[1]<438)]
k=[i for i,q in enumerate(P) if q[0]>1190 and q[1]<402][0]
ins=[[1156.7,437.5],[1167.5,437.5],[1167.5,426.5],[1177.5,426.5],[1177.5,417.5],[1188.5,417.5],[1188.5,408.5],[1200,408.5],[1200,400.9]]
while P[k-1][0]>1156.6: k-=1;P.pop(k)
P[k:k]=ins;d["pixels"]["S9_intact"]["note"]="상단 3단은 검수자 실측으로 교체(v0.4.1)"
d["cavea_profile"]["points"]=[[round((x-365)*HX,3),round((1080-y)*VZ,3)] for x,y in P]
d["cavea_profile"]["note"]="S9 일치는 옮겨 그리기 정확도일 뿐 형태의 근거가 아니다. S9와 무관한 대조: S7 경사 37도(상단 두 구역 35.4도·39.3도), S15 좌석·복도, S22 측량 단면"
d["era"]["warning"]="140년은 제작자 기본안이며 출처 없음. S17: 남은 기둥머리 대부분은 217년 화재 뒤의 것. S1: 4층 벽에 3세기 재건 흔적. S15: 화재 뒤 5층은 벽돌 아치. 이 부재들의 사진을 화재 전 모습의 근거로 쓰지 않는다"
json.dump(d,open(p,"w"),ensure_ascii=False,indent=1)
pts=d["cavea_profile"]["points"];print([q for q in pts if 39<q[0]<44.3])
