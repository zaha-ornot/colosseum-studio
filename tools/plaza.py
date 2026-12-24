"""광장 바깥 띠: 경계석(cippi)과 쇠막대, 용암석 포장. titus.py가 부른다. 이름은 모두 X_
[경계석 근거] 같은 1895년 발굴을 적은 두 글(원문의 글자판 확인. 따로 잰 값인지 모르므로 완전히 독립된 두 자료는 아님)
 NS = Notizie degli scavi 1895, 101쪽: 높이 1,73 x 0,70 x 0,[0]0(깨진 글자), 간격 3,40, 윗면 반원, 경기장 쪽에 네모 구멍 8개(위 4, 아래 4), 쇠막대(spranghe di ferro)
 BC = Bullettino della Commissione archeologica comunale 1895, 118쪽: 높이 1,75, 폭 0,76, 두께 0,60, 간격 3,40, 같은 돌에서 깎은 네모 촉으로 포장 판석에 끼움, 위 4 아래 4의 홈
 채택: 폭 0.70(BC의 0,76은 글자판 오독일 수 있음), 두께 0.60, 높이 1.75. 5개만 발견, 둘레 전체로 잇는 것은 두 글의 "전부 둘러막음"에 따름(C)
 Platner 1911은 청동 고리에 나무 막대로 적음: 발굴자의 쇠막대를 따름(C)
 X: 구멍의 정확한 자리와 크기, 막대 높이와 굵기, 처짐, 구멍 두 개에 박은 꺾쇠(구멍 4개 = 막대 끝 2 x 꺾쇠 다리 2라는 해석), 깨짐, 기울기, 때, 축 출입구 앞 틈
[용암석 근거] NS: "grandi poligoni di selce"(큰 다각형) A. 크기 0.5~1.4 m는 지시값(Middleton 1892 II: 큰 돌 약 1.2 x 0.9 m). 이음은 Middleton 1892 II의 '이음이 매우 정밀했다'를 따라 5~12 mm로 맞물림(폭 수치, 닳은 모서리 반지름 1~2.5 cm, 5% 이하의 벌어진 자리는 X)"""
import bpy,numpy as np,math,os
from mathutils import Matrix,Vector
from scipy.ndimage import map_coordinates
HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));TL=24.;W,D,H=.70,.60,1.75;ZB=(.45,1.20);HX=(.10,.22);HZ=.062;HS=.021;NV=16
def mesh(name,v,f,mat,at=None,ang=40):
    v=np.asarray(v,np.float32);f=np.asarray(f,np.int32);me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set("co",v.ravel());me.loops.add(f.size);me.loops.foreach_set("vertex_index",f.ravel());me.polygons.add(len(f));me.polygons.foreach_set("loop_start",np.arange(0,f.size,f.shape[1],dtype=np.int32));me.update(calc_edges=True)
    if at is not None:me.attributes.new("chip","FLOAT","POINT").data.foreach_set("value",np.asarray(at,np.float32))
    me.materials.append(mat);me.shade_smooth()
    if ang:me.set_sharp_from_angle(angle=math.radians(ang))
    return me
class Noise:
    def __init__(s,g):s.L=g.normal(size=(32,32,32))
    def __call__(s,p,sc):return map_coordinates(s.L,(np.asarray(p)*sc).T+7.3,order=1,mode="grid-wrap")
def stone_mesh(k,g,mat,H=1.75):
    """가로 단면을 쌓은 돌. 구멍 8개는 실제로 파고, 모서리는 닳고 조각이 떨어져 나간다"""
    nz=Noise(g);r=g.uniform(.008,.022);R_=W/2;zs=H-R_;st=.021
    hz=[z+s*HZ+e for z in ZB for s in(-1,1) for e in(-HS-.001,-HS+.001,HS-.001,HS+.001)];hx=[a*(x+e) for x in HX for a in(-1,1) for e in(-HS-.001,-HS+.001,HS-.001,HS+.001)]
    Z=np.arange(-.08,zs,st);Z=np.sort(np.r_[[z for z in Z if min(abs(z-q) for q in hz)>.007],hz]);th=np.linspace(0,np.pi/2-.012,int(R_*np.pi/2/st));lev=[(z,R_) for z in Z]+[(zs+R_*math.sin(t),R_*math.cos(t)) for t in th]
    ed=[0,.004,.009,.016,.026];X=np.arange(-R_+.04,R_-.03,st);X=[x for x in X if min(abs(x-q) for q in hx)>.007];X=np.sort(np.r_[X,hx,[-R_+e for e in ed],[R_-e for e in ed]])/R_;Y=np.r_[[-D/2+e for e in ed[1:]],np.arange(-D/2+.042,D/2-.03,st),[D/2-e for e in ed[:0:-1]]]
    loop=[(x,D/2) for x in X]+[(1.,y) for y in Y[::-1]]+[(x,-D/2) for x in X[::-1]]+[(-1.,y) for y in Y];lx=np.array([q[0] for q in loop]);ly=np.array([q[1] for q in loop]);n=len(loop);front=np.zeros(n,bool);front[:len(X)]=True
    P=[];N_=[]
    for z,w in lev:
        x=lx*w;y=ly.copy();rr=min(r,w*.9);dx=w-abs(x);dy=D/2-abs(y);c=(dx<rr)&(dy<rr);vx=rr-dx;vy=rr-dy;l=np.hypot(vx,vy)+1e-9;x=np.where(c,np.sign(x)*(w-rr+vx/l*rr),x);y=np.where(c,np.sign(y)*(D/2-rr+vy/l*rr),y)
        up=max(0,(z-zs)/R_);side=(abs(lx)>.999);nx=np.where(side,np.sign(lx)*math.sqrt(max(0,1-up*up)),0);ny=np.where(~side,np.sign(ly),0);nzv=np.where(side,up,0);P.append(np.c_[x,y,np.full(n,z)]);N_.append(np.c_[nx,ny,nzv])
    P=np.concatenate(P);N_=np.concatenate(N_);Q=P.copy()
    Q-=N_*(np.clip(nz(P,9.)*.0022+nz(P,24.)*.0012+nz(P,3.1)*.0025,-.002,.012)+.001)[:,None]
    pt=nz(P*[1,1,2.6],13.);Q-=N_*(np.clip(pt-1.55,0,.8)*.017)[:,None]           # 큰 구멍
    ar=np.where((abs(abs(P[:,1])-D/2)<.03)&(np.hypot(np.maximum(0,0),1)>0)&((abs(abs(P[:,0])-R_)<.03)|(P[:,2]>zs)))[0];ar=ar[P[ar,2]>.0]
    for q in range(g.integers(9,20)):
        e=P[g.choice(ar)];d=min(.085,.008+g.exponential(.013));L=d*g.uniform(1.8,4.2)
        if q==0 and k%3==0:d=g.uniform(.06,.11);L=d*2.1
        up=e[2]>zs;a=math.asin(np.clip((e[2]-zs)/R_,0,1)) if up else 0;o=np.array([np.sign(e[0])*math.cos(a),np.sign(e[1])*g.uniform(.7,1.6),math.sin(a)+g.uniform(-.5,.5)]);o/=np.linalg.norm(o);v=P-e;s=v@o;t2=(v*v).sum(1)-s*s;t=s+d*(1-t2/(L*L))+nz(P,17.)*d*.10;h=t>0;m_=h&(t2<L*L*1.2);Q[m_]-=o*(t[m_]*np.clip(1.,0,1))[:,None]
    chip=np.linalg.norm(Q-P,axis=1)
    m=len(lev)
    fr=np.tile(front,m)
    for z in ZB:
        for s in(-1,1):
            for x in HX:
                for a in(-1,1):h=fr&(abs(P[:,2]-z-s*HZ)<HS)&(abs(P[:,0]-a*x)<HS);Q[h,1]-=.042;chip[h]=-1.
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]
    top=(m-1)*n;b=len(X);yn=len(Y);F+=[(top+b+q,top+b+q+1,top+2*b+2*yn-2-q,top+2*b+2*yn-1-q) for q in range(yn-1)]
    return mesh(f"X_cippus_{k}_est",Q,np.array(F)[:,::-1],mat,chip,55)
def staple_mesh(k,g,mat):
    """막대를 덮어 두 구멍에 박은 꺾쇠 네 개"""
    v=[];f=[]
    for z in ZB:
        for a in(-1,1):
          for hx in HX:
            if g.random()<.06:continue
            o=.040+g.uniform(0,.004);w=g.uniform(.012,.016);t=.006;zc=z+g.normal(0,.002);x=a*hx+g.normal(0,.002);y0=D/2;ln=[(-.036,-HZ),(o*.55,-HZ+.002),(o*.9,-HZ+.014),(o,-HZ*.35),(o,HZ*.35),(o*.9,HZ-.014),(o*.55,HZ-.002),(-.036,HZ)]
            b=len(v)
            for i,(yy,zz) in enumerate(ln):
                p=ln[max(0,i-1)];q=ln[min(len(ln)-1,i+1)];ty,tz=q[0]-p[0],q[1]-p[1];l=math.hypot(ty,tz);ny,nz_=tz/l*t,-ty/l*t
                v+=[(x-w,y0+yy,zc+zz),(x+w,y0+yy,zc+zz),(x+w,y0+yy+ny,zc+zz+nz_),(x-w,y0+yy+ny,zc+zz+nz_)]
            f+=[(b+i*4+j,b+i*4+(j+1)%4,b+i*4+4+(j+1)%4,b+i*4+4+j) for i in range(len(ln)-1) for j in range(4)]
    return mesh(f"X_staple_{k}_est",v,f,mat,None,40)
def collar_mesh(k,g,mat):
    n=72;t=np.linspace(0,2*np.pi,n,endpoint=False);c,s=np.cos(t),np.sin(t);q=1/np.maximum(abs(c)/(W/2),abs(s)/(D/2));nn=Noise(g);v=[]
    for off,h in((-.03,1.),(.012,.8),(.35,.28),(1.,-.35)):
        a=np.c_[c,s,0*s+off];o=off if off<.02 else .012+off*np.clip(.05+.085*nn(a,2.3),.012,.30);z=.013*h*np.clip(1+.9*nn(np.c_[c,s,0*s],2.6),.05,2.8)-(.012 if off>.9 else 0);v+=[(x*(r+w),y*(r+w),zz) for x,y,r,w,zz in zip(c,s,q,np.broadcast_to(o,(n,)),z)]
    return mesh(f"X_collar_{k}_est",v,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(3) for j in range(n)],mat,None,0)
def cippi(AO,BO,gz,pave,mats):
    sc=bpy.context.scene;g=np.random.default_rng(1895);col=sc.collection.objects;ed=2.15+pave-.35;ea,eb=AO+ed,BO+ed;tt=np.linspace(0,2*np.pi,20001);per=np.r_[0,np.cumsum(np.hypot(np.diff(ea*np.cos(tt)),np.diff(eb*np.sin(tt))))];n=int(round(per[-1]/3.40));A=np.interp(np.arange(n)*per[-1]/n+g.normal(0,.035,n),per,tt)
    ST=[stone_mesh(k,g,mats["cippus"],1.75+float(np.clip(g.normal(0,.026),-.055,.04))) for k in range(NV)];SP=[staple_mesh(k,g,mats["rust"]) for k in range(6)];CO=[collar_mesh(k,g,mats["dust"]) for k in range(7)];MX=[];seq=[]
    while len(seq)<n:
        p=list(g.permutation(NV))
        if seq and p[0] in seq[-4:]:continue
        seq+=p
    for i,a in enumerate(A):
        x,y=ea*math.cos(a),eb*math.sin(a);nx,ny=x/ea**2,y/eb**2;l=math.hypot(nx,ny);nx/=l;ny/=l
        if min(abs(x),abs(y))<4.:MX.append(None);continue
        base=Matrix(((-ny,-nx,0,x+nx*g.normal(0,.012)),(nx,-ny,0,y+ny*g.normal(0,.012)),(0,0,1,gz),(0,0,0,1)));big=2.2 if g.random()<.12 else 1.
        M=base@Matrix.Rotation(g.normal(0,.020),4,"Z")@Matrix.Rotation(g.normal(0,.016)*big,4,"X")@Matrix.Rotation(g.normal(0,.015)*big,4,"Y")@Matrix.Diagonal((1+g.normal(0,.010),1+g.normal(0,.012),1+g.normal(0,.0015),1));MX.append(M)
        o=bpy.data.objects.new("X_cippus_est",ST[seq[i]]);o.matrix_world=M;col.link(o)   # 거울 뒤집기는 음의 배율이라 쓰지 않는다
        o=bpy.data.objects.new("X_staple_est",SP[g.integers(6)]);o.matrix_world=M;col.link(o);o=bpy.data.objects.new("X_collar_est",CO[g.integers(7)]);o.matrix_world=base@Matrix.Rotation(math.pi*g.integers(2),4,"Z");col.link(o)
    v=[];f=[];NS=8
    for i in range(n):
        a,b=MX[i],MX[(i+1)%n]
        if a is None or b is None:continue
        for z in ZB:
            y=D/2+.021;pa=[a@Vector((q,y,z)) for q in(.045,.20,.34)];pb=[b@Vector((q,y,z)) for q in(-.34,-.20,-.045)];s=g.uniform(.001,.005);bow=g.normal(0,.002)      # 자중 처짐 계산: 3~4 cm 각쇠, 3.0~3.4 m에서 1~9 mm
            if g.random()<.05:s+=g.uniform(.008,.022);bow+=g.normal(0,.018)      # 드물게 부딪혀 휜 막대(X)
            sk=g.uniform(.38,.62);d=pb[0]-pa[2];ln=pa[:]
            for u in np.linspace(0,1,19)[1:-1]:
                e=u/sk*.5 if u<sk else .5+(u-sk)/(1-sk)*.5;h=4*e*(1-e);ln.append(pa[2]+d*u+Vector((-d.y,d.x,0)).normalized()*(h*bow+g.normal(0,.0003))-Vector((0,0,h*s+g.normal(0,.0003))))
            ln+=pb;k0=len(v);r0=g.uniform(.0145,.0195);tw=g.uniform(-.15,.15)
            for j,p in enumerate(ln):
                t=(ln[min(j+1,len(ln)-1)]-ln[max(j-1,0)]).normalized();sd=t.cross(Vector((0,0,1))).normalized();up=sd.cross(t);r=r0*(1+g.normal(0,.025))
                for q in range(NS):an=math.pi/8+q*math.pi/4+tw;k_=1.08 if q%2 else 1.;v.append(p+sd*(math.cos(an)*r*k_)+up*(math.sin(an)*r*k_))
            m=len(ln);f+=[(k0+j*NS+q,k0+j*NS+(q+1)%NS,k0+(j+1)*NS+(q+1)%NS,k0+(j+1)*NS+q) for j in range(m-1) for q in range(NS)]
            for e,sg in((k0,-1),(k0+(m-1)*NS,1)):f+=[tuple((e+q for q in((0,1,2,7),(2,3,6,7),(3,4,5,6))[w][::sg])) for w in range(3)]
    col.link(bpy.data.objects.new("X_bars_est",mesh("X_bars_est",v,f,mats["rust"],None,38)))
# ---------- 용암석: 크기가 섞인 거듭제곱 보로노이를 휘게 해서 맞물린 윤곽을 만들고 24 m로 되풀이
NF=2048
def layout():
    g=np.random.default_rng(312);C=np.zeros((0,2));R=np.zeros(0);wrap=lambda d:d-TL*np.round(d/TL)
    for rr,tries in((.66,260),(.56,500),(.47,900),(.39,2200),(.32,5000),(.265,9000)):
        for p in g.uniform(0,TL,(tries,2)):
            r=rr*g.uniform(.92,1.06)
            if len(R)==0 or np.all(np.hypot(*wrap(C-p).T)>.93*(R+r)):C=np.r_[C,[p]];R=np.r_[R,r]
    return C,R,g.uniform(size=(len(R),4)),g.normal(0,.005,(len(R),2))
def fields():
    """되풀이되는 잡음: 윤곽을 휘는 변위(x,y)와 이음이 벌어진 자리(m)"""
    g=np.random.default_rng(77);k=np.fft.fftfreq(NF,1/NF);kr=np.hypot(k[:,None],k[None,:]);out=[]
    for lo,hi,am in((16,60,.0135),(16,60,.0135),(70,190,.0022),(70,190,.0022),(5,24,1.)):
        a=np.fft.ifft2(np.fft.fft2(g.normal(size=(NF,NF)))*((kr>lo)&(kr<hi))/np.maximum(kr,1)).real;out.append(a/a.std()*am)
    return out[0]+out[2],out[1]+out[3],.024*np.clip((out[4]-1.72)/.5,0,1)       # 정규분포의 약 4%
def samp(a,p):return map_coordinates(a,(np.asarray(p)[...,::-1]/TL*NF-.5).reshape(-1,2).T,order=1,mode="grid-wrap").reshape(np.shape(p)[:-1])
def tex(force=False):
    d=HERE+"/new_assets/selce/"
    if os.path.exists(d+"id2.png") and not force:return d
    from scipy.spatial import cKDTree
    from PIL import Image
    os.makedirs(d,exist_ok=True);C,R,U,G=layout();wx,wy,wd=fields();n=NF;off=np.array([(i,j) for i in(-1,0,1) for j in(-1,0,1)])*TL;P=(C[None]+off[:,None]).reshape(-1,2);RR=np.tile(R,9);I=np.tile(np.arange(len(R)),9);k=(P>-2.5).all(1)&(P<TL+2.5).all(1);P,RR,I=P[k],RR[k],I[k];T=cKDTree(P);h=np.zeros((n,n),np.uint16);im=np.zeros((n,n,3),np.uint8);x=(np.arange(n)+.5)/n*TL
    for a in range(0,n,256):
        q0=np.stack(np.meshgrid(x,x[a:a+256]),-1).reshape(-1,2);q=q0
        for _ in range(3):q=q0-np.c_[samp(wx,q),samp(wy,q)]
        d2,j=T.query(q,12);pw=d2**2-RR[j]**2;b=np.argmin(pw,1);r=np.arange(len(q));s=j[r,b];p0=pw[r,b];sep=np.hypot(*(P[j]-P[s][:,None]).transpose(2,0,1));sep[r,b]=1;e=(pw-p0[:,None])/(2*sep);e[r,b]=9;e=e.min(1)-samp(wd,q)
        t=I[s];dl=q-P[s];z=.018*(1-np.exp(-np.maximum(e-.004,0)/.012))-.008*(dl**2).sum(1)+(dl*G[t]).sum(1);h[a:a+256]=np.clip((z+.03)/.10*65535,0,65535).reshape(-1,n);im[a:a+256]=np.c_[U[t,0]*255,U[t,1]*255,np.clip(e/.10+.2,0,1)*255].reshape(-1,n,3)
    Image.fromarray(h[::-1]).save(d+"h2.png");Image.fromarray(im[::-1]).save(d+"id2.png");return d
def stones():
    """돌마다 (점, 면). 이웃과 나누는 변의 점을 똑같이 잡아 휘어도 꼭 맞물린다"""
    C,R,U,G=layout();wx,wy,wd=fields();n=len(R);off=np.array([(i,j) for i in(-1,0,1) for j in(-1,0,1)])*TL;P=(C[None]+off[:,None]).reshape(-1,2);RR=np.tile(R,9);g=np.random.default_rng(7);OUT=[]
    for i in range(n):
        d=P-C[i];l=np.hypot(*d.T);k=(l>1e-6)&(l<3.2);d,l=d[k],l[k];m=d/l[:,None];b=(l*l+R[i]**2-RR[k]**2)/(2*l);poly=[(-3.,-3.),(3.,-3.),(3.,3.),(-3.,3.)]
        for mm,bb in zip(m,b):                                                       # 반평면으로 잘라 정확한 꼭짓점을 구한다
            nw=[]
            for a,c in zip(poly,poly[1:]+poly[:1]):
                fa,fc=a[0]*mm[0]+a[1]*mm[1]-bb,c[0]*mm[0]+c[1]*mm[1]-bb
                if fa<=0:nw.append(a)
                if fa*fc<0:t=fa/(fa-fc);nw.append((a[0]+(c[0]-a[0])*t,a[1]+(c[1]-a[1])*t))
            poly=nw
        q=np.array(poly);q=q[np.hypot(*(q-np.roll(q,1,0)).T)>.004];pts=[];cor=[]
        for a,c in zip(q,np.roll(q,-1,0)):
            s=max(1,round(math.hypot(*(c-a))/.125))
            for t in range(s):pts.append(a+(c-a)*t/s);cor.append(t==0)
        pts=np.array(pts);cor=np.array(cor);w0=pts+C[i];p=pts+np.c_[samp(wx,w0),samp(wy,w0)];wide=samp(wd,w0);nx=np.roll(p,-1,0)-p;nx/=np.hypot(*nx.T)[:,None]+1e-9;en=np.c_[nx[:,1],-nx[:,0]];pn=np.roll(en,1,0);N=(en+pn)/np.maximum(1+(en*pn).sum(1),.45)[:,None]
        m=len(p);r=g.uniform(.010,.023);gp=g.uniform(.0025,.0055,m)+np.where(cor,.0045,0)+.35*wide;r_=r*(1+np.clip(g.normal(0,.25,m),-.5,.8))+.65*wide;V=[]
        for o,z in((gp,np.where(wide>.004,-.024,-.075)),(gp+.65*wide,-r_*.95-.002),(gp+.65*wide+.32*r_,-r_*.27),(gp+.65*wide+r_*1.1,0*r_)):xy=p-N*np.asarray(o)[:,None];V.append(np.c_[xy,np.maximum(z,-.075)-.008*(xy**2).sum(1)+(xy@G[i])*(z>-.05)])
        V.append(np.c_[p.mean(0)[None],[[0.]]]);V=np.concatenate(V);V[m:,2]+=U[i,3]*.004;V[:,2]-=.010
        F=[(a*m+j,a*m+(j+1)%m,(a+1)*m+(j+1)%m,(a+1)*m+j) for a in range(3) for j in range(m)]+[(3*m+j,3*m+(j+1)%m,3*m+(j+2)%m if j+1<m else 3*m+1,4*m) for j in range(0,m,2)]
        if m%2:F[-1]=(3*m+m-1,3*m,4*m,4*m)
        OUT.append((V.astype(np.float32),np.array(F),wide.mean()))
    return C,OUT
def selce(AO,BO,gz,pave,mat,width=8.):
    """포장 가장자리에서 width m까지는 돌 하나하나가 실제 형상, 그 바깥은 같은 배치의 무늬로 이어진다"""
    C,ST=stones();n=len(C);lim=int((AO+pave+40)//TL)+1;VS=[];FS=[];b=0;cnt=0
    for i in range(-lim,lim+1):
        for j in range(-lim,lim+1):
            c=C+[i*TL,j*TL];o=np.full(n,20.)
            for _ in range(12):o+=(np.hypot(c[:,0]/(AO+o),c[:,1]/(BO+o))-1)*110
            o=np.clip(o,-60,400)
            for q in np.where((o>pave+2.15-.75)&(o<pave+2.15+width)&(np.hypot(c[:,0]/AO,c[:,1]/BO)>1))[0]:   # 건물 안쪽 점은 되풀이 계산이 수렴하지 않아 모래 위에 돌이 놓였다
                v,f,_=ST[q];v=v.copy();v[:,:2]+=c[q];v[:,2]+=gz-np.clip((o[q]-(pave+2.15+width-3))/3,0,1)*.044;VS.append(v);FS.append(f+b);b+=len(v);cnt+=1
    v=np.concatenate(VS);f=np.concatenate(FS);tri=f[:,2]==f[:,3];f[tri]=f[tri][:,[0,1,2,2]];me=mesh_mixed("X_selce_est",v,f,tri,mat);bpy.context.scene.collection.objects.link(bpy.data.objects.new("X_selce_est",me));print("selce",cnt,"stones",len(f),"faces",n,"per tile")
def mesh_mixed(name,v,f,tri,mat):
    sz=np.where(tri,3,4);k=np.ones(f.shape,bool);k[tri,3]=False;lp=f[k].astype(np.int32);me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set("co",np.asarray(v,np.float32).ravel());me.loops.add(len(lp));me.loops.foreach_set("vertex_index",lp);me.polygons.add(len(f));me.polygons.foreach_set("loop_start",np.r_[0,np.cumsum(sz)[:-1]].astype(np.int32));me.update(calc_edges=True);me.attributes.new("chip","FLOAT","POINT").data.foreach_set("value",np.ones(len(v),np.float32));me.materials.append(mat);me.shade_smooth();return me
if __name__=="__main__":
    C,R,U,G=layout();print(len(R),TL*TL/len(R),np.bincount((R*20).astype(int)));tex(True)
