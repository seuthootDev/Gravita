# T162c 방 A 틀린 둘 자리: 층 1·2 기본 길 · 문 A · 문 B 끌림 선 · 몸체에서 먼 빈자리(x < 1700, 층 3·피날레 몫 피함). python t162c_spots.py
import json, math, numpy as np, warnings, sim44 as M, t162b_g as G, t162c_g as g
warnings.simplefilter('ignore')
D = json.load(open('t162c_L2.json')); l2 = D['l2']; C = D['l1']['collapse']['p']
def tr(lay, L, A=0, N=0, maxf=900):
    q = M.run(lay, [L + A], [L + A + N], L=L, maxf=L + maxf, trace=True); e = (int(q['fr'][0]) - L) if q['res'][0] > 0 else len(q['tr'])
    return np.array([(a[0][0], a[1][0]) for a in q['tr'][:e]])
T1 = tr(G.lay_of(D['l1']), D['sol1'][0]); L, A, N = D['sol2'][:3]; T2 = tr(g.lay2(l2), L, A, N)
pull = [(l2['HB'][0] + (C[0] - l2['HB'][0])*s, l2['HB'][1] + (C[1] - l2['HB'][1])*s) for s in np.linspace(0, 1, 30)]
P = np.vstack([T1, T2, np.array(pull), [D['l1']['HA'], D['l1']['ship'], l2['EA']['refl'][0]['p']], [p['p'] for p in D['l1']['planets']]])
out = []
for x in range(160, 1661, 20):
    for y in range(140, 861, 20):
        if math.hypot(x - C[0], y - C[1]) < 700: continue
        out.append((float(np.hypot(P[:, 0] - x, P[:, 1] - y).min()), x, y))
out.sort(reverse=True); print('layer1 len', len(T1), 'layer2 len', len(T2)); print([o for o in out[:400:25]])
