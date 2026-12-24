"""주두 하나만 흰 석고로 렌더해 도판과 나란히 비교한다: python3 tools/test_capital.py <3|4> <out.png>"""
import sys,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));WHICH=sys.argv[1];OUTF=sys.argv[2];sys.argv=["x","2","3"]
src=open(R+"/tools/build_looktest.py").read();src=src[:src.index("INNER=[")]
exec(compile(src.replace("__file__",repr(R+"/tools/build_looktest.py")),"b","exec"))
o=O["orders"] if "orders" in O else O
def find(x):
    if isinstance(x,dict):
        if "corinth" in x:yield x["corinth"]
        for y in x.values():yield from find(y)
    elif isinstance(x,list):
        for y in x:yield from find(y)
C=list(find(O))[int(WHICH)-3];g=G("t","trav");corinth(g,C,0,0,.05 if WHICH=="3" else .30,0,WHICH=="4");me=carve(g,"c");ob=bpy.data.objects.new("c",me);sc=bpy.context.scene;sc.collection.objects.link(ob)
print("삼각형",len(me.polygons)*2)
m=bpy.data.materials.new("p");m.use_nodes=True;m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.7,.68,.64,1);me.materials.clear();me.materials.append(m)
import math;H=C["h"]*P
c=bpy.data.cameras.new("c");c.type="ORTHO";c.ortho_scale=1.55;co=bpy.data.objects.new("c",c);co.location=(0,-6,H/2);co.rotation_euler=(math.pi/2,0,0);sc.collection.objects.link(co);sc.camera=co
l=bpy.data.lights.new("s","SUN");l.energy=3.4;l.angle=.01;lo=bpy.data.objects.new("s",l);lo.rotation_euler=(math.radians(48),0,math.radians(-42));sc.collection.objects.link(lo)
wd=bpy.data.worlds.new("w");wd.use_nodes=True;wd.node_tree.nodes["Background"].inputs[0].default_value=(.5,.55,.6,1);wd.node_tree.nodes["Background"].inputs[1].default_value=.7;sc.world=wd
sc.render.engine="CYCLES";sc.cycles.samples=16;sc.cycles.use_denoising=True;sc.render.resolution_x=800;sc.render.resolution_y=600;sc.render.filepath=OUTF;bpy.ops.render.render(write_still=True)
