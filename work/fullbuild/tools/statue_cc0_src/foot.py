from parts import *
d=np.load('hm0.npz');v,f=d['v'],d['f'];k=(v[:,0]>.108)&(v[:,2]<.15)&(v[:,2]>.035)&(v[:,1]<.06);p,q=clean(v,f[k[f].all(1)])
p,q=cut(p,q,(0,0,.0585),(0,0,-1));p,q=cut(p,q,(0,0,.135),(0,0,1));p,q=big(p,q);print(p.min(0),p.max(0))
p=p-[.190,.0,.0585];p=rot(p,np.zeros(3),(0,0,1),18);p,q=vox(p,q,.0014)
# 발가락을 덮어 로마 구두(칼케우스)처럼
L,_=lap(p,q);w=(1-ss(p[:,1],-.05,-.02))
for _ in range(160):p=p-.6*w[:,None]*(L@p)*[1,1,.8]
p[:,2]-=p[:,2].min();p[:,2]+=.007;e=ell((.004,-.066,.017),(.026,.044,.017));so=ell((.006,-.036,.004),(.030,.080,.010));p,q=vox(*join((p,q),e,so),.0014);p[:,2]=np.maximum(p[:,2],.0);p=relax(p,q,ss(-p[:,1],-.0,.02),30)
np.savez('foot.npz',v=p,f=q);print(p.min(0),p.max(0),len(q));I=[shot(p,q,y,(-.11,.11,-.01,.09),420) for y in(0,90,-90,180)];W=Image.new('L',(1680,I[0].height));[W.paste(i,(j*420,0)) for j,i in enumerate(I)];W.save('foot.png')
