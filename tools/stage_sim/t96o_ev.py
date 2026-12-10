# T96o 후보 하나 전체 평가: 입력 없이 Goal·퍼즐 그대로(전체 옛 표)·피날레 길이·굽이 탈출 창(R4 내림 뒤 A × N).
#  사용: python t96o_ev.py dx dy pd inw fg side cls [esc]
import sys, numpy as np, t96o as K, t96o_b as B, t96o_rs as RS, t96o_chk as Ch
p = [int(a) for a in sys.argv[1:8]]; c = RS.cfg(*p); l = B.lay(c); print('G', c['G'], 'P', np.round(c['pl'][0][0]))
g, sw, sn, cn, q, C, r0, w = Ch.goal_rate(l); win = q['res'] == 1; fr = (q['fr'][win] - r0['fr'][w][win]) if win.any() else np.zeros(1)
print('goal %.4f star %d/%d' % (g, sw, sn), cn, 'finale frames', np.percentile(fr, [0, 50, 100]))
pp, _ = Ch.puzzle_check(l); print('puzzle', pp)
if 'esc' in sys.argv:
    k = int(np.argmax(r0['got'][w])); row = C[k]; ef = int(K.run(l, row[None], maxf=4000)['exit_f'][0])
    print('R4 exit (sim frame)', ef, 'fuel', K.run(l, row[None], maxf=ef)['fuel'][0])
    AS = np.arange(-40, 121, 4); NS = np.array([3, 6, 9, 12, 18, 24, 30])
    A = np.repeat(ef + AS, len(NS)); Bn = A + np.tile(NS, len(AS))
    o = K.S.run(l, np.full(len(A), row[1]), np.full(len(A), row[2]), A3=A, B3=Bn, shift=np.full(len(A), row[0]), maxf=4000)
    print('N', NS)
    for i, a in enumerate(AS):
        print('%4d %s' % (a, ''.join({1: 'G', 4: 'o', 2: 'P', 0: 'e'}.get(int(v), '?') for v in o['res'][i*len(NS):(i+1)*len(NS)])))
