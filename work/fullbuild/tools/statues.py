"""2·3층 아치의 조각상 배치(준비본). render_looktest.py에서 blend를 연 뒤 한 줄로 부른다:
    import statues;statues.build(K0,K1,cam=o.location)          # K0~K1 칸(끝 포함), cam을 주면 가까운 상만 고해상
메시는 build/statues_cc0.blend(STATUES 환경변수로 바꿀 수 있음)에서 한 번만 읽고, 칸마다 같은 메시를 가리키는 인스턴스를 놓는다.
좌표는 plan_curve.py(외벽 법선 방향)와 같다. 상과 받침의 자리:
- 받침은 난간벽 한가운데가 바깥으로 나온 한 몸이고 인물은 아치 바깥 선 가까이에 선다(B, RESEARCH2.md 2절).
- 받침 윗면 1.15 m, 몸 2.3 m(C, dimensions.json statue_h). 난간 앞면은 벽면에서 0.90 m 안쪽이므로 받침이 그 앞 0.10~0.95 m를 채운다.
- 받침 폭 1.20 m(RESEARCH2 권고 1.1~1.35, C), 앞면을 벽면보다 0.10 m 안쪽에 둔 것, 상의 종류와 차례, 회전은 추정(X).
- 2층 주출입구 네 칸에는 두지 않는다(사두마차 자리)."""
import bpy,json,math,os,sys,numpy as np
from mathutils import Matrix
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,os.path.join(R,"tools"))
from plan_curve import ring,tangent
FRONT,CENTER=.10,.525      # 벽면에서 받침 앞면, 상의 중심까지(m, X)
TURN=eval(os.environ.get("TURN","{}"))   # {(층, 칸): 도} 아래에서 볼 때 손과 얼굴이 겹치는 상만 따로 돌린다(X)
NEAR=26.                   # 카메라에서 이보다 가까우면 고해상
FIX={140:(3,"CFADEBFCDAEBCF")}   # 씨앗 140의 2층 3~16번 칸만 다시 푼 차례(9칸이 바뀜, 3층은 그대로): 대표 장면 맨 앞(2층 5번)에 아래에서 덩어리로 보이는 접시 든 상(F) 대신 윤곽이 또렷한 A가 오게 한다(X, 연출)
SEX=dict(A="w",B="w",C="w",D="m",E="m",F="m");TWIN={"A":"C","C":"A","D":"F","F":"D"}   # statues_cc0.blend: 여 A B C, 남 D E F. 같은 몸에서 나온 두 상은 나란히 두지 않는다
def order(names,seed=int(os.environ.get("STATUE_SEED","140"))):   # 여섯 상을 가리지 않고 놓는 차례. 1000이면 5~7번 칸에 토가상 D, F가 오지 않는다(12차에 쓰던 값)
    """160자리(2층 80 + 3층 80)의 차례. K0~K1과 상관없이 늘 같은 자리에 같은 상.
    규칙: 이웃한 5칸 안에 같은 상 없음(79번과 0번 사이도), 바로 위아래와 대각선도 다름, 남녀가 셋 이상 잇달지 않음, 닮은 두 상은 나란히 두지 않음. 막히면 되돌아가며 찾는다."""
    n=len(names);t=[x.split("_")[1] for x in names];rng=np.random.default_rng(seed);W=min(5,n-1);assert n>=3,names
    def fit(g,k,x,lo):
        if any(g[(k+d)%80]==x for d in range(1-W,W) if d):return False
        if lo is not None and any(lo[(k+d)%80]==x for d in((-1,0,1) if n>=6 else (0,))):return False
        if n<6:return True
        if any(g[(k+d)%80]>=0 and TWIN.get(t[x])==t[g[(k+d)%80]] for d in(-1,1)):return False
        h=[SEX.get(t[g[(k+d)%80]]) if g[(k+d)%80]>=0 else None for d in(-2,-1,1,2)];y=SEX.get(t[x])
        return not(y and (h[0]==h[1]==y or h[1]==h[2]==y or h[2]==h[3]==y))
    def fill(lo):
        while True:
            g=-np.ones(80,int);C=[list(rng.permutation(n))];c=0
            while len(C)<=80 and c<20000:
                c+=1;k=len(C)-1;g[k]=-1
                while C[k] and not fit(g,k,C[k][-1],lo):C[k].pop()
                if C[k]:
                    g[k]=C[k].pop();C.append(list(rng.permutation(n)))
                else:
                    C.pop()
                    if not C:break
            if len(C)>80:return g
    g0=fill(None);g1=fill(g0)
    if n==6 and seed in FIX:
        a,q=FIX[seed];g0[a:a+len(q)]=[t.index(c) for c in q]
        for k in range(80):   # 다시 푼 차례도 같은 규칙을 지키는지 본다
            for g,lo in((g0,None),(g1,g0)):assert fit(g,k,g[k],lo),k
    G=np.array([g0,g1]);return G,rng.uniform(-9,9,(2,80)),rng.uniform(.985,1.015,(2,80))
def aged_marble(m):
    """바깥에 선 대리석: 낮은 반사율, 패인 주름의 때, 비 흘러내린 줄, 위를 보는 면의 먼지. 색과 세기는 X"""
    m.use_nodes=True;T=m.node_tree;T.nodes.clear();L=T.links.new;N=lambda k:T.nodes.new("ShaderNode"+k)
    def mul(f,a,c,f0=1.):
        x=N("Mix");x.data_type="RGBA";x.blend_type="MULTIPLY";g=N("Math");g.operation="MULTIPLY";L(f,g.inputs[0]);g.inputs[1].default_value=f0;L(g.outputs[0],x.inputs[0]);L(a,x.inputs[6]);x.inputs[7].default_value=(*c,1);return x.outputs[2]
    def rng_(v,a,b):r=N("MapRange");r.interpolation_type="SMOOTHSTEP";r.inputs[1].default_value=a;r.inputs[2].default_value=b;L(v,r.inputs[0]);return r.outputs[0]
    tc=N("TexCoord");oi=N("ObjectInfo");ad=N("VectorMath");L(tc.outputs["Object"],ad.inputs[0]);cx=N("CombineXYZ");[L(oi.outputs["Random"],cx.inputs[i]) for i in range(3)];sc=N("VectorMath");sc.operation="SCALE";L(cx.outputs[0],sc.inputs[0]);sc.inputs["Scale"].default_value=17.;L(sc.outputs[0],ad.inputs[1]);co=ad.outputs[0]
    def noise(s,st=(1,1,1)):mp=N("Mapping");mp.inputs["Scale"].default_value=st;L(co,mp.inputs[0]);x=N("TexNoise");x.inputs["Scale"].default_value=s;x.inputs["Detail"].default_value=6;L(mp.outputs[0],x.inputs["Vector"]);return x.outputs[0]
    b0=N("Mix");b0.data_type="RGBA";L(oi.outputs["Random"],b0.inputs[0]);b0.inputs[6].default_value=(.56,.49,.40,1);b0.inputs[7].default_value=(.50,.455,.39,1);c=b0.outputs[2]
    c=mul(rng_(noise(1.6),.42,.66),c,(.70,.62,.52),.55);c=mul(rng_(noise(5.,(1,1,.14)),.50,.72),c,(.50,.44,.36),.55)
    ao=N("AmbientOcclusion");ao.samples=4;ao.inputs["Distance"].default_value=.10;c=mul(rng_(ao.outputs["AO"],.95,.40),c,(.36,.29,.22),.85)
    ge=N("NewGeometry");sp=N("SeparateXYZ");L(ge.outputs["Normal"],sp.inputs[0]);c=mul(rng_(sp.outputs[2],.35,.95),c,(.62,.58,.52),.6)
    bs=N("BsdfPrincipled");bs.inputs["Roughness"].default_value=.62;bs.inputs["Specular IOR Level"].default_value=.35;L(c,bs.inputs["Base Color"]);bp=N("Bump");bp.inputs["Distance"].default_value=.002;L(noise(60.),bp.inputs["Height"]);L(bp.outputs[0],bs.inputs["Normal"]);o=N("OutputMaterial");L(bs.outputs[0],o.inputs[0])
def build(K0,K1,cam=None,floors=(1,2),blend=None,lod=None):
    J=json.load(open(R+"/reference/dimensions.json"));V={i["id"]:i["value"] for i in J["items"]};SB=json.load(open(R+"/reference/orders.json"))["wall_setback_m"];AO,BO=V["outer_major"]/2,V["outer_minor"]/2
    t=np.linspace(0,2*np.pi,40001);s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.c_[AO*np.cos(t),BO*np.sin(t)],axis=0).T))];PER=s[-1];w=np.ones(80)*(PER-4*(V["entrance_w"]-V["arch_w"]))/80;w[::20]+=V["entrance_w"]-V["arch_w"];e=np.r_[0,np.cumsum(w)]-w[0]/2
    p=blend or os.environ.get("STATUES") or R+"/build/statues_cc0.blend"
    with bpy.data.libraries.load(p,link=False) as (a,b):
        names=sorted(x for x in a.objects if x.startswith("statue_") and not x.endswith(("_low","pedestal")));assert names,p
        b.objects=[x for n in names for x in((n,n+"_low") if lod is None and cam is not None else (n+"_low",) if lod!="high" else (n,))]+["statue_pedestal"]
    src={o.name.split(".")[0]:o.data for o in b.objects if o};[bpy.data.objects.remove(o) for o in list(b.objects) if o]
    [aged_marble(m) for m in bpy.data.materials if m.name.startswith("statue_marble")]
    tr=bpy.data.materials.get("trav")   # 받침은 난간벽과 같은 돌로
    if tr:src["statue_pedestal"].materials[0]=tr
    G,yaw,sc_=order(names);col=bpy.data.collections.new("X_statues");bpy.context.scene.collection.children.link(col);P0,S0=V["statue_h"];out=[];Z=V["storey_levels"]
    for i in floors:
        zf=Z["floor2"] if i==1 else Z["floor3"]
        for k_ in range(K0,K1+1):
            k=k_%80
            if i==1 and k%20==0:continue
            a=float(np.interp(((e[k]+e[k+1])/2)%PER,s,t));tx,ty=map(float,tangent(AO,BO,a));nx,ny=ty,-tx            # 바깥 법선
            def M(d,z,r=0.,m=1.):
                x,y=map(float,ring(AO,BO,a,d));return Matrix.Translation((x,y,z))@Matrix(((tx,-nx,0,0),(ty,-ny,0,0),(0,0,1,0),(0,0,0,1)))@Matrix.Rotation(math.radians(r),4,"Z")@Matrix.Scale(m,4)
            o=bpy.data.objects.new(f"X_pedestal_L{i+1}_{k}",src["statue_pedestal"]);o.matrix_world=M(SB[i]+FRONT,zf+P0);col.objects.link(o)
            n=names[G[i-1,k]];m=M(SB[i]+CENTER,zf+P0,yaw[i-1,k]+TURN.get((i+1,k),0),sc_[i-1,k]);near=lod=="high" or lod is None and cam is not None and (m.translation-cam).length<NEAR
            o=bpy.data.objects.new(f"X_{n}_L{i+1}_{k}",src[n if near else n+"_low"]);o.matrix_world=m;col.objects.link(o);out.append((i+1,k,n,near))
    print("가까운 상",sorted((round((bpy.data.objects[f"X_{n}_L{l}_{k}"].matrix_world.translation-cam).length,1),l,k,n) for l,k,n,_ in out)[:5]) if cam is not None else None;print("조각상",len(out),"고해상",sum(x[3] for x in out));return out
