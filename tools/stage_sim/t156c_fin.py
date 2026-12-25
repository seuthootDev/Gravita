# T156c 마감: t156c_w1.json[2](3바퀴 WAD 후보, INBOX 2026-12-26 00:00 ①) → 박자 D 당김(C22) t156c_c.json → 검사 · 별 · 아이템.
# python t156c_fin.py shift | star <secs> | item | chk
import os, sys, json, copy, math, time, numpy as np, t156c_g as G, t152c_g as g
PER = 3600; D = 534; SOL0 = [734, 20, 33, 178, 7]; SOL = [SOL0[0] - D] + SOL0[1:]
md = sys.argv[1]
def top(l, V, k=40, **kw): return sorted([(min(min(b), 12), sum(min(x, 15) for x in b), b, v) for _, b, v in g.pick(l, V, k, 500, **kw)], key=lambda x: (-x[0], -x[1]))
if md == 'shift':
    o, l, S = json.load(open('t156c_w1.json'))[2]; n = copy.deepcopy(l)
    for p in [p for p in n['planets'] if 'phase' in p]:
        per = 900 if p.get('ab') == 'magnetar' else 240
        p['phase'] = round(((p['phase']*60 + D) % per)/60, 6)
    for t in n['turret']: t['phase'] = round(((t['phase']*60 + D) % t['period'])/60, 6)
    for w in n['worm']:
        if 'ph' in w: w['ph'] = int((w['ph'] + D) % 240)
    for h in n['smbh']: h['phase'] = round((h['phase'] + D*360/360) % 360, 3)
    json.dump([(o, n, SOL)], open('t156c_c.json', 'w'))
    r = np.random.default_rng(0); m = 20000; L = r.integers(0, PER, m); X = [r.integers(0, 150, m), r.integers(1, 37, m), r.integers(0, 300, m), r.integers(1, 40, m)]
    a = G.F.run(l, L, *X, maxf=1000); b = G.F.run(n, (L - D) % PER, *X, maxf=1000)
    print('diff res', int((a['res'] != b['res']).sum()), 'fr', int((a['fr'] != b['fr']).sum()), 'wins', int((a['res'] == 1).sum()), '/', m)
    print('sol', SOL, G.go(n, [[x] for x in SOL])['res'], 'bd', g.bands(n, SOL))
    sys.exit()
o, l, S = json.load(open('t156c_c.json'))[0]
X = G.X_(l, m=3000); w, _ = G.Wn(l, X); V = g.wins(X, w); print('wins', len(V), 'Lw', w.any(1).mean().round(3), flush=True)
if md == 'star':
    q, T = G.xy(l, SOL); ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [w_['p'] for w_ in l['worm']] + [l['smbh'][0]['p'], l['G'], l['ship']]
    V2 = V[np.random.default_rng(1).permutation(len(V))[:3000]]; qq = G.go(l, list(V2.T), trace=True); x = G.V_([t[0] for t in qq['tr']]); y = G.V_([t[1] for t in qq['tr']]); fr = np.arange(len(x))[:, None]; x[fr >= qq['fr'][None]] = np.nan
    e = int(q['fr'][0]); TT = T[:e]; C = []
    x = x[::2]; y = y[::2]
    for px in np.arange(60., 1560., 14.):
        for py in np.arange(60., 700., 14.):
                if np.hypot(TT[:, 0] - px, TT[:, 1] - py).min() < G.F.M.STAR_R + 12: continue  # 기본 해법은 별을 안 먹음
                if not g.inb((px, py), 50) or min(math.dist((px, py), p) for p in ob) < 72 or math.dist((px, py), l['smbh'][0]['p']) < 200: continue
                s = float((np.nanmin(np.hypot(x - px, y - py), 0) < G.F.M.STAR_R).mean())
                if float(os.environ.get('SLO', .15)) <= s <= .35: C.append((round(px), round(py), s))
    C = list(set(C)); print('spots', len(C), flush=True); out = []; r = np.random.default_rng(0); t1 = time.time()
    for i in r.permutation(len(C)):
        if time.time() - t1 > float(sys.argv[2]): break
        px, py, s = C[i]; l2 = dict(l, star=(px, py)); W = V2[G.go(l2, list(V2.T))['got']]
        if len(W) < 5: continue
        b = top(l2, W, int(os.environ.get('SK', 30)), got=True)[0]; out.append((b[0], b[1], (px, py), round(s, 2), b[2], [int(z) for z in b[3]])); print('cand', out[-1], flush=True)
    out.sort(key=lambda x: (-x[0], -x[1])); [print('star', x) for x in out[:6]]
if md == 'item':
    l3 = g.off(l, ('planets', G.FM), 'ability_off'); w3, _ = G.Wn(l3, X); nw = w3 & ~w; print('flare off Lw', w3.any(1).mean().round(3), 'new', int(nw.sum()))
    Vn = g.wins(X, nw); Vn = Vn[Vn[:, 0] <= 600]; [print('item', b) for b in top(l3, Vn, 30)[:4]]
    l4 = g.off(l, ('turret', G.BU), 'ability_off'); w4, _ = G.Wn(l4, X); print('seal off Lw', w4.any(1).mean().round(3))
