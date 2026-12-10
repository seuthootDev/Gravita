# T94 Stage 53 정밀 표(t93x 복사, 행성 0 = 마그네타, 1 = 자기장 행성. 끔 = 마그네타 능력 무효(지름길)·자기장 행성 무효·중력 끔, env T94).
# (원본) T92 Stage 51 정밀 표(sim20, 1프레임 L, A = 출발 뒤 밀기 시작, N = 길이). 행성 0 = 마그네타, 1 = 블루. env T92 = 배치 json(G·star).
#  사용: python t92x.py [sum|sol L A N|items]
#   sum: 좋은 L(어떤 A에서 WIN N 연속 ≥ 30 또는 꾹) 원형 창, A 창(L마다), 바로 밀기(A ≤ 20) WIN 수, 별, 끔·방치.
import os, sys, json, numpy as np
from sim20 import run
from t92g import with_phase, with_item
LAY = json.loads(os.environ['T94']); NF = int(round(LAY['fuel']*60))
AST = int(os.environ.get('AST', 2)); As = np.arange(0, 161, AST); Ns = np.arange(0, NF + 1)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()


def tab(lay, Ls, **kw):
    kw = dict(kw)
    W = np.zeros((len(Ls), len(As), len(Ns)), bool); S = W.copy(); R = np.zeros(W.shape, int); FR = R.copy(); U = np.zeros(W.shape)
    for i, L in enumerate(Ls):
        o = run(with_phase(lay, L), AA, AA + NN, L=0, maxf=900, **kw)
        W[i] = (o['res'] == 1).reshape(len(As), len(Ns)); S[i] = (W[i].ravel() & o['got']).reshape(W[i].shape)
        R[i] = o['res'].reshape(W[i].shape); FR[i] = o['fr'].reshape(W[i].shape); U[i] = o['used'].reshape(W[i].shape)
    return W, S, R, FR, U


def maxrun(v):
    r = m = 0
    for x in v: r = r + 1 if x else 0; m = max(m, r)
    return m


def circ(ok, Ls):
    ok = list(ok); n = len(ok)
    if all(ok): return n, (Ls[0], Ls[-1])
    b = r = 0; bs = None
    for i in range(2*n):
        r = r + 1 if ok[i % n] else 0
        if r > b and r <= n: b = r; bs = (Ls[(i - r + 1) % n], Ls[i % n])
    return b, bs


def report(nm, W, S, Ls, step):
    goodLA = np.array([[maxrun(W[i, a]) >= 30 or W[i, a, -1] for a in range(len(As))] for i in range(len(Ls))])
    g, gs = circ(goodLA.any(1), Ls)
    sLA = np.array([[maxrun(S[i, a]) >= 3 for a in range(len(As))] for i in range(len(Ls))])
    sg, ss = circ(sLA.any(1), Ls)
    early = int(W[:, As <= 20, 1:].sum())
    print(f'{nm}: WIN {int(W.sum())} L 창 {g*step} {gs} | 별 L 창 {sg*step} {ss} 별/WIN {S.sum()/max(1, W.sum()):.3f} | 이른 밀기(A≤20) WIN {early} | 방치 WIN {int(W[:, :, 0].sum())}')
    return goodLA, sLA


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else 'sum'
    if arg == 'sol':
        L, A, N = (int(v) for v in sys.argv[2:5])
        for nm, l0, kw in (('켬', LAY, {}), ('마그네타 무효', with_item(LAY, 0, 'ability_off'), {}), ('자기장 행성 무효', with_item(LAY, 1, 'ability_off'), {}), ('중력 끔', LAY, dict(grav=False))):
            o = run(with_phase(l0, L), [A], [A + N], L=0, maxf=2400, **kw)
            print(nm, 'res', int(o['res'][0]), 'fr(+L)', int(o['fr'][0]) + L, 'used', round(float(o['used'][0]), 3), 'star', bool(o['got'][0]), 'mgr_f', int(o['mgr_f'][0]), 'mag_f', int(o['mag_f'][0]))
        sys.exit()
    LST = int(os.environ.get('LST', 3)); Ls = np.arange(0, 300, LST)
    W, S, R, FR, U = tab(LAY, Ls)
    gLA, sLA = report('기본', W, S, Ls, LST)
    for i in range(0, len(Ls), max(1, 30//LST)):
        a = np.where(gLA[i])[0]; aw = np.where(W[i].any(1))[0]
        if len(aw): print(f'  L {Ls[i]}: 좋은 A {list(As[a[[0,-1]]]) if len(a) else "-"} ({len(a)}), WIN A {As[aw[0]]}~{As[aw[-1]]}, 예 A={As[aw[len(aw)//2]]}: N', np.where(W[i, aw[len(aw)//2]])[0][[0, -1]], '꾹', bool(W[i, aw[len(aw)//2], -1]))
        else: print(f'  L {Ls[i]}: WIN 없음, 방치 결과', int(R[i, 0, 0]))
    np.save('_tmp/t94x_W.npy', W); np.save('_tmp/t94x_S.npy', S); np.save('_tmp/t94x_U.npy', U); np.save('_tmp/t94x_FR.npy', FR)
    for nm, l0, kw in (('마그네타 무효', with_item(LAY, 0, 'ability_off'), {}), ('자기장 행성 무효', with_item(LAY, 1, 'ability_off'), {}), ('중력 끔', LAY, dict(grav=False))):
        Wx, Sx, *_ = tab(l0, Ls[::4], **kw); report(nm, Wx, Sx, Ls[::4], LST*4)
    if arg == 'items':
        IT = [(f'{pn} {nm}', with_item(LAY, k, it), {}) for k, pn in ((0, '마그네타'), (1, '자기장 행성')) for nm, it in
              (('강화', 'gravity_up'), ('약화', 'gravity_down'), ('제거', 'gravity_off'), ('역중력', 'gravity_invert'))]
        IT += [('연료 1.5배', LAY, dict(ship_items=('fuel_boost',))), ('보호막', LAY, dict(ship_items=('shield',)))]
        for nm, l0, kw in IT:
            Wi, Si, *_ = tab(l0, Ls[::2], **kw); report(nm, Wi, Si, Ls[::2], LST*2)
if os.environ.get('MAP'):
    W = np.load('_tmp/t94x_W.npy'); S = np.load('_tmp/t94x_S.npy'); i = int(os.environ['MAP'])
    for a in range(0, len(As), 2): print(f'{As[a]:4d}', ''.join('S' if S[i, a, j] else ('W' if W[i, a, j] else '.') for j in range(len(Ns))))
