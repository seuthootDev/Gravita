import sys, numpy as np, sim33, t132a_lay as T
px, py, on, per, t_on = [float(v) for v in sys.argv[1:6]]
on_f = int(round(on*60)); off = per - on
ph = (-(int(t_on)) % int(per*60)) / 60.0  # (f + ph) % per < on  → on at f = t_on
pu = dict(p=(px, py), on=on, off=off, phase=ph)
SA = np.repeat(np.arange(0, 150, 3), 73); SN = np.tile(np.arange(0, 73), 50)
r = sim33.run(T.lay(G=T.G, pulsar=pu), SA, SA + SN, maxf=1600)
w = r['res'] == 1
print('single wins', int(w.sum()), sorted(set(SN[w]))[:12], 'res', {i: int(v) for i, v in enumerate(np.bincount(r['res'])) if v})
A1s = list(range(0, 130, 10)); N1s = list(range(1, 16)); P = []
for a in A1s:
    b = sim33.run(T.lay(pulsar=pu), [a]*len(N1s), [a + n for n in N1s], maxf=1000)['board_f']
    for n1, bf in zip(N1s, b):
        if bf < 0: continue
        for n2 in range(0, 73): P.append((a, n1, bf + 40, n2))
P = np.array(P)
r2 = sim33.run(T.lay(G=T.G, pulsar=pu), P[:, 0], P[:, 0] + P[:, 1], A2=P[:, 2], B2=P[:, 2] + P[:, 3], maxf=1600)
W = r2['res'] == 1
print('two-push wins', int(W.sum()), '/', len(P), 'N1', sorted(set(P[W, 1])), 'A1', sorted(set(P[W, 0])))
for n1 in sorted(set(P[W, 1])):
    ws = P[W & (P[:, 1] == n1)]; print('  N1', n1, 'N2 %d-%d' % (ws[:, 3].min(), ws[:, 3].max()), 'n', len(ws), 'fr %d-%d' % (r2['fr'][W & (P[:, 1] == n1)].min(), r2['fr'][W & (P[:, 1] == n1)].max()))
