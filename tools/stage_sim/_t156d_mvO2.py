# 넷째 바퀴: 펄서 없는 본 맵 1 블랙홀(O_)·tf 다시 놓기 — 고운 격자(L 4 · A 2 · N 1) Goal 0 · 방치 0 · 띠 ≥ 6 · 링(밀기 시작 80% 안, 우주선 밖)
# python _t156d_mvO2.py <in.json> <seed> <secs> [cx cy rad]  → _t156d_mvO2_<seed>.json
import sys, json, copy, time, numpy as np, t156d_mv, t156d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; r = np.random.default_rng(int(sys.argv[2])); t0 = time.time(); out = []
reg = [float(x) for x in sys.argv[4:7]] if len(sys.argv) > 6 else None
def ring_fit(l2):
    Ls, a, n, R1 = g.grid(l2, 1, Ls=np.arange(0, g.PER, 8)); X = g.fl_((Ls, a, n, a*0, a*0)); w = np.where(R1.ravel() == 17)[0]; P = g.ring_pts(l2, X, w, 400)
    sh = np.array(l2['ship']); best = None
    for cx in np.arange(P[:, 0].min() - 60, P[:, 0].max() + 60, 8):
        for cy in np.arange(P[:, 1].min() - 60, P[:, 1].max() + 60, 8):
            d = np.hypot(P[:, 0] - cx, P[:, 1] - cy); dsh = np.hypot(*(sh - (cx, cy))); dO = np.hypot(cx - l2['O_'][0], cy - l2['O_'][1])
            for rr in range(90, 151, 6):
                if dsh < rr + 25 or dO < rr + 30 or not g.inb((cx, cy), rr + 10): continue
                f = (d < rr).mean(); k = (f >= .8, -rr if f >= .8 else f)
                if best is None or k > best[0]: best = (k, cx, cy, rr, f)
    return best
T1 = None
while time.time() - t0 < float(sys.argv[3]):
    l2 = copy.deepcopy(l)
    if reg: a_ = r.uniform(0, 6.283); d_ = reg[2]*np.sqrt(r.uniform()); l2['O_'] = g.rd((reg[0] + d_*np.cos(a_), reg[1] + d_*np.sin(a_)))
    else: l2['O_'] = g.rd((r.uniform(150, 1450), r.uniform(110, 646)))
    l2['tf'] = round(float(r.uniform(l['fuel'] + .1, 1.3)), 2)
    if not g.ok(l2): continue
    Ls, a, n, R1 = g.grid(l2, 1, Ls=np.arange(0, g.PER, 24), A=np.arange(0, 151, 10)); c = R1 == 17; fr = float(c.mean())
    if not (.03 <= fr <= .35) or (R1 == 1).any() or g.idle(l2, 1, 4): continue
    Lf, af, nf, Rf = g.grid(l2, 1, Ls=np.arange(0, g.PER, 4), A=np.arange(0, 151, 2), st=1); g1 = int((Rf == 1).sum())
    if g1: print('  g1', g1, l2['O_'], flush=True); continue
    i_, j_ = np.where(c); V = np.stack([Ls[i_], a[j_], n[j_], 0*i_, 0*i_], 1); V = V[r.permutation(len(V))[:60]]
    bb = max((min(b_), b_, v.tolist()) for v in V for b_ in [g.bands(l2, v.tolist(), 1, 17)])
    if bb[0] < 6: continue
    rf = ring_fit(l2)
    print(round(time.time() - t0), l2['O_'], l2['tf'], 'frac', round(fr, 3), 'bb', bb, 'ring', rf and rf[1:], flush=True)
    if rf and rf[4] >= .8: l2['ring'] = dict(p=g.rd((rf[1], rf[2])), r=float(rf[3])); out.append((dict(fr=fr, bb=bb[0], S1=bb[2], ring=round(float(rf[4]), 2)), l2, S))
json.dump(out, open(f'_t156d_mvO2_{sys.argv[2]}.json', 'w')); print('kept', len(out))
