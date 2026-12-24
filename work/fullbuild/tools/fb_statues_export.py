"""조각상과 받침의 언리얼용 내보내기(준비본). python3 tools/fb_statues_export.py -> build/usd/statues.usdc, statues_layout.json
메시는 한 벌씩만(고해상 6, 저해상 6, 받침 1), 자리는 배치표로. 자리 계산은 tools/statues.py를 그대로 불러 쓴다(식을 두 번 적지 않는다).
그 뒤: python tools/fb_usdcheck.py build/usd/statues.usdc --fix"""
import bpy,json,math,os,sys,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+"/tools")
bpy.ops.wm.read_factory_settings(use_empty=True);import statues
L=statues.build(2,81,lod="high");bpy.context.view_layer.update();lay=[]
SM=lambda n:"SM_"+n.split(".")[0]
for o in bpy.data.collections["X_statues"].objects:
    M=np.array(o.matrix_world);sc=np.linalg.norm(M[:3,:3],axis=0);assert np.ptp(sc)<1e-5 and np.linalg.det(M[:3,:3])>0 and abs(M[2,2]/sc[2]-1)<1e-6
    f,k=o.name.rsplit("_",2)[1:];y=math.degrees(math.atan2(M[1,0],M[0,0]));x,yy,z=M[:3,3]
    ped="pedestal" in o.name;mesh="SM_statue_pedestal" if ped else "SM_"+o.name[2:].rsplit("_",2)[0]
    lay.append(dict(mesh=mesh,**({} if ped else {"mesh_low":mesh+"_low"}),name=o.name,floor=int(f[1]),bay=int(k),blender_location_m=[round(float(c),5) for c in(x,yy,z)],blender_yaw_deg=round(y,5),ue_location_cm=[round(float(c),3) for c in(x*100,-yy*100,z*100)],ue_yaw_deg=round(-y,5),scale=round(float(sc.mean()),6)))
json.dump(dict(status="준비본",note="위치는 건물 원점 기준(구간 원점 아님). 메시의 앞은 로컬 -Y. ue_* 값은 언리얼에서 확인하지 못함. 상의 종류, 차례, 회전, 배율은 추정(X)",statues=sum("mesh_low" in x for x in lay),pedestals=sum("mesh_low" not in x for x in lay),instances=lay),open(R+"/build/usd/statues_layout.json","w"),ensure_ascii=False,indent=1)
for o in list(bpy.data.objects):bpy.data.objects.remove(o)
for m in list(bpy.data.meshes):bpy.data.meshes.remove(m)
with bpy.data.libraries.load(R+"/build/statues_cc0.blend",link=False) as (a,b):b.objects=[x for x in a.objects if x.startswith("statue_")]
sc_=bpy.context.scene;sc_.unit_settings.system="METRIC";sc_.unit_settings.scale_length=.01;stat=[]
for o in b.objects:
    m=o.data;n=len(m.vertices);co=np.empty(n*3,"f");m.vertices.foreach_get("co",co);W=np.array(o.matrix_world);assert np.allclose(W,np.eye(4)),o.name
    m.vertices.foreach_set("co",co*100);m.update();sc_.collection.objects.link(o);o.name=m.name=SM(o.name)
    if not m.uv_layers:   # 이음매 없는 상자 투영 UV(1 = 1 m)
        lv=np.empty(len(m.loops),"i");m.loops.foreach_get("vertex_index",lv);nr=np.empty(len(m.polygons)*3,"f");m.polygons.foreach_get("normal",nr);lt=np.empty(len(m.polygons),"i");m.polygons.foreach_get("loop_total",lt);ax=np.repeat(np.abs(nr.reshape(-1,3)).argmax(1),lt);p=co.reshape(-1,3)[lv]
        uv=np.where((ax==0)[:,None],p[:,[1,2]],np.where((ax==1)[:,None],p[:,[0,2]],p[:,[0,1]]));m.uv_layers.new(name="UVMap").data.foreach_set("uv",uv.astype("f").ravel())
    ped="pedestal" in o.name;q=bpy.data.materials.get("M_Travertine_Wall" if ped else "M_Marble_Statue") or bpy.data.materials.new("M_Travertine_Wall" if ped else "M_Marble_Statue");m.materials.clear();m.materials.append(q);m.polygons.foreach_set("material_index",np.zeros(len(m.polygons),"i"))
    lt=np.empty(len(m.polygons),"i");m.polygons.foreach_get("loop_total",lt);stat.append((o.name,n,int((lt-2).sum())))
bpy.data.orphans_purge()
bpy.ops.wm.usd_export(filepath=R+"/build/usd/statues.usdc",export_animation=False,export_uvmaps=True,rename_uvmaps=True,export_normals=True,export_materials=True,generate_preview_surface=False,use_instancing=False,convert_orientation=False,root_prim_path="/Colosseum",triangulate_meshes=True,convert_scene_units="METERS",export_custom_properties=False,export_lights=False,export_cameras=False,convert_world_material=False)
json.dump(stat,open(R+"/build/usd/statues_stat.json","w"));print(len(lay),"자리",stat)
