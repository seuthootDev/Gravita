# T69 정밀 표(sim16, L 0, 추진 시작 A 1프레임 × 길이 N 0~30). 배치 = env T69 = "bhx,bhy;Ex,Ey;ang도;Px,Py;cls;Gx,Gy[;Sx,Sy]".
#  출력: WIN 수, A 창(어떤 N이든 WIN인 A 최장 연속), N 폭, 이른 추진(A+N ≤ p−20)·방치 WIN, 끔(블랙홀·길·행성), 아이템별 같은 표.
#  사용: python t69c.py [items] [rows]
import sys, os, numpy as np
from sim16 import run
from t69a import mk, peri


def parse(s):
    f = s.split(';'); g = lambda t: tuple(float(v) for v in t.split(','))
    bh = g(f[0]); E = g(f[1]); ang = np.radians(float(f[2])); P = g(f[3]); cls = int(f[4]); G = g(f[5])
    star = g(f[6]) if len(f) > 6 and f[6] else None
    fuel = float(f[7]) if len(f) > 7 else 0.5
    return mk(bh, E, ang, P, cls, G, star, fuel)


LAY = parse(os.environ.get('T69', '882,205;622,363;-63.3;492,286;2;684,324'))
P0 = peri(dict(LAY, G=None, star=None))


def tab(lay, As, NS, **kw):
    AA, NN = np.meshgrid(As, NS, indexing='ij')
    o = run(lay, AA.ravel(), (AA+NN).ravel(), L=0, maxf=900, **kw)
    sh = AA.shape
    return (o['res'] == 1).reshape(sh), ((o['res'] == 1) & o['got']).reshape(sh), o['res'].reshape(sh), o['fr'].reshape(sh), o['used'].reshape(sh)


def maxrun(v):
    r = m = 0; b = None; s = None
    for i, x in enumerate(v):
        r = r + 1 if x else 0
        if r == 1: s = i
        if r > m: m = r; b = (s, i)
    return m, b


def report(nm, W, S, As, NS, p):
    rowA = W.any(axis=1); m, b = maxrun(rowA)
    early = sum(int(W[i, j]) for i, A in enumerate(As) for j, N in enumerate(NS) if N == 0 or A + N <= p - 20)
    sm, sb = maxrun(S.any(axis=1))
    wn = [int(maxrun(w)[0]) for w in W if w.any()]
    hold = W[rowA, -1].mean() if rowA.any() else 0
    nlo = [int(np.where(w)[0].min()) for w in W if w.any()]; nhi = [int(np.where(w)[0].max()) for w in W if w.any()]
    print(f'{nm}: WIN {int(W.sum())} A 창 {m} {None if b is None else (int(As[b[0]]), int(As[b[1]]))} 최대 N 연속 {max(wn) if wn else 0} N {int(np.median(nlo)) if nlo else -1}~{int(np.median(nhi)) if nhi else -1} 꾹 {hold:.2f} | '
          f'이른·방치 WIN {early} | 별 WIN {int(S.sum())} 별 A 창 {sm} {None if sb is None else (int(As[sb[0]]), int(As[sb[1]]))}', flush=True)


if __name__ == '__main__':
    p = P0[0]; print('peri', P0)
    As = np.arange(0, p + 130); NS = np.arange(0, int(round(LAY['fuel']*60)) + 1)
    W, S, R, F, U = tab(LAY, As, NS)
    report('기본', W, S, As, NS, p)
    if 'rows' in sys.argv:
        for i, A in enumerate(As):
            if A >= p - 40:
                print(f'A {A:3d} ' + ''.join('S' if S[i, j] else ('W' if W[i, j] else '.bpPM56789'[R[i, j]] if R[i, j] < 10 else 'c') for j in range(len(NS))))
    As2 = np.arange(0, p + 130, 2)
    for nm, lay, kw in [('블랙홀 제거', dict(LAY, bh_item=['gravity_off']), {}), ('길 없앰', LAY, dict(rail_on=False)),
                        ('행성 제거', dict(LAY, planets=[dict(LAY['planets'][0], item='gravity_off')]), {}), ('중력 끔', LAY, dict(grav=False))]:
        Wi, Si, *_ = tab(lay, As2, NS, **kw); print(nm, 'WIN', int(Wi.sum()))
    if 'items' in sys.argv:
        Pl = LAY['planets'][0]
        for nm, lay, kw in [('BH 강화', dict(LAY, bh_item=['gravity_up']), {}), ('BH 약화', dict(LAY, bh_item=['gravity_down']), {}),
                            ('행성 강화', dict(LAY, planets=[dict(Pl, item='gravity_up')]), {}), ('행성 약화', dict(LAY, planets=[dict(Pl, item='gravity_down')]), {}),
                            ('행성 제거', dict(LAY, planets=[dict(Pl, item='gravity_off')]), {}), ('행성 역중력', dict(LAY, planets=[dict(Pl, item='gravity_invert')]), {}),
                            ('연료 1.5배', LAY, dict(ship_items=('fuel_boost',))), ('보호막', LAY, dict(ship_items=('shield',)))]:
            NSi = np.arange(0, int(len(NS)*1.5)) if nm == '연료 1.5배' else NS
            Wi, Si, *_ = tab(lay, As, NSi, **kw); report(nm, Wi, Si, As, NSi, p)
