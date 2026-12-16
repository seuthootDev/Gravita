# T132f 지역 탐색 2: 상한 있는 WIN의 두께(침식)를 키우고 꾹 WIN(N ≥ 연료 바닥 근처에서도 이김)을 줄임
# python t132f_loc2.py <in.json> <seed> <secs> <out.json>
import sys, json, time, copy, numpy as np, t132f_s1 as S
def sc(l):
    nmax = int(np.ceil(l['fuel']*60))
    LS, AS, NS, res, used, fz = S.lattice(l, Lst=4, Ast=3, Nst=2, A=(120, 360), Nmax=nmax + 2); W = res == 1
    top = W[:, :, NS >= nmax - 4].any(axis=2)  # 연료 바닥까지 꾹 이기는 (L, A)
    Wb = W & ~top[:, :, None]; C = S.core(Wb); g = W.any(axis=2)
    unb = top.sum() / max(g.sum(), 1); idle = sum(int(S.sim33.run(l, [L], [L], L=int(L), maxf=int(L)+1000)['res'][0] == 1) for L in range(240)); Lc = C.any(axis=(1, 2)).mean()
    v = C.sum() * (1 - unb)**3 * (0 if idle else 1) * (1 if Lc <= 0.6 else 0.5) * ((W & (used <= 0.9)).sum() / max(W.sum(), 1))
    return dict(W=int(W.sum()), bcore=int(C.sum()), unb=round(float(unb), 3), idle=int(idle), Lc=round(float(Lc), 3)), float(v)
def jig(r, l):
    l = copy.deepcopy(l); k = r.integers(10)
    if k == 0: p = l['planets'][1]['p']; l['planets'][1]['p'] = (p[0] + r.normal(0, 12), p[1] + r.normal(0, 12))
    if k == 1: p = l['planets'][2]['p']; l['planets'][2]['p'] = (p[0] + r.normal(0, 12), p[1] + r.normal(0, 12))
    if k == 2: g = l['G']; l['G'] = (float(np.clip(g[0] + r.normal(0, 25), 60, 1540)), float(np.clip(g[1] + r.normal(0, 25), 60, 696)))
    if k == 3: l['planets'][2]['phase'] = round(float((l['planets'][2]['phase'] + r.normal(0, 0.2)) % 4), 4)
    if k == 4: t = [t for t in l['turret'] if t['kind'] == 'laser'][0]; t['phase'] = round(float((t['phase'] + r.normal(0, 0.1)) % 4), 4)
    if k == 5: t = [t for t in l['turret'] if t['kind'] == 'gun'][0]; t['phase'] = round(float((t['phase'] + r.normal(0, 0.15)) % 4), 4)
    if k == 6: l['fuel'] = round(float(np.clip(l['fuel'] + r.normal(0, 0.08), 0.5, 1.5)), 2)
    if k == 7: l['planets'][1]['cls'] = 3 - l['planets'][1]['cls']
    if k == 8: g = l['G']; l['G'] = (float(r.uniform(1000, 1540)), float(r.uniform(60, 690)))
    if k == 9: l['planets'][1]['spin'] = -l['planets'][1]['spin']; l['G'] = (float(r.uniform(1000, 1540)), float(r.uniform(60, 690)))
    return l
if __name__ == '__main__':
    src = json.load(open(sys.argv[1])); l = src[0][1]; seed = int(sys.argv[2]); secs = float(sys.argv[3]); out = sys.argv[4]; t0 = time.time()
    r = np.random.default_rng(seed); s, v = sc(l); print('start', round(v, 1), s, flush=True); best = (s, v, l)
    while time.time() - t0 < secs:
        l2 = jig(r, best[2]); s2, v2 = sc(l2)
        if v2 > best[1]: best = (s2, v2, l2); print(round(v2, 1), s2, flush=True); json.dump([(best[0], best[2])], open(out, 'w'), default=float)
