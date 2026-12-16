# T132f 밀기 하나(L, A, N) + 두께(침식) 점수 탐색. 앞 구간 = t132f_lay 손 배치, 뒤(자기장·TGF·Goal·위상) 무작위
# python t132f_s1.py <seed> <secs> [base.json]  → t132f_s1_<seed>.json
import sys, json, time, copy, numpy as np, sim33, t132f_lay as T
from scipy.ndimage import binary_erosion
K0 = 230  # 출발 뒤 자기장 근처 frame(대략)
def lattice(l, Lst=2, Ast=3, Nst=2, A=(120, 420), Nmax=72, **kw):
    LS = np.arange(0, 240, Lst); AS = np.arange(A[0], A[1], Ast); NS = np.arange(0, Nmax+1, Nst)
    res = np.zeros((len(LS), len(AS), len(NS)), np.int8); used = np.zeros(res.shape); fz = np.zeros(res.shape, np.int8)
    a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel()
    for i, L in enumerate(LS):
        r = sim33.run(l, L+a, L+a+n, L=int(L), maxf=int(L)+1000, **kw)
        res[i] = r['res'].reshape(len(AS), len(NS)); used[i] = r['used'].reshape(len(AS), len(NS)); fz[i] = np.minimum(r['frz_n'], 1).reshape(len(AS), len(NS))
    return LS, AS, NS, res, used, fz
def core(W):
    return binary_erosion(W, structure=np.ones((3, 3, 3), bool), border_value=0)
def evals(l, full=True):
    LS, AS, NS, res, used, fz = lattice(l); W = res == 1
    if W.sum() < 30: return None
    C = core(W); s = dict(W=int(W.sum()), core=int(C.sum()))
    s['idle'] = int(W[:, :, 0].sum()); s['nofrz'] = int((W & (fz == 0)).sum())
    s['Lw'] = round(float(W.any(axis=(1, 2)).mean()), 3); s['Lcore'] = round(float(C.any(axis=(1, 2)).mean()), 3)
    top = W[:, :, -3:].any(axis=2) & W.any(axis=2)  # 연료 바닥 근처까지 이김 = 상한 없음
    s['unb'] = round(float(top.sum() / max(W.any(axis=2).sum(), 1)), 3)
    s['fuel_ok'] = round(float((W & (used <= 0.9)).sum() / W.sum()), 3)
    if full and C.sum() >= 20:
        def x(l2):
            r2 = lattice(l2)[3] == 1; return round(float((r2 ^ W).sum() / W.sum()), 3), round(float((C & ~r2).sum() / C.sum()), 3)
        l2 = copy.deepcopy(l); l2['planets'][1].pop('ab'); s['mag'] = x(l2)
        l3 = copy.deepcopy(l); l3['planets'][2].pop('ab'); s['tgf'] = x(l3)
        l4 = copy.deepcopy(l); l4['turret'] = [t for t in l4['turret'] if t['kind'] != 'gun']; s['gun'] = x(l4)
        l5 = copy.deepcopy(l); l5['turret'] = [t for t in l5['turret'] if t['kind'] != 'laser']; s['las'] = x(l5)
        # 각 기믹 의존 = 끄면 바뀐 WIN 비율(0번째) — 0.2 미만이면 벌점
        dep = min(s[k][0] for k in ('mag', 'tgf', 'gun', 'las'))
        s['score'] = float(C.sum() * (0 if s['idle'] else 1) * (1 - s['unb'])**2 * s['fuel_ok'] * (1.0 if s['Lw'] <= 0.6 else 0.4) * min(1, dep*5) * (1 if s['nofrz'] == 0 else 0.5))
    return s
def place(r, l):
    l = copy.deepcopy(l)
    cls = int(r.choice([1, 2])); M = (float(r.uniform(950, 1200)), float(r.uniform(470, 690)))
    a = r.uniform(0, 2*np.pi); d = r.uniform(110, 230)
    Tp = (float(np.clip(M[0] + np.cos(a)*d, 900, 1550)), float(np.clip(M[1] + np.sin(a)*d, 60, 700)))
    l['planets'] = l['planets'][:1] + [dict(p=M, cls=cls, ab='mag', spin=int(r.choice([-1, 1]))), dict(p=Tp, cls=0, ab='tgf', phase=round(float(r.uniform(0, 4)), 4))]
    l['G'] = (float(r.uniform(1200, 1540)), float(r.uniform(80, 500)))
    for t in l['turret']:
        if t['kind'] in ('laser', 'gun'): t['phase'] = round(float(r.uniform(0, 4)), 4)
    l['fuel'] = round(float(r.uniform(0.9, 1.4)), 2)
    return l
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time()
    base = T.lay(margin=0.0); best = []; i = 0
    while time.time() - t0 < secs:
        i += 1; l = place(r, base)
        lt = [t for t in l['turret'] if t['kind'] == 'laser'][0]
        l0 = copy.deepcopy(l); l0['turret'] = [t for t in l0['turret'] if t['kind'] != 'laser']
        q = evals(l0, full=False)
        if not q or q['idle'] or q['core'] < 40: continue
        W0 = lattice(l0, Lst=4, Ast=6, Nst=4)[3] == 1; bp = None
        for ph in np.arange(0, 4, 1/6):
            lt['phase'] = round(float(ph), 4); Wc = lattice(l, Lst=4, Ast=6, Nst=4)[3] == 1
            kill = 1 - Wc.sum() / max(W0.sum(), 1); c = core(Wc).sum()
            if 0.25 <= kill <= 0.65 and (bp is None or c > bp[1]): bp = (ph, c)
        if not bp or bp[1] == 0: print('laser scan fail', flush=True); continue
        lt['phase'] = round(float(bp[0]), 4)
        tg = l['planets'][2]; l3 = copy.deepcopy(l); l3['planets'][2].pop('ab'); W3 = lattice(l3, Lst=4, Ast=6, Nst=4)[3] == 1; bp = None
        for ph in np.arange(0, 4, 1/6):
            tg['phase'] = round(float(ph), 4); Wc = lattice(l, Lst=4, Ast=6, Nst=4)[3] == 1
            dep = (Wc ^ W3).sum() / max(W3.sum(), 1); c = core(Wc).sum()
            if dep >= 0.2 and (bp is None or c > bp[1]): bp = (ph, c)
        if not bp or bp[1] == 0: print('tgf scan fail', flush=True); continue
        tg['phase'] = round(float(bp[0]), 4)
        s = evals(l); print(s, flush=True)
        if s.get('score', 0) > 0:
            best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't132f_s1_{seed}.json', 'w'), default=float)
    print('tries', i, 'kept', len(best))
