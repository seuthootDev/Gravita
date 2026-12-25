# 본 맵 1 블랙홀(O_)·tf 다시 놓기: 본 맵 2(답)는 O_를 안 쓰므로 그대로. 코어 창 Lc·밀기 시작 띠·가운데값·Goal 길 0·방치 0을 잼
import sys, json, copy, time, numpy as np, t156d_g as g
C = json.load(open(sys.argv[1])); o, l, S = C[0]; r = np.random.default_rng(int(sys.argv[2])); t0 = time.time(); out = []
A = np.arange(0, 151, 5)
while time.time() - t0 < float(sys.argv[3]):
    l2 = copy.deepcopy(l); l2['O_'] = g.rd((r.uniform(150, 1450), r.uniform(110, 646))); l2['tf'] = round(float(r.uniform(l['fuel'] + .1, 1.3)), 2)
    if not g.ok(l2): continue
    Ls, a, n, R1 = g.grid(l2, 1, Ls=np.arange(0, g.PER, 8)); c = R1 == 17
    Lc = float(c.any(1).mean())
    if not (.1 <= Lc <= .4): continue
    Am = np.repeat(a[None], len(Ls), 0)[c]; cc = c.reshape(len(Ls), len(A), -1); run = 0
    for h in cc.transpose(0, 2, 1).reshape(-1, len(A)):
        k = 0
        for x in h: k = k + 1 if x else 0; run = max(run, k)
    am = float(np.median(Am)); g1 = int((R1 == 1).sum())
    if run < 3: continue
    if g1 > 0: continue
    i_, j_ = np.where(c); V = np.stack([Ls[i_], a[j_], n[j_], 0*i_, 0*i_], 1); V = V[r.permutation(len(V))[:80]]
    bb = max((min(b_), b_, v.tolist()) for v in V for b_ in [g.bands(l2, v.tolist(), 1, 17)])
    if bb[0] < 5: print('  band', bb[0], l2['O_'], flush=True); continue
    i1 = g.idle(l2, 1)
    print(round(time.time() - t0), l2['O_'], l2['tf'], 'Lc', round(Lc, 2), 'cells', int(c.sum()), 'arun', run*5, 'amed', am, 'g1', g1, 'i1', i1, 'bb', bb, flush=True)
    if g1 == 0 and i1 == 0: out.append((dict(Lc=Lc, run=run, am=am, n=int(c.sum()), bb=bb[0], S1=bb[2]), l2, S))
out.sort(key=lambda t: (-min(t[0]['bb'], 9), -t[0]['am'])); json.dump(out, open(f'_t156d_O_{sys.argv[2]}.json', 'w')); print('kept', len(out))
