# T96h: 웜홀 연쇄 무작위 탐색. python t96h_search.py <seed> <수>. 거름 = 옛 비WIN 입력(x>780까지 가는 것, _cand.npy 캐시) 중 새 WIN 0, 출력 = 입력 없이 Goal 비율(lag 0).
import t96h as H, numpy as np, sim24 as S, time, sys, json
t=time.time(); seed=int(sys.argv[1]); N=int(sys.argv[2]); rng=np.random.default_rng(seed)
o=H.old_sets(); A,B=o['A'],o['B']; cand=np.load('_cand.npy') if __import__('os').path.exists('_cand.npy') else None
if cand is None: cand=H.candidates(); np.save('_cand.npy',cand)
w=np.where(o['r0']['res']==1)[0]; Bc=np.minimum(B[w],o['r0']['fr'][w])
res=[]; cnt=dict(geo=0,dist=0,nw=0)
for it in range(N):
    n=5; Js=[]; Ds=[]
    for i in range(n):
        th=rng.uniform(0,360); L=rng.uniform(60,170)
        Js.append((round(L*np.cos(np.radians(th))),round(L*np.sin(np.radians(th))))); Ds.append(float(rng.choice([100,115,130])))
    dA=(int(rng.integers(-5,25)),int(rng.integers(-5,15)))
    lay,pairs=H.build2((836+dA[0],179+dA[1]),Js,Ds)
    pts=[p for pr in pairs for p in pr]+[lay['G']]
    if min(p[1] for p in pts)<110 or max(p[1] for p in pts)>560 or lay['wb'][2]>2000: cnt['geo']+=1; continue
    # 끝점끼리 거리 ≥ 90
    if min(np.hypot(p[0]-q[0],p[1]-q[1]) for i,p in enumerate(pts) for q in pts[i+1:])<75: cnt['dist']+=1; continue
    rc=S.run(lay,A[cand],B[cand],maxf=3000)['res']; nw=int((rc==1).sum())+1000*int((rc==0).sum())
    if nw>0: cnt['nw']+=1; continue
    c=S.run(lay,A[w],Bc,maxf=3000); keep=float((c['res']==1).mean())
    if (c['res']==0).any(): cnt['loop']=cnt.get('loop',0)+1; continue
    if (S.run(lay,A[w],B[w],maxf=3000)['res']==0).any(): cnt['loop']=cnt.get('loop',0)+1; continue
    res.append((keep,dA,Js,Ds,lay['wb'][2]))
    print('%.4f'%keep,dA,Js,Ds,lay['wb'][2],'%.0fs'%(time.time()-t),flush=True)
    if time.time()-t>270: break

print(cnt, '%.0fs'%(time.time()-t))
