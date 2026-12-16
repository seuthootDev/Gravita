import json, numpy as np, t132h_s as S
c = json.load(open('t132h_e0.json')); S.LS1 = np.arange(0, 300, 1)
w, cf = S.m1(c); Ls = S.LS1[w]; E = cf[w]
print('n L', len(Ls), 'E', E.min(), E.max())
T = np.load('_t132h_roomT.npy')[:, :61]   # [E/3, N 0..60], 0 = 답(o)
best = []
for s in range(0, 300, 3):
    rows = ((E + s) % 300) // 3
    R = T[rows] == 0
    reach = R.any(1).mean()
    if reach == 0: continue
    lo = np.array([np.where(r)[0].min() if r.any() else -1 for r in R]); hi = np.array([np.where(r)[0].max() if r.any() else -1 for r in R])
    wd = (R.sum(1))[R.any(1)]
    best.append((s, round(reach, 2), int(wd.min()), lo[lo >= 0].min(), lo.max(), hi[hi >= 0].min(), hi.max(), int(R[:, 0].sum()), int(R[:, 60].sum())))
for b in best: print(b)
