# T52 Stage 29 검사(엔진 좌표·프레임, 출발 LF): 해법 둘, 방치, 끔(서리 끔 · 블랙홀 제거 · 얼음 행성 제거 · 상한 410), 한 번 밀기,
#  표: 첫 추진 A1(출발 뒤) × N1 → 서리 영역을 나온 프레임 + d 뒤 N2(끝까지 꾹 / 20) WIN 창·별 창, 저연료(<70%).
#  사용: python t52c.py <배치 이름> [FUEL=초]
import sys, os, numpy as np, sim12 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BLACK_HOLE', 8: 'HEAT'}
LAYS = {
 'L1': dict(ship=(136, 409), v0=(136, 57), fuel=1.67, wb=(0, 0, 1728, 756), vmax=250.0, margin=160,
            planets=[dict(p=(780, 546), cls=0, ab='ice')], bh=[(1291, 297)], G=(1392, 288), star=None),
 'L2': dict(ship=(148, 572), v0=(105, -81), fuel=3.05, wb=(0, 0, 1728, 756), vmax=300.0, margin=160,
            planets=[dict(p=(745, 252), cls=0, ab='ice')], bh=[(1416, 124)], G=(1200, 72), star=None),
 'L3': dict(ship=(332, 603), v0=(140, 8), fuel=2.8, wb=(0, 0, 1728, 756), vmax=300.0, margin=160,
            planets=[dict(p=(652, 508), cls=0, ab='ice')], bh=[(1179, 444)], G=(1584, 336), star=None),
 'L4': dict(ship=(194, 412), v0=(171, -13), fuel=2.1, wb=(0, 0, 1728, 756), vmax=300.0, margin=160,
            planets=[dict(p=(743, 487), cls=0, ab='ice')], bh=[(1391, 572)], G=(960, 288), star=None),
}
LAYS['L1v'] = dict(LAYS['L1'], vmax=410.0)
for _v in (270, 300, 330): LAYS['L1_%d' % _v] = dict(LAYS['L1'], vmax=float(_v))
LAYS['M1'] = dict(ship=(107, 445), v0=(155, -113), fuel=1.72, wb=(0, 0, 1728, 756), vmax=300.0, margin=160, star=None, G=(960, 96),
                  planets=[dict(p=(500, 293), cls=0, ab='ice'), dict(p=(1095, 265), cls=0, ab='mag', spin=-1)], bh=[(1609, 107)])
LAYS['M2'] = dict(ship=(135, 295), v0=(170, -66), fuel=2.01, wb=(0, 0, 1728, 756), vmax=300.0, margin=160, star=None, G=(1200, 120),
                  planets=[dict(p=(679, 205), cls=0, ab='ice'), dict(p=(1092, 386), cls=0, ab='mag', spin=1)], bh=[(432, 667)])
LAYS['M5'] = dict(ship=(187, 503), v0=(185, 19), fuel=2.65, wb=(0, 0, 1728, 756), vmax=350.0, margin=160, star=None, G=(1656, 504),
                  planets=[dict(p=(612, 438), cls=0, ab='ice'), dict(p=(1109, 494), cls=0, ab='mag', spin=1)], bh=[(1637, 164)])
LAYS['N1'] = dict(ship=(240, 579), v0=(127, -36), fuel=1.63, wb=(0, 0, 1728, 756), vmax=300.0, margin=160, star=None, G=(1380, 396),
                  planets=[dict(p=(859, 520), cls=0, ab='ice'), dict(p=(1286, 504), cls=0, ab='mag', spin=-1)], bh=[(1650, 150)])
LAYS['N0'] = dict(LAYS['N1'], bh=[])
LF = 30; MAXF = 2400


def setup(name, **ov):
    global LAY, F, OFF
    LAY = dict(LAYS[name], **ov); F = int(round(LAY['fuel']*60))
    OFF = (('frost off', LAY, dict(ability_on=False)), ('no BH', dict(LAY, bh=[]), {}), ('no ice P', dict(LAY, planets=LAY['planets'][1:]), {}),
           ('vmax 410', dict(LAY, vmax=410.0), {}))
    if len(LAY['planets']) == 2:  # t52m: 얼음 P + 자기장 M
        P, M = LAY['planets']; Pn = {k: v for k, v in P.items() if k != 'ab'}; Mn = {k: v for k, v in M.items() if k not in ('ab', 'spin')}
        OFF = (('frost off', dict(LAY, planets=[Pn, M]), {}), ('mag off', dict(LAY, planets=[P, Mn]), {}), ('no ice P', dict(LAY, planets=[M]), {}),
               ('no M', dict(LAY, planets=[P]), {}), ('no BH', dict(LAY, bh=[]), {}), ('vmax 410', dict(LAY, vmax=410.0), {}))


def one(T, lay=None, **kw):
    lay = lay or LAY
    o = S.run(lay, [T[0]], [T[1]], A2=np.array([T[2]]), B2=np.array([T[3]]), L=LF, maxf=LF+MAXF, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), 'frost', int(o['frost_f'][0])


def frost_exit(A, B):
    P = LAY['planets'][0]; z = S.PLANET[P['cls']][0] + S.FROST_MARGIN
    o = S.run(LAY, A, B, L=LF, maxf=LF+900, trace=True)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); T = len(X)
    alive = np.arange(T)[:, None] < np.where(o['fr'] > 0, o['fr']-1-LF, T)[None, :]
    ins = (np.hypot(X-P['p'][0], Y-P['p'][1]) < z) & alive; ent = np.maximum.accumulate(ins, 0); out = ent & ~ins & alive
    return np.where(out.any(0), np.argmax(out, 0) + LF, -1)  # trace 칸 = 프레임 - LF


def runrows(R, lay=None, **kw):
    lay = lay or LAY
    res = np.zeros(len(R), int); got = np.zeros(len(R), bool); used = np.zeros(len(R)); fr = np.zeros(len(R), int)
    for s in range(0, len(R), 20000):
        r = R[s:s+20000]; o = S.run(lay, r[:, 0], r[:, 1], A2=r[:, 2], B2=r[:, 3], L=LF, maxf=LF+MAXF, **kw)
        res[s:s+20000] = o['res']; got[s:s+20000] = o['got']; used[s:s+20000] = o['used']; fr[s:s+20000] = o['fr']
    return res, got, used, fr


def table(step=6, nstep=3, dmax=150, dstep=4):
    As = np.arange(0, 181, step); N1s = np.arange(1, F, nstep)
    AA, NN = np.meshgrid(As, N1s, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    fe = frost_exit(LF+A, LF+A+N); ok = fe >= 0
    rows = np.array([(LF+a, LF+a+n, w+d, w+d+m, a, n, d, m) for a, n, w in zip(A[ok], N[ok], fe[ok]) for d in range(0, dmax, dstep) for m in sorted({F-n, min(20, F-n)}) if m > 0])
    res, got, used, fr = runrows(rows[:, :4])
    return rows, res == 1, got, used, fr, ok.mean(), res


if __name__ == '__main__':
    setup(sys.argv[1], **({"fuel": float(os.environ["FUEL"])} if os.environ.get("FUEL") else {}))
    rows, W, got, used, fr, ffrac, res = table(); G = W & got
    print('frost frac %.2f  rows %d  WIN %d  star %d  low fuel(<70%%) %d  used 70-95%% %d  flight max %.1fs' % (ffrac, len(rows), W.sum(), G.sum(),
          (W & (used < 0.7)).sum(), (W & (used >= 0.7) & (used <= 0.95)).sum(), (fr[W].max()-LF)/60 if W.any() else 0))
    print('  fail codes', {CODE[k]: int((res == k).sum()) for k in np.unique(res)})
    for k, l, kw in OFF: print('  %-10s WIN %d' % (k, (runrows(rows[:, :4], l, **kw)[0] == 1).sum()))
    SA, SN = np.meshgrid(np.arange(0, 400, 2), np.arange(1, F+1), indexing='ij')
    sres = S.run(LAY, LF+SA.ravel(), LF+SA.ravel()+SN.ravel(), L=LF, maxf=LF+MAXF)['res']
    print('one push WIN %d of %d   idle %s' % ((sres == 1).sum(), sres.size, one([0, 0, 0, 0])))
    for a in sorted(set(rows[:, 4].tolist()))[::2]:
        ma = rows[:, 4] == a
        ns = sorted(set(rows[W & ma, 5].tolist()))
        if not ns: print('A1 +%3d  -' % a); continue
        per = [(n, rows[W & ma & (rows[:, 5] == n), 6]) for n in ns]
        print('A1 +%3d  N1 %s  d@N1: %s' % (a, ns, ' '.join('%d:%d-%d' % (n, d.min(), d.max()) for n, d in per[::max(1, len(per)//5)])))
