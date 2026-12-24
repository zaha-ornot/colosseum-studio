"""완전체 블록아웃. 모든 치수는 reference/dimensions.json에서 읽는다. Blender(bpy)에서 실행.
사용: python3 tools/build_blockout.py  -> build/blockout.blend, build/blockout_check.json
좌표: X=장축, Y=단축, Z=외벽 기단 윗면 0. 단위 m."""
import bpy,json,math,os,sys
import numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,R+"/tools");from plan_curve import ring as _ring,inverse as _inv;import cavea
J=json.load(open(R+"/reference/dimensions.json"));V={i["id"]:i["value"] for i in J["items"]};Z=V["storey_levels"]
AO,BO=V["outer_major"]/2,V["outer_minor"]/2; AP,BP=V["podium_face"][0]/2,V["podium_face"][1]/2
DEP=AO-AP; NB=V["bays"]; COLR=V["col_r"]
ARENA=J["cavea_profile"]["points"][0][1]
# ---- 바깥 고리의 등간격 매개변수 (d = 외벽 기둥면에서 안쪽으로 들어간 거리)
t=np.linspace(0,2*np.pi,40001);xy=np.c_[AO*np.cos(t),BO*np.sin(t)]
s=np.r_[0,np.cumsum(np.hypot(*np.diff(xy,axis=0).T))];PER=s[-1]
def ang(u): return np.interp(np.mod(u,PER),s,t)
def pt(u,d,z): # 고리는 두 반축에서 d를 뺀 타원, 둘레 방향 짝은 외벽 법선(plan_curve.py)
    x,y=_ring(AO,BO,ang(u),d);return (float(x),float(y),z)
def nrm(u):
    a=ang(u);n=np.array([math.cos(a)/AO,math.sin(a)/BO]);return n/np.hypot(*n)
SB=json.load(open(R+"/reference/orders.json"))["wall_setback_m"];INNER=[2.653,2.612,2.59,SB[3]+V["wall4_t"]]   # 층마다 물러난 벽면과 안쪽 면(S27 도판 III, build_looktest.py와 같은 값)
# ---- 칸 경계: 축 출입구 4칸은 넓게, 나머지는 균등
w=np.ones(NB)*(PER-4*(V["entrance_w"]-V["arch_w"]))/NB
for k in(0,20,40,60):w[k]+=V["entrance_w"]-V["arch_w"]
edge=np.r_[0,np.cumsum(w)]-w[0]/2  # 0번 칸 중앙이 장축 끝
class M:
    def __init__(s,n,mat):s.v=[];s.f=[];s.n=n;s.m=mat
    def q(s,*p):
        i=len(s.v);s.v+=list(p);s.f.append(tuple(range(i,i+len(p))))
    def done(s,smooth=False):
        me=bpy.data.meshes.new(s.n);me.from_pydata(s.v,[],s.f);me.validate();
        import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-4);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free()
        me.materials.append(MAT[s.m]);o=bpy.data.objects.new(s.n,me);bpy.context.scene.collection.objects.link(o);return o
bpy.ops.wm.read_factory_settings(use_empty=True)
MAT={}
for n,c,r in(("trav",(.62,.53,.41),.85),("marble",(.78,.75,.69),.55),("sand",(.60,.46,.29),1),("wood",(.25,.14,.07),.8),("cipo",(.42,.50,.42),.4),("bronze",(.45,.28,.08),.35),("cloth",(.72,.62,.45),1),("stucco",(.45,.10,.06),.9),("pink",(1,.05,.45),.6),("estimate",(.95,.45,.05),.6),("pave",(.50,.45,.37),.9),("ground",(.28,.24,.17),1)):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes["Principled BSDF"];b.inputs["Base Color"].default_value=(*c,1);b.inputs["Roughness"].default_value=r
    if n=="bronze":b.inputs["Metallic"].default_value=1
    MAT[n]=m
def revolve(name,prof,mat,n=480):
    """prof: [(d,z)] 단면 폴리라인을 고리 전체로 돌린다"""
    m=M(name,mat);us=np.linspace(0,PER,n+1)
    for i in range(n):
        for (d0,z0),(d1,z1) in zip(prof,prof[1:]):
            m.q(pt(us[i],d0,z0),pt(us[i+1],d0,z0),pt(us[i+1],d1,z1),pt(us[i],d1,z1))
    return m.done()
def arcade(name,d,dep,z0,z1,sill,archw,archh,mat,seg=10):
    """아치가 뚫린 벽 고리. sill=아치 바닥 높이, archh=바닥에서 꼭대기까지"""
    m=M(name,mat)
    for k in range(NB):
        a,b=edge[k],edge[k+1];c=(a+b)/2;aw=(V["entrance_w"] if k%20==0 else archw)*(AO-d)/AO if d>1 else (V["entrance_w"] if k%20==0 else archw)
        sc=PER/(PER-2*math.pi*d);h=min(aw/2*sc,(b-a)/2-.25);r=aw/2;top=sill+archh;sp=top-r
        P=[(c-h,sill),(c-h,sp)]+[(c-h*math.cos(q),sp+r*math.sin(q)) for q in np.linspace(0,math.pi,seg*2+1)[1:-1]]+[(c+h,sp),(c+h,sill)]
        for dd in(d,d+dep):
            F=lambda u,z:pt(u,dd,z)
            m.q(F(a,z0),F(P[0][0],z0),F(P[0][0],sp),F(a,sp));m.q(F(P[-1][0],z0),F(b,z0),F(b,sp),F(P[-1][0],sp))
            if sill>z0+.01:m.q(F(c-h,z0),F(c+h,z0),F(c+h,sill),F(c-h,sill))
            m.q(F(a,sp),F(c-h,sp),F(c-h,z1),F(a,z1));m.q(F(c+h,sp),F(b,sp),F(b,z1),F(c+h,z1))
            for p,q in zip(P[1:-1],P[2:-1]):m.q(F(*p),F(*q),F(q[0],z1),F(p[0],z1))
        for p,q in zip(P,P[1:]):m.q(pt(p[0],d,p[1]),pt(q[0],d,q[1]),pt(q[0],d+dep,q[1]),pt(p[0],d+dep,p[1]))
        m.q(pt(c-h,d,sill),pt(c+h,d,sill),pt(c+h,d+dep,sill),pt(c-h,d+dep,sill));m.q(pt(a,d,z1),pt(b,d,z1),pt(b,d+dep,z1),pt(a,d+dep,z1))
    return m.done()
def lathe(m,u,d,prof,seg=14,off=0):
    x,y,_=pt(u,d,0)
    for i in range(seg):
        a,b=2*math.pi*i/seg,2*math.pi*(i+1)/seg
        for(r0,z0),(r1,z1) in zip(prof,prof[1:]):
            m.q((x+r0*math.cos(a),y+r0*math.sin(a),z0),(x+r0*math.cos(b),y+r0*math.sin(b),z0),(x+r1*math.cos(b),y+r1*math.sin(b),z1),(x+r1*math.cos(a),y+r1*math.sin(a),z1))
def box(m,u,d,wd,z0,z1,out,inn=0):
    n=nrm(u);T=np.array([-n[1],n[0]]);p=np.array(pt(u,d,0)[:2])
    c=[p-T*wd/2-n*inn,p+T*wd/2-n*inn,p+T*wd/2+n*out,p-T*wd/2+n*out]
    B=[(*q,z0) for q in c];U=[(*q,z1) for q in c]
    m.q(*B[::-1]);m.q(*U)
    for i in range(4):j=(i+1)%4;m.q(B[i],B[j],U[j],U[i])
# ===== 외벽. 기둥 앞면이 d=0, 벽면이 d=WF
WF=0.;PD=V["pier_d"];OV=V["cor_over"]   # 187.8x155.6 = 벽면(d=0). 반기둥과 코니스는 음수 d
FL=[0,Z["floor2"],Z["floor3"],Z["floor4"]]
# 아치 바닥 높이: 꼭대기는 도면·사진 사이에 두고 S1 아치 높이를 뺀다
AH=[V["arch_h1"],V["arch_h2"],V["arch_h3"]];ZL=[0,Z["cor1"],Z["cor2"],Z["cor3"]]
SILL=[0,FL[1],FL[2]];CR=[a+b for a,b in zip(SILL,AH)]  # 회랑 바닥에서 S1 아치 높이
CAPZ=[Z["L1_cap"],Z["L2_cap"],Z["L3_cap"]];BASE=[.0,Z["L2_base"],Z["L3_base"]]
for i in range(3):arcade(f"facade_L{i+1}",SB[i],INNER[i]-SB[i],ZL[i],ZL[i+1],SILL[i],V["arch_w"],AH[i],"trav")
def ent(name,z0,z1,w):revolve(name,[(w,z0),(w-.35,z0),(w-.35,z0+.35*(z1-z0)),(w-.28,z0+.36*(z1-z0)),(w-.28,z0+.68*(z1-z0)),(w-OV+.1,z1-.25),(w-OV,z1),(max(w,SB[min(3,1+SB.index(w))]),z1)],"trav")
ent("entab_1",CAPZ[0],ZL[1],SB[0]);ent("entab_2",CAPZ[1],ZL[2],SB[1]);ent("entab_3",CAPZ[2],ZL[3],SB[2])
m=M("half_columns","trav");mp=M("pedestals","trav")
for k in range(NB):
    u=edge[k]
    for i in range(3):
        zb,zc=BASE[i],CAPZ[i]
        if i:box(mp,u,SB[i],V["pedestal"][0],ZL[i],zb,V["pedestal"][1])
        ch=[.45,.45,1.0][i]
        lathe(m,u,SB[i]-.2,[(COLR*1.3,zb),(COLR*1.3,zb+.2),(COLR,zb+.4),(COLR*.87,zc-ch),(COLR*1.25,zc-.15),(COLR*1.25,zc)])
m.done();mp.done()
# 4층(벽면이 0.58 m 물러나 있다)
W4=SB[3];T4=V["wall4_t"];L4=Z["L4_ledge"];CC=Z["L4_cap"];TOP=Z["cor4"];mC=M("L4_wall","trav");ms=M("shields_bronze","bronze");mp=M("L4_pilasters","trav");mk=M("corbels","trav");mm=M("masts","wood")
zw0,zw1=V["win4"][1:]
kz0,kz1,kp=V["corbel_z"]
for k in range(NB):
    a,b=edge[k],edge[k+1];c=(a+b)/2;hw=V["win4"][0]/2
    holes=[(c-hw,c+hw,zw0,zw1)] if k%2 else [(c-V["win4s"][0]/2,c+V["win4s"][0]/2,V["win4s_z"]-V["win4s"][1]/2,V["win4s_z"]+V["win4s"][1]/2)]
    for (u0,u1,q0,q1) in holes:
        for dd in(W4,W4+T4):
            F=lambda u,z:pt(u,dd,z)
            mC.q(F(a,ZL[3]),F(u0,ZL[3]),F(u0,TOP),F(a,TOP));mC.q(F(u1,ZL[3]),F(b,ZL[3]),F(b,TOP),F(u1,TOP))
            mC.q(F(u0,ZL[3]),F(u1,ZL[3]),F(u1,q0),F(u0,q0));mC.q(F(u0,q1),F(u1,q1),F(u1,TOP),F(u0,TOP))
        for (p,q) in(((u0,q0),(u1,q0)),((u1,q0),(u1,q1)),((u1,q1),(u0,q1)),((u0,q1),(u0,q0))):
            mC.q(pt(p[0],W4,p[1]),pt(q[0],W4,q[1]),pt(q[0],W4+T4,q[1]),pt(p[0],W4+T4,p[1]))
    if k%2==0:
        n=nrm(c);p=np.array(pt(c,W4,0)[:2]);T=np.array([-n[1],n[0]]);zc=(zw0+zw1)/2;rr=V["shield_d"]/2;S=24
        ring=lambda r,o:[(*(p+T*r*math.cos(q)+n*o),zc+r*math.sin(q)) for q in np.linspace(0,2*math.pi,S,endpoint=False)]
        A,B=ring(rr,.02),ring(.35,.30)
        for i in range(S):ms.q(A[i],A[(i+1)%S],B[(i+1)%S],B[i])
        ms.q(*B)
    box(mp,edge[k],W4,1.15,ZL[3],L4,.35);box(mp,edge[k],W4,V["pil4"][0],L4,CC-1.0,V["pil4"][1]);box(mp,edge[k],W4,1.05,CC-1.0,CC,.38)
    for f in(1/6,.5,5/6):
        u=a+(b-a)*f;box(mk,u,W4,.6,kz0,kz1,kp)
        l,th=V["mast"];box(mm,u,W4-.55+th/2,th,kz1,kz1+l,0,th)
for q in(mC,ms,mp,mk,mm):q.done()
revolve("L4_ledge",[(W4,L4-.25),(W4-.42,L4-.1),(W4-.42,L4),(W4,L4)],"trav")
revolve("entab_4",[(W4,CC),(W4-.3,CC),(W4-.3,CC+.7),(W4-.4,CC+1.2),(W4-OV+.05,TOP-.3),(W4-OV,TOP),(W4+T4,TOP)],"trav")
sh0,su=V["stylobate"];TR=.35;so=su+TR;GZ=-2*sh0   # su=맨 윗단 앞 끝(S28 본문 5 ft 11 in), TR=아랫단 디딤 폭(C: S28 평면 그림에서 약 0.40)
revolve("stylobate",[(-so,GZ),(-so,GZ+sh0),(-su,GZ+sh0),(-su,-.01),(INNER[0],-.01)],"trav")
revolve("pavement",[(-so,GZ),(-so-V["pavement"],GZ)],"pave")
mc=M("cippi","trav")
for k in range(NB):box(mc,edge[k],-so-V["pavement"],V["cippus"][0],GZ,GZ+V["cippus"][2],V["cippus"][1])
mc.done()
# ===== 둘째·셋째 벽과 회랑
d2=WF+PD+V["amb1"];d3=d2+V["wall2_t"]+V["amb2"]
for i,(q0,q1) in enumerate(zip(FL,FL[1:])):
    arcade(f"wall2_L{i+1}",d2,V["wall2_t"],q0,q1,q0+.02,V["arch_w"]*.95,AH[i]-.3,"stucco",6)
    dd=d3 if i<2 else d2+1.4;e_=INNER[i]-.05   # 외벽 안쪽 면에 5 cm 물린다
    revolve(f"floor_{i+1}",[(e_,q1-.6),(e_,q1),(dd,q1),(dd,q1-.6),(e_,q1-.6)],"trav",240)
revolve("wall3",[(d3,0),(d3,FL[2]+.5)],"stucco",240);revolve("floor_0",[(INNER[0]-.05,0),(d3,0)],"pave",240)
def vault(n,d0,d1,spring,crown,mat="stucco"):
    w=(d1-d0)/2;h=min(w,crown-spring);revolve(n,[(d0+w-w*math.cos(q),crown-h+h*math.sin(q)) for q in np.linspace(0,math.pi,13)],mat,240)
q=V["vaults"];a0=WF+PD-.12;b0=d2+.08;c0=d2+V["wall2_t"]
vault("vault_L1_outer",a0,b0,0,q["L1_outer"][1]);vault("vault_L1_second",c0,d3,0,q["L1_second"][1])
vault("vault_L2_outer",a0,b0,FL[1],q["L2_outer_crown"]);vault("vault_L2_second",c0,d3,FL[1],q["L2_second_crown"]);vault("vault_L3_outer",a0,b0,FL[2],q["L3_crown"])
hi=q["L1_inner4"][1];wi=V["amb4"][1];e0=DEP-V["amb4"][0]-wi;z4=.59 # 넷째 회랑: 안쪽 벽 5.83(S19 실측 합), 바깥 벽 9.2와 바닥 높이는 S9
revolve("inner4_walls_floor",[(e0,z4+hi-wi/2),(e0,z4),(e0+wi,z4),(e0+wi,z4+hi-wi/2)],"stucco",240);vault("vault_L1_inner4",e0,e0+wi,z4,z4+hi)
# ===== 관중석
P=[(DEP-x,z) for x,z in J["cavea_profile"]["points"]]
OPS=cavea.openings(J,V,PER);HWB=lambda o:(o["w"]+o["bt"])*PER/(PER-2*math.pi*(DEP-(o["xs"]+o["xw"])/2))   # 반 폭을 외벽 둘레 좌표로(평균 비율, 어림)
m=M("cavea","marble");us=np.unique(np.r_[np.linspace(0,PER,641),[o["U"]+e*HWB(o) for o in OPS for e in(-1,1)]]);ms=M("cavea_vomitoria_sides","marble")   # 출입구 자리에서만 좌석을 비우고 뒷벽을 세운다
for u0,u1 in zip(us,us[1:]):
    pp=J["cavea_profile"]["points"]
    for o in OPS:
        if abs((u0+u1)/2-o["U"])<HWB(o):pp=cavea.trench(pp,o)
    for (x0,z0),(x1,z1) in zip(pp,pp[1:]):m.q(pt(u0,DEP-x0,z0),pt(u1,DEP-x0,z0),pt(u1,DEP-x1,z1),pt(u0,DEP-x1,z1))
for o in OPS:
    for e in(-1,1):ms.q(*[pt(o["U"]+e*HWB(o),DEP-x,z) for x,z in cavea.side(o)])
m.done();ms.done()
pc=P[-1][0];pz=P[-1][1]
m=M("aisles","trav") # 세로 통로 위치: 16구획(C), 폭은 가정
aw=V["aisle_w"]/2;sp=cavea.aisle_span(OPS,J["vomitoria_profile"])   # 높은 벽 아래는 출입구마다 아랫줄까지, 위는 예전처럼 16곳
AIS=[(o["U"],*sp[o["name"]]) for o in OPS]+[(o["U"],*sp["door"]) for o in OPS if o["name"]=="middle"]+[(PER*(k+.5)/V["cunei"],38.6,44.3) for k in range(V["cunei"])]
for c,xa,xb in AIS:
    for (d0,z0),(d1,z1) in zip(P[4:-2],P[5:-1]):
        if abs(z1-z0)>.8 or not(xa<=DEP-d0<=xb and xa<=DEP-d1<=xb):continue
        m.q(pt(c-aw,d0+.03,z0+.03),pt(c+aw,d0+.03,z0+.03),pt(c+aw,d1+.03,z1+.03),pt(c-aw,d1+.03,z1+.03))
m.done()
WB=INNER[3];LSH=.06   # 4층 벽 안쪽 면. 단면도(S9)의 목조석을 아레나 쪽으로 6 cm(허용 0.3 m 안) 옮겨 맨 윗단 깊이를 다른 단과 같게 한다
revolve("ligneis_floor",[(pc,pz),(WB-.05,pz)],"wood",320)
LP=J["ligneis_profile"];pr=[(DEP-x+LSH,z) for x,z in LP["points"]];pr.append((WB-.05,pr[-1][1]));revolve("ligneis_seats",pr,"wood",320)
m=M("portico_columns","cipo");mh=M("portico_caps","marble");dc=DEP-LP["portico_axis"];sh,tot,dia=V["portico_col"];zb=pz
bh=(tot-sh)*.42
for k in range(V["portico_n"]):
    u=(edge[k]+edge[k+1])/2
    lathe(m,u,dc,[(dia/2,zb+bh),(dia/2*.86,zb+bh+sh)],16);r=dia/2
    lathe(mh,u,dc,[(r*1.5,zb),(r*1.5,zb+.2),(r*1.1,zb+bh)],16);lathe(mh,u,dc,[(r*.86,zb+bh+sh),(r*1.05,zb+bh+sh+.3),(r*1.5,zb+tot)],16)
m.done();mh.done();zt=zb+tot
revolve("portico_roof",[(WB-.05,zt+.55),(dc-.4,zt+.55),(dc-.4,zt),(dc+.4,zt),(dc+.4,zt+.9),(dc+1.2,TOP-.1),(dc+1.2,TOP),(WB-.05,TOP)],"wood",320)
# ===== 아레나 바닥과 지면
m=M("arena_floor","sand");U=np.linspace(0,PER,321)[:-1];GP=V["floor_gap"];m.q(*[pt(u,DEP+GP,ARENA) for u in U]);m.done()
revolve("floor_gap",[(DEP,ARENA),(DEP,ARENA-1.5),(DEP+GP,ARENA-1.5),(DEP+GP,ARENA)],"wood",320)
m=M("ground","ground");U=np.linspace(0,PER,241)
for i in range(240):m.q(pt(U[i],-so-V["pavement"],GZ-.02),pt(U[i+1],-so-V["pavement"],GZ-.02),pt(U[i+1],-400,GZ-.02),pt(U[i],-400,GZ-.02))
m.done()
# ===== 조각상 자리(실제 형상 미정: 단순 실루엣)
m=M("statue_placeholders","marble")
for i in(1,2):
    for k in range(NB):
        if i==1 and k%20==0:continue  # 주출입구 위는 사두마차 자리(X)
        c=(edge[k]+edge[k+1])/2;sp_,sb_=V["statue_h"];z=SILL[i];box(m,c,SB[i]+.90,1.0,z,z+sp_,.85,0);h_=sb_/2.85
        lathe(m,c,SB[i]+.475,[(r_*h_,z+sp_+z_*h_) for r_,z_ in((.42,0),(.38,1.6),(.48,2.1),(.15,2.4),(.2,2.7),(0,2.85))],8)
m.done()
m=M("parapets","trav")
for i in(1,2):
    for k in range(NB):
        c=(edge[k]+edge[k+1])/2;w_=V["entrance_w"] if k%20==0 else V["arch_w"];box(m,c,SB[i]+.90,w_,FL[i],FL[i]+V["parapet"],.60,0)   # 앞면은 받침보다 0.25 m 안쪽(두께와 물림은 X, 한 몸인 것은 B)
m.done()
revolve("portico_backwall",[(WB+.02,pr[-1][1]),(WB+.02,zt)],"stucco",320)   # 좌석 맨 윗단 위쪽만. 큰 창(39.5~42.2)은 좌석 밑 공간으로 열린다
# ===== 근거 부족(X) 자리표시: 분홍색
m=M("X_fence","pink")
for k in range(80):box(m,PER*k/80,DEP+1.2,.12,ARENA,ARENA+3.5,.12)
m.done()
m=M("X_gates_quadrigas","pink");mt=M("tribunes_estimate","estimate")
for u in(0,PER/2):box(m,u,DEP+.05,4.6,ARENA,ARENA+3.4,.1,.1)
for u in(PER/4,PER*3/4):box(mt,u,DEP-V["tribunes"][1],V["tribunes"][0],ARENA+V["podium_h"],ARENA+V["podium_h"]+2.4,0,V["tribunes"][1]);box(m,u,WF-.6,4.2,FL[1],FL[1]+3,.8,.8)
for u in(0,PER/2):box(m,u,WF-.6,4.2,FL[1],FL[1]+3,.8,.8)
m.done();mt.done()
# ===== 차양(학설 단계, 따로 켜고 끔)
m=M("velarium_hypothesis","cloth");zm=kz1+V["mast"][0]-.4;IN=math.sqrt(V["velarium"]["length"]**2-6.5**2);NS=V["velarium"]["sails"];G=10
MU=lambda j:edge[j//3]+(edge[j//3+1]-edge[j//3])*(2*(j%3)+1)/6   # j번 돛대의 둘레 위치
for k in range(NS):
    u0,u1=MU(6*k),MU(6*k+5)   # 돛대 6개(5간격, 평균 11.3 m)에 한 폭. 돛 사이는 돛대 1간격
    for i in range(G):
        for j in range(4):
            def S(a,b):
                f=a/G;g=b/4;d=.2+(IN-.2)*f;zz=zm-6*f-1.2*math.sin(math.pi*f)-.5*math.sin(math.pi*g)*(1-.3*f);return pt(u0+(u1-u0)*g,d,zz)
            m.q(S(i,j),S(i+1,j),S(i+1,j+1),S(i,j+1))
m.done()
# ===== 완성 메시에서 다시 재기
def bb(n):
    v=np.array([q.co[:] for q in bpy.data.objects[n].data.vertices]);return v.min(0),v.max(0)
def span(n,z0,z1):
    v=np.array([q.co[:] for q in bpy.data.objects[n].data.vertices]);v=v[(v[:,2]>z0-1e-3)&(v[:,2]<z1+1e-3)];return v
C={}
l,h=bb("half_columns");hc=np.array([q.co[:] for q in bpy.data.objects["half_columns"].data.vertices])
fv=np.vstack([[q.co[:] for q in bpy.data.objects["facade_L1"].data.vertices]]);C["pier_face_size"]=[float(np.ptp(fv[:,0])),float(np.ptp(fv[:,1]))];C["entab_4_top"]=bb("entab_4")[1][2];C["arena"]=[float(q) for q in (bb("arena_floor")[1]-bb("arena_floor")[0])[:2]]
cv=np.array([q.co[:] for q in bpy.data.objects["cavea"].data.vertices]);C["cavea_z"]=[cv[:,2].min(),cv[:,2].max()]
for i in range(3):
    # 1번 칸(일반) 아치 실측
    c=(edge[1]+edge[2])/2;p=np.array(pt(c,SB[i],0));v=np.array([q.co[:] for q in bpy.data.objects[f"facade_L{i+1}"].data.vertices])
    n=nrm(c);T=np.array([-n[1],n[0]]);rel=v[:,:2]-p[:2];tx=rel@T;dn=rel@n;g=v[(abs(dn)<.12)&(abs(tx)<2.4)];gt=tx[(abs(dn)<.12)&(abs(tx)<2.4)]
    gz=g[:,2];e=gz[(gz>SILL[i]-.01)&(gz<CR[i]+.01)];C[f"arch{i+1}"]=[float(np.ptp(gt[(gz>SILL[i]-.01)&(gz<CR[i]+.01)])),float(np.ptp(e))]

Cz=lambda n:float(np.array([q.co[2] for q in bpy.data.objects[n].data.vertices]).max())
C["cornice_tops"]=[Cz("entab_1"),Cz("entab_2"),Cz("entab_3")];C["floors"]=[Cz("floor_1"),Cz("floor_2"),Cz("floor_3")]
C["portico_total"]=Cz("portico_caps")-float(np.array([q.co[2] for q in bpy.data.objects["portico_caps"].data.vertices]).min())

def obj(n):return np.array([q.co[:] for q in bpy.data.objects[n].data.vertices])
def dof(v): # 벽면 기준 안쪽 거리(장축 끝 근처 점만)
    w=v[(abs(v[:,1])<1.2)&(v[:,0]>0)];return AO-(w[:,0]/np.sqrt(np.maximum(1-(w[:,1]/BO)**2,1e-9)))
W2=dof(obj("wall2_L1"));C["amb1"]=float(W2.min()-V["pier_d"]);C["amb2"]=float(dof(obj("wall3")).max()-W2.max())
af=obj("arena_floor");C["floor_gap"]=float((np.ptp(obj("cavea")[:,0][abs(obj("cavea")[:,2]-ARENA)<.01])-np.ptp(af[:,0]))/2)
g=edge[1]+(edge[2]-edge[1])/2;v=obj("facade_L1")
def arch_edges(c):
    p=np.array(pt(c,WF,0));n=nrm(c);T=np.array([-n[1],n[0]]);r_=v[:,:2]-p[:2];tx=r_@T;m_=(abs(r_@n)<.12)&(abs(tx)<2.4)&(abs(v[:,2]-3.0)<9);z_=v[m_,2];t_=tx[m_];q_=(z_<.01)&(abs(t_)<2.3);return v[m_][q_]
A1,A2=arch_edges(g),arch_edges(edge[2]+(edge[3]-edge[2])/2)
C["pier_w"]=float(min(np.hypot(*(a[:2]-b[:2])) for a in A1 for b in A2))
vl=obj("velarium_hypothesis");rr_=np.hypot(vl[:,0]/(AO-.2),vl[:,1]/(BO-.2));C["velarium_outer_w"]=float(V["velarium"]["outer_w"])
u_=(MU(0)+MU(5))/2;p_=np.array(pt(u_,.2,0))[:2];n_=nrm(u_);T_=np.array([-n_[1],n_[0]]);q_=vl[:,:2]-p_;m_=(np.hypot(*q_.T)<6.5)&(rr_>.995);C["velarium_outer_w"]=float(np.ptp((q_@T_)[m_]))
rr=np.hypot(vl[:,0]/(AO-dc-1.2),vl[:,1]/(BO-dc-1.2));C["velarium_over_roof_min"]=float(vl[rr>1][:,2].min()-TOP)
C["vault_crowns"]=[float(obj(n)[:,2].max())-o for n,o in(("vault_L1_outer",0),("vault_L1_second",0),("vault_L1_inner4",z4))]
C["counts"]={"portico":V["portico_n"],"corbels":len(bpy.data.objects["corbels"].data.polygons)//6,"masts":len(bpy.data.objects["masts"].data.polygons)//6,"pilasters":len(bpy.data.objects["L4_pilasters"].data.polygons)//18}
C["tris"]=sum(len(p.vertices)-2 for o in bpy.data.objects if o.type=="MESH" for p in o.data.polygons)
C={k:(float(v) if isinstance(v,np.floating) else [float(q) for q in v] if isinstance(v,(list,tuple)) else v) for k,v in C.items()}
json.dump(C,open(R+"/build/"+os.environ.get("OUT","blockout")+"_check.json","w"),indent=1);print(json.dumps(C))
bpy.ops.wm.save_as_mainfile(filepath=R+"/build/"+os.environ.get("OUT","blockout")+".blend")
