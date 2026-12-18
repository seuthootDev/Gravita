# T142a 별 해법 고운 격자(L 고정): A1·N1·G·N2 띠(고정 식, N 축은 탱크 빈 뒤 멈춤) 최솟값 큰 칸. python t142a_sfine.py <json> L x,y A1a A1b N1a N1b Ga Gb
import sys, json, numpy as np, sim36
l=json.load(open(sys.argv[1])); L=int(sys.argv[2]); l['star']=tuple(map(float,sys.argv[3].split(',')))
a0,a1,n0,n1,g0,g1=map(int,sys.argv[4:10])
A1s=np.arange(a0,a1); N1s=np.arange(n0,n1); Gs=np.arange(g0,g1); N2s=np.arange(0,30)
g=np.meshgrid(A1s,N1s,Gs,N2s,indexing='ij'); x1,x2,x3,x4=(x.ravel() for x in g)
A=L+x1; B=A+x2; A2=B+x3; B2=A2+x4
q=sim36.run(l,A,B,A2=A2,B2=B2,L=L,maxf=L+1300)
S=((q['res']==1)&q['got']).reshape(len(A1s),len(N1s),len(Gs),len(N2s)); fu=q['fuel'].reshape(S.shape); W=(q['res']==1).reshape(S.shape)
def run1(m,ax):
    m=np.moveaxis(m,ax,-1); out=np.zeros(m.shape,int)
    for idx in np.ndindex(m.shape[:-1]):
        row=m[idx]; j=0
        while j<len(row):
            if row[j]:
                k=j
                while k<len(row) and row[k]: k+=1
                out[idx][j:k]=k-j; j=k
            else: j+=1
    return np.moveaxis(out,-1,ax)
def cut(S,ax):
    S2=np.moveaxis(S.copy(),ax,-1); f=np.moveaxis(fu,ax,-1)
    for idx in np.ndindex(S2.shape[:-1]):
        z=np.where(f[idx]<=1e-9)[0]
        if len(z): S2[idx][z[0]+1:]=False
    return np.moveaxis(S2,-1,ax)
w=[run1(S,0),run1(cut(S,1),1),run1(S,2),run1(cut(S,3),3)]
mn=np.minimum.reduce(w)*S
print('star wins',int(S.sum()),'of W',int(W.sum()),'ratio',round(S.sum()/max(W.sum(),1),3))
for o in np.argsort(-mn.ravel())[:3]:
    j=np.unravel_index(o,mn.shape); print('A1',A1s[j[0]],'N1',N1s[j[1]],'G',Gs[j[2]],'N2',N2s[j[3]],'bands(run len)',[int(x[j]) for x in w])
