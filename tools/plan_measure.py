"""도판 평면에서 기둥과 방사벽이 외벽 접선에 직각인지 잰다(대조용, 텍스처로 쓰지 않음). 예전 식이라면 같은 부호 규칙으로 평균 약 -4.3도가 나와야 한다.
부호: 접선은 단축 끝에서 장축 끝 쪽. Desgodetz는 순서가 반대라 부호를 뒤집어 읽는다. 기둥 위치의 첫 짐작은 눈으로 찍었다."""
import numpy as np
from PIL import Image
from scipy import ndimage as N
import os
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/reference/surveys/'
def blobs(a,thr,lo,hi):
    l,n=N.label(a<thr);o=[]
    ix=N.find_objects(l)
    for i,s in enumerate(ix,1):
        m=l[s]==i;k=m.sum()
        if lo<k<hi:
            y,x=np.nonzero(m);c=np.cov(np.c_[x,y].T);w,v=np.linalg.eigh(c);o.append((x.mean()+s[1].start,y.mean()+s[0].start,k,w[1]/w[0],np.degrees(np.arctan2(v[1,1],v[0,1]))))
    return np.array(o)
a=N.gaussian_filter(np.asarray(Image.open(D+'cresy_0104.png').convert('L')).astype(float),2);b=blobs(a,115,900,40000)
def pick(b,L):
    return np.array([b[np.hypot(b[:,0]-x,b[:,1]-y).argmin()] for x,y in L])
OUT=pick(b,[(370,632),(534,670),(687,707),(840,765),(988,822),(1130,897),(1270,980),(1414,1068),(1527,1170),(1643,1285),(1757,1391),(1846,1519),(1932,1650)])
SEC=pick(b,[(350,807),(490,837),(638,881),(787,925),(917,984),(1050,1052),(1187,1130),(1306,1217),(1420,1308),(1523,1405),(1619,1509),(1705,1623),(1780,1740),(1845,1863),(1899,1993)])
def dev(P,Q,n):
    """바깥 줄 i의 접선(이웃 둘)과 안쪽 줄로 가는 방향의 직각에서 벗어난 각. +는 모형(현재 식)이 비뚤어지는 쪽"""
    r=[]
    for i in range(1,len(P)-1):
        t=P[i+1,:2]-P[i-1,:2];q=Q[i,:2]-P[i,:2];r.append(90-np.degrees(np.arccos(t@q/np.hypot(*t)/np.hypot(*q))))
    print(n,np.round(r,1),'평균',round(np.mean(r),2),'표준오차',round(np.std(r)/len(r)**.5,2))
dev(OUT,SEC,'Cresy 외벽 기둥→둘째 줄')
# 방사벽 축: 긴 덩어리
w=b[(b[:,3]>60)&(b[:,2]>5000)&(b[:,1]<2250)&(b[:,0]>500)];r=[]
for x,y,k,_,an in w:
    v=np.array([np.cos(np.radians(an)),np.sin(np.radians(an))]);v*=-1 if v[1]>0 else 1   # 바깥(위) 방향
    # 둘째 줄 꺾은선과 만나는 구간의 접선
    for p,q in zip(SEC,SEC[1:]):
        A=np.c_[v,-(q[:2]-p[:2])];s,u=np.linalg.solve(A,p[:2]-[x,y])
        if s>0 and 0<=u<=1:
            t=q[:2]-p[:2];r.append(90-np.degrees(np.arccos(t@-v/np.hypot(*t))));break
print('Cresy 방사벽 축',np.round(r,1),'평균',round(np.mean(r),2),'표준오차',round(np.std(r)/len(r)**.5,2))
d=N.gaussian_filter(np.asarray(Image.open(D+'desgodetz_0267.png').convert('L')).astype(float),4);d=blobs(d,165,250,20000)
print('---- Desgodetz 도판 I (2층 사분면)')
O=np.array([(105,67),(140,148),(185,227),(235,300),(290,370),(352,435),(418,493),(488,549),(566,598),(642,642),(725,680),(807,710),(892,736),(982,757),(1068,772)],float)+[500,1700]
S=np.array([(202,32),(235,105),(273,173),(317,238),(365,299),(420,358),(478,411),(543,462),(613,509),(686,549),(764,584),(840,613),(920,637),(1000,656),(1082,671)],float)+[500,1700]
def snap(L):
    r=[];n=0
    for p in L:
        j=np.hypot(d[:,0]-p[0],d[:,1]-p[1]).argmin();g=np.hypot(*(d[j,:2]-p))<15;n+=g;r.append(d[j,:2] if g else p)
    print('덩어리에 맞춘 수',n,'/',len(L));return np.array(r)
O,S=snap(O),snap(S);dev(O,S,'외벽 기둥→둘째 줄(장축→단축 순서)')
