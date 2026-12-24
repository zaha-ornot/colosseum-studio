from geo import *;from scipy.optimize import minimize
d=np.load('head0.npz');v,f=d['v'],d['f'];rng=np.random.default_rng(1)
c0=np.array([-.17,-.05,.93]);up=np.array([-.17,-.05,.99])
# 머리만(목 아래 제외): 얼굴 기울기 대략 25도
a=rot(v-[-.155,-.075,.915],np.zeros(3),(0,1,0),0)
k=np.linalg.norm(v-np.array([-.168,-.06,.935]),axis=1)<.072;P=v[k];P=P[rng.choice(len(P),4000,False)];T=cKDTree(v[k])
def cost(x):
    n=np.array([np.cos(x[0])*np.cos(x[1]),np.sin(x[0])*np.cos(x[1]),np.sin(x[1])]);q=P-2*((P@n)-x[2])[:,None]*n;d_,_=T.query(q);return np.minimum(d_,.006).mean()
B=min((cost([a_,b_,o_]),a_,b_,o_) for a_ in np.radians(range(-60,61,12)) for b_ in np.radians(range(-50,51,10)) for o_ in (0,)) if 0 else None
best=(9,)
for a_ in np.radians(range(-70,71,10)):
    for b_ in np.radians(range(-50,51,10)):
        n=np.array([np.cos(a_)*np.cos(b_),np.sin(a_)*np.cos(b_),np.sin(b_)]);o=n@np.array([-.168,-.06,.935]);c=cost([a_,b_,o]);best=min(best,(c,a_,b_,o))
print(best);r=minimize(cost,best[1:],method='Nelder-Mead',options=dict(initial_simplex=np.array(best[1:])+np.array([[0,0,0],[.12,0,0],[0,.12,0],[0,0,.008]]),maxiter=300));x=r.x;print(r.fun,np.degrees(x[:2]),x[2])
n=np.array([np.cos(x[0])*np.cos(x[1]),np.sin(x[0])*np.cos(x[1]),np.sin(x[1])])
# 새 x축=n, 위=원래 z에 가까운 쪽
z=np.array([0,0,1.])-n*n[2];z/=np.linalg.norm(z);y=np.cross(z,n);R=np.stack([n,y,z]);c=n*x[2];o=np.array([-.168,-.06,.935]);o=o-n*(o@n-x[2])
for pit in(0,15,30):
    p=rot((v-o)@R.T,np.zeros(3),(1,0,0),-pit);I=[shot(p,f,yy,(-.09,.09,-.13,.08),420) for yy in(0,-90,40,180)];W=Image.new('L',(1680,I[0].height));[W.paste(i,(j*420,0)) for j,i in enumerate(I)];W.save(f'sym{pit}.png')
np.savez('head1.npz',v=(v-o)@R.T,f=f)
W=Image.new('L',(1680,I[0].height*3));[W.paste(Image.open(f'sym{p}.png'),(0,j*I[0].height)) for j,p in enumerate((0,15,30))];W.resize((1120,I[0].height*2)).save('sym.png')
