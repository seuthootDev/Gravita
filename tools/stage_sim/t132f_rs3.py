# T132f 무작위 배치 3: 방치 = 행성 M에 떨어짐 → 밀기 1(M 곁, 건 창) → 밀기 2(자기장 영역 안, TGF 섬광 전)
# python t132f_rs3.py <seed> <secs>
import sys, json, time, copy, numpy as np, sim33
from sim9 import PLANET
import t132f_rs2 as R2
W_, H_ = 1600, 756
def stream(lay):
    Ls = np.arange(0, 240, 12); ks = []
    M = np.array(lay['planets'][0]['p'])
    for L in Ls:
        q = sim33.run(lay, [L], [L], L=int(L), maxf=int(L)+1100, trace=True)
        if q['res'][0] == 15 or not q['tr']: continue
        xy = np.array([[t[0][0], t[1][0]] for t in q['tr']]); ks.append(int(np.argmin(np.hypot(*(xy - M).T))))
    if len(ks) < 5: return None
    kM = int(np.median(ks)) - 40
    A1 = np.arange(max(0, kM-150), kM+61, 15); N1 = np.arange(6, 41, 6)
    tr = []
    for L in Ls[::2]:
        A = np.repeat(A1, len(N1)) + L; N = np.tile(N1, len(A1))
        q = sim33.run(lay, A, A+N, L=int(L), maxf=int(L)+1300, trace=True)
        for e in range(len(A)):
            xy = np.array([[t[0][e], t[1][e], t[2][e], t[3][e]] for t in q['tr']])
            if (xy[:, 0] > 1000).any() and q['res'][e] in (0, 4): tr.append((L, xy))
    return kM, tr
def back(r, lay, kM, tr):
    L, xy = tr[r.integers(len(tr))]; xq = r.uniform(950, 1250)
    if not (xy[:, 0] > xq).any(): return None
    k = int(np.argmax(xy[:, 0] > xq)); Q = xy[k, :2]; d = xy[k, 2:]/np.hypot(*xy[k, 2:]); n = np.array([-d[1], d[0]])
    if not (60 < Q[1] < H_-60): return None
    cls = int(r.choice([1, 2])); b = PLANET[cls][0]; M = Q + n*r.choice([-1, 1])*(b + r.uniform(15, 80))
    if not (70 < M[0] < W_-70 and 70 < M[1] < H_-70): return None
    T = Q + d*r.uniform(60, 220) + n*r.uniform(-120, 120)
    T = (float(np.clip(T[0], 900, 1540)), float(np.clip(T[1], 70, 686)))
    lay = dict(lay, planets=lay['planets'] + [dict(p=(float(M[0]), float(M[1])), cls=cls, ab='mag', spin=int(r.choice([-1, 1]))),
                                              dict(p=T, cls=0, ab='tgf', phase=round(r.uniform(0, 4), 4))])
    lay['G'] = (float(r.uniform(1280, 1530)), float(r.uniform(100, 656)))
    return lay, k
def grid(kM, k2, Lstep=12, As=15):
    LS = np.arange(0, 240, Lstep); A1 = np.arange(max(0, kM-150), kM+61, As); N1 = np.arange(0, 41, 4); A2 = np.arange(k2-80, k2+81, As); N2 = np.arange(0, 49, 4)
    P = np.array(np.meshgrid(LS, A1, N1, A2, N2, indexing='ij')).reshape(5, -1).T
    P = P[P[:, 3] > P[:, 1] + P[:, 2]]
    return P, LS, N2
def ev(lay, P, maxrel=1400, **kw):
    res = np.zeros(len(P), int); fz = np.zeros(len(P), int); used = np.zeros(len(P))
    for L0 in np.unique(P[:, 0]):
        m = P[:, 0] == L0; Q = P[m]
        r = sim33.run(lay, L0+Q[:, 1], L0+Q[:, 1]+Q[:, 2], A2=L0+Q[:, 3], B2=L0+Q[:, 3]+Q[:, 4], L=int(L0), maxf=int(L0)+maxrel, **kw)
        res[m] = r['res']; fz[m] = r['frz_n']; used[m] = r['used']
    return res, fz, used
def score(lay, kM, k2):
    P, LS, N2 = grid(kM, k2); res, fz, used = ev(lay, P); W = res == 1
    if W.sum() < 60: return None
    idle = (W & (P[:, 2] == 0) & (P[:, 4] == 0)).sum(); one = (W & ((P[:, 2] == 0) | (P[:, 4] == 0))).sum() / W.sum()
    nofrz = (W & (fz == 0)).sum(); Lw = len(set(P[W, 0])) / len(LS)
    g = {}
    for row in P[W]: g.setdefault(tuple(row[:4]), []).append(row[4])
    unb = sum(1 for v in g.values() if N2[-1] in v) / max(len(g), 1)
    lowfuel = (W & (used <= 0.9)).sum() / W.sum()
    l2 = copy.deepcopy(lay); l2['planets'][1].pop('ab'); r2, _, _ = ev(l2, P); keep_m = ((r2 == 1) & W).sum() / W.sum()
    l3 = copy.deepcopy(lay); l3['planets'][2].pop('ab'); r3, _, _ = ev(l3, P); dt = ((r3 == 1) ^ W).sum() / W.sum()
    l4 = copy.deepcopy(lay); l4['turret'] = [t for t in l4['turret'] if t['kind'] != 'gun']; r4, _, _ = ev(l4, P); dg = ((r4 == 1) ^ W).sum() / W.sum()
    s = W.sum() * (1 - nofrz / W.sum())**2 * (1 - unb)**2 * lowfuel * (1.0 if Lw <= 0.6 else 0.6) * (0 if idle else 1) * (1 - keep_m) * min(1, dt*3) * min(1, dg*2) * (1 - one)
    return dict(score=float(s), kM=kM, k2=k2, W=int(W.sum()), n=len(P), idle=int(idle), one=round(float(one), 3), nofrz=int(nofrz), Lw=round(Lw, 3), unb=round(unb, 3),
                lowfuel=round(float(lowfuel), 3), keep_nomag=round(float(keep_m), 3), tgf_diff=round(float(dt), 3), gun_diff=round(float(dg), 3))
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); best = []; t0 = time.time(); i = j = 0
    while time.time() - t0 < secs:
        i += 1
        f = (R2.front2 if '--h' in sys.argv else R2.front)(r); st = stream(f)
        if not st or len(st[1]) < 4: continue
        kM, tr = st
        for _ in range(3):
            o = back(r, f, kM, tr)
            if not o: continue
            j += 1; lay, k2 = o; s = score(lay, kM, k2)
            if s and s['score'] == 0: print('zero', s, flush=True)
            if s and s['score'] > 0: best.append((s, lay)); print(s, flush=True); json.dump([(s, l) for s, l in sorted(best, key=lambda x: -x[0]['score'])[:20]], open(f't132f_rs3_{seed}.json', 'w'), default=float)
    best.sort(key=lambda x: -x[0]['score'])
    json.dump([(s, l) for s, l in best[:20]], open(f't132f_rs3_{seed}.json', 'w'), default=float)
    print('fronts', i, 'scored', j, 'kept', len(best), 'sec', round(time.time()-t0, 1))
