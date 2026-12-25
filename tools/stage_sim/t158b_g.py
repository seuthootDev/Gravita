# T158b Stage 147 본 맵 생성기(이중 테서랙트 일반 2 병렬, 세 층 같은 지도·같은 출발). 지도 env W147·H147(기본 1600x900, INBOX 2026-12-26 00:00; 첫 바퀴는 1024x576), MF147(기본 900).
#  [층 1] 캐링턴 반주기 = 출발 박자(밀기 없음) -> 위 갈래 -> 블랙홀 A        (아래 갈래는 잠든 문 B를 지나 죽음)
#  [층 2] + ◆ 자기장(방 A 답) · 역중력건 박자 출발(밀기 없음) -> 아래 갈래 -> 뒤집힌 행성 L 곁 -> 블랙홀 B
#  [층 3] + ◆ + ● 웜홀(방 B 답) -> 출발 -> 자기꼬리 안 밀기 -> ◆가 꺾어 웜홀 -> 출구 -> 혜성 사이 -> Goal
# planets = [FRB(강화), 행성 L(cls 2), 행성 S(cls 0), 자기꼬리(강화 mag)], turret = [역중력건(행성 L)], geo = [캐링턴].
# 층 1·2 해법 = 출발 L만(밀기 없음, 방에서 밂 -> 처음부터 끝까지 방치는 방 A에서 TIMEOUT). 층 3 = [L, A, N].
# python t158b_g.py <seed> <secs> -> t158b_p_<seed>.json
import sys, json, time, math, copy, os, numpy as np, t158b_fast as F
W, H = int(os.environ.get('W147', 1600)), int(os.environ.get('H147', 900)); MF = int(os.environ.get('MF147', 900)); FAIL = {}; PER = F.PER; V_ = np.array; M = F.M
FR, PL, PS, MT = 0, 1, 2, 3
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return V_([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=50): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1; return None
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def comets(c):  # 혜성 흐름 -> 셋(12초, 4초 간격)
    a = math.radians(c['tilt']); d = V_([math.sin(a), math.cos(a)])*c['up']; Lh = (H/2 + 172)/math.cos(a); v = d*2*Lh/12.0; p = V_([c['x'], H/2]) - d*Lh
    return [dict(p=tuple(np.round(p, 2).tolist()), v=tuple(np.round(v, 3).tolist()), phase=round(c['ph'] + 4*k, 3), period=12.0, **({'item': c['item']} if c.get('item') else {})) for k in range(3)]
def full(l, mode=3, elA='ans', elB='ans'):
    """mode 1·2·3 = 층. elA/elB = 'ans'(답 요소) | None(없음) | dict(틀린 요소)."""
    l = copy.deepcopy(l); ha = l.pop('HA', None); hb = l.pop('HB', None); ea = l.pop('EA', None); eb = l.pop('EB', None); c = l.pop('cs', None)
    fu = l.pop('fu', [0.6, 0.6, 0.6]); l.pop('_i', None); g = l.pop('G', None)
    for k in ('planets', 'refl', 'wind', 'worm', 'turret', 'geo'): l[k] = [x for x in l.get(k, []) if x]
    if c: l['comet'] = comets(c)
    def add(el):
        for k, v in el.items(): l[k] = list(l.get(k, [])) + copy.deepcopy(list(v))
    if mode >= 2:
        e = ea if elA == 'ans' else elA
        if e: add(e)
    if mode == 3:
        e = eb if elB == 'ans' else elB
        if e: add(e)
        if g: l['G'] = g
    if mode == 1 and ha: l['tess'] = dict(hole=[tuple(ha)], room=None, points=[])
    if mode == 2 and hb: l['tess'] = dict(hole=[tuple(hb)], room=None, points=[])
    l['fuel'] = fu[mode-1]
    return l
def layers(l): return [full(l, 1), full(l, 2), full(l, 3)]
TGT = {1: 17, 2: 17, 3: 1}
def go(l, X, mode=3, maxf=MF, elA='ans', elB='ans', **kw): return F.run(full(l, mode, elA, elB), *X, maxf=maxf, **kw)
def trc(q, e=0): return V_([(a[0][e], a[1][e], a[2][e], a[3][e]) for a in q['tr']])
def xy(l, s, mode=3, **kw): q = go(l, [[v] for v in s], mode, trace=True, **kw); return q, trc(q)
def side(T, k, off): h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*V_([-math.sin(h), math.cos(h)]), math.degrees(h)
def tk(l, m): return int(round(l['fu'][m-1]*60))
LS = np.arange(0, PER, 4)
def sweep(l, m, maxf=MF, trace=False, **kw): return go(l, [LS, 0, 0], m, maxf, trace=trace, **kw)
def alive_to(q, f): return (q['res'] == 0) | (q['fr'] > f)
def st0(r):
    U = r.uniform
    return dict(ship=rd((U(60, 110)*W/1024, U(200, 376)*H/576)), v0=rd(U(150, 240)*u(U(-12, 12))), wb=(0, 0, W, H), margin=140., vmax=float(round(U(360, 460))),
                planets=[], turret=[], geo=[], fu=[0.0, 0.0, round(U(.5, .9), 2)])
def branch(l, m=1, maxf=500):  # 갈래 나누기: 캐링턴 뒤 110f의 y로 위/아래
    qs = sweep(l, m, maxf, trace=True); tr = qs['tr']; kg = l['_i']['kg']; j = min(len(tr) - 1, kg + 110); gy = l['geo'][0]['p'][1]
    ok = alive_to(qs, j); y = V_(tr[j][1]); return qs, (y < gy - 50) & ok, (y > gy + 50) & ok
def st_geo(r, l):  # 캐링턴: 출발 직선 위, 반주기에 따라 위·아래로 꺾음 -> 갈래 둘
    q, T = xy(l, [0, 0, 0], 1); ks = [k for k in range(20, min(len(T) - 2, 90)) if inb(T[k], 120)]
    if not ks: return no('g0')
    for _ in range(6):
        k = int(r.choice(ks)); rr = int(r.uniform(60, 110))
        l['geo'] = [dict(p=rd(T[k, :2]), r=rr, flip=float(r.choice([2.0, 4.0])), phase=round(float(r.uniform(0, 4)), 2), strong=True)]; l['_i'] = dict(kg=k)
        _, up, dn = branch(l, 1, 300)
        if not (.25 < up.mean() < .7 and .25 < dn.mean() < .7): no('g2'); continue
        return True
    l['geo'] = []; return no('g3')
def st_frb(r, l):  # 반복 FRB 행성: 출발 곁 — 파면이 L에 따라 갈래 길을 흔듦
    q, T = xy(l, [0, 0, 0], 1); kg = l['_i']['kg']; ks = [k for k in range(10, min(len(T) - 2, kg + 60)) if inb(T[k], 100)]
    for _ in range(6):
        k = int(r.choice(ks)); cls = int(r.integers(0, 2)); R, gr = M.PLANET[cls][:2]; p, _ = side(T, k, r.choice([-1, 1])*r.uniform(R + 90, gr))
        if not inb(p, R + 30) or dist(p, l['ship']) < 150 or dist(p, l['geo'][0]['p']) < R + l['geo'][0]['r'] + 30: no('f1'); continue
        l['planets'] = [dict(p=rd(p), cls=cls, ab='frb', strong=True, phase=round(float(r.uniform(0, 3)), 2))]
        qs = sweep(l, 1, 300); hit = (qs['frb_n'] > 0).mean()
        _, up, dn = branch(l, 1, 300)
        if hit < .3 or not (.2 < up.mean() < .7 and .2 < dn.mean() < .7): no('f2'); l['planets'] = []; continue
        return True
    return no('f3')
def st_L(r, l):  # 행성 L + 역중력건: 아래 갈래 곁. 건이 맞히는 박자면 밀려 나감, 아니면 끌려 듦
    qs, up, dn = branch(l)
    if dn.sum() < 8: return no('L0')
    tr = qs['tr']; kg = l['_i']['kg']
    for _ in range(6):
        i0 = int(r.choice(np.nonzero(dn)[0])); T = V_([(a[0][i0], a[1][i0], a[2][i0], a[3][i0]) for a in tr])
        e = len(T) if qs['res'][i0] == 0 else int(qs['fr'][i0]); ks = [k for k in range(kg + 40, min(e - 2, kg + 220)) if inb(T[k], 110)]
        if not ks: no('L1'); continue
        k = int(r.choice(ks)); R = M.PLANET[2][0]; p, h = side(T, k, r.choice([-1, 1])*r.uniform(R + 40, R + 140))
        if not inb(p, R + 25) or dist(p, l['planets'][FR]['p']) < 200 or dist(p, l['geo'][0]['p']) < 180: no('L2'); continue
        gp = None
        for _ in range(10):
            g = V_(p) + r.uniform(140, 260)*u(r.uniform(0, 360))
            if inb(g, 30) and dist(g, l['ship']) > 120 and dist(g, l['planets'][FR]['p']) > 90 and np.hypot(*(T[:e, :2] - g).T).min() > 50: gp = g; break
        if gp is None: no('L3'); continue
        l['planets'] = l['planets'][:1] + [dict(p=rd(p), cls=2)]
        l['turret'] = [dict(kind='gun', p=rd(gp), aim=round(math.degrees(math.atan2(p[1] - gp[1], p[0] - gp[0])), 2), reach=round(dist(gp, p) - 66, 1),
                            period=240, phase=round(float(r.uniform(0, 4)), 3), target=PL, up=False, strong=True)]
        return True
    return no('L4')
def intail(l, X, Y):  # 프레임 x 궤적 bool: 강화 자기꼬리(원 b+MAG_MARGIN + 물방울) 안 (sim42 in_tail 그대로)
    p = [q for q in l['planets'] if q and q.get('ab') == 'mag' and q.get('strong')][0]; b = M.PLANET[p['cls']][0]; a = math.radians(p['tail']); ux, uy = math.cos(a), math.sin(a)
    tx, ty = X - p['p'][0], Y - p['p'][1]; tR = b + M.MAG_MARGIN; tL = tR + M.MAGTAIL_LEN - M.MAGTAIL_END; tq = np.clip((tx*ux + ty*uy)/tL, 0, 1)
    return (np.hypot(tx, ty) < tR) | (np.hypot(tx - ux*tq*tL, ty - uy*tq*tL) < tR + (M.MAGTAIL_END - tR)*tq)
def pushin(l, X, Y, A, N):  # 궤적별: 밀기 프레임 절반 이상이 꼬리 안
    fr = np.arange(X.shape[0])[:, None]; pk = (fr >= np.asarray(A)[None]) & (fr < (np.asarray(A) + np.asarray(N))[None])
    with np.errstate(invalid='ignore'): it = intail(l, X, Y)
    return (it & pk).sum(0) >= .5*np.asarray(N)
def hole(r, l, m, key, sel, okp, lo=.15, hi=.22, ntry=80, avoid=None):
    """층 m 블랙홀(key)을 갈래 sel 길 위 점에 — 창(L 비율) lo~hi에 가장 가까운 자리."""
    l = copy.deepcopy(l); l.pop(key, None); qs = sweep(l, m, 500, trace=True); tr = qs['tr']; idx = np.nonzero(sel)[0]; kg = l['_i']['kg']
    if len(idx) < 5: return no(key + '0')
    cand = []
    for _ in range(ntry):
        i = int(r.choice(idx)); e = len(tr) - 1 if qs['res'][i] == 0 else int(qs['fr'][i]) - 2
        if e < kg + 30: continue
        f = int(r.integers(kg + 15, e)); p = (tr[f][0][i], tr[f][1][i])
        if inb(p, 60) and okp(p): cand.append(p)
    best = None
    for p in cand:
        l2 = dict(l, **{key: rd(p)}); wv = sweep(l2, m, MF)['res'] == 17; s = float(wv.mean())
        d = 0 if lo <= s <= hi else min(abs(s - lo), abs(s - hi))
        if avoid is not None: d += max(0., float((avoid & wv).sum()/max(1, min(avoid.sum(), wv.sum()))) - .2)  # 셋째 바퀴: 층 1 이긴 L과 겹침 ≤ 20%
        if best is None or d < best[0]: best = (d, l2, s)
        if d == 0: break
    if best is None: return no(key + 'c')
    if best[0] > float(os.environ.get('HTOL', .08)): return no(key + 'w')
    return best[1], best[2]
