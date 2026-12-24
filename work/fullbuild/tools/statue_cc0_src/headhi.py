"""헤르메스 머리만 노멀맵 원본 해상도(2048, 화소 약 0.7 mm)로 다시 가져와 깊게 새긴다 -> headD/E/F.npz (head1.npz와 같은 좌표)
예전 head1.npz는 삼각형이 커서 머리카락과 눈매가 뭉개졌다. 얕은 결을 곱으로 키운 것(머리카락, 눈매, 입, 귀)과 E의 수염은 손질(X)이다."""
from geo import *;from scipy.ndimage import map_coordinates as mc
def sub(v,N,f,uv):
    e=np.sort(np.r_[f[:,:2],f[:,1:],f[:,[2,0]]],1);u,i=np.unique(e,axis=0,return_inverse=True);i=i.ravel()+len(v);n=len(f);a,b,c=i[:n],i[n:2*n],i[2*n:]
    v=np.r_[v,(v[u[:,0]]+v[u[:,1]])/2];Nn=N[u[:,0]]+N[u[:,1]];N=np.r_[N,Nn/(np.linalg.norm(Nn,axis=1)[:,None]+1e-20)];A,B,C=uv[:,0],uv[:,1],uv[:,2];ab,bc,ca=(A+B)/2,(B+C)/2,(C+A)/2
    return v,N,np.r_[np.c_[f[:,0],a,c],np.c_[a,f[:,1],b],np.c_[c,b,f[:,2]],np.c_[a,b,c]],np.r_[np.stack([A,ab,ca],1),np.stack([ab,B,bc],1),np.stack([ca,bc,C],1),np.stack([ab,bc,ca],1)]
def vn(v,f):
    n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);N=np.zeros_like(v);[np.add.at(N,f[:,j],n) for j in range(3)];return N/(np.linalg.norm(N,axis=1)[:,None]+1e-20)
def hi():
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=D+'keijiro_ThreeDScans/Hermes.fbx');o=[o for o in bpy.data.objects if o.type=='MESH'][0];m=o.data
    v,f=tri(o);M=np.array(o.matrix_world)[:3,:3];v=v@M.T;li=np.empty(len(f)*3,'i');m.loop_triangles.foreach_get('loops',li);uv=np.empty(len(m.loops)*2,'f');m.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)[li].reshape(-1,3,2).astype(float)
    v-=[(v[:,0].min()+v[:,0].max())/2,(v[:,1].min()+v[:,1].max())/2,v[:,2].min()];v/=v[:,2].max()
    u,i=np.unique(np.round(v,7),axis=0,return_inverse=True);f=i.ravel()[f];v=u;k=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0]);f=f[k];uv=uv[k];N=vn(v,f)
    k=(np.linalg.norm(v-np.array([-.17,-.05,.93]),axis=1)<.15)[f].all(1);f,uv=f[k],uv[k];q=np.unique(f);N=N[q];v,f=clean(v,f);print('머리 원본 삼각형',len(f))
    im=np.asarray(Image.open(D+'keijiro_ThreeDScans/Hermes_normals.png').convert('RGB')).astype(float)/255*2-1;H,W=im.shape[:2]
    for lev in range(6):
        if lev:v,N,f,uv=sub(v,N,f,uv)
        P=v[f];el=np.linalg.norm(P[:,1]-P[:,0],axis=1).mean()
        if lev<2:continue
        c=uv.mean(1);x,y=c[:,0]%1*W-.5,(1-c[:,1]%1)*H-.5;t=np.stack([mc(im[...,j],[y,x],order=1,mode='wrap') for j in range(3)],1);P=v[f]
        e1,e2=P[:,1]-P[:,0],P[:,2]-P[:,0];d1,d2=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0];r=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0];r=np.where(np.abs(r)<1e-16,1e-16,r)[:,None]
        T=(e1*d2[:,1:]-e2*d1[:,1:])/r;Bt=(e2*d1[:,:1]-e1*d2[:,:1])/r;n=N[f].mean(1);n/=np.linalg.norm(n,axis=1)[:,None];T-=n*(T*n).sum(1)[:,None];T/=np.linalg.norm(T,axis=1)[:,None]+1e-20;s=np.sign((np.cross(n,T)*Bt).sum(1))[:,None];Bt=np.cross(n,T)*s
        G=T*t[:,:1]+Bt*t[:,1:2]+n*t[:,2:];G/=np.linalg.norm(G,axis=1)[:,None]+1e-20;cnt=np.maximum(np.bincount(f.ravel(),minlength=len(v)),1)[:,None]
        for _ in range(40):
            P=v[f];c=P.mean(1);dl=np.zeros_like(v)
            for j in range(3):np.add.at(dl,f[:,j],G*((c-P[:,j])*G).sum(1)[:,None])
            v=v+dl/cnt
        print(lev,len(f),'모서리',el,flush=True)
        if len(f)>9e5:break
    return v,f
def smooth(v,f,lam):
    L,_=lap(v,f);A=(sp.eye(len(v),format='csr')+lam*L);S=sl_.splu(A.tocsc());return np.c_[tuple(S.solve(v[:,c]) for c in range(3))]
def face(v,inv=False):   # 얼굴이 -Y를 보게 세운 좌표(drape.head의 roll+7, yaw+14와 같음)
    if inv:return rot(rot(v,np.zeros(3),(0,0,1),-14),np.zeros(3),(0,1,0),-7)
    return rot(rot(v,np.zeros(3),(0,1,0),7),np.zeros(3),(0,0,1),14)
def beard(p,n,rng):
    """짧게 말린 수염(X): 턱과 뺨 아래, 콧수염에 쉼표꼴 뭉치를 겹쳐 얹는다. p는 얼굴 좌표"""
    c=np.array([0,-.018]);th=np.arctan2(p[:,0]-MX,-(p[:,1]-c[1]));R_=.052;s_=th*R_;z=p[:,2];h=np.zeros(len(p))
    zt=np.interp(np.abs(s_),[0,.012,.020,.045,.062,.075],[MZ-.009,MZ-.004,MZ+.002,MZ+.012,MZ+.024,MZ+.034]);zb=np.interp(np.abs(s_),[0,.03,.06,.075],[MZ-.027,MZ-.022,MZ+.000,MZ+.018])   # 턱 밑과 목에는 두지 않는다
    m=ss(zt-z,-.002,.005)*ss(z-zb,-.002,.006)*(1-ss(np.abs(s_),.068,.078))*(1-ss(n[:,1],.2,.6))*ss(n[:,2],-.90,-.50)
    L_=[(a,b) for j,b in enumerate(np.arange(MZ-.034,MZ+.040,.0068)) for a in np.arange(-.078,.078,.0088)+(j%2)*.0044]
    for a,b in L_:
        a+=rng.normal(0,.0014);b+=rng.normal(0,.0012);sg=(np.sign(a) or 1)*(1 if rng.random()<.8 else -1);an=np.radians(-90+sg*rng.uniform(5,38));w=rng.uniform(.0040,.0058);l=rng.uniform(.0072,.0100);A=rng.uniform(.7,1.15)
        k=(np.abs(s_-a)<.014)&(np.abs(z-b)<.014);x,y=s_[k]-a,z[k]-b;u=x*np.cos(an)+y*np.sin(an);q=-x*np.sin(an)+y*np.cos(an)-sg*u*u/.016;w_=w*np.clip(1.05-.55*(u/l+.2)**2,.15,1);r=q/w_
        g=A*np.sqrt(np.clip(1-r*r,0,1))*np.clip(1-(u/l)**4,0,1)*(1+.20*np.cos(2.6*np.pi*r))*(1+.35*u/l);h[k]=np.maximum(h[k],g)
    H=m*(.0022+.0040*h)
    for e in(-1,1):   # 콧수염
        x=e*(p[:,0]-MX);zz=MZ+.0095-.0105*np.maximum(x/.017,0)**1.7;k=ss(x,.0005,.004)*(1-ss(x,.016,.021))*(p[:,1]<-.05);r=(z-zz)/.0036;H=np.maximum(H,k*.0030*np.sqrt(np.clip(1-r*r,0,1))*(1+.25*np.cos(3*np.pi*r+x*500)))
    return H
if __name__=='__main__':
    if not os.path.exists('head2raw.npz'):
        v,f=hi();a,b=np.load('head0.npz')['v'],np.load('head1.npz')['v'];ca,cb=a.mean(0),b.mean(0);U,_,Vt=np.linalg.svd((a-ca).T@(b-cb));R=U@Vt;print('맞춤 오차',np.abs((a-ca)@R+cb-b).max());v=(v-ca)@R+cb;v,f=cut(v,f,(0,0,-.118),(.25,0,-1.));v,f=big(v,f);np.savez('head2raw.npz',v=v,f=f)
    d=np.load('head2raw.npz');v,f=vox(d['v'],d['f'],.0009);v=relax(v,f,np.ones(len(v)),3);v=face(v);print(len(f),flush=True)
    sd=smooth(v,f,55.);n=vn(sd,f);dt=((v-sd)*n).sum(1);ro=smooth(np.c_[np.abs(dt)]*np.ones((1,3)),f,250.)[:,0];g=ss(ro,.00022,.00050)*ss(v[:,2],-.075,-.05);print('결 깊이',np.percentile(np.abs(dt),[50,90,99]),np.percentile(ro,[20,50,80]))
    k=(v[:,2]<-.035)&(v[:,2]>-.09);MX=-.004;MZ=float(os.environ.get('MZ','-.052'))   # 입 가운데(그림으로 확인)
    for K,gh in(('D',.95),('E',.80),('F',1.10)):
        w=v+n*(dt*(.35+gh*g))[:,None]
        if K=='E':w=w+n*beard(v,n,np.random.default_rng(3))[:,None]
        a,b=vox(w,f,.00095);a,b=lod(a,b,170000);np.savez(f'head{K}.npz',v=face(a,True),f=b);print(K,len(b),flush=True)
        I=[shot(a,b,yy,(-.09,.09,-.13,.08),500) for yy in(0,-90,40,180)]+[shot(a[:,[0,1,2]],b,0,(-.03,.03,-.09,.02),260)];W=Image.new('L',(2260,I[0].height));[W.paste(i,(j*500,0)) for j,i in enumerate(I)];W.save(f'head{K}.png')
