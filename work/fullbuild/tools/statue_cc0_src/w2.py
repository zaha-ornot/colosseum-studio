"""여인 1: 아테나의 비늘 갑옷(아이기스), 메두사, 뱀을 지우고 얇은 옷 주름으로 바꾼 뒤 오른팔을 붙인다 -> F1.npz"""
from parts import *
import shapely
d=np.load('WH.npz');v,f=d['v'],d['f']
def poly(P,x,z,s=.006):
    i=shapely.contains_xy(shapely.Polygon(P),x,z);T=cKDTree(np.concatenate([np.linspace(a,b,60) for a,b in zip(P,np.roll(P,-1,0))]));dd=T.query(np.c_[x,z])[0];return np.where(i,ss(dd,0,s),0)
def fit(m,sgn,deg=5):
    x,y,z=v[m].T;X=lambda x,z:np.stack([((x+.06)/.09)**i*((z-.74)/.09)**j for i in range(deg+1) for j in range(deg+1-i)],1);A=X(x,z);w=np.ones(len(x))
    for _ in range(14):c=np.linalg.lstsq(A*w[:,None],y*w,rcond=None)[0];r=sgn*(y-A@c);w=np.where(r>0,1/(1+(r/.0010)**2),1/(1+(r/.004)**2))   # 튀어나온 무늬는 무시
    return lambda x,z:X(x,z)@c
FR=np.array([(-.150,.655),(-.150,.80),(-.105,.822),(-.075,.800),(-.035,.792),(.0,.806),(.024,.80),(.032,.76),(.032,.70),(.014,.668),(-.03,.672),(-.08,.660),(-.13,.650)]);BK=np.array([(.0,.812),(-.06,.822),(-.15,.80),(-.15,.655),(-.138,.668)])
n=lambda x,z,s:np.sin(31*x+47*z+s)+.7*np.sin(83*x-39*z+2*s)
from scipy.spatial import cKDTree
def vn(v,f):
    c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);N=np.zeros_like(v);[np.add.at(N,f[:,j],c) for j in range(3)];return N/(np.linalg.norm(N,axis=1)[:,None]+1e-20)
for P,sg in((FR,-1),(BK,1)):
    x,y,z=v.T;side=(y<.018) if sg<0 else (y>.018);w=poly(P,x,z)*side;m=w>0;N=vn(v,f);g=fit((w>.3)&(N[:,1]*sg>.45),sg)
    xx,zz=x[m],z[m];px=-.055 if sg<0 else -.05
    # 어깨에서 허리로 퍼지는 잔주름 + 목 밑의 늘어진 주름
    an=np.arctan2(xx-px,.93-zz);ph=30*an+.55*n(xx,zz,1);h=(np.abs(np.sin(ph))**.8-.55)*.0030*ss(.93-zz,.10,.19)
    if sg<0:u=(zz-.80)+.0-5.5*(xx-px)**2;q=np.abs(np.sin(np.pi*u/.0125+.4*n(xx,zz,3)))**.8-.55;k=np.exp(-((zz-.772)/.018)**2)*np.exp(-((xx-px)/.04)**2);h=h*(1-k)+q*.0030*k
    y2=g(xx,zz)+sg*(.0015+h);v=v.copy();v[m,1]=y[m]*(1-w[m])+y2*w[m]
v,f=vox(v,f,.0009)
SH=np.array([-.112,.018,.752]);EL=np.array([-.163,.034,.600]);WR=np.array([-.190,-.052,.497])
arm=tube(*sp3([SH+[.02,0,.012],SH+[-.012,.002,-.02],(SH+EL)/2+[-.006,-.003,0],EL,(EL*.45+WR*.55)+[-.002,.004,0],WR],[.030,.034,(.0265,.029),(.0235,.025),(.022,.021),(.0165,.0195)]),m=80)
H=handat(WR,[-.012,-.050,-.075],[-1,.25,-.05],True,.90);arm=vox(*join(arm,H),.0009);x_=np.linalg.norm(arm[0]-WR,axis=1);arm=(relax(*arm,(1-ss(x_,.014,.028)),160),arm[1])
sl=ridged([SH+[.062,-.001,.030],SH+[.028,-.001,.024],SH+[-.008,0,.000],SH*.62+EL*.38+[-.004,0,0],SH*.40+EL*.60+[-.002,-.002,0]],[(.012,.024),(.026,.036),(.036,.040),(.034,.039),(.034,.040)],N=17,a=.12,seed=2,open_=.10)
v,f=join((v,f),arm,sl);v,f=vox(v,f,.0009);r=np.linalg.norm((v-(SH+[.0,0,.004]))/[1,1,1.1],axis=1);sh=ss(v[:,0],-.098,-.080)*(1-ss(v[:,0],-.050,-.035))*ss(v[:,2],.70,.72)*(1-ss(v[:,2],.80,.82));v=relax(v,f,sh,25)
np.savez('F1.npz',v=v,f=f);print(len(f));sheet(v,f,'f1.png',(-.28,.2,0,.98),(0,-60,90,180),420);sheet(v,f,'f1b.png',(-.24,.16,.46,.98),(-15,-60,180),560)
