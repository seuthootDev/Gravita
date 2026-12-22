# T152d: 하는 일 없는 극저온(turret 2)을 본 맵 2 해법 길의 문으로 — 창 15% 지키며 원본과 차이 ≥ .3. python t152d_gate.py <in> <seed> <secs> <out>
import sys, json, time, copy, numpy as np, t152d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; r = np.random.default_rng(int(sys.argv[2])); t0 = time.time()
def grid(l, mode, fuel, Ls=np.arange(0, g.PER, 4), A=np.arange(0, 151, 6), st=3):
    a, n = [x.ravel() for x in np.meshgrid(A, np.arange(2, int(round(fuel*60)) + 1, st), indexing='ij')]
    return g.go(l, g.fl_((Ls, a, n, a*0, a*0)), mode)['res'].reshape(len(Ls), -1)
def byp(l): return int((grid(l, 0, l['fuel']) == 1).sum() + (grid(l, 1, l['tf']) == 1).sum())
w0 = grid(l, 2, l['fuel']) == 1; b0 = byp(l); print('win', w0.any(1).mean(), w0.sum(), 'byp', b0, flush=True)
q, T = g.xy(l, S); best = (-1, None, None)
while time.time() - t0 < float(sys.argv[3]):
    k = int(r.integers(len(T)//3, len(T) - 3)); cr = g.shell(r, T, k, r.uniform(150, 300), 'freeze', 240, ang=(20, 110))
    if not g.inb(cr['p'], 30): continue
    l2 = copy.deepcopy(l); l2['turret'][2] = cr
    if not g.ok(l2): continue
    for ph in r.permutation(60)[:6]:
        cr['phase'] = round(ph*4/60, 4); w = grid(l2, 2, l['fuel']) == 1; wl = w.any(1).mean()
        if wl < .15 or w.sum() < .5*w0.sum(): continue
        lo = copy.deepcopy(l2); lo['turret'][2]['strong'] = False; wo = grid(lo, 2, l['fuel']) == 1; ch = ((w & ~wo).sum() + (wo & ~w).sum())/w.sum()
        off = g.off(l2, ('turret', 2)); wf = grid(off, 2, l['fuel']) == 1; lost = (w & ~wf).sum()/w.sum()
        s = min(ch, .4) + min(lost, .3) + .2*min(wl, .2)
        if s > best[0]:
            b = byp(l2)
            if b > b0 + 2: continue
            best = (s, copy.deepcopy(l2), dict(wl=round(wl, 3), ch=round(ch, 2), lost=round(lost, 2), byp=b)); print(round(time.time()-t0), round(s, 3), best[2], cr, flush=True)
json.dump([[best[2] or {}, best[1] or l, S]], open(sys.argv[4], 'w')); print('done', best[2])
