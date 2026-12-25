"""전체 전경 장면을 공용 3D 라이브러리용으로 내보낸다(모양은 새로 만들지 않고 있는 장면을 옮기기만 한다). LIBSRC 폴더에 src_full.blend 가 있어야 한다.
  save    build/full_lod1.blend 를 fgnd 그림과 같은 설정으로 꾸며 LIBSRC/src_full.blend 로 저장
  pack    그림을 넣어 압축하고 scenes/ 아래 95 MB씩 나눠 저장(합치는 법은 scenes/README.md)
  bake 부분이름…   계산식 재질을 그림으로 굽고 GLB 저장(부분은 P)
  models [이름…]   구운 부분을 라이브러리 모델로 묶기
  props   조각상, 받침, 경계석을 자리마다 놓은 모델
  scenes  library/assets3d/scenes/<이름>/scene.json
그다음 library_export.py 의 preview, look, list 를 쓴다."""
import hashlib,json,math,os,re,struct,sys,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from library_export import R,LIB,SRC,CC,A,label
FULL=SRC+"/src_full.blend"
HIDE="[setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('velarium')]"
CAMS="fair=(Vector((152.6,-133.1,56.2)),Vector((10,-9,14)),31.5,1.78),fgnd=(Vector((146,-66,1.7)),Vector((58,-22,21)),22,1.5),finn=(Vector((128,-112,132)),Vector((4,-4,4)),27,1.6)"
EXT=r"^FB(\d\d)-"
def ext(q,up):return dict(kind="건물",sec=(q*20+2,q*20+21),z=(22.4,99) if up else (-9,22.4),rx=EXT,tri=150000,px=2048)
P={**{f"ext{q}{'ab'[u]}":ext(q,u) for q in range(4) for u in(0,1)},
"cavea":dict(rx=r"^(seats_est|cavea_core|vomitoria|baltei_est|podium|arena_floor)",tri=400000,px=4096),
"inner":dict(rx=r"^(ligneis|portico|wall2|wall3|vault_|floor_|inner4|corridor|pier)",tri=200000,px=2048),
"plaza":dict(rx=r"^X_selce_est",tri=350000,px=4096),
"land":dict(rx=r"^X_(ground|dust|southwest_ground|oppius)_est",tri=120000,px=4096,ring=(190,9e9)),"land0":dict(rx=r"^X_(ground|dust|southwest_ground|oppius)_est",tri=120000,px=4096,ring=(0,190)),
"near":dict(rx=r"^X_(palatine|caelian)_",tri=60000,px=2048),
"awning":dict(rx=r"^velarium",tri=83000,px=2048)}
def save():
    import subprocess
    f=R+"/tools/render_looktest.py";s=f"""import sys,os
sys.argv=['render_looktest.py','fgnd','1600','24'];f={f!r};sys.path.insert(0,os.path.dirname(f));s=open(f,encoding='utf-8').read();i=s.index('bpy.ops.render.render(write_still=True)')
exec(compile(s[:i].removesuffix('if mixf<=0:')+{f"bpy.ops.wm.save_as_mainfile(filepath={FULL!r},compress=True)"!r},f,'exec'),dict(__name__='__main__',__file__=f))"""
    subprocess.run([sys.executable,"-W","ignore","-c",s],check=True,cwd=R,env={**os.environ,"VARY":"1.7","BLEND":"full_lod1","AGE":"1.35","CITY":"1","STAT":"0,79","SKYCAM":"1.8","SUNC":"(1,.84,.64)","SUN":"50","ELEV":"30","CAM":f"CAM.update({CAMS});{HIDE}"})
def pack():
    import bpy;from mathutils import Vector
    bpy.ops.wm.open_mainfile(filepath=FULL);sc=bpy.context.scene;sc.camera.name="cam_ground"
    for n,(p,q,f,ar) in eval(f"dict({CAMS})").items():
        if n=="fgnd":continue
        c=bpy.data.cameras.new(n);c.lens=f;c.clip_end=3000;o=bpy.data.objects.new(dict(fair="cam_air",finn="cam_inside")[n],c);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(q-p).to_track_quat("-Z","Y").to_euler()
    sc.render.filepath="//colosseum_full.png";bpy.ops.file.pack_all();t=SRC+"/colosseum_full.blend";bpy.ops.wm.save_as_mainfile(filepath=t,compress=True,copy=True)
    b=open(t,"rb").read();d=R+"/scenes";os.makedirs(d,exist_ok=True);n=95*10**6;L=[]
    for i in range(0,len(b),n):f=f"colosseum_full.blend.{i//n+1:03d}";open(f"{d}/{f}","wb").write(b[i:i+n]);L.append(f)
    print("SM",len(b),hashlib.sha256(b).hexdigest(),L,[(i.name,bool(i.packed_file)) for i in bpy.data.images])
def bake(part):
    import bpy,numpy as np
    from mathutils import Vector
    from PIL import Image
    from scipy.ndimage import distance_transform_edt
    a=P[part];T0=time.time();say=lambda *x:print(f"[{time.time()-T0:5.0f}s] SM",part,*x,flush=True)
    bpy.ops.wm.open_mainfile(filepath=FULL);sc=bpy.context.scene;D=bpy.data;L=[]
    def bb(o):c=np.array([o.matrix_world@Vector(b) for b in o.bound_box]);return c.min(0),c.max(0)
    for o in D.objects:
        if o.type!="MESH":continue
        m=re.match(a["rx"],o.name)
        if not m:continue
        if "sec" in a:
            s=int(m[1]);l,h=bb(o)
            if not(a["sec"][0]<=s<a["sec"][1] and a["z"][0]<=(l[2]+h[2])/2<a["z"][1]):continue
        L.append(o)
    assert L,part
    keep=set(L);far=re.compile(r"^X_(swveg|veg|wveg|bars|staple|collar)")
    bx=[bb(o) for o in L];lo=np.min([b[0] for b in bx],0)-2.5;hi=np.max([b[1] for b in bx],0)+2.5   # 그늘 계산에는 2.5 m 안의 이웃만 남긴다(메모리)
    away=lambda o:(bb(o)[1]<lo).any() or (bb(o)[0]>hi).any()
    D.batch_remove([o for o in D.objects if o not in keep and (o.type!="MESH" or far.match(o.name) or o.hide_render or away(o))]);D.batch_remove([m for m in D.meshes if not m.users])
    tris=lambda me:(me.calc_loop_triangles(),len(me.loop_triangles))[1]
    N=[]   # 굳힌 사본. 물체마다 줄여야 무늬 좌표(flat)와 재질 자리가 섞이지 않는다
    tot=sum(tris(o.data) for o in L);r=a["tri"]/tot
    for o in L:
        q=o.copy();q.data=o.data.copy();sc.collection.objects.link(q);q.data.transform(o.matrix_world);q.matrix_world.identity();q.hide_render=False;n=tris(q.data)
        if "ring" in a:   # 가까운 땅과 먼 땅을 나눠 가까운 쪽에 그림을 더 쓴다
            import bmesh;b=bmesh.new();b.from_mesh(q.data);bmesh.ops.delete(b,geom=[f for f in b.faces if not a["ring"][0]<=f.calc_center_median().xy.length<a["ring"][1]],context="FACES");b.to_mesh(q.data);b.free();n=tris(q.data)
            if not n:D.objects.remove(q);continue
        if "sec" in a:   # 외벽: 거의 한 평면인 면만 합치고(모양 유지) 기둥머리만 크게 줄인다. 고르게 줄이면 벽돌이 부서진다
            bpy.context.view_layer.objects.active=q;d=q.modifiers.new("p","DECIMATE");d.decimate_type="DISSOLVE";d.angle_limit=math.radians(3);bpy.ops.object.modifier_apply(modifier="p");d=q.modifiers.new("t","TRIANGULATE");bpy.ops.object.modifier_apply(modifier="t")
            k=min(1,(12000 if "capitals_L2" in o.name else 1600)/tris(q.data)) if "capital" in o.name else 1
        else:k=min(1,r*1.15) if n>400 else 1
        if k<.98:
            bpy.context.view_layer.objects.active=q;d=q.modifiers.new("d","DECIMATE");d.ratio=k;bpy.ops.object.modifier_apply(modifier="d")
        N.append(q)
    for o in L:D.objects.remove(o)
    for o in D.objects:o.select_set(o in N)
    bpy.context.view_layer.objects.active=N[0]
    if len(N)>1:bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active;o.name=part;say("줄임",tot,"->",tris(o.data))
    while o.data.uv_layers:o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.shade_smooth();o.data.set_sharp_from_angle(angle=math.radians(35))
    bpy.ops.object.mode_set(mode="EDIT");bpy.ops.mesh.select_all(action="SELECT");bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=0.,area_weight=.2,scale_to_bounds=False);bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=1.2/a["px"],margin_method="ADD",rotate=True,shape_method="AABB");bpy.ops.object.mode_set(mode="OBJECT");say("펼침")
    sc.render.engine="CYCLES";cy=sc.cycles;cy.device="CPU";cy.samples=int(os.environ.get("SPP","2"));cy.use_adaptive_sampling=False;cy.use_denoising=False;px=a["px"];TX={}
    for kind in("normal","color"):
        im=D.images.new(kind,px,px,alpha=True,float_buffer=False);im.generated_color=(0,0,0,0);im.colorspace_settings.name="sRGB" if kind=="color" else "Non-Color"
        for m in{s.material for s in o.material_slots if s.material}:
            T=m.node_tree;t=T.nodes.new("ShaderNodeTexImage");t.image=im;T.nodes.active=t
            for x in T.nodes:x.select=x==t
            if kind=="color":
                b=next(q for q in T.nodes if q.type=="BSDF_PRINCIPLED");e=T.nodes.new("ShaderNodeEmission");i=b.inputs["Base Color"]
                if i.links:T.links.new(i.links[0].from_socket,e.inputs[0])
                else:e.inputs[0].default_value=i.default_value
                for u in [u for u in T.nodes if u.type=="OUTPUT_MATERIAL"]:
                    T.links.new(e.outputs[0],u.inputs[0])
                    for l in list(u.inputs["Displacement"].links):T.links.remove(l)
        for q in D.objects:q.select_set(q==o)
        bpy.ops.object.bake(type="NORMAL" if kind=="normal" else "EMIT",use_selected_to_active=False,margin=0,use_clear=True,normal_space="TANGENT")
        v=np.empty(px*px*4,"f");im.pixels.foreach_get(v);v=v.reshape(px,px,4);bad=v[...,3]<.5;say("구움",kind,"빈 곳",round(float(bad.mean()),3))
        i=distance_transform_edt(bad,return_distances=False,return_indices=True);v=v[i[0],i[1],:3];f=f"T_colo_full_{part}_{'BC' if kind=='color' else 'N'}.jpg"
        Image.fromarray((np.clip(v[::-1],0,1)*255+.5).astype("u1")).save(f"{LIB}/textures/{f}",quality=92,subsampling=0);TX[kind]=f
    o.data.materials.clear();m=D.materials.new("M_colo_full_"+part);o.data.materials.append(m);os.makedirs(SRC+"/full",exist_ok=True)
    for q in D.objects:q.select_set(q==o)
    g=f"{SRC}/full/{part}.glb";bpy.ops.export_scene.gltf(filepath=g,export_format="GLB",use_selection=True,export_yup=True,export_materials="EXPORT",export_image_format="NONE",export_animations=False,export_attributes=False)
    json.dump(dict(tx=TX,tri=tris(o.data)),open(f"{SRC}/full/{part}.json","w"));say("완료",tris(o.data),round(os.path.getsize(g)/1e6),"MB")
# 라이브러리 모델: 구운 부분을 묶은 것, 또는 이미 있는 모델을 여러 자리에 놓은 것
M={"SM_colo_full_exterior_A":["ext0a","ext0b","ext1a","ext1b"],"SM_colo_full_exterior_B":["ext2a","ext2b","ext3a","ext3b"],"SM_colo_full_interior":["cavea","inner"],"SM_colo_full_awning":["awning"],"SM_colo_full_plaza":["plaza"],"SM_colo_full_land":["land0","land"],"SM_colo_full_hills":["near"]}
def rdglb(p):b=open(p,"rb").read();n=struct.unpack_from("<I",b,12)[0];return json.loads(b[20:20+n]),b[28+n:28+n+struct.unpack_from("<I",b,20+n)[0]]
def wrglb(p,J,B):
    J["buffers"]=[dict(byteLength=len(B))];j=json.dumps(J,ensure_ascii=False,separators=(",",":")).encode();j+=b" "*(-len(j)%4);B+=b"\0"*(-len(B)%4);os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p,"wb").write(struct.pack("<4sII",b"glTF",2,28+len(j)+len(B))+struct.pack("<II",len(j),0x4E4F534A)+j+struct.pack("<II",len(B),0x4E4942)+B)
def merge(src):
    """GLB 여럿의 메시를 한 파일에 모은다. src: [(경로, 재질 바꿀 그림 또는 None)]. 돌려주는 것: J(노드 없음), 버퍼, 파일마다 메시 번호와 원래 노드 변환"""
    O=dict(asset=dict(version="2.0"),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],textures=[],images=[],samplers=[dict(magFilter=9729,minFilter=9987)],accessors=[],bufferViews=[]);B=b"";idx=[]
    for p,tx in src:
        J,b=rdglb(p);v0,a0,m0,t0,i0=len(O["bufferViews"]),len(O["accessors"]),len(O["materials"]),len(O["textures"]),len(O["images"]);B+=b"\0"*(-len(B)%4)
        for v in J["bufferViews"]:v["byteOffset"]=v.get("byteOffset",0)+len(B);v["buffer"]=0;O["bufferViews"].append(v)
        B+=b
        for a in J["accessors"]:a["bufferView"]+=v0;O["accessors"].append(a)
        if tx:
            f=lambda n:(O["images"].append(dict(uri="../../../textures/"+n,mimeType="image/jpeg",name=n[:-4])),O["textures"].append(dict(sampler=0,source=len(O["images"])-1)),dict(index=len(O["textures"])-1))[2]
            O["materials"].append(dict(name="M"+tx["color"][1:-7],pbrMetallicRoughness=dict(baseColorTexture=f(tx["color"]),metallicFactor=0,roughnessFactor=.85),normalTexture=f(tx["normal"]),doubleSided=True))
        else:
            O["images"]+=J["images"];O["textures"]+=[dict(sampler=0,source=x["source"]+i0) for x in J["textures"]]
            for m in J["materials"]:
                for x in(m["pbrMetallicRoughness"].get("baseColorTexture"),m["pbrMetallicRoughness"].get("metallicRoughnessTexture"),m.get("normalTexture")):
                    if x:x["index"]+=t0
                O["materials"].append(m)
        assert len(J["meshes"])==1 and not any(k in J["nodes"][0] for k in("translation","rotation","scale","matrix")),p
        for q in J["meshes"][0]["primitives"]:
            q["material"]=q.get("material",0)+m0;q["indices"]+=a0;q["attributes"]={k:v+a0 for k,v in q["attributes"].items()}
        O["meshes"].append(J["meshes"][0]);idx.append(len(O["meshes"])-1)
    return O,B,idx
def info(name,J,lo,hi):
    a=A[name];n=lambda i:sum(J["accessors"][q["indices"]]["count"]//3 for q in J["meshes"][i]["primitives"]);tri=sum(n(x["mesh"]) for x in J["nodes"]);rel=f"models/{a['kind']}/{name}"
    json.dump(dict(name=name,**label(name),kind=a["kind"],lods={"0":dict(file=f"{rel}/{name}.glb",triangles=tri)},license=a.get("lic") or CC,weak=a["weak"],source="colosseum-studio/tools/scene_export.py",size_m=[round(float(v),3) for v in(hi[0]-lo[0],hi[2]-lo[2],hi[1]-lo[1])]),open(f"{LIB}/{rel}/info.json","w",encoding="utf-8"),ensure_ascii=False,indent=1);print("SM",name,tri,round(os.path.getsize(f"{LIB}/{rel}/{name}.glb")/1e6,1),"MB",np_r(lo),np_r(hi))
np_r=lambda v:[round(float(x),2) for x in v]
def models(names):
    import numpy as np
    for name in names or M:
        O,B,I=merge([(f"{SRC}/full/{p}.glb",json.load(open(f"{SRC}/full/{p}.json"))["tx"]) for p in M[name]]);O["nodes"]=[dict(name=p,mesh=i) for p,i in zip(M[name],I)];O["scenes"][0]["nodes"]=list(range(len(I)))
        ac=[O["accessors"][q["attributes"]["POSITION"]] for m in O["meshes"] for q in m["primitives"]];wrglb(f"{LIB}/models/{A[name]['kind']}/{name}/{name}.glb",O,B);info(name,O,np.min([a["min"] for a in ac],0),np.max([a["max"] for a in ac],0))
def props():
    """조각상, 받침, 경계석: 라이브러리에 있는 가벼운 단계를 장면의 자리마다 놓는다(메시는 나눠 쓴다)"""
    import bpy,numpy as np;from mathutils import Matrix,Vector
    bpy.ops.wm.open_mainfile(filepath=FULL);D=bpy.data;C=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)));lod=lambda n,l:f"{LIB}/models/{A[n]['kind']}/{n}/{n}{f'_LOD{l}' if l else ''}.glb"
    V={i["id"]:i["value"] for i in json.load(open(R+"/reference/dimensions.json",encoding="utf-8"))["items"]};AO,BO=V["outer_major"]/2,V["outer_minor"]/2
    o=D.objects["X_pedestal_L2_5"];co=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]);c=(co.min(0)+co.max(0))/2;n=(c[0]/AO**2,c[1]/BO**2);yw=Matrix.Rotation(-math.pi/2-math.atan2(n[1],n[0]),4,"Z");w=np.array([(yw@Vector(p))[:] for p in co]);fin=Matrix.Translation(-Vector(((w[:,0].min()+w[:,0].max())/2,(w[:,1].min()+w[:,1].max())/2,w[:,2].min())))@yw;P5=o.matrix_world.inverted()@fin.inverted()
    ks=sorted({q.data.name for q in D.objects if q.name.split(".")[0]=="X_cippus_est"});W=[ks[1],ks[5],ks[9]]
    st,ci=[],[]
    for q in D.objects:
        if m:=re.match(r"X_statue_([A-F])_L",q.name):st.append((q.name,"ABCDEF".index(m[1]),q.matrix_world))
        elif q.name.startswith("X_pedestal_"):st.append((q.name,6,q.matrix_world@P5))
        elif q.name.split(".")[0]=="X_cippus_est":ci.append((q.name,W.index(q.data.name) if q.data.name in W else ks.index(q.data.name)%3,q.matrix_world@Matrix.Rotation(math.pi,4,"Z")))
    for name,src,L in(("SM_colo_full_statues",[lod(f"SM_colo_statue_{c}",2) for c in "ABCDEF"]+[lod("SM_colo_statue_pedestal",0)],st),("SM_colo_full_cippi",[lod(f"SM_colo_cippus_{c}",2) for c in "ABC"],ci)):
        O,B,I=merge([(p,None) for p in src]);lo,hi=np.full(3,1e9),np.full(3,-1e9)
        for nm,k,T in L:
            G=C@T@C.inverted();O["nodes"].append(dict(name=nm,mesh=I[k],matrix=[G[r][c] for c in range(4) for r in range(4)]));a=O["accessors"][O["meshes"][I[k]]["primitives"][0]["attributes"]["POSITION"]]
            for x in(0,1):
                for y in(0,1):
                    for z in(0,1):p=np.array((G@Vector(((a["min"],a["max"])[x][0],(a["min"],a["max"])[y][1],(a["min"],a["max"])[z][2])))[:]);lo=np.minimum(lo,p);hi=np.maximum(hi,p)
        O["scenes"][0]["nodes"]=list(range(len(L)));wrglb(f"{LIB}/models/{A[name]['kind']}/{name}/{name}.glb",O,B);info(name,O,lo,hi);print("SM 자리",name,len(L))
MEMO="보고서 전체뷰의 장면(본 장면은 저장소 scenes/colosseum_full.blend). 독립 검수 전이고 사용자 승인 전. 외벽 두 칸과 아레나의 합격(검수 25)은 이 전체 장면에 대한 것이 아니다. 웹용으로 면을 줄이고 재질을 그림으로 구웠으므로 가까이서는 원본을 쓴다. 나무와 덤불, 하늘과 해는 빠졌다. 주변 건물과 땅, 조각상의 배열, 관중석 일부, 차양의 줄과 천은 추정이다."
def scenes():
    y=lambda p:[round(p[0],2),round(p[2],2),round(-p[1],2)];sys.path.insert(0,R+"/tools")
    full=[f"{A[n]['kind']}/{n}" for n in("SM_colo_full_exterior_A","SM_colo_full_exterior_B","SM_colo_full_interior","SM_colo_full_statues","SM_colo_full_cippi","SM_colo_full_plaza","SM_colo_full_land","SM_colo_full_hills")]
    it=[dict(model=m,pos=[0,0,0],rot=0,scale=1) for m in full]+[dict(model="건물/SM_colo_titus_baths",pos=[46.9,-1.44,-180.93],rot=0,scale=1)]
    for t,p,q,x,w in(("콜로세움 전경",(146,-66,1.7),(58,-22,21),[],"차양을 걷은 상태."),("콜로세움 전경 (차양)",(152.6,-133.1,56.2),(10,-9,14),[dict(model="건물/SM_colo_full_awning",pos=[0,0,0],rot=0,scale=1)],"차양을 편 상태.")):
        d=f"{LIB}/scenes/{t}";os.makedirs(d,exist_ok=True);json.dump(dict(title=t,tags="콜로세움 로마 고대 경기장 전경 광장 외벽 관중석"+(" 차양" if x else ""),memo=f"{w} {MEMO}",project="colosseum-studio",camera=dict(pos=y(p),target=y(q)),items=it+x),open(d+"/scene.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
if __name__=="__main__":
    c=sys.argv[1]
    if c=="save":save()
    elif c=="pack":pack()
    elif c=="models":models(sys.argv[2:])
    elif c=="props":props()
    elif c=="scenes":scenes()
    elif c=="bake":[bake(p) for p in sys.argv[2:] or P]
