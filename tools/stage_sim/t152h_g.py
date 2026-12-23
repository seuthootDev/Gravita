# T152h Stage 138 "둘 중 하나는 가짜": 출발(원본 마그네타 링이 출발 직선을 쓸음) → 밀기 1 → 급유선 캡슐 → 행성 M → 링 안 밀기 2
#  → 거대 플레어 마그네타가 꺾음 → 불안정 웜홀 입구(출구 A/B) → A 뒤 Goal. 아인슈타인 링·중력 렌즈는 보기만(씬에서 놓음).
# NTKW=0 (INBOX 2026-12-23 20:05 (A)): 넓은 표본 ntk 벌점 끔, 대신 band 최고 해법이 급유선 없이 이기면(nd2) ×0.05.
# planets = [마그네타, M, 거대 플레어], turret = [급유선], worm = [입구, A, B]. S = [L, a1, N1, g, N2].
# python t152h_g.py gen <seed> <secs> | opt <seed> <secs> <in.json..>  → t152h_p_<seed>.json / t152h_o<seed>.json
import sys, os, json, time, math, copy, numpy as np, t152c_g as g, t152h_fast as F
from t152c_g import rd, u, inb, no, tk, dist, side, near, FAIL, V_, alive
W, H = 1600, 756; MF = 1000; PER = F.PER; MG0, PM, FL = 0, 1, 2
def go(l, X, maxf=MF, **kw): return F.run(l, *X, maxf=maxf, **kw)
g.go = go; g.W, g.H = W, H; g.PER = PER; g.MF = MF
xy = g.xy
def head(T, k): return math.degrees(math.atan2(T[k, 3], T[k, 2]))
def st0(r, c):
    U = r.uniform
    l = dict(ship=rd((U(80, 130), U(180, 580))), v0=rd(U(200, 270)*u(U(-25, 25))), wb=(0, 0, W, H), fuel=round(U(.5, .7), 2), margin=160., vmax=float(round(U(440, 480))), planets=[], turret=[], worm=[]); t = tk(l)
    return dict(l=l, S=[int(U(0, PER)), int(U(5, 40)), int(U(float(os.environ.get('N1A', .6)), float(os.environ.get('N1B', .8)))*t), 600, 0])
def moved(l, l2, S, k, d=6):
    T1, T2 = xy(l, S)[1], xy(l2, S)[1]; k = min(k, len(T1) - 1, len(T2) - 1); return float(np.hypot(*(T1[k, :2] - T2[k, :2]))) > d
def st_w0(r, c):  # 불안정 웜홀을 출발 직선 위에(모든 입력이 들어감 = 출발 박자 문): 출구 A에서 퍼즐 시작, 출구 B 길은 Goal에 못 감
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); k = int(U(8, 16)); e = T[k, :2]; h = head(T, k)
    for _ in range(40):
        A = V_((U(90, 520), U(120, H - 120))); B = V_((U(300, W - 150), U(110, H - 110)))
        if not all(inb(A + u(h)*d_, 80) for d_ in (200, 400, 600)) or min(dist(A, e), dist(B, e)) < 200 or dist(A, B) < 300: no('w01'); continue
        a_ = rd(44*u(h)); ph = int((r.integers(20, 100) - (S[0] + k)) % 240)
        l2 = copy.deepcopy(l); l2['worm'] = [dict(p=rd(e), partner=1, alt=2, ph=ph, off=a_, off_b=a_), dict(p=rd(A), partner=-1, exit=True), dict(p=rd(B), partner=-1, exit=True)]
        q2, T2 = xy(l2, S)
        if q2['warped'][0] != 1: no('w02'); continue
        c['l'] = l2; c['kw'] = k; return c
    return None
def st_m0(r, c):  # 원본 마그네타: 출발 직선 곁(영역 100 밖, 링 끝 200 안) — 자리만, 위상은 나중
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); ks = [k for k in range(c['kw'] + 5, min(len(T) - 2, max(c['kw'] + 30, S[1] + S[2] + 25))) if inb(T[k], 60)]
    if not ks: return no('m00')
    k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(115, 175))
    if not inb(p, 50) or dist(p, l['ship']) < 130 or min(dist(p, w['p']) for w in l['worm']) < 150: return no('m01')
    l['planets'].append(dict(p=rd(p), cls=0, ab='magnetar', spin=int(r.choice([-1, 1])), phase=0.0)); q, T = xy(l, S)
    if not alive(q, S[1] + S[2] + 120): return no('m02')
    c['k0'] = k; return c
def st_tk(r, c):  # 급유선: 밀기 1 끝 뒤 길을 가로지르는 캡슐(그 frame에 맞게 위상). TKLATE=1: 밀기 2 바로 앞(a2-40..a2-4)
    U = r.uniform; l, S = c['l'], c['S']; b1 = S[1] + S[2]; q, T = xy(l, S); kr = range(c['a2'] - 40, c['a2'] - 3) if 'a2' in c else range(b1 + 10, min(len(T) - 2, b1 + 130)); ks = [k for k in kr if 0 < k < len(T) - 2 and inb(T[k], 70)]
    if not ks: return no('tk0')
    rr = np.random.default_rng(int(r.integers(1 << 30))); m = 600; t = tk(l)
    Xc = [rr.integers(0, PER, m), np.clip(S[1] + rr.integers(-25, 26, m), 0, None), np.clip(S[2] + rr.integers(-8, 9, m), 1, t), np.full(m, 600), np.zeros(m, int)]; best = None
    for _ in range(30):
        k = int(r.choice(ks)); a = head(T, k) + r.choice([-1, 1])*U(55, 125); D = U(130, 330); p = T[k, :2] - u(a)*D; reach = round(D + U(40, 220))
        if not inb(p, 30) or not inb(p + u(a)*reach, 10) or min(dist(p, x['p']) for x in l['planets']) < 100 or dist(p, l['ship']) < 100: no('tk1'); continue
        ph = round(float((30 + (D - 18)/3 - S[0] - k) % 300)/60, 3); l2 = copy.deepcopy(l); l2['turret'] = [dict(p=rd(p), kind='tanker', aim=round(a % 360, 1), reach=reach, period=300, phase=ph)]
        q2, T2 = xy(l2, S)
        if q2['cap_n'][0] < 1: no('tk2'); continue
        v = float((go(l2, Xc, maxf=k + 80)['cap_n'] > 0).mean())
        if best is None or v > best[0]: best = (v, l2, k)
    if best is None or best[0] < .05: return no('tk3')
    c['l'] = best[1]; c['kt'] = best[2]; c['cr'] = best[0]; return c
def st_m(r, c):  # 행성 M: 캡슐 뒤 길을 꺾음
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); ks = [k for k in range(c['kt'] + 10, min(len(T) - 2, c['kt'] + 160)) if inb(T[k], 90)]
    if not ks: return no('m0')
    for _ in range(40):
        k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(95, 160))
        if inb(p, 60) and min(dist(p, x['p']) for x in l['planets']) >= 200 and (not l['turret'] or dist(p, l['turret'][0]['p']) >= 100) and min(dist(p, w['p']) for w in l['worm']) >= 150: break
    else: return no('m1')
    l['planets'].append(dict(p=rd(p), cls=1)); q, T = xy(l, S)
    if not alive(q, k + 150): return no('m2')
    c['km'] = k; return c
def st_p2(r, c):  # 밀기 2: M 뒤(남은 탱크 + 캡슐 25%)
    U = r.uniform; l, S = c['l'], c['S']; t = tk(l); rest = min(t, t - S[2] + int(round(.25*t)))
    if rest < 6: return no('p20')
    q, T = xy(l, S[:4] + [0]); ks = [k for k in range(c['km'] + 5, min(len(T) - 2, c['km'] + 110)) if inb(T[k], 130)]
    if not ks: return no('p21')
    a2 = int(r.choice(ks)); S[3] = a2 - S[1] - S[2]; S[4] = rest - int(r.integers(0, 2)) if os.environ.get('FULL2', '1') == '1' else (int(U(max(.55, (t - S[2] + 3)/rest), 1.0)*rest) if t - S[2] + 3 < rest else 0)
    if S[4] <= t - S[2]: return no('p2f')
    q, T = xy(l, S)
    if not alive(q, a2 + S[4] + 80): return no('p22')
    T0 = xy(l, S[:4] + [0])[1]; k = min(len(T), len(T0), a2 + S[4] + 120) - 1
    if np.hypot(*(T[k, :2] - T0[k, :2])) < 40: return no('p23')
    c['a2'] = a2; return c
def st_fl(r, c):  # 거대 플레어 마그네타: 밀기 2 뒤 길이 영역(100)을 지나 꺾임
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); ks = [k for k in range(c['a2'] + S[4] - 5, min(len(T) - 2, c['a2'] + S[4] + 90)) if inb(T[k], 110)]
    if not ks: return no('fl0')
    for _ in range(40):
        k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(float(os.environ.get('FLA', 55)), float(os.environ.get('FLB', 92))))
        if inb(p, 60) and min(dist(p, x['p']) for x in l['planets']) >= 200 and dist(p, l['turret'][0]['p']) >= 110 and min(dist(p, w['p']) for w in l['worm']) >= 120: break
    else: return no('fl1')
    l['planets'].append(dict(p=rd(p), cls=0, ab='magnetar', strong=True, spin=int(r.choice([-1, 1])), phase=0.0)); q, T = xy(l, S)
    if not alive(q, k + 70): return no('fl2')
    if not moved(l, g.off(l, ('planets', FL)), S, k + 60, 30): return no('fl3')
    c['kf'] = k; return c
def nowm(l): l = copy.deepcopy(l); l['worm'] = []; return l
def wslot(L, k, ph): return 0 if (L + k + ph) % 240 < 120 else 1
def st_w(r, c):  # 불안정 웜홀: 꺾인 뒤 길 위 입구 · 출구 A(이어지는 길 → Goal) · B(다른 곳)
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); P = [x['p'] for x in l['planets']]
    a2 = c['a2']; ks = [k for k in range(a2 + S[4] + 5, min(len(T) - 2, a2 + S[4] + 110)) if inb(T[k], 90) and min(dist(T[k], z) for z in P) > 110 and dist(T[k], l['turret'][0]['p']) > 70]
    if not ks: return no('w0')
    k = int(r.choice(ks)); e = T[k, :2]; h = head(T, k)
    for _ in range(25):
        A = V_((U(150, W - 150), U(110, H - 110))); B = V_((U(150, W - 150), U(110, H - 110)))
        if not all(inb(A + u(h)*d_, 70) for d_ in (150, 300, 420)): no('w1a'); continue
        if min(dist(A, z) for z in P + [e]) < 170 or min(dist(B, z) for z in P + [e]) < 170 or dist(A, B) < 260: no('w1'); continue
        a_ = rd(44*u(h)); g0 = (S[0] + k) % 240; ph = int((r.integers(25, 95) - g0) % 240)
        l2 = copy.deepcopy(l); l2['worm'] = [dict(p=rd(e), partner=1, alt=2, ph=ph, off=a_, off_b=a_), dict(p=rd(A), partner=-1, exit=True), dict(p=rd(B), partner=-1, exit=True)]
        q2, T2 = xy(l2, S)
        if q2['warped'][0] != 1 or not alive(q2, k + 100): no('w2'); continue
        c['l'] = l2; c['kw'] = k; return c
    return None
CS = 20; NX, NY = W//CS, H//CS
def pmap(l_, P_, f0=0):  # 경로마다 한 번: 지나간 20px 칸(+이웃 1칸 = 판정 26px 근사) 비율, frame f0 뒤만
    P_ = [np.asarray(x) for x in P_]; qq = go(l_, P_, trace=True); x = V_([t_[0] for t_ in qq['tr']]); y = V_([t_[1] for t_ in qq['tr']]); n = x.shape[1]
    end = np.where(qq['res'] > 0, qq['fr'], 10**6); fr = np.arange(len(x))[:, None]; ok_ = (fr >= f0) & (fr < end[None]) & (x > 0) & (x < W) & (y > 0) & (y < H)
    cx = (x[ok_]//CS).astype(int); cy = (y[ok_]//CS).astype(int); pid = np.broadcast_to(np.arange(n)[None], x.shape)[ok_]; M = np.zeros((NX + 2, NY + 2))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            k_ = np.unique(pid*1000000 + np.clip(cx + dx, 0, NX - 1)*1000 + np.clip(cy + dy, 0, NY - 1)); np.add.at(M, ((k_ % 1000000)//1000, k_ % 1000), 1)
    return np.minimum(M[:NX, :NY]/n, 1)
def st_G(r, c):  # Goal = 통과 지도 칸: 이웃 조작은 오고 밀기 하나 뺀·캡슐 없는·웜홀 없는·방치 길은 안 오는 칸(출구·천체에서 떨어짐)
    l, S = c['l'], c['S']; q, T = xy(l, S); kf = c['kf']; t = tk(l)
    d_ = np.arange(-9, 10, 3); Pm = V_([(S[0] + a, S[1] + b, S[2], S[3] - b + gg, S[4]) for a in d_ for b in d_ for gg in np.arange(-12, 13, 4)]).T
    P0 = Pm.copy(); P0[4] = 0; P1 = Pm.copy(); P1[2] = 0; Pi = Pm.copy(); Pi[2] = 0; Pi[4] = 0; Pi[0] = (np.arange(Pi.shape[1])*37) % PER
    rr = np.random.default_rng(int(r.integers(1 << 30))); m = 1500; Xr = V_([rr.integers(0, PER, m), rr.integers(0, 150, m), rr.integers(1, t + 1, m), rr.integers(0, 300, m), rr.integers(1, t + 1, m)])
    X0 = Xr.copy(); X0[4] = 0; X0 = X0[:, X0[2] <= t - 4]; lt = g.rm(l, ('turret', 0)); lw = nowm(l)
    Pt = V_([(S[0] + a, S[1] + b, n1, S[1] + S[2] + S[3] - S[1] - b - n1 + gg, t) for a in (-6, 0, 6) for b in d_ for n1 in range(max(1, S[2] - 6), t + 1) for gg in (-8, 0, 8)]).T
    g0 = pmap(l, Pm, kf); BV = V_([pmap(l, P0), pmap(l, P1), pmap(l, Pi), pmap(lt, Pm), pmap(lw, Pm), pmap(lt, Pt)]); bad = BV.max(0)
    pf = pmap(l, Xr); pn = np.max([pmap(l, X0), pmap(lt, Xr), pmap(lw, Xr)], 0)
    C = np.array([((i_ + .5)*CS, (j_ + .5)*CS) for i_ in range(NX) for j_ in range(NY)]).reshape(NX, NY, 2)
    P = [x['p'] for x in l['planets']]; far = np.ones((NX, NY), bool)
    for z in P: far &= np.hypot(C[..., 0] - z[0], C[..., 1] - z[1]) > 100
    for w_ in l['worm']: far &= np.hypot(C[..., 0] - w_['p'][0], C[..., 1] - w_['p'][1]) > 150
    far &= (C[..., 0] > 60) & (C[..., 0] < W - 60) & (C[..., 1] > 60) & (C[..., 1] < H - 60)
    okc = far & (bad <= .05) & (pn <= float(os.environ.get('GPN', .3))*np.maximum(pf, .003)); v = np.where(okc, g0, -9); i_, j_ = np.unravel_index(int(np.argmax(v)), v.shape)
    no('gmax%d' % min(9, int(100*g0[i_, j_])))
    if g0[i_, j_] < .05: return no('Gw_g0')
    if bad[i_, j_] > .05: return no('Gw_bad%d' % int(np.argmax(BV[:, i_, j_])))
    if pn[i_, j_] > float(os.environ.get('GPN', .3))*max(pf[i_, j_], .003): return no('Gw_pn')
    l['G'] = rd(C[i_, j_]); q = go(l, [[s_] for s_ in S])
    if not (q['res'][0] == 1 and q['warped'][0] == 1):  # 기본 조작이 그 칸을 못 맞히면 이웃 중 이긴 것으로 바꿈
        qq = go(l, list(Pm)); wi = np.where((qq['res'] == 1) & (qq['warped'] == 1))[0]
        if not len(wi): return no('G1')
        c['S'] = [int(x) for x in Pm[:, wi[len(wi)//2]]]
    c['gs'] = (round(float(g0[i_, j_]), 3), round(float(bad[i_, j_]), 3), round(float(pn[i_, j_]), 4), round(float(pf[i_, j_]), 4)); return c
def band(l, S, key='res', code=None):  # 출발 L(0..PER-1)마다 기본 조작 결과
    Ls = np.arange(PER); qq = go(l, [Ls] + [np.full(PER, v) for v in S[1:]]); return qq['res']
def st_ph(r, c):  # 위상: 원본 마그네타 링·거대 플레어가 기본 L을 ±15f 안 죽이게
    l, S = c['l'], c['S']
    Ls = V_([(S[0] + d) % PER for d in (-8, -4, 0, 4, 8)])
    for _ in range(200):
        l2 = copy.deepcopy(l); l2['planets'][MG0]['phase'] = round(float(r.integers(0, 300))/60, 3); l2['planets'][FL]['phase'] = round(float(r.integers(0, 900))/60, 3)
        if (go(l2, [Ls] + [np.full(5, v) for v in S[1:]])['res'] == 1).all(): c['l'] = l2; return c
    return no('ph')
def st_nd(r, c):  # 캡슐이 꼭 필요: 이기는 밀기 1 최소 + 밀기 2 최소 > 탱크(밀기 2 시작 절대 frame 고정)
    l, S = c['l'], c['S']; t = tk(l); n1 = np.arange(0, t + 1); n2 = np.arange(0, t + 1)
    q1 = go(l, [np.full(len(n1), S[0]), np.full(len(n1), S[1]), n1, S[1] + S[2] + S[3] - S[1] - n1, np.full(len(n1), S[4])])['res'] == 1
    q2 = go(l, [np.full(len(n2), S[0]), S[1], S[2], S[3], n2])['res'] == 1
    if not q1.any() or not q2.any(): return no('nd0')
    m1, m2 = int(n1[q1].min()), int(n2[q2].min())
    if m1 + m2 <= t + 1 and os.environ.get('ND', '1') == '1': return no('nd1')
    if m1 < t - int(os.environ.get('M1GAP', 6)): return no('nd3')
    if go(g.rm(l, ('turret', 0)), [[s_] for s_ in S])['res'][0] == 1: return no('nd2')
    c['nd'] = (m1, m2, t); return c
def st_k1(r, c): c['kt'] = c['S'][1] + c['S'][2]; return c
STG = [(st_w0, 3), (st_m0, 5), (st_tk, 4), (st_m, 6), (st_p2, 5), (st_fl, 8), (st_G, 2), (st_nd, 1), (st_ph, 2)]
if os.environ.get('TKLATE') == '1': STG = [(st_w0, 3), (st_m0, 5), (st_k1, 1), (st_m, 6), (st_p2, 5), (st_tk, 4), (st_fl, 8), (st_G, 2), (st_nd, 1), (st_ph, 2)]
DL = TDL = 1e18; TM = {}
def gen(r, c=None, i=0):
    global TDL
    if c is None: c = st0(r, None); TDL = time.time() + 40
    if i == len(STG): return c['l'], c['S']
    f, n = STG[i]
    for _ in range(n):
        if time.time() > min(DL, TDL): return None
        t_ = time.time(); x = f(r, copy.deepcopy(c)); TM[f.__name__] = TM.get(f.__name__, 0) + time.time() - t_
        if x:
            y = gen(r, x, i + 1)
            if y: return y
def X_(l, m=500, seed=11, step=12):
    rr = np.random.default_rng(seed); T = tk(l); I = lambda a, b: rr.integers(a, b, m); return [np.arange(0, PER, step), I(0, 150), I(1, T + 1), I(0, 300), I(1, T + 1)]
def Wn(l, X): q = go(l, g.fl_(X)); return (q['res'] == 1).reshape(len(X[0]), -1), q
def orig(l, j=FL): l = copy.deepcopy(l); l['planets'][j].pop('strong', None); return l
def wfix(l): l = copy.deepcopy(l); l['worm'][0]['item'] = 'ability_off'; return l
def ch(l2, X, w, n): v = Wn(l2, X)[0]; return float(((w & ~v).sum() + (v & ~w).sum())/n), float(v.any(1).mean())
def ev(l, full_=False):
    X = X_(l); w, q = Wn(l, X); n = int(w.sum())
    if n < 10: return -1, dict(n=n)
    Lw = float(w.any(1).mean())
    np1 = float(Wn(l, g.z(X, 2))[0].sum()/n); kk = X[2] <= tk(l) - 4; np2 = float((Wn(l, g.z(X, 4))[0] & kk[None]).sum()/max(1, (w & kk[None]).sum()))
    ntk = float(Wn(g.rm(l, ('turret', 0)), X)[0].sum()/n); nw = float(Wn(nowm(l), X)[0].sum()/n)
    fo, foL = ch(g.off(l, ('planets', FL)), X, w, n); og, _ = ch(orig(l), X, w, n); m0, _ = ch(g.off(l, ('planets', MG0)), X, w, n)
    pm, _ = ch(g.rm(l, ('planets', PM)), X, w, n); wf, wfL = ch(wfix(l), X, w, n); pmw, pmwL = ch(g.off(l, ('planets', PM), 'gravity_down'), X, w, n)
    E = math.exp; s = E(-8*max(0, .15 - Lw)/.15)*E(-10*max(0, Lw - .27))*E(-4*max(0, np1 - .05))*E(-6*max(0, np2 - .05))*E(-float(os.environ.get('NTKW', 6))*max(0, ntk - .03))*E(-6*max(0, nw - .03)) \
        *E(-3*max(0, .3 - og))*E(-3*max(0, .3 - fo))*E(-2*max(0, .2 - m0))*E(-1*max(0, .3 - pm))*E(-3*max(0, .2 - wf)) \
        *E(-2*max(0, 1.25 - max(foL, pmwL)/Lw))*min(1, n/150)**.3
    idl = g.idle(l, 6); s *= E(-.5*idl)
    V = g.wins(X, w); V = V[np.random.default_rng(5).permutation(len(V))[:30]]; B = [g.bands(l, v.tolist()) for v in V]; bb = max((min(b[:4] + [b[4] + 4]), b) for b in B)
    s *= .1 + .9*min(1, max(0, (bb[0] - 2)/6))**1.5
    sv = V[B.index(bb[1])].tolist(); nd2 = int(go(g.rm(l, ('turret', 0)), [[x_] for x_ in sv])['res'][0] == 1); s *= .05 if nd2 and os.environ.get('NTKW', '6') == '0' else 1  # INBOX 20:05 (A): 기본 해법은 캡슐 없이 져야
    return s, dict(bd=bb[1], nd2=nd2, sol=sv if full_ else None, idl=idl, n=n, Lw=round(Lw, 3), np1=round(np1, 2), np2=round(np2, 2), ntk=round(ntk, 2), nw=round(nw, 2),
                   fo=round(fo, 2), foL=round(foL/Lw, 2), og=round(og, 2), m0=round(m0, 2), pm=round(pm, 2), wf=round(wf, 2), wfL=round(wfL/Lw, 2), pmwL=round(pmwL/Lw, 2))
def ok(l):
    P = [q['p'] for q in l['planets']]; T = [t['p'] for t in l['turret']]; Wp = [w['p'] for w in l['worm']]; G = l.get('G')
    return all(inb(p, 55) for p in P) and all(inb(t, 25) for t in T) and all(inb(w, 60) for w in Wp) and all(dist(P[i], P[j]) > 200 for i in range(len(P)) for j in range(i)) \
        and all(dist(t, p) > 90 for t in T for p in P + [l['ship']]) and all(dist(w, p) > 100 for w in Wp for p in P) and all(dist(Wp[i], Wp[j]) > 150 for i in range(3) for j in range(i)) \
        and .3 <= l['fuel'] <= .65 and 320 <= l['vmax'] <= 480 and (G is None or (inb(G, 55) and all(dist(G, p) > 100 for p in P) and all(dist(G, w) > 60 for w in Wp)))
def mut(l, r, sc, S=None):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 13))
        if k < 3: q = l['planets'][k]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2))
        elif k == 3: q = l['planets'][[MG0, FL][int(r.integers(2))]]; q['phase'] = round((q['phase'] + N(0, .2*sc)) % 15, 3)
        elif k == 4: q = l['turret'][0]; q['phase'] = round((q['phase'] + N(0, .1*sc)) % 5, 3)
        elif k == 5: q = l['turret'][0]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2)); q['aim'] = round(q['aim'] + N(0, 3*sc), 1)
        elif k == 6: q = l['worm'][int(r.integers(3))]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2))
        elif k == 7: q = l['worm'][0]; q['ph'] = int((q['ph'] + N(0, 12*sc)) % 240)
        elif k == 8: l['vmax'] = float(round(l['vmax'] + N(0, 12*sc))); l['fuel'] = round(float(l['fuel'] + N(0, .03*sc)), 2)
        elif k == 9: l['v0'] = rd(V_(l['v0']) + N(0, 4*sc, 2))
        elif k == 10: l['G'] = rd(V_(l['G']) + N(0, 14*sc, 2))
        elif k == 11: q = l['planets'][[MG0, FL][int(r.integers(2))]]; q['spin'] *= -1 if r.random() < .2 else 1
        else: q = l['worm'][0]; o = V_(q['off']) + N(0, 4*sc, 2); q['off'] = rd(o); q['off_b'] = rd(o)
    return l
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); DL = t0 + secs; C = []; ng = 0
    if md == 'gen':
        while time.time() < DL:
            ng += 1; x = gen(r)
            if not x: continue
            l, S = x; s, m = ev(l); C.append((dict(m, s=s), l, S)); print(len(C), round(s, 4), m, S, round(time.time() - t0), flush=True)
        C.sort(key=lambda o: -o[0]['s']); json.dump(C[:8], open(f't152h_p_{seed}.json', 'w')); print('gen', ng, 'built', len(C), dict(FAIL), {k: round(v) for k, v in TM.items()}, round(time.time() - t0))
    else:
        pool = [(o, l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))][:int(os.environ.get('TOPK', 6))]; pool = [(ev(l)[0], l, S) for o, l, S in pool]; it = 0
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); s, l, S = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2]), S); it += 1
            if not ok(l2): continue
            s2, m = ev(l2)
            if s2 > s: pool[i] = (s2, l2, S); print(round(time.time() - t0), i, round(s2, 4), m, flush=True)
        pool.sort(key=lambda x: -x[0]); json.dump([(dict(s=s), l, S) for s, l, S in pool], open(f't152h_o{seed}.json', 'w')); print('it', it, [round(p[0], 4) for p in pool])
