"""이음새 한 곳의 가까운 렌더(간략 재질, 준비본): python3 tools/fb_seamshot.py <경계 번호 7~82> <높이 m> [화면 폭 m]
-> build/fb_seam_<경계>.png  왼쪽 기둥을 숨긴 벽, 오른쪽 기둥이 있는 실제 모습. 작은 빨간 세모가 이음새 자리(아래쪽)."""
import bpy,bmesh,json,math,os,sys,numpy as np
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+"/tools");from plan_curve import ring
k,z=int(sys.argv[1]),float(sys.argv[2]);W=float((sys.argv[3:] or ["1.6"])[0]);LOD=os.environ.get("LOD","0")
V={i["id"]:i["value"] for i in json.load(open(R+"/reference/dimensions.json"))["items"]};AO,BO=V["outer_major"]/2,V["outer_minor"]/2;t=np.linspace(0,2*np.pi,40001);s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.c_[AO*np.cos(t),BO*np.sin(t)],axis=0).T))];PER=s[-1]
w=np.ones(80)*(PER-4*(V["entrance_w"]-V["arch_w"]))/80;w[::20]+=V["entrance_w"]-V["arch_w"];e=np.r_[0,np.cumsum(w)]-w[0]/2;E=e[k%80]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;C={"trav":(.60,.52,.41,1),"trav_floor":(.50,.45,.37,1),"bronze":(.45,.28,.08,1),"wood":(.25,.14,.07,1),"stucco":(.45,.10,.06,1),"joint_dark":(.055,.045,.035,1)};M={}
def mat(n):
    if n not in M:
        m=M[n]=bpy.data.materials.new("P_"+n);m.use_nodes=True;T=m.node_tree;b=T.nodes["Principled BSDF"];b.inputs["Base Color"].default_value=C[n];b.inputs["Roughness"].default_value=.85
        if n=="trav":at=T.nodes.new("ShaderNodeAttribute");at.attribute_name="sid";h=T.nodes.new("ShaderNodeHueSaturation");h.inputs["Color"].default_value=C[n];q=T.nodes.new("ShaderNodeMath");q.operation="MULTIPLY_ADD";q.inputs[1].default_value=.28;q.inputs[2].default_value=.86;T.links.new(at.outputs["Fac"],q.inputs[0]);T.links.new(q.outputs[0],h.inputs["Value"]);T.links.new(h.outputs[0],b.inputs["Base Color"])
    return M[n]
for K in(k-5,k if k<82 else 2):
    with bpy.data.libraries.load(R+f"/build/fb_s{K:02d}_lod{LOD}.blend") as (a,b):b.objects=[x for x in a.objects if "capital" not in x and not x.endswith(("masts","shields","pavement"))]
    for o in b.objects:
        me=o.data;n=len(me.vertices);f=np.empty(n*3,"f");me.attributes["flat"].data.foreach_get("vector",f);f=f.reshape(-1,3);du=(f[:,0]-E+PER/2)%PER-PER/2;q=(np.abs(du)>2.2)|(np.abs(f[:,2]-z)>2.2)
        b_=bmesh.new();b_.from_mesh(me);b_.verts.ensure_lookup_table();bmesh.ops.delete(b_,geom=[x for x in b_.faces if all(q[v.index] for v in x.verts)],context="FACES");bmesh.ops.delete(b_,geom=[v for v in b_.verts if not v.link_faces],context="VERTS");m2=bpy.data.meshes.new(o.name);b_.to_mesh(m2);b_.free();mn=me.materials[0].name.split(".")[0];o.data=m2;bpy.data.meshes.remove(me)
        if len(m2.vertices):m2.materials.clear();m2.materials.append(mat(mn));sc.collection.objects.link(o)
        else:bpy.data.objects.remove(o)
a=float(np.interp(E%PER,s,t));p0=np.array(ring(AO,BO,a,0.));n_=np.array(ring(AO,BO,a,-1.))-p0;n_/=np.linalg.norm(n_);tn=np.array([-n_[1],n_[0]]);tn=tn if tn@(np.array(ring(AO,BO,a+.001,0.))-p0)>0 else -tn
c=bpy.data.cameras.new("c");c.type="ORTHO";c.ortho_scale=W;o=bpy.data.objects.new("c",c);sc.collection.objects.link(o);sc.camera=o;p=p0+n_*6;o.location=(*p,z+.35);o.rotation_euler=(Vector((*p0,z))-o.location).to_track_quat("-Z","Y").to_euler()
l=bpy.data.lights.new("s","SUN");l.energy=4.;l.angle=.01;l.color=(1,.9,.76);o=bpy.data.objects.new("s",l);d=Vector((*(-n_*.8+tn*.7),-.9));o.rotation_euler=d.to_track_quat("-Z","Y").to_euler();sc.collection.objects.link(o)
wd=bpy.data.worlds.new("w");sc.world=wd;wd.use_nodes=True;wd.node_tree.nodes["Background"].inputs[0].default_value=(.45,.6,.8,1);wd.node_tree.nodes["Background"].inputs[1].default_value=.5
sc.render.engine="CYCLES";sc.cycles.samples=12;sc.cycles.use_denoising=True;sc.view_settings.view_transform="AgX";sc.render.resolution_x=400;sc.render.resolution_y=500
from PIL import Image,ImageDraw
I=[]
for hide in(True,False):
    for o in bpy.data.objects:
        if "columns_L" in o.name or "pilasters" in o.name:o.hide_render=hide
    f=f"{R}/build/_seam_{os.getpid()}.png";sc.render.filepath=f;bpy.ops.render.render(write_still=True);I.append(Image.open(f).convert("RGB"));os.remove(f)
J=Image.new("RGB",(800,500))
for i,x in enumerate(I):J.paste(x,(400*i,0));ImageDraw.Draw(J).polygon([(400*i+200,488),(400*i+194,499),(400*i+206,499)],fill=(220,30,20))
J.save(R+f"/build/fb_seam_{k}.png");print("저장")
