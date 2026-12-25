"""골짜기 북쪽과 서쪽의 땅, 거리, 주거지, 포장 가장자리(서기 140년). build(gz, 재질사전)
surround.build(그리고 있으면 titus.build, caelian.build) 뒤에 부른다. 파일은 고치지 않고, 새 땅이 덮는 옛 땅의 꼭짓점만 실행 중에 내린다.
근거와 등급(자세한 것은 work/backdrop/valley.md):
 - 큰길의 선, 공공건물의 자리: Lanciani, Forma Urbis Romae(1901)에서 titus.mp()의 좌표로 읽음(C)
 - 땅 높이: 같은 지도에 적힌 해발 숫자(1890년대 지면, C) - 광장 23 m. 숫자가 없는 곳과 그 사이, 고대 지면과의 차이는 X
 - 길가 집 높이 한도 60척(17.7 m): 트라야누스(Middleton 1892 I권 89쪽 주, Lanciani 1888 99쪽) B. 집마다의 높이, 층수, 모양, 색, 자리, 샛길, 나무: 모두 X
 - 공공건물은 자리만 C, 높이와 모양은 X인 낮은 정밀도의 덩어리. 기둥은 넣지 않는다
트라야누스 욕장과 루두스 자리는 비워 둔다(만들지 않기로 함)."""
import bpy,math,os,json,time,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import far_mats as F
from titus import mp,smooth,clump,FOOT
_J={i["id"]:i["value"] for i in json.load(open(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/reference/dimensions.json"))["items"]};AO,BO=_J["outer_major"]/2,_J["outer_minor"]/2
LIMIT=60*.2957                                             # 60 로마척
# ---- 지도에서 읽은 것(모델 m)
STREETS=[("vicus_nw",5.5,[(-150,100),(-192,137),(-235,170),(-315,247),(-405,332),(-449,440)]),
 ("carinae",5.5,[(-437,84),(-385,160),(-350,207),(-315,247),(-250,300),(-200,345),(-165,370)]),
 ("argiletum_subura",6.5,[(-520,245),(-455,290),(-396,335),(-305,405),(-225,455),(-170,497),(-65,515)]),
 ("vicus_patricius",5.5,[(-170,497),(-152,560),(-135,620),(-122,690),(-110,760)]),
 ("clivus_suburanus",6.,[(-65,515),(25,550),(100,580),(150,625)]),
 ("grillo",5.,[(-680,309),(-611,324),(-585,300),(-535,265),(-520,245)]),("quirinal",5.,[(-640,445),(-622,390),(-608,330)]),
 ("ibernesi",4.5,[(-526,306),(-460,346),(-396,392),(-350,430)]),
 ("sacra_via",6.5,[(-150,-58),(-200,-58),(-310,-58),(-325,-20),(-330,5),(-440,2),(-560,8),(-700,20)]),("west_of_temple",5.,[(-318,-20),(-318,58),(-330,95),(-385,150)])]
# 해발(지도의 숫자, C)
SPOT=[(-535,406,48),(-470,392,44.9),(-503,369,44.6),(-619,454,43),(-600,335,25.4),(-594,310,22.3),(-559,281,27),(-550,268,21),(-515,306,26.3),(-460,343,28),(-434,357,26.4),(-396,387,24.8),(-365,350,22.4),(-387,328,21.9),(-496,248,19.3),(-438,246,20.9),(-379,283,22.3),
 (-337,434,23),(-320,446,23.8),(-294,410,22.3),(-250,441,22.3),(-261,372,24.7),(-244,346,34),(-221,323,30),(-181,431,27.4),(-75,443,45.5),(-97,196,33.5),(-320,246,20),(-345,214,22),(-364,191,22.2),
 (-213,695,43),(-210,648,40.5),(-247,626,36.9),(-368,597,31),(-410,571,28.7),(-353,572,28.7),(-395,549,27.5),(-258,495,27.6),(-275,476,26.6),(-262,459,24.4),(-180,497,23.8),(-198,534,30.5),(-135,528,24.3),(-127,580,26),(-125,613,26.5),(-58,640,35.9),(-98,547,27.2),(-62,540,32.5),(-107,494,30.7),(-48,464,43.7)]
# 숫자가 없는 곳을 메운 추정(X)
SPOT+=[(-330,720,48),(-460,480,40),(-450,600,34),(-560,560,48),(-720,480,45),(-690,300,21),(-620,150,18),(-560,120,18),(-525,250,19.5),(-470,90,22),(-430,180,22),(-560,10,15),(-700,30,14),(-860,200,36),(-900,60,34),(-900,400,20),(-760,320,17),(-380,90,26),(-325,60,27),(-325,-15,28),(-440,0,22),(-200,150,24),(-160,115,23),(-280,150,30),(-265,190,23),(-205,250,38),(-140,300,41),(-60,300,43),(-190,310,40),(0,600,45),(120,700,48),(120,480,46),(160,560,42),(-1000,700,40),(-1000,-100,18),(-700,-110,20),(-700,740,50),(-160,-60,23),(-400,-110,40),(-20,400,46)]
# 공공건물 자리(C). ring: 네 모서리, 폭, 높이 / hall: (중심, 길이, 폭, 각도), 높이 / strip: 두 끝(왼쪽으로 폭), 폭, 높이. 높이 X
PUBLIC=[("ring",[(-397,161),(-520,210),(-557,117),(-440,68)],9.,10.5),                # 평화의 신전 둘레
 ("hall",((-470,140),46,26,-70),17.),("hall",((-586,267),46,33,60),22.),("hall",((-687,156),40,28,-28),19.),("hall",((-819,323),150,34,55),27.),("hall",((-668,101),28,19,62),20.),("hall",((-578,58),92,24,-12),16.),("hall",((-543,201),20,15,-60),17.),
 ("strip",[(-581,94),(-530,192)],9.,11.),("strip",[(-625,115),(-573,207)],9.,11.),("strip",[(-690,205),(-643,311)],10.,11.),("strip",[(-643,311),(-565,287)],10.,14.),("strip",[(-770,170),(-655,262)],11.,11.),("strip",[(-835,265),(-740,340)],11.,11.)]
HORREA=[((-383,24),112,13,8.2),((-383,43),112,12,7.6),((-383,61),112,13,8.2),((-385,79),108,11,7.4),((-385,-20),100,12,7.5)]   # 후추 창고(바실리카 노바 밑)와 베스파시아누스 창고 북쪽 줄: 자리 C, 줄 수와 크기 X
RESERVE=[[(-307,-53),(-150,-53),(-150,53),(-307,53)],[(-153,10),(-108,10),(-108,55),(-153,55)],[(-150,-80),(-100,-80),(-100,-30),(-150,-30)],[(-15,80),(158,80),(158,300),(-15,300)],[(20,240),(330,240),(330,500),(20,500)],
 [(-397,161),(-520,210),(-557,117),(-440,68)],[(-643,311),(-565,287),(-533,225),(-560,100),(-625,100),(-700,200)],[(-700,95),(-560,95),(-560,-5),(-700,-5)],[(-700,190),(-650,262),(-735,345),(-880,400),(-920,330),(-790,190)],[(-325,14),(-441,14),(-441,86),(-325,86)],[(-332,-30),(-441,-30),(-441,-4),(-332,-4)]]
TINT=np.array([(.60,.54,.43),(.64,.585,.49),(.56,.45,.31),(.57,.42,.30),(.47,.41,.33),(.62,.51,.385),(.52,.485,.42),(.50,.30,.21),(.66,.62,.55)]);TP=np.array([.18,.16,.13,.10,.10,.13,.10,.03,.07])
CAMS=((152.6,-133.1,139.,31.5),(128.,-112.,139.,35.),(146.,-66.,153.4,40.))    # 새 fair, finn, fgnd: 자리, 보는 모델각, 반각(여유 포함). 이 밖은 채우지 않는다
def seg(X,Y,a,b):e=(b[0]-a[0],b[1]-a[1]);t=np.clip(((X-a[0])*e[0]+(Y-a[1])*e[1])/(e[0]**2+e[1]**2),0,1);return np.hypot(X-a[0]-t*e[0],Y-a[1]-t*e[1])
def poly(X,Y,P):
    r=np.zeros(X.shape,bool);n=len(P)
    for i in range(n):
        (a,b),(c,d)=P[i],P[(i+1)%n]
        if b!=d:r^=((b>Y)!=(d>Y))&(X<(c-a)*(Y-b)/(d-b)+a)
    return r
# ---- 재질
def wallmat():
    """색 입힌 회벽: 면의 'col' 색, 물때, 밑동의 때, 벗겨진 자리의 벽돌. 모두 X"""
    m=bpy.data.materials.new("X_townwall");T=F.nodes(m);L=T.links.new;c=F.N(T,"Attribute",attribute_name="col").outputs["Color"];uv=F.N(T,"UVMap",uv_map="wall").outputs[0]
    c=F.mix(T,"MULTIPLY",.85,c,F.mix(T,"MIX",F.rp(T,F.nz(T,.55,7,None,None,.66),.33,.68),(.70,.66,.60,1),(1.12,1.11,1.08,1)));c=F.mix(T,"MULTIPLY",.6,c,F.mix(T,"MIX",F.rp(T,F.nz(T,3.1,5,None,None,.68),.32,.68),(.76,.73,.68,1),(1.1,1.1,1.08,1)))
    pe=F.rp(T,F.nz(T,.42,8,None,None,.70),.635,.655);c=F.mix(T,"MIX",pe,c,F.mix(T,"MIX",F.nz(T,5.,4),(.30,.17,.105,1),(.42,.27,.17,1)))
    z=F.N(T,"SeparateXYZ");L(uv,z.inputs[0]);c=F.mix(T,"MULTIPLY",F.M(T,"MULTIPLY",F.rp(T,F.M(T,"MULTIPLY_ADD",F.nz(T,.7,4),2.2,z.outputs[1]),3.2,1.2),.55),c,(.50,.42,.33,1));b=F.hazy(T,c);b.inputs["Roughness"].default_value=.92;return m
def groundmat():
    """흙바닥, 마른 풀, 길의 용암석. 속성: cover(보이는 정도), road, green. 가장자리는 무늬로 흩어지게 한다"""
    m=bpy.data.materials.new("X_townground");T=F.nodes(m);L=T.links.new;at=lambda n:F.N(T,"Attribute",attribute_name=n).outputs["Fac"];n1=F.nz(T,.16,8,None,None,.68);n2=F.nz(T,1.7,8,None,None,.72)
    d=F.mix(T,"MIX",F.rp(T,n1,.34,.66),(.335,.265,.175,1),(.245,.200,.135,1));d=F.mix(T,"MULTIPLY",.8,d,F.mix(T,"MIX",F.rp(T,n2,.34,.66),(.70,.67,.62,1),(1.14,1.13,1.10,1)))
    d=F.mix(T,"MULTIPLY",F.M(T,"MULTIPLY",F.rp(T,F.nz(T,26.,4,None,None,.65),.56,.66),.55),d,(.55,.52,.48,1))
    g=F.mix(T,"MIX",n2,(.075,.088,.034,1),(.200,.185,.085,1));d=F.mix(T,"MIX",F.rp(T,F.M(T,"MULTIPLY_ADD",F.M(T,"SUBTRACT",F.nz(T,.45,7,None,None,.7),.5),1.3,at("green")),.45,.70),d,g)
    v=F.N(T,"TexVoronoi",feature="F1");v.inputs["Scale"].default_value=1.15;P=F.N(T,"NewGeometry").outputs["Position"];L(P,v.inputs["Vector"]);e=F.N(T,"TexVoronoi",feature="DISTANCE_TO_EDGE");e.inputs["Scale"].default_value=1.15;L(P,e.inputs["Vector"]);sc=F.N(T,"SeparateColor");L(v.outputs["Color"],sc.inputs[0])
    s=F.mix(T,"MIX",sc.outputs[0],(.085,.083,.080,1),(.190,.180,.162,1));s=F.mix(T,"MIX",F.rp(T,e.outputs["Distance"],.07,.02),s,(.105,.085,.062,1));s=F.mix(T,"MIX",F.M(T,"MULTIPLY",F.rp(T,F.nz(T,.38,7,None,None,.66),.42,.62),.75),s,d)
    c=F.mix(T,"MIX",F.rp(T,F.M(T,"MULTIPLY_ADD",F.M(T,"SUBTRACT",F.nz(T,.9,6,None,None,.68),.5),.9,at("road")),.42,.58),d,s);b=F.hazy(T,c);b.inputs["Roughness"].default_value=.95
    bp=F.N(T,"Bump");bp.inputs["Distance"].default_value=.05;L(F.M(T,"ADD",n2,F.M(T,"MULTIPLY",F.nz(T,30.,3),.12)),bp.inputs["Height"]);L(bp.outputs[0],b.inputs["Normal"])
    al=F.rp(T,F.M(T,"ADD",at("cover"),F.M(T,"ADD",F.M(T,"MULTIPLY",F.M(T,"SUBTRACT",F.nz(T,.55,9,None,None,.70),.5),1.1),F.M(T,"MULTIPLY",F.M(T,"SUBTRACT",F.nz(T,7.,6,None,None,.7),.5),.55))),.34,.72)
    o=next(x for x in T.nodes if x.type=="OUTPUT_MATERIAL");s0=o.inputs[0].links[0].from_socket;tr=F.N(T,"BsdfTransparent");mx=F.N(T,"MixShader");L(al,mx.inputs[0]);L(tr.outputs[0],mx.inputs[1]);L(s0,mx.inputs[2]);L(mx.outputs[0],o.inputs[0]);return m
# ---- 건물
class Town:
    def __init__(s,rg):s.V=[];s.rg=rg;s.Q={};s.n=0;s.court=None
    def at(s,c,ang,z):s.c=c;s.ca,s.sa=math.cos(ang),math.sin(ang);s.z=z;s.near=min(math.hypot(c[0]-128,c[1]+112),math.hypot(c[0]-152,c[1]+133))<430
    def q(s,m,P,col=(.5,.5,.5),tone=.5,uv=None):
        """P: 네 점 또는 세 점 (u,v,z). 바깥에서 보아 반시계"""
        for u,v,z in P:s.V.append((s.c[0]+u*s.ca-v*s.sa,s.c[1]+u*s.sa+v*s.ca,s.z+z))
        uv=uv or [(p[0]+p[1],p[2]) for p in P];s.Q.setdefault(m,[]).append((s.n,len(P),col,tone,uv));s.n+=len(P)
    def box(s,m,u0,u1,v0,v1,z0,z1,col=(.5,.5,.5),tone=.5,top=True):
        A=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
        for i in range(4):(a,b),(c,d)=A[i],A[(i+1)%4];s.q(m,[(a,b,z0),(c,d,z0),(c,d,z1),(a,b,z1)],col,tone)
        if top:s.q(m,[(*p,z1) for p in A],col,tone)
    def facade(s,a,b,z0,z1,op,m,col,tone,socle=None):
        """a->b 벽(바깥은 진행 방향 오른쪽). op: (u0,u1,z0,z1,꼴) 꼴 w 창, s 가게, d 문, h 닫힌 덧문"""
        L=math.hypot(b[0]-a[0],b[1]-a[1]);e=((b[0]-a[0])/L,(b[1]-a[1])/L);n=(-e[1],e[0]);p=lambda u,z,y=0.:(a[0]+u*e[0]+y*n[0],a[1]+u*e[1]+y*n[1],z)
        def w(u0,u1,za,zb):
            if u1-u0<.01 or zb-za<.01:return
            if socle and za<z0+1.2:
                w_=min(zb,z0+1.2);s.q(m,[p(u0,za),p(u1,za),p(u1,w_),p(u0,w_)],socle,tone,[(u0,za),(u1,za),(u1,w_),(u0,w_)]);za=w_
                if zb-za<.01:return
            s.q(m,[p(u0,za),p(u1,za),p(u1,zb),p(u0,zb)],col,tone,[(u0,za),(u1,za),(u1,zb),(u0,zb)])
        if not s.near:
            w(0,L,z0,z1)
            for u0,u1,za,zb,k in op:s.q("X_dark" if k!="h" else "X_wood",[p(u0,za,-.03),p(u1,za,-.03),p(u1,zb,-.03),p(u0,zb,-.03)])
            return
        x=0.;cols={}
        for o in op:cols.setdefault((round(o[0],3),round(o[1],3)),[]).append(o)
        for (u0,u1),O in sorted(cols.items()):
            if u0<x-.001:continue
            w(x,u0,z0,z1);zz=z0
            for _,_,za,zb,k in sorted(O,key=lambda o:o[2]):
                w(u0,u1,zz,za);D={"w":.28,"h":.10,"s":1.6,"d":.35}[k];R=lambda P,t:s.q(m,P,col,t)
                R([p(u0,za),p(u0,za,D),p(u0,zb,D),p(u0,zb)],tone*.8);R([p(u1,za,D),p(u1,za),p(u1,zb),p(u1,zb,D)],tone*.8);R([p(u0,zb),p(u0,zb,D),p(u1,zb,D),p(u1,zb)],tone*.8);R([p(u0,za),p(u1,za),p(u1,za,D),p(u0,za,D)],tone)
                s.q({"w":"X_dark","s":"X_dark","h":"X_wood","d":"X_wood"}[k],[p(u0,za,D),p(u1,za,D),p(u1,zb,D),p(u0,zb,D)])
                if k in "sd":s.q("X_wood",[p(u0-.15,zb,-.04),p(u1+.15,zb,-.04),p(u1+.15,zb+.22,-.04),p(u0-.15,zb+.22,-.04)])
                zz=zb
            w(u0,u1,zz,z1);x=u1
        w(x,L,z0,z1)
    def slope(s,p,q,r0,r1,tone):
        """기와 면: 처마 p->q, 용마루 r0->r1(처마와 같은 방향). 기왓골 폭만큼 나눈다"""
        p,q,r0,r1=(np.array(x,float) for x in(p,q,r0,r1));e=q-p;L=np.linalg.norm(e[:2]);e/=L;n=max(1,round(L/(.95 if s.near else 2.4)));t=np.linspace(0,L,n+1);a,b=(r0-p)@e,(r1-p)@e;up=(r0-p)-a*e
        f=lambda x:max(0.,min(1.,x/a if a>1e-6 else 1.,(L-x)/(L-b) if L-b>1e-6 else 1.))
        wide=a<-1e-6 or b>L+1e-6                            # 위로 넓어지는 면(안뜰 쪽)
        pt=(lambda x,k:p+x*e+k*(r0+(r1-r0)*x/L-p-x*e)) if wide else (lambda x,k:p+x*e+up*k)
        for x0,x1 in zip(t,t[1:]):
            k0,k1=(1.,1.) if wide else (f(x0),f(x1));T=float(np.clip(tone+s.rg.normal(0,.13),0,1));g=np.array([0,0,s.rg.uniform(0,.05)])
            if max(k0,k1)<1e-3:continue
            P=[pt(x0,0)+g,pt(x1-.03,0)+g,pt(x1-.03,k1),pt(x0,k0)]
            if k0<1e-3:P=P[:3]
            elif k1<1e-3:P=[P[0],P[1],P[3]]
            s.q("roof",P,(.5,)*3,T);k=min(k0,k1)
            if s.near and k>.02:h=np.array([0,0,.13]);s.q("roof",[pt(x1-.15,0)+h,pt(x1+.03,0)+h,pt(x1+.03,k)+h,pt(x1-.15,k)+h],(.5,)*3,T);s.q("roof",[pt(x1-.15,0),pt(x1+.03,0),pt(x1+.03,0)+h,pt(x1-.15,0)+h],(.5,)*3,T*.6)
    def roof(s,W,D,H,kind,m,col,tone,pit=.40,o=.5):
        """몸통 0..W, 0..D 위의 지붕"""
        d=o*pit
        if kind=="shed":h=H+D*pit*.6;s.slope((-o,-o,H-d),(W+o,-o,H-d),(-o,D+.1,h),(W+o,D+.1,h),tone);s.q(m,[(W,D,H),(0,D,H),(0,D,h),(W,D,h)],col);s.q(m,[(0,D,H),(0,0,H),(0,D,h)],col);s.q(m,[(W,0,H),(W,D,H),(W,D,h)],col);return
        if D>W:   # 용마루는 긴 쪽으로
            c,ca,sa=s.c,s.ca,s.sa;s.c=(c[0]+W*ca,c[1]+W*sa);s.ca,s.sa=-sa,ca;s.roof(D,W,H,kind,m,col,tone,pit,o);s.c,s.ca,s.sa=c,ca,sa;return
        h=D/2*pit;R=(D/2,H+h)
        if kind=="gable":
            s.slope((-o,-o,H-d),(W+o,-o,H-d),(-o,*R),(W+o,*R),tone);s.slope((W+o,D+o,H-d),(-o,D+o,H-d),(W+o,*R),(-o,*R),tone);s.q(m,[(0,D,H),(0,0,H),(0,*R)],col);s.q(m,[(W,0,H),(W,D,H),(W,*R)],col);return
        i=min(D/2,W/2-.2)
        s.slope((-o,-o,H-d),(W+o,-o,H-d),(i,*R),(W-i,*R),tone);s.slope((W+o,D+o,H-d),(-o,D+o,H-d),(W-i,*R),(i,*R),tone);s.slope((W+o,-o,H-d),(W+o,D+o,H-d),(W-i,*R),(W-i,*R),tone);s.slope((-o,D+o,H-d),(-o,-o,H-d),(i,*R),(i,*R),tone)
    def windows(s,L,st,front,sy):
        """칸마다 창. 층의 창은 같은 축에 맞추되 빠지거나 닫힌 것이 있다"""
        rg=s.rg;n=max(1,int((L-.8)/sy["pit"]));g=L/n;op=[];ww=sy["w"]
        for i in range(n):
            c=(i+.5)*g;sh=front and rg.random()<sy["shop"];hw=min(1.35,g/2-.35) if sh else ww/2;z=0.
            if c-hw<.35 or c+hw>L-.35:continue
            for j,h in enumerate(st):
                if j==0:
                    if sh:op.append((c-hw,c+hw,.05,min(2.9,h-.6),"s"))
                    elif front and sy["shop"]<.3 and i==n//2:op.append((c-hw,c+hw,.05,2.2,"d"))
                    elif rg.random()<.45:op.append((c-hw,c+hw,h-1.25,h-.65,"w"))
                elif rg.random()<sy["fill"]:op.append((c-ww/2,c+ww/2,z+.95,z+min(.95+sy["h"],h-.35),"h" if rg.random()<.22 else "w"))
                z+=h
        return op
    def house(s,c,ang,W,D,z0,skirt,kind):
        rg=s.rg;s.at(c,ang,z0);br=rg.random()<.34;m="brick" if br else "X_townwall";col=tuple(np.clip(TINT[rg.choice(len(TINT),p=TP)]*rg.uniform(.86,1.10)+rg.normal(0,.012,3),.05,.75));tone=float(rg.uniform(.35,.65));soc=None if br or rg.random()<.6 else tuple(np.array((.33,.125,.075))*rg.uniform(.75,1.2));rt=float(rg.uniform(.25,.75))
        if kind=="wall":   # 담을 두른 뜰
            h=rg.uniform(2.2,3.2)
            for a,b,c2,d in((0,W,0,.45),(0,W,D-.45,D),(0,.45,.45,D-.45),(W-.45,W,.45,D-.45)):s.box(m,a,b,c2,d,-skirt,h,col,tone);s.box("roof",a-.12,b+.12,c2-.12,d+.12,h,h+.16,tone=rt)
            return
        ns={"insula":int(rg.choice([3,4,5],p=[.4,.42,.18])),"small":int(rg.choice([1,2,3],p=[.25,.5,.25])),"store":int(rg.choice([1,2],p=[.55,.45])),"atrium":int(rg.choice([1,2],p=[.65,.35])),"court":int(rg.choice([3,4],p=[.6,.4]))}[kind];st=[rg.uniform(3.3,4.6)]+[rg.uniform(2.7,3.25)]*(ns-1)
        while sum(st)>LIMIT-1.4:st.pop()
        H=sum(st);sy=dict(pit=rg.uniform(2.3,3.9),w=rg.uniform(.7,1.15),h=rg.uniform(1.,1.55),fill=rg.uniform(.7,.97),shop=.75 if kind in("insula","court") else .35 if kind=="small" else 0.)
        if sy["shop"]>.3:sy["pit"]=rg.uniform(3.2,4.2)
        if kind=="store":sy.update(w=.6,h=.7,fill=.8)
        if kind=="atrium":sy.update(fill=.35,shop=.32 if rg.random()<.5 else 0.)
        C=[(0,0),(W,0),(W,D),(0,D)];cd=None
        if kind=="atrium":t=rg.uniform(4.2,5.2);cd=((t,W-t),(t*rg.uniform(1.,1.5),D-t))
        if kind=="court":t=rg.uniform(5,6);cd=((t,W-t),(t,D-t))
        for i in range(4):
            a,b=C[i],C[(i+1)%4];L=math.hypot(b[0]-a[0],b[1]-a[1]);O=s.windows(L,st,i==0,sy)
            if i in(1,3) and rg.random()<.35 and kind!="insula":O=[]
            if O and s.near:
                z=0.
                for j,h in enumerate(st):s.facade(a,b,z,z+h,[o for o in O if z-.01<=o[2]<z+h],m,col,tone,soc if j==0 else None);z+=h
            else:s.facade(a,b,0,H,O,m,col,tone,soc)
            s.q(m,[(*a,-skirt),(*b,-skirt),(*b,0),(*a,0)],soc or col,tone)
        if kind=="insula" and rg.random()<.3:   # 층 사이의 띠나 나무 발코니
            z=st[0];y=.9
            if rg.random()<.6:
                u0=rg.uniform(.5,W*.3);u1=rg.uniform(W*.6,W-.5);s.box("X_wood",u0,u1,-y,0,z-.18,z);s.box("X_wood",u0,u1,-y,-y+.07,z+.85,z+.95)
                for u in np.arange(u0,u1,.5 if s.near else 1.5):s.box("X_wood",u,u+.07,-y,-y+.07,z,z+.9,top=False)
            else:s.box(m,-.12,W+.12,-.12,.02,z-.25,z,tuple(np.minimum(np.array(col)*1.12,.75)),tone)
        if sy["shop"]>.3 and rg.random()<.28:   # 가게 앞의 천 차양
            for _ in range(rg.integers(1,3)):u=rg.uniform(.3,max(.4,W-3.6));w=rg.uniform(2,3.2);s.q("X_cloth",[(u,-1.7,2.3),(u+w,-1.7,2.3),(u+w,0,3.),(u,0,3.)])
        if cd is None:s.roof(W,D,H,"gable" if kind=="store" else str(rg.choice(["gable","hip","shed"],p=[.52,.34,.14] if min(W,D)<9 else [.60,.40,0.])),m,col,rt,rg.uniform(.34,.46));return
        # 안뜰: 안쪽으로 기운 지붕, 안쪽 벽, 바닥
        (u0,u1),(v0,v1)=cd;I=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
        if kind=="atrium":
            hm=.36*max(u0,v0);E=[(-.35,-.35),(W+.35,-.35),(W+.35,D+.35),(-.35,D+.35)]
            for i in range(4):
                a,b=E[i],E[(i+1)%4];p,q=I[i],I[(i+1)%4];s.slope((*q,H-.2),(*p,H-.2),(*b,H+hm),(*a,H+hm),rt);s.q(m,[(*C[i],H),(*C[(i+1)%4],H),(*C[(i+1)%4],H+hm-.1),(*C[i],H+hm-.1)],col,tone)
        else:   # 가운데 용마루가 있는 네 날개
            mid=lambda x,y:((x[0]+y[0])/2,(x[1]+y[1])/2);hr=u0/2*.42;oa=lambda x:(x[0]+(.45 if x[0]>W/2 else -.45),x[1]+(.45 if x[1]>D/2 else -.45))
            for i in range(4):
                a,b=C[i],C[(i+1)%4];p,q=I[i],I[(i+1)%4];ma,mb=mid(a,p),mid(b,q);s.slope((*oa(a),H-.18),(*oa(b),H-.18),(*ma,H+hr),(*mb,H+hr),rt);s.slope((*q,H-.1),(*p,H-.1),(*mb,H+hr),(*ma,H+hr),rt)
        for i in range(4):
            a,b=I[(i+1)%4],I[i];L=math.hypot(b[0]-a[0],b[1]-a[1])
            if L>1.5:s.facade(a,b,0,H-.1,[(k*2.6+.4,k*2.6+1.9,.1,2.5,"s") for k in range(int((L-.3)/2.6))],m,col,tone)
        s.q("X_yard",[(*p,.06) for p in I]);s.court=(c,s.ca,s.sa,u0,u1,v0,v1,z0)
    def finish(s,pre,mats):
        for m,Q in s.Q.items():
            ix=np.concatenate([np.arange(q[0],q[0]+q[1]) for q in Q]);V=np.array(s.V)[ix];sz=np.array([q[1] for q in Q]);st=np.r_[0,np.cumsum(sz)[:-1]];me=bpy.data.meshes.new(pre+m);me.vertices.add(len(V));me.vertices.foreach_set("co",V.astype(np.float32).ravel());me.loops.add(len(V));me.loops.foreach_set("vertex_index",np.arange(len(V),dtype=np.int32));me.polygons.add(len(Q));me.polygons.foreach_set("loop_start",st.astype(np.int32))
            me.uv_layers.new(name="wall").data.foreach_set("uv",np.array([p for q in Q for p in q[4]],np.float32).ravel());me.attributes.new("tone","FLOAT","FACE").data.foreach_set("value",np.array([q[3] for q in Q],np.float32))
            if m=="X_townwall":me.attributes.new("col","FLOAT_COLOR","CORNER").data.foreach_set("color",np.repeat(np.array([(*q[2],1.) for q in Q],np.float32),sz,0).ravel())
            me.materials.append(mats[m]);me.update();me.validate();bpy.context.scene.collection.objects.link(bpy.data.objects.new(f"X_{pre}{m.replace('X_','')}_est",me))
# ---- 땅
def rwall(X,Y):t=np.arctan2(Y/BO,X/AO);return np.hypot(X,Y)-np.hypot(AO*np.cos(t),BO*np.sin(t))
def sheet(name,X,Y,Z,keep,att,mat):
    nx,ny=X.shape;i,j=np.mgrid[0:nx-1,0:ny-1];k=(i*ny+j).ravel();q=np.c_[k,k+ny,k+ny+1,k+1];q=q[keep.ravel()[q].any(1)];u,inv=np.unique(q,return_inverse=True);v=np.c_[X.ravel(),Y.ravel(),Z.ravel()][u]
    me=bpy.data.meshes.new(name);me.from_pydata(v.tolist(),[],inv.reshape(-1,4).tolist());me.materials.append(mat);me.shade_smooth()
    if me.polygons[0].normal.z<0:me.flip_normals()
    for n,a in att.items():me.attributes.new(n,"FLOAT","POINT").data.foreach_set("value",a.ravel()[u].astype(np.float32))
    bpy.context.scene.collection.objects.link(bpy.data.objects.new(f"X_{name}_est",me));return me
def build(gz,FM):
    from scipy.interpolate import RBFInterpolator,RegularGridInterpolator as RG
    from scipy.ndimage import gaussian_filter as gf,distance_transform_edt as edt
    t0=time.time();sc=bpy.context.scene;rg=np.random.default_rng(2140);M=dict(FM);M["X_townwall"]=wallmat();M["X_dark"]=F.flat("X_dark",(.022,.018,.015));M["X_wood"]=F.flat("X_townwood",(.115,.070,.042));M["X_cloth"]=F.flat("X_cloth",(.52,.44,.31));M["X_yard"]=F.flat("X_yard",(.30,.25,.18));G=groundmat()
    bpy.context.view_layer.update();old=[o for o in bpy.data.objects if o.name.split(".")[0] in("X_ground_est","X_oppius_est","X_southwest_ground_est")];tr=[]
    for o in old:
        me=o.data;v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get("co",v);v=v.reshape(-1,3);tr.append((o,v,BVHTree.FromPolygons(v.tolist(),[p.vertices[:] for p in me.polygons])))
    def top(x,y):
        z=-99.
        for _,_,t in tr:
            h=t.ray_cast(Vector((x,y,400)),Vector((0,0,-1)))[0]
            if h:z=max(z,h.z)
        return z if z>-90 else gz
    # 1) 새 땅: 지도의 해발 숫자를 부드럽게 이음
    gx=np.arange(-1010,196,3.5);gy=np.arange(-96,766,3.5);X,Y=np.meshgrid(gx,gy,indexing="ij");S=np.array(SPOT,float);Zn=RBFInterpolator(S[:,:2],S[:,2]-23,kernel="linear",smoothing=6)(np.c_[X.ravel(),Y.ravel()]).reshape(X.shape);Zn=gf(Zn,3)
    n_=lambda s,sh:(lambda a:a/a.std())(gf(rg.normal(size=sh),s));Zn+=gz+n_(9,X.shape)*.5+n_(3,X.shape)*.15;f=np.array([mp(*q) for q in FOOT]);D=Y-np.interp(X,f[:,0],f[:,1])
    vis=np.zeros(X.shape,bool)
    for cx,cy,h,w in CAMS:a=np.degrees(np.arctan2(Y-cy,X-cx))%360;vis|=abs(a-h)<w
    vis&=np.hypot(X,Y)<960;w=smooth(np.where(X<-165,np.minimum(rwall(X,Y)-42,60),D-52),0,42)*np.where(X>-140,smooth(-X,-10,12),1.)*np.where(X>-332,smooth(Y,52,82),smooth(Y,-62,-34))   # 욕장 앞 비탈(D<52)은 그대로 둔다
    w=w*smooth(edt(vis)*3.5,0,30)*smooth(960-np.hypot(X,Y),0,60)
    Zo=np.full(X.shape,gz)
    for i,j in zip(*np.where(gf(w,2)>0)):Zo[i,j]=top(X[i,j],Y[i,j])
    Z=w*Zn+(1-w)*(Zo+.05)
    # 2) 길: 지도의 큰길과 그 옆의 샛길(X)
    BX,BY=-1012,-110;NX,NY=1216,880;gX,gY=np.meshgrid(BX+np.arange(NX)+.5,BY+np.arange(NY)+.5,indexing="ij")
    zt=RG((gx,gy),Z,bounds_error=False,fill_value=None);wt=RG((gx,gy),w,bounds_error=False,fill_value=0.);used=wt(np.c_[gX.ravel(),gY.ravel()]).reshape(gX.shape)>.55;occ=~used
    for P in RESERVE:occ|=poly(gX,gY,P)
    for o in bpy.data.objects:   # 이미 있는 건물
        if o.type=="MESH" and o.name.startswith(("X_titus_","X_palatine_","X_caelian_")):
            v=np.empty(len(o.data.vertices)*3,np.float32);o.data.vertices.foreach_get("co",v);v=v.reshape(-1,3);i,j=(v[:,0]-BX).astype(int),(v[:,1]-BY).astype(int);q=(i>3)&(j>3)&(i<NX-4)&(j<NY-4)
            for di in(-3,0,3):
                for dj in(-3,0,3):occ[i[q]+di,j[q]+dj]=True
    sd=np.full(gX.shape,1e9,np.float32);lanes=[]
    def rast(a,b,pad):(i0,i1),(j0,j1)=sorted((a[0],b[0])),sorted((a[1],b[1]));return slice(max(0,int(i0-pad-BX)),max(0,int(i1+pad-BX)+1)),slice(max(0,int(j0-pad-BY)),max(0,int(j1+pad-BY)+1))
    def pave(a,b,wd):s=rast(a,b,30);d=seg(gX[s],gY[s],a,b)-wd/2;sd[s]=np.minimum(sd[s],d);occ[s]|=d<.3
    for n,wd,p in STREETS:
        for a,b in zip(p,p[1:]):pave(a,b,wd);lanes.append((a,b,wd,0))
    q=0
    while q<len(lanes):
        a,b,wd,lv=lanes[q];q+=1;L=math.hypot(b[0]-a[0],b[1]-a[1]);e=((b[0]-a[0])/L,(b[1]-a[1])/L);x=rg.uniform(18,48)
        while x<L-6 and lv<3:
            for sg in(-1,1):
                if rg.random()>.72:continue
                t=math.atan2(e[1],e[0])+sg*(math.pi/2+rg.normal(0,.10));w2=rg.uniform(2.6,4.2) if lv else rg.uniform(3.2,5.);p0=(a[0]+e[0]*x,a[1]+e[1]*x);u=wd/2+1.5;R=rg.uniform(45,150)
                while u<R:
                    i,j=int(p0[0]+u*math.cos(t)-BX),int(p0[1]+u*math.sin(t)-BY)
                    if not(0<=i<NX and 0<=j<NY) or occ[i,j]:break
                    u+=1.
                if u>24:
                    c=(p0[0]+(u-1)*math.cos(t),p0[1]+(u-1)*math.sin(t))
                    if min((math.hypot(c[0]-g[1][0],c[1]-g[1][1])+math.hypot(p0[0]-g[0][0],p0[1]-g[0][1]) for g in lanes if g[3]==lv+1),default=99)>40:pave(p0,c,w2);lanes.append((p0,c,w2,lv+1))
            x+=rg.uniform(34,72)
    # 3) 집: 길을 따라 붙여 짓고, 남는 자리는 뜰과 낮은 집으로
    T=Town(rg);cnt={};courts=[]
    def corners(c,a,W,D):ca,sa=math.cos(a),math.sin(a);return [(c[0]+u*ca-v*sa,c[1]+u*sa+v*ca) for u,v in((0,0),(W,0),(W,D),(0,D))]
    def place(c,a,W,D,kind,shrink=.97):
        P=corners(c,a,W,D);mx,my=sum(q[0] for q in P)/4,sum(q[1] for q in P)/4;Pp=[(mx+(p[0]-mx)*shrink,my+(p[1]-my)*shrink) for p in P];xs,ys=[p[0] for p in Pp],[p[1] for p in Pp];s=slice(int(min(xs)-BX),int(max(xs)-BX)+2),slice(int(min(ys)-BY),int(max(ys)-BY)+2)
        if min(xs)<BX or min(ys)<BY or s[0].stop>NX or s[1].stop>NY:return False
        k=poly(gX[s],gY[s],Pp)
        if (occ[s]&k).any():return False
        occ[s]|=k;h=zt(np.array(P));z=float(max(h[:2].mean(),h.mean()-.6))+.12;T.court=None;T.house(c,a,W,D,z,z-float(h.min())+1.,kind);cnt[kind]=cnt.get(kind,0)+1
        if T.court:courts.append((kind,T.court))
        if kind=="wall":courts.append((kind,(c,math.cos(a),math.sin(a),1.5,W-1.5,1.5,D-1.5,z)))
        return True
    KIND=dict(insula=((12,30),(10,15.5)),small=((5,9.5),(7,12.5)),atrium=((14,20),(20,32)),court=((22,34),(22,32)),store=((18,42),(9,13)),wall=((9,22),(8,18)));dim=lambda k:(rg.uniform(*KIND[k][0]),rg.uniform(*KIND[k][1]))
    for lv,pk in((0,(.50,.20,.10,.13,.04,.03)),(1,(.34,.33,.15,.07,.06,.05)),(2,(.22,.42,.13,.02,.08,.13)),(3,(.12,.50,.10,0.,.08,.20))):
        for a,b,wd,l in [g for g in lanes if g[3]==lv]:
            L=math.hypot(b[0]-a[0],b[1]-a[1]);t=math.atan2(b[1]-a[1],b[0]-a[0])
            for p,ang in((a,t),(b,t+math.pi)):
                x=rg.uniform(0,3)                           # 집의 앞은 -v 쪽, 길의 왼쪽에 선다
                while x<L-4:
                    ok=False
                    for kk in(str(rg.choice(["insula","small","atrium","court","store","wall"],p=pk)),"insula","small"):
                        W,Dp=dim(kk);off=wd/2+.7+rg.uniform(0,.9)
                        if x+W>L+3:continue
                        if place((p[0]+x*math.cos(ang)-off*math.sin(ang),p[1]+x*math.sin(ang)+off*math.cos(ang)),ang+rg.normal(0,.012),W,Dp,kk):x+=W+(rg.uniform(.05,.3) if rg.random()<.72 else rg.uniform(1.2,4.5));ok=True;break
                    if not ok:x+=2.5
    ang=np.zeros(gX.shape,np.float32);best=np.full(gX.shape,1e9,np.float32)
    for a,b,wd,l in lanes:s=rast(a,b,70);d=seg(gX[s],gY[s],a,b);k_=d<best[s];best[s]=np.where(k_,d,best[s]);ang[s]=np.where(k_,math.atan2(b[1]-a[1],b[0]-a[0]),ang[s])
    for pk in((.10,.42,.13,.10,.25),(0,.6,0,0,.4)):
        cand=np.argwhere(~occ);cand=cand[rg.choice(len(cand),min(5200,len(cand)),replace=False)]
        for i,j in cand:
            if rg.random()<.45:continue
            k=str(rg.choice(["insula","small","atrium","store","wall"],p=pk));W,Dp=dim(k);a=float(ang[i,j])+rg.integers(4)*math.pi/2+rg.normal(0,.03);place((gX[i,j]-(W/2*math.cos(a)-Dp/2*math.sin(a)),gY[i,j]-(W/2*math.sin(a)+Dp/2*math.cos(a))),a,W,Dp,k,1.05)
    # 공공건물 덩어리와 창고(자리 C, 높이와 꼴 X)
    def simple(c,a,W,D,H,m="X_townwall",col=(.66,.625,.56),win=None):
        h=zt(np.array(corners(c,a,W,D)));z=float(h.max())+.1;T.at(c,a,z);C=[(0,0),(W,0),(W,D),(0,D)]
        for i in range(4):p,q=C[i],C[(i+1)%4];T.facade(p,q,0,H,win(math.hypot(q[0]-p[0],q[1]-p[1])) if win else [],m,col,.5);T.q(m,[(*p,float(h.min())-z-2),(*q,float(h.min())-z-2),(*q,0),(*p,0)],col)
        T.roof(W,D,H,"gable",m,col,.55,.36,.9)
    side=lambda a,b,W,H:simple(a,math.atan2(b[1]-a[1],b[0]-a[0]),math.hypot(b[0]-a[0],b[1]-a[1]),W,H)
    for p in PUBLIC:
        if p[0]=="hall":(c,L,W,a),H=p[1:];a=math.radians(a);simple((c[0]-L/2*math.cos(a)+W/2*math.sin(a),c[1]-L/2*math.sin(a)-W/2*math.cos(a)),a,L,W,H)
        elif p[0]=="strip":side(*p[1],p[2],p[3])
        else:[side(p[1][i],p[1][(i+1)%4],p[2],p[3]) for i in range(4)]
    for c,L,W,H in HORREA:simple((c[0]-L/2,c[1]-W/2),0.,L,W,H,"brick",(.5,)*3,lambda L_:[(u,u+.9,H-1.7,H-1.05,"w") for u in np.arange(2,L_-2,4.2)]+[(u,u+1.7,.1,2.7,"s") for u in np.arange(3.2,L_-3,12.6)])
    # 팔라티노 발치 길가 건물의 동쪽 박공벽(창이 없던 곳) 앞에 작은 집 두 채를 붙여 세운다(X)
    zs=top(-180,-70)
    for c,W,Dp in(((-187.6,-63.5),9.,11.5),((-178.2,-65.5),8.,14.)):T.house(c,0.,W,Dp,zs+.1,3.,"small")
    T.finish("town_",M);nh=sum(cnt.values())
    # 4) 옛 땅 내리기, 새 땅 깔기
    for o,v,_ in tr:k=wt(v[:,:2])>.02;v=v.copy();v[k,2]=np.minimum(v[k,2],zt(v[k,:2])-4.);o.data.vertices.foreach_set("co",v.ravel());o.data.update()
    clampi=lambda x,y:(np.clip((np.asarray(x)-BX).astype(int),0,NX-1),np.clip((np.asarray(y)-BY).astype(int),0,NY-1));zo=RG((gx,gy),Zo,bounds_error=False,fill_value=gz)
    for o in list(bpy.data.objects):
        if o.name.startswith(("X_swveg","X_veg")):
            x,y=o.location[:2]
            if gx[0]<x<gx[-1] and gy[0]<y<gy[-1] and wt((x,y)).item()>.02:
                if occ[clampi(x,y)]:bpy.data.objects.remove(o)
                else:o.location.z+=(zt((x,y))-zo((x,y))).item()
    I=clampi(X,Y);built=gf((occ&used&(sd>.3)).astype(np.float32),14)[I];Z=np.where(w>0,Z,Zo+.05);green=np.clip(.62-built*1.1+n_(6,X.shape)*.16,0,1);keep=gf((w>0).astype(float),1.2)>.02
    sheet("town_ground",X,Y,Z,keep,dict(cover=smooth(w,.0,.22)*1.6-.3,road=1-smooth(sd[I],-.6,1.2),green=green),G)
    # 5) 포장 가장자리: 쌓인 흙과 모래(X). 길목에서는 얇다
    a=np.linspace(0,2*np.pi,521);r=np.arange(33,104,1.5);Rr,A=np.meshgrid(r,a,indexing="ij");X2,Y2=(AO+Rr)*np.cos(A),(BO+Rr)*np.sin(A);s2=X2.shape;nn=lambda s:(lambda q:q/q.std())(gf(rg.normal(size=s2),(s/1.5,s/1.3),mode=("nearest","wrap")));n1,n2,n3=nn(11),nn(4.5),nn(1.8)
    Z2=np.array([top(x,y) for x,y in zip(X2.ravel(),Y2.ravel())]).reshape(s2);c=(Rr-59)/17+.45*n1+.24*n2+.10*n3;g=np.full(s2,1e9)
    for p in(((-150,100),(-192,137)),((-128,-40),(-160,-60)),((-105,-85),(-128,-150)),((-160,-60),(-230,-60)),((60,90),(155,95)),((100,60),(170,90))):g=np.minimum(g,seg(X2,Y2,*p))
    c-=.75*(1-smooth(g,1.5,7.))*(Rr<78);c*=smooth(np.hypot(X2-146,Y2+66),30,60);c=np.clip(c,-.4,1.1)*smooth(104-Rr,0,16);c=np.where(Rr<39,-.5,c)   # 앞쪽 카메라 발밑의 포장은 건드리지 않는다
    c=np.where(poly(X2,Y2,RESERVE[1]),np.minimum(c,.15),c);md=np.array(mp(38,687));c*=smooth(np.hypot(X2-md[0],Y2-md[1]),8.8,13);w2=wt(np.c_[X2.ravel(),Y2.ravel()]).reshape(s2);c=np.where((np.abs(Z2-gz)<3.)&(w2<.3),c,-.5)
    sheet("plaza_edge",X2,Y2,np.where(w2>.02,np.maximum(Z2,zt(np.c_[X2.ravel(),Y2.ravel()]).reshape(s2)),Z2)+.03+np.clip(c,0,1)*(.05+.05*np.clip(n2,0,2)+.03*np.clip(n3,0,2)),c>-.28,dict(cover=c,road=np.zeros(s2),green=np.clip((Rr-66)/60+.12*n1,0,.5)),G)
    # 6) 나무: 뜰과 빈터(X). 이미 있는 나무 원형을 같이 쓴다
    TR=[bpy.data.meshes[n] for n in bpy.data.meshes.keys() if n.startswith("X_swtree")] or [clump(f"X_towntree{q}",M["leaf"],rg,[(rg.normal(0,1.1),rg.normal(0,1.1),6.5*rg.uniform(.42,.88),6.5*rg.uniform(.12,.20),.85) for _ in range(20)],6500,.17,(.18,3.9)) for q in range(5)];nt=[0]
    def tree(x,y,z,s0,s1):o=bpy.data.objects.new("X_townveg_est",TR[rg.integers(len(TR))]);k=rg.uniform(s0,s1);o.location=(x,y,z-.15);o.scale=(k*rg.uniform(.8,1.2),k*rg.uniform(.8,1.2),k*rg.uniform(.85,1.25));o.rotation_euler=(0,0,rg.uniform(0,6.28));sc.collection.objects.link(o);nt[0]+=1
    for k,(c,ca,sa,u0,u1,v0,v1,z) in courts:
        for _ in range(rg.integers(0,3) if k!="wall" else rg.integers(1,5)):u,v=rg.uniform(u0+.5,max(u0+.6,u1-.5)),rg.uniform(v0+.5,max(v0+.6,v1-.5));tree(c[0]+u*ca-v*sa,c[1]+u*sa+v*ca,z,.45,.95 if k=="wall" else .75)
    cand=np.argwhere((edt(~occ)>2.2)&(sd>1.))
    for i,j in cand[rg.choice(len(cand),min(1500,len(cand)),replace=False)]:tree(gX[i,j],gY[i,j],zt((gX[i,j],gY[i,j])).item(),.4,1.15)
    bpy.context.view_layer.update();print("주거지: 집",nh,cnt,"나무",nt[0],"길 토막",len(lanes),"집이 덮은 비율 %.2f"%((occ&used&(sd>.3)).sum()/used.sum()),"면",sum(len(o.data.polygons) for o in bpy.data.objects if o.name.startswith("X_town_")),"%.0f s"%(time.time()-t0))
    if os.environ.get("TOWNMAP"):np.savez(os.environ["TOWNMAP"],occ=occ,sd=sd,used=used,Z=Z)
