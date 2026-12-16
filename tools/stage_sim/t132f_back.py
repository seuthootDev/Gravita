# T132f 뒤 구간 고르기: 고른 앞 구간(json idx)에 자기장 행성·TGF·Goal을 무작위로 놓고 앞에서 빠져나온 조합만 잼
# python t132f_back.py <front.json> <idx> <seed> <secs>
import sys, json, time, copy, numpy as np, sim33, t132f_front as F
def prep(lay):
    k = F.km(lay); P, _ = F.flow(lay, k); ex, _ = F.exits(lay, P)
    fe = np.zeros(len(P), int)
    for L0 in np.unique(P[:, 0]):
        m = P[:, 0] == L0; Q = P[m]
        l = dict(lay, wb=(0, 0, 1000, 756), margin=0.0, G=(1000.0, 378.0), GR=330.0)
        r = sim33.run(l, L0+Q[:, 1], L0+Q[:, 1]+Q[:, 2], L=int(L0), maxf=int(L0)+900); fe[m] = r['fr'] - L0
    P = P[ex]; fe = fe[ex]; k2 = int(np.median(fe))
    A2 = np.arange(k2-40, k2+201, 12); N2 = np.arange(0, 49, 6)
    G = np.array([(*p, a, n) for p in P for a in A2 for n in N2 if a > p[1] + p[2]])
    return G, N2, k2
def prep2(lay):
    # 손 설계 앞 구간: 밀기 1(A1 20~200, N1 0~40) 뒤 x 900을 살아서 넘는 (L, A1, N1)과 그때 frame
    LS = np.arange(0, 240, 6); keep = []; fe = []
    l = copy.deepcopy(lay); l['planets'] = l['planets'][:1]; l.pop('G', None)
    for L0 in LS:
        Q = np.array([(a, n) for a in range(20, 201, 10) for n in range(0, 41, 4)])
        q = sim33.run(l, L0+Q[:, 0], L0+Q[:, 0]+Q[:, 1], L=int(L0), maxf=int(L0)+700, trace=True)
        xs = np.array([t[0] for t in q['tr']]); ys = np.array([t[1] for t in q['tr']])
        for e in range(len(Q)):
            c = np.nonzero(xs[:, e] > 900)[0]
            if len(c) and 0 < ys[c[0], e] < 756: keep.append((L0, *Q[e])); fe.append(c[0])
    P = np.array(keep); k2 = int(np.median(fe))
    A2 = np.arange(k2-40, k2+201, 12); N2 = np.arange(0, 49, 6)
    G = np.array([(*p, a, n) for p in P for a in A2 for n in N2 if a > p[1] + p[2]])
    return G, N2, k2
def ev(lay, G, **kw):
    res = np.zeros(len(G), int); fz = np.zeros(len(G), int); used = np.zeros(len(G))
    for L0 in np.unique(G[:, 0]):
        m = G[:, 0] == L0; Q = G[m]
        r = sim33.run(lay, L0+Q[:, 1], L0+Q[:, 1]+Q[:, 2], A2=L0+Q[:, 3], B2=L0+Q[:, 3]+Q[:, 4], L=int(L0), maxf=int(L0)+1000, **kw)
        res[m] = r['res']; fz[m] = r['frz_n']; used[m] = r['used']
    return res, fz, used
def metr(lay, G, N2, full=True):
    res, fz, used = ev(lay, G); W = res == 1
    if W.sum() < 40: return None
    idle = (W & (G[:, 4] == 0)).sum() / W.sum(); Lw = len(set(G[W, 0]))/40
    g = {}
    for row in G[W]: g.setdefault(tuple(row[:4]), []).append(row[4])
    unb = sum(1 for v in g.values() if N2[-1] in v) / max(len(g), 1)
    lowfuel = (W & (used <= 0.9)).sum() / W.sum()
    s = dict(W=int(W.sum()), idle2=round(float(idle), 3), Lw=round(Lw, 3), unb=round(unb, 3), lowfuel=round(float(lowfuel), 3), nofrz=int((W & (fz == 0)).sum()))
    if full:
        l2 = copy.deepcopy(lay); l2['planets'][1].pop('ab'); r2, _, _ = ev(l2, G); s['keep_nomag'] = round(float(((r2 == 1) & W).sum() / W.sum()), 3)
        l3 = copy.deepcopy(lay); l3['planets'][2].pop('ab'); r3, _, _ = ev(l3, G); s['tgf_x'] = round(float(((r3 == 1) ^ W).sum() / W.sum()), 3)
        l4 = copy.deepcopy(lay); l4['turret'] = [t for t in l4['turret'] if t['kind'] != 'gun']; r4, _, _ = ev(l4, G); s['gun_x'] = round(float(((r4 == 1) ^ W).sum() / W.sum()), 3)
        l5 = copy.deepcopy(lay); l5['turret'] = [t for t in l5['turret'] if t['kind'] != 'laser']; r5, _, _ = ev(l5, G); s['las_x'] = round(float(((r5 == 1) ^ W).sum() / W.sum()), 3)
        s['score'] = float(s['W'] * (1 - s['idle2'])**2 * (1 - s['unb'])**3 * s['lowfuel']**2 * (1.0 if Lw <= 0.6 else 0.5) * (1 - s['keep_nomag']) * min(1, s['tgf_x']*3) * min(1, s['gun_x']*2) * min(1, s['las_x']*3))
    return s
XM = (1060, 1380); YM = (130, 626); GX = (1300, 1540); GY = (80, 676)
def place(r, lay):
    l = copy.deepcopy(lay)
    cls = int(r.choice([1, 2])); M = (float(r.uniform(*XM)), float(r.uniform(*YM)))
    a = r.uniform(0, 2*np.pi); d = r.uniform(110, 230)
    T = (float(np.clip(M[0] + np.cos(a)*d, 1000, 1550)), float(np.clip(M[1] + np.sin(a)*d, 60, 696)))
    l['planets'] = l['planets'][:1] + [dict(p=M, cls=cls, ab='mag', spin=int(r.choice([-1, 1]))), dict(p=T, cls=0, ab='tgf', phase=round(r.uniform(0, 4), 4))]
    l['G'] = (float(r.uniform(*GX)), float(r.uniform(*GY)))
    return l
if __name__ == '__main__':
    fj = sys.argv[1]; idx = int(sys.argv[2]); seed = int(sys.argv[3]); secs = float(sys.argv[4])
    t0 = time.time()
    if fj == 'hand':
        XM = (950, 1150); YM = (480, 680); GX = (1250, 1540); GY = (100, 450)
        import t132f_lay as T; front = T.lay(mag=None, tgf=None, margin=0.0); G, N2, k2 = prep2(front)
    else:
        front = json.load(open(fj))[idx][1]; G, N2, k2 = prep(front); print('grid', len(G), 'k2', k2, 'prep', round(time.time()-t0, 1), flush=True)
    r = np.random.default_rng(seed); best = []; i = 0
    while time.time() - t0 < secs:
        i += 1; l = place(r, front); s = metr(l, G, N2, full=False)
        if s: print('q', s, flush=True)
        if not s or s['idle2'] > 0.05 or s['unb'] > 0.5: continue
        # TGF 위상 고르기: TGF 능력 끈 배치에서 이긴 줄만 다시 재서 섬광이 15~50%를 지우는 위상
        l['planets'][2]['p'] = (3000.0, 3000.0)
        r0, _, _ = ev(dict(l, planets=l['planets'][:2]), G); Gw = G[r0 == 1]
        if len(Gw) < 40: continue
        row = Gw[r.integers(len(Gw))]; L0 = int(row[0])
        q = sim33.run(dict(l, planets=l['planets'][:2]), [L0+row[1]], [L0+row[1]+row[2]], A2=[L0+row[3]], B2=[L0+row[3]+row[4]], L=L0, maxf=L0+1000, trace=True)
        fm = int(row[3] + row[4]//2); tq = q['tr'][min(fm, len(q['tr'])-1)]; a = r.uniform(0, 2*np.pi); d = r.uniform(70, 120)
        l['planets'][2]['p'] = (float(tq[0][0] + np.cos(a)*d), float(tq[1][0] + np.sin(a)*d))
        l0 = copy.deepcopy(l); l0['planets'][2].pop('ab'); r0, _, _ = ev(l0, G); G0 = G[r0 == 1]
        if len(G0) < 40: print('tgf grav kills', flush=True); continue
        bestp = None
        for ph in np.arange(0, 4, 1/6):
            l['planets'][2]['phase'] = round(float(ph), 4); rr, _, _ = ev(l, G0); kill = 1 - (rr == 1).mean()
            if 0.15 <= kill <= 0.5 and (bestp is None or abs(kill - 0.3) < abs(bestp[1] - 0.3)): bestp = (ph, kill)
        if bestp is None: print('no tgf phase', flush=True); continue
        l['planets'][2]['phase'] = round(float(bestp[0]), 4)
        # 레이저 위상 고르기: 레이저 뺀 배치의 WIN 줄에서 25~60%를 지우는 위상(40%에 가깝게)
        lt = [t for t in l['turret'] if t['kind'] == 'laser'][0]
        l0 = copy.deepcopy(l); l0['turret'] = [t for t in l0['turret'] if t['kind'] != 'laser']; r0, _, _ = ev(l0, G); G0 = G[r0 == 1]
        if len(G0) < 40: continue
        bestp = None
        for ph in np.arange(0, 4, 1/12):
            lt['phase'] = round(float(ph), 4); rr, _, _ = ev(l, G0); kill = 1 - (rr == 1).mean()
            if 0.25 <= kill <= 0.6 and (bestp is None or abs(kill - 0.4) < abs(bestp[1] - 0.4)): bestp = (ph, kill)
        if bestp is None: print('no laser phase', flush=True); continue
        lt['phase'] = round(float(bestp[0]), 4)
        s = metr(l, G, N2); print('full', s, flush=True)
        if s and s['score'] > 0: best.append((s, l)); print(s, flush=True)
    best.sort(key=lambda o: -o[0]['score'])
    json.dump(best[:15], open(f't132f_back_{idx}_{seed}.json', 'w'), default=float)
    print('tries', i, 'kept', len(best))
