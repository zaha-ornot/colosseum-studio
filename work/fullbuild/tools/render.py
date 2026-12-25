"""python3 tools/render.py <카메라> <폭> <샘플> [novel]  -> build/r_<카메라>.png"""
import bpy,sys,math,os
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=sys.argv[1:]
CAM={ # 위치, 바라보는 곳, 렌즈(mm)
"1_ext":((128,-92,1.6),(48,-22,24),21),
"2_aerial":((165,-150,120),(0,5,5),35),
"3_arena":((-30,-6,1.0),(30,6,10.5),20),
"4_stands":((-54,-38,25.6),(16,10,8),20),
"5_facade":((112,-22,1.3),(74,-46,13),24)}
n=A[0];W=int(A[1]);S=int(A[2]);bpy.ops.wm.open_mainfile(filepath=R+"/build/blockout.blend");sc=bpy.context.scene
if "novel" in A:bpy.data.objects["velarium_hypothesis"].hide_render=True
if "nox" in A:
    for q in("X_fence","X_gates_quadrigas"):bpy.data.objects[q].hide_render=True
p,t,f=CAM[n];c=bpy.data.cameras.new("c");c.lens=f;c.clip_end=3000;o=bpy.data.objects.new("c",c);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler();sc.camera=o
w=bpy.data.worlds.new("w");sc.world=w;w.use_nodes=True;N=w.node_tree;k=N.nodes.new("ShaderNodeTexSky");k.sun_elevation=math.radians(38);k.sun_rotation=math.radians(float(os.environ.get("SUN","75")));k.sun_size=math.radians(.6);N.links.new(k.outputs[0],N.nodes["Background"].inputs[0]);N.nodes["Background"].inputs[1].default_value=.055
# 크기 비교용 사람(1.75 m)
if n in("3_arena","1_ext","5_facade"):
    q={"3_arena":[(-15,-1.2,-.593),(-8,3.5,-.593),(4,-5,-.593)],"1_ext":[(118,-82,-.45),(122,-78,-.45)],"5_facade":[(100,-28,-.45)]}[n]
    for x in q:
        bpy.ops.mesh.primitive_cylinder_add(radius=.22,depth=1.5,location=(x[0],x[1],x[2]+.75));bpy.ops.mesh.primitive_uv_sphere_add(radius=.125,location=(x[0],x[1],x[2]+1.62))
sc.render.engine="CYCLES";y=sc.cycles;__import__("device").setup(sc);y.samples=S;y.use_denoising=True;y.max_bounces=5;y.use_adaptive_sampling=True
sc.view_settings.view_transform="AgX"
sc.render.resolution_x=W;sc.render.resolution_y=W*9//16;sc.render.filepath=f"{R}/build/r_{n}.png";bpy.ops.render.render(write_still=True)
