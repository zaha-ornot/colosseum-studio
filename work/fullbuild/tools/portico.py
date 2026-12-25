"""상부 열주, 지붕, 목조 좌석(전경용 준비본). 비례 모형 blend를 연 뒤 portico.build(R)로 부른다. 비례 모형의 portico_*, ligneis_*를 바꾼다.
자리와 근거 (S 번호는 reference/dimensions.json의 sources, 자세한 표는 work/fullbuild/PORTICO.md)
- 기둥 80, 몸통 6.90/전체 8.36/지름 0.89, 축 자리: 치수표(B, C). 홈 없는 통돌 몸통, 주초의 단면: X. 주두: 코린트식(S1, S17), 높이 0.90(S17의 0.9~1.5 안)은 C, 잎 무늬 없는 형태는 외벽 3층 주두를 빌린 것(X)
- 엔타블러처: 전체 높이는 S9(C), 단면은 외벽 3층 것(S27)을 줄여 씀(X). 천장 보, 장선, 까치발: S9(C), 폭과 간격 X
- 지붕: 평평한 형태는 S1 본문과 S9, S25(C). S1의 주석에는 외벽 꼭대기까지 닿는 덮인 회랑이라는 다른 복원도 있다. 겉면은 판자 위에 부순 벽돌 석회와 벽돌판을 깐 바깥 바닥(비트루비우스 7권 1장의 일반 규칙)을 옮겨 온 것이라 X
- 목조 좌석 11단: 단 수는 비문과 S15, S28(표 cavea_rows), 단면은 S9(C). 판자 나누기, 계단 자리 X. 뒷벽 붉은색: S25(C)"""
import bpy,json,math,os,sys,numpy as np
from mathutils import Matrix
COL={"portcipo":[(.455,.465,.385),(.49,.475,.395)],"portgran":[(.40,.375,.335)],"portmarb":[(.56,.52,.445),(.52,.48,.41),(.585,.545,.47)],"portred":[(.27,.090,.060)],"portbeam":[(.17,.105,.062)],"portfloor":[(.45,.41,.34),(.42,.38,.315)],
 "ligneis":[(.29,.195,.120),(.25,.165,.100),(.325,.225,.140),(.27,.185,.120)],"rooftile":[(.375,.300,.225),(.335,.270,.210),(.415,.335,.250),(.360,.305,.240),(.310,.245,.190)],"roofedge":[(.47,.43,.36)]}
def build(R):
    sys.path.insert(0,R+"/tools");from plan_curve import ring,tangent;import cavea
    J=json.load(open(R+"/reference/dimensions.json"));V={i["id"]:i["value"] for i in J["items"]};O=json.load(open(R+"/reference/orders.json"));p=O["part_m"];SB=O["wall_setback_m"]
    AO,BO=V["outer_major"]/2,V["outer_minor"]/2;DEP=AO-V["podium_face"][0]/2;t=np.linspace(0,2*np.pi,40001);s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.c_[AO*np.cos(t),BO*np.sin(t)],axis=0).T))];PER=s[-1];edge=cavea.bay_edges(V,PER);sc=bpy.context.scene;rng=np.random.default_rng(23)
    LP=J["ligneis_profile"];dc=DEP-LP["portico_axis"];WB=SB[3]+V["wall4_t"];pz=LP["points"][0][1];sh,tot,dia=V["portico_col"];zt=pz+tot;TOP=V["storey_levels"]["cor4"];N=V["portico_n"];uc=np.array([(edge[k]+edge[k+1])/2 for k in range(N)])
    def pe(u,d,z):u=np.asarray(u,float);x,y=ring(AO,BO,np.interp(u%PER,s,t),np.broadcast_to(d,u.shape));return np.c_[x,y,np.broadcast_to(z,u.shape)]
    def gl(u,d):q=pe(np.array([u-.3,u+.3]),d,0.);return float(np.hypot(*(q[1]-q[0])[:2]))/.6   # 그 깊이에서 둘레 좌표 1의 실제 길이
    def mat(k,i):
        n=f"{k}{'abcdefgh'[i]}";m=bpy.data.materials.get(n)
        if not m:m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes["Principled BSDF"];b.inputs["Base Color"].default_value=(*COL[k][i],1);b.inputs["Roughness"].default_value=.85
        return m
    class M:
        def __init__(s,name,key):s.n=name;s.k=key;s.v=[];s.f=[];s.m=[];s.c=0
        def add(s,v,f,m=None):s.v.append(np.asarray(v));s.f+=[tuple(int(i)+s.c for i in q) for q in f];s.m+=[int(rng.integers(len(COL[s.k]))) if m is None else m]*len(f);s.c+=len(v)
        def box(s,u0,u1,d0,d1,z0,z1,m=None,k=1,z2=None):
            """둘레 u0~u1, 깊이 d0(외벽 쪽)~d1(아레나 쪽), 높이 z0~z1. k: 둘레 방향 나누기. z2: 아레나 쪽 (밑, 위) 높이가 다를 때"""
            U=np.linspace(u0,u1,k+1);a,b=z2 or(z0,z1);V_=np.concatenate([pe(U,d,z) for d,z in((d0,z0),(d1,a),(d1,b),(d0,z1))]);n=k+1;F=[(j*n+i,((j+1)%4)*n+i,((j+1)%4)*n+i+1,j*n+i+1) for j in range(4) for i in range(k)]+[(0,3*n,2*n,n),(k,n+k,2*n+k,3*n+k)];s.add(V_,F,m)
        def sec(s,u0,u1,P,k,m=None,cap=True):
            """단면 P=[(d,z)...](닫힘)을 u0~u1로 뽑는다"""
            U=np.linspace(u0,u1,k+1);n=k+1;h=len(P);s.add(np.concatenate([pe(U,d,z) for d,z in P]),[(j*n+i,((j+1)%h)*n+i,((j+1)%h)*n+i+1,j*n+i+1) for j in range(h) for i in range(k)]+([tuple(j*n for j in range(h))[::-1],tuple(j*n+k for j in range(h))] if cap else []),m)
        def done(s,smooth=False):
            me=bpy.data.meshes.new(s.n);me.from_pydata(np.concatenate(s.v).tolist(),[],s.f);[me.materials.append(mat(s.k,i)) for i in range(len(COL[s.k]))];me.polygons.foreach_set("material_index",s.m);me.polygons.foreach_set("use_smooth",[smooth]*len(s.f));me.update();import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free()
            o=bpy.data.objects.new(s.n,me);sc.collection.objects.link(o);print(s.n,len(s.f),"면");return o
    for o in list(bpy.data.objects):
        if o.name.startswith(("portico_","ligneis_")):bpy.data.objects.remove(o)
    # ---------- 기둥: 물체마다 같은 메시를 가리킨다. 자리의 접선과 안쪽 방향에 맞춘다
    rt=dia/2*.86;ks=rt/(O["O3"]["corinth"]["r"]*p);hc=O["O3"]["corinth"]["h"]*p*ks;hb=tot-sh-hc;r=dia/2;print("주두 높이 %.3f 주초 %.3f 줄임 %.3f"%(hc,hb,ks))
    def lathe(q,n,seg=28):q=np.array(q);A=np.linspace(0,2*np.pi,seg,endpoint=False);v=np.concatenate([np.c_[a*np.cos(A),a*np.sin(A),np.full(seg,z)] for a,z in q]);return v,[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(len(q)-1) for j in range(seg)]
    pl=hb*.30;h1=hb-pl;tor=lambda z0,h,ro:[(ro-h/2+h/2*math.sin(a),z0+h/2-h/2*math.cos(a)) for a in np.linspace(0,math.pi,7)]
    base=tor(pl,h1*.36,r*1.38)+[(r*1.24,pl+h1*.38),(r*1.24,pl+h1*.42),(r*1.14,pl+h1*.50),(r*1.13,pl+h1*.58),(r*1.19,pl+h1*.66)]+tor(pl+h1*.67,h1*.25,r*1.23)+[(r*1.10,pl+h1*.93),(r*1.10,hb)]   # 아티카식(X)
    shaft=[(r*1.10,hb),(r*1.10,hb+.05),(r*1.0,hb+.13)]+[(r*(1-.14*max(0,(f-.30)/.70)**1.6),hb+.13+(sh-.30)*f) for f in np.linspace(.08,1,9)]+[(rt*1.10,hb+sh-.13),(rt*1.13,hb+sh-.09),(rt*1.10,hb+sh-.05),(rt*1.0,hb+sh-.04),(rt,hb+sh)]   # 배흘림과 띠(X)
    def one(name,v,f,key,i,sm=True):me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,q)) for q in v],[],f);me.materials.append(mat(key,i));me.polygons.foreach_set("use_smooth",[sm]*len(f));me.update();return me
    v,f=lathe(base,"b");q=r*1.40;n=len(v);v=np.r_[v,[(x*q,y*q,z) for z in(0,pl) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]];f=f+[(n+4,n+5,n+6,n+7)]+[(n+i,n+(i+1)%4,n+4+(i+1)%4,n+4+i) for i in range(4)];MB=one("portico_base",v,f,"portmarb",0,False)
    v,f=lathe(shaft,"s");MS=[one(f"portico_shaft{i}",v,f,*k) for i,k in enumerate((("portcipo",0),("portcipo",1),("portgran",0)))]
    import bmesh   # 주두: 외벽 3층의 반쪽 주두(공유 메시 LOD1)를 축에서 잘라 두 벌을 등지게 붙인다
    cf=next(x for x in(R+"/work/fullbuild/build/fb_caps_lod1.blend",R+"/build/fb_caps_lod1.blend") if os.path.exists(x))
    with bpy.data.libraries.load(cf,link=False) as(a,b):b.meshes=[x for x in a.meshes if x.startswith("cap3_")]
    CP=[]
    for me in list(b.meshes):
        b_=bmesh.new();b_.from_mesh(me);bmesh.ops.bisect_plane(b_,geom=b_.verts[:]+b_.edges[:]+b_.faces[:],plane_co=(0,SB[2],0),plane_no=(0,1,0),clear_outer=True);z0=V["storey_levels"]["L3_cap"]-O["O3"]["corinth"]["h"]*p
        bmesh.ops.transform(b_,matrix=Matrix.Scale(ks,4)@Matrix.Translation((0,-SB[2],-z0)),verts=b_.verts[:]);g=bmesh.ops.duplicate(b_,geom=b_.verts[:]+b_.edges[:]+b_.faces[:]);bmesh.ops.transform(b_,matrix=Matrix.Rotation(math.pi,4,"Z"),verts=[x for x in g["geom"] if isinstance(x,bmesh.types.BMVert)])
        m2=bpy.data.meshes.new("portico_capital");b_.to_mesh(m2);b_.free();m2.materials.clear();m2.materials.append(mat("portmarb",2));CP.append(m2);bpy.data.meshes.remove(me)
    pk=rng.choice(3,N,p=(.38,.27,.35));last=-1
    for k in range(N):
        a=float(np.interp(uc[k]%PER,s,t));tx,ty=map(float,tangent(AO,BO,a));x,y=map(float,ring(AO,BO,a,dc));T=lambda z:Matrix.Translation((x,y,z))@Matrix(((tx,-ty,0,0),(ty,tx,0,0),(0,0,1,0),(0,0,0,1)))
        c=int(rng.choice([i for i in range(len(CP)) if i!=last]));last=c
        for nm,me,z in(("portico_base",MB,pz),("portico_shaft",MS[pk[k]],pz),("portico_capital",CP[c],pz+hb+sh)):o=bpy.data.objects.new(f"{nm}_{k}",me);o.matrix_world=T(z);sc.collection.objects.link(o)
    # ---------- 엔타블러처: 기둥 축마다 이음
    TT=[("cornice",O["O3"]["cornice"]),("frieze",O["O3"]["frieze"]),("architrave",O["O3"]["architrave"])];H=sum(q[0] for _,L in TT for q in L);kz=(TOP-zt)/(H*p);P=[];z=TOP
    for _,L in TT:
        for h,a,b,ty in L:
            z1=z-h*p*kz;P.append((dc+a*p*ks,z))
            if ty in"yro":P.append((dc+((a+b)/2+(1.2 if ty=="r" else 0))*p*ks,(z+z1)/2))
            P.append((dc+b*p*ks,z1));z=z1
    back=dc-O["O3"]["corinth"]["r"]*p*ks;P+=[(back,zt),(back,TOP)];e=M("portico_entablature","portmarb");print("엔타블러처 높이 %.2f 세로 줄임 %.3f"%(TOP-zt,kz))
    for k in range(N):u1=uc[(k+1)%N]+(PER if k==N-1 else 0);e.sec(uc[k]+.0015,u1-.0015,P,4)
    mo=O["O3"]["modillion"];zm=TOP-sum(q[0] for q in O["O3"]["cornice"][:4])*p*kz;L_=PER*gl(PER/8,dc);nm=int(round(L_/((mo["w"]+mo["gap"])*p*ks)/N))*N;w=PER/nm*mo["w"]/(mo["w"]+mo["gap"])
    for j in range(nm):u=uc[0]+PER*j/nm;e.box(u-w/2,u+w/2,dc+O["O3"]["cornice"][4][1]*p*ks-.02,dc+mo["proj"]*p*ks,zm-mo["h"]*p*kz,zm+.003,0)
    e.done()
    # ---------- 천장과 지붕 (높이는 S9에서 비례로 읽음)
    fz=lambda q:zt+(TOP-zt)*q;b0,b1,j1=fz(.25),fz(.61),fz(.805);bm=M("portico_beams","portbeam")
    for k in range(2*N):   # 큰 보: 기둥마다, 그 사이에 하나 더
        u=uc[k//2] if k%2==0 else (uc[k//2]+(uc[(k//2+1)%N]+(PER if k//2==N-1 else 0)))/2;h=.21/gl(u,6.);bm.box(u-h,u+h,WB-.05,back+.02,b0,b1);bm.box(u-h*.8,u+h*.8,WB-.05,WB+.62,b0-.42,b0,z2=(b0-.10,b0))   # 까치발
    for d in np.linspace(WB+.35,back-.35,7):   # 장선
        for k in range(N):bm.box(uc[k],uc[(k+1)%N]+(PER if k==N-1 else 0),d-.10,d+.10,b1-.002,j1,k=4)
    for k in range(N):bm.box(uc[k],uc[(k+1)%N]+(PER if k==N-1 else 0),WB-.05,back+.05,j1,j1+.07,k=4)
    bm.done();rf=M("portico_roof","rooftile");ze=TOP-.035;fall=2/160;d0,d1=WB-.05,back+.0;nr=int(round((d1-d0)/.592));D=np.linspace(d1,d0,nr+1)   # 두 발(0.592 m) 벽돌판 줄. 물매는 10발에 2손가락(1.25%), 외벽 쪽으로 낮아진다
    for i,(a,b) in enumerate(zip(D,D[1:])):
        L=PER*gl(PER/8,(a+b)/2);n=int(round(L/1.776));U=(np.arange(n+1)+.5*(i%2))*PER/n;n_=2
        for u0,u1 in zip(U,U[1:]):za,zb=ze-(d1-a)*fall,ze-(d1-b)*fall;g=.006;rf.add(np.concatenate([pe(np.array([u0+g,u1-g]),a-g,za),pe(np.array([u1-g,u0+g]),b+g,zb)]),[(0,1,2,3)])
    rf.done();rb=M("portico_roof_bed","roofedge");[rb.sec(PER*k/N,PER*(k+1)/N,[(d1+.02,j1+.07),(d1+.02,ze-.010),(d0,ze-.010-(d1-d0)*fall),(d0,j1+.07)],4,cap=False) for k in range(N)];rb.done()
    # ---------- 뒷벽과 바닥
    Q=[(DEP-x+.06,z) for x,z in LP["points"]];rw=M("portico_backwall","portred");[rw.box(PER*k/N,PER*(k+1)/N,WB-.03,WB+.02,Q[-1][1]-.1,j1,k=4) for k in range(N)];rw.done()
    fl=M("ligneis_floor","portfloor");x0=dc+.02;dd=np.linspace(Q[0][0]-.3,dc+.80,4)   # 기둥 줄 밑과 좌석 앞의 바닥: S9는 볼트 위의 굳은 바닥. 판 나누기 X
    for i,(a,b) in enumerate(zip(dd,dd[1:])):
        n=int(PER*gl(PER/8,a)/1.9);U=(np.arange(n+1)+.5*(i%2))*PER/n
        for u0,u1 in zip(U,U[1:]):fl.box(u0+.002,u1-.002,a+.002,b-.002,pz-.10,pz+rng.normal(0,.0015))
    [fl.box(PER*k/N,PER*(k+1)/N,WB-.05,Q[0][0]-.3,pz-.10,pz-.004,k=4) for k in range(N)];fl.done()
    # ---------- 목조 좌석
    g=M("ligneis_seats","ligneis");rows=[(Q[2*i+1][0],Q[2*i][1],Q[2*i+1][1],Q[2*i+2][0] if 2*i+2<len(Q)-0 and i<10 else WB+.02) for i in range(len(Q)//2)];print("목조 단",len(rows),"단 높이 %.2f~%.2f, 깊이 %.2f~%.2f"%(min(b-a for _,a,b,_ in rows),max(b-a for _,a,b,_ in rows),min(a-d for a,_,_,d in rows),max(a-d for a,_,_,d in rows)))
    AI=[PER*(k+.5)/V["cunei"] for k in range(V["cunei"])]
    for i,(da,z0,z1,db) in enumerate(rows):
        n=int(PER*gl(PER/8,da)/3.0);U=np.arange(n+1)*PER/n;U[1:-1]+=rng.uniform(-.35,.35,n-1);md=(da+.035+db)/2
        for u0,u1 in zip(U,U[1:]):
            e_=.004;g.box(u0+e_,u1-e_,md+.004,da+.035,z1-.05,z1+rng.normal(0,.002),k=2);g.box(u0+e_,u1-e_,db-.01,md-.004,z1-.05,z1+rng.normal(0,.002),k=2);g.box(u0+e_,u1-e_,da-.03,da,z0-.01,z1-.05,k=2)
        for u in AI:   # 세로 계단: 한 단을 둘로 나눈 디딤
            w=V["aisle_w"]/2/gl(u,da);m_=int(rng.integers(4));g.box(u-w,u+w,da-.01,da+(da-db)*.52,z0-.01 if i else pz,(z0+z1)/2,m_)
    for k in range(2*N):   # 밑의 틀(S9): 비스듬한 보와 기둥 셋
        u=edge[k//2]+(edge[k//2+1]-edge[k//2])*(.25+.5*(k%2));h=.08/gl(u,5.);a,b=rows[0],rows[-1];g.box(u-h,u+h,b[0],a[0]-.05,b[1]-.42,b[1]-.16,1,z2=(pz,a[1]+.02))
        for f_ in(.25,.55,.85):d=a[0]+(b[0]-a[0])*f_;g.box(u-h,u+h,d-.08,d+.08,pz,a[1]+(b[1]-a[1])*f_-.25,1)
    g.done()
