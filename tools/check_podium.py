"""포디움 단면 검사(렌더 없음): PODNEW=1 python3 tools/check_podium.py -> 위에서 광선을 쏘아 단면 높이를 단면표와 비교"""
import os,sys,numpy as np
os.environ.setdefault("NSAND","200");os.environ.setdefault("NGRIT","2000");sys.argv=["build_arena.py","64","1","close"]
f=os.path.join(os.path.dirname(os.path.abspath(__file__)),"build_arena.py");s=open(f).read();i=s.index("# 빛은 외벽 룩 테스트와 같은")
s=s[:i].replace("range(5200)","range(5)").replace("__file__",repr(f));exec(s)
import bpy;from mathutils import Vector as Ve
dg=bpy.context.evaluated_depsgraph_get();dg.update();NEW=PODNEW
for n in("sand","sand_far","grit","podium_est","cavea_core","seats_est","baltei_est","podium_stairs_est","vomitoria_est"):
    o=bpy.data.objects.get(n)
    if o:c=np.empty(len(o.data.vertices)*3,"f");o.data.vertices.foreach_get("co",c);print(n,len(o.data.vertices),"꼭짓점",len(o.data.polygons),"면","유한값" if np.isfinite(c).all() else "NaN 있음","범위",c.reshape(-1,3).min(0).round(2),c.reshape(-1,3).max(0).round(2))
def down(u,x):
    p=pe(np.array([u]),-x,30.)[0];h=sc.ray_cast(dg,Ve(p),Ve((0,0,-1)));return (h[1].z,h[4].name) if h[0] else (np.nan,"없음")
def want(x):
    z=None
    for (a,p),(b,q) in zip(pts,pts[1:]):
        if a<=x<=b and b-a>1e-6:z=max(p,q)
    return z
xs=np.arange(.30,37.8 if NEW else 12.9,.31);L=ss[-1];bad=0;near=0;tot=0;worst=0;shaft=np.array(SHAFT) if NEW else np.zeros(0)
for u in np.linspace(.013,.987,41)*L:
    if len(shaft) and np.abs((u-shaft+L/2)%L-L/2).min()<1.4:continue
    for x in xs:
        if min(abs(x-q[0]) for q in pts)<.09:continue
        if any(abs((u-q["u"]+L/2)%L-L/2)<q["hw"]+q["hb"]+1.10 and q["xn"]-.1<x<q["xw"]+.3 for q in OPS) if NEW else 0:continue
        z,n=down(u,x);w=want(x);tot+=1;d=abs(z-w)
        if d>(.27 if x>5 else .06) or not np.isfinite(z):bad+=1;e2=[down(u+k,x)[0] for k in(-.03,.03)];near+=all(abs(v-w)<.27 for v in e2);print("어긋남 u%.1f x%.2f 표 %.2f 실제 %.2f %s"%(u,x,w,z,n)) if bad<15 else None
print("단면 검사",tot,"곳, 기준(앞면에서 5 m까지 0.06 m, 그 밖은 통로 반단 때문에 0.27 m)을 넘은 곳",bad,"그중 좌우 3 cm에서는 맞는 곳(돌 이음새)",near)
if NEW:   # 출입구: 가운데 바닥 높이, 뒷벽 자리의 머리 공간, 안으로 들어가는 길이, 좌우 칸막이 바깥의 좌석 높이
    o_=[];hd=[];dp=[];sd=[]
    for q in OPS:
        o_.append(max(abs(down(q["u"],x)[0]-q["zf"]) for x in np.linspace(q["xn"]+.05,q["xl"]-.1,3) ))
        p=pe(np.array([q["u"]]),-(q["xw"]+.1),0.)[0];z0=np.interp(q["xw"]+.1,*zip(*[(a,b) for a,b in cavea.inner(q)[0]]));p[2]=z0+.05;h=sc.ray_cast(dg,Ve(p),Ve((0,0,1)));hd.append(h[1].z-z0 if h[0] else np.nan)
        a=pe(np.array([q["u"]]),-(q["xs"]+.2),q["zf"]+.7)[0];b=pe(np.array([q["u"]]),-(q["xw"]+1),q["zf"]+.7)[0];v=Ve(b-a);h=sc.ray_cast(dg,Ve(a),v.normalized());dp.append((h[1]-Ve(a)).length+.2-(q["xw"]-q["xs"]) if h[0] else np.nan)
        for e in(-1,1):x=(q["xs"]+q["xw"])/2;x=x if min(abs(x-c[0]) for c in pts)>.1 else x+.2;sd.append(abs(down(q["u"]+e*(q["hw"]+q["hb"]+1.15/gl(q["u"],x)),x)[0]-want(x)))
    for nm in("lower","middle","upper"):i=[k for k,q in enumerate(OPS) if q["name"]==nm];print("출입구",nm,len(i),"곳: 바닥 오차 최대 %.3f, 뒷벽 밑 머리 공간 %.2f~%.2f, 뒷벽 너머 뚫린 길이 최소 %.2f, 옆 좌석 높이 오차 최대 %.2f"%(max(o_[k] for k in i),min(hd[k] for k in i),max(hd[k] for k in i),min(dp[k] for k in i),max(sd[j] for k in i for j in(2*k,2*k+1))))
    g=[]   # 세로 계단: 한 걸음이 반단(0.23 m)을 넘는 곳
    for u,a,b in AIS:
        xx=np.arange(a+.12,b-.05,.08);r_=[down(u,x) for x in xx];z=np.array([q[0] for q in r_]);dz=np.abs(np.diff(z));i=int(np.nanargmax(dz));g.append(dz[i])
        if dz[i]>.26:print("  큰 걸음 u%.2f x%.2f->%.2f z%.3f->%.3f"%(u,xx[i],xx[i+1],z[i],z[i+1]),r_[i][1],r_[i+1][1],"옆 2 cm:",[round(float(down(u+.02,x)[0]),3) for x in xx[i:i+2]])
    print("세로 계단",len(g),"줄, 한 걸음 최대 %.3f m"%max(g),"0.26을 넘는 줄",sum(q>.26 for q in g))
if len(shaft):
    for u in shaft[:3]:print("계단 구멍",[(round(float(x),2),round(down(u,x)[0]-Z0,2)) for x in(.5,1.5,2.0,2.5,3.2,3.9,4.6,5.2)])
