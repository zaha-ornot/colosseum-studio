"""티투스 욕장 앞 두 단 회랑, 계단, 테라스 옹벽, PORTICVS, 오피우스 비탈과 풀숲(_est). build(gz, 재질사전)
평면: Lanciani, Forma Urbis Romae(1901) 29번 일대를 mp()로 옮김(축척 0.2085 m/px, docs/04). 욕장 평면은 팔라디오 복원이라 C, 검은 부분만 유구.
[회랑] 지도에서 다시 잰 앞줄 기둥 x=1129,1154,1179,1203,1226 | 1257,1279,1304,1329,1354 px: 중앙 칸 6.5 m, 나머지 평균 5.06 m, 전체 47 m (C). 두 층인 회랑이 원형경기장과 욕장을 이었다: 티투스, 도미티아누스 동전(Middleton 1892 II권의 동전 설명) C. 0.75배 크기와 층 높이는 X
[옹벽] 높이 18 m(위키백과, C), 폭 125.7 m와 두께 약 1.0 m(지도의 두 줄, C). 표면을 이루는 것:
 - 벽돌 표면의 해소 아치: 판테온 둘레 벽에 여러 단으로 나타나고 깊이는 표면 10~15 cm뿐이다(Middleton 1892 I권 58~60쪽, 원문 확인) C. 이 벽에 있었다는 증거는 없다. 개수, 지름, 높이는 X. 고리는 길이 59 cm 큰 벽돌(bipedales) 한 겹
 - 바깥 부벽: 간격은 벽 높이와 같게, 밑에서는 벽 두께만큼 나오고 위로 갈수록 줄어 벽 두께가 된다(비트루비우스 6권 8장 6절, Morgan 역, 원문 확인) C. 지도 평면(팔라디오 복원)에는 부벽이 없어 자료가 충돌한다. BUTT=0으로 끌 수 있다
   (위 해소 아치는 이제 선택 기능)
 - 수평 큰벽돌 띠: 티투스 때에는 쓰지 않았다(Van Deman 1912, 409~411쪽)므로 넣지 않음. 배수구, 벽감: 이 벽에 대한 근거를 찾지 못해 넣지 않음. 돌 갓돌과 난간벽: X
[두 번째 수정] 해소 아치는 이 벽의 증거가 없어 기본에서 뺐다(RELARCH=1이면 켜짐). 반기둥, 주두, 아치 테, 받침 띠, 엔타블러처는 흰 회벽을 입힌 벽돌: 같은 도시의 벽돌 반기둥 회랑인 카스트렌세 경기장은 벽돌로 만든 건축 세부가 한때 모두 흰 스투코로 덮였고
 아래층 반기둥 밑마다 큰 트래버틴 토막이 있다(Middleton 1892 II권, 원문 확인) C(비교 건물). 욕장 앞 회랑에 같은 마감을 쓴 것과 벗겨진 자리는 X. 경계석과 용암석 포장은 plaza.py 머리말 참고(CIPPI=0, SELCE=0이면 끔). 밑동의 흙과 풀, 빗물 자국은 X
[PORTICVS] 1895년 발굴 보고(Notizie degli scavi 1895, 6월분과 226쪽, 원문 확인): 벽돌 기둥 7개에 같은 벽돌 반기둥, 아치로 이음, 받침 띠는 여러 켜를 내쌓은 벽돌, 밑은 큰 트래버틴 토막.
 가운데 다섯은 서로 4.30 m, 처음과 끝은 조금 앞으로 나오고 옆 기둥에서 10 m, 뒷벽까지 7.10 m, 원형경기장에서 29.50 m(100 로마피트), 장축과 나란함. 7.25 m는 후대에 덧댄 기둥 사이의 값.
 지도와 대조: 검은 기둥 넷(803,831,862,888 px)의 간격은 6.07, 6.7, 5.9 m로 4.30+기둥 폭 2.35=6.65 m 쪽에 맞는다. 충돌은 둘이다. (가) 거리: 지도 38.8 m, 보고 29.50 m -> 숫자로 적힌 보고를 따름(PORT_D로 바꿈). (나) 자리: 보고는 '왼쪽 첫 기둥이 북쪽 출입구와 마주 본다'고 하나 지도의 넷은 x -18~0 m에 있다 -> 지도를 따라 x 0.3 m를 가운데 다섯의 동쪽 끝으로 봄(C, 해석).
 기둥 사이와 뒷벽을 잇는 가로벽과 막힌 칸은 보고가 후대(4~5세기) 변형으로 적어 넣지 않음. 10 m 칸을 덮는 낮은 아치, 끝 기둥이 나온 길이 0.5 m, 엔타블러처, 기와지붕, 옆면의 아치는 X. 층수는 한 층만 만든다
[비탈] 발치선은 지도 빗금의 아래쪽(1890년대 지형, C). 높이, 풀, 오솔길, 관목과 나무의 자리는 X. 이 자리의 고대 식생 자료는 찾지 못했다. 가까운 에스퀼리노의 라미아 정원 연구(Masi 외 2023, 초록 요약만 확인)에 야생 식생 조각과 관목, 나무가 있었다고 하므로 종을 밝히지 않은 상록 관목과 작은 나무만 둔다. 사이프러스와 소나무는 근거를 찾지 못해 넣지 않는다."""
import bpy,numpy as np,math,os
PX=.2085;TH0=math.radians(20.6);C0=(690.,650.)   # 지도 조각(cc1) 픽셀 -> 모델 m
def mp(x,y):
    dx,dy=(x-C0[0])*PX,(y-C0[1])*PX;c,s=math.cos(TH0),math.sin(TH0);return dx*c+dy*s,dx*s-dy*c
O=mp(1241.5,280);ROT=TH0-math.radians(3.4)            # 앞줄 중앙 칸의 가운데와 방향
S1=.75;BAY=5.06/S1;MID=6.5/S1;NP=10;TH=18.;LV=6.8              # LV: 아래 계단이 오르는 높이(수평 길이 비로 나눈 추정)
AW,AH,PD,CR,CAP,COR=4.42,7.29,2.0,.4433,8.45,10.45   # 콜로세움 1층 값. 기둥 깊이는 지도의 약 1.7~2 m
import json;BO=next(i["value"] for i in json.load(open(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/reference/dimensions.json"))["items"] if i["id"]=="outer_minor")/2   # 외벽 단축 반지름
FOOT=((60,-330),(180,-60),(300,14),(440,22),(520,30),(600,42),(660,68),(740,84),(800,101),(860,117),(927,143),(1000,188),(1110,248),(1365,300),(1400,378),(1495,392),(1590,410),(2070,420),(2300,440))   # 비탈 발치(빗금 아래쪽 끝)
def smooth(x,a,b):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def build(gz,mats,grass=None):
    global AW
    keys=("brick","arch","stone","roof","stucco","iron");V={k:[] for k in keys};F={k:[] for k in keys};U={k:[] for k in keys};TN={k:[] for k in keys};cr,sr=math.cos(ROT),math.sin(ROT);rng=np.random.default_rng(81)
    cur=[O[0],O[1],cr,sr,S1]
    def W2(x,y,z):a,b,c,s,k=cur;x*=k;y*=k;return a+x*c-y*s,b+x*s+y*c,gz+z*k
    def add(m,v,f,tone=.5,uv=None):
        k=len(V[m]);V[m]+=[W2(*map(float,q)) for q in v];F[m]+=[tuple(i+k for i in g) for g in f];TN[m]+=[tone]*len(f);U[m]+=([uv[i] for g in f for i in g] if uv else [None]*sum(map(len,f)))
    BF=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    def box(m,x0,x1,y0,y1,z0,z1,tone=.5):add(m,[(x,y,z) for z in(z0,z1) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],BF,tone)
    def wedge(m,a,b,y0,y1,z0,h0,h1):add(m,[(x,y,z) for x,y,z in((a,y0,z0),(b,y0,z0),(b,y1,z0),(a,y1,z0),(a,y0,h0),(b,y0,h0),(b,y1,h1),(a,y1,h1))],BF)
    def lathe(m,x,y,z,pr,n=40):
        a=np.linspace(0,2*np.pi,n,endpoint=False);add(m,[(x+r*math.cos(t),y+r*math.sin(t),z+h) for r,h in pr for t in a],[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(pr)-1) for j in range(n)])
    def run(m,x0,x1,y,z,pr):
        omax=max(o for o,h in pr);n=len(pr);k=max(1,int((x1-x0)/.42));xs_=np.linspace(x0,x1,k+1);w_=np.c_[gf1(rng.normal(size=k+1),3),gf1(rng.normal(size=k+1),3)]*.022;w_[0]=w_[-1]=0;nk=np.where(rng.random(k+1)<.10,rng.uniform(.03,.11,k+1),0);nk[0]=nk[-1]=0      # 길게 뽑은 띠가 자로 그은 선이 되지 않게(X)
        add(m,[(x,y-o+q_[0]*(o>-.05)+n_*(o>=omax-.15),z+h+q_[1]) for x,q_,n_ in zip(xs_,w_,nk) for o,h in pr],[(a_*n+i,a_*n+i+1,(a_+1)*n+i+1,(a_+1)*n+i) for a_ in range(k) for i in range(n-1)]+[tuple(range(n))[::-1],tuple(range(k*n,(k+1)*n))])
    def ring(cx,y,z,r,w=.59,out=.03,a0=0.,a1=np.pi,tone=.5,n=33):
        """표면에 드러난 큰벽돌 아치 고리(앞면과 얇은 테두리)"""
        t=np.linspace(a1,a0,n);v=[];uv=[]
        for rr,yy in((r,y+.05),(r,y-out),(r+w,y-out),(r+w,y+.05)):
            v+=[(cx+rr*math.cos(q),yy,z+rr*math.sin(q)) for q in t];uv+=[((a1-q)*(r+w/2),rr-r) for q in t]
        add("arch",v,[(k*n+j,k*n+j+1,(k+1)*n+j+1,(k+1)*n+j) for k in range(3) for j in range(n-1)],tone,uv)
    def coping(x0,x1,y0,y1,z0,z1,L=1.5):
        """갓돌: 길이와 놓임이 조금씩 다른 돌토막(X)"""
        x=x0
        while x<x1-.02:   # 앞뒤와 높이 어긋남 1~2 cm(드물게 4 cm), 이음 2~4 cm, 넷에 하나는 앞 모서리가 깨짐
            e=min(x1,x+L*rng.uniform(.75,1.3));e=x1 if x1-e<.5 else e;big=3. if rng.random()<.16 else 1.;jy=rng.normal(0,.017)*big;jz=rng.normal(0,.013)*big;tl=rng.normal(0,.008,2);g0,g1=rng.uniform(.010,.020,2);a_,b_=x+g0,e-g1;ya,yb=y0+jy,y1+jy;h0=z1-z0
            def slab(P,yf,yr):n=len(P);add("stone",[(p_,yf+tl[0]*(p_-a_)/(b_-a_)*2,q_) for p_,q_ in P]+[(p_,yr,q_) for p_,q_ in P],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[((t+1)%n,t,n+t,n+(t+1)%n) for t in range(n)])
            top=z1+jz;P=[(a_,z0),(b_,z0),(b_,top+tl[1]),(a_,top)]
            if rng.random()<.28 and b_-a_>.6:
                cx_,cz=rng.uniform(.14,.40),min(h0*.85,rng.uniform(.09,.22));dp=rng.uniform(.10,.24);w_=rng.integers(4);m1=(cx_*rng.uniform(.35,.7),cz*rng.uniform(.35,.7))
                Q={0:[(a_+cx_,z0),(b_,z0),(b_,top+tl[1]),(a_,top),(a_,z0+cz),(a_+m1[0],z0+m1[1])],1:[(a_,z0),(b_-cx_,z0),(b_-m1[0],z0+m1[1]),(b_,z0+cz),(b_,top+tl[1]),(a_,top)],2:[(a_,z0),(b_,z0),(b_,top+tl[1]-cz),(b_-m1[0],top-m1[1]),(b_-cx_,top),(a_,top)],3:[(a_,z0),(b_,z0),(b_,top+tl[1]),(a_+cx_,top),(a_+m1[0],top-m1[1]),(a_,top-cz)]}[int(w_)]
                slab(Q,ya,ya+dp);slab(P,ya+dp,yb)
            else:slab(P,ya,yb)
            x=e
    def arcade(y,z,xs,front,PD=PD,rise=None,off=None,brk=False):
        """기둥 줄과 아치. rise: 이보다 큰 반지름의 칸은 솟음이 이 값인 낮은 아치. off: 기둥이 앞으로 나온 길이. brk: 받침 띠와 아치 고리를 벽돌로"""
        r0=AW/2;sp=AH-r0;top=CAP;h=PW;R=CR;off=off or [0]*len(xs);im="stucco"
        for i,x in enumerate(xs):
            tn=rng.uniform(.38,.62);y_=y-off[i];box("brick",x-h,x+h,y_,y+PD,z,z+sp,tn);box("stone",x-h-.05,x+h+.05,y_-.05,y+PD+.05,z,z+.30)
            for o,a,b in(((.05,.36,.27),(.10,.27,.18),(.15,.18,.09),(.19,.09,.0)) if brk else ((.10,.34,.20),(.15,.20,.02))):box(im,x-h-o,x+h+o,y_-o,y+PD+o,z+sp-a,z+sp-b)
            for yy,s in((y_,1),(y+PD,-1)):add("brick",[(x-h,yy,z+sp),(x+h,yy,z+sp),(x+h,yy,z+top),(x-h,yy,z+top)],[(0,1,2,3) if s>0 else (3,2,1,0)],tn)
            for s,q in((-1,x-h),(1,x+h)):   # 끝 기둥과 앞으로 나온 기둥의 옆면
                if (i==0 and s<0) or (i==len(xs)-1 and s>0) or off[i]:ye=y+PD if (i==0 and s<0) or (i==len(xs)-1 and s>0) else y;add("brick",[(q,y_,z+sp),(q,ye,z+sp),(q,ye,z+top),(q,y_,z+top)],[(0,1,2,3) if s>0 else (3,2,1,0)],tn)
            if front:
                lathe("stucco",x,y_,z,[(R,.55),(R,2.8),(R*.95,5.2),(R*.86,CAP-.55)]);lathe("stone",x,y_,z,[(R*1.38,0),(R*1.38,.20),(R*1.42,.27),(R*1.36,.36),(R*1.12,.42),(R*1.10,.47),(R,.56)])
                lathe("stucco",x,y_,z,[(R*.86,CAP-.60),(R*.98,CAP-.57),(R*.98,CAP-.51),(R*.88,CAP-.49),(R*.88,CAP-.33),(R*1.16,CAP-.18)]);box("stucco",x-R*1.25,x+R*1.25,y_-R*1.25,y_+.1,z+CAP-.19,z+CAP)
        for i in range(len(xs)-1):
            c=(xs[i]+xs[i+1])/2;r=(xs[i+1]-xs[i])/2-h
            if rise and r>rise*1.3:rr_=(r*r+rise*rise)/(2*rise);zc=rise-rr_;q0=math.asin(-zc/rr_);t=np.linspace(np.pi-q0,q0,33)
            else:rr_=r;zc=0;t=np.linspace(np.pi,0,33)
            n=len(t);ax=c+rr_*np.cos(t);az=z+sp+zc+rr_*np.sin(t);wa=min(.59 if brk else .34,top-sp-zc-rr_-.03)
            for yy,s in((y,1),(y+PD,-1)):add("brick",[(a,yy,b) for a,b in zip(ax,az)]+[(a,yy,z+top) for a in ax],[((j,j+1,n+j+1,n+j) if s>0 else (j+1,j,n+j,n+j+1)) for j in range(n-1)])
            add("brick",[(a,yy,b) for yy in(y,y+PD) for a,b in zip(ax,az)],[(j+1,j,n+j,n+j+1) for j in range(n-1)])
            if front:
                v=[];uv=[]
                for o,rr in((0,rr_),(.05 if brk else .09,rr_+.01),(.05 if brk else .09,rr_+wa),(0,rr_+wa+.01)):v+=[(c+rr*math.cos(q),y-o,z+sp+zc+rr*math.sin(q)) for q in t];uv+=[((np.pi-q)*(rr_+.3),rr-rr_) for q in t]
                add(im,v,[(k*n+j,k*n+j+1,(k+1)*n+j+1,(k+1)*n+j) for k in range(3) for j in range(n-1)],.5,uv)
    ENT=[(-.1,CAP),(.46,CAP),(.46,CAP+.32),(.50,CAP+.33),(.50,CAP+.68),(.58,CAP+.74),(.58,CAP+.80),(.46,CAP+.81),(.46,CAP+1.38),(.62,CAP+1.46),(.62,CAP+1.52),(.98,CAP+1.56),(.98,CAP+1.78),(1.12,CAP+1.98),(1.12,COR),(-.1,COR+.12)]
    PW=BAY/2-AW/2;k_=MID/2+np.arange(NP//2)*BAY;xs=np.r_[-k_[::-1],k_];x0,x1=xs[0]-PW,xs[-1]+PW;D=4.6/S1
    def portico(y,z):   # 두 줄 기둥, 사이는 볼트(평천장으로 단순화)
        arcade(y,z,xs,True);arcade(y+D,z,xs,False);box("brick",x0,x1,y+.02,y+D+PD-.02,z+CAP,z+COR-.05);run("stucco",x0-.1,x1+.1,y,z,ENT)
        for s in(-1,1):   # 옆면의 돌림띠
            q=x0 if s<0 else x1
            for o,a,b in((.12,CAP,CAP+.8),(.10,CAP+1.38,CAP+1.52),(.40,CAP+1.56,COR)):box("stucco",min(q,q+s*o),max(q,q+s*o),y-.3,y+D+PD,z+a,z+b)
    portico(-PD/2,0);portico(19./S1-PD/2,LV/S1);x0*=S1;x1*=S1;D*=S1;PD_=PD*S1;cur[4]=1.
    # 세 갈래 계단: 폭 15.6 m, 옆벽 두 개로 나뉨(지도)
    SW=7.8
    def stair(ya,yb,za,zb):
        n=max(2,int(round((zb-za)/.18)));d=(yb-ya)/n
        for i in range(n):box("stone",-SW,SW,ya+i*d,yb+.02,za+(i-1 if i else -1)*(zb-za)/n,za+(i+1)*(zb-za)/n)
        for q in(-SW-.45,-SW/3-.35,SW/3-.35,SW-.25):wedge("brick",q,q+.7,ya,yb,za-1,za+1.,zb+1.)
    stair(D+PD_/2,19-PD_/2,0,LV);stair(19+D+PD_/2,52.,LV,TH)
    # 둘째 회랑의 받침과 테라스 옹벽(지도: 폭 125.7 m)
    T=62.9;yw=19+D+PD_/2;box("brick",x0-1,-SW-.5,17.,yw,0,LV);box("brick",SW+.5,x1+1,17.,yw,0,LV)
    WT=1.;SPB=TH;BU=os.environ.get("BUTT","1")=="1";bw=.65   # 벽 두께(지도), 부벽 간격=벽 높이(비트루비우스)
    def rings(c,half,y,flip=1):
        """부벽 사이의 해소 아치 두 단. 지름과 자리는 X"""
        k=3;st=2*half/k
        for z_,r,off in((4.6,2.0,0),(11.6,2.0,0)):
            for j in range(k if off==0 else k-1):cx=c-half+st*(j+.5+off);zz=z_+rng.normal(0,.05);ring(cx,y,zz,r,tone=rng.uniform(.42,.6));tt=np.linspace(np.pi,0,25);add('brick',[(cx+r*math.cos(p_),y-.012,zz+r*math.sin(p_)) for p_ in tt],[tuple(range(24,-1,-1))],rng.choice([.36,.44,.60]))
    RW=[];BT=[]
    for a,b in((-T,-SW-.5),(SW+.5,T)):
        s=-1 if a<0 else 1;add("brick",[(x,y,z) for z in(0,TH) for x,y in((a,yw),(b,yw),(b,yw+108),(a,yw+108))],[f_ for q_,f_ in enumerate(BF) if q_!=2]);RW.append((a,b))
        bx_=[s*(T-bw)-s*SPB*j for j in range(3)]
        for j,q in enumerate(bx_):
            if BU and abs(q)>abs(x0)-2:   # 밑에서 벽 두께만큼, 위에서 0.45 m 나오는 부벽. 회랑 뒤는 생략
                p0,p1=WT*1.25,.45;BT.append(q);add("brick",[(q-bw,yw-p0,0),(q+bw,yw-p0,0),(q+bw,yw+.05,0),(q-bw,yw+.05,0),(q-bw,yw-p1,TH-.6),(q+bw,yw-p1,TH-.6),(q+bw,yw+.05,TH-.6),(q-bw,yw+.05,TH-.6)],BF,rng.uniform(.4,.6))
        for j in range(2 if os.environ.get("RELARCH","0")=="1" else 0):rings((bx_[j]+bx_[j+1])/2,SPB/2-bw,yw)
        for L_,z0_,z1_,o in((1.6,TH-.6,TH-.42,.50),(1.5,TH-.42,TH-.16,.66),(1.7,TH-.16,TH,.80)):coping(a-(o if a==-T else .02),b+(o if b==T else .02),yw-o,yw+.4,z0_,z1_,L_)
        box("brick",a,b,yw-.3,yw+.15,TH,TH+.92);coping(a-.1,b+.1,yw-.42,yw+.27,TH+.92,TH+1.12,1.4)
        q=a if s<0 else b   # 옆 옹벽의 돌림띠와 난간
        for z0_,z1_,o in((TH-.6,TH-.42,.50),(TH-.42,TH-.16,.66),(TH-.16,TH,.80),(TH+.92,TH+1.12,.1)):box("stone",min(q,q+s*o),max(q,q+s*o),yw-.05,yw+108,z0_,z1_)
        box("brick",min(q,q-s*.45),max(q,q-s*.45),yw,yw+108,TH,TH+.92)
    box("brick",-SW-.5,SW+.5,52.,yw+108,0,TH)
    # PORTICVS(1895년 보고, 머리말 참고). 기준점: 가운데 다섯 기둥의 동쪽 끝, 앞면은 콜로세움 외벽에서 29.5 m
    px,py=mp(888,127);PORT=float(os.environ.get("PORT_D","29.5"));q=(px,BO+PORT);a=0.;cur[:]=[q[0],q[1]+1.,1.,0.,1.]
    PWP=2.35;C5=4.30+PWP;EN=10.+PWP;PW=PWP/2;xb=np.r_[-4*C5-EN,np.arange(-4,1)*C5,EN];a0,a1=xb[0]-PW,xb[-1]+PW;YW=1.+7.10;YB=YW+.8;OF=[.5,0,0,0,0,0,.5];AW0,AW=AW,4.30
    arcade(-1.,0,xb,True,2.,rise=AH-(AH-AW/2),off=OF,brk=True);AW=AW0;box("brick",a0,a1,-.98,YB,CAP,COR-.05);run("stucco",a0-.02,a1+.02,-1.,0,ENT);box("brick",a0,a1,YW,YB,0,CAP)
    for x in(xb[0],xb[-1]):   # 앞으로 나온 끝 기둥 위에서 엔타블러처도 나온다(X)
        run("stucco",x-PW-.12,x+PW+.12,-1.5,0,ENT);box("brick",x-PW,x+PW,-1.48,-.9,CAP,COR-.05)
    for e,s in((a0,-1),(a1,1)):   # 옆면: 두께 0.9 m, 회랑 폭에 맞춘 아치(X)
        q0,q1=min(e,e-s*.9),max(e,e-s*.9);yc,r,zs=4.55,2.15,AH-2.15;t=np.linspace(np.pi,0,25);n=len(t);ay=yc+r*np.cos(t);az=zs+r*np.sin(t)
        for ya,yb in((1.,yc-r),(yc+r,YB)):
            box("brick",q0,q1,ya,yb,0,zs);box("stone",q0-.05,q1+.05,ya+.051 if ya==1. else ya-.05,yb+.05,0,.3)
            for o,h0,h1 in((.05,.36,.27),(.10,.27,.18),(.15,.18,.09),(.19,.09,0)):box("stucco",q0-o,q1+o,ya-o*(ya>1),yb+o*(yb<YB),zs-h0,zs-h1)
        for xx,o in((e,s),(e-s*.9,-s)):
            add("brick",[(xx,p_,h_) for p_,h_ in zip(ay,az)]+[(xx,p_,CAP) for p_ in ay],[((j,j+1,n+j+1,n+j) if o>0 else (j+1,j,n+j,n+j+1)) for j in range(n-1)])
            for ya,yb in((1.,yc-r),(yc+r,YB)):add("brick",[(xx,ya,zs),(xx,yb,zs),(xx,yb,CAP),(xx,ya,CAP)],[(0,1,2,3) if o>0 else (3,2,1,0)])
        add("brick",[(xx,p_,h_) for xx in(q0,q1) for p_,h_ in zip(ay,az)],[(j,j+1,n+j+1,n+j) for j in range(n-1)])
        v=[];uv=[]
        for rr,o in((r,-.05),(r,.04),(r+.59,.04),(r+.59,-.05)):v+=[(e+s*o,yc+rr*math.cos(p_),zs+rr*math.sin(p_)) for p_ in t];uv+=[((np.pi-p_)*(r+.3),rr-r) for p_ in t]
        add("stucco",v,[(k*n+j,k*n+j+1,(k+1)*n+j+1,(k+1)*n+j) for k in range(3) for j in range(n-1)],.5,uv)
        for o,z0_,z1_ in((.10,CAP,CAP+.8),(.06,CAP+.8,CAP+1.38),(.10,CAP+1.38,CAP+1.52),(.45,CAP+1.56,CAP+1.80),(.60,CAP+1.80,COR)):box("stucco",min(e,e+s*o),max(e,e+s*o),-1.4,YB+.1,z0_,z1_)
    # 기와지붕(X): 뒤가 높은 한쪽 물매. 너비 45 cm 암키와 줄과 수키와
    ye,yr=-1.75,YB+.3;ze,zr=COR+.13,COR+.13+(yr-ye)*.30;nx=int((a1-a0+1.2)/.45);ny=18;ty=(yr-ye)/ny;tl=(zr-ze)/ny;xa=a0-.6
    for i in range(nx):
        for j in range(ny):
            X=xa+i*.45+rng.normal(0,.008);Y=ye+j*ty;Z=ze+j*tl+rng.normal(0,.006);X2=X+.445
            add("roof",[(X,Y-.04,Z+.045),(X2,Y-.04,Z+.045),(X2,Y+ty,Z+tl),(X,Y+ty,Z+tl),(X,Y-.04,Z),(X2,Y-.04,Z)],[(0,1,2,3),(4,5,1,0)],.12)
            t=np.linspace(np.pi,0,6);v=[];cx=X+rng.normal(0,.01)
            for yy,zz,rr in((Y-.05,Z+.06,.095),(Y+ty,Z+tl+.02,.08)):v+=[(cx+rr*math.cos(p_),yy,zz+rr*math.sin(p_)) for p_ in t]
            add("roof",v,[(k,k+1,7+k,6+k) for k in range(5)]+[(5,4,3,2,1,0)],.75)
    for i in range(nx):   # 처마 끝 막새: 가까운 비교 건물(카스트렌세 경기장)에서 테라코타 막새 조각이 많이 나왔다(Middleton 1892 II) C, 크기와 모양은 X
        cx=xa+i*.45;v=[(cx+w_*.10,ye-.07-d_,ze+h_) for d_ in(0,-.05) for w_,h_ in((-1,.0),(1,.0),(1.15,.14),(.55,.27),(0,.31),(-.55,.27),(-1.15,.14))];add("roof",v,[tuple(range(7)),tuple(range(13,6,-1))]+[((k+1)%7,k,7+k,7+(k+1)%7) for k in range(7)])
    box("brick",a0,a1,YB-.5,YB+.2,COR-.1,zr-.05)
    for e,s in((a0,-1),(a1,1)):add("brick",[(e,-1.,COR-.05),(e,yr-.1,COR-.05),(e,yr-.1,zr-.06),(e,-1.,ze+.18)],[(0,1,2,3) if s>0 else (3,2,1,0)])
    pcur=list(cur)
    J={i_["id"]:i_["value"] for i_ in json.load(open(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/reference/dimensions.json"))["items"]};import plaza
    if os.environ.get("CIPPI","1")=="1":plaza.cippi(J["outer_major"]/2,BO,gz,J["pavement"],mats)   # 경계석과 쇠막대: 근거와 추정은 plaza.py 머리말
    if os.environ.get("SELCE","1")=="1":plaza.selce(J["outer_major"]/2,BO,gz,J["pavement"],mats["ground"])
    cur[:]=[O[0],O[1],cr,sr,1.];sc=bpy.context.scene
    for m in V:
        if not F[m]:continue
        me=bpy.data.meshes.new("titus_"+m);me.from_pydata(V[m],[],F[m]);me.materials.append(mats[m]);sc.collection.objects.link(bpy.data.objects.new(f"X_titus_{m}_est",me))
        # 벽을 따라 잰 좌표(m)를 UV로: 법선에 수직인 수평 방향과 높이
        nl=len(me.loops);vi=np.empty(nl,int);me.loops.foreach_get("vertex_index",vi);co=np.array(V[m])[vi];lt=np.array([len(f) for f in F[m]]);nr=np.empty(3*len(lt));me.polygons.foreach_get("normal",nr);nr=np.repeat(nr.reshape(-1,3),lt,0);tx,ty_=-nr[:,1],nr[:,0];l_=np.hypot(tx,ty_);flat=l_<.35;l_[flat]=1;tx=np.where(flat,1,tx/l_);ty_=np.where(flat,0,ty_/l_)
        sg=np.where(tx<-1e-6,-1,1);uu=(co[:,0]*tx+co[:,1]*ty_)*sg;vv_=np.where(flat,co[:,1],co[:,2]-gz);uv=np.c_[uu,vv_]
        for i,p_ in enumerate(U[m]):
            if p_ is not None:uv[i]=p_
        me.uv_layers.new(name="wall").data.foreach_set("uv",uv.ravel());me.attributes.new("tone","FLOAT","FACE").data.foreach_set("value",np.array(TN[m],float))
        if hasattr(me,"shade_smooth_by_angle"):me.shade_smooth_by_angle(angle=math.radians(35))
        else:me.shade_flat()
    rgw=np.random.default_rng(640)
    for k_,(a,b) in enumerate(RW):relief(f"X_titus_relief_est{k_}",a,b,TH,W2,mats["brick"],k_*64.,lambda z:yw,rgw,(0,0))
    for k_,q in enumerate(BT):relief(f"X_titus_butt_est{k_}",q-bw,q+bw,TH-.62,W2,mats["brick"],31.+k_*17.,lambda z:yw-WT*1.25+(WT*1.25-.45)*z/(TH-.6)+.012,rgw)
    # 옹벽 밑동에 쌓인 흙먼지와 풀(X)
    gr=np.random.default_rng(5);tuf=[tuft(f"X_wtuft{q}",mats[m_],gr,40,.30) for q,m_ in enumerate(("straw","leaf","straw"))]
    for u0,u1 in((-T-.5,x0+.5),(x1-.5,T)):
        us=np.arange(u0,u1,.25);wd=np.clip(gf1(gr.normal(size=len(us)),3)*2.6+.62,.10,2.2);ht=np.minimum(wd*.30,.42)*gr.uniform(.8,1.2,len(us));v=[];f=[]
        for u_,w_,h_ in zip(us,wd,ht):
            near=[q for q in(-T+bw,-T+bw+SPB,T-bw,T-bw-SPB) if abs(u_-q)<bw+.12];yy=yw-(WT*1.25 if near and BU else 0);v+=[(u_,yy+.05,h_),(u_,yy-w_*.35,h_*.55),(u_,yy-w_,0.)]
        n=len(us);f=[(3*i+k,3*i+k+1,3*i+k+4,3*i+k+3) for i in range(n-1) for k in range(2)];me=bpy.data.meshes.new("dust");me.from_pydata([W2(*q) for q in v],[],f);me.materials.append(mats["dust"]);me.shade_smooth();sc.collection.objects.link(bpy.data.objects.new("X_dust_est",me))
        dens=np.clip(gf1(gr.normal(size=n),6)*2.2+.25,0,1.2)+.02
        for i in gr.choice(n,int(n*2.0),p=dens/dens.sum()):
            u_,y_,z_=v[3*int(i)+1];o=bpy.data.objects.new("X_wveg_est",tuf[gr.integers(3)]);o.location=W2(u_+gr.uniform(-.12,.12),y_+gr.uniform(-.15,.2),z_-.02);k_=.6*(3.0/.6)**(gr.random()**1.7);o.scale=(k_,)*3;o.rotation_euler=(0,0,gr.uniform(0,6.28));sc.collection.objects.link(o)
    hill(gz,mats,dict(cr=cr,sr=sr,T=T,yw=yw,x1=x1),dict(cur=pcur,a0=a0,a1=a1,yb=YB))
def relief(name,u0,u1,z1,W2,mat,ou,fy,g,ends=(1,1)):
    """벽돌 벽면의 실제 형상(모두 X): 칸 = 반 벽돌 x 두 켜. 완만한 배부름(1~3 cm), far_mats.brickmap의 보수 자리가 1~2.6 cm 들고 남(계단꼴 턱), 비계 구멍을 실제로 팜.
    ou: 지도에서의 가로 자리, fy(z): 벽면의 y"""
    import far_mats as fm
    from scipy.ndimage import gaussian_filter as gf
    B=fm.brickmap();cw,ch=fm.MC,2*fm.ROW;nx=max(1,int(round((u1-u0)/cw)));nz=int(round(z1/ch));X=np.linspace(u0,u1,nx+1);Z=np.linspace(0,z1,nz+1);sh=(nz+1,nx+1);fl=lambda q:(lambda a:a/(a.std()+1e-9))(gf(g.normal(size=sh),q/cw,mode="reflect"))
    k=min(1.,(u1-u0)/6);rel=np.clip(fl(2.4)*.0095*k+fl(.8)*.0045+fl(.22)*.0016,-.03,.03);crv=gf(rel,1.)-gf(rel,5.);crv=np.clip(crv/(crv.std()*2.2+1e-9),-1,1)
    rr=(np.clip(((Z[:-1]+ch/2)/ch).astype(int)*2,0,fm.MR-1))%fm.MR;cx=(((X[:-1]+cw/2-u0+ou)/cw).astype(int))%B["tone"].shape[1];pick=lambda n:B[n][np.ix_(rr,cx)];off,pid,ho=pick("off"),pick("pid"),pick("hole");d=np.where(ho>0,-ho,np.where(ho<0,-.018,off));key=np.where(ho!=0,1000+np.arange(ho.size).reshape(ho.shape),pid)
    i,j=np.mgrid[0:nz,0:nx];w=nx+1;co=np.stack([i*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j],-1).reshape(-1,4);kk=np.repeat(key.ravel()[:,None],4,1);dd=np.repeat(d.ravel()[:,None],4,1);un,ix,inv=np.unique(co.ravel()*200000+kk.ravel(),return_index=True,return_inverse=True);ci=co.ravel()[ix];dv=dd.ravel()[ix]
    XX,ZZ=np.meshgrid(X,Z);xf,zf,rf,cf=XX.ravel(),ZZ.ravel(),rel.ravel(),crv.ravel();V=[W2(xf[c],fy(zf[c])-.036-rf[c]-e,zf[c]) for c,e in zip(ci,dv)];UV=[(xf[c]-u0+ou,zf[c]) for c in ci];C=[-1. if e<-.04 else cf[c] for c,e in zip(ci,dv)];q=inv.reshape(nz,nx,4);F=q.reshape(-1,4).tolist()
    for a,b,e0,e1 in((q[:,:-1],q[:,1:],(1,2),(0,3)),(q[:-1],q[1:],(3,2),(0,1))):       # 높이가 다른 칸 사이의 턱
        m=(key[:,:-1]!=key[:,1:]) if a is not q and a.shape[1]!=nx else (key[:-1]!=key[1:])
        for A_,B_ in zip(a[m],b[m]):F.append([A_[e0[0]],A_[e0[1]],B_[e1[1]],B_[e1[0]]] if e0==(3,2) else [A_[e0[0]],B_[e1[0]],B_[e1[1]],A_[e0[1]]])
    def skirt(line):
        for A_,b_ in line:
            n=len(V)
            for t in(A_,b_):c=ci[t];V.append(W2(xf[c],fy(zf[c])+.06,zf[c]));UV.append(UV[t]);C.append(0.)
            F.append([A_,b_,n+1,n])
    if ends[0]:skirt([(t[3],t[0]) for t in q[:,0]])
    if ends[1]:skirt([(t[1],t[2]) for t in q[:,-1]])
    me=bpy.data.meshes.new(name);me.from_pydata(V,[],[[int(t) for t in f_] for f_ in F]);me.materials.append(mat);me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(12));vi=np.empty(len(me.loops),int);me.loops.foreach_get("vertex_index",vi);me.uv_layers.new(name="wall").data.foreach_set("uv",np.array(UV)[vi].ravel());me.attributes.new("crv","FLOAT","POINT").data.foreach_set("value",np.array(C,np.float32));me.attributes.new("tone","FLOAT","FACE").data.foreach_set("value",np.full(len(F),g.uniform(.4,.6),np.float32));bpy.context.scene.collection.objects.link(bpy.data.objects.new(name,me));print("relief",name,len(F),"mm",round(rel.std()*1e3,1),"구멍칸",int((ho>0).sum()))
def gf1(a,s):
    from scipy.ndimage import gaussian_filter1d as g;return g(a,s,mode="nearest")*s**.5*1.4
def clump(name,mat,rng,blobs,n,sz,core=None):
    """잎 무리: 덩어리 겉껍질에 흩은 작은 잎다발 사각형"""
    v=[];f=[];w=np.array([b[3]**2 for b in blobs]);w/=w.sum()
    for b in rng.choice(len(blobs),n,p=w):
        x,y,z,r,fl=blobs[b];d=rng.normal(size=3);d/=np.linalg.norm(d);p=np.array([x,y,z])+d*r*[1,1,fl]*rng.uniform(.72,1.08)
        if p[2]<0:p[2]=rng.uniform(0,.15)
        a=np.cross(d+rng.normal(0,.7,3),[0,0,1.]);a/=np.linalg.norm(a)+1e-6;c=np.cross(a,d+rng.normal(0,.6,3));c/=np.linalg.norm(c)+1e-6;s=sz*rng.uniform(.6,1.4);k=len(v);v+=[p-a*s,p-c*s*.55,p+a*s,p+c*s*.55];f.append((k,k+1,k+2,k+3))
    if core:   # 줄기
        m=8;t=np.linspace(0,2*np.pi,m,endpoint=False);k=len(v);h=core[1]
        for j,(z,r) in enumerate(((0,core[0]*1.3),(h*.5,core[0]),(h,core[0]*.6))):
            v+=[(r*math.cos(q)+.1*j*math.sin(j),r*math.sin(q),z) for q in t]
        f+=[(k+j*m+i,k+j*m+(i+1)%m,k+(j+1)*m+(i+1)%m,k+(j+1)*m+i) for j in range(2) for i in range(m)]
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,q)) for q in v],[],f);me.materials.append(mat);return me
def tuft(name,mat,rng,n=46,h=.34):
    v=[];f=[]
    for _ in range(n):
        x,y=rng.normal(0,.17,2);a=rng.uniform(0,6.28);l=h*rng.uniform(.5,1.4);b=rng.uniform(.1,.55)*l;w=.012;dx,dy=math.cos(a),math.sin(a);k=len(v);v+=[(x-dy*w,y+dx*w,-.03),(x+dy*w,y-dx*w,-.03),(x+dx*b*.4+dy*w,y+dy*b*.4-dx*w,l*.65),(x+dx*b*.4-dy*w,y+dy*b*.4+dx*w,l*.65),(x+dx*b,y+dy*b,l)];f+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]
    me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.materials.append(mat);return me
def hill(gz,mats,tr,pt):
    """오피우스 비탈. 발치는 지도(C), 높이와 모양은 X"""
    from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc
    sc=bpy.context.scene;rg=np.random.default_rng(8);b=np.array([mp(*q) for q in FOOT]);gx=np.r_[np.linspace(b[0,0],-75,70),np.linspace(-74.6,175,700),np.linspace(177,b[-1,0],50)];gd=np.r_[np.linspace(-1.5,44,120),np.geomspace(45,420,34)]
    n1=lambda s:(lambda a:a/a.std())(gf(rg.normal(size=4000),s,mode="wrap"));at1=lambda a,x:np.interp((x+400)*3,np.arange(4000),a)
    f0=np.interp(gx,b[:,0],b[:,1])+at1(n1(25),gx)*1.1+at1(n1(7),gx)*.45
    p=pt['cur'];f0=np.where((gx>p[0]+pt['a0']-14)&(gx<p[0]+pt['a1']+3),np.minimum(f0,p[1]+pt['yb']-1.),f0);f0=gf(f0,2.5)   # 뒷벽은 오피우스 비탈에 있었다(1895년 보고)
    run=23+at1(n1(70),gx)*5;top=TH-1.5+at1(n1(90),gx)*1.5
    N2=(1400,900);fl=lambda s:(lambda a:a/a.std())(gf(rg.normal(size=N2),s,mode="wrap"));A,B_,C,E=fl(26),fl(9),fl(3.2),fl(1.3);gul=np.abs(fl(16))   # 덩어리, 둔덕, 잔굴곡, 골
    X,D=np.meshgrid(gx,gd,indexing="ij");Y=f0[:,None]+D;ix=((X+300)*2)%N2[0];iy=((Y+200)*2)%N2[1];S=lambda a:mc(a,[ix,iy],order=1,mode="wrap")
    s=np.clip(D/np.maximum(run[:,None],12),0,1);s=.55*s**.85+.45*smooth(s,0,1);H=s*top[:,None]+np.maximum(D-24,0)*(.045+.004*S(A));am=np.clip(D/7,0,1)*(1-.8*smooth(D,48,110));g_=np.exp(-S(gul)*3.2);H+=am*(S(A)*1.15+S(B_)*.42+S(C)*.20+S(E)*.09)-am*g_*1.0
    # 오솔길(X): 비탈을 비스듬히 오르는 두 줄
    path=np.zeros_like(X)
    for px0,sl,am_,fr in((-42,.42,3.,.11),(34,-.33,2.6,.13),(120,.38,3.,.1)):
        dc=2+(X-px0)*sl+am_*np.sin((X-px0)*fr*2)*np.clip((X-px0)*np.sign(sl)/10,0,1);on=((X-px0)*np.sign(sl)>-4)&(dc<60);w_=np.exp(-((D-dc)/.95)**2)*on;path=np.maximum(path,w_)
    H-=path*.22;Z=gz-.3+H
    # 욕장 동쪽: 지도의 빗금은 옹벽 앞까지 이어짐. 옹벽 앞에서는 낮은 흙더미(높이 X)
    cr,sr,T,yw=tr["cr"],tr["sr"],tr["T"],tr["yw"];u=(X-O[0])*cr+(Y-O[1])*sr;w=-(X-O[0])*sr+(Y-O[1])*cr
    c1=(u>-T-3)&(u<tr["x1"]+3)&(w<yw+3);c2=(u>=tr["x1"]+3)&(u<T+3)&(w<yw+3);Z=np.where(c1,np.minimum(Z,gz-.4),Z);Z=np.where(c2,np.minimum(Z,gz-.3+(Z-gz+.3)*.30),Z);
    # 옹벽 옆: 수직으로 끊기던 흙을 자연스러운 비탈로(발치에서 멀어질수록 높아짐, X). 드러난 옆면은 벽돌 옆벽이 받는다
    dl=np.hypot(np.maximum(-(u+T+3),0),np.maximum(w-yw-3,0));dr_=np.hypot(np.maximum(u-T-3,0),np.maximum(w-yw-3,0));H_=Z-gz+.3;wb_=1+.12*S(B_)+.05*S(C)
    Z=np.where((u<-T)&(dl>0),np.minimum(Z,gz-.35+.60*wb_*dl),Z);Z=np.where((u>T)&(dr_>0),np.minimum(Z,gz-.3+np.maximum(H_*.30,.60*wb_*dr_)),Z);c4=(abs(u)<T+1)&(w>=yw+1)&(w<yw+107);Z=np.where(c4,np.minimum(Z,gz+TH-2),Z)
    p=pt["cur"];ub=(X-p[0])*p[2]+(Y-p[1])*p[3];wb=-(X-p[0])*p[3]+(Y-p[1])*p[2];c3=(ub>pt["a0"]-1)&(ub<pt["a1"]+1)&(wb<pt["yb"]+.6);Z=np.where(c3,np.minimum(Z,gz-.4),Z)
    bad=c1|c3|c4;n=len(gd);m=len(gx);vv=np.c_[X.ravel(),Y.ravel(),Z.ravel()];i,j=np.meshgrid(np.arange(m-1),np.arange(n-1),indexing="ij");k=(i*n+j).ravel();ff=np.c_[k,k+n,k+n+1,k+1]
    me=bpy.data.meshes.new("oppius");me.from_pydata(vv.tolist(),[],ff.tolist());me.materials.append(mats["slope"]);me.shade_smooth()
    me.attributes.new("path","FLOAT","POINT").data.foreach_set("value",path.ravel());me.attributes.new("wet","FLOAT","POINT").data.foreach_set("value",(g_*.8+np.clip(S(A),-1,1)*.25).ravel());sc.collection.objects.link(bpy.data.objects.new("X_oppius_est",me))
    # 관목, 작은 나무, 풀포기(X): 골과 둔덕을 따라 무리짓는다
    L=mats["leaf"];P=[]
    for q in range(5):P.append(clump(f"X_shrub{q}",L,rg,[(rg.normal(0,.45),rg.normal(0,.45),rg.uniform(.25,.75),rg.uniform(.35,.75),.8) for _ in range(7)],2600,.075))
    TRE=[]
    for q in range(4):
        h=rg.uniform(3.4,5.6);bl=[(rg.normal(0,h*.20),rg.normal(0,h*.20),h*rg.uniform(.26,.80),h*rg.uniform(.13,.22),.85) for _ in range(22)];TRE.append(clump(f"X_tree{q}",L,rg,bl,15000,.10,(h*.03,h*.62)))
    TU=[tuft(f"X_tuft{q}",mats["straw"],rg) for q in range(4)]
    ok=(~bad)&(D>1.)&(D<75)&(path<.25);dn=np.clip(.5+.55*S(B_)+.45*g_+.35*S(A),0,1.6)**3*ok;gxs=np.gradient(gx)[:,None]*np.gradient(gd)[None,:]
    def put(ms,cnt,w,s0,s1,sink):
        w=(w*gxs*(X>-125)*(X<175)).ravel();w/=w.sum()
        for t in rg.choice(len(w),cnt,p=w):
            o=bpy.data.objects.new("X_veg_est",ms[rg.integers(len(ms))]);r=rg.uniform(0,6.28);k_=s0*(s1/s0)**(rg.random()**1.6);x,y,z=vv[t];o.location=(x+rg.uniform(-.15,.15),y+rg.uniform(-.15,.15),z-sink*k_);o.scale=(k_*rg.uniform(.85,1.2),k_*rg.uniform(.85,1.2),k_*rg.uniform(.8,1.15));o.rotation_euler=(rg.normal(0,.07),rg.normal(0,.07),r);sc.collection.objects.link(o)
    put(P,1500,dn+.03*ok,.4,2.4,.15);put(TRE,30,dn**1.5*(D>5)*(D<30),.5,1.0,.35);put(TU,13000,ok*(1.3-np.clip(dn,0,1)),.8,2.2,0)
if __name__=="__main__":
    for n,q in dict(회랑=(1241.5,280),거상=(156,286),메타수단스=(38,687),둘째회랑=(1240,185)).items():print(n,[round(v,1) for v in mp(*q)],round(math.hypot(*mp(*q)),1))
