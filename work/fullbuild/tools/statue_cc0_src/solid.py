from geo import *
def solid(v,nu,nv,th,wu=1,wv=1,sub=1):
    """판을 매끈하게 한 번 고르고 두께를 준 닫힌 껍질. v는 바깥이 +법선"""
    G=v.reshape(nu,nv,3)
    from scipy.ndimage import gaussian_filter,zoom
    G=np.stack([gaussian_filter(G[...,k],(wu,wv),mode='nearest') for k in range(3)],-1)
    if sub>1:G=np.stack([zoom(G[...,k],sub,order=3,mode='nearest',grid_mode=False) for k in range(3)],-1)
    nu,nv=G.shape[:2];n=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1));n/=np.linalg.norm(n,axis=2)[...,None]+1e-20
    # 바깥 방향 맞추기
    if (n[...,:2]*G[...,:2]).sum()<0:n=-n;fl=True
    else:fl=False
    A=G.reshape(-1,3);B=(G-n*th).reshape(-1,3);i,j=np.meshgrid(np.arange(nu-1),np.arange(nv-1),indexing='ij');a=(i*nv+j).ravel();b=((i+1)*nv+j).ravel();c=b+1;d=a+1
    F=np.r_[np.c_[a,b,c],np.c_[a,c,d]]
    if fl:F=F[:,::-1]
    N=nu*nv;E=[];r=np.r_[np.arange(nv)[::-1][:-1] ,(np.arange(nu)*nv)[:-1],((nu-1)*nv+np.arange(nv))[:-1],(np.arange(nu)[::-1]*nv+nv-1)]
    q=np.roll(r,-1);S=np.r_[np.c_[r,q,q+N],np.c_[r,q+N,r+N]]
    if not fl:S=S[:,::-1]
    return np.r_[A,B],np.r_[F,F[:,::-1]+N,S]
