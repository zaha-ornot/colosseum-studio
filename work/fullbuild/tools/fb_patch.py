"""전체 외벽 준비본: tools/build_looktest.py를 고치지 않고, 읽어서 구간용으로 바꾼 소스를 돌려준다.
바꿀 자리를 찾지 못하면 멈춘다(원본이 바뀌면 여기도 맞춰야 한다는 신호)."""
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rep(s,a,b,n=1):
    c=s.count(a)
    if c!=n:raise SystemExit(f"패치 실패: {n}번 있어야 할 곳이 {c}번: {a[:90]}")
    return s.replace(a,b)
MARK="# ===================== 벽체"
HEAD='''
# --- 칸 번호를 80 너머로 잇는다. 2~81번 = 한 바퀴(80=0번, 81=1번)
edge=np.array([edge[k%NB]+PER*(k//NB) for k in range(2*NB)])
LOD=int(os.environ.get("LOD","0"))
def hrng(*k):return np.random.default_rng([140]+[abs(int(round(float(x)*100))) for x in k])   # 구간이 달라도 같은 값
def soff(k,z,a=.5):return hrng(k%NB,z,7).uniform(-a,a)   # 이음 자리: 칸 경계에서 켜마다 어긋난 거리
'''
LODDEF='''
if LOD:   # 먼 칸: 돌 나누기는 같고, 모서리 마모와 이 빠짐이 없다
    def stone(g,poly,d0,dep,plane="wall",wear=1.,gap=.0012,layers=1,step=.075):
        if poly.is_empty:return
        if poly.geom_type!="Polygon":
            for q in poly.geoms:
                if q.geom_type=="Polygon":stone(g,q,d0,dep,plane,wear,gap,layers,step)
            return
        if poly.area<.004:return
        poly=poly.simplify(.004);p=np.array(poly.exterior.coords)[:-1]
        if not poly.exterior.is_ccw:p=p[::-1]
        N=len(p);dj=rng.normal(0,.0024)*wear;f0=d0+dj if plane=="wall" else -d0+dj
        lay=(lambda dd:np.c_[p[:,0],np.full(N,dd),p[:,1]]) if plane=="wall" else (lambda dd:np.c_[p[:,0],p[:,1],np.full(N,-dd)])
        if poly.interiors:raise SystemExit("구멍 있는 돌")
        tri=[tuple(range(N))] if poly.area/poly.convex_hull.area>.995 else [tuple(int(x) for x in t_) for t_ in mapbox_earcut.triangulate_float64(p.astype("f8"),np.array([N],dtype="uint32")).reshape(-1,3)]
        F=tri+[(i,N+i,N+(i+1)%N,(i+1)%N) for i in range(N)]
        if plane=="wall":F+=[tuple(N+i for i in f_[::-1]) for f_ in tri]
        g.add(np.r_[lay(f0),lay(f0+dep)],F,flat=True)
    from shapely.geometry import LineString
    def _sq(q):
        r=np.array(LineString(q).simplify(.012).coords) if len(q)>2 else q
        return r if len(r)>1 else q[[0,-1]]
    _sw,_sqs,_la,_sh=sweep,sqst,lathe,shaft
    def sweep(g,q,u0,u1,dw,back,wear=1.,step=.055,gap=.0012):_sw(g,_sq(np.asarray(q)),u0,u1,dw,back,0.,2.2,.0)
    def sqst(g,q,u,dc,dwall,wear=1.,nx=21):_sqs(g,_sq(np.asarray(q)),u,dc,dwall,0.,2)
    def lathe(g,q,u,dc,a0=-10,a1=190,seg=44,wear=1.,close=False,er=0.,es=None):_la(g,_sq(np.asarray(q)),u,dc,a0,a1,14,0.)
def _iso(f):
    """돌마다 난수를 따로 써서 LOD를 바꿔도 줄눈 배치가 같다"""
    def w(*a,**k):
        global rng
        keep=rng;rng=np.random.default_rng(int(rng.integers(2**62)))
        try:return f(*a,**k)
        finally:rng=keep
    return w
stone,sweep,sqst,lathe,ionic=map(_iso,(stone,sweep,sqst,lathe,ionic))
'''
def load(caps=False):
    s=open(os.environ.get("SRC",R+"/tools/build_looktest.py")).read()
    s=rep(s,"rng=np.random.default_rng(140)","rng=np.random.default_rng([140,K0])")
    s=rep(s,"PE_=[0]\n",HEAD+"PE_=[0]\n")
    s=rep(s,MARK,LODDEF+MARK)
    if caps:return s[:s.index("def courses(")]
    # 켜 높이는 건물 전체가 같다
    s=rep(s,"n=max(1,round((z1-z0)/n0));h=rng.uniform","n=max(1,round((z1-z0)/n0));h=hrng(z0,z1).uniform")
    # 벽: 이음 자리를 켜마다 어긋나게
    s=rep(s,"x=U0;c=[x]\n        while U1-c[-1]>L[1]*1.2:c.append(c[-1]+rng.uniform(*L))\n        c.append(U1)",
            "x=U0+soff(K0,a);ue_=U1+soff(K1+1,a);c=[x]\n        while ue_-c[-1]>L[1]*1.2:c.append(c[-1]+rng.uniform(*L))\n        c.append(ue_)")
    # 아치 층: 이웃 칸의 빈 곳과 홍예석을 알고 있어야 이음 자리를 어긋나게 할 수 있다
    s=rep(s,"    for k in range(K0,K1+1):\n        c=(edge[k]+edge[k+1])/2;r=aw(k)/2;sp=top-r;","    for k in range(K0-1,K1+2):\n        own=K0<=k<=K1;c=(edge[k]+edge[k+1])/2;r=aw(k)/2;sp=top-AW/2;")   # 출입구도 홍예 받침 높이가 같다(X 추정)
    s=rep(s,"vz.append(w_);stone(g,w_,d0,dep,layers=3,wear=.9)\n        arcs.append((c,r,sp))","vz.append(w_)\n            if own:stone(g,w_,d0,dep,layers=3,wear=.9)\n        if own:arcs.append((c,r,sp))")
    s=rep(s,"for k,op in zip(range(K0,K1+1),openH):\n","for k,op in zip(range(K0-1,K1+2),openH):\n        if not K0<=k<=K1:continue\n")
    s=rep(s,"        cuts=[U0]\n","        lo_=b<=sp+.01;of_=lambda k:((1.25 if r_%2==0 else soff(k,a,.4)+math.copysign(.35,soff(k,a))) if lo_ else soff(k,a));ua,ub=U0+of_(K0),U1+of_(K1+1);cuts=[ua]\n")
    s=rep(s,"cuts=sorted(x for x in cuts if U0<=x<U1)+[U1]","cuts=sorted([ua]+[x for x in cuts if edge[K0]+1.3<x<edge[K1+1]-1.3])+[ub]")
    # 띠 몰딩의 끝 이음
    s=rep(s,"    c=[u0]\n    if cuts is None:","    o0=soff(K0,q[0,1],.12 if cuts is not None else .45);o1=soff(K1+1,q[0,1],.12 if cuts is not None else .45);u0+=o0;u1+=o1;c=[u0]\n    if cuts is None:")
    s=rep(s,"else:c=list(cuts)","else:c=[u0]+list(cuts)[1:-1]+[u1]")
    # 받침대 띠의 윗면을 3 mm 낮춘다: 원본은 벽돌 윗면과 높이가 같아 10 cm 폭으로 두 면이 겹치고, LOD1에서는 정확히 같아 검은 띠가 된다
    if "run(g,pc-np.array([0,.003])" not in s:s=rep(s,"run(g,pc,U0,U1,d0,.1);run(g,pb,U0,U1,d0,.1)","run(g,pc-np.array([0,.003]),U0,U1,d0,.1);run(g,pb,U0,U1,d0,.1)")
    # 칸 경계 부재는 앞 구간이 아니라 자기 구간만 만든다
    s=rep(s,"    for k in range(K0,K1+2):impost(","    for k in range(K0,K1+1):impost(")
    s=rep(s,"for k in range(K0,K1+2):\n        e=edge[k]\n        if i:","for k in range(K0,K1+1):\n        e=edge[k]\n        if i:")
    s=rep(s,"for k in range(K0,K1+2):\n        if i==1:","for k in range(K0,K1+1):\n        if i==1:")
    a=s.index("            if k<K0+2:g2_=G(");b=s.index("\n",a);s=s[:a]+"            pass"+s[b:]
    a=s.index("    if k<K0+2:g2_=G(");b=s.index("\n",a);s=s[:a]+"    pass"+s[b:]
    s=rep(s,"for k in range(K0,K1+2):place(CAP3[k%2],edge[k],f\"capital_L3_{k}\")","for k in range(K0,K1+1):place(capital(3,k),edge[k],f\"capital_L3_{k}\")")
    s=rep(s,"for k in range(K0,K1+2):place(CAP4[k%2],edge[k],f'capital_L4_{k}')","for k in range(K0,K1+1):place(capital(4,k),edge[k],f'capital_L4_{k}')")
    s=rep(s,"for k in range(K0,K1+2):\n    e=edge[k];hc_=","for k in range(K0,K1+1):\n    e=edge[k];hc_=")
    s=rep(s,"MAT[n]=bpy.data.materials.new(n)\n",'''MAT[n]=bpy.data.materials.new(n)
_seq={}
def capital(o_,k):
    """공유 주두(fb_caps.blend). 같은 변형이 이웃하지 않게 섞는다"""
    if o_ not in _seq:
        nm=sorted(m.name for m in CAPS if m.name.startswith(f"cap{o_}_"));r_=hrng(o_,99);q=[]
        while len(q)<NB:
            c_=[i for i in range(len(nm)) if i not in q[-2:] and not(len(q)>=NB-2 and i in q[:len(q)-NB+3])];q.append(int(r_.choice(c_)))
        _seq[o_]=[bpy.data.meshes[nm[i]] for i in q]
    return _seq[o_][k%NB]
with bpy.data.libraries.load(R+f"/build/fb_caps_lod{LOD}.blend",link=True,relative=False) as (a_,b_):b_.meshes=list(a_.meshes)
CAPS=list(b_.meshes)
''')
    # 23:54판 원본에 새로 생긴 회랑 벽기둥(corridor). 옛 원본에는 없다
    if "def corridor(" in s:
        s=rep(s,"for k in range(K0,K1+2):\n        e=edge[k];sqst(g,q,e,D-PIL_D","for k in range(K0,K1+1):\n        e=edge[k];sqst(g,q,e,D-PIL_D")
        s=rep(s,"for k in range(K0,K1+2):\n            for sg in(-1,1):","for k in range(K0,K1+1):\n            for sg in(-1,1):")
        s=rep(s,"if not 0<=k+min(sg,0)<NB:continue","ent_=(k+min(sg,0))%20==0")
        s=rep(s,"ua=c_-sg*AW*.95/2;","ua=c_-sg*(V['entrance_w'] if ent_ else AW*.95)/2;")
    if s.count("range(K0,K1+2)")!=1:raise SystemExit(f"패치 안 된 칸 경계 반복문 {s.count('range(K0,K1+2)')-1}개: 이음새에서 부재가 겹친다")
    # 4층 아키트레이브: 첫 칸 왼쪽 반도 만든다(원본은 U0에서 잘려 이음새에 빈틈이 생김)
    s=rep(s,"a=edge[k]+(j-.5)*st+sw+(0);","a=edge[k]+(j-.5)*(st if j else pit(k-1))+sw;")
    s=rep(s,"if a>U0-.9:sweep(g,pa,max(a,U0),b,d0,.05)","sweep(g,pa,a,b,d0,.05)")
    # 포장판: 줄 간격은 건물 전체가 같고 이음은 줄마다 어긋난다
    s=rep(s,"ds=np.linspace(d0,d1,rows+1);ds[1:-1]+=rng.uniform","ds=np.linspace(d0,d1,rows+1);ds[1:-1]+=hrng(d0+50,z+5,3).uniform")
    s=rep(s,"x=U0+rng.uniform(0,.8);c=[U0,x]\n        while U1-c[-1]>Ls[1]:c.append(c[-1]+rng.uniform(*Ls))\n        c.append(U1)",
            "u0_,u1_=U0+soff(K0,a+50,.6),U1+soff(K1+1,a+50,.6);c=[u0_]\n        while u1_-c[-1]>Ls[1]:c.append(c[-1]+rng.uniform(*Ls))\n        c.append(u1_)")
    a=s.index("# 뒤쪽 회랑은 블록아웃에서");s=s[:a]+("" if "light_block.add(globals())" in s[:a] else "\nimport light_block;light_block.add(globals())\n")+'''
PRE=f"FB{K0:02d}-{K1:02d}_"
for o_ in list(bpy.data.objects):
    o_.name=PRE+o_.name
    if o_.data.library is None:o_.data.name=o_.name
sc_=bpy.context.scene;sc_["status"]="PREP_ONLY";sc_["seg"]=[K0,K1];sc_["lod"]=LOD
bpy.ops.wm.save_as_mainfile(filepath=R+f"/build/{os.environ.get('OUT','fb')}_s{K0:02d}_lod{LOD}.blend",compress=True)
'''
    return s
