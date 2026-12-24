"""여인 머리: 아레초의 얼굴과 앞머리만 남기고 투구를 뺀 뒤, 가르마에서 뒤로 넘겨 쪽을 진 머리(직접 만든 형상)를 얹는다 -> WH.npz"""
from geo import *
d=np.load('W0.npz');v,f=d['v'],d['f']
# 얼굴 방향: 화면에서 앞보다 약 20도 오른쪽(-x)으로 돌았다
YAW=-20.
C=np.array([-.040,.006,.912])   # 머리뼈 중심
def loc(p):return rot(p-C,np.zeros(3),(0,0,1),-YAW)
def glo(p):return rot(p,np.zeros(3),(0,0,1),YAW)+C
q=loc(v);x,y,z=q.T
# 투구를 자르는 면: 앞머리 물결 바로 위에서 뒤로 내려간다
lim=.0135+ .0*y-.62*np.clip(y+.030,0,None)*1.0 -.35*np.clip(np.abs(x)-.012,0,None)
keep=(z<lim)|(v[:,2]<.80)
bun=(y>.02)&(v[:,2]<.90)&(v[:,2]>.79)&(np.abs(x)<.06)   # 뒤로 늘어진 머리 다발
R_=np.array([.0385,.0490,.0420]);k_=np.linalg.norm((q-[0,.004,.002])/R_,axis=1)[:,None];in_=(q-[0,.004,.002])/np.maximum(k_,1)+[0,.004,.002];w_=ss(z-lim,0,.004)*(v[:,2]>.80);q=q*(1-w_[:,None])+in_*w_[:,None];l2=lim[:,None];k2=np.linalg.norm((q-[0,.004,.002])/np.array([.0415,.0520,.0450]),axis=1);tg=np.where(k2>1.03,1.03+.25*(k2-1.03),k2);s2=1+(tg/np.maximum(k2,1e-6)-1)*ss(q[:,2]-lim,-.0125,-.0045)*(v[:,2]>.84);q=(q-[0,.004,.002])*s2[:,None]+[0,.004,.002]
p,g=glo(q),f
# 머리카락 돔: 이마 가운데(가르마 앞)에서 뒤통수 쪽(쪽)으로 모이는 물결 가닥
b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=8,radius=1);m=bpy.data.meshes.new('s');b.to_mesh(m);b.free();o=bpy.data.objects.new('s',m);e,ef=tri(o)
ax=np.array([0,.93,-.18]);ax/=np.linalg.norm(ax);u1=np.array([1.,0,0]);u2=np.cross(ax,u1);t=np.arccos(np.clip(e@ax,-1,1));ph=np.arctan2(e@u1,e@u2)
rng=np.random.default_rng(3);n=lambda a,b,s:np.sin(a*ph+b*t+s)
w=ph+.055*np.sin(9*t+2*np.sin(ph*2))+.02*n(3,14,1)
st=np.abs(np.sin(w*17/1.));fine_=np.abs(np.sin(w*47+2*np.sin(5*t)))
h=.0058*st**.8+.0016*fine_-.0036;h=h*ss(t,.25,.55)*ss(np.pi-t,.15,.5)
R=np.array([.0415,.0520,.0450]);dv=e*R*(1+h[:,None]/.045)+[0,.004,.002]
# 이마 위 가르마
dv[:,2]-=.0022*np.exp(-(dv[:,0]/.0022)**2)*(dv[:,2]>0)*(dv[:,1]<.03)
# 쪽: 뒤통수에 감은 똬리
B=e*[.021,.016,.019];a=np.arctan2(e[:,2],e[:,0]);rr=np.hypot(e[:,0],e[:,2]);sp_=np.abs(np.sin(2.0*a+9*rr));B=B*(1+.13*sp_+.03*np.abs(np.sin(6*a+27*rr)))[:,None]+[0,.058,-.004]
hv=glo(dv);bv_=glo(B)
v2,f2=join((p,g),(hv,ef),(bv_,ef));v2,f2=vox(v2,f2,.0009);L2=loc(v2);x,y,z=L2.T;li=.0135-.62*np.clip(y+.030,0,None)-.35*np.clip(np.abs(x)-.012,0,None);v2=relax(v2,f2,(1-ss(np.abs(z-li+.003),.003,.009))*(v2[:,2]>.84)*(np.abs(np.linalg.norm((L2-[0,.058,0])/[.02,.016,.019],axis=1))>1.1),14)
np.savez('WH.npz',v=v2,f=f2);k=v2[:,2]>.77;p,q=clean(v2,f2[k[f2].all(1)]);sheet(p,q,'wh.png',(-.1,.1,.78,1.01),(-20,25,70,160,-65,-110),340)
