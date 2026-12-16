# T132g 별 해법 폭: 별 자리 후보마다 (L, A, N) 별 WIN 띠의 연속 길이(N·A·L) 최소가 가장 큰 자리
import sys, json, copy, numpy as np, sim33
l = json.load(open('t132g_final.json'))[0][1]
LS = np.arange(80, 372, 4); AS = np.arange(60, 260, 2); NS = np.arange(8, 66)
a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel()
def runlen(M, ax):
    out = np.zeros(M.shape, int); M2 = np.moveaxis(M, ax, -1); o2 = np.moveaxis(out, ax, -1)
    it = np.ndindex(M2.shape[:-1])
    for idx in it:
        row = M2[idx]; i = 0
        while i < len(row):
            if row[i]:
                j = i
                while j + 1 < len(row) and row[j + 1]: j += 1
                o2[idx][i:j + 1] = j - i + 1; i = j + 1
            else: i += 1
    return out
cands = [tuple(map(float, c.split(','))) for c in sys.argv[1:]]
W = None
for c in cands:
    q = copy.deepcopy(l); q['star'] = c
    SW = np.zeros((len(LS), len(AS), len(NS)), bool); Wl = np.zeros_like(SW)
    for i, L in enumerate(LS):
        r = sim33.run(q, L + a, L + a + n, L=int(L), maxf=int(L) + 1000)
        Wl[i] = (r['res'] == 1).reshape(len(AS), len(NS)); SW[i] = ((r['res'] == 1) & r['got']).reshape(len(AS), len(NS))
    if not SW.any(): print(c, 'none'); continue
    rn = runlen(SW, 2); ra = runlen(SW, 1)*2; rl = runlen(SW, 0)*4; m = np.minimum(np.minimum(rn, ra), rl)
    k = np.unravel_index(np.argmax(m), m.shape)
    print(c, 'star/WIN', round(SW.sum()/Wl.sum(), 3), 'best min-run', m[k], 'N', rn[k], 'A', ra[k], 'L', rl[k], 'at L', LS[k[0]], 'A', AS[k[1]], 'N', NS[k[2]], 'abs', [int(LS[k[0]] + AS[k[1]]), int(LS[k[0]] + AS[k[1]] + NS[k[2]])], flush=True)
