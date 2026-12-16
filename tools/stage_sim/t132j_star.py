# T132j 별 자리: python t132j_star.py <json> <secs>
import sys, json, time, copy, numpy as np, sim33, t132j_lay as T
from scipy.ndimage import distance_transform_edt
l = json.load(open(sys.argv[1]))[0][1]; secs = float(sys.argv[2]); t0 = time.time()
LS, AS, NS, R, Q = T.grid(l, 4, 4, 2); W = R == 1; hold = W[:, :, -2:].any(axis=2)
Wb = W & ~hold[:, :, None]; D = distance_transform_edt(Wb, sampling=(4, 4, 2)); j = np.unravel_index(np.argmax(D), D.shape)
bL, bA, bN = int(LS[j[0]]), int(AS[j[1]]), int(NS[j[2]])
def xy_of(L, A, N):
    q = sim33.run(l, [L + A], [L + A + N], L=L, maxf=L + 2400, trace=True); return np.array([[t[0][0], t[1][0]] for t in q['tr']]), q
bxy, bq = xy_of(bL, bA, bN); print('base', bL, bA, bN, 'thrust', [bL + bA, bL + bA + bN], 'res', bq['res'][0], 'depth', D[j], flush=True)
fin = np.array(l['fin']['p']); r = np.random.default_rng(0); idx = np.argwhere(W); res = []
while time.time() - t0 < secs:
    a, b, c = idx[r.integers(len(idx))]; xy, qq = xy_of(int(LS[a]), int(AS[b]), int(NS[c])); xy = xy[:max(0, int(qq['fin_f'][0]) - int(LS[a]) - 20)]
    cand = [p for p in xy[::3] if np.hypot(*(bxy - p).T).min() > 25 and 60 < p[0] < 1860 and 60 < p[1] < 700 and np.hypot(*(p - fin)) > 80]
    if not cand: continue
    p = cand[r.integers(len(cand))]; m = copy.deepcopy(l); m['star'] = (float(p[0]), float(p[1]))
    _, _, _, R2, Q2 = T.grid(m, 4, 4, 2); G = np.array([q['got'] for q in Q2]).reshape(W.shape); SW = (R2 == 1) & G
    ratio = SW.sum()/max(1, W.sum()); ds = float(distance_transform_edt(SW, sampling=(4, 4, 2)).max()) if SW.any() else 0
    bg = sim33.run(m, [bL + bA], [bL + bA + bN], L=bL, maxf=bL + 2400)['got'][0]
    res.append((ds*(0.12 <= ratio <= 0.38)*(not bg), round(float(ratio), 3), ds, bool(bg), [round(float(p[0])), round(float(p[1]))]))
    print(res[-1], flush=True)
res.sort(key=lambda o: -o[0]); print('BEST', res[:4])
