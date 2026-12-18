# T142d 본 맵 2 국소 탐색: 이긴 칸의 '안쪽 칸'(A±3·N±1 이웃도 WIN) 수를 늘림. python t142d_loc.py <in.json idx> <out.json> <secs> <seed>
import sys, json, time, copy, numpy as np, sim36, t142d_g2 as g
A = np.arange(0, 91, 3); N = np.arange(0, 37, 1); AA, NN = [x.ravel() for x in np.meshgrid(A, N, indexing='ij')]
def W(l, Ls):
    out = np.zeros((len(Ls), len(A), len(N)), bool)
    for i, L in enumerate(Ls): out[i] = (sim36.run(l, L+AA, L+AA+NN, L=int(L), maxf=int(L)+1100)['res'] == 1).reshape(len(A), len(N))
    return out
def score(c, Ls=np.arange(0, 720, 8)):
    w = W(g.lay2(c), Ls)
    inn = w[:, 1:-1, 1:-1] & w[:, :-2, 1:-1] & w[:, 2:, 1:-1] & w[:, 1:-1, :-2] & w[:, 1:-1, 2:]
    idle = int(w[:, :, 0].any(1).sum())
    return int(inn.sum()) - 400*idle, int(w.sum()), round(float(w.any((1, 2)).mean()), 3), idle
def ok(c):
    w1, i1 = g.m1ok(c)
    if i1 or not (0.15 <= w1 <= 0.42): return False
    return not W(g.lay2(c, mag=False), np.arange(0, 720, 16)).any()
if __name__ == '__main__':
    src, idx = sys.argv[1].split(':'); out = sys.argv[2]; secs = float(sys.argv[3]); r = np.random.default_rng(int(sys.argv[4]))
    c = json.load(open(src)); c = c[int(idx)] if isinstance(c, list) else c
    t0 = time.time(); best = score(c); print('start', best, flush=True)
    while time.time() - t0 < secs:
        d = copy.deepcopy(c); k = r.integers(0, 5)
        if k == 0: d['G'] = [d['G'][0] + r.normal(0, 15), d['G'][1] + r.normal(0, 15)]
        if k == 1: d['sm'] = [d['sm'][0] + r.normal(0, 10), d['sm'][1] + r.normal(0, 10)]
        if k == 2: d['smph'] = (d['smph'] + r.normal(0, 15)) % 360
        if k == 3: d['mag'] = [d['mag'][0] + r.normal(0, 10), d['mag'][1] + r.normal(0, 10)]
        if k == 4 and d.get('jets'):
            j = d['jets'][int(r.integers(len(d['jets'])))]; j['p'] = (j['p'][0] + r.normal(0, 8), j['p'][1] + r.normal(0, 8)); j['phase'] = (j['phase'] + r.normal(0, 0.1)) % 4
        dg = float(np.hypot(d['G'][0] - d['sm'][0], d['G'][1] - d['sm'][1]))
        if not (75 <= dg <= 135): continue
        s = score(d)
        if s[0] > best[0] and s[2] <= 0.5 and ok(d):
            c, best = d, s; print(k, best, flush=True); json.dump(c, open(out, 'w'))
    json.dump(c, open(out, 'w')); print('end', best)
