"""평면 식 검사. python3 tools/check_plan.py [정밀 blend 이름]
1) 고리 모양이 예전 식과 같은가 2) 안쪽 방향이 외벽 접선에 직각인가 3) 역산 4) 만들어진 기둥이 실제로 둥근가"""
import json,os,sys,numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+"/tools");from plan_curve import *
V={i["id"]:i["value"] for i in json.load(open(R+"/reference/dimensions.json"))["items"]};A,B=V["outer_major"]/2,V["outer_minor"]/2;a=np.linspace(0,2*np.pi,7201);bad=0;tx,ty=tangent(A,B,a)
def ok(n,c,m):
    global bad;bad+=not c;print("통과" if c else "실패",n,m)
def sk(x,y,x0,y0):l=np.hypot(x-x0,y-y0);return np.degrees(np.arcsin(np.abs(((x-x0)*tx+(y-y0)*ty)/l))).max()
X0,Y0=ring(A,B,a,0.)
for d in(-2.15,.37,2.65,14.3,54.2):
    x,y=ring(A,B,a,d);e=np.abs((x/(A-d))**2+(y/(B-d))**2-1).max();dist=np.hypot(x-X0,y-Y0);o=sk((A-d)*np.cos(a),(B-d)*np.sin(a),X0,Y0);ok(f"d={d}",e<1e-9 and sk(x,y,X0,Y0)<1e-3,f"고리 차 {e:.0e}, 직각에서 벗어남 {sk(x,y,X0,Y0):.4f}도(예전 {o:.2f}도), 실제 거리 {dist.min():.3f}~{dist.max():.3f}");ia,id_=inverse(A,B,x,y);ok("   역산",np.abs(np.angle(np.exp(1j*(ia-a)))).max()<1e-6 and np.abs(id_-d).max()<1e-6,"")
x,y=ring(A,B,a,54.2);ok("포디움 앞면 크기",abs(np.ptp(x)-V["podium_face"][0])<.01 and abs(np.ptp(y)-V["podium_face"][1])<.01,f"{np.ptp(x):.2f} x {np.ptp(y):.2f}")
if len(sys.argv)>1:
    import bpy;bpy.ops.wm.open_mainfile(filepath=f"{R}/build/{sys.argv[1]}.blend");t=np.linspace(0,2*np.pi,40001);s=np.r_[0,np.cumsum(np.hypot(*np.diff(np.c_[A*np.cos(t),B*np.sin(t)],axis=0).T))]
    O=json.load(open(R+"/reference/orders.json"));P=O["part_m"];w=np.ones(80)*(s[-1]-4*(V["entrance_w"]-V["arch_w"]))/80;w[::20]+=V["entrance_w"]-V["arch_w"];ed=np.r_[0,np.cumsum(w)]-w[0]/2
    for i,z in((1,3.),(2,15.),(3,27.)):
        o=next(o for o in bpy.data.objects if o.name.endswith(f"columns_L{i}"));m=o.data;n=len(m.vertices);c=np.empty(n*3,"f");m.vertices.foreach_get("co",c);f=np.empty(n*3,"f");m.attributes["flat"].data.foreach_get("vector",f);c=c.reshape(-1,3).astype(float);f=f.reshape(-1,3).astype(float);dc=O["wall_setback_m"][i-1]-(O["col_proj"][i-1]-30)*P;E=[];old=[]
        for k in range(80):
            q=(np.abs(f[:,0]-ed[k])<.6)&(f[:,2]>z-1)&(f[:,2]<z+1)
            if q.sum()<20:continue
            a0=np.interp(ed[k],s,t);C=np.array([*map(float,ring(A,B,a0,dc))]);r=np.hypot(*(c[q,:2]-C).T);rf=np.hypot(f[q,0]-ed[k],f[q,1]-dc);E.append(np.abs(r/rf-1).max())
            af=np.interp(f[q,0],s,t);xo=np.c_[(A-f[q,1])*np.cos(af),(B-f[q,1])*np.sin(af)]-[(A-dc)*np.cos(a0),(B-dc)*np.sin(a0)];old.append(np.abs(np.hypot(*xo.T)/rf-1).max())
        ok(f"{i}층 기둥 {len(E)}개의 둥근 정도",max(E)<.012,f"반지름 차 최대 {100*max(E):.2f}% (예전 식 {100*max(old):.2f}%)")
    q=[o for o in bpy.data.objects if "capital_L" in o.name];e=[]
    for o in q:
        M=np.array(o.matrix_world);th=np.arctan2(M[1,3]/B,M[0,3]/A);tn=tangent(A,B,th);e.append(abs(np.degrees(np.arcsin(M[0,0]*tn[1]-M[1,0]*tn[0]))))
    ok(f"주두 {len(q)}개의 방향",max(e)<.05,f"접선과 차 최대 {max(e):.3f}도")
print("실패",bad);sys.exit(bool(bad))
