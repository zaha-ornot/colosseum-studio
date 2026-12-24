"""외벽 사진(pa_colosseo_esterno.jpg)에서 층 높이를 구한다.
가정: 평면 187.8x155.6 타원, 80칸 등간격. 도면이나 문헌의 높이 값은 쓰지 않는다.
점 = 반기둥 축 위의 눈읽기 좌표(원본 px). A..E = 오른쪽에서 왼쪽으로 기둥 5개."""
import numpy as np, itertools
from scipy.optimize import least_squares
P={ # level: [(x,y)] A..E
'L1_foot':[(404,800),(322,810),(252,806),(197.5,805),(155,802)],
'L1_cap':[(404,683.7),(322,688.7),(252,691),(197.5,697.5),(155,702)],
'L2_foot':[(404,647.5),(321,653.7),(252,660),(197.5,667),(156,672.5)],
'L2_base':[(404,622.5),(321,627),(252,635.5),(197.5,644.5),(156,651)],
'L2_cap':[(404,503.7),(321,512),(252,531),(197.5,543.7),(156,558.7)],
'L3_foot':[None,(325,480),(256,493.7),(203,507.5),(161.5,523)],
'L3_base':[(406,448.7),(325,460),(256,475),(203,491),(161.5,508.7)],
'L3_cap':[(406,331),(325,350),(256,368.7),(203,392.5),(161.5,415.5)],
'L4_ledge':[None,(322,286),(256,310),(203,335),None],
'L4_cap':[None,(322,153.7),(256,183.7),(203,215),(166,247.5)]}
L=list(P); W,H=1200,969
a,b=187.8/2,155.6/2
t=np.linspace(0,2*np.pi,20001);X=np.c_[a*np.cos(t),b*np.sin(t)]
s=np.r_[0,np.cumsum(np.hypot(*np.diff(X,axis=0).T))];per=s[-1]
def ring(u):
    u=np.mod(u,per);return np.interp(u,s,X[:,0]),np.interp(u,s,X[:,1])
def Rm(y,p,r):
    cy,sy,cp,sp,cr,sr=np.cos(y),np.sin(y),np.cos(p),np.sin(p),np.cos(r),np.sin(r)
    f=np.array([cp*cy,cp*sy,sp]);R=np.array([sy,-cy,0]);U=np.cross(R,f)
    return np.array([cr*R+sr*U,cr*U-sr*R,f])
def proj(q,u,z):
    f,cy0,cx,cy,cz,yaw,pit,rol=q
    x,y=ring(u);d=np.c_[x-cx,y-cy,z-cz]@Rm(yaw,pit,rol).T
    return W/2+f*1000*d[:,0]/d[:,2],cy0*100-f*1000*d[:,1]/d[:,2]
obs=[(i,j,*P[k][j]) for i,k in enumerate(L) for j in range(5) if P[k][j]]
I=np.array([o[0] for o in obs]);J=np.array([o[1] for o in obs]);O=np.array([o[2:] for o in obs],float)
def res(v,sgn,w=1):
    q=v[:8];u0=v[8];z=np.r_[0,v[9:]]
    x,y=proj(q,u0+sgn*J*per/80,z[I]);r=np.r_[x-O[:,0],y-O[:,1]]
    return np.r_[np.clip(np.nan_to_num(r,nan=1e4),-1e4,1e4)*w,(q[1]-H/200)*.05,q[7]*20]
def fit(bay=None):
    out=[]
    for sgn in(1,-1):
        for u0 in np.arange(0,per,per/16):
            j=np.arange(5);x,y=ring(u0+sgn*2*per/80);n=np.array([x/a**2,y/b**2]);n/=np.hypot(*n)
            for rot in(-.9,-.45,0,.45,.9):
                c,ss=np.cos(rot),np.sin(rot);m=np.array([c*n[0]-ss*n[1],ss*n[0]+c*n[1]])
                D=70;cx,cy=x+m[0]*D,y+m[1]*D
                # 사진에서 점들은 왼쪽 1/3에 있다
                yaw=np.arctan2(y-cy,x-cx)-.35
                v=np.r_[1.0,H/200,cx,cy,2,yaw,.05,0,u0,8,10.5,12,20,22,23.5,31,35,45]
                try:r=least_squares(res,v,args=(sgn,),x_scale=np.r_[.1,1,10,10,1,.1,.1,.05,5,np.ones(9)],max_nfev=150)
                except Exception:continue
                q=r.x
                if 0.4<q[0]<4 and .5<q[4]<12 and (q[2]/a)**2+(q[3]/b)**2>1.2: out.append((r.cost,sgn,r.x))
    return sorted(out,key=lambda o:o[0])
if __name__=="__main__":
    F=fit();print(len(F),"해"); seen=[]
    for c,sg,v in F:
        k=(round(c,1),round(v[8],0))
        if k in seen: continue
        seen.append(k); rms=np.sqrt(2*c/len(obs)/2)
        print(f"rms {rms:.2f}px sgn{sg} f{v[0]*1000:.0f} cy{v[1]*100:.0f} cam({v[2]:.0f},{v[3]:.0f},{v[4]:.1f}) u0/bay {v[8]/per*80:.1f}")
        print("   ",{k:round(z,2) for k,z in zip(L,np.r_[0,v[9:]])})
        if len(seen)>7:break
