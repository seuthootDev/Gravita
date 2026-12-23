# T152g Stage 137 "깔릴 바람을 먼저": 출발 → 밀기 1 → 강화 설치탄이 깐 태양풍 띠(켜짐 240/480) → 청색 거성 곁(원본 띠면 잡힘)
#  → 밀기 2(코로나가 길이를 막음) → 원본 설치탄 허리케인 자리(깔리기 전에 지나야) → 행성 S(중력건 ×1.5) → Goal.
# planets = [S], sun = [거성], turret = [강화 설치(바람), 원본 설치(폭풍), 중력건]. S = [L, a1, N1, g, N2].
# python t152g_g.py gen <seed> <secs> | opt <seed> <secs> <in.json..>  → t152g_p_<seed>.json / t152g_o<seed>.json
import sys, os, json, time, math, copy, numpy as np, t152c_g as g, t152g_fast as F
from t152c_g import rd, u, inb, no, tk, dist, side, FAIL, V_, alive
GD = tuple(float(x) for x in os.environ.get('GD', '190,320').split(',')); W, H = 1600, 756; MF = 900; PER = F.PER; WD, HU, GN = 0, 1, 2
M = F.M
def full(l): return l
def go(l, X, maxf=MF, **kw): return F.run(l, *X, maxf=maxf, **kw)
g.go = go; g.W, g.H = W, H; g.PER = PER; g.F = F
xy = g.xy
def hit_h(reach):  # 탄이 닿는 나이(설치·중력건 식)
    a = 0
    while M.TU_BODY + M.SHELL_SPEED*a/60 <= reach: a += 1
    return M.SHELL_WARN + a
def st0(r, c):
    U = r.uniform
    l = dict(ship=rd((U(80, 130), U(150, 610))), v0=rd(U(200, 290)*u(U(-25, 25))), wb=(0, 0, W, H), fuel=round(U(.4, .6), 2), margin=160., vmax=float(round(U(360, 470))),
             planets=[], sun=[], turret=[], refl=[]); t = tk(l)
    return dict(l=l, S=[int(U(0, PER)), int(U(15, 70)), int(U(.4, .65)*t), 600, 0])
def moved(l, l2, S, k, d=6):
    T1, T2 = xy(l, S)[1], xy(l2, S)[1]; k = min(k, len(T1) - 1, len(T2) - 1); return float(np.hypot(*(T1[k, :2] - T2[k, :2]))) > d
def inside(T, c, rad): return np.where(np.hypot(*(T[:, :2] - V_(c)).T) < rad)[0]
def dep_turret(r, c, dep, D=(130, 260)):
    d = r.uniform(*D); a_ = r.uniform(0, 360); p = V_(c) + d*u(a_); aim = math.degrees(math.atan2(c[1] - p[1], c[0] - p[0]))
    return dict(kind='deploy', p=rd(p), aim=round(aim, 2), reach=round(d, 1), period=PER, phase=0.0, dep=dep)
def set_on(tu, L, t0):  # 설치가 절대 프레임 L + t0에 켜지게(켜짐 240f)
    tu['phase'] = round(((hit_h(tu['reach']) - (L + t0)) % PER)/60, 4)
def dep_c(tu): return V_(tu['p']) + tu['reach']*u(tu['aim'])
def wb_in(T, c, sz, ang):  # 띠 안 프레임
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); rx = T[:, 0] - c[0]; ry = T[:, 1] - c[1]
    return np.where((abs(rx*ca + ry*sa) < sz[0]/2) & (abs(-rx*sa + ry*ca) < sz[1]/2))[0]
def st_wb(r, c):  # 강화 설치탄 → 태양풍 띠: 밀기 1 시작 곁, 옆으로 들어 올림
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); a1 = S[1]; ks = [k for k in range(max(6, a1 - 15), min(len(T) - 2, a1 + 40)) if inb(T[k], 110)]
    if not ks: return no('wb0')
    k = int(r.choice(ks)) if not os.environ.get('INB') else int(r.choice([k_ for k_ in ks if k_ >= a1 - 8] or ks)); h = math.degrees(math.atan2(T[k, 3], T[k, 2])); sz = (int(U(150, 240)), int(U(90, 150))); ang = (h + r.choice([-1, 1])*U(55, 115)) % 360
    ang = ang - 360 if ang > 180 else ang; cc = T[k, :2] + U(-20, 20)*u(h) + U(-15, 15)*u(h + 90)
    tu = dep_turret(r, cc, dict(kind='wind', size=list(sz), ang=round(ang, 2), acc=120.0)); tu['strong'] = True
    if not inb(tu['p'], 25) or dist(tu['p'], l['ship']) < 110: return no('wb1')
    ii = wb_in(T, dep_c(tu), sz, ang)
    if len(ii) < 8: return no('wb2')
    if os.environ.get('INB') and not (ii[0] + 2 <= a1 <= ii[-1] - 6): return no('wbi')  # 2번째 바퀴: 밀기 1을 띠 안에서
    set_on(tu, S[0], max(0, int(ii[0]) - int(U(15, 120)))); l['turret'].append(tu); q, T2 = xy(l, S)
    if not alive(q, k + 120): return no('wb3')
    if not moved(l, g.rm(l, ('turret', WD)), S, k + 110, 30): return no('wb4')
    c['kw'] = int(ii[-1]); return c
def st_gi(r, c):  # 청색 거성: 띠 뒤 길 곁 — 원본 띠·띠 없음이면 잡힘
    U = r.uniform; l, S, kw = c['l'], c['S'], c['kw']; q, T = xy(l, S); ks = [k for k in range(kw + 10, min(len(T) - 2, kw + 140)) if inb(T[k], 100)]
    if not ks: return no('gi0')
    for _ in range(6):
        k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(*GD))
        if not (130 < p[0] < W - 130 and 130 < p[1] < H - 130) or dist(p, l['ship']) < 280: no('gi1'); continue
        l2 = copy.deepcopy(l); l2['sun'] = [dict(p=rd(p), strong=True, phase=round(U(0, 4), 2))]; q, T2 = xy(l2, S)
        if not alive(q, k + 140): no('gi2'); continue
        if alive(xy(orig(l2), S)[0], k + 200): no('gi3'); continue
        if alive(xy(g.rm(l2, ('turret', WD)), S)[0], k + 200): no('gi4'); continue
        c['l'] = l2; c['kg'] = k; return c
    return None
def st_p2(r, c):  # 밀기 2: 거성 곁에서(코로나가 길이를 막음)
    U = r.uniform; l, S = c['l'], c['S']; t = tk(l); rest = t - S[2]
    if rest < 7: return no('p20')
    a2 = int(U(c['kg'] - 40, c['kg'] + 60)); S[3] = a2 - S[1] - S[2]
    if S[3] < 15: return no('p21')
    S[4] = int(U(.6, 1.0)*rest); q, T = xy(l, S)
    if not alive(q, a2 + S[4] + 80): return no('p22')
    T0 = xy(l, S[:4] + [0])[1]; k = min(len(T), len(T0), a2 + S[4] + 151) - 1
    if np.hypot(*(T[k, :2] - T0[k, :2])) < 45: return no('p23')
    c['a2'] = a2; return c
def st_hu(r, c):  # 원본 설치탄 → 허리케인: 밀기 2 뒤 길 위, 지나간 직후 깔림
    U = r.uniform; l, S, a2 = c['l'], c['S'], c['a2']; q, T = xy(l, S); ks = [k for k in range(a2 + 10, min(len(T) - 2, a2 + S[4] + 140)) if inb(T[k], 90)]
    if not ks: return no('hu0')
    k = int(r.choice(ks)); rr = int(U(36, 50)); R = rr*M.HB + M.HULL_R; cc = T[k, :2] + U(-.4, .4)*R*u(math.degrees(math.atan2(T[k, 3], T[k, 2])) + 90)
    if os.environ.get('HG'):  # 3번째 바퀴: 밀기 2의 문(공간) — 밀기 2 없는 길(T0) 위에 깔린 허리케인, 밀기 2 길(T)은 비껴감
        S0 = S[:4] + [0]; T0 = xy(l, S0)[1]; kk = [k_ for k_ in range(a2 + S[4] + 5, min(len(T0) - 2, a2 + S[4] + 150)) if inb(T0[k_], 90)
                                                  and np.hypot(*(T[:, :2] - T0[k_, :2]).T).min() > R + float(os.environ.get('HGM', 18))]
        if not kk: return no('hg0')
        k = int(r.choice(kk)); cc = T0[k, :2]
        if dist(cc, l['sun'][0]['p']) < 200 or dist(cc, l['ship']) < 150: return no('hg4')
        tu = dep_turret(r, cc, dict(kind='storm', r=rr))
        if not inb(tu['p'], 25) or dist(tu['p'], l['sun'][0]['p']) < 150 or dist(tu['p'], l['turret'][WD]['p']) < 80: return no('hu2')
        jj = inside(T0, dep_c(tu), R)
        if not len(jj): return no('hg1')
        set_on(tu, S[0], max(0, int(jj[0]) - int(U(80, 160)))); l['turret'].append(tu); q, T2 = xy(l, S)
        if not alive(q, k + 80): return no('hu4')
        if alive(xy(l, S0)[0], int(jj[-1]) + 3) or not alive(xy(g.rm(l, ('turret', HU)), S0)[0], int(jj[-1]) + 3): return no('hg3')
        kt = int(np.argmin(np.hypot(*(T[:, :2] - cc).T))); c['kh'] = kt; c['hc'] = dep_c(tu); return c
    if dist(cc, l['sun'][0]['p']) < 200 or dist(cc, l['ship']) < 150: return no('hu1')
    tu = dep_turret(r, cc, dict(kind='storm', r=rr))
    if not inb(tu['p'], 25) or dist(tu['p'], l['sun'][0]['p']) < 150 or dist(tu['p'], l['turret'][WD]['p']) < 80: return no('hu2')
    ii = inside(T, dep_c(tu), R + 40)
    if not len(ii) or ii[-1] - ii[0] > 120: return no('hu3')
    set_on(tu, S[0], int(ii[-1]) + int(U(6, 30))); l['turret'].append(tu); q, T2 = xy(l, S)
    if not alive(q, k + 80): return no('hu4')
    c['kh'] = k; c['hc'] = dep_c(tu); return c
def st_s(r, c):  # 행성 S + 중력건(×1.5, 240)
    U = r.uniform; l, S, kh = c['l'], c['S'], c['kh']; q, T = xy(l, S); ks = [k for k in range(kh + 10, min(len(T) - 2, kh + 170)) if inb(T[k], 90)]
    if not ks: return no('s0')
    for _ in range(5):
        k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(75, 150))
        if not inb(p, 60) or dist(p, l['sun'][0]['p']) < 260 or dist(p, c['hc']) < 110: no('s1'); continue
        l2 = copy.deepcopy(l); l2['planets'] = [dict(p=rd(p), cls=0)]; d = U(140, 260); a_ = U(0, 360); tp = V_(p) + d*u(a_)
        if not inb(tp, 25) or min(dist(tp, t['p']) for t in l2['turret']) < 80 or dist(tp, l2['sun'][0]['p']) < 150: no('s2'); continue
        l2['turret'].append(dict(kind='gun', p=rd(tp), aim=round(a_ + 180, 2), reach=round(d - 30, 1), period=240, phase=round(U(0, 4), 3), target=0, up=True))
        q2, T2 = xy(l2, S)
        if not alive(q2, k + 60): no('s3'); continue
        if not moved(l2, g.off(l2, ('turret', GN)), S, k + 80, 20): no('s4'); continue
        c['l'] = l2; c['ks'] = k; return c
    return None
def st_G(r, c):  # Goal: 흔든 입력이 모이고, 밀기 하나 뺀 길·원본 띠 길·방치는 안 오는 자리
    l, S, ks = c['l'], c['S'], c['ks']; q, T = xy(l, S); e = len(T) if q['res'][0] == 0 else int(q['fr'][0])
    js = [j for j in range(ks + 15, min(e - 2, ks + 220), 2) if inb(T[j], 60) and dist(T[j], l['planets'][0]['p']) > 90 and dist(T[j], l['sun'][0]['p']) > 230 and dist(T[j], c['hc']) > 70 and dist(T[j], l['ship']) > float(os.environ.get('GMIN', 0))]
    if not js: return no('G0')
    d_ = np.arange(-9, 10, 3); P = V_([(S[0] + a, S[1] + b, S[2], S[3] - b + gg, S[4]) for a in d_ for b in d_ for gg in np.arange(-12, 13, 4)]).T
    def mind(l_, P):
        qq = go(l_, list(P), trace=True); x = V_([t_[0] for t_ in qq['tr']]); y = V_([t_[1] for t_ in qq['tr']]); fr = np.arange(len(x))[:, None]; x = np.where(fr < np.where(qq['res'] > 0, qq['fr'], 9999)[None], x, 1e9)
        return V_([(np.hypot(x - T[j, 0], y - T[j, 1]).min(0) < 26).mean() for j in js])
    P0 = P.copy(); P0[4] = 0; P1 = P.copy(); P1[2] = 0; Pi = P.copy(); Pi[2] = 0; Pi[4] = 0; Pi[0] = (np.arange(Pi.shape[1])*3) % PER
    g0 = mind(l, P); bad = np.max([mind(l, P0), mind(l, P1), mind(l, Pi), mind(orig(l), P)], 0); v = g0 - 3*bad; j = int(np.argmax(v))
    if g0[j] < .05 or bad[j] > .08: return no('Gw')
    l['G'] = rd(T[js[j], :2]); q = go(l, [[s] for s in S])
    if q['res'][0] != 1: return no('G1')
    if os.environ.get('NPG'):
        n1, n2 = nopush(l)
        if max(n1, n2) > .02: no('np1' if n1 > .02 else 'np'); no('np2' if n2 > .02 else 'np'); return None
    return c
STG = [(st_wb, 8), (st_gi, 6), (st_p2, 5), (st_hu, 6), (st_s, 5), (st_G, 3)]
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
def X_(l, m=int(os.environ.get('XM', 600)), seed=11):
    rr = np.random.default_rng(seed); T = tk(l); I = lambda a, b: rr.integers(a, b, m); return [np.arange(0, PER, 4), I(0, 150), I(1, T + 1), I(0, 300), I(1, T + 1)]
def Wn(l, X): q = go(l, g.fl_(X)); return (q['res'] == 1).reshape(len(X[0]), -1)
def orig(l, j=WD): l = copy.deepcopy(l); l['turret'][j].pop('strong', None); return l
def ch(l2, X, w, n): v = Wn(l2, X); return float(((w & ~v).sum() + (v & ~w).sum())/n), float(v.any(1).mean())
def nopush(l):  # 밀기 하나만으로 이기는 출발 비율(격자 전수): 밀기 2 없이(꾹 무리 N1 > 탱크−4는 뺌) · 밀기 1 없이
    T = tk(l); Ls = np.arange(0, PER, 8); a, n_ = [x.ravel() for x in np.meshgrid(np.arange(0, 162, 4), np.arange(1, T - 3), indexing='ij')]
    w2 = Wn(l, [Ls, a, n_, a*0, a*0]); a, n_ = [x.ravel() for x in np.meshgrid(np.arange(0, 452, 6), np.arange(1, T + 1, 2), indexing='ij')]
    w1 = Wn(l, [Ls, a*0, a*0, a, n_]); return float(w1.any(1).mean()), float(w2.any(1).mean())
def star_q(l, V, ns=4, seed=2):  # 별 자리 후보(승리 15~35%가 지남) 중 별 해법 최소 띠가 가장 넓은 값
    r = np.random.default_rng(seed); V = V[r.permutation(len(V))[:300]]; q = go(l, V.T, trace=True); x = V_([t[0] for t in q['tr']]); y = V_([t[1] for t in q['tr']])
    fr = np.arange(len(x))[:, None]; x[fr >= q['fr'][None]] = np.nan; ob = [p['p'] for p in l['planets']] + [l['G']] + [t['p'] for t in l['turret']] + [dep_c(t) for t in l['turret'][:2]]
    sp = [(px, py) for px in range(60, W - 59, 15) for py in range(50, H - 49, 15) if min(dist((px, py), o) for o in ob) > 60 and dist((px, py), l['sun'][0]['p']) > 170]
    if not sp: return 0
    SP = V_(sp, float); got = np.zeros((len(SP), x.shape[1]), bool)
    for i in range(0, len(SP), 40): got[i:i + 40] = (np.nanmin(np.hypot(x[None] - SP[i:i + 40, 0, None, None], y[None] - SP[i:i + 40, 1, None, None]), 1) < M.STAR_R)
    sh = got.mean(1); ii = np.where((sh >= .15) & (sh <= .35))[0]
    if not len(ii): return 0
    best = 0
    for i in r.permutation(ii)[:ns]:
        W2 = V[got[i]]; l2 = dict(l, star=tuple(SP[i])); B = g.pick(l2, W2, 6, 120, got=True)
        if B: best = max(best, max(min(b[1]) for b in B))
    return best
def fam_q(l, V, k=5):  # 두 무리(밀기 1이 띠 안 a1 < 90 / 거성 밑)의 가장 튼튼한 해법 띠 중 작은 값, 이른 무리 비율
    e = V[:, 1] < 90; out = []
    for m in (e, ~e):
        if m.sum() < 3: return 0, float(e.mean())
        B = g.pick(l, V[m], k, 150); out.append(max(min(b[1][:4] + [b[1][4] + 4]) for b in B))
    return min(out), float(e.mean())
def ev(l, full_=False):
    X = X_(l); w = Wn(l, X); n = int(w.sum())
    if n < 10: return -1, dict(n=n)
    Lw = float(w.any(1).mean())
    np1, np2 = nopush(l)
    og, _ = ch(orig(l), X, w, n); wr, _ = ch(g.rm(l, ('turret', WD)), X, w, n); hu, _ = ch(g.off(l, ('turret', HU)), X, w, n)
    gn, gnL = ch(g.off(l, ('turret', GN)), X, w, n); gi, giL = ch(g.off(l, ('sun', 0)), X, w, n); ps, _ = ch(g.rm(l, ('planets', 0)), X, w, n)
    E = math.exp; s = E(-8*max(0, .15 - Lw)/.15)*E(-30*max(0, Lw - .26))*E(-25*np1)*E(-25*np2) \
        *E(-4*max(0, .3 - og))*E(-2*max(0, .3 - wr))*E(-10*max(0, .25 - hu))*E(-2*max(0, .2 - gn))*E(-2*max(0, .2 - gi))*E(-1*max(0, .3 - ps)) \
        *E(-2*max(0, 1.25 - max(gnL, giL)/Lw))*min(1, n/150)**.3
    idl = g.idle(l, 2); s *= E(-.5*idl)
    V = g.wins(X, w); V = V[np.random.default_rng(5).permutation(len(V))[:30]]; bb = max((min(b[:4] + [b[4] + 4]), b) for b in [g.bands(l, v.tolist()) for v in V])
    s *= .1 + .9*min(1, max(0, (bb[0] - 2)/float(os.environ.get("BT", 6))))**1.5
    sb = -1
    if os.environ.get('STAR') and s > .3: sb = star_q(l, g.wins(X, w)); s *= .15 + .85*min(1, max(0, (sb - 3)/4))**1.5
    if os.environ.get('FAM'): sb, fsh = fam_q(l, g.wins(X, w)); s *= (.15 + .85*min(1, max(0, (sb - 3)/5))**1.5)*math.exp(-6*max(0, .15 - fsh, fsh - .4))
    return s, dict(sb=sb, bd=bb[1],sol=V[[g.bands(l, v.tolist()) for v in V].index(bb[1])].tolist() if full_ else None, idl=idl, n=n, Lw=round(Lw, 3), np1=round(np1, 2), np2=round(np2, 2),
                   og=round(og, 2), wr=round(wr, 2), hu=round(hu, 2), gn=round(gn, 2), gnL=round(gnL/Lw, 2), gi=round(gi, 2), giL=round(giL/Lw, 2), ps=round(ps, 2))
def ok(l):
    P = [q['p'] for q in l['planets']]; T = [t['p'] for t in l['turret']]; sp = l['sun'][0]['p']; G = l.get('G')
    return all(inb(p, 55) for p in P) and all(inb(t, 25) for t in T) and 120 < sp[0] < W - 120 and 120 < sp[1] < H - 120 and all(dist(p, sp) > 250 for p in P) \
        and all(dist(t, p) > 70 for t in T for p in P + [l['ship']]) and all(dist(t, sp) > 140 for t in T) and all(dist(T[i], T[j]) > 70 for i in range(3) for j in range(i)) \
        and .3 <= l['fuel'] <= .65 and 300 <= l['vmax'] <= 490 and (G is None or (inb(G, 55) and all(dist(G, p) > 90 for p in P) and dist(G, sp) > 220 and all(dist(G, t) > 60 for t in T)))
def mut(l, r, sc, S=None):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 12))
        if k == 0: q = l['planets'][0]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2))
        elif k == 1: q = l['sun'][0]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2)); q['phase'] = round((q['phase'] + N(0, .1*sc)) % 4, 3)
        elif k in (2, 3, 4): q = l['turret'][k - 2]; q['phase'] = round((q['phase'] + N(0, .12*sc)) % (q['period']/60), 4)
        elif k in (5, 6):
            q = l['turret'][k - 5]; d = q['dep']
            if d['kind'] == 'wind': d['size'] = [int(np.clip(d['size'][0] + N(0, 8*sc), 120, 280)), int(np.clip(d['size'][1] + N(0, 6*sc), 70, 170))]; d['ang'] = round(d['ang'] + N(0, 4*sc), 2)
            else: d['r'] = int(np.clip(d['r'] + N(0, 2*sc), 30, 55))
            if r.random() < .5: q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2))
        elif k == 7: l['vmax'] = float(round(l['vmax'] + N(0, 12*sc))); l['fuel'] = round(float(l['fuel'] + N(0, .03*sc)), 2)
        elif k == 8: l['v0'] = rd(V_(l['v0']) + N(0, 4*sc, 2))
        elif k == 9: l['G'] = rd(V_(l['G']) + N(0, 14*sc, 2))
        elif k == 10: q = l['turret'][GN]; q['phase'] = round((q['phase'] + N(0, .2*sc)) % 4, 3)
        else: q = l['turret'][int(r.integers(0, 2))]; q['aim'] = round(q['aim'] + N(0, 2*sc), 2); q['reach'] = round(float(q['reach'] + N(0, 6*sc)), 1)
    return l
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); DL = t0 + secs; C = []; ng = 0
    if md == 'gen':
        while time.time() < DL:
            ng += 1; x = gen(r)
            if not x: continue
            l, S = x; s, m = ev(l); C.append((dict(m, s=s), l, S)); print(len(C), round(s, 4), m, S, round(time.time() - t0), flush=True)
        C.sort(key=lambda o: -o[0]['s']); json.dump(C[:8], open(f't152g_p_{seed}.json', 'w')); print('gen', ng, 'built', len(C), dict(FAIL), round(time.time() - t0))
    else:
        pool = [(o, l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))][:int(os.environ.get('TOPK', 6))]; pool = [(ev(l)[0], l, S) for o, l, S in pool]; it = 0
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); s, l, S = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2]), S); it += 1
            if not ok(l2): continue
            s2, m = ev(l2)
            if s2 > s: pool[i] = (s2, l2, S); print(round(time.time() - t0), i, round(s2, 4), m, flush=True)
        pool.sort(key=lambda x: -x[0]); json.dump([(dict(s=s), l, S) for s, l, S in pool], open(f't152g_o{seed}.json', 'w')); print('it', it, [round(p[0], 4) for p in pool])
