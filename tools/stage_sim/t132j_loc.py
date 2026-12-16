# T132j 지역 탐색: python t132j_loc.py <in.json> <idx> <out.json> <secs> <seed>
import sys, json, time, copy, numpy as np, sim33, t132j_lay as T
def ev(l):
    LS, AS, NS, R, _ = T.grid(l, 3, 3, 1); W = R == 1
    if W.sum() < 100: return None
    dep = T.depth(W, (3, 3, 1)); hold = float(W[:, :, -2:].any(axis=2).sum())/max(1, W.any(axis=2).sum())
    idle = sum(int(sim33.run(l, [L], [L], L=int(L), maxf=int(L) + 1800)['res'][0] == 1) for L in range(0, 480, 4))
    q = copy.deepcopy(l); q['turret'].pop(2); nf = float(((T.grid(q, 6, 6, 2)[3] == 1) != (T.grid(l, 6, 6, 2)[3] == 1)).sum())/max(1, (T.grid(l, 6, 6, 2)[3] == 1).sum())
    Lw = float(W.any(axis=(1, 2)).mean())
    s = dict(W=int(W.sum()), depth=round(dep, 2), hold=round(hold, 2), idle=idle, nofz=round(nf, 2), Lw=round(Lw, 2))
    s['score'] = dep*(idle == 0)*min(1, nf/0.3)*(1 - hold)*(1 if Lw <= 0.6 else 0.7)
    return s
def jit(r, l):
    q = copy.deepcopy(l); k = r.integers(6); s = r.uniform(0.3, 1.0)
    if k == 0: t = q['turret'][2]; t['p'] = tuple(np.array(t['p']) + r.normal(0, 25*s, 2)); t['aim'] += r.normal(0, 5*s); t['reach'] += r.normal(0, 30*s)
    elif k == 1: t = q['turret'][2]; t['phase'] = (t['phase'] + r.normal(0, 0.3*s)) % 4
    elif k == 2: p = q['planets'][0]; p['p'] = tuple(np.array(p['p']) + r.normal(0, 25*s, 2)); p['dir'] += r.normal(0, 8*s); p['phase'] = (p['phase'] + r.normal(0, .2*s)) % 4
    elif k == 3: q['G'] = tuple(np.array(q['G']) + r.normal(0, 30*s, 2))
    elif k == 4 and q["worm"]: q["worm"][1]["p"] = tuple(np.array(q["worm"][1]["p"]) + r.normal(0, 25*s, 2))
    else: t = q['turret'][1]; t['phase'] = (t['phase'] + r.normal(0, 0.3*s)) % 4
    return q
if __name__ == '__main__':
    src, idx, out, secs, seed = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4]), int(sys.argv[5])
    l = json.load(open(src))[idx][1]; r = np.random.default_rng(seed); t0 = time.time()
    s = ev(l); print('start', s, flush=True); best = (s, l)
    while time.time() - t0 < secs:
        q = jit(r, best[1]); s2 = ev(q)
        if s2 and s2['score'] > best[0]['score']:
            best = (s2, q); print(round(time.time() - t0), s2, flush=True); json.dump([best], open(out, 'w'), default=float)
    json.dump([best], open(out, 'w'), default=float); print('done', best[0])
