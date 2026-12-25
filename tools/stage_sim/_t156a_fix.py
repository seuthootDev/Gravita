# p_41[0] 근처 작은 변이로 방치 WIN 2 -> 0, 창·밀도 유지
import sys, json, time, numpy as np, t156a_g as g
o,l,S=json.load(open('_t156a_l41.json'))[0]; r=np.random.default_rng(int(sys.argv[1])); t0=time.time()
import numpy as np
q=g.go(l,(np.arange(0,240),0,0,0,0),1400); print('idle L', np.nonzero(q['res']==1)[0], 'codes', np.unique(q['res'],return_counts=True))
def quick(l):
    X=g.samples(l,S,4800); w=(g.res(l,X)==1); A=w.any(1); m=w.sum(); return float(A.mean()), float(m/max(1,A.sum())/w.shape[1])
base=quick(l); print('base',base); out=[]
while time.time()-t0<float(sys.argv[2]):
    l2=g.mut(l,r,r.choice([.15,.3])) if r.random()<.7 else l
    if r.random()<.5: l2=json.loads(json.dumps(l2)); l2['v0']=list(np.round(np.array(l2['v0'])+r.normal(0,1.5,2),1))
    if not g.ok(l2): continue
    if g.idle(l2)>0: continue
    Lw,d=quick(l2)
    if .2<=Lw<=.28 and d>.1: out.append((Lw,d,l2)); print('ok',Lw,d,flush=True)
    if len(out)>=6: break
json.dump([[{},x[2],S] for x in out],open('_t156a_fix_%s.json'%sys.argv[1],'w'))
