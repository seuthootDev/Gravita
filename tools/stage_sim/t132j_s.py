# T132j 뒤 구간 무작위: 웜홀 출구(위) → 마주 쏘는 빙결 포대 + 자이언트 제트 행성(빔이 길을 가로지름) → 피날레 진입(G), TGF S = 밀기 자리 곁
# python t132j_s.py <seed> <secs> [lphase]  → t132j_s_<seed>.json
import sys, json, time, copy, numpy as np, sim33, t132j_lay as T
from t132j_lay import U, dv, inside
def gen(r, lph):
    l = T.front(lph); W2 = np.array([U(r, 950, 1450), U(r, 60, 150)]); l['worm'][1]['p'] = tuple(map(float, W2))
    th = 113 + U(r, -6, 6); d = dv(th); n = np.array([-d[1], d[0]])
    s1 = U(r, 200, 420); Pf = W2 + d*s1 + n*U(r, -50, 50)
    fz = dict(kind='freeze', p=tuple(map(float, Pf)), aim=round(th + 180 + U(r, -12, 12), 2), reach=round(U(r, 140, 320), 1), period=int(r.choice([120, 240])), phase=round(U(r, 0, 4), 3))
    sg = r.choice([-1, 1]); Pg = W2 + d*U(r, 80, s1 - 30) + n*sg*U(r, 70, 160)
    gdir = float(np.degrees(np.arctan2(-sg*n[1], -sg*n[0]))) + U(r, -35, 35)
    giant = dict(p=tuple(map(float, Pg)), cls=int(r.choice([0, 1])), ab='giant', dir=round(gdir, 2), phase=round(U(r, 0, 4), 3))
    E = np.array(l['rail'][0]['pts'][-1]); BH = np.array(l['bh'][0])
    Pt = E + (BH - E)*U(r, 0.0, 0.7) + dv(U(r, 0, 360))*U(r, 90, 170)
    tgf = dict(p=tuple(map(float, Pt)), cls=0, ab='tgf', phase=round(U(r, 0, 4), 3))
    for p in (Pf, Pg, Pt):
        if not inside(p, 40): return None
    if np.hypot(*(Pt - BH)) < 110 or np.hypot(*(Pt - E)) < 50: return None
    l['turret'].append(fz); l['planets'] = [giant, tgf]; l['G'] = (5000.0, 5000.0)
    return l
def place_goal(r, l, rows):
    for _ in range(6):
        L, A, N = map(int, rows[r.integers(len(rows))])
        q = sim33.run(l, [L + A], [L + A + N], L=L, maxf=L + 1800, trace=True)
        xy = np.array([[t[0][0], t[1][0]] for t in q['tr']])
        if not len(xy): continue
        d = np.hypot(*np.diff(xy, axis=0).T); jw = np.where(d > 60)[0]
        if not len(jw): continue
        ks = [k for k in range(jw[0] + 60, len(xy)) if inside(xy[k], 70) and xy[k][1] > 300]
        if len(ks) < 5: continue
        k = ks[r.integers(len(ks))]; l = dict(l); l['G'] = (float(xy[k, 0]), float(xy[k, 1])); return l
    return None
def score(l, fine=False):
    st = (6, 6, 2) if not fine else (3, 3, 1)
    LS, AS, NS, R, _ = T.grid(l, *st); W = R == 1
    if W.sum() < 50: return None
    dep = T.depth(W, st)
    idle = sum(int(sim33.run(l, [L], [L], L=int(L), maxf=int(L) + 1800)['res'][0] == 1) for L in range(0, 480, 4))
    holdW = W[:, :, -3:].any(axis=2)
    s = dict(W=int(W.sum()), depth=dep, Lw=round(float(W.any(axis=(1, 2)).mean()), 2), idle=idle, hold=round(float(holdW.sum())/max(1, W.any(axis=2).sum()), 2))
    for nm, fn in (('nofz', lambda q: q['turret'].pop(2)), ('nogiant', lambda q: q['planets'][0].update(item='ability_off')),
                   ('notgf', lambda q: q['planets'][1].update(item='ability_off'))):
        q = copy.deepcopy(l); fn(q); W2 = T.grid(q, *st)[3] == 1
        s[nm] = round(float((W2 != W).sum())/W.sum(), 2)
    frz = 0
    s['score'] = dep*(idle == 0)*min(1, s['nofz']/0.3)*min(1, s['nogiant']/0.3)*(1 - s['hold'])
    return s
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); lph = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    r = np.random.default_rng(seed); rows = np.load('_t132j_rows.npy'); t0 = time.time(); best = []; n = 0
    while time.time() - t0 < secs:
        l = gen(r, lph)
        if not l: continue
        l = place_goal(r, l, rows)
        if not l: continue
        n += 1; s = score(l)
        if not s: continue
        if s['score'] > 0:
            print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't132j_s_{seed}.json', 'w'), default=float)
    print('tries', n, 'kept', len(best), 'sec', round(time.time() - t0))
