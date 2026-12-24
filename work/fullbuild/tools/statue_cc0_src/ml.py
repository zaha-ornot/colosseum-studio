import os
import numpy as np
from PIL import Image
D=os.environ.get('CC0_IN',os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../research/statues/'))   # 여기서 읽는 것은 keijiro_ThreeDScans의 Athena, Hermes(fbx, normals.png)뿐
def stl(p):
    b=np.fromfile(p,dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),offset=84)
    v=b['v'].reshape(-1,3);u,i=np.unique(v,axis=0,return_inverse=True);return u.astype(np.float64),i.reshape(-1,3)
def tri(o):
    m=o.data;m.calc_loop_triangles();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);f=np.empty(len(m.loop_triangles)*3,'i');m.loop_triangles.foreach_get('vertices',f);return v.reshape(-1,3).astype(float),f.reshape(-1,3)
def shot(v,f,yaw,box,res):
    """box=(x0,x1,z0,z1) 카메라 좌표. 삼각형 위에 점을 뿌려 그린다. yaw 0 = 앞(-Y)"""
    a=np.radians(yaw);R=np.array([[np.cos(a),np.sin(a),0],[-np.sin(a),np.cos(a),0],[0,0,1]]);w=v@R.T
    T=w[f];n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(n,axis=1)/2;n/=2*A[:,None]+1e-20
    px=(box[1]-box[0])/res;k=np.minimum(np.ceil(np.sqrt(A)/px*1.7).astype(int)+1,60);H=int((box[3]-box[2])/px);Z=np.full((H,res),1e9);I=np.zeros((H,res));L=np.array([-.45,-.65,.62]);L/=np.linalg.norm(L)
    for q in np.unique(k):
        s=np.flatnonzero(k==q)
        i,j=np.meshgrid(np.arange(q),np.arange(q));m=(i+j)<q;b=np.c_[(i[m]+1/3)/q,(j[m]+1/3)/q]
        for ss in np.array_split(s,max(1,len(s)*len(b)//4000000+1)):
            P=(T[ss,0][:,None]+b[None,:,:1]*(T[ss,1]-T[ss,0])[:,None]+b[None,:,1:]*(T[ss,2]-T[ss,0])[:,None]).reshape(-1,3);N=np.repeat(n[ss],len(b),0)
            x=((P[:,0]-box[0])/px).astype(int);y=((box[3]-P[:,2])/px).astype(int);g=(x>=0)&(x<res)&(y>=0)&(y<H);x,y,P,N=x[g],y[g],P[g],N[g];o=np.argsort(-P[:,1]);x,y,P,N=x[o],y[o],P[o],N[o]
            Zn=np.full((H,res),1e9);Zn[y,x]=P[:,1];In=np.zeros((H,res));In[y,x]=np.where(N[:,1]<.05,.12+.88*np.clip(N@L,0,1),.03);b_=Zn<Z;Z[b_]=Zn[b_];I[b_]=In[b_]
    return Image.fromarray((255*np.sqrt(I)).astype('uint8'))
def sheet(v,f,out,box=None,yaws=(0,90,180,270),res=420):
    if box is None:h=v[:,2].max();c=0;box=(-.36*h,.36*h,-.02*h,1.02*h)
    I=[shot(v,f,y,box,res) for y in yaws];W=Image.new('L',(sum(i.width for i in I),I[0].height));x=0
    for i in I:W.paste(i,(x,0));x+=i.width
    W.save(out)
