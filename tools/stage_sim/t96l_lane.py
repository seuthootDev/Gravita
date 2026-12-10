# T96l 탐색: 옛 Goal 웜홀(판정 26) → 출구 X(넓힌 맵 오른쪽 아래) → 자기장 행성 쌍 n줄(축 phi, 쌍 간격 sp, 축에서 몸체 중심 h,
#  한 쌍 = 양쪽 반대 회전) → Goal(축 거리 gy). 사용: python t96l_lane.py <seed> <개수> | grid
import sys, time, numpy as np, sim26 as S, t96l as K

def lane(X, phi, n, sp, h, cls, sgn, s0, gy, W=1900, H=648, bend=0.0, cap=None):
    u0 = np.radians(phi); X = np.array(X, float); lay = K.old_lay()
    lay['worm'] = [dict(p=(984, 336), partner=1, off=(0.0, 0.0), r=26.0), dict(p=(float(X[0]), float(X[1])), partner=0, off=(0.0, 0.0))]
    P = []; c = X.copy(); a = u0; pts = []
    for i in range(n):
        u = np.array([np.cos(a), np.sin(a)]); nr = np.array([-u[1], u[0]])
        c = c + u*(s0 if i == 0 else sp); pts.append(c.copy())
        # nr 쪽(축 오른쪽, 화면 y 아래 기준) 행성 spin = sgn, 반대쪽 = -sgn
        P.append(dict(p=tuple(np.round(c + nr*h, 1)), cls=cls, ab='mag', spin=int(sgn)))
        P.append(dict(p=tuple(np.round(c - nr*h, 1)), cls=cls, ab='mag', spin=int(-sgn)))
        a += np.radians(bend)
    u = np.array([np.cos(a), np.sin(a)])
    g = c + u*gy; lay['G'] = (float(round(g[0])), float(round(g[1])))
    lay['planets'] = lay['planets'] + P; lay['wb'] = (0, 0, W, H)
    return lay

def ok_geom(lay, W, H):
    for p in lay['planets'][1:]:
        x, y = p['p']; b = S.PLANET[p['cls']][0]
        if x < b + 10 or y < b + 10 or x > W - b - 10 or y > H - b - 10: return False
    gx, gy = lay['G']
    return 40 <= gx <= W - 40 and 40 <= gy <= H - 40

def rnd(rng):
    n = 4; cls = int(rng.integers(0, 2)); sp = rng.uniform(110, 200); h = rng.uniform(60, 140)
    return dict(X=(rng.uniform(1180, 1350), rng.uniform(450, 610)), phi=rng.uniform(-40, 0), n=n, sp=sp, h=h, cls=cls,
                sgn=int(rng.choice([-1, 1])), s0=rng.uniform(40, 150), gy=rng.uniform(60, 160), bend=rng.uniform(-6, 6))

def evalk(kw, o, w, Bc, maxf=K.LF+3000):
    lay = lane(**kw)
    if not ok_geom(lay, kw.get('W', 1900), kw.get('H', 648)): return None
    q = S.run(lay, o['A'][w], Bc, L=K.LF, maxf=maxf); win = q['res'] == 1
    return float(win.mean()), float(np.median(q['mag_f'][win])) if win.any() else 0.0, q

def puzzle_check(lay, maxf=K.LF+4000):
    o = K.old_sets(); n = S.run(lay, o['A'], o['B'], L=K.LF, maxf=maxf); old = o['r0']
    return dict(new_win=int(((n['res'] == 1) & (old['res'] != 1)).sum()), lost_win=int(((n['res'] != 1) & (old['res'] == 1)).sum()),
                new_endless=int(((n['res'] == 0) & (old['res'] != 0)).sum()), endless_old=int((old['res'] == 0).sum()))

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1].isdigit():
    seed, cnt = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(seed)
    o = K.old_sets(); r0 = o['r0']; w = np.where(r0['res'] == 1)[0]; Bc = np.minimum(o['B'][w], r0['fr'][w])
    t0 = time.time(); best = []
    for i in range(cnt):
        kw = rnd(rng); e = evalk(kw, o, w, Bc)
        if e is None: continue
        best.append(e[:2] + (kw,))
        if time.time() - t0 > 240: break
    best.sort(key=lambda t: -t[0])
    top = []
    for t in best[:8]:
        pc = puzzle_check(lane(**t[2])); top.append(t)
        print('goal %.3f magf %.0f' % t[:2], pc, {k: (round(v, 1) if isinstance(v, float) else v) for k, v in t[2].items()})
    print('tried', len(best), 'time %.0f' % (time.time()-t0))
