# T96 Stage 55 정밀 표(sim21, shift로 L을 한 run에). 행성 0 = 첫 마그네타, 1 = P2. env T96 = 배치 json(G·GR·star 포함).
#  표 = L × N1(출발과 함께 밀기) × A2(둘째 시작, 출발 뒤) × N2(둘째 길이, 99 = 꾹).
#  사용: python t96x.py [sum|items|sol L N1 A2 N2|map L N1]
import os, sys, json, numpy as np
import sim21
from sim21 import run
LAY = json.loads(os.environ['T96']); NF = int(round(LAY['fuel']*60))
LST = int(os.environ.get('LST', 10)); Ls = np.arange(0, 300, LST)
N1s = np.arange(0, NF + 1, int(os.environ.get('NST', 3))); A2s = np.arange(int(os.environ.get('A0', 120)), int(os.environ.get('A1', 451)), int(os.environ.get('AST', 15)))
N2s = np.array([0, 4, 8, 12, 16, 20, 24, 30, 99])


def with_item(lay, k, it):
    pl = [dict(p) for p in lay['planets']]; pl[k]['item'] = it
    return dict(lay, planets=pl)


def tab(lay, Ls=Ls, ring=True, **kw):
    LL, N1, AA, NN = (v.ravel() for v in np.meshgrid(Ls, N1s, A2s, N2s, indexing='ij'))
    s0 = sim21.SGR_STEP
    if not ring: sim21.SGR_STEP = 1e-6
    try:
        res = []; got = []; used = []; ch = []
        for i in range(0, len(LL), 40000):
            sl = slice(i, i + 40000)
            o = run(lay, np.zeros(len(LL[sl]), int), N1[sl], L=0, A2=AA[sl], B2=AA[sl] + NN[sl], maxf=1000, shift=LL[sl], **kw)
            res.append(o['res']); got.append(o['got']); used.append(o['used']); ch.append(o['charge_f'])
    finally: sim21.SGR_STEP = s0
    sh = (len(Ls), len(N1s), len(A2s), len(N2s)); R = np.concatenate(res).reshape(sh)
    return R == 1, (R == 1) & np.concatenate(got).reshape(sh), R, np.concatenate(used).reshape(sh), np.concatenate(ch).reshape(sh)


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
        L, N1, A2, N2 = (int(v) for v in sys.argv[2:6])
        for nm, l0, kw in (('켬', LAY, {}), ('정거장 끔', LAY, dict(charger_on=False)), ('마그네타 무효', with_item(LAY, 0, 'ability_off'), {}), ('마그네타 제거', with_item(LAY, 0, 'gravity_off'), {})):
            o = run(l0, [0], [N1], L=0, A2=[A2], B2=[A2 + N2], maxf=2400, shift=[L], **kw)
            print(nm, 'res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'used', round(float(o['used'][0]), 3), 'star', bool(o['got'][0]), 'mgr_f', int(o['mgr_f'][0]), 'board', int(o['board_f'][0]), 'exit', int(o['exit_f'][0]), 'charge', int(o['charge_f'][0]), 'fin_f', int(o['fin_f'][0]), 'fin_age', int(o['fin_age'][0]))
        sys.exit()
    if arg == 'map':
        L, n1 = int(sys.argv[2]), int(sys.argv[3]); N1s = np.array([n1]); W, S, R, U, CH = tab(LAY, Ls=np.array([L]))
        print('A2/N2', list(N2s), 'charge_f', CH[0, 0, 0, 0])
        for a in range(len(A2s)): print(f'{A2s[a]:4d}', ''.join('S' if S[0, 0, a, j] else ('W' if W[0, 0, a, j] else '.:-x#=+*%&@!?$~'[min(int(R[0, 0, a, j]), 14)]) for j in range(len(N2s))))
        sys.exit()
    W, S, R, U, CH = tab(LAY); report('기본', W, S, Ls)
    inw = W.any((1, 2, 3))
    print('  N1별 WIN(창 안):', {int(n): int(W[inw][:, i].sum()) for i, n in enumerate(N1s)})
    print('  A2별 WIN(창 안):', {int(a): int(W[inw][:, :, i].sum()) for i, a in enumerate(A2s)})
    print('  N2별 WIN(창 안):', {int(a): int(W[inw][:, :, :, i].sum()) for i, a in enumerate(N2s)})
    print('  WIN 중 급유:', round(float((CH[W] >= 0).mean()), 3), ' 사용 70~95% WIN:', int(((U >= 0.7) & (U <= 0.95) & W).sum()))
    np.save('_tmp/t96x_W.npy', W); np.save('_tmp/t96x_R.npy', R)
    for nm, l0, kw in (('링 끔', LAY, dict(ring=False)), ('정거장 끔', LAY, dict(charger_on=False)), ('마그네타 무효', with_item(LAY, 0, 'ability_off'), {}), ('중력 끔', LAY, dict(grav=False))):
        Wx, Sx, *_ = tab(l0, Ls=Ls[::2], **kw); report(nm, Wx, Sx, Ls[::2])
    if arg == 'items':
        IT = [(f'{pn} {nm}', with_item(LAY, k, it), {}) for k, pn in [(0, '마그네타'), (1, 'P2')] for nm, it in
              (('강화', 'gravity_up'), ('약화', 'gravity_down'), ('제거', 'gravity_off'), ('역중력', 'gravity_invert'))]
        IT += [('연료 1.5배', LAY, dict(ship_items=('fuel_boost',))), ('보호막', LAY, dict(ship_items=('shield',)))]
        for nm, l0, kw in IT:
            Wi, Si, *_ = tab(l0, Ls=Ls[::2], **kw); report(nm, Wi, Si, Ls[::2])
