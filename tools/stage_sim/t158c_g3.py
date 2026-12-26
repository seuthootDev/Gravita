# T158c Stage 148 층 3 생성기(층 1·2 통과본 위에): ◆ 웜홀 입구 = 층 3 방치 다발(연사를 산 L) 위 · 출구 = 방치·웜홀 없는 길에서 먼 빈 곳
#  -> 출구 뒤 길 곁 강화 TGF(섬광 잠김이 밀기 시작 박자) -> Goal = 출구 뒤 밀기 다발이 가고 방치·웜홀 없는 길·허리케인 없는 길이 안 가는 칸.
# 블랙홀 A·B는 층 3에 없어서 층 1·2 창은 안 바뀜(허리케인·포대 고정). python t158c_g3.py <in.json> <idx> <seed> <secs> -> t158c_l3_<seed>.json
import sys, json, time, copy, os, math, numpy as np, t158c_g as g
V_ = np.array; FAIL = g.FAIL; HUX = float(os.environ.get('HUX', 320)); LW = np.arange(0, g.PER, 4)
def worm(l, a, b): return dict(l, WO=[g.rd(a), g.rd(b)])
def ent_frame(T, E):  # 출구에 나타난 첫 프레임(위치가 출구 22px 안)
    d = np.hypot(T[:, 0] - E[0], T[:, 1] - E[1]); k = np.nonzero(d < 24)[0]; return int(k[0]) if len(k) else -1
def far_mask(l, mode_l, c=40):  # 웜홀 없는 층 3 길(방치 + 밀기 다발)이 가는 칸(번짐 2)
    r = np.random.default_rng(1); t = g.tk(l, 3); n = 3000
    X = [r.integers(0, g.PER, n), r.integers(0, 400, n), r.integers(3, t + 1, n)]
    q = g.go(l, X, 3, 900, elB=None, trace=True); qi = g.go(l, [LW, 0, 0], 3, 900, elB=None, trace=True)
    return g.dil((g.dens_(q) > 0) | (g.dens_(qi) > 0), 2) > 0
def grid3(l, Am, sL=8, sA=8, sN=4, **kw):
    t = g.tk(l, 3); Ls = np.arange(0, g.PER, sL); As = np.arange(0, Am, sA); Ns = np.arange(3, t + 1, sN)
    LL, AA, NN = [x.ravel() for x in np.meshgrid(Ls, As, Ns, indexing='ij')]
    return (g.go(l, [LL, AA, NN], 3, 1100, **kw)['res'] == 1).reshape(len(Ls), len(As), len(Ns)), Ls, As, Ns
def st3(r, l, NoG):
    pm = V_(l['planets'][g.PM]['p']); o = l['HU']['orbit']; qi = g.go(l, [LW, 0, 0], 3, 900, elB=None, trace=True); tr = qi['tr']
    sv = np.nonzero((qi['res'] == 0) | (qi['fr'] > 120))[0]
    if len(sv) < 40: return g.no('3sv')
    for _ in range(30):
        i = int(r.choice(sv)); e = len(tr) if qi['res'][i] == 0 else int(qi['fr'][i]); T = V_([(tr[f][0][i], tr[f][1][i]) for f in range(min(e, 400))])
        ks = [k for k in range(40, len(T)) if g.inb(T[k], 90) and np.hypot(*(T[k] - pm)) > o[2] + l['HU']['r'] + 60 and all(g.dist(T[k], p['p']) > 150 for p in l['planets'])]
        if not ks: g.no('3e0'); continue
        Ein = T[int(r.choice(ks))]
        # 입구가 잡는 L 비율
        cand = [(x, y) for x in range(120, g.W - 100, 40) for y in range(120, g.H - 100, 40)
                if not NoG[int(x//40), int(y//40)] and g.dist((x, y), Ein) > 400 and all(g.dist((x, y), p['p']) > 200 for p in l['planets'])
                and (not HUX or o[2] + 60 < g.dist((x, y), pm) < o[2] + HUX)]  # 둘째 바퀴: 출구를 허리케인 공전 곁에(● 없이 Goal 0이 되게 — 허리케인은 출구 뒤에서 휨)
        if not cand: g.no('3x0'); continue
        Ex = cand[int(r.integers(len(cand)))]; l2 = worm(l, Ein, Ex)
        q = g.go(l2, [LW, 0, 0], 3, 900, trace=True); tr2 = q['tr']
        got = []
        for j in range(len(LW)):
            e2 = len(tr2) if q['res'][j] == 0 else int(q['fr'][j]); T2 = V_([(tr2[f][0][j], tr2[f][1][j]) for f in range(e2)])
            if len(T2) == 0: continue
            k = ent_frame(T2, Ex)
            if k > 0: got.append((j, k, T2))
        if len(got) < .2*len(LW): g.no('3e1'); continue
        if (q['res'] == 1).any(): g.no('3e2'); continue
        j, k, T2 = got[int(r.integers(len(got)))]; kk = [k2 for k2 in range(k + 30, min(len(T2), k + 110)) if g.inb(T2[k2], 120)]
        if not kk: g.no('3t0'); continue
        k2 = int(r.choice(kk)); pt, _ = g.side(np.c_[T2, np.gradient(T2[:, 0]), np.gradient(T2[:, 1])], k2, r.choice([-1, 1])*r.uniform(70, 130))
        if not g.inb(pt, 80) or any(g.dist(pt, p['p']) < 250 for p in l['planets']) or g.dist(pt, Ein) < 150: g.no('3t1'); continue
        l3 = copy.deepcopy(l2); l3['planets'] = l3['planets'][:2] + [dict(p=g.rd(pt), cls=0, ab='tgf', strong=True, phase=round(float(r.uniform(0, 4)), 3))]
        kex = int(np.median([z[1] for z in got])); Am = int(np.percentile([z[1] for z in got], 90)) + 160
        t = g.tk(l3, 3); n = 4000; jj = r.integers(len(got), size=n)
        X = [LW[[got[a][0] for a in jj]], V_([got[a][1] for a in jj]) + r.integers(0, 150, n), r.integers(3, t + 1, n)]
        qp = g.go(l3, X, 3, 1100, trace=True); qi3 = g.go(l3, [LW, 0, 0], 3, 1100, trace=True); qh = g.go(l3, X, 3, 1100, elA=None, trace=True)
        if (qi3['res'] == 1).any(): g.no('3i'); continue
        D = g.dens_(qp); Bad = (g.dil(g.dens_(qi3) > 0, 2) > 0) | (g.dil(g.dens_(qh) > 0, 1) > 0)  # 방치 + 허리케인 없는 밀기 다발
        cs = [(D[a, b], ((a + .5)*40, (b + .5)*40)) for a in range(D.shape[0]) for b in range(D.shape[1])
              if D[a, b] > .01 and not Bad[a, b] and not NoG[a, b] and g.inb(((a + .5)*40, (b + .5)*40), 70)]
        cs = [z for z in cs if g.dist(z[1], Ex) > 160 and all(g.dist(z[1], p['p']) > g.M.PLANET[p['cls']][0] + 70 for p in l3['planets'])]
        if not cs: g.no('3g0'); continue
        cs.sort(key=lambda z: -z[0]); best = None
        for _, G in cs[:8]:
            l4 = dict(copy.deepcopy(l3), G=g.rd(G))
            Gw, Ls, As, Ns = grid3(l4, Am); w = float(Gw.any(axis=(1, 2)).mean())
            if os.environ.get('DBG'): print('w3', round(w, 3), G, flush=True)
            d = g.wd(w)
            if best is None or d < best[0]: best = (d, l4, w)
            if d == 0: break
        if best and best[0] <= .03: return best[1], best[2], Am
        g.no('3w')
    return None
if __name__ == '__main__':
    fn, idx, seed, secs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
    l = json.load(open(fn))[idx]; r = np.random.default_rng(seed); t0 = time.time(); out = []; NoG = far_mask(l, 3)
    print('noG cells', int(NoG.sum()), 'of', NoG.size, flush=True)
    while time.time() - t0 < secs:
        res = st3(r, l, NoG)
        if not res: continue
        l4, w, Am = res; l4['_i'] = dict(l.get('_i', {}), w3=round(w, 3), Am=Am); out.append(l4); print('L3 ok', round(w, 3), 'WO', l4['WO'], 'G', l4['G'], 'TGF', l4['planets'][2]['p'], flush=True)
        json.dump(out, open(f't158c_l3_{seed}.json', 'w'), indent=0)
    print('found', len(out), 'FAIL', {k: v for k, v in FAIL.items() if k.startswith('3')})
