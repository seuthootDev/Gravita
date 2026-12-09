# T84 Stage 49 정밀 표(= t82c 복사, 행성 0 = 자이언트, 1 = 블루). 배치 = env T84(json, G·star 포함).
#  끔 대조 = 블루 능력 무효·자이언트 능력 무효·제트 전부 끔·중력 끔. items = 행성마다 다섯 아이템 + 우주선 둘.
#  자이언트 빔 주기 240 = L의 주기라 L은 phase = L/60으로 바꿔 L 0에서 돌린다(엔진 L과 같은 결과, 엔진 대조로 확인).
#  사용: python t76bc.py [map|items|sol L N]
#   기본: L 창(원형)·N 폭·꾹 비율·별·끔·방치 요약. map = L × N 글자 지도(W WIN, S 별 WIN, . 실패). items = 아이템 행.
import os, sys, json, numpy as np
from sim19 import run
LAY = dict(ship=(100, 410), v0=(160, 0), fuel=1.0, G=(816, 396), planets=[dict(p=(599, 299), cls=0, ab='giant', phase=0.0)])
if os.environ.get('T84'): LAY = json.loads(os.environ['T84'])


def with_phase(lay, L, **pk):
    P = dict(lay['planets'][0], phase=lay['planets'][0].get('phase', 0.0) + L/60.0, **pk)
    return dict(lay, planets=[P] + lay['planets'][1:])


def itm(lay, k, it):
    pl = [dict(p) for p in lay['planets']]; pl[k]['item'] = it
    return dict(lay, planets=pl)


def tab(lay, Ls, item=None, **kw):
    NF = int(round(lay['fuel']*60*(1.5 if 'fuel_boost' in kw.get('ship_items', ()) else 1))); Ns = np.arange(0, NF + 1)
    W = np.zeros((len(Ls), len(Ns)), bool); S = W.copy(); U = np.zeros(W.shape); FR = np.zeros(W.shape, int); R = np.zeros(W.shape, int)
    for i, L in enumerate(Ls):
        l2 = with_phase(itm(lay, item[0], item[1]) if item else lay, L)
        o = run(l2, np.zeros(len(Ns), int), Ns, L=0, maxf=2400, **kw)
        W[i] = o['res'] == 1; S[i] = W[i] & o['got']; U[i] = o['used']; FR[i] = o['fr']; R[i] = o['res']
    return W, S, Ns, U, FR, R


def maxrun(v):
    r = m = 0
    for x in v: r = r + 1 if x else 0; m = max(m, r)
    return m


def circ(ok, Ls):
    ok = list(ok); n = len(ok)
    if all(ok): return n, (Ls[0], Ls[-1])
    b = r = 0; bs = None
    for i in range(2*n):
        if ok[i % n]: r += 1
        else: r = 0
        if r > b and r <= n: b = r; bs = (Ls[(i - r + 1) % n], Ls[i % n])
    return b, bs


def report(name, W, S, Ls, step=1):
    good = [(maxrun(w) >= 30 or w[-1]) for w in W]
    g, gs = circ(good, Ls)
    sg, ss = circ([maxrun(s) >= 3 for s in S], Ls)
    hold = [w[-1] for w, ok in zip(W, good) if ok]; frac = [w.mean() for w, ok in zip(W, good) if ok]
    print(f'{name}: WIN {int(W.sum())} L 창 {g*step} {gs} | 별 L 창 {sg*step} {ss} 별/WIN {S.sum()/max(1, W.sum()):.3f} | '
          f'꾹 WIN {np.mean(hold) if hold else 0:.2f} | N 비율 평균 {np.mean(frac) if frac else 0:.2f} | 방치 WIN {int(W[:, 0].sum())}')
    return gs


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else ''
    Ls = np.arange(0, 240)
    if arg == 'sol':
        L, N = int(sys.argv[2]), int(sys.argv[3])
        for nm, l0, kw in (('켬', LAY, {}), ('블루 끔', itm(LAY, 1, 'ability_off'), {}), ('자이언트 끔', itm(LAY, 0, 'ability_off'), {}), ('중력 끔', LAY, dict(grav=False))):
            o = run(with_phase(l0, L), [0], [N], L=0, maxf=2400, **kw)
            print(nm, 'res', int(o['res'][0]), 'fr(+L)', int(o['fr'][0]) + L, 'used', round(float(o['used'][0]), 3), 'star', bool(o['got'][0]),
                  'peak', round(float(o['peak'][0])))
        sys.exit()
    W, S, Ns, U, FR, R = tab(LAY, Ls)
    if arg == 'map':
        for i in range(0, len(Ls), 3):
            print(f'{Ls[i]:4d} ' + ''.join('S' if S[i, j] else ('W' if W[i, j] else '.') for j in range(len(Ns))))
        sys.exit()
    gs = report('기본', W, S, Ls)
    if gs:
        a, b = gs; span = [(a + k) % 240 for k in range(((b - a) % 240) + 1)]
        for L in span[::max(1, len(span)//7)]:
            w = np.where(W[L])[0]; s = np.where(S[L])[0]
            print(f'  L {L}: WIN N {w.min()}~{w.max()} ({len(w)}) 별 N {list(s[[0, -1]]) if len(s) else "-"} ({len(s)})')
    print('실패 종류(방치):', {int(k): int(v) for k, v in zip(*np.unique(R[:, 0], return_counts=True))})
    for nm, it, kw in (('블루 끔', (1, 'ability_off'), {}), ('자이언트 끔', (0, 'ability_off'), {}), ('중력 끔', None, dict(grav=False))):
        Wx, Sx, *_ = tab(LAY, Ls[::2], item=it, **kw); report(nm, Wx, Sx, Ls[::2], 2)
    if arg == 'items':
        L2 = Ls[::2]
        IT = [(f'{pn} {nm}', (k, it), {}) for k, pn in ((0, '자이언트'), (1, '블루')) for nm, it in
              (('강화', 'gravity_up'), ('약화', 'gravity_down'), ('제거', 'gravity_off'), ('역중력', 'gravity_invert'))]
        IT += [('연료 1.5배', None, dict(ship_items=('fuel_boost',))), ('보호막', None, dict(ship_items=('shield',)))]
        for nm, it, kw in IT:
            Wi, Si, *_ = tab(LAY, L2, item=it, **kw); report(nm, Wi, Si, L2, 2)
