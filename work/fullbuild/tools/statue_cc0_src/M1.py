"""남성 1: 토가. 속몸과 천은 직접 만들고, 머리·손은 헤르메스 -> M1.npz (키 1.80 단위)"""
from drape import *
def make(name,RA_,hand_r,headkw,seed=0,veil=False,scroll=True,extra=None):
    b=body(True,(RA_,LA));b=tunic(*b);r0=surf(*b)
    G=load('tog_1.npz',4,(3.2,2.4));G=knee(fan(G,(.13,.86),.080,.0185,seed,mask=.85*front(G,-.108)),-.108,seed+1);L=[b,shell(G,.018)]
    # 소매
    S=np.array(RA_[0]);E_=np.array(RA_[2]);U=np.array(RA_[1]);L.append(ridged([S+[.125,-.002,-.045],S+[.070,-.002,-.020],S+[.015,0,-.010],S*.70+U*.30+[-.004,0,0],U,U*.45+E_*.55],[(.030,.045),(.058,.070),(.066,.076),(.068,.076),(.066,.074),(.063,.074)],N=9,a=.15,m=220,n=130,seed=seed+3,tw=.12,cuff=.035))
    c=vox(*join(body(True,(LA,)),shell(G,.018)),.010);r1=surf(*c);L.append(skirt(r1,seed+4))
    # 시누스: 오른 옆구리 뒤 -> 앞 -> 왼어깨
    sn=over(r1,[(140,1.20,.98,.004),(185,1.10,.74,.012),(225,1.03,.60,.016),(262,1.05,.56,.018),(290,1.20,.66,.018),(312,1.40,.90,.012),(326,1.485,1.12,.006)],420,210,.012,0.,seed+5,8,.027);L.append(shell(sn,.020))
    # 발테우스(가슴을 비스듬히 지나는 말린 띠)
    P=path(r1,[(112,1.33),(160,1.17),(200,1.075),(240,1.045),(270,1.10),(293,1.26),(310,1.42),(335,1.485),(372,1.46),(395,1.38)],.006,70);e_=ss(np.minimum(np.arange(70),69-np.arange(70)),0,12);P[:,:2]*=(1-.16*(1-e_))[:,None];L.append(ridged(P,np.c_[.011+.015*e_,.012+.029*e_],N=6,a=.30,m=220,n=300,seed=seed+9,tw=.22))
    L.append(shell(hang(r1,[(56,1.44,.60,.006),(72,1.47,.50,.010),(92,1.47,.52,.010),(112,1.42,.66,.006)],.010,seed+2),.016))
    # 움보: 띠에서 끌어낸 작은 U자 주름
    a=np.linspace(0,1,24);U0=path(r1,[(266,1.12),(273,1.00),(284,.950),(294,1.03),(299,1.24)],.022,24);U0[:,:2]*=(1-.30*(1-np.sin(np.pi*a)**.35))[:,None]
    for k,(o,w) in enumerate(((0,.017),(.020,.015))):L.append(ridged(U0+np.c_[0*a,-.006*k+0*a,-o*np.sin(np.pi*a)],[w]*24,N=3,a=.10,m=48,n=90,seed=k))
    # 왼손과 오른손
    W=np.array(LA[-1]);L.append(tube(*sp3([LA[3],W+[0,.02,0],W],[.046,.036,.030])));L.append(handat(W+[-.002,-.006,.002],[-.10,-.92,-.30],[.25,-.25,.9],False,1.55))
    L.append(handat(np.array(RA_[-1]),*hand_r,True,1.62))
    if scroll:   # 왼손에 두루마리
        C=W+np.array([-.022,-.105,-.040]);D_=np.array([.80,-.30,.18]);L.append(tube([C-D_*.11,C+D_*.13],[.020,.020],m=40))
    L+=[foot(False,(.112,.018,.0),12),foot(True,(-.122,.0,.0),-16),tube([(.112,.02,.07),(.110,.02,.35)],[.037,.058]),tube([(-.122,.005,.07),(-.112,-.02,.35)],[.037,.058])]
    if extra:L+=extra(r1)
    V,F=vox(*join(*L),.0032 if name=='test' else .0024);V,F=vox(V,F,.0022);J=[S+np.array(q) for q in([.045,-.075,-.06],[.040,-.08,-.10],[.035,.08,-.06],[.03,.08,-.10],[.05,-.05,.02],[.05,.03,.045],[.045,-.06,-.02])];V=blend(V,F,J,.050);n=np.linalg.norm((V-[0,.008,1.520])/[1,1,.75],axis=1);V=relax(V,F,(1-ss(n,.055,.085)),14);return V,F
def carved(k,at,yaw=0,pitch=0,s=1.65,roll=0,mirror=False):
    """새로 새긴 머리(headhi.py)를 세운다. 목은 옷깃 속으로 꽂힌 따로 된 덩어리다(머리를 따로 깎아 끼운 로마 토가상의 방식)"""
    d=np.load(f'head{k}.npz');v,f=cut(d['v'],d['f'],(0,.0,-.110),(.25,0,-1.));v,f=big(v,f);v=rot(v,np.zeros(3),(0,1,0),roll+7);v=rot(v,np.zeros(3),(1,0,0),-pitch)
    v=rot(v,np.zeros(3),(0,0,1),14);z=v[:,2]*s;c=np.array([0,.010]);d_=v[:,:2]*s-c;r=np.hypot(*d_.T);fr=ss(-d_[:,1]/np.maximum(r,1e-6),.0,.6);w=(1-ss(z,-.120,-.090))*(1-fr)+(1-ss(z,-.150,-.128))*fr;k_=1+(np.minimum(1,.064/np.maximum(r,1e-6))-1)*w;v=np.c_[c+d_*k_[:,None],z]
    if mirror:v=v*[-1,1,1];f=f[:,::-1]
    return rot(v,np.zeros(3),(0,0,1),yaw)+np.array(at),f
def slim(V):   # 몸의 목은 가늘게 줄여 새 머리의 목 속에 숨긴다
    r=np.hypot(V[:,0],V[:,1]-.008);k=1-.55*ss(V[:,2],1.485,1.520)*(1-ss(r,.075,.095));return np.c_[V[:,0]*k,.008+(V[:,1]-.008)*k,np.where(r<.095,np.minimum(V[:,2],1.56),V[:,2])]
def pallium(seed=11):
    """남성 2: 오른팔까지 겉옷(팔리움)으로 감싼 상"""
    d=np.load('pal_b.npz');b=tunic(d['v'],d['f']);G=load('pal_1.npz',4,(3.0,2.2));G=knee(fan(G,(.12,.88),.085,.0175,seed,mask=.80*front(G,.105,.86)),.105,seed+1);c=vox(*join(b,shell(G,.018)),.010);r1=surf(*c);L=[b,shell(G,.018),skirt(r1,seed+4)]
    # 목 둘레와 가슴을 비스듬히 지나는 접힌 윗단
    P=path(r1,[(100,1.50),(150,1.50),(190,1.47),(225,1.40),(255,1.345),(280,1.345),(300,1.42),(325,1.50),(365,1.48),(395,1.40)],-.004,70);e_=ss(np.minimum(np.arange(70),69-np.arange(70)),0,9);P[:,:2]*=(1-.14*(1-e_))[:,None];L.append(ridged(P,np.c_[.009+.010*e_,.010+.019*e_],N=6,a=.30,m=150,n=280,seed=seed,tw=.6))
    L.append(shell(hang(r1,[(60,1.42,.50,.006),(76,1.46,.36,.010),(96,1.46,.36,.010),(116,1.41,.52,.006)],.010,seed+2),.016))
    W=np.array(RA2[-1])+[.004,-.026,.012];L.append(handat(W,[.62,-.10,.62],[-.15,-1,.1],True,1.5))
    W=np.array(LA2[-1]);L.append(tube(*sp3([LA2[3],W+[0,.01,.01],W],[.044,.037,.030])));L.append(handat(W,[-.02,-.42,-.86],[1,0,-.05],False,1.58))
    L+=[foot(False,(.122,.02,.0),16),foot(True,(-.112,.03,.0),-12),tube([(.122,.02,.07),(.108,-.01,.42)],[.037,.058]),tube([(-.112,.03,.07),(-.105,.01,.42)],[.037,.058])]
    V,F=vox(*join(*L),.0024);V,F=vox(V,F,.0022);n=np.linalg.norm((V-[0,.008,1.520])/[1,1,.75],axis=1);return relax(V,F,(1-ss(n,.055,.085)),14),F
RA3=[(-.185,.005,1.425),(-.226,-.005,1.28),(-.240,-.030,1.14),(-.235,-.150,1.120),(-.215,-.265,1.135)]
if __name__=='__main__':
    k=sys.argv[1]
    if k=='M1':V,F=make('M1',RA,([-.03,-.75,-.60],[-.92,-.2,.35]),dict(at=(.0,.024,1.650),yaw=16),0)
    if k=='M2':V,F=pallium()
    if k=='M3':
        W=np.array(RA3[-1]);dish=[ell(W+np.array([.005,-.135,.030]),(.078,.078,.012)),ell(W+np.array([.005,-.135,.040]),(.020,.020,.010))]
        V,F=make('M3',RA3,([.03,-.98,.08],[-.15,0,-1]),dict(at=(.0,.024,1.650),yaw=-14,pitch=-4),21,extra=lambda r:dish)
    V=slim(V);H=carved(*{'M1':('D',(.0,.024,1.650),16),'M2':('E',(0,.024,1.650),-20,3,1.65,0,True),'M3':('F',(.0,.024,1.650),-14,-4)}[k]);np.savez(k+'.npz',v=V,f=F,hv=H[0],hf=H[1]);V,F=join((V,F),H)
    from ml import shot;I=[]
    for yw,p in((-25,35),(25,35),(70,30),(0,20)):   # 아래에서 올려본 모습
        w=rot(V,np.zeros(3),(0,0,1),-yw);p=np.radians(p);w=np.c_[w[:,0],w[:,1]*np.cos(p)+w[:,2]*np.sin(p),-w[:,1]*np.sin(p)+w[:,2]*np.cos(p)];I.append(shot(w,F,0,(-.55,.55,-.25,1.75),420))
    from PIL import Image;W_=Image.new('L',(1680,I[0].height));[W_.paste(i,(j*420,0)) for j,i in enumerate(I)];W_.save(k+'_low.png')
    print(k,len(F));sheet(V,F,k+'.png',(-.5,.5,-.02,1.84),(0,-40,90,180),420)
