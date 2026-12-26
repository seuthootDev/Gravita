# T158a: 틀린 요소 자리 훑기 — 방 A ▲·◆(웜홀 입구 곁), 방 B ●·◆(띠 자리 곁): 층 2 문 B 0 · 층 3 Goal 0 인 것.
import json, copy, itertools, numpy as np, sim43, t158a_g as g, t158a_fast as F, t158a_dbl as Db
D, l = Db.D, Db.l; wi = l['WA'][0]; pb = l['WB_']['p']
Ls, As = np.arange(0, 240, 4), np.arange(0, 216, 6)
def G(n): N = np.arange(3, n + 1, 4); return [x.ravel() for x in np.meshgrid(Ls, As, N, indexing='ij')]
X2, X3 = G(int(D['fuel2']*60)), G(int(D['fuel3']*60))
def hb(el): return int((F.run(g.full(dict(l), 2, elA=el), *X2, maxf=900)['res'] == 17).sum())
def gw(ea, eb): return int((F.run(sim43.main3(dict(D, elemsA=[ea, ea, ea], elemsB=[eb, eb, eb]), 0, 0), *X3, maxf=900)['res'] == 1).sum())
offs = [(0, 0), (0, -70), (0, 70), (-70, 0), (70, 0), (50, 50), (-50, -50), (50, -50), (-50, 50)]
res = {'A1': [], 'A2': [], 'B1': [], 'B2': []}
for (dx, dy), ang in itertools.product(offs, [0.0, 0.785, 1.571, 2.356]):
    p = (wi[0] + dx, wi[1] + dy); e = dict(refl=[dict(p=p, ang=ang, len=110.0)]); h = hb(e)
    if h == 0:
        w = sum(gw(e, eb) for eb in D['elemsB']); res['A1'].append((w, p, ang)); print('A1', p, ang, 'hb 0 g', w, flush=True)
for (dx, dy), cls, sp in itertools.product(offs, [0, 1, 2], [1, -1]):
    p = (wi[0] + dx, wi[1] + dy); e = dict(planets=[dict(p=p, cls=cls, ab='mag', spin=sp)]); h = hb(e)
    if h == 0:
        w = sum(gw(e, eb) for eb in D['elemsB']); res['A2'].append((w, p, cls, sp)); print('A2', p, cls, sp, 'hb 0 g', w, flush=True)
ea0 = D['elemsA'][0]
for (dx, dy), ex in itertools.product(offs, [(1450., 800.), (150., 150.), (1450., 120.), (800., 820.)]):
    p = (pb[0] + dx, pb[1] + dy); e = dict(worm=[dict(p=p, partner=1, off=(0., 0.)), dict(p=ex, partner=-1, exit=True, off=(0., 0.))]); w = gw(ea0, e)
    res['B1'].append((w, p, ex))
    if w == 0: print('B1', p, ex, flush=True)
for (dx, dy), cls, sp in itertools.product(offs, [0, 1, 2], [1, -1]):
    p = (pb[0] + dx, pb[1] + dy); e = dict(planets=[dict(p=p, cls=cls, ab='mag', spin=sp)]); w = gw(ea0, e)
    res['B2'].append((w, p, cls, sp))
    if w == 0: print('B2', p, cls, sp, flush=True)
json.dump(res, open('_t158a_wrong.json', 'w'), default=float); print({k: sum(1 for x in v if x[0] == 0) for k, v in res.items()})
