import json, sys, time, copy, numpy as np, t137a_s as S
l=json.load(open('t137a_final.json')); l.pop('star'); l['planets'][0].pop('ab')
out=[]; t0=time.time(); xs=list(range(int(sys.argv[1]), int(sys.argv[2]), 30))
for x in xs:
    for y in range(80, 700, 30):
        q=copy.deepcopy(l); q['planets'].append(dict(p=(float(x),float(y)), cls=0, ab='fire'))
        if S.heat_overlap(q): continue
        if min(np.hypot(x-p['p'][0], y-p['p'][1]) for p in q['planets'][:3]) < 150 or np.hypot(x-l['bh'][0][0], y-l['bh'][0][1]) < 150 or np.hypot(x-l['G'][0], y-l['G'][1]) < 110: continue
        s=S.evals(q)
        if s and s['score']>0.5: out.append((s['score'],x,y,s)); print(round(s['score'],2),x,y,s,flush=True)
    if time.time()-t0>265: print('cut at x', x); break
out.sort(key=lambda o:-o[0])
if out: b=out[0]; q=copy.deepcopy(l); q['planets'].append(dict(p=(float(b[1]),float(b[2])), cls=0, ab='fire')); json.dump(q,open(sys.argv[3],'w')); print('BEST',b)
