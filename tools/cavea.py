"""관중석 출입구(vomitorium)의 자리와 단면. build_arena.py(PODNEW=1), build_blockout_new.py, draw_podium.py가 함께 쓴다.
x=포디움 앞면에서 바깥쪽(m), z=외벽 기단 윗면 0, U=외벽 타원의 둘레 좌표(블록아웃과 같음)."""
import numpy as np
def bay_edges(V,PER):   # build_blockout.py와 같은 칸 나누기: 축 출입구 4칸만 넓다. 0번 칸 중앙이 장축 끝
    n=V["bays"];d=V["entrance_w"]-V["arch_w"];w=np.ones(n)*(PER-4*d)/n
    for k in(0,20,40,60):w[k]+=d
    return np.r_[0,np.cumsum(w)]-w[0]/2
def openings(J,V,PER):
    """세 줄의 출입구. bays_from_minor_axis=k: 단축 칸에서 k번째 칸, 네 사분면 대칭"""
    e=bay_edges(V,PER);P=J["cavea_profile"]["points"];Q=J["vomitoria_profile"];out=[]
    ris=[(a[0],a[1],b[1]) for a,b in zip(P,P[1:]) if abs(a[0]-b[0])<1e-6 and b[1]-a[1]>.15 and 5<a[0]<38]   # 가운데 높은 오름(약 1.30 m)도 센다. 5 m 안쪽은 포디움, 38 m 밖은 높은 벽
    t=Q["parapet_t"]
    for r in Q["ranges"]:
        n=min(ris,key=lambda q:abs(q[0]-.1-r["x_wall"]));f=ris[r["floor_riser"]-1];tall=n[2]-n[1]>.8
        xw,zs=(n[0],n[2]) if tall else (round(n[0]-.01-t,3),n[1])   # 뒷벽은 디딤판의 바깥 끝에, 높은 오름이면 그 오름이 곧 뒷벽
        for k in r["bays_from_minor_axis"]:
            for b in(20-k,20+k,60-k,60+k):out.append(dict(name=r["name"],k=k,U=float((e[b]+e[b+1])/2),xs=f[0],xn=ris[r["floor_riser"]][0],zf=f[2],xw=xw,xl=r["x_landing"],n=r["steps"],ri=r["step_h"],zs=zs,ptop=zs+Q["parapet_h"],t=t,w=Q["width"]/2,bt=Q["side_t"],zl=n[1]))
    return out
TR=.33   # 출입구 안쪽 계단의 디딤(그림 2에서 어림, X)
def inner(o):
    """안쪽: 참, 내려가는 계단, 막은 끝벽, 천장. 끝벽 너머 회랑 연결은 만들지 않음"""
    p=[(o["xl"],o["zf"])];x,z=p[0];ri=o["ri"]
    for _ in range(o["n"]):p+=[(x,z-ri),(x+TR,z-ri)];x+=TR;z-=ri
    xe=max(x,o["xw"]+2.5);p+=[(xe,z)];zc=o["zs"]-.35;ze=min(z+2.3,zc);return p,xe,z,ze,zc
def trench(P,o):   # 출입구가 있는 구간의 단면: 좌석을 xs~xw에서 바닥까지 비우고 뒷벽 아래로 굴을 낸다
    p,xe,z,ze,zc=inner(o);xw,t=o["xw"],o["t"]
    a=[q for q in P if q[0]<=o["xs"]+1e-6 and q[1]<=o["zf"]+1e-6];b=[q for q in P if q[0]>xw+t]
    return [tuple(q) for q in a]+[(o["xn"]+.04,o["zf"])]+p+[(xe,ze),(xw+1.0,zc),(xw,zc),(xw,o["ptop"]),(xw+t,o["ptop"]),(xw+t,o["zs"])]+[tuple(q) for q in b]
def side(o):       # 옆 칸막이: 좌석선 위로 비스듬히 오른다(그림 2)
    p,xe,z,ze,zc=inner(o);xw,t=o["xw"],o["t"]
    return [(o["xn"]-.04,o["zf"]-.1),(o["xn"]-.04,o["zf"]+.82),(xw,o["ptop"]),(xw+t,o["ptop"]),(xw+t,zc+.05),(xw+1.0,zc+.05),(xe+.05,ze+.05),(xe+.05,z-.1),(o["xl"],min(o["zf"]-.1,z+.6))]   # 칸막이는 참 다음 오름에서 시작(그림 2)
def aisle_span(ops,Q):   # 줄마다 세로 통로가 놓이는 x 구간: 자기 바닥에서 아랫줄 출입구 자리까지. 맨 위는 높은 벽의 문에서 셋째 줄까지
    lo=5.6;d={}
    for r in Q["ranges"]:o=[q for q in ops if q["name"]==r["name"]][0];d[r["name"]]=(lo,o["xs"]+.01);lo=o["xw"]+.01
    d["door"]=(lo,38.2);return d
