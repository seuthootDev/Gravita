# T114 Stage 64 후보 확인(sim28): 배치 json + Goal → L×A×N 표 요약(t113c 틀, 레이저 + 반사판 + 자기장 행성 + 행성 M).
#  사용: python t114c.py <후보 키>  env LST(5)·AST(2)
#  출력: 방치, L 원형 창(기본·레이저 무효·봉인 무효·띠 끔·중력 끔), A 띠, L마다 WIN A 범위·N 범위, 튕김·자기장 프레임.
import os, sys, numpy as np
import sim28 as S
from t111g import with_item, circ, bands
from t112g import at_L
PER = 240

CANDS = {
    'b': ({"fuel": 1.25, "ship": [361, 384], "v0": [78, -184], "planets": [{"cls": 1, "p": [533, 413]}, {"cls": 0, "p": [578, 175], "ab": "mag", "spin": 1}], "refl": [{"p": [677, 304], "ang": 1.015, "len": 180.0}], "turret": [{"p": [759, 405], "kind": "laser", "aim": -163.8, "reach": 399, "period": 240, "phase": 1.45}]}, (108, 324)),
    'b5': ({"fuel": 0.5, "ship": [361, 384], "v0": [78, -184], "planets": [{"cls": 1, "p": [533, 413]}, {"cls": 0, "p": [578, 175], "ab": "mag", "spin": 1}], "refl": [{"p": [677, 304], "ang": 1.015, "len": 180.0}], "turret": [{"p": [759, 405], "kind": "laser", "aim": -163.8, "reach": 399, "period": 240, "phase": 1.45}]}, (108, 324)),
}
LST = int(os.environ.get('LST', 5)); AST = int(os.environ.get('AST', 2)); AMAX = int(os.environ.get('AMAX', 150)); MAXF = int(os.environ.get('MAXF', 1200))


def table(lay, Ls, As, Ns, out=None, **kw):
    AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel(); W = []
    for L in Ls:
        o = S.run(at_L(lay, int(L)), AA, AA + NN, L=0, maxf=MAXF, shift=int(L), **kw)
        W.append((o['res'] == 1).reshape(len(As), len(Ns)))
        if out is not None: out.append(o)
    return np.array(W)


def lay_of(key):
    lay, G = CANDS[key]; return dict(lay, G=list(G), star=None)


def summary(lay):
    nf = int(round(lay['fuel']*60)); Ls = np.arange(0, PER, LST); As = np.arange(0, AMAX + 1, AST); Ns = np.arange(0, nf + 1)
    oo = []; W = table(lay, Ls, As, Ns, out=oo)
    print('WIN', int(W.sum()), 'idle WIN', int(W[:, :, 0].sum()), 'kkuk A0', int(W[:, 0, -1].sum()), 'tok', int(W[:, :, 1].sum()))
    o0 = S.run(lay, [0], [0], L=0, maxf=MAXF); print('방치 res', int(o0['res'][0]), 'fr', int(o0['fr'][0]))
    print('L 창', circ(W.any((1, 2)))*LST, '/ L WIN 칸', [int(x) for x in Ls[W.any((1, 2))]])
    bo = np.array([o['bounces'].reshape(len(As), len(Ns)) for o in oo]); mf = np.array([o['mag_f'].reshape(len(As), len(Ns)) for o in oo])
    print('WIN 튕김 최소', int(bo[W].min()), '자기장 프레임(WIN) 최소·최대', int(mf[W].min()), int(mf[W].max()))
    for nm, l2, kw in (('레이저 무효', with_item(lay, 'turret', 0, 'ability_off'), {}), ('자기장 무효', with_item(lay, 'planets', 1, 'ability_off'), {}),
                       ('자기장 행성 약화', with_item(lay, 'planets', 1, 'gravity_down'), {}), ('행성 M 약화', with_item(lay, 'planets', 0, 'gravity_down'), {}),
                       ('판 끔', lay, dict(refl_on=False)), ('중력 끔', lay, dict(grav=False))):
        W2 = table(l2, Ls, As, Ns, **kw); print(nm, 'L 창', circ(W2.any((1, 2)))*LST, 'WIN', int(W2.sum()), 'A 띠', bands(As[W2.any((0, 2))], AST))
    print('A 띠', bands(As[W.any((0, 2))], AST))
    for i, L in enumerate(Ls):
        if not W[i].any():
            r = [int(x) for x in np.unique(oo[i]['res'])]; print('L', int(L), 'no WIN, res', r); continue
        aw = As[W[i].any(1)]
        rows = [(int(As[j]), int(Ns[W[i, j]].min()), int(Ns[W[i, j]].max())) for j in range(len(As)) if W[i, j].any()]
        print('L', int(L), 'A', bands(aw, AST), 'N 앞·가운데·뒤', rows[0], rows[len(rows)//2], rows[-1], 'cnt', int(W[i].sum()))
    return W


if __name__ == '__main__':
    summary(lay_of(sys.argv[1]))
