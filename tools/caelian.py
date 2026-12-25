"""남쪽과 서쪽 원경: 팔라티노 동북 대지(비냐 바르베리니)와 첼리오의 클라우디우스 신전 기단. build(gz, 재질사전)
근거와 등급은 docs/caelian.md. 요지:
 - 평면은 Lanciani, Forma Urbis Romae(1901)에서 titus.mp()로 옮김(C). 아래 M()의 좌표는 그 지도 조각의 픽셀(cc1 픽셀 + (1700,100))
 - fgnd 카메라 왼쪽 빈자리는 첼리오가 아니라 서쪽, 팔라티노 동북 모서리다(모델각 185~193도)
 - 옹벽 앞에 세 층의 볼트 방이 붙어 있었다(팔라티노), 북면은 볼트 방 한 줄, 서면은 두 층 아치의 거친 트래버틴, 동면은 큰 벽감(첼리오): C
 - 아치의 크기와 모양, 층 높이, 회랑, 발치 건물, 나무, 땅의 자세한 높이: X
신전 본체는 검수 14의 "기단과 옹벽만"에 따라 넣지 않는다. 콘스탄티누스 개선문(315)과 엘라가발루스 신전(3세기)도 넣지 않는다.
surround.build 뒤에 부른다: X_ground_est의 남서쪽 꼭짓점을 내리고 그 자리를 새 지형(X_southwest_ground_est)으로 덮는다(파일은 고치지 않음)."""
import bpy,numpy as np,math,json,os
from titus import mp,smooth,clump
_J={i["id"]:i["value"] for i in json.load(open(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/reference/dimensions.json"))["items"]};AO,BO=_J["outer_major"]/2,_J["outer_minor"]/2
M=lambda x,y:np.array(mp(x-1700,y-100))
Q=lambda x,y:M(840+x/2,620+y/2)      # 팔라티노 확대판(z1) 픽셀
K=lambda x,y:M(1950+x,1150+y)        # 첼리오 확대판(cla) 픽셀
# 팔라티노: 벽 앞면(볼트 방의 바깥 면) 네 모서리. 대지 높이 20 m = 42.85 m(발굴된 바닥, C) - 광장 약 23 m(04번 문서, 자료끼리 충돌)
PAL=[Q(180,30),Q(1000,400),Q(455,1665),Q(-250,1370)];PALH=20.
# 첼리오: 대지 높이 26 m = 49.00(지도 숫자)/50(위키) - 23
CLA=[K(228,600),K(948,318),K(1330,1240),K(610,1522)];CLAH=26.
CEN=[K(430,325),K(660,240),K(712,378),K(484,470)]                               # 북면 가운데 돌출부
class Acc:
    def __init__(s,gz,mats):s.gz,s.m=gz,mats;s.V={};s.F={};s.U={};s.T={};s.fr((0,0),(1,0))
    def fr(s,a,b,z=0.):
        """벽 좌표: u는 a에서 b로, y는 벽 안쪽(진행 방향의 오른쪽)"""
        a,b=np.array(a,float),np.array(b,float);s.a=a;s.L=np.hypot(*(b-a));s.e=(b-a)/max(s.L,1e-9);s.n=np.array([s.e[1],-s.e[0]]);s.z=z;return s.L
    def add(s,m,v,f,tone=.5,uv=None):
        P=s.V.setdefault(m,[]);k=len(P);P+=[(*(s.a+u*s.e+y*s.n),s.gz+s.z+z) for u,y,z in v];s.F.setdefault(m,[]).extend(tuple(i+k for i in g[::-1]) for g in f)
        uv=uv or [(u+y,z+s.z) for u,y,z in v];s.U.setdefault(m,[]).extend(uv[i] for g in f for i in g[::-1]);s.T.setdefault(m,[]).extend([tone]*len(f))
    def box(s,m,x0,x1,y0,y1,z0,z1,tone=.5):s.add(m,[(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],tone)
    def bay(s,m,u0,u1,z0,h,aw,sp,flat=False,T=.9,D=5.5,tone=.5,ring=True,back=None):
        """한 칸: 아치 뚫린 벽면, 안쪽 옆면, 고리, 뒤의 방"""
        c=(u0+u1)/2;r=aw/2;zt=z0+h;n=13;t=np.linspace(np.pi,0,n);X=c+r*np.cos(t);Z=z0+sp+(r*np.sin(t) if not flat else r*.22*np.sin(t))
        s.add(m,[(u0,0,z0),(c-r,0,z0),(c-r,0,zt),(u0,0,zt)],[(0,1,2,3)],tone);s.add(m,[(c+r,0,z0),(u1,0,z0),(u1,0,zt),(c+r,0,zt)],[(0,1,2,3)],tone)
        s.add(m,[(x,0,z) for x,z in zip(X,Z)]+[(x,0,zt) for x in X],[(j,j+1,n+j+1,n+j) for j in range(n-1)],tone)
        LX=np.r_[c-r,X,c+r];LZ=np.r_[z0,Z,z0];k=n+2;s.add(m,[(x,y,z) for y in(0,T) for x,z in zip(LX,LZ)],[(j+1,j,k+j,k+j+1) for j in range(k-1)],tone*.9,[(z,y) for y in(0,T) for x,z in zip(LX,LZ)])
        if ring:
            w=min(.59,h-sp-r-.05) if not flat else .59;v=[];uv=[]
            for q,o,rr in((0,.0,0),(1,.05,0),(2,.05,w),(3,.0,w)):v+=[(c+(r+rr)*math.cos(a),-o,z0+sp+((r+rr)*math.sin(a) if not flat else r*.22*math.sin(a)+rr)) for a in t];uv+=[((np.pi-a)*(r+.3),rr) for a in t]
            s.add("arch" if m=="brick" else m,v,[(q*n+j,q*n+j+1,(q+1)*n+j+1,(q+1)*n+j) for q in range(3) for j in range(n-1)],.5,uv)
        b=back or m;s.add(b,[(u0,D,z0),(u1,D,z0),(u1,D,zt),(u0,D,zt)],[(0,1,2,3)],.4);s.add(b,[(u0,T,z0),(u0,D,z0),(u0,D,zt),(u0,T,zt),(u1,T,z0),(u1,D,z0),(u1,D,zt),(u1,T,zt)],[(0,1,2,3),(5,4,7,6)],.4);s.add(b,[(u0,.0,z0),(u1,.0,z0),(u1,D,z0),(u0,D,z0)],[(0,1,2,3)],.4);s.add(b,[(u0,T,zt-.02),(u1,T,zt-.02),(u1,D,zt-.02),(u0,D,zt-.02)],[(3,2,1,0)],.4)
    def finish(s,pre):
        for m in s.F:
            me=bpy.data.meshes.new(pre+m);me.from_pydata(s.V[m],[],s.F[m]);me.materials.append(s.m[m]);me.uv_layers.new(name="wall").data.foreach_set("uv",np.array(s.U[m],float).ravel());me.attributes.new("tone","FLOAT","FACE").data.foreach_set("value",np.array(s.T[m],float));bpy.context.scene.collection.objects.link(bpy.data.objects.new(f"X_{pre}{m}_est",me))
def wall(A,p,q,z0,storeys,pitch,mat="brick",D=5.5,rng=None,order=False,par=1.1,skirt=8.,pier=None,cor=(0,0)):
    """storeys: (층 높이, 뚫린 폭, 아치 시작 높이, 평아치?). 층 사이에 낮은 띠, 맨 위에 갓돌. cor: 옆 벽의 방과 겹치는 양 끝 길이(그 칸은 뚫지 않는다)"""
    L=A.fr(p,q,z0);n=max(1,round(L/pitch));w=L/n;z=0.
    A.box(mat,0,L,-.25,D,-skirt,0,.45)
    for h,aw,sp,flat in storeys:
        for i in range(n):
            if i*w<cor[0]-.3 or (i+1)*w>L-cor[1]+.3:A.add(mat,[(i*w,0,z),((i+1)*w,0,z),((i+1)*w,0,z+h),(i*w,0,z+h)],[(0,1,2,3)],float(rng.uniform(.4,.6)));continue
            A.bay(mat,i*w,(i+1)*w,z,h,aw,sp,flat,D=D,tone=float(rng.uniform(.4,.6)))
        z+=h;A.box("stone" if mat=="stone" else mat,-.15,L+.15,-.20,.1,z-.34,z-.02,.62)
        if order:
            for i in range(n+1):u=np.clip(i*w,.45,L-.45);A.box("stone",u-.45,u+.45,-.28,.05,z-h,z-.75,.5);A.box("stone",u-.6,u+.6,-.40,.05,z-.75,z-.34,.6)
    if pier:   # 방 사이 벽이 앞으로 나온 끝(지도의 T자 평면, C). 나온 길이와 높이는 X
        pw,po,ph=pier
        for i in range(n+1):u=np.clip(i*w,pw/2,L-pw/2);A.box(mat,u-pw/2,u+pw/2,-po,.05,-skirt,ph,float(rng.uniform(.4,.65)));A.add("stone",[(u-pw/2-.04,-po-.08,ph),(u+pw/2+.04,-po-.08,ph),(u+pw/2+.04,.02,ph+po*.9),(u-pw/2-.04,.02,ph+po*.9)],[(0,1,2,3)],.4);A.add(mat,[(u-pw/2,-po,ph),(u-pw/2,0,ph),(u-pw/2,0,ph+po*.85),(u+pw/2,-po,ph),(u+pw/2,0,ph),(u+pw/2,0,ph+po*.85)],[(0,1,2),(5,4,3)],.5)
    A.box(mat,0,L,0,.7,z,z+par,.5);x=0.
    while x<L:e=min(L,x+rng.uniform(1.2,2.2));A.box("stone",x+.015,e-.015,-.22,.85,z+par,z+par+.26,.5);x=e
    return z+par
def tiles(A,p,q,y0,y1,z0,z1,rng,step=.9):
    """기와 지붕 한 면(p-q 방향 벽 좌표, y0 처마 높이 z0 -> y1 용마루 높이 z1). 폭 0.9 m 판마다 밝기가 다름"""
    L=A.fr(p,q);n=max(1,round((L+.8)/step));e=np.linspace(-.4,L+.4,n+1);k=5;yy=np.linspace(y0,y1,k+1);zz=np.linspace(z0,z1,k+1)
    for a,b in zip(e[:-1],e[1:]):
        for i in range(k):d=rng.uniform(0,.035);A.add("roof",[(a,yy[i],zz[i]+d+.05),(b-.05,yy[i],zz[i]+d+.05),(b-.05,yy[i+1],zz[i+1]+d),(a,yy[i+1],zz[i+1]+d)],[(0,1,2,3)],float(rng.uniform(.25,.75)))
        A.add("roof",[(b-.13,y0-.03,z0+.13),(b+.03,y0-.03,z0+.13),(b+.03,y1,z1+.13),(b-.13,y1,z1+.13),(b-.13,y0-.03,z0),(b+.03,y0-.03,z0)],[(0,1,2,3),(4,5,1,0)],float(rng.uniform(.4,.7)))
def block(A,p,q,D,z0,storeys,pitch,rng,roofh=2.6):
    """길가 건물(X): 앞면에 아치 칸, 옆과 뒤는 벽, 맞배지붕"""
    H=sum(s[0] for s in storeys);wall(A,p,q,z0,storeys,pitch,D=D*.5,rng=rng,par=.5);L=A.fr(p,q,z0);H+=.5
    A.box("brick",0,L,D-.6,D,-6,H,.45);A.box("brick",-.02,.6,.02,D,-6,H,.5);A.box("brick",L-.6,L+.02,.02,D,-6,H,.5)
    for u in(0,L):A.add("brick",[(u,0,H),(u,D,H),(u,D/2,H+roofh)],[(0,1,2),(2,1,0)],.5)
    P=np.array(p);tiles(A,p,q,-.7,D/2,z0+H+.0,z0+H+roofh,rng);b=A.a+D*A.n;tiles(A,b+A.e*L,b,-.7,D/2,z0+H,z0+H+roofh,rng)
def inside(P,X,Y):
    r=np.ones(X.shape,bool)
    for i in range(len(P)):a,b=P[i],P[(i+1)%len(P)];r&=((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))<=0
    return r
def edge(P,X,Y,val):
    """바깥 점에서 가장 가까운 변까지의 거리와, 둘레를 따라 부드럽게 이은 변의 값"""
    D=[];n=len(P)
    for i in range(n):a,b=np.array(P[i]),np.array(P[(i+1)%n]);e=b-a;t=np.clip(((X-a[0])*e[0]+(Y-a[1])*e[1])/(e@e),0,1);D.append(np.hypot(X-a[0]-t*e[0],Y-a[1]-t*e[1]))
    D=np.array(D);d=D.min(0);w=np.exp(-(D-d)/9.);w/=w.sum(0);return d,[sum(w[i]*v[i] for i in range(n)) for v in val]
def build(gz,mats,parts=("palatine","caelian")):
    from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc
    from scipy.interpolate import LinearNDInterpolator
    sc=bpy.context.scene;rg=np.random.default_rng(1407)
    # ---- 땅
    a=np.radians(np.arange(150,342.01,.5));r=np.r_[np.arange(58,300,2.2),np.geomspace(303,880,46)];Rr,Aa=np.meshgrid(r,a,indexing="ij");X,Y=(AO+Rr)*np.cos(Aa),(BO+Rr)*np.sin(Aa)
    go=bpy.data.objects.get("X_ground_est");base=np.zeros_like(X)
    if go:
        v=np.array([q.co[:] for q in go.data.vertices]);base=np.nan_to_num(LinearNDInterpolator(v[:,:2],v[:,2])(X,Y),nan=gz)-(gz-.05)
        va=np.degrees(np.arctan2(v[:,1]/BO,v[:,0]/AO))%360;rr=np.hypot(v[:,0],v[:,1])-AO*BO/np.hypot(BO*np.cos(np.arctan2(v[:,1],v[:,0])),AO*np.sin(np.arctan2(v[:,1],v[:,0])))
    N2=(1200,1200);fl=lambda s:(lambda q:q/q.std())(gf(rg.normal(size=N2),s,mode="wrap"));S=lambda q:mc(q,[(X+900)%N2[0],(Y+1400)%N2[1]],order=1,mode="wrap");n1,n2,n3=S(fl(30)),S(fl(9)),S(fl(3))
    # 변의 순서: 북, 동, 남, 서. fv 벽 밑의 땅 높이, run 그 높이가 0이 되는 거리
    ip,ic=inside(PAL,X,Y),inside(CLA,X,Y);dp,(fp,rp_)=edge(PAL,X,Y,((1.4,3.2,22.,23.),(50,27,190,260)));dc,(fc,rc_)=edge(CLA,X,Y,((8.,9.,23.5,13.),(31,31,330,38)))
    fall=lambda d,R:(1-np.clip(d/R,0,1))**1.25*(1-.25*np.clip(d/R,0,1));Hp,Hc=fp*fall(dp,rp_),fc*fall(dc,rc_)
    H=np.maximum(Hp,Hc)+.35*np.minimum(Hp,Hc);am=np.clip(H/5,0,1);H=H+am*(n1*.8+n2*.35+n3*.12)
    far=smooth(Rr,330,560);H=H*(1-far)+base*.8*far
    ed=smooth(np.degrees(Aa),150,162)*(1-smooth(np.degrees(Aa),328,342))*smooth(Rr,58,78)*(1-smooth(Rr,700,880));H=H*ed+base*(1-ed)+(-.04)*(1-ed)+.03*ed
    H=np.where(ip,-3.,H);H=np.where(ic,-3.,H);ib=ip|ic
    if go:   # 새 지형이 솟거나 옛 언덕이 있던 안쪽 꼭짓점만 내린다. 광장의 용암석 포장은 그대로 두고 새 지형을 그 밑에 넣는다
        i_=np.clip(np.interp(rr,r,np.arange(len(r))).round().astype(int),0,len(r)-1);j_=np.clip(((np.radians(va)-a[0])/(a[1]-a[0])).round().astype(int),0,len(a)-1)
        k=(va>154)&(va<338)&(rr>62)&(rr<760)&((H[i_,j_]>.5)|(base[i_,j_]>.2)|ib[i_,j_])
        for i in np.where(k)[0]:go.data.vertices[int(i)].co.z-=12
        go.data.update()
    H=H-.35*(1-smooth(H,.05,.45))*(1-smooth(base,.05,.3))*(~ib)
    # 두 언덕 사이 큰길(지도의 포장 띠, C): 흙과 용암석이 드러난 띠
    st=[M(1690,1160),M(1655,1330),M(1590,1700),M(1500,2300)];sd=np.full(X.shape,1e9)
    for p,q in zip(st[:-1],st[1:]):e=q-p;t=np.clip(((X-p[0])*e[0]+(Y-p[1])*e[1])/(e@e),0,1);sd=np.minimum(sd,np.hypot(X-p[0]-t*e[0],Y-p[1]-t*e[1]))
    path=np.maximum(smooth(-H,-1.6,-.5)*.95*smooth(-Rr,-150,-95),smooth(-sd,-8,-5.5));path=np.where(ib,1,path)
    nr,na=X.shape;i,j=np.mgrid[0:nr-1,0:na-1];k=(i*na+j).ravel();me=bpy.data.meshes.new("southwest_ground");me.from_pydata(np.c_[X.ravel(),Y.ravel(),(gz-.05+H).ravel()].tolist(),[],np.c_[k,k+na,k+na+1,k+1].tolist());me.materials.append(mats["slope"]);me.shade_smooth()
    if me.polygons[0].normal.z<0:me.flip_normals()
    me.attributes.new("path","FLOAT","POINT").data.foreach_set("value",path.ravel().astype(np.float32));me.attributes.new("wet","FLOAT","POINT").data.foreach_set("value",np.clip(-n2*.4,-1,1).ravel().astype(np.float32));sc.collection.objects.link(bpy.data.objects.new("X_southwest_ground_est",me))
    # ---- 식생 원형(X): 상록 관목과 작은 나무. 종은 밝히지 않는다
    L=mats["leaf"];SH=[clump(f"X_swshrub{q}",L,rg,[(rg.normal(0,.5),rg.normal(0,.5),rg.uniform(.25,.8),rg.uniform(.35,.75),.8) for _ in range(6)],900,.11) for q in range(4)]
    TR=[]
    for q in range(5):h=rg.uniform(5.5,8);TR.append(clump(f"X_swtree{q}",L,rg,[(rg.normal(0,h*.17),rg.normal(0,h*.17),h*rg.uniform(.42,.88),h*rg.uniform(.12,.20),.85) for _ in range(20)],6500,.17,(h*.028,h*.6)))
    def put(ms,x,y,z,s0,s1):o=bpy.data.objects.new("X_swveg_est",ms[rg.integers(len(ms))]);k_=rg.uniform(s0,s1);o.location=(x,y,z);o.scale=(k_*rg.uniform(.85,1.15),k_*rg.uniform(.85,1.15),k_);o.rotation_euler=(0,0,rg.uniform(0,6.28));sc.collection.objects.link(o)
    w=(~ib)*np.clip(H/2.5-.1,0,1)*(np.clip(.35+.5*n1+.45*n2,0,1.5)**2+.12)*(path<.3)*(Rr<600)*np.gradient(r)[:,None]*(AO+Rr);fr=[]
    for c in(BL_E(),CEN):fr.append(inside(c,X,Y)|(edge(c,X,Y,((1,)*len(c),))[0]<2.5))
    w=np.where(fr[0]|fr[1],0,w).ravel();w/=w.sum()
    for t in rg.choice(len(w),4200,p=w):put(SH,X.flat[t]+rg.uniform(-.8,.8),Y.flat[t]+rg.uniform(-.8,.8),gz-.2+H.flat[t],.6,2.4)
    for t in rg.choice(len(w),900,p=w):put(TR,X.flat[t]+rg.uniform(-.8,.8),Y.flat[t]+rg.uniform(-.8,.8),gz-.5+H.flat[t],.55,1.1)
    def top(P,z,pre,ins,rows,step,prob,tr=(.85,1.35)):
        """대지 윗면과 정원 나무(줄 맞춤, X)"""
        c=sum(P)/len(P);me=bpy.data.meshes.new(pre);me.from_pydata([(*(p+(c-p)*.004),gz+z) for p in P[::-1]],[],[tuple(range(len(P)))]);me.materials.append(mats["slope"]);sc.collection.objects.link(bpy.data.objects.new(f"X_{pre}_est",me))
        e=P[1]-P[0];LX=np.hypot(*e);e/=LX;n=np.array([e[1],-e[0]]);LY=abs((P[2]-P[1])@n)
        for u in np.arange(ins,LX-ins,step):
            for v_ in np.r_[[ins+q*step for q in range(rows)],[LY-ins-q*step for q in range(rows)]] if rows else []:
                if rg.random()<prob:p=P[0]+u*e+v_*n+rg.normal(0,.35,2);put(TR,p[0],p[1],gz+z-.1,tr[0],tr[1])
        for v_ in np.arange(ins+rows*step,LY-ins-rows*step,step):
            for u in np.r_[[ins+q*step for q in range(rows)],[LX-ins-q*step for q in range(rows)]]:
                if rg.random()<prob:p=P[0]+u*e+v_*n+rg.normal(0,.35,2);put(TR,p[0],p[1],gz+z-.1,tr[0],tr[1])
    if "palatine" in parts:
        A=Acc(gz,mats);P=PAL;S3=lambda z,aw,a3:(lambda h:[(h*.42,aw,h*.42-aw/2-1.05,False),(h*.34,aw*.86,h*.34-aw*.43-1.0,False),(h*.24,a3,h*.24-1.35,True)])(PALH-z)   # 세 층(C). 위로 갈수록 낮아지는 비율과 맨 위의 평아치 창은 X
        wall(A,P[0],P[1],0.,S3(0,4.6,2.),7.0,D=8.5,rng=rg,pier=(1.3,1.0,14.6));wall(A,P[1],P[2],2.2,S3(2.2,2.8,1.4),4.5,D=5.7,rng=rg,pier=(1.05,.9,12.8),cor=(8.5,0))            # 북: 칸 7 m, 동: 칸 4.5 m(지도, C)
        wall(A,P[2],P[3],PALH-1.,[(1.,.01,.4,False)],40,rng=rg,skirt=14)
        for p,q in((P[0],P[1]),(P[1],P[2])):    # 대지 둘레 회랑(있었다는 것 C, 모양 X): 바깥은 막힌 벽, 지붕
            LL=A.fr(p,q,PALH);A.box("stucco",.1,LL-.1,1.6,2.2,0,4.6,.55);A.box("stone",0,LL,1.45,2.3,4.6,4.9,.5);tiles(A,p,q,1.0,8.6,PALH+4.95,PALH+7.1,rg)
            A.fr(p,q,PALH);n=int(LL/3.2)
            for i in range(n+1):u=1.8+i*(LL-3.6)/n;A.box("stucco",u-.28,u+.28,7.4,7.96,0,4.4,.5)
            A.box("stucco",.1,LL-.1,7.35,8.0,4.4,4.95,.5)
        # 발치: 하드리아누스 때 북쪽 길가에 지은, 길 쪽으로 방이 난 상업 건물(C, 크기와 층수 X)
        block(A,Q(700,30),Q(1190,190),15.,.9,[(5.2,3.3,2.7,False),(3.9,1.5,2.1,False)],5.6,rg)
        # 동쪽 발치의 검은 벽 자리(지도 C, 연대 모름): 두 층 집 한 채(X)
        E=BL_E();block(A,E[0],E[1],9.,1.2,[(4.2,2.3,2.3,False),(3.4,1.1,1.8,False)],4.2,rg,1.7)
        A.finish("palatine_");top(P,PALH,"palatine_garden",13,3,7.5,.8,(1.15,1.9))
    if "caelian" in parts:
        A=Acc(gz,mats);P=CLA;h=(CLAH-7.)/2
        wall(A,P[0],P[1],7.,[(h,4.0,h-3.4,False)]*2,6.6,D=6.,rng=rg)                                                      # 북: 볼트 방 한 줄(C), 두 층은 X
        wall(A,P[1],P[2],8.,[(CLAH-8.,9.,CLAH-8.-7.2,False)],24.5,D=5.,rng=rg)                                            # 동: 큰 벽감 간격 약 25 m(지도 C), 둥근 벽감은 상자꼴로 줄임
        wall(A,P[2],P[3],22.,[(CLAH-22.,.01,1.,False)],60,rng=rg)
        wall(A,P[3],P[0],12.5,[(6.6,3.3,4.6,True),(6.9,3.5,3.6,False)],6.9,mat="stone",D=6.,rng=rg,order=True,cor=(0,6.))             # 서: 아래 평아치, 위 둥근 아치, 도리스식 벽기둥(C)
        C=CEN;hc=13.5;
        for p,q,co in((C[0],C[1],(0,0)),(C[1],C[2],(5.,0)),(C[3],C[0],(0,5.))):wall(A,p,q,2.,[(7.3,3.9,4.2,False),(hc-7.3,3.2,3.4,False)],7.4,rng=rg,D=5.,cor=co)
        A.fr((0,0),(1,0));me=bpy.data.meshes.new("cen");me.from_pydata([(*p,gz+2.+hc+.15) for p in C[::-1]],[],[(0,1,2,3)]);me.materials.append(mats["ground"]);sc.collection.objects.link(bpy.data.objects.new("X_caelian_centre_est",me))
        A.finish("caelian_");top(P,CLAH,"caelian_garden",9,3,7.5,.8)
def BL_E():a,b=Q(1165,850),Q(1130,1060);n=(b-a)/np.hypot(*(b-a));n=np.array([n[1],-n[0]]);return [a,b,b+9*n,a+9*n]
if __name__=="__main__":
    c=np.array([146,-66.])
    for n,P in(("팔라티노 북서,북동,남동,남서",PAL),("첼리오 북서,북동,남동,남서",CLA)):
        for p in P:d=p-c;print(n,p.round(1),"중심 거리 %.0f 모델각 %.0f"%(np.hypot(*p),math.degrees(math.atan2(p[1],p[0]))%360),"| fgnd에서 거리 %.0f 방향 %.1f"%(np.hypot(*d),math.degrees(math.atan2(d[1],d[0]))%360))
        print("  변 길이",[round(float(np.hypot(*(P[i]-P[(i+1)%4]))),1) for i in range(4)])
