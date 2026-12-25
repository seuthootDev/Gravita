import sys, json, numpy as np, t156d_g as g
C = json.load(open(sys.argv[1])); K = []
for ci in range(len(C)):
  o, l, S = C[ci]; l.pop('ring', None)
  Ls, a, n, R1 = g.grid(l, 1); X = g.fl_((Ls, a, n, a*0, a*0)); w = np.where(R1.ravel() == 17)[0]; P = g.ring_pts(l, X, w, 600)
  sh = np.array(l['ship']); best = None
  for cx in np.arange(P[:, 0].min() - 60, P[:, 0].max() + 60, 6):
      for cy in np.arange(P[:, 1].min() - 60, P[:, 1].max() + 60, 6):
          d = np.hypot(P[:, 0] - cx, P[:, 1] - cy); dsh = np.hypot(*(sh - (cx, cy)))
          for rr in range(90, 151, 4):
              if dsh < rr + 25 or not g.inb((cx, cy), rr + 10): continue
              f = (d < rr).mean(); k = (f >= .8, -rr if f >= .8 else f)
              if best is None or k > best[0]: best = (k, cx, cy, rr, f)
  print('pts', len(P), 'ship', sh, 'best', best)
  if best and best[4] >= .75: l['ring'] = dict(p=g.rd((best[1], best[2])), r=float(best[3])); o = g.score(l); print(o, flush=True); K.append((o, l, o.get('sol', S)))
K.sort(key=lambda t: -t[0]['s']); json.dump(K, open(sys.argv[2], 'w'))
