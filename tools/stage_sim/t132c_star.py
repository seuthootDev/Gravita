# T132c 별 자리: 이긴 궤적(조작 × L × n2) 모아 칸마다 지나는 비율 → 0.15~0.35, 기본 해법은 안 지남
import numpy as np, sim33, t132c_lay as T, t132c_loc as Lc, t132c_tl as TL
l = T.lay(fuel=Lc.F); P, wf = TL.ctrls(l)
Ls = list(range(0, 900, 12)); n2s = np.arange(0, 49, 4)
W, cap, seal = TL.sweep(l, P, wf, Ls, n2s=n2s)
idx = np.argwhere(W)
rng = np.random.default_rng(0); idx = idx[rng.permutation(len(idx))[:1500]]
paths = []
for li, j, ni in idx:
    L = Ls[li]; n0, a, n1 = P[j]; w = wf[j]
    r = sim33.run(l, [L], [L+n0], A2=[L+a], B2=[L+a+n1], A3=[L+w+5], B3=[L+w+5+n2s[ni]], L=L, maxf=L+1400, trace=True)
    if r['res'][0] != 1: continue
    paths.append(np.array([(float(t[0][0]), float(t[1][0])) for t in r['tr']]))
r0 = sim33.run(l, [438], [456], A2=[662], B2=[692], A3=[989], B3=[1013], L=438, maxf=1838, trace=True)
p0 = np.array([(float(t[0][0]), float(t[1][0])) for t in r0['tr']])
cells = {}
for k, p in enumerate(paths):
    for c in set(zip((p[:, 0]//20).astype(int).tolist(), (p[:, 1]//20).astype(int).tolist())): cells.setdefault(c, set()).add(k)
out = []
for (cx, cy), ks in cells.items():
    x, y = cx*20+10, cy*20+10
    if not (40 < x < 1400 and 40 < y < 716): continue
    frac = sum(1 for k in ks if np.min(np.hypot(paths[k][:, 0]-x, paths[k][:, 1]-y)) < 30) / len(paths)
    if 0.08 <= frac <= 0.4 and np.min(np.hypot(p0[:, 0]-x, p0[:, 1]-y)) > 45:
        out.append((round(frac, 2), (x, y)))
out.sort(key=lambda o: -o[0])
print(len(paths), out[:25]); np.save("t132c_paths.npy", np.array(paths, dtype=object), allow_pickle=True)
