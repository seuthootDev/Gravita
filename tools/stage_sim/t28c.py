# T28 Stage 15 최종 배치 검사. 해법 = 출발 L, 첫 추진 [L, L+n1), 둘째 추진 [cf+1, cf+1+n2)(cf = 정거장 프레임).
# 맵 밖 판정 여유 10(StageBase.bounds_margin) — 정거장 없이 화면 밖으로 크게 돌아 닿는 느린 길을 없앤다.
#   python t28c.py               : 해법 두 개 + 방치 + 끄기 표(L 한 주기 step 2, n1 × n2)
#   python t28c.py tab L         : 출발 L에서 n1 × n2 표('#' 기본 WIN 70~95%, '*' 별 WIN, '+' 연료 밖 WIN)
#   python t28c.py chg L0 L1     : 정거장 끔, n1+n2 ≤ 지급량(둘째 시작 = 급유 자리), L0 ≤ L < L1 step 1
#   python t28c.py two L0 L1     : 정거장 끔, 둘째 시작 자유(a2 step 4), n1 step 2, n2 step 3, L step 3
#   python t28c.py one L n1 n2   : 한 해법
import sys, numpy as np, sim11 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BLACK_HOLE', 6: 'HAZARD', 7: 'PULSAR'}
LAY = dict(ship=(131, 161), v0=(47, 0), fuel=1.0, margin=10, G=(101, 485), star=None,
           pulsar=[dict(p=(341, 471), on=0.5, off=2.0, phase=0.0)], refl=[dict(p=(942, 161), ang=4.44, len=220.0)],
           charger=[(658, 306)], planets=[dict(p=(610, 544), cls=0)])
F = int(round(LAY['fuel']*60)); PER = int(round((LAY['pulsar'][0]['on']+LAY['pulsar'][0]['off'])*60)); MAXF = 1500
BASE = (100, 40, 30); STAR = (100, 40, 30)  # (L, n1, n2)


def seg(L, n1, n2, lay=None, **kw):
    lay = lay or LAY; n1 = np.atleast_1d(n1); n2 = np.atleast_1d(n2); A = np.full(len(n1), L)
    o1 = S.run(lay, A, L+n1, L=L, maxf=L+MAXF)
    A2 = np.where(o1['charge_f'] >= 0, o1['charge_f']+1, 10**7)
    o = S.run(lay, A, L+n1, L=L, A2=A2, B2=A2+n2, maxf=L+MAXF, **kw); o['A2'] = A2
    return o


def one(L, n1, n2, **kw):
    o = seg(L, [n1], [n2], **kw)
    return (CODE[int(o['res'][0])], 'fr', int(o['fr'][0]), 'used %.3f' % float(o['used'][0]), 'star', bool(o['got'][0]),
            'cf', int(o['charge_f'][0]), 'A2', int(o['A2'][0]), 'bounce', int(o['bounces'][0]))


def grid(n2max=F+31):
    N1, N2 = np.meshgrid(np.arange(0, F+1), np.arange(0, n2max, 1), indexing='ij'); return N1, N2


def table(L):
    N1, N2 = grid(); o = seg(L, N1.ravel(), N2.ravel())
    W = (o['res'] == 1).reshape(N1.shape); G = o['got'].reshape(N1.shape); U = o['used'].reshape(N1.shape)
    ok = (U >= 0.7) & (U <= 0.95)
    print('L%d  columns n2 = 0..%d' % (L, N2.max()))
    for i in range(N1.shape[0]):
        if W[i].any(): print('n1 %3d ' % i + ''.join(('*' if G[i, j] else ('#' if ok[i, j] else '+')) if W[i, j] else '.' for j in range(N1.shape[1])))
    return W, G, ok


def ablate():
    N1, N2 = grid(); n1 = N1.ravel(); n2 = N2.ravel()
    on = dict(LAY, pulsar=[dict(LAY['pulsar'][0], on=9.0, off=0.0)])
    tot = dict(win=0, band=0, star=0, star_band=0, low=0, pulsar_off=0, always_on=0, refl_off=0, grav_off=0); rows = []
    for L in range(0, PER, 2):
        o = seg(L, n1, n2); w = o['res'] == 1; band = w & (o['used'] >= 0.7) & (o['used'] <= 0.95)
        tot['win'] += int(w.sum()); tot['band'] += int((band & ~o['got']).sum()); tot['star'] += int((w & o['got']).sum())
        tot['star_band'] += int((band & o['got']).sum()); tot['low'] += int((w & (o['used'] < 0.7)).sum())
        rows.append((L, int((band & ~o['got']).sum()), int((band & o['got']).sum())))
        if L % 10 == 0:
            for k, ly, kw in (('pulsar_off', LAY, dict(pulsar_on_flag=False)), ('always_on', on, {}), ('refl_off', LAY, dict(refl_on=False)), ('grav_off', LAY, dict(grav=False))):
                tot[k] += int((seg(L, n1, n2, lay=ly, **kw)['res'] == 1).sum())
    print(tot); print('per L (L, base band, star band):', rows)
    idle = sum(int(S.run(LAY, [0], [0], L=L, maxf=L+MAXF)['res'][0] == 1) for L in range(PER))
    print('idle WIN over all L', idle)


def chg(L0, L1):
    N1, N2 = grid(F+1); m = (N1 + N2 <= F).ravel(); n1 = N1.ravel()[m]; n2 = N2.ravel()[m]; c = 0
    for L in range(L0, L1):
        w = int((seg(L, n1, n2, charger_on=False)['res'] == 1).sum()); c += w
        if w: print('L', L, 'wins', w, flush=True)
    print('charger off (n1+n2<=F) wins', c, 'L', L0, L1, flush=True)


def two(L0, L1):
    n = 0; tot = 0
    for L in range(L0, L1, 3):
        A1 = []; B1 = []; A2 = []; B2 = []
        for a in range(0, F+1, 2):
            for b in range(0, F-a+1, 3):
                for a2 in range(L+a+1, L+a+900, 4): A1.append(L); B1.append(L+a); A2.append(a2); B2.append(a2+b)
        o = S.run(LAY, np.array(A1), np.array(B1), L=L, A2=np.array(A2), B2=np.array(B2), maxf=L+MAXF, charger_on=False)
        w = int((o['res'] == 1).sum()); n += w; tot += len(A1)
        if w: print('L', L, 'wins', w, flush=True)
    print('charger off two-segment wins', n, 'of', tot, 'L', L0, L1, flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'tab':
        for L in a[1:]: table(int(L))
    elif a and a[0] == 'chg': chg(int(a[1]), int(a[2]))
    elif a and a[0] == 'two': two(int(a[1]), int(a[2]))
    elif a and a[0] == 'one': print(one(*(int(x) for x in a[1:4])))
    else:
        print('base', BASE, one(*BASE)); print('star', STAR, one(*STAR)); print('idle L%d' % BASE[0], one(BASE[0], 0, 0))
        ablate()
