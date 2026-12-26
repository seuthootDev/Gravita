# 넷째 바퀴: 펄서 없는 본 맵 1에서 블랙홀(O_)·tf 다시 놓기. 코어 칸 비율 frac·띠·Goal 길 0·방치 0
import sys, json, copy, time, numpy as np, t156d_mv, t156d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; r = np.random.default_rng(int(sys.argv[2])); t0 = time.time(); out = []
while time.time() - t0 < float(sys.argv[3]):
    l2 = copy.deepcopy(l); l2['O_'] = g.rd((r.uniform(150, 1450), r.uniform(110, 646))); l2['tf'] = round(float(r.uniform(l['fuel'] + .1, 1.3)), 2)
    if not g.ok(l2): continue
    Ls, a, n, R1 = g.grid(l2, 1, Ls=np.arange(0, g.PER, 24), A=np.arange(0, 151, 10)); c = R1 == 17; fr = float(c.mean())
    if not (.03 <= fr <= .35) or (R1 == 1).any(): continue
    if g.idle(l2, 1, 8): continue
    i_, j_ = np.where(c); V = np.stack([Ls[i_], a[j_], n[j_], 0*i_, 0*i_], 1); V = V[r.permutation(len(V))[:60]]
    bb = max((min(b_), b_, v.tolist()) for v in V for b_ in [g.bands(l2, v.tolist(), 1, 17)])
    print(round(time.time() - t0), l2['O_'], l2['tf'], 'frac', round(fr, 3), 'Lc', round(float(c.any(1).mean()), 2), 'bb', bb, flush=True)
    if bb[0] >= 6: out.append((dict(fr=fr, bb=bb[0], S1=bb[2]), l2, S))
out.sort(key=lambda t: -t[0]['bb']); json.dump(out, open(f'_t156d_mvO_{sys.argv[2]}.json', 'w')); print('kept', len(out))
