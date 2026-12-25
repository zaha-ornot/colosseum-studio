"""전경에서 아치 너머로 보이는 안쪽 회랑(준비본). 외벽 쪽 벽기둥과 볼트 밑 몰딩은 구간 파일에 이미 룩 테스트와 같은 것이 들어 있다. 여기서는 비례 모형으로 남은 것만 고친다.
- 2, 3층 바닥과 1층 둘째 회랑 바닥: 한 장짜리 판 위에 룩 테스트와 같은 포장판(trav_floor)을 깐다. 판 크기와 줄 수는 룩 테스트의 1층 회랑과 같은 추정(X)
- 3층 둘째 벽: 비례 모형의 아치 꼭대기(30.7 m)가 볼트 시작(29.05 m)보다 높아 네모난 검은 구멍으로 보였다. 아치를 볼트 밑에 들어가게 낮춘다. 높이는 X(자료 없음)
- 3층 볼트 시작의 몰딩: 1, 2층 회랑에서 옮겨 온 단순한 띠(X). 벽기둥은 3층에 넣지 않는다(Desgodetz 도판 II, III: C, build_looktest.py와 같음)"""
import bpy,json,math,sys,numpy as np
def build(R):
    sys.path.insert(0,R+"/tools");from plan_curve import ring;import cavea
    V={i["id"]:i["value"] for i in json.load(open(R+"/reference/dimensions.json"))["items"]};AO,BO=V["outer_major"]/2,V["outer_minor"]/2;Z=V["storey_levels"];FL=[0,Z["floor2"],Z["floor3"],Z["floor4"]]
    t=np.linspace(0,2*np.pi,40001);s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.c_[AO*np.cos(t),BO*np.sin(t)],axis=0).T))];PER=s[-1];edge=cavea.bay_edges(V,PER);N=V["bays"];sc=bpy.context.scene;rng=np.random.default_rng(61);INN=2.59
    def bend(v):v=np.asarray(v,float);x,y=ring(AO,BO,np.interp(v[:,0]%PER,s,t),v[:,1]);return np.c_[x,y,v[:,2]]
    def mk(name,VV,F,sid,mat,smooth=False):
        v=np.concatenate(VV);me=bpy.data.meshes.new(name);me.from_pydata(bend(v).tolist(),[],F);me.materials.append(bpy.data.materials[mat]);me.attributes.new("flat","FLOAT_VECTOR","POINT").data.foreach_set("vector",v.astype("f").ravel());me.attributes.new("sid","FLOAT","POINT").data.foreach_set("value",np.concatenate(sid).astype("f"))
        me.update();import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);print(name,len(F),"면");return o
    d2=V["pier_d"]+V["amb1"];d3=d2+V["wall2_t"]+V["amb2"]   # 비례 모형과 같은 자리
    VV=[];F=[];S=[];n=0   # 바닥
    for z,a,b,nr in((FL[1],INN,d3,8),(FL[2],INN,d2+1.4,5),(.006,d2+.35,d3,5)):
        D=np.linspace(a,b,nr+1);D[1:-1]+=rng.uniform(-.2,.2,nr-1)*(b-a)/nr
        for p,q in zip(D,D[1:]):
            c=[rng.uniform(0,.8)]
            while c[-1]<PER+c[0]-2.6:c.append(c[-1]+rng.uniform(1.3,2.6))
            c.append(PER+c[0])
            for u0,u1 in zip(c,c[1:]):
                g=.002;zz=z+.006+rng.normal(0,.0012);VV.append([(u0+g,p+g,zz),(u1-g,p+g,zz),(u1-g,q-g,zz),(u0+g,q-g,zz)]);F.append((n,n+1,n+2,n+3));S.append(np.full(4,rng.random()));n+=4
    mk("inner_slabs",VV,F,S,"trav_floor")
    o=bpy.data.objects["vault_L3_outer"];zs=min(v.co.z for v in o.data.vertices);top=zs-.42;w=V["arch_w"]*.95;VV=[];F=[];S=[];n=0;K=14;z0,z1=FL[2],FL[3];D=(d2,d2+V["wall2_t"])
    for k in range(N):
        e0,e1=edge[k],edge[k+1];c=(e0+e1)/2;r=w/2;sp=top-r;A=np.linspace(math.pi,0,K+1);X=[(c+r*math.cos(a),sp+r*math.sin(a)) for a in A]
        def quad(q):
            nonlocal n
            VV.append(q);F.append((n,n+1,n+2,n+3));S.append(np.full(4,.5));n+=4
        for d in D:
            quad([(e0,d,z0),(c-r,d,z0),(c-r,d,z1),(e0,d,z1)]);quad([(c+r,d,z0),(e1,d,z0),(e1,d,z1),(c+r,d,z1)])
            for (x0,h0),(x1,h1) in zip(X,X[1:]):quad([(x0,d,h0),(x1,d,h1),(x1,d,z1),(x0,d,z1)])
        J=[(c-r,z0)]+X+[(c+r,z0)]
        for (x0,h0),(x1,h1) in zip(J,J[1:]):quad([(x0,D[0],h0),(x1,D[0],h1),(x1,D[1],h1),(x0,D[1],h0)])
        for sg in(-1,1):   # 아치 받침 띠
            x=c+sg*r;a,b=sorted((x-sg*.09,x+sg*.42));B_=[(a,d2-.09),(b,d2-.09),(b,D[1]+.05),(a,D[1]+.05)];lo,hi=sp-.20,sp
            for i in range(4):(p,q),(p2,q2)=B_[i],B_[(i+1)%4];quad([(p,q,lo),(p2,q2,lo),(p2,q2,hi),(p,q,hi)])
            quad([(*q,hi) for q in B_]);quad([(*q,lo) for q in B_])
    bpy.data.objects.remove(bpy.data.objects["wall2_L3"]);mk("wall2_L3",VV,F,S,"stucco")
    PR=[(-.02,-.34),(.05,-.34),(.05,-.22),(.075,-.215),(.075,-.12),(.11,-.08),(.16,-.05),(.16,.0),(-.02,.01)]   # (벽에서 나온 거리, 볼트 시작 기준 높이)
    for nm,d,sg,mt in(("corridor_in_L3",d2,-1,"stucco"),("corridor_out_L3",INN,1,"trav")):
        VV=[];F=[];S=[];n=0;h=len(PR)
        for k in range(N):
            for u0,u1 in((edge[k],(edge[k]+edge[k+1])/2),((edge[k]+edge[k+1])/2,edge[k+1])):
                U=np.linspace(u0+.001,u1-.001,4);VV.append([(u,d+sg*p,zs+q) for p,q in PR for u in U]);F+=[tuple(n+x for x in(j*4+i,((j+1)%h)*4+i,((j+1)%h)*4+i+1,j*4+i+1)) for j in range(h) for i in range(3)];S.append(np.full(h*4,rng.random()));n+=h*4
        mk(nm,VV,F,S,mt)
    for o in bpy.data.objects:
        if o.type=="MESH" and o.name.startswith("vault_"):o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons));o.data.update()
