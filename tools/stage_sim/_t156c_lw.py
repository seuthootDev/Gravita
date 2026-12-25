import sys, json, copy, numpy as np, t156c_g as G
o, l, S = json.load(open('t156c_w1.json'))[2]
l0 = copy.deepcopy(l); l0['planets'][G.FM]['p'] = (-5000.0, -5000.0)
for nm, L_ in (('cur', l), ('noflare', l0)):
    X = G.X_(L_, m=500); w, _ = G.Wn(L_, X); A = w.any(1); print(nm, 'Lw', A.mean().round(3), 'n', w.sum())
    # L 무리 모양: 이긴 L 칸 연속 구간
    idx = np.nonzero(A)[0]*12; runs = np.split(idx, np.nonzero(np.diff(idx) > 12)[0] + 1); print('  runs', [(int(r_[0]), int(r_[-1])) for r_ in runs][:40])
