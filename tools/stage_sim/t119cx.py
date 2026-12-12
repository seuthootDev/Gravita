# T119c Stage 73: 한 배치(t119c_c.json[KEY])에서 Goal 칸 후보 훑기(덮음) → 위 TOP개를 정밀(exact)로: WIN·출발 창·방치/톡/꾹 0·건 무효·화염 무효 배율·꾹 비율·폭·구조 수.
#  사용: python t119cx.py KEY [TOP]   (env STEPL AST NST PER 그대로 t119cg)
import sys, json, numpy as np
import t119cg as G
from t111g import circ, bands
key = sys.argv[1]; TOP = int(sys.argv[2]) if len(sys.argv) > 2 else 8
lay = json.load(open('t119c_c.json', encoding='utf-8'))[key]
nf = int(round(lay['fuel']*60)); Ns, AA, NN = G.grid(nf); sh = (len(G.Ls), len(G.As), len(Ns))
M = G.cover(lay, AA, NN, clear=True).reshape(*sh, -1); M0 = G.cover(lay, AA, NN).reshape(*sh, -1)
Mf = G.cover(G.frost_off(lay), AA, NN, clear=True).reshape(*sh, -1).sum((0, 1, 2))
Ml = G.cover(G.laser_off(lay), AA, NN).reshape(*sh, -1).sum((0, 1, 2))
n = M.sum((0, 1, 2)); la = M.any(2).sum((0, 1)); hl = M[:, :, -1].sum((0, 1))
bad = M0[:, :, 0].any((0, 1)) | M0[:, 0, -1].any(0) | M0[:, :, 1].any((0, 1))
print('n>=100', int((n >= 100).sum()), 'ok bad', int(((n >= 100) & ~bad).sum()), 'gun', int(((n >= 100) & ~bad & (Ml <= 0.5*n)).sum()), 'fire', int(((n >= 100) & ~bad & (Ml <= 0.5*n) & (Mf >= 1.7*n)).sum()))
out = []
for c in np.where((n >= 100) & ~bad & (Ml <= 0.5*n) & (Mf >= 1.7*n))[0]:
    x, y = (c % G.NX)*G.C + 12, (c//G.NX)*G.C + 12
    if not (70 < x < 1080 and 70 < y < 580) or (x < 380 and y < 140): continue
    if any(np.hypot(x - p['p'][0], y - p['p'][1]) < G.S.PLANET[p['cls']][0] + 60 for p in lay['planets']): continue
    wid = n[c]/la[c]
    if wid < 2.0 or hl[c]/la[c] > 0.3: continue
    out.append((round(float(wid), 2), x, y, int(n[c]), circ(M[..., c].any((1, 2)))*G.STEPL, round(float(Mf[c]/n[c]), 2), round(float(hl[c]/la[c]), 2)))
out.sort(key=lambda r: -r[0]*min(r[3], 600))
print('cover', len(out)); [print(r) for r in out[:TOP*2]]
for r in out[:TOP]:
    gx, gy = r[1], r[2]
    W, R = G.exact(lay, (gx, gy), AA, NN); W = W.reshape(sh); R = R.reshape(sh); base = int(W.sum())
    if base == 0: print('ex', gx, gy, 0); continue
    Wf, _ = G.exact(G.frost_off(lay), (gx, gy), AA, NN); Wl, _ = G.exact(G.laser_off(lay), (gx, gy), AA, NN)
    print('ex', gx, gy, 'WIN', base, 'win', circ(W.any((1, 2)))*G.STEPL, 'idle', int(W[:, :, 0].sum()), 'tap', int(W[:, :, 1].sum()), 'A0hold', int(W[:, 0, -1].sum()),
          'gun_off', round(float(Wl.sum()/base), 2), 'fire_off', round(float(Wf.sum()/base), 2), 'holdA', round(float(W[:, :, -1].sum()/max(W.any(2).sum(), 1)), 2),
          'wid', round(float(base/max(W.any(2).sum(), 1)), 2), 'resc', int(R.sum()), 'A', bands(G.As[W.any((0, 2))], G.AST), 'N', bands(Ns[W.any((0, 1))], G.NST), flush=True)
