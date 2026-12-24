"""전체가 보이는 시험 렌더(간략 재질, LOD1, 준비본): python3 tools/fb_render.py <aerial|ground> <폭> <샘플> -> build/fbprep_<이름>.png"""
import bpy,sys,os,glob,math
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));n,W,S=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);LOD=os.environ.get("LOD","1")
bpy.ops.wm.open_mainfile(filepath=R+"/build/"+os.environ.get("BLK","fb_blockout")+".blend");sc=bpy.context.scene
DROP=("facade_L","entab_","half_columns","pedestals","L4_","shields","corbels","masts","stylobate","pavement","X_")
for o in list(bpy.data.objects):
    if o.name.startswith(DROP):bpy.data.objects.remove(o)
for f in sorted(glob.glob(R+f"/build/fb_s*_lod{LOD}.blend")):
    with bpy.data.libraries.load(f) as(a,b):b.objects=a.objects
    for o in b.objects:sc.collection.objects.link(o)
C={"trav":(.60,.52,.41,1),"trav_floor":(.50,.45,.37,1),"bronze":(.45,.28,.08,1),"wood":(.25,.14,.07,1),"stucco":(.45,.10,.06,1),"joint_dark":(.055,.045,.035,1)};k_={}
def mat(k):
    if k in k_:return k_[k]
    m=k_[k]=bpy.data.materials.new("P_"+k);m.use_nodes=True;T=m.node_tree;b=T.nodes["Principled BSDF"];b.inputs["Base Color"].default_value=C[k];b.inputs["Roughness"].default_value=.85
    if k.startswith("trav"):
        at=T.nodes.new("ShaderNodeAttribute");at.attribute_name="sid";h=T.nodes.new("ShaderNodeHueSaturation");h.inputs["Color"].default_value=C[k];q=T.nodes.new("ShaderNodeMath");q.operation="MULTIPLY_ADD";q.inputs[1].default_value=.28;q.inputs[2].default_value=.86;T.links.new(at.outputs["Fac"],q.inputs[0]);T.links.new(q.outputs[0],h.inputs["Value"]);T.links.new(h.outputs[0],b.inputs["Base Color"])
    return m
for o in bpy.data.objects:
    if o.type=="MESH" and o.name.startswith("FB"):
        o.material_slots[0].link="OBJECT";o.material_slots[0].material=mat((o.data.materials[0].name if o.data.materials[0] else "trav").split(".")[0])
CAM={"aerial":((165,-150,120),(0,5,5),35),"ground":((150,-62,1.7),(60,-14,22),26)};p,t,f=CAM[n];c=bpy.data.cameras.new("c");c.lens=f;c.clip_end=3000;o=bpy.data.objects.new("c",c);sc.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat("-Z","Y").to_euler();sc.camera=o
w=bpy.data.worlds.new("w");sc.world=w;w.use_nodes=True;N=w.node_tree;k=N.nodes.new("ShaderNodeTexSky");k.sun_elevation=math.radians(38);k.sun_rotation=math.radians(75);N.links.new(k.outputs[0],N.nodes["Background"].inputs[0]);N.nodes["Background"].inputs[1].default_value=.055
sc.render.engine="CYCLES";y=sc.cycles;y.samples=S;y.use_denoising=True;y.max_bounces=4;sc.view_settings.view_transform="AgX";sc.render.resolution_x=W;sc.render.resolution_y=W*9//16;sc.render.filepath=f"{R}/build/fbprep_{n}.png";bpy.ops.render.render(write_still=True)
