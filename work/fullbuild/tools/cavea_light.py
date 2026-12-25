"""관중석의 가벼운 판(전경용 준비본). 룩 테스트를 통과한 tools/build_arena.py의 관중석 부분을 고치지 않고 읽어서, 돌 하나를 만드는 함수(Stones)만 가벼운 것으로 바꿔 전체 둘레를 만든다.
    import cavea_light;cavea_light.build(R)      # 비례 모형 blend를 연 뒤에 부른다
같은 것: 단면, 출입구 48곳, 세로 계단의 디딤, 포디움 벽과 판 나누기, 칸막이, 구역 벽, 돌 길이의 규칙(난수의 차례가 달라 이음 자리는 룩 테스트와 다르다). 뺀 것: 모서리 닳음, 돌의 모따기, 이음 때, 곡선 몰딩의 잔 점.
색: 대리석 무늬 대신 돌마다 밝기가 다른 단색 재질 여러 개를 섞는다. 멀리서 돌의 차이, 계단 줄, 출입구 칸막이가 갈리게 하기 위한 것이고 색값은 X(룩 테스트 사진의 밝기에 맞춤)."""
import bpy,json,os,sys,math,numpy as np
from mathutils import Vector
TONE={   # 재질 이름: (밝기 묶음, 바탕색). render_looktest.py의 simple()이 이 색을 그대로 읽는다
 "cavseat":[(.485,.445,.375),(.46,.42,.35),(.51,.47,.40),(.475,.425,.34),(.435,.40,.34)],"cavstep":[(.74,.69,.59),(.70,.65,.55)],
 "cavcore":[(.31,.28,.235)],"cavwall":[(.485,.45,.385),(.455,.42,.355),(.515,.48,.41)],"cavvom":[(.56,.53,.46),(.51,.48,.415)]}
KIND={"podium_est":"cavwall","cavea_core":"cavcore","vomitoria_est":"cavvom","podium_stairs_est":"cavvom","seats_est":"cavseat","baltei_est":"cavwall"}
def rep(s,a,b,n=1):
    if s.count(a)!=n:raise SystemExit(f"패치 실패: {n}번 있어야 할 곳이 {s.count(a)}번: {a[:90]}")
    return s.replace(a,b)
def thin(sec,tol):
    """단면의 잔 점을 줄인다(Douglas-Peucker). 닫힌 단면은 첫 점과 끝 점이 같다"""
    P=np.asarray(sec,float)
    if len(P)<4:return P
    keep=np.zeros(len(P),bool);keep[[0,-1]]=True;far=int(np.argmax(np.hypot(*(P-P[0]).T)));keep[far]=True;S=[(0,far),(far,len(P)-1)]
    while S:
        a,b=S.pop()
        if b-a<2:continue
        d=P[b]-P[a];l=np.hypot(*d);q=P[a+1:b]-P[a];h=np.abs(d[0]*q[:,1]-d[1]*q[:,0])/l if l>1e-9 else np.hypot(*q.T);i=int(np.argmax(h))
        if h[i]>tol:keep[a+1+i]=True;S+=[(a,a+1+i),(a+1+i,b)]
    return P[keep]
def light(Base,G):
    pe,sc=G["pe"],G["sc"]
    class L(Base):
        def __init__(s):super().__init__();s.m=[];s.skip=0
        def face(s,F,m):s.f+=F;s.m+=[m]*len(F)
        def add(s,u0,u1,sec,k=4,ch=.004,w=1.,tint=None,cap=True,clean=False,uv=None,tilt=0.,ed=None,zc=None,rot=None,wear=None,dish=0.):
            step=tint is not None and tint[1]>1.5;sec=np.asarray(sec,float);core=not cap and ch==0. and len(sec)>12
            sec=sec if core else thin(sec,.016);n=len(sec);k=1 if core or (zc is not None and not step) else 1;m=int(G["LR"].integers(0,60))+(100 if step else 0)
            r=4 if core else 7 if cap and ch==0. and tint is None else 2   # 포디움 계단처럼 폭이 다른 두 돌이 맞닿는 곳은 더 잘게 나눠 틈이 없게 한다. 속 덩이는 1.8 m를 셋으로 나눈다: 현과 호의 차이로 벽판(2.2 cm)을 뚫고 나오지 않게
            U=np.repeat(np.linspace(u0,u1,r),n);s.v.append(pe(U,np.tile(sec[:,0],r),np.tile(sec[:,1],r)));i=np.arange(n-1);keep=np.ones(n-1,bool)
            if core:   # 출입구 안쪽의 막은 끝벽은 빼고 어두운 통로로 잇는다
                for o in G["ENDS"]:
                    e=(np.abs(sec[:-1,0]+o[0])<1e-6)&(np.abs(sec[1:,0]+o[0])<1e-6)&(np.abs(np.minimum(sec[:-1,1],sec[1:,1])-o[1])<.05)&(np.abs(np.maximum(sec[:-1,1],sec[1:,1])-o[2])<.05);keep&=~e
                s.skip+=(~keep).sum()
            i=np.concatenate([i[keep]+s.n+q*n for q in range(r-1)]);s.face(np.c_[i,i+n,i+n+1,i+1].tolist(),m)
            if cap and (zc is None or wear is not None):s.face([(s.n+np.arange(n)).tolist(),(s.n+(r-1)*n+np.arange(n)[::-1]).tolist()],m)
            s.n+=r*n
        def block(s,a,b,P,d):
            P=np.array([p for p,q in zip(P,P[1:]+P[:1]) if abs(p[0]-q[0])+abs(p[1]-q[1])>1e-4]);n=len(P)
            if n<3 or np.ptp(P[:,0])<.02 or np.ptp(P[:,1])<.02:return
            for u in(a,b):s.v.append(pe(np.full(n,u),P[:,0],P[:,1]))
            i=np.arange(n)+s.n;j=(np.arange(n)+1)%n+s.n;s.face([i.tolist(),(i[::-1]+n).tolist()]+np.c_[i,i+n,j+n,j].tolist(),int(G["LR"].integers(0,60)));s.n+=2*n
        def loft(s,u0,P0,u1,P1,t_,k=5):
            n=len(P0);P0,P1=np.array(P0),np.array(P1);s.v.append(pe(np.full(n,u0),P0[:,0],P0[:,1]));s.v.append(pe(np.full(n,u1),P1[:,0],P1[:,1]));i=np.arange(n-1)+s.n
            F=np.c_[i,i+1,i+n+1,i+n];s.face((F if u1>u0 else F[:,::-1]).tolist(),int(G["LR"].integers(0,60)));s.n+=2*n
        def wipe(s,wr):pass
        def done(s,name,mat):
            K=KIND[name];me=bpy.data.meshes.new(name);me.from_pydata(np.concatenate(s.v).tolist(),[],s.f);T=[(K,i) for i in range(len(TONE[K]))]+([("cavstep",i) for i in range(2)] if K=="cavseat" else [])
            for t in T:me.materials.append(mat_(*t))
            a=len(TONE[K]);m=np.array(s.m);W=np.r_[np.repeat(np.arange(a),60//a),np.zeros(60-60//a*a,int)];me.polygons.foreach_set("material_index",np.where(m>=100,a+(m%100)%2,W[m%100]).astype("i"));me.update();sc.collection.objects.link(bpy.data.objects.new(name,me))
            print(name,len(me.polygons),"면",f"뺀 끝벽 {s.skip}" if s.skip else "",flush=True);s.__dict__.clear()
    return L
def mat_(k,i):
    n=f"{k}{i}";m=bpy.data.materials.get(n)
    if not m:m=bpy.data.materials.new(n);m.use_nodes=True;m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*TONE[k][i],1);m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=.85
    return m
def build(R,src=None):
    s=open(src or R+"/tools/build_arena.py").read();a=s.index("# ---------- 포디움 벽");b=s.index('B_.done("baltei_est",MC)\n')+len('B_.done("baltei_est",MC)\n');s=s[a:b]
    s=rep(s,"W_=Stones()\ndef ring(","Stones=_light(Stones,globals())\nW_=Stones()\ndef ring(")
    s=rep(s,"SW,BT=1.0,.15","ENDS=[(lambda i:(i[1],i[2],i[3]))(cavea.inner(q)) for q in OPS]\nSW,BT=1.0,.15")
    J=json.load(open(R+"/reference/dimensions.json"));V={q["id"]:q["value"] for q in J["items"]};sc=bpy.context.scene
    G=dict(__name__="cavea_light_exec",__file__=R+"/tools/build_arena.py",_light=light,LR=np.random.default_rng(77),np=np,math=math,bpy=bpy,os=os,sys=sys,json=json,Vector=Vector,R=R,Z0=-.593,sc=sc,J_=J,V=V,rng=np.random.default_rng(7),PODNEW=True,a0=V["podium_face"][0]/2,b0=V["podium_face"][1]/2,MB=None,MC=mat_("cavwall",0),MW=None,MD=None)
    exec(compile(s,"build_arena(관중석)","exec"),G)
    P=[]   # 통로: 끝벽 자리에서 바깥쪽으로 5 m 이어지는 어두운 굴(길이와 색은 X). 회랑과의 실제 연결은 만들지 않았다
    F=[];ze_=0
    for q in G["OPS"]:
        _,xe,z,ze,_=cavea_inner(G,q);h=q["hw"]+q["hb"];n=len(P)
        for x in(xe-.03,xe+5.):
            for u,zz in((q["u"]-h,z),(q["u"]+h,z),(q["u"]+h,ze),(q["u"]-h,ze)):P.append(G["pe"](np.array([u]),-x,zz)[0].tolist())
        F+=[(n+a,n+(a+1)%4,n+4+(a+1)%4,n+4+a) for a in range(4)]+[(n+4,n+5,n+6,n+7)]
    m=bpy.data.materials.get("vom_dark") or bpy.data.materials.new("vom_dark");m.use_nodes=True;m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.045,.038,.032,1)
    me=bpy.data.meshes.new("vomitoria_passage");me.from_pydata(P,[],F);me.materials.append(m);sc.collection.objects.link(bpy.data.objects.new("vomitoria_passage",me));return G
def cavea_inner(G,q):return G["cavea"].inner(q)
