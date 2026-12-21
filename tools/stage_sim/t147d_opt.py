# T147d 국소 탐색(sim40): _t147d_c.txt 후보 또는 json 파일 → 안쪽 칸(이웃도 이기는 칸) 수 + 강화판 관여 + 창 벌점.
# python t147d_opt.py <secs> <출력 json> <시작: 번호 | json 파일> [seed]
import os; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
import sys, json, time, math, copy, numpy as np, t147d_g as g, t147d_fast as fast
PER = 240
a1, n1 = np.arange(0, 121, 10), np.arange(0, 61, 6); a2, n2 = np.arange(0, 217, 12), np.append(np.arange(0, 45, 5), 48)
A1, N1 = g.mk(a1, n1); A2, N2 = g.mk(a2, n2)
def grid(l, main, code, step=10):
    a, n, A, N = (a1, n1, A1, N1) if main == 1 else (a2, n2, A2, N2)
    R = fast.res(l, A, N, step, 650); return (R == code).reshape(len(R), len(a), len(n)), R
def inner(W):   # L ± 1칸(원형)·A ± 1칸·N ± 1칸도 이기는 칸(N 끝은 꾹 = 통과)
    U_ = np.roll(W, 1, 0) & np.roll(W, -1, 0)
    a = np.zeros_like(W); a[:, 1:-1] = W[:, 2:] & W[:, :-2]; a[:, 0] = W[:, 1]
    n = np.zeros_like(W); n[:, :, 1:-1] = W[:, :, 2:] & W[:, :, :-2]; n[:, :, -1] = W[:, :, -2]
    return W & U_ & a & n
KEYS = ('sj', 's2', 'bl', 'tg', 'pu', 'rf')
def valid(c):
    P = {k: c[k]['p'] for k in KEYS}; P['S'] = c['S']; P['G'] = c['G']; ks = list(P)
    for i, a in enumerate(ks):
        if a != 'S' and not g.inmap(*P[a], 50): return False
        for b in ks[i+1:]:
            if math.dist(P[a], P[b]) < 100: return False
    return all(math.dist(c['oh'], P[k]) > (110 if k in ('rf', 'G') else 150) for k in ks) and g.inmap(*c['oh'], 80) and g.inmap(*c['G'], 60)
def score(c, cut=-1e9):
    W2, _ = grid(g.lay(c, 2), 2, 1); n = max(int(W2.sum()), 1); w2 = float(W2.any((1, 2)).mean()); d = dict(w2=round(w2, 3), c2=int(W2.sum()))
    if W2.sum() < 1: return -999.0, d
    W1, R1 = grid(g.lay(c, 1), 1, 17); w1 = float(W1.any((1, 2)).mean()); g1 = int((R1 == 1).sum()); i1, i2 = int(inner(W1).sum()), int(inner(W2).sum())
    id1, id2 = int(W1[:, :, 0].any(1).sum()), int(W2[:, :, 0].any(1).sum()); nr = int(grid(g.lay(c, 2, refl=False), 2, 1)[0].sum())
    d.update(w1=round(w1, 3), c1=int(W1.sum()), i1=i1, i2=i2, g1=g1, id1=id1, id2=id2, nr=nr)
    s = 3*min(i2, 25) + 0.3*min(n, 120) + min(i1, 20) - 25*(id1 + id2) - 4*g1 - 4*nr - 400*(max(0, w1-0.38) + max(0, w2-0.38) + max(0, 0.16-w1) + max(0, 0.16-w2))
    if s < -150 or s + 155 < cut: return s, d
    for k, kw in (('tg', dict(tg='ability_off')), ('bl', dict(bl='ability_off')), ('pu', dict(pul=False)), ('sj', dict(sj='ability_off'))):
        V = grid(g.lay(c, 2, **kw), 2, 1)[0]; d[k] = (round(float((V & W2).sum()/n), 2), round(float((V & ~W2).sum()/n), 2), round(float(V.any((1, 2)).mean()), 2))
    V1 = grid(g.lay(c, 1, bl='ability_off'), 1, 17)[0]; d['b1'] = round(float((V1 & W1).sum()/max(W1.sum(), 1)), 2)
    s += 90*min(d['tg'][1], 0.4) + 40*min(1-d['bl'][0], 0.5) + 30*min(1-d['pu'][0]+d['pu'][1]/2, 0.4) + 30*min(1-d['b1'], 0.5) + 30*min(d['sj'][1], 0.3)
    return s, d
def mutate(c, r):
    c = copy.deepcopy(c); sc = float(r.choice([2, 6, 15, 30]))
    ks = [k for k in KEYS + ('G', 'oh', 'S', 'v') if r.random() < 0.3] or ['tg']
    for k in ks:
        dx, dy = r.normal(0, sc, 2)
        if k in ('G', 'oh', 'S'): c[k] = (c[k][0] + dx, c[k][1] + dy); continue
        if k == 'v':
            sp = math.hypot(*c['v0']); a = math.atan2(c['v0'][1], c['v0'][0]) + r.normal(0, sc/200); sp = min(150, max(90, sp + r.normal(0, sc/3))); c['v0'] = (sp*math.cos(a), sp*math.sin(a)); continue
        q = c[k]; q['p'] = (q['p'][0] + dx, q['p'][1] + dy)
        if k in ('sj', 's2', 'bl'): q['dir'] += r.normal(0, sc/2)
        if k == 'rf': q['ang'] += r.normal(0, sc/80); q['len'] = min(160, max(90, q['len'] + r.normal(0, sc/2)))
        if k in ('s2', 'tg', 'pu', 'sj') and r.random() < 0.5: q['ph'] = (r.uniform(0, 4) if k == 'tg' and r.random() < 0.5 else q['ph'] + r.normal(0, sc/20)) % (4 if k != 'pu' else 1)
    if not (70 < c['S'][0] < 160 and 80 < c['S'][1] < 676): return None
    return c if valid(c) else None
def climb(c, secs, r, verbose=True):
    s, d = score(c); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        q = mutate(c, r)
        if q is None: continue
        k += 1; s2, d2 = score(q, s)
        if s2 >= s: c, s, d = q, s2, d2
    if verbose: print(round(s, 1), k, json.dumps(d), flush=True)
    return s, c, d
if __name__ == '__main__':
    secs, out, st = float(sys.argv[1]), sys.argv[2], sys.argv[3]; r = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 0)
    if st.endswith('.json'): C = [json.load(open(st))]
    elif st == 'top':   # 후보마다 점수 → 위 셋(본 맵 1이 다른 것)
        L = [json.loads(x)['c'] for x in open('_t147d_c.txt')]; S = sorted([(score(c)[0], i) for i, c in enumerate(L) if valid(c)], reverse=True); C = []; seen = set()
        for s, i in S:
            key = tuple(L[i]['S'])
            if sum(k == key for k in seen) or len(C) >= int(sys.argv[5]): continue
            seen.add(key); C.append(L[i]); print('start', i, round(s, 1))
    best = None
    for c in C:
        b = climb(c, secs/len(C), r)
        if best is None or b[0] > best[0]: best = b
    json.dump(best[1], open(out, 'w')); print('saved', round(best[0], 1))
