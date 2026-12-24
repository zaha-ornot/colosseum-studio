"""공유 주두 묶음: AGE=1.35 python3 tools/fb_caps.py [변형 수] -> build/fb_caps_lod0.blend, _lod1.blend"""
import sys,os
NV=int((sys.argv[1:] or ["4"])[0]);sys.argv=[sys.argv[0],"2","6"]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import fb_patch
exec(compile(fb_patch.load(caps=True),"build_looktest(주두)","exec"),globals())
for v in range(NV):
    rng=np.random.default_rng([140,7,v])
    d=SB[2];g=G("t","trav");corinth(g,O["O3"]["corinth"],0,d,d+.05,CZ[2]-O["O3"]["corinth"]["h"]*P,False);carve(g,"raw").name=f"cap3_{v}"
    d=SB[3];g=G("t","trav");corinth(g,O["O4"]["corinth"],0,d+20*P,d+.05,Z["L4_cap"]-O["O4"]["corinth"]["h"]*P,True);carve(g,"raw").name=f"cap4_{v}"
for m in list(bpy.data.meshes):
    if m.name.startswith("cap") and "." not in m.name:m.use_fake_user=True
    else:bpy.data.meshes.remove(m)
bpy.ops.wm.save_as_mainfile(filepath=R+"/build/fb_caps_lod0.blend",compress=True)
for m in list(bpy.data.meshes):
    n=m.name;o=bpy.data.objects.new("x",m);bpy.context.scene.collection.objects.link(o);k=o.modifiers.new("d","DECIMATE");k.ratio=.005
    q=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(o);bpy.data.meshes.remove(m);q.name=n;q.name=n;q.use_fake_user=True;print(n,q.name,len(q.polygons))
bpy.ops.wm.save_as_mainfile(filepath=R+"/build/fb_caps_lod1.blend",compress=True)
