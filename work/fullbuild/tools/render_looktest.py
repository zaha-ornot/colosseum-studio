"""python3 tools/render_looktest.py <카메라> <폭> <샘플> [clay] -> build/lt_<카메라>.png"""
import bpy,sys,math,os
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=sys.argv[1:];n=A[0];W=int(A[1]);S=int(A[2]);clay="clay" in A;AGE=float(os.environ.get("AGE","1"));G_=min(1.,.45+.275*(AGE-1))
bpy.ops.wm.open_mainfile(filepath=R+"/build/"+os.environ.get("BLEND","looktest")+".blend");sc=bpy.context.scene
# (둘레 위치 u[m], 벽에서 바깥으로 거리, 높이), 바라보는 점, 렌즈, 가로세로비
import json,numpy as np
J=json.load(open(R+"/reference/dimensions.json"));V={i["id"]:i["value"] for i in J["items"]};AO,BO=V["outer_major"]/2,V["outer_minor"]/2
t=np.linspace(0,2*np.pi,40001);xy=np.c_[AO*np.cos(t),BO*np.sin(t)];s=np.r_[0,np.cumsum(np.hypot(*np.diff(xy,axis=0).T))];PER=s[-1]
def P(u,o,z):a=np.interp(u%PER,s,t);return Vector(((AO+o)*math.cos(a),(BO+o)*math.sin(a),z))
B=PER/80
CAM={"ordini":(P(3.75*B,21,3.4),P(6.9*B,0,17.6),62,1.22),"cap":(P(5.25*B,4.6,30.4),P(5.5*B,0,31.3),58,1.4),"front":(P(5.5*B,64,19),P(5.5*B,0,24.6),38,.66),"base":(P(4.75*B,6.5,1.6),P(5.9*B,0,2.6),28,1.5),"_f":(P(5.5*B,62,20),P(5.5*B,0,24.5),40,.62),
"arch2":(P(5.5*B,17,14),P(5.5*B,0,16.5),30,1.2),
"cap3":(P(5.3*B,9,30),P(6*B,0,32),45,1.2),"cap2":(P(5.6*B,7,19),P(6*B,0,20.6),50,1.2),"cap4":(P(5.4*B,11,44),P(6*B,0,45.6),45,1.2),
"hero":(P(4.6*B,15,1.65),P(9.2*B,0,13.5),24,1.0),
}
if os.environ.get("CAM"):exec(os.environ["CAM"])
p,q,f,ar=CAM[n];c=bpy.data.cameras.new("c");c.lens=f;c.clip_end=3000;o=bpy.data.objects.new("c",c);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(q-p).to_track_quat("-Z","Y").to_euler();sc.camera=o
def nodes(m):
    m.use_nodes=True;T=m.node_tree;T.nodes.clear();return T
def N(T,k,**kw):
    x=T.nodes.new("ShaderNode"+k)
    for a,b in kw.items():
        if a.startswith("i_"):x.inputs[a[2:].replace("_"," ")].default_value=b
        else:setattr(x,a,b)
    return x
def math_(T,op,a,b=None,c=None,clamp=False):
    m=T.nodes.new("ShaderNodeMath");m.operation=op;m.use_clamp=clamp
    for i,x in enumerate((a,b,c)):
        if x is None:continue
        if isinstance(x,(int,float)):m.inputs[i].default_value=x
        else:T.links.new(x,m.inputs[i])
    return m.outputs[0]
def mix(T,mode,f,a,b):
    m=T.nodes.new("ShaderNodeMix");m.data_type="RGBA";m.blend_type=mode;m.clamp_result=False
    for i,x in((0,f),(6,a),(7,b)):
        if isinstance(x,(int,float,tuple)):m.inputs[i].default_value=x
        else:T.links.new(x,m.inputs[i])
    return m.outputs[2]
VARY=float(os.environ.get("VARY","0"))   # 0이면 끔(룩 테스트와 같은 노드). 전경용: 칸과 층마다 때와 물자국의 양이 다르다. 1이 권하는 세기
def vary(T,fl,ramp,noise):
    """칸, 층마다의 때 양 세 가지: 물자국(1을 가운데로 0.3~2.2배), 바탕 때(칸마다 0~1), 밝기(칸마다 ±6%). 정도와 자리는 모두 X(연출).
    칸 경계 앞뒤 1.2 m에서 옆 칸 값으로 부드럽게 바뀌어 기둥에 세로줄이 서지 않는다. 층은 코니스 윗면에서 나뉜다"""
    L=T.links.new;sx=N(T,"SeparateXYZ");L(fl,sx.inputs[0]);w=np.ones(80)*(PER-4*(V["entrance_w"]-V["arch_w"]))/80;w[::20]+=V["entrance_w"]-V["arch_w"];e0=w[0]/2;bw=w[1];dw=w[0]-bw
    u=math_(T,"FLOORED_MODULO",math_(T,"ADD",sx.outputs[0],e0),PER);qr=math_(T,"FLOOR",math_(T,"DIVIDE",u,PER/4));r_=math_(T,"SUBTRACT",math_(T,"SUBTRACT",u,math_(T,"MULTIPLY",qr,PER/4)),dw);k=math_(T,"ADD",math_(T,"MULTIPLY",qr,20.),math_(T,"MAXIMUM",0.,math_(T,"FLOOR",math_(T,"DIVIDE",r_,bw))));x_=math_(T,"MAXIMUM",0.,math_(T,"DIVIDE",r_,bw));fr=math_(T,"SUBTRACT",x_,math_(T,"FLOOR",x_));rt=math_(T,"GREATER_THAN",fr,.5);ds=math_(T,"SUBTRACT",.5,math_(T,"ABSOLUTE",math_(T,"SUBTRACT",fr,.5)));hf=math_(T,"MULTIPLY_ADD",ramp(ds,0.,1.2/bw),-.5,.5);k2=math_(T,"FLOORED_MODULO",math_(T,"ADD",k,math_(T,"MULTIPLY_ADD",rt,2.,-1.)),80.)
    z=sx.outputs[2];Zs=V["storey_levels"];f=math_(T,"ADD",math_(T,"ADD",math_(T,"GREATER_THAN",z,Zs["cor1"]),math_(T,"GREATER_THAN",z,Zs["cor2"])),math_(T,"GREATER_THAN",z,Zs["cor3"]))
    def rnd(a,b,c):
        o_=[]
        for q in(k,k2):x=N(T,"TexWhiteNoise",noise_dimensions="1D");L(math_(T,"ADD",math_(T,"MULTIPLY_ADD",q,a,c),math_(T,"MULTIPLY",f,b)),x.inputs["W"]);o_.append(x.outputs["Value"])
        return math_(T,"ADD",o_[0],math_(T,"MULTIPLY",hf,math_(T,"SUBTRACT",o_[1],o_[0])))
    side=ramp(noise(.020,fl,2,.5,(1,1,.4)),.40,.60)   # 30~50 m 크기로 천천히 바뀌는 때: 비바람을 더 맞는 쪽
    s1=math_(T,"POWER",rnd(1.37,17.3,.7),1.6);fk=math_(T,"MULTIPLY_ADD",f,-.12,1.12)
    streak=math_(T,"MULTIPLY",math_(T,"ADD",math_(T,"MULTIPLY",s1,1.5),math_(T,"MULTIPLY_ADD",side,.55,.15)),fk)
    return streak,math_(T,"MULTIPLY",rnd(2.11,9.7,4.2),math_(T,"MULTIPLY_ADD",side,.75,.25)),math_(T,"MULTIPLY_ADD",rnd(.73,5.9,8.8),.13,.93),z
def travertine(m,floor=False):
    g0=max(0,G_-.45)/.55;T=nodes(m);L=T.links.new;fl=N(T,"Attribute",attribute_name="flat").outputs["Vector"];sid=N(T,"Attribute",attribute_name="sid").outputs["Fac"]
    wn=N(T,"TexWhiteNoise",noise_dimensions="1D");L(sid,wn.inputs["W"]);rnd=wn.outputs["Color"];sp=N(T,"SeparateColor");L(rnd,sp.inputs[0]);r1,r2,r3=sp.outputs
    of=N(T,"VectorMath",operation="SCALE");L(rnd,of.inputs[0]);of.inputs["Scale"].default_value=9
    sw=fl
    ad=N(T,"VectorMath",operation="ADD");L(sw,ad.inputs[0]);L(of.outputs[0],ad.inputs[1]);co=ad.outputs[0]
    def img(f,sc_,cs="sRGB"):
        i=N(T,"TexImage",projection="BOX",projection_blend=.25);i.image=bpy.data.images.load(f"{R}/assets/travertine/{f}.jpg",check_existing=True);i.image.colorspace_settings.name=cs
        mp=N(T,"Mapping");mp.inputs["Scale"].default_value=(sc_,)*3;L(co,mp.inputs[0]);L(mp.outputs[0],i.inputs[0]);return i.outputs[0]
    a=img("t009",.62);b=img("t004",.45)
    col=mix(T,"MIX",math_(T,"MULTIPLY",r1,.35),a,b);col=mix(T,"MIX",math_(T,"MULTIPLY_ADD",r3,.25,.30) if floor else math_(T,"MULTIPLY_ADD",r3,.22,.56),col,(.62,.53,.41,1))
    def noise(scale,vec=co,det=6,rough=.6,st=(1,1,1)):
        mp=N(T,"Mapping");mp.inputs["Scale"].default_value=st;L(vec,mp.inputs[0]);x=N(T,"TexNoise",i_Scale=scale,i_Detail=det,i_Roughness=rough);L(mp.outputs[0],x.inputs["Vector"]);return x.outputs["Fac"]
    def ramp(x,a,b):
        m_=N(T,"MapRange",interpolation_type="SMOOTHSTEP");m_.inputs["From Min"].default_value=a;m_.inputs["From Max"].default_value=b;L(x,m_.inputs["Value"]);return m_.outputs[0]
    # 돌마다 밝기와 색온도 차이
    hv=N(T,"HueSaturation");L(col,hv.inputs["Color"]);L(math_(T,"MULTIPLY_ADD",r2,.15+.20*g0,.855-.10*g0),hv.inputs["Value"]);L(math_(T,"MULTIPLY_ADD",r1,.35,.62),hv.inputs["Saturation"]);col=hv.outputs[0]
    # 덩어리마다 회색, 흰색, 황색이 섞인다(트래버틴의 자연 편차, 정도는 추정)
    w2=N(T,"TexWhiteNoise",noise_dimensions="1D");L(math_(T,"MULTIPLY_ADD",sid,1.713,3.1),w2.inputs["W"]);rp_=N(T,"ValToRGB");L(w2.outputs["Value"],rp_.inputs[0]);E_=rp_.color_ramp.elements;TT=((0,(.80,.83,.84)),(.22,(.93,.94,.93)),(.45,(1,1,1)),(.68,(1.03,1.0,.93)),(.86,(1.0,.92,.78)),(1,(.90,.80,.66)))
    while len(E_)<len(TT):E_.new(.5)
    for e_,(x_,c_) in zip(E_,TT):e_.position=x_;e_.color=(*c_,1)
    col=mix(T,"MULTIPLY",1. if floor else .70-.30*g0,col,rp_.outputs[0])
    if floor:w3=N(T,"TexWhiteNoise",noise_dimensions="1D");L(math_(T,"MULTIPLY_ADD",sid,2.31,7.7),w3.inputs["W"]);hs=N(T,"HueSaturation");L(col,hs.inputs["Color"]);L(math_(T,"MULTIPLY_ADD",w3.outputs["Value"],.34,.74),hs.inputs["Value"]);col=hs.outputs[0]
    # 넓은 얼룩, 물 자국(세로), 황토색 산화
    big=noise(.35,fl,5);col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",ramp(big,.40,.64),.32+.5*g0),col,(.72,.62,.50,1))
    st=noise(1.0,fl,7,.62,(2.6,2.6,.16));col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",ramp(st,.52,.75),.0 if floor else .22+.60*G_),col,(.50,.43,.35,1))
    fine=noise(9,co,5,.7);col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",ramp(fine,.45,.70),.20+.5*g0),col,(.60,.53,.45,1))
    gy=noise(.8,fl,6,.66);col=mix(T,"MIX",math_(T,"MULTIPLY",ramp(gy,.50,.70),(.42 if floor else .16)+.5*g0),col,(.25,.22,.18,1))
    rs=math_(T,"MULTIPLY",ramp(noise(1.5,fl,5,.6,(3.4,3.4,.12)),.56,.72),ramp(noise(.5,fl,3),.40,.60));col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",rs,.0 if floor else .55),col,(.72,.47,.28,1))
    if VARY and not floor:   # 전경: 칸과 층마다 다른 때
        sk,gr_,br,z_=vary(T,fl,ramp,noise);up_=N(T,"AmbientOcclusion",samples=2);up_.inputs["Distance"].default_value=2.2
        run_=math_(T,"MULTIPLY",ramp(noise(1.0,fl,7,.66,(1.5,1.5,.055)),.47,.66),math_(T,"MULTIPLY_ADD",ramp(up_.outputs["AO"],.98,.55),.65,.35));col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",math_(T,"MULTIPLY",run_,sk),.62*VARY,clamp=True),col,(.36,.31,.255,1))   # 코니스 밑으로 흘러내린 물자국
        cl=ramp(noise(.42,fl,7,.68,(1,1,.7)),.40,.62);col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",math_(T,"MULTIPLY",gr_,math_(T,"MULTIPLY_ADD",cl,.75,.25)),.62*VARY,clamp=True),col,(.56,.52,.46,1))   # 잿빛 바탕 때
        hb=N(T,"HueSaturation");L(col,hb.inputs["Color"]);L(math_(T,"MULTIPLY_ADD",math_(T,"SUBTRACT",br,1.),VARY,1.),hb.inputs["Value"]);col=hb.outputs[0]
    # 우묵한 곳의 때
    ao=N(T,"AmbientOcclusion",samples=2);ao.inputs["Distance"].default_value=.12;d=ramp(ao.outputs["AO"],.95,.35);col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",d,.45+.4*G_),col,(.40,.32,.25,1))
    a2=N(T,"AmbientOcclusion",samples=2);a2.inputs["Distance"].default_value=1.1;dd=math_(T,"MULTIPLY",ramp(a2.outputs["AO"],.95,.30),ramp(noise(1.3,fl,5,.65,(2.2,2.2,.22)),.36,.62));col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",dd,.25+.6*G_),col,(.33,.27,.21,1))
    if g0>.6 and not floor:
        bk=math_(T,"MULTIPLY",ramp(noise(.17,fl,4,.6,(1,1,.5)),.45,.57),ramp(noise(2.0,fl,7,.74,(1.6,1.6,.3)),.24,.50));up=ramp(a2.outputs["AO"],.98,.62);col=mix(T,"MIX",math_(T,"MAXIMUM",math_(T,"MULTIPLY",bk,math_(T,"MULTIPLY_ADD",up,.75,.10)),math_(T,"MULTIPLY",math_(T,"MULTIPLY",ramp(noise(.13,fl,3,.5,(1,1,.6)),.55,.62),ramp(noise(2.6,fl,7,.72,(1.5,1.5,.45)),.36,.54)),.62)),col,(.040,.034,.029,1))
    if g0>.6 and not floor:   # 비에 씻긴 회백색 면: 돌 하나가 아니라 여러 돌에 걸친 큰 덩어리(사진에서 본 모습, 정도는 추정)
        ws=math_(T,"MULTIPLY",ramp(noise(.23,fl,5,.62,(1,1,.75)),.49,.59),ramp(noise(1.9,fl,6,.7,(1.4,1.4,.4)),.28,.52));dk=ramp(noise(.15,fl,4,.6,(1,1,.55)),.50,.60);ws=math_(T,"MULTIPLY",ws,math_(T,"MULTIPLY_ADD",dk,-1.,1.));hw=N(T,"HueSaturation");L(col,hw.inputs["Color"]);hw.inputs["Saturation"].default_value=.55;hw.inputs["Value"].default_value=1.34;col=mix(T,"MIX",math_(T,"MULTIPLY",ws,.80),col,hw.outputs[0])
        cr=math_(T,"MULTIPLY",dk,ramp(noise(1.7,fl,8,.72,(1.5,1.5,.35)),.30,.56));col=mix(T,"MIX",math_(T,"MULTIPLY",cr,.82),col,(.060,.051,.042,1))   # 검은 때가 앉은 큰 덩어리
        gd=N(T,"NewGeometry");gz=N(T,"SeparateXYZ");L(gd.outputs["Normal"],gz.inputs[0]);un=math_(T,"MULTIPLY",ramp(math_(T,"MULTIPLY",gz.outputs[2],-1.),.35,.85),ramp(noise(.9,fl,5,.65),.25,.55));col=mix(T,"MIX",math_(T,"MULTIPLY",un,.70),col,(.060,.050,.040,1))   # 비를 맞지 않는 아랫면의 검은 때
    # 트래버틴 구멍: 층리를 따라 길쭉하다
    g2_=max(0,G_-.7)/.3;mask=math_(T,"MULTIPLY",ramp(noise(1.3,co,3,.55,(1,1,2)),.44,.66),ramp(noise(2.2,co,4,.6,(.45,.45,4)),.42,.62))
    v1=ramp(noise(10,co,6,.74,(1,1,2.6)),.60-.04*G_-.05*g2_,.65-.03*G_-.04*g2_);v2=ramp(noise(34,co,4,.66,(1,1,1.8)),.60-.06*g2_,.68-.05*g2_)
    v3=math_(T,"MULTIPLY",ramp(noise(26,co,2,.5,(1,1,1.3)),.70,.74),ramp(noise(1.1,co,2),.50,.62));hole=math_(T,"MAXIMUM",v3,math_(T,"MULTIPLY",math_(T,"MAXIMUM",v1,math_(T,"MULTIPLY",v2,.75)),math_(T,"MAXIMUM",mask,.0*g2_)))
    col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",hole,.55+.3*G_),col,(.30,.23,.17,1))
    g2=max(0,G_-.45)/.55;g2_=max(0,G_-.7)/.3;q2=1.06-.40*g2;tn=(q2*(1+.05*g2_),q2*(.965-.135*g2-.035*g2_),q2*(.90-.285*g2-.045*g2_),1);col=mix(T,"MULTIPLY",1.,col,tn)
    lum=N(T,"RGBToBW");L(a,lum.inputs[0])
    h=math_(T,"ADD",math_(T,"MULTIPLY",hole,-.012-.012*G_),math_(T,"MULTIPLY",noise(38,co,5,.72,(1,1,1.8)),.0028));h=math_(T,"ADD",h,math_(T,"MULTIPLY",noise(4,co,4,.62),.005+.010*max(0,G_-.45)));h=math_(T,"ADD",h,math_(T,"MULTIPLY",ramp(noise(6,co,5,.7,(1,1,2.2)),.35,.65),.0010))
    if floor:   # 포장판: 층을 자른 면이라 구멍이 둥글고 무리 지어 있다. 다닌 길은 매끈하고 밝으며, 구멍과 이음에는 흙먼지가 낀다
        clu=math_(T,"MULTIPLY",ramp(noise(1.6,co,4,.6),.34,.54),1.);walk=ramp(noise(.22,fl,4,.55),.42,.62)
        for sc_,rad,dp in((17.,.42,.015),(38.,.52,.009),(80.,.56,.004)):
            jt=N(T,"TexNoise",i_Scale=sc_*1.2,i_Detail=3.);L(co,jt.inputs["Vector"]);js=N(T,"VectorMath",operation="SCALE");L(jt.outputs["Color"],js.inputs[0]);js.inputs["Scale"].default_value=1.1/sc_;ja=N(T,"VectorMath",operation="ADD");L(co,ja.inputs[0]);L(js.outputs[0],ja.inputs[1])
            vo=N(T,"TexVoronoi",i_Scale=sc_);L(ja.outputs[0],vo.inputs["Vector"]);vc=N(T,"SeparateColor");L(vo.outputs["Color"],vc.inputs[0])
            pit=math_(T,"MULTIPLY",ramp(math_(T,"SUBTRACT",math_(T,"MULTIPLY",vc.outputs[0],rad),vo.outputs["Distance"]),.02,.12),clu);h=math_(T,"ADD",h,math_(T,"MULTIPLY",pit,-dp));col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",pit,.90),col,(.30,.23,.16,1))
        gr=noise(150,co,3,.7);col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",ramp(gr,.40,.64),.45),col,(.62,.55,.47,1));h=math_(T,"ADD",h,math_(T,"MULTIPLY",gr,.0012));h=math_(T,"ADD",h,math_(T,"MULTIPLY",noise(1.7,co,3,.5),.012))
        col=mix(T,"MIX",math_(T,"MULTIPLY",walk,.22),col,(.74,.68,.58,1));du=math_(T,"MULTIPLY",ramp(noise(.55,fl,7,.68),.46,.66),ramp(noise(7,fl,6,.75),.30,.62));col=mix(T,"MIX",math_(T,"MULTIPLY",du,.72),col,(.50,.39,.27,1))
        # 중간 거리에서 읽히는 15~40 cm 크기의 닳음, 때, 물 얼룩(크기와 세기는 추정). 구멍은 이 거리에서 한 화소보다 작다
        m1=ramp(noise(4.2,co,7,.74),.47,.60);m2=ramp(noise(2.3,fl,8,.76,(1,1.7,1)),.52,.60);m3=ramp(noise(9.,co,6,.78),.52,.64)
        col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",m1,.22),col,(.60,.52,.43,1));col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",m2,.28),col,(.55,.49,.42,1));col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",m3,.24),col,(.50,.42,.34,1))
        lt=ramp(noise(3.1,fl,7,.72,(1.5,1,1)),.55,.66);col=mix(T,"MIX",math_(T,"MULTIPLY",lt,.17),col,(.78,.72,.62,1));h=math_(T,"ADD",h,math_(T,"MULTIPLY",m1,-.004));h=math_(T,"ADD",h,math_(T,"MULTIPLY",m3,-.003))
        jd=ramp(ao.outputs["AO"],.99,.86);col=mix(T,"MIX",math_(T,"MULTIPLY",jd,.80),col,(.30,.23,.16,1))
    if g2_>0:   # 층을 따라 모인 진짜 구멍: 세포마다 크기가 다르고 깊다
        bed=math_(T,"MULTIPLY",ramp(noise(.8,co,4,.62,(.6,.6,2.8)),.30,.50),1.)
        for sc_,rad,dp in((17.,.42,.022),(44.,.50,.010)):
            jt=N(T,"TexNoise",i_Scale=sc_*1.3,i_Detail=3.);L(co,jt.inputs["Vector"]);js=N(T,"VectorMath",operation="SCALE");L(jt.outputs["Color"],js.inputs[0]);js.inputs["Scale"].default_value=.9/sc_;ja=N(T,"VectorMath",operation="ADD");L(co,ja.inputs[0]);L(js.outputs[0],ja.inputs[1])
            mp=N(T,"Mapping");mp.inputs["Scale"].default_value=(1,1,1.9);L(ja.outputs[0],mp.inputs[0]);vo=N(T,"TexVoronoi",i_Scale=sc_);L(mp.outputs[0],vo.inputs["Vector"]);vc=N(T,"SeparateColor");L(vo.outputs["Color"],vc.inputs[0])
            pit=math_(T,"MULTIPLY",ramp(math_(T,"SUBTRACT",math_(T,"MULTIPLY",vc.outputs[0],rad),vo.outputs["Distance"]),.0,.10),bed)
            h=math_(T,"ADD",h,math_(T,"MULTIPLY",pit,-dp));col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",pit,.75*g2_),col,(.28,.22,.17,1))
        h=math_(T,"ADD",h,math_(T,"MULTIPLY",noise(30,co,5,.75),.006))
    if g0>.6 and not floor and os.environ.get("SCAN","1")=="1":   # 파손면: 실제 바위 스캔(Poly Haven rock_08, CC0)의 층과 요철. 벽면, 옆면, 윗면에서 벗어난 비스듬한 면일수록 강하다
        gg_=N(T,"NewGeometry");tn_=gg_.outputs["True Normal"];dv_=N(T,"VectorMath",operation="DIVIDE");L(gg_.outputs["Position"],dv_.inputs[0]);dv_.inputs[1].default_value=(AO**2/1e3,BO**2/1e3,1e9);nr_=N(T,"VectorMath",operation="NORMALIZE");L(dv_.outputs[0],nr_.inputs[0])
        tt_=N(T,"VectorMath",operation="CROSS_PRODUCT");L(nr_.outputs[0],tt_.inputs[0]);tt_.inputs[1].default_value=(0,0,1);mxx=None
        for vec in(nr_.outputs[0],tt_.outputs[0],None):
            dt_=N(T,"VectorMath",operation="DOT_PRODUCT");L(tn_,dt_.inputs[0])
            if vec is None:dt_.inputs[1].default_value=(0,0,1)
            else:L(vec,dt_.inputs[1])
            v_=math_(T,"ABSOLUTE",dt_.outputs["Value"]);mxx=v_ if mxx is None else math_(T,"MAXIMUM",mxx,v_)
        frc=ramp(mxx,.985,.90)
        def rk(f,sc_):
            i=N(T,"TexImage",projection="BOX",projection_blend=.3);i.image=bpy.data.images.load(f"{R}/assets/rock/{f}_2k.jpg",check_existing=True);i.image.colorspace_settings.name="Non-Color";mp=N(T,"Mapping");mp.inputs["Scale"].default_value=(sc_,)*3;L(co,mp.inputs[0]);L(mp.outputs[0],i.inputs[0]);w_=N(T,"RGBToBW");L(i.outputs[0],w_.inputs[0]);return w_.outputs[0]
        d1,d2,l1=rk("rock_08_disp",.9),rk("rock_08_disp",2.7),rk("rock_08_diff",.9);am=math_(T,"MULTIPLY_ADD",frc,.80,.20)
        h=math_(T,"ADD",h,math_(T,"MULTIPLY",am,math_(T,"ADD",math_(T,"MULTIPLY",d1,.075),math_(T,"ADD",math_(T,"MULTIPLY",d2,.028),math_(T,"MULTIPLY",l1,.012)))))
        col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",am,ramp(l1,.42,.20)),col,(.45,.38,.31,1))
        if os.environ.get("DISP","0")=="1":m["disp"]=1;DH=math_(T,"MULTIPLY",am,math_(T,"ADD",math_(T,"MULTIPLY",math_(T,"SUBTRACT",d1,.5),.085),math_(T,"MULTIPLY",math_(T,"SUBTRACT",d2,.5),.034)))
    bv=N(T,"Bevel",samples=2);bv.inputs["Radius"].default_value=.006
    bp=N(T,"Bump");bp.inputs["Strength"].default_value=.9;bp.inputs["Distance"].default_value=1.0;L(h,bp.inputs["Height"]);L(bv.outputs[0],bp.inputs["Normal"])
    if floor:col=mix(T,"MULTIPLY",1.,col,(.74,.70,.65,1))
    bs=N(T,"BsdfPrincipled");bs.inputs["Roughness"].default_value=.82;bs.inputs["Specular IOR Level"].default_value=.3;L(col,bs.inputs["Base Color"]);L(bp.outputs[0],bs.inputs["Normal"]);o=N(T,"OutputMaterial");L(bs.outputs[0],o.inputs[0])
    if m.get("disp"):dn_=N(T,"Displacement");dn_.inputs["Midlevel"].default_value=0.;dn_.inputs["Scale"].default_value=1.;L(DH,dn_.inputs["Height"]);L(dn_.outputs[0],o.inputs["Displacement"]);m.displacement_method="BOTH"
def simple(m,c,r,me=0,bump=.002,sc_=20,var=.3):
    T=nodes(m);L=T.links.new;g=N(T,"NewGeometry");x=N(T,"TexNoise",i_Scale=sc_,i_Detail=6.);L(g.outputs["Position"],x.inputs["Vector"]);y=N(T,"TexNoise",i_Scale=1.3,i_Detail=6.);L(g.outputs["Position"],y.inputs["Vector"])
    col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",y.outputs["Fac"],var*2),(*c,1),(.45,.45,.42,1));bp=N(T,"Bump");bp.inputs["Distance"].default_value=bump*5;L(x.outputs["Fac"],bp.inputs["Height"])
    b=N(T,"BsdfPrincipled");b.inputs["Metallic"].default_value=me;b.inputs["Roughness"].default_value=r;L(col,b.inputs["Base Color"]);L(bp.outputs[0],b.inputs["Normal"]);o=N(T,"OutputMaterial");L(b.outputs[0],o.inputs[0])
def plaster(m):
    """회랑 회벽: 아래 붉은 띠, 위 흰 회칠(C등급). 얼룩, 벗겨진 자리 포함"""
    T=nodes(m);gg=N(T,"NewGeometry");L=T.links.new;pos=gg.outputs["Position"]
    def nz(s_,d=6,st=(1,1,1),ro=.6):mp=N(T,"Mapping");mp.inputs["Scale"].default_value=st;L(pos,mp.inputs[0]);x=N(T,"TexNoise",i_Scale=s_,i_Detail=float(d),i_Roughness=ro);L(mp.outputs[0],x.inputs["Vector"]);return x.outputs["Fac"]
    def rp(x,a,b):m_=N(T,"MapRange",interpolation_type="SMOOTHSTEP");m_.inputs[1].default_value=a;m_.inputs[2].default_value=b;L(x,m_.inputs[0]);return m_.outputs[0]
    sx=N(T,"SeparateXYZ");L(pos,sx.inputs[0]);z=sx.outputs[2];top=math_(T,"MAXIMUM",math_(T,"LESS_THAN",z,1.85),math_(T,"MAXIMUM",math_(T,"MULTIPLY",math_(T,"GREATER_THAN",z,Z["floor2"]-.05),math_(T,"LESS_THAN",z,Z["floor2"]+1.85)),math_(T,"MULTIPLY",math_(T,"GREATER_THAN",z,Z["floor3"]-.05),math_(T,"LESS_THAN",z,Z["floor3"]+1.85))))
    nm0=N(T,"SeparateXYZ");L(gg.outputs["Normal"],nm0.inputs[0]);old=AGE>2
    col=mix(T,"MIX",math_(T,"MULTIPLY",top,.35 if old else 1.),(.42,.35,.26,1) if old else (.60,.54,.45,1),(.26,.085,.055,1));col=mix(T,"MULTIPLY",rp(nz(.6),.38,.66),col,(.82,.75,.66,1));col=mix(T,"MULTIPLY",math_(T,"MULTIPLY",rp(nz(1.2,7,(2,2,.15)),.5,.72),math_(T,"MULTIPLY_ADD",math_(T,"ABSOLUTE",nm0.outputs[2]),-6.,.6,clamp=True)),col,(.55,.46,.37,1));pe=rp(nz(1.1,8,ro=.72),.44 if old else .60,.49 if old else .64);col=mix(T,"MIX",pe,col,(.40,.31,.22,1))
    nm=N(T,"SeparateXYZ");L(gg.outputs["Normal"],nm.inputs[0]);col=mix(T,"MIX",math_(T,"GREATER_THAN",nm.outputs[2],.985),col,(.47,.39,.29,1)) if True else col
    if old:col=mix(T,"MULTIPLY",1.,col,(.42,.40,.37,1))   # 유적의 회랑 속은 그을음과 먼지로 어둡다
    bp=N(T,"Bump");bp.inputs["Distance"].default_value=.02;L(math_(T,"ADD",math_(T,"MULTIPLY",pe,-.5),math_(T,"MULTIPLY",nz(9),.35)),bp.inputs["Height"]);b=N(T,"BsdfPrincipled");b.inputs["Roughness"].default_value=.88;L(col,b.inputs["Base Color"]);L(bp.outputs[0],b.inputs["Normal"]);o=N(T,"OutputMaterial");L(b.outputs[0],o.inputs[0])
def wood(m):
    """비바람 맞은 통나무: 세로결, 갈라짐, 회색 바램"""
    T=nodes(m);L=T.links.new;gg=N(T,"NewGeometry")
    def nz(s_,st,d=6):mp=N(T,"Mapping");mp.inputs["Scale"].default_value=st;L(gg.outputs["Position"],mp.inputs[0]);x=N(T,"TexNoise",i_Scale=s_,i_Detail=float(d),i_Roughness=.65);L(mp.outputs[0],x.inputs["Vector"]);return x.outputs["Fac"]
    def rp(x,a,b):m_=N(T,"MapRange",interpolation_type="SMOOTHSTEP");m_.inputs[1].default_value=a;m_.inputs[2].default_value=b;L(x,m_.inputs[0]);return m_.outputs[0]
    g_=nz(26,(1,1,.05));ck=rp(nz(15,(1,1,.035),4),.60,.66);col=mix(T,"MIX",rp(g_,.35,.65),(.11,.078,.050,1),(.25,.19,.135,1));col=mix(T,"MIX",math_(T,"MULTIPLY",rp(nz(.8,(1,1,.4)),.4,.62),.6),col,(.27,.25,.225,1));col=mix(T,"MIX",ck,col,(.025,.018,.012,1))
    bp=N(T,"Bump");bp.inputs["Distance"].default_value=.03;L(math_(T,"ADD",math_(T,"MULTIPLY",g_,.35),math_(T,"MULTIPLY",ck,-.8)),bp.inputs["Height"]);b=N(T,"BsdfPrincipled");b.inputs["Roughness"].default_value=.85;L(col,b.inputs["Base Color"]);L(bp.outputs[0],b.inputs["Normal"]);o=N(T,"OutputMaterial");L(b.outputs[0],o.inputs[0])
Z=V["storey_levels"]
for m in bpy.data.materials:
    k=m.name.split(".")[0]
    if clay:simple(m,(.55,.55,.55),.9,bump=0,var=0)
    elif k=="trav" and m.name=="trav":travertine(m)
    elif k=="trav_floor":travertine(m,True)
    elif k=="bronze":
        simple(m,(.30,.17,.07),.42,1,.0012,14);T=m.node_tree;b=[x for x in T.nodes if x.type=="BSDF_PRINCIPLED"][0];g=N(T,"NewGeometry");z=N(T,"TexNoise",i_Scale=2.6,i_Detail=8.,i_Roughness=.7);T.links.new(g.outputs["Position"],z.inputs["Vector"])
        f=N(T,"MapRange",interpolation_type="SMOOTHSTEP");f.inputs[1].default_value=.44;f.inputs[2].default_value=.62;T.links.new(z.outputs["Fac"],f.inputs[0]);o_=b.inputs["Base Color"].links[0].from_socket;T.links.new(mix(T,"MIX",math_(T,"MULTIPLY",f.outputs[0],.75),o_,(.10,.15,.12,1)),b.inputs["Base Color"]);T.links.new(math_(T,"MULTIPLY_ADD",f.outputs[0],-.8,1.),b.inputs["Metallic"]);T.links.new(math_(T,"MULTIPLY_ADD",f.outputs[0],.35,.40),b.inputs["Roughness"])
    elif k=="wood":wood(m)
    elif k=="stucco":plaster(m)
    elif k.startswith(("port","ligneis","roof")) and m.node_tree and "Principled BSDF" in m.node_tree.nodes:simple(m,tuple(m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value)[:3],.9,var=.13)   # 전경 모델의 상부 열주와 지붕: 돌과 판자마다 색이 달라 얼룩을 약하게
    else:simple(m,tuple(m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value)[:3] if m.node_tree and "Principled BSDF" in m.node_tree.nodes else (.5,.45,.36),.9)
def sills():
    """안쪽 기둥 줄의 문턱: 비례 모형에서 온 2 cm 턱이 회벽 재질이라 흰 판으로 보였다. 윗면을 바닥 돌로 하고 바닥에 맞춰 낮춘다"""
    fm=bpy.data.materials.get("trav_floor");n=0
    for o in bpy.data.objects:
        if not fm or o.type!="MESH" or not o.name.startswith("wall2_L1"):continue
        me=o.data;z=np.empty(len(me.vertices)*3,"f");me.vertices.foreach_get("co",z);z=z.reshape(-1,3);k=abs(z[:,2]-.02)<.004;z[k,2]=.0105;me.vertices.foreach_set("co",z.ravel());me.materials.append(fm);i=len(me.materials)-1
        for f in me.polygons:
            if max(z[v,2] for v in f.vertices)<.0125:f.material_index=i;n+=1
        if not me.attributes.get("flat"):me.attributes.new("flat","FLOAT_VECTOR","POINT").data.foreach_set("vector",z.ravel())   # 트래버틴 무늬의 좌표
        me.update()
    print("문턱 면",n)
if AGE<2:sills()
if os.environ.get("STAT") and AGE<2:import statues;statues.build(*map(int,os.environ["STAT"].split(",")),cam=p)   # STAT="2,17": 그 칸들의 2·3층 아치에 조각상
if not os.environ.get("NOSUR") and not clay:
    sys.path.insert(0,R+"/tools");import surround,far_mats;surround.build(AO,BO,2.15+V["pavement"],-2*V["stylobate"][0],None,FM:=far_mats.far_mats(AO,BO))
    if os.environ.get("CITY","0")=="1":import titus;titus.build(-2*V["stylobate"][0],FM)
    if os.environ.get("CITY","0")=="1" and os.environ.get("SW","1")=="1":import caelian;caelian.build(-2*V["stylobate"][0],FM)   # 팔라티노 동북 대지와 첼리오 기단
# 빛: 실제 하늘 HDRI(해 제거 정도 확인 후 밝기) + 해
w=bpy.data.worlds.new("w");sc.world=w;T=w.node_tree or (setattr(w,"use_nodes",True) or w.node_tree);T.nodes.clear();e=N(T,"TexEnvironment");e.image=bpy.data.images.load(R+"/assets/hdri/sky.hdr");mp=N(T,"Mapping");tc=N(T,"TexCoord");T.links.new(tc.outputs["Generated"],mp.inputs[0]);T.links.new(mp.outputs[0],e.inputs[0])
pc=(p+q)/2;na=math.atan2(q.y/BO**2,q.x/AO**2) # 벽 법선 방위
SA=na+math.radians(float(os.environ.get("SUN","-52")));SE=math.radians(float(os.environ.get("ELEV","38")))
mp.inputs["Rotation"].default_value=(0,0,-(SA-math.radians(float(os.environ.get("HDRSUN","0")))))
cl=T.nodes.new("ShaderNodeMix");cl.data_type="RGBA";cl.blend_type="DARKEN";cl.inputs[0].default_value=1;cl.inputs[7].default_value=(3,3,3,1);T.links.new(e.outputs[0],cl.inputs[6])
lp=N(T,"LightPath");gn=N(T,"HueSaturation");gn.inputs["Saturation"].default_value=float(os.environ.get("SKYSAT","1.0"));T.links.new(mix(T,"MULTIPLY",1.,cl.outputs[2],mix(T,"MIX",lp.outputs["Is Camera Ray"],eval(os.environ.get("LIGHTTINT","(.80,1.03,1.04,1)")),eval(os.environ.get("SKYTINT","(.80,1.03,1.04,1)")))),gn.inputs["Color"]);bg=N(T,"Background");T.links.new(math_(T,"MULTIPLY",math_(T,"MULTIPLY_ADD",lp.outputs["Is Camera Ray"],float(os.environ.get("SKYCAM","1.6"))-1,1.),float(os.environ.get("SKY","1.0"))),bg.inputs[1]);T.links.new(gn.outputs[0],bg.inputs[0]);wo=N(T,"OutputWorld");T.links.new(bg.outputs[0],wo.inputs[0])
l=bpy.data.lights.new("sun","SUN");l.energy=float(os.environ.get("SUNE","6.6"));l.angle=math.radians(.53);l.color=eval(os.environ.get("SUNC","(1,.86,.68)"));so=bpy.data.objects.new("sun",l);sc.collection.objects.link(so);dv=Vector((math.cos(SA)*math.cos(SE),math.sin(SA)*math.cos(SE),math.sin(SE)));so.rotation_euler=dv.to_track_quat("Z","Y").to_euler()
sc.render.engine="CYCLES";y=sc.cycles;import device;device.setup(sc)   # GPU=1이면 그래픽 카드
if os.environ.get("DISP","0")=="1":   # 화면 크기에 맞춘 실제 형상 변위(유적판 근접 전용)
    y.dicing_rate=float(os.environ.get("DICE","1.6"));y.offscreen_dicing_scale=16.;y.max_subdivisions=9;nn_=0
    for o_ in sc.objects:
        if o_.type=="MESH" and any(x and x.get("disp") for x in o_.data.materials):
            md=o_.modifiers.new("sub","SUBSURF");md.subdivision_type="SIMPLE";md.levels=0;md.render_levels=1;nn_+=1
            if hasattr(md,"use_adaptive_subdivision"):md.use_adaptive_subdivision=True
            else:o_.cycles.use_adaptive_subdivision=True
    print("변위 물체",nn_)
y.samples=S;y.use_denoising=True;y.max_bounces=5;y.diffuse_bounces=3;y.use_adaptive_sampling=True;y.adaptive_threshold=.03;sc.render.use_persistent_data=False
sc.view_settings.view_transform="AgX";sc.view_settings.look=os.environ.get("LOOK","AgX - Medium High Contrast");sc.view_settings.exposure=float(os.environ.get("EXP",".1"))
sc.render.resolution_x=W;sc.render.resolution_y=int(W/ar);sc.render.filepath=f"{R}/build/lt_{n}{'_clay' if clay else ''}.png";bpy.ops.render.render(write_still=True)
