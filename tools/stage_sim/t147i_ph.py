# T147i 위상만 훑기(혜성 ph · 기둥 ph · 거대 플레어 ph, 길은 그대로): python t147i_ph.py <in.json> <번호> <out.json>
import sys, json, copy, numpy as np, t147i_g as g
o, l0, S = json.load(open(sys.argv[1]))[int(sys.argv[2])]; X = g.samples(l0, S, 7200, nL=72); R = []; r = np.random.default_rng(1)
def rw(l): return g.res(l, X) == 1
for t in range(170):
    l = copy.deepcopy(l0); l['cs']['ph'] = round(r.uniform(0, 4), 2); l['cs']['up'] = int(r.choice([-1, 1])); l['planets'][0]['phase'] = round(r.uniform(0, 4), 2); l['planets'][2]['phase'] = round(r.uniform(0, 5), 2)
    w = rw(l); A = w.any(1); Lw = A.mean()
    if not .24 <= Lw <= .36: continue
    e = {nm: round(float(rw(g.off(l, k)).any(1).mean()), 2) for nm, k in (('sj', 0), ('com', 'cs'), ('fl', 2))}; l2 = copy.deepcopy(l); l2['planets'][0]['ab'] = None; e['sj0'] = round(float(rw(l2).any(1).mean()), 2)
    R.append((round(min(e['sj0'] - Lw, .15) + min(e['com'] - Lw, .15) + 2*min(e['sj'] - Lw, .1) + 2*min(e['fl'] - Lw, .1) - abs(Lw - .31), 3), round(float(Lw), 2), round(float(w.sum()/max(1, A.sum())/w.shape[1]), 3), e, l))
R.sort(key=lambda x: -x[0]); print(len(R)); [print(v[:4], v[4]['cs']['ph'], v[4]['cs']['up'], v[4]['planets'][0]['phase'], v[4]['planets'][2]['phase']) for v in R[:8]]
P = [(g.score(l, S), l, S) for *_, l in R[:5]]; P = [(o, l, o.get('sol', S)) for o, l, S in P]; P.sort(key=lambda o: -o[0]['s']); json.dump(P, open(sys.argv[3], 'w')); [print(p[0], p[2]) for p in P[:3]]
