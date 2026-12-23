# T152h C22(출발 ≤ 300f): L 0~360 걸음 1 전부 × 밀기 무작위 표본 → 별 안 먹는 승리 → 밀도 높은 것 → bands(승리) ≥ 6 + 하나만 빼도 짐.
import json, sys, time, numpy as np, t152c_g as g, t152h_g as h, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]; l = dict(l, star=(1036.0, 252.0)); t0 = time.time(); T = h.tk(l)
r = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 0); NS = int(sys.argv[2]) if len(sys.argv) > 2 else 3000; LMAX = int(sys.argv[3]) if len(sys.argv) > 3 else 361
LS = np.r_[np.arange(78, 104), np.arange(212, 260)] if LMAX == 0 else np.arange(0, LMAX); Ls = np.repeat(LS, NS); n = len(Ls); I = lambda a, b: r.integers(a, b, n)
X = np.stack([Ls, I(0, 150), I(1, T + 1), I(0, 300), I(1, T + 1)], 1); q = F.run(l, *X.T, maxf=1000)
w = (q['res'] == 1) & ~q['got']; V = X[w]; print('T', T, 'runs', n, 'wins(no star)', len(V), 'got-wins', int(((q['res'] == 1) & q['got']).sum()), round(time.time() - t0), flush=True)
if not len(V): sys.exit()
print('L with wins', np.unique(V[:, 0]).tolist()[:200])
sc = np.array([(np.abs(V - v) <= (6, 9, 6, 9, 6)).all(1).sum() for v in V[:4000]]); order = np.argsort(-sc)
one = lambda l_, s: int(F.run(l_, *[[x] for x in s], maxf=1000)['res'][0] == 1)
out = []
for i in order[:40]:
    s = V[i].tolist(); b = g.bands(l, s); m = min(b)
    if m < 5: continue
    ex = dict(nt=one(g.rm(l, ('turret', 0)), s), n1=one(l, [s[0], s[1], 0, s[2] + s[3], s[4]]), n2=one(l, s[:4] + [0]), nw=one(h.nowm(l), s))
    out.append((m, s, b, ex)); print(out[-1], flush=True)
print('done', round(time.time() - t0)); json.dump(sorted(out, key=lambda t: -t[0])[:20], open('_t152h_l6.json', 'w'))
