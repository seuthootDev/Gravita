import json, sys, time, copy, numpy as np, t137a_s as S
l=json.load(open('t137a_final.json')); l.pop('star'); l['planets'][0].pop('ab'); out=[]; t0=time.time()
for c in (1, 2, 0):
  for dx in range(-60, 61, 20):
    for dy in range(-60, 61, 20):
        q=copy.deepcopy(l); q['planets'][1]['p']=(695.8+dx,155.2+dy); q['planets'][1]['cls']=c
        s=S.evals(q)
        if s and s['score']>0.3: out.append((s['score'],dx,dy,c,s)); print(round(s['score'],2),dx,dy,c,s,flush=True)
  if time.time()-t0>265: break
out.sort(key=lambda o:-o[0]); b=out[0]; q=copy.deepcopy(l); q['planets'][1]['p']=(695.8+b[1],155.2+b[2]); q['planets'][1]['cls']=b[3]; json.dump(q,open(sys.argv[1],'w')); print('BEST',b)
