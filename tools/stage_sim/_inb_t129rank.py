import json, numpy as np, t147i_g as g
l = json.load(open('t147i_c.json'))['l']
W = np.concatenate([np.load(f'_inb_t129_{a}.npz')['W'] for a in (0, 10)])
Ls = sorted(set(W[:, 0].astype(int).tolist())); seg = []; s = p = Ls[0]
for x in Ls[1:]:
    if x != p + 1: seg.append((s, p)); s = x
    p = x
seg.append((s, p)); print('wins', len(W), 'L with wins', len(Ls), 'windows', seg)
print('fuel pct', np.percentile(W[:, 5], [5, 50, 95]).round(2))
# 꾹·밀기 빼기 확인 (표본)
X = W[:, :5].astype(int).T
print('noN2 wins', int((g.go(l, [X[0], X[1], X[2], X[3], X[4] * 0])['res'] == 1).sum()), 'noN1 wins', int((g.go(l, [X[0], X[1], X[2] * 0, X[3] + X[2], X[4]])['res'] == 1).sum()), '/', len(W))
C = W[(W[:, 0] <= 300) & (W[:, 5] >= .6) & (W[:, 5] <= .9)]; print('cands', len(C))
r = np.random.default_rng(0); C = C[r.choice(len(C), min(len(C), 1500), replace=False)]
res = []
for v in C:
    b = g.bands(l, v[:5].astype(int).tolist()); res.append((min(b), sum(b), v[:5].astype(int).tolist(), b, round(float(v[5]), 3)))
res.sort(reverse=True)
for x in res[:15]: print(x)
