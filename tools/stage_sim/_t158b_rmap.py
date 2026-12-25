import sys, json, numpy as np, t158b_room as R
rs = json.load(open(sys.argv[1]))
for i in map(int, sys.argv[2:]):
    r = rs[i]; As, Ns, xs, ys, al = R.runs(r['cfg'], 18, 437.); k = R.judge(r['cfg'], As, Ns, xs, ys, al, r['P'])
    print('room', i, 'idle', k[0], r['cfg']); kk = k[1:].reshape(len(As), len(Ns))
    print('   N' + ''.join('%d' % (n % 10) for n in Ns))
    for a in range(len(As)): print('%4d ' % As[a] + ''.join('.012'[v + 1] for v in kk[a]))
