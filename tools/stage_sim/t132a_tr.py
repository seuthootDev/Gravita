import json, sys, numpy as np, sim33
from t132a_h import lay
P = json.loads(sys.argv[1]); l = lay(**P)
A = [0, 30, 30, 30, 30, 30, 30, 60]; N = [0, 2, 4, 6, 8, 10, 12, 8]
r = sim33.run(l, A, [a + n for a, n in zip(A, N)], maxf=700, trace=True)
print('res', r['res'], 'fr', r['fr'], 'heat', np.round(r['peak_heat'], 2))
T = len(r['tr'])
for t in range(100, T, 20):
    print(t, ' '.join('(%4d,%4d)' % (r['tr'][t][0][e], r['tr'][t][1][e]) for e in range(len(A))))
