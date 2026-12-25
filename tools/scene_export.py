"""전체 전경 장면을 공용 3D 라이브러리용으로 내보낸다(모양은 새로 만들지 않고 있는 장면을 옮기기만 한다). LIBSRC 폴더에 src_full.blend 가 있어야 한다.
  save    build/full_lod1.blend 를 fgnd 그림과 같은 설정으로 꾸며 LIBSRC/src_full.blend 로 저장
  pack    그림을 넣어 압축하고 scenes/ 아래 95 MB씩 나눠 저장(합치는 법은 scenes/README.md)
  bake 부분이름…   계산식 재질을 그림으로 굽고 GLB 저장(부분은 P)
  look 폴더 [이름…]   저장한 GLB 확인용 그림"""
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
"land":dict(rx=r"^X_(ground|dust|southwest_ground|oppius)_est",tri=120000,px=4096),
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
    D.batch_remove([o for o in D.objects if o not in keep and (o.type!="MESH" or far.match(o.name) or o.hide_render)]);D.batch_remove([m for m in D.meshes if not m.users])
    tris=lambda me:(me.calc_loop_triangles(),len(me.loop_triangles))[1]
    N=[]   # 굳힌 사본. 물체마다 줄여야 무늬 좌표(flat)와 재질 자리가 섞이지 않는다
    tot=sum(tris(o.data) for o in L);r=a["tri"]/tot
    for o in L:
        q=o.copy();q.data=o.data.copy();sc.collection.objects.link(q);q.data.transform(o.matrix_world);q.matrix_world.identity();q.hide_render=False;n=tris(q.data)
        k=min(1,r*(.45 if "capitals" in o.name else 1.15)) if n>400 else 1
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
if __name__=="__main__":
    c=sys.argv[1]
    if c=="save":save()
    elif c=="pack":pack()
    elif c=="bake":[bake(p) for p in sys.argv[2:] or P]
