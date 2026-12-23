# T152j Stage 140 퍼즐 생성기 "진짜 자리에서 떠난다": 출발(연사 줄 박자) → 확산 봉인탄이 길 앞에서 터진 **뒤** 밀기 1(먼저 밀면 원 안에서 잠김)
#  → 강화 설치탄이 깐 태양풍 띠(켜짐 240/480) → 밀기 2(링은 보기만, 밀기 2 시작 자리에 나중에 둠) → 역중력건이 뒤집은 행성 L 곁(원본 L이면 끌려 떨어짐)
#  → 웜홀 입구 = 임시 Goal(도착 속력 >= VG, 피날레 출구 v 365.8로 잘림). 퍼즐 칸 W = 1300(맵 2400의 왼쪽).
# planets = [L], turret = [연사, 확산, 강화 설치(바람), 역중력건]. S = [L, a1, N1, g, N2]. PER 480(설치 480, 나머지 240).
# python t152j_g.py gen <seed> <secs> | opt <seed> <secs> <in.json..> → t152j_p_<seed>.json / t152j_o<seed>.json
import sys, os, json, time, math, copy, numpy as np, t152c_g as g, t152g_fast as F
from t152c_g import rd, u, no, tk, dist, side, near, FAIL, V_, alive
import t152g_g as G7
W, H = int(os.environ.get('PW', 1300)), 756; MF = 900; PER = F.PER; LS, BU, WD, GN = (0, 1, 3, 2) if os.environ.get('ORD') == 'LW' else (0, 1, 2, 3); LP = 0; VG = float(os.environ.get('VG', 352))
def inb(p, m=60): return m < p[0] < W - m and m < p[1] < H - m
def go(l, X, maxf=MF, **kw): return F.run(l, *X, maxf=maxf, **kw)
g.go = go; g.W, g.H = W, H; g.PER = PER; g.F = F; g.inb = inb; G7.inb = inb
xy = g.xy
def moved(l, l2, S, k, d=6):
    T1, T2 = xy(l, S)[1], xy(l2, S)[1]; k = min(k, len(T1) - 1, len(T2) - 1); return float(np.hypot(*(T1[k, :2] - T2[k, :2]))) > d
def hd(T, k): return math.degrees(math.atan2(T[k, 3], T[k, 2]))
def runs(m):
    n = len(m); best = (0, -1)
    for i in range(n):
        if m[i] and not m[i-1]:
            j = i
            while m[j % n] and j - i < n: j += 1
            best = max(best, (j - i, (i + (j - i)//2) % n))
    return best[1], best[0]
def st0(r, c):
    U = r.uniform
    l = dict(ship=rd((U(80, 130), U(160, 600))), v0=rd(U(200, 280)*u(U(-25, 25))), wb=(0, 0, W, H), fuel=round(U(.45, .7), 2), margin=160., vmax=float(round(U(*[float(x) for x in os.environ.get('VM', '380,470').split(',')]))),
             planets=[], turret=[], refl=[]); t = tk(l)
    return dict(l=l, S=[int(U(0, PER)), int(U(30, 75)), int(U(.35, .6)*t), 600, 0])
def st_la(r, c):  # 연사 포대(강화, 240): 출발 직선을 가로지름 — 맞는 출발 띠 20~45%, 기본 L은 안 맞는 무리 가운데
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); ks = [k for k in range(15, min(len(T) - 2, S[1] - 3)) if inb(T[k], 100)]
    if not ks: return no('la0')
    k = int(r.choice(ks)); a_ = hd(T, k) + r.choice([-1, 1])*U(60, 120); d = U(150, 260); p = T[k, :2] + d*u(a_)
    if not inb(p, 30) or dist(p, l['ship']) < 100: return no('la1')
    la = dict(kind='laser', p=rd(p), aim=round(math.degrees(math.atan2(T[k, 1] - p[1], T[k, 0] - p[0])), 2), reach=round(d + U(50, 140), 1), period=240, phase=0.0, strong=True)
    l['turret'].append(la); hit = go(l, [np.arange(PER)] + [np.full(PER, v) for v in S[1:]], S[1] + 10)['res'] == 15
    if not .2 <= hit.mean() <= .5: return no('la2')
    cc, n = runs(~hit)
    if n < 14: return no('la3')
    S[0] = int(cc); c['hl'] = hit; return c
def st_bu(r, c):  # 확산 봉인탄: 기본(늦게 밈) 길이 원 앞 100~160px일 때 터짐 — 일찍 밀면 원 안에서 잠겨 밀기 1이 지워짐
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); a1 = S[1]; L = S[0]
    for _ in range(12):
        tb = int(U(max(8, a1 - 40), a1 - 6)); dd = np.hypot(*(T[:, :2] - T[tb, :2]).T); ka = [k for k in range(tb + 1, len(T) - 2) if 100 <= dd[k] <= 165]
        if not ka: no('bu0'); continue
        cc = T[ka[0] + int(U(0, min(len(ka), 15))), :2] + U(-25, 25)*u(hd(T, tb) + 90); d = U(170, 300); p = cc + d*u(hd(T, tb) + r.choice([-1, 1])*U(50, 140))
        if not inb(p, 25) or dist(p, l['ship']) < 120 or dist(p, l['turret'][LS]['p']) < 90: no('bu1'); continue
        tu = dict(kind='shell', p=rd(p), aim=round(math.degrees(math.atan2(cc[1] - p[1], cc[0] - p[0])), 2), reach=round(float(np.hypot(*(cc - p))), 1), period=240, phase=0.0, strong=True)
        h = G7.hit_h(tu['reach'])
        if 240 < h + F.M.BURST_F: no('bu2'); continue
        tu['phase'] = round(((h - (L + tb)) % 240)/60, 4); l2 = copy.deepcopy(l); l2['turret'].append(tu)
        q2 = go(l2, [[x] for x in S])
        if q2['seal_n'][0] or not alive(q2, a1 + 120): no('bu3'); continue
        E = [S[0], max(0, tb - 25), S[2], S[3] + S[1] - max(0, tb - 25), S[4]]  # 일찍 밀기
        qe = go(l2, [[x] for x in E])
        if not qe['seal_n'][0]: no('bu4'); continue
        c['l'] = l2; c['tb'] = tb; c['bc'] = cc; return c
    return None
def st_wb(r, c):  # 강화 설치탄 → 태양풍 띠: 밀기 1 뒤 길 위, 켜짐 240/480 — 기본 L에서 켜짐
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); b1 = c['kL'] if LW else S[1] + S[2]; ks = [k for k in range(b1 + 5, min(len(T) - 2, b1 + 90)) if inb(T[k], 110)]
    if not ks: return no('wb0')
    k = int(r.choice(ks)); h = hd(T, k); sz = (int(U(150, 240)), int(U(90, 150))); ang = (h + (180 + r.choice([-1, 1])*U(25, 70) if os.environ.get('HW') or LW else r.choice([-1, 1])*U(55, 115))) % 360
    ang = ang - 360 if ang > 180 else ang; cc = T[k, :2] + U(-20, 20)*u(h)
    if dist(cc, c['bc']) < 150: return no('wbb')
    tu = G7.dep_turret(r, cc, dict(kind='wind', size=list(sz), ang=round(ang, 2), acc=120.0)); tu['strong'] = True
    if not inb(tu['p'], 25) or dist(tu['p'], l['ship']) < 110 or min(dist(tu['p'], t['p']) for t in l['turret']) < 80: return no('wb1')
    ii = G7.wb_in(T, G7.dep_c(tu), sz, ang)
    if len(ii) < 8: return no('wb2')
    G7.set_on(tu, S[0], max(0, int(ii[0]) - int(U(15, 200)))); l['turret'].append(tu); q, T2 = xy(l, S)
    if not alive(q, k + 120): return no('wb3')
    if not moved(l, g.rm(l, ('turret', WD)), S, k + 110, 30): return no('wb4')
    if LW and vk(l, S, int(ii[-1]) + 5) > VG - 20: return no('wbv')  # 밀기 2 없이 띠를 지나면 느려짐
    c['kw'] = int(ii[-1]); c['kw0'] = int(ii[0]); return c
def st_p2(r, c):  # 밀기 2: 띠 뒤 gap, 남은 탱크 일부
    U = r.uniform; l, S = c['l'], c['S']; t = tk(l); rest = t - S[2]
    if rest < 8: return no('p20')
    S[3] = max(5, (c['kw0'] + int(U(-25, 15)) if LW else max(c['kw'], c.get('kL', 0) + 10)) - S[1] - S[2] + (0 if LW else int(U(5, 60)))); S[4] = int(U(.6, 1.0)*rest); a2 = S[1] + S[2] + S[3]; q, T = xy(l, S)
    if not alive(q, a2 + S[4] + 80): return no('p21')
    T0 = xy(l, S[:4] + [0])[1]; k = min(len(T), len(T0), a2 + S[4] + 120) - 1
    if np.hypot(*(T[k, :2] - T0[k, :2])) < 50: return no('p22')
    tn = abs((hd(T, a2) - hd(T, S[1]) + 180) % 360 - 180)
    if tn < float(os.environ.get('TURN', 0)): return no('p2t')
    c['a2'] = a2; return c
def st_L(r, c):  # 행성 L + 역중력건(강화, 240 중 180 뒤집힘): 원본 L이면 끌려 떨어짐, 뒤집힌 동안 밀어 줌
    U = r.uniform; l, S, a2 = c['l'], c['S'], c.get('a2', 0); q, T = xy(l, S); e2 = a2 + S[4]
    if OL: e2 = c['kw']
    if LW: e2 = S[1] + S[2]
    ks = [k for k in range(e2 + 10, min(len(T) - 2, e2 + 150)) if inb(T[k], 130) and T[k, 0] > 450]
    if not ks: return no('L0')
    for _ in range(8):
        k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(95, 170))
        if not inb(p, 80) or dist(p, l['ship']) < 250 or dist(p, c['bc']) < 160 or min(dist(p, t['p']) for t in l['turret']) < 120: no('L1'); continue
        l2 = copy.deepcopy(l); l2['planets'] = [dict(p=rd(p), cls=2)]
        if alive(go(l2, [[x] for x in S]), k + 120): no('L2'); continue
        for _ in range(20):
            d = U(150, 240); gp = V_(p) + d*u(U(0, 360))
            if inb(gp, 30) and np.hypot(*(T[:k + 40, :2] - gp).T).min() > 90 and min(dist(gp, t['p']) for t in l['turret']) > 80: break
        else: no('gun0'); continue
        gn = dict(kind='gun', p=rd(gp), aim=round(math.degrees(math.atan2(p[1] - gp[1], p[0] - gp[0])), 2), reach=round(d - 66, 1), period=240, phase=0.0, target=LP, up=False, strong=True)
        l2['turret'].append(gn); live = np.array([alive(go(l2, [[x] for x in S]), k + 100) for gn['phase'] in [round(4*i/60, 4) for i in range(60)]])
        if not .15 <= live.mean() <= .8: no('gun1'); continue
        cc, n = runs(live)
        if n < 5: no('gun2'); continue
        gn['phase'] = round(4*cc/60, 4); q2 = go(l2, [[x] for x in S])
        if not alive(q2, k + 100): no('gun3'); continue
        if LW and any(alive(go(l2, [[x] for x in (S[0], S[1], 0, 600, 0)]), k + 100) for l2['turret'][LS]['phase'] in [l2['turret'][LS]['phase']]): no('Lp1'); continue  # 밀기 1 없이 L을 지나면 안 됨
        c['l'] = l2; c['kL'] = k; return c
    return None
def st_G(r, c):  # 웜홀 입구 = 임시 Goal: L 뒤 길 위, 도착 속력 >= VG, 밀기 하나 빼면 안 옴
    l, S = c['l'], c['S']; q, T = xy(l, S); kL = (max(c['kL'], c['kw']) if B1 else max(c['kL'], c['kw'], c['a2'] + S[4])) if OL or LW else c['kL']; e = len(T) if q['res'][0] == 0 else int(q['fr'][0])
    js = [j for j in range(kL + 20, min(e - 2, kL + 180), 2) if inb(T[j], 70) and T[j, 0] > 800 and np.hypot(*T[j, 2:]) >= VG and dist(T[j], l['planets'][LP]['p']) > 150]
    if not js: return no('G0')
    d_ = np.arange(-9, 10, 3); P = V_([(S[0] + a, S[1] + b, S[2], S[3] - b + gg, S[4]) for a in d_ for b in d_ for gg in np.arange(-12, 13, 4)]).T; P[0] %= PER
    def mind(l_, P):
        qq = go(l_, list(P), trace=True); x = V_([t_[0] for t_ in qq['tr']]); y = V_([t_[1] for t_ in qq['tr']]); fr = np.arange(len(x))[:, None]; x = np.where(fr < np.where(qq['res'] > 0, qq['fr'], 9999)[None], x, 1e9)
        return V_([(np.hypot(x - T[j, 0], y - T[j, 1]).min(0) < 26).mean() for j in js])
    P0 = P.copy(); P0[4] = 0; P1 = P.copy(); P1[2] = 0; Pi = P.copy(); Pi[2] = 0; Pi[4] = 0; Pi[0] = (np.arange(Pi.shape[1])*3) % PER
    g0 = mind(l, P); bad = np.max(([] if LW or B1 else [mind(l, P0)]) + [mind(l, P1), mind(l, Pi), mind(g.off(l, ('turret', GN)), P)], 0); v = g0 - 3*bad; o = np.argsort(-v)
    if g0[o[0]] < .05: return no('Gw0')
    if bad[o[0]] > .08: return no('Gwb' + str(int(np.argmax([mind(l, P0)[o[0]], mind(l, P1)[o[0]], mind(l, Pi)[o[0]], mind(g.off(l, ('turret', GN)), P)[o[0]]]))))
    for j in [js[i] for i in o[:4] if bad[i] <= .08]:
        l['G'] = rd(T[j, :2])
        if go(l, [[x] for x in S])['res'][0] != 1: no('G1'); continue
        S1 = list(S); S1[2] = 0; S1[3] += S[2]; S2 = list(S); S2[4] = 0
        if wv(l, S1): no('Gp1'); continue
        if not B1 and wv(l, S2): no('Gp2'); continue
        if (LW or B1) and not wv(l, S): no('Gv'); continue
        if go(g.off(l, ('turret', GN)), [[x] for x in S])['res'][0] == 1: no('Ggn'); continue
        if not B1 and one(l, S) > float(os.environ.get('ONE', .2)): no('Gone'); continue
        if LW or B1:  # 넓은 표본(작게): 밀기 하나 빼기·방치 승리
            X = X_(l, 150); w = Wn(l, X)[0]; n = max(1, int(w.sum()))
            if Wn(l, [np.arange(PER)] + [np.zeros(1, int)]*4)[0].any(): no('Gidl'); continue
            if Wn(l, g.z(X, 2))[0].sum()/n > .15: no('Gnp1'); continue
            if not B1 and Wn(l, g.z(X, 4))[0].sum()/n > .15: no('Gnp2'); continue
        return c
    return None
def one(l, S, m=240, seed=4):  # 밀기 하나(아무 때·아무 길이)로 이기는 수 ÷ 밀기 둘(기본 근처)로 이기는 수
    rr = np.random.default_rng(seed); T = tk(l); Ls = (S[0] + np.arange(-30, 31, 6)) % PER
    def nw(X):
        P = g.fl_(X); w = go(l, P)['res'] == 1
        if LW: w &= spd(l, P, w) >= VG
        return w.sum()
    w1 = nw([Ls, rr.integers(0, 220, m), rr.integers(1, T + 1, m), np.zeros(m, int), np.zeros(m, int)])
    w2 = nw([Ls, rr.integers(max(0, S[1] - 30), S[1] + 30, m), rr.integers(1, T + 1, m), rr.integers(max(0, S[3] - 40), S[3] + 40, m), rr.integers(1, T + 1, m)])
    return w1/max(1, w2)
B1 = os.environ.get('ORD') == 'B'  # 넷째 바퀴 (B) INBOX 03:35: 밀기 하나 판 — 링 = 밀기 1 시작 자리(확산 뒤), 승리 = Goal + 도착 >= VG
OL = os.environ.get('ORD') == 'L' or B1  # 셋째 바퀴 (가): 행성 L을 밀기 2 앞으로
LW = os.environ.get('ORD') == 'LW'  # 셋째 바퀴 (다): L → 맞바람 띠 → 띠 안 밀기 2, vmax ≈ VG라 밀기 1로 속력을 쌓아 둘 수 없음, 승리 = Goal + 도착 속력 >= VG
def vk(l, S, k):  # 기본 길 k 프레임 속력
    T = xy(l, S)[1]; k = min(k, len(T) - 1); return float(np.hypot(*T[k, 2:]))
def wv(l, S):  # 한 입력: Goal + 도착 속력 >= VG
    q, T = xy(l, S); return q['res'][0] == 1 and float(np.hypot(*T[-1, 2:])) >= VG - (0 if LW or B1 else 1e9)
def spd(l, P, w):  # 이긴 입력만 trace로 다시 → Goal 도착 속력
    i = np.where(w)[0]; v = np.zeros(len(w))
    for c0 in range(0, len(i), 4000):
        j = i[c0:c0 + 4000]; q = go(l, [np.asarray(p)[j] for p in P], trace=True); x = np.array([t[2] for t in q['tr']]); y = np.array([t[3] for t in q['tr']])
        f = np.clip(q['fr'], 1, len(x)) - 1; n = np.arange(len(j)); v[j] = np.hypot(x[f, n], y[f, n])
    return v
STG = [(st_la, 6), (st_bu, 4), (st_wb, 8), (st_L, 6), (st_G, 3)] if B1 else [(st_la, 6), (st_bu, 4)] + ([(st_L, 6), (st_wb, 8), (st_p2, 4)] if LW else [(st_wb, 8)] + ([(st_L, 6), (st_p2, 4)] if OL else [(st_p2, 4), (st_L, 6)])) + [(st_G, 3)]
DL = TDL = 1e18
FULL = bool(os.environ.get('FULL')); FR = json.load(open('t152j_fin_c.json'))[0] if FULL else None
def gen(r, c=None, i=0):
    global TDL
    if c is None: c = st0(r, None); TDL = time.time() + 30
    if i == len(STG): return c['l'], c['S']
    f, n = STG[i]
    for _ in range(n):
        if time.time() > min(DL, TDL): return None
        x = f(r, copy.deepcopy(c))
        if x:
            y = gen(r, x, i + 1)
            if y: return y
def X_(l, m=int(os.environ.get("XM", 700)), seed=11):
    rr = np.random.default_rng(seed); T = tk(l); I = lambda a, b: rr.integers(a, b, m); return [np.arange(0, PER, 4), I(0, 150), I(1, T + 1), np.full(m, 600), np.zeros(m, int)] if B1 else [np.arange(0, PER, 4), I(0, 150), I(1, T + 1), I(0, 300), I(1, T + 1)]
def Wn(l, X):
    if FULL and 'worm' not in l:  # 넷째 바퀴: 전체 배치(퍼즐 + 웜홀 + 피날레)로 잼, 속력 거름 없음(피날레가 가름)
        import t152j_lay as Y; P = g.fl_(X); q = Y.go(Y.full(l, FR), P, 1500); return (q['res'] == 1).reshape(len(X[0]), -1), q
    P = g.fl_(X); q = go(l, P); w = q['res'] == 1
    if LW or B1: w &= spd(l, P, w) >= VG
    return w.reshape(len(X[0]), -1), q
def orig(l, j): l = copy.deepcopy(l); l['turret'][j].pop('strong', None); return l
def ch(l2, X, w, n): v = Wn(l2, X)[0]; return float(((w & ~v).sum() + (v & ~w).sum())/n), float(v.any(1).mean())
def vG(l, S): q, T = xy(l, S); return float(np.hypot(*T[-1, 2:]))
def ev(l, full_=False):
    X = X_(l); w, q = Wn(l, X); n = int(w.sum())
    if n < 10: return -1, dict(n=n)
    Lw = float(w.any(1).mean()); kk = X[2] <= tk(l) - 4
    np1 = float(Wn(l, g.z(X, 2))[0].sum()/n); np2 = 0. if B1 else float((Wn(l, g.z(X, 4))[0] & kk[None]).sum()/max(1, (w & kk[None]).sum()))
    la, laL = ch(g.off(l, ('turret', LS)), X, w, n); bu, buL = ch(g.off(l, ('turret', BU)), X, w, n); og, _ = ch(orig(l, BU), X, w, n); ow, _ = ch(orig(l, WD), X, w, n)
    gn, _ = ch(g.off(l, ('turret', GN)), X, w, n); wd, _ = ch(g.rm(l, ('turret', WD)), X, w, n)
    E = math.exp; s = E(-8*max(0, .15 - Lw)/.15)*E(-float(os.environ.get('LWK', 10))*max(0, Lw - float(os.environ.get('LWH', .27))))*E(-4*max(0, np1 - .03))*E(-float(os.environ.get("NP2W", 6))*max(0, np2 - .03)) \
        *E(-3*max(0, .3 - og))*E(-3*max(0, .3 - ow))*E(-3*max(0, .3 - la))*E(-3*max(0, .3 - gn))*E(-2*max(0, .3 - wd))*E(-2*max(0, 1.2 - max(laL, buL)/Lw))*min(1, n/150)**.3
    idl = g.idle(l, 3); s *= E(-.5*idl)
    V = g.wins(X, w); V = V[np.random.default_rng(5).permutation(len(V))[:30]]; B = [g.bands(l, v.tolist()) for v in V]; bb = max((min(b[:3] if B1 else b), b) for b in B)
    s *= .1 + .9*min(1, max(0, (bb[0] - 2)/6))**1.5; sol = V[B.index(bb[1])].tolist(); v_ = vG(l, sol); s *= .2 + .8*min(1, max(0, (v_ - VG + 20)/20))
    return s, dict(bd=bb[1], sol=sol, vG=round(v_), idl=idl, n=n, Lw=round(Lw, 3), np1=round(np1, 2), np2=round(np2, 2), la=round(la, 2), laL=round(laL/Lw, 2), bu=round(bu, 2), buL=round(buL/Lw, 2),
                   og=round(og, 2), ow=round(ow, 2), gn=round(gn, 2), wd=round(wd, 2))
def ok(l):
    P = [q['p'] for q in l['planets']]; T = [t['p'] for t in l['turret']]; G = l.get('G')
    return all(inb(p, 80) for p in P) and all(inb(t, 25) for t in T) and all(dist(T[i], T[j]) > 70 for i in range(len(T)) for j in range(i)) \
        and all(dist(t, p) > 110 for t in T for p in P) and all(dist(t, l['ship']) > 90 for t in T) and .3 <= l['fuel'] <= .75 and 370 <= l['vmax'] <= 480 \
        and (G is None or (inb(G, 60) and all(dist(G, p) > 140 for p in P) and all(dist(G, t) > 70 for t in T) and G[0] > 800))
def mut(l, r, sc):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 11))
        if k == 0: q = l['planets'][LP]; q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2))
        elif k < 5:
            q = l['turret'][k - 1]; q['phase'] = round((q['phase'] + N(0, .1*sc)) % (q['period']/60), 4)
            if r.random() < .5: q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2))
            if q['kind'] == 'gun':
                P = l['planets'][LP]['p']; d = dist(q['p'], P); q['aim'] = round(math.degrees(math.atan2(P[1] - q['p'][1], P[0] - q['p'][0])), 2); q['reach'] = round(d - 66, 1)
            else:
                q['aim'] = round(q['aim'] + N(0, 2*sc), 2)
                if q['kind'] != 'laser' and r.random() < .3: q['reach'] = round(float(q['reach'] + N(0, 8*sc)), 1)
        elif k == 5:
            d = l['turret'][WD]['dep']; d['ang'] = round(d['ang'] + N(0, 5*sc), 2); d['size'] = [int(np.clip(d['size'][0] + N(0, 10*sc), 120, 260)), int(np.clip(d['size'][1] + N(0, 8*sc), 80, 160))]
        elif k == 6: l['vmax'] = float(round(l['vmax'] + N(0, 10*sc))); l['fuel'] = round(float(l['fuel'] + N(0, .03*sc)), 2)
        elif k == 7: l['v0'] = rd(V_(l['v0']) + N(0, 4*sc, 2))
        else: l['G'] = rd(V_(l['G']) + N(0, 12*sc, 2))
    return l
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); DL = t0 + secs; C = []; ng = 0
    if md == 'gen':
        while time.time() < DL:
            ng += 1; x = gen(r)
            if not x: continue
            l, S = x; s, m = ev(l); C.append((dict(m, s=s), l, S)); print(len(C), round(s, 4), m, S, round(time.time() - t0), flush=True)
        C.sort(key=lambda o: -o[0]['s']); json.dump(C[:8], open(f't152j_p_{seed}.json', 'w')); print('gen', ng, 'built', len(C), dict(FAIL), round(time.time() - t0))
    else:
        pool = [(o, l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))][:int(os.environ.get('TOPK', 6))]; pool = [(ev(l)[0], l, S) for o, l, S in pool]; it = 0
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); s, l, S = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2])); it += 1
            if not ok(l2): continue
            s2, m = ev(l2)
            if s2 > s: pool[i] = (s2, l2, m['sol']); print(round(time.time() - t0), i, round(s2, 4), m, flush=True)
        pool.sort(key=lambda x: -x[0]); json.dump([(dict(s=s), l, S) for s, l, S in pool], open(f't152j_o{seed}.json', 'w')); print('it', it, [round(p[0], 4) for p in pool])
