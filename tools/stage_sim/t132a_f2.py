import sys, numpy as np, sim33, t132a_lay as T
G = (float(sys.argv[1]), float(sys.argv[2])); full = len(sys.argv) > 3
SA = np.repeat(np.arange(0, 150), 73); SN = np.tile(np.arange(0, 73), 150)
r = sim33.run(T.lay(G=G), SA, SA + SN, maxf=1500); w = r['res'] == 1
print('single wins', int(w.sum()), sorted(set(SN[w])))
A1s = list(range(0, 130, 10)); N1s = list(range(0, 20)); P = []
for a in A1s:
    b = sim33.run(T.lay(), [a]*len(N1s), [a + n for n in N1s], maxf=1000)['board_f']
    for n1, bf in zip(N1s, b):
        st = bf + 30 if bf >= 0 else 400
        for n2 in range(0, 73): P.append((a, n1, st, n2))
P = np.array(P)
def go(l, lab, **kw):
    r = sim33.run(l, P[:, 0], P[:, 0] + P[:, 1], A2=P[:, 2], B2=P[:, 2] + P[:, 3], maxf=1500, **kw); W = r['res'] == 1
    print(lab, 'WIN', int(W.sum()), 'N2=0', int(W[P[:, 3] == 0].sum())); return r, W
r, W = go(T.lay(G=G), 'base')
for n1 in N1s:
    ws = P[W & (P[:, 1] == n1)]
    if len(ws): print('  N1 %2d' % n1, ' '.join('%d:%d-%d/%d' % (a, ws[ws[:, 0] == a, 3].min(), ws[ws[:, 0] == a, 3].max(), (ws[:, 0] == a).sum()) for a in sorted(set(ws[:, 0]))[:7]))
print('used', np.round(np.percentile(r['used'][W], [0, 50, 100]), 2), 'fr', np.percentile(r['fr'][W], [0, 50, 100]))
if full:
    go(T.lay(G=G, fire_item='ability_off'), 'fire_off'); go(T.lay(G=G, ice_item='ability_off'), 'ice_off'); go(T.lay(G=G), 'noabil', ability_on=False)
    go(T.lay(G=G, refl=False), 'refl_off'); go(T.lay(G=G, rail=False), 'rail_off')
    for it in ('gravity_off', 'gravity_down', 'gravity_up', 'gravity_invert'):
        go(T.lay(G=G, fire_item=it), 'fire ' + it); go(T.lay(G=G, ice_item=it), 'ice ' + it); go(T.lay(G=G, big_item=it), 'big ' + it)
