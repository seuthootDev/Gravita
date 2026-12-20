# t142j_fin2 후보 국소 다듬기(언덕 오르기): 대칭 유지하며 수치 흔듦, Goal·소행성 다시 고름. python t142j_fin2_hc.py <in.json> <secs> <out.json>
import sys, os, json, time, copy, math, numpy as np, sim37, t142j_fin2 as f
src = json.load(open(sys.argv[1])); s0, l0 = src[0]; secs = float(sys.argv[2]); r = np.random.default_rng(int(os.environ.get('SEED', 0)))
X0 = l0['ship'][0]; f.X0 = X0; f.Y0 = l0['ship'][1]; GR = f.GR
def fit(l):
    l = copy.deepcopy(l); l.pop('ast', None); l.pop('G', None)
    res, trs = f.runs(l)
    P = np.concatenate([t[len(t)//4:] for t in trs if len(t) > 8])
    cand = P[(np.abs(P[:, 0] - X0) < 30) & (P[:, 1] < f.Y0 - 250) & (P[:, 1] > 50)]
    if not len(cand): return 0, l
    cand = cand[np.random.default_rng(0).choice(len(cand), min(80, len(cand)), replace=False)]
    cnt = [sum(1 for t in trs if len(t) and (np.hypot(*(t - c).T) < GR - 2).any()) for c in cand]
    c = cand[int(np.argmax(cnt))]; l['G'] = f.rd(c)
    lg = copy.deepcopy(l); lg['geo'] = []; _, tg = f.runs(lg, [0]); st_ = tg[0]
    ks = [k for k in range(10, len(st_)) if st_[k][1] < f.Y0 - 120 and np.hypot(*(st_[k] - c)) > 60]
    if not ks: return 0, l
    bo = max(((min(float(np.hypot(*(t - st_[k]).T).min()) for t in trs if len(t)), k) for k in ks[::3]))
    if bo[0] <= 22: return 0, l
    l['ast'] = [dict(p=f.rd(st_[bo[1]]), v=(0.0, 0.0), phase=0.0)]
    fr = float((f.runs(l)[0] == 1).mean()); lg = copy.deepcopy(l); lg['geo'] = []
    if os.environ.get('FRBW'):
        lo = copy.deepcopy(l); lo['planets'][0].update(item='ability_off', strong=False); fo = float((f.runs(lo)[0] == 1).mean()); fr = fr - float(os.environ['FRBW'])*max(0.0, fo - 0.5)
    if (f.runs(lg)[0] == 1).any(): return 0, l
    return fr, l
def mut(l):
    l = copy.deepcopy(l); k = r.integers(8); sc = float(os.environ.get('SC', 1.0))
    if k == 6:
        ph = round((l['geo'][0]['phase'] + r.normal(0, 0.3)*sc) % l['geo'][0]['flip'], 2)
        for g_ in l['geo']: g_['phase'] = ph
        return l
    if k == 7: l['vmax'] = round(max(-l['v0'][1], l['vmax'] + r.normal(0, 10)*sc), 1); return l
    if k == 0: v = -l['v0'][1] + r.normal(0, 6)*sc; l['v0'] = (0.0, -v); l['vmax'] = round(max(v, l['vmax']), 1)
    elif k == 1:
        dr = r.normal(0, 3)*sc
        for g_ in l['geo']: g_['r'] = round(max(20, g_['r'] + dr), 1)
    elif k == 2:
        y = l['geo'][0]['p'][1] + r.normal(0, 6)*sc; gp = r.normal(0, 3)*sc
        ys = [g_['p'][1] for g_ in l['geo']]; d1 = ys[0] - ys[1] + gp
        for i, g_ in enumerate(l['geo']): g_['p'] = (X0, round(y - i*d1, 1))
    elif k == 3:
        dx = abs(l['planets'][1]['p'][0] - X0) + r.normal(0, 8)*sc
        for i, sg in ((1, -1), (2, 1)): l['planets'][i]['p'] = (round(X0 + sg*dx, 1), l['planets'][i]['p'][1])
    elif k == 4:
        y = l['planets'][1]['p'][1] + r.normal(0, 8)*sc
        for i in (1, 2): l['planets'][i]['p'] = (l['planets'][i]['p'][0], round(y, 1))
    else:
        p = l['planets'][0]['p']; l['planets'][0]['p'] = (X0, round(p[1] + r.normal(0, 5)*sc, 1)); l['planets'][0]['phase'] = round((l['planets'][0]['phase'] + r.normal(0, 0.2)) % 3, 2)
    return l
t0 = time.time(); bf, bl = fit(l0); print('start', bf, flush=True); it = 0
while time.time() - t0 < secs:
    it += 1; c = mut(bl); fr, cl = fit(c)
    if fr > bf: bf, bl = fr, cl; print(it, round(bf, 3), flush=True); json.dump([(dict(fr=bf), bl)], open(sys.argv[3], 'w'), default=float)
print('done', it, bf)
