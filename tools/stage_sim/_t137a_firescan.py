import json, sys, time, copy, numpy as np, t137a_s as S
l=json.load(open(sys.argv[1])); l.pop('star', None); out=[]; t0=time.time()
for x in range(280, 620, 25):
    for y in range(150, 620, 25):
        q=copy.deepcopy(l); q['planets'][0]['p']=(float(x),float(y))
        if S.heat_overlap(q) or abs(y-l['ship'][1]) < 70: continue
        s=S.evals(q)
        if s and s['score']>0: out.append((s['score'],x,y,s)); print(round(s['score'],2),x,y,s,flush=True)
    if time.time()-t0>265: break
out.sort(key=lambda o:-o[0]); b=out[0]; q=copy.deepcopy(l); q['planets'][0]['p']=(float(b[1]),float(b[2])); json.dump(q,open(sys.argv[2],'w')); print('BEST',b)
