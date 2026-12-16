import json, sys, copy, numpy as np, t137a_s as S
l=json.load(open('t137a_final.json')); l.pop('star')
l['planets'][1].pop('ab'); l['planets'][1].pop('strong'); l['planets'][0]['strong']=True
out=[]
for dx in range(-60, 61, 20):
    for dy in range(-100, 41, 20):
        q=copy.deepcopy(l); q['planets'][0]['p']=(621.2+dx, 259.6+dy)
        s=S.evals(q)
        if s: out.append((s['score'],dx,dy,s)); print(round(s['score'],2),dx,dy,s,flush=True)
out.sort(key=lambda o:-o[0])
if out: b=out[0]; q=copy.deepcopy(l); q['planets'][0]['p']=(621.2+b[1],259.6+b[2]); json.dump(q,open(sys.argv[1],'w')); print('BEST',b)
