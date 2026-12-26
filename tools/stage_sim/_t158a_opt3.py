# T158a 넷째 바퀴: 층 3 요소(Goal·반사판·액체질소·띠·층 3 연료)만 흔들어 층 3 창 <= 27% — 빠른 층 3 격자로 거르고 통과하면 전체 score.
# python _t158a_opt3.py <seed> <secs> <in.json>[:i] -> t158a_o3_<seed>.json
import sys,json,time,copy,numpy as np,t158a_g as g,t158a_opt as O
seed,secs=int(sys.argv[1]),float(sys.argv[2]); O.r=np.random.default_rng(seed); r=O.r
o0,l0,S0=O.load(sys.argv[3])[0]; t0=time.time()
def q3(l):
    w,_=g.grid(l,3,nA=g.NAm[3]); return float(w.any((1,2)).mean()), float(w.mean())
def ok(o): return all(.15<=o[f'L{m}']<=.27 for m in (1,2,3)) and not (sum(o['idle']) or sum(o['g12']) or sum(o['nw']) or o['nb']) and min(o['ch'])>=.3
def val(o): return o['s']+(1 if ok(o) else 0)
_o=g.score(l0); best=(val(_o),l0,_o); print('start',best[2],flush=True); n=0
while time.time()-t0<secs:
    l=copy.deepcopy(best[1]); n+=1
    for _ in range(int(r.integers(1,3))):
        k=int(r.choice([6,9,13,14,99]))
        if k==99: l['fu'][2]=round(float(np.clip(l['fu'][2]*r.uniform(.9,1.1),.3,.95)),2)
        else: l=O.jit(l,k)
    L3,d3=q3(l)
    if L3>.27 or L3<.15 or d3<.01: continue
    o=g.score(l)
    if val(o)>best[0]: best=(val(o),l,o); print(round(time.time()-t0),n,o,flush=True)
json.dump([(best[2],best[1],S0)],open(f't158a_o3_{seed}.json','w'),default=float); print('done',n,best[0])
