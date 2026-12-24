"""원경 재질(벽돌, 아치 벽돌, 돌, 기와, 비탈, 잎). render_looktest.py에서 분리했다.
쓰는 법: import far_mats; FM=far_mats.far_mats(AO,BO)  -> {이름: 재질}
근거(자세한 출처는 titus.py 머리말):
- 벽돌 두께 3.6~4.2 cm, 길이 25~29 cm, 가로 줄눈 1.3~1.8 cm(도미티아누스 때 값, 티투스 때 두께는 3.7~4.1 cm). Van Deman 1912, 411~413쪽(원문 확인) C
- 티투스 때 벽 표면은 베스파시아누스 때와 같고, 그때는 수평 큰벽돌 띠가 없다(같은 글 409~411쪽) -> 예전 재질의 띠를 뺐다
- 색: 네로 때 벽돌은 "붉은 노랑에서 노란 빨강, 얼룩지고 줄무늬"(406쪽), 아치용 큰 벽돌(bipedales)은 밝은 노랑(406, 417쪽) C
- 색의 수치, 얼룩의 크기와 세기, 비계 구멍 간격은 X(추정)
공기 원근: Koschmieder 식, 대비 2%가 남는 거리(시정)=3.91*k. 시정 15 km(맑은 날, X) -> k=3800 m, 120 m에서 약 3%."""
import bpy,os
SCAN=os.environ.get("BRICKSCAN","1")=="1";SCANDIR=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/new_assets/church_bricks_03";SCANK=(3.383,5.129,7.166,1)   # 스캔 평균색의 역수
WB=float(os.environ.get('WALLBAND','1'))   # 켜 묶음 색 차이의 세기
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
    """용암석 포장: 크기 0.5~1.4 m를 섞은 배치(plaza.py가 만든 무늬: 높이, 돌 번호 색, 이음까지 거리), 좁게 맞물린 이음(Middleton 1892), 닳은 모서리, 드물게 흙이 찬 벌어진 자리, 바퀴와 발에 닳아 반들거리는 윗면. 바깥은 흙"""
    import plaza;d=plaza.tex()
    m=bpy.data.materials.new("X_ground");T=nodes(m);L=T.links.new;P=N(T,"NewGeometry").outputs["Position"];mp=N(T,"Mapping");mp.inputs["Scale"].default_value=(1/plaza.TL,)*3;L(P,mp.inputs[0])
    def im(f):
        i=N(T,"TexImage",interpolation="Cubic" if f=="h" else "Linear");i.image=bpy.data.images.load(d+f+"2.png",check_existing=True);i.image.colorspace_settings.name="Non-Color";L(mp.outputs[0],i.inputs[0]);return i.outputs[0]
    sc_=N(T,"SeparateColor");L(im("id"),sc_.inputs[0]);r1,r2,e=sc_.outputs;hh=N(T,"SeparateColor");L(im("h"),hh.inputs[0])
    rd=N(T,"ValToRGB");q=rd.color_ramp.elements;q[0].color=(.046,.047,.049,1);q[1].color=(.190,.180,.162,1)
    for x_,c_ in((.35,(.078,.078,.079)),(.7,(.122,.118,.110))):z_=q.new(x_);z_.color=(*c_,1)
    L(r1,rd.inputs[0]);st_=mix(T,"MULTIPLY",1.,rd.outputs[0],mix(T,"MIX",r2,(.92,.98,1.05,1),(1.12,1.0,.88,1)))
    st_=mix(T,"MULTIPLY",.8,st_,mix(T,"MIX",rp(T,nz(T,6.,8,None,None,.7),.33,.67),(.66,.65,.64,1),(1.28,1.27,1.25,1)))                      # 돌 안의 얼룩
    top=rp(T,M(T,"MULTIPLY_ADD",nz(T,2.6,7,None,None,.68),.9,M(T,"SUBTRACT",e,.45)),.42,.85);st_=mix(T,"MIX",M(T,"MULTIPLY",top,.12),st_,(.27,.262,.245,1))      # 닳은 윗면
    st_=mix(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,nz(T,75.,3,None,None,.6),.58,.66),.7),st_,(.38,.37,.36,1))                                   # 용암의 작은 기포
    du=M(T,"MULTIPLY",rp(T,nz(T,.33,7,None,None,.62),.44,.68),.42);st_=mix(T,"MIX",du,st_,(.215,.172,.122,1))                                # 바람에 쌓인 흙먼지
    so=mix(T,"MIX",nz(T,5.,7,None,None,.7),(.085,.062,.042,1),(.215,.165,.112,1));st_=mix(T,"MIX",M(T,"MULTIPLY",rp(T,e,.44,.24),.55),st_,(.052,.044,.036,1));jm=rp(T,M(T,"MULTIPLY_ADD",nz(T,14.,4),.03,M(T,"SUBTRACT",e,.015)),.215,.245)      # e: 이음까지 거리/0.1 m + 0.2, 0.2보다 작으면 벌어진 자리
    st_=mix(T,"MIX",jm,mix(T,"MIX",rp(T,e,.17,.215),so,(.030,.024,.018,1)),st_)
    ea=mix(T,"MIX",rp(T,nz(T,.05),.3,.7),(.36,.285,.185,1),(.25,.215,.135,1));ea=mix(T,"MULTIPLY",rp(T,nz(T,1.7,9,None,None,.72),.38,.62),ea,(.62,.58,.52,1));dst=N(T,"VectorMath",operation="LENGTH");dv=N(T,"VectorMath",operation="DIVIDE");dv.inputs[1].default_value=(AO+72,BO+72,1e9);L(P,dv.inputs[0]);L(dv.outputs[0],dst.inputs[0]);f=rp(T,M(T,"MULTIPLY_ADD",nz(T,.12),.25,M(T,"SUBTRACT",dst.outputs["Value"],.12)),.97,1.05)
    b=hazy(T,mix(T,"MIX",f,st_,ea));bp=N(T,"Bump");bp.inputs["Distance"].default_value=1.;k_=M(T,"SUBTRACT",1.,f);L(M(T,"MULTIPLY",M(T,"ADD",M(T,"ADD",M(T,"MULTIPLY",hh.outputs[0],M(T,"MULTIPLY_ADD",N(T,"Attribute",attribute_name="chip").outputs["Fac"],-.10,.13)),M(T,"ADD",M(T,"MULTIPLY",nz(T,4.5,9,None,None,.70),.020),M(T,"MULTIPLY",rp(T,nz(T,11.,6,None,None,.6),.56,.72),-.004))),M(T,"MULTIPLY",nz(T,75.,3,None,None,.6),.0022)),k_),bp.inputs["Height"]);L(bp.outputs[0],b.inputs["Normal"])
    ro_=M(T,"MULTIPLY_ADD",top,-.34,M(T,"MULTIPLY_ADD",nz(T,3.,6),.22,.60));ro_=M(T,"ADD",ro_,M(T,"MULTIPLY",du,.35));L(M(T,"MAXIMUM",ro_,M(T,"MULTIPLY",M(T,"SUBTRACT",1.,jm),.95)),b.inputs["Roughness"])      # 윗면은 반들, 모서리와 흙은 거칠게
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
def brick(name="X_brick",arch=False):
    """좌표는 titus.py가 만든 UV(미터): u는 벽을 따라, v는 높이. 아치 고리는 u가 호 길이, v가 반지름 방향"""
    m=bpy.data.materials.new(name);T=nodes(m);L=T.links.new;uv=N(T,"UVMap",uv_map="wall").outputs[0];sx=N(T,"SeparateXYZ");L(uv,sx.inputs[0]);u,v=sx.outputs[0],sx.outputs[1];tone=N(T,"Attribute",attribute_name="tone").outputs["Fac"];pz=N(T,"SeparateXYZ");L(N(T,"NewGeometry").outputs["Position"],pz.inputs[0])
    bk=N(T,"TexBrick",offset=.5)
    for k,x in(("Scale",1.),("Brick Width",.60 if arch else .28),("Row Height",.055),("Mortar Size",.0075),("Mortar Smooth",.2),("Bias",.0),("Color1",(.2,.2,.2,1)),("Color2",(.8,.8,.8,1)),("Mortar",(.5,.5,.5,1))):bk.inputs[k].default_value=x
    if arch:sw=N(T,"CombineXYZ");L(v,sw.inputs[0]);L(u,sw.inputs[1]);L(sw.outputs[0],bk.inputs["Vector"])
    else:L(uv,bk.inputs["Vector"])
    one=N(T,"RGBToBW");L(bk.outputs["Color"],one.inputs[0])
    if arch:c=mix(T,"MIX",one.outputs[0],(.43,.295,.160,1),(.565,.42,.245,1));c=mix(T,"MIX",M(T,"MULTIPLY",rp(T,nz(T,.8,4,uv),.45,.6),.6),c,(.40,.21,.12,1))
    else:
        # 벽돌 묶음마다 다른 색: 가로로 긴 줄무늬(가마와 재활용 벽돌의 섞임)
        b2=N(T,"TexBrick",offset=.37,offset_frequency=2,squash=.7,squash_frequency=3)
        for k,x in(("Scale",1.),("Brick Width",1.25),("Row Height",.165),("Mortar Size",0.),("Color1",(0,0,0,1)),("Color2",(1,1,1,1)),("Mortar",(.5,.5,.5,1))):b2.inputs[k].default_value=x
        L(uv,b2.inputs["Vector"]);w4=N(T,"RGBToBW");L(b2.outputs["Color"],w4.inputs[0]);s1=M(T,"ADD",M(T,"MULTIPLY",nz(T,1.,6,uv,(6.,8.,1),.75),.55),M(T,"MULTIPLY",w4.outputs[0],.16));s2=nz(T,1.,4,uv,(.38,.85,1),.66);t=M(T,"ADD",M(T,"ADD",M(T,"MULTIPLY",one.outputs[0],.55),.065),M(T,"ADD",M(T,"MULTIPLY",s1,1.25),M(T,"MULTIPLY",M(T,"SUBTRACT",s2,.12),.90)))
        rd=N(T,"ValToRGB");e=rd.color_ramp.elements;e[0].position=.70/1.6;e[0].color=(.195,.105,.068,1);e[1].position=1.42/1.6;e[1].color=(.525,.385,.250,1);q=e.new(.98/1.6);q.color=(.365,.210,.128,1);q=e.new(1.18/1.6);q.color=(.440,.285,.177,1);L(M(T,"DIVIDE",t,1.6),rd.inputs[0]);c=rd.outputs[0]
        # 하루 작업 구획: 비계 단(약 1.4 m, X)과 길이 4~9 m로 나뉜 색 차이
        lift=M(T,"FLOOR",M(T,"DIVIDE",M(T,"MULTIPLY_ADD",nz(T,.13,2,uv),.5,v),1.42));wn=N(T,"TexWhiteNoise",noise_dimensions="1D");L(lift,wn.inputs["W"]);seg=M(T,"FLOOR",M(T,"DIVIDE",M(T,"MULTIPLY_ADD",wn.outputs["Value"],9.,M(T,"MULTIPLY_ADD",nz(T,.8,3,uv),.7,u)),6.4));cx=N(T,"CombineXYZ");L(lift,cx.inputs[0]);L(seg,cx.inputs[1]);w2=N(T,"TexWhiteNoise",noise_dimensions="3D");L(cx.outputs[0],w2.inputs["Vector"]);c=mix(T,"MULTIPLY",.8,c,mix(T,"MIX",w2.outputs["Value"],(.62,.58,.60,1),(1.32,1.29,1.22,1)))
        # 켜 묶음: 벽돌 묶음(가마, 해체한 기와)이 바뀔 때마다 4켜, 9켜 단위로 색이 바뀐다. 해가 정면이라 그림자가 없을 때도 읽히도록 색 자체의 차이로 준다(정도는 X)
        jw=N(T,"TexWhiteNoise",noise_dimensions="1D");L(M(T,"FLOOR",M(T,"DIVIDE",v,.055)),jw.inputs["W"]);jag=jw.outputs["Value"]   # 켜마다 끝이 들쭉날쭉
        def band(rows,ln,off,sd):
            wob=M(T,"MULTIPLY_ADD",nz(T,.25,2,uv),.05,v);r_=M(T,"FLOOR",M(T,"DIVIDE",wob,rows*.055));a_=N(T,"TexWhiteNoise",noise_dimensions="1D");L(M(T,"ADD",r_,sd),a_.inputs["W"]);x_=M(T,"DIVIDE",M(T,"MULTIPLY_ADD",a_.outputs["Value"],off,M(T,"MULTIPLY_ADD",nz(T,.9,3,uv),1.0,M(T,"MULTIPLY_ADD",jag,.34*ln,u))),ln);cc=N(T,"CombineXYZ");L(r_,cc.inputs[0]);L(M(T,"FLOOR",x_),cc.inputs[1]);cc.inputs[2].default_value=sd;w_=N(T,"TexWhiteNoise",noise_dimensions="3D");L(cc.outputs[0],w_.inputs["Vector"]);s_=N(T,"SeparateColor");L(w_.outputs["Color"],s_.inputs[0]);return s_.outputs
        b4=band(5,1.5,7.,3.);b9=band(13,3.1,11.,9.);b1=band(2,.55,5.,17.)
        c=mix(T,"MULTIPLY",WB*.62,c,mix(T,"MIX",b4[0],(.64,.62,.62,1),(1.32,1.32,1.28,1)));c=mix(T,"MULTIPLY",WB*.75,c,mix(T,"MIX",b9[0],(.66,.64,.64,1),(1.26,1.27,1.22,1)));c=mix(T,"MULTIPLY",WB*.30,c,mix(T,"MIX",b1[0],(.60,.58,.57,1),(1.38,1.38,1.34,1)))
        c=mix(T,"MIX",M(T,"MULTIPLY",M(T,"GREATER_THAN",b4[1],.88),WB*.32),c,(.56,.42,.27,1));c=mix(T,"MIX",M(T,"MULTIPLY",M(T,"GREATER_THAN",b9[1],.88),WB*.45),c,(.27,.150,.105,1))
        # 크고 불규칙한 보수 자리: 더 노랗거나 더 어두운 벽돌
        r1=rp(T,nz(T,.16,7,uv,(1,1.5,1),.6),.60,.625);c=mix(T,"MIX",M(T,"MULTIPLY",r1,.85),c,(.47,.33,.205,1));r2=rp(T,nz(T,.21,7,uv,(1.3,1,1),.6),.63,.65);c=mix(T,"MIX",M(T,"MULTIPLY",r2,.7),c,(.245,.135,.09,1))
        c=mix(T,"MULTIPLY",1.,c,mix(T,"MIX",tone,(.62,.60,.60,1),(1.38,1.36,1.30,1)))
        # 비계 구멍: 일부만 열려 있고 줄이 흐트러짐(간격 X)
        cell=N(T,"CombineXYZ");L(M(T,"FLOOR",M(T,"DIVIDE",u,2.6)),cell.inputs[0]);L(M(T,"FLOOR",M(T,"DIVIDE",v,1.42)),cell.inputs[1]);w3=N(T,"TexWhiteNoise",noise_dimensions="3D");L(cell.outputs[0],w3.inputs["Vector"]);wc=N(T,"SeparateColor");L(w3.outputs["Color"],wc.inputs[0])
        def at(x,p,c0,w):return M(T,"LESS_THAN",M(T,"ABSOLUTE",M(T,"SUBTRACT",M(T,"MULTIPLY",M(T,"FRACT",M(T,"DIVIDE",x,p)),p),c0)),w)
        ho=M(T,"MULTIPLY",M(T,"MULTIPLY",at(u,2.6,M(T,"MULTIPLY_ADD",wc.outputs[0],.45,1.05),.08),at(v,1.42,M(T,"MULTIPLY_ADD",wc.outputs[1],.05,.62),.08)),M(T,"LESS_THAN",wc.outputs[2],M(T,"MULTIPLY",rp(T,nz(T,.11,3,uv),.36,.58),.85)));c=mix(T,"MIX",M(T,"MULTIPLY",ho,.8),c,(.035,.025,.02,1))
        if SCAN:   # 스캔 벽돌(CC0, 평균색으로 나누어 결만 씀). 두 벌을 어긋나게 섞어 반복을 감춘다
            def tx(f,ox,oy):
                mp=N(T,"Mapping");mp.inputs["Scale"].default_value=(1/2.58,1/1.84,1);mp.inputs["Location"].default_value=(ox,oy,0);L(uv,mp.inputs[0]);i=N(T,"TexImage");i.image=bpy.data.images.load(f"{SCANDIR}/church_bricks_03_{f}_2k.jpg",check_existing=True);i.image.colorspace_settings.name="sRGB" if f=="diff" else "Non-Color";L(mp.outputs[0],i.inputs[0]);return i.outputs[0]
            fs=rp(T,nz(T,.7,4,uv),.46,.54);sc_=mix(T,"MIX",fs,tx("diff",0,0),tx("diff",.37,.5));c=mix(T,"MULTIPLY",.85,c,mix(T,"MULTIPLY",1.,sc_,SCANK));dh=N(T,"RGBToBW");L(mix(T,"MIX",fs,tx("disp",0,0),tx("disp",.37,.5)),dh.inputs[0]);SH=dh.outputs[0]
    # 줄눈과 석회 앙금, 물때, 그을음
    c=mix(T,"MIX",M(T,"MULTIPLY",bk.outputs["Fac"],.55 if arch or not SCAN else 0.),c,(.40,.33,.25,1));c=mix(T,"MIX",M(T,"MULTIPLY",rp(T,nz(T,1.6,8,uv,None,.68),.54,.74),.30),c,(.47,.36,.25,1))
    if not arch:   # 처마 밑 빗물 자국: 갓돌 이음에서 시작해 길이가 제각각인 어두운 줄과 석회 줄
        dn=M(T,"SUBTRACT",17.35,v);wu=N(T,"CombineXYZ");L(M(T,"MULTIPLY_ADD",nz(T,.9,3,uv),.35,u),wu.inputs[0]);L(M(T,"MULTIPLY",v,.05),wu.inputs[1]);kd=nz(T,2.1,4,wu.outputs[0],None,.62);ln=nz(T,.55,3,wu.outputs[0]);reach=M(T,"MULTIPLY_ADD",rp(T,ln,.36,.68),9.5,.5);fade=rp(T,M(T,"DIVIDE",dn,reach),1.,.05);on_=M(T,"MULTIPLY",M(T,"GREATER_THAN",dn,-.4),fade)
        c=mix(T,"MULTIPLY",M(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,kd,.47,.62),on_),.78),c,(.36,.35,.345,1));c=mix(T,"MIX",M(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,kd,.40,.33),on_),.42),c,(.62,.54,.43,1))
        c=mix(T,"MULTIPLY",M(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,dn,1.3,.0),M(T,"GREATER_THAN",dn,-.4)),.5),c,(.45,.41,.38,1))
    ru=M(T,"MULTIPLY",rp(T,nz(T,1.,7,uv,(1.7,.085,1),.65),.50,.70),rp(T,nz(T,.09,3,uv),.40,.58));c=mix(T,"MULTIPLY",M(T,"MULTIPLY",M(T,"MULTIPLY",ru,M(T,"MULTIPLY_ADD",rp(T,pz.outputs[2],8.,17.5),.85,.15)),.62),c,(.42,.40,.39,1))
    c=mix(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,nz(T,.55,8,uv,None,.66),.46,.66),.55),c,(.62,.57,.53,1))
    ao=N(T,"AmbientOcclusion",samples=3);ao.inputs["Distance"].default_value=1.6;c=mix(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,ao.outputs["AO"],.95,.35),.55),c,(.45,.41,.38,1))
    base=M(T,"MULTIPLY",rp(T,M(T,"MULTIPLY_ADD",nz(T,.5,6,uv),2.6,pz.outputs[2]),3.0,.9),.72);c=mix(T,"MIX",base,c,mix(T,"MIX",rp(T,nz(T,1.9,7,uv),.38,.62),(.150,.112,.080,1),(.33,.255,.175,1)))
    b=hazy(T,c);h=M(T,"ADD",M(T,"MULTIPLY",bk.outputs["Fac"],-.012) if arch or not SCAN else M(T,"MULTIPLY",SH,.022),M(T,"MULTIPLY",nz(T,2.4,9,uv,(1,2.2,1),.7),.075));h=M(T,"ADD",h,M(T,"MULTIPLY",nz(T,.35,4,uv),.26));bp=N(T,"Bump");bp.inputs["Distance"].default_value=1.;L(h,bp.inputs["Height"]);L(bp.outputs[0],b.inputs["Normal"]);return m
def stone():
    m=bpy.data.materials.new("X_stone");T=nodes(m);L=T.links.new;isl=N(T,"NewGeometry").outputs["Random Per Island"];c=mix(T,"MIX",isl,(.47,.40,.305,1),(.68,.605,.485,1));c=mix(T,"MULTIPLY",rp(T,nz(T,1.1,8),.42,.66),c,(.70,.64,.56,1));c=mix(T,"MULTIPLY",M(T,"MULTIPLY",rp(T,nz(T,1.,7,None,(2.2,2.2,.25),.65),.5,.7),.5),c,(.66,.59,.50,1));zs=N(T,"SeparateXYZ");L(N(T,"NewGeometry").outputs["Position"],zs.inputs[0]);c=mix(T,"MIX",M(T,"MULTIPLY",rp(T,M(T,"MULTIPLY_ADD",nz(T,1.7,6),.9,zs.outputs[2]),1.15,.25),.6),c,(.25,.20,.145,1))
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
