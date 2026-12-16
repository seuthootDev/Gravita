import json, sys, time, copy, numpy as np, t137a_s as S
l=json.load(open('t137a_final.json')); l.pop('star'); out=[]; t0=time.time()
for c in (0, 1):
  for x in range(760, 1060, 25):
    for y in range(40, 360, 25):
        q=copy.deepcopy(l); q['planets'][1]['p']=(float(x),float(y)); q['planets'][1]['cls']=c
        if S.heat_overlap(q) or np.hypot(x-802.9, y-205.9) < 85: continue
        s=S.evals(q)
        if s and s['score']>0.3: out.append((s['score'],x,y,c,s)); print(round(s['score'],2),x,y,c,s,flush=True)
    if time.time()-t0>265: print('cut', c, x); break
out.sort(key=lambda o:-o[0]); b=out[0]; q=copy.deepcopy(l); q['planets'][1]['p']=(float(b[1]),float(b[2])); q['planets'][1]['cls']=b[3]; json.dump(q,open(sys.argv[1],'w')); print('BEST',b)
