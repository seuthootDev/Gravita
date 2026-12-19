# T142e Stage 115 피날레 탐색: 퍼즐 후보(t142e_g_<seed>.json[idx])의 좋은 승리 묶음을 진입 원(임시 Goal 자리 r44)으로 들여보내
#  입력 없이(밀기는 진입 전에 끝남) 초대질량 F 고리 틈 → Goal에 닿는 비율을 잰다. F 자리·위상·Goal을 무작위 + 궤적 위 Goal 후보로 고름.
# python t142e_fin.py <seed> <idx> <secs> [rs] → t142e_fin_<seed>_<idx>.json
import sys, os, json, time, numpy as np, sim36
import t142e_g as g
GR = 26 + sim36.REACH
def entries(l, n=240, rs=0):
    ax, o = g.lattice(l); W = o['res'] == 1
    good = W & ~W[..., :1] & ~W[..., -1:] & (o['bo'] > 0)
    idx = np.argwhere(good); r = np.random.default_rng(rs)
    if len(idx) > n: idx = idx[r.choice(len(idx), n, replace=False)]
    LS, AS, NS = ax
    return [(int(LS[i]), int(AS[j]), int(NS[k])) for i, j, k in idx]
def full(l, F, G=None):
    d = {k: v for k, v in l.items() if k != 'G'}; d['fin'] = dict(p=tuple(l['G']), r=float(os.environ.get('FR', 44)), vmax=float(os.environ.get('FV', l['vmax'])))
    d['smbh'] = [h for h in l['smbh'] if not h.get('fin')] + ([dict(F, fin=True)] if F else [])
    if G is not None: d['G'] = tuple(G)
    return d
def runall(d, E, trace=False, maxf=1500):
    by = {}
    for e, (L, A, N) in enumerate(E): by.setdefault(L, []).append((e, A, N))
    res = np.zeros(len(E), int); fr = np.zeros(len(E), int); ff = np.zeros(len(E), int); TR = [None]*len(E)
    for L, lst in by.items():
        A = np.array([L + a for _, a, _ in lst]); B = np.array([L + a + n for _, a, n in lst])
        q = sim36.run(d, A, B, L=L, maxf=L + maxf, trace=trace)
        for j, (e, _, _) in enumerate(lst):
            res[e] = q['res'][j]; fr[e] = q['fr'][j]; ff[e] = q['fin_f'][j]
            if trace:
                k = int(q['fr'][j]) if q['res'][j] else len(q['tr'])
                TR[e] = np.array([[t[0][j], t[1][j]] for t in q['tr'][:k]])
    return res, fr, ff, TR
def score_goal(TR, res, ok, Gp):
    hit = 0
    for e in range(len(TR)):
        if not ok[e]: continue
        if np.min(np.hypot(*(TR[e] - Gp).T)) < GR - 2: hit += 1
    return hit/len(TR)
import _t142e_sim36nd as ND
def runnd(d, E, maxf=1500):
    by = {}; TR = [None]*len(E); res = np.zeros(len(E), int)
    for e, (L, A, N) in enumerate(E): by.setdefault(L, []).append((e, A, N))
    for L, lst in by.items():
        A = np.array([L + a for _, a, _ in lst]); B = np.array([L + a + n for _, a, n in lst])
        q = ND.run(d, A, B, L=L, maxf=L + maxf, trace=True)
        for j, (e, _, _) in enumerate(lst):
            res[e] = q['res'][j]; k = int(q['fr'][j]) if q['res'][j] else len(q['tr'])
            TR[e] = np.array([[t[0][j], t[1][j]] for t in q['tr'][:k]])
    return res, TR
def crossings(T, P):
    d = np.hypot(*(T - P).T) - 180.0; k = np.where((np.abs(d) <= 6) | (np.r_[False, d[1:]*d[:-1] < 0]))[0]
    th = np.degrees(np.arctan2(T[k, 1] - P[1], T[k, 0] - P[0])); return k, th
PH = np.arange(0, 360, 2.0)
def best_for(TR, P, r, E, ncand=40):
    n = len(TR); info = []
    for T, (L_, _, _) in zip(TR, E):
        k, th = crossings(T, P); k = k + L_; x = (th[None, :] - PH[:, None] - k[None, :]) % 180.0; okc = (x < 30) | (x > 150)
        info.append((k, okc))
    deep = [e for e in range(n) if len(TR[e]) and np.min(np.hypot(*(TR[e] - P).T)) < 172]
    if len(deep) < 0.5*n: return None
    best = (0, None, None)
    refs = [deep[i] for i in r.choice(len(deep), min(4, len(deep)), replace=False)]
    for e0 in refs:
        T0 = TR[e0]; d0 = np.hypot(*(T0 - P).T); k0 = int(np.argmin(d0))
        cand = [T0[k] for k in range(k0 + 8, len(T0), 5) if 60 < T0[k][0] < 1740 and 60 < T0[k][1] < 696 and (d0[k] > float(os.environ.get('GD', 230)) or 60 < d0[k] < 150)]
        for Gp in cand[:ncand]:
            win = np.zeros(len(PH))
            for e in deep:
                dg = np.hypot(*(TR[e] - Gp).T); kk = np.where(dg < GR - 2)[0]
                if not len(kk): continue
                kg = kk[0] + E[e][0]; k, okc = info[e]; m = k < kg
                win += okc[:, m].all(axis=1) if m.any() else 1
            i = int(np.argmax(win))
            if win[i]/n > best[0]: best = (win[i]/n, Gp, PH[i])
    return best
if __name__ == '__main__':
    seed, idx, secs = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); rs = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    sc, l = json.load(open(f't142e_g_{seed}.json'))[idx]
    E = entries(l, n=int(os.environ.get('NE', 120)), rs=rs); r = np.random.default_rng(rs + 7); t0 = time.time(); best = []
    Gx = np.array(l['G']); smp = [np.array(h['p']) for h in l['smbh']]; FL = {}
    print('entries', len(E), flush=True)
    while time.time() - t0 < secs:
        P = np.array([r.uniform(1250, 1650), r.uniform(150, 606)])
        if np.hypot(*(P - Gx)) < 200 or any(np.hypot(*(P - s)) < 600 for s in smp): continue
        F = dict(p=(round(float(P[0]), 1), round(float(P[1]), 1)), phase=0.0)
        res, TR = runnd(full(l, F), E)
        b = best_for(TR, P, r, E)
        if b is None: FL['shallow'] = FL.get('shallow', 0) + 1; continue
        FL.setdefault('pres', []).append(round(float(b[0]), 2))
        if b[0] < float(os.environ.get('PRE', 0.6)): FL['low'] = FL.get('low', 0) + 1; continue
        F['phase'] = float(b[2]); Gp = b[1]
        res2, _, _, _ = runall(full(l, F, Gp), E); fr_ = float((res2 == 1).mean())
        resP, _, _, _ = runall(full(l, dict(F, item='ability_off'), Gp), E); frP = float((resP == 1).mean())
        out = dict(F=F, G=[round(float(Gp[0]), 1), round(float(Gp[1]), 1)], pre=round(float(b[0]), 3), goal=round(fr_, 3), plain=round(frP, 3))
        print(out, flush=True)
        best.append(out); best.sort(key=lambda o: -(o['goal'] - o['plain'])); json.dump(best[:20], open(f't142e_fin_{seed}_{idx}.json', 'w'))
    FL['pres'] = sorted(FL.get('pres', []))[-15:]; print(FL, 'sec', round(time.time() - t0))
