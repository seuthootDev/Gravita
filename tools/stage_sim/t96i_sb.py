# T96i: 아래 벽 시작(sb)·입구(M) 격자 — 별 진입(가파른 왼쪽 진입)을 아래 벽 면으로 받기.
import sys; sys.argv = sys.argv[:1] + ['0', '0']
import t96i as I, t96i_search2 as Q, time
t = time.time()
for sb in (-10, -20, -30, -45, -60):
    for dx, dy in ((0, 0), (-10, 0), (0, 10), (-10, 10), (10, -5)):
        kw = dict(I.FIN_KW, sb=sb, M=(I.FIN_KW['M'][0]+dx, I.FIN_KW['M'][1]+dy))
        c = Q.check(kw); lay = I.build(**kw); e = I.evaluate(lay, quick=True) if c is None else None
        print(sb, dx, dy, ('%.4f ni %.4f b %.1f star %.3f' % (c[0], c[1], c[2], c[5]), c[3]) if c else ('X', e), '%.0fs' % (time.time()-t), flush=True)
