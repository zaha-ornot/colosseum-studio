"""전체뷰의 아레나 모래 재질. assemble_full.py가 바닥에 입히고, render_looktest.py는 keep 표시가 있는 재질을 바꾸지 않는다.
색은 룩 테스트(build_arena.py)의 모래와 같은 값이다. 가까이서 찍는 장면은 build_arena.py를 쓴다. 여기는 형상 없이 색과 요철만 준다.
근거: 바닥이 모래였다는 것과 문이 장축 양 끝에 있다는 것(치수표 arena_gates의 S18, S1)뿐이다.
X(연출): 다져진 길의 자리와 폭, 얼룩, 물 뿌린 자국, 갈퀴 줄의 폭과 방향, 모든 세기"""
import bpy,math
from far_mats import nodes,N,M,mix,rp,nz
def floor(a,b,name="arena_sand"):
    """a, b: 바닥의 반 장축과 반 단축(m)"""
    m=bpy.data.materials.new(name);T=nodes(m);L=T.links.new;m["keep"]=1;P=N(T,"NewGeometry").outputs["Position"];s=N(T,"SeparateXYZ");L(P,s.inputs[0]);x,y=s.outputs[0],s.outputs[1]
    dv=N(T,"VectorMath",operation="DIVIDE");dv.inputs[1].default_value=(a,b,1e9);L(P,dv.inputs[0]);ln=N(T,"VectorMath",operation="LENGTH");L(dv.outputs[0],ln.inputs[0]);k=ln.outputs["Value"];wd=M(T,"MULTIPLY",M(T,"SUBTRACT",1.,k),(a+b)/2)      # 벽에서 떨어진 거리(어림)
    col=mix(T,"MIX",rp(T,M(T,"ADD",M(T,"MULTIPLY",nz(T,.9,8,None,None,.66),.55),M(T,"MULTIPLY",nz(T,9.,6,None,None,.7),.45)),.34,.66),(.415,.318,.213,1),(.570,.447,.307,1))
    big=rp(T,nz(T,.055,5,None,None,.58),.36,.64);col=mix(T,"MULTIPLY",1.,col,mix(T,"MIX",big,(.89,.875,.85,1),(1.05,1.05,1.045,1)))
    # 갈퀴를 끈 줄: 벽과 나란한 폭 1.3 m. 가운데로 갈수록 흐려진다
    lane=rp(T,M(T,"SINE",M(T,"MULTIPLY",M(T,"ADD",wd,M(T,"MULTIPLY",nz(T,.13,3),3.2)),2*math.pi/2.6)),-.45,.45);keep=M(T,"MULTIPLY",rp(T,wd,17.,6.),rp(T,nz(T,.16,5,None,None,.6),.36,.60));col=mix(T,"MULTIPLY",M(T,"MULTIPLY",lane,keep),col,(.90,.888,.87,1))
    # 다닌 길: 두 문을 잇는 길 하나, 가운데를 비켜 도는 길 둘, 벽을 따라 도는 길, 드문 오솔길
    wob=M(T,"MULTIPLY",M(T,"SUBTRACT",nz(T,.075,4,None,None,.55),.5),13.);yy=M(T,"ADD",y,wob);br=M(T,"SUBTRACT",1.,M(T,"POWER",M(T,"DIVIDE",x,a),2.));ed=M(T,"MULTIPLY",M(T,"SUBTRACT",nz(T,.8,6,None,None,.68),.5),2.6);W=None
    for off,hw,k_ in((0.,1.5,1.),(.42*b,1.1,.75),(-.50*b,1.0,.65)):
        d=M(T,"ADD",M(T,"ABSOLUTE",M(T,"SUBTRACT",yy,M(T,"MULTIPLY",br,off))),ed);w=M(T,"MULTIPLY",rp(T,d,hw+1.,hw-.7),k_);W=w if W is None else M(T,"MAXIMUM",W,w)
    d=M(T,"ADD",M(T,"ABSOLUTE",M(T,"SUBTRACT",M(T,"ADD",wd,M(T,"MULTIPLY",wob,.16)),2.3)),ed);W=M(T,"MAXIMUM",W,M(T,"MULTIPLY",rp(T,d,1.7,.2),.62));tr=rp(T,M(T,"ABSOLUTE",M(T,"SUBTRACT",nz(T,.05,3,None,None,.45),.52)),.020,.005);W=M(T,"MAXIMUM",W,M(T,"MULTIPLY",tr,.45))
    W=M(T,"MULTIPLY",W,rp(T,nz(T,1.6,7,None,None,.70),.20,.56));col=mix(T,"MULTIPLY",W,col,(.80,.775,.735,1))
    # 뒤집힌 자리와 물 뿌려 다진 자국
    tu=M(T,"MULTIPLY",rp(T,nz(T,.21,7,None,None,.64),.53,.66),rp(T,nz(T,1.3,7,None,None,.70),.34,.58));col=mix(T,"MULTIPLY",M(T,"MULTIPLY",tu,.75),col,(.80,.765,.71,1))
    dr=rp(T,nz(T,.34,7,None,None,.66),.55,.68);col=mix(T,"MIX",M(T,"MULTIPLY",dr,.30),col,(.60,.485,.345,1));col=mix(T,"MULTIPLY",rp(T,wd,1.0,.1),col,(.86,.84,.80,1))      # 벽 밑
    # 요철: 갈퀴 골(간격 0.10 m)은 멀면 화소보다 작으므로 지운다
    cd=N(T,"CameraData").outputs["View Distance"];nr=rp(T,cd,55.,22.);rk=M(T,"MULTIPLY",M(T,"MULTIPLY",M(T,"SINE",M(T,"MULTIPLY",M(T,"ADD",wd,M(T,"MULTIPLY",nz(T,.5,3),.6)),2*math.pi/.10)),.0022),M(T,"MULTIPLY",M(T,"MULTIPLY",keep,nr),M(T,"SUBTRACT",1.,W)))
    h=M(T,"ADD",M(T,"ADD",M(T,"MULTIPLY",nz(T,2.4,9,None,None,.70),M(T,"MULTIPLY_ADD",W,.055,.030)),M(T,"MULTIPLY",nz(T,.35,3),.12)),M(T,"ADD",rk,M(T,"MULTIPLY",nz(T,60.,3,None,None,.7),.0015)))
    bs=N(T,"BsdfPrincipled");bs.inputs["Roughness"].default_value=.95;bs.inputs["Specular IOR Level"].default_value=.15;L(col,bs.inputs["Base Color"]);bp=N(T,"Bump");bp.inputs["Distance"].default_value=1.;L(h,bp.inputs["Height"]);L(bp.outputs[0],bs.inputs["Normal"]);o=N(T,"OutputMaterial");L(bs.outputs[0],o.inputs[0]);return m
