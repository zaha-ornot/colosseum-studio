"""천 시뮬레이션 결과(성긴 판)를 대리석 조각처럼 굵고 깊은 주름으로 다듬는 도구. 주름 방향은 어깨(pole)에서 퍼지는 부채꼴 + 늘어진 U자"""
from toga import *;from parts import *
from scipy.ndimage import gaussian_filter as gf,zoom
def up(G,k):return np.stack([zoom(G[...,i],k,order=3,mode='nearest') for i in range(3)],-1)
def nrm(G):
    n=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1));n/=np.linalg.norm(n,axis=2)[...,None]+1e-20;c=G[...,:2]-G[...,:2].mean((0,1));return n if (n[...,:2]*c).sum()>0 else -n
def noise(sh,s,rng):q=gf(rng.normal(size=sh),s,mode='nearest');return q/q.std()
prof=lambda ph:np.abs(np.sin(ph))**.72-.58
def fan(G,poles,lam,amp,seed=0,zp=1.50,edge=True,warp=1.1,mask=None):
    """poles: 어깨를 지나는 열의 비율(0~1). lam: 어깨에서 0.6 m 떨어진 곳의 주름 폭(m)"""
    rng=np.random.default_rng(seed);nu,nv=G.shape[:2];L=np.linalg.norm(np.diff(G[:,nv//3],axis=0),axis=1);s=np.r_[0,np.cumsum(L)][:,None];dx=-.11*np.log(sum(np.exp(-np.sqrt((s-p*s[-1])**2+.0009)/.11) for p in poles));dz=np.maximum(zp-G[...,2],.01)
    ds=np.hypot(dx,dz);an=np.arctan2(dx,dz)-.10*np.sin(np.clip(dx/.5,0,1)*np.pi);cell=nu/s[-1,0]
    ph=np.pi*an*.6/lam+warp*noise((nu,nv),(.10*cell,.16*cell),rng)+.35*noise((nu,nv),(.035*cell,.09*cell),rng);l=lam*ds/.6;A=amp*np.clip(l/lam,.12,1.15)*np.clip(1+.38*noise((nu,nv),(.09*cell,.13*cell),rng),.25,1.7)
    if edge:t=np.arange(nv)[None,:]/nv;A=A*ss(t,0,.05)
    a=np.arange(nu)[:,None]/nu;A=A*ss(np.minimum(a,1-a),0,.02)*ss(1-np.arange(nv)[None,:]/nv,0,.015)
    if mask is not None:A=A*(1-mask)
    ph=ph+.75*np.sin(.41*ph+seed)+.30*np.sin(.93*ph);return G+nrm(gf_(G,2))*(A*(1.05*ridge(ph,np.broadcast_to(np.arange(nv)[None,:]/nv,(nu,nv)),seed,None,.25)-.58))[...,None]
def gf_(G,s):return np.stack([gf(G[...,i],s,mode='nearest') for i in range(3)],-1) if s else G
def shell(G,th):
    from solid import solid;return solid(G.reshape(-1,3),*G.shape[:2],th,0,0,1)
def load(p,k=4,s=(1.6,1.2)):
    d=np.load(p);G=d['v'].reshape(*d['n'],3);nu,nv=G.shape[:2]
    for (sg,w) in(((9,0),ss(np.arange(nv)/nv,.80,.97)[None,:,None]),((0,9),ss(np.abs(np.arange(nu)/nu-.5),.44,.495)[:,None,None])):H=np.stack([gf(G[...,i],sg,mode='nearest') for i in range(3)],-1);G=G*(1-w)+H*w
    return up(gf_(G,s),k)
def over(rf,sta,nu,nv,off,flare=0.,seed=0,folds=7,amp=.016,ends=.35,crisp=0.):
    """시누스: 오른 옆구리에서 왼어깨로 늘어진 띠. 주름은 윗선과 나란한 U자"""
    V,F,th=sheet_(sta,nu//3,nv//3,off,rf,flare,None,acc=False);G=up(gf_(V.reshape(nu//3,nv//3,3),(3,2)),3);nu,nv=G.shape[:2];rng=np.random.default_rng(seed);t=np.linspace(0,1,nv)[None,:];u=np.linspace(0,1,nu)[:,None]
    w=np.exp(rng.normal(0,.72,folds)).clip(.34,2.7)*np.linspace(.75,1.25,folds);c=np.r_[0,np.cumsum(w)]/w.sum()   # 주름 폭은 서로 다르고 아래로 갈수록 넓다
    tt=np.broadcast_to(t,(nu,nv))+.072*(1-.6*ss(u,.70,.92))*noise((nu,nv),(nu*.13,nv*.14),rng)+.055*np.sin(np.pi*2*u+seed)*np.sin(np.pi*t);ph=np.pi*np.interp(tt,np.r_[-.2,c,1.2],np.r_[-.2*folds,np.arange(folds+1),1.2*folds])
    A=amp*ss(np.minimum(t,1-t),0,.04)*(ends+(1-ends)*np.sin(np.pi*np.clip(u,0,1))**.6)*np.clip(1+.42*noise((nu,nv),(nu*.10,nv*.16),rng),.25,1.7)*(1-.70*ss(u,.70,.92));h=1.45*ridge(ph,np.broadcast_to(u,(nu,nv)),seed,None,.55)-.62+.10*noise((nu,nv),(nu*.03,nv*.02),rng)*np.abs(np.sin(ph))
    return G+nrm(gf_(G,2))*(A*h)[...,None]
def hang(rf,sta,off,seed=0,folds=5,amp=.014):
    """어깨 너머로 넘겨 등에 늘어뜨린 자락: 세로 주름. 천의 이음을 덮는다"""
    V,F,th=sheet_(sta,60,110,off,rf,0.,None,acc=False);G=up(gf_(V.reshape(60,110,3),(3,5)),3);nu,nv=G.shape[:2];rng=np.random.default_rng(seed);t=np.linspace(0,1,nv)[None,:];u=np.linspace(0,1,nu)[:,None]
    ph=np.pi*folds*(u+.05*np.sin(3*t+seed))+.5*noise((nu,nv),(nu*.10,nv*.22),rng);A=amp*(.45+.75*t)*ss(np.minimum(u,1-u),0,.04);return G+nrm(gf_(G,2))*(A*(1.1*ridge(ph,np.broadcast_to(t,(nu,nv)),seed,None,.3)-.58))[...,None]
def front(G,xk,zt=.98):
    """앞치마 자리(허리 아래 앞쪽)의 비중"""
    x,y,z=np.moveaxis(G,-1,0);return ss(-y,.00,.07)*(1-ss(z,zt-.22,zt))
def knee(G,xk,seed=0,amp=.019,lam=.040):
    """앞으로 내민 무릎(xk)의 당김: 허벅지와 무릎은 매끈하게 불거지고, 두 다리 사이와 바깥으로 세로 주름이 깊게 떨어진다"""
    x,y,z=np.moveaxis(G,-1,0);W=front(G,xk);nu,nv=z.shape;rng=np.random.default_rng(seed);zk=.53;q=np.clip((z-zk)/.42,0,1);xa=xk+(.0*xk-.25*xk)*q;d=np.hypot(x-xa,np.minimum(z-zk,0)*.42);B=np.exp(-(d/.052)**2)
    dn=np.clip(zk-z,0,None);ph=np.pi*(x-xa)/(lam*(1+.55*dn/.4))+.55*noise((nu,nv),(nu*.03,nv*.10),rng)+1.1*np.sin((x-xa)*21+seed)-np.sign(xk)*2.0*np.clip(z-zk,0,None)/.3
    h=1.25*ridge(ph,np.clip((.95-z)/.8,0,1),seed,None,.35)-.50;A=amp*(1-.92*np.exp(-(d/.040)**2))*(.55+.45*ss(dn,0,.25));D=np.zeros_like(G);n=nrm(gf_(G,3));return G+n*(W*(A*h+.024*B))[...,None]
def skirt(rf,seed=0,zc=(.004,.014),amp=.021,gap=.015):
    """겉옷 속을 채우고 발목까지 내려오는 튜니카 자락. 겉옷의 반지름을 따라 내려가다 조금씩 좁아지고, 밑은 막혀 있다"""
    nt,nz=360,150;th=np.linspace(0,2*np.pi,nt,endpoint=False);zt=.70;zz=np.linspace(zt,zc[0],nz);R=np.array([[rf(t,z,(0,0),.05) for z in zz] for t in th]);dz=zz[0]-zz[1]
    R=gf(R,(3,1),mode=('wrap','nearest'));fr=ss(-np.sin(th),.1,.8)
    for j in range(1,nz):R[:,j]=np.maximum(R[:,j],R[:,j-1]-dz*(.09+.12*fr))
    R=gf(R,(5,3),mode=('wrap','nearest'))-gap;rng=np.random.default_rng(seed);T=np.broadcast_to(th[:,None],R.shape);S=np.broadcast_to(np.linspace(0,1,nz)[None,:],R.shape);N=22
    ph=N*T/2+.8*np.sin(3*T+seed+S)+.6*np.sin(5*T+2*seed)+.3*np.sin(2*T+5*S);R=R+amp*(1.35*ridge(ph,S,seed,N,.2)-.75)*ss(1-(zz-.05)/.6,.1,.7)
    zb=zc[0]+(zc[1]-zc[0])*fr;zb=zb+fr*(.003*np.sin(7*th+seed)+.004*ridge(ph[:,-1],S[:,-1],seed,N,.2));Z=zb[:,None]+(zz-zz[-1])[None,:]*((zt-zb)/(zt-zz[-1]))[:,None];G=np.stack([np.cos(T)*R,np.sin(T)*R,Z],-1)
    V=G.reshape(-1,3);i,j=np.meshgrid(np.arange(nt),np.arange(nz-1),indexing='ij');i2=(i+1)%nt;a,b,c,d=(i*nz+j).ravel(),(i2*nz+j).ravel(),(i2*nz+j+1).ravel(),(i*nz+j+1).ravel();I=np.arange(nt);I2=(I+1)%nt;o=len(V);V=np.r_[V,[[0,0,zt]],[[0,0,zc[0]+.05]]]
    return V,np.r_[np.c_[a,c,b],np.c_[a,d,c],np.c_[np.full(nt,o),I*nz,I2*nz],np.c_[np.full(nt,o+1),I2*nz+nz-1,I*nz+nz-1]]
def blend(V,F,P,rad,n=22):
    """P(점들) 둘레 rad 안의 이음을 매끈하게 녹인다"""
    from scipy.spatial import cKDTree
    d=cKDTree(np.array(P)).query(V,distance_upper_bound=rad)[0];w=np.where(np.isfinite(d),1-ss(d,.35*rad,rad),0.);return relax(V,F,w,n)
def path(rf,P,off,n=60):
    from scipy.interpolate import PchipInterpolator as I
    P=np.array(P,float);t=np.linspace(0,1,len(P));q=np.linspace(0,1,n);th=np.radians(I(t,P[:,0])(q));z=I(t,P[:,1])(q);r=np.array([rf(a,b) for a,b in zip(th,z)]);r=np.maximum(gf(r,3,mode='nearest'),r*.0);return np.c_[np.cos(th)*(r+off),np.sin(th)*(r+off),z]
def head(at,yaw,pitch=0,s=1.65,roll=0,mirror=False):
    d=np.load('head1.npz');v,f=d['v'],d['f'];v,f=cut(v,f,(0,.0,-.088),(.25,0,-1.));v,f=big(v,f)
    v=rot(v,np.zeros(3),(0,1,0),roll+7);v=rot(v,np.zeros(3),(1,0,0),-pitch)
    if mirror:v=v*[-1,1,1];f=f[:,::-1]
    v=rot(v,np.zeros(3),(0,0,1),yaw+(14 if not mirror else -14));return v*s+np.array(at),f
def foot(mirror,at,yaw,s=1.6):
    d=np.load('foot.npz');v,f=d['v']*s,d['f']
    if mirror:v=v*[-1,1,1];f=f[:,::-1]
    return rot(v,np.zeros(3),(0,0,1),yaw)+np.array(at),f
def tunic(v,f,neck=(0,-.02,1.52),amp=.0065):
    """몸통 앞뒤에 늘어진 옷 주름"""
    x,y,z=v.T;n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);N=np.zeros_like(v);[np.add.at(N,f[:,j],n) for j in range(3)];N/=np.linalg.norm(N,axis=1)[:,None]+1e-20
    w=ss(z,.95,1.05)*(1-ss(z,1.47,1.50))*(1-ss(np.abs(x),.15,.175));u=z+5.*np.abs(x)**1.8-.10*np.sin(9*x);an=np.arctan2(x,1.62-z);k=ss(z,1.30,1.40)*(y<.0)
    a=prof(np.pi*u/.036+.5*np.sin(23*x+9*z));b=prof(20*an+.8*np.sin(12*z+7*x)+.4*np.sin(31*x))
    return v+N*(w*(.010+amp*(k*a+(1-k)*b*1.25)))[:,None],f
