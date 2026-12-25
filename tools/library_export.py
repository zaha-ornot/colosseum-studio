"""합격한 모델을 공용 3D 라이브러리(D:/assets3d) 형식으로 바꾼다. 형식은 city-studio 저장소의 tools/asset_library.py와 같다.
  1) python tools/library_export.py scenes            렌더 직전의 두 장면을 build/lib/src_*.blend로 저장
  2) python tools/library_export.py bake <이름>       그 모델을 떼어 가벼운 단계(LOD)를 만들고 재질을 그림으로 굽는다 -> library/assets3d/
  3) python tools/library_export.py list              sources/colosseum-studio.json 을 만든다
  4) python tools/library_install.py D:/assets3d      (PC에서) 라이브러리에 넣는다
블렌더 계산식 재질은 GLB에 담기지 않으므로 색, 요철, (금속만) 거칠기를 그림으로 굽는다. 장면 안의 제자리에서 구워 무늬가 룩 테스트와 같다."""
import json,math,os,re,struct,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));ME="colosseum-studio";LIB=R+"/library/assets3d";SRC=os.environ.get("LIBSRC",R+"/build/lib")
FAC=r"^(wall_L\d|mould_L|entab_L|dado_L|parapet_L|columns_L|capitals_L|capital_L|pilasters_L4|top_wall|corridor_out)"
CC="자체 제작 형상. 재질 그림은 ambientCG(Travertine, Marble)와 Poly Haven의 CC0 자료로 구움"
ST="원본 장면은 룩 테스트 14차 검수 합격(14개 구도의 그림 기준, docs/reviews/review_25.md). 낱개 변환본은 따로 독립 검수함(docs/reviews/review_27.md). 엔진에서 여는 시험은 하지 않음. "
EST="치수표 등급 C와 X(추정) 포함: 사용자 승인 전"
# 이름: 종류, 장면, 고르기, 삼각형 수(단계별), 그림 크기, 약점
A={
"SM_colo_facade_2bay":dict(kind="건물",src="city",cut=(5,7),parts=[("low",FAC,(-1,22.4)),("up",FAC+r"|^shields|^masts",(22.4,60))],tri=(150000,40000),px=4096,weak=["외벽 5, 6번 칸. 타원의 이 자리 곡률이라 다른 자리에 이으면 조금 어긋난다","잘린 양 옆면은 돌 속이 비어 검고 들쭉날쭉하다. 옆면이 보이지 않게 쓴다","벽과 바깥 회랑의 기둥 줄까지만 있고 회랑 안벽, 볼트, 바닥은 없다","난간벽 1.0 m, 돛대 9.4 m, 청동 방패의 모양과 배열은 추정","그림이 1픽셀에 약 2 cm라 10 m 안쪽 근접에서는 돌결이 흐리다. 근접 촬영에는 원본 장면을 쓴다","간략판(LOD1)은 기둥 밑동의 틈과 아치 몰딩의 뭉개짐이 보여 30 m 안쪽에서는 쓰지 않는다(그림을 보고 정한 기준)","2층 이오니아식 기둥머리의 테두리가 거칠다. 근접에는 SM_colo_capital_ionic을 쓴다","방패는 금속 재질이 아니라 색만 입힌 것이다"]),
"SM_colo_capital_corinthian":dict(kind="건물",src="city",obj="capital_L3_10",tri=(60000,15000,4000),px=2048,weak=["3층 반기둥용. 벽에 붙는 뒤쪽은 무늬 없는 민면이다"]),
"SM_colo_capital_pilaster":dict(kind="건물",src="city",obj="capital_L4_10",tri=(60000,15000,4000),px=2048,weak=["4층 벽기둥용. 벽에 붙는 뒤쪽은 무늬 없는 민면이고 위판 밑에 틈이 보인다"]),
"SM_colo_capital_ionic":dict(kind="건물",src="city",near=("^capitals_L2",6,1.1),tri=(30000,8000,2000),px=2048,weak=["2층 반기둥용. 뒤와 속이 빈 껍데기라 뒤에서 보면 안쪽 면이 보인다"]),
"SM_colo_cavea_section":dict(kind="건물",src="arena",cut=(26,30),parts=[("low",r"^(seats_est|baltei_est|podium_est|podium_stairs_est|vomitoria_est|cavea_core)",(-3,60))],tri=(120000,),px=4096,weak=["관중석 네 칸 너비. 가운데의 약 1.3 m 턱, 둘째 줄 출입구 자리, 돌판 나누기, 좌석 색은 추정이고, 관중석 전체가 사용자 승인 전이다","뒷면과 옆면은 열려 있다","가까이 보면 맨 아래 단 왼쪽의 흰 판, 벽의 세로 색 경계와 흰 줄이 보인다","간략판(LOD1)은 통로 벽이 찢겨 뺐다"]),
"SM_colo_titus_baths":dict(kind="건물",src="city",parts=[("wall",r"^X_titus_(brick|butt|relief|stone)",None),("roof",r"^X_titus_(roof|stucco)",None)],tri=(120000,40000),px=4096,yaw=0,weak=["욕장 본체가 아니라 콜로세움 쪽 테라스, 계단, 회랑만 있다. 테라스 윗면은 벽돌 무늬로 덮은 빈 면이다","원경용. 100 m 안쪽에서는 쓰지 않는다. 간략판(LOD1)은 처마가 끊겨 보인다","회랑의 높이와 마감, 부벽, 벽돌을 드러낸 것은 추정"]),
**{f"SM_colo_cippus_{c}":dict(kind="거리시설",src="city",inst=("X_cippus_est",i,"X_staple_est"),tri=(24000,6000,1500),px=2048,weak=["경계석. 구멍의 정확한 자리와 꺾쇠, 깨진 모양은 추정","원점은 지면이고 아래 8 cm는 묻히는 부분이다(높이 값에도 들어 있다)"]) for i,c in enumerate("ABC")},
**{f"SM_colo_statue_{c}":dict(kind="소품",src="city",stat=c,vox=.003 if c=="F" else None,tri=(60000,15000,4000),px=2048,weak=["2.3 m 안팎. 콜로세움에 어떤 상이 있었는지 자료가 없어 자세, 옷주름, 든 물건이 모두 추정",*(["아레초의 미네르바를 뜬 Athena 스캔으로 만든 창 든 미네르바. 콜로세움에 이 상이 있었다는 근거는 없다. 창을 포함한 높이는 2.73 m"] if c=="B" else []),"멀리서 보는 용도. 토가 아래 치마 앞과 등의 자락은 가까이서 뜯긴 듯 어색하다" if c in"DF" else "멀리서 보는 용도",*(["치마 앞 아래쪽에 가는 검은 틈이 있고, 접시 든 손이 뭉툭하다. 가장 낮은 단계(LOD2)는 얼굴이 각져 먼 배경에만 쓴다"] if c=="F" else [])],lic="재질 그림은 ambientCG(Travertine, Marble)와 Poly Haven의 CC0 자료로 구움. 형상은 CC0 스캔(Athena, Hermes: Oliver Laric, 저해상 판 Keijiro Takahashi, github.com/keijiro/ThreeDScans)을 고치고 직접 만든 형상을 더함. 근거의 한계는 colosseum-studio/docs/CREDITS.md") for c in"ABCDEF"},
"SM_colo_statue_pedestal":dict(kind="소품",src="city",obj="X_pedestal_L2_5",tri=(116,),px=1024,weak=["조각상 받침"]),
"SM_colo_shield_bronze":dict(kind="소품",src="city",near=("^shields",None,1.4),tri=(1584,900),px=1024,metal=1,weak=["4층의 청동 방패. 모양과 배열은 추정","한 겹이라 뒷면이 없다. 벽에 붙여 쓴다"]),
"SM_colo_mast":dict(kind="소품",src="city",near=("^masts",None,.45),tri=(1500,400),px=1024,weak=["차양 돛대. 길이 9.4 m는 추정"]),
"SM_colo_paving_lava":dict(kind="바닥",src="city",patch=(r"^X_selce_est",(0,-1),6.),ext=.004,floor=1,tri=(7973,3000),px=4096,weak=["용암석 포장 6 x 6 m. 가장자리가 되풀이되지 않는다","잘린 옆면은 돌 속이 비어 검게 보인다. 가장자리를 묻는다. 가장 넓은 틈의 안쪽 테두리에 갈색 띠가 있다","포장의 범위, 이음 폭과 닳은 정도는 추정. 검수 25가 넓은 전경에서는 무늬가 고르다고 지적"]),
"SM_colo_paving_travertine":dict(kind="바닥",src="city",pave=(5,7),tri=(40000,10000),px=4096,weak=["외벽 앞 트래버틴 포장 두 칸 너비. 닳은 자국은 추정","잘린 옆면은 톱니처럼 비고 검게 보인다. 가장자리를 묻는다","이음 일부가 실처럼 뚫려 있으니 밑에 바닥을 깐다. 간략판(LOD1)은 이음 한 곳이 검게 벌어진다"]),
"SM_colo_sand":dict(kind="바닥",src="arena",patch=(r"^sand$",(-23.6,-3.),10.),tri=(60000,15000),px=4096,weak=["아레나 모래 10 x 10 m. 길, 발자국, 갈퀴 자국은 연출","가장자리가 되풀이되지 않는다"]),
}
# 공용 라이브러리 대시보드에 보이는 한글 이름과 검색어(형식: D:/assets3d/README.md 의 "대시보드")
GROUP="고대 로마";_S="조각상 석상 대리석 동상 신상"
NAME={
"SM_colo_facade_2bay":("콜로세움 외벽 두 칸","외벽 아치 벽 기둥 트래버틴"),
"SM_colo_capital_corinthian":("코린트식 기둥머리 (반기둥용)","주두 기둥 코린트 아칸서스 장식"),
"SM_colo_capital_pilaster":("코린트식 기둥머리 (벽기둥용)","주두 기둥 벽기둥 코린트 장식"),
"SM_colo_capital_ionic":("이오니아식 기둥머리","주두 기둥 이오니아 소용돌이 장식"),
"SM_colo_cavea_section":("콜로세움 관중석 구간","관중석 객석 좌석 계단 출입구 경기장"),
"SM_colo_titus_baths":("티투스 욕장 테라스와 회랑 (원경용)","욕장 목욕탕 회랑 테라스 계단 벽돌 원경 배경"),
"SM_colo_cippus_A":("경계석 A","경계석 돌기둥 말뚝 꺾쇠 거리"),"SM_colo_cippus_B":("경계석 B","경계석 돌기둥 말뚝 꺾쇠 거리"),"SM_colo_cippus_C":("경계석 C (깨진 것)","경계석 돌기둥 말뚝 꺾쇠 깨진 거리"),
"SM_colo_statue_A":("로마 조각상 A (허리에 손을 얹은 여인)",_S+" 여자 여인"),"SM_colo_statue_B":("로마 조각상 B (창 든 미네르바)",_S+" 여신 미네르바 아테나 창 투구"),"SM_colo_statue_C":("로마 조각상 C (베일 쓴 여인)",_S+" 여자 여인 베일"),
"SM_colo_statue_D":("로마 조각상 D (토가 입은 남자)",_S+" 남자 토가"),"SM_colo_statue_E":("로마 조각상 E (망토 두른 남자)",_S+" 남자 망토"),"SM_colo_statue_F":("로마 조각상 F (베일 쓰고 접시 든 남자)",_S+" 남자 토가 베일 제사 접시"),
"SM_colo_statue_pedestal":("조각상 받침대","받침 받침대 좌대 대좌 돌"),
"SM_colo_shield_bronze":("청동 방패 (벽 장식)","방패 청동 금속 녹 장식"),
"SM_colo_mast":("차양 돛대","돛대 기둥 나무 장대 차양 벨라리움"),
"SM_colo_paving_lava":("용암석 포장 6 x 6 m","바닥 길 도로 돌길 포장 현무암 용암석"),
"SM_colo_paving_travertine":("트래버틴 포장","바닥 광장 돌바닥 포장 석판 트래버틴"),
"SM_colo_sand":("아레나 모래 10 x 10 m","바닥 모래 흙 경기장 아레나 발자국"),
}
# 전체 전경 장면의 부분(tools/scene_export.py). 원점이 모두 건물 가운데라 자리 (0,0,0)에 함께 놓으면 맞는다
_F="전체 전경 장면의 한 부분. 원점이 건물 가운데라 다른 SM_colo_full 모델과 함께 (0,0,0)에 놓는다";_L="전체뷰용이다. 면을 크게 줄였으므로 40 m 안쪽 근접에는 쓰지 않는다";full=lambda k,*w,**x:dict(kind=k,tri=(1,),full=1,weak=[_F,*w],**x)
A.update({
"SM_colo_full_exterior_A":full("건물","외벽 80칸 가운데 40칸",_L,"난간벽, 돛대, 방패의 모양과 배열은 추정"),
"SM_colo_full_exterior_B":full("건물","외벽 80칸 가운데 나머지 40칸",_L,"난간벽, 돛대, 방패의 모양과 배열은 추정"),
"SM_colo_full_interior":full("건물","관중석, 상부 열주와 지붕, 안쪽 벽과 볼트, 모래 바닥",_L,"안쪽 회랑은 비례 모형이고, 상부 열주와 목조 좌석, 관중석 일부는 추정이다"),
"SM_colo_full_awning":full("건물","차양. 돛대 240개와 가운데가 열린 형태 말고는 줄과 천의 구성이 모두 학설과 추정이다"),
"SM_colo_full_hills":full("건물","팔라티노와 첼리오 쪽의 옹벽과 건물. 모양은 추정이고 먼 배경 전용"),
"SM_colo_full_plaza":full("바닥","광장의 용암석 포장. 범위와 무늬는 추정",_L),
"SM_colo_full_land":full("바닥","주변 땅 약 2 km. 추정이고 먼 배경 전용. 나무와 덤불은 없다","바닥 그림은 가까운 190 m 안이 1픽셀에 약 10 cm, 그 밖은 약 50 cm라 바닥을 가까이 찍으면 흐리다"),
"SM_colo_full_statues":full("소품","조각상 6종과 받침을 2, 3층 아치 자리마다 놓은 것. 어떤 상이 어디 있었는지 자료가 없어 배열은 추정","가장 낮은 단계의 조각상이라 가까이서는 각져 보인다",lic=A["SM_colo_statue_A"]["lic"]),
"SM_colo_full_cippi":full("거리시설","경계석 186개를 둘레에 놓은 것. 원본 장면의 16가지 모양을 라이브러리의 세 가지로 바꿔 놓았고, 돌 사이의 쇠막대는 뺐다","전체를 두른 것은 추정"),
})
NAME.update({"SM_colo_full_exterior_A":("콜로세움 전체 외벽 (앞 40칸)","외벽 전체 아치 건물"),"SM_colo_full_exterior_B":("콜로세움 전체 외벽 (뒤 40칸)","외벽 전체 아치 건물"),"SM_colo_full_interior":("콜로세움 전체 안쪽 (관중석과 열주)","관중석 객석 안쪽 아레나 모래 열주 지붕"),"SM_colo_full_awning":("콜로세움 차양 (전체)","차양 천막 벨라리움 밧줄"),"SM_colo_full_hills":("콜로세움 주변 언덕의 건물 (원경용)","팔라티노 첼리오 옹벽 언덕 원경 배경"),"SM_colo_full_plaza":("콜로세움 광장 포장 (전체)","광장 바닥 포장 용암석 돌길"),"SM_colo_full_land":("콜로세움 주변 땅 (원경용)","땅 지형 언덕 들판 원경 배경"),"SM_colo_full_statues":("콜로세움 아치의 조각상 (전체 배치)",_S+" 아치 배열"),"SM_colo_full_cippi":("콜로세움 둘레 경계석 (186개)","경계석 돌기둥 말뚝 거리 둘레")})
STF="전체뷰용 변환본. 독립 검수 전. 엔진에서 여는 시험은 하지 않음. "
def label(n):t,g=NAME[n];return dict(title=t,group=GROUP,tags=f"콜로세움 로마 고대 유적 {g}")
HOLD=set(os.environ.get("HOLD","").split(","))   # 검수 불합격이라 목록에 넣지 않는 것
WAIT=["80칸 전체 외벽과 새 전경 모델(fb14, full_lod1): 검수 전","팔라티노와 첼리오 옹벽: 독립 검수 기록 없음","거상과 메타 수단스: 검수가 치수 수정을 요구함","주거지, 상부 열주, 안쪽 회랑: 만드는 중","유적판 외벽: 사진 비교용"]

def scenes():
    import subprocess
    os.makedirs(SRC,exist_ok=True);P=[]
    for f,o,a,e in(("render_looktest.py","city",["hero","800","8"],dict(AGE="1.35",CITY="1",STAT="2,17")),("build_arena.py","arena",["800","8","pod"],dict(NSAND="1800"))):
        s=f"""import sys,os
sys.argv=[{f!r}]+{a!r};f={R+'/tools/'+f!r};sys.path.insert(0,os.path.dirname(f));s=open(f,encoding='utf-8').read();i=s.index('bpy.ops.render.render(write_still=True)')
exec(compile(s[:i].removesuffix('if mixf<=0:')+{f"bpy.ops.wm.save_as_mainfile(filepath={SRC+'/src_'+o+'.blend'!r})"!r},f,'exec'),dict(__name__='__main__',__file__=f))"""
        P.append(subprocess.Popen([sys.executable,"-W","ignore","-c",s],env={**os.environ,**e},cwd=R))
    if any([p.wait() for p in P]):raise SystemExit("장면 저장 실패")

def bake(name):
    import bpy,bmesh,time,numpy as np
    from mathutils import Matrix,Vector
    sys.path.insert(0,R+"/tools");import cavea
    a=A[name];T0=time.time();say=lambda *x:print(f"[{time.time()-T0:5.0f}s]",name,*x,flush=True)
    bpy.ops.wm.open_mainfile(filepath=f"{SRC}/src_{a['src']}.blend");sc=bpy.context.scene;D=bpy.data
    V={i["id"]:i["value"] for i in json.load(open(R+"/reference/dimensions.json",encoding="utf-8"))["items"]};AO,BO=V["outer_major"]/2,V["outer_minor"]/2
    t=np.linspace(0,2*np.pi,40001);s=np.r_[0,np.cumsum(np.hypot(np.diff(AO*np.cos(t)),np.diff(BO*np.sin(t))))];PER=s[-1];ed=cavea.bay_edges(V,PER);ed=np.asarray(ed)
    def at(u):x=float(np.interp(u%PER,s,t));p=Vector((AO*math.cos(x),BO*math.sin(x),0));q=Vector((-AO*math.sin(x),BO*math.cos(x),0)).normalized();return p,q,Vector((q.y,-q.x,0))   # 점, 둘레 방향, 바깥 법선
    M=[o for o in D.objects if o.type=="MESH" and not o.hide_render]
    def bb(o):c=np.array([o.matrix_world@Vector(b) for b in o.bound_box]);return c.min(0),c.max(0)
    def solid(o,planes=(),name=None):
        """장면 좌표로 굳힌 사본. planes: (점, 법선) 바깥쪽을 잘라 낸다"""
        me=o.data.copy();me.transform(o.matrix_world)
        if planes:
            b=bmesh.new();b.from_mesh(me)
            for p,n in planes:bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=p,plane_no=n,clear_outer=True,dist=1e-6)
            b.to_mesh(me);b.free()
        q=D.objects.new("hi_"+o.name,me);sc.collection.objects.link(q);return q
    def pickcut(rx,zr,planes):
        out=[]
        for o in M:
            if not re.match(rx,o.name):continue
            lo,hi=bb(o)
            if zr and not zr[0]<=(lo[2]+hi[2])/2<zr[1]:continue
            c=[Vector((x,y,z)) for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])];dd=[[(v-p).dot(n) for v in c] for p,n in planes]
            if any(min(d)>0 for d in dd):continue
            q=solid(o,planes if any(max(d)>0 for d in dd) else ())
            if len(q.data.polygons):out.append(q)
        return out
    yaw=Matrix.Identity(4);org=None;P=[]
    face=lambda n:Matrix.Rotation(-math.pi/2-math.atan2(n.y,n.x),4,"Z")      # 바깥을 -y로
    if "cut" in a or "pave" in a:
        k0,k1=a.get("cut") or a["pave"];off=1.15 if a["src"]=="city" else 0.;p0,q0,_=at(ed[k0]-off);p1,q1,_=at(ed[k1]-off);pl=[(p0,-q0),(p1,q1)];pm,qm,nm=at((ed[k0]+ed[k1])/2-off);pl0=[(pm,-nm)] if 0 else []
        far=[(Vector((0,0,0)),-nm)];yaw=face(nm if a["src"]=="city" else -nm)       # 관중석은 아레나 쪽이 앞
        P=[(x,pickcut(rx,zr,pl+far)) for x,rx,zr in(a.get("parts") or [("",r"^pavement$",None)])]
    elif "parts" in a:P=[(x,pickcut(rx,zr,[])) for x,rx,zr in a["parts"]]
    elif "obj" in a:
        o=D.objects[a["obj"]];lo,hi=bb(o);c=(lo+hi)/2;n=Vector((c[0]/AO**2,c[1]/BO**2,0));yaw=face(n);P=[("",[solid(o)])]
    elif "stat" in a:
        L=[o for o in M if re.match(f"X_statue_{a['stat']}_L",o.name)];o=max(L,key=lambda o:len(o.data.polygons));hm=D.meshes.get(f"statue_{a['stat']}") or o.data
        if len(o.data.polygons)<2e5:   # 장면에 먼 상만 있으면 원본 고해상을 같은 자리에 놓는다
            mt=o.data.materials[0]
            with D.libraries.load(R+"/build/statues_cc0.blend") as(x,y):y.meshes=[m for m in x.meshes if m==f"statue_{a['stat']}"] or [x_ for x_ in x.objects if 0];y.objects=[q for q in x.objects if q==f"statue_{a['stat']}"]
            hm=y.objects[0].data;hm.materials.clear();hm.materials.append(mt)
        q=o.copy();q.data=hm;sc.collection.objects.link(q);q.name="hi_"+o.name;P=[("",[q])];yaw=o.matrix_world.inverted();org=Vector((0,0,0));o.hide_render=True
        for o in L:o.hide_render=True
    elif "inst" in a:
        rx,i,st=a["inst"];S=[o for o in M if o.name.split(".")[0]==rx];ks=sorted({o.data.name for o in S});o=next(o for o in S if o.data.name==ks[(1,5,9)[i]]);near=[q for q in M if q.name.split(".")[0]==st and (q.matrix_world.translation-o.matrix_world.translation).length<.05]
        H=[]
        for x in[o]+near:q=x.copy();sc.collection.objects.link(q);q.name="hi_"+x.name;x.hide_render=True;H.append(q)
        P=[("",H)];yaw=Matrix.Rotation(math.pi,4,"Z")@o.matrix_world.inverted();org=Vector((0,0,0))
    elif "near" in a:   # 한 물체로 합쳐진 것에서 한 개만: 연결된 덩어리 가운데 고른 자리 둘레 r m 안의 것
        rx,k,r=a["near"];o=next(o for o in M if re.match(rx,o.name));f=np.empty(len(o.data.vertices)*3,"f");o.data.attributes["flat"].data.foreach_get("vector",f);f=f.reshape(-1,3)
        if k is None:
            u0=(ed[8]+ed[9])/2;w=f[abs(f[:,0]-u0)<ed[9]-ed[8]];u=float(w[np.argmin(abs(w[:,0]-u0)),0]);
            for _ in range(12):u=float(w[abs(w[:,0]-u)<r][:,0].mean())
        else:u=float(ed[k])
        keep=set(np.where(abs(f[:,0]-u)<r)[0].tolist());q=solid(o);b=bmesh.new();b.from_mesh(q.data);bmesh.ops.delete(b,geom=[v for v in b.verts if v.index not in keep],context="VERTS");b.to_mesh(q.data);b.free();P=[("",[q])];yaw=face(at(u)[2])
    elif "patch" in a:
        rx,c,w=a["patch"];o=next(o for o in M if re.match(rx,o.name))
        if c[0]==0:c=(0,-(BO+2.15+V["pavement"]+4.3))
        c=Vector((*c,0));P=[("",[solid(o,[(c+Vector(n)*w/2,Vector(n)) for n in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0))])])]
    if a.get("floor"):   # 이음 밑이 비치지 않게 어두운 흙바닥을 깐다
        l,h=bb(P[0][1][0]);z=l[2]+.004;me=D.meshes.new("floor");me.from_pydata([(l[0],l[1],z),(h[0],l[1],z),(h[0],h[1],z),(l[0],h[1],z)],[],[(0,1,2,3)]);mt=D.materials.new("floor");mt.use_nodes=True;e=next(q for q in mt.node_tree.nodes if q.type=="BSDF_PRINCIPLED");e.inputs["Base Color"].default_value=(.045,.036,.028,1);me.materials.append(mt);q=D.objects.new("hi_floor",me);sc.collection.objects.link(q);P[0][1].append(q)
    for x,H in P:say("부분",x,len(H),"개",sum(len(o.data.polygons) for o in H),"면")
    assert all(H for _,H in P)
    # 구울 때 겹치는 원본과 먼 것은 치운다. 가까운 이웃은 때(AO) 계산에 남긴다
    HI={o.name for _,H in P for o in H};box=[bb(o) for _,H in P for o in H];lo=np.min([b[0] for b in box],0)-2.5;hi=np.max([b[1] for b in box],0)+2.5;GO=[]
    for o in list(D.objects):
        if o.name in HI or o.type!="MESH":continue
        l,h=bb(o);base=("cut" in a or "pave" in a or "patch" in a or "near" in a or "obj" in a or "parts" in a)
        rxs=[p[1] for p in a.get("parts",[])]+[a[k][0] for k in("near","patch") if k in a]+(["^"+a["obj"]+"$"] if "obj" in a else [])+(["^pavement$"] if "pave" in a else [])
        if o.hide_render or "obj" in a or "near" in a or (h<lo).any() or (l>hi).any() or re.search("veg",o.name) or (base and any(re.match(r,o.name) for r in rxs)):GO.append(o)
    D.batch_remove(GO);D.batch_remove([m for m in D.meshes if not m.users]);say("정리",len(GO))
    sc.render.engine="CYCLES";cy=sc.cycles;cy.device="CPU";cy.samples=int(os.environ.get("SPP","6"));cy.use_adaptive_sampling=False;cy.use_denoising=False
    allc=np.concatenate([np.array([o.matrix_world@Vector(b) for b in o.bound_box]) for _,H in P for o in H])
    LO=[];w=1/sum(max(1,sum(len(o.data.polygons) for o in H)) for _,H in P)
    def tris(me):me.calc_loop_triangles();return len(me.loop_triangles)
    for x,H in P:
        bpy.ops.object.select_all(action="DESELECT") if bpy.context.object else None;L=[]
        for o in H:m=o.data.copy();m.transform(o.matrix_world);m.materials.clear();[m.attributes.remove(z) for z in list(m.attributes) if not z.is_internal and z.name not in("position","sharp_face","sharp_edge") and not z.is_required];q=D.objects.new("lo",m);sc.collection.objects.link(q);L.append(q)
        for q in D.objects:q.select_set(q in L)
        bpy.context.view_layer.objects.active=L[0]
        if len(L)>1:bpy.ops.object.join()
        o=bpy.context.view_layer.objects.active;n=0;tg=a["tri"][0]*(1 if len(P)==1 else .5)
        if a.get("vox"):   # 겹친 옷자락을 겉면 하나로 합친다(줄일 때 안쪽 겹이 비어져 나오지 않게)
            d=o.modifiers.new("v","REMESH");d.mode="VOXEL";d.voxel_size=a["vox"];bpy.ops.object.modifier_apply(modifier="v")
        n=tris(o.data)
        while o.data.uv_layers:o.data.uv_layers.remove(o.data.uv_layers[0])
        if n>tg*1.02:
            d=o.modifiers.new("d","DECIMATE");d.ratio=tg/n;bpy.ops.object.modifier_apply(modifier="d")
        say("줄임",x,n,"->",tris(o.data));o.data.shade_smooth();o.data.set_sharp_from_angle(angle=math.radians(35))
        bpy.ops.object.mode_set(mode="EDIT");bpy.ops.mesh.select_all(action="SELECT");bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=0.0,area_weight=.2,scale_to_bounds=False);bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=1.5/a["px"],margin_method="ADD",rotate=True,shape_method="AABB");bpy.ops.object.mode_set(mode="OBJECT");say("펼침",x)
        o.name=f"{name}_{x}" if x else name;LO.append((x,o,H))
        for k in("visible_camera","visible_diffuse","visible_glossy","visible_transmission","visible_volume_scatter","visible_shadow"):setattr(o,k,False)
    os.makedirs(LIB+"/textures",exist_ok=True);TX={}
    def emit(kind):   # 재질의 색(또는 거칠기, 금속)을 그대로 내보내게 잇는다
        for m in{s.material for _,_,H in LO for o in H for s in o.material_slots if s.material}:
            T=m.node_tree;b=next(q for q in T.nodes if q.type=="BSDF_PRINCIPLED");out=next(q for q in T.nodes if q.type=="OUTPUT_MATERIAL");e=T.nodes.get("LIBE") or T.nodes.new("ShaderNodeEmission");e.name="LIBE"
            if kind=="color":
                i=b.inputs["Base Color"];[T.links.new(l.from_socket,e.inputs[0]) for l in i.links] or setattr(e.inputs[0],"default_value",i.default_value)
            else:
                c=T.nodes.new("ShaderNodeCombineColor");c.inputs[0].default_value=1
                for k,j in(("Roughness",1),("Metallic",2)):i=b.inputs[k];[T.links.new(l.from_socket,c.inputs[j]) for l in i.links] or setattr(c.inputs[j],"default_value",i.default_value)
                T.links.new(c.outputs[0],e.inputs[0])
            T.links.new(e.outputs[0],out.inputs[0])
            for l in list(out.inputs["Displacement"].links):T.links.remove(l)
    big=float((allc.max(0)-allc.min(0)).max());ext=a.get("ext") or min(.04,max(.004,big*.004))
    from scipy.ndimage import distance_transform_edt
    for kind in["normal","color"]+(["orm"] if a.get("metal") else []):
        if kind!="normal":emit(kind)
        for x,o,H in LO:
            px=a["px"];im=D.images.new(f"b_{x}_{kind}",px,px,alpha=True,float_buffer=False);im.generated_color=(0,0,0,0);im.colorspace_settings.name="sRGB" if kind=="color" else "Non-Color"
            m=D.materials.new("bk");m.use_nodes=True;n=m.node_tree.nodes.new("ShaderNodeTexImage");n.image=im;m.node_tree.nodes.active=n;o.data.materials.clear();o.data.materials.append(m)
            for _,o2,H2 in LO:   # 다른 부분은 올리지 않는다(메모리)
                for q in[o2]+H2:q.hide_render=o2!=o
            for q in D.objects:q.select_set(q in H or q==o)
            bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type="NORMAL" if kind=="normal" else "EMIT",use_selected_to_active=True,cage_extrusion=ext,max_ray_distance=ext*3,margin=0,use_clear=True,normal_space="TANGENT")
            v=np.empty(px*px*4,"f");im.pixels.foreach_get(v);v=v.reshape(px,px,4);bad=v[...,3]<.5
            if kind=="normal":bad|=(abs(np.linalg.norm(v[...,:3]*2-1,axis=2)-1)>.25)
            say("구움",x,kind,"빈 곳",round(float(bad.mean()),3))
            i=distance_transform_edt(bad,return_distances=False,return_indices=True);v=v[i[0],i[1],:3]
            from PIL import Image
            f=f"T_{name[3:]}{'_'+x if x else ''}_{dict(color='BC',normal='N',orm='ORM')[kind]}.jpg";Image.fromarray((np.clip(v[::-1],0,1)*255+.5).astype("u1")).save(f"{LIB}/textures/{f}",quality=93 if kind=="color" else 95,subsampling=0);TX[x,kind]=f;D.images.remove(im)
    # 라이브러리 좌표로: 앞이 -y, 바닥 가운데가 원점
    c=np.array([yaw@Vector(v) for v in np.concatenate([np.array([o.data.vertices[i].co for i in range(0,len(o.data.vertices),max(1,len(o.data.vertices)//20000))]) for _,o,_ in LO])]);fin=(Matrix.Translation(-Vector(((c[:,0].min()+c[:,0].max())/2,(c[:,1].min()+c[:,1].max())/2,c[:,2].min()))) if org is None else Matrix.Identity(4))@yaw
    for x,o,_ in LO:
        o.data.transform(fin);m=D.materials.new(f"M_{name[3:]}{'_'+x if x else ''}");m.use_nodes=True;o.data.materials.clear();o.data.materials.append(m);o.data.update()
    d=f"{LIB}/models/{a['kind']}/{name}";os.makedirs(d,exist_ok=True);lods={};N0=sum(tris(o.data) for _,o,_ in LO)
    for l,tg in enumerate(a["tri"]):
        Q=[]
        for x,o,_ in LO:
            q=o.copy();q.data=o.data.copy();sc.collection.objects.link(q)
            if l:
                bpy.context.view_layer.objects.active=q;z=q.modifiers.new("d","DECIMATE");z.ratio=min(1,tg/N0);bpy.ops.object.modifier_apply(modifier="d");q.data.set_sharp_from_angle(angle=math.radians(45))
            Q.append(q)
        for o in D.objects:o.select_set(o in Q)
        nt=sum(tris(q.data) for q in Q);g=f"{d}/{name}{'' if l==0 else f'_LOD{l}'}.glb"
        bpy.ops.export_scene.gltf(filepath=g,export_format="GLB",use_selection=True,export_yup=True,export_materials="EXPORT",export_image_format="NONE",export_animations=False,export_attributes=False)
        b=open(g,"rb").read();n=struct.unpack_from("<I",b,12)[0];J=json.loads(b[20:20+n]);rest=b[20+n:];J["samplers"]=[dict(magFilter=9729,minFilter=9987)];J["images"]=[];J["textures"]=[]
        def tex(f):J["images"].append(dict(uri="../../../textures/"+f,mimeType="image/jpeg",name=f[:-4]));J["textures"].append(dict(sampler=0,source=len(J["images"])-1));return dict(index=len(J["textures"])-1)
        for m in J["materials"]:
            x=next(x for x,o,_ in LO if m["name"].split(".")[0]==f"M_{name[3:]}{'_'+x if x else ''}");p=dict(baseColorTexture=tex(TX[x,"color"]),metallicFactor=0,roughnessFactor=.85)
            if (x,"orm") in TX:p.update(metallicRoughnessTexture=tex(TX[x,"orm"]),metallicFactor=1,roughnessFactor=1)
            m.clear();m.update(name=f"M_{name[3:]}{'_'+x if x else ''}",pbrMetallicRoughness=p,normalTexture=tex(TX[x,"normal"]),doubleSided=True)
        j=json.dumps(J,ensure_ascii=False,separators=(",",":")).encode();j+=b" "*(-len(j)%4);open(g,"wb").write(struct.pack("<4sIIII",b"glTF",2,20+len(j)+len(rest),len(j),0x4E4F534A)+j+rest);lods[str(l)]=dict(file=os.path.relpath(g,LIB).replace("\\","/"),triangles=nt)
        if l==0:c=np.array([v.co for q in Q for v in q.data.vertices]);size=[round(float(z),3) for z in c.max(0)-c.min(0)]
        for q in Q:D.objects.remove(q)
    I=dict(name=name,**label(name),kind=a["kind"],lods=lods,status=ST+EST,license=a.get("lic") or CC,weak=a["weak"],source=f"{ME}/tools/library_export.py",size_m=size)
    json.dump(I,open(d+"/info.json","w",encoding="utf-8"),ensure_ascii=False,indent=1);json.dump(dict(textures=sorted(TX.values())),open(f"{SRC}/{name}.json","w"));say("완료",size,{k:v["triangles"] for k,v in lods.items()})

def listing():
    M={};F=[]
    for n,a in A.items():
        at=f"{a['kind']}/{n}";p=f"{LIB}/models/{at}/info.json"
        if n in HOLD or not os.path.exists(p):print("뺌" if n in HOLD else "없음",n);continue
        I=M[at]=json.load(open(p,encoding="utf-8"));I.update(**label(n),status=(STF if a.get("full") else ST)+EST,license=a.get("lic") or CC,weak=a["weak"])
        for l in[l for l in I["lods"] if int(l)>=len(a["tri"])]:os.remove(f"{LIB}/{I['lods'].pop(l)['file']}")
        for v in I["lods"].values():b=open(f"{LIB}/{v['file']}","rb").read();J=json.loads(b[20:20+struct.unpack_from("<I",b,12)[0]]);v["triangles"]=sum(J["accessors"][q["indices"]]["count"]//3 for m in J["meshes"] for q in m["primitives"])
        json.dump(I,open(p,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
        F+=[f"models/{at}/info.json"]+[v["file"] for v in I["lods"].values()]
        for v in I["lods"].values():b=open(f"{LIB}/{v['file']}","rb").read();J=json.loads(b[20:20+struct.unpack_from("<I",b,12)[0]]);F+=[i["uri"].removeprefix("../../../") for i in J["images"]]
    F=sorted(set(F));miss=[f for f in F if not os.path.exists(f"{LIB}/{f}")];assert not miss,miss
    os.makedirs(LIB+"/sources",exist_ok=True);json.dump(dict(project=ME,models=M,files=F),open(f"{LIB}/sources/{ME}.json","w",encoding="utf-8"),ensure_ascii=False,indent=0);print("모델",len(M),"파일",len(F),"MB",round(sum(os.path.getsize(f"{LIB}/{f}") for f in F)/1e6))
def preview(names,px=384,out=None):
    """city-studio의 미리보기와 같은 구도와 빛. 저장한 GLB를 다시 읽어 그리므로 파일이 온전한지도 확인된다"""
    import bpy;from mathutils import Vector
    for n in names:
        d=f"{LIB}/models/{A[n]['kind']}/{n}";I=json.load(open(d+"/info.json",encoding="utf-8"))
        for l in(["0"] if out is None else list(I["lods"])):
            bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f"{LIB}/{I['lods'][l]['file']}");S=bpy.context.scene;P=[x.matrix_world@Vector(c) for x in S.objects if x.type=="MESH" for c in x.bound_box];lo,hi=[Vector([g(p[i] for p in P) for i in range(3)]) for g in(min,max)];mid=(lo+hi)/2;r=max((hi-lo).length/2,.01)
            assert bpy.data.images and all(i.size[0]>0 for i in bpy.data.images if i.type=="IMAGE"),n
            w=bpy.data.worlds.new("w");S.world=w;w.use_nodes=True;b=next(q for q in w.node_tree.nodes if q.type=="BACKGROUND");b.inputs[0].default_value=(.55,.6,.66,1);b.inputs[1].default_value=.9
            L=bpy.data.objects.new("s",bpy.data.lights.new("s","SUN"));L.data.energy=3.5;L.rotation_euler=(math.radians(50),0,math.radians(-25));S.collection.objects.link(L);c=bpy.data.objects.new("c",bpy.data.cameras.new("c"));S.collection.objects.link(c);S.camera=c;c.data.angle=math.radians(35);e=Vector((.62,-1,.5)).normalized();c.location=mid+e*r/math.sin(math.radians(17.5))*1.02;c.rotation_euler=(-e).to_track_quat("-Z","Y").to_euler();c.data.clip_start=r*.01;c.data.clip_end=r*20
            S.render.engine="CYCLES";S.cycles.samples=24;S.cycles.use_denoising=True;S.cycles.max_bounces=3;S.view_settings.view_transform="Standard";S.render.resolution_x=S.render.resolution_y=px;S.render.image_settings.file_format="JPEG";S.render.image_settings.quality=88;S.render.filepath=d+"/preview.jpg" if out is None else f"{out}/{n}_{l}.jpg";bpy.ops.render.render(write_still=True)
if __name__=="__main__":
    c=sys.argv[1]
    if c=="scenes":scenes()
    elif c=="bake":[bake(n) for n in sys.argv[2:]]
    elif c=="preview":preview(sys.argv[2:] or list(A))
    elif c=="look":preview(sys.argv[3:],720,sys.argv[2])
    elif c=="list":listing()
    elif c=="names":print(*A)
