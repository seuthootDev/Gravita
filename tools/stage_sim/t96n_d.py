import sys, numpy as np, t96n as K, t96n_c as Cc, t96n_chk as Ch
p = sys.argv[1].split(':'); E, P = [tuple(map(float, v.split(','))) for v in p[:2]]; fan = float(p[2]); Sn = tuple(map(float, p[3].split(',')))
C2 = tuple(map(float, sys.argv[2].split(','))); X2 = tuple(map(float, sys.argv[3].split(','))); RC = float(sys.argv[4]); d = float(sys.argv[5])
l = Cc.full(E, P, fan, Sn, C2, X2, RC, d); print('G', l['G'])
g, sw, sn, c, q, C, r0, w = Ch.goal_rate(l); win = q['res'] == 1
print('goal %.4f star %d/%d' % (g, sw, sn), c, 'finale frames', np.percentile(q['fr'][win] - r0['fr'][w][win], [0, 50, 100]))
o = K.run(K.old_lay(), K.rows()[w], maxf=2400, trace=True); tr = np.array([np.stack(t) for t in o['tr']]); st = np.array([tr[min(int(r0['fr'][i]) - 1, tr.shape[0]-1), :, k] for k, i in enumerate(w)])
sp = np.hypot(st[:, 2], st[:, 3]); ang = np.degrees(np.arctan2(st[:, 3], st[:, 2]))
for code in np.unique(q['res']):
    m = q['res'] == code
    print(K.NAMES.get(int(code)), m.sum(), 'ang', np.round(np.percentile(ang[m], [5, 50, 95])), 'sp', np.round(np.percentile(sp[m], [5, 50, 95])), 'heat?', 'fr', np.round(np.percentile(q['fr'][m]-r0['fr'][w][m], [5, 50, 95])))
if len(sys.argv) > 6: print('puzzle', Ch.puzzle_check(l))
