# T152c 생성 2: 극저온탄을 거대 요정 부채꼴 안에서 맞음(서리와 부채꼴이 겹침) → 급유 → 밀기 2(급유 탱크) → 용암 스침 하나 → 반사판 → Goal.
# 행성 S는 출발 쪽(밀기 1을 휨), 연료 0.12~0.16. 점수 = t152c_lv.ev(범위 벌점). python t152c_g2.py <seed> <secs> → t152c_q_<seed>.json
import sys, json, time, math, copy, numpy as np, t152c_g as g, t152c_lv as E
from t152c_g import xy, go, alive, side, near, rd, u, inb, no, tk, dist, shell_at, FAIL, V_, PER, F
def st0(r, c):
    U = r.uniform
    l = dict(ship=rd((U(80, 130), U(150, 610))), v0=rd(U(150, 220)*u(U(-25, 25))), wb=(0, 0, 1600, 756), fuel=round(U(.12, .16), 4), margin=160., vmax=float(round(U(300, 420))), planets=[], turret=[], refl=[]); t = tk(l)
    return dict(l=l, S=[int(U(0, PER)), int(U(5, 45)), t + 12, 600, 0])
def st_tg(r, c):
    l, S = c['l'], c['S']; b1 = S[1] + S[2]; q, T = xy(l, S); k = int(r.uniform(max(3, S[1] - 10), b1 + 5)); cls = int(r.integers(0, 2))
    p, _ = side(T, min(k, len(T) - 1), r.choice([-1, 1])*(F.M.PLANET[cls][0] + r.uniform(60, 125)))
    if not inb(p, 60): return no('tg0')
    l['planets'].append(dict(p=rd(p), cls=cls, ab='tgf', strong=True, dir=0.0, phase=0.0))
    for _ in range(8):
        l['planets'][0]['phase'] = round(int(r.integers(0, PER))/60, 4); q, T = xy(l, S)
        qn = go(l, [[s] for s in S], b1 + 30, trace=True, jet_on=False); Tn = V_([(a[0][0], a[1][0]) for a in qn['tr']])
        if len(T) > b1 + 25 and len(Tn) > b1 + 25 and np.hypot(*(T[b1 + 25, :2] - Tn[b1 + 25])) < 1: return c
    return no('tg1')
def st_s(r, c):  # 출발 쪽 행성 S: 밀기 1 뒤 길을 휨
    l, S = c['l'], c['S']; b1 = S[1] + S[2]; q, T = xy(l, S); ks = [k for k in range(b1 + 5, min(len(T) - 2, b1 + 70)) if inb(T[k], 80)]
    if not ks: return no('s0')
    k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*r.uniform(95, 150)); l['planets'].append(dict(p=rd(p), cls=0)); q, T = xy(l, S)
    if not inb(p, 55) or min(dist(p, x['p']) for x in l['planets'][:-1]) < 170 or not alive(q, k + 80): return no('s1')
    return c
def st_hit(r, c):  # 맞는 자리 = 요정 부채꼴 안
    U = r.uniform; l, S = c['l'], c['S']; b1 = S[1] + S[2]; q, T = xy(l, S); ks = [k for k in range(b1 + 20, len(T) - 2) if 300 < T[k, 0] < 800 and inb(T[k], 110)]
    if not ks: return no('h0')
    k = int(r.choice(ks)); cls = int(r.integers(0, 3)); B, GR = F.M.PLANET[cls][0], F.M.PLANET[cls][1]; R = U(B + 45, min(GR*.85, B + 150)); h = math.degrees(math.atan2(T[k, 3], T[k, 2]))
    a_ = h + r.choice([-1, 1])*U(60, 120); p = T[k, :2] + R*u(a_)
    if not inb(p, 60) or min(dist(p, x['p']) for x in l['planets']) < 180: return no('h1')
    l['planets'].append(dict(p=rd(p), cls=cls, ab='sprite', strong=True, fan=round((a_ + 180) % 360, 1))); q, T = xy(l, S)
    if not alive(q, k + 5) or len(T) < k + 3: return no('h2')
    l['turret'].append(shell_at(r, T, k, S[0], U(150, 280), True)); q, T = xy(l, S)
    if not inb(l['turret'][0]['p'], 25) or q['frz_n'][0] != 1 or not alive(q, k + 100) or not 15 < q['sprite_f'][0] < 90: return no('h3')
    c['hk'] = k; c['sp'] = p; return c
def st_lv(r, c):
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); dd = np.hypot(*(T[:, :2] - V_(c['sp'])).T); ex = int(np.nonzero(dd < 200)[0].max()) if (dd < 200).any() else c['hk'] + 60
    S[3] = max(3, ex + int(U(-10, 30)) - S[1] - S[2]); S[4] = 90; a2 = S[1] + S[2] + S[3]; q, T = xy(l, S)
    ks = [k for k in range(a2 + 10, min(len(T) - 2, a2 + 140)) if inb(T[k], 60)]
    if not alive(q, a2 + 60) or not ks: return no('lv0')
    k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(110, 170)); l['planets'].append(dict(p=rd(p), cls=int(r.integers(0, 2)), ab='fire', strong=True)); q, T = xy(l, S)
    if not inb(p, 55) or min(dist(p, x['p']) for x in l['planets'][:-1]) < 180 or not alive(q, k + 50) or q['peak_heat'][0] < .3: return no('lv1')
    c['lp'] = p; return c
def st_rf(r, c):
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); e = near(T, V_(c['lp'])); ks = [k for k in range(e + 15, min(len(T) - 2, e + 140)) if inb(T[k], 90) and all(dist(T[k], x['p']) > 120 for x in l['planets'])]
    if not ks: return no('rf0')
    k = int(r.choice(ks)); h = math.degrees(math.atan2(T[k, 3], T[k, 2])); l['refl'] = [dict(p=rd(T[k, :2]), ang=round(math.radians(h + 90 + r.choice([-1, 1])*U(15, 40)), 4), len=round(U(80, 130), 1))]
    q, T = xy(l, S)
    if not alive(q, k + 50) or q['bounces'][0] < 1: return no('rf1')
    c['rk'] = k; return c
def st_fz(r, c):
    l, S, hk, rk = c['l'], c['S'], c['hk'], c['rk']; q, T = xy(l, S); ks = [k for k in range(hk + 60, rk) if inb(T[k], 90)]
    if not ks: return no('fz0')
    k = int(r.choice(ks)); fz = shell_at(r, T, k, S[0], r.uniform(140, 260), False); fz['phase'] = round((fz['phase']*60 + r.choice([-1, 1])*r.uniform(25, 70)) % PER/60, 4); l['turret'].append(fz)
    q, T = xy(l, S)
    if q['frz_n'][0] != 1 or not alive(q, rk + 40): return no('fz1')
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
    P0 = P.copy(); P0[4] = 0; P1 = P.copy(); P1[1] = 0; P1[2] = 4*tk(l); P1[4] = 0
    g0 = mind(l, P); bad = np.max([mind(l, P0), mind(g.rm(l, ('turret', 0)), P), mind(l, P, True), mind(l, P1)], 0); v = g0 - 4*bad; j = int(np.argmax(v))
    if g0[j] < .05 or bad[j] > .08: return no('Gw')
    l['G'] = rd(T[js[j], :2]); return c
STG = [(st_tg, 5), (st_s, 5), (st_hit, 12), (st_lv, 8), (st_rf, 5), (st_fz, 3)]
DL = TDL = 1e18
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
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); DL = t0 + secs; C = []; ng = 0
    while time.time() < DL:
        ng += 1; x = gen(r)
        if not x: continue
        l, S = x; s, m = E.ev(l); C.append((dict(m, s=s), l, S)); print(len(C), round(s, 4), m, S, flush=True)
    C.sort(key=lambda o: -o[0]['s']); json.dump(C[:8], open(f't152c_q_{seed}.json', 'w')); print('gen', ng, 'built', len(C), dict(FAIL), round(time.time() - t0))
