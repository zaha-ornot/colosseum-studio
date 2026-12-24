"""유적판의 닳음. build_looktest.py가 만든 돌들을 가는 격자로 다시 짜서 한 덩어리로 만들고, 모서리를 고르지 않게 깎고, 바위 스캔(CC0)의 굴곡으로 파낸다.
사용: python3 tools/weather_ruin.py [입력=lt_aged_raw] [출력=lt_aged] [첫칸 끝칸]
정도와 위치는 사진(reference/photos, 저장소에 없음)을 눈으로 맞춘 추정(X)이다. 유적판은 사진 비교용이고 촬영에는 쓰지 않는다."""
import bpy,sys,os,json,time
import numpy as np
from scipy import sparse
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+"/tools")
from plan_curve import ring
a_=sys.argv[1:];SRC=a_[0] if a_ else "lt_aged_raw";DST=a_[1] if len(a_)>1 else "lt_aged"
J=json.load(open(R+"/reference/dimensions.json"));V={i["id"]:i["value"] for i in J["items"]}
AO,BO,NB=V["outer_major"]/2,V["outer_minor"]/2,V["bays"]
t=np.linspace(0,2*np.pi,40001);xy=np.c_[AO*np.cos(t),BO*np.sin(t)];s=np.r_[0,np.cumsum(np.hypot(*np.diff(xy,axis=0).T))];PER=s[-1];B=PER/NB
def bend(v):a=np.interp(np.mod(v[:,0],PER),s,t);return np.c_[(*ring(AO,BO,a,v[:,1]),v[:,2])]
KB=[float(x) for x in a_[2:4]] or [2.6,12.4]
VOX=float(os.environ.get("VOX",".018"));NEAR=4.3   # 카메라에 가까운 칸
rng=np.random.default_rng(80);T3=rng.random((64,64,64)).astype("f4")
def vn(p,f,sd=0):
    """3차원 값 잡음 0~1"""
    q=p*f+np.array([sd*7.3,sd*3.1,sd*5.7]);i=np.floor(q).astype(np.int32);u=(q-i).astype("f4");u=u*u*(3-2*u);r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):r=r+T3[(i[:,0]+a)&63,(i[:,1]+b)&63,(i[:,2]+c)&63]*(u[:,0] if a else 1-u[:,0])*(u[:,1] if b else 1-u[:,1])*(u[:,2] if c else 1-u[:,2])
    return r
def fb(p,f,sd=0,o=3):return sum(vn(p,f*2.03**k,sd+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
def step(x,a,b):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def tex(n):
    a=np.asarray(Image.open(R+f"/assets/rock/{n}_disp_2k.jpg").convert("L").resize((1024,1024),Image.LANCZOS)).astype("f4");return np.clip((a-a.mean())/a.std(),-2.5,2.5)
TX={n:tex(n) for n in("rock_08","rock_06","worn_rock_natural_01")}
def tri(p,n,T,tile):
    """스캔 높이를 세 방향에서 입힌다"""
    w=np.abs(n)**4;w/=w.sum(1,keepdims=True);r=0
    for k,(i,j) in enumerate(((1,2),(0,2),(0,1))):
        x=p[:,i]/tile*1024+k*311;y=p[:,j]/tile*1024+k*97;i0=np.floor(x).astype(int);j0=np.floor(y).astype(int);a=x-i0;b=y-j0;m=1023
        r=r+w[:,k]*((T[j0&m,i0&m]*(1-a)+T[j0&m,(i0+1)&m]*a)*(1-b)+(T[(j0+1)&m,i0&m]*(1-a)+T[(j0+1)&m,(i0+1)&m]*a)*b)
    return r
def normals(p,f):
    n=np.cross(p[f[:,2]]-p[f[:,0]],p[f[:,3]]-p[f[:,1]]);o=np.zeros_like(p)
    for k in range(4):
        for c in range(3):o[:,c]+=np.bincount(f[:,k],n[:,c],len(p))
    return o/np.maximum(np.linalg.norm(o,axis=1),1e-12)[:,None]
bpy.ops.wm.open_mainfile(filepath=f"{R}/build/{SRC}.blend");T0=time.time()
NAMES=[o.name for o in bpy.data.objects if o.type=="MESH" and o.data.attributes.get("flat") and o.name.split("_L")[0] in("wall","columns","capitals","mould","entab","dado","corridor_out")and o.name[-1] in "123"]
raw=[];pre={}
for n in NAMES:
    m=bpy.data.objects[n].data;k=len(m.vertices);v=np.empty(k*3,"f");m.attributes["flat"].data.foreach_get("vector",v);v=v.reshape(-1,3)
    sid=np.empty(k,"f");m.attributes["sid"].data.foreach_get("value",sid)
    lt=np.empty(len(m.polygons),"i");m.polygons.foreach_get("loop_total",lt);lv=np.empty(len(m.loops),"i");m.loops.foreach_get("vertex_index",lv);o=np.argsort(sid,kind="stable");g=np.r_[0,np.nonzero(np.diff(sid[o]))[0]+1];U,W=v[o,0],v[o,2];raw.append((n,v,sid,lt,lv));pre[n]=(o,g,np.r_[g[1:],len(o)],np.minimum.reduceat(U,g),np.maximum.reduceat(U,g),np.minimum.reduceat(W,g),np.maximum.reduceat(W,g))
def soup(u0,u1,z0,z1):
    vs,lv_,lt_,sd=[],[],[],[];c=0
    for n,v,sid,lt,lv in raw:   # 돌(sid) 단위로 통째로 고른다: 닫힌 덩어리여야 안팎이 정해진다
        o,g,e,a0,a1,b0,b1=pre[n];ok=(a0<u1)&(a1>u0)&(b0<z1)&(b1>z0)
        if not ok.any():continue
        kv=np.zeros(len(v),bool);kv[o]=np.repeat(ok,e-g);st=np.r_[0,np.cumsum(lt)[:-1]];kf=kv[lv[st]];mp=np.cumsum(kv)-1
        vs.append(v[kv]);sd.append(sid[kv]);lv_.append(mp[lv[np.repeat(kf,lt)]]+c);lt_.append(lt[kf]);c+=kv.sum()
    m=bpy.data.meshes.new("soup");v=np.concatenate(vs);lv=np.concatenate(lv_);lt=np.concatenate(lt_)
    m.vertices.add(len(v));m.vertices.foreach_set("co",v.astype("f").ravel());m.loops.add(len(lv));m.loops.foreach_set("vertex_index",lv.astype("i"));m.polygons.add(len(lt));m.polygons.foreach_set("loop_start",np.r_[0,np.cumsum(lt)[:-1]].astype("i"));m.update(calc_edges=True)
    m.attributes.new("sid","FLOAT","POINT").data.foreach_set("value",np.concatenate(sd));return m
def sampler():
    """원래 돌의 번호를 가장 가까운 면에서 읽어 온다"""
    g=bpy.data.node_groups.new("sidx","GeometryNodeTree");g.interface.new_socket("G",in_out="INPUT",socket_type="NodeSocketGeometry");g.interface.new_socket("G",in_out="OUTPUT",socket_type="NodeSocketGeometry")
    N=g.nodes.new;i=N("NodeGroupInput");o=N("NodeGroupOutput");ob=N("GeometryNodeObjectInfo");ob.name="SRC";sn=N("GeometryNodeSampleNearestSurface");at=N("GeometryNodeInputNamedAttribute");at.data_type="FLOAT";at.inputs[0].default_value="sid";st=N("GeometryNodeStoreNamedAttribute");st.data_type="FLOAT";st.domain="POINT";st.inputs["Name"].default_value="sid"
    L=g.links.new;L(ob.outputs["Geometry"],sn.inputs[0]);L(at.outputs[0],sn.inputs["Value"]);L(i.outputs[0],st.inputs[0]);L(sn.outputs[0],st.inputs["Value"]);L(st.outputs[0],o.inputs[0]);return g
NG=sampler();col=bpy.context.scene.collection;holes=0
def chunk(u0,u1,z0,z1,vx,idx):
    global holes
    pad=.35;sm=soup(u0-pad,u1+pad,z0-pad,z1+pad);so=bpy.data.objects.new("s",sm);col.objects.link(so);ro=bpy.data.objects.new("r",sm);col.objects.link(ro)
    r=ro.modifiers.new("r","REMESH");r.mode="VOXEL";r.voxel_size=vx;r.adaptivity=0;q=ro.modifiers.new("g","NODES");q.node_group=NG
    NG.nodes["SRC"].inputs[0].default_value=so
    d=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(ro.evaluated_get(d))
    n=len(me.vertices);p=np.empty(n*3,"f");me.vertices.foreach_get("co",p);p=p.reshape(-1,3).astype("f8");f=np.empty(len(me.loops),"i");me.loops.foreach_get("vertex_index",f);f=f.reshape(-1,4);sid=np.empty(n,"f");me.attributes["sid"].data.foreach_get("value",sid)
    for o in(so,ro):bpy.data.objects.remove(o)
    bpy.data.meshes.remove(me);bpy.data.meshes.remove(sm)
    keep=((p[f][:,:,0]>u0-pad)&(p[f][:,:,0]<u1+pad)&(p[f][:,:,2]>z0-pad)&(p[f][:,:,2]<z1+pad)&(p[f][:,:,1]<2.75)).all(1);f=f[keep];us=np.zeros(n,bool);us[f]=1;mp=np.cumsum(us)-1;p=p[us];sid=sid[us];f=mp[f];n=len(p)
    e=np.concatenate([f[:,[a,(a+1)%4]] for a in range(4)]);A=sparse.coo_matrix((np.ones(len(e)*2,"f4"),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();A.data[:]=1;dg=np.maximum(np.asarray(A.sum(1)).ravel(),1);M=sparse.diags(1/dg)@A
    def sm_(x,rad):
        for _ in range(max(1,int(round((rad/vx)**2)))):x=.5*x+.5*(M@x)
        return x
    p0=p.copy();P1=sm_(p,.028);N1=normals(P1,f);P2=sm_(P1,.085)
    # 이음: 이웃 꼭짓점의 돌 번호가 다른 곳
    j=np.zeros(n);df=np.abs(sid[e[:,0]]-sid[e[:,1]])>1e-6;j[e[df].ravel()]=1;j=sm_(j,.022);j=np.clip(j/.55,0,1)
    heavy=step(fb(p0*[1,.4,.8],.16,3,2),.50,.66)   # 칸 단위로 많이 상한 자리
    up=np.clip(N1[:,2],0,1);x1=((p-P1)*N1).sum(1);x2=((p-P2)*N1).sum(1)
    w1=.45+.55*step(fb(p0,1.3,5),.35,.62);y=p-N1*(np.maximum(x1,0)*w1)[:,None]+N1*(np.maximum(-x1,0)*.35)[:,None]
    sp=step(fb(p0,2.1,9)+.10*heavy,.55,.63)   # 덩어리가 떨어진 자리
    y=y-N1*(np.maximum(((y-P2)*N1).sum(1),0)*sp*.95)[:,None]
    ex=np.clip(np.maximum(x2,0)/.022,0,1)   # 드러난 모서리일수록 깊이 파인다
    a=tri(p0,N1,TX["rock_08"],1.35);b=tri(p0,N1,TX["worn_rock_natural_01"],.9);c=tri(p0,N1,TX["rock_06"],2.3)
    dep=np.maximum(0,a+.3)*(.0022+.0075*ex*(.35+.65*sp)+.0055*heavy)+np.maximum(0,b)*(.0014+.004*ex+.003*heavy)+np.maximum(0,c-.3)*(.011*sp*ex+.016*heavy*step(fb(p0,.9,21),.5,.62))
    dep+=j*(.002+.030*step(fb(p0,1.9,13),.50,.72)*(1+.8*heavy))   # 벌어진 이음은 드물고, 폭과 깊이가 이어지며 바뀐다
    # 드럼은 배가 1~2 cm 흔들린다
    dep+=.011*step(fb(p0,.75,31),.45,.75)
    # 꺾쇠 구멍: 이음 위에 짝으로
    fr=np.nonzero((j>.75)&(N1[:,1]<-.9)&(p0[:,1]<.75))[0]
    if len(fr):
        r_=np.random.default_rng(1000+idx);pick=r_.permutation(fr);pt=p0[pick[:4000]];cell=np.floor(pt[:,[0,2]]/[.55,.45]).astype(int);_,ui=np.unique(cell,axis=0,return_index=True);pt=pt[ui];pt=pt[r_.random(len(pt))<.50*step(fb(pt,.35,41,2),.36,.60)+.05];G=[]
        for q in pt:
            k=1 if r_.random()<.45 else 2;dx=r_.uniform(.08,.15)
            for i in range(k):G.append((q[0]+(i*2-1)*dx*(k>1),q[2]+r_.normal(0,.012),r_.uniform(.022,.040)*(1+.5*(r_.random()<.15)),r_.uniform(.020,.034),r_.uniform(.05,.11)))
        from scipy.spatial import cKDTree
        mk=np.nonzero((N1[:,1]<-.75)&(p0[:,1]<.8))[0];K=cKDTree(p0[mk][:,[0,2]])
        for gx,gz,rx,rz,gd in G:
            ii=mk[K.query_ball_point((gx,gz),.09)]
            if not len(ii):continue
            wob=1+.35*(vn(p0[ii],22,idx%50)-.5)*2;h=np.hypot((p0[ii,0]-gx)/rx,(p0[ii,2]-gz)/rz)/wob;dep[ii]=np.maximum(dep[ii],gd*step(-h,-1.25,-.72))
            holes+=1
    y=y-N1*dep[:,None];y=y*.7+.3*(M@y)
    cf=p0[f].mean(1);kf=(cf[:,0]>=u0)&(cf[:,0]<u1)&(cf[:,2]>=z0)&(cf[:,2]<z1);f=f[kf];us=np.zeros(n,bool);us[f]=1;mp=np.cumsum(us)-1;y=y[us];sid=sid[us];f=mp[f]
    m=bpy.data.meshes.new(f"ruin_{idx}");m.vertices.add(len(y));m.vertices.foreach_set("co",bend(y).astype("f").ravel());m.loops.add(f.size);m.loops.foreach_set("vertex_index",f.astype("i").ravel());m.polygons.add(len(f));m.polygons.foreach_set("loop_start",np.arange(0,f.size,4).astype("i"));m.update(calc_edges=True)
    m.attributes.new("flat","FLOAT_VECTOR","POINT").data.foreach_set("vector",y.astype("f").ravel());m.attributes.new("sid","FLOAT","POINT").data.foreach_set("value",sid);m.shade_smooth();m.materials.append(MT)
    c0=m.vertices[f[0,0]].normal;col.objects.link(bpy.data.objects.new(m.name,m));return len(f)
MT=bpy.data.objects[NAMES[0]].data.materials[0];tot=0;idx=0
ZR=[(float(x),float(y)) for x,y in (q.split(":") for q in os.environ.get("ZR","6.9:12.4,12.4:17.8,17.8:23.2,23.2:28.4,28.4:34.4").split(","))]
for k in np.arange(KB[0],KB[1],.5):
    for z0,z1 in ZR:
        dist=max(0,k-NEAR);vx=round(VOX*(1+.22*dist),4)
        idx+=1;tot+=chunk(k*B,min(k+.5,KB[1])*B,z0,z1,vx,idx)
    print(f"칸 {k:.1f} 격자 {vx*100:.1f} cm 면 {tot/1e6:.1f}M {time.time()-T0:.0f}초",flush=True)
print("꺾쇠 구멍",holes)
# 새로 짠 자리의 원래 면을 지운다
zl,zh=ZR[0][0],ZR[-1][1]
for n,v,sid,lt,lv in raw:
    m=bpy.data.objects[n].data;st=np.r_[0,np.cumsum(lt)[:-1]];cu=np.add.reduceat(v[lv,0],st)/lt;cz=np.add.reduceat(v[lv,2],st)/lt;kill=(cu>=KB[0]*B)&(cu<KB[1]*B)&(cz>=zl)&(cz<zh)&(np.add.reduceat(v[lv,1],st)/lt<2.75)
    if not kill.any():continue
    import bmesh;b=bmesh.new();b.from_mesh(m);b.faces.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.faces[i] for i in np.nonzero(kill)[0]],context="FACES");b.to_mesh(m);b.free()
bpy.data.node_groups.remove(NG);bpy.ops.wm.save_as_mainfile(filepath=f"{R}/build/{DST}.blend",compress=False);print("저장",DST,f"{tot/1e6:.1f}M 면 {time.time()-T0:.0f}초")
