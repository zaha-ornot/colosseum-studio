"""전체 외벽 준비본 자동 검사: python3 tools/fb_check.py <LOD> [이름] -> build/fb_check_lod<LOD>.json
칸 수와 폭, 축 출입구, 부재 중복·누락, 이음새 틈(광선), 반복 무늬를 본다."""
import bpy,json,os,sys,glob,hashlib,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));LOD=sys.argv[1];OUT=([x for x in sys.argv[2:] if x[0]!="-"] or ["fb"])[0]
D=json.load(open(R+"/reference/dimensions.json"));V={i["id"]:i["value"] for i in D["items"]};Z=V["storey_levels"];O=json.load(open(R+"/reference/orders.json"));P=O["part_m"];SB=O["wall_setback_m"]
AO,BO=V["outer_major"]/2,V["outer_minor"]/2;NB=80;t=np.linspace(0,2*np.pi,40001);s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.c_[AO*np.cos(t),BO*np.sin(t)],axis=0).T))];PER=s[-1]
w=np.ones(NB)*(PER-4*(V["entrance_w"]-V["arch_w"]))/NB
for k in(0,20,40,60):w[k]+=V["entrance_w"]-V["arch_w"]
e0=np.r_[0,np.cumsum(w)]-w[0]/2;edge=np.array([e0[k%NB]+PER*(k//NB) for k in range(160)])
S=[];FAIL=0
def ok(n,c,m=""):
    global FAIL;FAIL+=not c;S.append([n,bool(c),str(m)]);print("통과" if c else "실패",n,m,flush=True)
def fl(o):
    m=o.data;v=np.empty(len(m.vertices)*3,"f");m.attributes["flat"].data.foreach_get("vector",v);return v.reshape(-1,3).astype(float)
def sid(o):m=o.data;v=np.empty(len(m.vertices),"f");m.attributes["sid"].data.foreach_get("value",v);return v
def tris(o):m=o.data;m.calc_loop_triangles();a=np.empty(len(m.loop_triangles)*3,"i");m.loop_triangles.foreach_get("vertices",a);return a.reshape(-1,3)
BZ=[0,Z["L2_base"],Z["L3_base"]];bays=[];cols={1:[],2:[],3:[],4:[]};caps={3:{},4:{}};joints={};arch={};hsh={};edges={};nv=nt=0;cor={};masts=[];segs=[];depth={};mb=0;mat_gap=[]
WO=("wall_L","dado_L","entab_L","top_wall");WALLS=("wall_L","dado_L","entab_L","mould_L","top_wall","columns_L","pilasters","corridor_","X_light_block")
def local_bvh(o_list,u,half=1.6):
    """칸 경계 u 근처만 평면 좌표로 모은다"""
    VV=[];FF=[];n=0
    for v,f in o_list:
        x=v[:,0][f];m=(x.min(1)<u+half)&(x.max(1)>u-half)   # 꼭짓점이 아니라 삼각형의 폭으로 고른다(긴 삼각형이 빠지면 헛구멍이 생김)
        if m.any():
            i,j=np.unique(f[m],return_inverse=True);VV.append(v[i]);FF.append(j.reshape(-1,3)+n);n+=len(i)
    return BVHTree.FromPolygons(np.concatenate(VV).tolist(),np.concatenate(FF).tolist()) if VV else None
US=np.arange(-.96,.97,.08)+.013;ZS=np.arange(.1,49.6,.11)
RAW=[0]
def shoot(b):
    """바깥(-d)과 회랑 쪽(+d)에서 쏜 광선이 처음 닿는 깊이"""
    out=[]
    for d0,dr in((-3,1),(3.4,-1)):
        a=np.full((len(ZS),len(US)),np.nan)
        for i,z in enumerate(ZS):
            for j,u in enumerate(US):
                if dr<0 and z>33.9 :continue
                h=b.ray_cast(Vector((uc_+u,d0,z)),Vector((0,dr,0)),6.4)
                if h[0] is None:   # 줄눈(약 2~3 mm)을 정통으로 지난 광선인지, 6 mm보다 넓은 틈인지 가른다
                    RAW[0]+=1;hh=[b.ray_cast(Vector((uc_+u+e_,d0,z)),Vector((0,dr,0)),6.4)[0] for e_ in(-.003,.003)]
                    if None not in hh:a[i,j]=(hh[0][1]+hh[1][1])/2
                else:a[i,j]=h[0][1]
        out.append(a)
    return out
# 정밀 훑기(검수 17의 조건): 이음새 ±10 cm를 2.5 mm 간격으로. 기둥은 이음새를 가리므로 빼고 벽, 엔타블러처, 회랑만 본다
UF=np.arange(-.10,.1001,.0025)+.0003;ZF=np.arange(.055,49.6,.055)
def sweep(b,uc):
    A=[]
    for d0,dr,zm in((-3,1,99),(3.4,-1,33.9)):
        a=np.full((len(ZF),len(UF)),np.nan)
        for i,z in enumerate(ZF):
            if z>zm:a[i]=0;continue
            for j,u in enumerate(UF):
                h=b.ray_cast(Vector((uc+u,d0,z)),Vector((0,dr,0)),6.4)
                if h[0] is not None:a[i,j]=h[0][1]*dr
        if dr>0:   # 3층 코니스 까치발(모딜리언)과 장미 장식 사이는 정상적인 빈 곳. 뒤의 코니스 면(d -0.316)보다 앞이면 그 면으로 친다
            r_=(ZF>33.76)&(ZF<33.90);a[r_]=np.where(a[r_]<-.30,-.316,a[r_])
        A.append(a)
    return A
def runs(a,dp=.03):
    """줄마다 앞면(중앙값)보다 dp 넘게 깊거나 아예 뚫린 자리가 이어진 폭(mm)과, 뚫린 광선 수"""
    m=np.nanmedian(a,axis=1,keepdims=True);o=np.isnan(a)|(a-m>dp);best=np.zeros(len(a),int);cur=np.zeros(len(a),int);at=np.zeros(len(a),int)
    for j in range(a.shape[1]):cur=np.where(o[:,j],cur+1,0);n=cur>best;best[n]=cur[n];at[n]=j
    return best*2.5,at,int(np.isnan(a).sum())
FS=[];FC=[]
rs=[];rc=[];prev=None;first=None;seam=[];ctrl=[]
files=sorted(glob.glob(R+f"/build/{OUT}_s*_lod{LOD}.blend"))
def cmp_(a,b):  # a=이음새, b=이음새 아닌 칸 경계: 빈 곳 수와 깊이 차
    return [int(np.isnan(x).sum()) for x in a]
for fi,f in enumerate(files+files[:1]):
    bpy.ops.wm.open_mainfile(filepath=f);K0,K1=bpy.context.scene["seg"];wrap=fi==len(files)
    ob={o.name.split("_",1)[1]:o for o in bpy.data.objects if o.type=="MESH"}
    if "-break" in sys.argv and K0==7 and not wrap:
        o=ob["wall_L1"];v=fl(o);g=sid(o);k=(np.abs(v[:,0]-edge[7])<1.3)&(v[:,2]>3)&(v[:,2]<4);bad=np.unique(g[k]);print("일부러 지운 돌",len(bad))
        import bmesh;m=bmesh.new();m.from_mesh(o.data);m.verts.ensure_lookup_table();bmesh.ops.delete(m,geom=[m.verts[i] for i in np.flatnonzero(np.isin(g,bad))],context="VERTS");m.to_mesh(o.data);m.free()
    geo=[(n,fl(o),tris(o)) for n,o in ob.items() if n.startswith(WALLS)]
    if "-gap" in sys.argv and K0==7 and not wrap:geo=[(n,v+[.008,0,0],f_) for n,v,f_ in geo]   # 검사 시험: 구간 하나를 8 mm 밀어 이음새를 벌린다
    if not wrap:
        segs.append((K0,K1));bays+=range(K0,K1+1);mb+=os.path.getsize(f)/1e6
        for n,o in ob.items():
            c="capital_L" in n
            if c:caps[int(n[9])][int(n.split("_")[-1])%NB]=o.data.name
            else:
                nv+=len(o.data.vertices);nt+=sum(p.loop_total-2 for p in o.data.polygons)
        for n,v,f_ in geo:
            if n.startswith("columns_L") or n=="pilasters_L4":
                i=int(n[-1]);zt=[1.5,14.5,26.5,41][i-1];q=v[(v[:,2]>zt)&(v[:,2]<zt+4)];cols[i]+=[((float(x.min())+float(x.max()))/2,k) for k in range(K0-1,K1+3) for x in [q[np.abs(q[:,0]-edge[k])<.8][:,0]] if len(x)]
            if n.startswith("corridor_"):   # 회랑 벽기둥도 칸 경계마다 하나인지
                q=v[(v[:,2]>(2 if n[-1]=="1" else 14.5))&(v[:,2]<(5 if n[-1]=="1" else 17))];cor.setdefault(n,[]).extend(k%NB for k in range(K0-1,K1+3) if ((np.abs(q[:,0]-edge[k])<.5)&(np.abs(q[:,0]-edge[k])>.4)).any())
            if n[:6] in("wall_L",) and n[-1] in "123":
                i=int(n[-1])-1;g=sid(ob[n]);ix=np.argsort(g,kind="stable");b_=np.flatnonzero(np.r_[True,np.diff(g[ix])!=0]);vv=v[ix];lo=np.minimum.reduceat(vv,b_);hi=np.maximum.reduceat(vv,b_)
                body=(lo[:,1]<SB[i]+.02)&(hi[:,0]-lo[:,0]>.1)
                for k in range(K0,K1+1):
                    c=(edge[k]+edge[k+1])/2;m=(v[:,2]>BZ[i]+.3)&(v[:,2]<BZ[i]+3)&(np.abs(v[:,0]-c)<3.4);l=v[m&(v[:,0]<c)][:,0].max();r=v[m&(v[:,0]>c)][:,0].min();arch[(i,k%NB)]=(float(r-l),float((l+r)/2-c))
                    m=(np.abs(v[:,0]-c)<.06)&(v[:,2]>BZ[i]+4.5);arch[("h",i,k%NB)]=float(v[m][:,2].min()-BZ[i])
                    q=body&(lo[:,0]>edge[k])&(lo[:,0]<edge[k+1]);joints.setdefault(k%NB,[]).append(np.c_[lo[q,0]-c,lo[q,2]])
            if n=="wall_L4":
                g=sid(ob[n]);ix=np.argsort(g,kind="stable");b_=np.flatnonzero(np.r_[True,np.diff(g[ix])!=0]);lo=np.minimum.reduceat(v[ix],b_)
                for k in range(K0,K1+1):
                    c=(edge[k]+edge[k+1])/2;q=(lo[:,1]<SB[3]+.02)&(lo[:,0]>edge[k])&(lo[:,0]<edge[k+1]);joints[k%NB].append(np.c_[lo[q,0]-c,lo[q,2]])
        for n,o in ob.items():
            if "capital_L" in n:continue
            v=fl(o);h=hashlib.md5(np.round(v-[v[:,0].min(),0,0],3).tobytes()).hexdigest();hsh.setdefault(h,[]).append(o.name)
        v=fl(ob["masts"]);masts+=[len(v)/(14*22)]
        # 비교용: 구간 안쪽 칸 경계 하나
        uc_=edge[K0+2];b=local_bvh([(v,f_) for n,v,f_ in geo],uc_);FC.append((K0+2,sweep(local_bvh([(v,f_) for n,v,f_ in geo if not n.startswith(("columns_L","pilasters"))],uc_,.6),uc_)));RAW[0]=0;ctrl.append((K0+2,shoot(b)));rc.append(RAW[0])
    if prev is not None:
        k=K0;uc_=edge[k] if not wrap else edge[82]
        cur=[(v+[PER if wrap else 0,0,0],f_) for n,v,f_ in geo];b=local_bvh(prev+cur,uc_);nc=[(v+[PER if wrap else 0,0,0],f_) for n,v,f_ in geo if not n.startswith(("columns_L","pilasters"))];FS.append((k,sweep(local_bvh(pn+nc,uc_,.6),uc_)));RAW[0]=0;seam.append((k,shoot(b)));rs.append(RAW[0])
        # (홍예 받침은 벽보다 5 mm만 나와 있어 벽과 엔타블러처끼리만 본다)
        # 겹침: 두 구간의 앞면이 같은 자리에 있으면 이중 벽이다
        ba=local_bvh(pw,uc_);bb_=local_bvh([(v+[PER if wrap else 0,0,0],f_) for n,v,f_ in geo if n.startswith(WO)],uc_);A,B=shoot(ba)[0],shoot(bb_)[0];q_=(np.abs(A-B)<.004);wh=sorted({(round(float(ZS[i]),1),round(float(US[j]),1),round(float(A[i,j]),2)) for i,j in zip(*np.nonzero(q_))});print('겹침',k,wh[:12]) if '-v' in sys.argv else 0;mat_gap.append((k,int((np.abs(A-B)<.004).sum()),int(np.sum(~np.isnan(A)&~np.isnan(B)))))
    prev=[(v,f_) for n,v,f_ in geo];pn=[(v,f_) for n,v,f_ in geo if not n.startswith(("columns_L","pilasters"))];pw=[(v,f_) for n,v,f_ in geo if n.startswith(WO)]
print("구간",segs)
ok("칸 80개가 한 번씩",sorted(x%NB for x in bays)==list(range(NB)),len(bays));ok("칸 폭의 합 = 둘레",abs(w.sum()-PER)<1e-6,f"{w.sum():.3f} m")
for i in cols:
    n=[k%NB for _,k in cols[i]];off=[abs(u-edge[k]) for u,k in cols[i]];ok(f"{i}층 기둥 80개, 중복 없음",sorted(n)==list(range(NB)),f"{len(n)}개, 위치 차 최대 {max(off)*1000:.0f} mm")
for o_ in caps:
    q=[caps[o_].get(k) for k in range(NB)];ok(f"{o_}층 주두 80개",None not in q,len(set(q)));adj=sum(q[k]==q[(k+1)%NB] for k in range(NB));ok(f"{o_}층 같은 주두가 이웃하지 않음",adj==0,adj)
    per={p:float(np.mean([q[k]==q[(k+p)%NB] for k in range(NB)])) for p in range(1,41)};b=max(per,key=per.get);L=max(l for l in range(1,20) if any(q[a:a+l]==q[c:c+l] for a in range(NB-l) for c in range(a+1,NB-l+1)));ok(f"{o_}층 주두 배열의 주기",per[b]<.4,f"가장 비슷한 간격 {b}칸 일치율 {per[b]:.2f}, 같은 배열이 되풀이된 최대 길이 {L}")
for i in range(3):
    for name,ks,want in(("출입구 4칸",[0,20,40,60],V["entrance_w"]),("일반 76칸",[k for k in range(NB) if k%20],V["arch_w"])):
        a=np.array([arch[(i,k)] for k in ks]);ok(f"{i+1}층 {name} 아치 폭 {want}",np.abs(a[:,0]-want).max()<.05 and np.abs(a[:,1]).max()<.03,f"{a[:,0].min():.3f}~{a[:,0].max():.3f}, 중심 차 최대 {np.abs(a[:,1]).max()*1000:.0f} mm")
        h=[arch[("h",i,k)] for k in ks];x=V[f"arch_h{i+1}"]+(want-V["arch_w"])/2;ok(f"{i+1}층 {name} 아치 높이 {x:.2f}",max(abs(q-x) for q in h)<.05,f"{min(h):.3f}~{max(h):.3f}")
[ok(f"{n} 벽기둥 80개, 중복 없음",sorted(x)==list(range(NB)),len(x)) for n,x in cor.items()]
ok("돛대 240개",round(sum(masts))==240,sum(masts))
# 이음새: 아치 층의 기둥 폭(±0.96 m) 안에서 앞뒤로 뚫린 곳과 0.3 m보다 깊은 틈
def stat(L):
    miss=[int(np.isnan(a[0]).sum()) for _,a in L];return miss
def deep(a):
    x=a[0];y=np.nanmedian(x,axis=1,keepdims=True);return int((x-y>.35).sum())
def deepb(a):
    x=a[1][:300];y=np.nanmedian(x,axis=1,keepdims=True);return int((y-x>.35).sum()+0)
ms,mc=stat(seam),stat(ctrl);ds=[deep(a) for _,a in seam];dc=[deep(a) for _,a in ctrl];n_=len(US)*len(ZS)
def fill(a):
    n=0
    for i in range(3):
        q=(ZS>BZ[i]+.2)&(ZS<BZ[i]+7.7);n+=int((np.abs(a[0][q]-SB[i]-.03)<.004).sum())
    return n
fs,fc=[fill(a) for _,a in seam],[fill(a) for _,a in ctrl];ok("돌이 빠져 채움벽이 보이는 광선",max(fs)<=max(fc)+6,f"이음새 {fs}, 비교 {fc}")
ok(f"이음새 {len(seam)}곳: 6 mm보다 넓게 뚫린 곳",max(ms)<=max(mc),f"이음새 최대 {max(ms)}/{n_}, 비교 칸 경계 최대 {max(mc)}/{n_}")
print("     줄눈을 정통으로 지난 광선(양방향 합): 이음새",rs,"비교",rc)
ok("이음새의 깊은 틈",max(ds)<=max(dc)+3,f"이음새 {ds}, 비교 {dc}")
bs=[int(np.isnan(a[1][:300]).sum()) for _,a in seam];bc=[int(np.isnan(a[1][:300]).sum()) for _,a in ctrl];ok("회랑 쪽 면에서 뚫린 광선",max(bs)<=max(bc),f"이음새 최대 {max(bs)}, 비교 최대 {max(bc)}")
ok("이음새에서 두 구간이 겹친 앞면",max(x[1] for x in mat_gap)<=12,f"{[x[1] for x in mat_gap]} (광선 {n_}개 중)")
for sd,nm in((0,"바깥 면"),(1,"회랑 쪽 면")):
    Q=[(k,*runs(a[sd])) for k,a in FS];C_=[(k,*runs(a[sd])) for k,a in FC];w_=lambda L:[float(x[1].max()) for x in L];n_6=lambda L:[int((x[1]>6).sum()) for x in L]
    ok(f"이음새 ±10 cm, 2.5 mm 간격, {nm}: 넓은 틈의 최대 폭",max(w_(Q))<=max(max(w_(C_)),5.),f"이음새 {w_(Q)} mm, 비교 {w_(C_)} mm")
    ok(f"이음새 ±10 cm, {nm}: 6 mm보다 넓은 틈이 있는 높이 수",max(n_6(Q))<=max(n_6(C_)),f"이음새 {n_6(Q)}, 비교 {n_6(C_)} ({len(ZF)}줄 중)")
    ok(f"이음새 ±10 cm, {nm}: 완전히 뚫린 광선",max(x[3] for x in Q)<=max(x[3] for x in C_),f"이음새 {[x[3] for x in Q]}, 비교 {[x[3] for x in C_]} ({len(ZF)*len(UF)}개 중)")
    if "-v" in sys.argv:
        for L,t_ in((Q,"이음새"),(C_,"비교")):
            if sd==0:print("    6 mm 넘는 줄:",t_,[(k,round(float(ZF[i]),2),float(b_[i]),round(float(UF[at[i]])*1000)) for k,b_,at,_ in L for i in np.flatnonzero(b_>6)])
            for k,b_,at,_ in L[:4]:print("   ",t_,k,[(round(float(ZF[i]),2),float(b_[i]),round(float(UF[at[i]])*1000)) for i in np.argsort(-b_)[:6]])
# 반복: 칸마다 세로 줄눈 자리(칸 중심 기준)를 비교
du=sorted({y.split("_",1)[1] for x in hsh.values() if len(x)>1 for y in x});ok("완전히 같은 메시 없음(주두, 방패 제외; LOD1은 마모가 없어 매끈한 부재가 같을 수 있음)",not [x for x in du if x not in("shields","X_light_block")] or LOD!="0",du)
J=[np.concatenate(joints[k]) for k in range(NB)];best=[];al=[]
for a in range(NB):
    for b in range(a+1,NB):
        if (a%20==0)!=(b%20==0) or (a%2)!=(b%2):continue
        A,B=J[a],J[b];d=np.abs(A[:,None,0]-B[None,:,0])<.02;z=np.abs(A[:,None,1]-B[None,:,1])<.05;m=float((d&z).any(1).mean());al.append(m);best.append((m,a,b))
best.sort(reverse=True);ok("줄눈이 2 cm 안에서 일치하는 비율(칸 쌍)",best[0][0]<np.median(al)+.25,f"중앙값 {np.median(al):.2f}, 최대 {best[0][0]:.2f} ({best[0][1]}번과 {best[0][2]}번). 홍예석처럼 자리가 정해진 돌이 바탕값을 만든다")
print(f"고유 정점 {nv/1e6:.2f}M, 고유 삼각형 {nt/1e6:.2f}M, 구간 파일 {mb:.0f} MB, 실패 {FAIL}")
if not {"-gap","-break"}&set(sys.argv):json.dump({"status":"준비본","lod":LOD,"unique_verts":nv,"unique_tris":nt,"seg_mb":mb,"fail":FAIL,"checks":S},open(R+f"/build/{OUT}_check_lod{LOD}.json","w"),ensure_ascii=False,indent=1);sys.exit(bool(FAIL))
