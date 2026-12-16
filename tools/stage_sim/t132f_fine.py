# T132f 고운 표: L(1) × A1·N1(몇) × A2(2) × N2(0~72, 1) → 띠·상한·연료 바닥 WIN
import sys, json, numpy as np, sim33
def fine(l, Ls, A1N1, A2s, N2s=np.arange(0, 73)):
    rows = []
    for L in Ls:
        Q = np.array([(a1, n1, a2, n2) for (a1, n1) in A1N1 for a2 in A2s for n2 in N2s if a2 > a1 + n1])
        r = sim33.run(l, L+Q[:, 0], L+Q[:, 0]+Q[:, 1], A2=L+Q[:, 2], B2=L+Q[:, 2]+Q[:, 3], L=int(L), maxf=int(L)+1000)
        rows.append(np.column_stack([np.full(len(Q), L), Q, r['res'], r['used'], r['got'], r['frz_n'], r['fr']]))
    return np.concatenate(rows)
if __name__ == '__main__':
    d = json.load(open(sys.argv[1])); l = d[int(sys.argv[2])][1]; l['margin'] = 0.0
    R = fine(l, range(0, 240, 2), [(60, 28), (80, 8), (120, 28), (200, 4), (30, 0)], np.arange(200, 460, 4))
    W = R[:, 5] == 1
    print('W', W.sum(), 'of', len(R), 'L win', sorted(set(R[W, 0].astype(int))))
    g = {}
    for row in R[W]: g.setdefault(tuple(row[:4].astype(int)), []).append(int(row[4]))
    empty = sum(1 for k, v in g.items() if max(v) >= 72 - k[2] - 1)
    widths = [max(v) - min(v) + 1 for v in g.values()]
    print('groups', len(g), 'empty-reaching', empty, 'band width median', np.median(widths), 'max', max(widths))
    print('fuel used of wins: min', R[W, 6].min().round(2), 'median', np.median(R[W, 6]).round(2))
    for k in list(g)[::max(1, len(g)//12)]: print(k, min(g[k]), max(g[k]), len(g[k]))
    np.save('_t132f_fine.npy', R)
