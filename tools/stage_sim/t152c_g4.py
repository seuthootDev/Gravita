# T152c 세 번째(INBOX 14:00, (가) 피하는 판): 출발 → 밀기 1 → 극저온탄 줄을 **비켜** 지남(맞으면 45f 멈춤 + 서리 → 실패)
#  → 거대 요정 부채꼴 급유 → 행성 S → 급유 뒤 밀기 2(용암 곁) → 반사판 → Goal. 강화 TGF는 밀기 1 자리(섬광에 잠기면 못 밂).
# planets = [TGF, 요정, S, 용암], turret = [극저온, 극저온, 빙결], turret = [극저온, 빙결]. 점수 = ev4. python t152c_g4.py gen <seed> <secs> | opt <seed> <secs> <in.json..>
import sys, os, json, time, math, copy, numpy as np, t152c_g as g, t152c_g2 as g2
from t152c_g import xy, go, alive, side, near, rd, u, inb, no, tk, dist, FAIL, V_, PER, F
g.TG, g.SG, g.PS, g.LV = 0, 1, 2, 3
def shell_dodge(r, T, k, L, d, off):  # 프레임 k에 T[k]를 지나는 탄 — 기본 길보다 off 프레임 어긋나게(빗나감)
    h = math.degrees(math.atan2(T[k, 3], T[k, 2])); a_ = h + r.choice([-1, 1])*r.uniform(60, 120); p = T[k, :2] + d*u(a_)
    aim = math.degrees(math.atan2(T[k, 1] - p[1], T[k, 0] - p[0])); a = int(round((d - 18)*60/260)); ph = (a + 30 - k - L + off) % PER
    return dict(kind='freeze', p=rd(p), aim=round(aim, 2), reach=round(d + r.uniform(40, 120), 1), period=PER, phase=round(ph/60, 4), strong=True)
def st_cr(r, c):  # 밀기 1 뒤 길을 거슬러 날아오는 극저온탄(길과 20~55도): 맞는 출발 띠가 넓음(30~60%), 기본 길은 비킴
    l, S = c['l'], c['S']; b1 = S[1] + S[2]; q, T = xy(l, S); ks = [k for k in range(b1 + 8, min(len(T) - 2, b1 + 90)) if inb(T[k], 100)]
    if not ks: return no('cr0')
    k = int(r.choice(ks)); h = math.degrees(math.atan2(T[k, 3], T[k, 2])); d = r.uniform(170, 300); a_ = h + r.choice([-1, 1])*r.uniform(20, 55); p = T[k, :2] + d*u(a_)
    if not inb(p, 25) or min(dist(p, x['p']) for x in l['planets']) < 100: return no('cr0b')
    aim = math.degrees(math.atan2(T[k, 1] - p[1], T[k, 0] - p[0])); tu = dict(kind='freeze', p=rd(p), aim=round(aim, 2), reach=round(d + r.uniform(60, 160), 1), period=PER, phase=0.0, strong=True); l['turret'].append(tu)
    Ls = np.arange(0, PER, 3); P = [Ls] + [np.full(len(Ls), v) for v in S[1:]]; Ls = Ls.astype(int)
    for _ in range(6):
        tu['phase'] = round(int(r.integers(0, PER))/60, 4); qq = go(l, [(Ls - S[0]) % PER] + P[1:]); hit = qq['frz_n'] > 0; hb = float(hit.mean())
        if not .5 <= hb <= .75 or hit[0]: continue
        q, T = xy(l, S)
        if q['frz_n'][0] or not alive(q, k + 60): continue
        fl = float((qq['res'][hit] != 1).mean()); c['hk'] = k; c['off'] = int(3*np.nonzero(hit)[0][len(np.nonzero(hit)[0])//2]); c['hb'] = hb; return c
    return no('cr1')
def st_sg(r, c):  # 급유: 맞지 않은 길이 요정 부채꼴에 머묾
    U = r.uniform; l, S, hk = c['l'], c['S'], c['hk']; q, T = xy(l, S)
    if len(T) < hk + 20: return no('sg0')
    k = int(U(hk + 10, min(len(T) - 2, hk + 70))); cls = int(r.integers(0, 3)); B, GR = F.M.PLANET[cls][0], F.M.PLANET[cls][1]
    R = U(B + 45, min(GR*.85, B + 150)); h = math.degrees(math.atan2(T[k, 3], T[k, 2])); a_ = h + r.choice([-1, 1])*U(60, 120); p = T[k, :2] + R*u(a_)
    if not inb(p, 60) or min(dist(p, x['p']) for x in l['planets']) < 180 or min([dist(p, t['p']) for t in l['turret']] + [999]) < 100: return no('sg1')
    l['planets'].append(dict(p=rd(p), cls=cls, ab='sprite', strong=True, fan=round((a_ + 180) % 360, 1))); q, T = xy(l, S)
    if not alive(q, k + 60) or not 15 < q['sprite_f'][0] < 90 or q['frz_n'][0]: return no('sg2')
    c['sp'] = p; return c
def st_s(r, c):
    U = r.uniform; l, S, p0 = c['l'], c['S'], c['sp']; q, T = xy(l, S); e = near(T, V_(p0)); ks = [k for k in range(e + 20, min(len(T) - 2, e + 120)) if inb(T[k], 70) and dist(T[k], p0) > 150]
    if not ks: return no('s0')
    k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(85, 140)); l['planets'].append(dict(p=rd(p), cls=0)); q, T = xy(l, S)
    if not inb(p, 55) or min(dist(p, x['p']) for x in l['planets'][:-1]) < 170 or not alive(q, k + 40) or q['frz_n'][0]: return no('s1')
    return c
def st_fz(r, c):  # g2.st_fz와 같되 Goal 자리의 "나쁜 길"에서 극저온 제거를 뺌(피하는 판이라 기본 길이 같음)
    l, S, hk, rk = c['l'], c['S'], c['hk'], c['rk']; q, T = xy(l, S); ks = [k for k in range(hk + 40, rk) if inb(T[k], 90)]
    if not ks: return no('fz0')
    k = int(r.choice(ks)); fz = g.shell_at(r, T, k, S[0], r.uniform(140, 260), False); fz['phase'] = round((fz['phase']*60 + r.choice([-1, 1])*r.uniform(25, 70)) % PER/60, 4); l['turret'].append(fz)
    q, T = xy(l, S)
    if q['frz_n'][0] != 0 or not alive(q, rk + 40): return no('fz1')
    e = len(T) if q['res'][0] == 0 else int(q['fr'][0]); js = [j for j in range(rk + 20, min(e - 2, rk + 200), 2) if inb(T[j], 60) and all(dist(T[j], x['p']) > 100 for x in l['planets'])]
    if not js: return no('G')
    d_ = np.arange(-9, 10, 3); P = V_([(S[0] + a, S[1] + b, S[2], S[3] - b + gg, S[4]) for a in d_ for b in d_ for gg in np.arange(-12, 13, 4)]).T
    def mind(l_, P, nf=False):
        o_ = F.M.SPRITE_FUEL
        if nf: F.M.SPRITE_FUEL = 0.0
        try: qq = go(l_, list(P), trace=True)
        finally: F.M.SPRITE_FUEL = o_
        x = V_([t_[0] for t_ in qq['tr']]); y = V_([t_[1] for t_ in qq['tr']]); fr = np.arange(len(x))[:, None]; x = np.where(fr < np.where(qq['res'] > 0, qq['fr'], 9999)[None], x, 1e9)
        return V_([(np.hypot(x - T[j, 0], y - T[j, 1]).min(0) < 26).mean() for j in js])
    P0 = P.copy(); P0[4] = 0; P1 = P.copy(); P1[1] = 0; P1[2] = 4*tk(l); P1[4] = 0; Ph = P.copy(); Ph[0] = (P[0] + c['off']) % PER
    g0 = mind(l, P); bad = np.max([mind(l, P0), mind(l, P, True), mind(l, P1), mind(l, Ph)], 0); v = g0 - 4*bad; j = int(np.argmax(v))
    if g0[j] < .05 or bad[j] > .08: return no('Gw')
    l['G'] = rd(T[js[j], :2]); return c
def st_s0(r, c):  # 행성 S를 출발 직선 조금 옆에: 밀지 않으면 35~65f 안에 끌려 부딪힘 → 밀기 1을 일찍 해야 함(출발 박자가 판단)
    U = r.uniform; l, S = c['l'], c['S']; v = V_(l['v0']); sp = float(np.hypot(*v))/60; d = U(150, 260); n = V_([-v[1], v[0]])/np.hypot(*v)
    p = V_(l['ship']) + v/np.hypot(*v)*d + n*r.choice([-1, 1])*U(55, 100); l['planets'].append(dict(p=rd(p), cls=0))
    if not inb(p, 70): return no('s00')
    q = go(l, [[S[0]], [0], [0], [0], [0]], 200)
    if q['res'][0] != 2 or not 30 < q['fr'][0] < 90: return no('s01')
    for _ in range(4):
        S[1] = int(U(1, max(2, q['fr'][0] - 25))); q2, T = xy(l, S)
        if alive(q2, S[1] + S[2] + 60): return c
    return no('s02')
    return c
def st_tg(r, c):
    l, S = c['l'], c['S']; b1 = S[1] + S[2]; q, T = xy(l, S); k = int(r.uniform(max(3, S[1] - 10), b1 + 5)); cls = int(r.integers(0, 2))
    p, _ = side(T, min(k, len(T) - 1), r.choice([-1, 1])*(F.M.PLANET[cls][0] + r.uniform(60, 125)))
    if not inb(p, 60) or min([dist(p, x['p']) for x in l['planets']] + [999]) < 170: return no('tg0')
    l['planets'].append(dict(p=rd(p), cls=cls, ab='tgf', strong=True, dir=0.0, phase=0.0))
    for _ in range(8):
        l['planets'][-1]['phase'] = round(int(r.integers(0, PER))/60, 4); q, T = xy(l, S)
        qn = go(l, [[s] for s in S], b1 + 30, trace=True, jet_on=False); Tn = V_([(a[0][0], a[1][0]) for a in qn['tr']])
        if len(T) > b1 + 25 and len(Tn) > b1 + 25 and np.hypot(*(T[b1 + 25, :2] - Tn[b1 + 25])) < 1: return c
    return no('tg1')
def st_hk0(r, c): c['hk'] = c['S'][1] + c['S'][2] + int(r.uniform(5, 40)); return c
def mk_cr(r, T, k, A=(15, 55), D=(170, 300)):
    h = math.degrees(math.atan2(T[k, 3], T[k, 2])); d = r.uniform(*D); a_ = h + r.choice([-1, 1])*r.uniform(*A); p = T[k, :2] + d*u(a_)
    aim = math.degrees(math.atan2(T[k, 1] - p[1], T[k, 0] - p[0])); return dict(kind='freeze', p=rd(p), aim=round(aim, 2), reach=round(d + r.uniform(60, 160), 1), period=PER, phase=round(int(r.integers(0, PER))/60, 4), strong=True)
def st_cr2(r, c):  # 급유 뒤 깔때기(요정 부채꼴을 나와 용암 앞)에 극저온 포대 둘 — 이긴 길이 모두 지나는 자리, 두 탄 사이로 빠져나감
    l, S = c['l'], c['S']; q, T = xy(l, S); dd = np.hypot(*(T[:, :2] - V_(c['sp'])).T); ex = int(np.nonzero(dd < 200)[0].max()) if (dd < 200).any() else c['hk'] + 40
    e = near(T, V_(c['lp'])); ks = [k for k in range(ex - 10, e - 10) if inb(T[k], 100)]
    if len(ks) < 2: return no('c20')
    Ls = np.arange(0, PER, 3); P = [np.full(len(Ls), v) for v in S[1:]]
    for _ in range(12):
        t1, t2 = mk_cr(r, T, int(r.choice(ks))), mk_cr(r, T, int(r.choice(ks)))
        if not (inb(t1['p'], 25) and inb(t2['p'], 25)) or dist(t1['p'], t2['p']) < 90 or min(dist(t['p'], x['p']) for t in (t1, t2) for x in l['planets']) < 100: no('c21'); continue
        l2 = copy.deepcopy(l); l2['turret'][:0] = [t1, t2]; qq = go(l2, [(Ls + S[0]) % PER] + P); hit = qq['frz_n'] > 0; hb = float(hit.mean())
        if not .7 <= hb <= .9 or hit[0]: no('c22'); continue
        q, T2 = xy(l2, S)
        if q['frz_n'][0] or not alive(q, e + 40) or q['peak_heat'][0] < .3 or float((qq['res'][hit] == 1).mean()) > .1: no('c23'); continue
        c['l'] = l2; c['hk'] = ks[0]; c['off'] = int(3*np.nonzero(hit)[0][len(np.nonzero(hit)[0])//2]); c['hb'] = hb; return c
    return None
def band(l, S, t):  # 포대 하나(위상 0)가 기본 조작에서 맞히는 출발 L 띠(1f 걸음, 길이 PER)
    l2 = copy.deepcopy(l); t = dict(t, phase=0.0); l2['turret'][:0] = [t]; Ls = np.arange(PER); P = [np.full(PER, v) for v in S[1:]]
    return go(l2, [Ls] + P)['frz_n'] > 0
def st_crS(r, c):  # 출발 직후 직선(밀기로 거의 안 바뀜)을 거슬러 쏘는 극저온 포대 둘 — 출발 박자가 판단 ①, 기본 길은 두 탄 사이
    l, S = c['l'], c['S']; q, T = xy(l, S); ks = [k for k in range(8, min(len(T) - 2, S[1] + S[2] + 30)) if inb(T[k], 90)]
    if len(ks) < 2: return no('cs0')
    for _ in range(15):
        t1, t2 = [mk_cr(r, T, int(r.choice(ks)), (6, 30), (220, 420)) for _ in '12']
        if not (inb(t1['p'], 25) and inb(t2['p'], 25)) or dist(t1['p'], t2['p']) < 90 or min(dist(t['p'], l['ship']) for t in (t1, t2)) < 120 or min(dist(t['p'], x['p']) for t in (t1, t2) for x in l['planets']) < 100: no('cs1'); continue
        h1, h2 = band(l, S, t1), band(l, S, t2)
        if not (.1 < h1.mean() < .6 and .1 < h2.mean() < .6): no('cs2'); continue
        for _ in range(40):
            p1, p2 = r.integers(0, PER, 2); u_ = np.roll(h1, -p1) | np.roll(h2, -p2)  # 위상 p면 L에서 맞음 = 위상 0에서 L+p
            if .45 <= u_.mean() <= .78 and not u_[S[0]]:
                t1['phase'] = round(int(p1)/60, 4); t2['phase'] = round(int(p2)/60, 4); l2 = copy.deepcopy(l); l2['turret'][:0] = [t1, t2]
                if xy(l2, S)[0]['frz_n'][0]: no('cs3'); break
                hit = np.nonzero(u_)[0]; c['l'] = l2; c['hb'] = float(u_.mean()); c['off'] = int((hit[len(hit)//2] - S[0]) % PER); return c
        no('cs4')
    return None
STG = [(st_tg, 5), (st_hk0, 1), (st_sg, 10), (st_s, 6), (g2.st_lv, 8), (st_crS, 6), (g2.st_rf, 5), (st_fz, 3)]
DL = TDL = 1e18
def gen(r, c=None, i=0):
    global TDL
    if c is None: c = g2.st0(r, None); TDL = time.time() + 45
    if i == len(STG): return c['l'], c['S']
    f, n = STG[i]
    for _ in range(n):
        if time.time() > min(DL, TDL): return None
        x = f(r, copy.deepcopy(c))
        if x:
            y = gen(r, x, i + 1)
            if y: return y
def X_(l, m=700, seed=11):
    rr = np.random.default_rng(seed); T = tk(l); I = lambda a, b: rr.integers(a, b, m); return [np.arange(0, PER, 3), I(0, 180), I(1, T + 1), I(0, 340), I(1, 3*T + 1)]
def W(l, X, nf=False, key='res'):
    o_ = F.M.SPRITE_FUEL
    if nf: F.M.SPRITE_FUEL = 0.0
    try: q = go(l, g.fl_(X)); return (q['res'] == 1).reshape(len(X[0]), -1), q['frz_n'].reshape(len(X[0]), -1)
    finally: F.M.SPRITE_FUEL = o_
def orig(l):
    l = copy.deepcopy(l); [t.pop('strong', None) for t in l['turret'][:2]]; return l
def off2(l): return g.off(g.off(l, ('turret', 0)), ('turret', 1))
def ch(l, l2, X, w, n): v = W(l2, X)[0]; return float(((w & ~v).sum() + (v & ~w).sum())/n), float(v.any(1).mean())
def mut(l, r, sc):
    if r.random() < .25:
        l = copy.deepcopy(l); t = l['turret'][2]; k = r.integers(3)
        if k == 0: t['phase'] = round((t['phase'] + r.normal(0, .3*sc)) % 4, 4)
        elif k == 1: t['p'] = rd(V_(t['p']) + r.normal(0, 15*sc, 2))
        else: t['aim'] = round(t['aim'] + r.normal(0, 6*sc), 2)
        return l
    return g.mut(l, r, sc)
def ev(l, full=False):
    X = X_(l); w, fz = W(l, X); n = int(w.sum())
    if n < 10: return -1, dict(n=n)
    Lw = float(w.any(1).mean()); hw = float((w & (fz > 0)).sum()/n)  # 맞고도 이긴 칸
    a = np.arange(0, 300, 3); T = tk(l); h = max(float((W(l, [X[0], a, a*0 + m_*T, a*0, a*0])[0]).any(1).mean()) for m_ in (2, 3, 4))
    np2 = float(W(l, g.z(X, 4))[0].sum()/n); nrf = float(W(l, X, True)[0].sum()/n); np1 = float(W(l, g.z(X, 2))[0].sum()/n)
    cr, crL = ch(l, off2(l), X, w, n); og, _ = ch(l, orig(l), X, w, n); lv, _ = ch(l, g.off(l, ('planets', 3)), X, w, n); tg, _ = ch(l, g.off(l, ('planets', 0)), X, w, n); fz_, _ = ch(l, g.off(l, ('turret', 2)), X, w, n); rf_, _ = ch(l, g.rm(l, ('refl', 0)), X, w, n)
    E = math.exp; s = E(-8*max(0, .15 - Lw)/.15)*E(-4*max(0, Lw - .27))*E(-4*max(0, np2 - .05))*E(-4*max(0, np1 - .05))*E(-3*max(0, nrf - .1))*E(-8*h)*E(-6*max(0, hw - .03)) \
        *E(-3*max(0, .3 - lv))*E(-3*max(0, .5 - cr))*E(-3*max(0, .3 - og))*E(-2*max(0, .2 - tg))*E(-2*max(0, .2 - fz_))*E(-2*max(0, .3 - rf_))*min(1, n/150)**.3
    its = [(('planets', i), it) for i in range(4) for it in ('gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert', 'ability_off') if i or it == 'ability_off'] + [(('turret', i), 'ability_off') for i in range(3)]
    idl = sum(g.idle(g.off(l, k, it), 3) for k, it in its) + g.idle(l, 3) + g.idle(g.off(l, ('planets', 1)), 1); s *= E(-.08*idl)
    V = g.wins(X, w); V = V[np.random.default_rng(5).permutation(len(V))[:30]]; bb = max((min(b[:4] + [b[4] + 4]), b) for b in [g.bands(l, v.tolist()) for v in V])
    s *= .1 + .9*min(1, max(0, (bb[0] - 2)/6))**1.5
    return s, dict(bd=bb[1], idl=idl, n=n, Lw=round(Lw, 3), np1=round(np1, 2), np2=round(np2, 2), nrf=round(nrf, 2), hold=round(h, 2), hitwin=round(hw, 3), cr=round(cr, 2), crL=round(crL, 2), og=round(og, 2), lv=round(lv, 2), tg=round(tg, 2), fz=round(fz_, 2), rf=round(rf_, 2))
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); DL = t0 + secs; C = []; ng = 0
    if md == 'gen':
        while time.time() < DL:
            ng += 1; x = gen(r)
            if not x: continue
            l, S = x; s, m = ev(l); C.append((dict(m, s=s), l, S)); print(len(C), round(s, 4), m, S, flush=True)
        C.sort(key=lambda o: -o[0]['s']); json.dump(C[:8], open(f't152c_d_{seed}.json', 'w')); print('gen', ng, 'built', len(C), dict(FAIL), round(time.time() - t0))
    else:
        pool = [(o, l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))][:int(os.environ.get('TOPK', 6))]; pool = [(ev(l)[0], l, S) for o, l, S in pool]; it = 0
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); s, l, S = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2])); it += 1
            if not g.ok(dict(l2, fuel=max(.3, l2['fuel']))) or not (.1 <= l2['fuel'] <= .2): continue
            s2, m = ev(l2)
            if s2 > s: pool[i] = (s2, l2, S); print(round(time.time() - t0), i, round(s2, 4), m, flush=True)
        pool.sort(key=lambda x: -x[0]); json.dump([(dict(s=s), l, S) for s, l, S in pool], open(f't152c_d_o{seed}.json', 'w')); print('it', it, [round(p[0], 4) for p in pool])
