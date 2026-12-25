"""2단계 룩 테스트: 아레나 모래 바닥. python3 tools/build_arena.py <폭> <샘플> [close|wide] -> build/lt_sand_<이름>.png
배경 관중석은 1단계 블록아웃(초점 밖). 모래의 밟힌 굴곡, 대리석 판 나누기, 좌석 돌 길이, 계단의 단 수는 추정이며 사료 근거가 아니다(X)."""
import bpy,sys,math,os,json
import numpy as np
from mathutils import Vector
from scipy.ndimage import gaussian_filter,map_coordinates
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));W,S,WH=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
bpy.ops.wm.open_mainfile(filepath=R+"/build/"+"blockout.blend");sc=bpy.context.scene;Z0=-.593
for o in list(sc.objects):
    if o.name.startswith(("X_","tribunes","aisles","arena_floor","velarium","floor_gap","facade","half_col","pedestals","entab","wall2","wall3","vault")):bpy.data.objects.remove(o)
# 옛 단면(PODNEW=0)은 치수표가 바뀌어 더 쓸 수 없다
rng=np.random.default_rng(7);PODNEW=True;J_=json.load(open(R+"/reference/dimensions.json"));V={q["id"]:q["value"] for q in J_["items"]}
a0,b0=V["podium_face"][0]/2,V["podium_face"][1]/2
# ---------- 모래 높이: 아레나 전체가 같은 높이 지도를 쓴다. 가까운 판은 형상으로, 먼 곳은 범프로 넣고 판 가장자리에서 서서히 바꾼다
def fbm(n,sig,seed):return gaussian_filter(np.random.default_rng(seed).normal(size=(n,n)),sig,mode="wrap")*sig*3.545   # 표준편차 약 1
NT,PT=2048,6.5   # 되풀이되는 높이 지도 6.5 m, 3.2 mm 간격
def trampled():   # 밟혀 겹쳐 눌린 모래: 얕은 눌림을 차례로 찍는다. 발 모양은 없다(X, 연출)
    r_=np.random.default_rng(5);p=PT/NT;h=.004*fbm(NT,60,41)+.002*fbm(NT,18,42);w=48;b=np.arange(-w,w+1);A_,B_=np.meshgrid(b,b,indexing="ij");wob=fbm(NT,9,43)
    for _ in range(5200):
        i,j=r_.integers(0,NT,2);ra=r_.uniform(.035,.105)/p;rb=ra*r_.uniform(.55,1);t=r_.uniform(0,np.pi);c,s=np.cos(t),np.sin(t);I=np.ix_((i+b)%NT,(j+b)%NT);H_=h[I]
        d2=((A_*c+B_*s)/ra)**2+((-A_*s+B_*c)/rb)**2;d2=d2*(1+.16*wob[I]);dep=.055*rb*p*r_.uniform(.5,1.5)*1.6;base=H_[w-9:w+10,w-9:w+10].mean()
        H_=H_+.15*dep*np.exp(-((np.sqrt(d2)-1.12)/.16)**2);h[I]=np.minimum(H_,np.where(d2<1.6,base+dep*(d2-1),9))
    return h
TL=trampled();TL-=gaussian_filter(TL,150,mode="wrap");TL=gaussian_filter(TL,2.2,mode="wrap")*.75+gaussian_filter(TL,6,mode="wrap")*.25
TL*=.45+.55*np.clip(fbm(NT,130,44)*.8+.5,0,1);TL*=1.2;TL+=.0007*fbm(NT,1.6,45)+.0022*np.clip(fbm(NT,2.4,46)-2.1,0,1.2)
for _ in range(60):   # 마른 모래는 약 30도보다 가파르게 서지 못한다: 넘치는 만큼 흘려보낸다(검은 구멍처럼 보이던 턱을 없앤다)
    for ax in(0,1):
        d_=np.roll(TL,-1,ax)-TL;q=np.sign(d_)*np.clip(abs(d_)-.55*PT/NT,0,None)*.4;TL+=q-np.roll(q,1,ax)
LO=gaussian_filter(TL,26,mode="wrap");HI=TL-LO;print('모래 잔굴곡 표준편차 m',HI.std().round(4),HI.min().round(4),HI.max().round(4));HI=np.where(HI<0,.0085*np.tanh(HI/.0085),.011*np.tanh(HI/.011))
for _ in range(60):   # 가까운 판(형상)과 먼 바닥(범프)이 같은 지도를 쓰므로 경사 제한도 지도에서 한 번에 건다
    for ax in(0,1):d_=np.roll(HI,-1,ax)-HI;q=np.sign(d_)*np.clip(abs(d_)-.27*PT/NT,0,None)*.4;HI+=q-np.roll(q,1,ax)
LAY=((0.,PT,1.),(.65,PT*.71,.6))   # 방향과 크기가 다른 두 겹: 되풀이가 눈에 띄지 않게
def samp(M,x,y):
    z=0
    for a,P_,k in LAY:c,s=math.cos(a),math.sin(a);z=z+k*map_coordinates(M,[((s*x+c*y)/P_*NT-.5)%NT,((c*x-s*y)/P_*NT-.5)%NT],order=1,mode="grid-wrap")
    return z
st_=.05;gx=np.arange(-a0-1,a0+1,st_);gy=np.arange(-b0-1,b0+1,st_);GX,GY=np.meshgrid(gx,gy,indexing="ij")
def fb(sig,seed):return gaussian_filter(np.random.default_rng(seed).normal(size=GX.shape),sig,mode="wrap")*sig*3.545
F_=.020*fb(42,21)+.009*fb(12,22)+.0035*fb(4,23)
PH_=np.clip(.24+.17*fb(36,26)+.05*fb(9,27),.02,.58);dw=(1-np.sqrt((GX/a0)**2+(GY/b0)**2))*np.hypot(GX,GY);F_+=PH_*np.exp(-(np.clip(dw,0,9)/(.35+2.6*PH_))**1.35)   # 벽 밑에 밀려 쌓인 모래(X)
C=(-23.6,-3.0);n=int(os.environ.get("NSAND","1700"));L=13.0;px=L/n;g=np.linspace(-L/2,L/2,n);X,Y=np.meshgrid(g,g,indexing="ij")
ed=np.clip((L/2-np.maximum(abs(X),abs(Y)))/3.5,0,1);ed=ed*ed*(3-2*ed)
# 바닥은 갈퀴로 고른 면이고, 그 위로 사람이 다닌 길 세 줄기가 밟혀 거칠다. 길의 자리, 폭, 갈퀴 자국은 모두 X(연출)
def pline(Q):   # 카메라 자리에서 본 (앞으로 m, 오른쪽 m)을 부드러운 곡선으로
    Q=np.array(Q,float);t=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];u=np.arange(0,t[-1],.05);q=gaussian_filter(np.c_[np.interp(u,t,Q[:,0]),np.interp(u,t,Q[:,1])],(22,0),mode="nearest");return np.c_[-28.35+.771*q[:,0]+.637*q[:,1],-6.25+.637*q[:,0]-.771*q[:,1]]
PL=[pline(q) for q in(((-.5,-1.9),(3,-.8),(6,.3),(10,.5),(16,3),(26,6),(44,5)),((2.6,-6),(4.6,-2.2),(6.4,.6),(7.6,3.6),(9,8),(13,18)),((8.5,.4),(12,-2.2),(17,-8),(24,-17)))]
from scipy.spatial import cKDTree
KD=cKDTree(np.concatenate(PL))
def amp_(x,y):
    n1,n2,n3,n4=[map_coordinates(q,[np.clip((x-gx[0])/st_,0,len(gx)-1),np.clip((y-gy[0])/st_,0,len(gy)-1)],order=1) for q in AF]
    d=KD.query(np.c_[np.ravel(x),np.ravel(y)],distance_upper_bound=4.,workers=2)[0].reshape(np.shape(x));w=(1-np.sqrt((x/a0)**2+(y/b0)**2))*np.hypot(x,y)
    p=1/(1+np.exp((np.minimum(d,4.)-.50-.10*n2-.10*n4-.07*n3)/.15));return np.clip(.50+.18*n2+.10*n3+.55*p,.25,1.2)*np.clip(w/1.3,.35,1),p
def rake(x,y,p):   # 벽과 나란히 도는 갈퀴 자국: 골 간격 0.10 m, 깊이 수 mm, 군데군데 지워짐
    n1,n2,n3,n4=[map_coordinates(q,[np.clip((x-gx[0])/st_,0,len(gx)-1),np.clip((y-gy[0])/st_,0,len(gy)-1)],order=1) for q in AF]
    w=(1-np.sqrt((x/a0)**2+(y/b0)**2))*np.hypot(x,y);c=np.cos(2*np.pi*(w+.05*n2+.012*n3)/.10);return .0060*(c+.25*np.cos(2*np.pi*(w+.05*n2)/.40+1))*np.clip(.55+.55*n4+.30*n2,0,1)*np.clip(1-1.3*p,0,1)
AF=[fb(110,31),fb(44,32),fb(9,33),fb(20,34)]
def grid_z(F,x,y):return map_coordinates(F,[(x-gx[0])/st_,(y-gy[0])/st_],order=1)
A2,P2=amp_(GX,GY);F_=F_+samp(LO,GX,GY).reshape(GX.shape)*A2-.012*P2;A1,P1=amp_(X+C[0],Y+C[1]);H=map_coordinates(F_,[(X+C[0]-gx[0])/st_,(Y+C[1]-gy[0])/st_],order=3)+ed*(samp(HI,X+C[0],Y+C[1])*A1+rake(X+C[0],Y+C[1],P1))
def relax(M,d,lim,n):   # 세기를 키운 뒤에도 마른 모래의 쉬는 각과 해 높이(32도)보다 완만하게: 제 그늘이 진 검은 구덩이를 막는다
    for _ in range(n):
        for ax in(0,1):q=np.diff(M,axis=ax);q=np.sign(q)*np.clip(abs(q)-lim*d,0,None)*.4;a_=[slice(None)]*2;b_=a_[:];a_[ax]=slice(None,-1);b_[ax]=slice(1,None);M[tuple(a_)]+=q;M[tuple(b_)]-=q
    return M
H=H.astype("f");
PR=[];NEARW=9   # 6 m 안쪽에 남기는 줄 수(가로지르는 셋을 더해 열둘)
def prints(H):   # 길 위에 겹겹이 밟힌 얕은 발자국. 바닥을 실제로 눌러 고르게 만들고 둘레를 밀어 올린다. 나중 자국이 앞 자국을 지운다(X, 연출)
    r_=np.random.default_rng(77);nz_=gaussian_filter(r_.normal(size=(700,700)),.020/px)*(.020/px)*3.545;m=int(.27/px);cn=0;Q=[]
    for q in PL:
        t=np.gradient(q,axis=0);h=np.arctan2(t[:,1],t[:,0])
        for w_ in range(20):   # 한 사람이 한 번 지나간 줄: 보폭 0.62~0.76 m, 좌우 간격 약 0.16 m. 뒤의 셋은 길을 25~50도로 비스듬히 가로지른다
            off=np.clip(r_.normal(0,.36),-1.25,1.25);stp=r_.uniform(.62,.76);bk=r_.random()<.45;wob=r_.uniform(0,6.28);age=r_.uniform(.45,1.);cr=w_>16
            if cr:k0=int(r_.uniform(.08,.45)*len(q));an=r_.choice([-1,1])*r_.uniform(.45,.87);aa=np.arange(-2.6,2.6,stp)+r_.uniform(0,.3)
            else:aa=np.arange(r_.uniform(0,.7),len(q)*.05-.1,stp)
            for i,a in enumerate(aa):
                sd=1 if (i%2)^bk else -1
                if cr:ha=h[k0]+an;px_,py_=q[k0,0]+a*np.cos(ha),q[k0,1]+a*np.sin(ha);o=0.
                else:k=int(a/.05);ha=h[k];px_,py_=q[k];o=off+.13*np.sin(a*.8+wob)
                if not cr and w_>=NEARW and np.hypot(px_+28.35,py_+6.25)<6.+r_.normal(0,.5):continue   # 카메라 가까이는 줄을 줄여 자국이 낱개로 보이게 한다
                o+=sd*.08+r_.normal(0,.02);Q.append((r_.random()*.35+w_/20.,px_-o*np.sin(ha),py_+o*np.cos(ha),ha+(np.pi if bk else 0)-sd*(-1 if bk else 1)*.13+np.clip(r_.normal(0,.19),-.35,.35),age*r_.uniform(.75,1.1)))
    for _,cx,cy,a,ag in sorted(Q):
        i0,j0=int((cx-C[0]+L/2)/px),int((cy-C[1]+L/2)/px)
        if min(i0,j0)<m or max(i0,j0)>n-m-1:continue
        I=slice(i0-m,i0+m+1);J=slice(j0-m,j0+m+1);e_=ed[i0,j0]
        if e_<.05:continue
        dx,dy=X[I,J]+C[0]-cx,Y[I,J]+C[1]-cy;u=dx*np.cos(a)+dy*np.sin(a);v=-dx*np.sin(a)+dy*np.cos(a);o1,o2=r_.integers(0,700-2*m-1,2);nn=nz_[o1:o1+2*m+1,o2:o2+2*m+1]
        q=np.minimum(np.minimum(((u-.060)/.080)**2+(v/.049)**2,((u+.087)/.050)**2+(v/.037)**2),(u/.10)**2+(v/.030)**2)+.13*nn   # 신 바닥: 길이 약 0.28, 폭 약 0.10 m
        psi=r_.uniform(0,6.28);sd_e=.5+.5*np.cos(np.arctan2(v,u*.5)-psi)   # 한쪽 가장자리는 가파르게 서고 맞은쪽은 무너져 완만하다
        k=1/(1+np.exp((q-1.)/(.07+.22*(1-sd_e))));D=H[I,J];bs=float((D*(q<1.8)).sum()/max(1,(q<1.8).sum()));hl=1/(1+np.exp((u+.035)/.012));dep=(.0095+.0055*hl)*ag*e_   # 뒤꿈치가 앞꿈치보다 약 5 mm 깊다
        D+=k*.88*e_*(bs+.0016*nn-dep-D)+.0115*ag*e_*(.25+.35*sd_e)*np.exp(-((np.sqrt(np.maximum(q,0))-1.30)/.15)**2)*(1+.6*nn);cn+=1
    print("발자국",cn);PR.extend((q[1],q[2],q[3]) for q in Q);return H
H=prints(H);H=relax(H,px,.55,int(70*(n/1800)**2)+10);print("모래 최대 경사(가로, 세로)",[round(float(abs(np.diff(H,axis=k)).max()/px),2) for k in(0,1)]);
sd_=np.maximum(abs(GX-C[0]),abs(GY-C[1]))-L/2;F_=np.where(sd_<-.10,F_-.10,F_)
def grid_mesh(name,vx,q):
    me=bpy.data.meshes.new(name);me.vertices.add(len(vx));me.vertices.foreach_set("co",vx.astype("f").ravel());me.loops.add(q.size);me.loops.foreach_set("vertex_index",q.astype("i").ravel());me.polygons.add(len(q));me.polygons.foreach_set("loop_start",np.arange(0,q.size,4,dtype="i"));me.update(calc_edges=True);me.shade_smooth();sc.collection.objects.link(bpy.data.objects.new(name,me));return me
def quads(a,b):i=np.arange(a*b).reshape(a,b);return np.c_[i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel()]
me=grid_mesh("sand",np.c_[(X+C[0]).ravel(),(Y+C[1]).ravel(),(H+Z0).ravel()],quads(n,n))
ins=(GX/(a0+.6))**2+(GY/(b0+.6))**2<1.0
m2=grid_mesh("sand_far",np.c_[GX.ravel(),GY.ravel(),(F_+Z0).ravel()],quads(*GX.shape)[(ins[:-1,:-1]&ins[1:,1:]).ravel()])
for q_,v_ in((me,(1-ed).ravel()),(m2,np.ones(GX.size))):q_.attributes.new("far","FLOAT","POINT").data.foreach_set("value",v_.astype("f"))
for q_,x_,y_ in((me,X+C[0],Y+C[1]),(m2,GX,GY)):q_.attributes.new("wd","FLOAT","POINT").data.foreach_set("value",((1-np.sqrt((x_/a0)**2+(y_/b0)**2))*np.hypot(x_,y_)).ravel().astype("f"))
for q_,v_,w_ in((me,A1,P1),(m2,A2,P2)):q_.attributes.new("amp","FLOAT","POINT").data.foreach_set("value",v_.ravel().astype("f"));q_.attributes.new("path","FLOAT","POINT").data.foreach_set("value",w_.ravel().astype("f"))
del A1,P1,A2,P2
# 드문 잔돌: 크기가 고르지 않고 색은 모래와 비슷하다(X)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1);bpy.data.objects.remove(bpy.context.object)
ng=int(os.environ.get("NGRIT","170000"));r_=np.random.default_rng(5);d_=1.3*np.exp(r_.random(ng*2)*np.log(11.5/1.3));t_=r_.uniform(-.95,1.05,ng*2);qx_=-28.7+d_*np.cos(.690+t_)-C[0];qy_=-6.6+d_*np.sin(.690+t_)-C[1];
pr=np.array(PR);pr=pr[np.hypot(pr[:,0]+28.35,pr[:,1]+6.25)<9];np_=int(ng*.25);k=r_.integers(0,len(pr),np_);a,b=.125*(2*r_.random(np_)-1),.045*(2*r_.random(np_)-1);xa=pr[k,0]+a*np.cos(pr[k,2])-b*np.sin(pr[k,2])-C[0];ya=pr[k,1]+a*np.sin(pr[k,2])+b*np.cos(pr[k,2])-C[1]   # 자국 안에도 알갱이
qx_=np.r_[xa,qx_];qy_=np.r_[ya,qy_];d_=np.r_[np.hypot(xa+C[0]+28.35,ya+C[1]+6.25),d_];k=(np.maximum(abs(qx_),abs(qy_))<L/2-.6);qx_,qy_,d_=qx_[k][:ng],qy_[k][:ng],d_[k][:ng];ng=len(qx_)
rr=np.minimum(.00055*(r_.pareto(3.0,ng)+1)+.00022*d_*r_.uniform(.5,1.3,ng),.0065);O_=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],float);V_=O_[None]*r_.uniform(.6,1.25,(ng,6,1))+r_.normal(0,.16,(ng,6,3));V_[...,2]*=.75;a=r_.uniform(0,6.28,ng)[:,None];ca,sa=np.cos(a),np.sin(a)
V_=np.stack([V_[...,0]*ca-V_[...,1]*sa,V_[...,0]*sa+V_[...,1]*ca,V_[...,2]],-1)*rr[:,None,None];V_[...,0]+=(qx_+C[0])[:,None];V_[...,1]+=(qy_+C[1])[:,None];V_[...,2]+=(map_coordinates(H,[(qx_+L/2)/px*(n-1)/n,(qy_+L/2)/px*(n-1)/n],order=1)+Z0+rr*.25)[:,None]
T_=np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]);q=(T_[None]+6*np.arange(ng)[:,None,None]).reshape(-1,3);m3=bpy.data.meshes.new("grit");m3.vertices.add(ng*6);m3.vertices.foreach_set("co",V_.astype("f").ravel());m3.loops.add(q.size);m3.loops.foreach_set("vertex_index",q.astype("i").ravel());m3.polygons.add(len(q));m3.polygons.foreach_set("loop_start",np.arange(0,q.size,3,dtype="i"));m3.update(calc_edges=True)
gt=np.repeat(r_.normal(1.,.13,ng).clip(.62,1.35),6);m3.attributes.new("amp","FLOAT","POINT").data.foreach_set("value",np.zeros(ng*6,"f"));m3.attributes.new("gt","FLOAT","POINT").data.foreach_set("value",gt.astype("f"));del V_,q,gt,O_,rr;pv=pf=bv=bf=0
sc.collection.objects.link(bpy.data.objects.new("grit",m3))
# ---------- 재질 도구
T=K=geo=None
def begin(name):
    global T,K,geo
    m_=bpy.data.materials.new(name);m_.use_nodes=True;T=m_.node_tree;T.nodes.clear();K=T.links.new;geo=N_("NewGeometry");return m_
def N_(k,**kw):
    x=T.nodes.new("ShaderNode"+k);[setattr(x,a,b) for a,b in kw.items()];return x
def wire(q,s):
    if isinstance(q,(float,int,tuple)):s.default_value=q
    else:K(q,s)
def mx(f,a,b,mode="MIX"):
    x=N_("Mix",data_type="RGBA",blend_type=mode)
    for i,q in((0,f),(6,a),(7,b)):wire(q,x.inputs[i])
    return x.outputs[2]
def mt(op,a,b=0.):
    x=N_("Math",operation=op);wire(a,x.inputs[0]);wire(b,x.inputs[1]);return x.outputs[0]
def mapn(v,s,rot=0):
    p=N_("Mapping");p.inputs["Scale"].default_value=s if isinstance(s,tuple) else (s,)*3;p.inputs["Rotation"].default_value=(0,0,rot);K(v,p.inputs[0]);return p.outputs[0]
def nz(s,d=5,v=None):x=N_("TexNoise");x.inputs["Scale"].default_value=s;x.inputs["Detail"].default_value=d;K(v or geo.outputs["Position"],x.inputs["Vector"]);return x.outputs["Fac"]
def rp(x,a,b,c=0.,d=1.):
    y=N_("MapRange",interpolation_type="SMOOTHSTEP")
    for i,q in enumerate((a,b,c,d)):y.inputs[i+1].default_value=q
    K(x,y.inputs[0]);return y.outputs[0]
def img(im,v):t=N_("TexImage");t.image=im;K(v,t.inputs[0]);return t.outputs[0]
def load(p,cs="sRGB"):i=bpy.data.images.load(p,check_existing=True);i.colorspace_settings.name=cs;return i
def bump(h,d,nrm=None):
    b=N_("Bump");b.inputs["Distance"].default_value=d;wire(h,b.inputs["Height"])
    if nrm:K(nrm,b.inputs["Normal"])
    return b.outputs[0]
def finish(col,rough,nrm,spec=.5):
    b=N_("BsdfPrincipled");wire(rough,b.inputs["Roughness"]);b.inputs["Specular IOR Level"].default_value=spec;K(col,b.inputs["Base Color"]);K(nrm,b.inputs["Normal"]);o_=N_("OutputMaterial");K(b.outputs[0],o_.inputs[0])
# ---------- 모래 재질: 가까운 판과 먼 바닥이 같은 재질 하나를 쓴다
HA=.03;hi=bpy.data.images.new("sand_hi",NT,NT,float_buffer=True,is_data=True);b_=np.ones((NT,NT,4),"f");b_[...,:3]=(HI/HA+.5)[...,None];hi.pixels.foreach_set(b_.ravel());hi.pack()
MS=begin("sandpbr");P0=geo.outputs["Position"]
def stex(f,s,rot=0,cs="sRGB"):return img(load(f"{R}/assets/sand/{f}_2k.jpg",cs),mapn(P0,s,rot))
k_=rp(nz(.45),.35,.65);sc_=mx(k_,stex("sand_03_diff",.5),stex("sand_03_diff",.37,.7));bw=N_("RGBToBW");K(sc_,bw.inputs[0])
# 스캔의 밝기 변화만 쓰고 바탕색은 따로 정한다(모래색은 자료 없음, X)
mean=N_("Mix",data_type="FLOAT");K(k_,mean.inputs[0]);mean.inputs[2].default_value,mean.inputs[3].default_value=.127,.127
rel=mt("DIVIDE",bw.outputs[0],mean.outputs[0]);col=mx(rp(rel,.35,1.65),(.415,.318,.213,1),(.570,.447,.307,1))
col=mx(rp(nz(.22,4),.35,.68),col,(.90,.87,.83,1),"MULTIPLY");col=mx(rp(nz(.75,2),.38,.70),col,(.955,.945,.925,1),"MULTIPLY")
h1=None
for a,P_,w_ in LAY:
    t_=mt("MULTIPLY",mt("SUBTRACT",img(hi,mapn(P0,1/P_,a)),.5),w_*HA);h1=t_ if h1 is None else mt("ADD",h1,t_)
h1=mt("MULTIPLY",h1,N_("Attribute",attribute_name="amp").outputs["Fac"]);pa=N_("Attribute",attribute_name="path").outputs["Fac"];wd=N_("Attribute",attribute_name="wd").outputs["Fac"];col=mx(rp(pa,.1,.9),mx(1.,col,(1.045,1.045,1.045,1),"MULTIPLY"),mx(1.,col,(.875,.860,.835,1),"MULTIPLY"))
ln=mt("SINE",mt("MULTIPLY",mt("ADD",wd,mt("MULTIPLY",nz(.35,2),.8)),2*math.pi/2.6));col=mx(mt("MULTIPLY",rp(ln,-.35,.35),rp(wd,11.,6.)),mx(1.,col,(1.02,1.02,1.02,1),"MULTIPLY"),mx(1.,col,(.89,.88,.862,1),"MULTIPLY"))   # 밟혀 뒤집힌 길은 조금 어둡고, 벽 가까이는 갈퀴를 끈 줄(폭 1.3 m)마다 결이 달라 밝기가 갈린다(X)
col=mx(rp(h1,-.012,.010),mx(1.,col,(.955,.945,.925,1),"MULTIPLY"),mx(1.,col,(1.03,1.03,1.03,1),"MULTIPLY"))
sp_=N_("TexVoronoi");sp_.inputs["Scale"].default_value=520.;K(P0,sp_.inputs["Vector"]);se_=N_("SeparateColor");K(sp_.outputs["Color"],se_.inputs[0]);col=mx(.8,col,mx(se_.outputs[0],(.66,.63,.58,1),(1.34,1.33,1.30,1)),"MULTIPLY")   # 모래알마다 다른 밝기
col=mx(rp(nz(190,3),.36,.66),mx(1.,col,(.88,.87,.85,1),"MULTIPLY"),mx(1.,col,(1.09,1.09,1.08,1),"MULTIPLY"))
fa=N_("Attribute",attribute_name="far");col=mx(rp(nz(60,4),.35,.65),mx(1.,col,(.945,.94,.93,1),"MULTIPLY"),mx(1.,col,(1.04,1.04,1.04,1),"MULTIPLY"));gt=N_("Attribute",attribute_name="gt");col=mx(mt("GREATER_THAN",gt.outputs["Fac"],.1),col,mx(1.,col,gt.outputs["Color"],"MULTIPLY"));nr=bump(mt("MULTIPLY",h1,fa.outputs["Fac"]),1.);nr=bump(mt("MULTIPLY",nz(7,4),mt("MULTIPLY",pa,fa.outputs["Fac"])),.030,nr);nr=bump(nz(42,5),.0035,nr)   # 형상이 옅어지는 만큼만 같은 지도의 범프가 이어받는다: 어느 거리에서도 굴곡의 합이 같다
nr=bump(mx(k_,stex("sand_03_disp",.5,0,"Non-Color"),stex("sand_03_disp",.37,.7,"Non-Color")),.010,nr);nr=bump(nz(230,3),.0022,nr);nr=bump(se_.outputs[1],.0008,nr);finish(col,.95,nr,.2)
for q_ in(me,m2,m3):q_.materials.append(MS)
# ---------- 대리석: 무늬는 CC0 텍스처, 돌마다 무늬의 자리와 색조가 다르다. 석산과 무늬 종류는 추정(X)
def marble(name,wall,tone=(1,1,1,1),aod=.10):
    seat=name=="marble_seats";vom=name=="marble_vomitoria"
    m_=begin(name);P=geo.outputs["Position"];tc=N_("Attribute",attribute_name="tc").outputs["Vector"];ra=N_("Attribute",attribute_name="rd");rd=N_("SeparateColor");K(ra.outputs["Color"],rd.inputs[0]);r1,r2,r3=rd.outputs[0],rd.outputs[1],rd.outputs[2]
    def lum(f,s,a,b):q=N_("RGBToBW");K(img(load(f"{R}/new_assets/marble/{f}_2K-JPG_Color.jpg"),mapn(tc,s)),q.inputs[0]);return rp(q.outputs[0],a,b)
    A=mx(lum("Marble012",.36,MA[0],MA[1]),(.34,.342,.34,1) if wall else (.455,.452,.440,1) if seat else (.335,.335,.330,1),(.64,.63,.605,1) if wall else (.60,.585,.55,1));B=mx(lum("Marble001",.50,MB_[0],MB_[1]),(.50,.485,.45,1) if seat else (.42,.405,.37,1),(.675,.66,.625,1) if wall else (.645,.62,.57,1))
    c0=mx(rp(r1,.42,.50) if wall else rp(r1,.72,.80),B,A)   # 줄무늬 돌과 흰 돌
    c0=mx(1.,c0,mx(r2,(.83,.82,.80,1) if wall else (.96,.952,.94,1) if seat else (.875,.86,.835,1),(1.04,1.04,1.04,1)),"MULTIPLY");c0=mx(rp(r3,.55,1.),c0,(1.04,.98,.88,1),"MULTIPLY")
    if seat:   # 돌마다 밝기와 색을 더 벌린다: 회백, 흰, 누런 돌(X). 통로 디딤은 r2>1.5로 표시한다
        st_a=rp(r2,1.4,1.6);c0=mx(1.,c0,mx(r2,(SV_,SV_*.995,SV_*.98,1),(1.03,1.03,1.025,1)),"MULTIPLY");c0=mx(rp(r3,.30,.05),c0,(.955,.975,.99,1),"MULTIPLY");c0=mx(st_a,c0,(1.17,1.16,1.14,1),"MULTIPLY")
    c0=mx(rp(nz(.7,6),.36,.70),c0,(.84,.81,.76,1),"MULTIPLY")
    sx=N_("SeparateXYZ");K(P,sx.inputs[0]);z=sx.outputs[2]
    if wall:   # 처마 밑에서 흐린 물때
        dr=rp(nz(1.,6,mapn(N_("Attribute",attribute_name="tw").outputs["Vector"],(5.5,.35,1.))),.50,.72);c0=mx(mt("MULTIPLY",mt("MULTIPLY",dr,rp(z,Z0+1.5,Z0+3.4)),.55),c0,(.60,.55,.47,1),"MULTIPLY")
        e_=mt("ADD",z,mt("MULTIPLY",nz(2.6,7),-.95));low=rp(e_,Z0+.66,Z0-.10);c0=mx(mt("MULTIPLY",low,.92),c0,(.425,.328,.222,1))   # 모래가 튀고 스민 얼룩
        sp=mt("MULTIPLY",rp(nz(46,3),.56,.64),rp(z,Z0+1.5,Z0+.15));c0=mx(mt("MULTIPLY",sp,.65),c0,(.44,.34,.23,1))
    up=N_("SeparateXYZ");K(geo.outputs["Normal"],up.inputs[0]);du=mt("MULTIPLY",rp(up.outputs[2],.55,.95),rp(nz(3.2,6),.25,.70));c0=mx(mt("MULTIPLY",du,.55 if wall else .16 if seat else .42),c0,(.45,.375,.285,1))   # 윗면에 앉은 먼지
    if seat:   # 5~15 m로 번지는 완만한 얼룩(X)
        c0=mx(rp(nz(.13,2),.36,.64),mx(1.,c0,(.86,.855,.84,1),"MULTIPLY"),mx(1.,c0,(1.05,1.05,1.045,1),"MULTIPLY"))
    if seat:   # tz: 앞면 밑 0, 앞코 1, 앉는 면 1(앞)~2(다음 단 밑). 갈색 띠 대신 좁고 끊긴 잿빛 때와 닳아 밝은 앉는 자리(X)
        q_=N_("SeparateXYZ");K(tc,q_.inputs[0]);tz=q_.outputs[2];pat=rp(nz(.9,5),.40,.66);c0=mx(mt("MULTIPLY",mt("MULTIPLY",rp(tz,.42,.10),pat),.55),c0,(.70,.68,.645,1),"MULTIPLY")
        c0=mx(mt("MULTIPLY",rp(tz,1.50,1.88),.75),c0,(.62,.585,.53,1),"MULTIPLY");c0=mx(mt("MULTIPLY",mt("MULTIPLY",rp(tz,.80,.96),rp(tz,1.65,1.35)),rp(nz(1.3,5),.25,.55)),c0,(1.12,1.12,1.11,1),"MULTIPLY")
        c0=mx(mt("MULTIPLY",rp(nz(1.,5,mapn(tc,(3.6,.45,1.))),.55,.72),.25),c0,(.76,.75,.72,1),"MULTIPLY")   # 빗물 자국
        c0=mx(mt("MULTIPLY",rp(ra.outputs["Alpha"],.95,.15),.9),c0,(.42,.40,.365,1),"MULTIPLY")   # 때가 낀 세로 이음
    if seat:   # 앞코 밑 홈과 단 밑의 고른 잿빛 그늘: 멀리서도 단의 가로줄이 돌 색보다 먼저 읽힌다(X)
        ln=mt("MULTIPLY",rp(tz,.42,.72),rp(tz,.88,.80));c0=mx(mt("MULTIPLY",ln,mt("SUBTRACT",.85,mt("MULTIPLY",st_a,.6))),c0,(.54,.53,.51,1),"MULTIPLY");c0=mx(mt("MULTIPLY",rp(tz,.16,.02),.5),c0,(.62,.61,.585,1),"MULTIPLY")
    if vom:   # 돌마다 색을 나누고 이음에 때를 넣는다(X)
        c0=mx(1.,c0,mx(r2,(.80,.80,.79,1),(1.08,1.08,1.075,1)),"MULTIPLY");c0=mx(mt("MULTIPLY",rp(ra.outputs["Alpha"],.85,.10),.85),c0,(.42,.405,.38,1),"MULTIPLY")
    ao=N_("AmbientOcclusion");ao.samples=3;ao.inputs["Distance"].default_value=aod;c0=mx(rp(ao.outputs["AO"],.72,.25),c0,(.60,.53,.44,1) if wall else (.76,.74,.71,1) if seat or vom else (.74,.69,.62,1),"MULTIPLY");c0=mx(1.,c0,tone,"MULTIPLY")
    nr=bump(nz(3.,3),.006);nr=bump(nz(38,6),.0012,nr);finish(c0,rp(nz(6,5),.3,.7,.24,.46) if wall else .62,nr);return m_
MA,MB_=(.20,.52),(.52,.80);SV_=.945
MB,MC=marble("marble_podium",True),marble("marble_balteus",False);MW=marble("marble_vomitoria",False,(1.10,1.11,1.12,1),.12);MD=marble("marble_seats",False,(.985,.973,.945,1),.07)   # 좌석은 사람이 닿아 조금 더 때가 탔다(X)
# ---------- 포디움 벽: 트래버틴 벽에 대리석판을 덮은 구성은 A(Beste & Rea, RM 128, 2022; work/research/RESEARCH2.md 5번),
# 높이와 평면은 치수표(C), 판 나누기와 몰딩 단면, 대리석 종류는 추정(X)
ph=V["podium_h"];tt=np.linspace(0,2*np.pi,20001);AO_,BO_=V["outer_major"]/2,V["outer_minor"]/2;DEP_=((AO_-a0)+(BO_-b0))/2   # 블록아웃과 같은 기준: 외벽 타원에서 안으로
# 검수 18, 19의 단면(D안)과 외벽 법선 짝. 근거와 추정은 docs/PODIUM.md
if PODNEW:sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from plan_curve import ring as pring;import cavea
def off_(a,d):return pring(AO_,BO_,a,d) if PODNEW else ((AO_-d)*np.cos(a),(BO_-d)*np.sin(a))
qx=np.c_[off_(tt,DEP_)];ss=np.r_[0,np.cumsum(np.hypot(*np.diff(qx,axis=0).T))]
def pe(u,o,z):u=np.asarray(u,float);a=np.interp(u%ss[-1],ss,tt);a=np.where((u>=ss[-1])&(a==0),0,a);x,y=off_(a,DEP_+o);return np.c_[x,y,np.broadcast_to(z,np.shape(u))]
def wear_g(u,sec):return gl(u,-float(sec[:,0].max()))
class Stones:
    def __init__(s):s.v,s.f,s.t,s.r,s.n=[],[],[],[],0;s.w=[]
    def add(s,u0,u1,sec,k=4,ch=.004,w=1.,tint=None,cap=True,clean=False,uv=None,tilt=0.,ed=None,zc=None,rot=None,wear=None,dish=0.):   # 단면 sec=[(o,z)...]을 벽을 따라 뽑는다. 양 끝은 ch만큼 모를 죽인다
        sec=np.asarray(sec,float);us=np.r_[u0,np.linspace(u0+(ed or ch),u1-(ed or ch),k),u1];us=np.unique(np.r_[us,[u0+q*(wear[0]/wear_g(u0,sec)) for q in(.12,.35,.65,1.) if wear[0]>0],[u1-q*(wear[1]/wear_g(u0,sec)) for q in(.12,.35,.65,1.) if wear[1]>0]]) if wear else us;nc_,ns=len(us),len(sec);O=np.repeat(sec[:,0][:,None],nc_,1);O[:,[0,-1]]-=ch;O+=np.where(O>.005,np.linspace(-tilt,tilt,nc_),0);U=np.tile(us,(ns,1));Z=np.repeat(sec[:,1][:,None],nc_,1)
        if wear:   # 닳아 둥글어진 끝: 통로 쪽 모서리가 곧은 이빨로 서지 않게 한다. wear=(왼쪽, 오른쪽 반지름 m)
            R1=[q for q in wear];L_=[(U-u0)*wear_g(u0,sec),(u1-U)*wear_g(u0,sec)]
            for R_,D_ in zip(R1,L_):
                if R_>0:q=np.clip(R_-D_,0,R_);q=R_-np.sqrt(np.maximum(R_*R_-q*q,0));O=O-np.where(O>sec[-1,0]+.2,q,0);Z=Z-np.where(Z>sec[:,1].max()-.05,q*.8,0)
        if dish:Z=Z-np.where(Z>sec[:,1].max()-.02,dish*(1-((U-u0)/(u1-u0)*2-1)**2),0)   # 발에 닳아 가운데가 얕게 팬 디딤
        s.v.append(pe(U.ravel(),O.ravel(),Z.ravel()));d=np.r_[0,np.cumsum(np.hypot(*np.diff(sec,axis=0).T))];o1,o2=rng.uniform(0,9,2);fl=1 if rng.random()<.5 else -1
        if uv:o1,o2,fl=uv
        s.t.append(np.c_[((U-u0)*fl*w+o1).ravel(),(np.repeat(d[:,None],nc_,1)*w+o2).ravel(),(np.ones(U.size) if clean else ((Z-sec[:,1].min())/np.ptp(sec[:,1]) if zc is None else np.repeat(np.asarray(zc,float)[:,None],nc_,1)).ravel())]);s.r.append(np.tile(np.r_[rng.random(3) if tint is None else tint,1.],(U.size,1)))
        if rot is not None:q=s.t[-1];c_,s_=math.cos(rot),math.sin(rot);x_,y_=q[:,0]-o1,q[:,1]-o2;q[:,0],q[:,1]=x_*c_-y_*s_+o1,x_*s_+y_*c_+o2
        s.w.append(np.c_[U.ravel(),Z.ravel(),np.zeros(U.size)])
        if ed:s.r[-1][:,3]=np.where((U==u0)|(U==u1),0.,1.).ravel()
        i=np.arange(ns*nc_).reshape(ns,nc_)+s.n;s.f+=np.c_[i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,1:].ravel(),i[1:,:-1].ravel()].tolist();s.n+=ns*nc_
        if cap:   # 옆면은 점을 따로 둬서 무늬가 늘어나지 않게 한다
            for e_,q_ in((0,1),(-1,-1)):s.v.append(pe(U[:,e_],O[:,e_],Z[:,e_]));s.w.append(np.c_[U[:,e_],sec[:,1],np.zeros(ns)]);s.t.append(np.c_[sec[:,0]*w+o1,sec[:,1]*w+o2,np.ones(ns)]);s.r.append(np.tile(np.r_[s.r[-1][0][:3],1.],(ns,1)));s.f.append((s.n+np.arange(ns)[::q_]).tolist());s.n+=ns
    def block(s,a,b,P,d):   # 옆에서 본 모양 P(볼록)의 돌 하나. 넓은 두 면의 둘레 3.5 cm는 이음 때를 칠할 자리로 따로 둔다
        P=np.array([p for p,q in zip(P,P[1:]+P[:1]) if abs(p[0]-q[0])+abs(p[1]-q[1])>1e-4]);n_=len(P)
        if n_<3 or np.ptp(P[:,0])<.02 or np.ptp(P[:,1])<.02:return
        c=P.mean(0);v=P-c;l=np.hypot(*v.T)[:,None];o=c+v*(1-np.minimum(.004/l,.3));i=c+v*(1-np.minimum(.055/l,.45));o1,o2=rng.uniform(0,9,2);t_=rng.random(3);g=rng.uniform(0,6.28);cs,sn=math.cos(g),math.sin(g)
        for u,e_ in((a+d,1),(b+d,-1)):
            for Q,al in((o,0.),(i,1.)):s.v.append(pe(np.full(n_,u),Q[:,0],Q[:,1]));s.t.append(np.c_[Q[:,0]*cs-Q[:,1]*sn+o1,Q[:,0]*sn+Q[:,1]*cs+o2,np.ones(n_)]);s.r.append(np.tile(np.r_[t_,al],(n_,1)));s.w.append(np.zeros((n_,3)))
            k=np.arange(n_);k2=(k+1)%n_;s.f+=np.c_[k,k2,k2+n_,k+n_][:,::e_].__add__(s.n).tolist();s.f.append((s.n+n_+k)[::e_].tolist());s.n+=2*n_
        k=np.arange(n_);k2=(k+1)%n_;f=s.n-4*n_;s.f+=np.c_[f+k,f+2*n_+k,f+2*n_+k2,f+k2].tolist()
    def loft(s,u0,P0,u1,P1,t_,k=5):   # 두 옆모양 사이를 곧게 잇는 면(위와 앞)
        n_=len(P0);o1,o2=rng.uniform(0,9,2);P0,P1=np.array(P0),np.array(P1);L_=np.r_[0,np.cumsum(np.hypot(*np.diff(P0,axis=0).T))];w_=abs(u1-u0)*1.3
        for f in np.linspace(0,1,k+1):P=P0+(P1-P0)*f;s.v.append(pe(np.full(n_,u0+(u1-u0)*f),P[:,0],P[:,1]));s.t.append(np.c_[np.full(n_,f*w_+o1),L_+o2,np.ones(n_)]);s.r.append(np.tile(np.r_[t_,1.],(n_,1)));s.w.append(np.zeros((n_,3)))
        for i in range(k):
            for m_ in range(n_-1):q=[s.n+i*n_+m_,s.n+i*n_+m_+1,s.n+(i+1)*n_+m_+1,s.n+(i+1)*n_+m_];s.f.append(q if u1>u0 else q[::-1])
        s.n+=(k+1)*n_
    def wipe(s,wr):   # 통로 쪽 끝에는 이음 때를 두지 않는다
        if max(wr)>0:
            q=s.r[-3];n_=s.t[-3][:,0].size;q=q.copy();U=s.w[-3][:,0]
            for R_,e_ in zip(wr,(U.min(),U.max())):
                if R_>0:q[U==e_,3]=1.
            s.r[-3]=q
    def done(s,name,mat):
        q=bpy.data.meshes.new(name);q.from_pydata(np.concatenate(s.v).tolist(),[],s.f);q.attributes.new("tc","FLOAT_VECTOR","POINT").data.foreach_set("vector",np.concatenate(s.t).astype("f").ravel());q.attributes.new("rd","FLOAT_COLOR","POINT").data.foreach_set("color",np.concatenate(s.r).astype("f").ravel());name=="podium_est" and q.attributes.new("tw","FLOAT_VECTOR","POINT").data.foreach_set("vector",np.concatenate(s.w).astype("f").ravel());q.materials.append(mat);sc.collection.objects.link(bpy.data.objects.new(name,q))
def arc(o0,z0,o1,z1,bulge,k=5):   # 두 점 사이의 둥근 몰딩
    t=np.linspace(0,1,k+2)[1:-1];nx,nz_=z1-z0,-(o1-o0);b=bulge*4*t*(1-t);return [(o0+(o1-o0)*q+nx*c,z0+(z1-z0)*q+nz_*c) for q,c in zip(t,b)]
W_=Stones()
def ring(sec,Ls,gap=.0012,jit=.12,off=0.,mat=None,book=False):   # 돌 길이를 조금씩 달리해 둘레를 채운다
    n_=int(ss[-1]/Ls);e=(np.arange(n_+1)+off)*ss[-1]/n_;e[1:-1]+=rng.uniform(-jit,jit,n_-1)*Ls
    for i,(a,b) in enumerate(zip(e,e[1:])):
        if i%2==0:pr=(*rng.uniform(0,9,2),1);tn=rng.random(3)
        # 넓은 판은 저마다 다른 덩이에서 뗀 것으로 본다: 무늬의 자리, 방향(네 방향에 ±17도), 배율, 색을 따로 뽑는다. 거울 짝은 쓰지 않는다(X)
        dz=rng.normal(0,.0022 if book else .0012);(mat or W_).add(a+gap,b-gap,[(o+dz if o>.005 else o,z) for o,z in sec],**(dict(rot=rng.integers(0,4)*np.pi/2+rng.uniform(-.3,.3),w=rng.uniform(.72,1.25),tint=rng.random(3),tilt=rng.normal(0,.0018)) if book else {}));pl=b-a
z_=lambda q:Z0+q+(ph-3.75 if q>2 else 0)   # 띠돌부터 위는 포디움 높이를 따라 움직인다
ring([(0,z_(-.3)),(.15,z_(-.3)),(.15,z_(.262)),(.142,z_(.27)),(0,z_(.271))],2.3)                                                        # 받침 굽
ring([(0,z_(.273)),(.125,z_(.273))]+arc(.125,z_(.273),.125,z_(.345),.28)+[(.125,z_(.345)),(.108,z_(.347)),(.108,z_(.362))]+arc(.108,z_(.362),.062,z_(.425),-.18)+[(.062,z_(.425)),(.062,z_(.440)),(0,z_(.441))],2.3,off=.5)   # 밑 몰딩
def slabs(z0,z1,Ls,off,o=.045):ring([(0,z_(z0)),(o-.004,z_(z0)),(o,z_(z0+.004)),(o,z_(z1-.004)),(o-.004,z_(z1)),(0,z_(z1))],Ls,gap=.0028,off=off,jit=.07 if Ls>1.4 else .02,book=True)
slabs(.4425,2.205,1.25,0.);slabs(2.4295,3.2895,1.65,.35)                                                                              # 큰 판, 위 판
ring([(0,z_(2.2075)),(.058,z_(2.2075)),(.062,z_(2.212)),(.062,z_(2.385)),(.074,z_(2.390)),(.074,z_(2.422)),(.068,z_(2.4275)),(0,z_(2.4275))],2.6,off=.2)          # 띠돌
ring([(0,z_(3.292)),(.060,z_(3.292)),(.060,z_(3.330))]+arc(.060,z_(3.330),.125,z_(3.405),.2)+[(.125,z_(3.405)),(.137,z_(3.408)),(.137,z_(3.425)),(.215,z_(3.427)),(.215,z_(3.540)),(.228,z_(3.543)),(.228,z_(3.560))]+arc(.228,z_(3.560),.285,z_(3.640),-.15)+[(.285,z_(3.640)),(.292,z_(3.645)),(.292,z_(3.668)),(0,z_(3.690))],1.9,off=.4)    # 처마 몰딩: 앉는 바닥 높이(3.75) 바로 밑
ptop=Z0+ph+V["podium_parapet"][0] if PODNEW else J_["cavea_profile"]["points"][1][1];pw=.09 if PODNEW else .186;ring([(-pw-.004,z_(3.692)),(.03,z_(3.692)),(.03,ptop-.115),(.052,ptop-.105),(.052,ptop-.02),(.040,ptop+.004),(-pw-.010,ptop+.004),(-pw-.020,ptop-.02),(-pw-.020,ptop-.10)],1.9,off=.1)   # 난간벽(높이와 두께는 단면 C)
W_.done("podium_est",MB)
# 포디움의 넓은 단에는 방사 계단을 두지 않는다. Beste & Rea 2022(RM 128, 13절, 18절, 그림 12-13): 원로원석은 뒤쪽 회랑(ambulacro IV)에서 폭 약 2 m의 계단 12곳으로 올라오고,
# 그 사이의 단은 끊기지 않는다. 12곳의 계단 구멍은 새 포디움 단면이 검수받은 뒤에 넣는다(지금은 미제작)
# ---------- 좌석: 단 높이와 깊이는 치수표 단면(C). 돌 길이, 앞코, 계단의 단 수는 추정(X)
pts=J_["cavea_profile"]["points"];SHAFT=[];OPS=[];AIS=[]
def gl(u,x):q=pe(np.array([u-.3,u+.3]),-x,0.);return float(np.hypot(*(q[1]-q[0])[:2]))/.6   # 그 자리에서 둘레 좌표 1의 실제 길이
if PODNEW:   # 단면은 치수표 사본에 다 들어 있다(Beste & Rea 2022 그림 2와 10, Taylor & Cresy 도판 125~126, 위쪽은 S9)
    FL=Z0+ph;aq=np.radians([12.89,50.36,69.34]);SHAFT=sorted(np.interp(np.r_[aq,np.pi-aq,np.pi+aq,2*np.pi-aq],tt,ss))   # 포디움 계단 12곳: 그림 5를 재어 네 사분면이 대칭이라고 봄(C)
    so_=np.r_[0,np.cumsum(np.hypot(np.diff(AO_*np.cos(tt)),np.diff(BO_*np.sin(tt))))];o2s=lambda U:np.interp(np.interp(np.mod(U,so_[-1]),so_,tt),tt,ss)   # 외벽 둘레 -> 포디움 둘레 좌표
    OPS=cavea.openings(J_,V,so_[-1])   # 관중석 출입구 48곳: 자리의 근거와 추정은 치수표 사본 vomitoria_*
    for q in OPS:q["u"]=float(o2s(q["U"]));q["hw"]=q["w"]/gl(q["u"],(q["xs"]+q["xw"])/2);q["hb"]=q["bt"]/gl(q["u"],(q["xs"]+q["xw"])/2)
    sp_=cavea.aisle_span(OPS,J_["vomitoria_profile"]);AIS=[(q["u"],*sp_[q["name"]]) for q in OPS]+[(q["u"],*sp_["door"]) for q in OPS if q["name"]=="middle"]   # 세로 계단은 출입구마다 아랫줄까지 내려온다(S28 도판 125, BR 그림 28). 맨 위 줄의 자리는 X
st=[(x0,z0,z1,x2) for (x0,z0),(x1,z1),(x2,z2) in zip(pts[4:],pts[5:],pts[6:]) if abs(x0-x1)<1e-6 and .15<z1-z0<1.3 and abs(z1-z2)<1e-6 and (not PODNEW or x2-x0>.3)]
HIR=[(x0,z0,z1,x2) for (x0,z0),(x1,z1),(x2,z2) in zip(pts,pts[1:],pts[2:]) if abs(x0-x1)<1e-6 and z1-z0>.8 and 5<x0<38] if PODNEW else []   # 가운데 높은 오름(검수 19, C): 밑은 판을 붙인 벽, 윗부분만 좌석 돌
H1_=V["seat"]["m2_lower"][0];st=sorted([q for q in st if q[0] not in [h[0] for h in HIR]]+[(x,z1-H1_,z1,x2) for x,z0,z1,x2 in HIR]) if HIR else st
SW,BT=1.0,.15   # 계단 구멍 폭의 절반(폭 약 2 m), 옆 칸막이 두께(X)
def spans(x):   # 계단 구멍을 뺀 둘레 구간
    w=[(SW+BT)/gl(u,3.) for u in SHAFT];return [(a+p,b-q) for a,b,p,q in zip(SHAFT,SHAFT[1:]+[SHAFT[0]+ss[-1]],w,w[1:]+w[:1])] if SHAFT else [(0,ss[-1])]
for ob in list(sc.objects):
    if ob.type=="MESH" and ob.name.startswith(("cavea","aisles","vomitoria_sides")):bpy.data.objects.remove(ob)
nose={(x,z1) for x,z0,z1,x2 in st if x not in [h[0] for h in HIR]};BK=Stones();back=[(-x,z-(.03 if i>3 else 0)) for i,(x,z) in enumerate(pts) if (x,z) not in nose]
if not PODNEW:
    for u in np.arange(120):BK.add(ss[-1]*u/120,ss[-1]*(u+1)/120,back,k=5,ch=0.,cap=False)
else:
    XE=V["amb4"][0];ZIV=.59;tr_,ri_=V["podium_stairs"][2:];ns_=int(round((FL-ZIV)/ri_));rs=(FL-ZIV)/ns_;xe=XE-ns_*tr_   # 넷째 회랑 바닥(S9)에서 디딤 0.36 m로 9단(높이 0.2186, 실측 0.21)
    hb_=lambda u:(SW+BT)/gl(u,3.);cut=sorted({0.,ss[-1]}|{(q["u"]+e*(q["hw"]+q["hb"]*.5))%ss[-1] for q in OPS for e in(-1,1)}|{(u+e*hb_(u))%ss[-1] for u in SHAFT for e in(-1,1)});dist=lambda a,b:abs((a-b+ss[-1]/2)%ss[-1]-ss[-1]/2)
    fx=lambda a:min(q[0] for q in st if q[0]>a);ac=[(u,(V["aisle_w"]/2+.06)/gl(u,(a+b)/2),a,b) for u,a,b in AIS];cut=sorted(set(cut)|{(u+e*w)%ss[-1] for u,w,a,b in ac for e in(-1,1)})
    for a,b in zip(cut,cut[1:]):
        if b-a<1e-4:continue
        m_=(a+b)/2;P_=[tuple(q) for q in pts]
        for q in OPS:
            if dist(m_,q["u"])<q["hw"]+q["hb"]*.4:P_=cavea.trench(P_,q)
        if any(dist(m_,u)<hb_(u)*.99 for u in SHAFT):P_=[(XE+.05,FL+.02),(4.88,FL),(4.88,FL+1.0)]+[q for q in P_ if q[0]>=4.93]
        for u,w,a_,b_a in ac:   # 통로 밑의 속 덩이는 디딤을 낮춘 만큼 더 낮춘다
            if dist(m_,u)<w*.99:P_=[(x,z-.13 if fx(a_)+.1<x<b_a-.05 and (x,z) not in nose else z) for x,z in P_]
        P_=[(-x,z-(.03 if x>.5 else 0)) for x,z in P_ if (x,z) not in nose];n_=max(1,int((b-a)/1.8))
        for q in range(n_):BK.add(a+(b-a)*q/n_,a+(b-a)*(q+1)/n_,P_,k=5,ch=0.,cap=False)
    VO=Stones();CURB,BAT=.34,.70   # 굽돌 윗면 너비와 비스듬한 바깥면 너비(X)
    def clip(P,lo,hi):   # 세로 두 평면 사이만 남긴다
        for c,sg in((lo,1),(hi,-1)):
            Q=[]
            for p,q in zip(P,P[1:]+P[:1]):
                dp,dq=(p[0]-c)*sg,(q[0]-c)*sg
                if dp>=0:Q.append(p)
                if dp*dq<0:k=dp/(dp-dq);Q.append((c,p[1]+(q[1]-p[1])*k))
            P=Q
        return P
    def vwall(a,b,sec,VO=VO):   # 약 1 m짜리 판을 이어 세우고, 비스듬한 윗변에 조금 넓은 갓돌을 얹는다. 판과 갓돌의 크기는 X
        o0,o1=min(p[0] for p in sec),max(p[0] for p in sec);n=max(2,int(round((o1-o0)/1.05)));e=np.linspace(o0,o1,n+1);e[1:-1]+=rng.uniform(-.13,.13,n-1);w=(b-a);top=lambda o:max(p[1] for p in clip(sec,o-1e-4,o+1e-4))
        for i,(p,q) in enumerate(zip(e,e[1:])):
            P=clip(sec,p,q)
            if len(P)<3:continue
            z0,z1=min(c[1] for c in P),max(c[1] for c in P);m=max(1,int(round((z1-z0)/.62)));zz=np.linspace(z0,z1,m+1);zz[1:-1]+=rng.uniform(-.09,.09,m-1)
            for c0_,c1_ in zip(zz,zz[1:]):   # 켜 높이 약 0.6 m(X)
                q_=[(y_,x_) for x_,y_ in clip([(y_,x_) for x_,y_ in P],c0_,c1_)]
                if len(q_)>2:VO.block(a,b,q_,rng.uniform(-.004,.004)*w/.15)
        br=sorted({o0,o1}|{p[0] for p in sec if o0+.02<p[0]<o1-.02 and abs(top(p[0])-p[1])<1e-3})
        for p,q in zip(br,br[1:]):
            m=max(1,int(round((q-p)/1.3)))
            for i in range(m):
                c,d=p+(q-p)*i/m+.0015,p+(q-p)*(i+1)/m-.0015;zc_,zd=top(c),top(d);g=w*.17
                VO.add(a-g,b+g,[(d+(.03 if q==o1 and i==m-1 else 0),zd-.10),(d+(.03 if q==o1 and i==m-1 else 0),zd+.022),(c,zc_+.022),(c,zc_-.10),(d+(.03 if q==o1 and i==m-1 else 0),zd-.10)],k=2,ch=.006)
    for q in OPS:
        sec=[(-x,z) for x,z in cavea.side(q)]
        for e in(-1,1):a,b=sorted((q["u"]+e*q["hw"],q["u"]+e*(q["hw"]+q["hb"])));vwall(a,b,sec)
        R_=[c for c in st if q["xn"]-.02<c[0]<q["xw"]-.1];sl=(R_[1][2]-R_[0][2])/(R_[1][0]-R_[0][0]);zn=lambda x:R_[0][2]+.03+(x-R_[0][0])*sl;x0_,x1_=R_[0][0]-.03,q["xw"]-.02;m_=int(round((x1_-x0_)/sl/1.2)) or 1;e_=np.linspace(x0_,x1_,m_+1);bw=CURB/gl(q["u"],(x0_+x1_)/2)
        for e in(-1,1):   # 좌석 앞코 선을 따라 비스듬히 오르는 굽돌: 옆벽 아랫선이 단마다 꺾이지 않고 곧게 이어진다. 너비와 모양은 X
            a,b=sorted((q["u"]+e*(q["hw"]+q["hb"]),q["u"]+e*(q["hw"]+q["hb"]+bw)))
            c=b if e>0 else a;d=c+e*BAT/gl(q["u"],(x0_+x1_)/2)
            for p_,q_ in zip(e_,e_[1:]):
                pf_=lambda dz:[(-p_-.001,q["zf"]-.55),(-p_-.001,zn(p_)-dz),(-q_+.001,zn(q_)-dz),(-q_+.001,q["zf"]-.55)];t_=rng.random(3);VO.add(a,b,pf_(0)+pf_(0)[:1],k=3,ch=.004,tint=t_);VO.loft(c-e*.004/gl(q["u"],q["xn"]),pf_(.002),d,pf_(.50),t_)
        VO.add(q["u"]-q["hw"],q["u"]+q["hw"],[(-q["xw"]+.05,q["ptop"]-.10),(-q["xw"]+.05,q["ptop"]+.004),(-q["xw"]-q["t"]-.02,q["ptop"]+.004),(-q["xw"]-q["t"]-.02,q["ptop"]-.10)],k=3,ch=0.)
    VO.done("vomitoria_est",MW)
    SH=Stones()
    for u in SHAFT:
        wf=SW/gl(u,3.);wb=BT/gl(u,3.);w=wf+wb
        SH.add(u-w,u+w,[(0,pts[0][1]),(0,FL-.03),(-.05,FL),(-xe,FL),(-xe,pts[0][1])],k=5,ch=0.)
        for q in range(1,ns_):o=-xe-(q-1)*tr_;t=FL-q*rs;SH.add(u-wf,u+wf,[(o,ZIV-.1),(o,t),(o-tr_-.03,t),(o-tr_-.03,ZIV-.1)],k=3,ch=0.)
        for a,b in((u-w,u-wf),(u+wf,u+w)):SH.add(a,b,[(-.95,ZIV-.1),(-.95,FL-.02),(-XE-.05,FL-.02),(-XE-.05,ZIV-.1),(-.95,ZIV-.1)],k=2,ch=.004);vwall(a,b,[(-.95,FL-.02),(-.95,FL+.945),(-4.86,FL+2.30),(-4.95,FL+2.30),(-4.95,FL-.02)],SH)   # 비스듬히 오르는 칸막이(그림 10)
    SH.done("podium_stairs_est",MW)
    for q in sc.objects:   # 넷째 회랑은 바닥에 대리석 판, 벽에 판을 고정한 꺾쇠가 남아 있다(Beste & Rea 2022 주 9): 빨간 회벽 대신 대리석
        if q.name.startswith(("inner4","vault_L1_inner4")):q.data.materials.clear();q.data.materials.append(MC)
BK.done("cavea_core",MC)
S_=Stones()
if PODNEW:uc=o2s((np.arange(V["cunei"])+.5)/V["cunei"]*so_[-1]);uc=np.r_[uc,uc[0]+ss[-1]]   # 높은 벽 위 구역의 통로 자리는 블록아웃과 같이 외벽 둘레로 나눈다
aw=V["aisle_w"]/2;nc=V["cunei"]
def row(x):   # 한 줄의 좌석 구간: 출입구와 세로 계단을 뺀다. 구간 끝은 계단이면 그 가운데(아래에서 반 폭을 뺀다)
    c=[(q["u"],q["hw"]+q["hb"]-1e-4,0) for q in OPS if q["xs"]+.01<x<q["xw"]+q["t"]]+[(u,aw/gl(u,x),1) for u,a,b in AIS if a<x<b];c.sort();LA.clear();LA.extend((u,w) for u,w,k in c if k)
    return [(p[0]+p[1],(q[0] if q[0]>p[0] else q[0]+ss[-1])-q[1]) for p,q in zip(c,c[1:]+c[:1])]
LA=[];ZC=[0,.06,.62,.66,.70,.76,.80,.92,.97,1.,2.]   # 단면 점마다의 자리 값
SK,SB=.025,.075   # 통로 디딤을 좌석 앞코 선보다 낮추고 뒤로 물린 양(X): 옆 그늘이 단마다 끊기지 않고 한 줄로 이어진다
for x,z0,z1,x2 in st:
    h=z1-z0;pod=PODNEW and x<4.8;tall=h>.6 or pod;grow=1+2*np.pi*x/ss[-1];nb=max(4,int(ss[-1]*grow/nc/(2.1 if tall else 1.55)));ns=max(2,int(round(h/.235)));aw_=0. if tall else aw/grow;nd=.055 if tall else .045;tr=(x2-x)/ns;ns=0 if tall else ns
    CA=[(a,b) for a,b in spans(x)] if pod else row(x) if PODNEW and x<38 else [(uc[k],uc[k+1]) if PODNEW else (ss[-1]*(k+.5)/nc,ss[-1]*(k+1.5)/nc) for k in range(nc)]
    for ca,cb in CA:
        new=PODNEW and not pod and x<38
        if pod or new:nb=max(1,int((cb-ca)*gl((ca+cb)/2,x)/(2.1 if pod else 1.55)))
        e_=0. if new else aw_;us_=np.linspace(ca+e_,cb-e_,nb+1);us_[1:-1]+=rng.uniform(-.28,.28,nb-1)*(us_[1]-us_[0])
        ae=[new and any(abs((e_+sg*w_-u_+ss[-1]/2)%ss[-1]-ss[-1]/2)<1e-3 for u_,w_ in LA) for e_,sg in((ca,-1),(cb,1))]
        for i_,(a,b) in enumerate(zip(us_,us_[1:])):
            wr=[rng.uniform(.05,.11) if q else 0. for q in(ae[0] and i_==0,ae[1] and i_==nb-1)]
            e,f=rng.normal(0,.0045,2);o=-x+f;t=z1+e;r_=.012*rng.uniform(.7,1.7)
            S_.add(a+.0015,b-.0015,[(-x2-.08,z0-.06),(o-.030,z0-.06),(o-.030,t-.150)]+arc(o-.030,t-.150,o+nd-.03,t-.085,-.22,3)+[(o+nd-.03,t-.085),(o+nd-.03,t-r_),(o+nd-.03-r_*.35,t-r_*.35),(o+nd-.03-r_,t),(-x2-.08,t-.004)],k=3,ch=.006*rng.uniform(.6,1.8),ed=.024/grow,zc=ZC,wear=wr if max(wr)>0 else None);S_.wipe(wr)
        LS=[(ca,aw_)] if not(PODNEW and x<38) else LA if ca==CA[0][0] else []
        for (sa,sw),j in [(q,j) for q in LS for j in range(ns)]:   # 첫 디딤 앞면을 좌석 앞면 선에 맞추고 단 하나를 높이와 깊이 모두 반으로 나눠 단 안에 파묻는다(C: Beste & Rea 2022 그림 10이 좌석마다 이런 반단을 그렸다).
            # 약 0.20-0.22 x 0.28-0.36 m. Beste & Rea 2022 18절이 포디움으로 오르는 계단에서 잰 디딤 0.36, 높이 0.21 m와 견줄 만하다(다른 계단이므로 C)
            o=-x-SB-j*tr+rng.normal(0,.009);t=z0+h*(j+1)/ns-SK+np.clip(rng.normal(0,.004),-.004,.004);S_.add(sa-sw,sa+sw,[(-x2-.08,z0-.06),(o-.045,z0-.06),(o-.045,t-.075),(o-.004,t-.050),(o,t-.012),(o-.012,t),(-x2-.08-SB,t)],k=5,ch=0.,tint=np.r_[rng.random()*.7,2.,rng.random()],zc=[0,.1,.7,.8,.95,1.,1.6],dish=rng.uniform(.004,.012))   # 디딤도 좌석처럼 앞코와 때를 줘서 계단이 줄로 이어져 읽히게 한다(X)
S_.done("seats_est",MD)
# 구역을 나누는 벽(높이와 두께는 단면 C)에 판과 갓돌을 입힌다. 판 나누기는 추정(X), 출입구 자리는 자료가 없어 뚫지 않음
B_=Stones()
for (xa,za),(xb,zb),(xc,zc) in zip(pts,pts[1:],pts[2:]):
    if abs(xa-xb)<1e-6 and zb-za>(.7 if PODNEW else 1.0) and xa>1 and abs(zc-zb)<1e-6 and xc-xb<.5:
        o=-xa;w=xc-xb;hh=zb-za;gr=1+2*np.pi*xa/ss[-1]
        ring([(o-.02,za-.05),(o+.07,za-.05),(o+.07,za+.20),(o+.045,za+.235),(o-.02,za+.236)],2.2/gr,mat=B_);nl=max(1,int(np.ceil((hh-.48)/1.35)));zz=np.linspace(za+.238,zb-.242,nl+1)   # 높은 벽은 1.35 m 이하의 켜로 나눈다
        for q in range(nl):ring([(o-.02,zz[q]+.001),(o+.022,zz[q]+.001),(o+.022,zz[q+1]-.001),(o-.02,zz[q+1]-.001)],1.9/gr,mat=B_,jit=.07,off=.5*(q%2))
        ring([(o-.02,zb-.24),(o+.035,zb-.24),(o+.050,zb-.17),(o+.095,zb-.13),(o+.095,zb-.02),(o+.080,zb+.003),(o-w-.05,zb+.003),(o-w-.06,zb-.02),(o-w-.06,zb-.10)],1.9/gr,mat=B_,off=.6)
for x,z0,z1,x2 in HIR:   # 출입구 사이를 판으로 덮는다. 판 나누기 X
    c=sorted((q["u"],q["hw"]+q["hb"]*.5) for q in OPS if q["xs"]+.01<x<q["xw"]+q["t"]);zt=z1-H1_-.03
    for p,q in zip(c,c[1:]+c[:1]):
        a,b=p[0]+p[1],(q[0] if q[0]>p[0] else q[0]+ss[-1])-q[1];n_=max(1,int((b-a)*gl((a+b)/2,x)/1.9));e=np.linspace(a,b,n_+1)
        for u0,u1 in zip(e,e[1:]):
            B_.add(u0+.001,u1-.001,[(-x-.02,z0-.05),(-x+.07,z0-.05),(-x+.07,z0+.16),(-x+.045,z0+.19),(-x-.02,z0+.19)],k=3)
            B_.add(u0+.001,u1-.001,[(-x-.02,z0+.192),(-x+.022,z0+.192),(-x+.022,zt),(-x-.02,zt)],k=3)
B_.done("baltei_est",MC)
import gc,ctypes
for q in(W_,BK,S_,B_):q.__dict__.clear()
del X,Y,H,GX,GY,F_,dw,sd_,ed,TL,LO,HI,b_,ins,pv,pf,v_;__import__("device").free_memory()   # 렌더 전에 메모리를 돌려준다
# 빛은 외벽 룩 테스트와 같은 하늘·해
SA=math.radians(float(os.environ.get("SUN","316")));SE=math.radians(float(os.environ.get("ELEV","32")))
w=bpy.data.worlds.new("w");sc.world=w;T=w.node_tree;T.nodes.clear();e=N_("TexEnvironment");e.image=bpy.data.images.load(R+"/assets/hdri/sky.hdr");tc=N_("TexCoord");mp=N_("Mapping");mp.inputs["Rotation"].default_value=(0,0,-SA);K=T.links.new;K(tc.outputs["Generated"],mp.inputs[0]);K(mp.outputs[0],e.inputs[0])
c=N_("Mix",data_type="RGBA",blend_type="DARKEN");c.inputs[0].default_value=1;c.inputs[7].default_value=(3,3,3,1);K(e.outputs[0],c.inputs[6]);bg=N_("Background");bg.inputs[1].default_value=.6;K(c.outputs[2],bg.inputs[0]);wo=N_("OutputWorld");K(bg.outputs[0],wo.inputs[0])
l=bpy.data.lights.new("sun","SUN");l.energy=6.2;l.angle=math.radians(.53);l.color=(1,.88,.72);so=bpy.data.objects.new("sun",l);sc.collection.objects.link(so);so.rotation_euler=Vector((math.cos(SA)*math.cos(SE),math.sin(SA)*math.cos(SE),math.sin(SE))).to_track_quat("Z","Y").to_euler()
CAM={"vom":((6,-14,7),(-14,34,11.),26,1.6),"aisle":((-29.8,-7.4,.95),(-15.593,9.684,4.800),190,1.6),"pod":((-20,4,8.5),(-33.2,20.6,3.9),38,1.6),"ground":((-28.35,-6.25,.55),(-26.6,-4.75,-.593),60,1.6),"zoom":((-28.35,-6.25,.55),(-22.875,3.391,1.993),110,1.6),"wall":((-28.35,-6.25,.55),(-26.5,3.2,1.1),70,1.6),"close":((-28.35,-6.25,.55),(-24.3,-2.9,-.30),27,1.9),"wide":((-29.8,-7.4,.95),(-6,3.5,.75),26,2.35)}
p,q,fl,ar=CAM[WH];c=bpy.data.cameras.new("c");c.lens=fl;c.clip_end=2000;c.dof.use_dof=WH in("close","wide");c.dof.focus_distance=(Vector((-26.6,-4.7,Z0))-Vector(p)).length;c.dof.aperture_fstop=16 if WH=="close" else 4;o=bpy.data.objects.new("c",c);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(q)-Vector(p)).to_track_quat("-Z","Y").to_euler();sc.camera=o
sc.render.engine="CYCLES";y=sc.cycles;__import__("device").setup(sc);y.samples=S;y.use_denoising=True;y.max_bounces=4;y.adaptive_threshold=.03;sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast";sc.view_settings.exposure=-.2
sc.render.resolution_x=W;sc.render.resolution_y=int(W/ar);sc.render.filepath=f"{R}/build/lt_sand_{WH}.png";

# 잡음 제거가 모래알까지 뭉개므로 원본과 섞는다(DNMIX=원본 비율, 0이면 예전 방식). 합성기는 GPU가 필요해 EXR을 직접 읽어 섞는다
mixf=float(os.environ.get("DNMIX",".75"));out=sc.render.filepath;im_=sc.render.image_settings
if mixf<=0:bpy.ops.render.render(write_still=True)
else:
    import struct
    sc.view_layers[0].cycles.denoising_store_passes=True;im_.media_type="MULTI_LAYER_IMAGE";im_.file_format="OPEN_EXR_MULTILAYER";im_.color_depth="32";im_.exr_codec="NONE";sc.render.filepath=out[:-4]+"_tmp.exr";bpy.ops.render.render(write_still=True)
    d=open(sc.render.filepath,"rb").read();p_=8;parts=[]
    def zs(p):e=d.index(b"\0",p);return d[p:e].decode(),e+1
    while d[p_]:   # 부분마다 머리글 하나, 그 뒤에 줄 위치표가 부분 순서대로 온다(무압축 32비트)
        ch=[];parts.append(ch)
        while d[p_]:
            nm,p_=zs(p_);_,p_=zs(p_);z=struct.unpack_from("<i",d,p_)[0];p_+=4;q=p_
            while nm=="channels" and d[q]:cn_,q=zs(q);ch.append(cn_);q+=16
            if nm=="dataWindow":x0,y0,x1,y1=struct.unpack_from("<4i",d,p_)
            p_+=z
        p_+=1
    p_+=1;w_,h_=x1-x0+1,y1-y0+1;get={}
    for ch in parts:
        off=np.frombuffer(d,"<u8",h_,p_);p_+=8*h_
        for k,nm in enumerate(ch):
            if "Combined." in nm or "Noisy Image." in nm:get[nm.split(".")[-2]+nm[-1]]=np.stack([np.frombuffer(d,"<f4",w_,int(o_)+12+4*w_*k) for o_ in off])
    A=np.ones((h_,w_,4),"f");fm=mixf*np.clip((get["CombinedG"]-.12)/.15,0,1)   # 그늘은 잡음이 많으므로 원본을 적게 섞는다
    for c_,k in enumerate("RGB"):A[...,c_]=get["Combined"+k]*(1-fm)+get["Noisy Image"+k]*fm
    r=bpy.data.images.new("mix",w_,h_,float_buffer=True);r.colorspace_settings.name="Linear Rec.709";r.pixels.foreach_set(A[::-1].ravel());r.update()
    os.remove(sc.render.filepath);im_.media_type="IMAGE";im_.file_format="PNG";im_.color_depth="8";sc.render.filepath=out;r.save_render(out,scene=sc)
