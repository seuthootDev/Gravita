# T119b Stage 72: 한 배치(t119b_c.json[KEY])에서 Goal 칸 후보를 덮음(cover)으로 훑음 — 칸마다 WIN·출발 창·건 무효·블루 무효 비율·꾹 비율(holdA).
#  사용: python t119bx.py [KEY]   (env 그대로 t119bg: STEPL AST NST PER)
import sys, json, numpy as np
import t119bg as G
from t111g import circ, bands
lay = json.load(open('t119b_c.json', encoding='utf-8'))[sys.argv[1] if len(sys.argv) > 1 else 's4']
nf = int(round(lay['fuel']*60)); Ns, AA, NN = G.grid(nf); sh = (len(G.Ls), len(G.As), len(Ns))
M = G.cover(lay, AA, NN, clear=True).reshape(*sh, -1)
Ml = G.cover(G.laser_off(lay), AA, NN).reshape(*sh, -1).sum((0, 1, 2))
Mf = G.cover(G.frost_off(lay), AA, NN).reshape(*sh, -1).sum((0, 1, 2))
n = M.sum((0, 1, 2)); la = M.any(2).sum((0, 1)); hl = M[:, :, -1].sum((0, 1)); A0 = M[:, 0, :].sum((0, 1)); idle = M[:, :, 0].sum((0, 1))
out = []
for c in np.where((n >= 150) & (idle == 0) & (A0 == 0) & (Ml <= 0.7*n))[0]:
    x, y = (c % G.NX)*G.C + 12, (c//G.NX)*G.C + 12
    if any(np.hypot(x - p['p'][0], y - p['p'][1]) < 120 for p in lay['planets']): continue
    w = circ(M[..., c].any((1, 2)))*G.STEPL
    out.append((round(float(hl[c]/la[c]), 2), x, y, int(n[c]), w, round(float(Ml[c]/n[c] - 1), 2), round(float(Mf[c]/n[c] - 1), 2), bands(G.As[M[..., c].any((0, 2))], G.AST)))
out.sort()
for r in out[:25]: print(r)
