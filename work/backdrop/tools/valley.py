"""콜로세움 골짜기의 두 기념물: 태양신 거상, 메타 수단스(서기 140년).
부르는 법: import valley; valley.build(gz,FM)      FM=far_mats.far_mats(AO,BO)와 같은 자리에서 부른다. PARTS=colossus,meta 로 하나만 만들 수 있다.
근거와 등급, 충돌은 work/backdrop/valley.md. 이름에 _est가 있으면 자리나 크기 일부가 추정(X)이다.
거상: 자리와 받침 바깥 크기는 Lanciani 지도(C), 키 31.5 m(C, 자료마다 30~36.6), 빛살 7개 6.66 m(C), 도금 청동(C),
      벗은 몸, 오른손의 키(배의 타), 왼쪽 기둥에 기댐(C: 고르디아누스 메달을 눈으로 본 것 + 검색 요약), 받침 높이 11 m(C). 받침의 쇠시리, 보는 방향, 몸의 세부, 얼굴은 X.
      얼굴과 머리는 build/statues_cc0.blend의 statue_D(CC0 스캔 Hermes, docs/CREDITS.md), 몸은 여기서 만든 것.
메타: 높이 17 m(C), 심의 밑지름 5 m(B), 원뿔과 아래 벽감과 꼭대기 백합 꼴(C), 대리석 덮개(B). 콘스탄티누스 때의 큰 수반(지름 21 m)은 넣지 않고 16 m 수반을 쓴다(C, 시기는 X). 벽감 수, 통의 지름과 높이, 쇠시리는 X."""
import bpy,math,os,sys,numpy as np
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import far_mats as F,titus
STAT_H=31.5;PED_H=11.;RAY=6.66;META_H=17.;BASIN_D=16.;CORE_D=5.
V3=lambda *a:np.array(a,float)
# ---------- 재질 ----------
def uvnode(T):return F.N(T,"UVMap",uv_map="wall").outputs[0]
def blocks(T,w,h):
    """돌 이음: 밝기 차이와 가는 이음선. (돌마다의 값, 이음 0~1)"""
    b=F.N(T,"TexBrick",offset=.5,squash=1.);T.links.new(uvnode(T),b.inputs["Vector"]);b.inputs["Color1"].default_value=(0,0,0,1);b.inputs["Color2"].default_value=(1,1,1,1);b.inputs["Scale"].default_value=1.
    b.inputs["Mortar Size"].default_value=.007;b.inputs["Mortar Smooth"].default_value=.3;b.inputs["Brick Width"].default_value=w;b.inputs["Row Height"].default_value=h;return b.outputs["Color"],b.outputs["Fac"]
def marble(name,w,h,wet=None):
    """바깥에 선 흰 대리석. wet=(젖기 시작하는 높이 아래, 위): 물이 흘러내린 자리는 어둡고 매끈하며 물때가 낀다. 색과 때는 X"""
    m=bpy.data.materials.new(name);T=F.nodes(m);L=T.links.new;c1,jo=blocks(T,w,h);v=F.mix(T,"MIX",c1,(.60,.575,.53,1),(.70,.68,.64,1))
    v=F.mix(T,"MULTIPLY",.7,v,F.mix(T,"MIX",F.rp(T,F.nz(T,.8,8,None,None,.66),.35,.66),(.74,.71,.66,1),(1.06,1.05,1.04,1)));v=F.mix(T,"MULTIPLY",.5,v,F.mix(T,"MIX",F.rp(T,F.nz(T,7.,6,None,None,.7),.3,.7),(.82,.80,.76,1),(1.08,1.08,1.07,1)))
    n=F.N(T,"SeparateXYZ");L(F.N(T,"NewGeometry").outputs["Normal"],n.inputs[0]);v=F.mix(T,"MIX",F.M(T,"MULTIPLY",F.rp(T,n.outputs[2],.4,.95),.45),v,(.30,.265,.21,1))
    st=F.rp(T,F.nz(T,1.,7,uvnode(T),(3.2,.16,1.),.62),.50,.70);v=F.mix(T,"MULTIPLY",F.M(T,"MULTIPLY",st,.45 if not wet else .30),v,(.52,.47,.39,1))
    ao=F.N(T,"AmbientOcclusion",samples=3);ao.inputs["Distance"].default_value=.35;v=F.mix(T,"MULTIPLY",F.M(T,"MULTIPLY",F.rp(T,ao.outputs["AO"],.95,.35),.6),v,(.40,.34,.27,1));v=F.mix(T,"MULTIPLY",F.M(T,"MULTIPLY",jo,.75),v,(.30,.26,.21,1))
    ro=.55;hgt=F.M(T,"MULTIPLY",jo,-.006)
    if wet:
        z=F.N(T,"SeparateXYZ");L(F.N(T,"NewGeometry").outputs["Position"],z.inputs[0]);hh=F.rp(T,z.outputs[2],wet[1]+.6,wet[1]-.2);film=F.M(T,"MULTIPLY",F.rp(T,F.nz(T,1.,6,uvnode(T),(2.1,.10,1.),.55),.40,.56),hh)
        alg=F.M(T,"MULTIPLY",F.rp(T,F.nz(T,1.,7,uvnode(T),(1.3,.30,1.),.66),.46,.66),F.rp(T,z.outputs[2],wet[1]-1.,wet[0]));v=F.mix(T,"MIX",F.M(T,"MULTIPLY",alg,.60),v,(.17,.165,.085,1))
        lime=F.M(T,"MULTIPLY",F.rp(T,F.nz(T,1.,7,uvnode(T),(4.6,.22,1.),.7),.55,.70),hh);v=F.mix(T,"MIX",F.M(T,"MULTIPLY",lime,.45),v,(.78,.76,.70,1))
        v=F.mix(T,"MULTIPLY",F.M(T,"MULTIPLY",film,.75),v,(.58,.56,.52,1));ro=F.M(T,"MULTIPLY_ADD",film,-.46,.55);hgt=F.M(T,"ADD",hgt,F.M(T,"MULTIPLY",F.M(T,"MULTIPLY",F.nz(T,1.,4,uvnode(T),(9.,2.2,1.),.6),film),.02))
    b=F.hazy(T,v)
    if isinstance(ro,float):b.inputs["Roughness"].default_value=ro
    else:L(ro,b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value=.5;bp=F.N(T,"Bump");bp.inputs["Distance"].default_value=1.;L(F.M(T,"ADD",hgt,F.M(T,"MULTIPLY",F.nz(T,3.,8,None,None,.7),.012)),bp.inputs["Height"]);L(bp.outputs[0],b.inputs["Normal"]);return m
def gilt():
    """도금 청동: 금빛, 오목한 데와 아래로 흐른 줄은 검붉고 푸르게 삭음(정도는 X)"""
    m=bpy.data.materials.new("X_gilt_bronze");T=F.nodes(m);L=T.links.new;n1=F.nz(T,.45,7,None,None,.65);v=F.mix(T,"MIX",F.rp(T,n1,.35,.68),(.88,.60,.24,1),(.70,.42,.15,1))
    sr=F.rp(T,F.nz(T,1.,7,None,(1.5,1.5,.12),.65),.53,.70);ao=F.N(T,"AmbientOcclusion",samples=3);ao.inputs["Distance"].default_value=.9;oc=F.rp(T,ao.outputs["AO"],.85,.30)
    d=F.M(T,"MAXIMUM",F.M(T,"MULTIPLY",sr,.55),F.M(T,"MULTIPLY",oc,.75));v=F.mix(T,"MIX",d,v,F.mix(T,"MIX",F.rp(T,F.nz(T,1.4,5),.45,.62),(.16,.085,.04,1),(.10,.13,.09,1)))
    b=F.hazy(T,v);L(F.M(T,"MULTIPLY_ADD",d,-.55,1.),b.inputs["Metallic"]);L(F.M(T,"MULTIPLY_ADD",F.nz(T,1.1,7,None,None,.7),.22,F.M(T,"MULTIPLY_ADD",d,.30,.27)),b.inputs["Roughness"])
    bp=F.N(T,"Bump");bp.inputs["Distance"].default_value=1.;L(F.M(T,"MULTIPLY",F.nz(T,.9,6,None,None,.6),.05),bp.inputs["Height"]);L(bp.outputs[0],b.inputs["Normal"]);return m
def water(c,rc):
    m=bpy.data.materials.new("X_water");T=F.nodes(m);L=T.links.new;p=F.N(T,"NewGeometry").outputs["Position"];d=F.N(T,"VectorMath",operation="DISTANCE");L(p,d.inputs[0]);d.inputs[1].default_value=c;d=d.outputs["Value"]
    fo=F.M(T,"MULTIPLY",F.rp(T,d,rc+.75,rc+.05),F.rp(T,F.nz(T,5.,7,None,None,.7),.42,.60));b=F.hazy(T,F.mix(T,"MIX",F.M(T,"MULTIPLY",fo,.6),F.mix(T,"MIX",F.nz(T,.5,4),(.045,.060,.045,1),(.075,.090,.062,1)),(.55,.58,.56,1)))
    L(F.M(T,"MULTIPLY_ADD",fo,.4,.03),b.inputs["Roughness"]);b.inputs["Specular IOR Level"].default_value=.5;am=F.M(T,"MULTIPLY_ADD",F.rp(T,d,rc+4.5,rc),.022,.006);h=F.M(T,"MULTIPLY",F.M(T,"ADD",F.nz(T,3.2,5),F.M(T,"MULTIPLY",F.nz(T,11.,4),.35)),am)
    bp=F.N(T,"Bump");bp.inputs["Distance"].default_value=1.;L(h,bp.inputs["Height"]);L(bp.outputs[0],b.inputs["Normal"]);return m
# ---------- 형상 ----------
def put(name,v,f,mat,uv=None,smooth=False):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,q)) for q in v],[],[tuple(map(int,q)) for q in f]);me.update()
    if uv is not None:me.uv_layers.new(name="wall").data.foreach_set("uv",np.asarray(uv,float)[np.array([l.vertex_index for l in me.loops])].ravel())
    if smooth:me.shade_smooth()
    me.materials.append(mat);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);return o
def grid(P,closed=True):
    """P: (줄, 칸, 3). 칸 방향으로 닫힌 면"""
    a,b=P.shape[:2];i,j=np.meshgrid(np.arange(a-1),np.arange(b if closed else b-1),indexing="ij");k=(j+1)%b;return np.stack([i*b+j,i*b+k,(i+1)*b+k,(i+1)*b+j],-1).reshape(-1,4)
def rot(v,a):c,s=math.cos(a),math.sin(a);v=np.asarray(v,float).copy();x,y=v[...,0].copy(),v[...,1].copy();v[...,0]=c*x-s*y;v[...,1]=s*x+c*y;return v
def ogee(r0,z0,r1,z1,n=6):   # 쇠시리 곡선(X)
    t=np.linspace(0,1,n+1);return [(r0+(r1-r0)*(q-math.sin(2*math.pi*q)/(2*math.pi)),z0+(z1-z0)*q) for q in t]
def rects(name,prof,hx,hy,mat,c,a):
    """네모난 받침: 옆모습 prof=[(바깥으로 나온 길이, z)]를 네 변에 두른다. 변마다 따로 만들어 이음과 모서리가 서게 한다"""
    v=[];f=[];uv=[]
    for sx,sy,L_,D_ in((1,0,hy,hx),(0,1,hx,hy),(-1,0,hy,hx),(0,-1,hx,hy)):
        for (e0,z0),(e1,z1) in zip(prof,prof[1:]):
            k=len(v)
            for e,z,s in((e0,z0,-1),(e0,z0,1),(e1,z1,1),(e1,z1,-1)):
                t=s*(L_+e);d=D_+e;v.append((sx*d-sy*t,sy*d+sx*t,z));uv.append((t+L_+(17.3 if sx else 0),z if abs(z1-z0)>.02 else z-e))
            f.append((k,k+1,k+2,k+3))
    k=len(v);e,z=prof[-1];v+=[(x*(hx+e),y*(hy+e),z) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))];uv+=[(p[0],p[1]) for p in v[k:]];f.append((k,k+1,k+2,k+3));v=rot(v,a)+np.array(c);return put(name,v,f,mat,uv)
class Sdf:
    """둥근 원뿔과 타원체를 부드럽게 이어 붙인 몸. 단위는 키 1.86"""
    def __init__(s,lo,hi,h):
        s.h=h;s.lo=np.array(lo);s.n=np.ceil((np.array(hi)-lo)/h).astype(int)+1;g=[np.arange(k,dtype=np.float32)*h+l for k,l in zip(s.n,lo)];s.P=np.stack(np.meshgrid(*g,indexing="ij"),-1);s.d=np.full(s.n,9.,np.float32)
    def _box(s,a,b,m):i0=np.clip(np.floor((np.minimum(a,b)-m-s.lo)/s.h).astype(int),0,s.n);i1=np.clip(np.ceil((np.maximum(a,b)+m-s.lo)/s.h).astype(int)+1,0,s.n);return tuple(slice(x,y) for x,y in zip(i0,i1))
    def _in(s,q,e,k,cut=False):
        d=s.d[q]
        if cut:h=np.clip(.5-.5*(d+e)/k,0,1);s.d[q]=d*(1-h)-e*h+k*h*(1-h)
        else:h=np.clip(.5+.5*(d-e)/k,0,1);s.d[q]=d*(1-h)+e*h-k*h*(1-h)
    def limb(s,a,b,ra,rb,k=.03,flat=1.):
        a,b=V3(*a),V3(*b);q=s._box(a,b,max(ra,rb)+3*k+.02);p=s.P[q]-a;ba=b-a;t=np.clip(p@ba/(ba@ba),0,1).astype(np.float32);w=p-t[...,None]*ba;w[...,1]*=1/flat;s._in(q,np.sqrt((w**2).sum(-1))-(ra+(rb-ra)*t),k);return s
    def path(s,P,k=.035,m=14):
        """마디를 매끈한 곡선으로 이어 한 팔다리로 만든 뒤 몸에 한 번만 붙인다(마디마다 부풀지 않게)"""
        P=np.array(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1))];from scipy.interpolate import PchipInterpolator as I;u=np.unique(np.concatenate([np.linspace(a,b,m+1) for a,b in zip(t,t[1:])]));Q=I(t,P)(u)
        q=s._box(Q[:,:3].min(0),Q[:,:3].max(0),P[:,3].max()+3*k+.02);e=np.full(s.P[q].shape[:3],9.,np.float32);o=[x.start for x in q]
        for a,b in zip(Q,Q[1:]):
            g=s._box(a[:3],b[:3],max(a[3],b[3])+3*k+.02);g=tuple(slice(max(x.start,y.start),min(x.stop,y.stop)) for x,y in zip(g,q));l=tuple(slice(x.start-i,x.stop-i) for x,i in zip(g,o));ba=b[:3]-a[:3];p=s.P[g]-a[:3];w=np.clip(p@ba/(ba@ba+1e-12),0,1).astype(np.float32);d=np.sqrt(((p-w[...,None]*ba)**2).sum(-1))-(a[3]+(b[3]-a[3])*w);e[l]=np.minimum(e[l],d)
        s._in(q,e,k);return s
    def ell(s,c,r,k=.03,ax=None,cut=False):
        c,r=V3(*c),V3(*r);q=s._box(c,c,r.max()+3*k+.02);p=s.P[q]-c
        if ax is not None:
            z=V3(*ax);z/=np.linalg.norm(z);x=np.cross(V3(0,1,0),z);x/=np.linalg.norm(x);p=p@np.stack([x,np.cross(z,x),z]).T
        n=np.sqrt(((p/r)**2).sum(-1));m=np.sqrt(((p/r**2)**2).sum(-1))+1e-6;s._in(q,(n*(n-1)/m).astype(np.float32),k,cut);return s
    def mesh(s):
        """면 그물(surface nets)"""
        D=s.d;I=D<0;n=I.shape;cr=np.zeros([k-1 for k in n],np.int8)
        for x in(0,1):
            for y in(0,1):
                for z in(0,1):cr+=I[x:n[0]-1+x,y:n[1]-1+y,z:n[2]-1+z]
        c=np.argwhere((cr>0)&(cr<8));S=np.zeros((len(c),3));W=np.zeros(len(c))
        for ax in range(3):
            o=[k for k in range(3) if k!=ax]
            for u in(0,1):
                for w in(0,1):
                    a=c.copy();a[:,o[0]]+=u;a[:,o[1]]+=w;b=a.copy();b[:,ax]+=1;da,db=D[tuple(a.T)],D[tuple(b.T)];q=(da<0)!=(db<0);t=np.where(q,da/np.where(q,da-db,1),0);p=a.astype(float);p[:,ax]+=t;S+=p*q[:,None];W+=q
        V=S/W[:,None]*s.h+s.lo;ix=-np.ones(cr.shape,np.int64);ix[tuple(c.T)]=np.arange(len(c));fs=[]
        for ax in range(3):
            o=[(ax+1)%3,(ax+2)%3];A=[slice(1,-1)]*3;A[ax]=slice(0,-1);B=list(A);B[ax]=slice(1,None);i0,i1=I[tuple(A)],I[tuple(B)]
            for q,fl in((i0&~i1,0),(~i0&i1,1)):
                e=np.argwhere(q)+np.array([0 if k==ax else 1 for k in range(3)])
                def at(u,w):g=e.copy();g[:,o[0]]-=u;g[:,o[1]]-=w;return ix[tuple(g.T)]
                f=np.stack([at(1,1),at(0,1),at(0,0),at(1,0)],1);fs.append(f[:,::-1] if fl else f)
        return V,np.concatenate(fs)
def body(h=.005):
    """벗은 태양신: 무게는 오른다리, 오른쪽 엉덩이가 밖으로, 오른손은 키 위, 왼팔은 기둥 위. 앞은 -y, 그의 오른쪽이 -x"""
    s=Sdf((-.60,-.36,-.02),(.56,.30,1.68),h);l=s.limb;e=s.ell
    # 몸통: 엉덩이는 오른쪽이 높고 어깨는 오른쪽이 낮다
    l((-.095,.015,.985),(.045,.015,.965),.105,.105,.05,.95);l((-.060,.005,1.05),(-.050,.0,1.18),.108,.108,.07,.86);l((.006,.005,1.05),(.002,.0,1.18),.108,.108,.07,.86);l((-.085,.0,1.30),(.045,.0,1.32),.118,.118,.07,.86);l((-.15,.015,1.435),(.10,.015,1.465),.062,.062,.06);l((-.030,.015,1.45),(-.036,.022,1.605),.062,.054,.05);l((-.045,.035,1.53),(-.165,.030,1.462),.036,.030,.05);l((-.020,.035,1.54),(.115,.030,1.492),.036,.030,.05)
    e((-.098,-.074,1.362),(.090,.040,.066),.045);e((.036,-.074,1.377),(.090,.040,.066),.045)                                      # 가슴
    for z,w in((1.255,.036),(1.193,.036),(1.130,.036)):e((-.062,-.080,z),(w,.020,.031),.022);e((.006,-.080,z+.004),(w,.020,.031),.022)      # 배
    e((-.027,-.080,1.045),(.060,.032,.075),.03);e((-.118,-.02,1.075),(.045,.072,.040),.035);e((.068,-.02,1.060),(.045,.072,.040),.035)          # 아랫배, 옆구리
    e((-.13,-.045,1.23),(.030,.060,.075),.02,(-.3,0,1));e((.078,-.045,1.245),(.030,.060,.075),.02,(.3,0,1))
    e((-.108,.068,.935),(.080,.075,.095),.03);e((.060,.068,.905),(.080,.072,.092),.03);e((-.11,.070,1.38),(.070,.050,.10),.04);e((.055,.070,1.40),(.070,.050,.10),.04);e((-.026,.112,1.24),(.030,.030,.22),.05,None,True)
    e((-.030,-.074,.880),(.028,.034,.036),.022);l((-.030,-.088,.905),(-.030,-.116,.862),.014,.012,.010);e((-.027,-.121,1.095),(.008,.012,.010),.008,None,True)
    # 오른다리(버팀), 왼다리(풀림)
    s.path([(-.108,.010,.93,.094),(-.120,-.012,.74,.079),(-.126,-.012,.56,.058),(-.126,-.018,.505,.054),(-.124,.012,.40,.050),(-.120,.022,.20,.036),(-.118,.022,.085,.034)])
    s.path([(.062,.005,.90,.092),(.098,-.050,.72,.077),(.124,-.088,.56,.057),(.128,-.092,.500,.053),(.140,-.040,.40,.049),(.158,.030,.20,.035),(.164,.055,.105,.033)])
    e((-.142,-.028,.74),(.045,.052,.15),.04);e((-.096,-.036,.62),(.032,.036,.075),.03);e((.120,-.074,.73),(.045,.050,.15),.04,(.1,-.2,1));e((.092,-.092,.625),(.032,.036,.075),.03)
    e((-.126,-.054,.518),(.028,.024,.034),.022);e((.129,-.128,.515),(.028,.024,.034),.022);e((-.140,.040,.375),(.030,.036,.090),.04);e((-.106,.040,.36),(.030,.036,.085),.04);e((.128,-.004,.37),(.030,.036,.090),.04,(0,.3,-1));e((.160,-.004,.38),(.030,.036,.090),.04,(0,.3,-1))
    # 발
    for x,y,z,a in((-.118,.022,.0,-.18),(.164,.055,.0,.42)):
        d=V3(math.sin(a),-math.cos(a),0);o=V3(x,y,z);l(o+V3(0,.03,.032),o+d*.08+V3(0,0,.036),.030,.030,.025);l(o+V3(0,-.0,.085),o+d*.09+V3(0,0,.040),.030,.026,.03);l(o+d*.06+V3(0,0,.055),o+d*.155+V3(0,0,.022),.034,.022,.02);q=V3(d[1],-d[0],0)*-1
        for i in range(5):b=o+d*(.150-.010*i)+q*((i-1.8)*.0185)*(-1 if x<0 else 1);l(b+V3(0,0,.018),b+d*(.055-.006*i)+V3(0,0,.012),.0125-.001*i,.0105-.001*i,.006)
    # 오른팔(보는 사람 왼쪽): 내려 키의 자루를 잡음
    s.path([(-.205,.015,1.445,.060),(-.262,.030,1.32,.050),(-.318,.045,1.205,.041),(-.352,.005,1.13,.043),(-.396,-.080,1.035,.028),(-.402,-.092,1.015,.027)]);e((-.215,.005,1.435),(.048,.052,.066),.05,(-.3,0,1));e((-.250,.005,1.345),(.032,.036,.072),.045,(-.45,0,1))
    l((-.404,-.098,1.005),(-.412,-.130,.970),.030,.030,.02,.8)
    for i in range(4):b=V3(-.385-.015*i,-.140,.985-.004*i);l(b,b+V3(-.004,-.036,-.022),.0125,.0115,.006);l(b+V3(-.004,-.036,-.022),b+V3(-.006,-.026,-.058),.0115,.010,.006)
    # 왼팔: 팔꿈치 아래를 기둥에 얹음
    s.path([(.150,.015,1.480,.060),(.222,.050,1.36,.050),(.282,.075,1.245,.041),(.300,.030,1.225,.043),(.330,-.120,1.215,.028),(.332,-.135,1.213,.027)]);e((.163,.005,1.465),(.048,.052,.066),.05,(.3,0,1));e((.212,.012,1.375),(.032,.036,.072),.045,(.45,.2,-1))
    l((.334,-.145,1.212),(.338,-.190,1.205),.031,.031,.02,.8)
    for i in range(4):b=V3(.312+.017*i,-.215,1.207);l(b,b+V3(0,-.040,-.012),.0125,.0115,.006);l(b+V3(0,-.040,-.012),b+V3(0,-.058,-.045),.0115,.010,.006)
    l((.308,-.165,1.205),(.292,-.215,1.190),.015,.012,.01);return s.mesh()
def head():
    """statue_D의 머리와 목. 턱 아래에서 자르고 목은 몸 속에 묻힌다"""
    with bpy.data.libraries.load(os.environ.get("STATUES") or R+"/build/statues_cc0.blend",link=False) as (a,b):b.objects=["statue_D"]
    o=b.objects[0];v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get("co",v);v=v.reshape(-1,3);f=np.array([p.vertices[:] for p in o.data.polygons if len(p.vertices)==3]) if len(o.data.polygons[0].vertices)==3 else np.array([p.vertices[:] for p in o.data.polygons])
    hc=v[v[:,2]>2.12].mean(0);ok=(v[:,2]>1.985)&(np.hypot(v[:,0]-hc[0],v[:,1]-hc[1])<.20);f=f[ok[f].all(1)];ed=np.unique(f)
    # 가장 큰 덩어리(머리)만
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    k=np.concatenate([np.stack([f[:,i],f[:,(i+1)%f.shape[1]]],1) for i in range(f.shape[1])]);_,lb=connected_components(coo_matrix((np.ones(len(k)),k.T),shape=(len(v),)*2));f=f[lb[f[:,0]]==np.bincount(lb[ed]).argmax()];u,inv=np.unique(f,return_inverse=True);v=v[u];q=np.clip((2.020-v[:,2])/.035,0,1)[:,None];ax=v[(v[:,2]>2.03)&(v[:,2]<2.07)].mean(0);v[:,:2]=ax[:2]+(v[:,:2]-ax[:2])*(1-.45*q);bpy.data.objects.remove(o);return v,inv.reshape(f.shape),hc
def rod(A,B,ra,rb,n=20):
    A,B=V3(*A),V3(*B);d=(B-A)/np.linalg.norm(B-A);x=np.cross(d,V3(0,0,1) if abs(d[2])<.9 else V3(1,0,0));x/=np.linalg.norm(x);y=np.cross(d,x);t=np.linspace(0,2*np.pi,n+1)[:-1,None];c=np.cos(t)*x+np.sin(t)*y
    P=np.stack([np.repeat(A[None],n,0),A+c*ra,B+c*rb,np.repeat(B[None],n,0)]);return P.reshape(-1,3),grid(P)
def colossus(gz,M,G):
    cc=[np.array(titus.mp(*p)) for p in((120,232),(208,258),(180,342),(100,316))];c=np.mean(cc,0);e=cc[1]-cc[0];a=math.atan2(e[1],e[0]);hx=np.linalg.norm((cc[1]+cc[2]-cc[0]-cc[3])/2)/2;hy=np.linalg.norm((cc[3]+cc[2]-cc[0]-cc[1])/2)/2
    print("거상 자리",c.round(1),"받침 바깥 %.1f x %.1f m"%(2*hx,2*hy),"거리 %.0f"%np.hypot(*c));C=(*c,gz);tr=.35;hh=PED_H;q=-3*tr-.55     # 계단 셋(X)
    pr=[(0,-.6),(0,.30),(-tr,.30),(-tr,.60),(-2*tr,.60),(-2*tr,.90),(-3*tr,.90),(-3*tr,1.7)]+ogee(-3*tr-.05,1.72,q,2.25)+[(q,hh-1.35)]+ogee(q+.03,hh-1.33,q+.42,hh-.80)+[(q+.62,hh-.78),(q+.62,hh-.30),(q+.68,hh-.26),(q+.68,hh)]
    rects("colossus_pedestal_est",pr,hx,hy,M,C,a);k=STAT_H/1.86
    # 앞(-y)을 남쪽 골짜기로 돌린다(X). 받침의 네 변에 맞춘다
    want=math.radians(-69);turn=min((a+i*math.pi/2 for i in range(4)),key=lambda w:abs(math.remainder(w-math.pi/2-want,2*math.pi)))
    out=lambda v:rot(np.asarray(v)*k,turn)+np.array([c[0],c[1],gz+hh+.02]);sh=V3(.02,.02,0)
    v,f=body(float(os.environ.get("VOXB",".005")));put("colossus_body_est",out(v+sh),f,G,None,True)
    v,f,hc=head();s_=.242/.30;top=v[:,2].max();v=(v-V3(hc[0],hc[1],top))*s_;v=rot(v,math.radians(18));put("colossus_head_est",out(v+V3(-.034,-.012,1.86)+sh),f,G,None,True)
    # 머리띠와 빛살 일곱
    hcz=V3(-.034,-.012,1.775)+sh;ti=math.radians(38);ax=V3(1,0,0);fw=V3(0,-math.cos(ti),math.sin(ti));vs=[];fs=[];n=0
    def add(p,g):nonlocal n;vs.append(p);fs.append(g+n);n+=len(p)
    for i in range(7):
        w=math.radians(-96+32*i);d=ax*math.sin(w)+fw*math.cos(w);p,g=rod(hcz+d*.075,hcz+d*(.108+RAY/k),.0135,.0022,8);add(p,g)
    t=np.linspace(-math.radians(118),math.radians(118),49);nn=np.cross(ax,fw);B=np.stack([np.stack([hcz+(ax*math.sin(w)*.103+fw*math.cos(w)*.118)*r_+nn*z for w in t]) for r_,z in((.93,-.014),(1.,-.014),(1.03,0),(1.,.014),(.93,.014))]);add(B.reshape(-1,3),grid(B,False));put("colossus_rays_est",out(np.concatenate(vs)),np.concatenate(fs),G)
    # 키(배의 타): 자루, 넓은 날, 둥근 공 위에 섬(C, 검색 요약). 기둥(C)
    vs=[];fs=[];n=0;gr=.075;gc=V3(-.425,-.135,gr);p=np.array([[(gc+gr*V3(math.sin(u)*math.cos(w),math.sin(u)*math.sin(w),-math.cos(u))) for w in np.linspace(0,2*np.pi,41)[:-1]] for u in np.linspace(.001,math.pi-.001,21)]);add(p.reshape(-1,3),grid(p))
    T0=gc+V3(0,0,gr*.9);H1=V3(-.405,-.140,1.10);p,g=rod(T0+(H1-T0)*.05,H1,.017,.014);add(p,g);p,g=rod(V3(-.40,-.05,1.055),V3(-.412,-.215,.985),.010,.009);add(p,g)
    bl=np.array([(-.012,.02),(.055,.04),(.085,.12),(.088,.36),(.070,.52),(.018,.60),(-.018,.60),(-.050,.50),(-.052,.12),(-.035,.03)]);ud=(H1-T0)/np.linalg.norm(H1-T0);sd=V3(.94,-.34,0);nd=np.cross(sd,ud);cen=np.array([.012,.30])
    P=np.stack([np.stack([T0+sd*(-(cen+(b-cen)*q_)[0])+ud*(cen+(b-cen)*q_)[1]+nd*z for b in bl]) for q_,z in((.01,-.013),(.90,-.013),(1,-.005),(1,.005),(.90,.013),(.01,.013))]);add(P.reshape(-1,3),grid(P));put("colossus_rudder_est",out(np.concatenate(vs)+sh),np.concatenate(fs),G)
    g2=V3(.340,-.030,0)+sh;w=turn;cc_=rot(g2*k,w)+np.array([c[0],c[1],gz+hh]);z=k*1.178;r_=.085*k;rects("colossus_pillar_est",[(.45,0),(.45,.7)]+ogee(.40,.72,0,1.25)+[(0,z-1.3)]+ogee(0,z-1.28,.35,z-.75)+[(.42,z-.74),(.42,z)],r_*.95,r_*1.25,M,cc_,w)
def meta(gz,M,FM):
    c=np.array(titus.mp(38,687));print("메타 자리",c.round(1),"거리 %.0f"%np.hypot(*c));Rb=BASIN_D/2;C=np.array([*c,gz]);nt=720;t=np.linspace(0,2*np.pi,nt+1)[:-1]
    def lathe(name,prof,mat,rad=None,smooth=True):
        P=np.array([(r,z) for r,z in prof],float);Q=np.zeros((len(P),nt,3));rr=np.repeat(P[:,:1],nt,1)
        if rad is not None:rr=rr+rad(P[:,1][:,None],t[None],P[:,0][:,None])
        Q[...,0]=rr*np.cos(t);Q[...,1]=rr*np.sin(t);Q[...,2]=P[:,1:];f=grid(Q);s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];n0=len(P)*nt;v=np.concatenate([Q.reshape(-1,3),[(0,0,P[-1,1])]]);u0=np.where(P[:,0]>1e-3,1,1)
        g=np.stack([(len(P)-1)*nt+np.arange(nt),(len(P)-1)*nt+(np.arange(nt)+1)%nt,np.full(nt,n0),np.full(nt,n0)],1)[:,:3];o_v=v+C
        me=bpy.data.meshes.new(name);me.from_pydata(o_v.tolist(),[],f.tolist()+g.tolist());uv=me.uv_layers.new(name="wall");Rm=float(os.environ.get("RM","3.1"));L_=np.array([l.vertex_index for l in me.loops]);th=np.append(np.tile(t,len(P)),0);zz=np.append(np.repeat(s,nt),s[-1]);U=np.stack([th[L_]*Rm,zz[L_]],1);w=np.arange(len(f)*4).reshape(-1,4);e=(np.arange(len(f))%nt)==nt-1
        for col in(1,2):U[w[e][:,col],0]=2*np.pi*Rm
        uv.data.foreach_set("uv",U.ravel());me.shade_smooth() if smooth else None;me.materials.append(mat);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
        if smooth:me.set_sharp_from_angle(angle=math.radians(35))
        return o
    # 수반: 물 깊이 1.4 m 가운데 .85가 땅 위(X)
    zr=.85;MB=marble("X_marble_basin",1.6,.45)
    lathe("meta_basin_est",[(Rb+.45,-.5),(Rb+.45,.12),(Rb+.05,.12)]+ogee(Rb+.05,.14,Rb-.05,.30)+[(Rb-.05,zr-.28)]+ogee(Rb-.05,zr-.27,Rb+.08,zr-.12)+[(Rb+.10,zr-.10),(Rb+.10,zr-.02),(Rb+.07,zr),(Rb-.52,zr),(Rb-.55,zr-.03),(Rb-.55,-.55)],MB)
    # 아래 통: 벽감 여덟(X, 동전에는 셋이 보인다), 원뿔, 꼭대기. 심의 밑지름 5 m에 대리석과 벽감 두께를 더한다(X)
    Rd=CORE_D/2+.75;zt=4.9;nb=8;W=.72;zs=1.35;zi=3.1
    def niche(z,th,r):
        d=(th+math.pi/nb)%(2*math.pi/nb)-math.pi/nb;x=d*Rd;on=(abs(r-Rd)<.004);q=np.where(z>zi,np.hypot(x,z-zi),abs(x));q=np.where(z<zs,9.,q);s=np.sqrt(np.clip(1-(np.minimum(q,W)/W)**2,0,1));fr=((q>W)&(q<W+.20))*.055+((abs(z-(zs-.10))<.10)&(abs(x)<W+.30))*.09
        return on*(np.where(q<W,-.70*s-.02,0)+fr)
    pr=[(Rd+.35,-.55),(Rd+.35,.70)]+ogee(Rd+.32,.72,Rd,1.02,8)+[(Rd,z) for z in np.linspace(1.04,zt-.70,96)]+ogee(Rd+.03,zt-.68,Rd+.30,zt-.36,8)+[(Rd+.42,zt-.35),(Rd+.42,zt-.12),(Rd+.47,zt-.10),(Rd+.47,zt),(Rd-.05,zt+.10)]
    zc=META_H-2.05;r0=CORE_D/2+.12;r1=.62;pr+=[(r0+.28,zt+.11),(r0+.28,zt+.42)]+ogee(r0+.25,zt+.44,r0,zt+.66,6)
    zz=np.linspace(zt+.70,zc,60);pr+=[(r0+(r1-r0)*((z-zt-.70)/(zc-zt-.70))**1.06,z) for z in zz]+[(r1+.14,zc+.03),(r1+.16,zc+.10),(r1+.14,zc+.17),(r1-.12,zc+.20),(.34,zc+.32),(.30,zc+.42)]
    MW=marble("X_marble_wet",1.22,.60,(.4,zc));lathe("meta_cone_est",pr,MW,niche)
    # 꼭대기: 벌어진 꽃잎 두 겹과 봉오리(C 꼴, 크기 X)
    vs=[];fs=[];n=0
    for ring,(m_,h_,ro_,off) in enumerate(((8,1.05,.86,0),(8,1.40,.50,math.pi/8))):
        for i in range(m_):
            u=np.linspace(0,1,17)[:,None];w=np.linspace(-1,1,9)[None];rr=.24+(ro_-.24)*u**(2.2 if ring==0 else 1.2)-(.0 if ring else .0);zz_=zc+.38+h_*(u-(.28*u**5 if ring==0 else 0));wd=(.30 if ring==0 else .24)*np.sin(np.pi*np.clip(u*.86+.14,0,1))**.7*(1-u**7);a_=off+i*2*math.pi/m_;y=w*wd;x=rr+.10*w**2*(1-u)-.05*np.abs(w);P=np.stack([x*np.ones_like(y),y,zz_*np.ones_like(y)],-1);I=P.copy();I[...,0]-=.05
            for p,fl in((P,0),(I,1)):p=rot(p,a_).reshape(17,9,3);g=grid(p,False);vs.append(p.reshape(-1,3));fs.append((g[:,::-1] if fl else g)+n);n+=153
    bud=np.array([[(r*math.cos(w),r*math.sin(w),z) for w in np.linspace(0,2*np.pi,25)[:-1]] for r,z in((.16,zc+.4),(.27,zc+.9),(.29,zc+1.25),(.20,zc+1.65),(.05,META_H))]);vs.append(bud.reshape(-1,3));fs.append(grid(bud)+n);v=np.concatenate(vs)+C;put("meta_finial_est",v,np.concatenate(fs),MW,np.stack([v[:,0]*3,v[:,2]],1),True)
    zw=zr-.13;p=np.array([[(r*math.cos(w),r*math.sin(w),zw) for w in np.linspace(0,2*np.pi,97)[:-1]] for r in(Rd-.2,Rb-.5)]);put("meta_water_est",p.reshape(-1,3)+C,grid(p),water((C[0],C[1],gz+zw),Rd+.35))
def build(gz,FM=None):
    parts=os.environ.get("PARTS","colossus,meta").split(",");n=len(bpy.data.objects)
    if "colossus" in parts:colossus(gz,marble("X_marble_pedestal",2.2,.88),gilt())
    if "meta" in parts:meta(gz,None,FM)
    bpy.context.view_layer.update();print("골짜기 기념물",len(bpy.data.objects)-n,"개")
