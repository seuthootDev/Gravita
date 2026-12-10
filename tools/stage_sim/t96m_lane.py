# T96m 탐색: 옛 Goal 웜홀(판정 26) → 출구 X → 자기장 행성 쌍 n줄(축 phi, 간격 sp, 축에서 ±h, 반대 회전) → Goal(축 거리 gy).
#  사용: python t96m_lane.py <seed> <개수> [W]
import sys, time, numpy as np, sim26 as S, t96m as K

def lane(X, phi, n, sp, h, cls, sgn, s0, gy, W=2200, H=756, bend=0.0):
    a = np.radians(phi); X = np.array(X, float); lay = K.old_lay()
    lay['worm'] = lay['worm'] + [dict(p=K.OLDG, partner=3, off=(0.0, 0.0), r=26.0), dict(p=(float(X[0]), float(X[1])), partner=2, off=(0.0, 0.0))]
    P = []; c = X.copy()
    for i in range(n):
        u = np.array([np.cos(a), np.sin(a)]); nr = np.array([-u[1], u[0]])
        c = c + u*(s0 if i == 0 else sp)
        P.append(dict(p=tuple(np.round(c + nr*h, 1)), cls=cls, ab='mag', spin=int(sgn)))
        P.append(dict(p=tuple(np.round(c - nr*h, 1)), cls=cls, ab='mag', spin=int(-sgn)))
        a += np.radians(bend)
    u = np.array([np.cos(a), np.sin(a)]); g = c + u*gy
    lay['G'] = (float(round(g[0])), float(round(g[1]))); lay['planets'] = lay['planets'] + P; lay['wb'] = (0, 0, W, H)
    return lay

def ok_geom(lay, W, H, xmin=1480):  # 퍼즐 길 x 99.9% ≤ 1395 → 자기장 행성 영향권 왼쪽 끝 ≥ 1420
    for p in lay['planets'][2:]:
        x, y = p['p']; b = S.PLANET[p['cls']][0]
        if x - S.PLANET[p['cls']][1] < 1420 or y < b + 10 or x > W - b - 10 or y > H - b - 10: return False
    gx, gy = lay['G']
    return xmin <= gx <= W - 40 and 40 <= gy <= H - 40

def rnd(rng, W):
    return dict(X=(rng.uniform(1950, W-60), rng.uniform(80, 680)), phi=rng.uniform(110, 250), n=4, sp=rng.uniform(100, 200), h=rng.uniform(60, 140),
                cls=int(rng.integers(0, 2)), sgn=int(rng.choice([-1, 1])), s0=rng.uniform(20, 150), gy=rng.uniform(60, 160), bend=rng.uniform(-10, 10), W=W)

def entries():
    R, r0 = K.old_sets(); w = np.where(r0['res'] == 1)[0]
    return R, r0, w, K.clip(R[w], r0['fr'][w])

def evalk(kw, C, maxf=K.LF+3000):
    lay = lane(**kw)
    if not ok_geom(lay, kw['W'], 756): return None
    q = K.run(lay, C, maxf=maxf); win = q['res'] == 1
    return float(win.mean()), q

def puzzle_check(lay, maxf=K.LF+4000):
    R, old = K.old_sets(); n = K.run(lay, R, maxf=maxf)
    return dict(new_win=int(((n['res'] == 1) & (old['res'] != 1)).sum()), lost_win=int(((n['res'] != 1) & (old['res'] == 1)).sum()),
                new_endless=int(((n['res'] == 0) & (old['res'] != 0)).sum()), endless_old=int((old['res'] == 0).sum()))

if __name__ == '__main__':
    seed, cnt = int(sys.argv[1]), int(sys.argv[2]); W = int(sys.argv[3]) if len(sys.argv) > 3 else 2200
    rng = np.random.default_rng(seed); R, r0, w, C = entries()
    t0 = time.time(); best = []
    for i in range(cnt):
        kw = rnd(rng, W); e = evalk(kw, C)
        if e is None: continue
        best.append((e[0], kw))
        if time.time() - t0 > 230: break
    best.sort(key=lambda t: -t[0])
    for t in best[:8]:
        print('goal %.3f' % t[0], {k: (round(v, 1) if isinstance(v, float) else (tuple(round(x) for x in v) if isinstance(v, tuple) else v)) for k, v in t[1].items()})
    print('tried', len(best), 'time %.0f' % (time.time()-t0))
