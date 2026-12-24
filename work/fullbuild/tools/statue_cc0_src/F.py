from geo import *;import sys,os
from shapely.geometry import MultiPoint
OUTB=os.environ.get('OUTB','statues_cc0.blend')
bpy.ops.wm.read_factory_settings(use_empty=True)
def marble():
    m=bpy.data.materials.new('statue_marble');m.use_nodes=True;T=m.node_tree;L=T.links.new;b=T.nodes['Principled BSDF'];N=lambda k:T.nodes.new('ShaderNode'+k)
    tc=N('TexCoord');oi=N('ObjectInfo');ad=N('VectorMath');ad.operation='ADD';sc=N('VectorMath');sc.operation='SCALE';cb=N('CombineXYZ');[L(oi.outputs['Random'],cb.inputs[i]) for i in range(3)];L(cb.outputs[0],sc.inputs[0]);sc.inputs['Scale'].default_value=37;L(tc.outputs['Object'],ad.inputs[0]);L(sc.outputs[0],ad.inputs[1])
    def nz(s,d,r=.6,dist=0.):x=N('TexNoise');x.inputs['Scale'].default_value=s;x.inputs['Detail'].default_value=d;x.inputs['Roughness'].default_value=r;x.inputs['Distortion'].default_value=dist;L(ad.outputs[0],x.inputs['Vector']);return x.outputs['Fac']
    def rp(x,a,c):q=N('MapRange');q.interpolation_type='SMOOTHSTEP';q.inputs[1].default_value=a;q.inputs[2].default_value=c;L(x,q.inputs[0]);return q.outputs[0]
    def mx(f,a,c,mode='MIX',k=1.):
        q=N('Mix');q.data_type='RGBA';q.blend_type=mode;u=N('Math');u.operation='MULTIPLY';u.inputs[1].default_value=k;L(f,u.inputs[0]);L(u.outputs[0],q.inputs[0])
        for i,x in((6,a),(7,c)):
            if isinstance(x,tuple):q.inputs[i].default_value=x
            else:L(x,q.inputs[i])
        return q.outputs[2]
    c=mx(rp(nz(1.1,6),.35,.65),(.77,.745,.69,1),(.70,.665,.60,1))                       # 흰 대리석, 따뜻한 얼룩
    c=mx(rp(nz(1.7,8,.62,2.2),.565,.60),c,(.60,.59,.57,1),k=.30)                         # 옅은 회색 결
    g=N('NewGeometry');cav=N('MapRange');cav.inputs[1].default_value=.50;cav.inputs[2].default_value=.40;L(g.outputs['Pointiness'],cav.inputs[0]);c=mx(cav.outputs[0],c,(.55,.48,.38,1),'MULTIPLY',.45)   # 주름 골의 때(옅게: 새로 세운 상태)
    L(c,b.inputs['Base Color']);b.inputs['Roughness'].default_value=.48;b.inputs['Subsurface Weight'].default_value=.10;b.inputs['Subsurface Radius'].default_value=(.012,.009,.006);b.inputs['Subsurface Scale'].default_value=1.
    bp=N('Bump');bp.inputs['Strength'].default_value=.25;bp.inputs['Distance'].default_value=.0006;L(nz(160,3),bp.inputs['Height']);L(bp.outputs[0],b.inputs['Normal']);return m
def stone():
    m=bpy.data.materials.new('statue_pedestal_stone');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.62,.54,.43,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8;return m
MM,MS=marble(),stone()
def put(v,f,n,m,sm=True):
    o=mk(v,f,n);o.data.materials.append(m);o.data.polygons.foreach_set('use_smooth',[sm]*len(f));return o
def prism(P,z0,z1,ch=.008):
    n=len(P);c=P.mean(0);d=P-c;l=np.linalg.norm(d,axis=1)[:,None];R_=[(z0,0),(z1-ch,0),(z1,ch)];V=np.concatenate([np.c_[P-d/l*i,np.full(n,z)] for z,i in R_]+[[[*c,z0],[*c,z1]]]);F=[]
    for r in range(2):
        for i in range(n):j=(i+1)%n;a,b,c_,e=r*n+i,r*n+j,(r+1)*n+j,(r+1)*n+i;F+=[(a,b,c_),(a,c_,e)]
    for i in range(n):j=(i+1)%n;F+=[(3*n,j,i),(3*n+1,2*n+i,2*n+j)]
    return V,np.array(F)
HP=.07
for n in ['statue_'+c for c in 'ABCDEF']:
    d=np.load(n+'_f.npz');v,f=d['v'],d['f'];ft=d['ft']
    P=np.array(MultiPoint(ft).convex_hull.buffer(.045,quad_segs=6).simplify(.002).exterior.coords)[:-1]
    if ((P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1)).sum())<0:P=P[::-1]
    pl=prism(P,0,HP);print(n,'크기',np.ptp(v,axis=0).round(2),'앞뒤',v[:,1].min().round(2),v[:,1].max().round(2),'받침판',np.ptp(P,axis=0).round(2),len(f),flush=True)
    for q,w,g in(('',v,f),('_low',d['lv'],d['lf'])):put(*join((w,g),pl),n+q,MM)
# 받침(난간벽 가운데가 바깥으로 나온 부분): 폭 1.20, 높이 1.15, 앞뒤 0.85. 원점 = 윗면 앞 가운데
rg=[(-1.17,.012),(-.99,.012),(-.985,.017),(-.965,.030),(-.950,.052),(-.94,.055),(-.16,.055),(-.155,.050),(-.135,.043),(-.118,.026),(-.110,.022),(-.105,.004),(-.100,0),(-.012,0),(0,.010)]
V=[];F=[]
for z,i in rg:V+=[(-.6+i,i,z),(.6-i,i,z),(.6-i,.85,z),(-.6+i,.85,z)]
for r in range(len(rg)-1):
    for i in range(4):j=(i+1)%4;a,b,c,e=4*r+i,4*r+j,4*r+4+j,4*r+4+i;F+=[(a,b,c),(a,c,e)]
F+=[(0,2,1),(0,3,2)];t=4*(len(rg)-1);F+=[(t,t+1,t+2),(t,t+2,t+3)]
o=put(np.array(V,float),np.array(F),'statue_pedestal',MS,False);a=o.data.attributes.new('flat','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',np.array(V,'f').ravel());o.data.attributes.new('sid','FLOAT','POINT')
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=OUTB,compress=True);print('저장',os.path.getsize(OUTB)/1e6)
