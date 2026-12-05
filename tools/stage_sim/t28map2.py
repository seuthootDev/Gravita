# T28 배치 하나의 Goal 지도(24px 칸), 둘째 추진 길이 n2까지 훑는다.
# 숫자 = 정상(급유)에서 그 칸을 지나는 '연료 사용 70~95%' 계획 수/4. 'o' = 정거장 끔(n1+n2 ≤ 지급량, 둘째 시작 = 급유 자리)으로도 지남.
# 'x' = 펄서 끔·늘 켜짐·반사판 끔·중력 끔으로도 지남(첫 L만, n2 끝까지). 사용: python t28map2.py "<lay>" [Lstep]
import sys, numpy as np, sim11 as S
CELL = 24; MAXF = 1300
lay = eval(sys.argv[1]); Lstep = int(sys.argv[2]) if len(sys.argv) > 2 else 6
F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]; PER = int(round((pu['on']+pu['off'])*60))
SH = (648//CELL+1, 1152//CELL+1)


def raster(lay, L, n1, n2, mask=None, **kw):
    A = np.full(len(n1), L)
    o1 = S.run(lay, A, L+n1, L=L, maxf=L+MAXF)
    A2 = np.where(o1['charge_f'] >= 0, o1['charge_f']+1, 10**7)
    o = S.run(lay, A, L+n1, L=L, A2=A2, B2=A2+n2, maxf=L+MAXF, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
    if mask is not None: alive &= mask[None, :]
    gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
    m = alive & (gx >= 0) & (gx < SH[1]) & (gy >= 0) & (gy < SH[0])
    C = np.zeros(SH, int); fi, si = np.nonzero(m)
    key = np.unique(np.stack([gy[fi, si], gx[fi, si], si]), axis=1)
    np.add.at(C, (key[0], key[1]), 1)
    return C, o


if __name__ == '__main__':
    N1, N2 = np.meshgrid(np.arange(0, F+1, 2), np.arange(0, F+31, 3), indexing='ij'); n1 = N1.ravel(); n2 = N2.ravel()
    good = np.zeros(SH, int); off = np.zeros(SH, bool); bad = np.zeros(SH, bool)
    for L in range(0, PER, Lstep):
        o1 = S.run(lay, np.full(len(n1), L), L+n1, L=L, maxf=L+MAXF)
        A2 = np.where(o1['charge_f'] >= 0, o1['charge_f']+1, 10**7)
        # 연료 사용 = 1 − 남은/지급량을 미리 알 수 없으니 run 후 걸러 다시 센다
        _, o = raster(lay, L, n1, n2)
        okf = (o['used'] >= 0.7) & (o['used'] <= 0.95)
        C, _ = raster(lay, L, n1, n2, mask=okf); good += C
        lim = n1 + n2 <= F
        C2, _ = raster(lay, L, n1[lim], n2[lim], charger_on=False); off |= C2 > 0
    big = np.full(len(n1), 10**6)
    for kw, ly in ((dict(pulsar_on_flag=False), lay), (dict(refl_on=False), lay), (dict(grav=False), lay),
                   ({}, dict(lay, pulsar=[dict(pu, on=9.0, off=0.0)]))):
        for L in range(0, PER, Lstep*3):
            C3, _ = raster(ly, L, n1, big[:len(n1)], **kw); bad |= C3 > 0
    marks = {(round(lay['ship'][1]/CELL), round(lay['ship'][0]/CELL)): 'S', (round(pu['p'][1]/CELL), round(pu['p'][0]/CELL)): 'P',
             (round(lay['charger'][0][1]/CELL), round(lay['charger'][0][0]/CELL)): 'C', (round(lay['refl'][0]['p'][1]/CELL), round(lay['refl'][0]['p'][0]/CELL)): 'R'}
    for p in lay.get('planets', []): marks[(round(p['p'][1]/CELL), round(p['p'][0]/CELL))] = 'Q'
    for r in range(SH[0]):
        row = ''
        for c in range(SH[1]):
            m = marks.get((r, c))
            row += m if m else ('o' if off[r, c] else ('x' if bad[r, c] else (str(min(9, good[r, c]//4)) if good[r, c] else '.')))
        print('%4d ' % (r*CELL) + row)
