"""마무리: 크기를 2.30 m로 맞추고 45만, 3만 삼각형으로 줄인다. fin.py <형상> <정수리 높이(원본 단위)> <이름>"""
import sys;from geo import *
bpy.ops.wm.read_factory_settings(use_empty=True);src,top,out=sys.argv[1],float(sys.argv[2]),sys.argv[3];HP=.07
d=np.load(src+'.npz');v,f=d['v'],d['f'];H=(d['hv'],d['hf']) if 'hv' in d else None;d=None;top=top or max(v[:,2].max(),H[0][:,2].max() if H else 0)   # H: 따로 새긴 머리(남성). 고운 채로 붙인다
def apron(v,sd,sg,k,P):   # 아레초 상의 겉옷 앞판은 거의 평평하다: 묶은 허리에서 부채꼴로 당겨진 주름을 새로 새긴다(손질, X). 상마다 다르게
    x,y,z=(v/k*[sg,1,1]).T;r=np.random.default_rng(sd);n=sum(a*np.sin(p*x+q*z+o) for a,p,q,o in zip(r.normal(0,.5,7),r.uniform(-30,30,7),r.uniform(-14,14,7),r.uniform(0,6.3,7)))
    dx,dz=x-P[0],P[1]-z;d=np.hypot(dx,dz);an=np.arctan2(-dx,dz);t=an*P[2]+.26*n+.7*np.sin(an*3.1+sd);i=np.floor(t).astype(int);i-=i.min();m=i.max()+1;A=r.uniform(.25,1.35,m);p=r.uniform(.7,1.9,m);e=r.uniform(.08,.30,m);u=np.abs(np.sin(np.pi*t))**p[i]*A[i]*ss(d,e[i]*.35,e[i])
    u=u+.55*np.exp(-((z-(P[1]-.13-.35*np.abs(x-P[0])))/.012)**2)*ss(-x,-.0,.05);w=ss(z,.246,.262)*(1-ss(z,.575,.605))*ss(x,-.172,-.150)*(1-ss(x,.020,.046))*ss(-y,.0,.03);return v+np.c_[0*x,-w*(.0105*u-.0020)*k,0*x]
if out[-1] in 'AB':v=apron(v,*{'A':(3,1,1.,(.085,.690,10.)),'B':(8,1,1.,(-.02,.86,20.))}[out[-1]])
def lodw(v,f,n,c,r):   # 머리 둘레는 촘촘하게 남기고 줄인다
    N_=len(f);o=mk(v,f);g=o.vertex_groups.new(name='h');w=ss(np.linalg.norm(v-c,axis=1),r*.8,r*1.15);b=np.round(w*10)/10
    for q in np.unique(b):g.add(np.flatnonzero(b==q).tolist(),float(q),'REPLACE')
    m=o.modifiers.new('d','DECIMATE');v=f=w=b=None;m.vertex_group='h';m.vertex_group_factor=1.;m.ratio=n/N_;return ev(o)
HC=None
if out[-1] in 'ABC':   # 여인상의 머리: 얕은 이목구비와 머리카락의 결을 키우고(손질, X) 고운 채로 남긴다
    k=1.885 if out[-1]=='C' else 1.;HC=np.array([-.042,.0,.895])*k*([-1,1,1] if out[-1]=='C' else [1,1,1]);HR=.088*k;d=np.linalg.norm(v-HC,axis=1);q=np.flatnonzero((d<HR*1.25)[f].all(1));a,b=clean(v,f[q]);id_=np.unique(f[q]);L,_=lap(a,b)
    S=sl_.splu((sp.eye(len(a),format='csr')+(38. if out[-1]=='C' else 55.)*L).tocsc());z=np.c_[tuple(S.solve(a[:,j]) for j in range(3))];N=np.cross(z[b[:,1]]-z[b[:,0]],z[b[:,2]]-z[b[:,0]]);n=np.zeros_like(a);[np.add.at(n,b[:,j],N) for j in range(3)];n/=np.linalg.norm(n,axis=1)[:,None]+1e-20
    dt=((a-z)*n).sum(1).clip(-.004*k,.004*k);v[id_]=a+n*(dt*.95*(1-ss(d[id_],HR*.95,HR*1.2)))[:,None];S=L=z=N=n=a=b=d=q=id_=None
s=(2.30-HP+.006)/top;v=v*s;z0=v[:,2].min();v[:,2]-=z0;HC=None if HC is None else HC*s-[0,0,z0]
v,f=vox(v,f,float((sys.argv[4:] or ['.0030'])[0]));ft=v[v[:,2]<.06];c=(ft[:,:2].min(0)+ft[:,:2].max(0))/2;v[:,:2]-=c;v[:,2]+=HP-.006;HC=None if HC is None else HC+[-c[0],-c[1],HP-.006]
print(len(f),flush=True);nh=150000 if H else 0;h=lod(v,f,450000-nh) if HC is None else lodw(v,f,450000,HC,HR*s);v=f=None;l=lod(*h,30000-nh//25)
if H:H=(H[0]*s-[c[0],c[1],z0-HP+.006],H[1]);hh=lod(*H,nh);h=join(h,hh);l=join(l,lod(*hh,nh//25))
np.savez(out+'_f.npz',v=h[0],f=h[1],lv=l[0],lf=l[1],ft=ft[:,:2]-c);print(out,len(h[1]),len(l[1]),h[0].min(0).round(2),h[0].max(0).round(2),flush=True)
if HC is not None:print('머리 삼각형',(np.linalg.norm(h[0]-HC,axis=1)<HR*s)[h[1]].all(1).sum(),(np.linalg.norm(l[0]-HC,axis=1)<HR*s)[l[1]].all(1).sum())
