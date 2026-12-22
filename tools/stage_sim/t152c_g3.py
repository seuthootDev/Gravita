# T152c 두 번째 시도(시간 퍼즐): 출발 → 밀기 1 → 극저온탄을 요정 부채꼴 안에서 맞음(45f 멈춤 + 서리) → 급유
#  → 급유 뒤 밀기 2를 강화 TGF 고리 안에서(섬광에 잠기면 실패 = 45f 늦어야 섬광을 비킴) → 용암 곁 → 반사판 → Goal.
# 연료 0.12~0.16, 점수 = t152c_lv.ev(범위 벌점). python t152c_g3.py <seed> <secs> → t152c_r_<seed>.json
import sys, json, time, math, copy, numpy as np, t152c_g as g, t152c_g2 as g2, t152c_lv as E
from t152c_g import xy, go, alive, side, near, rd, inb, no, tk, dist, FAIL, V_, PER, F
def st_s(r, c):
    l, S = c['l'], c['S']; b1 = S[1] + S[2]; q, T = xy(l, S); ks = [k for k in range(b1 + 5, min(len(T) - 2, b1 + 70)) if inb(T[k], 80)]
    if not ks: return no('s0')
    k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*r.uniform(95, 150)); l['planets'].append(dict(p=rd(p), cls=0)); q, T = xy(l, S)
    if not inb(p, 55) or not alive(q, k + 80): return no('s1')
    return c
def st_tg2(r, c):  # 밀기 2 자리(급유 뒤)에 강화 TGF: 기본 길(맞음)은 섬광을 비키고, 45f 이르면(안 맞음) 잠김
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); dd = np.hypot(*(T[:, :2] - V_(c['sp'])).T); ex = int(np.nonzero(dd < 200)[0].max()) if (dd < 200).any() else c['hk'] + 60
    S[3] = max(3, ex + int(U(-10, 30)) - S[1] - S[2]); S[4] = 3*tk(l); a2 = S[1] + S[2] + S[3]; q, T = xy(l, S)
    if not alive(q, a2 + 40) or len(T) < a2 + 20: return no('t0')
    k = int(U(a2, a2 + 15)); cls = int(r.integers(0, 2)); p, _ = side(T, min(k, len(T) - 1), r.choice([-1, 1])*(F.M.PLANET[cls][0] + U(55, 120)))
    if not inb(p, 60) or min(dist(p, x['p']) for x in l['planets']) < 180: return no('t1')
    l['planets'].append(dict(p=rd(p), cls=cls, ab='tgf', strong=True, dir=0.0, phase=0.0)); a2a = S[0] + a2
    for _ in range(10):  # 섬광이 밀기 2 시작 45f 앞(= 안 맞은 길이 고리에 있을 때)에 오도록
        l['planets'][-1]['phase'] = round(int(r.integers(0, PER))/60, 4); q, T = xy(l, S)
        if alive(q, a2 + 60) and q['res'][0] != 2: return c
    return no('t2')
STG = [(st_s, 5), (g2.st_hit, 12), (st_tg2, 8), (g2.st_lv, 8), (g2.st_rf, 5), (g2.st_fz, 3)]
DL = TDL = 1e18
def gen(r, c=None, i=0):
    global TDL
    if c is None: c = g2.st0(r, None); TDL = time.time() + 30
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
    C.sort(key=lambda o: -o[0]['s']); json.dump(C[:8], open(f't152c_r_{seed}.json', 'w')); print('gen', ng, 'built', len(C), dict(FAIL), round(time.time() - t0))
