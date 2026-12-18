# T142b: 좋은 앞 절반(펄서·블랙홀·초대질량·밀기 1)은 두고 뒤(반사판·웜홀·밀기 2·행성 L·Goal)만 다시 뽑기.
# python t142b_tail.py <src.json> <idx> <seed> <secs> → t142b_t_<seed>.json
import sys, os, json, time, copy, numpy as np, t142b_g as g
src = json.load(open(sys.argv[1]))[int(sys.argv[2])][1]; seed = int(sys.argv[3]); secs = float(sys.argv[4])
r = np.random.default_rng(seed); t0 = time.time(); best = []
st = (9, 8, 4, 15, 4); ax, o = g.lattice(src, st); W = o['res'] == 1; good = g.goodmask(o, W) & ~W[..., :1] & ~W[:, :, :1]
idx = np.argwhere(good.any(axis=(3, 4)))  # (L, A1, N1) 좋은 칸 — 그 칸들의 길을 표본으로
front = dict(src, refl=[], worm=[], planets=[]); front.pop('G', None)
n_ok = 0
while time.time() - t0 < secs:
    i, a, n_ = idx[r.integers(len(idx))]; L, A1, N1 = int(ax[0][i]), int(ax[1][a]), int(ax[2][n_])
    l = copy.deepcopy(front); q, xy = g.tr(l, L, A1, N1, maxf=900); ps = np.array(l['smbh'][0]['p'])
    dd = np.hypot(*(xy - ps).T); kn = int(np.argmin(dd)); ex = [j for j in range(kn, len(xy)) if dd[j] > 230]
    if not ex: continue
    l = g.tail(l, r, L, A1, N1, ex[0])
    if not l: continue
    n_ok += 1; s = g.evals(l)
    if not s: continue
    print(round(time.time() - t0), s, flush=True)
    if s['score'] > 0: best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't142b_t_{seed}.json', 'w'), default=float)
print(g.FAIL, 'tails', n_ok)
