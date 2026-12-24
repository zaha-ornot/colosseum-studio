"""빛샘 검사(검수 20 B-4): 80칸 전부를 앞에서 뒤로 쏘아, 아치와 창이 아닌 곳에서 벽을 관통하는 광선을 센다.
python3 tools/fb_light.py <LOD> [이름] -> build/fb_light_lod<LOD>.json. 빛막이가 없을 때와 있을 때를 한 번에 센다. 기둥, 난간벽, 바닥은 빼고 본다(더 엄격함)."""
import bpy,json,os,sys,glob,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));LOD=sys.argv[1];OUT=(sys.argv[2:] or ["fb"])[0]
D=json.load(open(R+"/reference/dimensions.json"));V={i["id"]:i["value"] for i in D["items"]};Z=V["storey_levels"];O=json.load(open(R+"/reference/orders.json"));P=O["part_m"]
AO,BO=V["outer_major"]/2,V["outer_minor"]/2;NB=80;t=np.linspace(0,2*np.pi,40001);PER=np.hypot(*np.diff(np.c_[AO*np.cos(t),BO*np.sin(t)],axis=0).T).sum()
w=np.ones(NB)*(PER-4*(V["entrance_w"]-V["arch_w"]))/NB;w[::20]+=V["entrance_w"]-V["arch_w"];e0=np.r_[0,np.cumsum(w)]-w[0]/2;edge=np.array([e0[k%NB]+PER*(k//NB) for k in range(160)])
WALL=("wall_L","dado_L","entab_L","mould_L","top_wall","corridor_out");BZ=[0,Z["L2_base"],Z["L3_base"]];W=O["O4"]["window"];ws=W and O["O4"]["window_small_m"];zw=Z["L4_ledge"]+W["rebate_bottom_above_ledge"]*P;rb=W["rebate"]*P
def hole(k,u,z,m=.03):
    """아치와 창 안(둘레 3 cm 포함)인가"""
    c=(edge[k]+edge[k+1])/2;x=np.abs(u-c);r=(V["entrance_w"] if k%20==0 else V["arch_w"])/2;h=np.zeros(u.shape,bool)
    for i in range(3):
        sp=BZ[i]+V[f"arch_h{i+1}"]-V["arch_w"]/2;h|=(z>BZ[i]-m)&(z<=sp)&(x<r+m)|(z>sp)&(z<sp+r+m)&(np.hypot(x,z-sp)<r+m)
    if k%2:h|=(x<W["w"]*P/2+m)&(z>zw+rb-m)&(z<zw+rb+W["h"]*P+m)
    else:z_=Z["cor3"]+ws["bottom_above_cor3"];h|=(x<ws["w"]/2+m)&(z>z_-m)&(z<z_+ws["h"]+m)
    return h
def tree(G,a,b):
    VV=[];FF=[];n=0
    for v,f in G:
        x=v[:,0][f];m=(x.min(1)<b)&(x.max(1)>a)
        if m.any():i,j=np.unique(f[m],return_inverse=True);VV.append(v[i]);FF.append(j.reshape(-1,3)+n);n+=len(i)
    return BVHTree.FromPolygons(np.concatenate(VV).tolist(),np.concatenate(FF).tolist()) if VV else None
def geo(o):m=o.data;v=np.empty(len(m.vertices)*3,"f");m.attributes["flat"].data.foreach_get("vector",v);m.calc_loop_triangles();a=np.empty(len(m.loop_triangles)*3,"i");m.loop_triangles.foreach_get("vertices",a);return v.reshape(-1,3).astype(float),a.reshape(-1,3)
def near(G,a):return [(v,f[v[:,0][f].max(1)>a]) for v,f in G]
rng=np.random.default_rng(3);files=sorted(glob.glob(R+f"/build/{OUT}_s*_lod{LOD}.blend"));T=[];prev=None;zt=Z["cor4"]+O["O4"]["top_wall"]*P-.04
def load(f):
    bpy.ops.wm.open_mainfile(filepath=f);ob={o.name.split("_",1)[1]:o for o in bpy.data.objects if o.type=="MESH"};return (*bpy.context.scene["seg"],[geo(o) for n,o in ob.items() if n.startswith(WALL)],[geo(o) for n,o in ob.items() if n.startswith("X_light_block")])
a,b,g,l=load(files[-1]);sh=lambda G:[(v-[PER,0,0],f) for v,f in near(G,edge[b]+3)];prev=(sh(g),sh(l))
for f in files:
    K0,K1,g,l=load(f)
    for k in range(K0,K1+1):
        a,b=edge[k]-.5,edge[k+1]-.5   # 이음새 양쪽을 한 칸 안에서 본다
        A=g+(prev[0] if k==K0 else []);L=l+(prev[1] if k==K0 else []);ta,tl=tree(A,a-.1,b+.1),tree(L,a-.1,b+.1)
        z=np.arange(.055,zt,.055);u=np.arange(a,b,.025);U,ZZ=np.meshgrid(u,z);U=U+rng.uniform(0,.025,U.shape);ZZ=ZZ+rng.uniform(-.02,.02,ZZ.shape);m=~hole(k,U,ZZ)&~hole(k-1,U,ZZ);n0=n1=0;bad=[]
        d=Vector((0,1,0));c=ta.ray_cast
        for x,y in zip(U[m].tolist(),ZZ[m].tolist()):
            if c(Vector((x,-3,y)),d,6.4)[0] is None:
                n0+=1
                if tl is None or tl.ray_cast(Vector((x,-3,y)),d,6.4)[0] is None:n1+=1;bad.append((round(x-edge[k],3),round(y,3)))
        T.append((k%NB,int(m.sum()),n0,n1));print(k%NB,int(m.sum()),"빛막이 없이",n0,"있을 때",n1,bad[:6],flush=True)
    prev=(near(g,edge[K1]+3),near(l,edge[K1]+3))
N=[sum(x[i] for x in T) for i in(1,2,3)];ok=len(T)==80 and N[2]==0;print("통과" if ok else "실패","80칸 관통 광선 0",f"칸 {len(T)}, 광선 {N[0]}, 빛막이 없이 {N[1]}, 있을 때 {N[2]}")
json.dump(dict(status="준비본",lod=LOD,rays=N[0],leak_without=N[1],leak_with=N[2],bays=T),open(R+f"/build/{OUT}_light_lod{LOD}.json","w"));sys.exit(not ok)
