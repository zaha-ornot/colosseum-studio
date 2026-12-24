import json,os
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../reference/dimensions.json");d=json.load(open(p))
if d["version"].startswith("0.4"): raise SystemExit("이미 v0.4")
d["version"]="0.4.0";d["era"]={"value":"완전체, 서기 140년 무렵(217년 화재 이전)","note":"사용자 결정 2026-12-23: 완전한 모습 / MetaHuman / 외관 전체. 연도는 제작자 기본안: 콜로서스 이전(하드리아누스)과 메타 수단스 이후, 화재 이전"}
S=d["sources"]
S["S9"]="복원 단면도 (reference/drawings/wm_Colosseum_profile_english.png) 픽셀 실측. 완전체를 그린 도면. 제작자·원전 미상"
S["S15"]="Lucangeli 실측 모형 해설, 1851 간행 (reference/sources/lucangeli.pdf, 외부 절은 web/ws1.txt에 전사본). 로마 팔모 = 0.2234 m로 환산"
S["S16"]="외벽 사진 카메라 역산 (tools/photo_heights.py, photo_heights2.py; pa_colosseo_esterno.jpg)"
S["S17"]="공원 공식 Capitals 페이지 (reference/sources/web/cap.txt)"
S["S18"]="ArcheoRoma 콜로세움 페이지 (reference/sources/web/ar1, ar2, ari1, ari2.txt)"
S["S19"]="Beste & Rea 2022 (doi 10.34780/izc6-l6zf) 원문 미확인, 소개 글만 (reference/sources/web/pod.txt)"
S["S20"]="Bomgardner, Story of the Roman Amphitheatre: 원문 미확인, 검색 인용만"
d["grades"]["A"]+=". 도면 실측과 독립 문헌이 일치해도 도면의 원전이 미상이면 B로 둔다"
ruin="deck survive inner_wall_h ruin_outline podium_now buttress hyp_wall_t_now".split()
for i in d["items"]:
    if i["id"] in ruin:
        i["scope"]="ruin";i["reference_only"]=True
        if i["grade"]=="X": i["resolve"]="완전체에서는 불필요 (유적 상태 전용)"
HX,VZ=54.2/1079,48.5/981
z=lambda y:(1080-y)*VZ
x=lambda q:(q-365)*HX
A=[];s1=lambda X,Y:(340+X/3,560+Y/3);s2=lambda X,Y:(820+X/4,360+Y/4);s3=lambda X,Y:(1200+X/3.5,70+Y/3.5)
A.append((365,1092))
def seq(f,L):
    for q in L:A.append(f(*q))
def steps(f,L,y):
    for X,Y in L: A.append(f(X,y));A.append(f(X,Y));y=Y
    return y
seq(s1,[(76,1328),(86,1328)]);y=steps(s1,[(86,1368),(165,1325),(263,1278),(360,1232),(459,1171),(553,1098),(569,1131),(796,962),(810,1010),(832,985),(882,958),(920,935),(963,911),(1006,887),(1050,864),(1092,838),(1132,815),(1173,788),(1477,582)],1328)
yy=(560+y/3-360)*4
y=steps(s2,[(70,1633),(120,1598),(172,1562),(225,1526),(275,1490),(327,1455),(378,1420),(426,1384),(476,1349),(529,1313),(796,1015),(812,1090),(867,1055),(919,1020),(968,984),(1017,944),(1062,908),(1115,873),(1245,310),(1258,375),(1302,340),(1347,310),(1392,273),(1436,236),(1480,200),(1520,163.6)],yy)
yy=(360+y/4-70)*3.5
y=steps(s3,[(38,1126),(78,1094),(117,1058),(160,848)],yy);A.append(s3(300,848))
prof=[[round(x(a),3),round(z(b),3)] for a,b in A]
d["pixels"]["S9_intact"]={"unit":"원본 px","h_scale":"1079 px = 54.2 m (외벽 기둥 면~포디움 앞면; 장축·단축 모두 (187.8-79.4)/2 = (155.6-47.2)/2 = 54.2)","v_scale":"981 px = 48.5 m (기단 윗면 y=1080 ~ 코니스 윗면 y=99)","note":"상단 관중석 중 x 1168~1190의 3단은 선이 겹쳐 앞뒤 간격으로 보간","polyline":[[round(a,1),round(b,1)] for a,b in A]}
d["cavea_profile"]={"unit":"m","axes":"[포디움 앞면에서 바깥쪽 거리, 외벽 기단 윗면 기준 높이]","grade":"C","tol":0.3,"points":prof}
def add(id,ko,val,unit,g,src,note="",rng=None,**k):
    e=dict(id=id,ko=ko,value=val,unit=unit,grade=g,src=src,note=note,**k)
    if rng:e["range"]=rng
    d["items"].append(e)
r=lambda y:round(z(y),2)
def rep(id,**k):
    for i in d["items"]:
        if i["id"]==id: i.pop("resolve",None);i.update(k)
rep("podium_h",value=3.75,range=[3.0,5.14],reference_only=False,ko="포디움 바닥 높이 (아레나 기준)",src=["S1","S9","S18","S15"],note="S9 3.75(난간 윗면 4.41), S1 약 4, S18 3.6, S7 약 3. S15는 23팔모=5.14로 혼자 큼")
rep("storey_levels",value={"L1_cap":r(902),"cor1":r(865),"L2_base":r(822),"L2_cap":r(661),"cor2":r(622),"L3_base":r(588),"L3_cap":r(425),"cor3":r(386),"L4_ledge":r(335),"L4_cap":r(142),"cor4":48.5},unit="m (기단 윗면=0)",grade="C",tol=0.6,range="각 값 ±0.6",src=["S9","S16","S15"],note="S16은 도면을 쓰지 않은 독립 측정. 층 간격(기둥머리~기둥머리): 사진 11.72/11.87/14.51, 도면 11.92/11.66/13.99. 절대 높이는 사진이 0.5~1.2 m 낮은데 1층 기둥 밑 눈읽기와 코니스 돌출의 영향으로 보이나 확정하지 못함",resolve="2단계 외벽 칸 제작 전 정밀화")
rep("cavea_rows",value={"podium":5,"m1":8,"m2_lower":9,"m2_upper":6,"m2_summum":9,"ligneis":11},unit="단",grade="C",range="구역별 자료 충돌 내",src=["S9","S18","S1","S19","S20"],note="단 수는 S9. 포디움 5단은 S19, 1구역 8단과 목조 11단은 S18과 일치. S1은 하단 약 20/상단 약 16, S20은 12/19/7로 다르게 셈")
rep("vaults",value="S9 단면 형태",grade="C",range="S9 실측 ±0.3 m",src=["S9","S15"],note="복도 안쪽 높이 S15: 1층 바깥 51팔모=11.4 m, 둘째 50팔모=11.2, 셋째 동일, 넷째 17팔모=3.8. 계단 배치는 S15 p.11 (1→2층 64, 2→3층 52, 3→4층 16, 4→5층 24)")
rep("entrance_w",value=4.62,unit="m",grade="C",range=[4.4,4.92],src=["S15","S1"],note="S15: 축 출입구 4곳 22팔모, 나머지 20팔모. 비율 1.1을 아치 폭 4.20에 곱함. 원값 환산은 4.91")
add("seat","일반 좌석 단 (높이, 깊이)",[0.41,0.72],"m","B",["S15","S9"],"S15 1과 10/12팔모=0.41, 최대 3과 1/4팔모=0.73. S9 하단 구역 0.41 x 0.72로 일치",[[0.39,0.46],[0.60,0.75]])
add("podium_step","포디움 넓은 단 (높이, 깊이)",[0.78,1.63],"m","C",["S9","S19"],"원로원 의자용 5단",[[0.7,1.0],[1.5,1.7]])
add("portico_n","상부 열주 기둥 수",80,"개","B",["S15","S18"],"S18이 S15 계열을 옮겼을 수 있음")
add("portico_col","상부 열주 기둥 몸통 높이 / 전체 높이 / 지름",[6.9,8.36,0.89],"m","B",["S17","S9"],"S17 몸통 약 7 m, 기둥머리 0.9~1.5 m. S9 몸통 6.9, 기둥머리 0.85",[[6.7,7.2],[8.2,9.1],[0.8,1.0]])
add("portico_mat","상부 열주 재질",["치폴리노 대리석","화강암"],"","A",["S1","S17"],"기둥머리는 카라라 대리석")
add("attic_windows","4층 큰 창 수",40,"개","B",["S15","S18","S1"],"두 칸마다 하나. S1도 같은 배치. 사이 칸에 청동 방패(S18)")
add("attic_small","4층 하부 작은 창",40,"개","B",["S1"],"두 아치마다 하나, 큰 창과 엇갈림은 사진으로 확인")
add("statues","2·3층 아치 속 조각상",160,"개","B",["S1","S15","S18"],"층마다 80. 주출입구 위 4곳은 사두마차(S15). 개별 조각상의 모습은 근거 없음")
add("mast","차양 돛대 길이 / 굵기",[9.4,0.42],"m","C",["S15"],"42팔모, 2팔모 조금 못 됨. 코니스 구멍 0.45x0.39",[[8.5,10.0],[0.35,0.45]])
add("velarium","차양 형태","방사형 40폭, 아레나 위는 열림","","C",["S15"],"Lucangeli의 구상. 천의 형태를 보여 주는 유물 근거는 없음","학설 여러 개")
add("cunei","관중석 세로 구획 수",16,"개","C",["S20"],"",[16,16])
add("vomitoria","관중석 출입구 배치",None,"","X",["S9","S15"],"단면 위치는 S9에 있으나 둘레 방향 배치는 자료 없음. S15 3→4층 16곳",resolve="2단계 구역 진입 전")
add("tribunes","단축 끝 황제석·맞은편 특별석",[10.5,4.0],"m","C",["S19","S1"],"크기 약 10.5x4 m. 북쪽이 황제석이라는 추정. 원문 확보 필요",[[10,11],[3.5,4.5]])
add("pavement","외부 트래버틴 포장 폭",17.5,"m","B",["S1"],"바깥 끝에 경계석(cippi)")
add("setting","주변 건물(메타 수단스, 콜로서스, 비너스와 로마 신전, 루두스 마그누스)",None,"","X",["S1"],"위치·치수 미조사",resolve="2단계 외관 진입 전")
add("color","채색","외벽은 밝은 트래버틴 바탕, 내부 복도는 붉은색 등 채색 회벽, 좌석은 흰 대리석","","B",["S18"],"내부 채색은 2013년 복원 때 확인된 언론 보도(원문 미보관)")
json.dump(d,open(p,"w"),ensure_ascii=False,indent=1);print(len(prof),prof[:6],prof[-6:])
