# T132d 본 맵 1 출발 구간 탐색: 출발 자리·FRB 행성 자리 무작위 → 방치로 길 입구를 타는 각도 → L 0..179 중 코어에 닿는 L(한 띠 40~100 바람).
import sys, time, json, numpy as np
import sim33 as S, t132d_lay as Y
SP = float(np.hypot(*Y.V0))
def lay_for(ship, ang, frb, cls):
    v0 = (SP*np.cos(ang), SP*np.sin(ang))
    Y.FRB = dict(p=frb, cls=cls, phase=0.0)
    return Y.main1(room=False, ship=ship, v0=v0)
def bands(ok):
    # 원형 띠(주기 180) 목록
    n = len(ok); out = []; i = 0
    if ok.all(): return [n]
    st = int(np.argmin(ok))  # 실패 자리에서 시작
    run = 0
    for j in range(n):
        if ok[(st + j) % n]: run += 1
        elif run: out.append(run); run = 0
    if run: out.append(run)
    return out
def one(rng):
    ship = (float(rng.uniform(30, 200)), float(rng.uniform(60, 620)))
    cls = int(rng.choice([0, 1]))
    frb = (float(rng.uniform(50, 420)), float(rng.uniform(50, 620)))
    gate = np.array(Y.RAIL[0])
    if np.hypot(*(np.array(frb) - gate)) < 215 or np.hypot(*(np.array(frb) - ship)) < 90: return None
    if min(np.hypot(frb[0]-q[0], frb[1]-q[1]) for q in Y.RAIL) < 215: return None
    if np.hypot(*(gate - ship)) < 150: return None
    a0 = np.arctan2(gate[1]-ship[1], gate[0]-ship[0])
    angs = a0 + np.radians(np.arange(-40, 40.01, 0.5))
    good = []
    for a in angs:
        l = lay_for(ship, a, frb, cls); l['planets'][-1]['item'] = 'ability_off'
        o = S.run(l, [0], [0], L=0, maxf=500)
        if o['res'][0] == 17 and o['board_f'][0] >= 0: good.append(a)
    if not good: return None
    a = float(np.median(good))
    l = lay_for(ship, a, frb, cls)
    ok = np.array([S.run(l, [L], [L], L=L, maxf=700)['res'][0] == 17 for L in range(180)])
    b = bands(ok)
    return ship, a, frb, cls, int(ok.sum()), b, len(good)
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); t0 = time.time(); k = 0
    while time.time() - t0 < float(sys.argv[2]):
        r = one(rng); k += 1
        if r is None: continue
        ship, a, frb, cls, n, b, ng = r
        if len(b) == 1 and 40 <= b[0] <= 105:
            print('HIT', n, b, 'angs', ng, json.dumps(dict(ship=ship, ang=a, frb=frb, cls=cls)), flush=True)
    print('tried', k)
