"""외벽 사진 3장을 동시에 풀어 층 높이를 구한다. 문헌·도면의 높이는 쓰지 않는다.
고리(코니스 끝선, 받침 윗선)는 '같은 x에서의 y 차이', 기둥은 '축의 x'로 비교한다."""
import numpy as np, sys
from scipy.optimize import least_squares
import photo_heights as ph
Z=['cor1','L2_base','cor2','L3_base','cor3','L4_ledge','top']
O={'cor1':1.0,'cor2':1.0,'cor3':1.0,'top':1.1,'L2_base':.35,'L3_base':.35,'L4_ledge':-.2} # 기둥 축 고리에서 바깥으로 나온 거리(추정, 흔들어 봄)
def c(x0,y0,s,L):return np.array([(x0+a/s,y0+b/s) for a,b in L])
A=dict(size=(1200,969),ring={
'cor1':c(80,450,4,[(200,905),(400,878),(600,843),(800,817),(1000,800),(1200,795)]),
'cor2':c(80,450,4,[(200,335),(400,270),(600,215),(800,155),(1000,115),(1200,90)]),
'cor3':c(80,100,4,[(200,1195),(400,1090),(600,985),(800,905),(1000,855),(1200,810),(1330,780)]),
'top':c(80,100,4,[(200,550),(300,455),(400,378),(500,300),(600,232),(700,180),(800,137),(960,60)]),
'L2_base':np.array([(404,622.5),(321,627),(252,635.5),(197.5,644.5),(156,651)]),'L3_base':np.array([(406,448.7),(325,460),(256,475),(203,491),(161.5,508.7)]),
'L4_ledge':np.array([(322,286),(256,310),(203,335)])},
col=[('L3_base',4.,[406,325,256,203,161.5]),('L2_base',4.,[404,321,252,197.5,156])],foot=ph.P['L1_foot'],sgn=-1)
B=dict(size=(627,490),ring={
'top':c(90,30,4,[(130,38),(300,42),(470,60),(700,83),(780,95),(1000,125),(1100,143),(1200,165),(1300,190),(1400,218),(1500,250)]),
'L4_ledge':c(90,30,4,[(100,370),(300,377),(500,389),(700,402),(900,418),(1100,440),(1300,472),(1400,492)]),
'cor3':c(90,30,4,[(60,430),(300,435),(500,450),(700,465),(900,478),(1100,500),(1300,525),(1500,560)]),
'L3_base':c(90,30,4,[(100,716),(300,716),(500,728),(700,732),(830,738),(970,742),(1100,750),(1200,762),(1310,772),(1400,782)]),
'cor2':c(90,30,4,[(100,768),(300,765),(500,770),(700,782),(900,792),(1100,797),(1200,802),(1300,808),(1400,820),(1500,838)]),
'L2_base':c(90,30,4,[(330,1040),(500,1040),(620,1040),(760,1036),(1110,1040),(1215,1042),(1300,1045),(1400,1050),(1480,1055)]),
'cor1':c(90,30,4,[(400,1090),(540,1088),(700,1085),(1110,1085),(1200,1088),(1300,1090),(1400,1092)])},
col=[('L3_base',4.,90+np.array([112,315,490,655,818,962,1082,1195,1303,1397])/4),('L2_base',4.,90+np.array([122,322,510,672,828,974,1105,1213,1317,1404])/4)],foot=None,sgn=1)
C=dict(size=(2560,1707),ring={
'top':c(390,380,3,[(200,440),(300,370),(450,295),(600,230),(750,175),(900,135),(1020,108)]),
'L4_ledge':c(390,380,3,[(250,870),(450,790),(570,755),(750,715),(940,670),(1100,650)]),
'cor3':c(390,380,3,[(150,1010),(300,930),(450,880),(600,830),(750,790),(900,760),(1050,745),(1280,735)]),
'L3_base':c(390,380,3,[(300,1365),(480,1330),(670,1300),(930,1270),(1170,1250)]),
'cor2':c(390,380,3,[(150,1470),(300,1435),(450,1405),(600,1380),(750,1365),(900,1360),(1050,1355)]),
'cor1':c(390,380,3,[(300,1995),(450,1990)])},
col=[('L3_base',4.,390+np.array([1240,945,697,487,325,205])/3),('L2_base',4.,390+np.array([885,625,415,250])/3)],foot=None,sgn=-1)
PH=[A,B,C]
def R(u,o,k):
    x,y=ph.ring(u);n=np.c_[x/ph.a**2,y/ph.b**2];n/=np.linalg.norm(n,axis=1)[:,None];return x+n[:,0]*(o-k),y+n[:,1]*(o-k)
def proj(q,x,y,z,sz):
    d=np.c_[x-q[2],y-q[3],np.full(len(x),z)-q[4]]@ph.Rm(q[5],q[6],q[7]).T;w=np.maximum(d[:,2],1)
    return sz[0]/2+q[0]*sz[0]*d[:,0]/w,q[1]*sz[1]-q[0]*sz[0]*d[:,1]/w
def one(q,P,z,of,k,off):
    r=[];n=len(P['col'][0][2]);U=q[8]+P['sgn']*np.linspace(-2,n+4,70)*ph.per/80
    s=1200/P['size'][0] if P['size'][0]>1200 else 1
    for nm,pts in P['ring'].items():
        x,y=R(U,O[nm]+of[nm],k);px,py=proj(q,x,y,z[nm],P['size']);i=np.argsort(px)
        r+=list((np.interp(pts[:,0],px[i],py[i])-pts[:,1])*s)
    for nm,dz,xs in P['col']:
        j=np.arange(len(xs));x,y=R(q[8]+P['sgn']*(j+(off if nm=='L2_base' and P is C else 0))*ph.per/80,0,k);px,_=proj(q,x,y,z[nm]+dz,P['size']);r+=list((px-xs)*s*.7)
    if P['foot']:
        xs=np.array(P['foot'],float);j=np.arange(len(xs));x,y=R(q[8]+P['sgn']*j*ph.per/80,.25,k);_,py=proj(q,x,y,0,P['size']);r+=list(py-xs[:,1])
    r+=[(q[1]-.5)*3 if P is A else (q[1]-.5)*300,q[7]*30,(q[4]-2)*.2]
    return r
def allr(v,of,k,noise=None):
    z=dict(zip(Z,v[-7:]));r=[]
    for i,P in enumerate(PH):r+=one(v[9*i:9*i+9],P,z,of,k,1)
    r=np.array(r);return r if noise is None else r+noise
z0=[10.5,12.7,22.7,24.5,34.5,36.6,48.5]
def start(P):
    best=None;zd=dict(zip(Z,z0));of={n:0 for n in Z};n=len(P['col'][0][2]);rng=np.random.default_rng(0)
    c0=[0,40] if P is not B else [0,40]
    for f in((.65,1.,1.6) if P is not C else(.7,1.,1.6)):
        for uc in np.arange(0,80,5):
            u=uc*ph.per/80;x,y=ph.ring(u+P['sgn']*n/2*ph.per/80);nn=np.array([x/ph.a**2,y/ph.b**2]);nn/=np.hypot(*nn)
            for rot in(-.6,0,.6):
                m=np.array([np.cos(rot)*nn[0]-np.sin(rot)*nn[1],np.sin(rot)*nn[0]+np.cos(rot)*nn[1]])
                D=70 if P is A else 110;cx,cy=x+m[0]*D,y+m[1]*D;xm=np.mean(P['col'][0][2])/P['size'][0]-.5
                q=np.array([f,.6,cx,cy,2,np.arctan2(y-cy,x-cx)+np.arctan(xm/f),.1,0,u]);r0=one(q,P,zd,of,.6,1)
                yield sum(np.clip(np.abs(r0),0,300)),q
def solve1(P):
    S=sorted(start(P),key=lambda t:t[0])[:14];zd=dict(zip(Z,z0));of={n:0 for n in Z};out=[]
    for _,q in S:
        r=least_squares(lambda q:np.clip(one(q,P,zd,of,.6,1),-1e4,1e4),q,x_scale=[.1,.1,10,10,1,.1,.1,.05,5],max_nfev=80)
        if .2<r.x[0]<5:out.append((r.cost,r.x))
    return min(out,key=lambda t:t[0])
if __name__=="__main__":
    Q=[]
    for i,P in enumerate(PH):
        cst,q=solve1(P);Q.append(q);print("사진",i+1,"초기 cost %.0f"%cst,"카메라",q[:5].round(2),"칸",round(q[8]/ph.per*80,1))
    v0=np.r_[Q[0],Q[1],Q[2],z0];xs=np.r_[np.tile([.1,.1,10,10,1,.1,.1,.05,5],3),np.ones(7)]
    of={n:0 for n in Z};b=least_squares(allr,v0,args=(of,.6),x_scale=xs,max_nfev=300);n=len(b.fun)
    for i,P in enumerate(PH):rr=np.array(one(b.x[9*i:9*i+9],P,dict(zip(Z,b.x[-7:])),of,.6,1)[:-3]);print("사진",i+1,"rms %.2f px / 폭"%np.sqrt(np.mean(rr**2)),P['size'][0],"cam",b.x[9*i+2:9*i+5].round(1))
    np.save(__import__("tempfile").gettempdir()+"/joint.npy",b.x)
    rng=np.random.default_rng(2);T=[]
    for _ in range(16):
        o={n:rng.normal(0,.3) for n in Z};T.append(least_squares(allr,b.x,args=(o,rng.uniform(0,1.3),rng.normal(0,1.2,n)),x_scale=xs,max_nfev=60).x[-7:])
    T=np.array(T);print("절대 최고 높이 %.2f ± %.2f"%(T[:,-1].mean(),T[:,-1].std()));N=T/T[:,-1:]*48.5
    for i,nm in enumerate(Z):print(f"{nm:9s} 절대 {T[:,i].mean():6.2f} ±{T[:,i].std():.2f} | 48.5 맞춤 {N[:,i].mean():6.2f} ±{N[:,i].std():.2f}")
