# T127e Stage 85 탐색(sim32). 사용: python t127e.py m2 <seed> <초> | ev2 <파일>
#  본 맵 2(퍼즐 쪽) = 출발 + 출발 직선 위 충전 정거장 + 행성(휘는 호). 계획 = 출발과 함께 N1 → 급유 프레임 + 1 + D2부터 N2.
#  좋은 칸(= 오렌지 웜홀 입구 자리) = 정거장 켬 WIN 많고, 정거장 끔(한 번 밀기 N 전부, 연료 증가 포함) 0, 방치 0, 꾹(N2 끝까지) 적음.
#  레이저는 나중에(t127ex) — 출발 L 창만 가르므로 여기서는 L = 0.
import sys, time, json, numpy as np
import sim32

W, H = 1152, 756       # 퍼즐 쪽(큰 맵 왼쪽). 피날레 쪽은 x > 1152.
C = 24; NX, NY = W // C, H // C


def rand_m2(rng):
    ship = (float(rng.uniform(80, 200)), float(rng.uniform(160, 600)))
    sp = rng.uniform(90, 150); an = np.radians(rng.uniform(-35, 35))
    v0 = (float(sp*np.cos(an)), float(sp*np.sin(an)))
    d = np.array([np.cos(an), np.sin(an)]); nrm = np.array([-d[1], d[0]])
    ch = np.array(ship) + d*rng.uniform(120, 200)
    cls = int(rng.choice([1, 2]))
    pm = np.array(ship) + d*rng.uniform(380, 620) + nrm*rng.uniform(70, 160)*rng.choice([-1, 1])
    if not (120 < pm[0] < W-100 and 120 < pm[1] < H-120): return None
    fuel = float(rng.choice([0.5, 0.6, 0.7]))
    return dict(ship=ship, v0=v0, wb=(0, 0, 1728, H), fuel=fuel, charger=[(float(ch[0]), float(ch[1]))],
                planets=[dict(p=(float(pm[0]), float(pm[1])), cls=cls)])


def plans(F, s1=2, sd=15, s2=2):
    P = [(n1, d2, n2) for n1 in range(0, F+1, s1) for d2 in range(0, 61, sd) for n2 in range(1, F+1, s2)]
    return np.array(P)


def run2(lay, P, maxf=800, trace=False, **kw):
    """두 번 밀기: 첫 run으로 급유 프레임을 재고, 둘째 run = A2 = 급유 + 1 + D2."""
    n1 = P[:, 0]; o1 = sim32.run(lay, np.zeros(len(P)), n1, maxf=300, **kw)
    cf = o1['charge_f']
    a2 = np.where(cf >= 0, cf + 1 + P[:, 1], 10**6)
    return sim32.run(lay, np.zeros(len(P)), n1, A2=a2, B2=a2 + P[:, 2], maxf=maxf, trace=trace, **kw), cf


def visit(o, n):
    tr = o['tr']; xs = np.array([t[0] for t in tr]); ys = np.array([t[1] for t in tr])
    T = len(tr); lim = np.where(o['res'] == 0, T, np.minimum(o['fr'], T))
    m = np.zeros((n, NX, NY), bool)
    ok = np.arange(T)[:, None] < lim[None, :]
    cx = np.clip((xs // C).astype(int), 0, NX-1); cy = np.clip((ys // C).astype(int), 0, NY-1)
    inside = ok & (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
    for e in range(n):
        s = inside[:, e]; m[e, cx[s, e], cy[s, e]] = True
    d = m.copy()
    d[:, 1:] |= m[:, :-1]; d[:, :-1] |= m[:, 1:]; d[:, :, 1:] |= m[:, :, :-1]; d[:, :, :-1] |= m[:, :, 1:]
    return d


def score(lay):
    F = int(round(lay['fuel']*60)); P = plans(F)
    o, cf = run2(lay, P, trace=True)
    if (cf < 0).mean() > 0.2: return 0, None, None
    on = visit(o, len(P)); c_on = on.sum(0)
    # 정거장 끔과 같은 뜻: 합 N1+N2 <= F(탱크 하나로 되는 계획)가 닿는 칸은 나쁨(합이 속력을 정함)
    bad = on[P[:, 0] + P[:, 2] <= F].any(0)
    As = np.arange(0, 181, 6); Ns = np.arange(1, F+1, 2)
    AA = np.repeat(As, len(Ns)); NN = np.tile(Ns, len(As))
    ob = sim32.run(lay, AA, AA+NN, maxf=800, trace=True, charger_on=False)
    bad |= visit(ob, len(AA)).any(0)
    for _ in range(2):   # 판정 44px > 칸 팽창 → 나쁜 칸을 두 칸 더 넓힘
        b = bad.copy(); b[1:] |= bad[:-1]; b[:-1] |= bad[1:]; b[:, 1:] |= bad[:, :-1]; b[:, :-1] |= bad[:, 1:]; bad = b
    hold = on[(P[:, 0] + P[:, 2] >= 1.22*F) | (P[:, 2] >= F-2)].sum(0); tap = on[P[:, 0] + P[:, 2] <= F*0.5].sum(0)
    X, Y = np.meshgrid((np.arange(NX)+.5)*C, (np.arange(NY)+.5)*C, indexing='ij')
    far = (X > 620) & (X < W-60) & (Y > 70) & (Y < H-70) & (np.hypot(X-lay['planets'][0]['p'][0], Y-lay['planets'][0]['p'][1]) > 110)
    good = (~bad) & far & (hold <= 0.15*c_on) & (tap <= 0.1*c_on) & (c_on >= 25)
    sc = np.where(good, c_on, 0); i = np.unravel_index(np.argmax(sc), sc.shape)
    return int(sc[i]), ((i[0]+.5)*C, (i[1]+.5)*C), len(P)


def m2(seed, secs):
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        lay = rand_m2(rng)
        if lay is None: continue
        k += 1; s, g, n = score(lay)
        if s >= 25:
            print('HIT', s, n, json.dumps(dict(lay=lay, E=g)), flush=True)
    print('tried', k)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'm2': m2(int(a[1]), float(a[2]))


def pl_item(lay, it):
    ps = [dict(q) for q in lay['planets']]; ps[0]['item'] = it; return dict(lay, planets=ps)


def ev2(lay, E, quiet=False):
    """정밀: N1 0..F × D2 0..90(5) × N2 1..F, Goal = 입구 E(판정 44)."""
    F = int(round(lay['fuel']*60)); lg = dict(lay, G=tuple(E))
    P = np.array([(n1, d2, n2) for n1 in range(0, F+1) for d2 in range(0, 91, 5) for n2 in range(1, F+1)])
    o, cf = run2(lg, P); w = o['res'] == 1
    out = dict(win=int(w.sum()), n=len(P), cf=(int(cf.min()), int(cf.max())))
    out['hold'] = int(w[P[:, 2] >= F-1].sum()); out['n2_0win'] = 0
    As = np.arange(0, 121, 2); Ns = np.arange(0, int(F*1.5)+1)
    AA = np.repeat(As, len(Ns)); NN = np.tile(Ns, len(As))
    out['ch_off'] = int((sim32.run(lg, AA, AA+NN, maxf=900, charger_on=False)['res'] == 1).sum())
    out['ch_off_boost'] = int((sim32.run(lg, AA, AA+NN, maxf=900, charger_on=False, ship_items=('fuel_boost',))['res'] == 1).sum())
    out['one_push'] = int((sim32.run(lg, AA, AA+NN, maxf=900)['res'] == 1).sum())
    for it in ('gravity_up', 'gravity_down', 'gravity_off'):
        out[it] = int((run2(pl_item(lg, it), P)[0]['res'] == 1).sum())
    out['boost'] = int((run2(lg, P, ship_items=('fuel_boost',))[0]['res'] == 1).sum())
    out['idle'] = int(sim32.run(lg, [0], [0], maxf=900)['res'][0])
    print(out)
    if not quiet:
        tab = w.reshape(F+1, 19, F)
        for n1 in range(0, F+1, 3):
            row = []
            for di in range(0, 19, 3):
                ns = np.arange(1, F+1)[tab[n1, di]]
                row.append('%d:%s' % (di*5, ('%d-%d' % (ns.min(), ns.max())) if len(ns) else '-'))
            print('  N1 %2d ' % n1, ' '.join(row))
    return w, P, out


if __name__ == '__main__' and sys.argv[1] == 'ev2':
    for line in open(sys.argv[2], encoding='utf-8'):
        if not line.startswith('HIT'): continue
        s = int(line.split()[1])
        if s < int(sys.argv[3]): continue
        d = json.loads(line[line.index('{'):]); print('==', line[:14].strip(), d['E'])
        ev2(d['lay'], d['E'], quiet=len(sys.argv) > 4)
