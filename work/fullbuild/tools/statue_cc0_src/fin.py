"""마무리: 크기를 2.30 m로 맞추고 45만, 3만 삼각형으로 줄인다. fin.py <형상> <정수리 높이(원본 단위)> <이름>"""
import sys;from geo import *
bpy.ops.wm.read_factory_settings(use_empty=True);src,top,out=sys.argv[1],float(sys.argv[2]),sys.argv[3];HP=.07
d=np.load(src+'.npz');v,f=d['v'],d['f'];d=None;top=top or v[:,2].max()
s=(2.30-HP+.006)/top;v=v*s;v[:,2]-=v[:,2].min()
v,f=vox(v,f,float((sys.argv[4:] or ['.0030'])[0]));ft=v[v[:,2]<.06];c=(ft[:,:2].min(0)+ft[:,:2].max(0))/2;v[:,:2]-=c;v[:,2]+=HP-.006
print(len(f),flush=True);h=lod(v,f,450000);v=f=None;l=lod(*h,30000);np.savez(out+'_f.npz',v=h[0],f=h[1],lv=l[0],lf=l[1],ft=ft[:,:2]-c);print(out,len(h[1]),len(l[1]),h[0].min(0).round(2),h[0].max(0).round(2),flush=True)
