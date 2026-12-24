import json,os
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../reference/dimensions.json");d=json.load(open(p))
if d["version"]!="0.4.1": raise SystemExit("v0.4.1에서만 실행")
d["version"]="0.4.2";I={i["id"]:i for i in d["items"]}
d["sources"]["S24"]="검수자의 pa_01_ORDINI.jpg 단독 역산과 pa_HBIM-3D.png 창 높이 측정 (docs/reviews/review_05.md)"
def up(id,**k):I[id].update(k)
def add(id,ko,v,rng,note,src=("S9","S11"),unit="m"):
    e=dict(id=id,ko=ko,value=v,unit=unit,grade="C",src=list(src),note=note,range=rng);d["items"].append(e);I[id]=e
s=I["storey_levels"];s["value"].update(L1_cap=8.4,cor1=10.3,L2_base=12.1,L2_cap=20.2,cor2=22.1,L3_base=24.05,L3_cap=32.5,cor3=34.1)
s["src"]=["S21","S24","S9","S15"];s["note"]="받침 윗선은 서로 다른 사진의 역산이 모이는 값(12.09/12.1, 23.77/24.0). 코니스는 S21(10.31/22.03/33.88)에 두고 S9(10.63/22.64/34.31)를 범위에 둠. 기둥머리는 S24(8.5/20.4/32.6)와 S9(8.80/20.72/32.38). floor*는 S9. S21의 절대 최고 높이 46.8±0.8 m는 문헌 48.5보다 낮지만, S24의 HBIM 대조는 48.9±0.3 m(3층 아치 높이 전제)로 48.5를 지지"
up("ent1",value=1.9,grade="C",range=[1.7,2.4],src=["S1","S9","S24"],note="S1 2.35, S9 1.83, S24와 S21 조합 약 1.8로 충돌")
up("ent2",value=1.9,grade="C",range=[1.6,2.15],src=["S1","S9","S24"],note="S1 2.10, S9 1.92, S24와 S21 조합 약 1.6으로 충돌")
up("attic1",value=1.8,note="S1 2.35, S9 2.13, S21 1.78로 충돌");up("attic3",value=2.5)
up("pier_w",value=2.54,grade="C",range=[2.4,2.6],src=["S1","S2"],note="S1 2.40. 그러나 A등급인 외곽 187.8x155.6(둘레 540.6 m)과 80칸, 아치 폭 4.20(출입구 4.62)을 지키면 (540.6-4.2x76-4.62x4)/80=2.54가 된다. 충돌로 C. 사용자에게 알릴 것")
up("vaults",value={"L1_outer":[5.1,11.4],"L1_second":[4.5,11.2],"L1_inner4":[3.0,3.8],"L2_outer_crown":23.48,"L2_second_crown":19.3,"L3_crown":31.7})
I["vaults"]["range"].update(L2_outer_crown=[23.0,23.9],L2_second_crown=[18.8,19.8],L3_crown=[31.2,32.1])
up("floor_level",note="신설 계획 23.00. v0.4부터 모델의 Z=0은 외벽 기단 윗면이고 아레나 바닥은 -0.593")
up("cunei",note="S20 검색 인용. 통로가 구역마다 끊기는 것은 S9의 구역 벽(balteus) 때문이며, 끊긴 곳의 출입구 배치는 vomitoria(X)")
add("pedestal","2·3층 받침 (폭, 돌출)",[1.35,.72],[[1.1,1.6],[.5,.9]],"눈읽기")
add("wall4_t","4층 벽 두께",2.0,[1.7,2.3],"S9 1.75~2.0")
add("pil4","4층 벽기둥 (폭, 돌출)",[.85,.22],[[.7,1.1],[.15,.35]],"눈읽기")
add("win4s_z","4층 작은 창 중심 높이",34.9,[34.7,35.1],"HBIM 그림 5곳에서 검수자 측정",("S24",))
add("stylobate","기단 두 단 (단 높이, 바깥으로 나온 거리)",[.22,1.4],[[.17,.3],[1.0,1.8]],"S1 두 단. S15 단 높이 3/4팔모=0.17",("S1","S15","S9"))
add("aisle_w","세로 통로 폭",1.2,[.7,1.5],"제작자 가정")
add("statue_h","조각상 자리표시 높이",3.65,[2.5,4.5],"제작자 가정. 아치 높이에 맞춘 크기")
P=d["pixels"]["S9_intact"]["polyline"];k=[i for i,q in enumerate(P) if abs(q[0]-1145.5)<.6 and abs(q[1]-445)<.8][-1];P.insert(k+1,[1156.7,P[k][1]])
W=[(326,817),(358,782),(392,747),(427,716),(458,685),(490,658),(516,627),(547,593),(579,561),(614,529),(645,495)]
HX,VZ=54.2/1079,48.5/981;f=lambda X,Y:[round((1200+X/3.5-365)*HX,3),round((1080-(70+Y/3.5))*VZ,3)]
d["cavea_profile"]["points"]=[[round((x-365)*HX,3),round((1080-y)*VZ,3)] for x,y in P]
pr=[];y=848
for X,Y in W:pr+=[f(X,y),f(X,Y)];y=Y
d["ligneis_profile"]={"unit":"m","axes":"cavea_profile과 같음","grade":"C","tol":0.3,"src":["S9"],"points":pr,"portico_axis":f(222,0)[0]}
json.dump(d,open(p,"w"),ensure_ascii=False,indent=1)
