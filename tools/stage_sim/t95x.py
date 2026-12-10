# T95 Stage 54 정밀 표(sim21 shift로 L을 한 run에). 행성 0 = 마그네타, 1 = 폭풍 곁 Plain. env T95 = 배치 json(G·star 포함).
#  사용: python t95x.py [sum|sol L A N|items|map L]
#   sum: 출발 창(원형, L마다 WIN 하나라도), 링 끔·폭풍 늘 초록·폭풍 무효·중력 끔 대조, 판단 ② 비율(창 안 WIN/(A,N≥1)), 별.
import os, sys, json, numpy as np
import sim21
from sim21 import run
LAY = json.loads(os.environ['T95']); NF = int(round(LAY['fuel']*60))
LST = int(os.environ.get('LST', 3)); AST = int(os.environ.get('AST', 3)); AMAX = int(os.environ.get('AMAX', 120))
Ls = np.arange(0, 300, LST); As = np.arange(0, AMAX + 1, AST); Ns = np.arange(0, NF + 1)


def with_item(lay, k, it):
    pl = [dict(p) for p in lay['planets']]; pl[k]['item'] = it
    return dict(lay, planets=pl)


def tab(lay, Ls=Ls, ring=True, **kw):
    LL, AA, NN = (v.ravel() for v in np.meshgrid(Ls, As, Ns, indexing='ij'))
    s0 = sim21.SGR_STEP
    if not ring: sim21.SGR_STEP = 1e-6
    try:
        res = []; got = []; fr = []; used = []
        for i in range(0, len(LL), 40000):
            o = run(lay, AA[i:i+40000], AA[i:i+40000] + NN[i:i+40000], L=0, maxf=900, shift=LL[i:i+40000], **kw)
            res.append(o['res']); got.append(o['got']); fr.append(o['fr']); used.append(o['used'])
    finally: sim21.SGR_STEP = s0
    sh = (len(Ls), len(As), len(Ns))
    R = np.concatenate(res).reshape(sh); return R == 1, (R == 1) & np.concatenate(got).reshape(sh), R, np.concatenate(fr).reshape(sh), np.concatenate(used).reshape(sh)


def circ(ok, Ls):
    ok = list(ok); n = len(ok)
    if all(ok): return n, (Ls[0], Ls[-1])
    b = r = 0; bs = None
    for i in range(2*n):
        r = r + 1 if ok[i % n] else 0
        if r > b and r <= n: b = r; bs = (Ls[(i - r + 1) % n], Ls[i % n])
    return b, bs


def report(nm, W, S, Ls):
    st = Ls[1] - Ls[0]
    g, gs = circ(W.any((1, 2)), Ls); sg, ss = circ(S.any((1, 2)), Ls)
    inw = W.any((1, 2)); ratio = W[inw][:, :, 1:].mean() if inw.any() else 0
    print(f'{nm}: WIN {int(W.sum())} 창 {g*st} {gs} | 별 창 {sg*st} {ss} 별/WIN {S.sum()/max(1, W.sum()):.3f} | 창 안 WIN 비율 {ratio:.2f} | 방치 WIN {int(W[:, :, 0].sum())} | 꾹(A0) WIN L {int(W[:, 0, -1].sum())}')


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'sum'
    if arg == 'sol':
        L, A, N = (int(v) for v in sys.argv[2:5])
        for nm, l0, kw in (('켬', LAY, {}), ('폭풍 무효', dict(LAY, geo=[dict(LAY['geo'][0], item='ability_off')]), {}), ('마그네타 무효', with_item(LAY, 0, 'ability_off'), {}), ('중력 끔', LAY, dict(grav=False))):
            o = run(l0, [A], [A + N], L=0, maxf=2400, shift=[L], **kw)
            print(nm, 'res', int(o['res'][0]), 'fr(+L)', int(o['fr'][0]) + L, 'used', round(float(o['used'][0]), 3), 'star', bool(o['got'][0]), 'mgr_f', int(o['mgr_f'][0]), 'geo_f', int(o['geo_f'][0]))
        sys.exit()
    if arg == 'map':
        i = int(sys.argv[2]); W, S, R, *_ = tab(LAY, Ls=np.array([i]))
        print('A N', ''.join(str(n % 10) for n in Ns))
        for a in range(len(As)): print(f'{As[a]:4d}', ''.join('S' if S[0, a, j] else ('W' if W[0, a, j] else '.:-x#=+*%&@!?$~'[min(int(R[0, a, j]), 14)]) for j in range(len(Ns))))
        sys.exit()
    W, S, R, FR, U = tab(LAY); report('기본', W, S, Ls)
    np.save('_tmp/t95x_W.npy', W); np.save('_tmp/t95x_S.npy', S); np.save('_tmp/t95x_R.npy', R); np.save('_tmp/t95x_U.npy', U)
    for L in Ls[::10]:
        r = np.bincount(R[Ls == L].ravel(), minlength=15); print(f'  L {L}: WIN {int(W[Ls == L].sum())} 결과 수', {k: int(v) for k, v in enumerate(r) if v})
    g = LAY['geo'][0]
    for nm, l0, kw in (('링 끔', LAY, dict(ring=False)), ('폭풍 늘 초록', dict(LAY, geo=[dict(g, flip=100.0, phase=0.0)]), {}), ('폭풍 늘 보라', dict(LAY, geo=[dict(g, flip=100.0, phase=100.0)]), {}),
                       ('폭풍 무효', dict(LAY, geo=[dict(g, item='ability_off')]), {}), ('마그네타 무효', with_item(LAY, 0, 'ability_off'), {}), ('중력 끔', LAY, dict(grav=False))):
        Wx, Sx, *_ = tab(l0, Ls=Ls[::2], **kw); report(nm, Wx, Sx, Ls[::2])
    if arg == 'items':
        IT = [(f'{pn} {nm}', with_item(LAY, k, it), {}) for k, pn in [(0, '마그네타')] + [(j, f'행성{j}') for j in range(1, len(LAY['planets']))] for nm, it in
              (('강화', 'gravity_up'), ('약화', 'gravity_down'), ('제거', 'gravity_off'), ('역중력', 'gravity_invert'))]
        IT += [('폭풍 무효(아이템)', dict(LAY, geo=[dict(g, item='ability_off')]), {}), ('연료 1.5배', LAY, dict(ship_items=('fuel_boost',))), ('보호막', LAY, dict(ship_items=('shield',)))]
        for nm, l0, kw in IT:
            Wi, Si, *_ = tab(l0, Ls=Ls[::2], **kw); report(nm, Wi, Si, Ls[::2])
