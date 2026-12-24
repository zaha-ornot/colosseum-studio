"""평면 곡선의 공통 식. 외벽 타원(반축 A, B)에서 안쪽으로 d만큼 들어간 점.
고리의 모양은 예전과 같다: 두 반축에서 d를 뺀 타원(포디움 79.4x47.2, 아레나가 그대로 맞는다).
달라진 것은 둘레 방향의 짝이다: 외벽 점에서 그 자리의 **법선**을 따라 들어가 고리와 만나는 점을 쓴다.
예전 식 ((A-d)cos a, (B-d)sin a)은 법선과 최대 5.4도 어긋나 기둥과 방사벽이 비뚤어졌다.
근거(B): Desgodetz 도판 I, Taylor-Cresy 평면의 기둥 줄이 외벽 접선에 직각(tools/plan_measure.py), Toniolli 2024 84~88쪽 레이저 스캔에서 벽이 방사 방향."""
import numpy as np
def ring(A,B,a,d):
    """a=외벽 타원의 매개변수(라디안), d=안쪽 깊이(음수면 바깥). -> x, y"""
    a,d=np.broadcast_arrays(np.asarray(a,float),np.asarray(d,float));c,s=np.cos(a),np.sin(a);nx,ny=c/A,s/B;l=np.hypot(nx,ny);nx,ny=nx/l,ny/l
    X,Y=A*c,B*s;P,Q=A-d,B-d
    k2=(nx/P)**2+(ny/Q)**2;k1=X*nx/P**2+Y*ny/Q**2;k0=(X/P)**2+(Y/Q)**2-1
    q=(k1-np.sqrt(k1*k1-k2*k0))/k2;return X-nx*q,Y-ny*q
def tangent(A,B,a):
    x,y=-A*np.sin(a),B*np.cos(a);l=np.hypot(x,y);return x/l,y/l
def inverse(A,B,x,y):
    """x, y -> a, d"""
    x,y=np.asarray(x,float),np.asarray(y,float);lo=np.full(x.shape,-450.);hi=np.full(x.shape,B-1e-3)
    for _ in range(60):d=(lo+hi)/2;f=(x/(A-d))**2+(y/(B-d))**2>1;hi=np.where(f,d,hi);lo=np.where(f,lo,d)
    g=np.arctan2(y/(B-d),x/(A-d));a=g.copy()
    for _ in range(200):
        X,Y=ring(A,B,a,d);e=np.angle(np.exp(1j*(g-np.arctan2(Y/(B-d),X/(A-d)))));a=a+.8*e
        if np.abs(e).max()<1e-12:break
    return np.mod(a,2*np.pi),d
