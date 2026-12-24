"""비례 모형(관중석, 차양, 조각상 자리, 현관 자리)과 정밀 외벽의 좌표 맞물림 검사. LOD1 구간을 외벽 대표로 쓴다.
python3 tools/fb_fit.py -> build/fb_fit.json.  판정: 맞음 / 어긋남(고칠 값 제시)"""
import bpy,json,os,sys,glob,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));D=json.load(open(R+"/reference/dimensions.json"));V={i["id"]:i["value"] for i in D["items"]};O=json.load(open(R+"/reference/orders.json"))
AO,BO=V["outer_major"]/2,V["outer_minor"]/2;NB=80;t=np.linspace(0,2*np.pi,40001);s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.c_[AO*np.cos(t),BO*np.sin(t)],axis=0).T))];PER=s[-1]
w=np.ones(NB)*(PER-4*(V["entrance_w"]-V["arch_w"]))/NB;w[::20]+=V["entrance_w"]-V["arch_w"];edge=np.r_[0,np.cumsum(w)]-w[0]/2;cen=(edge[1:]+edge[:-1])/2
sys.path.insert(0,R+"/tools");from plan_curve import inverse
def ud(v):
    """x,y,z -> 둘레 u, 벽면에서 안쪽 깊이 d, z"""
    a,d=inverse(AO,BO,v[:,0],v[:,1]);return np.c_[np.interp(a,t,s),d,v[:,2]]
F={}
for f in sorted(glob.glob(R+"/build/fb_s*_lod1.blend")):
    bpy.ops.wm.open_mainfile(filepath=f)
    for o in bpy.data.objects:
        if "capital" in o.name:continue
        n=o.name.split("_",1)[1];v=np.empty(len(o.data.vertices)*3,"f");o.data.vertices.foreach_get("co",v);F.setdefault(n,[]).append(ud(v.reshape(-1,3).astype(float)))
F={k:np.concatenate(v) for k,v in F.items()}
bpy.ops.wm.open_mainfile(filepath=R+"/build/"+os.environ.get("BLK","fb_blockout")+".blend");B={}
for o in bpy.data.objects:
    v=np.empty(len(o.data.vertices)*3,"f");o.data.vertices.foreach_get("co",v);v=v.reshape(-1,3).astype(float);B[o.name]=v if o.name in("arena_floor",) else ud(v[np.hypot(v[:,0],v[:,1])>15])
Q=[]
def ok(n,c,m,fix=""):c=None if c is None else bool(c);Q.append(dict(item=n,ok=c,measured=m,fix=fix));print("참고  " if c is None else "맞음  " if c else "어긋남",n,"|",m,"|",fix)
SB=O["wall_setback_m"];back=[F[f"wall_L{i}"][:,1].max() for i in(1,2,3,4)];front=[F[f"wall_L{i}"][:,1].min() for i in(1,2,3,4)];print("외벽 안쪽 면 d",np.round(back,3),"바깥 면",np.round(front,3))
# 회랑 바닥과 볼트
for i in(1,2,3):
    d=B[f"floor_{i}"][:,1].min();b=F[f"entab_L{i}"][:,1].max();ok(f"회랑 바닥 {i} 바깥 끝 - {i}층 엔타블러처 안쪽 면",d<=b,f"바닥 d {d:.3f}, 외벽 {b:.3f}, 틈 {1000*(d-b):.0f} mm",f"바닥 시작을 d={b-.05:.2f}로" if d>b else "")
    zf=B[f"floor_{i}"][:,2].max()
    if i<3:z=F[f"wall_L{i+1}"][:,2].min();ok(f"회랑 바닥 {i} 높이 = {i+1}층 아치 바닥",abs(z-zf)<.02,f"{zf:.3f} / {z:.3f}")
for n,i in(("vault_L1_outer",1),("vault_L2_outer",2),("vault_L3_outer",3)):
    d=B[n][:,1].min();ok(f"{n} 바깥 끝이 외벽 안에 묻힘",d<=back[i-1],f"d {d:.3f}, 외벽 안쪽 면 {back[i-1]:.3f}")
    zt=B[n][:,2].max();zb=F[f"entab_L{i}"][:,2].max();ok(f"{n} 꼭대기",None,f"꼭대기 {zt:.2f}, 그 층 코니스 윗면 {zb:.2f}, 아치 꼭대기(출입구) {[0,12.57,24.37][i-1]+[7.29,6.62,6.6][i-1]+.28:.2f}")
u=B["wall2_L1"];ok("둘째 벽 아치가 외벽 아치와 같은 방사선",None,"같은 칸 경계식(edge)을 씀. 폭은 0.95배(추정)")
# 4층 뒤: 목조 관중석, 열주 뒷벽, 지붕
for n in("ligneis_floor","ligneis_seats","portico_backwall","portico_roof"):
    d=B[n][:,1].min();ok(f"{n} 바깥 끝 - 4층 벽 안쪽 면",n!="portico_backwall" and d<=back[3] or n=="portico_backwall" and d>=back[3],f"d {d:.3f}, 4층 벽 안쪽 면 {back[3]:.3f}",f"4층 벽이 {SB[3]} m 물러난 것이 비례 모형에 없음. 뒷벽을 d={back[3]+.02:.2f}로" if n=="portico_backwall" else "벽 속에 묻히는 것은 무해하나 d=%.2f로 맞추면 겹침이 없음"%(back[3]-.05))
d=B["ligneis_seats"];hi=d[d[:,2]>d[:,2].max()-.05];ok("목조 좌석 맨 윗단의 남는 깊이",None,f"맨 윗단 z {d[:,2].max():.2f}, 비례 모형 뒷벽 기준 깊이 {hi[:,1].max()-V['wall4_t']:.2f} m -> 정밀 벽 기준 {hi[:,1].max()-back[3]:.2f} m")
z=B["portico_roof"][:,2].max();ok("열주 지붕 윗면 - 4층 코니스 윗면",abs(z-F["mould_L4"][:,2].max())<.03,f"{z:.2f} / {F['mould_L4'][:,2].max():.2f}, 벽 꼭대기 {F['top_wall'][:,2].max():.2f}")
# 차양과 돛대
m=F["masts"].reshape(-1,14*22,3);base=m[:,:22].mean(1);top=m[:,-22:].mean(1);ve=B["velarium_hypothesis"];out=ve[ve[:,1]<.25]
ok("차양 바깥 끝 깊이 - 돛대",abs(out[:,1].mean()-top[:,1].mean())<.25,f"차양 d {out[:,1].mean():.2f}, 돛대 꼭대기 d {top[:,1].min():.2f}~{top[:,1].max():.2f}")
ok("차양 바깥 끝 높이 < 돛대 꼭대기",out[:,2].max()<top[:,2].min(),f"차양 z {out[:,2].min():.2f}~{out[:,2].max():.2f}, 돛대 {top[:,2].min():.2f}")
n_=len(ve)//V["velarium"]["sails"];ends=[]
for k in range(V["velarium"]["sails"]):   # 메시에서 돛마다 바깥 변의 양 끝을 읽는다
    q=ve[k*n_:(k+1)*n_];q=q[q[:,1]<.25][:,0];x=(q-q[0]+PER/2)%PER-PER/2;ends+=[(q[0]+x.min())%PER,(q[0]+x.max())%PER]
gap=np.array([np.abs((base[:,0]-e+PER/2)%PER-PER/2).min() for e in ends]);ok("차양 돛의 모서리가 돛대 위에 옴",gap.max()<.3,f"가장 가까운 돛대까지 평균 {gap.mean():.2f}, 최대 {gap.max():.2f} m","돛을 PER/40 등분이 아니라 돛대 번호로 배치. 한 돛 = 돛대 5간격(약 11.3 m), 돛 사이 1간격이면 2칸마다 하나")
r1=ve[(ve[:,1]>2)&(ve[:,1]<8)];d1=r1[:,1].mean();q=(2.6-out[:,1].mean())/(d1-out[:,1].mean());zl=out[:,2].min()*(1-q)+r1[:,2].min()*q;ok("차양이 벽 꼭대기 위로 지나감",zl>F["top_wall"][:,2].max(),f"벽 안쪽 면 위 최저 z {zl:.2f}, 벽 꼭대기 {F['top_wall'][:,2].max():.2f}")
# 조각상 자리
st=B["statue_placeholders"]
for i,(z0,h) in enumerate(((12.57,V["arch_h2"]),(24.37,V["arch_h3"])),2):
    q=st[(st[:,2]>z0-.1)&(st[:,2]<z0+6)];off=np.array([(q[:,0]-c+PER/2)%PER-PER/2 for c in cen]);k=np.abs(off).argmin(0);o=off[k,np.arange(len(q))];n=len(set(k));ok(f"{i}층 조각상 자리",np.abs(o).max()<.7 and q[:,1].min()>front[i-1] and q[:,1].max()<back[i-1] and q[:,2].max()<z0+h,f"{n}칸(주출입구 {'제외' if 0 not in k else '포함'}), d {q[:,1].min():.2f}~{q[:,1].max():.2f}(벽 {front[i-1]:.2f}~{back[i-1]:.2f}), 중심에서 ±{np.abs(o).max():.2f}, 꼭대기 {q[:,2].max():.2f}(아치 {z0+h:.2f})")
    p=B["parapets"];p=p[(p[:,2]>z0-.1)&(p[:,2]<z0+2)];ok(f"{i}층 난간벽과 조각상 받침(따로 떨어져 있거나, 받침이 난간 가운데가 바깥으로 나온 한 몸)",p[:,1].max()<q[:,1].min() or p[:,1].min()>q[:,1].max() or .15<p[:,1].min()-q[:,1].min()<.4 and abs(p[:,1].max()-q[:,1].max())<.05,f"난간 d {p[:,1].min():.2f}~{p[:,1].max():.2f}, 받침 d {q[:,1].min():.2f}~{q[:,1].max():.2f}","한 몸인 것은 B(work/research/RESEARCH2.md 2절), 내민 거리와 두께는 X")
sh=F["shields"];ok("방패 40개(작은 창 칸)",None,f"정밀 d {sh[:,1].min():.2f}~{sh[:,1].max():.2f}")
x=B["X_gates_quadrigas"];q=x[(x[:,2]>12)&(x[:,2]<16)];ok("사두마차 자리(2층 주출입구 앞, X)",q[:,2].min()>=10.45,f"z {q[:,2].min():.2f}~{q[:,2].max():.2f}, d {q[:,1].min():.2f}~{q[:,1].max():.2f}; 1층 코니스 윗면 {10.45}, 돌출 d {F['entab_L1'][:,1].min():.2f}. 현관(X)이 없어 바닥에서 {q[:,2].min()-10.45:.2f} m 떠 있음","현관 크기를 S28에서 읽은 뒤 확정")
# 기단, 포장, 경계석
st=B["stylobate"][:,1].min();pf=F["pavement"];ok("기단 앞 끝",abs(-st-2.15)<.1,f"비례 {st:.2f}(치수표 맨 윗단 {V['stylobate'][1]}), 정밀 -2.15","맨 윗단 1.80(S28 본문) + 아랫단 디딤 0.35(C)")
c=B["cippi"][:,1];ok("경계석이 포장 바깥 끝에 있음",abs(c.mean()-pf[:,1].min())<.4,f"경계석 d {c.min():.2f}~{c.max():.2f}, 포장 끝 {pf[:,1].min():.2f}","")
z=B["ground"];z=z[z[:,1]>-60][:,2].max();ok("포장 윗면과 지면",abs(z+2*V['stylobate'][0])<.05,f"지면 z {z:.2f}, 정밀 포장 윗면 {-2*V['stylobate'][0]:.2f}")
print("어긋남",sum(q["ok"] is False for q in Q),"/",len(Q));json.dump({"status":"준비본","items":Q},open(R+"/build/fb_fit.json","w"),ensure_ascii=False,indent=1)
