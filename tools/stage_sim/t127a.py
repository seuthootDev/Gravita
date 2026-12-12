# T127a Stage 81 탐색(sim32). 사용: python t127a.py m2 <seed> <초>   — 본 맵 2(반사판 퍼즐) 배치 무작위 + 24px Goal 칸 지도
#  본 맵 2 = 출발 + 행성 M(벽) + 오렌지 반사판(답). 좋은 칸 = 반사판 켬 WIN 많고 반사판 끔·중력 끔 0, 방치·꾹(A 0)·톡 0.
import sys, time, json, numpy as np
import sim32

C = 24
W, H = 1152, 648
NX, NY = W // C, H // C


def grid(fuelF, As=range(0, 151, 3), Nst=2):
    Ns = list(range(2, fuelF + 1, Nst))
    AA = np.array([a for a in As for n in Ns]); NN = np.array([n for a in As for n in Ns])
    return AA, NN


def cells(lay, AA, NN, L=0, maxf=900, **kw):
    """요소마다 지난 24px 칸(이웃 1칸 팽창) → bool [n, NX, NY]. 실패 전까지만."""
    A = np.r_[0, L + AA]; B = np.r_[0, L + AA + NN]
    o = sim32.run(lay, A, B, L=L, maxf=maxf, trace=True, **kw)
    tr = o['tr']; n = len(A)
    xs = np.array([t[0] for t in tr]); ys = np.array([t[1] for t in tr])  # [T, n]
    T = len(tr); lim = np.minimum(o['fr'] - L, T)
    m = np.zeros((n, NX, NY), bool)
    t_idx = np.arange(T)[:, None]
    ok = t_idx < lim[None, :]
    cx = np.clip((xs // C).astype(int), 0, NX - 1); cy = np.clip((ys // C).astype(int), 0, NY - 1)
    inside = ok & (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
    for e in range(n):
        s = inside[:, e]
        m[e, cx[s, e], cy[s, e]] = True
    d = m.copy()
    d[:, 1:, :] |= m[:, :-1, :]; d[:, :-1, :] |= m[:, 1:, :]; d[:, :, 1:] |= m[:, :, :-1]; d[:, :, :-1] |= m[:, :, 1:]
    return d, o


def rand_m2(rng):
    ship = (float(rng.uniform(80, 220)), float(rng.uniform(120, 530)))
    sp = rng.uniform(90, 170); an = np.radians(rng.uniform(-40, 40))
    v0 = (float(sp*np.cos(an)), float(sp*np.sin(an)))
    pm = (float(rng.uniform(430, 760)), float(rng.uniform(140, 510)))
    rf = (float(rng.uniform(300, 1050)), float(rng.uniform(80, 570)))
    if np.hypot(rf[0]-pm[0], rf[1]-pm[1]) < 140 or np.hypot(rf[0]-ship[0], rf[1]-ship[1]) < 200: return None
    ang = float(rng.uniform(-np.pi/2, np.pi/2))
    fuel = float(rng.choice([0.6, 0.75, 0.9, 1.0]))
    lay = dict(ship=ship, v0=v0, wb=(0, 0, W, H), fuel=fuel, planets=[dict(p=pm, cls=1)])
    return lay, dict(p=rf, ang=ang, len=120.0)


def score_m2(lay, rf):
    fuelF = int(round(lay['fuel']*60))
    AA, NN = grid(fuelF)
    on, oo = cells(dict(lay, refl=[rf]), AA, NN)
    off, _ = cells(lay, AA, NN)
    ng, _ = cells(dict(lay, refl=[rf]), AA, NN, grav=False)
    # 칸마다: 켬 요소 수(방치 제외), 끔 요소 수, 중력 끔 수, 방치
    c_on = on[1:].sum(0); c_off = off.sum(0); c_ng = ng.sum(0)
    idle = on[0]
    hold = on[1:][(AA == 0) & (NN == fuelF)].any(0) if ((AA == 0) & (NN == fuelF)).any() else np.zeros((NX, NY), bool)
    a0 = on[1:][AA == 0].sum(0)
    good = (c_off == 0) & (~idle) & (c_ng <= 0.25*c_on) & (a0 <= 0.1*c_on)
    # 가장자리·행성·반사판·출발 가까운 칸 빼기
    X, Y = np.meshgrid((np.arange(NX)+.5)*C, (np.arange(NY)+.5)*C, indexing='ij')
    pm = lay['planets'][0]['p']
    far = (X > 60) & (X < W-60) & (Y > 60) & (Y < H-60) & (np.hypot(X-pm[0], Y-pm[1]) > 110) & \
          (np.hypot(X-rf['p'][0], Y-rf['p'][1]) > 90) & (np.hypot(X-lay['ship'][0], Y-lay['ship'][1]) > 300)
    sx, sy = lay['ship']; dx, dy = X - sx, Y - sy; L2 = dx*dx + dy*dy
    t = np.clip(((pm[0]-sx)*dx + (pm[1]-sy)*dy)/L2, 0, 1)
    seg = np.hypot(sx + t*dx - pm[0], sy + t*dy - pm[1])
    behind = (seg < 80) & (t < 0.8) & (t > 0.2)   # Goal이 행성 뒤(출발 → Goal 직선이 행성을 지남)
    sc = np.where(good & far & behind, c_on, 0)
    i = np.unravel_index(np.argmax(sc), sc.shape)
    return int(sc[i]), ((i[0]+.5)*C, (i[1]+.5)*C), len(AA)


def m2(seed, secs):
    rng = np.random.default_rng(seed); t0 = time.time(); best = []
    k = 0
    while time.time() - t0 < secs:
        r = rand_m2(rng)
        if r is None: continue
        lay, rf = r; k += 1
        s, g, n = score_m2(lay, rf)
        if s >= 40:
            print('HIT', s, n, json.dumps(dict(lay=lay, rf=rf, G=g)), flush=True)
    print('tried', k)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'm2': m2(int(a[1]), float(a[2]))


def ev2(lay, rf, G, Amax=200, maxf=1200, verbose=True):
    """본 맵 2 정밀: A 0..Amax × N 1..fuelF (L 0). 반환 WIN 표 [A, N] (켬)."""
    fuelF = int(round(lay['fuel']*60))
    As = np.arange(0, Amax+1); Ns = np.arange(1, fuelF+1)
    AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    lg = dict(lay, G=G)
    def cnt(l, **kw):
        o = sim32.run(l, np.r_[0, AA], np.r_[0, AA+NN], L=0, maxf=maxf, **kw)
        return o
    on = cnt(dict(lg, refl=[rf])); off = cnt(lg); ng = cnt(dict(lg, refl=[rf]), grav=False)
    w = on['res'][1:] == 1
    tab = w.reshape(len(As), len(Ns))
    if verbose:
        used = (NN/fuelF)[w]
        print('WIN', w.sum(), '/', len(w), 'idle', int(on['res'][0]), 'refl_off', int((off['res'][1:] == 1).sum()),
              'grav_off', int((ng['res'][1:] == 1).sum()), 'A0', int(tab[0].sum()), 'hold', int(tab[:, -1].sum()),
              'tap(N<=2)', int(tab[:, :2].sum()), 'fuel70-95', int(((used >= .7) & (used <= .95)).sum()))
        rows = [(a, np.where(tab[a])[0]+1) for a in range(len(As)) if tab[a].any()]
        for a, ns in rows[::max(1, len(rows)//25)]:
            print('  A', a, 'N', ns.min(), '-', ns.max(), 'cnt', len(ns))
    return tab, on


if __name__ == '__main__' and sys.argv[1] == 'ev2':
    d = json.loads(sys.argv[2]); ev2(d['lay'], d['rf'], tuple(d['G']))


# ── Stage 81 확인(배치 = t127a_lay) ──
def lay_mod():
    import t127a_lay as Y; return Y


def tab2(lay, Ls=(0,), Amax=200, maxf=1200, **kw):
    fuelF = int(round(lay['fuel']*60*(1.5 if 'fuel_boost' in kw.get('ship_items', ()) else 1)))
    As = np.arange(0, Amax+1); Ns = np.arange(1, fuelF+1)
    AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    tot = np.zeros((len(As), len(Ns)), int)
    for L in Ls:
        o = sim32.run(lay, L+AA, L+AA+NN, L=L, maxf=maxf, **kw)
        tot += (o['res'] == 1).reshape(len(As), len(Ns))
    return tot, As, Ns


def summ():
    Y = lay_mod(); fuelF = int(round(Y.FUEL*60))
    w, As, Ns = tab2(Y.main2(Y.ANSWER)); W = w.sum()
    used = np.broadcast_to(Ns/fuelF, w.shape)
    print('answer WIN', W, '/', w.size, '| A0', w[0].sum(), 'hold', w[:, -1].sum(), 'tap', w[:, :2].sum(),
          'fuel70-95', w[(used >= .7) & (used <= .95)].sum())
    idle = sim32.run(Y.main2(Y.ANSWER), [0], [0], L=0, maxf=7200)
    print('main2 idle', CODE2.get(int(idle['res'][0])), int(idle['fr'][0]))
    for nm, lay, kw in [('refl_off', Y.main2(Y.ANSWER), dict(refl_on=False)), ('grav_off', Y.main2(Y.ANSWER), dict(grav=False)),
                        ('pm_off', dict(Y.main2(Y.ANSWER), planets=[dict(p, item='gravity_off') if i == 0 else p for i, p in enumerate(Y.main2(Y.ANSWER)['planets'])]), {}),
                        ('laser_off', dict(Y.main2(Y.ANSWER), turret=[dict(t, item='ability_off') for t in Y.TU]), {})]:
        x, _, _ = tab2(lay, **kw); print(' ', nm, x.sum())
    for a in range(0, len(As), 10):
        ns = Ns[w[a] > 0]
        print('  A', a, 'N', (ns.min(), ns.max(), len(ns)) if len(ns) else '-')


CODE2 = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 6: 'HAZARD', 15: 'LASER', 16: 'POINT', 17: 'CORE'}


def items81(lay2):
    s = [('none', None, {}), ('fuel_boost', None, dict(ship_items=('fuel_boost',))), ('shield', None, dict(ship_items=('shield',)))]
    for i, p in enumerate(lay2.get('planets', [])):
        if p['p'][0] > 1152: continue
        for it in ('gravity_up', 'gravity_down', 'gravity_off'):
            def fn(l, i=i, it=it):
                ps = [dict(q) for q in l['planets']]; ps[i]['item'] = it; return dict(l, planets=ps)
            s.append(('p%d_%s' % (i, it), fn, {}))
    s.append(('laser_off', lambda l: dict(l, turret=[dict(t, item='ability_off') for t in l['turret']]), {}))
    return s


def wrong81():
    import t126
    Y = lay_mod(); Ls = range(0, 240, 8); As = range(0, 240, 3); Ns = range(1, int(Y.FUEL*90)+2, 2)
    for k in range(3):
        lay2 = Y.main2(k); t0 = time.time()
        r = t126.wrong_grid(lay2, Ls, As, Ns, items81(lay2), maxf=1500)
        print('P%d' % k, 'answer' if k == Y.ANSWER else 'wrong', r, 'sum', sum(r.values()), '%.0fs' % (time.time()-t0), flush=True)


if __name__ == '__main__' and sys.argv[1] == 'sum': summ()
if __name__ == '__main__' and sys.argv[1] == 'wrong': wrong81()


def m1room():
    """본 맵 1 + 방: 출발 L 0..479 × 방 밀기(코어 frame부터 N, 지연 D) → 포인트 표."""
    Y = lay_mod(); m1 = Y.main1()
    s = ''; cf = {}
    for L in range(480):
        o = sim32.run(Y.main1(room=False), [L], [L], L=L, maxf=1200)
        s += '.' if o['res'][0] == 17 else 'x'; cf[L] = int(o['core_f'][0])
    print('main1 window', s.count('.'), '/480'); print(s)
    Ls = [L for L in range(480) if s[L] == '.']
    print('core_f - L', sorted(set(cf[L] - L for L in Ls)))
    L = 170; c = cf[L]
    for D in (0, 10, 20, 40):
        Ns = np.arange(0, 91)
        o = sim32.run(m1, np.r_[[L], np.full(len(Ns)-1, c + D)], np.r_[[L], c + D + Ns[1:]], L=L, maxf=2400)
        print('D%2d' % D, ''.join(str(int(p)) if r == 16 else {4: 'o', 2: 'p', 0: 't'}.get(int(r), '?') for r, p in zip(o['res'], o['pt'])))
    o = sim32.run(m1, [L], [L], L=L, maxf=7200); print('idle', CODE2[int(o['res'][0])], int(o['fr'][0]))


if __name__ == '__main__' and sys.argv[1] == 'm1': m1room()
