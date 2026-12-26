import sys, json, time, numpy as np, t156d_mv, t156d_g as g
C = json.load(open(sys.argv[1])); K = []; t0 = time.time()
for ci in range(len(C)):
  if time.time() - t0 > 250: break
  o, l, S = C[ci]; l.pop('ring', None)
  Ls, a, n, R1 = g.grid(l, 1, Ls=np.arange(0, g.PER, 8)); X = g.fl_((Ls, a, n, a*0, a*0)); w = np.where(R1.ravel() == 17)[0]; P = g.ring_pts(l, X, w, 500)
  sh = np.array(l['ship']); best = None
  for cx in np.arange(P[:, 0].min() - 60, P[:, 0].max() + 60, 8):
      for cy in np.arange(P[:, 1].min() - 60, P[:, 1].max() + 60, 8):
          d = np.hypot(P[:, 0] - cx, P[:, 1] - cy); dsh = np.hypot(*(sh - (cx, cy)))
          for rr in range(90, 151, 6):
              if dsh < rr + 25 or not g.inb((cx, cy), rr + 10): continue
              f = (d < rr).mean(); k = (f >= .8, -rr if f >= .8 else f)
              if best is None or k > best[0]: best = (k, cx, cy, rr, f)
  print(ci, o['bb'], round(o['fr'], 3), l['O_'], 'best', best and (best[1:]), flush=True)
  if best and best[4] >= .8: l['ring'] = dict(p=g.rd((best[1], best[2])), r=float(best[3])); o['ring'] = round(best[4], 2); K.append((o, l, S))
json.dump(K, open(sys.argv[2], 'w')); print('kept', len(K))
