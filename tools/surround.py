"""주변 땅과 원경. 등급 C(추정): 언덕의 대략적 방위와 높이만 지형을 따르고, 집들은 자리와 모양이 모두 임의다.
지금은 집과 나무를 넣지 않는다(HOUSES=0, TREES=0). 근거가 없어 뺐다(검수 09, 10).
가까운 석회암 포장(폭은 치수표)은 외벽 모델에 있고, 그 바깥 현무암 길과 흙바닥, 언덕이 여기 있다."""
import bpy,numpy as np,math
HOUSES=0;TREES=0
def build(AO,BO,pave,gz,haze,mats):
    """haze(m, 색노드 함수)는 렌더러가 넘긴다"""
    rg=np.random.default_rng(140);sc=bpy.context.scene;OUT={}
    def mesh(n,v,f,mat):
        me=bpy.data.meshes.new(n);me.from_pydata(np.asarray(v).tolist(),[],f);o=bpy.data.objects.new(n,me);sc.collection.objects.link(o);me.materials.append(mats[mat]);return o
    # 언덕: 동북 오피우스, 서북 벨리아, 서남 팔라티노, 남 첼리오. 골짜기는 그 사이(대략)
    HL=((60,34),(150,22),(215,38),(300,32));VR=np.random.default_rng(3).uniform(0,6.28,6)
    def hz(a,r):
        d=np.degrees(a)%360;h=sum(H*np.exp(-(((d-c+180)%360-180)/38)**2) for c,H in HL);x=np.clip((r-85)/270,0,1);x=x*x*(3-2*x)
        return h*x+x*2*sum(np.sin(a*(3+2*i)+VR[i]+r*.004) for i in range(4))/2
    A=np.linspace(0,2*np.pi,361)[:-1];Rr=np.r_[-9,pave-.6,pave+3,pave+8,pave+16,np.geomspace(pave+28,900,34)];n=len(A)
    V=[]
    for r in Rr:
        for a in A:z=gz-.05+(hz(a,r) if r>85 else 0);V.append(((AO+r)*math.cos(a),(BO+r)*math.sin(a),z))
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(Rr)-1) for j in range(n)]
    o=mesh("X_ground_est",V,F,"ground");o.data.shade_smooth()
    # 집(추정): 처마가 있는 기와지붕과 회벽
    vw,fw,vr,fr=[],[],[],[]
    def quad(v,f,q):k=len(v);v+=q;f.append(tuple(range(k,k+len(q))))
    cnt=0
    # 실제로는 베누스와 로마 신전, 욕장, 루두스 마그누스가 있던 곳이라 조사 전에는 집을 놓지 않는다(검수 09)
    while cnt<HOUSES:
        a=rg.uniform(0,2*np.pi);r=95+430*rg.random()**.8
        L=rg.uniform(8,24);W=rg.uniform(7,14);H=rg.choice([5,7,10,13,16],p=[.2,.3,.27,.16,.07])*rg.uniform(.9,1.1);t=a+rg.choice([0,math.pi/2])+rg.normal(0,.12);c,s=math.cos(t),math.sin(t)
        X,Y=(AO+r)*math.cos(a),(BO+r)*math.sin(a);z=gz+hz(a,r)-1.5;cnt+=1;H+=1.5
        P=lambda x,y,h:(X+x*c-y*s,Y+x*s+y*c,z+h);q=[(-L/2,-W/2),(L/2,-W/2),(L/2,W/2),(-L/2,W/2)];rh=W*.17
        for i in range(4):(x0,y0),(x1,y1)=q[i],q[(i+1)%4];quad(vw,fw,[P(x0,y0,0),P(x1,y1,0),P(x1,y1,H),P(x0,y0,H)])
        e=.6;l,w=L/2+e,W/2+e;d=.18
        quad(vr,fr,[P(-l,-w,H-d),P(l,-w,H-d),P(l,0,H+rh),P(-l,0,H+rh)]);quad(vr,fr,[P(l,w,H-d),P(-l,w,H-d),P(-l,0,H+rh),P(l,0,H+rh)])
        for sx in(-1,1):quad(vw,fw,[P(sx*L/2,-W/2,H),P(sx*L/2,W/2,H),P(sx*L/2,0,H+rh-.1)])
    if vw:mesh("X_houses_est",vw,fw,"wall_far");mesh("X_roofs_est",vr,fr,"roof_far")
    # 나무(추정): 뭉친 공 모양
    b=bpy.data.meshes.new("t");import bmesh;bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1);bs=np.array([v.co[:] for v in bm.verts]);bf=[tuple(v.index for v in f.verts) for f in bm.faces];bm.free();v=[];f=[]
    for _ in range(TREES):
        a=rg.uniform(0,2*np.pi);r=80+430*rg.random()**.8;X,Y=(AO+r)*math.cos(a),(BO+r)*math.sin(a);z=gz+hz(a,r);h=rg.uniform(5,12);cy=rg.random()<.35
        for j in range(1 if cy else 5):
            p=np.array([X,Y,z+h*.55])+(0 if cy else rg.normal(0,h*.17,3)*[1,1,.45]);sz=np.array([h*.13,h*.13,h*.6]) if cy else h*.24*rg.uniform(.8,1.2,3)*[1,1,.75]
            k=len(v);v+=(bs*sz*(1+.35*rg.normal(0,.5,(len(bs),1)))+p).tolist();f+=[tuple(i+k for i in q) for q in bf]
    if v:mesh("X_trees_est",v,f,"tree_far").data.shade_smooth()
