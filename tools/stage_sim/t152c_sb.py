# T152c: 별 자리 몇 곳에서 "별 안 먹는 기본 해법"(띠 최고)과 별 해법을 함께 고름. F=<배치> python t152c_sb.py "x,y;x,y"
import os, sys, json, numpy as np, t152c_g as g
exec(open('t152c_fin.py', encoding='utf-8').read().split("if md == 'base':")[0].replace("md = sys.argv[1]; secs = float(sys.argv[2]); ", ""))
for sp in sys.argv[1].split(';'):
    px, py = map(float, sp.split(',')); l2 = dict(l, star=(px, py)); q = g.go(l2, V.T); got = q['got'].astype(bool)
    nb = V[~got]; B = top(l2, nb, 40)
    Bs = [b for b in B if not g.go(l2, [[y] for y in b[3]])['got'][0]][:3]
    S = top(l2, V[got], 30, got=True)[:2]
    print('spot', (px, py), 'star/WIN %.2f' % got.mean()); [print('  base', b[:3], b[3]) for b in Bs]; [print('  star', b[:3], b[3]) for b in S]
