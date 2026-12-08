# T52 해법 확인: 기본·별 해법과 끔 결과, 별 창. 사용: python t52i.py <배치> <별 x> <별 y> ["a,b,c,d" 별 해법]
import sys, numpy as np, t52c
t52c.setup(sys.argv[1], star=(int(sys.argv[2]), int(sys.argv[3]))); LF = t52c.LF; F = t52c.F
base = [90, 168, 279, 291]
print('base', base, t52c.one(base))
for k, l, kw in t52c.OFF: print('   ', k, t52c.one(base, l, **kw)[:2])
print('    first only', t52c.one(base[:2]+[0, 0])[:2], ' all at once', t52c.one([base[0], base[0]+F, 0, 0])[:2])
rows, W, got, used, fr, _, res = t52c.table(); G = W & got
print('WIN', W.sum(), 'star', G.sum(), '%.1f%%' % (100*G.sum()/W.sum()), 'low', (W & (used < 0.7)).sum(), 'flight max %.1f' % ((fr[W].max()-LF)/60))
for a in sorted(set(rows[G, 4].tolist())):
    m = G & (rows[:, 4] == a)
    print('A1 %3d  star N1 %s  d %s  m %s' % (a, sorted(set(rows[m, 5].tolist())), sorted(set(rows[m, 6].tolist())), sorted(set(rows[m, 7].tolist()))))
if len(sys.argv) > 4:
    T = [int(v) for v in sys.argv[4].split(',')]; print('star sol', T, t52c.one(T))
    for k, l, kw in t52c.OFF: print('   ', k, t52c.one(T, l, **kw)[:2])
