# T152f Stage 136 "터질 자리 밖에서 민다": 출발 + 밀기 1 → 액체질소 곁 → 확산 봉인탄 터지는 원(폭발 때 원 밖이어야, 잠기면 밀기 2를 못 함)
#  → 행성 M → 폭발 뒤 밀기 2 → 자기꼬리 물방울 → 가속 반사판 → 혜성 흐름 곁 Goal. 원본 봉인탄은 출발 직선을 거슬러 쏨.
# planets = [액체질소, M, 자기꼬리], turret = [확산, 원본], refl = [가속], cs = 혜성 흐름. S = [L, a1, N1, g, N2].
# python t152f_g.py gen <seed> <secs> | opt <seed> <secs> <in.json..>  → t152f_p_<seed>.json / t152f_o<seed>.json
import sys, os, json, time, math, copy, numpy as np, t152c_g as g, t152c_fast as F
from t152c_g import rd, u, inb, no, tk, dist, side, near, FAIL, V_, PER, alive
W, H = 1600, 756; MF = 900; LN, PM, MG = 0, 1, 2
def full(l):  # 혜성 흐름 → 혜성 셋(12초 주기, 4초 간격 = 실효 240f, 시작·끝 맵 밖) — t152a_g.full과 같음
    l = dict(l); c = l.get('cs')
    if c:
        a = math.radians(c['tilt']); d = np.array([math.sin(a), math.cos(a)])*c['up']; Lh = (H/2 + 172)/math.cos(a); T = 12.0; v = d*2*Lh/T; p = V_([c['x'], H/2]) - d*Lh
        l['comet'] = [dict(p=tuple(np.round(p, 2).tolist()), v=tuple(np.round(v, 3).tolist()), phase=round(c['ph'] + 4*k, 3), period=T, **({'item': c['item']} if c.get('item') else {})) for k in range(3)]
    return l
def go(l, X, maxf=MF, **kw): return F.run(full(l), *X, maxf=maxf, **kw)
g.go = go; g.W, g.H = W, H
xy = g.xy
def st0(r, c):
    U = r.uniform
    l = dict(ship=rd((U(80, 130), U(180, 580))), v0=rd(U(210, 290)*u(U(-25, 25))), wb=(0, 0, W, H), fuel=round(U(.4, .6), 2), margin=160., vmax=float(round(U(360, 460))), planets=[], turret=[], refl=[]); t = tk(l)
    return dict(l=l, S=[int(U(0, PER)), int(U(5, 40)), int(U(.45, .7)*t), 600, 0])
def moved(l, l2, S, k, d=6):  # 두 배치에서 프레임 k 자리 차이
    T1, T2 = xy(l, S)[1], xy(l2, S)[1]; k = min(k, len(T1) - 1, len(T2) - 1); return float(np.hypot(*(T1[k, :2] - T2[k, :2]))) > d
def st_ln(r, c):  # 액체질소: 밀기 1 끝 근처 길 곁(강화 영역 반경 = (몸체 + 60) × 1.3)
    U = r.uniform; l, S = c['l'], c['S']; b1 = S[1] + S[2]; q, T = xy(l, S); k = int(U(max(5, b1 - 5), min(len(T) - 2, b1 + 70))); cls = 0; B = F.M.PLANET[cls][0]
    p, _ = side(T, k, r.choice([-1, 1])*(B + U(60, 130)))
    if not inb(p, 60) or dist(p, l['ship']) < 160: return no('ln0')
    l['planets'].append(dict(p=rd(p), cls=cls, ab='ice', strong=True)); q, T = xy(l, S)
    if q['res'][0] not in (0, 4) and q['fr'][0] < k + 260: return no('ln1')
    if not moved(l, g.off(l, ('planets', LN)), S, k + 160, 25): return no('ln2')
    return c
def band(l, S, key='seal_n'):  # 출발 L(0..PER-1)마다 기본 조작에서 잠겼나
    Ls = np.arange(PER); P = [np.full(PER, v) for v in S[1:]]; return go(l, [Ls] + P)[key] > 0
def st_p2a(r, c):  # 밀기 2를 먼저 정함: 밀기 1 끝 뒤 gap 40~110f, 남은 탱크 일부 — 확산 원은 그 사이에 놓음
    U = r.uniform; l, S = c['l'], c['S']; t = tk(l); rest = t - S[2]
    if rest < 6: return no('p20')
    S[3] = int(U(40, 110)); S[4] = int(U(.6, 1.0)*rest); a2 = S[1] + S[2] + S[3]; q, T = xy(l, S)
    if not alive(q, a2 + S[4] + 60): return no('p21')
    T0 = xy(l, S[:4] + [0])[1]; k = min(len(T), len(T0), a2 + S[4] + 151) - 1
    if np.hypot(*(T[k, :2] - T0[k, :2])) < 45: return no('p22')
    c['a2'] = a2; return c
def st_bu(r, c):  # 확산 봉인탄: 터지는 원 중심이 밀기 1 끝과 밀기 2 시작 사이 길 위 — 원 안에서 터지면 90f 잠김이 밀기 2를 지움
    U = r.uniform; l, S, a2 = c['l'], c['S'], c['a2']; b1 = S[1] + S[2]; q, T = xy(l, S); ks = [k for k in (range(max(8, b1 - 15), min(a2 - 15, b1 + 25)) if os.environ.get('EARLY') else range(max(b1 + 5, a2 - 70), a2 - 8)) if k < len(T) - 2 and inb(T[k], 110)]
    if not ks: return no('bu0')
    k = int(r.choice(ks)); h = math.degrees(math.atan2(T[k, 3], T[k, 2])); cc = T[k, :2] + U(-40, 40)*u(h + 90); d = U(170, 300); p = cc + d*u(h + r.choice([-1, 1])*U(50, 140))
    if not inb(p, 25) or min(dist(p, x['p']) for x in l['planets']) < 100 or min(dist(cc, x['p']) for x in l['planets']) < 130 or dist(p, l['ship']) < 120: return no('bu1')
    aim = math.degrees(math.atan2(cc[1] - p[1], cc[0] - p[0])); tu = dict(kind='shell', p=rd(p), aim=round(aim, 2), reach=round(float(np.hypot(*(cc - p))), 1), period=PER, phase=0.0, strong=True)
    l2 = copy.deepcopy(l); l2['turret'].append(tu); qq = go(l2, [np.arange(PER)] + [np.full(PER, v) for v in S[1:]], a2 + S[4] + 120); h0 = qq['seal_n'] > 0
    if not .2 < h0.mean() < .55: return no('bu2')
    if (qq['lock_f'][h0] > 0).mean() < .7: return no('bu2b')
    for _ in range(30):
        p_ = int(r.integers(0, PER)); hb = np.roll(h0, -p_)  # 위상 p면 L에서 잠김 = 위상 0에서 L+p
        if hb[S[0]] or hb[(S[0] + 15) % PER] or hb[(S[0] - 15) % PER]: continue
        tu['phase'] = round(p_/60, 4); q2, T2 = xy(l2, S)
        if q2['seal_n'][0] or not alive(q2, a2 + S[4] + 60): continue
        c['l'] = l2; c['kb'] = k; c['bc'] = cc; c['hb'] = hb; return c
    return no('bu3')
def st_m(r, c):  # 행성 M: 원 뒤에서 길을 꺾음
    U = r.uniform; l, S, kb = c['l'], c['S'], c['kb']; q, T = xy(l, S); ks = [k for k in range(kb + 10, min(len(T) - 2, kb + 200)) if inb(T[k], 90)]
    if not ks: return no('m0')
    k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(95, 160))
    if not inb(p, 60) or min(dist(p, x['p']) for x in l['planets']) < 170 or dist(p, c['bc']) < 140 or min(dist(p, t['p']) for t in l['turret']) < 90: return no('m1')
    l['planets'].append(dict(p=rd(p), cls=1)); q, T = xy(l, S)
    if not alive(q, k + 150): return no('m2')
    c['km'] = k; return c
def st_mg(r, c):  # 자기꼬리: 물방울 꼬리가 밀기 2 뒤 길을 덮음(원은 길 밖)
    U = r.uniform; l, S, a2 = c['l'], c['S'], c['a2']; q, T = xy(l, S); ks = [k for k in range(a2 + 5, min(len(T) - 2, a2 + S[4] + 120)) if inb(T[k], 70)]
    if not ks: return no('mg0')
    k = int(r.choice(ks)); cls = int(r.integers(0, 2)); B = F.M.PLANET[cls][0]; p, _ = side(T, k, r.choice([-1, 1])*U(B + 100, B + 230))
    if not inb(p, 60) or min(dist(p, x['p']) for x in l['planets']) < 180 or min(dist(p, t['p']) for t in l['turret']) < 90 or dist(p, c['bc']) < 150: return no('mg1')
    ta = math.degrees(math.atan2(T[k, 1] - p[1], T[k, 0] - p[0])) + U(-25, 25)
    l['planets'].append(dict(p=rd(p), cls=cls, ab='mag', strong=True, spin=int(r.choice([-1, 1])), tail=round(ta % 360, 1))); q, T = xy(l, S)
    if not alive(q, k + 50): return no('mg2')
    if not moved(l, g.off(l, ('planets', MG)), S, k + 60, 25): return no('mg3')
    c['kg'] = k; return c
def st_rf(r, c):
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); ks = [k for k in range(c['kg'] + 15, min(len(T) - 2, c['kg'] + 150)) if inb(T[k], 90)]
    ks = [k for k in ks if min(dist(T[k], x['p']) for x in l['planets']) > 120]
    if not ks: return no('rf0')
    k = int(r.choice(ks)); h = math.degrees(math.atan2(T[k, 3], T[k, 2])); l['refl'] = [dict(p=rd(T[k, :2]), ang=round(math.radians(h + 90 + r.choice([-1, 1])*U(15, 40)), 4), len=round(U(80, 130), 1), boost=True)]
    q, T = xy(l, S)
    if not alive(q, k + 60) or q['bounces'][0] < 1: return no('rf1')
    c['rk'] = k; return c
def mk_sh(r, T, k, A=(6, 30), D=(220, 420)):  # 원본 봉인탄: 출발 직선을 거슬러(133 극저온 자리)
    h = math.degrees(math.atan2(T[k, 3], T[k, 2])); d = r.uniform(*D); a_ = h + r.choice([-1, 1])*r.uniform(*A); p = T[k, :2] + d*u(a_)
    aim = math.degrees(math.atan2(T[k, 1] - p[1], T[k, 0] - p[0])); return dict(kind='shell', p=rd(p), aim=round(aim, 2), reach=round(d + r.uniform(60, 160), 1), period=PER, phase=0.0)
def st_sh(r, c):
    l, S = c['l'], c['S']; q, T = xy(l, S); ks = [k for k in range(8, min(len(T) - 2, S[1] + S[2] + 30)) if inb(T[k], 90)]
    if len(ks) < 2: return no('sh0')
    for _ in range(10):
        t1 = mk_sh(r, T, int(r.choice(ks)))
        if not inb(t1['p'], 25) or dist(t1['p'], l['ship']) < 120 or min(dist(t1['p'], x['p']) for x in l['planets']) < 100 or dist(t1['p'], l['turret'][0]['p']) < 90: no('sh1'); continue
        l2 = copy.deepcopy(l); l2['turret'].append(t1); h1 = band(l2, S)
        if not .1 < h1.mean() < .55: no('sh2'); continue
        for _ in range(60):
            p1 = int(r.integers(0, PER)); hb = np.roll(h1, -p1); un = hb | c['hb']
            if hb[S[0]] or hb[(S[0] + 15) % PER] or hb[(S[0] - 15) % PER] or not .55 <= un.mean() <= .82: continue
            t1['phase'] = round(p1/60, 4)
            if xy(l2, S)[0]['seal_n'][0]: continue
            c['l'] = l2; return c
        no('sh3')
    return None
def st_G(r, c):  # Goal: 흔든 입력이 모이고, 밀기 하나 뺀 길·확산 무효 길은 안 오는 자리 + 혜성 흐름 곁
    U = r.uniform; l, S, rk = c['l'], c['S'], c['rk']; q, T = xy(l, S); e = len(T) if q['res'][0] == 0 else int(q['fr'][0])
    js = [j for j in range(rk + 20, min(e - 2, rk + 200), 2) if inb(T[j], 60) and all(dist(T[j], x['p']) > 100 for x in l['planets']) and dist(T[j], l['refl'][0]['p']) > 70]
    if not js: return no('G0')
    d_ = np.arange(-9, 10, 3); P = V_([(S[0] + a, S[1] + b, S[2], S[3] - b + gg, S[4]) for a in d_ for b in d_ for gg in np.arange(-12, 13, 4)]).T
    def mind(l_, P):
        qq = go(l_, list(P), trace=True); x = V_([t_[0] for t_ in qq['tr']]); y = V_([t_[1] for t_ in qq['tr']]); fr = np.arange(len(x))[:, None]; x = np.where(fr < np.where(qq['res'] > 0, qq['fr'], 9999)[None], x, 1e9)
        return V_([(np.hypot(x - T[j, 0], y - T[j, 1]).min(0) < 26).mean() for j in js])
    P0 = P.copy(); P0[4] = 0; P1 = P.copy(); P1[2] = 0; Pi = P.copy(); Pi[2] = 0; Pi[4] = 0; Pi[0] = np.arange(Pi.shape[1]) % PER
    g0 = mind(l, P); bad = np.max([mind(l, P0), mind(l, P1), mind(l, Pi), mind(g.off(l, ('turret', 0)), P)], 0); v = g0 - 3*bad; j = int(np.argmax(v))
    if g0[j] < .05 or bad[j] > .08: return no('Gw')
    l['G'] = rd(T[js[j], :2]); Gk = js[j]
    for _ in range(12):  # 혜성 흐름: Goal 앞 길을 가로지름, 기본 길은 안 맞음
        kk = int(U(max(rk, Gk - 60), Gk)); l['cs'] = dict(x=round(float(T[kk, 0]) + U(-30, 30), 1), tilt=round(U(-14, 14), 1), up=int(r.choice([-1, 1])), ph=round(U(0, 4), 2))
        if abs(l['cs']['x'] - l['G'][0]) < 35 or min(abs(l['cs']['x'] - x['p'][0]) for x in l['planets']) < 60: continue
        q = go(l, [[s] for s in S])
        if q['res'][0] == 1: return c
    return no('cs')
STG = [(st_ln, 6), (st_p2a, 4), (st_bu, 8), (st_m, 6), (st_mg, 8), (st_rf, 5), (st_sh, 3), (st_G, 3)]
DL = TDL = 1e18
def gen(r, c=None, i=0):
    global TDL
    if c is None: c = st0(r, None); TDL = time.time() + 40
    if i == len(STG): return c['l'], c['S']
    f, n = STG[i]
    for _ in range(n):
        if time.time() > min(DL, TDL): return None
        x = f(r, copy.deepcopy(c))
        if x:
            y = gen(r, x, i + 1)
            if y: return y
def X_(l, m=700, seed=11):
    rr = np.random.default_rng(seed); T = tk(l); I = lambda a, b: rr.integers(a, b, m); return [np.arange(0, PER, 3), I(0, 150), I(1, T + 1), I(0, 300), I(1, T + 1)]
def Wn(l, X): q = go(l, g.fl_(X)); return (q['res'] == 1).reshape(len(X[0]), -1), q['seal_n'].reshape(len(X[0]), -1)
def orig(l, j=0): l = copy.deepcopy(l); l['turret'][j].pop('strong', None); return l
def nocs(l): l = copy.deepcopy(l); l.pop('cs', None); return l
def ch(l2, X, w, n): v = Wn(l2, X)[0]; return float(((w & ~v).sum() + (v & ~w).sum())/n), float(v.any(1).mean())
def ev(l, full_=False):
    X = X_(l); w, sl = Wn(l, X); n = int(w.sum())
    if n < 10: return -1, dict(n=n)
    Lw = float(w.any(1).mean()); lw = float((w & (sl > 0)).sum()/n)  # 잠기고도 이긴 칸
    np1 = float(Wn(l, g.z(X, 2))[0].sum()/n); kk = X[2] <= tk(l) - 4; np2 = float((Wn(l, g.z(X, 4))[0] & kk[None]).sum()/max(1, (w & kk[None]).sum()))  # 꾹 무리(N1 ≈ 탱크 전부)는 빼고 잼(INBOX 17:40)
    bo, boL = ch(g.off(l, ('turret', 0)), X, w, n); og, _ = ch(orig(l), X, w, n); sh, _ = ch(g.off(l, ('turret', 1)), X, w, n)
    ln, _ = ch(g.off(l, ('planets', LN)), X, w, n); mg, mgL = ch(g.off(l, ('planets', MG)), X, w, n); pm, _ = ch(g.rm(l, ('planets', PM)), X, w, n)
    cs, _ = ch(nocs(l), X, w, n); rf, _ = ch(g.off(l, ('refl', 0)), X, w, n)
    E = math.exp; s = E(-8*max(0, .15 - Lw)/.15)*E(-10*max(0, Lw - .27))*E(-4*max(0, np1 - .05))*E(-6*max(0, np2 - .05))*E(-5*max(0, lw - .05)) \
        *E(-3*max(0, .3 - og))*E(-3*max(0, .4 - bo))*E(-2*max(0, .2 - sh))*E(-2*max(0, .2 - ln))*E(-5*max(0, .3 - mg))*E(-1*max(0, .3 - pm))*E(-2*max(0, .2 - cs))*E(-3*max(0, .2 - rf)) \
        *E(-2*max(0, 1.25 - max(boL, mgL)/Lw))*min(1, n/150)**.3
    idl = g.idle(l, 3); s *= E(-.5*idl)
    V = g.wins(X, w); V = V[np.random.default_rng(5).permutation(len(V))[:30]]; bb = max((min(b[:4] + [b[4] + 4]), b) for b in [g.bands(l, v.tolist()) for v in V])
    s *= .1 + .9*min(1, max(0, (bb[0] - 2)/6))**1.5
    return s, dict(bd=bb[1], sol=V[[g.bands(l, v.tolist()) for v in V].index(bb[1])].tolist() if full_ else None, idl=idl, n=n, Lw=round(Lw, 3), np1=round(np1, 2), np2=round(np2, 2), lockwin=round(lw, 3),
                   bo=round(bo, 2), boL=round(boL/Lw, 2), og=round(og, 2), sh=round(sh, 2), ln=round(ln, 2), mg=round(mg, 2), mgL=round(mgL/Lw, 2), pm=round(pm, 2), cs=round(cs, 2), rf=round(rf, 2))
def ok(l):
    P = [q['p'] for q in l['planets']]; T = [t['p'] for t in l['turret']]; rf = l['refl'][0]['p']; G = l.get('G')
    return all(inb(p, 55) for p in P) and all(inb(t, 25) for t in T) and inb(rf, 50) and all(dist(P[i], P[j]) > 170 for i in range(len(P)) for j in range(i)) \
        and all(dist(t, p) > 90 for t in T for p in P + [rf, l['ship']]) and dist(T[0], T[1]) > 80 and all(dist(rf, p) > 110 for p in P) \
        and .25 <= l['fuel'] <= .6 and 300 <= l['vmax'] <= 480 and (G is None or (inb(G, 55) and all(dist(G, p) > 100 for p in P) and dist(G, rf) > 70 and all(dist(G, t) > 70 for t in T))) \
        and 60 < l['cs']['x'] < W - 60 and abs(l['cs']['x'] - l['ship'][0]) > 90
def mut(l, r, sc, S=None):
    if S is not None and r.random() < .15:  # 자기꼬리·반사판을 지금 기본 길에 다시 놓기
        c = dict(l=copy.deepcopy(l), S=list(S)); q, T = xy(l, S); a2 = S[1] + S[2] + S[3]; c['a2'] = a2; t0 = l['turret'][0]; c['bc'] = V_(t0['p']) + t0['reach']*u(t0['aim'])
        if r.random() < .6:
            c['l']['planets'].pop(MG); x = st_mg(r, c)
            if x: x['l']['planets'].insert(MG, x['l']['planets'].pop()); return x['l']
        else:
            dd = np.hypot(*(T[:, :2] - V_(l['planets'][MG]['p'])).T); c['kg'] = int(np.argmin(dd)); x = st_rf(r, c)
            if x: return x['l']
        return l
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 13))
        if k < 3:
            q = l['planets'][k]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2))
            if 'tail' in q: q['tail'] = round((q['tail'] + N(0, 8*sc)) % 360, 1)
        elif k == 3: q = l['refl'][0]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2)); q['ang'] = round(q['ang'] + N(0, .1*sc), 4); q['len'] = round(float(np.clip(q['len'] + N(0, 8*sc), 70, 150)), 1)
        elif k in (4, 5): q = l['turret'][k - 4]; q['phase'] = round((q['phase'] + N(0, .15*sc)) % 4, 4)
        elif k in (6, 7):
            q = l['turret'][k - 6]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2)); q['aim'] = round(q['aim'] + N(0, 3*sc), 2)
            if k == 7 or r.random() < .5: q['reach'] = round(float(q['reach'] + N(0, 10*sc)), 1)
        elif k == 8: l['vmax'] = float(round(l['vmax'] + N(0, 12*sc))); l['fuel'] = round(float(l['fuel'] + N(0, .03*sc)), 2)
        elif k == 9: l['v0'] = rd(V_(l['v0']) + N(0, 4*sc, 2))
        elif k == 10: l['G'] = rd(V_(l['G']) + N(0, 14*sc, 2))
        elif k == 11: q = l['cs']; q['x'] = round(q['x'] + N(0, 10*sc), 1); q['ph'] = round((q['ph'] + N(0, .3*sc)) % 4, 2); q['tilt'] = round(float(np.clip(q['tilt'] + N(0, 3*sc), -16, 16)), 1)
        else: l['planets'][MG]['spin'] *= -1 if r.random() < .15 else 1
    return l
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); DL = t0 + secs; C = []; ng = 0
    if md == 'gen':
        while time.time() < DL:
            ng += 1; x = gen(r)
            if not x: continue
            l, S = x; s, m = ev(l); C.append((dict(m, s=s), l, S)); print(len(C), round(s, 4), m, S, round(time.time() - t0), flush=True)
        C.sort(key=lambda o: -o[0]['s']); json.dump(C[:8], open(f't152f_p_{seed}.json', 'w')); print('gen', ng, 'built', len(C), dict(FAIL), round(time.time() - t0))
    else:
        pool = [(o, l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))][:int(os.environ.get('TOPK', 6))]; pool = [(ev(l)[0], l, S) for o, l, S in pool]; it = 0
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); s, l, S = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2]), S); it += 1
            if not ok(l2): continue
            s2, m = ev(l2)
            if s2 > s: pool[i] = (s2, l2, S); print(round(time.time() - t0), i, round(s2, 4), m, flush=True)
        pool.sort(key=lambda x: -x[0]); json.dump([(dict(s=s), l, S) for s, l, S in pool], open(f't152f_o{seed}.json', 'w')); print('it', it, [round(p[0], 4) for p in pool])
