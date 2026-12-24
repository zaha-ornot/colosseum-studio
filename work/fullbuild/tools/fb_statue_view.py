"""조각상을 아래에서 올려본 확인(준비본): 본 렌더의 hero, ordini 카메라와 해를 그대로 쓰고, 아치 자리에 상을 바꿔 끼워 그 둘레만 자른다.
python3 tools/fb_statue_view.py [상 이름들=ABCDEF] [배율=3] -> build/statue_view_<카메라>.png  위: 본 렌더(폭 1100)에서 보이는 크기, 아래: 그 배율로 확대해 새로 그린 것, 맨 아래 줄: 머리만 폭 200 화소로 키운 것(첫 자리).
벽은 LOD1과 간략 재질이고 도시 배경과 하늘 사진은 없다. 상의 재질은 본 렌더와 같은 aged_marble."""
import bpy,json,math,os,re,sys,numpy as np
from mathutils import Vector
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+"/tools");KIND=(sys.argv[1:] or ["ABCDEF"])[0];Q=int((sys.argv[2:] or ["3"])[0]);MAIN=os.environ.get("MAIN",os.path.join(R,"..",".."))
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
V={i["id"]:i["value"] for i in json.load(open(R+"/reference/dimensions.json"))["items"]};AO,BO=V["outer_major"]/2,V["outer_minor"]/2;t=np.linspace(0,2*np.pi,40001);xy=np.c_[AO*np.cos(t),BO*np.sin(t)];s=np.r_[0,np.cumsum(np.hypot(*np.diff(xy,axis=0).T))];PER=s[-1];B=PER/80
def P(u,o,z):a=np.interp(u%PER,s,t);return Vector(((AO+o)*math.cos(a),(BO+o)*math.sin(a),z))
src=open(MAIN+"/tools/render_looktest.py").read();CAM=eval(re.search(r"^CAM=(\{.*?^\})",src,re.S|re.M).group(1))
C={"trav":(.60,.52,.41,1),"trav_floor":(.50,.45,.37,1),"bronze":(.45,.28,.08,1),"wood":(.25,.14,.07,1),"stucco":(.45,.10,.06,1),"joint_dark":(.055,.045,.035,1)}
for K in(2,7,12):
    with bpy.data.libraries.load(R+f"/build/fb_s{K:02d}_lod1.blend") as (a,b):b.objects=a.objects
    for o in b.objects:sc.collection.objects.link(o)
for m in bpy.data.materials:
    k=m.name.split(".")[0]
    if k in C:m.use_nodes=True;m.node_tree.nodes.clear();b=m.node_tree.nodes.new("ShaderNodeBsdfPrincipled");o=m.node_tree.nodes.new("ShaderNodeOutputMaterial");m.node_tree.links.new(b.outputs[0],o.inputs[0]);b.inputs["Base Color"].default_value=C[k];b.inputs["Roughness"].default_value=.85
import statues
statues.build(2,16,lod="high");me={}
with bpy.data.libraries.load(R+"/build/statues_cc0.blend") as (a,b):b.meshes=[x for x in a.meshes]
for o in sc.objects:
    r=re.match(r"X_(statue_[A-F])_L",o.name)
    if r:me[r.group(1)[-1]]=o.data
print("종류",sorted(me))
w=bpy.data.worlds.new("w");sc.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.36,.48,.62,1);w.node_tree.nodes["Background"].inputs[1].default_value=.75
sc.render.engine="CYCLES";y=sc.cycles;y.samples=12;y.use_denoising=True;y.max_bounces=5;sc.view_settings.view_transform="AgX";sc.view_settings.look="AgX - Medium High Contrast"
from bpy_extras.object_utils import world_to_camera_view as wc
from PIL import Image,ImageDraw
for cam,(sun,elev,col) in {"hero":(-45,30,(1,.84,.64)),"ordini":(-46,32,(1,.86,.68))}.items():
    p,q,f,ar=CAM[cam];c=bpy.data.cameras.new("c");c.lens=f;c.clip_end=3000;co=bpy.data.objects.new("c",c);sc.collection.objects.link(co);co.location=p;co.rotation_euler=(q-p).to_track_quat("-Z","Y").to_euler();sc.camera=co
    pc=(p+q)/2;SA=math.atan2(q.y/BO**2,q.x/AO**2)+math.radians(sun);SE=math.radians(elev);l=bpy.data.lights.new("s","SUN");l.energy=6.6;l.angle=math.radians(.53);l.color=col;so=bpy.data.objects.new("s",l);sc.collection.objects.link(so);so.rotation_euler=Vector((math.cos(SA)*math.cos(SE),math.sin(SA)*math.cos(SE),math.sin(SE))).to_track_quat("Z","Y").to_euler()
    sc.render.resolution_x=1100*Q;sc.render.resolution_y=int(1100/ar)*Q;sc.render.resolution_percentage=100;bpy.context.view_layer.update();S=[]
    dg=bpy.context.evaluated_depsgraph_get()
    for o in sc.objects:   # 화면 안에 다 들어오고 가려지지 않은 가장 가까운 자리 둘
        if re.match(r"X_statue_[A-F]_L",o.name):
            z=[wc(sc,co,o.matrix_world@Vector((x,yy,h))) for x in(-.5,.5) for yy in(-.5,.4) for h in(0,2.35)];u=[a.x for a in z];v=[a.y for a in z]
            if min(a.z for a in z)>0 and min(u)>.0 and max(u)<1 and min(v)>0 and max(v)<1:
                n=0
                for h in(.5,1.2,2.):
                    a=o.matrix_world@Vector((0,-.35,h));d=(a-p);r=sc.ray_cast(dg,p,d.normalized(),distance=d.length-.6);n+=not r[0]
                if n==3:S.append(((o.matrix_world.translation-p).length,o,min(u),max(u),min(v),max(v)))
    S.sort(key=lambda x:x[0]);S=S[:1] if cam=="hero" else S[:2];print(cam,[(x[1].name,round(x[0],1)) for x in S]);T_=[];H_=[]
    for _,o,u0,u1,v0,v1 in S:
        keep=o.data
        for k in KIND:
            o.data=me[k];bm=.004;sc.render.use_border=True;sc.render.use_crop_to_border=True;sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=max(0,u0-bm),min(1,u1+bm),max(0,v0-.01),min(1,v1+bm);g=f"{R}/build/_v{os.getpid()}.png";sc.render.filepath=g;bpy.ops.render.render(write_still=True);T_.append((k,o.name.split("_",3)[3],Image.open(g).convert("RGB")));os.remove(g)
            if o is S[0][1]:   # 머리 확대: 같은 카메라와 해에서 머리 둘레만 HQ배로
                h=wc(sc,co,o.matrix_world@Vector((0,-.02,2.15)));e=.21/(co.matrix_world.inverted()@o.matrix_world.translation).length*f/36;ar_=sc.render.resolution_x/sc.render.resolution_y;sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=h.x-e,h.x+e,h.y-e*ar_,h.y+e*ar_;rx=(sc.render.resolution_x,sc.render.resolution_y);q_=200/(2*e*rx[0]);sc.render.resolution_x,sc.render.resolution_y=int(rx[0]*q_),int(rx[1]*q_);bpy.ops.render.render(write_still=True);H_.append(Image.open(g).convert("RGB"));os.remove(g);sc.render.resolution_x,sc.render.resolution_y=rx
        o.data=keep
    n=len(KIND);cw=max(i.width for *_,i in T_);ch=max(i.height for *_,i in T_);cw=max(cw,204);J=Image.new("RGB",(cw*n,(ch+ch//Q+16)*(len(T_)//n)+204),(20,20,20));dr=ImageDraw.Draw(J)
    for a,(k,nm,i) in enumerate(T_):x,yy=a%n*cw,a//n*(ch+ch//Q+16);sm=i.resize((i.width//Q,i.height//Q),Image.LANCZOS);J.paste(sm,(x+(cw-sm.width)//2,yy));J.paste(i,(x,yy+ch//Q));dr.text((x+4,yy+ch//Q+ch+2),f"{k} at {nm}",fill=(255,255,255))
    for a,i in enumerate(H_):J.paste(i,(a*cw+(cw-i.width)//2,J.height-202))
    J.save(f"{R}/build/statue_view_{cam}.png");co.hide_render=True;so.hide_render=True;print("저장",J.size)
