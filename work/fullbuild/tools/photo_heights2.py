"""photo_heights.py의 해에서 출발해 아치 꼭대기와 최상단 코니스를 추가하고 재표본(잭나이프+잡음)으로 불확도를 낸다.
off = 기둥 축 고리에서 바깥(+)/안쪽(-) 거리(m), half = 칸 중앙."""
import numpy as np, photo_heights as ph
from scipy.optimize import least_squares
from numpy.random import default_rng
E={'arch1_top':(-.8,.5,[(370,702.5),(296,703.7),(230,711),(180,713.7)]),
'arch2_top':(-.8,.5,[(369,531),(292.5,541),(230,554.5),(179.5,566)]),
'arch3_top':(-.8,.5,[(371,360),(297,379.5),(235,399.5),(188,421)]),
'L4_top':(1.0,0,[None,(322,115),(256,147),(202.5,174),(162,206)])}
L=ph.L+list(E); rows=[(L.index(k),j,0.,*p) for k in ph.L for j,p in enumerate(ph.P[k]) if p]
for k,(o,h,ps) in E.items(): rows+=[(L.index(k),j+h,o,*p) for j,p in enumerate(ps) if p]
D=np.array(rows,float)
def ring(u,o):
    x,y=ph.ring(u);n=np.c_[x/ph.a**2,y/ph.b**2];n/=np.linalg.norm(n,axis=1)[:,None];return x+n[:,0]*o,y+n[:,1]*o
def res(v,D,k):
    q=v[:8];z=np.r_[0,v[9:]];x,y=ring(v[8]-D[:,1]*ph.per/80,D[:,2]-k)
    d=np.c_[x-q[2],y-q[3],z[D[:,0].astype(int)]-q[4]]@ph.Rm(*q[5:8]).T
    return np.r_[ph.W/2+q[0]*1000*d[:,0]/d[:,2]-D[:,3],q[1]*100-q[0]*1000*d[:,1]/d[:,2]-D[:,4],(q[1]-ph.H/200)*.05,q[7]*20]
def solve(D,v,k): return least_squares(res,v,args=(D,k),x_scale=np.r_[.1,1,10,10,1,.1,.1,.05,5,np.ones(len(L)-1)],max_nfev=300)
v0=np.r_[.78,7.1,142,24,2.8,np.arctan2(-20,-60),0,0,79.8/80*ph.per,8.34,10.79,12.61,20.76,23.53,24.88,33.16,37.93,48.13,7.5,18.7,31,51]
best=min((solve(D,np.r_[v0[:5],y,v0[6:]],0) for y in np.linspace(-np.pi,np.pi,13)),key=lambda r:r.cost)
print("rms px",np.sqrt(2*best.cost/D.shape[0]/2).round(2))
rng=default_rng(1);S=[]
for n in range(60):
    k=rng.uniform(0,2.2) # 기준 타원이 기둥 축보다 바깥일 수 있는 거리
    d=D.copy();d[:,3:]+=rng.normal(0,1.5,d[:,3:].shape);S.append(np.r_[0,solve(d,best.x,k).x[9:]])
S=np.array(S);top=S[:,L.index('L4_top')][:,None]
# 도면 S9 픽셀(기단 윗면 1080, 코니스 윗면 99)
dr={'L1_foot':1080,'L1_cap':902,'L2_foot':865,'L2_base':822,'L2_cap':661,'L3_foot':622,'L3_base':588,'L3_cap':425,'L4_ledge':335,'L4_cap':142,'arch1_top':926,'arch2_top':683,'arch3_top':450,'L4_top':99}
luc={'L2_foot':42,'L3_foot':96,'L4_top':214}
N=S/top*48.5
print("사진 절대 전체높이 %.1f ± %.1f"%(top.mean(),top.std()))
print("48.5 m로 맞춘 높이: 사진 평균±σ | 도면 | 차이 | Lucangeli")
for i in np.argsort(N.mean(0)):
    k=L[i];g=(1080-dr[k])/981*48.5
    print(f"{k:10s} {N[:,i].mean():6.2f} ±{N[:,i].std():.2f} | {g:6.2f} | {N[:,i].mean()-g:+.2f}",("| %.2f"%(luc[k]/214*48.5) if k in luc else ""))
