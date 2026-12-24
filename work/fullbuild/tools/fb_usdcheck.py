"""USD 크기·축·이름 검사(usd-core 필요, bpy와 따로 실행): python fb_usdcheck.py <usdc>"""
import sys,json,os,numpy as np
from pxr import Usd,UsdGeom,UsdShade
f=sys.argv[1];R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));s=Usd.Stage.Open(f)
if '--fix' in sys.argv:UsdGeom.SetStageMetersPerUnit(s,.01);s.GetRootLayer().Save()
print(os.path.basename(f),round(os.path.getsize(f)/1e6,1),"MB | metersPerUnit",UsdGeom.GetStageMetersPerUnit(s),"upAxis",UsdGeom.GetStageUpAxis(s));bad=0
def ok(n,c,m=""):
    global bad;bad+=not c;print("통과" if c else "실패",n,m)
ok("1단위 = 1 cm",abs(UsdGeom.GetStageMetersPerUnit(s)-.01)<1e-9);ok("위 = Z",UsdGeom.GetStageUpAxis(s)=="Z")
M=[p for p in s.Traverse() if p.IsA(UsdGeom.Mesh)];xc=UsdGeom.XformCache();T=0;mats={};lo=np.full(3,1e9);hi=-lo;scale=set();off=set();big=[];uvs=set();hd=set();nrm=set();deg=0
for p in M:
    m=UsdGeom.Mesh(p);x=np.array(xc.GetLocalToWorldTransform(p));P=np.array(m.GetPointsAttr().Get());c=np.array(m.GetFaceVertexCountsAttr().Get());i=np.array(m.GetFaceVertexIndicesAttr().Get());nm=p.GetParent().GetName()
    W=P@x[:3,:3]+x[3,:3];scale.add(tuple(np.round(np.linalg.norm(x[:3,:3],axis=1),6)));hd.add(str(m.GetOrientationAttr().Get()))
    if "Gauge" in nm:print("축 확인자",W.min(0).round(1),W.max(0).round(1));continue
    q=UsdShade.MaterialBindingAPI(p).ComputeBoundMaterial()[0];k=q.GetPrim().GetName() if q else None;mats[k]=mats.get(k,0)+1
    if c.max()>3:print("삼각형 아님",nm)
    T+=len(c);big.append((len(c),nm));lo=np.minimum(lo,W.min(0));hi=np.maximum(hi,W.max(0));off.add(tuple(x[3,:3]));uvs.add(tuple(sorted(a.GetPrimvarName() for a in UsdGeom.PrimvarsAPI(p).GetPrimvars() if a.HasValue())));nrm.add(str(m.GetNormalsInterpolation()))
    tr=i.reshape(-1,3);deg+=int((np.linalg.norm(np.cross(P[tr[:,1]]-P[tr[:,0]],P[tr[:,2]]-P[tr[:,0]]),axis=1)<1e-6).sum())
    if nm.endswith("wall_L1"):   # 바깥을 보는 면이 많은지(뒤집힘 확인)
        n=np.cross(W[tr[:,1]]-W[tr[:,0]],W[tr[:,2]]-W[tr[:,0]]);n*=1 if hd=={'rightHanded'} else -1;C=W[tr].mean(1);v=(C[:,0]**2/(9390-1)**2+C[:,1]**2/(7780-1)**2>1)&(np.abs(n[:,2])<.2*np.linalg.norm(n,axis=1));print("1층 벽 앞면의 바깥 방향 넓이 비",round(float((n[v,:2]*C[v,:2]).sum(1).clip(0).sum()/np.abs((n[v,:2]*C[v,:2]).sum(1)).sum()),3))
ok("배율이 정점에 구워짐(변환 배율 1)",scale=={(1.,1.,1.)},scale);ok("원점이 1 m 눈금",all(abs(v/100-round(v/100))<1e-6 for o in off for v in o),off);ok("재질 슬롯",None not in mats and all(k.startswith("M_") or k=="trav" for k in mats),mats)
print("메시",len(M),"삼각형",T,"가장 큰 메시",sorted(big)[-3:]);print("범위 cm",lo.round(1),hi.round(1),"| UV",uvs,"| 법선",nrm,"| 방향",hd,"| 넓이 0인 삼각형",deg);sf=f.replace(".usdc","_stat.json")
ok("삼각형 수가 원본과 같음",T==sum(x[2] for x in json.load(open(sf))));ok("높이 범위(m)",f.find("caps")>=0 or f.find("statues")>=0 or(-.8<lo[2]/100<-.6 and 52.3<hi[2]/100<52.6),f"{lo[2]/100:.2f}~{hi[2]/100:.2f}");print("실패",bad)
