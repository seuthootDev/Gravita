# T162d 셋째 바퀴: t162d_mag.py 변형 — 층 3 관여 대신 층 1 창을 15~22%·띠 >= 6f로 들이는 자리 저장(i1 = 능력 무효면 층 1 이긴 L이 바뀌는 몫)
# T162d 층 3 붕괴 마그네타 자리 찾기(t162d_L3.json 위): 해법 길 곁 100~260px, 기준 = 해법 WIN 그대로 · 거친 창 15~22% · 방치 0
#  · 관여(능력 무효면 이긴 칸이 >= 20% 바뀜) · 층 1 창 그대로(가까우면 안 됨). python t162d_mag.py <seed> <n> -> _t162d_mag2_<seed>.json
import sys, json, math, copy, numpy as np
from t162d_g3s import *
S = json.load(open('t162d_L3.json')); FIN['FU'] = S['fin']['FU']; l0 = S['l3']; L, A, N = S['sol3']; r = np.random.default_rng(int(sys.argv[1])); out = []
Mk = np.load('_t162d_mk.npy'); q = runX(lay3(l0), [[L], [A], [N]], 1600, trace=True); x, y = q['X'][:, 0], q['Y'][:, 0]; P = [(x[k], y[k]) for k in range(0, 200, 4) if np.isfinite(x[k])]
w1b = window(rc1(l0)); G0, _ = grid3(l0, np.arange(0, PER, 8))
for _ in range(int(sys.argv[2])*8):
    p = V_(P[int(r.integers(len(P)))]); a = r.uniform(0, 2*math.pi); m = p + V_([math.cos(a), math.sin(a)])*r.uniform(90, 300)
    if not inb(m, 80, 0, 1700) or not free(Mk, m) or fpd(m) < 260 or min(dist(m, w['p']) for w in l0['L3']['worm']) < 120 or dist(m, l0['L3']['sun'][0]['p']) < 220 or dist(m, l0['L3']['planets'][0]['p']) < 160 or dist(m, PM) < 160 or dist(m, RP) < 120 or dist(m, SHIP) < 200 or dist(m, C) < 500: continue
    mg = dict(p=rd(m), cls=0, ab='magnetar', spin=-1.0, phase=round(float(r.uniform(0, 6)), 2), strong=True, hyper=True)
    l = copy.deepcopy(l0); l['L3']['planets'].append(mg)
    if runX(lay3(l), [[L], [A], [N]], 1600)['res'][0] != 1: print('x sol', mg['p'], flush=True); continue
    G, _ = grid3(l, np.arange(0, PER, 8)); w = float(G[:, 1:].any(1).mean()); Go, _ = grid3(l, np.arange(0, PER, 8), off=(('planets', 1),))
    inv = float((G ^ Go).sum())/max(1, int(Go.sum())); w1 = rc1(l); b1 = bands(w1)
    print(mg['p'], 'ph', mg['phase'], 'w3c', round(w, 3), 'idle', int(G[:, 0].sum()), 'inv', round(inv, 2), 'cells', int(G.sum()), '/', int(G0.sum()), 'L1', round(window(w1), 3), b1[:2], flush=True)
    l1ok = abs(window(w1) - w1b) <= .01 or (HLO <= window(w1) <= HHI and b1 and b1[0] >= 6)
    l1n = window(w1) <= HHI and b1 and b1[0] >= 6
    if G[:, 0].any() or not l1n or not (HLO <= w <= HHI): continue
    lo = copy.deepcopy(l); lo['L3']['planets'][-1]['item'] = 'ability_off'; w1o = rc1(lo); i1 = float((w1 ^ w1o).sum())/max(1, int(w1o.sum())); print('  KEEP i1', round(i1, 2), flush=True)
    out.append(dict(mg=mg, w3c=w, inv=inv, i1=i1, L1=window(w1), b1=b1[:3])); json.dump(out, open(f'_t162d_mag2_{sys.argv[1]}.json', 'w'))
print('found', len(out))
