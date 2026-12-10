# T96 Stage 55 정밀 표(2안: 길 → 정거장 → 마그네타 → 문). env T96 = 배치 json(G·GR·star). 행성 0 = 첫 마그네타.
#  표 = L(출발, SGR 위상 shift) × N1(출발과 함께 밀기) × D2(급유 뒤 기다림) × N2(둘째 길이). 둘째 시작 = 급유 프레임 + 1 + D2.
#  사용: python t96y.py [sum|items|sol L N1 D2 N2|map L]
import os, sys, json, numpy as np
import sim21
from sim21 import run
LAY = json.loads(os.environ['T96']); NF = int(round(LAY['fuel']*60))
LST = int(os.environ.get('LST', 10)); NST = int(os.environ.get('NST', 2)); Ls = np.arange(0, 300, LST)
N1s = np.arange(0, NF + 1, NST); N2s = np.arange(0, NF + 1, NST); D2s = np.array([int(v) for v in os.environ.get('D2S', '0,20,40').split(',')])


def with_item(lay, k, it):
    pl = [dict(p) for p in lay['planets']]; pl[k]['item'] = it
    return dict(lay, planets=pl)


def chf(lay, n1, **kw):
    s0 = sim21.SGR_STEP; sim21.SGR_STEP = 1e-6
    try: c = run(lay, np.zeros(len(n1), int), n1, L=0, maxf=600, **kw)['charge_f']
    finally: sim21.SGR_STEP = s0
    return np.where(c >= 0, c, run(lay, np.zeros(len(n1), int), n1, L=0, maxf=600, charger_on=False)['exit_f'] + 10)


def tab(lay, Ls=Ls, ring=True, **kw):
    c = chf(lay, N1s, **{k: v for k, v in kw.items() if k in ('charger_on',)})
    LL, I1, DD, NN = (v.ravel() for v in np.meshgrid(Ls, np.arange(len(N1s)), D2s, N2s, indexing='ij'))
    AA = c[I1] + 1 + DD
    s0 = sim21.SGR_STEP
    if not ring: sim21.SGR_STEP = 1e-6
    try:
        res = []; got = []; used = []; ff = []
        for i in range(0, len(LL), 40000):
            sl = slice(i, i + 40000)
            o = run(lay, np.zeros(len(LL[sl]), int), N1s[I1[sl]], L=0, A2=AA[sl], B2=AA[sl] + NN[sl], maxf=1000, shift=LL[sl], **kw)
            res.append(o['res']); got.append(o['got']); used.append(o['used']); ff.append(o['fr'])
    finally: sim21.SGR_STEP = s0
    sh = (len(Ls), len(N1s), len(D2s), len(N2s)); R = np.concatenate(res).reshape(sh)
    return R == 1, (R == 1) & np.concatenate(got).reshape(sh), R, np.concatenate(used).reshape(sh), np.concatenate(ff).reshape(sh)


def circ(ok, Ls):
    ok = list(ok); n = len(ok)
    if all(ok): return n, (Ls[0], Ls[-1])
    b = r = 0; bs = None
    for i in range(2*n):
        r = r + 1 if ok[i % n] else 0
        if r > b and r <= n: b = r; bs = (Ls[(i - r + 1) % n], Ls[i % n])
    return b, bs


def report(nm, W, S, Ls):
    st = Ls[1] - Ls[0] if len(Ls) > 1 else 0
    g, gs = circ(W.any((1, 2, 3)), Ls); sg, ss = circ(S.any((1, 2, 3)), Ls)
    print(f'{nm}: WIN {int(W.sum())} 창 {g*st} {gs} | 별 창 {sg*st} {ss} 별/WIN {S.sum()/max(1, W.sum()):.3f} | 방치 WIN {int(W[:, 0, :, 0].sum())} | 둘째 없이 WIN {int(W[:, :, :, 0].sum())}')


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'sum'
    if arg == 'sol':
        L, N1, D2, N2 = (int(v) for v in sys.argv[2:6])
        for nm, l0, kw in (('켬', LAY, {}), ('정거장 끔', LAY, dict(charger_on=False)), ('마그네타 무효', with_item(LAY, 0, 'ability_off'), {}), ('마그네타 제거', with_item(LAY, 0, 'gravity_off'), {})):
            a2 = int(chf(l0, np.array([N1]), **kw)[0]) + 1 + D2
            o = run(l0, [0], [N1], L=0, A2=np.array([a2]), B2=np.array([a2 + N2]), maxf=2400, shift=[L], **kw)
            print(nm, 'res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'A2', a2, 'used', round(float(o['used'][0]), 3), 'star', bool(o['got'][0]), 'mgr_f', int(o['mgr_f'][0]), 'board', int(o['board_f'][0]), 'exit', int(o['exit_f'][0]), 'charge', int(o['charge_f'][0]), 'fin_f', int(o['fin_f'][0]), 'fin_age', int(o['fin_age'][0]))
        sys.exit()
    if arg == 'map':
        L = int(sys.argv[2]); W, S, R, U, F = tab(LAY, Ls=np.array([L]))
        for d in range(len(D2s)):
            print(f'D2 {D2s[d]}  N1/N2 0..{NF} step {NST}')
            for a in range(len(N1s)): print(f'{N1s[a]:4d}', ''.join('S' if S[0, a, d, j] else ('W' if W[0, a, d, j] else '.:-x#=+*%&@!?$~'[min(int(R[0, a, d, j]), 14)]) for j in range(len(N2s))))
        sys.exit()
    W, S, R, U, F = tab(LAY); report('기본', W, S, Ls)
    inw = W.any((1, 2, 3))
    print('  N1별 WIN(창 안):', {int(n): int(W[inw][:, i].sum()) for i, n in enumerate(N1s)})
    print('  D2별 WIN:', {int(a): int(W[inw][:, :, i].sum()) for i, a in enumerate(D2s)}, ' N2별:', {int(a): int(W[inw][:, :, :, i].sum()) for i, a in enumerate(N2s)})
    print('  사용 70~95% WIN:', int(((U >= 0.7) & (U <= 0.95) & W).sum()), ' 결과 수:', {k: int(v) for k, v in enumerate(np.bincount(R.ravel(), minlength=15)) if v})
    for nm, l0, kw in (('링 끔', LAY, dict(ring=False)), ('정거장 끔', LAY, dict(charger_on=False)), ('마그네타 무효', with_item(LAY, 0, 'ability_off'), {}), ('중력 끔', LAY, dict(grav=False))):
        Wx, Sx, *_ = tab(l0, Ls=Ls[::2], **kw); report(nm, Wx, Sx, Ls[::2])
    if arg == 'items':
        for nm, it in (('강화', 'gravity_up'), ('약화', 'gravity_down'), ('제거', 'gravity_off'), ('역중력', 'gravity_invert')):
            Wi, Si, *_ = tab(with_item(LAY, 0, it), Ls=Ls[::2]); report('마그네타 ' + nm, Wi, Si, Ls[::2])
        for nm, kw in (('연료 1.5배', dict(ship_items=('fuel_boost',))), ('보호막', dict(ship_items=('shield',)))):
            Wi, Si, *_ = tab(LAY, Ls=Ls[::2], **kw); report(nm, Wi, Si, Ls[::2])
