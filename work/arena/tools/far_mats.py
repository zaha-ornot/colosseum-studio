"""원경 재질(벽돌, 아치 벽돌, 돌, 기와, 비탈, 잎). render_looktest.py에서 분리했다.
쓰는 법: import far_mats; FM=far_mats.far_mats(AO,BO)  -> {이름: 재질}
근거(자세한 출처는 titus.py 머리말):
- 벽돌: 두께 평균 3.9 cm(베스파시아누스, 티투스, 도미티아누스 모두), 길이 20~30 cm, 가로 이음 1.2~1.7 cm, 세로 이음 1 cm 조금 못 됨. Van Deman 1912, 408~413쪽(글자판 확인). 이 벽을 잰 값은 아니므로 C
- 플라비우스 때는 수평 큰벽돌 띠가 없다(409쪽, 도미티아누스 때 처음) -> 띠를 넣지 않는다. 색은 줄무늬와 얼룩이 거의 없다(409쪽) -> 가로로 늘인 색 무늬를 쓰지 않는다
- 색: 네로 때 벽돌은 "붉은 노랑에서 노란 빨강, 얼룩지고 줄무늬"(406쪽), 아치용 큰 벽돌(bipedales)은 밝은 노랑(406, 417쪽) C
- 색의 수치, 얼룩의 크기와 세기, 비계 구멍 간격은 X(추정)
공기 원근: Koschmieder 식, 대비 2%가 남는 거리(시정)=3.91*k. 시정 15 km(맑은 날, X) -> k=3800 m, 120 m에서 약 3%."""
import bpy,os
K=float(os.environ.get("HAZEK","3800" if os.environ.get("CITY","0")=="1" else "150"));HZ=(.62,.74,.86,1)
def nodes(m):m.use_nodes=True;T=m.node_tree;T.nodes.clear();return T
def N(T,k,**kw):
    x=T.nodes.new("ShaderNode"+k)
    for a,b in kw.items():
        if a.startswith("i_"):x.inputs[a[2:].replace("_"," ")].default_value=b
        else:setattr(x,a,b)
    return x
def M(T,op,a,b=None,c=None,clamp=False):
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
def hazy(T,col,strength=.86,sh=None):
    """먼 곳은 공기색으로 흐려진다"""
    cd=N(T,"CameraData");f=M(T,"SUBTRACT",1.,M(T,"EXPONENT",M(T,"DIVIDE",cd.outputs["View Distance"],-K)));b=N(T,"BsdfPrincipled");b.inputs["Roughness"].default_value=.9;b.inputs["Specular IOR Level"].default_value=.25
    if isinstance(col,tuple):b.inputs["Base Color"].default_value=col
    else:T.links.new(col,b.inputs["Base Color"])
    out=b.outputs[0]
    if sh:ms=N(T,"MixShader");ms.inputs[0].default_value=sh[0];T.links.new(out,ms.inputs[1]);tr=N(T,"BsdfTranslucent");T.links.new(col,tr.inputs[0]);T.links.new(tr.outputs[0],ms.inputs[2]);out=ms.outputs[0]
    e=N(T,"Emission");e.inputs[0].default_value=HZ;e.inputs[1].default_value=strength;m=N(T,"MixShader");T.links.new(f,m.inputs[0]);T.links.new(out,m.inputs[1]);T.links.new(e.outputs[0],m.inputs[2]);o=N(T,"OutputMaterial");T.links.new(m.outputs[0],o.inputs[0]);return b
def rp(T,x,a,b):m_=N(T,"MapRange",interpolation_type="SMOOTHSTEP");m_.inputs[1].default_value=a;m_.inputs[2].default_value=b;T.links.new(x,m_.inputs[0]);return m_.outputs[0]
def nz(T,s_,d=5,vec=None,st=None,ro=.5):
    vec=vec or N(T,"NewGeometry").outputs["Position"]
    if st:mp=N(T,"Mapping");mp.inputs["Scale"].default_value=st;T.links.new(vec,mp.inputs[0]);vec=mp.outputs[0]
    x=N(T,"TexNoise",i_Scale=s_,i_Detail=float(d),i_Roughness=ro);T.links.new(vec,x.inputs["Vector"]);return x.outputs["Fac"]
def ground(AO,BO):
    """용암석 포장. 돌의 배치, 높이, 이음은 plaza.py의 무늬(48 m로 되풀이). 색, 닳음, 흙, 풀은 여기서 세계 좌표와 돌마다의 난수로 주어 되풀이되지 않는다.
    다닌 길: 경계석을 따라 도는 띠와 이리저리 이어진 오솔길(자리와 폭은 X). 길은 밝고 반들거리며 이음만 흙이고, 길 밖은 흙이 덮고 이음에 풀기가 있다. 바깥은 흙"""
    import plaza,json;d=plaza.tex();PV=2.15+next(i["value"] for i in json.load(open(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/reference/dimensions.json"))["items"] if i["id"]=="pavement")
    m=bpy.data.materials.new("X_ground");T=nodes(m);L=T.links.new;P=N(T,"NewGeometry").outputs["Position"];mp=N(T,"Mapping");mp.inputs["Scale"].default_value=(1/plaza.TL,)*3;L(P,mp.inputs[0])
    def im(f):
        i=N(T,"TexImage",interpolation="Cubic" if f=="h" else "Linear");i.image=bpy.data.images.load(d+f+"3.png",check_existing=True);i.image.colorspace_settings.name="Non-Color";L(mp.outputs[0],i.inputs[0]);x=N(T,"SeparateColor");L(i.outputs[0],x.inputs[0]);return x.outputs
    def cx(x,y,z=0.):
        c=N(T,"CombineXYZ")
        for i,v in enumerate((x,y,z)):
            if isinstance(v,float):c.inputs[i].default_value=v
            else:L(v,c.inputs[i])
        return c.outputs[0]
    r1,r2,e=im("id");hh=im("h")[0];ox,oy,u3=im("of");e=M(T,"MULTIPLY_ADD",e,.20,-.02)                          # e: 이음까지 거리(m), 0보다 작으면 벌어진 자리
    ps=N(T,"SeparateXYZ");L(P,ps.inputs[0]);px,py=ps.outputs[0],ps.outputs[1]
    # 돌마다의 난수: 돌 번호와 몇 번째 되풀이인지를 함께 섞는다
    wn=N(T,"TexWhiteNoise");tl=[M(T,"FLOOR",M(T,"DIVIDE",M(T,"SUBTRACT",q,M(T,"MULTIPLY_ADD",o,2.4,-1.2)),plaza.TL)) for q,o in((px,ox),(py,oy))];ids=[M(T,"ROUND",M(T,"MULTIPLY",r,255.)) for r in(r1,r2)]
    L(cx(M(T,"MULTIPLY_ADD",tl[0],300.,ids[0]),M(T,"MULTIPLY_ADD",tl[1],300.,ids[1]),.5),wn.inputs["Vector"]);w_=N(T,"SeparateColor");L(wn.outputs["Color"],w_.inputs[0]);w1,w2,w3=w_.outputs
    lp=N(T,"VectorMath",operation="ADD");L(P,lp.inputs[0]);sv=N(T,"VectorMath",operation="SCALE");L(wn.outputs["Color"],sv.inputs[0]);sv.inputs["Scale"].default_value=37.;L(sv.outputs[0],lp.inputs[1]);lp=lp.outputs[0]      # 돌마다 다른 자리의 무늬
    # 다닌 길
    k0=N(T,"VectorMath",operation="LENGTH");kv=N(T,"VectorMath",operation="DIVIDE");kv.inputs[1].default_value=(AO+PV,BO+PV,1e9);L(P,kv.inputs[0]);L(kv.outputs[0],k0.inputs[0]);oo=M(T,"MULTIPLY",M(T,"SUBTRACT",k0.outputs["Value"],1.),(AO+BO)/2+PV)      # 경계석에서 바깥으로 약 몇 m
    wb=nz(T,.085,3);ln=M(T,"ABSOLUTE",M(T,"MULTIPLY_ADD",wb,14.,M(T,"SUBTRACT",oo,12.5)));ring_=rp(T,ln,4.2,1.2);q1=nz(T,.031,3,None,None,.45);trail=rp(T,M(T,"ABSOLUTE",M(T,"SUBTRACT",q1,.5)),.034,.006)
    way=M(T,"MULTIPLY",M(T,"MAXIMUM",ring_,trail),rp(T,nz(T,.6,5,None,None,.65),.22,.52))
    # 돌 색: 잿빛 용암석. 돌마다의 차이는 작게, 돌 안의 얼룩은 크게
    rd=N(T,"ValToRGB");q=rd.color_ramp.elements;q[0].color=(.074,.075,.077,1);q[1].color=(.178,.174,.166,1)
    for x_,c_ in((.30,(.100,.100,.101)),(.75,(.134,.132,.128))):z_=q.new(x_);z_.color=(*c_,1)
    L(w1,rd.inputs[0]);st_=mix(T,"MULTIPLY",1.,rd.outputs[0],mix(T,"MIX",w2,(.95,.99,1.03,1),(1.07,1.0,.92,1)))
    st_=mix(T,"MULTIPLY",.85,st_,mix(T,"MIX",rp(T,nz(T,5.,8,lp,None,.72),.30,.70),(.62,.62,.62,1),(1.36,1.35,1.33,1)))                 # 돌 안의 얼룩
    st_=mix(T,"MULTIPLY",.8,st_,mix(T,"MIX",rp(T,nz(T,.16,5,None,None,.6),.34,.66),(.80,.80,.81,1),(1.18,1.16,1.12,1)))                 # 자리마다의 큰 밝기 차
    ed=rp(T,M(T,"MULTIPLY_ADD",nz(T,9.,5,lp),.06,M(T,"SUBTRACT",e,.03)),.0,.085)                                                      # 0 모서리, 1 윗면
    pol=M(T,"MULTIPLY",ed,M(T,"MULTIPLY_ADD",way,.72,M(T,"MULTIPLY",M(T,"MULTIPLY",w3,rp(T,nz(T,2.2,6,lp,None,.66),.40,.66)),.34)),clamp=True)          # 닳아 반들거리는 정도
    st_=mix(T,"MIX",M(T,"MULTIPLY",pol,.46),st_,(.255,.250,.238,1))
    pit=rp(T,nz(T,70.,3,lp,None,.62),.57,.66);st_=mix(T,"MULTIPLY",M(T,"MULTIPLY",pit,M(T,"MULTIPLY_ADD",pol,-.45,.75)),st_,(.40,.38,.36,1))              # 용암의 작은 기포
    # 흙: 이음에서 번져 나와 낮은 자리와 길 밖을 덮는다
    sn=nz(T,7.,8,None,None,.72);so=mix(T,"MIX",sn,(.105,.078,.052,1),(.245,.190,.130,1));out_=M(T,"SUBTRACT",1.,way)
    big=rp(T,nz(T,.23,6,None,None,.62),.40,.68);cov=M(T,"MULTIPLY_ADD",big,.055,M(T,"MULTIPLY_ADD",out_,.022,.004))                    # 이음에서 흙이 번지는 폭(m)
    sp=rp(T,M(T,"SUBTRACT",M(T,"MULTIPLY",M(T,"MULTIPLY",cov,2.3),M(T,"MULTIPLY",nz(T,3.3,8,None,None,.70),1.)),e),-.012,.020)
    film=M(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,nz(T,1.1,9,None,None,.72),.36,.66),M(T,"MULTIPLY_ADD",big,.60,.16)),M(T,"MULTIPLY_ADD",way,-.75,1.))
    low=rp(T,hh,.52,.42);du=M(T,"MAXIMUM",M(T,"MULTIPLY",sp,.82),M(T,"ADD",film,M(T,"MULTIPLY",M(T,"MULTIPLY",low,ed),M(T,"MULTIPLY",sn,.45))),clamp=True);st_=mix(T,"MIX",M(T,"MULTIPLY",du,.88),st_,so)
    # 이음: 마른 흙, 군데군데 이끼와 풀기, 깊은 곳은 어둡다
    jw=M(T,"MULTIPLY_ADD",nz(T,14.,4),.016,.0005);jm=rp(T,M(T,"SUBTRACT",e,jw),-.003,.004);js=mix(T,"MULTIPLY",1.,so,mix(T,"MIX",rp(T,nz(T,4.,5),.35,.65),(.34,.31,.28,1),(.78,.76,.74,1)))
    gr=M(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,nz(T,.35,5,None,None,.62),.50,.62),out_),rp(T,nz(T,11.,4),.38,.58));js=mix(T,"MIX",M(T,"MULTIPLY",gr,.75),js,(.060,.074,.026,1));st_=mix(T,"MIX",jm,js,st_)
    ea=mix(T,"MIX",rp(T,nz(T,.05),.3,.7),(.36,.285,.185,1),(.25,.215,.135,1));ea=mix(T,"MULTIPLY",rp(T,nz(T,1.7,9,None,None,.72),.38,.62),ea,(.62,.58,.52,1));dst=N(T,"VectorMath",operation="LENGTH");dv=N(T,"VectorMath",operation="DIVIDE");dv.inputs[1].default_value=(AO+72,BO+72,1e9);L(P,dv.inputs[0]);L(dv.outputs[0],dst.inputs[0]);f=rp(T,M(T,"MULTIPLY_ADD",nz(T,.12),.25,M(T,"SUBTRACT",dst.outputs["Value"],.12)),.97,1.05)
    b=hazy(T,mix(T,"MIX",f,st_,ea));bp=N(T,"Bump");bp.inputs["Distance"].default_value=1.;k_=M(T,"SUBTRACT",1.,f);ch=N(T,"Attribute",attribute_name="chip").outputs["Fac"]      # chip=1: 실제 형상의 돌이라 무늬의 높이를 거의 쓰지 않는다
    hs=M(T,"ADD",M(T,"MULTIPLY",hh,M(T,"MULTIPLY_ADD",ch,-.13,.14)),M(T,"ADD",M(T,"MULTIPLY",nz(T,4.5,9,lp,None,.66),M(T,"MULTIPLY_ADD",pol,-.008,.016)),M(T,"MULTIPLY",pit,M(T,"MULTIPLY_ADD",pol,.0010,-.0016))))
    hs=M(T,"ADD",hs,M(T,"MULTIPLY",M(T,"MULTIPLY",nz(T,55.,4,None,None,.7),.0050),du));L(M(T,"MULTIPLY",hs,k_),bp.inputs["Height"]);L(bp.outputs[0],b.inputs["Normal"])
    ro_=M(T,"MULTIPLY_ADD",pol,-.40,M(T,"MULTIPLY_ADD",nz(T,3.,6,lp),.20,.62));ro_=M(T,"ADD",ro_,M(T,"MULTIPLY",du,.40));L(M(T,"MAXIMUM",M(T,"MAXIMUM",ro_,.30),M(T,"MULTIPLY",M(T,"SUBTRACT",1.,jm),.95)),b.inputs["Roughness"])      # 길은 반들, 모서리와 흙은 거칠게
    b.inputs["Specular IOR Level"].default_value=.5;return m
def cippus():
    """경계석: 트래버틴. 돌마다 색, 층리 방향과 구멍 양이 다르다. 'chip'(plaza.py): 떨어져 나간 자리와 구멍 바닥. 색과 때는 X"""
    m=bpy.data.materials.new("X_cippus");T=nodes(m);L=T.links.new;oi=N(T,"ObjectInfo").outputs["Random"];co=N(T,"TexCoord").outputs["Object"];wn=N(T,"TexWhiteNoise",noise_dimensions="1D");L(oi,wn.inputs["W"]);sp=N(T,"SeparateColor");L(wn.outputs["Color"],sp.inputs[0]);r1,r2,r3=sp.outputs;of=N(T,"VectorMath",operation="SCALE");L(wn.outputs["Color"],of.inputs[0]);of.inputs["Scale"].default_value=23.
    z=N(T,"SeparateXYZ");L(co,z.inputs[0]);z=z.outputs[2];chip=N(T,"Attribute",attribute_name="chip").outputs["Fac"]
    ro=N(T,"VectorRotate",rotation_type="EULER_XYZ");L(co,ro.inputs["Vector"]);cr=N(T,"CombineXYZ");L(M(T,"MULTIPLY",M(T,"GREATER_THAN",r1,.55),1.5),cr.inputs[1]);L(M(T,"MULTIPLY_ADD",r2,.3,-.15),cr.inputs[0]);L(cr.outputs[0],ro.inputs["Rotation"]);ad=N(T,"VectorMath",operation="ADD");L(ro.outputs[0],ad.inputs[0]);L(of.outputs[0],ad.inputs[1]);v=ad.outputs[0]    # 층리: 눕거나 선 돌
    bed=nz(T,1.,7,v,(1.3,1.3,17.),.62);bed2=nz(T,1.,5,v,(4.,4.,70.),.6)
    rd=N(T,"ValToRGB");q=rd.color_ramp.elements;q[0].color=(.46,.435,.38,1);q[1].color=(.60,.455,.29,1);w_=q.new(.35);w_.color=(.60,.54,.44,1);w_=q.new(.7);w_.color=(.47,.40,.31,1);L(r3,rd.inputs[0]);c=mix(T,"MULTIPLY",1.,rd.outputs[0],mix(T,"MIX",r2,(.60,.605,.62,1),(1.13,1.12,1.09,1)))
    c=mix(T,"MULTIPLY",.75,c,mix(T,"MIX",rp(T,bed,.34,.66),(.74,.66,.55,1),(1.14,1.13,1.10,1)));c=mix(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,bed2,.54,.68),.35),c,(.72,.60,.46,1));c=mix(T,"MULTIPLY",.55,c,mix(T,"MIX",rp(T,nz(T,3.2,8,v,None,.68),.35,.65),(.72,.69,.64,1),(1.1,1.1,1.1,1)))
    # 구멍: 층을 따라 모이고, 길쭉한 것과 둥근 것이 섞인다
    dens=M(T,"MULTIPLY",rp(T,bed,.42,.60),rp(T,nz(T,2.1,3,v),.36,.60));am=M(T,"MULTIPLY_ADD",r1,.03,-.015);h1=rp(T,M(T,"ADD",nz(T,15.,5,v,(1,1,2.6),.66),am),.585,.635);h2=rp(T,M(T,"ADD",nz(T,48.,4,v,(1,1,1.7),.62),am),.575,.65);h3=rp(T,nz(T,130.,2,v,None,.5),.62,.70);hole=M(T,"MAXIMUM",M(T,"MULTIPLY",h1,dens),M(T,"MAXIMUM",M(T,"MULTIPLY",h2,M(T,"MULTIPLY_ADD",dens,.75,.15)),M(T,"MULTIPLY",h3,.35)))
    # 세월: 어깨와 윗면의 회색 때, 흘러내린 줄, 손과 옷에 닳은 허리, 밑동의 흙탕
    nn=N(T,"SeparateXYZ");L(N(T,"NewGeometry").outputs["Normal"],nn.inputs[0]);wa=nz(T,1.,7,v,None,.68);gy=M(T,"MULTIPLY",rp(T,M(T,"ADD",M(T,"MULTIPLY",nn.outputs[2],.30),nz(T,3.4,9,v,None,.74)),.52,.80),M(T,"MULTIPLY_ADD",r3,.55,.25));c=mix(T,"MIX",gy,c,(.19,.178,.155,1))
    wv=N(T,"VectorMath",operation="ADD");L(co,wv.inputs[0]);L(of.outputs[0],wv.inputs[1]);wv=wv.outputs[0];sr=nz(T,1.,7,wv,(11.,11.,.8),.66);c=mix(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,sr,.50,.68),M(T,"MULTIPLY_ADD",r2,.45,.25)),c,(.46,.41,.35,1))
    c=mix(T,"MIX",M(T,"MULTIPLY",rp(T,chip,.003,.012),.55),c,(.66,.585,.465,1))                                                          # 깨진 자리는 덜 때묻음
    ht=M(T,"MULTIPLY_ADD",r1,.38,.16);bs=M(T,"DIVIDE",M(T,"MULTIPLY_ADD",M(T,"SUBTRACT",nz(T,3.5,8,wv,(1,1,.6),.7),.5),.75,z),ht);c=mix(T,"MIX",M(T,"MULTIPLY",rp(T,bs,1.25,.05),.86),c,mix(T,"MIX",nz(T,8.,5,wv),(.135,.100,.068,1),(.29,.225,.150,1)))
    ao=N(T,"AmbientOcclusion",samples=3);ao.inputs["Distance"].default_value=.10;c=mix(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,ao.outputs["AO"],.92,.35),.6),c,(.33,.27,.21,1))
    # 꺾쇠 아래로 흘러내린 녹물
    xz=N(T,"SeparateXYZ");L(co,xz.inputs[0]);ax=M(T,"ABSOLUTE",xz.outputs[0]);rs=None
    for zb in(.45,1.20):
        dn=M(T,"SUBTRACT",zb+.03,z);k=M(T,"MULTIPLY",M(T,"GREATER_THAN",dn,0.),rp(T,dn,.42,.0))
        for hx in(.10,.22):
            w=rp(T,M(T,"ADD",M(T,"ABSOLUTE",M(T,"SUBTRACT",ax,hx)),M(T,"MULTIPLY",M(T,"SUBTRACT",nz(T,1.,5,wv,(26.,26.,3.),.6),.5),.09)),.040,.004);t=M(T,"MULTIPLY",k,w);rs=t if rs is None else M(T,"MAXIMUM",rs,t)
    c=mix(T,"MIX",M(T,"MULTIPLY",M(T,"MULTIPLY",rs,M(T,"GREATER_THAN",xz.outputs[1],0.)),.62),c,(.27,.125,.050,1))
    c=mix(T,"MIX",M(T,"MULTIPLY",hole,.80),c,(.115,.088,.060,1));c=mix(T,"MIX",M(T,"LESS_THAN",chip,-.5),c,(.075,.062,.050,1))
    b=hazy(T,c);bp=N(T,"Bump");bp.inputs["Distance"].default_value=1.;h=M(T,"ADD",M(T,"ADD",M(T,"MULTIPLY",hole,-.0085),M(T,"MULTIPLY",bed,.005)),M(T,"ADD",M(T,"MULTIPLY",nz(T,22.,7,v,None,.66),.0045),M(T,"MULTIPLY",nz(T,160.,3,v),.0007)));L(h,bp.inputs["Height"]);L(bp.outputs[0],b.inputs["Normal"]);b.inputs["Roughness"].default_value=.82;return m
def rust():
    """벼린 쇠: 검은 산화피막, 붉은 녹, 닳아 어두운 자리(X)"""
    m=bpy.data.materials.new("X_rust");T=nodes(m);L=T.links.new;a=nz(T,9.,8,None,None,.72);f=nz(T,70.,5,None,None,.65);c=mix(T,"MIX",rp(T,a,.36,.62),(.038,.032,.028,1),(.165,.070,.030,1));c=mix(T,"MIX",M(T,"MULTIPLY",rp(T,f,.52,.68),.65),c,(.265,.120,.045,1));c=mix(T,"MIX",M(T,"MULTIPLY",rp(T,nz(T,2.2,5),.52,.66),.55),c,(.055,.045,.040,1))
    b=hazy(T,c);b.inputs["Metallic"].default_value=.25;b.inputs["Roughness"].default_value=.68;b.inputs["Specular IOR Level"].default_value=.5;bp=N(T,"Bump");bp.inputs["Distance"].default_value=1.;L(M(T,"ADD",M(T,"MULTIPLY",a,.004),M(T,"MULTIPLY",f,.0012)),bp.inputs["Height"]);L(bp.outputs[0],b.inputs["Normal"]);return m
def wall_far():
    m=bpy.data.materials.new("X_wall");T=nodes(m);hazy(T,mix(T,"MIX",rp(T,nz(T,.5),.4,.65),(.62,.52,.38,1),(.45,.34,.24,1)));return m
def pxang():
    """화면 한 점의 각도(rad). 벽돌 켜가 한 점보다 작아지는 거리를 알아내는 데 쓴다"""
    import sys
    c=bpy.context.scene.camera
    try:w=float(os.environ.get("FARW") or next(a for a in sys.argv[1:] if a.isdigit()))
    except StopIteration:w=1100.
    return 36./((c.data.lens if c else 28.)*w)
ROW=.0535;BRK=((.315,.145,.082),(.385,.205,.115),(.450,.280,.165));MOR=(.43,.345,.255)   # 두께 3.9 + 이음 1.45 cm
MW,MC,MR=128.,.125,360      # 벽돌 지도: 가로 128 m, 칸 = 반 벽돌 0.125 m x 한 켜, 세로 360켜(19.26 m)
_BM=None
def brickmap():
    """켜와 벽돌 단위로 끊긴 벽의 이력(모두 X). 재질과 titus.py의 실제 형상이 같은 지도를 읽는다.
    tone 밝기, hue 색(+ 노랑, - 짙은 빨강), wide 이음이 넓은 정도, off 보수 자리의 앞뒤(m), pid 보수 번호, hole 비계 구멍 깊이(m)"""
    global _BM
    if _BM:return _BM
    import numpy as np
    g=np.random.default_rng(1723);C=int(MW/MC);tone=np.zeros((MR,C));hue=tone.copy();wide=tone.copy();off=tone.copy();pid=np.zeros((MR,C),int);hole=tone.copy();cc=np.arange(C)
    LF=[0]
    while LF[-1]<MR:LF.append(LF[-1]+int(g.integers(25,29)))                            # 비계 한 단 약 1.42 m
    G=np.random.default_rng(2407);un=lambda a:(a-a.mean())/a.std()
    # 색이 다른 벽돌 묶음(검수 24): 길이 0.6~2 m, 3~8켜. 줄을 맞추지 않고 흩어 놓아 벽을 가로지르는 띠가 생기지 않으며, 양 끝은 켜마다 따로 반 벽돌씩 들고 난다
    def lots(N_,a,b,m0,m1,st):
        T_,H_=np.zeros_like(tone),np.zeros_like(tone)
        for _ in range(N_):
            n=int(round(G.uniform(a,b)/MC));m=int(G.integers(m0,m1));r0=int(G.integers(-m1,MR));x=int(G.integers(C));t,h=G.normal(0,1.),G.normal(0,1.)
            for q in range(max(r0,0),min(r0+m,MR)):
                i=np.arange(x-int(G.integers(0,st)),x+n+int(G.integers(0,st)))%C;T_[q,i]=t;H_[q,i]=h
        return un(T_),un(H_)
    t2,h2=lots(7000,.6,2.,3,9,4);t3,h3=lots(42000,.25,.5,2,6,2)
    # 낱장(한 켜 걸러 반 장 어긋남)과 벽돌 서너 장 크기의 점무늬: 가로세로가 같은 크기(0.25~0.6 m)라 결의 방향이 없다
    br=G.normal(size=(MR,C//2+1)).repeat(2,1);br=np.stack([np.roll(br[r],r%2)[:C] for r in range(MR)]);tone=.21*t2+.34*t3+.46*un(br);hue=.20*h2+.24*h3+.24*np.roll(br[::-1],7,1)
    for k in range(46):                                                                # 보수 자리. 폭은 높이의 3배까지(길쭉한 띠는 널빤지로 읽힘, 검수 24)
        h=int(np.clip(g.lognormal(2.75,.55),6,52));w=g.lognormal(2.6,.5);r0=int(2+((k*.7548777)%1)*(MR-h-4));x0=int(((k*.618034)%1+g.uniform(-.008,.008))*C)%C;l=0;rt=int(np.clip(w,6,max(7,min(46,h*1.3))));kind=g.choice(3,p=[.42,.34,.24]);d=g.choice([-1,1],p=[.6,.4])*g.uniform(.004,.009);q=0
        dt,dh,dw=((.62,1.2,.7),(-1.15,-.8,.35),(.35,-.5,1.))[kind];dt*=g.uniform(.7,1.15)
        while q<h:                                                                     # 둘레는 켜마다 벽돌 반 장씩 따로 들쭉날쭉. 윗단과 아랫단은 좁아져 곧은 변이 없다
            l=int(np.clip(l+G.integers(-1,2),-4,4));rt=int(np.clip(rt+G.integers(-1,2),l+4,64));cut=max(0,3-min(q,h-1-q))*max(1,(rt-l)//9);e0,e1=x0+l+int(G.integers(0,3))+int(cut*G.uniform(.3,1.6)),x0+rt-int(G.integers(0,3))-int(cut*G.uniform(.3,1.6))
            if e1>e0:y=r0+q;i=np.arange(e0,e1)%C;tone[y,i]=dt*.75+tone[y,i]*.8;hue[y,i]=dh*.75+hue[y,i]*.7;wide[y,i]=dw*.6;off[y,i]=d;pid[y,i]=k+1
            q+=1
    for a in LF[1:-1]:                                                                 # 비계 구멍: 단마다 같은 높이, 위아래 단이 거의 한 줄
        x=1.2
        while x<MW-1:
            c=int((x+g.normal(0,.10))/MC);a_=min(a+int(g.integers(0,2))*2,MR-6)//2*2;w=1+(g.random()<.42);h=2 if g.random()<.45 else 4;u=g.random()
            if u<.62:hole[a_:a_+h,c:c+w]=.20 if u<.48 else .055
            elif u<.86:hole[a_:a_+h,c:c+w]=-1.;tone[a_:a_+h,c:c+w]=1.5;hue[a_:a_+h,c:c+w]=.6;wide[a_:a_+h,c:c+w]=1.     # 메운 구멍
            if u<.62:
                L_=int(g.integers(5,18))
                for q in range(L_):tone[max(0,a_-1-q),c:c+w]-=1.5*(1-q/L_)                 # 구멍 밑 빗물 자국
            x+=2.62
    _BM=dict(tone=tone,hue=hue,wide=wide,off=off,pid=pid,hole=hole);return _BM
def brickimg():
    import numpy as np
    im=bpy.data.images.get("X_brickmap")
    if im:return im
    B=brickmap();im=bpy.data.images.new("X_brickmap",B["tone"].shape[1],MR,alpha=False,float_buffer=True,is_data=True);a=np.ones((MR,B["tone"].shape[1],4),np.float32);a[...,0]=np.clip(B["tone"]/6+.5,0,1);a[...,1]=np.clip(B["hue"]/6+.5,0,1);a[...,2]=np.clip(B["wide"],0,1);im.pixels.foreach_set(a.ravel());im.update();im.pack();return im
def brick(name="X_brick",arch=False):
    """플라비우스 때의 삼각 벽돌 치장(Van Deman 1912, AJA 16, 408~411쪽, 글자판 확인, C):
     두께 평균 3.9 cm(베스파시아누스와 티투스 모두), 보이는 길이 20~30 cm, 가로 이음 1.2~1.7 cm(긁어 넣음), 세로 이음 1 cm 조금 못 됨, 티투스 때는 이음 폭이 고르지 않고 옛 벽돌이 더 섞임.
     색은 붉은 노랑~누런 빨강이고 네로 때 같은 줄무늬와 얼룩은 거의 없음, 큰벽돌 띠는 없음. Middleton 1892 I 61쪽 표도 두께 약 1.5인치.
    이 벽 자체를 잰 값은 아니다. 색의 수치, 때, 보수, 비계 단은 X.
    좌표는 titus.py가 만든 UV(미터). 켜가 화면 한 점보다 작아지는 거리에서는 무늬와 요철을 평균색으로 거둔다(mip과 같은 뜻). 'crv'는 옹벽 실제 굴곡 메시의 속성(없으면 0).
     보충(검수 23, 4절): 길이 20~30 cm와 이음 1.2~1.7 cm는 베스파시아누스 때 값이고 티투스 때 값은 원문에 없다(이음이 매우 고르지 않다고만 적음). 베스파시아누스의 평균 3.9 cm는 콜로세움의 벽돌을 잰 값이다"""
    m=bpy.data.materials.new(name);T=nodes(m);L=T.links.new;uv=N(T,"UVMap",uv_map="wall").outputs[0];sx=N(T,"SeparateXYZ");L(uv,sx.inputs[0]);u,v=sx.outputs[0],sx.outputs[1]
    if arch:u,v=v,u
    at=lambda n:N(T,"Attribute",attribute_name=n).outputs["Fac"];tone=at("tone");crv=at("crv");pz=N(T,"SeparateXYZ");L(N(T,"NewGeometry").outputs["Position"],pz.inputs[0]);BL=.59 if arch else .25
    d0=ROW/pxang();vd=N(T,"CameraData").outputs["View Distance"];far=rp(T,vd,d0*.9,d0*2.4);near=M(T,"SUBTRACT",1.,far)      # 켜 하나가 약 1.1점일 때부터 거두기 시작해 0.4점에서 끝난다
    def wn(x,y,sd):c=N(T,"CombineXYZ");L(x,c.inputs[0]);L(y,c.inputs[1]);c.inputs[2].default_value=sd;w=N(T,"TexWhiteNoise",noise_dimensions="3D");L(c.outputs[0],w.inputs["Vector"]);return w
    vv=M(T,"DIVIDE",M(T,"MULTIPLY_ADD",nz(T,.8,2,uv),.018,v),ROW);r=M(T,"FLOOR",vv);fv=M(T,"SUBTRACT",vv,r);ro=N(T,"TexWhiteNoise",noise_dimensions="1D");L(r,ro.inputs["W"]);rs=N(T,"SeparateColor");L(ro.outputs["Color"],rs.inputs[0])
    x=M(T,"ADD",M(T,"DIVIDE",u,BL),M(T,"MULTIPLY",rs.outputs[0],7.));bd=M(T,"FLOOR",M(T,"ADD",x,.5));pos=M(T,"ADD",bd,M(T,"MULTIPLY_ADD",wn(bd,r,3.).outputs["Value"],.40,-.20));idb=M(T,"SUBTRACT",bd,M(T,"LESS_THAN",x,pos));idc=N(T,"SeparateColor");L(wn(idb,r,11.).outputs["Color"],idc.inputs[0])
    mp=N(T,"CombineXYZ");L(M(T,"DIVIDE",u,MW),mp.inputs[0]);L(M(T,"DIVIDE",M(T,"ADD",vv,.0),float(MR)),mp.inputs[1]);bi=N(T,"TexImage",interpolation="Closest");bi.image=brickimg();L(mp.outputs[0],bi.inputs[0]);bs=N(T,"SeparateColor");L(bi.outputs[0],bs.inputs[0]);bt,bh,bw=bs.outputs      # 벽돌 지도
    ex=M(T,"MULTIPLY",M(T,"ABSOLUTE",M(T,"SUBTRACT",x,pos)),BL);ey=M(T,"MULTIPLY",M(T,"MINIMUM",fv,M(T,"SUBTRACT",1.,fv)),ROW);rg=M(T,"MULTIPLY_ADD",nz(T,55.,3,uv),.005,-.0025)
    hj=M(T,"MULTIPLY_ADD",bw,.0045,M(T,"MULTIPLY_ADD",rs.outputs[1],.0035,.0052));jy=rp(T,M(T,"SUBTRACT",M(T,"ADD",ey,rg),hj),-.0010,.0022);jx=rp(T,M(T,"ADD",ex,rg),.0032,.0062);bk=M(T,"MULTIPLY",jy,jx)      # 1 = 벽돌, 0 = 이음
    rd=N(T,"ValToRGB");e=rd.color_ramp.elements;e[0].color=(*BRK[0],1);e[1].color=(*BRK[2],1);q=e.new(.5);q.color=(*BRK[1],1);L(M(T,"MULTIPLY_ADD",M(T,"SUBTRACT",idc.outputs[0],.5),.85,.5),rd.inputs[0]);c=rd.outputs[0]
    c=mix(T,"MULTIPLY",.8,c,mix(T,"MIX",nz(T,26.,6,uv,None,.68),(.62,.60,.58,1),(1.38,1.40,1.42,1)));old=M(T,"GREATER_THAN",idc.outputs[1],.91);c=mix(T,"MIX",M(T,"MULTIPLY",old,.8),c,mix(T,"MIX",idc.outputs[2],(.20,.105,.075,1),(.50,.365,.21,1)))
    mc=mix(T,"MIX",nz(T,18.,5,uv),(MOR[0]*.42,MOR[1]*.40,MOR[2]*.38,1),(MOR[0]*.80,MOR[1]*.79,MOR[2]*.78,1));c=mix(T,"MIX",bk,mc,c)   # 이음은 긁어 넣어 그늘진다
    me=tuple(.69*(BRK[0][i]+2*BRK[1][i]+BRK[2][i])/4*.98+.31*MOR[i]*.60 for i in range(3));c=mix(T,"MIX",far,c,(*me,1))
    # 벽돌 몇 장 크기의 잔 얼룩: 켜가 사라진 뒤에도 남는 벽돌벽의 거친 결. 가로세로 비는 실제 벽돌 묶음 정도(1.5:1)
    c=mix(T,"MULTIPLY",.8,c,mix(T,"MIX",rp(T,nz(T,3.4,7,uv,(.8,1.2,1),.78),.33,.67),(.78,.76,.75,1),(1.20,1.21,1.22,1)))
    # 벽돌보다 큰 색 변화: 방향이 없는 얼룩만(가로 늘임 없음). 정면 해에서도 남는 색 자체의 차이
    c=mix(T,"MULTIPLY",.30,c,mix(T,"MIX",rp(T,nz(T,.21,6,uv,None,.60),.33,.67),(.72,.68,.66,1),(1.22,1.24,1.25,1)))
    # 켜와 반 벽돌 단위로 끊긴 색: 4~10켜 묶음, 비계 단, 보수 자리(brickmap). 흐린 경계 없음
    c=mix(T,"MULTIPLY",1.,c,mix(T,"MIX",bt,(.10,.08,.07,1),(1.90,1.92,1.93,1)));c=mix(T,"MULTIPLY",1.,c,mix(T,"MIX",bh,(.98,.66,.54,1),(1.02,1.36,1.44,1)));c=mix(T,"MIX",M(T,"MULTIPLY",bw,.12),c,(MOR[0]*.95,MOR[1]*.95,MOR[2]*.95,1))
    c=mix(T,"MULTIPLY",.55,c,mix(T,"MIX",tone,(.66,.64,.63,1),(1.32,1.31,1.28,1)))
    c=mix(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,crv,-.08,-.75),.30),c,(.44,.40,.37,1));c=mix(T,"MIX",M(T,"MULTIPLY",rp(T,crv,.15,.9),.12),c,(.56,.43,.30,1))         # 들어간 자리는 때, 나온 자리는 씻겨 밝음
    li=rp(T,nz(T,.42,8,uv,None,.70),.56,.70);c=mix(T,"MIX",M(T,"MULTIPLY",li,.18),c,(.50,.40,.29,1))                                                      # 석회 앙금
    if not arch:   # 처마 밑 물자국: 갓돌 이음에서 시작해 길이가 제각각인 어두운 줄과 석회 줄
        dn=M(T,"SUBTRACT",17.35,v);on0=M(T,"GREATER_THAN",dn,-.4);wu=N(T,"CombineXYZ");L(M(T,"MULTIPLY_ADD",nz(T,.9,3,uv),.35,u),wu.inputs[0]);L(M(T,"MULTIPLY",v,.05),wu.inputs[1]);kd=nz(T,1.5,5,wu.outputs[0],None,.66);ln=nz(T,.45,3,wu.outputs[0]);reach=M(T,"MULTIPLY_ADD",rp(T,ln,.36,.66),9.0,.6);fade=M(T,"MULTIPLY",on0,rp(T,M(T,"DIVIDE",dn,reach),1.,.0))
        c=mix(T,"MULTIPLY",M(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,kd,.46,.63),fade),.85),c,(.31,.30,.295,1));c=mix(T,"MIX",M(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,kd,.41,.33),fade),.42),c,(.60,.51,.40,1));c=mix(T,"MULTIPLY",M(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,dn,1.2,.0),on0),.5),c,(.45,.41,.38,1))
    ao=N(T,"AmbientOcclusion",samples=3);ao.inputs["Distance"].default_value=.9;c=mix(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,ao.outputs["AO"],.95,.35),.6),c,(.42,.38,.35,1))
    base=M(T,"MULTIPLY",rp(T,M(T,"MULTIPLY_ADD",nz(T,.5,7,uv,None,.62),2.6,pz.outputs[2]),2.9,.7),.70);c=mix(T,"MIX",base,c,mix(T,"MIX",rp(T,nz(T,1.9,7,uv),.38,.62),(.150,.112,.080,1),(.33,.255,.175,1)))
    b=hazy(T,c);h=M(T,"ADD",M(T,"MULTIPLY",M(T,"ADD",M(T,"MULTIPLY",bk,.0065),M(T,"ADD",M(T,"MULTIPLY",idc.outputs[2],.0025),M(T,"MULTIPLY",nz(T,60.,5,uv,None,.6),.0022))),near),M(T,"ADD",M(T,"MULTIPLY",nz(T,1.3,7,uv,None,.60),.050),M(T,"MULTIPLY",nz(T,.35,4,uv),.12)));bp=N(T,"Bump");bp.inputs["Distance"].default_value=1.;L(h,bp.inputs["Height"]);L(bp.outputs[0],b.inputs["Normal"]);b.inputs["Roughness"].default_value=.92;return m
def stone():
    m=bpy.data.materials.new("X_stone");T=nodes(m);L=T.links.new;isl=N(T,"NewGeometry").outputs["Random Per Island"];c=mix(T,"MIX",isl,(.38,.335,.265,1),(.70,.625,.505,1));c=mix(T,"MULTIPLY",rp(T,nz(T,1.1,8),.42,.66),c,(.70,.64,.56,1));c=mix(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,nz(T,1.,7,None,(2.2,2.2,.25),.65),.5,.7),.5),c,(.66,.59,.50,1));ao=N(T,"AmbientOcclusion",samples=3);ao.inputs["Distance"].default_value=.22;c=mix(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,ao.outputs["AO"],.80,.30),.8),c,(.26,.22,.18,1));zs=N(T,"SeparateXYZ");L(N(T,"NewGeometry").outputs["Position"],zs.inputs[0]);c=mix(T,"MIX",M(T,"MULTIPLY",rp(T,M(T,"MULTIPLY_ADD",nz(T,1.7,6),.9,zs.outputs[2]),1.15,.25),.6),c,(.25,.20,.145,1))
    b=hazy(T,c);bp=N(T,"Bump");bp.inputs["Distance"].default_value=.03;L(nz(T,5.,7),bp.inputs["Height"]);L(bp.outputs[0],b.inputs["Normal"]);return m
def stucco():
    """흰 회벽을 바른 벽돌 반기둥, 주두, 아치 테, 엔타블러처. 근거: 로마의 벽돌 반기둥 아치 회랑인 카스트렌세 경기장은 벽돌로 만든 세부 전체에 흰 스투코를 입혔다(Middleton 1892 II권, 원문 확인) C(비교 건물).
    낡은 정도와 벗겨진 자리는 X. 기둥은 titus.py의 UV로 높이를 읽는다"""
    m=bpy.data.materials.new("X_stucco");T=nodes(m);L=T.links.new;uv=N(T,"UVMap",uv_map="wall").outputs[0];sx=N(T,"SeparateXYZ");L(N(T,"NewGeometry").outputs["Position"],sx.inputs[0]);z=sx.outputs[2]
    c=mix(T,"MIX",rp(T,nz(T,.9,7,None,None,.62),.36,.66),(.68,.625,.525,1),(.53,.465,.37,1));c=mix(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,nz(T,1.,7,None,(3.2,3.2,.22),.66),.47,.68),.65),c,(.52,.46,.39,1))
    ao=N(T,"AmbientOcclusion",samples=3);ao.inputs["Distance"].default_value=.45;c=mix(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,ao.outputs["AO"],.92,.4),.6),c,(.42,.35,.29,1))
    ch=rp(T,M(T,"ADD",nz(T,1.5,8,None,None,.70),M(T,"MULTIPLY",rp(T,z,2.6,.3),.11)),.615,.635);row=N(T,"TexBrick",offset=.5)
    for k,x in(("Scale",1.),("Brick Width",.24),("Row Height",.052),("Mortar Size",.006),("Color1",(.31,.165,.10,1)),("Color2",(.45,.29,.18,1)),("Mortar",(.42,.35,.26,1))):row.inputs[k].default_value=x
    L(uv,row.inputs["Vector"]);c=mix(T,"MIX",ch,c,row.outputs["Color"]);c=mix(T,"MIX",M(T,"MULTIPLY",rp(T,M(T,"MULTIPLY_ADD",nz(T,.8,5),1.3,z),1.6,.4),.45),c,(.27,.21,.15,1))
    b=hazy(T,c);bp=N(T,"Bump");bp.inputs["Distance"].default_value=.04;L(M(T,"ADD",M(T,"MULTIPLY",ch,-.8),M(T,"MULTIPLY",nz(T,4.,6),.35)),bp.inputs["Height"]);L(bp.outputs[0],b.inputs["Normal"]);return m
def flat(name,col):m=bpy.data.materials.new(name);T=nodes(m);hazy(T,mix(T,"MIX",rp(T,nz(T,2.2,8,None,None,.7),.36,.64),(col[0]*.65,col[1]*.62,col[2]*.6,1),(*col,1)));return m
def roof():
    m=bpy.data.materials.new("X_roof");T=nodes(m);L=T.links.new;isl=N(T,"NewGeometry").outputs["Random Per Island"];c=mix(T,"MIX",isl,(.24,.115,.070,1),(.52,.315,.19,1));c=mix(T,"MIX",M(T,"MULTIPLY",rp(T,nz(T,1.3,7),.45,.66),.7),c,(.20,.165,.12,1));c=mix(T,"MULTIPLY",1.,c,mix(T,"MIX",N(T,"Attribute",attribute_name="tone").outputs["Fac"],(.50,.47,.45,1),(1.32,1.30,1.26,1)));hazy(T,c);return m
def slope():
    """비탈: 마른 풀, 푸른 풀, 드러난 흙. 'path'(오솔길)와 'wet'(골) 속성은 titus.py가 쓴다"""
    m=bpy.data.materials.new("X_slope");T=nodes(m);L=T.links.new;gg=N(T,"NewGeometry");at=lambda n:N(T,"Attribute",attribute_name=n).outputs["Fac"];path,wet=at("path"),at("wet");nn=N(T,"SeparateXYZ");L(gg.outputs["Normal"],nn.inputs[0])
    fine=nz(T,2.3,8,None,None,.7);mid=nz(T,.33,8,None,None,.62);big=nz(T,.045,5)
    dry=mix(T,"MIX",fine,(.205,.165,.080,1),(.375,.310,.170,1));gr=mix(T,"MIX",fine,(.075,.088,.032,1),(.165,.175,.070,1));c=mix(T,"MIX",rp(T,M(T,"ADD",M(T,"MULTIPLY",mid,.7),M(T,"ADD",M(T,"MULTIPLY",big,.5),M(T,"MULTIPLY",wet,.35))),.60,.82),dry,gr)
    so=mix(T,"MIX",nz(T,1.1,8,None,None,.7),(.215,.155,.100,1),(.405,.315,.215,1));bare=rp(T,M(T,"ADD",nz(T,.21,9,None,None,.68),M(T,"MULTIPLY",M(T,"SUBTRACT",.86,nn.outputs[2]),.9)),.57,.64);c=mix(T,"MIX",bare,c,so);c=mix(T,"MIX",rp(T,M(T,"MULTIPLY_ADD",nz(T,1.4,5),.5,path),.62,.92),c,mix(T,"MIX",.35,so,(.44,.36,.26,1)))
    c=mix(T,"MULTIPLY",rp(T,nz(T,5.5,7,None,None,.7),.42,.64),c,(.60,.60,.55,1))
    b=hazy(T,c);bp=N(T,"Bump");bp.inputs["Distance"].default_value=.35;L(M(T,"ADD",M(T,"MULTIPLY",nz(T,1.6,9,None,None,.65),.8),M(T,"MULTIPLY",nz(T,7.,5),.22)),bp.inputs["Height"]);L(bp.outputs[0],b.inputs["Normal"]);return m
def leaf(name,a,b_):
    m=bpy.data.materials.new(name);T=nodes(m);isl=N(T,"NewGeometry").outputs["Random Per Island"];ob=N(T,"ObjectInfo").outputs["Random"];c=mix(T,"MIX",M(T,"ADD",M(T,"MULTIPLY",isl,.55),M(T,"MULTIPLY",ob,.45)),a,b_);hazy(T,c,sh=(.22,));return m
def far_mats(AO,BO):
    D={"ground":ground(AO,BO),"wall_far":wall_far(),"brick":brick(),"arch":brick("X_brick_arch",True),"stone":stone(),"roof":roof(),"slope":slope(),"leaf":leaf("X_leaf",(.042,.056,.020,1),(.150,.170,.068,1)),"straw":leaf("X_straw",(.17,.16,.065,1),(.40,.33,.17,1))}
    D["stucco"]=stucco();D["cippus"]=cippus();D["rust"]=rust();D["iron"]=flat("X_iron",(.055,.045,.038));D["dust"]=flat("X_dust",(.36,.28,.19));D["roof_far"]=D["roof"];D["tree_far"]=D["leaf"];return D
