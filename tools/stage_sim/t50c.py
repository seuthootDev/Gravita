# T50 Stage 27 최종 검사(엔진 좌표·프레임, 출발 LF): 해법 둘, 방치, 끔 넷(자기장 → 보통 행성 · 반사판 · 화염 P1 제거 · 자기장 행성 제거) + 화염 능력만 끔(참고),
#  한 번 밀기, 표: 첫 추진 A1(출발 뒤) × N1 → 튕김 + d 뒤 N2(끝까지 꾹 / 20) WIN 창·별 창, 저연료(<70%).
#  사용: python t50c.py [base "a,b,c,d"] [star "a,b,c,d"]
import sys, numpy as np, sim12 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 8: 'HEAT'}
LAY = dict(ship=(188, 474), v0=(101, -54), vmax=250.0, fuel=1.7, wb=(0, 0, 1728, 756), margin=160, G=(1368, 300), star=(1240, 228),
           planets=[dict(p=(736, 305), cls=0, ab='fire'), dict(p=(1252, 419), cls=1, ab='mag', spin=1)],
           refl=[dict(p=(929, 584), ang=0.75, len=140.0)])
F = 102; LF = 30; MAXF = 2400
BASE = [60, 126, 0, 0]; STAR = [66, 130, 0, 0]
P1, M = LAY['planets']; Mq = dict(p=M['p'], cls=M['cls'])
OFF = (('mag->plain', dict(LAY, planets=[P1, Mq]), {}), ('refl off', LAY, dict(refl_on=False)),
       ('no fire planet', dict(LAY, planets=[M]), {}), ('no magnet planet', dict(LAY, planets=[P1]), {}))
INFO = ('fire ability off', dict(LAY, planets=[dict(p=P1['p'], cls=P1['cls']), M]), {})


def one(T, lay=LAY, **kw):
    o = S.run(lay, [T[0]], [T[1]], A2=np.array([T[2]]), B2=np.array([T[3]]), L=LF, maxf=LF+MAXF, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), 'bounce', int(o['bounce_f'][0]), 'heat', round(float(o['peak_heat'][0]), 2)


def runrows(R, lay=LAY, **kw):
    res = np.zeros(len(R), int); got = np.zeros(len(R), bool); used = np.zeros(len(R)); fr = np.zeros(len(R), int)
    for s in range(0, len(R), 20000):
        r = R[s:s+20000]; o = S.run(lay, r[:, 0], r[:, 1], A2=r[:, 2], B2=r[:, 3], L=LF, maxf=LF+MAXF, **kw)
        res[s:s+20000] = o['res']; got[s:s+20000] = o['got']; used[s:s+20000] = o['used']; fr[s:s+20000] = o['fr']
    return res, got, used, fr


if __name__ == '__main__':
    if len(sys.argv) > 2: BASE = [int(v) for v in sys.argv[1].split(',')]; STAR = [int(v) for v in sys.argv[2].split(',')]
    for nm, T in (('base', BASE), ('star', STAR), ('idle', [0, 0, 0, 0]), ('push 1 only', [BASE[0], BASE[1], 0, 0]), ('all at once', [BASE[0], BASE[0]+F, 0, 0])):
        print('%-12s' % nm, T, one(T), ' | '.join('%s %s' % (k, one(T, l, **kw)[:2]) for k, l, kw in OFF + (INFO,)))
    As = np.arange(0, 181, 6); N1s = np.arange(1, F, 3)
    AA, NN = np.meshgrid(As, N1s, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    bf = S.run(LAY, LF+A, LF+A+N, L=LF, maxf=LF+MAXF)['bounce_f']; ok = bf >= 0
    rows = np.array([(LF+a, LF+a+n, b+d, b+d+m, a, n, d, m) for a, n, b in zip(A[ok], N[ok], bf[ok]) for d in range(0, 120, 4) for m in sorted({F-n, min(20, F-n)}) if m > 0])
    res, got, used, fr = runrows(rows[:, :4]); W = res == 1; G = W & got
    print('rows %d  WIN %d  star %d (%.1f%%)  low fuel(<70%%) %d  used 70-95%% %d  flight max %.1fs' % (len(rows), W.sum(), G.sum(), 100*G.sum()/max(W.sum(), 1),
          (W & (used < 0.7)).sum(), (W & (used >= 0.7) & (used <= 0.95)).sum(), (fr[W].max()-LF)/60))
    for k, l, kw in OFF + (INFO,): print('  %-17s WIN %d' % (k, (runrows(rows[:, :4], l, **kw)[0] == 1).sum()))
    SA, SN = np.meshgrid(np.arange(0, 400), np.arange(1, F+1), indexing='ij')
    sres = S.run(LAY, LF+SA.ravel(), LF+SA.ravel()+SN.ravel(), L=LF, maxf=LF+MAXF)['res']
    print('one push WIN %d of %d' % ((sres == 1).sum(), sres.size))
    hold = rows[:, 7] == F-rows[:, 5]
    print('A1 with WIN', len(set(rows[W, 4].tolist())), 'range', rows[W, 4].min(), rows[W, 4].max(), '| N1 range', rows[W, 5].min(), rows[W, 5].max())
    for a in As[::2]:
        ma = rows[:, 4] == a
        if not (W & ma).any(): continue
        ns = sorted(set(rows[W & ma & hold, 5].tolist())); dd = rows[W & ma & hold & (rows[:, 5] == 64), 6]
        print('A1 +%3d  N1(hold) %s..%s (%d)  d @N1 64: %s  star N1 %s' % (a, ns[0] if ns else '-', ns[-1] if ns else '-', len(ns),
              '%d..%d (%d)' % (dd.min(), dd.max(), len(dd)) if len(dd) else '-', sorted(set(rows[G & ma, 5].tolist()))))
