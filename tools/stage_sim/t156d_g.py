# T156d Stage 144 본 맵 생성기(강화 테서랙트): 밀리초 펄서 박자 출발 → 밀기(링 안 시작 = 본 맵 1, 블루 빔 앞 길이 = 본 맵 2) →
#  [본 맵 1] 붉은 주황 블랙홀(연료 tf) / [본 맵 2] ▲ 캐링턴(답, 강화 geo, 본 맵 2만)이 휘는 쪽 → 강화 설치탄 자기꼬리 영역 → 자기꼬리 행성 → 용암 → 행성 S → Goal.
# planets = [자기꼬리 행성(mag strong), 강화 블루, 용암(fire strong), 행성 S]. turret = [강화 설치탄(dep mag)]. pulsar = [밀리초]. GE_ = 답 캐링턴. ring = 아인슈타인 링(보기).
# mode 0 = 답 없음, 1 = 본 맵 1(블랙홀, 연료 tf), 2 = 답. S = [L, a1, N1, 0, 0] (밀기 하나).
# python t156d_g.py gen|opt <seed> <secs> [in.json ...] → t156d_p_<seed>.json   env: TOP
import sys, json, time, math, copy, os, numpy as np, t156d_fast as F
W, H = 1600, 756; MF = 900; FAIL = {}; PER = F.PER; V_ = np.array; M = F.M; MP, BL, LV, PS = 0, 1, 2, 3; DP = 0
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=60): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def tk(l, mode=2): return int(round((l['tf'] if mode == 1 else l['fuel'])*60))
def full(l, mode=2):
    l = dict(l); O = l.pop('O_', None); l.pop('S1', None); tf = l.pop('tf', None); ge = l.pop('GE_', None); l.pop('ring', None)
    l['geo'] = [ge] if (mode == 2 and ge) else []
    if mode == 1 and O is not None: l['tess'] = dict(hole=[tuple(O)], room=None, points=[]); l['fuel'] = tf
    return l
def go(l, X, mode=2, maxf=MF, **kw): return F.run(full(l, mode), *X, maxf=maxf, **kw)
def xy(l, S, mode=2, maxf=MF): q = go(l, [[s] for s in S], mode, maxf, trace=True); return q, V_([(a[0][0], a[1][0], a[2][0], a[3][0]) for a in q['tr']])
def side(T, k, off): h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*V_([-math.sin(h), math.cos(h)]), math.degrees(h)
def alive(q, upto=None): return q['res'][0] in (0, 1, 17) or (upto is not None and q['fr'][0] > upto)
def hit_h(reach):
    a = 0
    while M.TU_BODY + M.SHELL_SPEED*a/60 <= reach: a += 1
    return M.SHELL_WARN + a
def dep_c(t): return V_(t['p']) + t['reach']*u(t['aim'])
def sweepL(l, S, mode=2, step=4, maxf=MF):
    Ls = np.arange(0, PER, step); return go(l, [Ls] + [np.full(len(Ls), s) for s in S[1:]], mode, maxf)
def stay(q, T, upto, m=90):  # 살아서 맵 안(여유 m)에 upto 프레임까지
    e = len(T) if q['res'][0] == 0 else int(q['fr'][0]); return e > upto and all(inb(T[k], m) for k in range(min(upto, len(T))))
def ptsep(T, T2, j): j = min(j, len(T) - 1, len(T2) - 1); return float(np.hypot(*(T[j, :2] - T2[j, :2])))
def st0(r):
    U = r.uniform
    l = dict(ship=rd((U(80, 130), U(200, 560))), v0=rd(U(170, 250)*u(U(-25, 25))), wb=(0, 0, W, H), fuel=round(U(.45, .8), 2), margin=160., vmax=float(round(U(float(os.environ.get('VLO', 320)), float(os.environ.get('VHI', 440))))),
             planets=[], turret=[], pulsar=[], storm=[], refl=[]); l['tf'] = round(min(1.3, l['fuel'] + U(.15, .4)), 2)
    return l, [0, int(U(0, 30)), int(U(.5, .85)*tk(l)), 0, 0]
def st_ge(r, l, S):  # 답 캐링턴(본 맵 2만): 밀기 끝 뒤 길 위 — 뒤집히는 때에 따라 휘는 쪽이 바뀜
    U = r.uniform; q, T = xy(l, S, 0); e = S[1] + S[2]; ks = [k for k in range(max(10, e - 5), min(len(T) - 2, e + 60)) if inb(T[k], 140)]
    if not ks: return no('ge0')
    for _ in range(6):
        k = int(r.choice(ks)); p, _ = side(T, k, U(-30, 30)); R = round(U(70, 115), 1)
        if dist(p, l['ship']) < R + 80 or any(dist(p, q_['p']) < M.PLANET[q_['cls']][0] + R + 30 for q_ in l['planets']) or dist(p, l['pulsar'][0]['p']) < R + 40: no('ge1'); continue
        l['GE_'] = dict(p=rd(p), r=R, flip=float(r.choice([2.0, 4.0])), phase=round(U(0, 4), 2), strong=True); q2, T2 = xy(l, S)
        if not stay(q2, T2, k + 160): no('ge2'); continue
        if ptsep(T, T2, k + 90) < 40: no('ge3'); continue
        q3 = sweepL(l, S, 2, 8, k + 160); a3 = np.isin(q3['res'], (0, 1, 17)).mean()
        if not (.2 <= a3 <= .85): no('ge4'); continue
        return k
    l.pop('GE_', None); return no('ge5')
def st_dp(r, l, S, kg):  # 강화 설치탄 → 자기꼬리 영역: 캐링턴 뒤 길 위, 켜진 동안 지나야 꺾임
    q, T = xy(l, S); ks = [k for k in range(kg + 30, min(len(T) - 2, kg + 120)) if inb(T[k], 100)]
    if not ks: return no('dp0')
    gp = l['GE_']['p']; gr = l['GE_']['r']
    for _ in range(6):
        k = int(r.choice(ks)); cc = T[k, :2] + r.uniform(-30, 30)*u(r.uniform(0, 360)); d = r.uniform(140, 260); a_ = r.uniform(0, 360); p = cc + d*u(a_)
        if not inb(p, 30) or dist(p, l['ship']) < 150 or dist(p, gp) < gr + 60 or dist(cc, gp) < gr + 90: no('dp1'); continue
        hd = math.degrees(math.atan2(T[k, 3], T[k, 2]))
        dep = dict(kind='mag', r=int(r.uniform(40, 70)), tail=round(hd + r.uniform(-60, 60), 1), spin=int(r.choice([-1, 1])))
        tu = dict(kind='deploy', p=rd(p), aim=round(a_ + 180, 2), reach=round(d, 1), period=PER, phase=0.0, dep=dep, strong=True); l2 = copy.deepcopy(l); l2['turret'] = [tu]
        t0 = S[0] + k - int(r.uniform(20, 120)); tu['phase'] = round(((hit_h(tu['reach']) - t0) % PER)/60, 4); q2, T2 = xy(l2, S)
        if not stay(q2, T2, k + 140): no('dp2'); continue
        if ptsep(T, T2, k + 90) < 40: no('dp3'); continue
        l['turret'] = [tu]; return k
    return no('dp4')
def st_mp(r, l, S, kd):  # 자기꼬리 행성: 설치 영역 뒤 길 곁
    q, T = xy(l, S); ks = [k for k in range(kd + 10, min(len(T) - 2, kd + 90)) if inb(T[k], 140)]
    if not ks: return no('mp0')
    for _ in range(8):
        k = int(r.choice(ks)); cls = int(r.integers(0, 3)); R = M.PLANET[cls][0]; p, h = side(T, k, r.choice([-1, 1])*r.uniform(R + 60, R + 170))
        if not inb(p, R + 40) or any(dist(p, q_['p']) < M.PLANET[q_['cls']][0] + R + 90 for q_ in l['planets']) or dist(p, l['ship']) < 260 or dist(p, l['GE_']['p']) < l['GE_']['r'] + R + 40 or dist(p, dep_c(l['turret'][DP])) < R + 100 or dist(p, l['turret'][DP]['p']) < R + 50: no('mp1'); continue
        l['planets'].insert(MP, dict(p=rd(p), cls=cls, ab='mag', strong=True, spin=int(r.choice([-1, 1])), tail=round(h + r.uniform(-90, 90), 1)))
        q2, T2 = xy(l, S)
        if not stay(q2, T2, k + 160): l['planets'].pop(MP); no('mp2'); continue
        if ptsep(T, T2, k + 100) < 50: l['planets'].pop(MP); no('mp3'); continue
        return k
    return no('mp4')
def st_bl(r, l, S):  # 강화 블루: 밀기 곁 — 빔이 길을 가로질러 밀기 길이에 따라 받는 가속이 바뀜
    q, T = xy(l, S); a, e = S[1], S[1] + S[2]; ks = [k for k in range(max(5, a), min(len(T) - 2, e + 25)) if inb(T[k], 110)]
    if not ks: return no('bl0')
    for _ in range(8):
        k = int(r.choice(ks)); cls = int(r.integers(0, 2)); R, gr = M.PLANET[cls][:2]; reach = gr*M.BLUE_STRONG_REACH; p, _ = side(T, k, r.choice([-1, 1])*r.uniform(R + 50, reach - 40))
        if not inb(p, R + 30) or dist(p, l['ship']) < 160 or any(dist(p, q_['p']) < 200 for q_ in l['planets']): no('bl1'); continue
        dr = math.degrees(math.atan2(T[k, 1] - p[1], T[k, 0] - p[0])) + r.uniform(-25, 25)
        l['planets'] = [dict(p=rd(p), cls=cls, ab='blue', dir=round(dr, 1), strong=True)]; q2, T2 = xy(l, S)
        S2 = list(S); S2[2] = max(1, S[2]//2); T3 = xy(l, S2)[1]
        if not stay(q2, T2, e + 100) or ptsep(T2, T3, e + 100) < 60 or ptsep(T, T2, e + 100) < 40: l['planets'] = []; no('bl2'); continue
        return True
    return no('bl3')
def st_pu(r, l, S):  # 밀리초 펄서: 출발 길 곁 — 켜진 박자에 따라 길이 바뀜(본 맵 1 판단 ①)
    q, T = xy(l, S, 1); ks = [k for k in range(10, min(len(T) - 2, 80)) if inb(T[k], 100)]
    if not ks: return no('pu0')
    for _ in range(6):
        k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*r.uniform(110, 230))
        if not inb(p, 40) or dist(p, l['ship']) < 110 or any(dist(p, q_['p']) < M.PLANET[q_['cls']][0] + 80 for q_ in l['planets']): no('pu1'); continue
        PO = float(os.environ.get('PUON', 2.0)); l['pulsar'] = [dict(p=rd(p), on=PO, off=PO, phase=round(r.uniform(0, 2*PO), 2), strong=True)]  # 둘째 바퀴: 1.0(강화 30f)은 본 맵 1 L 바늘 → 2.0(강화 60f)
        q1 = sweepL(l, S, 1, 4, S[1] + S[2] + 120); a1 = np.isin(q1['res'], (0, 1, 17)).mean()
        if not (.25 <= a1 <= .85) or not stay(*xy(l, S), S[1] + S[2] + 60): l['pulsar'] = []; no('pu2'); continue
        return True
    return no('pu3')
def st_O(r, l, S):  # 본 맵 1: 밀기를 다른 길이로(연료 tf) 블랙홀에, 방치 길은 안 닿게
    t1 = tk(l, 1)
    for _ in range(4):
        S1 = [S[0], max(0, S[1] + int(r.uniform(-15, 25))), int(r.uniform(.4, 1)*t1), 0, 0]; q1, T1 = xy(l, S1, 1)
        if not alive(q1, S1[1] + S1[2] + 60): no('O0'); continue
        ks = [j for j in range(S1[1] + S1[2] + 15, min(len(T1) - 2, S1[1] + S1[2] + 220)) if inb(T1[j], 100)]
        if not ks: no('O1'); continue
        for j in r.permutation(ks)[:12]:
            if any(dist(T1[j], q_['p']) < M.PLANET[q_['cls']][0] + 70 for q_ in l['planets']) or dist(T1[j], l['GE_']['p']) < l['GE_']['r'] + 40: no('Op'); continue
            l['O_'] = rd(T1[j, :2])
            if go(l, [[s] for s in S1], 1)['res'][0] == 17 and idle(l, 1, 6) == 0:
                Lc = float((grid(l, 1, Ls=np.arange(0, PER, 16), A=np.arange(0, 151, 15), st=6)[3] == 17).any(1).mean())
                if Lc > float(os.environ.get('LCG', .45)): no('Olc'); continue
                l['S1'] = S1; return True
        l.pop('O_', None)
    return no('O2')
def st_pl(r, l, S, k0, cls, ab=None, tag='pl'):  # 용암(fire strong)·행성 S: 앞 기믹 뒤 길 곁, 길을 꺾음
    q, T = xy(l, S); ks = [k for k in range(k0 + 25, min(len(T) - 2, k0 + 220)) if inb(T[k], 110)]
    if not ks: return no(tag + '0')
    for _ in range(8):
        k = int(r.choice(ks)); R = M.PLANET[cls][0]; hz = (R + M.HEAT_MARGIN)*M.STRONG_ZONE if ab == 'fire' else R + 40; p, _ = side(T, k, r.choice([-1, 1])*r.uniform(hz - 15, hz + 70))
        if not inb(p, R + 30) or any(dist(p, q_['p']) < M.PLANET[q_['cls']][0] + R + 90 for q_ in l['planets']) or dist(p, l['O_']) < 180 or dist(p, l['GE_']['p']) < l['GE_']['r'] + R + 30 \
                or dist(p, l['turret'][DP]['p']) < R + 50 or dist(p, dep_c(l['turret'][DP])) < R + 90 or dist(p, l['pulsar'][0]['p']) < R + 80: no(tag + '1'); continue
        pl = dict(p=rd(p), cls=cls); pl.update(dict(ab=ab, strong=True) if ab else {}); l['planets'].append(pl); q2, T2 = xy(l, S)
        if not alive(q2, k + 90) or go(l, [[s] for s in l['S1']], 1)['res'][0] != 17: l['planets'].pop(); no(tag + '2'); continue
        if ptsep(T, T2, k + 90) < 25: l['planets'].pop(); no(tag + '3'); continue
        return k
    return no(tag + '4')
def st_kill(r, l, S, k0, cls, ab, bad, tag):  # 용암·행성 S를 나쁜 길(답 없음/원본 캐링턴) 위에 — 답 길에서는 떨어짐
    q2, T2 = xy(l, S); e2 = len(T2) if q2['res'][0] == 0 else int(q2['fr'][0]); qb, Tb = xy(*bad); eb = len(Tb) if qb['res'][0] == 0 else int(qb['fr'][0])
    if not alive(qb, k0 + 60): return st_pl(r, l, S, k0, cls, ab, tag)  # 이미 죽음 → 답 길 곁에(꺾기)
    R_ = M.PLANET[cls][0]; ks = [k for k in range(k0, min(eb - 1, k0 + 260)) if inb(Tb[k], R_ + 40) and np.hypot(*(T2[:e2, :2] - Tb[k, :2]).T).min() > R_ + 60]
    if not ks: return no(tag + '0')
    for _ in range(8):
        k = int(r.choice(ks)); p = Tb[k, :2] + r.uniform(0, .5*R_)*u(r.uniform(0, 360))
        if any(dist(p, q_['p']) < M.PLANET[q_['cls']][0] + R_ + 90 for q_ in l['planets']) or dist(p, l['O_']) < 160 or dist(p, l['GE_']['p']) < l['GE_']['r'] + R_ + 30 \
                or dist(p, l['turret'][DP]['p']) < R_ + 50 or dist(p, dep_c(l['turret'][DP])) < R_ + 80 or dist(p, l['pulsar'][0]['p']) < R_ + 70 or dist(p, l['ship']) < 250: no(tag + '1'); continue
        pl = dict(p=rd(p), cls=cls); pl.update(dict(ab=ab, strong=True) if ab else {}); l['planets'].append(pl)
        if not alive(xy(l, S)[0], e2 if q2['res'][0] else k0 + 200) or go(l, [[s] for s in l['S1']], 1)['res'][0] != 17: l['planets'].pop(); no(tag + '2'); continue
        return k
    return no(tag + '4')
def wins_tr(l_, mode, ns=150, seed=1):  # 거친 격자 이긴 입력의 궤적(이긴 프레임까지, 그 뒤 nan)
    Ls, a, n, Rg = grid(l_, mode, Ls=np.arange(0, PER, 12), A=np.arange(0, 151, 10), st=4); X = fl_((Ls, a, n, a*0, a*0)); w = np.where(Rg.ravel() == 1)[0]
    if len(w) == 0: return np.zeros((0, 1, 2))
    w = w[np.random.default_rng(seed).permutation(len(w))[:ns]]; qq = go(l_, [x[w] for x in X], mode, trace=True)
    P = np.stack([np.stack([t_[0], t_[1]], 1) for t_ in qq['tr']], 1).astype(float); fr = qq['fr']
    for i in range(len(w)): P[i, int(fr[i]) + 1:] = np.nan
    return P
def st_block(r, l, S, cls=0):  # 행성 S = 나쁜 모드(답 없음·원본 캐링턴)가 Goal로 오는 길목, 답 길은 비킴
    G = wins_tr(l, 2); B = [b_ for b_ in (wins_tr(l, 0), wins_tr(worig(l), 2)) if len(b_)]
    if not B: return True
    T_ = max(b_.shape[1] for b_ in B); B = np.concatenate([np.pad(b_, ((0, 0), (0, T_ - b_.shape[1]), (0, 0)), constant_values=np.nan) for b_ in B])
    R_ = M.PLANET[cls][0]; C = B[:, ::4].reshape(-1, 2); C = C[~np.isnan(C[:, 0])]; C = C[np.random.default_rng(2).permutation(len(C))[:400]]
    best = None
    for p in C:
        if not inb(p, R_ + 30) or dist(p, l['G']) < R_ + 50 or dist(p, l['ship']) < 250 or any(dist(p, q_['p']) < M.PLANET[q_['cls']][0] + R_ + 70 for q_ in l['planets']) \
                or dist(p, l['O_']) < 160 or dist(p, l['GE_']['p']) < l['GE_']['r'] + R_ + 20 or dist(p, l['turret'][DP]['p']) < R_ + 50 or dist(p, l['pulsar'][0]['p']) < R_ + 60: continue
        kb = float((np.nanmin(np.hypot(B[..., 0] - p[0], B[..., 1] - p[1]), 1) < R_ + 14).mean())
        gk = float((np.nanmin(np.hypot(G[..., 0] - p[0], G[..., 1] - p[1]), 1) < R_ + 45).mean()) if len(G) else 0.
        best = (best or []) + [(kb - 3*gk, p, kb, gk)]
    if not best: return no('bk1')
    best.sort(key=lambda t: -t[0])
    for v, p, kb, gk in best[:5]:
        if kb < .3: break
        l['planets'].append(dict(p=rd(p), cls=cls))
        if go(l, [[s] for s in S])['res'][0] == 1 and go(l, [[s] for s in l['S1']], 1)['res'][0] == 17: return True
        l['planets'].pop(); no('bk2')
    return no('bk1')
def worig(l): l = copy.deepcopy(l); l['GE_'].pop('strong'); return l
def bad_modes(l):  # 답 없음·본 맵 1·캐링턴 원본·설치 원본·설치 없음
    l3 = copy.deepcopy(l); l3['turret'][DP].pop('strong'); l4 = copy.deepcopy(l); l4['turret'] = []
    return [(l, 0), (l, 1), (worig(l), 2), (l3, 2), (l4, 2)]
def st_G(r, l, S, kd):  # Goal: 흔든 입력이 모이고 나쁜 모드는 안 오는 자리
    q, T = xy(l, S); e = len(T) if q['res'][0] == 0 else int(q['fr'][0]); js = [j for j in range(kd + 10, min(e - 2, kd + 220), 3) if inb(T[j], 60)]
    if not js: return no('G0')
    d_ = np.arange(-12, 13, 4); P = V_([(S[0] + a, S[1] + b, S[2] + c, 0, 0) for a in d_ for b in d_ for c in (-4, -2, 0, 2, 4)]).T; P[0] %= PER; P[1:] = np.maximum(P[1:], 0); P[2] = np.maximum(P[2], 1)
    def mind(l_, P, mode):
        qq = go(l_, list(P), mode, trace=True); x = V_([t_[0] for t_ in qq['tr']]); y = V_([t_[1] for t_ in qq['tr']]); fr = np.arange(len(x))[:, None]; x = np.where(fr < np.where(qq['res'] > 0, qq['fr'], 9999)[None], x, 1e9)
        return V_([(np.hypot(x - T[j, 0], y - T[j, 1]).min(0) < 26).mean() for j in js])
    g0 = mind(l, P, 2); bad = np.max([mind(l_, P, m) for l_, m in bad_modes(l)], 0); v = g0 - 3*bad; j = int(np.argmax(v))
    if g0[j] < .05 or bad[j] > .05: return no('Gw')
    l['G'] = rd(T[js[j], :2])
    if any(dist(l['G'], q_['p']) < M.PLANET[q_['cls']][0] + 50 for q_ in l['planets']): l.pop('G'); return no('Gp')
    if go(l, [[s] for s in S])['res'][0] != 1: l.pop('G'); return no('G1')
    return True
def finish(r, l, S, km, tries=None):  # 바탕(st_O까지) → 용암 → Goal → 막는 행성 S → 거친 격자 나쁜 모드 검사
    base = copy.deepcopy(l)
    for _ in range(tries or int(os.environ.get('RTRY', 6))):
        l = copy.deepcopy(base); kl = st_pl(r, l, S, km - 20, int(r.integers(0, 2)), 'fire', 'lv')
        if kl is None: continue
        kp = max(kl, km)
        if not st_G(r, l, S, kp): continue
        if not st_block(r, l, S): continue
        if len(l['planets']) < 4 and st_pl(r, l, S, km - 20, 0, None, 'ps') is None: continue
        if go(l, [[s] for s in S])['res'][0] != 1: no('G2'); continue
        cg = lambda l_, m: int((grid(l_, m, Ls=np.arange(0, PER, 12), A=np.arange(0, 151, 10), st=4)[3] == 1).sum())
        n2 = cg(l, 2); b0 = cg(l, 0); bw = cg(worig(l), 2)
        if n2 < 8 or b0 > float(os.environ.get('CGR', .35))*n2 or bw > float(os.environ.get('CGR', .35))*n2: no('cg'); l.pop('G'); continue
        return l, S
    return None
def gen(r):
    l, S = st0(r)
    if not st_bl(r, l, S) or not any(st_pu(r, l, S) for _ in range(3)): return None
    kg = st_ge(r, l, S)
    if kg is None: return None
    kd = st_dp(r, l, S, kg)
    if kd is None: return None
    km = st_mp(r, l, S, kd)
    if km is None: return None
    if not any(st_O(r, l, S) for _ in range(3)): return None
    return finish(r, l, S, km)
def surv(l, S, mode, upto):  # 넓은 입력(L 8f × 밀기 시작 3 × 길이 3)이 upto 프레임까지 살아 있는 비율
    Ls = np.arange(0, PER, 8); a = np.maximum(0, S[1] + V_([-15, 0, 15])); t = tk(l, mode); n = np.unique(np.clip(V_([S[2]//2, S[2], (S[2] + t)//2]), 1, t))
    X = [x.ravel() for x in np.meshgrid(Ls, a, n, indexing='ij')]; q = go(l, X + [X[0]*0, X[0]*0], mode, upto)
    return float(np.isin(q['res'], (0, 1, 17)).mean())
def idle(l, mode=2, step=4): return int(np.isin(go(l, (np.arange(0, PER, step), 0, 0, 0, 0), mode, 1300)['res'], (1, 17)).sum())
def fl_(X): return [np.repeat(X[0], len(X[1]))] + [np.tile(x, len(X[0])) for x in X[1:]]
def grid(l, mode=2, Ls=None, A=np.arange(0, 151, 5), st=3):
    Ls = np.arange(0, PER, 4) if Ls is None else Ls; a, n = [x.ravel() for x in np.meshgrid(A, np.arange(2, tk(l, mode) + 1, st), indexing='ij')]
    return Ls, a, n, go(l, fl_((Ls, a, n, a*0, a*0)), mode)['res'].reshape(len(Ls), -1)
def orig(l, k): l = copy.deepcopy(l); l[k[0]][k[1]].pop('strong', None); return l
BD = np.arange(-9, 10); KI = [x.ravel() for x in np.meshgrid(range(3), range(19), indexing='ij')]
def bands(l, S, mode=2, code=1):  # L·a1·N1 띠(한 밀기)
    k, i = KI; P = np.tile(V_(S, int), (len(k), 1)); P[np.arange(len(k)), k] += BD[i]; bad = (P[:, 1:3] < 0).any(1) | (P[:, 2] < 1); P[:, 1:] = np.maximum(P[:, 1:], 0); P[:, 0] %= PER
    q = go(l, list(P.T), mode); out = []
    for h in ((q['res'] == code) & ~bad).reshape(3, 19):
        a = b = 9
        while h[9] and a > 0 and h[a-1]: a -= 1
        while h[9] and b < 18 and h[b+1]: b += 1
        out.append(int(b-a+1) if h[9] else 0)
    return out
def ring_pts(l, X, w, ns=300):  # 본 맵 1 코어 입력의 밀기 시작 자리
    w = w[np.random.default_rng(3).permutation(len(w))[:ns]]; qq = go(l, [x[w] for x in X], 1, trace=True)
    return V_([(qq['tr'][int(X[1][i])][0][j], qq['tr'][int(X[1][i])][1][j]) for j, i in enumerate(w)])
def ring_init(l):  # 코어 입력 밀기 시작 무리 가운데에 링(반지름 = 무리 80% 담는 거리, 90..150)
    Ls, a, n, R1 = grid(l, 1); X = fl_((Ls, a, n, a*0, a*0)); w = np.where(R1.ravel() == 17)[0]
    if len(w) < 10: return None
    P = ring_pts(l, X, w); c = np.median(P, 0); rr = float(np.clip(np.percentile(np.hypot(*(P - c).T), 80), 90, 150)); l['ring'] = dict(p=rd(c), r=round(rr, 1)); return l
def ring_in(l, X, w):
    if not l.get('ring') or len(w) == 0: return 0.
    P = ring_pts(l, X, w); return float((np.hypot(*(P - V_(l['ring']['p'])).T) < l['ring']['r']).mean())
def score(l, cur=0.):
    Ls, a, n, R2 = grid(l, 2); w = R2 == 1; m = int(w.sum())
    if m < 10: return dict(s=m*1e-6, n=m)
    Lw = float(w.any(1).mean()); o = dict(n=m, Lw=round(Lw, 3))
    R0 = grid(l, 0)[3]; _, a1_, n1_, R1 = grid(l, 1); g0 = int((R0 == 1).sum()); g1 = int((R1 == 1).sum()); c1 = R1 == 17; Lc = float(c1.any(1).mean()); i2 = idle(l, 2); i1 = idle(l, 1)
    gw = int((grid(worig(l), 2)[3] == 1).sum()); o.update(g0=g0, g1=g1, gw=gw, Lc=round(Lc, 3), i2=i2, i1=i1)
    E = math.exp; s = E(-8*max(0, .15 - Lw)/.15)*E(-20*max(0, Lw - .22))*min(1, m/200)**.3/(1 + g0/3)/(1 + g1/3)/(1 + gw/3)*E(-25*max(0, .12 - Lc))*E(-10*max(0, Lc - .35))/(1 + i2)/(1 + i1)
    if s < cur: return dict(o, s=0)
    ch = {}; m1 = max(1, int(c1.sum()))
    for nm, l2, md in (('pu', orig(l, ('pulsar', 0)), 1), ('dp', orig(l, ('turret', DP)), 2), ('bl', orig(l, ('planets', BL)), 2), ('mp', orig(l, ('planets', MP)), 2), ('lv', orig(l, ('planets', LV)), 2)):
        if md == 1: w2 = grid(l2, 1)[3] == 17; lost = float((c1 & ~w2).sum()/m1); new = float((w2 & ~c1).sum()/m1)
        else: w2 = grid(l2, 2)[3] == 1; lost = float((w & ~w2).sum()/m); new = float((w2 & ~w).sum()/m)
        ch[nm] = (round(lost, 2), round(new, 2)); s *= (.3 + .7*min(1, (lost + new)/.3)) if nm != 'lv' else 1
    lx = copy.deepcopy(l); lx['planets'].pop(LV); w2 = grid(lx, 2)[3] == 1; vx = float(((w & ~w2).sum() + (w2 & ~w).sum())/m); ch['lvx'] = round(vx, 2); s *= .3 + .7*min(1, max(vx, sum(ch['lv']))/.3)  # 용암을 빼면 바뀌는 칸(둘째 바퀴)
    lr = copy.deepcopy(l); lr['pulsar'] = []; c0 = grid(lr, 1)[3] == 17; ch['pu0'] = round(float(((c0 & ~c1).sum() + (c1 & ~c0).sum())/m1), 2); s *= .2 + .8*min(1, ch['pu0']/.4)  # 펄서가 바꾸는 코어 칸(판단 ①)
    o['ch'] = ch
    if os.environ.get('A1M'):  # 본 맵 1 코어 밀기 시작 가운데값(링을 우주선 밖에 두려면 늦게 시작해야 함)
        am = float(np.median(np.repeat(a1_[None], len(Ls), 0)[c1])) if c1.any() else 0.; o['a1m'] = am; s *= math.exp(-max(0, float(os.environ['A1M']) - am)/15)
    if l.get('ring'):
        X = fl_((Ls, a1_, n1_, a1_*0, a1_*0)); fin = ring_in(l, X, np.where(c1.ravel())[0]); o['ring'] = round(fin, 2); s *= math.exp(-6*max(0, .8 - fin))
        sg = dist(l['ring']['p'], l['ship']) - l['ring']['r'] - 15; o['rgap'] = round(sg); s *= math.exp(-3*max(0, -sg)/100)  # 출발 우주선이 링 밖
    if s < cur: return dict(o, s=0)
    i, j = np.where(w); V = np.stack([Ls[i], a[j], n[j], 0*i, 0*i], 1); V = V[np.random.default_rng(5).permutation(len(V))[:25]]
    bb = max((min(min(b), 10), -v[2], b, v.tolist()) for v in V for b in [bands(l, v.tolist())])[2:]; bb = (min(bb[0]),) + tuple(bb); o['band'] = bb[1]; o['sol'] = [int(x) for x in bb[2]]; o['fuel'] = round(bb[2][2]/tk(l), 2)
    s *= (.1 + .9*min(1, max(0, (bb[0] - 2)/6))**1.5)*math.exp(-10*max(0, o['fuel'] - .88))
    if os.environ.get('M1B') and c1.any():  # 본 맵 1 코어 띠(L·a1·N1, 코드 17) — 둘째 바퀴: 펄서 때문에 L 바늘이 흔함
        i1_, j1_ = np.where(c1); V1 = np.stack([Ls[i1_], a1_[j1_], n1_[j1_], 0*i1_, 0*i1_], 1); V1 = V1[np.random.default_rng(6).permutation(len(V1))[:40]]
        b1 = max((min(b), b, v.tolist()) for v in V1 for b in [bands(l, v.tolist(), 1, 17)]); o['band1'] = b1[1]; o['S1c'] = [int(x) for x in b1[2]]
        s *= (.05 + .95*min(1, max(0, (b1[0] - 2)/6))**1.5)
    o['s'] = s; return o
def ok(l):
    t = l['turret'][DP]; G = l.get('G'); P = l['planets']; ge = l['GE_']; pu = l['pulsar'][0]['p']; dc = dep_c(t); dr = t['dep']['r']*M.MAGTAIL_TURN if False else t['dep']['r']
    return inb(t['p'], 25) and dist(t['p'], l['ship']) > 120 and dist(t['p'], ge['p']) > ge['r'] + 30 + M.TU_BODY and dist(dc, ge['p']) > ge['r'] + dr + 20 \
        and inb(l['O_'], 90) and all(inb(q['p'], M.PLANET[q['cls']][0] + 30) and dist(q['p'], l['O_']) > 180 and dist(q['p'], ge['p']) > ge['r'] + M.PLANET[q['cls']][0] + 20 for q in P) \
        and all(dist(P[i]['p'], P[j]['p']) > 150 for i in range(len(P)) for j in range(i)) and inb(pu, 40) and inb(ge['p'], 70) \
        and .3 <= l['fuel'] <= .95 and l['fuel'] < l['tf'] <= 1.3 and 300 <= l['vmax'] <= 620 and 60 <= ge['r'] <= 130 \
        and (G is None or (inb(G, 55) and dist(G, t['p']) > 60 and dist(G, l['O_']) > 120 and all(dist(G, q['p']) > M.PLANET[q['cls']][0] + 45 for q in P)))
def mut(l, r, sc):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 14))
        if k == 0:
            q = l['turret'][DP]; q['phase'] = round((q['phase'] + N(0, .1*sc)) % (q['period']/60), 4)
            if r.random() < .4: q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2))
            if r.random() < .4: q['aim'] = round(q['aim'] + N(0, 2*sc), 2); q['reach'] = round(float(q['reach'] + N(0, 6*sc)), 1)
            if r.random() < .3: q['dep']['tail'] = round(q['dep']['tail'] + N(0, 8*sc), 1); q['dep']['r'] = int(np.clip(q['dep']['r'] + N(0, 3*sc), 35, 80))
        elif k == 1: q = l['planets'][MP]; q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2)); q['tail'] = round(q['tail'] + N(0, 6*sc), 1)
        elif k == 2: q = l['planets'][BL]; q['p'] = rd(V_(q['p']) + N(0, 6*sc, 2)); q['dir'] = round(q['dir'] + N(0, 3*sc), 1)
        elif k == 3: q = l['planets'][LV]; q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2))
        elif k == 4: q = l['planets'][PS]; q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2))
        elif k == 5: l['O_'] = rd(V_(l['O_']) + N(0, 12*sc, 2))
        elif k == 6: l['vmax'] = float(round(l['vmax'] + N(0, 10*sc))); l['fuel'] = round(float(l['fuel'] + N(0, .03*sc)), 2); l['tf'] = round(float(l['tf'] + N(0, .04*sc)), 2)
        elif k == 7: l['v0'] = rd(V_(l['v0']) + N(0, 4*sc, 2))
        elif k in (8, 9): l['G'] = rd(V_(l['G']) + N(0, 12*sc, 2))
        elif k == 10: q = l['GE_']; q['p'] = rd(V_(q['p']) + N(0, 6*sc, 2)); q['phase'] = round((q['phase'] + N(0, .1*sc)) % 4, 2); q['r'] = round(float(np.clip(q['r'] + N(0, 4*sc), 60, 130)), 1)
        elif k == 11: q = l['pulsar'][0]; q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2)); q['phase'] = round((q['phase'] + N(0, .1*sc)) % (q['on'] + q['off']), 2)
        elif k == 12 and l.get('ring'): q = l['ring']; q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2)); q['r'] = round(float(np.clip(q['r'] + N(0, 4*sc), 90, 150)), 1)
        else: l['ship'] = rd(V_(l['ship']) + N(0, 4*sc, 2))
    return l
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); K = int(os.environ.get('TOP', 6)); ng = it = 0
    KEYS = ('band1', 'ring', 'rgap', 'a1m', 'n', 'Lw', 'g0', 'g1', 'gw', 'Lc', 'i2', 'i1', 'ch', 'band', 'fuel')
    if md == 'gen':
        C = []
        while time.time() - t0 < secs:
            ng += 1; x = gen(r)
            if not x: continue
            l, S = x; o = score(l); C.append((o, l, o.get('sol', S))); print(len(C), round(o['s'], 4), {k_: o.get(k_) for k_ in KEYS}, flush=True)
        C.sort(key=lambda o: -o[0]['s']); pool = C[:K]; print('gen', ng, 'built', len(C), FAIL, round(time.time()-t0))
    else:
        pool = sorted([(score(l), l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))[:K] for l in [(ring_init(l) or l) if os.environ.get('RING') and not l.get('ring') else l]], key=lambda o: -o[0]['s'])[:K]; print([round(o[0]['s'], 4) for o in pool], round(time.time()-t0), flush=True)
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); o, l, S = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2])); it += 1
            if not ok(l2): continue
            o2 = score(l2, o['s'])
            if o2['s'] > o['s']: pool[i] = (o2, l2, o2.get('sol', S)); print(it, round(o2['s'], 4), {k_: o2.get(k_) for k_ in KEYS}, flush=True)
        pool.sort(key=lambda o: -o[0]['s']); print('it', it)
    json.dump(pool, open(f't156d_p_{seed}.json', 'w'))
