# T49 Stage 26 최종 검사(엔진 좌표·프레임, 출발 LF): 해법 둘, 방치, 끔 넷(자기장·정거장·M 제거·P1 제거), 한 구간,
#  표: 구간 1 시작 A(출발 뒤, 끝까지 꾹) × 둘째 시작 d(충전 뒤) × N2 → A마다 WIN d 창(끝까지 꾹 / N2 17)·별 d 창, 저연료(<70%).
#  사용: python t49c.py [base "a,b,c,d"] [star "a,b,c,d"]
import sys, numpy as np, sim12 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT'}
LAY = dict(ship=(335, 179), v0=(42, 58), fuel=1.2, wb=(0, 0, 1728, 756), G=(1374, 444), star=(1476, 360),
           planets=[dict(p=(779, 544), cls=1), dict(p=(1354, 174), cls=1, ab='mag', spin=1)], charger=[(1062, 288)])
F = 72; LF = 30; AST = 3; N2S = (8, 12, 15, 16, 17, 18, 19, 20, 22)
BASE = [70, 142, 343, 360]; STAR = [70, 142, 376, 398]
P1, M = LAY['planets']
OFF = (('mag off', LAY, dict(ability_on=False)), ('charger off', LAY, dict(charger_on=False)),
       ('no magnet planet', dict(LAY, planets=[P1]), {}), ('no planet 1', dict(LAY, planets=[M]), {}))


def one(T, lay=LAY, **kw):
    o = S.run(lay, [T[0]], [T[1]], A2=np.array([T[2]]), B2=np.array([T[3]]), L=LF, maxf=LF+3000, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), 'charge', int(o['charge_f'][0]), 'mag_f', int(o['mag_f'][0])


if __name__ == '__main__':
    if len(sys.argv) > 2: BASE = [int(v) for v in sys.argv[1].split(',')]; STAR = [int(v) for v in sys.argv[2].split(',')]
    for nm, T in (('base', BASE), ('star', STAR), ('idle', [0, 0, 0, 0]), ('hold 1 only', [BASE[0], BASE[1], 0, 0])):
        print('%-12s' % nm, T, one(T), ' | '.join('%s %s' % (k, one(T, l, **kw)[:2]) for k, l, kw in OFF))
    As = np.arange(0, 240, AST); o = S.run(LAY, LF+As, LF+As+F, L=LF, maxf=LF+900); cf = o['charge_f']
    ok = cf >= 0; print('segment 1 (hold to end) reaches charger: A %d..%d (%d of %d)' % (As[ok].min(), As[ok].max(), ok.sum(), len(As)))
    rows = np.array([(a, c+d, n, d) for a, c in zip(As[ok], cf[ok]) for d in range(0, 80) for n in N2S])
    W = np.zeros(len(rows), bool); G = np.zeros(len(rows), bool); U = np.zeros(len(rows))
    for s0 in range(0, len(rows), 20000):
        r = rows[s0:s0+20000]; w = S.run(LAY, LF+r[:, 0], LF+r[:, 0]+F, A2=r[:, 1], B2=r[:, 1]+r[:, 2], L=LF, maxf=LF+1800)
        W[s0:s0+20000] = w['res'] == 1; G[s0:s0+20000] = w['got']; U[s0:s0+20000] = w['used']
    offw = {}
    for k, l, kw in OFF:
        c = 0
        for s0 in range(0, len(rows), 20000):
            r = rows[s0:s0+20000]; c += int((S.run(l, LF+r[:, 0], LF+r[:, 0]+F, A2=r[:, 1], B2=r[:, 1]+r[:, 2], L=LF, maxf=LF+1800, **kw)['res'] == 1).sum())
        offw[k] = c
    AA, NN = np.meshgrid(np.arange(0, 300), np.arange(0, F+1), indexing='ij')
    one_seg = int((S.run(LAY, LF+AA.ravel(), LF+AA.ravel()+NN.ravel(), L=LF, maxf=LF+1800)['res'] == 1).sum())
    print('two pushes (A 0..239 step AST, d 0..79, N2 N2S): WIN %d, star %d (%.0f%%), low fuel(<70%%) %d, used 70-95%% %d; off WIN %s; one push WIN %d' % (
        W.sum(), (W & G).sum(), 100*(W & G).sum()/max(W.sum(), 1), (W & (U < 0.7)).sum(), (W & (U >= 0.7) & (U <= 0.95)).sum(), offw, one_seg))
    hold = rows[:, 2] == 22
    def rng(m):
        d = rows[m, 3]; return '%d..%d (%d)' % (d.min(), d.max(), len(d)) if len(d) else '-'
    nA_w = nA_s = 0
    for a in As[ok]:
        ma = rows[:, 0] == a; nA_w += (W & ma).any(); nA_s += (W & G & ma).any()
        if a % 12 == 0:
            print('A=+%3d  WIN hold d %-14s N2=17 d %-14s  star d %-14s star N2 %s' % (a, rng(W & ma & hold), rng(W & ma & (rows[:, 2] == 17)), rng(W & G & ma),
                  sorted(set(rows[W & G & ma, 2].tolist()))[:6]))
    print('A with WIN %d, A with star %d' % (nA_w, nA_s))
