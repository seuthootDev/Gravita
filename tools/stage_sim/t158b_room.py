# T158b 방 생성(이중 테서랙트 147, 달 없이 행성 하나). 방 1152x648, 밀기 = 진입 뒤 A(0..150, 3f)·길이 N(1..F).
# 답 = A·N 띠(가로·세로 ≥ 6f)로 닿고 방치는 아무 포인트도 안 닿음, 틀린 둘 = 답 밀기와 다른 밀기로 닿음(첫 접촉 기준). 방 비행 ≤ 360f.
# python t158b_room.py <seed> <secs> <F> [vmax] -> t158b_room_<seed>.json
import sys, time, json, numpy as np, sim42
RW, RH = 1152, 648; C = 24; NX, NY = RW//C, RH//C; HR = 44.0
def rand_cfg(r):
    e = (float(r.uniform(90, 220)), float(r.uniform(170, 480))); sp = float(r.uniform(110, 210)); a = float(r.uniform(-.6, .6))
    return dict(entry=e, vel=(sp*np.cos(a), sp*np.sin(a)), pc=(float(r.uniform(430, 760)), float(r.uniform(200, 450))), pcls=int(r.integers(1, 3)))
def runs(cfg, F, vmax):
    As = np.arange(0, 151, 3); Ns = np.arange(1, F + 1); AA, NN = [x.ravel() for x in np.meshgrid(As, Ns, indexing='ij')]
    A = np.r_[0, AA]; B = np.r_[0, AA + NN]
    lay = dict(ship=cfg['entry'], v0=cfg['vel'], wb=(0, 0, RW, RH), margin=60., vmax=vmax, planets=[dict(p=cfg['pc'], cls=cfg['pcls'])], fuel=F/60)
    o = sim42.run(lay, A, B, L=0, maxf=360, trace=True)
    xs = np.array([t[0] for t in o['tr']]); ys = np.array([t[1] for t in o['tr']]); T = len(xs)
    lim = np.where(o['fr'] > 0, o['fr'], T); alive = np.arange(T)[:, None] < lim[None, :]
    return As, Ns, xs, ys, alive
def first_hit(xs, ys, alive, P):  # 포인트 P마다 첫 접촉 프레임(없으면 big)
    out = []
    for p in P:
        h = alive & (np.hypot(xs - p[0], ys - p[1]) < HR); f = np.where(h.any(0), h.argmax(0), 10**6); out.append(f)
    return np.array(out)
def judge(cfg, As, Ns, xs, ys, alive, P):
    f = first_hit(xs, ys, alive, P); k = np.where(f.min(0) < 10**6, f.argmin(0), -1)
    return k  # [0] = 방치
def band(m):  # m[A, N] bool -> 가장 큰 칸 주변 최소 띠(A·N, f)
    if not m.any(): return 0, 0
    best = (0, 0)
    for i, j in zip(*np.where(m)):
        a = 0; ii = i
        while ii < m.shape[0] and m[ii, j]: ii += 1
        i0 = i
        while i0 >= 0 and m[i0, j]: i0 -= 1
        a = (ii - i0 - 1)*3; jj = j
        while jj < m.shape[1] and m[i, jj]: jj += 1
        j0 = j
        while j0 >= 0 and m[i, j0]: j0 -= 1
        n = jj - j0 - 1
        if min(a, n) > min(best): best = (a, n)
    return best
def score(cfg, F, vmax):
    As, Ns, xs, ys, alive = runs(cfg, F, vmax); T = xs.shape[0]
    X, Y = np.meshgrid((np.arange(NX)+.5)*C, (np.arange(NY)+.5)*C, indexing='ij'); X = X.ravel(); Y = Y.ravel()
    e = cfg['entry']; pc = cfg['pc']
    ok = (X > 70) & (X < RW-70) & (Y > 90) & (Y < RH-70) & (np.hypot(X-e[0], Y-e[1]) > 200) & (np.hypot(X-pc[0], Y-pc[1]) > 130)
    hit = np.zeros((len(X), xs.shape[1]), bool)
    for t in range(0, T, 2):
        a = alive[t]; hit[:, a] |= np.hypot(X[:, None] - xs[t, a][None], Y[:, None] - ys[t, a][None]) < HR
    idle = hit[:, 0]; H = hit[:, 1:].reshape(len(X), len(As), len(Ns)); n = H.sum((1, 2))
    cand = np.where(ok & ~idle & (n >= 20))[0]
    if len(cand) < 3: return None
    best = None
    for c in cand[np.argsort(-n[cand])][:60]:
        m = H[c]; fr = m.mean()
        if not (.12 <= fr <= .45): continue
        bw = band(m)
        if min(bw) < 6: continue
        oth = ok & ~idle & (np.hypot(X - X[c], Y - Y[c]) > 220)
        s_out = (H[:, ~m].sum(1))*oth; s_out = np.where((H[:, m].sum(1) <= 2), s_out, 0)
        i1 = int(np.argmax(s_out)); s2 = np.where(np.hypot(X - X[i1], Y - Y[i1]) > 220, s_out, 0); i2 = int(np.argmax(s2))
        if s_out[i1] < 6 or s2[i2] < 6: continue
        P = [(X[c], Y[c]), (X[i1], Y[i1]), (X[i2], Y[i2])]; k = judge(cfg, As, Ns, xs, ys, alive, P)
        if k[0] != -1: continue
        kk = k[1:].reshape(len(As), len(Ns)); ma = kk == 0; bw2 = band(ma)
        if min(bw2) < 6 or (kk == 1).sum() < 6 or (kk == 2).sum() < 6: continue
        s = min(bw2) * min(1, ma.mean()/.25) * min((kk == 1).sum(), (kk == 2).sum(), 30)/30
        if best is None or s > best['s']: best = dict(s=float(s), P=[[float(a), float(b)] for a, b in P], fr=float(ma.mean()), bw=list(map(int, bw2)), n1=int((kk == 1).sum()), n2=int((kk == 2).sum()))
    return best
if __name__ == '__main__':
    seed, secs, F = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); vmax = float(sys.argv[4]) if len(sys.argv) > 4 else 437.
    r = np.random.default_rng(seed); t0 = time.time(); k = 0; out = []
    while time.time() - t0 < secs:
        cfg = rand_cfg(r); b = score(cfg, F, vmax); k += 1
        if b: b['cfg'] = cfg; b['F'] = F; out.append(b)
    out.sort(key=lambda o: -o['s']); json.dump(out[:16], open(f't158b_room_{seed}.json', 'w')); print('tried', k, 'hits', len(out))
    for o in out[:6]: print(round(o['s'], 2), round(o['fr'], 2), o['bw'], o['n1'], o['n2'], o['P'], o['cfg']['pcls'])
