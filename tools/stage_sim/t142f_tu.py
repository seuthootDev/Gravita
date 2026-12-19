# T142f 봉인탄 포대 국소 탐색: 고른 배치에서 포대만 다시 놓아 "출구 뒤 밀기 시작" 판단이 생기게(포대가 막는 좋은 승리 20~60%).
# python t142f_tu.py <src.json> <idx> <seed> <secs> → t142f_tu_<seed>.json
import sys, os, json, time, copy, numpy as np, sim37, t142f_g as g
src, idx, seed, secs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
l0 = json.load(open(src))[idx][1]; r = np.random.default_rng(seed); st = (6, 6, 3)
def goodm(l):
    ax, o, ex = g.lattice(l, st); W = o['res'] == 1
    return W, W & (o['board'] >= 0) & (o['frost'] > 0) & ~W[:, :, :1], ex
base = copy.deepcopy(l0); base['turret'] = []
W0, G0, ex = goodm(base)
i, j, k = np.unravel_index(np.argmax(np.where(G0, 1, 0)*0 + G0), G0.shape)  # 아무 좋은 칸
Li = int(np.argmax(G0.any(axis=(1, 2)))); A_i, N_i = np.argwhere(G0[Li])[len(np.argwhere(G0[Li]))//2]
L0 = int(Li*st[0]); ef = int(ex[Li]) - L0; a = int(A_i*st[1]); N = int(N_i*st[2])
q, xy = g.tr(base, L0, L0 + ef + a, N, maxf=L0 + 1300); n = len(xy) - 2
qb, xb = g.tr(base, L0, maxf=L0 + 1300)
print('base G', int(G0.sum()), 'Lw', round(float(G0.any(axis=(1, 2)).mean()), 3), 'sol', L0, ef, a, N, flush=True)
best = []; t0 = time.time()
while time.time() - t0 < secs:
    k_ = int(r.integers(ef + 3, min(n, ef + a + N + 70))); off = g.side(r)*g.U(r, 110, 260)
    pt_, _d = g.perp_pt(xy, k_, off)
    if not g.inside(pt_, 40) or not g.far(base, pt_, 110): continue
    dmin = min(float(np.hypot(*(xy - pt_).T).min()), float(np.hypot(*(xb - pt_).T).min()))
    if dmin < 80: continue
    to = xy[k_] - pt_; aim = float(np.degrees(np.arctan2(to[1], to[0])))
    l = copy.deepcopy(base)
    l['turret'] = [dict(p=g.rd(pt_), kind='shell', aim=round(aim, 1), reach=round(float(np.hypot(*to)) + g.U(r, 40, 140), 1),
                        period=g.PER, phase=round(g.U(r, 0, 3), 2))]
    W, G, _ = goodm(l)
    if W[:, :, 0].any(): continue
    s = dict(G=int(G.sum()), blk=round(1 - G.sum()/max(G0.sum(), 1), 3), Lw=round(float(G.any(axis=(1, 2)).mean()), 3), d=round(g.depth(G, st), 1))
    s['score'] = s['d']**2*min(s['blk'], 0.5)*(1.0 if 0.1 <= s['Lw'] <= 0.4 else 0.2)
    print(s, flush=True)
    best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:10], open(f't142f_tu_{seed}.json', 'w'), default=float)
