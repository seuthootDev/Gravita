# T158c Stage 148 층 3 생성기 b(둘째 바퀴 설계 고침): 층 3 해법 = L + 밀기 1(A1, N1: 층 2처럼 허리케인에 듦) + 밀기 2(A2, N2: 웜홀 출구 뒤 링 안).
#  왜: 출발만 길은 허리케인에 바뀌면 폭풍 몸체(9)·맵 밖(4)으로만 가서 "허리케인만 가는 칸"이 0(_t158c_l3h.py) -> 입구를 출발만 길에 두면 ● 없이도 이김(t158c_g3 후보 넷 모두).
#  ① 입구 = 층 2 이긴 입력(블랙홀 B로 가던 길)의 층 3 길(블랙홀 B 없음) 중 허리케인 없는 밀기 다발이 안 가는 자리
#  ② 출구 = 웜홀 없는 층 3 길(허리케인 있음·없음, 밀기 다발)이 안 가는 빈 곳 ③ 강화 TGF = 출구 뒤 길 곁 ④ Goal = 밀기 2 다발이 가고 밀기 2 없는 길이 안 가는 칸
# python t158c_g3b.py <in.json> <idx> <seed> <secs> -> t158c_l3b_<seed>.json   fu[2] = fu[1] + FU3(기본 .35)
import sys, json, time, copy, os, math, numpy as np, t158c_g as g
V_ = np.array; FAIL = g.FAIL; FU3 = float(os.environ.get('FU3', .35)); WR = float(os.environ.get('WR', 40))
def go5(l, L, A1, N1, A2, N2, mode=3, maxf=1300, **kw):
    L, A1, N1, A2, N2 = [np.asarray(x, int).ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, int)) for x in (L, A1, N1, A2, N2)])]
    B2 = np.where(N2 > 0, A2 + N2, A2)
    return g.F.M.run(g.full(l, mode, kw.pop('elA', 'ans'), kw.pop('elB', 'ans'), kw.pop('off', ())), A1, A1 + N1, L=0, A2=A2, B2=B2, maxf=maxf, shift=L % g.PER, **kw)
def p2set(l, n=int(os.environ.get('NP2', 1500)), seed=0):  # 층 2 이긴 입력(L, A1, N1)
    G = g.grid1(l, 2); idx = np.argwhere(G); r = np.random.default_rng(seed)
    if len(idx) > n: idx = idx[r.choice(len(idx), n, replace=False)]
    return np.c_[g.LS[idx[:, 0]], idx[:, 1]*6, 3 + idx[:, 2]*3]
def bundle(l, n, t, seed=1, A1m=211):
    r = np.random.default_rng(seed); return r.integers(0, g.PER, n), r.integers(0, A1m, n), r.integers(3, t + 1, n)
def entf(T, E, rr=24):
    d = np.hypot(T[:, 0] - E[0], T[:, 1] - E[1]); k = np.nonzero(d < rr)[0]; return int(k[0]) if len(k) else -1
def traj(q, j):
    tr = q['tr']; e = len(tr) if q['res'][j] == 0 else int(q['fr'][j]); return V_([(tr[f][0][j], tr[f][1][j]) for f in range(e)])
def st3b(r, l, P, NoG, NoHU):
    t = g.tk(l, 3); z = np.zeros(len(P), int)
    q = go5(l, P[:, 0], P[:, 1], P[:, 2], z, z, elB=None, maxf=900, trace=True)
    cov = {}  # 칸(20px)마다 지나는 L 집합(허리케인 없는 다발이 안 가는 칸만)
    for j in range(len(P)):
        T = traj(q, j)
        for k in range(80, len(T), 2):
            x, y = T[k]
            if g.inb(T[k], 90) and not NoHU[int(x//40), int(y//40)] and all(g.dist(T[k], p['p']) > 140 for p in l['planets']): cov.setdefault((int(x//20), int(y//20)), set()).add(int(P[j, 0]//8))
    top = sorted(cov.items(), key=lambda kv: -len(kv[1]))[:12]
    if os.environ.get('DBG'): print('cov top', [(k, len(v)) for k, v in top[:6]], flush=True)
    if not top: return g.no('3e0')
    for _ in range(25):
        c_, Ls_ = top[int(r.integers(len(top)))]; Ein = V_([(c_[0] + .5)*20, (c_[1] + .5)*20])
        cand = [(x, y) for x in range(120, g.W - 100, 40) for y in range(120, g.H - 100, 40) if not NoG[int(x//40), int(y//40)] and g.dist((x, y), Ein) > 350 and all(g.dist((x, y), p['p']) > 200 for p in l['planets'])]
        if not cand: g.no('3x0'); continue
        Ex = cand[int(r.integers(len(cand)))]; l2 = dict(l, WO=[g.rd(Ein), g.rd(Ex)], WR=WR)
        qw = go5(l2, P[:, 0], P[:, 1], P[:, 2], z, z, maxf=1100, trace=True); got = []
        for jj in range(len(P)):
            T2 = traj(qw, jj); k = entf(T2, Ex) if len(T2) else -1
            if k > 0: got.append((jj, k, T2))
        Lg = len(set((P[[a[0] for a in got], 0]//8).tolist()))
        if Lg < .22*g.PER/8: g.no('3e1'); continue
        Pg = P[[a[0] for a in got]]
        if (qw['res'] == 1).any(): g.no('3e2'); continue
        jj, k, T2 = got[int(r.integers(len(got)))]; kk = [k2 for k2 in range(k + 30, min(len(T2), k + 110)) if g.inb(T2[k2], 120)]
        if not kk: g.no('3t0'); continue
        k2 = int(r.choice(kk)); h = T2[min(k2 + 1, len(T2) - 1)] - T2[k2 - 1]; hn = V_([-h[1], h[0]])/max(1e-6, np.hypot(*h)); pt = T2[k2] + r.choice([-1, 1])*r.uniform(60, 150)*hn
        if not g.inb(pt, 60) or any(g.dist(pt, p['p']) < 190 for p in l['planets']) or g.dist(pt, Ein) < 150: g.no('3t1'); continue
        l3 = copy.deepcopy(l2); l3['planets'] = l3['planets'][:2] + [dict(p=g.rd(pt), cls=0, ab='tgf', strong=True, phase=round(float(r.uniform(0, 4)), 3))]
        n = 4000; ia = r.integers(len(got), size=n); PP = P[[got[a][0] for a in ia]]; K = V_([got[a][1] for a in ia]); N2 = np.maximum(3, np.minimum(t - PP[:, 2], r.integers(3, t + 1, n)))
        qp = go5(l3, PP[:, 0], PP[:, 1], PP[:, 2], K + r.integers(0, 150, n), N2, trace=True); q0 = go5(l3, P[:, 0], P[:, 1], P[:, 2], z, z, trace=True)
        if (q0['res'] == 1).any(): g.no('3i'); continue
        D = g.dens_(qp); Bad = (g.dens_(q0) > 0) | NoHU  # 웜홀 없이 이김은 뒤에 직접 잼(NoG 칸 막기는 지도 절반이라 Goal 칸 0)
        cs = [(D[a, b], ((a + .5)*40, (b + .5)*40)) for a in range(D.shape[0]) for b in range(D.shape[1]) if D[a, b] > .01 and not Bad[a, b] and g.inb(((a + .5)*40, (b + .5)*40), 70)]
        cs = [c for c in cs if g.dist(c[1], Ex) > 160 and all(g.dist(c[1], p['p']) > g.M.PLANET[p['cls']][0] + 70 for p in l3['planets'])]
        if not cs: g.no('3g0'); continue
        cs.sort(key=lambda c: -c[0]); best = None
        for _, Gp in cs[:int(os.environ.get('NG3', 8))]:  # Goal 자리마다 직접: 밀기 2 없이 0 · 창
            l4 = dict(copy.deepcopy(l3), G=g.rd(Gp))
            if (go5(l4, P[:, 0], P[:, 1], P[:, 2], z, z)['res'] == 1).any(): g.no('3gi'); continue
            w, _ = win3(l4, Pg); d = g.wd(w)
            if best is None or d < best[0]: best = (d, l4, w)
            if d == 0: break
        if best and best[2] >= .1: return best[1]
        g.no('3gw')
    return None
def win3(l, P, sA=8, nA=20, sN=4):  # 층 3 창: P(층 2 이긴 L·A1·N1)마다 출구 뒤 밀기 2 격자 -> 이긴 L 비율(PER 전체)
    t = g.tk(l, 3); z = np.zeros(len(P), int); q = go5(l, P[:, 0], P[:, 1], P[:, 2], z, z, maxf=1100, trace=True); ex = l['WO'][1]; rows = []
    for j in range(len(P)):
        T = traj(q, j); k = entf(T, ex) if len(T) else -1
        if k < 0: continue
        for a in range(0, nA*sA, sA):
            for n2 in range(3, t - P[j, 2] + 1, sN): rows.append((P[j, 0], P[j, 1], P[j, 2], k + a, n2, j))
    if not rows: return 0., None
    R = V_(rows); w = go5(l, R[:, 0], R[:, 1], R[:, 2], R[:, 3], R[:, 4])['res'] == 1
    return len(set((R[w, 0]//8).tolist()))/(g.PER/8), (R, w)
if __name__ == '__main__':
    fn, idx, seed, secs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
    l = json.load(open(fn))[idx]; l['fu'][2] = round(l['fu'][1] + FU3, 2); r = np.random.default_rng(seed); t0 = time.time(); out = []
    t = g.tk(l, 3)
    if os.environ.get('P2'): P = p2set(l)
    else:  # 층 3 밀기 1 다발(허리케인 있음): 층 2 이긴 입력만 쓰면 L 94개라 창 15%를 못 넘김 -> 넓은 다발(밀기 2 몫 6f 남김)
        rr = np.random.default_rng(seed + 100); n = int(os.environ.get('NP', 5000)); P = np.c_[rr.integers(0, g.PER, n), rr.integers(0, 211, n), rr.integers(3, t - 5, n)]
    print('P', len(P), 'L/8', len(set((P[:, 0]//8).tolist())), flush=True)
    X = bundle(l, 3000, t); z = np.zeros(3000, int)
    NoHU = g.dil(g.dens_(go5(l, *X, z, z, elA=None, elB=None, maxf=900, trace=True)) > 0, 1) > 0
    NoG = NoHU | (g.dil(g.dens_(go5(l, *X, z, z, elB=None, maxf=900, trace=True)) > 0, 2) > 0)
    print('NoHU', int(NoHU.sum()), 'NoG', int(NoG.sum()), 'of', NoG.size, flush=True)
    while time.time() - t0 < secs:
        l4 = st3b(r, l, P, NoG, NoHU)
        if not l4: continue
        w, _ = win3(l4, P[:2500]); print('cand w3', round(w, 3), 'WO', l4['WO'], 'G', l4['G'], flush=True)
        if w >= .1: l4['_i'] = dict(l.get('_i', {}), w3=round(w, 3)); out.append(l4); json.dump(out, open(f't158c_l3b_{seed}.json', 'w'), indent=0)
    print('found', len(out), 'FAIL', {k: v for k, v in FAIL.items() if k.startswith('3')})
