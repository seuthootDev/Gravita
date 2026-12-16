# T137d 주황 블랙홀 자리 찾기(나머지 고정): 창 0.15~0.42 + N 띠 넓음. python t137d_oh.py <seed> <secs>
import sys, time, json, numpy as np, sim34, t137d_lay as Y
A = np.arange(0, 91, 6); N = np.arange(0, 61, 2); AA, NN = [g.ravel() for g in np.meshgrid(A, N, indexing='ij')]
def ev(oh, Ls=range(0, 240, 4), freeze=True):
    l = Y.main1(oh=oh, room=False)
    if not freeze: l['turret'] = []
    R = []
    for L in Ls:
        o = sim34.run(l, L+AA, L+AA+NN, L=L, maxf=L+900); R.append(o['res'] == 17)
    return np.array(R).reshape(len(Ls), len(A), len(N))
def band(R):
    w = []
    for r in R.reshape(-1, len(N)):
        if not r.any(): continue
        b = 0; m = 0
        for x in r:
            b = b+1 if x else 0; m = max(m, b)
        w.append(m*2)
    return np.median(w) if w else 0
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        oh = (float(rng.uniform(960, 1200)), float(rng.uniform(180, 380)))
        if min(np.hypot(oh[0]-p[0], oh[1]-p[1]) for p in (Y.LAVA['p'], Y.J1['p'], Y.J2['p'], Y.FREEZE['p'])) < 110: continue
        k += 1; R = ev(oh, Ls=range(0, 240, 8)); f = R.any((1, 2)).mean()
        if not (0.12 <= f <= 0.45): continue
        b = band(R)
        if b < 6 or R[:, :, 0].any() or f > 0.4: continue
        R4 = ev(oh, Ls=range(0, 240, 2)); f = R4.any((1, 2)).mean()
        if R4[:, :, 0].any() or f > 0.405: continue
        f2 = ev(oh, Ls=range(0, 240, 8), freeze=False).any((1, 2)).mean()
        print('OH', [round(oh[0], 1), round(oh[1], 1)], 'f %.3f nofreeze %.3f band %.1f cnt %d' % (f, f2, b, R.sum()), flush=True)
    print('tried', k)
