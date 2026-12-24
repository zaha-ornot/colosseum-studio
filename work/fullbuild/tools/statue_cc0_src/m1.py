from toga import *;import body as B
which=sys.argv[1]
if which=='tog':
    b0=body(False);b1=body(True);LU=tube(*sp3(B.LA[:4]+[(.215,-.17,1.09)],[.064,.056,.050,.046,.042]));r=surf(*b0);r2=surf(*vox(*join(b0,LU),.008))
    sta=[(-82,1.42,.17,.0),(-40,1.465,.18,.0),(50,1.455,.19,.0),(110,1.34,.20,.01),(170,1.14,.20,.015),(215,1.02,.21,.02),(270,1.09,.24,.03),(300,1.38,.26,.035),(330,1.48,.30,.03),(385,1.475,.40,.035),(430,1.40,.55,.035)]
else:   # 팔리움: 오른팔까지 감싼다. 다리 무게를 반대쪽에
    bb=lambda a,A=None:body(a,A,1);q=bb(False);f_=q[1];v_=q[0]*[-1,1,1];b0=(v_,f_[:,::-1]);R_=tube(*sp3(B.RA2,[.064,.056,.050,.046,.034]));L_=tube(*sp3(B.LA2,[.062,.054,.045,.042,.031]));b1=vox(*join(b0,R_,L_),.008);r=surf(*b1);r2=r
    sta=[(-70,1.40,.30,.0),(-30,1.465,.30,.0),(60,1.50,.26,.0),(120,1.495,.25,.0),(170,1.475,.25,.01),(205,1.46,.26,.015),(240,1.40,.27,.02),(275,1.385,.29,.03),(305,1.45,.33,.035),(330,1.49,.40,.03),(385,1.49,.50,.035),(430,1.44,.58,.035)]
np.savez(which+'_b.npz',v=b1[0],f=b1[1]);nu,nv=170,84
rng=np.random.default_rng(5)
if which=='pal':   # 부딪힘 몸보다 안쪽으로 파고들지 않게 하되 팔 아래에서 허리로 붙는다
    r0=surf(*vox(*join(b0,L_),.008));r=lambda t,z:max(r0(t,z),r2(t,min(z+.10,1.44))*.0+r2(t,z));AC=False
V,F,th=sheet_(sta,nu,nv,.022,r,.02,r2,acc=which=='tog')
P=np.array([.17,1.47]);G=V.reshape(nu,nv,3);dx=P[0]-G[...,0];dz=P[1]-G[...,2];ds=np.hypot(dx,dz);an=np.arctan2(dx,dz)
nz=lambda s:__import__('scipy.ndimage',fromlist=['x']).gaussian_filter(rng.normal(size=(nu,nv)),s,mode='nearest')
n1=nz((22,16));n1/=n1.std();n2=nz((14,12));n2/=n2.std();N_=float(sys.argv[2]);ph=N_*an+.9*n1+3*ds
rg=1-np.abs(np.cos(ph))**1.0;rg=2*rg**.75-.75    # 둥근 마루, 좁은 골
amp=.020*ss(ds,.10,.42)*np.clip(1+.35*n2,.35,1.6)*ss(np.arange(nv)[None,:]/nv,.0,.06)
nr=G.copy();nr[...,2]=0;nr/=np.linalg.norm(nr,axis=2)[...,None];V=(G+nr*(amp*rg)[...,None]).reshape(-1,3);pin=np.zeros((nu,nv));pin[:,0]=1;pin[:,1]=.5
w=sim(V,F,pin.ravel(),b1,int(sys.argv[3]),np.full(nu*nv,.10),bend=40,thick=.008,q=8);np.savez(which+'_1.npz',v=w,V=V,F=np.array(F),n=(nu,nv))
v,f=solid_(w,nu,nv) if 0 else (None,None)
