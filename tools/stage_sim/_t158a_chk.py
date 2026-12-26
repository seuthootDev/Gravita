# T158a 앞선 후보 점검: 강화 -> 원본 이긴 칸 변화(층별), 층마다 이긴 칸 중 이웃 많은 해법의 L·A·N 띠, 연료 비율.
import json,sys,copy,numpy as np,t158a_g as g
o,l,S=json.load(open(sys.argv[1]))[int(sys.argv[2]) if len(sys.argv)>2 else 0]
W={m:g.grid(l,m,nA=g.NAm[m])[0] for m in (1,2,3)}
def ch(l2,m):
    w=g.grid(l2,m,nA=g.NAm[m])[0]; return round(float((w^W[m]).sum()/max(1,W[m].sum())),2)
for name,m,f in [('pulsar',1,lambda l:l['pulsar'][0].__setitem__('strong',False)),('geo',2,lambda l:l['geo'][0].__setitem__('strong',False)),
                 ('lava',2,lambda l:[p.__setitem__('strong',False) for p in l['planets'] if p.get('ab')=='fire']),
                 ('ice',3,lambda l:[p.__setitem__('strong',False) for p in l['planets'] if p.get('ab')=='ice']),
                 ('refl',3,lambda l:l['refl'][0].__setitem__('boost',False))]:
    l2=copy.deepcopy(l); f(l2); print('ch',name,'layer',m,ch(l2,m), {mm:ch(l2,mm) for mm in (1,2,3) if mm!=m})
for m in (1,2,3):
    t=g.tk(l,m); w=W[m]; idx=np.argwhere(w)
    # neighbors count in grid
    best=None
    for i,j,k in idx:
        nb=w[max(0,i-1):i+2,max(0,j-1):j+2,max(0,k-1):k+2].sum()
        if best is None or nb>best[0]: best=(nb,i,j,k)
    _,i,j,k=best; L,A,N=i*4,j*6,3+k*4
    def band(ax):
        vals=np.arange(-12,13); X=[np.full(25,L),np.full(25,A),np.full(25,N)]; X[ax]=np.maximum(0 if ax<2 else 1,X[ax]+vals)
        if ax==0: X[0]=X[0]%240
        if ax==2: X[2]=np.minimum(X[2],t)
        win=g.go(l,X,m)['res']==g.TGT[m]
        c=12; lo=c; hi=c
        if not win[c]: return 0
        while lo>0 and win[lo-1]: lo-=1
        while hi<24 and win[hi+1]: hi+=1
        return hi-lo+1
    print('layer',m,'sol',(L,A,N),'band L/A/N',band(0),band(1),band(2),'fuel',round(N/t,2),'tank',t)
print({k:l[k] for k in ('pulsar','geo','cs','fu')})
