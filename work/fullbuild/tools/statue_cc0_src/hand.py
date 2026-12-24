from geo import *
d=np.load('hm0.npz');v,f=d['v'],d['f']
W=np.array([-.203,.004,.640]);dr=np.array([-.035,.055,-.062]);dr/=np.linalg.norm(dr)
k=np.linalg.norm(v-(W+dr*.05),axis=1)<.12;p,q=clean(v,f[k[f].all(1)]);k=(v[:,0]<-.17)&(v[:,2]>.50)&(v[:,2]<.72);p,q=clean(v,f[k[f].all(1)]);p,q=big(p,q)
p,q=cut(p,q,W,-dr);p,q=big(p,q);k=p[:,0]<-.19
b=np.array([-.5,.5,.6]);b-=dr*(b@dr);b/=np.linalg.norm(b);t=np.cross(b,-dr)   # 새 축: z=-dr, x=-b
R=np.stack([-b,np.cross(-dr,-b),-dr]);p=(p-W)@R.T;print(p.min(0),p.max(0))
np.savez('hand.npz',v=p,f=q);I=[shot(p,q,y,(-.06,.06,-.13,.02),420) for y in(0,90,180,270)];W=Image.new('L',(1680,I[0].height));[W.paste(i,(j*420,0)) for j,i in enumerate(I)];W.save('hand.png')
h=np.array([-.17,-.05,.93]);k=(np.linalg.norm(v-h,axis=1)<.13);p,q=big(*clean(v,f[k[f].all(1)]));print(p.min(0),p.max(0));np.savez('head0.npz',v=p,f=q)
I=[shot(p,q,y,(-.13+c,.13+c,.80,1.02),420) for y,c in((-60,-.04),(-45,-.08),(-30,-.12),(-15,-.15))];W=Image.new('L',(1680,I[0].height));[W.paste(i,(j*420,0)) for j,i in enumerate(I)];W.save('head0.png')
