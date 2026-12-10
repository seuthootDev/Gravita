# T96m 릴레이 후보 다듬기: 작은 흔들기로 Goal 비율 올리기 → 반올림 → 퍼즐 그대로 + 이웃. 사용: python t96m_ref.py <seed> <후보 번호>
import sys, time, json, numpy as np, t96m as K, t96m_lane as L, t96m_relay as Rl
CAND = [dict(X=(2100, 425), D=(-234, -305), phi=158.5, rows=2, n=2, sp=122.0, h=107.0, cls=0, sgn=-1, s0=89.0, gy=85.0, W=2400, wr=34.0),
        dict(X=(1967, 582), D=(45, -366), phi=177.6, rows=2, n=2, sp=126.0, h=102.4, cls=0, sgn=-1, s0=117.0, gy=80.3, W=2400, wr=39.7),
        dict(X=(2115, 557), D=(-158, -338), phi=174.1, rows=2, n=2, sp=145.8, h=102.3, cls=0, sgn=-1, s0=113.9, gy=121.1, W=2400, wr=32.9),
        dict(X=(1906, 573), D=(134, -404), phi=178.9, rows=2, n=2, sp=148.9, h=108.2, cls=0, sgn=-1, s0=85.2, gy=83.3, W=2400, wr=36.3)]
def jig(rng, kw, s=1.0):
    k = dict(kw); k['X'] = (kw['X'][0]+rng.normal(0, 20*s), kw['X'][1]+rng.normal(0, 20*s)); k['D'] = (kw['D'][0]+rng.normal(0, 20*s), kw['D'][1]+rng.normal(0, 20*s))
    for nm, sd in (('phi', 4), ('sp', 10), ('h', 6), ('s0', 10), ('gy', 10)): k[nm] = kw[nm] + rng.normal(0, sd*s)
    k['wr'] = float(np.clip(kw['wr'] + rng.normal(0, 2*s), 26, 34)); k['gy'] = max(k['gy'], 60.0); k['s0'] = max(k['s0'], 40.0); return k
if __name__ == '__main__':
    seed, ci = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(seed); R, r0, w, C = L.entries()
    best = CAND[ci]; bs = Rl.evalk(best, C)[0]; t0 = time.time(); print('start %.3f' % bs)
    while time.time() - t0 < 200:
        k = jig(rng, best); e = Rl.evalk(k, C)
        if e is not None and e[0] > bs: best, bs = k, e[0]; print('%.4f' % bs, flush=True)
    print(json.dumps({a: (list(v) if isinstance(v, tuple) else v) for a, v in best.items()}))
