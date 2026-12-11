# T96r 국소 탐색: t96r_search 최고안 둘레. python t96r_refine.py <seed> <초> [시작 json]
import t96r as R, t96i as I, numpy as np, time, sys, json
t = time.time(); rng = np.random.default_rng(int(sys.argv[1])); TL = float(sys.argv[2])
P0 = dict(F2=[1541, 261], rb=440.0, rs=240.0, Xj=1050.0, xa=1377.0, ha=72.29821365088594, tb=0.48201670829587484, hb=-155.13671322593217, ext=70.0, fo=10.0, off=8.0)
if len(sys.argv) > 3: P0 = json.load(open(sys.argv[3]))
def ev(P):
    R.OFF[0] = P['off']; R.FL_EXT[0] = P['ext']; R.FL_OFF[0] = P['fo']
    lay = R.build_x(tuple(P['F2']), P['rb'], P['rs'], 7, 4, P['Xj'], flats=((('x', P['xa']), P['ha']), (P['tb'], P['hb'])))
    G = lay['G']; Pb = np.array([b['p'] for b in lay['refl'][-2:]])
    if not (60 < G[1] < 590) or Pb[:, 1].min() < 40 or Pb[:, 1].max() > 610: return -1, None
    q = R.quick(lay); w = q[4]['res'] == 1
    mb = int(np.median(q[4]['bounces'][w])) if w.any() else 0
    if mb < 4 or P['ext'] > 90: return -1, q
    import sim24 as S
    r = S.run(lay, [30, 30], [138, 133], L=R.LF, maxf=3000)  # 기본·별 해법: 둘 다 WIN, 별은 별, 기본은 평판까지(튕김 4)
    if not (r['res'] == 1).all() or not r['got'][1] or r['bounces'][0] < 4: return -1, q
    return q[0], q
best, q = ev(P0); e0 = I.evaluate(R.lay_from(P0), quick=True)
if e0['new_win'] or e0['new_endless']: best = 0.0
print('start %.4f' % best, e0['new_win'], flush=True)
STEP = dict(F2=12, rb=20, rs=15, Xj=6, xa=10, ha=3, tb=0.04, hb=3, ext=10, fo=3, off=2)
while time.time()-t < TL:
    P = json.loads(json.dumps(P0))
    for k in rng.choice(list(STEP), size=int(rng.integers(1, 4)), replace=False):
        if k == 'F2': P['F2'] = [int(P['F2'][0] + rng.integers(-STEP[k], STEP[k]+1)), int(P['F2'][1] + rng.integers(-STEP[k], STEP[k]+1))]
        else: P[k] = float(P[k] + rng.normal()*STEP[k])
    s, q = ev(P)
    if s > best:
        R.lay_from(P); e = I.evaluate(R.lay_from(P), quick=True)
        if e['new_win'] or e['new_endless']: continue
        best, P0 = s, P; print('%.4f base %.3f star %.3f' % (s, q[1], q[2]), json.dumps(P), '%.0fs' % (time.time()-t), flush=True)
json.dump(P0, open('_r_best%s.json' % sys.argv[1], 'w')); print('best %.4f' % best)
