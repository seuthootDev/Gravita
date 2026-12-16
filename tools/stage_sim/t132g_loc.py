# T132g 지역 탐색: 상한 있는 WIN 두께 키우기 + 꾹 WIN 줄이기 + A 창 좁히기, 방치 0
# python t132g_loc.py <in.json> <idx> <seed> <secs> <out.json>
import sys, json, time, copy, numpy as np, sim33, t132g_s as S
def ok(l):
    W2 = np.array(l['worm'][1]['p']); G = np.array(l['G']); W1 = np.array(l['worm'][0]['p']); B = np.array(l['bh'][0])
    pts = [np.array(t['p']) for t in l['turret']] + [np.array(l['turret'][0]['p']) + S.dv(l['turret'][0]['aim'])*l['turret'][0]['reach']] \
        + [np.array(p) for p in l['rail'][0]['pts']] + [np.array(l['ship'])]
    for X in (W2, G):
        if not S.inside(X, 55) or min(np.hypot(*(X - p)) for p in pts) < 140 or np.hypot(*(X - B)) < 330: return False
    return S.inside(W1, 50) and np.hypot(*(W2 - G)) > 90
def sc(l):
    if not ok(l): return dict(bad=1), 0.0
    LS, AS, NS, res, used = S.lattice(l, 4, 3, 2); W = res == 1
    if W.sum() < 40: return dict(W=int(W.sum())), 0.0
    nmax = int(np.ceil(l['fuel']*60)); hold = np.zeros(W.shape[:2], bool)
    for i, L in enumerate(LS): hold[i] = sim33.run(l, L + AS, L + AS + 400, L=int(L), maxf=int(L) + 1400)['res'] == 1
    g = W.any(axis=2); top = (hold | W[:, :, NS >= nmax - 6].any(axis=2)) & g
    Wb = W & ~top[:, :, None]; C = S.core(Wb); unb = top.sum() / max(g.sum(), 1)
    Lw = g.any(axis=1).mean(); Af = g[g.any(axis=1)].mean(); fo = (W & (used <= 0.9)).sum() / W.sum()
    s = dict(W=int(W.sum()), bcore=int(C.sum()), unb=round(float(unb), 3), hold=int(hold.sum()), Lw=round(float(Lw), 3), Af=round(float(Af), 3), fo=round(float(fo), 3))
    v = C.sum() * (1 - unb)**3 * (1.2 - Af) * (1 if Lw <= 0.6 else 0.4) * fo
    if v > 0:
        W2 = S.lattice(S.without(l, 'shell'), 4, 3, 2)[3] == 1; dep = float((W2 ^ W).sum() / W.sum()); s['sdep'] = round(dep, 3); v *= min(1.0, dep*2.5)
    if v > 0:
        s['idle'] = S.idle_n(l, 3)
        if s['idle']: v = 0
    return s, float(v)
def jig(r, l):
    l = copy.deepcopy(l); k = r.integers(9)
    def mv(p, sd): return (float(p[0] + r.normal(0, sd)), float(p[1] + r.normal(0, sd)))
    if k == 0: l['bh'][0] = mv(l['bh'][0], 12); l['clouds'][0]['p'] = l['bh'][0]
    if k == 1:
        W2 = np.array(l['worm'][1]['p']); G = np.array(l['G']); dd = np.array(mv((0, 0), 40)); l['worm'][1]['p'] = tuple(map(float, W2 + dd)); l['G'] = tuple(map(float, G + dd))
    if k == 2: l['G'] = mv(l['G'], 20)
    if k == 3: t = l['turret'][1]; t['phase'] = round(float((t['phase'] + r.normal(0, 0.15)) % 4), 3)
    if k == 4: t = l['turret'][1]; t['reach'] = round(float(np.clip(t['reach'] + r.normal(0, 30), 150, 850)), 1)
    if k == 5: l['fuel'] = round(float(np.clip(l['fuel'] + r.normal(0, 0.08), 0.6, 1.6)), 2)
    if k == 6: t = l['turret'][0]; t['phase'] = round(float((t['phase'] + r.normal(0, 0.2)) % 8), 3)
    if k == 7: l['worm'][0]['p'] = mv(l['worm'][0]['p'], 6)
    if k == 8: l['vmax'] = float(np.clip(l.get('vmax', 410.0) + r.normal(0, 30), 250, 410))
    return l
if __name__ == '__main__':
    l = json.load(open(sys.argv[1]))[int(sys.argv[2])]; l = l[1] if isinstance(l, list) else l
    seed = int(sys.argv[3]); secs = float(sys.argv[4]); out = sys.argv[5]; t0 = time.time(); r = np.random.default_rng(seed)
    s, v = sc(l); print('start', round(v, 1), s, flush=True); best = (s, v, l)
    while time.time() - t0 < secs:
        l2 = jig(r, best[2]); s2, v2 = sc(l2)
        if v2 > best[1]: best = (s2, v2, l2); print(round(v2, 1), s2, flush=True); json.dump([(best[0], best[2])], open(out, 'w'), default=float)
    json.dump([(best[0], best[2])], open(out, 'w'), default=float)
