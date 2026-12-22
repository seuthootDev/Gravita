# T152c: 구조는 두고 용암 자리·연료·Goal을 조금씩 옮겨 "용암이 관여 + 급유·밀기 2·꾹 우회로 줄이기". python t152c_lv.py <seed> <secs> [save]
import sys, json, time, copy, math, numpy as np, t152c_g as g
o, l0, S0 = json.load(open('t152c_c.json'))[0]; r = np.random.default_rng(int(sys.argv[1]) if sys.argv[1:] and sys.argv[1].isdigit() else 0); t0 = time.time(); LV = g.LV
def X_(l, m=600, seed=11):
    rr = np.random.default_rng(seed); T = g.tk(l); I = lambda a, b: rr.integers(a, b, m); return [np.arange(0, g.PER, 3), I(0, 120), I(1, T + 1), I(0, 260), I(1, 3*T + 1)]  # N2는 급유 뒤 탱크까지
def W(l, X, nf=False):
    o_ = g.F.M.SPRITE_FUEL
    if nf: g.F.M.SPRITE_FUEL = 0.0
    try: return g.res(l, X) == 1
    finally: g.F.M.SPRITE_FUEL = o_
def ev(l):
    X = X_(l); w = W(l, X); n = int(w.sum())
    if n < 10: return -1, {}
    Lw = float(w.any(1).mean()); a = np.arange(0, 300, 3); T = g.tk(l); h = float((g.res(l, [X[0], a, a*0 + 4*T, a*0, a*0]) == 1).any(1).mean())
    np2 = float((W(l, g.z(X, 4))).sum()/n); nrf = float(W(l, X, True).sum()/n); wl = W(g.off(l, ('planets', LV)), X); lv = float(((w & ~wl).sum() + (wl & ~w).sum())/n)
    wc = W(g.off(l, ('turret', 0)), X); cr = float((w & ~wc).sum()/n)
    E = math.exp; s = E(-8*max(0, .12 - Lw)/.12) * E(-3*max(0, Lw - .3)) * E(-4*max(0, np2 - .1)) * E(-3*max(0, nrf - .2)) * E(-40*max(0, h - .0)) * E(-3*max(0, .3 - lv)) * E(-3*max(0, .6 - cr)) * min(1, n/150)**.3
    return s, dict(n=n, Lw=round(Lw, 3), np2=round(np2, 2), nrf=round(nrf, 2), hold=round(h, 2), lv=round(lv, 2), cr=round(cr, 2))
if __name__ == '__main__':
    best = (ev(l0), l0); print('start', best[0], flush=True); it = 0
    while time.time() - t0 < float(sys.argv[2]):
        l = copy.deepcopy(best[1]); k = r.integers(0, 4); it += 1
        if k <= 1: p = l['planets'][LV]; p['p'] = g.rd(np.array(p['p']) + r.normal(0, 40 if k == 0 else 12, 2))
        elif k == 2: l['fuel'] = round(float(np.clip(l['fuel'] + r.choice([-1, 1])*.0167, .1, .3)), 4)
        else: l['G'] = g.rd(np.array(l['G']) + r.normal(0, 10, 2))
        P = [q['p'] for q in l['planets']]
        if not all(g.inb(p, 55) for p in P) or min(g.dist(P[LV], q) for q in P[:LV] + [l['G'], l['refl'][0]['p']] + [t['p'] for t in l['turret']]) < 150 or not g.inb(l['G'], 55): continue
        e = ev(l)
        if e[0] > best[0][0]: best = (e, l); print(round(time.time() - t0), e, l['planets'][LV]['p'], l['fuel'], l['G'], flush=True)
    print('it', it, best[0])
    if 'save' in sys.argv: json.dump([[o, best[1], S0]], open('t152c_c.json', 'w')); print('saved')
