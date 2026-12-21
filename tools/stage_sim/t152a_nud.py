# T152a Goal·펄서를 조금씩 옮겨: 급유·밀기 빼면 짐 + 아이템 방치 0 + 옮긴 Goal ±3px에서도 다발이 안 들어옴. python t152a_nud.py <secs>
import json,copy,sys,time,numpy as np,t152a_g as g,t152a_fine as f
P=json.load(open('t152a_ph4.json')); o,l0,S=P[0]; r=np.random.default_rng(0); R=[]; t0=time.time(); X=f.Xw(l0,3,700,8); BS=[188,21,17,169,8]; n_=0
def dr(l):
    n=max(1,int(f.W_(l,X).sum())); return n,[round(float(v.sum()/n),3) for v in (f.W_(l,g.z(X,2)),f.W_(l,g.z(X,4)),f.W_(l,X,charger_on=False))]
print('now',dr(l0))
while time.time()-t0<float(sys.argv[1]):
    l=copy.deepcopy(l0); G=np.array(l0['G']); l['pulsar'][0]['phase']=round((.14+r.normal(0,.04))%1,2); l['G']=g.rd(G+np.array([r.uniform(-32,3),r.uniform(-12,16)])); l['pulsar'][0]['p']=g.rd(np.array(l0['pulsar'][0]['p'])+r.normal(0,5,2)); n_+=1
    if not g.ok(l): g.no('ok'); continue
    if g.idle(g.off(l,('planets',0),'gravity_down')): g.no('idle'); continue
    n,d=dr(l)
    if n<60: g.no('n'); continue
    if sum(d)>.16: g.no('drop'); continue
    w=f.W_(l,X); b=g.pick(l,g.wins(X,w),12)[0]; BS=b[2]; b=b[1]
    if min(b)<8: g.no('band'); continue
    n2,d2=dr(dict(l,G=g.rd(np.array(l['G'])+(3,0))))
    bad=sum(g.idle(g.off(l,k,i))>0 for k in (('planets',0),('pulsar',0)) for i in ('gravity_down','gravity_off','gravity_up','gravity_invert','ability_off'))+(g.idle(l)>0)
    R.append((bad,round(sum(d)+.5*sum(d2),3),n,d,n2,d2,b,BS,l))
R.sort(key=lambda x:x[:2]); print(n_,len(R),g.FAIL); [print(x[:8],x[8]['G'],x[8]['pulsar'][0]['p'],x[8]['pulsar'][0]['phase']) for x in R[:6]]
json.dump([(o,x[8],x[7]) for x in R[:6]],open('t152a_c.json','w'))
