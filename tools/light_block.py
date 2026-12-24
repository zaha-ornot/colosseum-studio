"""빛막이(준비본, 검수 20 B): 벽과 엔타블러처 두께 가운데의 얇은 판. 줄눈으로 빛이 새는 것만 막고 돌과 줄눈은 건드리지 않는다.
build_looktest.py의 전역 이름공간에서 부른다: import light_block;light_block.add(globals())   (벽을 다 만든 뒤, 4층 변수가 있는 자리)
- 층마다 한 장, 깊이 = 벽 두께 가운데(앞면에서 1 m 이상 안쪽). 아치와 창은 구멍보다 1.5 cm 넓게 비워 돌 속에 숨긴다.
- 구간 양끝을 5 cm 넘기고, 이웃 구간과 5 mm 어긋나게 둔다. 위아래 층끼리도 5 cm 겹친다.
- 두께 2 mm의 닫힌 판이라 한쪽 면만 그리는 엔진에서도 양쪽에서 막는다. 실제 건물에 있는 부재가 아니다(X_ 이름)."""
import math,numpy as np
OV,OFF,TH,MARGIN=.05,.005,.002,.015
def add(N,holes=True):
    from shapely.geometry import Polygon,box
    from shapely.ops import unary_union
    import mapbox_earcut,bpy
    edge,K0,K1,SB,IN,V,Z,ZL,BZ,CZ,AH,AW=(N[k] for k in "edge K0 K1 SB INNER V Z ZL BZ CZ AH AW".split());u0,u1=edge[K0]-OV,edge[K1+1]+OV;side=OFF*((K0//5)%2);aw=N["aw"]
    if "joint_dark" not in N["MAT"]:
        m=N["MAT"]["joint_dark"]=bpy.data.materials.new("joint_dark");m.use_nodes=True;b=m.node_tree.nodes["Principled BSDF"];b.inputs["Base Color"].default_value=(.055,.045,.035,1);b.inputs["Roughness"].default_value=1.
    g=N["G"]("X_light_block","joint_dark");U=np.unique(np.r_[u0,np.arange(math.ceil(u0/.5+.01),u1/.5-.01)*.5,u1])
    def plate(z0,z1,d,H):
        H=unary_union([h.buffer(MARGIN,quad_segs=2) for h in H]) if H else None;ix={};P=[];F=[]
        def at(p):
            k=(round(p[0],5),round(p[1],5))
            if k not in ix:ix[k]=len(P);P.append(k)
            return ix[k]
        for a,b in zip(U,U[1:]):
            q=box(a,z0,b,z1);q=q.difference(H) if H else q
            for r in getattr(q,"geoms",[q]):
                if r.geom_type!="Polygon" or r.area<1e-7:continue
                r=r.simplify(1e-6);rings=[np.array(x.coords)[:-1] for x in (r.exterior,*r.interiors)];p=np.concatenate(rings)
                for t_ in mapbox_earcut.triangulate_float64(p.astype("f8"),np.cumsum([len(x) for x in rings]).astype("uint32")).reshape(-1,3):
                    k=[at(p[int(i)]) for i in t_]
                    if len(set(k))==3:
                        A,B,C=(P[i] for i in k);F.append(k if (B[0]-A[0])*(C[1]-A[1])-(B[1]-A[1])*(C[0]-A[0])>0 else k[::-1])
        p=np.array(P);n=len(p);E={(a,b) for f in F for a,b in zip(f,f[1:]+f[:1])};rim=[(a,b) for a,b in E if (b,a) not in E]
        g.add(np.r_[np.c_[p[:,0],np.full(n,d-TH/2),p[:,1]],np.c_[p[:,0],np.full(n,d+TH/2),p[:,1]]],[tuple(f) for f in F]+[tuple(i+n for i in f[::-1]) for f in F]+[(b,a,a+n,b+n) for a,b in rim],flat=True)
    ks=range(K0-1,K1+2);mid=lambda k:(edge[k]+edge[k+1])/2
    for i in range(3):
        top=BZ[i]+AH[i];sp=top-AW/2;H=[]
        for k in ks:c=mid(k);r=aw(k)/2;a=np.linspace(0,np.pi,61);H.append(Polygon([(c+r,BZ[i]-(1 if i==0 else 0)),*[(c+r*np.cos(q),sp+r*np.sin(q)) for q in a],(c-r,BZ[i]-(1 if i==0 else 0))]))
        plate(ZL[i],ZL[i+1]+OV,(SB[i]+IN[i])/2+side,H)
    H=[]
    for k in ks:   # 4층 창
        c=mid(k)
        if k%2:hw=N["W"]["w"]*N["P"]/2;H.append(box(c-hw,N["zw"]+N["rb"],c+hw,N["zw"]+N["rb"]+N["W"]["h"]*N["P"]))
        else:ws=N["ws"];z=ZL[3]+ws["bottom_above_cor3"];H.append(box(c-ws["w"]/2,z,c+ws["w"]/2,z+ws["h"]))
    plate(ZL[3],Z["cor4"]+OV,SB[3]+V["wall4_t"]/2+side,H);plate(Z["cor4"],Z["cor4"]+N["O"]["O4"]["top_wall"]*N["P"]-.03,SB[3]+.5+side,[])
    return g.done()
