"""전체뷰용 조립(보고용 준비본): python3 tools/assemble_full.py -> build/full_lod1.blend
외벽 80칸 간략판(work/fullbuild/build/fb_s*_lod1.blend) + 안쪽은 비례 모형. 검수 대상이 아니다.
fb_s*_lod1.blend는 work/fullbuild/tools/fb_all.sh로 다시 만든다. 렌더는 render_looktest.py에 BLEND=full_lod1"""
import bpy,glob,json,math,os,sys,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+"/tools");import cavea;from plan_curve import ring
J=json.load(open(R+"/reference/dimensions.json"));V={i["id"]:i["value"] for i in J["items"]};AO,BO=V["outer_major"]/2,V["outer_minor"]/2;DEP=AO-V["podium_face"][0]/2
bpy.ops.wm.open_mainfile(filepath=R+"/build/blockout.blend");sc=bpy.context.scene
def mesh(o,v,f,mi=None,smooth=False):   # 물체의 메시만 바꾼다(이름과 재질은 그대로)
    me=bpy.data.meshes.new(o.name);me.from_pydata([tuple(map(float,q)) for q in v],[],f)
    for m in o.data.materials:me.materials.append(m)
    if mi is not None:me.polygons.foreach_set("material_index",mi)
    if smooth:me.polygons.foreach_set("use_smooth",[True]*len(f))
    me.update();o.data=me
def velarium():
    """차양(모양 전체가 X, 학설). 근거가 있는 것은 돛대 240개(B)와 가운데가 열린 형태(자료들이 대체로 일치)뿐이고 줄과 천의 구성은 모두 학설이다(work/research/RESEARCH2.md 3절).
    돛대 끝을 잇는 바깥 밧줄 고리와 가운데 밧줄 고리 사이에 돛대마다 줄 하나(240)를 걸고, 그 위에 칸마다 한 폭(80폭, 폭마다 돛대 3개)을 틈 없이 편다.
    길이 44.7 m는 S15(C). 폭 수는 표의 40폭(C, 폭 11.6 m) 대신 80폭: 40폭을 지키면 바깥에서 폭 사이가 1.9 m씩 벌어진다. 80폭의 바깥 폭 약 6.6 m는 표의 범위(40~240폭, 2~12 m) 안이다.
    낙차 3.0 m, 줄의 처짐 0.9 m, 천의 처짐, 폭 사이 틈 0.12 m는 X"""
    DROP,SAG,GAP=3.0,.9,.12;N=16;H=4
    v=np.array([q.co[:] for q in bpy.data.objects["masts"].data.vertices]).reshape(240,8,3);z1=v[...,2].max();T=np.array([m[m[:,2]>z1-.01].mean(0) for m in v]);T[:,2]=z1-.40   # 돛대 끝 0.4 m 아래에 묶는다
    t=np.linspace(0,2*np.pi,40001);s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.c_[AO*np.cos(t),BO*np.sin(t)],axis=0).T))];PER=s[-1];e=cavea.bay_edges(V,PER)
    u=np.array([e[j//3]+(e[j//3+1]-e[j//3])*(2*(j%3)+1)/6 for j in range(240)]);x,y=ring(AO,BO,np.interp(u%PER,s,t),math.sqrt(V["velarium"]["length"]**2-DROP**2));I=np.c_[x,y,np.full(240,z1-.40-DROP)]
    k=np.array([np.argmin(np.hypot(*(T[:,:2]-np.array(ring(AO,BO,np.interp(q%PER,s,t),0.))).T)) for q in u]);assert len(set(k))==240;T=T[k]
    rope=lambda j,f:T[j%240]*(1-f)+I[j%240]*f-np.array([0,0,SAG*math.sin(math.pi*f)])
    P=[];F=[];mi=[]
    for b in range(80):   # 한 폭: 칸 가운데 돛대의 앞뒤로 1.5 간격씩
        for q in range(3):
            i0=len(P)
            for i in range(N+1):
                f=i/N
                for h in range(H+1):
                    p=-.5+q+h/H;g=np.clip(p,-.5+GAP/4.4,2.5-GAP/4.4);j=int(np.floor(g));w=g-j;Q=rope(3*b+j,f)*(1-w)+rope(3*b+j+1,f)*w;Q[2]-=(.50*(1-f)+.15)*4*w*(1-w);P.append(Q+[0,0,.03])
            for i in range(N):
                for h in range(H):a=i0+i*(H+1)+h;F.append((a,a+1,a+H+2,a+H+1));mi.append(0)
    def tube(L,r,close=False):   # 네모 단면 밧줄
        L=np.array(L);n=len(L);d=np.roll(L,-1,0)-np.roll(L,1,0) if close else np.gradient(L,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];a=np.cross(d,[0,0,1.]);a/=np.linalg.norm(a,axis=1)[:,None];c=np.cross(a,d);i0=len(P)
        for q in range(n):
            for m in range(6):P.append(L[q]+r*(math.cos(m*math.pi/3)*a[q]+math.sin(m*math.pi/3)*c[q]))
        for q in range(n if close else n-1):
            for m in range(6):F.append(tuple(i0+z for z in(q*6+m,q*6+(m+1)%6,((q+1)%n)*6+(m+1)%6,((q+1)%n)*6+m)));mi.append(1)
    for j in range(240):tube([rope(j,f)-[0,0,.03] for f in np.linspace(0,1,N+1)],.045)
    tube(T,.05,True);tube(I,.09,True)
    o=bpy.data.objects["velarium_hypothesis"];o.data.materials.append(bpy.data.materials["wood"]);mesh(o,P,F,mi,True);p=np.array(P);print("차양",len(F),"면, 높이 %.2f~%.2f"%(p[:,2].min(),p[:,2].max()))
def vomitoria():
    """관중석 출입구: 비례 모형은 2.5 m 안쪽을 벽으로 막아 두어 해가 정면으로 드는 쪽에서 메워진 판처럼 보인다. 그 끝벽을 5 m 뒤로 물려 어두운 통로로 이어지게 하고, 두께 없는 옆 칸막이에 치수표의 두께(side_t)를 준다"""
    t=np.linspace(0,2*np.pi,40001);PER=np.hypot(*np.diff(np.c_[AO*np.cos(t),BO*np.sin(t)],axis=0).T).sum();O=cavea.openings(J,V,PER);o=bpy.data.objects["cavea"];v=np.array([q.co[:] for q in o.data.vertices]);F=[tuple(p.vertices) for p in o.data.polygons];K=[]
    ends=[]
    for q in O:_,xe,z,ze,_=cavea.inner(q);ends.append((q["U"],DEP-xe,z,ze))
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.c_[AO*np.cos(t),BO*np.sin(t)],axis=0).T))];E=[np.r_[np.array(ring(AO,BO,np.interp(U%PER,s,t),d)),z,ze] for U,d,z,ze in ends];n=0
    for f in F:
        p=v[list(f)];a,b=p[:,2].min(),p[:,2].max();c=p[:,:2].mean(0)
        if any(abs(a-z)<.002 and abs(b-ze)<.002 and np.hypot(*(c-[X,Y]))<1.6 and np.ptp(p[:,2])>.5 for X,Y,z,ze in E):n+=1;continue
        K.append(f)
    mesh(o,v,K);m=bpy.data.materials.new("vom_dark");m.use_nodes=True;m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.10,.085,.07,1);W=[];G=[]   # 끝벽 뒤로 5 m 이어지는 어두운 통로(X). 비워 두면 좌석 밑으로 바깥이 비친다
    for q,(U,d,z,ze) in zip(O,ends):
        h=(q["w"]+q["bt"])*PER/(PER-2*math.pi*(DEP-(q["xs"]+q["xw"])/2));i=len(W)
        for dd in(d+.03,d-5.):
            for u,zz in((U-h,z),(U+h,z),(U+h,ze),(U-h,ze)):W.append((*map(float,ring(AO,BO,np.interp(u%PER,s,t),dd)),zz))
        G+=[(i+a,i+(a+1)%4,i+4+(a+1)%4,i+4+a) for a in range(4)]+[(i+4,i+5,i+6,i+7)]
    e=bpy.data.objects.new("vomitoria_passage",bpy.data.meshes.new("p"));sc.collection.objects.link(e);e.data.materials.append(m);mesh(e,W,G);o=bpy.data.objects["cavea_vomitoria_sides"];v=np.array([q.co[:] for q in o.data.vertices]);P=[tuple(p.vertices) for p in o.data.polygons];W=[];G=[]
    for a,b in zip(P[::2],P[1::2]):
        for f,g in((a,b),(b,a)):
            A,B=v[list(f)],v[list(g)];d=B-A;d[:,2]=0;d/=np.linalg.norm(d,axis=1)[:,None];i=len(W);m=len(f);W+=list(A)+list(A+d*J["vomitoria_profile"]["side_t"]);G+=[tuple(range(i,i+m)),tuple(range(i+2*m-1,i+m-1,-1))]+[(i+q,i+(q+1)%m,i+m+(q+1)%m,i+m+q) for q in range(m)]
    mesh(o,W,G);print("출입구",len(O),"곳, 뺀 끝벽 면",n)
velarium();vomitoria()
DROP=("facade_L","entab_","half_columns","pedestals","L4_","shields","corbels","masts","stylobate","pavement","X_","cippi","ground","statue_placeholders","tribunes_estimate","parapets")
for o in list(bpy.data.objects):
    if o.name.startswith(DROP):bpy.data.objects.remove(o)
F=sorted(glob.glob(R+"/work/fullbuild/build/fb_s*_lod1.blend"));assert len(F)==16,F
for f in F:
    with bpy.data.libraries.load(f) as(a,b):b.objects=a.objects
    for o in b.objects:sc.collection.objects.link(o)
for D in(bpy.data.meshes,bpy.data.materials,bpy.data.node_groups):   # 주두는 다른 파일을 가리키므로 이 파일로 가져온다
    for x in list(D):
        if x.library:x.make_local()
base={}
for m in sorted(bpy.data.materials,key=lambda m:m.name):base.setdefault(m.name.split(".")[0],m)
for k,m in base.items():m.name=k
for o in bpy.data.objects:
    if o.type=="MESH":
        for i,m in enumerate(o.data.materials):
            if m:o.data.materials[i]=base[m.name.split(".")[0]]
for o in bpy.data.objects:
    if o.type!="MESH":continue
    if o.name=="floor_0":o.location.z-=.02
    elif o.name.startswith(("wall2_L1","wall3")):   # 바닥을 내린 만큼 벽 밑이 떠서 하늘이 비치지 않게 늘인다
        for v in o.data.vertices:
            if abs(v.co.z)<.001:v.co.z=-.06
base['marble'].use_nodes=True;base['marble'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.40,.355,.285,1)   # 전경에서 안쪽이 하얗게 뜨지 않게
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=R+"/build/full_lod1.blend",compress=True)
print(len(bpy.data.objects),"물체",sum(len(o.data.polygons) for o in bpy.data.objects if o.type=="MESH"),"면",sorted(base))
