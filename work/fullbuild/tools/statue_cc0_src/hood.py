"""머리에 쓴 겉옷(카피테 벨라토, 베일): 머리와 어깨를 감싸는 껍질을 직접 만들고 주름을 새긴다. hood.py <M3|F3>"""
from drape import *
K=sys.argv[1];sc=1 if K=='M3' else 1.885
if K=='M3':d=np.load('M3.npz');v,f=d['v'],d['f'];hd=(d['hv'],d['hf']);C=np.array([0,.030]);HZ=1.650;zhair=HZ+.062;ZB,ZF_=1.02,1.27
else:d=np.load('F3.npz');v,f=d['v']*1.885*[-1,1,1],d['f'][:,::-1];C=np.array([.075,.016]);HZ=1.705;zhair=HZ+.052;ZB,ZF_=.80,1.20
cv,cf=vox(*(join((v,f),hd) if K=='M3' else (v,f)),.010);r=surf(cv,cf);zt=cv[:,2].max()
nt,nv=150,130;th=np.radians(np.linspace(-90,270,nt+1)[:-1]);zz=np.linspace(.75,zt+.004,170);R=np.array([[r(t,z,C,.0) for z in zz] for t in th])
R=gf(R,(1.2,0),mode='wrap')
def hull(z,q):   # 위에서 아래로 팽팽히 걸친 천: 볼록 껍질
    P=[]
    for a,b in zip(z,q):
        while len(P)>1 and (P[-1][1]-P[-2][1])*(a-P[-2][0])<=(b-P[-2][1])*(P[-1][0]-P[-2][0]):P.pop()
        P.append((a,b))
    P=np.array(P);return np.interp(z,P[:,0],P[:,1])
H=np.array([hull(zz,q) for q in R]);H=.75*H+.25*np.maximum(R,gf(R,(0,10),mode='nearest'));H=gf(H,(2.5,2.5),mode=('wrap','nearest'))
# 판: u=-1~1 (왼 앞 끝 -> 뒤 -> 오른 앞 끝), w=0 정수리 -> 1 밑단
nu,nw=420,330;u=np.linspace(-1,1,nu);w=np.linspace(0,1,nw);G=np.zeros((nu,nw,3));N=np.zeros((nu,nw))
from scipy.ndimage import map_coordinates as mc
for i,a in enumerate(u):
    zb=ZB+(ZF_-ZB)*ss(abs(a),.45,.95);s=np.sqrt(np.clip(w,0,1));z=zt-(zt-zb)*w**1.6
    z1=HZ-.055;op=np.where(z<z1,np.interp(z,[ZB,1.30,1.45,z1],[80,78,70,62]),62*np.sqrt(np.clip(1-((z-z1)/(zhair+.006-z1))**2,0,1))**.8);t=90+a*(180-op)
    ti=((t+90)%360)/360*nt;zi=(z-zz[0])/(zz[1]-zz[0]);rr=mc(H,[ti,zi],order=1,mode='grid-wrap')
    G[i]=np.c_[C[0]+np.cos(np.radians(t))*rr,C[1]+np.sin(np.radians(t))*rr,z]
rng=np.random.default_rng(4);U=u[:,None];q=zt-G[...,2];n1=noise((nu,nw),(40,60),rng);n2=noise((nu,nw),(28,45),rng);n3=noise((nu,nw),(14,40),rng)
ph=np.pi*(7.5*U)+1.7*n1+.3*n3;A=.0125*ss(q,.05,.36)*np.clip(1+.4*n2,.3,1.6)+.0022*ss(q,.0,.10);h=prof(ph)
e=np.exp(-((1-np.abs(U))/.035)**2)*.010*ss(np.degrees(np.arccos(np.clip(1,-1,1)))*0+q,zt-zhair,zt-zhair+.02)      # 앞 가장자리의 도톰한 단
n=nrm(gf_(G,3));q0=G-np.array([C[0],C[1],HZ-.02]);q0/=np.linalg.norm(q0,axis=2)[...,None];k=(ss(np.abs(U),*((.72,.90) if K=='M3' else (.42,.62)))*(1-ss(q,.10,.24)))[...,None];n=n*(1-k)+q0*k;n/=np.linalg.norm(n,axis=2)[...,None]   # 이마 위 앞단: 법선이 뒤집혀 톱니처럼 울던 자리를 머리 중심에서 바깥쪽으로 편다
G=G+n*(.017+A*h*(1-.8*k[...,0])+e*(1-.35*k[...,0]))[...,None];g=np.stack([gf(G[...,i],(1.5,7),mode='nearest') for i in range(3)],-1);G=G*(1-k)+g*k
G[:,0]=[*C,zt+.020];k=ss(np.arange(nw),0,26)[None,:,None];G=G*k+(1-k)*np.stack([G[...,0],G[...,1],np.minimum(G[...,2].max(),zt+.020)-.9*((G[...,0]-C[0])**2+(G[...,1]-C[1])**2)/.09],-1);b=shell(G,.020);x=v.copy()
if K=='M3':V,F=vox(*join((v,f),b),.0023)
else:V,F=vox(*join((v,f),b),.0021)
np.savez(K+'v.npz',v=V,f=F,**(dict(hv=hd[0],hf=hd[1]) if K=='M3' else {}));V,F=join((V,F),hd) if K=='M3' else (V,F);print(K,len(F),V.max(0));sheet(V,F,K+'v.png',(-.5,.5,-.02,1.86),(0,-40,90,180),420)
