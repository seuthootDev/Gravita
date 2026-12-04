# T18: 고른 배치의 표(출발 직후 누르기 길이별 결과, 시작 프레임별 WIN 길이 범위, 별 후보).
import sys, numpy as np, sim10 as S, t18s as T
NAMES = {0: 'run', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BLACK_HOLE'}
def lay_c(star=None):
    return T.mk(T.BASE, (779, 260), (654, 40), (627, 393), (174, 444), (836, 149), (25, 15), (-6, 29), star=star)
def by_len(lay, A=0):
    L = np.arange(0, 91); o = S.run(lay, [A]*len(L), A+L, maxf=1500); o1 = S.run(lay, [A]*len(L), A+L, maxf=1500, lag=1)
    out = []
    for i, l in enumerate(L):
        out.append('%d:%s%s%s' % (l, NAMES.get(int(o['res'][i]), o['res'][i])[:2], 'w' if o['warped'][i] else '', '' if o['res'][i] == o1['res'][i] else '!'))
    print(' '.join(out))
def table(lay):
    A, B, r0, r1 = T.full(lay); w = (r0['res'] == 1) & (r1['res'] == 1); u = r0['used']*100
    for a in sorted(set(A[w].tolist()))[::6]:
        m = w & (A == a); print(' start', a, 'len', (B-A)[m].min(), '-', (B-A)[m].max(), 'n', m.sum(), 'fuel%', int(u[m].min()), '-', int(u[m].max()), 'star', int((r0['got'] & m).sum()))
    print('total', w.sum(), 'star', int((r0['got'] & w).sum()))
if __name__ == '__main__':
    lay = lay_c(eval(sys.argv[1]) if len(sys.argv) > 1 else None); by_len(lay); table(lay); print(T.checks(lay))
