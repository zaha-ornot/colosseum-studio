"""v0.4.4 -> v0.5.0: 실측 도판 S27(Desgodetz 1682), S28(Taylor & Cresy 1821-22) 반영"""
import json,os
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"../reference/dimensions.json");d=json.load(open(p))
if d["version"]!="0.4.4":raise SystemExit("v0.4.4에서만 실행")
d["version"]="0.5.0";I={i["id"]:i for i in d["items"]};S=d["sources"]
S["S27"]="Desgodetz, Les edifices antiques de Rome, 1682, 실측 도판 I~XIII (reference/surveys/desgodetz_*.png). 1 pied=0.32484 m"
S["S28"]="Taylor & Cresy, Architectural Antiquities of Rome 2권, 1821-22, 도판과 본문 (reference/surveys/cresy_*.png, sources/web/cresy_taylor_colosseum.txt)"
def u(k,v,g,src,r,n):
    e=I[k];old=e["value"];e.update(value=v,grade=g,src=src);e.pop("resolve",None)
    if r is None:e.pop("range",None)
    else:e["range"]=r
    e["note"]=f"{n} (이전 값 {old})" if not isinstance(old,dict) else n
u("arch_w",4.42,"A",["S27","S28"],[4.2,4.42],"S27 13pi7po=4.412, S28 14'6\"=4.42로 독립 일치. S1은 4.2")
u("arch_h1",7.29,"B",["S27","S1"],[7.05,7.29],"S27 7.289. S1 7.05");u("arch_h2",6.62,"B",["S27","S1"],[6.45,6.62],"S27 6.619. S1 6.45");u("arch_h3",6.6,"B",["S27","S1"],[6.4,6.61],"S27 6.605. S1 6.4")
u("pier_w",2.31,"B",["S27","S28"],[2.28,2.42],"둘레를 80칸으로 나누고 아치 4.42, 출입구 4.98을 뺀 값. S27 직접 실측 2.40")
u("entrance_w",4.98,"B",["S28","S25"],[4.62,5.6],"S28 북쪽 중앙 출입구 16'4\"=4.978")
u("ent1",2.0,"B",["S27","S1","S26"],[1.7,2.4],"S27 1.996");u("ent2",2.02,"B",["S27","S1","S26"],[1.6,2.4],"S27 2.017")
u("attic1",2.12,"B",["S27"],[1.7,2.4],"2층 받침대 높이, S27 2.118");u("attic2",1.95,"B",["S1","S27"],None,"S27 1.949로 확인");u("attic3",2.61,"B",["S27"],[2.1,2.85],"S27 2.612")
u("col_r",.4433,"B",["S27","S28"],[.4,.5],"S27 지름 2pi8 3/4po=0.8865");u("pil4",[.8865,.148],"B",["S27"],[[.7,1.1],[.14,.35]],"S27 폭 60, 돌출 10 parties")
u("win4",[2.04,39.53,42.16],"B",["S27","S24"],[[1.2,2.1],[39.2,39.9],[41.8,42.6]],"S27: 폭 138, 높이 178.5 parties. 높이는 사진 역산값 39.55/42.22와 일치. 배열: 주출입구 칸은 작은 창")
u("win4s",[.65,1.232],"B",["S27"],[[.6,1.3],[.9,1.5]],"S27 2pi x 3pi9 1/4po")
u("win4s_z",35.3,"C",["S27","S24"],[34.7,35.35],"S27은 받침 몰딩 바로 위(34.70~35.93). S24 사진 역산은 중심 34.9: 재확인 필요")
u("corbel_z",[42.49,43.11,.56],"B",["S27","S28"],[[42.1,43.1],[42.8,43.8],[.5,1.0]],"S27 높이 42.5, 돌출 38 parties. 사진 역산과 높이 일치")
u("mast",[9.4,.38],"C",["S15","S25","S28","S27"],[[8.5,10],[.35,.4]],"굵기 상한은 받침 홈: S27 0.399, S28 0.381. 길이는 S15")
u("cor_over",1.28,"B",["S27"],[.9,1.4],"1층 코니스가 벽면에서 1.284(4 pieds)")
z=I["storey_levels"];z["value"].update(L1_cap=8.45,cor1=10.45,L2_base=12.57,L2_cap=20.41,cor2=22.43,L3_base=24.37,L3_cap=32.17,cor3=34.18,L4_ledge=36.79,L4_cap=46.03,cor4=48.27,floor2=12.57,floor3=24.37)
z["grade"]="B";z["src"]=["S27","S21","S24","S9","S15"];z.pop("resolve",None);z["value"]["top_wall"]=49.64;z["range"]["top_wall"]=[48.5,49.8]
z["note"]="S27 실측 합산. 총높이 48.27은 문헌 48.5와 0.5% 차. 사진 역산의 L2_base 12.1, L3_base 24.05와 다름: 받침대 코니스가 기둥 밑동을 가리기 때문으로 봄(검수 확인 대상). top_wall은 코니스 위 1.374 m 낮은 벽, S28·S9 유무 대조 필요"
u("entrance_porch",None,"X",["S25","S28"],None,"S28 본문과 도판 CXXIX에 북쪽 출입구 주랑의 대리석 기둥 근거. 크기 판독 전");I["entrance_porch"]["resolve"]="3단계 주출입구 제작 전"
d["orders"]="reference/orders.json (S27 몰딩 치수표)"
json.dump(d,open(p,"w"),ensure_ascii=False,indent=1)
