# T147d Stage 124 생성기(sim40): 출발 → 초거대 기둥(비스듬히) → 강화 블루 빔 → [본 맵 1] 주황 블랙홀 / [본 맵 2] 오렌지 반사판 ◆ → 강화 TGF → 밀리초 펄서 → Goal.
# python t147d_g.py <seed> <secs> → 후보 json 줄 (_t147d_c.txt에 덧붙임)
import os; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
import sys, json, time, math, numpy as np, sim40
W_, H_ = 1600, 756; PER = 240; F1 = 1.0; F2 = 0.8
def U(r, a, b): return float(r.uniform(a, b))
def lay(c, mode=2, sj=None, bl=None, tg=None, refl=True, pul=True, G=None, off=()):
    """mode 1 = 본 맵 1(주황 블랙홀), 2 = 본 맵 2(반사판), 0 = 둘 다 없음. sj/bl/tg = 'ability_off'면 원본, off = 빼는 키."""
    P = []
    for k, ab, it in (('sj', 'giant', sj), ('s2', 'giant', sj), ('bl', 'blue', bl), ('tg', 'tgf', tg)):
        if k in c and k not in off:
            q = c[k]; P.append(dict(p=tuple(q['p']), cls=q['cls'], ab=ab, strong=True, dir=q.get('dir', 0.0), phase=q.get('ph', 0.0), item=it))
    l = dict(ship=tuple(c['S']), v0=tuple(c['v0']), wb=(0, 0, c.get('W', W_), H_), fuel=F1 if mode == 1 else F2, vmax=600.0, planets=P, moons=[])
    if pul and 'pu' in c: q = c['pu']; l['pulsar'] = [dict(p=tuple(q['p']), on=q['on'], off=q['off'], phase=q['ph'], strong=True)]
    if mode == 2 and refl and 'rf' in c: q = c['rf']; l['refl'] = [dict(p=tuple(q['p']), ang=q['ang'], len=q['len'])]
    if 'st' in c: l['storm'] = [dict(p=tuple(q['p']), r=q['r']) for q in [c['st']] + c.get('st2', [])]   # 아래쪽 샛길을 막는 고정 폭풍
    if mode == 1: l['tess'] = dict(hole=[tuple(c['oh'])], room=None, points=[])
    g = G or c.get('G')
    if g is not None: l['G'] = tuple(g)
    return l
def mk(A, N): return [x.ravel() for x in np.meshgrid(A, N, indexing='ij')]
A1, N1 = mk(np.arange(0, 121, 8), np.arange(0, 61, 5)); A2, N2 = mk(np.arange(0, 241, 10), np.arange(0, 49, 4))
def res(l, A, N, step=10, maxf=900):
    return np.array([sim40.run(l, L+A, L+A+N, L=L, maxf=L+maxf)['res'] for L in range(0, PER, step)])
def cloud(l, A, N, Ls, maxf=700):
    out = []
    for L in Ls:
        o = sim40.run(l, L+A, L+A+N, L=L, maxf=L+maxf, trace=True)
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
        for q in range(X.shape[1]):
            e = int(o['fr'][q]) - L if o['res'][q] else X.shape[0]
            if e > 12: out.append((X[:e, q], Y[:e, q]))
    return out
def inmap(x, y, m=90): return (m < x) & (x < W_-m) & (m < y) & (y < H_-m)
def objs(c): return [tuple(c['S'])] + [tuple(c[k]['p']) for k in ('sj', 's2', 'bl', 'tg', 'pu', 'rf') if k in c]
def clear(p, c, d=105): return all(math.dist(p, o) > d for o in objs(c))
def pick(r, tr, near, rad, cond, t0=12, t1=9999):
    P = []
    for X, Y in tr:
        i = np.where(np.hypot(X-near[0], Y-near[1]) < rad)[0]
        if not len(i): continue
        for t in range(int(i[-1]) + t0, min(len(X)-1, int(i[-1]) + t1), 6):
            if cond(X[t], Y[t]): P.append((X[t], Y[t], X[t+1]-X[t], Y[t+1]-Y[t]))
    return tuple(float(v) for v in P[int(r.integers(len(P)))]) if P else None
def side(x, y, a, d): return (x + d*math.cos(a), y + d*math.sin(a))
STAT = {}
def fail(k): STAT[k] = STAT.get(k, 0) + 1
def gen1(r):
    S = (U(r, 80, 130), U(r, 170, 590)); a = math.radians(U(r, -25, 25)); sp = U(r, 95, 140)
    c = dict(S=S, v0=(sp*math.cos(a), sp*math.sin(a)))
    d = U(r, 95, 170); x, y = S[0] + d*math.cos(a), S[1] + d*math.sin(a)   # 기둥이 길을 가로지르는 점
    ja = a + float(r.choice([-1, 1]))*math.radians(U(r, 35, 80)); b = U(r, 110, 200)
    c['sj'] = dict(p=side(x, y, ja, -b), cls=int(r.integers(0, 2)), dir=math.degrees(ja), ph=0.0)
    if not (50 < c['sj']['p'][0] < 1500 and 50 < c['sj']['p'][1] < H_-50) or math.dist(c['sj']['p'], S) < 95: return fail('sjpos')
    d2 = d + U(r, 80, 170); x, y = S[0] + d2*math.cos(a), S[1] + d2*math.sin(a); sg = 1 if math.sin(ja - a) > 0 else -1   # 둘째 기둥 = 반대쪽 행성
    jb = a - sg*math.radians(U(r, 35, 80)); b = U(r, 110, 200); q = side(x, y, jb, -b)
    if not (50 < q[0] < 1500 and 50 < q[1] < H_-50) or math.dist(q, S) < 95 or math.dist(q, c['sj']['p']) < 150: return fail('s2pos')
    c['s2'] = dict(p=q, cls=int(r.integers(0, 2)), dir=math.degrees(jb), ph=0.0); best = []
    for ph in r.permutation(8)[:4]*0.5:   # 둘째 기둥 박자: 살아서 지나가는 출발 창 20~40%
        c['s2']['ph'] = float(ph); w = float((res(lay(c, 0), A1[::3], N1[::3], step=16, maxf=230) == 0).any(1).mean())
        if 0.18 <= w <= 0.42: best.append(float(ph))
    if not best: return fail('gate')
    c['s2']['ph'] = best[0]
    tr = cloud(lay(c, 0), A1[::3], N1[::3], range(0, PER, 24), 400)
    p = pick(r, tr, (x, y), 40, lambda x, y: inmap(x, y, 110) and clear((x, y), c, 140), 15)
    if p is None: return fail('nobl')
    va = math.atan2(p[3], p[2]); ba = va + float(r.choice([-1, 1]))*math.radians(U(r, 25, 100)); b = U(r, 70, 150)
    c['bl'] = dict(p=side(p[0], p[1], ba, -b), cls=int(r.integers(0, 3)), dir=math.degrees(ba))
    if not inmap(*c['bl']['p'], 55) or math.dist(c['bl']['p'], c['sj']['p']) < 150 or math.dist(c['bl']['p'], c['s2']['p']) < 150: return fail('blpos')
    return c
def hole(r, c):
    P1 = cloud(lay(c, 0), A1[::3], N1[::3], range(0, PER, 24)); P0 = cloud(lay(c, 0, bl='ability_off'), A1[::3], N1[::3], range(0, PER, 24)); PI = cloud(lay(c, 0), A1[:1], N1[:1], range(0, PER, 12))
    b = c['bl']['p']; C = []
    for X, Y in P1:
        i = np.where(np.hypot(X-b[0], Y-b[1]) < 160)[0]
        if len(i): t = np.arange(int(i[-1]), len(X), 5); C += list(zip(X[t], Y[t]))
    C = np.array([q for q in C if inmap(q[0], q[1], 100) and clear(q, c, 170)])
    if len(C) < 6: return fail('hole0')
    ok = np.ones(len(C), bool)
    for Q, dm in ((P0, 90), (PI, 120)):
        if not Q: continue
        q = np.concatenate([np.stack([X[::4], Y[::4]], 1) for X, Y in Q])
        cnt = np.array([(np.hypot(q[:, 0]-x, q[:, 1]-y) < dm).sum() for x, y in C]); ok &= cnt <= (0 if dm == 120 else 12)
    C = C[ok]
    if not len(C): return fail('hole1')
    best = None
    for q in C[r.permutation(len(C))[:5]]:
        c1 = dict(c, oh=(float(q[0]), float(q[1]))); W = res(lay(c1, 1), A1, N1) == 17; w = W.any(1).mean()
        if W[:, N1 == 0].any() or not (0.15 <= w <= 0.45): fail('win1'); continue
        W0 = res(lay(c1, 1, bl='ability_off'), A1, N1) == 17
        if W0.sum() > 0.7*W.sum(): fail('bloff1'); continue
        k = (int(W.sum()), c1, round(float(w), 3), round(float(W0.sum()/W.sum()), 2))
        if best is None or k[0] > best[0]: best = k
    return best
def gen2(r, c):
    c = dict(c); A, N = A2[::3], N2[::3]; Ls = range(0, PER, 20)
    tr = cloud(lay(c, 0), A, N, Ls); b = c['bl']['p']
    p = pick(r, tr, b, 190, lambda x, y: inmap(x, y, 80) and clear((x, y), c, 130) and math.dist((x, y), c['oh']) > 70, 6, 120)
    if p is None: return fail('norf')
    va = math.atan2(p[3], p[2]); c['rf'] = dict(p=p[:2], ang=va + float(r.choice([-1, 1]))*math.radians(U(r, 25, 85)), len=U(r, 100, 150))
    tr = cloud(lay(c, 2), A, N, Ls)
    p = pick(r, tr, c['rf']['p'], 60, lambda x, y: inmap(x, y, 70) and math.dist((x, y), c['rf']['p']) > 130, 15, 130)
    if p is None: return fail('notg')
    va = math.atan2(p[3], p[2]); q = side(p[0], p[1], va + float(r.choice([-1, 1]))*math.pi/2, U(r, 85, 150))
    if not inmap(*q, 60) or not clear(q, c, 130) or math.dist(q, c['oh']) < 200: return fail('tgpos')
    c['tg'] = dict(p=q, cls=int(r.integers(0, 2)), ph=U(r, 0, 4))
    tr = cloud(lay(c, 2), A, N, Ls)
    p = pick(r, tr, c['tg']['p'], 185, lambda x, y: inmap(x, y, 80), 8, 100)
    if p is None: return fail('nopu')
    va = math.atan2(p[3], p[2]); q = side(p[0], p[1], va + float(r.choice([-1, 1]))*math.pi/2, U(r, 70, 140))
    if not inmap(*q, 60) or not clear(q, c, 130) or math.dist(q, c['oh']) < 200: return fail('pupos')
    c['pu'] = dict(p=q, on=1.0, off=1.0, ph=U(r, 0, 2))
    return c
def goals(c):
    P = []
    for X, Y in cloud(lay(c, 2), A2, N2, range(0, PER, 12)):
        i = np.where(np.hypot(X-c['rf']['p'][0], Y-c['rf']['p'][1]) < c['rf']['len']/2 + 12)[0]; j = np.where(np.hypot(X-c['pu']['p'][0], Y-c['pu']['p'][1]) < 170)[0]
        if len(i) and len(j) and j[-1] > i[-1]:
            t = np.arange(j[-1], min(len(X), j[-1] + 90), 8)
            P += [q for q in zip(X[t], Y[t]) if inmap(q[0], q[1], 60) and clear(q, c, 110)]
    if len(P) < 12: return fail('goal') or []
    P = np.array(P); q = np.concatenate([np.stack([X[::3], Y[::3]], 1) for X, Y in cloud(lay(c, 2, refl=False), A2[::2], N2[::2], range(0, PER, 12))])
    P = np.array([p for p in P if (np.hypot(q[:, 0]-p[0], q[:, 1]-p[1]) < 55).sum() == 0])   # 반사판 없는 길에서 먼 점만
    if len(P) < 12: return fail('goalnorf') or []
    key = np.floor(P/36).astype(int); u, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    return [tuple(float(v) for v in P[inv.ravel() == t].mean(0)) for t in np.argsort(-cnt)[:4]]
def measure(c, step=10):
    W = res(lay(c, 2), A2, N2, step) == 1; n = max(int(W.sum()), 1); d = dict(w=round(float(W.any(1).mean()), 3), cells=int(W.sum()), idle=int(W[:, N2 == 0].any(1).sum()))
    if not W.any() or d['idle'] or not 0.12 <= d['w'] <= 0.45: return d, False
    d['norf'] = int((res(lay(c, 2, refl=False), A2, N2, step) == 1).sum())
    if d['norf'] > 0.02*n: return d, False
    for k, kw in (('tg', dict(tg='ability_off')), ('bl', dict(bl='ability_off')), ('sj', dict(sj='ability_off')), ('pu', dict(pul=False))):
        V = res(lay(c, 2, **kw), A2, N2, step) == 1; d[k] = (round(float((V & W).sum()/n), 2), round(float((V & ~W).sum()/n), 2), round(float(V.any(1).mean()), 2))
    return d, True
if __name__ == '__main__':
    import t147d_fast; res = t147d_fast.res
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); k1 = k2 = 0; f = open('_t147d_c.txt', 'a')
    while time.time() - t0 < secs:
        c = gen1(r)
        if c is None: continue
        h = hole(r, c)
        if not h: continue
        k1 += 1; n1, c, w1, b1 = h; te = time.time()
        while time.time() - te < 14 and time.time() - t0 < secs:
            c2 = gen2(r, c)
            if c2 is None: continue
            k2 += 1
            for G in goals(c2):
                c3 = dict(c2, G=G); d, ok = measure(c3)
                if not ok: fail('m2 %s' % ('norf' if 'norf' in d else 'idle' if d['idle'] else 'w%.1f' % d['w'])); continue
                W = res(lay(c3, 1), A1, N1); d['m1'] = (round(float((W == 17).any(1).mean()), 3), int((W == 17).sum()), int((W == 1).sum()), int((W == 17)[:, N1 == 0].any(1).sum())); d['b1'] = b1
                print(json.dumps(d), flush=True); f.write(json.dumps(dict(d=d, c=c3)) + '\n'); f.flush()
    print('k1', k1, 'k2', k2, STAT)
