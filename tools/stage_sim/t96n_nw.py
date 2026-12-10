import sys, numpy as np, t96n as K, t96n_c as Cc
p = sys.argv[1].split(':'); E, P = [tuple(map(float, v.split(','))) for v in p[:2]]; fan = float(p[2]); Sn = tuple(map(float, p[3].split(',')))
C2 = tuple(map(float, sys.argv[2].split(','))); X2 = tuple(map(float, sys.argv[3].split(',')))
l = Cc.full(E, P, fan, Sn, C2, X2, 34.0, 65.0, ang=float(sys.argv[4]) if len(sys.argv) > 4 else None)
R, r0 = K.old_sets(); r = K.run(l, R, maxf=4000); nw = np.where((r['res'] == 1) & (r0['res'] != 1))[0]
print('n', len(nw), 'old codes', np.unique(r0['res'][nw], return_counts=True), 'old fr', r0['fr'][nw][:10], 'new fr', r['fr'][nw][:10], 'warped', r['warped'][nw][:10])
print(R[nw][:10])
q = K.run(l, R[nw[:5]], maxf=4000, trace=True); tr = np.array([np.stack(t) for t in q['tr']])
for k in range(min(5, len(nw))):
    f0 = int(r0['fr'][nw[k]]); print(k, 'at old end', np.round(tr[min(f0-1, tr.shape[0]-1), :4, k]), 'path', [tuple(np.round(tr[f, :2, k])) for f in range(max(0, f0-60), min(int(r['fr'][nw[k]]), tr.shape[0]), 40)])
