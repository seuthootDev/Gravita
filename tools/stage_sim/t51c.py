# T51 Stage 28 검사(엔진 좌표·프레임, 출발 LF): 해법 둘, 방치, 끔 셋(웜홀 · P1 제거 · P2 제거), 한 번 밀기,
#  표: 첫 추진 A1(출발 뒤) × N1 → 웜홀 도착(출구) + d 뒤 N2(끝까지 꾹 / 20) WIN 창·별 창, 저연료(<70%), lag 0·1 둘 다 WIN만 센다.
#  사용: python t51c.py <배치 이름> [base "a,b,c,d"] [star "a,b,c,d"]
import sys, numpy as np, sim12 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 8: 'HEAT'}
LAYS = {
 'H1': dict(ship=(203, 431), v0=(126, -2), vmax=250.0, fuel=1.8, wb=(0, 0, 1728, 756), margin=160, G=(1440, 240), star=None,
            planets=[dict(p=(563, 620), cls=0), dict(p=(1545, 415), cls=0)],
            worm=[dict(p=(844, 455), partner=1, off=(0, 0)), dict(p=(1283, 481), partner=0, off=(0, 0))], clouds=[dict(p=(1292, 483), r=140.0)]),
 'H1b': None,
 'H2': dict(ship=(129, 174), v0=(79, 6), vmax=250.0, fuel=1.8, wb=(0, 0, 1728, 756), margin=160, G=(1284, 132), star=None,
            planets=[dict(p=(596, 409), cls=0), dict(p=(1481, 271), cls=0)],
            worm=[dict(p=(804, 241), partner=1, off=(0, 0)), dict(p=(1200, 327), partner=0, off=(0, 0))], clouds=[dict(p=(1204, 328), r=140.0)]),
}
LAYS['H1b'] = dict(LAYS['H1'], fuel=1.5, G=(1332, 280))
CL1 = [dict(p=(470, 420), r=150.0)]
def _k3(x, p2, c2, g): return dict(LAYS['H1'], G=g, planets=[dict(p=(563, 620), cls=0), dict(p=p2, cls=c2)], clouds=CL1,
                                    worm=[dict(p=(844, 455), partner=1, off=(0, 0)), dict(p=x, partner=0, off=(0, 0))])
LAYS['J1'] = _k3((1247, 245), (1379, 344), 0, (1308, 444))
LAYS['J2'] = _k3((1240, 188), (1215, 341), 1, (1524, 504))
LAYS['J3'] = _k3((1428, 272), (1499, 213), 0, (1440, 96))
def _f(x, p2, g): return dict(LAYS['H1'], G=g, clouds=[], planets=[dict(p=(563, 620), cls=0), dict(p=p2, cls=0, ab='ice')],
                              worm=[dict(p=(844, 455), partner=1, off=(0, 0)), dict(p=x, partner=0, off=(0, 0))])
LAYS['F3'] = _f((1172, 182), (1366, 309), (1284, 300))
LAYS['F4'] = _f((1288, 135), (1420, 258), (1344, 228))
LAYS['J3c'] = dict(LAYS['J3'], fuel=1.0, clouds=[dict(p=(440, 415), r=160.0)])
LF = 30; MAXF = 2400


def setup(name, **ov):
    global LAY, F, OFF
    LAY = dict(LAYS[name], **ov); F = int(round(LAY['fuel']*60)); P1, P2 = LAY['planets']
    OFF = (('worm off', LAY, dict(worm_on=False)), ('no P1', dict(LAY, planets=[P2]), {}), ('no P2', dict(LAY, planets=[P1]), {}), ('frost off', LAY, dict(ability_on=False)))


def one(T, lay=None, lag=0, **kw):
    lay = lay or LAY
    o = S.run(lay, [T[0]], [T[1]], A2=np.array([T[2]]), B2=np.array([T[3]]), L=LF, maxf=LF+MAXF, lag=lag, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), 'cloud', int(o['cloud_f'][0])


def warpf(A, B):
    out = []
    for lag in (0, 1):
        o = S.run(LAY, A, B, L=LF, maxf=LF+900, trace=True, lag=lag)
        X = np.array([t[0] for t in o['tr']]); w = np.abs(X - LAY['worm'][1]['p'][0] - LAY['worm'][1]['off'][0]) < 1e-6
        out.append(np.where(w.any(0), np.argmax(w, 0) + LF, -1))  # trace 칸 = 프레임 - LF
    return out


def runrows(R, lay=None, **kw):
    lay = lay or LAY
    res = np.zeros(len(R), int); got = np.zeros(len(R), bool); used = np.zeros(len(R)); fr = np.zeros(len(R), int)
    for s in range(0, len(R), 20000):
        r = R[s:s+20000]; o = S.run(lay, r[:, 0], r[:, 1], A2=r[:, 2], B2=r[:, 3], L=LF, maxf=LF+MAXF, **kw)
        res[s:s+20000] = o['res']; got[s:s+20000] = o['got']; used[s:s+20000] = o['used']; fr[s:s+20000] = o['fr']
    return res, got, used, fr


def table(step=6, nstep=3, dmax=150):
    As = np.arange(0, 181, step); N1s = np.arange(1, F, nstep)
    AA, NN = np.meshgrid(As, N1s, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    w0, w1 = warpf(LF+A, LF+A+N); ok = (w0 >= 0) & (w1 >= 0)
    rows = np.array([(LF+a, LF+a+n, w+d, w+d+m, a, n, d, m) for a, n, w in zip(A[ok], N[ok], w0[ok]) for d in range(0, dmax, 4) for m in sorted({F-n, min(20, F-n)}) if m > 0])
    res, got, used, fr = runrows(rows[:, :4]); res1 = runrows(rows[:, :4], lag=1)[0]
    W = (res == 1) & (res1 == 1)
    return rows, W, got, used, fr, ok.mean()


if __name__ == '__main__':
    import os; setup(sys.argv[1], **({"fuel": float(os.environ["FUEL"])} if os.environ.get("FUEL") else {}))
    rows, W, got, used, fr, wfrac = table(); G = W & got
    print('warp frac %.2f  rows %d  WIN %d  star %d  low fuel(<70%%) %d  used 70-95%% %d  flight max %.1fs' % (wfrac, len(rows), W.sum(), G.sum(),
          (W & (used < 0.7)).sum(), (W & (used >= 0.7) & (used <= 0.95)).sum(), (fr[W].max()-LF)/60 if W.any() else 0))
    for k, l, kw in OFF: print('  %-10s WIN %d' % (k, (runrows(rows[:, :4], l, **kw)[0] == 1).sum()))
    SA, SN = np.meshgrid(np.arange(0, 400, 2), np.arange(1, F+1), indexing='ij')
    sres = S.run(LAY, LF+SA.ravel(), LF+SA.ravel()+SN.ravel(), L=LF, maxf=LF+MAXF)['res']
    print('one push WIN %d of %d   idle %s' % ((sres == 1).sum(), sres.size, one([0, 0, 0, 0])))
    hold = rows[:, 7] == F-rows[:, 5]
    for a in sorted(set(rows[:, 4].tolist()))[::2]:
        ma = rows[:, 4] == a
        ns = sorted(set(rows[W & ma, 5].tolist()))
        if not ns: print('A1 +%3d  -' % a); continue
        per = [(n, rows[W & ma & (rows[:, 5] == n), 6]) for n in ns]
        print('A1 +%3d  N1 %s  d-range@N1: %s' % (a, ns, ' '.join('%d:%d-%d' % (n, d.min(), d.max()) for n, d in per[::max(1, len(per)//5)])))
