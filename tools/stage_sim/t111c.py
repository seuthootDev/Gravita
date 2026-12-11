# T111 Stage 61 후보 확인(sim28): 배치 json + Goal → L×A×N 표 요약.
#  사용: python t111c.py <후보 번호>  (CANDS 안), env LST(5)·AST(2)
#  출력: 방치 결과, L 원형 창(기본·포대 무효·마그네타 무효·SGR 끔), A 띠, A별 N 폭, 지점 해법 연료%.
import os, sys, json, numpy as np
import sim28 as S
from t111g import at_L, with_item, circ, bands, PER

CANDS = {
    'a': ({"fuel": 0.75, "ship": [402, 181], "v0": [120, -107], "planets": [{"cls": 1, "p": [581, 293]}, {"cls": 0, "p": [785, 343], "ab": "magnetar", "spin": 1, "phase": 0.05}], "turret": [{"p": [505, 362], "kind": "laser", "aim": 49.2, "reach": 386, "period": 300, "phase": 3.6167}]}, (324, 492)),
    'a5': ({**{"fuel": 0.5, "ship": [402, 181], "v0": [120, -107], "planets": [{"cls": 1, "p": [581, 293]}, {"cls": 0, "p": [785, 343], "ab": "magnetar", "spin": 1, "phase": 0.05}], "turret": [{"p": [505, 362], "kind": "laser", "aim": 49.2, "reach": 386, "period": 300, "phase": 3.6167}]}}, (324, 492)),
    'b': ({"fuel": 0.5, "ship": [277, 263], "v0": [-28, 165], "planets": [{"cls": 1, "p": [462, 276]}, {"cls": 0, "p": [351, 519], "ab": "magnetar", "spin": -1, "phase": 1.8833}], "turret": [{"p": [365, 323], "kind": "laser", "aim": 50.6, "reach": 358, "period": 300, "phase": 0.95}]}, (732, 180)),
    'c': ({"fuel": 0.5, "ship": [689, 512], "v0": [-223, -172], "planets": [{"cls": 1, "p": [751, 418]}, {"cls": 0, "p": [909, 165], "ab": "magnetar", "spin": 1, "phase": 4.4833}], "turret": [{"p": [849, 437], "kind": "laser", "aim": -23.6, "reach": 307, "period": 300, "phase": 1.8667}]}, (972, 540)),
}
LST = int(os.environ.get('LST', 5)); AST = int(os.environ.get('AST', 2)); AMAX = int(os.environ.get('AMAX', 200)); MAXF = int(os.environ.get('MAXF', 1200))


def table(lay, Ls, As, Ns, **kw):
    AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel(); W = []
    for L in Ls:
        o = S.run(at_L(lay, int(L)), AA, AA + NN, L=0, maxf=MAXF, shift=int(L), **kw)
        W.append((o['res'] == 1).reshape(len(As), len(Ns)))
    return np.array(W)


def lay_of(key):
    lay, G = CANDS[key]; return dict(lay, G=list(G), star=None)


def summary(lay):
    nf = int(round(lay['fuel']*60)); Ls = np.arange(0, PER, LST); As = np.arange(0, AMAX + 1, AST); Ns = np.arange(0, nf + 1)
    W = table(lay, Ls, As, Ns)
    print('WIN', int(W.sum()), 'idle WIN', int(W[:, :, 0].sum()), 'kkuk A0', int(W[:, 0, -1].sum()))
    print('L 창', circ(W.any((1, 2)))*LST, '/ L WIN 칸', [int(x) for x in Ls[W.any((1, 2))]])
    for nm, l2, kw in (('포대 무효', with_item(lay, 'turret', 0, 'ability_off'), {}), ('마그네타 무효', with_item(lay, 'planets', 1, 'ability_off'), {}),
                       ('중력 끔', lay, dict(grav=False))):
        W2 = table(l2, Ls, As, Ns, **kw); print(nm, 'L 창', circ(W2.any((1, 2)))*LST, 'WIN', int(W2.sum()))
    s0 = S.SGR_STEP; S.SGR_STEP = 1e-6
    try: W3 = table(lay, Ls, As, Ns)
    finally: S.SGR_STEP = s0
    print('SGR 끔 L 창', circ(W3.any((1, 2)))*LST, 'WIN', int(W3.sum()))
    print('A 띠', bands(As[W.any((0, 2))], AST))
    for i, L in enumerate(Ls):
        if not W[i].any() or not os.environ.get('ROWS'): continue
        rows = [(int(As[j]), int(Ns[W[i, j]].min()), int(Ns[W[i, j]].max()), int(W[i, j].sum())) for j in range(len(As)) if W[i, j].any()]
        print('L', int(L), 'A,Nmin,Nmax,cnt', rows[:12], '...' if len(rows) > 12 else '')
    return W


if __name__ == '__main__':
    summary(lay_of(sys.argv[1]))
