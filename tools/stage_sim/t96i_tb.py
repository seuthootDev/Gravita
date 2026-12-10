# T96i: 아래 벽 첫 판을 더 가파르게(tb, 도) — 별 진입(가파르게 떨어지는 왼쪽 진입)을 통로 쪽으로 꺾기.
import sys; sys.argv = sys.argv[:1] + ['0', '0']
import t96i as I, t96i_search2 as Q, time
t = time.time()
for nt, nb in ((4, 3), (3, 4)):
    for tb in (10, 20, 30):
        for sb in (-40, -20, 0):
            kw = dict(I.FIN_KW, nt=nt, nb=nb, sb=sb, tilt=[0.0]*nt + [float(tb)])
            c = Q.check(kw); e = I.evaluate(I.build(**kw), quick=True) if c is None else None
            print(nt, nb, tb, sb, ('%.4f ni %.4f b %.1f star %.3f' % (c[0], c[1], c[2], c[5]), c[3]) if c else ('X', e), '%.0fs' % (time.time()-t), flush=True)
