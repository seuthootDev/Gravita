# T96m 탐색(릴레이): 옛 Goal 웜홀(판정 26) → 출구 X0 → 자기장 쌍 n개 → 입구 → 출구 X1 → 쌍 n개 → … → Goal.
#  줄 k의 출구 X_k = X0 + k·D. 쌍 = 축 양옆 반대 회전(t96l). 사용: python t96m_relay.py <seed> <개수> [W] [rows] [n]
import sys, time, numpy as np, sim26 as S, t96m as K, t96m_lane as L

def relay(X, D, phi, rows, n, sp, h, cls, sgn, s0, gy, W=2400, H=756, wr=26.0):
    a = np.radians(phi); u = np.array([np.cos(a), np.sin(a)]); nr = np.array([-u[1], u[0]]); lay = K.old_lay()
    X = np.array(X, float); D = np.array(D, float); P = []; Wm = list(lay['worm']); prev = K.OLDG
    for k in range(rows):
        xk = X + k*D; i = len(Wm)
        Wm += [dict(p=tuple(map(float, prev)), partner=i+1, off=(0.0, 0.0), r=26.0 if k == 0 else wr), dict(p=(float(xk[0]), float(xk[1])), partner=i, off=(0.0, 0.0))]
        c = xk.copy()
        for j in range(n):
            c = c + u*(s0 if j == 0 else sp)
            P.append(dict(p=tuple(np.round(c + nr*h, 1)), cls=cls, ab='mag', spin=int(sgn)))
            P.append(dict(p=tuple(np.round(c - nr*h, 1)), cls=cls, ab='mag', spin=int(-sgn)))
        prev = tuple(np.round(c + u*gy, 1))
    Wm[2]['p'] = K.OLDG
    lay['worm'] = Wm; lay['G'] = (float(round(prev[0])), float(round(prev[1]))); lay['planets'] = lay['planets'] + P; lay['wb'] = (0, 0, W, H)
    return lay

def ok_geom(lay, W, H):
    if not L.ok_geom(lay, W, H): return False
    pts = [p['p'] for p in lay['planets'][2:]]; ws = [w['p'] for w in lay['worm'][3:]]
    for i, a in enumerate(pts):  # 행성끼리 몸체 + 여유
        for b in pts[i+1:]:
            if np.hypot(a[0]-b[0], a[1]-b[1]) < 2*S.PLANET[lay['planets'][2]['cls']][0] + 40: return False
        for b in ws + [lay['G']]:
            if np.hypot(a[0]-b[0], a[1]-b[1]) < S.PLANET[lay['planets'][2]['cls']][0] + 45: return False
    for b in ws:
        if b[0] < 1480 or not (40 <= b[1] <= H-40) or b[0] > W-40: return False
    return True

def rnd(rng, W, rows, n):  # 줄은 나란히: D = 축 수직 간격 dsep + 축 방향 밀림
    phi = rng.uniform(110, 250); a = np.radians(phi); u = np.array([np.cos(a), np.sin(a)]); nr = np.array([-u[1], u[0]])
    h = rng.uniform(70, 125); dsep = rng.choice([-1, 1])*rng.uniform(2*h+100, 2*h+200); D = nr*dsep + u*rng.uniform(-150, 150)
    return dict(X=(rng.uniform(1750, W-60), rng.uniform(60, 700)), D=tuple(D), phi=phi, rows=rows, n=n, sp=rng.uniform(95, 170), h=h, cls=0,
                sgn=int(rng.choice([-1, 1])), s0=rng.uniform(40, 130), gy=rng.uniform(60, 140), W=W, wr=rng.uniform(26, 40))

def evalk(kw, C, maxf=K.LF+3000):
    lay = relay(**kw)
    if not ok_geom(lay, kw['W'], 756): return None
    q = K.run(lay, C, maxf=maxf); return float((q['res'] == 1).mean()), q

if __name__ == '__main__':
    seed, cnt = int(sys.argv[1]), int(sys.argv[2]); W = int(sys.argv[3]) if len(sys.argv) > 3 else 2400
    rows = int(sys.argv[4]) if len(sys.argv) > 4 else 3; n = int(sys.argv[5]) if len(sys.argv) > 5 else 2
    rng = np.random.default_rng(seed); R, r0, w, C = L.entries(); t0 = time.time(); best = []
    for i in range(cnt):
        kw = rnd(rng, W, rows, n); e = evalk(kw, C)
        if e is None: continue
        best.append((e[0], kw))
        if time.time() - t0 > 230: break
    best.sort(key=lambda t: -t[0])
    for t in best[:8]:
        print('goal %.3f' % t[0], {k: (round(v, 1) if isinstance(v, float) else (tuple(round(x) for x in v) if isinstance(v, tuple) else v)) for k, v in t[1].items()})
    print('tried', len(best), 'time %.0f' % (time.time()-t0))
