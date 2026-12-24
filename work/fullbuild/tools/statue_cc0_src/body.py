# 직접 만든 몸(천을 받칠 속몸). 단위 m, 키 1.80, 앞 -Y, 왼쪽 +X
from geo import *
def ell(c,r,n=5,rotz=0,rotx=0):
    b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=n,radius=1);m=bpy.data.meshes.new('s');b.to_mesh(m);b.free();o=bpy.data.objects.new('s',m);v,f=tri(o);bpy.data.objects.remove(o)
    v=v*np.array(r);v=rot(v,np.zeros(3),(1,0,0),rotx);v=rot(v,np.zeros(3),(0,0,1),rotz);return v+np.array(c),f
def tube(P,R,m=40,cap=True):
    """점 P를 지나는 관. R=(반폭1,반폭2) 또는 반지름"""
    P=np.array(P,float);R=np.array([(r,r) if np.isscalar(r) else r for r in R],float);n=len(P);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];V=[]
    h=np.array([1.,0,0]) if abs(T[0,0])<.8 else np.array([0,1.,0])
    for i in range(n):
        a=h-T[i]*(h@T[i]);a/=np.linalg.norm(a);h=a;b=np.cross(T[i],a);t=np.linspace(0,2*np.pi,m,endpoint=False);V.append(P[i]+np.cos(t)[:,None]*a*R[i,0]+np.sin(t)[:,None]*b*R[i,1])
    V=np.concatenate(V+[P[:1],P[-1:]]);F=[]
    for i in range(n-1):
        for j in range(m):k=(j+1)%m;q,r,s,t=i*m+j,i*m+k,(i+1)*m+k,(i+1)*m+j;F+=[(q,r,s),(q,s,t)]
    for j in range(m):k=(j+1)%m;F+=[(n*m,k,j),(n*m+1,(n-1)*m+j,(n-1)*m+k)]
    return V,np.array(F)
def sp3(P,R,n=24):
    from scipy.interpolate import PchipInterpolator as I;P=np.array(P,float);R=np.array([(r,r) if np.isscalar(r) else r for r in R],float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];s=np.linspace(0,t[-1],n);return I(t,P)(s),I(t,R)(s)
RA=[(-.185,.005,1.425),(-.235,.03,1.27),(-.262,.035,1.13),(-.262,-.035,1.02),(-.255,-.135,.93)]    # 오른팔: 어깨, 위팔, 팔꿈치, 팔뚝, 손목
LA=[(.185,.005,1.425),(.232,.035,1.28),(.258,.045,1.12),(.235,-.10,1.085),(.200,-.235,1.10)]       # 왼팔: 굽혀 앞으로
RA2=[(-.185,.005,1.425),(-.225,-.005,1.28),(-.232,-.05,1.14),(-.13,-.150,1.225),(-.035,-.165,1.33)]    # 가슴 앞으로 굽힌 오른팔(망토 속)
LA2=[(.185,.005,1.425),(.235,.03,1.28),(.255,.04,1.12),(.262,-.04,.99),(.262,-.10,.87)]
def body(arms=True,A=None,sw=1):
    q=[ell((0,.0,1.29),(.170,.112,.215)),ell((0,.012,1.40),(.185,.085,.085)),ell((0,.005,.96),(.168,.120,.17)),ell((0,0,1.12),(.148,.105,.18)),tube(*sp3([(0,.015,1.42),(0,.008,1.49),(0,-.010,1.575)],[.080,.066,.061]))]
    q+=[tube(*sp3([(.085,.005,.95),(.10,.005,.50),(.11,.03,.08)],[(.090,.098),(.062,.066),(.045,.05)])),tube(*sp3([(-.085,0,.95),(-.105,-.065,.52),(-.12,.02,.08)],[(.090,.098),(.062,.066),(.045,.05)]))]
    if arms:q+=[tube(*sp3(A,[.062,.053,.045,.045,.031])) for A in(A or(RA,LA))]
    w,g=join(*q);w=w*[sw,1,1] if sw>0 or arms else w*[sw,1,1];v,f=vox(w,g if sw>0 else g[:,::-1],.008);return relax(v,f,np.ones(len(v)),12),f
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True);v,f=body();np.savez('body.npz',v=v,f=f);print(len(f));sheet(v,f,'body.png',(-.65,.65,0,1.7),(0,90,180),420)
