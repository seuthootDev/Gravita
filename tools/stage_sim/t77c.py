# T77 Stage 43 정밀 표(t75c 복사, sim18)(1프레임 A × N, L 0). 배치 = env T77(json, G·star 포함) 또는 아래 LAY.
#  사용: python t75c.py [map|items|sol A N]
#   기본: A 창·N 폭·꾹 비율·별·끔·방치 요약. map = A × N 글자 지도(W WIN, S 별 WIN, . 실패). items = 아이템 행.
import os, sys, json, numpy as np
from sim18 import run
LAY = dict(ship=(100, 314), v0=(140, 0), fuel=1.0, G=(1044, 324),
           wind=[dict(p=(395, 330), size=(184, 123), ang=-49)], planets=[dict(p=(886, 393), cls=2)])
if os.environ.get('T77'): LAY = json.loads(os.environ['T77'])
AMAX = int(os.environ.get('T77A', 360))


def tab(lay, As, **kw):
    NF = int(round(lay['fuel']*60*(1.5 if 'fuel_boost' in kw.get('ship_items', ()) else 1)))
    Ns = np.arange(0, NF + 1); AA, NN = np.meshgrid(As, Ns, indexing='ij')
    o = run(lay, AA.ravel(), (AA + NN).ravel(), L=0, maxf=2000, **kw)
    W = (o['res'] == 1).reshape(AA.shape); S = (W.ravel() & o['got']).reshape(AA.shape)
    return W, S, Ns, o


def maxrun(v):
    r = m = 0
    for x in v: r = r + 1 if x else 0; m = max(m, r)
    return m


def longest(ok, As):
    b = r = 0; s = None; bs = None
    for a, g in zip(As, ok):
        if g: r += 1; s = a if r == 1 else s
        else: r = 0
        if r > b: b = r; bs = (s, a)
    return b, bs


def report(name, W, S, As, step=1):
    good = [(maxrun(w) >= 9 or w[-1]) for w in W]
    g, gs = longest(good, As)
    sg, ss = longest([maxrun(s) >= 3 for s in S], As)
    hold = [w[-1] for w, ok in zip(W, good) if ok]
    frac = [w.mean() for w, ok in zip(W, good) if ok]
    print(f'{name}: WIN {int(W.sum())} A 창 {g*step} {gs} | 별 A 창 {sg*step} {ss} 별/WIN {S.sum()/max(1, W.sum()):.3f} | '
          f'꾹 WIN {np.mean(hold) if hold else 0:.2f} | N 비율 평균 {np.mean(frac) if frac else 0:.2f} | A<12 WIN {int(W[:12//step].sum())} | 방치 WIN {int(W[:, 0].sum())}')
    return gs


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else ''
    As = np.arange(0, AMAX + 1)
    if arg == 'sol':
        A, N = int(sys.argv[2]), int(sys.argv[3])
        for nm, kw in (('켬', {}), ('바람 끔', dict(wind_on=False)), ('중력 끔', dict(grav=False))):
            o = run(LAY, [A], [A + N], L=0, maxf=2000, **kw)
            print(nm, 'res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'used', round(float(o['used'][0]), 3), 'star', bool(o['got'][0]),
                  'wind_f', int(o['wind_f'][0]), 'peak', round(float(o['peak'][0])))
        sys.exit()
    W, S, Ns, o = tab(LAY, As)
    if arg == 'map':
        for i in range(0, len(As), 4):
            print(f'{As[i]:4d} ' + ''.join('S' if S[i, j] else ('W' if W[i, j] else '.') for j in range(len(Ns))))
        sys.exit()
    gs = report('기본', W, S, As)
    if gs:
        for a in range(gs[0], gs[1] + 1, max(1, (gs[1] - gs[0])//6)):
            w = np.where(W[a])[0]; s = np.where(S[a])[0]
            print(f'  A {a}: WIN N {w.min()}~{w.max()} ({len(w)}) 별 N {list(s[[0, -1]]) if len(s) else "-"} ({len(s)})')
    for nm, kw in (('바람 끔', dict(wind_on=False)), ('중력 끔', dict(grav=False))):
        Wx, *_ = tab(LAY, As[::2], **kw); print(nm, 'WIN', int(Wx.sum()))
    if arg == 'items':
        A2 = As[::2]; P = LAY['planets'][0]; Wb = LAY['wind'][0]
        for nm, lay, kw in [('바람 능력 무효', dict(LAY, wind=[dict(Wb, item='ability_off')]), {}),
                            ('행성 강화', dict(LAY, planets=[dict(P, item='gravity_up')]), {}),
                            ('행성 약화', dict(LAY, planets=[dict(P, item='gravity_down')]), {}),
                            ('행성 제거', dict(LAY, planets=[dict(P, item='gravity_off')]), {}),
                            ('행성 역중력', dict(LAY, planets=[dict(P, item='gravity_invert')]), {}),
                            ('연료 1.5배', LAY, dict(ship_items=('fuel_boost',))), ('보호막', LAY, dict(ship_items=('shield',)))]:
            Wi, Si, *_ = tab(lay, A2, **kw); report(nm, Wi, Si, A2, 2)
