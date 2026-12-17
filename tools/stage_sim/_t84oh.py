# 주황 블랙홀 자리 후보(본 맵 1만 바뀜): 아이템 없는 본 맵 1 Goal 0 + 방치 코어 L 창 + 해법 L 60 방치 코어
import sys, time, numpy as np, sim35 as S, t127d_lay as Y
st=int(sys.argv[1]) if len(sys.argv)>1 else 6
def m1(oh):
    l=Y.main1(room=False,oh=oh); l['G']=Y.G; l['tess']=dict(l['tess'],goal_on=True); return l
As=np.arange(0,151,st); N1=np.arange(0,61,2)
A1,B1=[g.ravel() for g in np.meshgrid(As,N1,indexing='ij')]
def ev(oh):
    g=0; core=0; anyc=0; l=m1(oh)
    for L in range(0,300,st):
        r=S.run(l,L+A1,L+A1+B1,L=L,maxf=L+1300)['res']
        g+=int((r==1).sum()); core+=int(r[0]==17); anyc+=int((r==17).sum())
    s=S.run(l,np.array([0]),np.array([0]),L=60,maxf=1400)
    return g,core,anyc,int(s['res'][0]),int(s.get('frame',[ -1])[0]) if 'frame' in s else -1
t=time.time(); print('cur',Y.OH,ev(Y.OH),flush=True)
for x in range(565,926,40):
  for y in range(75,396,40):
    e=ev((float(x),float(y)))
    if e[0]==0: print((x,y),e,flush=True)
print('time %.0f'%(time.time()-t))
