# 앞선 후보의 용암 자리 훑기: 답 길 곁(열 영역 경계 ±)에 놓고 답 이긴 칸 변화·나쁜 모드·창을 잼
import sys, json, copy, time, numpy as np, t156d_g as g
M = g.M; C = json.load(open(sys.argv[1])); o, l, S = C[0]; t0 = time.time(); r = np.random.default_rng(int(sys.argv[2]))
Ls, a, n, R = g.grid(l, 2); w0 = R == 1; m0 = int(w0.sum())
q, T = g.xy(l, S); e = len(T) if q['res'][0] == 0 else int(q['fr'][0]); print('sol frames', e, 'm0', m0, flush=True)
out = []
while time.time() - t0 < float(sys.argv[3]):
    l2 = copy.deepcopy(l); lv = l2['planets'][g.LV]; lv['cls'] = int(r.integers(0, 2)); Rr = M.PLANET[lv['cls']][0]; rr = (Rr + M.HEAT_MARGIN)*M.STRONG_ZONE
    k = int(r.integers(S[1] + S[2], e - 5)); p, _ = g.side(T, k, r.choice([-1, 1])*r.uniform(rr - 30, rr + 50)); lv['p'] = g.rd(p)
    if not g.ok(l2) or g.dist(p, l['G']) < Rr + 60: continue
    if g.go(l2, [[s] for s in S])['res'][0] != 1 and True: pass
    R2 = g.grid(l2, 2)[3] == 1; m = int(R2.sum())
    if m < 100: continue
    ch = float(((w0 & ~R2).sum() + (R2 & ~w0).sum())/max(m0, 1)); Lw = float(R2.any(1).mean())
    if ch < .25 or not (.14 <= Lw <= .23): continue
    g0 = int((g.grid(l2, 0)[3] == 1).sum()); gw = int((g.grid(g.worig(l2), 2)[3] == 1).sum()); i2 = g.idle(l2, 2)
    c1 = int((g.grid(l2, 1)[3] == 17).sum())
    print(round(time.time() - t0), 'p', lv['p'], 'cls', lv['cls'], 'k', k, 'm', m, 'ch', round(ch, 2), 'Lw', round(Lw, 3), 'g0', g0, 'gw', gw, 'i2', i2, 'core', c1, flush=True)
    if g0 == 0 and gw == 0 and i2 == 0 and c1 > 50: out.append((dict(m=m, ch=ch, Lw=Lw), l2, S))
out.sort(key=lambda t: -t[0]['ch']); json.dump(out, open(f't156d_p_lv{sys.argv[2]}.json', 'w')); print('kept', len(out))
