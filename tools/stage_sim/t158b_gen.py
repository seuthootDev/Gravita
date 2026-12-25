# T158b Stage 147 세 층 생성(t158b_g의 도우미 + 층 3). 순서: 출발·캐링턴·FRB·행성 L+역중력건 -> 자기꼬리(층 3 밀기 자리)
#  -> ◆ 자기장(층 2·3) -> ● 웜홀 입구·출구 -> Goal -> 혜성 흐름 -> 행성 S -> 블랙홀 A(층 1)·B(층 2, ◆ 있음).
# python t158b_gen.py <seed> <secs> -> t158b_p_<seed>.json  [o, l, S3]
import sys, json, time, math, copy, os, numpy as np
from t158b_g import *
import t158b_g as G0
NA = int(os.environ.get('NA', 30))  # 1600x900: 꼬리가 출발 130f 넘어 있어 A 0..174
def pgrid(l, L, m=3, sA=6, sN=3, **kw):  # 한 L에서 밀기 격자(A 0..114, N 3..탱크)
    t = tk(l, m); A, N = [x.ravel() for x in np.meshgrid(np.arange(0, NA*sA, sA), np.arange(3, t + 1, sN), indexing='ij')]
    return A, N
def traces(l, L, A, N, m=3, maxf=MF, **kw):
    q = go(l, [np.full(len(A), L), A, N], m, maxf, trace=True, **kw); tr = q['tr']
    X = V_([a[0] for a in tr]); Y = V_([a[1] for a in tr]); end = np.where(q['res'] > 0, q['fr'], len(tr))
    fr = np.arange(len(tr))[:, None]; X = np.where(fr < end[None], X, np.nan); Y = np.where(fr < end[None], Y, np.nan); return q, X, Y
def tracesT(l, L, A, N, **kw):  # 둘째 바퀴: 꼬리 안에서 민 궤적만 남김(나머지 열 NaN·warped 0) — 웜홀·◆·S·Goal은 이 길로 놓음
    q, X, Y = traces(l, L, A, N, **kw); k = pushin(l, X, Y, A, N); X[:, ~k] = np.nan; Y[:, ~k] = np.nan; q = dict(q); q['warped'] = np.where(k, q['warped'], 0); return q, X, Y
def broad(l, n=2500, seed=7, **kw):  # 넓은 다발(L 전체 x 밀기 격자 무작위) 자취, 2프레임마다
    rr = np.random.default_rng(seed); t = tk(l, 3); X = [rr.integers(0, PER, n), rr.integers(0, NA*6, n), rr.integers(3, t + 1, n)]
    X[1][:n//10] = 0; X[2][:n//10] = 0
    q = go(pl(l), X, 3, MF, trace=True, **kw); tr = q['tr'][::2]
    XX = V_([a[0] for a in tr]); YY = V_([a[1] for a in tr]); end = np.where(q['res'] > 0, q['fr'], 99999)//2
    fr = np.arange(len(tr))[:, None]; m_ = fr < end[None]; return np.where(m_, XX, np.nan), np.where(m_, YY, np.nan)
def near(XX, YY, c, rad): return int((np.nanmin(np.hypot(XX - c[0], YY - c[1]), 0) < rad).sum())
def st_mt(r, l):  # 자기꼬리 행성: 어느 갈래 길 곁, 꼬리가 길을 덮음(그 안에서 밀면 꺾이는 반경이 바뀜)
    qs = sweep(l, 3, 500, trace=True); tr = qs['tr']; kg = l['_i']['kg']; ok = np.nonzero(alive_to(qs, kg + 150))[0]
    if len(ok) < 10: return no('m0')
    for _ in range(8):
        i0 = int(r.choice(ok)); L = int(LS[i0]); T = V_([(a[0][i0], a[1][i0], a[2][i0], a[3][i0]) for a in tr]); e = len(T) if qs['res'][i0] == 0 else int(qs['fr'][i0])
        ks = [k for k in range(kg + 30, min(e - 2, kg + 160)) if inb(T[k], 120)]
        if not ks: no('m1'); continue
        k = int(r.choice(ks)); cls = int(r.integers(0, 2)); R = M.PLANET[cls][0]; p, h = side(T, k, r.choice([-1, 1])*r.uniform(R + 40, R + 110))
        if not inb(p, R + 30) or min(dist(p, q['p']) for q in l['planets'][:2]) < 170 or dist(p, l['geo'][0]['p']) < 160 or dist(p, l['turret'][0]['p']) < R + 50: no('m2'); continue
        l['planets'] = l['planets'][:2] + [dict(p=rd(p), cls=cls, ab='mag', strong=True, spin=int(r.choice([-1, 1])), tail=round((h + 180 + r.uniform(-40, 40)) % 360, 1))]
        A, N = pgrid(l, L); q, X, Y = traces(dict(l, planets=[p_ for p_ in l['planets'] if p_]), L, A, N)
        f = min(k + 120, X.shape[0] - 1); ok2 = ~np.isnan(X[f]) & pushin(l, X, Y, A, N)  # 둘째 바퀴: 꼬리 안에서 민 궤적끼리 퍼져야
        if ok2.sum() < 8: no('m3'); continue
        spread = np.nanstd(X[f][ok2]) + np.nanstd(Y[f][ok2])
        if spread < 60: no('m4'); continue
        _, up, dn = branch(pl(l), 1)
        if not (.15 < up.mean() < .85 and .15 < dn.mean() < .85): no('m6'); continue
        l['_i'].update(L3=L, km=k); return True
    l['planets'] = l['planets'][:2]; return no('m5')
def pl(l): l = dict(l); l['planets'] = [p for p in l['planets'] if p]; return l
def st_worm(r, l):  # ● 웜홀: 입구 = 자기꼬리 뒤 밀린 길이 몰리는 칸(방치 길은 비킴), 출구 = 어떤 길도 안 가는 빈 곳
    L = l['_i']['L3']; A, N = pgrid(l, L); q, X, Y = tracesT(pl(l), L, A, N); km = l['_i']['km']; BX, BY = broad(l, elA=None, elB=None)
    IX, IY = broad(l, n=180, elA=None, elB=None, seed=9) if False else (None, None)
    qi = go(pl(l), [LS, 0, 0], 3, MF, trace=True, elA=None, elB=None); tri = qi['tr'][::2]; end = np.where(qi['res'] > 0, qi['fr'], 99999)//2
    XI = V_([a_[0] for a_ in tri]); YI = V_([a_[1] for a_ in tri]); fr = np.arange(len(tri))[:, None]; XI = np.where(fr < end[None], XI, np.nan); YI = np.where(fr < end[None], YI, np.nan)
    if km + 45 >= X.shape[0] - 1: return no('wX')
    best = None
    for _ in range(40):
        j = int(r.integers(len(A))); f = int(r.integers(km + 40, min(km + 220, X.shape[0] - 1)))
        if np.isnan(X[f, j]) or not inb((X[f, j], Y[f, j]), 70): continue
        c = V_([X[f, j], Y[f, j]]); h1 = near(X, Y, c, 28); hi = near(XI, YI, c, 45)
        if min(dist(c, p_['p']) for p_ in pl(l)['planets']) < 110: continue
        s_ = h1 - 3*hi
        if best is None or s_ > best[0]: best = (s_, c, h1, hi)
    if best is None or best[2] < 3 or best[3] > len(LS)*.1: return no('w0')
    c = best[1]
    for _ in range(40):
        e = V_([r.uniform(90, W - 90), r.uniform(90, H - 90)])
        if dist(e, c) < 300 or min(dist(e, q_['p']) for q_ in pl(l)['planets']) < 130 or near(BX, BY, e, float(os.environ.get('EXR', 40))) > 0: continue
        l['EB'] = dict(worm=[dict(p=rd(c), partner=1, off=(0., 0.)), dict(p=rd(e), partner=-1, exit=True, off=(0., 0.))])
        q2 = go(pl(l), [np.full(len(A), L), A, N], 3, MF, elA=None); wp = q2['warped'] > 0
        if wp.sum() < 4: no('w2'); continue
        if (alive_to(q2, 0) & wp).sum() < 2 and ((q2['res'] == 0) | (q2['fr'] > 0)).sum() == 0: no('w3'); continue
        return True
    l.pop('EB', None); return no('w1')
def st_dia(r, l):  # ◆ 자기장(원본 mag, 방 A 답): 웜홀 출구 뒤 길 곁 — 길을 꺾어 줌
    L = l['_i']['L3']; A, N = pgrid(l, L); q, X, Y = tracesT(pl(l), L, A, N, elA=None); wp = np.nonzero(q['warped'] > 0)[0]; e = l['EB']['worm'][1]['p']
    if len(wp) < 4: return no('d0')
    for _ in range(10):
        j = int(r.choice(wp)); col = np.hypot(X[:, j] - e[0], Y[:, j] - e[1]); f0 = int(np.nanargmin(col)); f = f0 + int(r.integers(8, 60))
        if f + 3 >= X.shape[0] or np.isnan(X[f + 3, j]): no('d1'); continue
        h = math.degrees(math.atan2(Y[f + 3, j] - Y[f, j], X[f + 3, j] - X[f, j])); cls = int(r.integers(0, 2)); R = M.PLANET[cls][0]
        p = V_([X[f, j], Y[f, j]]) + r.choice([-1, 1])*r.uniform(R + 40, R + 110)*u(h + 90)
        if not inb(p, R + 25) or min(dist(p, q_['p']) for q_ in pl(l)['planets']) < 150 or dist(p, e) < R + 50: no('d2'); continue
        l['EA'] = dict(planets=[dict(p=rd(p), cls=cls, ab='mag', spin=int(r.choice([-1, 1])))]); q2, X2, Y2 = tracesT(pl(l), L, A, N)
        g = min(f + 60, X.shape[0] - 1, X2.shape[0] - 1); a_, b_ = ~np.isnan(X[g]), ~np.isnan(X2[g]); ab = a_ & b_
        ab[[i for i in range(len(A)) if i not in set(wp.tolist())]] = False
        if ab.sum() < 3 or np.median(np.hypot(X[g] - X2[g], Y[g] - Y2[g])[ab]) < 50: no('d3'); l.pop('EA'); continue
        _, up, dn = branch(pl(l), 2)
        if not (.1 < up.mean() < .9 and .1 < dn.mean() < .9): no('d5'); l.pop('EA'); continue
        return True
    return no('d4')
def st_goal(r, l):  # Goal: ◆가 꺾은 웜홀 뒤 길 위, ◆ 없이·● 없이는 안 오는 자리
    L = l['_i']['L3']; A, N = pgrid(l, L); q, X, Y = tracesT(pl(l), L, A, N); wp = q['warped'] > 0
    if wp.sum() < 3: return no('G0')
    B0 = broad(l, elB=None); B1 = broad(l, elA=None); best = None
    for _ in range(60):
        j = int(r.choice(np.nonzero(wp)[0])); f = int(r.integers(30, X.shape[0]))
        if np.isnan(X[f, j]) or not inb((X[f, j], Y[f, j]), 55): continue
        c = (X[f, j], Y[f, j])
        if near(*B0, c, 55) > 0 or near(*B1, c, 55) > 0: continue
        s_ = near(X, Y, c, 26)
        if best is None or s_ > best[0]: best = (s_, c)
    if best is None or best[0] < 2: return no('G1')
    l['G'] = rd(best[1]); return True
def st_ps(r, l):  # 행성 S: 웜홀 출구 뒤 길 곁(◆와 함께 길을 Goal 쪽으로)
    L = l['_i']['L3']; A, N = pgrid(l, L); q, X, Y = tracesT(pl(l), L, A, N); wp = np.nonzero(q['warped'] > 0)[0]; e = l['EB']['worm'][1]['p']
    if len(wp) < 3: return no('s0')
    for _ in range(8):
        j = int(r.choice(wp)); f0 = int(np.nanargmin(np.hypot(X[:, j] - e[0], Y[:, j] - e[1]))); f = f0 + int(r.integers(10, 80))
        if f + 3 >= X.shape[0] or np.isnan(X[f + 3, j]): no('s1'); continue
        h = math.degrees(math.atan2(Y[f + 3, j] - Y[f, j], X[f + 3, j] - X[f, j])); R = M.PLANET[0][0]
        p = V_([X[f, j], Y[f, j]]) + r.choice([-1, 1])*r.uniform(R + 35, R + 110)*u(h + 90)
        if not inb(p, R + 25) or min(dist(p, q_['p']) for q_ in pl(l)['planets'] + l['EA']['planets']) < 130 or dist(p, e) < R + 50: no('s2'); continue
        l['planets'] = l['planets'] + [dict(p=rd(p), cls=0)]; q2 = go(pl(l), [np.full(len(A), L), A, N], 3, MF)
        if (q2['warped'] > 0).sum() < 3: l['planets'].pop(); no('s3'); continue
        return True
    return no('s4')
def st_cs(r, l):  # 혜성 흐름: Goal 앞 길을 세로로 가로지름(240f 간격) — 층 3 박자
    L = l['_i']['L3']; A, N = pgrid(l, L); g = l['G']
    for _ in range(6):
        c = dict(x=round(float(g[0] + r.uniform(-160, 160)), 1), tilt=round(float(r.uniform(-20, 20)), 1), up=int(r.choice([-1, 1])), ph=0.0)
        if not (90 < c['x'] < W - 90) or abs(c['x'] - l['ship'][0]) < 150: no('c0'); continue
        l['cs'] = c
        for ph in r.permutation(np.arange(0, 12, .2))[:20]:
            c['ph'] = round(float(ph), 2); q = go(pl(l), [np.repeat(LS[::3], len(A)), np.tile(A, len(LS[::3])), np.tile(N, len(LS[::3]))], 3)
            hit = (q['res'] == 18).mean(); wn = (q['res'] == 1).sum()
            if .03 <= hit <= .5 and wn >= 10: return True
        l.pop('cs'); no('c1')
    return no('c2')
def st_holes(r, l):
    q1, up, dn = branch(pl(l), 1); al = alive_to(q1, l['_i']['kg'] + 30)
    x = hole(r, pl(l), 1, 'HA', up if up.sum() >= 8 else al, lambda p: dist(p, l['planets'][PL]['p']) > 150 and dist(p, l['ship']) > 250 and dist(p, l['G']) > 120)
    if not x: return None
    l2, w1 = x; l['HA'] = l2['HA']; a1 = sweep(pl(l), 1)['res'] == 17
    q2, up2, dn2 = branch(pl(l), 2); al2 = alive_to(q2, l['_i']['kg'] + 30)
    if dn2.sum() < 8: return no('hB0')  # 셋째 바퀴: 층 2는 아래 갈래여야(위 갈래면 층 1과 같은 L)
    x = hole(r, pl(l), 2, 'HB', dn2, lambda p: dist(p, l['HA']) > 300 and dist(p, l['ship']) > 250 and dist(p, l['G']) > 120, avoid=a1)
    if not x: return None
    b2 = sweep(dict(pl(l), HB=x[0]['HB']), 2)['res'] == 17
    if (a1 & b2).sum()/max(1, min(a1.sum(), b2.sum())) > .3: return no('hBov')
    l2, w2 = x; l['HB'] = l2['HB']; l['_i']['w'] = [w1, w2]; return True
def L3win(l, A, N):  # 층 3: L 전체 x 밀기 격자 -> 이긴 배열 (nL, nP)
    LL = np.repeat(LS, len(A)); AA = np.tile(A, len(LS)); NN = np.tile(N, len(LS)); q = go(pl(l), [LL, AA, NN], 3)
    return (q['res'] == 1).reshape(len(LS), len(A))
NR = int(os.environ.get('NR', 6)); PRE = []
def gen(r):
    l = st0(r)
    if not st_geo(r, l) or not st_frb(r, l) or not st_L(r, l): return None
    if not st_mt(r, l): return None
    for _ in range(NR):
        l2 = copy.deepcopy(l)
        if not st_worm(r, l2): continue
        for _ in range(3):
            l3 = copy.deepcopy(l2)
            if not st_dia(r, l3) or not st_ps(r, l3) or not st_goal(r, l3) or not st_cs(r, l3): continue
            PRE.append(copy.deepcopy(l3))
            for _ in range(2):
                if st_holes(r, l3): return l3
    return None
def quick(l):  # 층 3 창·방치·답 없이
    A, N = pgrid(l, 0); w = L3win(l, A, N); Lw = float(w.any(1).mean()); i3 = int((go(pl(l), [LS, 0, 0], 3)['res'] == 1).sum())
    q0 = go(pl(l), [np.repeat(LS, len(A)), np.tile(A, len(LS)), np.tile(N, len(LS))], 3, elA=None)['res'] == 1
    q1 = go(pl(l), [np.repeat(LS, len(A)), np.tile(A, len(LS)), np.tile(N, len(LS))], 3, elB=None)['res'] == 1
    i, j = np.where(w); tf = float(pushin(l, *traces(pl(l), LS[i], A[j], N[j])[1:], A[j], N[j]).mean()) if len(i) else 0.
    return dict(Lw=round(Lw, 3), n=int(w.sum()), tf=round(tf, 2), i3=i3, noA=int(q0.sum()), noB=int(q1.sum()), w12=[round(x, 3) for x in l['_i']['w']])
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); C = []; n = 0
    while time.time() - t0 < secs:
        n += 1; l = gen(r)
        if l: o = quick(l); C.append([o, l, []]); print(len(C), o, flush=True)
    print('tries', n, 'built', len(C), G0.FAIL, round(time.time() - t0))
    C.sort(key=lambda c: -(c[0]['n'] > 0) * (1 - abs(c[0]['Lw'] - .18)))
    json.dump(C, open(f't158b_p_{seed}.json', 'w')); json.dump(PRE, open(f'_t158b_pre_{seed}.json', 'w'))
