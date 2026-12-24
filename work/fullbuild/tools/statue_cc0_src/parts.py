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
def ridged(P,R,N=9,a=.12,m=160,n=90,seed=0,open_=.0,tw=.6):
    """세로 주름이 있는 관(소매, 꼬인 띠)"""
    p,r=sp3(P,R,n);v,f=tube(p,r,m);rng=np.random.default_rng(seed);t=np.tile(np.linspace(0,2*np.pi,m,endpoint=False),n);s=np.repeat(np.linspace(0,1,n),m);k=np.repeat(np.arange(n),m)
    ph=N*(t+tw*2*s)/2+.5*np.sin(2*t+5*s+seed)+.35*np.sin(3*t-7*s);h=np.abs(np.sin(ph))**.75-.45;h*=(.7+.4*np.sin(t*2+9*s+seed))
    q=v[:n*m];q=p[k]+(q-p[k])*(1+a*h*(.35+.65*ss(np.minimum(s,1-s),0,.15))+open_*s**3)[:,None];return np.r_[q,v[n*m:]],f
