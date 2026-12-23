# T152h 별(셋째 바퀴): 기본 해법 L 고정, (a1, N1, g, N2) 격자에서 이웃 ±3이 모두 이기는 "튼튼한" 칸만 → 그 길들이 지나고 기본 길은 안 지나는 별 자리.
# python t152h_star.py <in.json> → t152h_star.json (별/WIN = 넓은 표본 이긴 입력 중 별을 먹는 비율)
import sys, json, math, time, numpy as np, t152h_g as h, t152c_g as g, t152h_fast as F
from scipy.ndimage import binary_erosion
o, l, S = json.load(open(sys.argv[1]))[0]; SOL = json.loads(sys.argv[2]) if len(sys.argv) > 2 else [1956, 12, 17, 50, 40]; t0 = time.time()
EK = int(__import__("os").environ.get("EK", 5)); ax = [np.arange(0, 41), np.arange(2, 34), np.arange(40, 161), np.arange(8, 41, 4)]  # a1, N1, 밀기 2 시작 절대(a2), N2 — bands와 같은 축
M = np.stack([x.ravel() for x in np.meshgrid(*ax, indexing='ij')], 1)
M[:, 2] = M[:, 2] - M[:, 0] - M[:, 1]; ok_ = M[:, 2] >= 0; q = F.run(l, SOL[0], M[:, 0], M[:, 1], np.maximum(M[:, 2], 0), M[:, 3], maxf=1000); q['res'][~ok_] = 0; w = (q['res'] == 1).reshape([len(a) for a in ax])

e = w.copy()
for k_ in range(3): sh = [1, 1, 1, 1]; sh[k_] = EK; e &= binary_erosion(w, np.ones(sh, bool))  # 축마다 ±(EK//2) (bands처럼 십자)
R = M[e.ravel()]; print('wins', int(w.sum()), 'robust', len(R), round(time.time() - t0), flush=True)
z = F.run(l, SOL[0], R[:, 0], R[:, 1], R[:, 2], R[:, 3], maxf=1000, trace=True); x = np.array([t[0] for t in z['tr']]); y = np.array([t[1] for t in z['tr']]); f = np.arange(len(x))[:, None]; x[f >= z['fr'][None]] = np.nan
zb = F.run(l, *[[v] for v in SOL], maxf=1000, trace=True); bx = np.array([t[0][0] for t in zb['tr']]); by = np.array([t[1][0] for t in zb['tr']])
X = h.X_(l, m=1000, seed=3, step=12); V = g.wins(X, h.Wn(l, X)[0]); zz = F.run(l, *[V[:, i] for i in range(5)], maxf=1000, trace=True)
wx = np.array([t[0] for t in zz['tr']])[::2]; wy = np.array([t[1] for t in zz['tr']])[::2]; f = np.arange(len(wx))[:, None]*2; wx[f >= zz['fr'][None]] = np.nan
SR = float(F.M.STAR_R); ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [w_['p'] for w_ in l['worm']] + [l['G']]; out = []
for px in np.arange(100, 1550, 10.):
    for py in np.arange(50, 710, 10.):
        if min(math.dist((px, py), o_) for o_ in ob) < 80 or np.min(np.hypot(bx - px, by - py)) < SR + 12: continue
        hr = np.nanmin(np.hypot(x - px, y - py), 0) < SR - 4
        if not hr.any(): continue
        sw = float((np.nanmin(np.hypot(wx - px, wy - py), 0) < SR).mean())
        out.append((int(hr.sum()), round(sw, 3), (float(px), float(py)), [SOL[0]] + R[np.where(hr)[0][int(hr.sum())//2]].tolist()))
out.sort(key=lambda t: (-(0.12 <= t[1] <= 0.38), -t[0])); print(out[:12]); json.dump(out[:40], open('t152h_star.json', 'w'))
