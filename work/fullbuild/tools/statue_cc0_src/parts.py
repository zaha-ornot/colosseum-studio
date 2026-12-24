"""공용 부품: 헤르메스의 손(왼손, 거울로 오른손), 직접 만든 팔과 소매"""
from body import *
def hand0():
    d=np.load('hand.npz');v,f=d['v'].copy(),d['f'];x,y,z=v.T
    cap=.036-.10*np.clip(np.abs(y-.0)-.010,0,None)-.02*np.clip(z+.05,0,None);w=(z>-.080)&(y<.024);v[:,0]=np.where(w,np.minimum(x,cap+.002),x);v,f=vox(v,f,.0009)
    x,y,z=v.T;m=ss(x,.015,.03)*ss(z,-.090,-.078)*(y<.026);v=relax(v,f,m,60);return v,f
def handat(W,dr,back,right,s=1.6):
    v,f=hand0();v=v*s
    if right:v=v*[1,-1,1];f=f[:,::-1]
    z=-np.array(dr,float);z/=np.linalg.norm(z);x=-np.array(back,float);x-=z*(x@z);x/=np.linalg.norm(x);y=np.cross(z,x);c=(v[v[:,2]>-.004*s]).mean(0);return (v-[c[0],c[1],0])@np.stack([x,y,z])+np.array(W),f
def ridge(ph,u,seed=0,per=None,fade=.4):
    """고르지 않은 주름: 마루마다 높이와 날카로움이 다르고, 일부는 한쪽 끝에서 스러진다. 골의 높이는 같아 이어진다. ph=pi마다 주름 하나, u=0~1은 주름을 따라가는 자리"""
    k=np.floor(ph/np.pi).astype(int);k=k-k.min() if per is None else k%per;n=k.max()+1;r=np.random.default_rng(seed+77);a=np.exp(r.normal(-.05,.42,n)).clip(.35,1.75);p=r.uniform(.62,1.35,n);e=np.where(r.random(n)<fade,r.uniform(.30,.75,n),9.);sd=np.where(r.random(n)<.5,1,-1);w=r.uniform(.12,.30,n);q=r.uniform(0,6.28,n)
    x=np.where(sd[k]>0,u,1-u);f=np.where(e[k]>1,1,1-.88*ss(x,e[k],e[k]+w[k]));return a[k]*f*(1+.22*np.sin(7*u+q[k]))*np.abs(np.sin(ph))**p[k]
def ridged(P,R,N=9,a=.12,m=160,n=90,seed=0,open_=.0,tw=.6,cuff=0.):
    """주름진 관(소매, 말린 띠). cuff>0이면 끝을 그 깊이만큼 오목하게 파서 천의 두께가 보이게 한다"""
    p,r=sp3(P,R,n);v,f=tube(p,r,m);t=np.tile(np.linspace(0,2*np.pi,m,endpoint=False),n);s=np.repeat(np.linspace(0,1,n),m);k=np.repeat(np.arange(n),m)
    ph=N*(t+tw*2*s)/2+.55*np.sin(t+3*s+seed)+.45*np.sin(2*t+5*s+seed)+.25*np.sin(3*t-7*s);h=1.25*ridge(ph,s,seed,N)-.55
    q=v[:n*m];q=p[k]+(q-p[k])*(1+a*h*(.35+.65*ss(np.minimum(s,1-s) if not cuff else s,0,.15))+open_*s**3)[:,None]
    if not cuff:return np.r_[q,v[n*m:]],f
    L=q[-m:];T=p[-1]-p[-2];T/=np.linalg.norm(T);A=p[-1]+(L-p[-1])*.80;B=p[-1]+(L-p[-1])*.70-T*cuff;o=n*m;V=np.r_[q,A,B,[p[0]],[p[-1]-T*cuff]];F=[]
    for i in range(n+1):
        j=np.arange(m);kk=(j+1)%m;F+=[np.c_[i*m+j,i*m+kk,(i+1)*m+kk],np.c_[i*m+j,(i+1)*m+kk,(i+1)*m+j]]
    F+=[np.c_[np.full(m,o+2*m),kk,j],np.c_[np.full(m,o+2*m+1),(n+1)*m+j,(n+1)*m+kk]];return V,np.concatenate(F)
