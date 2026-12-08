# T53 Stage 30 검사(엔진 좌표·프레임, 출발 LF): 표 = 첫 추진 A1(출발 뒤) × N1 → 충전 프레임 + d 뒤 N2(끝까지 꾹 / 10 / 20),
#  WIN은 웜홀 lag 0·1 둘 다 WIN만. 끔(웜홀·정거장·자기장·M 제거·화염 끔·화염 행성 제거·상한 410), 한 번 밀기, 방치.
#  사용: python t53c.py <배치 이름> [FUEL=초]
import sys, os, numpy as np, sim12 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BLACK_HOLE', 8: 'HEAT'}
LAYS = {
 'H1': {'ship': (230, 503), 'v0': (98, -5), 'vmax': 250.0, 'wb': (0, 0, 1728, 756), 'margin': 160, 'fuel': 1.43, 'G': (1428, 456), 'star': None,
        'planets': [{'p': (801, 360), 'cls': 0, 'ab': 'fire'}, {'p': (1280, 323), 'cls': 1, 'ab': 'mag', 'spin': -1}],
        'worm': [{'p': (928, 85), 'partner': 1, 'off': (0, 0)}, {'p': (1118, 592), 'partner': 0, 'off': (0, 0)}], 'charger': [(1116, 463)]},
}
LAYS['H2'] = {'ship': (230, 503), 'v0': (98, -5), 'vmax': 250.0, 'wb': (0, 0, 1728, 756), 'margin': 160, 'fuel': 1.23, 'G': (1092, 108), 'star': None,
        'planets': [{'p': (801, 360), 'cls': 0, 'ab': 'fire'}, {'p': (1230, 197), 'cls': 0, 'ab': 'mag', 'spin': 1}],
        'worm': [{'p': (929, 109), 'partner': 1, 'off': (0, 0)}, {'p': (1291, 544), 'partner': 0, 'off': (0, 0)}], 'charger': [(1288, 366)]}
LF = 30; MAXF = 2400


def setup(name, **ov):
    global LAY, F, OFF
    LAY = dict(LAYS[name], **ov); F = int(round(LAY['fuel']*60))
    B, M = LAY['planets']; Bn = {k: v for k, v in B.items() if k != 'ab'}; Mn = {k: v for k, v in M.items() if k not in ('ab', 'spin')}
    OFF = (('worm off', LAY, dict(worm_on=False)), ('charger off', LAY, dict(charger_on=False)), ('mag off', dict(LAY, planets=[B, Mn]), {}),
           ('no M', dict(LAY, planets=[B]), {}), ('fire off', dict(LAY, planets=[Bn, M]), {}), ('no B', dict(LAY, planets=[M]), {}),
           ('vmax 410', dict(LAY, vmax=410.0), {}))


def one(T, lay=None, lag=0, **kw):
    lay = lay or LAY
    o = S.run(lay, [T[0]], [T[1]], A2=np.array([T[2]]), B2=np.array([T[3]]), L=LF, maxf=LF+MAXF, lag=lag, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), 'heat', round(float(o['peak_heat'][0]), 2)


def charge_f(A, B, lag=0):
    o = S.run(LAY, A, B, L=LF, maxf=LF+1500, lag=lag); return np.where(o['res'] == 0, o['charge_f'], -1) if False else o['charge_f']


def runrows(R, lay=None, **kw):
    lay = lay or LAY
    res = np.zeros(len(R), int); got = np.zeros(len(R), bool); used = np.zeros(len(R)); fr = np.zeros(len(R), int)
    for s in range(0, len(R), 20000):
        r = R[s:s+20000]; o = S.run(lay, r[:, 0], r[:, 1], A2=r[:, 2], B2=r[:, 3], L=LF, maxf=LF+MAXF, **kw)
        res[s:s+20000] = o['res']; got[s:s+20000] = o['got']; used[s:s+20000] = o['used']; fr[s:s+20000] = o['fr']
    return res, got, used, fr


def table(step=6, nstep=3, dmax=200, dstep=4):
    As = np.arange(0, 181, step); N1s = np.arange(1, F+1, nstep)
    AA, NN = np.meshgrid(As, N1s, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    cf = charge_f(LF+A, LF+A+N); ok = cf >= 0
    rows = np.array([(LF+a, LF+a+n, c+1+d, c+1+d+m, a, n, d, m) for a, n, c in zip(A[ok], N[ok], cf[ok]) for d in range(0, dmax, dstep) for m in (2*F, 10, 20)])
    res, got, used, fr = runrows(rows[:, :4]); res1 = runrows(rows[:, :4], lag=1)[0]
    return rows, (res == 1) & (res1 == 1), got, used, fr, ok.mean(), res


if __name__ == '__main__':
    setup(sys.argv[1], **({"fuel": float(os.environ["FUEL"])} if os.environ.get("FUEL") else {}))
    rows, W, got, used, fr, cfrac, res = table(); G = W & got
    print('F %d  charge frac %.2f  rows %d  WIN %d  star %d  low fuel(<70%%) %d  used 70-95%% %d  flight max %.1fs' % (F, cfrac, len(rows), W.sum(), G.sum(),
          (W & (used < 0.7)).sum(), (W & (used >= 0.7) & (used <= 0.95)).sum(), (fr[W].max()-LF)/60 if W.any() else 0))
    print('  fail codes', {CODE[k]: int((res == k).sum()) for k in np.unique(res)})
    for k, l, kw in OFF: print('  %-12s WIN %d' % (k, (runrows(rows[:, :4], l, **kw)[0] == 1).sum()))
    SA, SN = np.meshgrid(np.arange(0, 400, 2), np.arange(1, F+1), indexing='ij')
    sres = S.run(LAY, LF+SA.ravel(), LF+SA.ravel()+SN.ravel(), L=LF, maxf=LF+MAXF)['res']
    print('one push WIN %d of %d   idle %s' % ((sres == 1).sum(), sres.size, one([0, 0, 0, 0])))
    for a in sorted(set(rows[:, 4].tolist()))[::3]:
        ma = rows[:, 4] == a
        ns = sorted(set(rows[W & ma, 5].tolist()))
        if not ns: print('A1 +%3d  -' % a); continue
        per = [(n, rows[W & ma & (rows[:, 5] == n), 6]) for n in ns]
        print('A1 +%3d  N1 %s  d@N1: %s' % (a, ns, ' '.join('%d:%d-%d' % (n, d.min(), d.max()) for n, d in per[::max(1, len(per)//6)])))
