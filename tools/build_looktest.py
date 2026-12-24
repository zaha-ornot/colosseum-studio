"""2단계 룩 테스트: 외벽 정밀 칸. 치수는 dimensions.json, 몰딩은 orders.json(Desgodetz 실측)에서 읽는다.
사용: python3 tools/build_looktest.py [첫칸 끝칸] -> build/looktest.blend
내부 좌표 (u=둘레 길이, d=벽면에서 안쪽 깊이, z). 마지막에 타원으로 굽힌다. 돌마다 이음새와 모서리 마모가 실제 형상이다."""
import bpy,json,math,os,sys
import numpy as np,mapbox_earcut
from shapely.geometry import Polygon,box as sbox
from shapely.ops import unary_union
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J=json.load(open(R+"/reference/dimensions.json"));V={i["id"]:i["value"] for i in J["items"]};Z=V["storey_levels"]
O=json.load(open(R+"/reference/orders.json"));P=O["part_m"]
A_=[int(x) for x in sys.argv[1:3]] or [2,15];K0,K1=A_
AO,BO=V["outer_major"]/2,V["outer_minor"]/2;NB=V["bays"]
t=np.linspace(0,2*np.pi,40001);xy=np.c_[AO*np.cos(t),BO*np.sin(t)];s=np.r_[0,np.cumsum(np.hypot(*np.diff(xy,axis=0).T))];PER=s[-1]
sys.path.insert(0,R+"/tools");from plan_curve import ring
def bend(v):
    a=np.interp(np.mod(v[:,0],PER),s,t);return np.c_[(*ring(AO,BO,a,v[:,1]),v[:,2])]   # 안쪽으로는 외벽 법선을 따라 들어간다
w=np.ones(NB)*(PER-4*(V["entrance_w"]-V["arch_w"]))/NB
for k in(0,20,40,60):w[k]+=V["entrance_w"]-V["arch_w"]
edge=np.r_[0,np.cumsum(w)]-w[0]/2
PE_=[0]
PWH=(w[1]-V["arch_w"])/2   # 기둥 중심에서 아치 옆면까지의 실제 거리(약 1.20 m)
rng=np.random.default_rng(140);AGE=float(os.environ.get('AGE','1'))   # 풍화 정도. 1=새 건물에 가까움, 3=오늘날 유적
# --- 매끈한 1차원 잡음(마모용)
_tab=rng.random(4096)
def ns(x,seed=0):
    x=np.asarray(x,float)+seed*17.31;i=np.floor(x).astype(int);f=x-i;f=f*f*(3-2*f);return _tab[i%4096]*(1-f)+_tab[(i+1)%4096]*f
WR=max(0.,AGE-1.)   # 0=갓 지은 상태, 1.6=오늘날 유적
RAW=.30 if WR>1 else 1.   # 유적판의 깨짐은 대부분 weather_ruin.py가 만든다. 여기서는 큰 덩어리만 조금 낸다
def rough(x,sd,thr=0):
    """각진 깨짐 0~1: 구간마다 있거나 없고, 경계가 뚝 끊기며, 안쪽 면은 기울어진 평면"""
    x=np.asarray(x,float);out=np.zeros_like(x)
    for f,am,pr in((.55,1.9,.20),(1.7,.75,.16),(6.,.22,.13)):
        y=x*f+sd*.731+f;i=np.floor(y).astype(int);t=y-i;h=lambda k:_tab[(i*7+k*131+sd%977)%4096]
        lo=h(1)*.45;hi=lo+.2+h(2)*.5;on=(h(3)<pr*min(1.6,WR)/1.6*1.35)&(t>lo)&(t<hi);q=(t-lo)/(hi-lo)
        out=np.maximum(out,on*am*(.25+.75*h(4))*(h(5)*(1-q)+h(6)*q)*1.15)
    return out*min(1.,WR/1.4)**2*RAW
def fine(x,sd):
    x=np.asarray(x,float);k=np.floor(x*38+sd*.37).astype(int);return (ns(x*9,sd)*.35+ns(x*26,sd+3)*.3+_tab[(k*13+sd)%4096]*.35)
def n2(x,z,f,sd):
    """방향성 없는 2차원 잡음(0~1): 여러 방향의 1차원 잡음을 섞는다"""
    r_=0
    for k,t_ in enumerate((.3,1.1,1.75,2.6,2.95)):r_=r_+ns((x*math.cos(t_)+z*math.sin(t_))*f+3*ns((z*math.cos(t_)-x*math.sin(t_))*f*.5,sd+k+9),sd+k)
    return np.clip((r_/5-.5)*1.9+.5,0,1)
class G:
    def __init__(s,name,mat):s.n=name;s.mat=mat;s.v=[];s.f=[];s.id=[];s.c=0;s.fl=[]
    def add(s,v,f,sid=None,flat=False):
        v=np.asarray(v,float);s.fl+=[not flat]*len(f);s.v.append(v);s.f+=[tuple(int(i)+s.c for i in q) for q in f];s.id.append(np.full(len(v),rng.random() if sid is None else sid));s.c+=len(v)
    def done(s,angle=24):
        if not s.v:return
        v=np.concatenate(s.v);me=bpy.data.meshes.new(s.n);me.from_pydata(bend(v).tolist(),[],s.f)
        a=me.attributes.new("flat","FLOAT_VECTOR","POINT");a.data.foreach_set("vector",v.astype("f").ravel())
        a=me.attributes.new("sid","FLOAT","POINT");a.data.foreach_set("value",np.concatenate(s.id).astype("f"))
        import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free()
        me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(angle));me.polygons.foreach_set('use_smooth',s.fl);me.materials.append(MAT[s.mat])
        o=bpy.data.objects.new(s.n,me);bpy.context.scene.collection.objects.link(o);return o
# ---------- 돌 한 장: 외곽선(폴리곤)을 밀어낸다. 앞 모서리는 불규칙하게 닳는다
def dens(p,step=.11):
    out=[]
    for a,b in zip(p,np.roll(p,-1,0)):
        n=max(1,int(np.hypot(*(b-a))/step));out+=[a+(b-a)*i/n for i in range(n)]
    return np.array(out)
def stone(g,poly,d0,dep,plane="wall",wear=1.,gap=.0012,layers=1,step=.075):
    """plane=wall: 외곽선은 (u,z), 앞은 -d. plane=floor: 외곽선은 (u,d), 앞은 +z(d0=윗면 z)"""
    if poly.is_empty:return
    if poly.geom_type!="Polygon":
        for q in poly.geoms:
            if q.geom_type=="Polygon":stone(g,q,d0,dep,plane,wear,gap,layers,step)
        return
    if poly.area<(.004 if WR>1 else .0004):return
    if layers==3 and dep>1.5:   # 아치 안쪽 면의 깊이 방향 이음새
        a_,b_=sorted(rng.uniform(.24,.76,2));cs_=[0,a_,b_,1] if b_-a_>.24 else [0,rng.uniform(.38,.62),1]
        for x_,y_ in zip(cs_,cs_[1:]):stone(g,poly,d0+dep*x_,dep*(y_-x_),plane,wear*(.3 if x_>0 and WR<=1 else 1),gap,1,step)   # 완전판의 뒤쪽 돌은 기울이지 않는다: 기울면 옆면 이음이 쐐기꼴로 벌어진다
        return
    if wear>.02 and poly.area/poly.convex_hull.area<.995 and len(poly.interiors)==0:   # 혀처럼 가는 부분을 잘라낸다
        q=poly.buffer(-(.022 if WR>1 else .004),join_style=2).buffer(.022 if WR>1 else .004,join_style=2).intersection(poly).simplify(.0008)
        if q.geom_type!="Polygon":return stone(g,q,d0,dep,plane,wear,gap,layers,step)
        if q.area<(.004 if WR>1 else .0004):return
        poly=q
    p=np.array(poly.exterior.coords)[:-1]
    if Polygon(p).exterior.is_ccw is False:p=p[::-1]
    if WR<=1 and plane=="wall" and wear>.5:step=min(step,.04)
    pe_=len(edge) and WR<=1 and plane=="wall" and wear>.5 and (np.abs(np.abs(p[:,0,None]-np.asarray(edge)[None]).min(1)-PWH)<.02).any()
    PE_[0]+=bool(pe_);p=dens(p,.012 if pe_ else step);e1=p-np.roll(p,1,0);e2=np.roll(p,-1,0)-p
    n1=np.c_[e1[:,1],-e1[:,0]]/np.maximum(np.hypot(*e1.T),1e-9)[:,None];n2=np.c_[e2[:,1],-e2[:,0]]/np.maximum(np.hypot(*e2.T),1e-9)[:,None]
    m=n1+n2;L=np.maximum((m*m).sum(1),.5);m=2*m/L[:,None]   # 바깥 법선(모서리 보정)
    N=len(p);sd=rng.integers(1e6);arc=np.r_[0,np.cumsum(np.hypot(*e2.T))[:-1]]
    kn=1-np.clip(np.abs((e1*e2).sum(1)/np.maximum(np.hypot(*e1.T)*np.hypot(*e2.T),1e-9)),0,1)
    op=1. if rng.random()<(.06 if WR>1 else .0) and plane=="wall" else .0
    c=(.0011+(.0006+.0022*WR+.004*op*(.3+WR))*fine(arc,sd)+.055*rough(arc,sd)+.010*WR*kn*rng.random(N))*wear;c=np.minimum(c,.075+.05*(WR>1));gap=gap*((3.0 if WR<=1 else 1.3) if plane=="floor" else .35+2.2*op*min(1,.3+WR)) if gap else gap
    if WR<=1 and plane=="floor":   # 밟힌 판의 모서리: 둥글게 닳고 군데군데 떨어진다(크기 추정)
        c=c*rng.uniform(1.2,2.8)
        for _ in range(rng.poisson(2.2)):w_=rng.uniform(.04,.20);c=c+min(.006*(1+rng.pareto(1.5)),w_/4,.035)*np.clip(1-np.abs(arc-rng.uniform(0,arc[-1]))/w_,0,1)**.6
    if WR<=1 and plane=="wall":
        c=c*rng.uniform(.8,2.6)
        for _ in range(rng.poisson(1.5*min(1,wear)) if wear>.5 else 0):w_=rng.uniform(.03,.13);c=c+min(.0025*(1+rng.pareto(1.6)),w_/6,.005)*np.clip(1-np.abs(arc-rng.uniform(0,arc[-1]))/w_,0,1)**.6
        c=np.minimum(c,.006)
        if wear>.5 and rng.random()<.02:w_=rng.uniform(.025,.07);c=c+rng.uniform(.008,.016)*np.clip(1-np.abs(arc-rng.uniform(.1,.9)*arc[-1])/w_,0,1)**rng.uniform(.4,1.3)*(.35+1.1*fine(arc*8,sd+9))
        if len(edge):   # 아치 기둥의 바깥 모서리는 2~8 mm로 둥글게 닳는다
            ue=np.abs(np.abs(p[:,0,None]-np.asarray(edge)[None]).min(1)-PWH)<.02
            if ue.any():
                for u_ in np.unique(np.round(p[ue,0],1)):   # 줄눈 가까이에 길이 5~14 cm, 깊이 1.6~3.4 cm. 크기와 수는 추정
                    if rng.random()<.06:
                        zs_=p[ue,1];le=rng.uniform(.05,.14);zc=(zs_.min()+rng.uniform(0,.05)) if rng.random()<.5 else (zs_.max()-rng.uniform(0,.05));t_=np.clip(1-(np.abs(p[:,1]-zc)/(le*.5))**2,0,1)**.7;c=np.where(ue&(np.abs(p[:,0]-u_)<.1),np.maximum(c,rng.uniform(.016,.034)*t_*(.7+.6*fine(p[:,1]*9,int(rng.integers(1e5))))),c)
            if ue.any():c=np.where(ue,np.maximum(c,.0035+.006*rough(p[:,1]*1.,int(abs(p[0,0]*97))%9999+3)*8*rng.uniform(.5,1.2)),c)
        t0=np.radians(rng.normal(0,.06,2));dj=(rng.normal(0,.0018)+(p-p.mean(0))@t0)*wear
    elif plane=="floor" and WR<=1:t0=np.radians(rng.normal(0,.10,2));dj=(rng.normal(0,.0022)+np.clip((p-p.mean(0))@t0,-.003,.003))*wear
    else:dj=rng.normal(0,.0012+.0022*WR)*wear
    if WR>1 and plane=="wall" and wear>.5 and len(edge):   # 유적: 아치 기둥의 바깥 모서리가 들쭉날쭉하게 떨어져 나갔다(정도는 추정)
        ue=np.abs(np.abs(p[:,0,None]-np.asarray(edge)[None]).min(1)-PWH)<.02
        if ue.any():c=np.where(ue,np.maximum(c,.010+.075*rough(p[:,1]*1.3,int(abs(p[0,0]*97))%9999+3)+.030*fine(p[:,1]*3,sd+7)),c)
    if WR>1 and plane=="wall" and wear>.5 and rng.random()<.08:dj+=rng.uniform(.008,.035);c=np.minimum(c+.010+.035*fine(arc*.6,sd+5),.08)
    def lay(q,dd):return np.c_[q[:,0],np.broadcast_to(dd,N),q[:,1]] if plane=="wall" else np.c_[q[:,0],q[:,1],np.broadcast_to(-dd,N)]
    f0=d0 if plane=="wall" else -d0
    for q_ in(1,.4,.15,.03):   # 뾰족한 돌은 모따기를 줄인다
        c=c*q_
        if Polygon(p-m*(gap+c[:,None])).is_valid:break
    a=p-m*gap;b=p-m*(gap+c[:,None])
    rings=[lay(b,f0+dj),lay(p-m*(gap+c[:,None]*.35),f0+dj+c*.35),lay(a,f0+dj+c)]+[lay(a,f0+dep*i/layers) for i in range(1,layers+1)]
    holes=[]
    if WR>1 and plane=="wall" and wear>.5 and poly.area>.12:
        inn=Polygon(b).buffer(0).buffer(-.03)
        x0_,z0_,x1_,z1_=poly.bounds;hq=[]   # 꺾쇠 구멍: 가로 이음을 따라 0.7~1.3 m마다, 세로 이음은 가운데쯤(사진에서 본 배치, 간격은 추정)
        pr_=0.   # 꺾쇠 구멍은 weather_ruin.py가 이음 위에 낸다
        _=rng.choice([.0,.35,.8],p=[.22,.40,.38])   # 돌마다 많고 적음이 다르다
        for ze_,sg_ in((z0_,1),(z1_,-1)):
            x_=x0_+rng.uniform(.12,.75)
            while x_<x1_-.08:
                if rng.random()<pr_:hq.append((x_,ze_+sg_*rng.uniform(.085,.20)))
                x_+=rng.uniform(.45,1.7)
        for xe_,sg_ in((x0_,1),(x1_,-1)):
            if rng.random()<pr_*.6:hq.append((xe_+sg_*rng.uniform(.09,.18),z0_+(z1_-z0_)*rng.uniform(.3,.7)))
        for q in hq:
            q=np.array(q);k_=min(2.1,.75+.32*rng.pareto(1.5));w_,h_=k_*rng.uniform(.032,.062),k_*rng.uniform(.026,.048);t_=np.linspace(0,2*np.pi,11)[:-1]
            sq=np.maximum(np.abs(np.cos(t_)),np.abs(np.sin(t_)))**-.72;hp=np.c_[q[0]+w_*np.cos(t_)*sq*rng.uniform(.72,1.2,10),q[1]+h_*np.sin(t_)*sq*rng.uniform(.72,1.2,10)];H_=Polygon(hp)
            if H_.is_valid and inn.contains(H_) and all(not H_.buffer(.02).intersects(Polygon(x)) for x in holes):holes.append(hp)
    v=np.concatenate(rings);nv=len(v);bb=np.concatenate([b]+holes);tri=mapbox_earcut.triangulate_float64(bb.astype('f8'),np.cumsum([N]+[len(x) for x in holes]).astype('uint32')).reshape(-1,3)
    remap=np.r_[np.arange(N),np.arange(nv,nv+sum(len(x) for x in holes))].astype(int);trib=mapbox_earcut.triangulate_float64(b.astype('f8'),np.array([N],dtype='uint32')).reshape(-1,3) if holes else tri
    A2=lambda t_:abs(np.cross(np.r_[bb[t_[1]]-bb[t_[0]],0],np.r_[bb[t_[2]]-bb[t_[0]],0])[2])
    F=[tuple(range(N))] if poly.area/poly.convex_hull.area>.995 and not holes else [tuple(int(remap[x]) for x in t_) for t_ in tri]
    if len(F)>1 and not holes and abs(sum(A2(t_) for t_ in tri)/2/Polygon(b).buffer(0).area-1)>.03:print('면 이상',np.round(poly.bounds,2),Polygon(b).is_valid)
    for r in range(len(rings)-1):
        for i in range(N):j=(i+1)%N;F.append((r*N+i,(r+1)*N+i,(r+1)*N+j,r*N+j))
    ex=[];o0=nv+sum(len(x) for x in holes);o1=nv
    for hp in holes:   # 옆벽은 거칠게 좁아지고 바닥은 기울어 있다
        n_=len(hp);ce=hp.mean(0);dp=rng.uniform(.07,.16);ex.append(np.c_[hp[:,0],np.full(n_,f0+dj),hp[:,1]])
        for i in range(n_):j=(i+1)%n_;F.append((o1+i,o0+i,o0+j,o1+j))
        F.append(tuple(range(o0,o0+n_)));o1+=n_;o0+=n_
    for hp in holes:
        n_=len(hp);ce=hp.mean(0);dp=rng.uniform(.07,.16);q=ce+(hp-ce)*rng.uniform(.6,.95,(n_,1));ex.append(np.c_[q[:,0],f0+dj+dp*rng.uniform(.75,1.1,n_),q[:,1]])
    if ex:v=np.concatenate([v]+ex)
    if plane=='wall':   # 뒷면: 회랑 안쪽에서 보인다
        k=(len(rings)-1)*N;F+=[tuple(k+int(i) for i in f_[::-1]) for f_ in ([tuple(range(N))] if poly.area/poly.convex_hull.area>.995 else [tuple(t_) for t_ in trib])]
    g.add(v,F,flat=True)
# ---------- 몰딩 단면
def prof(rows,ztop,off=0.):
    """표 -> [(돌출 p(m), z)] 위에서 아래로"""
    out=[];z=ztop
    for h,a,b,k in rows:
        h*=P;a=(a-off)*P;b=(b-off)*P;n=7
        q=np.linspace(0,1,n)
        if k=="f":x=np.array([a,b]);y=np.array([0,1.])
        elif k=="y":x=a+(b-a)*(.5-.5*np.cos(np.pi*q));y=q
        elif k=="r":x=a+(b-a)*(q+.13*np.sin(2*np.pi*q));y=q
        elif k=="o":x=b+(a-b)*np.cos(q*np.pi/2)**.8;y=np.sin(q*np.pi/2)**1.1
        elif k=="h":x=a+(b-a)*np.sin(q*np.pi/2) if a>b else a+(b-a)*(1-np.cos(q*np.pi/2));y=1-np.cos(q*np.pi/2) if a>b else np.sin(q*np.pi/2)
        elif k=="t":q=np.linspace(0,np.pi,9);x=a-h/2+h/2*np.sin(q);y=(1-np.cos(q))/2
        elif k=="s":x=a+(b-a)*q**2-.42*h*np.sin(np.pi*q);y=q
        out+=list(zip(x,z-h*y));z-=h
    r=[out[0]]
    for q in out[1:]:
        if math.hypot(q[0]-r[-1][0],q[1]-r[-1][1])>4e-4:r.append(q)
    return np.array(r)
def pnorm(q):
    e=np.diff(q,axis=0);n=np.c_[-e[:,1],e[:,0]];n/=np.maximum(np.hypot(*n.T),1e-9)[:,None]
    n=np.r_[n[:1],n]+np.r_[n,n[-1:]];n=n/np.maximum(np.hypot(*n.T),1e-9)[:,None]
    a=np.r_[0,np.cross(np.c_[np.diff(q,axis=0)[:-1],np.zeros(len(q)-2)],np.c_[np.diff(q,axis=0)[1:],np.zeros(len(q)-2)])[:,2],0];l=np.r_[1,np.hypot(*np.diff(q,axis=0)[:-1].T)*np.hypot(*np.diff(q,axis=0)[1:].T),1]
    return n,np.clip(np.abs(a/l)*(a!=0),0,1)*(a/l<-.25)   # 볼록 모서리 가중치
_pn=pnorm
def pnorm(q):
    n,c=_pn(q);e=np.r_[c[1:],0]*.45;f=np.r_[0,c[:-1]]*.45;return n,np.maximum(c,np.maximum(e,f))
def chunks(q,nn,cv,length,rate):
    """떨어져 나간 덩어리: (길이 위치, 기준점, 방향, 깊이, 기울기, 씨앗). 몰딩 윤곽과 상관없이 평면으로 잘린다"""
    out=[];w=cv*(q[:,0]-q[:,0].min()+.01)**2.2
    if WR<=1 or w.sum()<=0:return out
    for _ in range(rng.poisson(rate*length*.7)):
        i=rng.choice(len(q),p=w/w.sum());a=math.atan2(nn[i,1],nn[i,0])+rng.normal(0,.28);d=min(.15,.018*(1+rng.pareto(1.25)));out.append((rng.uniform(0,length),q[i].copy(),np.array([math.cos(a),math.sin(a)]),d,rng.uniform(.06,.30),rng.uniform(.06,.30) if rng.random()<.7 else rng.uniform(.5,1.2),rng.integers(1e6)))
    return out
_SC=None
def scan(u,z,tile=1.5):
    """실제 바위 스캔(Poly Haven rock_08, CC0) 높이. 평균 0, 표준편차 1"""
    global _SC
    if _SC is None:
        from PIL import Image
        a=np.asarray(Image.open(R+"/assets/rock/rock_08_disp_2k.jpg").convert("L").resize((1024,1024))).astype(float);_SC=np.clip((a-a.mean())/a.std(),-2.5,2.5)
    u,z=np.broadcast_arrays(u,z);i=(np.asarray(z)/tile*1024);j=(np.asarray(u)/tile*1024);i0=np.floor(i).astype(int);j0=np.floor(j).astype(int);a,b=i-i0,j-j0;m=1023
    return _SC[i0&m,j0&m]*(1-a)*(1-b)+_SC[(i0+1)&m,j0&m]*a*(1-b)+_SC[i0&m,(j0+1)&m]*(1-a)*b+_SC[(i0+1)&m,(j0+1)&m]*a*b
def eat(x0,x,nn,cv,l,off,k=1.):
    """풍화와 파손면의 거칠기: 스캔 높이만큼 안으로 파낸다. 떨어져 나간 면은 더 거칠다"""
    if WR<=1:return x
    arc=np.r_[0,np.cumsum(np.hypot(*np.diff(x0,axis=0).T))];br=np.clip(np.hypot(*(x-x0).T)/.02-.3,0,1)
    pm=np.clip((ns(np.asarray(l*.8+off*3+arc*5.),11)-.60)/.08,0,1); cv=cv*(.10+.90*pm)
    a=scan(l+off,arc*1.9+off*.37,.62);b=scan(l*1.+off*1.7,arc*1.3,.33);d=k*(np.maximum(0,a+.2)*(.003+.007*cv+.022*br)+np.maximum(0,b)*(.002+.004*cv+.010*br));y=x-nn*d[:,None];y[:,1]=np.clip(y[:,1],x0[:,1].min(),x0[:,1].max());y[:,0]=np.minimum(y[:,0],x0[:,0]);return y   # 침식은 안쪽으로만
def chop(x,l,ch):
    zt,zb=x[:,1].max(),x[:,1].min()
    for l0,pv,n,d,k0,k1,sd in ch:
        t=l-l0;lim=d-abs(t)*(k0 if t<0 else k1)
        if lim<=-.02:continue
        lat=(x-pv)@np.array([-n[1],n[0]]);raw=(x-pv)@n;R_=.10+2.6*d;near=(raw<.02)&(np.abs(lat)<R_);f=np.where(near,raw+lim-np.abs(lat)*.30,0)*np.clip((R_-np.abs(lat))/(.3*R_),0,1)*1.
        f=np.where(f>.002,np.maximum(0,f+.010*(ns(lat*9+t*13,sd)-.5)+.020*(ns(lat*21-t*27,sd+4)-.5)+.014*(ns(lat*43+t*61,sd+7)-.5)),0);x=x-n*np.maximum(f,0)[:,None]
    if ch:x[:,1]=np.clip(x[:,1],zb,zt)
    return x
def dq(q,m=.03):
    if WR<=1:return q
    o=[q[0]]
    for a,b in zip(q,q[1:]):k=max(1,int(np.hypot(*(b-a))/m));o+=[a+(b-a)*i/k for i in range(1,k+1)]
    return np.array(o)
def sweep(g,q,u0,u1,dw,back,wear=1.,step=.055,gap=.0012):
    """단면 q[(돌출,z)]를 u0~u1 돌 한 장으로. dw=벽면 d, back=뒤쪽 두께"""
    q=dq(q);u0+=gap;u1-=gap;n=max(2,int((u1-u0)/(step if WR<=1 else .03)));c=.006*wear
    U=np.r_[u0,u0+c,np.linspace(u0,u1,n+1)[1:-1],u1-c,u1];sh=np.r_[c,0,np.zeros(n-1),0,c]
    nn,cv=pnorm(q);sd=rng.integers(1e6);nq=len(q);V_=[];ch=chunks(q,nn,cv,u1-u0,2.6*wear)
    for i,u in enumerate(U):
        chip=((.0010+.0045*WR)*fine(u+np.arange(nq)*.045,sd)+.05*rough(u+q[:,1]*1.4,sd+3))*wear*cv;chip=np.minimum(chip,.10)
        x_=q-nn*(sh[i]+chip)[:,None];x=eat(x_,chop(x_.copy(),u-u0,ch),nn,cv,u,sd%997*.13,wear)
        V_.append(np.r_[np.c_[np.full(nq,u),dw-x[:,0],x[:,1]],[[u,dw+back,q[-1,1]],[u,dw+back,q[0,1]]]])
    m=nq+2;F=[]
    for i in range(len(U)-1):
        for j in range(m):k=(j+1)%m;F.append((i*m+j,i*m+k,(i+1)*m+k,(i+1)*m+j))
    F+=[tuple(range(m)),tuple(range((len(U)-1)*m,len(U)*m))];g.add(np.concatenate(V_),F)
def run(g,q,u0,u1,dw,back,L=(1.7,2.9),cuts=None,wear=1.):
    c=[u0]
    if cuts is None:
        while u1-c[-1]>L[1]*1.25:c.append(c[-1]+rng.uniform(*L))
        c.append(u1)
    else:c=list(cuts)
    for a,b in zip(c,c[1:]):sweep(g,q,a,b,dw,back,wear)
def sqst(g,q,u,dc,dwall,wear=1.,nx=21):
    """기둥 중심 (u,dc)에서 돌출 p가 곧 반폭인 사각 덩어리(주두 판, 주초, 받침대)"""
    q=dq(q);nn,cv=pnorm(q);sd=rng.integers(1e6);nq=len(q);col=[];nx=nx if WR<=1 else 45;ch=chunks(q,nn,cv,2*q[:,0].max(),1.3*wear)
    pm=q[:,0].max();S=[(-1,"w")]
    par=[("l",x) for x in np.linspace(1,0,9)]+[("f",x) for x in np.linspace(-1,1,nx)[0:]]+[("r",x) for x in np.linspace(0,1,9)]
    V_=[]
    for i,(k,x) in enumerate(par):
        chip=np.minimum(((.0010+.004*WR)*fine(i*.09+np.arange(nq)*.05,sd)+.04*rough(i*.1+q[:,1]*1.4,sd+3))*wear*cv,.08+.09*(WR>1))
        corner=(k=="f" and abs(x)>.99);p=q[:,0]-chip-(.0015+.008*WR*rng.random() if corner else 0)*wear;z=q[:,1]-nn[:,1]*chip;l_=(x+1)*q[:,0].max() if k=="f" else (-(1-x)*.5 if k=="l" else 2*q[:,0].max()+(1-x)*.5);x_=np.c_[p,z];pq=eat(x_,chop(x_.copy(),np.clip(l_,0,2*q[:,0].max()),ch),nn,cv,l_,sd%997*.13,wear);p,z=pq.T
        if k=="f":uu=u+x*p;dd=dc-p
        else:sg=-1 if k=="l" else 1;uu=u+sg*p;dd=(dc-p)*(1-x)+dwall*x
        V_.append(np.c_[uu,dd,z])
    m=len(par);v=np.stack(V_,1).reshape(-1,3);F=[]
    for r in range(nq-1):
        for i in range(m-1):F.append((r*m+i,r*m+i+1,(r+1)*m+i+1,(r+1)*m+i))
    F+=[tuple(range(m)),tuple(range((nq-1)*m,nq*m))[::-1]];g.add(v,F)
def lathe(g,q,u,dc,a0=-10,a1=190,seg=44,wear=1.,close=False,er=0.,es=None):
    """q[(반지름,z)] 회전체의 앞쪽. 각 0..180도가 앞(-d)"""
    q=dq(q,.06 if not er else .035);seg=seg if WR<=1 else 72;A=np.radians(np.linspace(a0,a1,seg+1));nq=len(q);nn,cv=pnorm(q);sd=rng.integers(1e6);V_=[];R_=q[:,0].max();ch=chunks(q,nn,cv,R_*math.pi,(1.1 if er else .5)*wear)
    if er:cv=cv.copy();k_=.12 if rng.random()<.8 else .8;cv[:3]*=k_;cv[-3:]*=k_   # 유적의 드럼 이음은 대부분 닳아 이어져 보인다
    for a in A:
        chip=np.minimum(((.0008+.003*WR)*fine(a*.5+np.arange(nq)*.045,sd)+.03*rough(a*.5+q[:,1]*1.4,sd+2))*wear*cv,.06);r=q[:,0]-chip
        if er:
          sd_=es if es is not None else sd;z_=q[:,1];x_=a*R_;b_=n2(x_,z_,1.9,sd_+21);r=r-er*(.007*np.clip((b_-.54)/.10,0,1)*(.4+n2(x_,z_,14,sd_+26))+.003*n2(x_,z_,24,sd_+41))   # 기둥은 곧은 윤곽을 지키고 모서리에서만 깨진다
        x_0=np.c_[r,q[:,1]-nn[:,1]*chip];r,z_=eat(x_0,chop(x_0.copy(),a*R_,ch),nn,cv,a*R_,(es if es is not None else sd)%997*.13,wear*(.8 if er else 1.)).T;V_.append(np.c_[u+r*np.cos(a),dc-r*np.sin(a),z_])
    m=nq;F=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(seg) for j in range(m-1)]
    F+=[tuple(i*m for i in range(seg+1)),tuple(i*m+m-1 for i in range(seg+1))];g.add(np.concatenate(V_),F)
def shaft(g,u,dc,z0,z1,rt,rb=30,H=None):
    """배흘림 원주를 드럼으로 나눈다"""
    z=z0;hs=[]
    while z1-z>1.5:h=rng.uniform(.62,1.25);hs.append((z,z+h));z+=h
    hs.append((z,z1))
    def r(z):x=(z-z0)/(z1-z0);return (rb-(rb-rt)*max(0,(x-.25)/.75)**1.6)*P
    e0=rng.choice([.5,.9,1.6]);e1=int(rng.integers(1e6))
    for a,b in hs:
        g0=.0012;c=.0008+.0012*rng.random()+(.003*WR if WR<=1 else .0016)*rng.random();zz=np.r_[b-g0,b-g0-c,np.linspace(b-.05,a+.05,5),a+g0+c,a+g0];rr=np.array([r(x) for x in zz]);rr[[0,-1]]-=c
        if WR>1:du,dd_=np.clip(rng.normal(0,.010,2),-.022,.022);rr=rr*(1-abs(rng.normal(0,.016)))-.004   # 드럼마다 1~3 cm 어긋난다(추정)
        else:du=dd_=0.
        lathe(g,np.c_[rr,zz],u+du,dc+dd_,wear=.8,er=e0*rng.uniform(.6,2.2) if WR>1 else 0.,es=e1+int(z0*0+a*977) if WR>1 else e1)
# ---------- 주두
def ribbon(g,C,W,T):
    """중심선 C(Nx3), 폭벡터 W(Nx3), 두께벡터 T(Nx3)로 띠 덩어리"""
    N=len(C);m=9;x=np.linspace(-1,1,m);V_=[]
    for c,w_,t_ in zip(C,W,T):
        for q in x:V_.append(c+w_*q+t_*(.55-.55*q*q))
        for q in x[::-1]:V_.append(c+w_*q*.97-t_*(.45+.3*(1-q*q)))
    k=2*m;F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(N-1) for j in range(k)]+[tuple(range(k)),tuple(range((N-1)*k,N*k))];g.add(np.array(V_),F,SID)
SID=.5
def frame(u,dc,ang):
    a=math.radians(ang);out=np.array([math.sin(a),-math.cos(a),0]);tan=np.array([math.cos(a),math.sin(a),0]);return np.array([u,dc,0]),out,tan
def sheet(g,F_,na,nt,tk):
    """F_(a,t)->점. 두께 tk(t)의 얇은 판을 앞뒤 면으로 닫는다. a=-1..1 폭, t=0..1 길이"""
    a=np.linspace(-1,1,na);t=np.linspace(0,1,nt);S_=np.array([[F_(x,y) for x in a] for y in t])
    da=np.gradient(S_,axis=1);dt=np.gradient(S_,axis=0);n_=np.cross(da,dt);n_/=np.maximum(np.linalg.norm(n_,axis=2),1e-9)[:,:,None]
    h=np.array([tk(y) for y in t])[:,None]*(1-.55*np.abs(a)[None]**10);fr=(S_+n_*h[:,:,None]*.5).reshape(-1,3);bk=(S_-n_*h[:,:,None]*.5).reshape(-1,3);k=na*nt
    F=[(r*na+c,r*na+c+1,(r+1)*na+c+1,(r+1)*na+c) for r in range(nt-1) for c in range(na-1)];F+=[tuple(k+x for x in q[::-1]) for q in F]
    rim=[c for c in range(na)]+[r*na+na-1 for r in range(1,nt)]+[(nt-1)*na+c for c in range(na-2,-1,-1)]+[r*na for r in range(nt-2,0,-1)]
    F+=[(rim[x],rim[(x+1)%len(rim)],k+rim[(x+1)%len(rim)],k+rim[x]) for x in range(len(rim))];g.add(np.r_[fr,bk],F,SID)
def leaf(g,o,out,tan,r0,r1,z0,z1,hw,curl):
    """민무늬 잎: 얇은 판이 종을 타고 올라가 밖으로 말려 처진다. 입술은 가운데가 길고 양옆이 짧다"""
    up=np.array([0,0,1.]);rc=curl*rng.uniform(.93,1.07);lean=rng.normal(0,.35)*P;H=z1-z0;e=rng.uniform(.17,.26)*np.pi
    q=np.linspace(0,1,40);r=r0+(r1-rc*2-r0)*q**2.5;z=z0+(H-rc*1.12)*q
    b=np.linspace(np.pi,-e,34)[1:];r=np.r_[r,r1-rc+rc*np.cos(b)];z=np.r_[z,z1-rc*1.12+rc*1.12*np.sin(b)]
    L=np.r_[0,np.cumsum(np.hypot(np.diff(r),np.diff(z)))];Lb=L[39];Lt=L[-1]
    def F_(a,t):
        l=t*(Lt-(Lt-Lb)*.50*abs(a)**2.6);x=min(l/Lb,1);y=max(0,(l-Lb)/(Lt-Lb))
        w=hw*(.86+.14*math.sin(x*np.pi/2))*(1+.05*y)*(1-.10*y*y);R_=np.interp(l,L,r);Z_=np.interp(l,L,z)
        cup=(3.1*P*x**.7*(1-y))*abs(a)**2.4-(2.6*P*y+.8*P*x)*a*a      # 몸은 양 가장자리가 들리고 입술은 둥글게 돌아간다
        return o+out*(R_+cup)+up*Z_+tan*(w*a+lean*x*x)
    sheet(g,F_,31,80,lambda t:(2.9-1.35*min(1,t/.6))*P)
def helix(g,o,ax,side,c,R0,turns,hw,z_start,x_start,root=None):
    """소용돌이 줄기. ax=평면 방향(수평), side=띠 폭 방향, c=(ax방향 위치, z)"""
    th=np.linspace(0,turns*2*np.pi,46);r=R0*np.exp(-.21*th);x=c[0]-r*np.sin(th*1)*-1*0-r*np.cos(th+np.pi/2)*-1;z=c[1]+r*np.sin(th+np.pi/2)
    x=c[0]+r*np.sin(th);z=c[1]+r*np.cos(th)
    q=np.linspace(0,1,11)[:-1];X=np.r_[x_start+(x[0]-x_start)*(q**1.7),x];Zz=np.r_[z_start+(z[0]-z_start)*np.sin(q*np.pi/2),z]
    C=o+np.outer(X,ax)+np.outer(Zz,[0,0,1])
    if root is not None:C[:10]+=np.outer((1-q)**1.6,root-C[0])   # 줄기 껍질의 V자 안에서 솟아 나온다
    dx,dz=np.gradient(X),np.gradient(Zz);l=np.maximum(np.hypot(dx,dz),1e-9)
    tk=np.r_[np.linspace(2.0,3.0,10),np.linspace(3.0,1.1,46)]*P
    T=(np.outer(-dz/l,ax)+np.outer(dx/l,[0,0,1]))*tk[:,None];ribbon(g,C,np.outer(np.full(len(X),hw),side),T)
def abacus(g,u,dc,dwall,ztop,h,mid,cor,cut=6):
    """오목한 네 변의 판. mid=변 가운데 돌출, cor=대각 모서리 돌출(중심축에서 수평 성분)"""
    prf=[(0,0),(-.0,-2.5*P),(-1.2*P,-2.5*P),(-1.4*P,-4*P),(-4.0*P,-h*.93),(-4.0*P,-h)]
    def outline(off):
        a=cor*P+off;m=mid*P+off;k=cut*P;x=np.linspace(-1,1,17);f=(m+(a-m)*np.abs(x)**2.1)
        front=np.c_[u+x*(a-k),dc-f];side=[(u+a-k*.0,dc-a+2*k),(u+m*.98+0*k,dwall)] ;sl=[(u-m*.98,dwall),(u-a,dc-a+2*k)]
        return np.array(sl+[tuple(q) for q in front]+side)
    v=[];n=None
    for off,dz in prf:
        q=outline(off);n=len(q);v.append(np.c_[q,np.full(n,ztop+dz)])
    F=[(r*n+i%n,r*n+i+1,(r+1)*n+i+1,(r+1)*n+i%n) for r in range(len(prf)-1) for i in range(-1,n-1)]+[tuple(range(n)),tuple(range((len(prf)-1)*n,len(prf)*n))[::-1]]
    g.add(np.concatenate(v),F,SID)
def ball(g,c,r,sq=(1,1,1)):
    a=np.linspace(0,np.pi,25);b=np.linspace(0,2*np.pi,48,endpoint=False);v=np.array([[c[0]+sq[0]*r*np.sin(x)*np.cos(y),c[1]+sq[1]*r*np.sin(x)*np.sin(y),c[2]+sq[2]*r*np.cos(x)] for x in a for y in b])
    g.add(v,[(i*48+j,i*48+(j+1)%48,(i+1)*48+(j+1)%48,(i+1)*48+j) for i in range(24) for j in range(48)],SID)
def carve(parts,name,voxel=.0038,smooth=1):
    """겹친 덩어리들을 하나의 돌로 합친다(복셀 재메시)"""
    v=np.concatenate(parts.v);me=bpy.data.meshes.new(name);me.from_pydata(v.tolist(),[],parts.f)
    import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.triangulate(b,faces=b.faces,ngon_method='EAR_CLIP');bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free()
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);m=o.modifiers.new("r","REMESH");m.mode="VOXEL";m.voxel_size=voxel;m.use_smooth_shade=True
    m=o.modifiers.new("s","SMOOTH");m.factor=.5;m.iterations=smooth
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m2=bpy.data.meshes.new_from_object(e);bpy.data.objects.remove(o)
    k=len(m2.vertices);x=np.empty(k*3,"f");m2.vertices.foreach_get("co",x);x=x.reshape(-1,3);nr=np.empty(k*3,"f");m2.vertices.foreach_get("normal",nr);nr=nr.reshape(-1,3)
    sd=rng.integers(1e6);w_=(ns(x[:,0]*31+x[:,2]*17,sd)+ns(x[:,1]*29-x[:,2]*23,sd+5)-1)*(.0010+.004*WR)
    if WR>.4:w_-=.030*WR*np.clip(ns(x[:,0]*7+x[:,1]*5,sd+9)*ns(x[:,2]*8+x[:,1]*3,sd+11)-.52,0,1)*2
    x=x+nr*w_[:,None];m2.vertices.foreach_set("co",x.ravel())
    a=m2.attributes.new("flat","FLOAT_VECTOR","POINT");a.data.foreach_set("vector",x.ravel());a=m2.attributes.new("sid","FLOAT","POINT");a.data.foreach_set("value",np.full(k,rng.random(),"f"))
    m2.materials.clear();m2.materials.append(MAT["trav"]);m2.shade_smooth();return m2
def place(me,e,name):
    """e 위치의 접선·법선 좌표계에 놓는다. 메시 좌표는 (u,d,z)"""
    from mathutils import Matrix
    p=bend(np.array([[e,0,0],[e+.01,0,0],[e,.01,0]]));t_=(p[1]-p[0]);t_/=np.linalg.norm(t_);q=p[2]-p[0];q/=np.linalg.norm(q)
    M_=Matrix(((t_[0],q[0],0,p[0,0]),(t_[1],q[1],0,p[0,1]),(0,0,1,0),(0,0,0,1)));o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.matrix_world=M_
def tongue(g,B0,side,hw,tk):
    """줄기 껍질: 곡선 B0을 따라가다 끝이 아래로 말리는 얇은 판"""
    d=B0[-1]-B0[-3];d/=np.linalg.norm(d);nn=np.cross(side,d);nn/=np.linalg.norm(nn);nn*=-1 if nn[2]>0 else 1;rc=1.8*P
    b=np.linspace(0,1.12*np.pi,20)[1:];cu=np.array([B0[-1]+nn*rc*(1-math.cos(x))+d*rc*math.sin(x) for x in b]);C=np.r_[B0,cu];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];Lb=L[len(B0)-1];Lt=L[-1]
    def F_(a,t):
        l=t*(Lt-(Lt-Lb)*.55*abs(a)**2.6);x=l/Lt;c=np.array([np.interp(l,L,C[:,k]) for k in range(3)])
        i=min(len(C)-2,int(np.searchsorted(L,l)));tg=C[min(i+1,len(C)-1)]-C[max(i-1,0)];tg/=np.linalg.norm(tg);m=np.cross(side,tg)
        return c+side*hw*(.62+.38*math.sin(min(1,x/.55)*np.pi/2))*(1-.30*max(0,(x-.55)/.45)**1.5)*a+m*np.sign(m[2]+1e-9)*(-1.7*P*(1-x))*a*a
    sheet(g,F_,23,56,lambda t:tk*(1.5-.75*min(1,t/.6)))
def disc(g,c_,ax,wd,R,w0,w1):
    A=np.linspace(0,2*np.pi,32,endpoint=False);v=[c_+ax*R*np.cos(b)+np.array([0,0,R*np.sin(b)])+wd*w_ for w_ in(w0,w1) for b in A]
    g.add(np.array(v),[(k,(k+1)%32,32+(k+1)%32,32+k) for k in range(32)]+[tuple(range(32)),tuple(range(32,64))],SID)
def corinth(g,C,u,dc,dwall,z0,pil):
    """잎 무늬가 없는 코린트식 주두. 폭과 위치는 Desgodetz 도판 X, XIII 그림에서 잰 값(파르티)"""
    global SID;SID=rng.random();H=C["h"]*P;ab=C["abacus"]*P;zt=z0+H;r=C["r"]*P;Zv=np.array([0,0,1.])
    bz=np.linspace(0,1,14)[::-1];rb=(C["r"]+(-7.+13.5*bz**4 if pil else -5.+12.*bz**4))*P;bell=np.c_[rb,z0+bz*(H-ab)]
    # 종: 닫힌 덩어리
    if pil:
        L_=[[(u-q_,dwall+.05),(u-q_,dc-q_+r),(u+q_,dc-q_+r),(u+q_,dwall+.05)] for q_ in rb]
    else:A=np.linspace(0,2*np.pi,48,endpoint=False);L_=[[(u+q_*np.cos(b),dc+q_*np.sin(b)) for b in A] for q_ in rb]
    n=len(L_[0]);k=len(L_);v=np.array([[x,y,z] for (l,z) in zip(L_,bell[:,1]) for x,y in l]);g.add(v,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]+[tuple(range(n)),tuple(range((k-1)*n,k*n))],SID)
    fr_=(np.array([0,-1.,0]),np.array([1.,0,0]))
    if pil:
        L1=[(np.array([u+x*P,dc,0]),*fr_,0) for x in(-13.7,13.7)]+[(np.array([u,dwall-5*P,0]),np.array([sg*1.,0,0]),np.array([0,1.,0]),0) for sg in(-1,1)]
        L2=[(np.array([u,dc,0]),*fr_,0)]+[(*frame(u,dc,sg*45),1) for sg in(-1,1)];hw1,hw2=12.4*P,12.0*P;f2=1.22
    else:
        L1=[(*frame(u,dc,a),0) for a in(-67.5,-22.5,22.5,67.5)];L2=[(*frame(u,dc,a),1) for a in(-90,-45,0,45,90)];hw1,hw2=10.7*P,10.3*P;f2=1.
    for o_,q,t_,_ in L1:leaf(g,o_,q,t_,r-1.4*P,C["row1_p"]*P,z0,z0+C["row1"]*P,hw1,3.5*P)
    for o_,q,t_,dg in L2:k_=f2 if dg and pil else 1;leaf(g,o_,q,t_,(r-3.8*P)*k_,(50.3 if dg and pil else 43.6 if not pil and abs(q[1])<.1 else C["row2_p"])*P,z0,z0+C["row2"]*P,hw2,3.7*P)
    zc=zt-ab-6.0*P;zi=zt-ab-6.9*P;zs=z0+(34 if pil else 30)*P
    for sg in(-1,1):
        a=sg*45;o_,q,t_=frame(u,dc,a);R=C["corner_p"]*P
        # 줄기: 둘째 줄 잎 사이에서 올라온다
        o3,q3,t3=frame(u,dc,sg*22.5) if not pil else (np.array([u+sg*14.5*P,dc,0]),*fr_)
        S=o3+q3*(r+1.9*P)+Zv*zs
        for h0,h1,ra in((-10.5 if pil else -7.5,2,1.9),(-2.6,-1.4,2.9),(-1.0,.2,2.9),(.6,1.8,2.9)):
            A=np.linspace(0,2*np.pi,20,endpoint=False);v=[S+(t3*np.cos(b)+q3*np.sin(b))*ra*P+Zv*h*P for h in(h0,h1) for b in A];g.add(np.array(v),[(k,(k+1)%20,20+(k+1)%20,20+k) for k in range(20)]+[tuple(range(20)),tuple(range(20,40))],SID)
        # 바깥·안쪽 소용돌이
        for off in(-2.5,2.5):helix(g,o_+t_*off*P,q,t_,(R-12*P,zc),6.0*P,1.7,2.2*P,zs+4*P,r+3*P,S+Zv*4*P+q3*1.*P)
        disc(g,o_+q*(R-12*P)+Zv*zc,q,t_,4.7*P,-3.6*P,3.6*P)
        o2=np.array([u,dc-(C["r"]+7.0)*P,0]);ax=np.array([-sg*1.,0,0]);yy=np.array([0,1.,0])
        helix(g,o2,ax,yy,(-5.6*P,zi),4.4*P,1.6,1.9*P,zs+4*P,-13.5*P,S+Zv*4*P+q3*1.*P);disc(g,o2+ax*-5.6*P+Zv*zi,ax,yy,3.4*P,-1.7*P,6*P)
        # 껍질: 줄기에서 갈라져 소용돌이를 받친다
        t=np.linspace(0,1,22)[:,None]
        def bz3(a,b,c,d):return a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
        S1=S+q3*.6*P+Zv*1.5*P;dn=lambda o_ut,k:(o_ut*(1-k)-Zv*k)/np.linalg.norm(o_ut*(1-k)-Zv*k)
        E=o_+q*(R-10.5*P)+Zv*(zc-6.0*P);o5=(q3+q)/np.linalg.norm(q3+q);tongue(g,bz3(S1,S1+Zv*11*P+q3*1.5*P,E+Zv*5.*P-(E-S)*[1,1,0]*.45+o5*2*P,E),dn(o5,.60),4.3*P,1.8*P)
        E=o2+ax*-6.6*P+Zv*(zi-4.6*P)+yy*-1.*P;tongue(g,bz3(S1,S1+Zv*10*P+q3*2*P,E+Zv*4*P+ax*-4.5*P,E),dn(-yy,.60),4.5*P,1.7*P)
    # 가운데 꽃대
    [ball(g,(u+x*P,dc-(C['r']+5.5)*P,zt-ab-h_*P),q_*P,(1,.9,1.25)) for x,h_,q_ in((0,9.5,1.3),(-1.9,12.6,1.5),(1.9,12.6,1.5),(0,14.4,1.7))]
    abacus(g,u,dc,dwall,zt,ab,34 if not pil else 36,C["corner_p"]*.72 if not pil else 45.5)
    ball(g,(u,dc-(C["boss_p"]-6.2)*P,zt-4.6*P),6.4*P,(1.,1.,.80))
def ionic(g,I,u,dc,dwall,ztop):
    global SID;SID=rng.random()
    sqst(g,prof(I["abacus"],ztop),u,dc,dwall,wear=.6)
    lathe(g,prof(I["echinus"],ztop-9*P),u,dc,wear=0)
    R=(I["scroll_bot"]-I["scroll_top"])/2*P;zc=ztop-I["scroll_top"]*P-R;front=dc-30.5*P
    for sg in(-1,1):
        uc=u+sg*(I["scroll_out"]*P-R)
        # 앞면: 나선 홈이 있는 원판
        nr,na=72,96;v=[];b_=.30
        for i in range(nr+1):
            q=i/nr
            for j in range(na):
                a=2*np.pi*j/na;rho=q*R;th=(a if sg>0 else np.pi-a)%(2*np.pi)
                # 나선 rim: rho=R*exp(-b*phi), phi=0은 위쪽
                ph=(th-np.pi/2)%(2*np.pi)
                if rho>1e-6:
                    x=(-math.log(max(rho/R,1e-6))/b_-ph)/(2*np.pi);fr=x-math.floor(x)
                else:fr=0
                ey=1/(1+math.exp((rho-2.7*P)/(.12*P)));rim=min(fr,1-fr);hgt=1.6*P*ey+(1-ey)*(.9*P*(math.exp(-(rim/.10)**2))-.55*P*math.sin(np.pi*fr)**2*min(1,rho/(5*P)))
                v.append((uc+rho*np.cos(a),front-hgt,zc+rho*np.sin(a)))
        F=[(i*na+j,i*na+(j+1)%na,(i+1)*na+(j+1)%na,(i+1)*na+j) for i in range(nr) for j in range(na)]
        k0=len(v)
        for x in np.linspace(0,1,9):   # 옆 두루마리(가운데가 잘록)
            rr=R*(1-.22*math.sin(np.pi*min(1,x*1.15)));dd=front+(dwall-front)*x
            v+=[(uc+rr*np.cos(2*np.pi*j/na),dd,zc+rr*np.sin(2*np.pi*j/na)) for j in range(na)]
        F+=[(k0-na+j,k0-na+(j+1)%na,k0+(j+1)%na,k0+j) for j in range(na)]+[(k0+i*na+j,k0+i*na+(j+1)%na,k0+(i+1)*na+(j+1)%na,k0+(i+1)*na+j) for i in range(8) for j in range(na)]
        g.add(np.array(v),F,SID)
    # 두 소용돌이를 잇는 오목한 띠
    zt=ztop-I["scroll_top"]*P;h=9.6*P;q=np.array([(0,0),(0,-1.2*P)]+[(-1.6*P*math.sin(np.pi*x),-1.2*P-(h-2.4*P)*x) for x in np.linspace(.05,.95,7)]+[(0,-h+1.2*P),(0,-h)])
    q=np.c_[q[:,0]+(dwall-front),q[:,1]+zt];hw=I["scroll_out"]*P-R;sweep(g,q,u-hw,u+hw,dwall,-.1,wear=0,step=.05)
# ===================== 벽체
bpy.ops.wm.read_factory_settings(use_empty=True);MAT={}
for n in("trav","trav_floor","bronze","wood","stucco"):MAT[n]=bpy.data.materials.new(n)
SB=O["wall_setback_m"];AW=V["arch_w"];ZL=[0,Z["cor1"],Z["cor2"],Z["cor3"]];BZ=[0,Z["L2_base"],Z["L3_base"]];CZ=[Z["L1_cap"],Z["L2_cap"],Z["L3_cap"]];AH=[V["arch_h1"],V["arch_h2"],V["arch_h3"]]
INNER=[2.653,2.612,2.59,2.58]
U0,U1=edge[K0],edge[K1+1]
def courses(z0,z1,n0=.65):
    n=max(1,round((z1-z0)/n0));h=rng.uniform(.85,1.15,n);return np.r_[z0,z0+np.cumsum(h)/h.sum()*(z1-z0)]
def aw(k):return V["entrance_w"] if k%20==0 else AW
def wall(g,zs,holes,d0,dep,L=(1.0,1.9),layers=2,wear=1.,anchors=()):
    H=unary_union(holes) if holes else None;off=0
    for r,(a,b) in enumerate(zip(zs,zs[1:])):
        x=U0;c=[x]
        while U1-c[-1]>L[1]*1.2:c.append(c[-1]+rng.uniform(*L))
        c.append(U1)
        # 기둥 폭(2.3 m)에서는 한 켜씩 번갈아 통돌/두 돌
        for p,q in zip(c,c[1:]):
            s_=sbox(p,a,q,b);s_=s_.difference(H) if H else s_;stone(g,s_,d0,dep,layers=layers,wear=wear)
def pierwall(g,i):
    """아치 층: 기둥 켜 + 홍예석 + 홍예 위 벽"""
    d0=SB[i];dep=INNER[i]-d0;z0,z1=BZ[i],CZ[i];top=z0+AH[i]
    openH=[];vz=[];arcs=[];sp=top-AW/2;zs=np.r_[courses(z0,sp,.66),courses(sp,z1,.6)[1:]];zr=zs[zs>sp+.1]
    for k in range(K0,K1+1):
        c=(edge[k]+edge[k+1])/2;r=aw(k)/2;sp=top-r;n=O["masonry"]["voussoirs"];hb=(edge[k+1]-edge[k])/2-.02
        a=np.linspace(0,np.pi,61);op=Polygon([(c+r,z0-1),*[(c+r*np.cos(q),sp+r*np.sin(q)) for q in a],(c-r,z0-1)]);openH.append(op)
        lim=sbox(c-hb,sp-.001,c+hb,z1)
        for j in range(n):
            q0,q1=np.pi*j/n,np.pi*(j+1)/n;q=np.linspace(q0,q1,9);A0=max(np.sin(q0),np.sin(q1));side_=max(abs(np.cos(q0)),abs(np.cos(q1)))
            # 계단식 바깥 끝: 윗면은 켜 줄눈 높이에, 옆면은 세로로 끊는다
            mm=(q0+q1)/2;Lt=r+1.35;Zt=z1 if abs(j-(n-1)/2)<2.5 else zr[np.argmin(abs(zr-(sp+Lt*np.sin(mm))))];ct=abs(np.cos(mm));Xs=hb if ct<.16 else min(hb,max((Zt-sp)*ct/np.sin(mm),(r+.35)*ct) if np.sin(mm)>.35 else r+.95)
            w_=Polygon([(c+r*np.cos(x),sp+r*np.sin(x)) for x in q]+[(c+6*np.cos(x),sp+6*np.sin(x)) for x in (q1,q0)]).intersection(lim).intersection(sbox(c-Xs,sp-.01,c+Xs,max(Zt,sp+r*max(np.sin(q0),np.sin(q1))+.02)))
            vz.append(w_);stone(g,w_,d0,dep,layers=3,wear=.9)
        arcs.append((c,r,sp))
    for k,op in zip(range(K0,K1+1),openH):
        fill=sbox(edge[k],z0,edge[k+1],z1).difference(op.buffer(.012));stone(g,fill,d0+.03,dep-.06,wear=.01,gap=0)
    H=unary_union(openH+vz)
    for r_,(a,b) in enumerate(zip(zs,zs[1:])):
        cuts=[U0]
        for k in range(K0,K1+2):
            e=edge[k]
            if b<=sp+.01: # 기둥
                if r_%2:cuts+=[e+rng.uniform(-.75,-.35) if rng.random()<.5 else e+rng.uniform(.35,.75)]
            else:cuts+=[e+rng.uniform(-.5,.5)]
            if k<=K1:cuts+=[(edge[k]+edge[k+1])/2+rng.uniform(-.6,.6)]
        cuts=sorted(x for x in cuts if U0<=x<U1)+[U1];cuts=[cuts[0]]+[y for x,y in zip(cuts,cuts[1:]) if y-x>.05]
        for p,q in zip(cuts,cuts[1:]):stone(g,sbox(p,a,q,b).difference(H),d0,dep,layers=3)
    return arcs
IMP=[(3.5,15.6,15.6,"f"),(5.3,15,9,"y"),(1.1,8.6,8.6,"f"),(2.5,8,8,"f"),(2.9,4.6,1.6,"o"),(1.3,1.1,1.1,"f"),(9.6,.35,.35,"f"),(2.9,2.6,2.6,"t"),(2,1,.4,"h")]
PIL_W=.88;PIL_D=.12;BKP=.50   # 회랑 벽기둥 폭(Desgodetz 2 pi 8.5 po: B), 돌출(0.11~0.13 m: C), 회랑 쪽 받침 돌출 비율(추정)
class Mir:
    """d=D 면을 기준으로 앞뒤를 뒤집어 회랑 쪽을 보게 한다"""
    def __init__(s,g,D):s.g=g;s.D=D
    def add(s,v,f,*a,**k):v=np.array(v,float);v[:,1]=2*s.D-v[:,1];s.g.add(v,[tuple(x)[::-1] for x in f],*a,**k)
CENT=[(3,23,23,"f"),(6,22,16,"y"),(2,15.5,15.5,"f"),(10,10.5,10.5,"f"),(2,12.8,12.8,"f"),(8,10.4,10.4,"f"),(7.6,9.2,9.2,"f")]   # 회랑 엔타블레이처: 높이 0.57 m는 C, 단면은 추정
CCAP=[(4,7,7,"f"),(8,6,1.2,"o"),(2,2,2,"f"),(20,0,0,"f"),(3,2,2,"t"),(5.6,0,0,"f")]   # 벽기둥 머리: 높이 0.63 m는 C, 단면은 추정
def corridor(g,D,zf,zs_,wear=.8):
    """d=D 면(앞은 -d)의 벽기둥과 볼트 밑 엔타블레이처. zf=바닥, zs_=볼트 시작"""
    run(g,prof(CENT,zs_),U0,U1,D,.10,L=(1.7,2.9),wear=wear);zc=zs_-T_(CENT);zb=zc-T_(CCAP);w2=PIL_W/2;q=prof(CCAP,zc);q[:,0]+=w2
    for k in range(K0,K1+2):
        e=edge[k];sqst(g,q,e,D-PIL_D+w2,D+.02,wear=wear)
        z_=courses(zf,zb,.8)
        for a,b in zip(z_,z_[1:]):stone(g,sbox(e-w2,a,e+w2,b),D-PIL_D,PIL_D+.03,wear=wear)
def impost(g,i,k,ztop):
    """기둥 둘레(앞면과 아치 안쪽 옆면)를 도는 홍예 받침. 반기둥 옆에서 끝난다"""
    H=O[f"O{i+1}"]["impost"];sc=H/26.25;q=prof([(h*sc,a,b,f) for h,a,b,f in IMP],ztop);d0=SB[i];e=edge[k];l=e-((edge[k]-(edge[k-1]+edge[k])/2)-aw(k-1)/2);r=e+(((edge[k]+edge[k+1])/2-edge[k])-aw(k)/2)
    nn,cv=pnorm(q);nq=len(q);sd=rng.integers(1e6);PA=[]
    n=12
    for x in np.linspace(0,1,n):PA.append((l,INNER[i]*(1-x)+d0*x,-1,0 if x<1 else 1))
    for x in np.linspace(0,1,26):PA.append((l+(r-l)*x,d0,-1 if x==0 else(1 if x==1 else 0),1))
    for x in np.linspace(0,1,n):PA.append((r,d0*(1-x)+INNER[i]*x,1,1 if x==0 else 0))
    PA=[p for j,p in enumerate(PA) if j not in(n-1,n+26)]
    PA[0]=(l,INNER[i],-1,-BKP);PA[-1]=(r,INNER[i],1,-BKP)
    if i<2:   # 1·2층: 회랑 쪽 벽기둥 옆구리에서 끝난다(Desgodetz 도판 II, Taylor-Cresy 도판 CXXIII: B)
        PA=[(l+(e-PIL_W/2+.02-l)*x,INNER[i],0,-BKP) for x in np.linspace(1,0,6)[:-1]]+PA+[(r+(e+PIL_W/2-.02-r)*x,INNER[i],0,-BKP) for x in np.linspace(0,1,6)[1:]]
    else:PA+=[(r+(l-r)*x,INNER[i],0,-BKP) for x in np.linspace(0,1,14)[1:-1]]   # 3층: 벽기둥 없이 이어진다(Desgodetz 도판 II, III: C)
    band(g,q,PA,i>=2,wear=1.)
def band(g,q,PA,closed,wear=1.):
    """단면 q를 평면 경로 PA[(u,d,돌출u,돌출d)]를 따라 두른다"""
    nn,cv=pnorm(q);sd=rng.integers(1e6)
    nq=len(q)
    V_=[]
    for j,(u,d,ou,od) in enumerate(PA):
        chip=np.minimum(((.0010+.004*WR)*fine(j*.1+np.arange(nq)*.05,sd)+.13*rough(j*.11+q[:,1]*1.4,sd+3))*cv,.08);p=q[:,0]-chip
        V_.append(np.c_[u+ou*p,d-od*p,q[:,1]])
    nq=len(q);m=nq;nP=len(PA);nA=nP if closed else nP-1;F=[(a*m+b,a*m+b+1,(a+1)%nP*m+b+1,(a+1)%nP*m+b) for a in range(nA) for b in range(m-1)]
    V_.append(np.array([[u-ou*.04,d+od*.04,q[0,1]] for u,d,ou,od in PA]));V_.append(np.array([[u-ou*.04,d+od*.04,q[-1,1]] for u,d,ou,od in PA]));t=nP*m
    for a in range(nA):b=(a+1)%nP;F+=[(a*m,b*m,t+b,t+a),(a*m+m-1,t+nP+a,t+nP+b,b*m+m-1)]
    g.add(np.concatenate(V_),F)
ARCV=[(6.58,1.0,1.0),(12.75,1.9,1.9),(2.6,2.4,3.0),(2.9,3.2,4.0),(4.0,4.4,4.4)]
def archiv(g,i,c,r,sp):
    """홍예 띠. 홍예석 11장에 맞춰 이음새를 둔다"""
    W=O[f"O{i+1}"]["archivolt_w"]*P;sc=W/(sum(a[0] for a in ARCV)*P);q=[(0,-.02)];x=0
    for w_,a,b in ARCV:q+=[(x,a*P),(x+w_*P*sc,b*P)];x+=w_*P*sc
    q+=[(x,-.02)];q=np.array(q);n=O["masonry"]["voussoirs"];m=len(q)
    for j in range(n):
        ga=.0014/r;A=np.linspace(np.pi*j/n+ga,np.pi*(j+1)/n-ga,14);sd=rng.integers(1e6);V_=[]
        for a in A:
            ch=(.0008+.003*WR)*fine(a*r+np.arange(m)*.05,sd)+.09*rough(a*r+np.arange(m)*.04,sd+3);ch[[0,-1]]=0
            V_.append(np.c_[c+(r+q[:,0])*np.cos(a),SB[i]-q[:,1]+ch,sp+(r+q[:,0])*np.sin(a)])
        g.add(np.concatenate(V_),[(a*m+b,a*m+b+1,(a+1)*m+b+1,(a+1)*m+b) for a in range(13) for b in range(m-1)]+[tuple(range(m)),tuple(range(13*m,14*m))])
T_=lambda rows:sum(x[0] for x in rows)*P
for i in range(3):
    o=O[f"O{i+1}"];d0=SB[i];cp=O["col_proj"][i];dc=d0-(cp-30)*P;z0,z1=BZ[i],CZ[i]
    g=G(f"wall_L{i+1}","trav");arcs=pierwall(g,i);g.done()
    g=G(f"mould_L{i+1}","trav")
    for c,r,sp in arcs:archiv(g,i,c,r,sp)
    for k in range(K0,K1+2):impost(g,i,k,z0+AH[i]-AW/2)
    if i and WR<=1:   # 유적 사진에는 난간벽이 남아 있지 않다. 2·3층 아치의 난간벽(윗면 1.0 m: C, 두께와 갓돌: 추정). 앞면은 벽면에서 0.90 m 안쪽
        zf=Z["floor2"] if i==1 else Z["floor3"];gp=G(f"parapet_L{i+1}","trav");CO=[(2,4,4,"f"),(6,3.6,3.6,"f"),(2.2,2.6,.6,"o")]
        for k in range(K0,K1+1):
            c_=(edge[k]+edge[k+1])/2;h_=aw(k)/2-.004;zt=zf+V["parapet"];zm=zt-T_(CO);cs=np.r_[c_-h_,c_+rng.uniform(-.7,.7),c_+h_]
            for a,b in zip(cs,cs[1:]):stone(gp,sbox(a,min(zf,z0)-.02,b,zm),d0+.90,.60,wear=.8)
            run(gp,prof(CO,zt),c_-h_,c_+h_,d0+.90,.62,L=(1.6,2.6),wear=.8)
        gp.done()
    if i<2:
        wv=(V["amb1"]+.20)/2;zsp=V["vaults"]["L1_outer"][1]-wv if i==0 else V["vaults"]["L2_outer_crown"]-wv;zf=0. if i==0 else Z["floor2"];print("볼트 시작",round(zsp,2),"바닥",zf)
        gc=G(f"corridor_out_L{i+1}","trav");corridor(Mir(gc,INNER[i]),INNER[i],zf,zsp);gc.done()
        D2=V["pier_d"]+V["amb1"];gc=G(f"corridor_in_L{i+1}","stucco");corridor(gc,D2,zf,zsp);sp_=zf+.02+AH[i]-.3-AW*.95/2
        H_=O[f"O{i+1}"]["impost"];sc_=H_/26.25;q_=prof([(h*sc_,a,b,f) for h,a,b,f in IMP],sp_)
        for k in range(K0,K1+2):
            for sg in(-1,1):   # 안쪽 기둥 줄의 받침: 벽기둥 옆에서 시작해 아치 안쪽으로 돈다
                if not 0<=k+min(sg,0)<NB:continue
                c_=(edge[k]+edge[k+sg])/2;ua=c_-sg*AW*.95/2;u0_=edge[k]+sg*(PIL_W/2-.02);t_=V["wall2_t"]
                PA=[(u0_+(ua-u0_)*x,D2,0,BKP) for x in np.linspace(0,1,6)[:-1]]+[(ua,D2,sg*BKP,BKP)]+[(ua,D2+t_*x,sg*BKP,0) for x in np.linspace(0,1,8)[1:]];band(gc,q_,PA,False)
        gc.done()
    if i:   # 받침대 구역
        zb=ZL[i];gw=G(f"dado_L{i+1}","trav");wall(gw,courses(zb,z0,.7),[],d0,INNER[i]-d0,L=(1.6,2.9),layers=1);gw.done()
        dp=o["ped_dado"][1];pc=prof(o["ped_cornice"],z0,dp);hb=sum(x[0] for x in o["ped_base"])*P;pb=prof(o["ped_base"],zb+hb,dp)
        run(g,pc-np.array([0,.003]),U0,U1,d0,.1);run(g,pb,U0,U1,d0,.1)   # 윗면을 3 mm 낮춰 벽돌·받침대 윗면과 겹치지 않게 한다
    g.done();g=G(f"columns_L{i+1}","trav")
    for k in range(K0,K1+2):
        e=edge[k]
        if i:
            hc=T_(o["ped_cornice"]);hb=T_(o["ped_base"]);dp=o["ped_dado"][1];sqst(g,prof(o["ped_cornice"],z0),e,dc,d0)
            zd=np.linspace(z0-hc,zb+hb,2+0)
            for a,b in((z0-hc,(z0-hc+zb+hb)/2),((z0-hc+zb+hb)/2,zb+hb)):sqst(g,np.array([((dp-.35)*P,a-.0012),(dp*P,a-.007),(dp*P,b+.007),((dp-.35)*P,b+.0012)]),e,dc,d0)
            sqst(g,prof(o["ped_base"],zb+hb),e,dc,d0)
        B=o["base"];zz=z0+T_(B);sqst(g,prof([B[-1]],z0+B[-1][0]*P),e,dc,d0);lathe(g,prof(B[:-1],zz),e,dc,seg=52)
        if i==0:
            hs=T_(o["capital"]);sq=o["capital"][:3];rd=o["capital"][3:]+o["astragal"];sqst(g,prof(sq,z1),e,dc,d0);lathe(g,prof(rd,z1-T_(sq)),e,dc,seg=52);zt=z1-T_(sq)-T_(rd)
        elif i==1:zt=z1-(9+9.42+4.25+1.33)*P+.002
        else:zt=z1-(o["corinth"]["h"]+T_(o["astragal"])/P)*P
        shaft(g,e,dc,zz,zt,O["col_top_r"][i])
    g.done();g=G(f"capitals_L{i+1}","trav")
    for k in range(K0,K1+2):
        if i==1:ionic(g,o["ionic"],edge[k],dc,d0,z1)
        if i==2:
            if k<K0+2:g2_=G("t","trav");corinth(g2_,o["corinth"],0,dc,d0+.05,z1-o["corinth"]["h"]*P,False);CAP3=[] if k==K0 else CAP3;CAP3.append(carve(g2_,f"cap3_{k}"))
            lathe(g,prof(o["astragal"],z1-o["corinth"]["h"]*P),edge[k],dc)
    if i==2:
        for k in range(K0,K1+2):place(CAP3[k%2],edge[k],f"capital_L3_{k}")
    g.done(50);g=G(f"entab_L{i+1}","trav");zt=ZL[i+1]
    off=-(cp-30)
    h=(ZL[i+1]-z1)/(T_(o["cornice"])+T_(o["frieze"])+T_(o["architrave"]))   # 표 합과 층 높이의 반올림 차 보정
    def pr(n,z):q=prof(o[n],z,off);q[:,1]=z-(z-q[:,1])*h;return q
    zf=zt-T_(o["cornice"])*h;za=zf-T_(o["frieze"])*h
    cuts=sorted([U0,U1]+[edge[k]+rng.uniform(-.12,.12) for k in range(K0+1,K1+1)]+[(edge[k]+edge[k+1])/2+rng.uniform(-.5,.5) for k in range(K0,K1+1)])
    run(g,pr("architrave",za),U0,U1,d0,INNER[i]-d0,cuts=cuts);run(g,pr("frieze",zf),U0,U1,d0,INNER[i]-d0,L=(1.6,2.8));run(g,pr("cornice",zt),U0,U1,d0,INNER[i]-d0,L=(1.7,2.9))
    if "modillion" in o:
        md=o["modillion"];zm=zt-T_(o["cornice"][:4])*h;n=round((U1-U0)/((md["w"]+md["gap"])*P));st=(U1-U0)/n
        for j in range(n):
            u=U0+(j+.5)*st;hw=md["w"]/2*P;dp_=(md["proj"]+(-off))*P;q=np.array([(dp_+1.6*P,zm+.002),(dp_+1.6*P,zm-1.2*P),(dp_+.4*P,zm-3*P),(dp_,zm-3.2*P),(dp_,zm-md["h"]*P)])
            sweep(g,q[:4],u-hw-1.6*P,u+hw+1.6*P,d0,0,wear=.4,step=.05);sweep(g,q[3:],u-hw,u+hw,d0,0,wear=.6,step=.05)
            b_=np.linspace(0,2*np.pi,24,endpoint=False);rr_=5.6*P;um=u+st/2;dm=d0-(54+(-off))*P;zz_=zm+.004;v=[(um+x*rr_*np.cos(a),dm+x*rr_*np.sin(a),zz_-h_) for x,h_ in((1,0),(1,.012),(.7,.022),(0.01,.026)) for a in b_];g.add(np.array(v),[(i_*24+j_,i_*24+(j_+1)%24,(i_+1)*24+(j_+1)%24,(i_+1)*24+j_) for i_ in range(3) for j_ in range(24)]+[tuple(range(72,96))])
    g.done()
# ----- 4층
o=O["O4"];d0=SB[3];z0,zl,z1,zt=ZL[3],Z["L4_ledge"],Z["L4_cap"],Z["cor4"];dep=V["wall4_t"];dc=d0+20*P;W=o["window"];ws=o["window_small_m"]
g=G("wall_L4","trav");big=[];reb=[];zw=zl+W["rebate_bottom_above_ledge"]*P;rb=W["rebate"]*P
for k in range(K0,K1+1):
    c=(edge[k]+edge[k+1])/2
    if k%2:hw=W["w"]*P/2;big.append(sbox(c-hw,zw+rb,c+hw,zw+rb+W["h"]*P));reb.append(sbox(c-hw-rb,zw,c+hw+rb,zw+2*rb+W["h"]*P))
    else:big.append(sbox(c-ws["w"]/2,z0+ws["bottom_above_cor3"],c+ws["w"]/2,z0+ws["bottom_above_cor3"]+ws["h"]));reb.append(big[-1])
rd=W["rebate_d"]*P;zs=courses(z0,zt,.62);wall(g,zs,reb,d0,rd,layers=1);wall(g,zs,big,d0+rd,dep-rd,layers=2);g.done()
g=G("mould_L4","trav");pd=o["ped_dado"][1];run(g,prof(o["ped_cornice"],zl,pd),U0,U1,d0,.05);hb=T_(o["ped_base"]);run(g,prof(o["ped_base"],z0+hb,pd),U0,U1,d0,.05)
pit=lambda k:(edge[k+1]-edge[k])/3
for k in range(K0,K1+1):
    c=(edge[k]+edge[k+1])/2;st=pit(k);cb=o["corbel"];zc=zw+2*rb+W["h"]*P+cb["gap_above_window"]*P
    for j in(-1,0,1):
        u=c+j*st;a=np.linspace(0,1,13)[1:];H=cb["h"]*P;pp=cb["p"]*P;qx=np.r_[pp,pp,pp-(pp-.0)*(a**1.0*.5+.5*(.5-.5*np.cos(np.pi*a)))];qz=np.r_[zc+H,zc+H*.68,zc+H*.68-H*.68*a**.75]
        # 돛대 홈: 양 볼과 앞턱
        hw=cb["w"]/2*P;sl=cb["slot"]/2*P;sd=cb["slot_d"]*P;q=np.c_[qx,qz];lo=q.copy();lo[0,1]-=sd;sweep(g,lo,u-hw,u+hw,d0,.02,wear=.9,step=.07,gap=0)
        for s0,s1 in((u-hw,u-sl),(u+sl,u+hw)):sweep(g,np.array([(pp-.002,zc+H),(pp-.002,zc+H-sd-.01)]),s0,s1,d0,0,wear=.4,step=.07,gap=0)
        sweep(g,np.array([(pp-.002,zc+H),(pp-.002,zc+H-sd-.01)]),u-sl,u+sl,d0,-(cb["slot"]*P),wear=.4,step=.07,gap=0)
br=o["bracket"];sw=o["slot_w"]*P/2;hc=T_(o["cornice"]);za=zt-hc-o["frieze_h"]*P;k_=(zt-z1)/(hc+o["frieze_h"]*P+T_(o["architrave"]));zf=zt-hc*k_;za=zf-o["frieze_h"]*P*k_
pa=prof(o["architrave"],za,20);pa[:,1]=za-(za-pa[:,1])*k_;pc=prof(o["cornice"],zt,20);pc[:,1]=zt-(zt-pc[:,1])*k_
run(g,pc,U0,U1,d0,.6,L=(1.7,2.6))
for k in range(K0,K1+1):
    st=pit(k)
    for j in range(3):
        a=edge[k]+(j-.5)*st+sw+(0);b=edge[k]+(j+.5)*st-sw
        if a>U0-.9:sweep(g,pa,max(a,U0),b,d0,.05)
        u=edge[k]+j*st;w1=br["cap_w"]/2*P;w0=br["w"]/2*P;qt=prof(br["top"],zf,20);sweep(g,qt,u-w1,u+w1,d0,0,wear=.6,step=.07)
        x=np.linspace(0,1,16);zb_=qt[-1,1];sp_=np.array(br["s_p"])-20;qs=np.c_[(sp_[1]+(sp_[0]-sp_[1])*(.5+.5*np.cos(np.pi*x)))*P,zb_-(zb_-za)*(x*.9+.1*(.5-.5*np.cos(np.pi*x)))];sweep(g,qs,u-w0,u+w0,d0,0,wear=.6,step=.07)
g.done()
g=G("top_wall","trav");wall(g,np.array([zt,zt+.7,zt+o["top_wall"]*P]),[],d0,1.0,L=(1.4,2.4),layers=1);g.done()
g=G("pilasters_L4","trav");gc=G("capitals_L4","trav")
for k in range(K0,K1+2):
    e=edge[k];hc_=T_(o["ped_cornice"]);sqst(g,prof(o["ped_cornice"],zl),e,dc,d0)
    zz=np.linspace(zl-hc_,z0+hb,4)
    for a,b in zip(zz,zz[1:]):sqst(g,np.array([((pd-.35)*P,a-.0012),(pd*P,a-.007),(pd*P,b+.007),((pd-.35)*P,b+.0012)]),e,dc,d0)
    sqst(g,prof(o["ped_base"],z0+hb),e,dc,d0);zp=zl+o["plinth"][0]*P;sqst(g,np.array([(41.7*P,zp),(42*P,zp-.006),(42*P,zl)]),e,dc,d0)
    zb_=zp+T_(o["base"][1:]);sqst(g,prof(o["base"],zb_+o["base"][0][0]*P),e,dc,d0)
    zk=z1-o["corinth"]["h"]*P;sqst(g,prof(o["astragal"],zk),e,dc,d0);ztop=zk-T_(o["astragal"]);z=zb_+.01;cs=courses(z,ztop,.72)
    for a,b in zip(cs[1:],cs):sqst(g,np.array([(29.7*P,a-.0012),(30*P,a-.006),(30*P,b+.006),(29.7*P,b+.0012)]),e,dc,d0)
    if k<K0+2:g2_=G('t','trav');corinth(g2_,o['corinth'],0,dc,d0+.05,zk,True);CAP4=[] if k==K0 else CAP4;CAP4.append(carve(g2_,f'cap4_{k}'))
g.done()
for k in range(K0,K1+2):place(CAP4[k%2],edge[k],f'capital_L4_{k}')
# 방패(C등급, 배열 근거 S15·S1)와 돛대
g=G("shields","bronze");m=G("masts","wood")
for k in range(K0,K1+1):
    c=(edge[k]+edge[k+1])/2;st=pit(k)
    if k%2==0:
        R_=V["shield_d"]/2;zc_=zw+rb+W["h"]*P/2;pr=[(0,.15),(.10,.145),(.2,.11),(.22,.085),(.45,.10),(.66,.075),(.80,.05),(.82,.07),(.9,.075),(.96,.06),(1,.02),(1,0)];na=72;v=[(c+r*R_*np.cos(a),d0-h-.03,zc_+r*R_*np.sin(a)) for r,h in pr for a in np.linspace(0,2*np.pi,na,endpoint=False)]
        g.add(v,[(i*na+j,i*na+(j+1)%na,(i+1)*na+(j+1)%na,(i+1)*na+j) for i in range(len(pr)-1) for j in range(na)])
    for j in(-1,0,1):
        ln,th=V["mast"];u=c+j*st;r0=(th/2-.01)*rng.uniform(.88,1.);lx,ly=rng.normal(0,.012,2);wa=rng.uniform(0,6.28);kn_=rng.normal(0,.018,(14,22));zb=V["corbel_z"][1]-.09;zz=np.linspace(0,1,14);A=np.linspace(0,2*np.pi,22,endpoint=False);dm=d0-sw;v=[]
        for i_,x in enumerate(zz):rr=r0*(1-.28*x**1.4);v+=[(u+rr*(1+kn_[i_,k_])*np.cos(a)+.02*np.sin(4*x+wa)+lx*x*2,dm-rr*(1+kn_[i_,k_])*np.sin(a)-abs(ly)*x,zb+ln*x) for k_,a in enumerate(A)]
        m.add(v,[(i*22+j_,i*22+(j_+1)%22,(i+1)*22+(j_+1)%22,(i+1)*22+j_) for i in range(13) for j_ in range(22)]+[tuple(range(13*22,14*22))])
g.done();m.done()
# 바닥: 기단 두 단과 석회암 포장판
g=G("pavement","trav_floor");sh,so=V["stylobate"]
def slabs(d0,d1,z,rows,Ls,wear=1.):
    ds=np.linspace(d0,d1,rows+1);ds[1:-1]+=rng.uniform(-.24,.24,rows-1)*(d1-d0)/rows
    for a,b in zip(ds,ds[1:]):
        x=U0+rng.uniform(0,.8);c=[U0,x]
        while U1-c[-1]>Ls[1]:c.append(c[-1]+rng.uniform(*Ls))
        c.append(U1)
        for p,q in zip(c,c[1:]):stone(g,sbox(p,a,q,b),z+rng.normal(0,.002),.24,"floor",wear=wear,step=.05)
slabs(-1.8,2.65,0,3,(1.2,2.3));slabs(2.65,2.653+V['amb1']+.4,.006,4,(1.3,2.6));slabs(-2.15,-1.8,-sh,1,(1.2,2.4));slabs(-2.15-V["pavement"],-2.15,-2*sh,12,(1.1,3.2),.55);g.done()
import light_block;light_block.add(globals())   # 줄눈으로 새는 빛을 막는 얇은 판(검수 20 B)
print("삼각형",sum(sum(len(p.vertices)-2 for p in o_.data.polygons) for o_ in bpy.data.objects))
# 뒤쪽 회랑은 블록아웃에서 가져온다
KEEP=[n for n in os.environ.get("KEEP","").split(",") if n]
with bpy.data.libraries.load(R+"/build/blockout.blend") as (a,b):
    print("블록아웃 객체:",a.objects);b.objects=[n for n in a.objects if n.startswith(("wall2","wall3","vault","floor_0","floor_1","floor_2","floor_3","inner4","portico","cavea","ligneis"))]
for x in b.objects:
    bpy.context.scene.collection.objects.link(x)
    if x.name=="floor_0":x.location.z-=.02   # 기울인 포장판 사이로 비례 모형 바닥이 올라오지 않게 내린다
    elif x.type=="MESH":   # 바닥을 내린 만큼 벽 밑이 떠서 하늘이 비치지 않게, 벽 밑동을 바닥 아래로 늘인다
        for v in x.data.vertices:
            if abs(v.co.z)<.001:v.co.z=-.06
bpy.ops.wm.save_as_mainfile(filepath=R+"/build/"+os.environ.get("OUT","looktest")+".blend",compress=True)
print("모서리 돌",PE_[0])
