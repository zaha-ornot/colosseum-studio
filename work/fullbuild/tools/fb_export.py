"""언리얼용 내보내기 시험(준비본). python3 tools/fb_export.py <blend이름|caps> [fbx] -> build/usd/<이름>.usdc
규칙: 1단위=1 cm를 정점에 굽고(배율 1), 위=Z, 오른손 좌표 그대로. 회전 없음. 원점은 구간마다 1 m 눈금에 맞춘 한 점.
UV0=칸 좌표를 면 방향으로 편 값(1 = 1 m, 정수만큼 당김), UV1=(돌 번호 난수, 벽면에서 깊이 m)."""
import bpy,json,math,os,sys,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));N=sys.argv[1];FBX="fbx" in sys.argv
DZ={"3":31.20,"4":44.98}   # 주두 원점: 기둥 축의 밑동
DC={"3":.37,"4":.58+20*.014776}
MN={"trav":"M_Travertine_Wall","trav_floor":"M_Travertine_Floor","bronze":"M_Bronze_Shield","wood":"M_Wood_Mast","stucco":"M_Stucco_Corridor","joint_dark":"M_Joint_Dark"}
caps=N.startswith("caps");src=f"fb_{N}.blend" if caps else N+".blend";bpy.ops.wm.open_mainfile(filepath=f"{R}/build/{src}");sc=bpy.context.scene
sys.path.insert(0,R+'/tools');from plan_curve import ring,tangent
if caps:   # 공유 주두: 메시만 한 벌
    part=next((x for x in sys.argv[2:] if x in("cap3","cap3a","cap3b","cap4")),None)   # 메모리 4 GB 안에서 끝나게 층별로 나눠 쓴다
    if part:
        [bpy.data.meshes.remove(m) for m in list(bpy.data.meshes) if not(m.name.startswith(part[:4]) and (len(part)==4 or (int(m.name[5])<3)==(part[4]=='a')))];N+="_"+part;bpy.data.orphans_purge()
    for m in list(bpy.data.meshes):
        c_=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',c_);c_=c_.reshape(-1,3);c_[:,2]-=DZ[m.name[3]];c_[:,1]-=DC[m.name[3]];m.vertices.foreach_set('co',c_.ravel());sc.collection.objects.link(bpy.data.objects.new("SM_"+m.name,m))
    org=None
else:
    lay=[];V={i['id']:i['value'] for i in json.load(open(R+'/reference/dimensions.json'))['items']};AO,BO=V['outer_major']/2,V['outer_minor']/2
    for o in list(bpy.data.objects):
        if "capital_L" in o.name:   # 배치만 따로 적는다(언리얼에서 인스턴스)
            # 원점은 기둥 축 위, 방향은 외벽 접선(plan_curve.py). 언리얼 인스턴스는 기울임을 못 가지므로 타원에서 다시 계산해 회전만 준다.
            M=np.array(o.matrix_world);k_=o.data.name[3];th=math.atan2(M[1,3]/BO,M[0,3]/AO);L_=[*map(float,ring(AO,BO,th,DC[k_])),M[2,3]+DZ[k_]];tn=tangent(AO,BO,th);skew=0.;b_yaw=math.degrees(math.atan2(M[1,0],M[0,0])-math.atan2(tn[1],tn[0]))
            lay.append(dict(mesh="SM_"+o.data.name,name=o.name,blender_location_m=[round(float(x),5) for x in L_],blender_yaw_deg=round(math.degrees(math.atan2(tn[1],tn[0])),5),ue_location_cm=[round(float(x),3) for x in(L_[0]*100,-L_[1]*100,L_[2]*100)],ue_yaw_deg=round(-math.degrees(math.atan2(tn[1],tn[0])),5),dropped_skew_deg=round(skew,3),blend_yaw_error_deg=round((b_yaw+180)%360-180,3)));bpy.data.objects.remove(o)
    a=np.concatenate([np.array(o.bound_box)[:,:2] for o in bpy.data.objects]);org=np.round((a.min(0)+a.max(0))/2);org=np.r_[org,0.]
    json.dump(dict(status="준비본",origin_m=org.tolist(),capitals=lay),open(f"{R}/build/usd/{N}_layout.json","w"),ensure_ascii=False,indent=1)
sc.unit_settings.system="METRIC";sc.unit_settings.scale_length=.01;stat=[]
for o in list(bpy.data.objects):
    m=o.data;n=len(m.vertices);co=np.empty(n*3,"f");m.vertices.foreach_get("co",co);co=co.reshape(-1,3).astype(float)
    f=np.empty(n*3,"f");m.attributes["flat"].data.foreach_get("vector",f);f=f.reshape(-1,3).astype(float);g=np.empty(n,"f");m.attributes["sid"].data.foreach_get("value",g)
    lv=np.empty(len(m.loops),"i");m.loops.foreach_get("vertex_index",lv);ls=np.empty(len(m.polygons),"i");lt=ls.copy();m.polygons.foreach_get("loop_start",ls);m.polygons.foreach_get("loop_total",lt)
    lp=np.repeat(np.arange(len(ls)),lt);p=f[lv];nx=np.empty((len(lv),3));nxt=np.arange(len(lv))+1;nxt[ls+lt-1]=ls;c=np.cross(p-p[ls][lp],p[nxt]-p[ls][lp]);nr=np.stack([np.bincount(lp,c[:,i],len(ls)) for i in range(3)],1);ax=np.abs(nr).argmax(1)[lp]
    p=p-[math.floor(f[:,0].min()),0,0];uv=np.where((ax==0)[:,None],p[:,[1,2]],np.where((ax==1)[:,None],p[:,[0,2]],p[:,[0,1]]))
    for a in("flat","sid"):m.attributes.remove(m.attributes[a])
    u0=m.uv_layers.new(name="UVMap");u0.data.foreach_set("uv",uv.astype("f").ravel());u1=m.uv_layers.new(name="UV1_stone");u1.data.foreach_set("uv",np.c_[g[lv],f[lv,1]].astype("f").ravel())
    if org is not None:co=co-org
    m.vertices.foreach_set("co",(co*100).astype("f").ravel());m.update()
    if org is not None:o.location=(org*100).tolist()
    if not caps:o.name="SM_"+o.name
    m.name=o.name;k=m.materials[0].name.split(".")[0];m.materials[0].name=MN.get(k,m.materials[0].name);stat.append((o.name,n,int((lt-2).sum())))
if not caps or "gauge" in sys.argv:   # 축 확인자: X 100, Y 200, Z 300 cm 막대
    v=[];F=[]
    for ax_,L in enumerate((100,200,300)):
        lo=np.full(3,-5.);hi=np.full(3,5.);hi[ax_]=L;k=len(v);v+=[(x,y,z) for x in(lo[0],hi[0]) for y in(lo[1],hi[1]) for z in(lo[2],hi[2])];F+=[tuple(k+i for i in q) for q in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]
    m=bpy.data.meshes.new("SM_AxisGauge_X100_Y200_Z300");m.from_pydata(v,[],F);sc.collection.objects.link(bpy.data.objects.new(m.name,m))
bpy.data.orphans_purge()
if FBX:bpy.ops.export_scene.fbx(filepath=f"{R}/build/usd/{N}.fbx",global_scale=1.,apply_unit_scale=True,axis_forward="-Y",axis_up="Z",mesh_smooth_type="FACE",use_tspace=False,object_types={"MESH"},bake_anim=False)
else:bpy.ops.wm.usd_export(filepath=f"{R}/build/usd/{N}.usdc",export_animation=False,export_uvmaps=True,rename_uvmaps=True,export_normals=True,export_materials=True,generate_preview_surface=False,use_instancing=False,convert_orientation=False,root_prim_path="/Colosseum",triangulate_meshes=True,convert_scene_units="METERS",export_custom_properties=False,export_lights=False,export_cameras=False,convert_world_material=False)
# Blender 5.3.1은 CENTIMETERS로 두면 장면 단위를 보지 않고 루트에 배율 100을 건다(시험에서 100배로 커짐). 그래서 METERS로 쓰고 fb_usdcheck.py --fix로 metersPerUnit만 0.01로 고친다.
json.dump(stat,open(f"{R}/build/usd/{N}_stat.json","w"));print(len(stat),"개",sum(x[2] for x in stat),"삼각형")
