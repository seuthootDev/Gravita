# T152h C22: 이른 L마다 (a1, N1, a2abs) 격자 → 승리 & 별 안 먹음 → 세 축 띠 ≥ BT 칸 → bands(다섯 축) 확인.
import json, sys, time, numpy as np, t152c_g as g, t152h_g as h, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]; l = dict(l, star=(1036.0, 252.0)); t0 = time.time(); BT = 6
A1 = np.arange(0, 61); N1 = np.arange(4, 32); A2 = np.arange(30, 151, 1)
M = np.stack([x.ravel() for x in np.meshgrid(A1, N1, A2, indexing='ij')], 1); G_ = M[:, 2] - M[:, 0] - M[:, 1]; okg = G_ >= 0; sh = (len(A1), len(N1), len(A2))
def runlen(m):
    out = []
    for ax in range(3):
        mm = np.moveaxis(m, ax, -1); n = mm.shape[-1]; f = np.zeros(mm.shape, int); b = np.zeros(mm.shape, int)
        for i in range(n): f[..., i] = (f[..., i-1] + 1 if i else 1) * mm[..., i]
        for i in range(n-1, -1, -1): b[..., i] = (b[..., i+1] + 1 if i < n-1 else 1) * mm[..., i]
        out.append(np.moveaxis(np.minimum(f, 10) + np.minimum(b, 10) - 1, -1, ax))
    return np.minimum(np.minimum(out[0], out[1]), out[2])
LS = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else list(range(78, 104, 2)) + list(range(212, 260, 2))
res = []
for L in LS:
    q = F.run(l, L, M[:, 0], M[:, 1], np.maximum(G_, 0), 31, maxf=1000); w = ((q['res'] == 1) & okg).reshape(sh); wg = (w & ~q['got'].reshape(sh))
    rl = runlen(w); c = np.argwhere((rl >= BT) & wg)
    print(L, 'wins', int(w.sum()), 'nostar', int(wg.sum()), 'robust nostar', len(c), round(time.time() - t0), flush=True)
    for k in c[np.argsort(-rl[tuple(c.T)])][:3]:
        res.append((L, int(A1[k[0]]), int(N1[k[1]]), int(A2[k[2]] - A1[k[0]] - N1[k[1]]), 31))
print('cand', res, flush=True); out = []
one = lambda l_, s: int(F.run(l_, *[[x] for x in s], maxf=1000)['res'][0] == 1)
for s in res:
    b = g.bands(l, list(s)); ex = dict(nt=one(g.rm(l, ('turret', 0)), s), n1=one(l, [s[0], s[1], 0, s[2] + s[3], s[4]]), n2=one(l, list(s[:4]) + [0]), nw=one(h.nowm(l), s))
    out.append((min(b), s, b, ex)); print(out[-1], flush=True)
json.dump(sorted(out, key=lambda t: -t[0]), open('_t152h_l7.json', 'w'))
