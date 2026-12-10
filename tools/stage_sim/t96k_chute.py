# T96k 탐색 2: 옛 Goal 웜홀 → 출구 X(넓힌 맵) = 반사판 홈통(양 벽 + 바닥 판) 바닥. 홈통 밖 양옆에 화염·얼음 행성 줄,
#  두 영역이 홈통 안에서 겹쳐 김 길. Goal = 홈통 위쪽 안. 사용: python t96k_chute.py <seed> <개수>
import sys, time, numpy as np, sim26 as S, t96k as K

def chute(X, phi, w, Lc, n, sp, gapf, gapi, cf, ci, alt, s0, gy, bot=30.0, off=(0.0, 0.0), cap=False):
    """X = 웜홀 출구, phi = 홈통 축(도, 위 = -90), w = 폭, Lc = 길이(X 아래 bot부터), n 쌍, sp 간격, s0 첫 쌍(X에서 축 거리),
    gapf/gapi = 벽에서 몸체 표면까지 틈, gy = Goal 축 거리."""
    u = np.array([np.cos(np.radians(phi)), np.sin(np.radians(phi))]); nr = np.array([-u[1], u[0]])
    X = np.array(X, float); lay = K.old_lay()
    lay['worm'] = [dict(p=(84, 300), partner=1, off=tuple(off), r=26.0), dict(p=(float(X[0]), float(X[1])), partner=0, off=(0.0, 0.0))]
    b0 = X - u*bot; mid = b0 + u*Lc/2
    ang = float(np.radians(phi))
    R = [dict(p=tuple(np.round(mid + nr*w/2, 1)), ang=ang, len=float(Lc)), dict(p=tuple(np.round(mid - nr*w/2, 1)), ang=ang, len=float(Lc)),
         dict(p=tuple(np.round(b0, 1)), ang=ang + np.pi/2, len=float(w + 8))]
    if cap: R.append(dict(p=tuple(np.round(b0 + u*Lc, 1)), ang=ang + np.pi/2, len=float(w + 8)))
    lay['refl'] = R
    B = {0: 40.0, 1: 50.0, 2: 62.0}; P = []
    for i in range(n):
        c = X + u*(s0 + i*sp); side = (1 if i % 2 == 0 else -1) if alt else 1
        P.append(dict(p=tuple(np.round(c + side*nr*(w/2 + gapf + B[cf]), 1)), cls=cf, ab='fire'))
        P.append(dict(p=tuple(np.round(c - side*nr*(w/2 + gapi + B[ci]), 1)), cls=ci, ab='ice'))
    lay['planets'] = lay['planets'] + P
    g = X + u*gy; lay['G'] = (float(round(g[0])), float(round(g[1])))
    xs = [p['p'][0] for p in P] + [g[0]]
    lay['wb'] = (0, 0, int(np.ceil((max(xs)+200)/8)*8), 648)
    return lay

def rnd(rng):
    w = rng.uniform(36, 90); n = int(rng.integers(2, 5)); sp = rng.uniform(80, 150); s0 = rng.uniform(20, 120)
    Lc = s0 + (n-1)*sp + rng.uniform(40, 160)
    kw = dict(X=(rng.uniform(1300, 1450), rng.uniform(430, 600)), phi=rng.uniform(-110, -60), w=w, Lc=Lc, n=n, sp=sp,
              gapf=rng.uniform(4, 30), gapi=rng.uniform(4, 30), cf=int(rng.integers(0, 3)), ci=int(rng.integers(0, 3)), alt=bool(rng.random() < 0.5),
              s0=s0, gy=rng.uniform(0.5, 1.0)*(Lc - 30), bot=rng.uniform(25, 60))
    return kw

def evalk(kw, o, w, Bc, maxf=K.LF+3000):
    lay = chute(**kw)
    if min(p['p'][1] for p in lay['planets']) < 20 or lay['G'][1] < 30: return None
    q = S.run(lay, o['A'][w], Bc, L=K.LF, maxf=maxf); win = q['res'] == 1; base = (o['A'][w]-K.LF) < 20
    st = float(np.median(q['steam_f'][win])) if win.any() else 0.0
    return float(win.mean()), float(win[base].mean()), float(win[~base].mean()), st, q

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1].isdigit():
    seed, cnt = int(sys.argv[1]), int(sys.argv[2]); rng = np.random.default_rng(seed)
    o = K.old_sets(); r0 = o['r0']; w = np.where(r0['res'] == 1)[0]; Bc = np.minimum(o['B'][w], r0['fr'][w])
    t0 = time.time(); best = []
    for i in range(cnt):
        kw = rnd(rng); e = evalk(kw, o, w, Bc)
        if e is None: continue
        best.append(e[:4] + (kw,))
        if time.time() - t0 > 270: break
    best.sort(key=lambda t: (-t[0], -t[3]))
    print('tried', len(best), 'time %.0f' % (time.time()-t0))
    for t in best[:10]: print('all %.3f base %.3f late %.3f steam %.0f' % t[:4], {k: (round(v, 1) if isinstance(v, float) else v) for k, v in t[4].items()})

def puzzle_check(lay, maxf=K.LF+4000):
    o = K.old_sets(); n = S.run(lay, o['A'], o['B'], L=K.LF, maxf=maxf); r0 = o['r0']
    old = S.run(K.old_lay(), o['A'], o['B'], L=K.LF, maxf=maxf)
    return dict(new_win=int(((n['res'] == 1) & (old['res'] != 1)).sum()), lost_win=int(((n['res'] != 1) & (old['res'] == 1)).sum()),
                new_endless=int(((n['res'] == 0) & (old['res'] != 0)).sum()), endless_old=int((old['res'] == 0).sum()))

if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] == 'grid':
    o = K.old_sets(); r0 = o['r0']; w = np.where(r0['res'] == 1)[0]; Bc = np.minimum(o['B'][w], r0['fr'][w])
    out = []
    for X in ((1360, 520), (1360, 480), (1400, 540)):
        for wd in (40, 48, 56):
            for n, sp in ((3, 120), (4, 100), (4, 120), (5, 100)):
                for cf, ci in ((0, 0), (1, 1), (1, 0)):
                    for gap in (8, 16, 24):
                        s0 = 30; Lc = s0 + (n-1)*sp + 120
                        for gyf in (0.6, 0.75, 0.9):
                            kw = dict(X=X, phi=-90.0, w=wd, Lc=Lc, n=n, sp=sp, gapf=gap, gapi=gap, cf=cf, ci=ci, alt=True, s0=s0, gy=round(gyf*(Lc-30)), bot=40)
                            e = evalk(kw, o, w, Bc)
                            if e and e[0] >= 0.99: out.append((e[0], e[3], kw))
    out.sort(key=lambda t: (-t[0], -t[1])); print('n ok', len(out))
    for t in out[:15]: print('%.3f steam %.0f' % t[:2], t[2])
