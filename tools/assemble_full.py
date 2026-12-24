"""전체뷰용 조립(보고용 준비본): python3 tools/assemble_full.py -> build/full_lod1.blend
외벽 80칸 간략판(work/fullbuild/build/fb_s*_lod1.blend) + 안쪽은 비례 모형. 검수 대상이 아니다.
fb_s*_lod1.blend는 work/fullbuild/tools/fb_all.sh로 다시 만든다. 렌더는 render_looktest.py에 BLEND=full_lod1"""
import bpy,glob,os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=R+"/build/blockout.blend");sc=bpy.context.scene
DROP=("facade_L","entab_","half_columns","pedestals","L4_","shields","corbels","masts","stylobate","pavement","X_","cippi","ground","statue_placeholders","tribunes_estimate","parapets")
for o in list(bpy.data.objects):
    if o.name.startswith(DROP):bpy.data.objects.remove(o)
F=sorted(glob.glob(R+"/work/fullbuild/build/fb_s*_lod1.blend"));assert len(F)==16,F
for f in F:
    with bpy.data.libraries.load(f) as(a,b):b.objects=a.objects
    for o in b.objects:sc.collection.objects.link(o)
for D in(bpy.data.meshes,bpy.data.materials,bpy.data.node_groups):   # 주두는 다른 파일을 가리키므로 이 파일로 가져온다
    for x in list(D):
        if x.library:x.make_local()
base={}
for m in sorted(bpy.data.materials,key=lambda m:m.name):base.setdefault(m.name.split(".")[0],m)
for k,m in base.items():m.name=k
for o in bpy.data.objects:
    if o.type=="MESH":
        for i,m in enumerate(o.data.materials):
            if m:o.data.materials[i]=base[m.name.split(".")[0]]
for o in bpy.data.objects:
    if o.type!="MESH":continue
    if o.name=="floor_0":o.location.z-=.02
    elif o.name.startswith(("wall2_L1","wall3")):   # 바닥을 내린 만큼 벽 밑이 떠서 하늘이 비치지 않게 늘인다
        for v in o.data.vertices:
            if abs(v.co.z)<.001:v.co.z=-.06
base['marble'].use_nodes=True;base['marble'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.40,.355,.285,1)   # 전경에서 안쪽이 하얗게 뜨지 않게
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=R+"/build/full_lod1.blend",compress=True)
print(len(bpy.data.objects),"물체",sum(len(o.data.polygons) for o in bpy.data.objects if o.type=="MESH"),"면",sorted(base))
