# T132j 뒤 구간 2 (웜홀 없음): 블랙홀 뒤 실제 길 접선 위에 빙결 포대(마주 쏨) + 그 앞을 가로지르는 자이언트 빔 + 피날레 진입 G
# python t132j_s2.py <seed> <secs>  → t132j_s2_<seed>.json
import sys, json, time, copy, numpy as np, sim33, t132j_lay as T
from t132j_lay import U, dv, inside
from scipy.ndimage import distance_transform_edt
def base(lph=1.0):
    l = T.front(lph); l['worm'] = []; l['G'] = (5000.0, 5000.0); return l
def rows_of(l):
    LS, AS, NS, R, Q = T.grid(l, 6, 6, 2, A=(60, 300)); rows = []
    for i, q in enumerate(Q):
        for k in np.where(q['res'] == 4)[0]: rows.append((int(LS[i]), int(AS[k//len(NS)]), int(NS[k % len(NS)])))
    return rows
def trace(l, L, A, N):
    q = sim33.run(l, [L + A], [L + A + N], L=L, maxf=L + 1800, trace=True); return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
def gen(r, l0, rows):
    L, A, N = rows[r.integers(len(rows))]; _, xy = trace(l0, L, A, N)
    ks = [k for k in range(len(xy) - 5) if xy[k][0] > 920 and inside(xy[k], 90)]
    if len(ks) < 20: return None
    k = ks[r.integers(min(len(ks), 60))]; P = xy[k]; t = xy[k + 3] - xy[k]; t /= np.hypot(*t); n = np.array([-t[1], t[0]])
    l = copy.deepcopy(l0)
    Pt = P + t*U(r, 110, 260) + n*U(r, -25, 25)
    fz = dict(kind='freeze', p=tuple(map(float, Pt)), aim=round(float(np.degrees(np.arctan2(-t[1], -t[0]))) + U(r, -4, 4), 2), reach=round(float(np.hypot(*(Pt - P))) + U(r, 10, 120), 1),
              period=int(r.choice([120, 240])), phase=round(U(r, 0, 4), 3))
    sg = r.choice([-1, 1]); Pg = P + t*U(r, 20, 140) + n*sg*U(r, 60, 150)
    gdir = float(np.degrees(np.arctan2(-sg*n[1], -sg*n[0]))) + U(r, -30, 30)
    giant = dict(p=tuple(map(float, Pg)), cls=int(r.choice([0, 1])), ab='giant', dir=round(gdir, 2), phase=round(U(r, 0, 4), 3))
    if r.random() < 0.5:
        E = np.array(l['rail'][0]['pts'][-1]); BH = np.array(l['bh'][0]); Ptg = E + (BH - E)*U(r, 0.0, 0.7) + dv(U(r, 0, 360))*U(r, 90, 170)
    else: Ptg = P + t*U(r, -200, 300) + n*r.choice([-1, 1])*U(r, 90, 180)
    tgf = dict(p=tuple(map(float, Ptg)), cls=0, ab='tgf', phase=round(U(r, 0, 4), 3))
    for p in (Pt, Pg, Ptg):
        if not inside(p, 40): return None
    if np.hypot(*(Ptg - np.array(l['bh'][0]))) < 110 or np.hypot(*(Pg - Ptg)) < 80: return None
    l['turret'].append(fz); l['planets'] = [giant, tgf]
    q, xy = trace(l, L, A, N); ks = [kk for kk in range(k + 20, len(xy)) if inside(xy[kk], 70)]
    if len(ks) < 5: return None
    kk = ks[r.integers(len(ks))]; l['G'] = (float(xy[kk][0]), float(xy[kk][1])); return l
def grid(l, LL):
    nmax = int(np.ceil(l['fuel']*60)); AS = np.arange(60, 300, 3); NS = np.arange(0, nmax + 1, 1)
    a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel(); R = np.zeros((len(LL), len(AS), len(NS)), np.int8)
    for i, L in enumerate(LL): R[i] = sim33.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 1800)['res'].reshape(len(AS), len(NS))
    return R
def score(l, LL):
    W = grid(l, LL) == 1
    if W.sum() < 200: return None
    dep = float(distance_transform_edt(W, sampling=(3, 3, 1)).max())
    hold = float(W[:, :, -2:].any(axis=2).sum())/max(1, W.any(axis=2).sum())
    idle = sum(int(sim33.run(l, [L], [L], L=int(L), maxf=int(L) + 1800)['res'][0] == 1) for L in range(0, 480, 4))
    s = dict(W=int(W.sum()), depth=round(dep, 2), hold=round(hold, 2), idle=idle, Lw=round(float(W.any(axis=(1, 2)).mean()), 2))
    for nm, fn in (('nofz', lambda q: q['turret'][2].update(item='ability_off')), ('nogiant', lambda q: q['planets'][0].update(item='ability_off')),
                   ('notgf', lambda q: q['planets'][1].update(item='ability_off'))):
        q = copy.deepcopy(l); fn(q); W2 = grid(q, LL) == 1; s[nm] = round(float((W2 != W).sum())/W.sum(), 2)
    s['score'] = dep*(idle == 0)*min(1, s['nofz']/0.4)*min(1, s['nogiant']/0.3)*(1 - hold)*(1 + 0.3*min(1, s['notgf']/0.2))
    return s
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time()
    l0 = base(); rows = rows_of(l0); LL = np.arange(90, 260, 3); print('rows', len(rows), flush=True); best = []; n = 0
    while time.time() - t0 < secs:
        l = gen(r, l0, rows)
        if not l: continue
        n += 1; s = score(l, LL)
        if not s or s['score'] <= 0: continue
        print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't132j_s2_{seed}.json', 'w'), default=float)
    print('tries', n, 'kept', len(best), 'sec', round(time.time() - t0))
