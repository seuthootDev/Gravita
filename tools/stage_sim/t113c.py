# T113 Stage 63 후보 확인(sim28): 배치 json + Goal → L×A×N 표 요약(t112c 틀, 포대 둘 + 바람 띠).
#  사용: python t113c.py <후보 키>  env LST(5)·AST(2)
#  출력: 방치, L 원형 창(기본·레이저 무효·봉인 무효·띠 끔·중력 끔), A 띠, L마다 WIN A 범위·N 범위, WIN 중 탄 맞음·잠김 있음·띠 안 프레임.
import os, sys, numpy as np
import sim28 as S
from t111g import with_item, circ, bands
from t112g import at_L
PER = 240

CANDS = {
    'a': ({"fuel": 1.0, "ship": [706, 259], "v0": [-6, -164], "planets": [{"cls": 1, "p": [535, 263]}], "wind": [{"p": [362, 139], "size": [267, 107], "ang": 165}], "turret": [{"p": [351, 413], "kind": "laser", "aim": 279.8, "reach": 489, "period": 240, "phase": 3.7167}, {"p": [589, 98], "kind": "shell", "aim": 48.4, "reach": 406, "period": 240, "phase": 2.2833}]}, (108, 324)),
    'a4': ({"fuel": 1.0, "ship": [706, 259], "v0": [-6, -164], "planets": [{"cls": 1, "p": [535, 263]}], "wind": [{"p": [368, 159], "size": [275, 126], "ang": 162}], "turret": [{"p": [351, 413], "kind": "laser", "aim": 279.8, "reach": 489, "period": 240, "phase": 3.7167}, {"p": [589, 98], "kind": "shell", "aim": 48.4, "reach": 406, "period": 240, "phase": 2.2833}]}, (132, 348)),
    'a2': ({"fuel": 1.0, "ship": [706, 259], "v0": [-6, -164], "planets": [{"cls": 1, "p": [535, 263]}], "wind": [{"p": [377, 136], "size": [258, 123], "ang": 175}], "turret": [{"p": [351, 413], "kind": "laser", "aim": 279.8, "reach": 489, "period": 240, "phase": 3.7167}, {"p": [589, 98], "kind": "shell", "aim": 48.4, "reach": 406, "period": 240, "phase": 2.5}]}, (156, 276)),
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
    seal = np.array([(o['seal_n'] > 0).reshape(len(As), len(Ns)) for o in oo]); wf = np.array([o['wind_f'].reshape(len(As), len(Ns)) for o in oo])
    print('WIN 중 탄 맞음', int((W & seal).sum()), '띠 프레임(WIN) 최소·최대', int(wf[W].min()), int(wf[W].max()))
    for nm, l2, kw in (('레이저 무효', with_item(lay, 'turret', 0, 'ability_off'), {}), ('봉인 무효', with_item(lay, 'turret', 1, 'ability_off'), {}),
                       ('띠 끔', lay, dict(wind_on=False)), ('중력 끔', lay, dict(grav=False))):
        W2 = table(l2, Ls, As, Ns, **kw); print(nm, 'L 창', circ(W2.any((1, 2)))*LST, 'WIN', int(W2.sum()), 'A 띠', bands(As[W2.any((0, 2))], AST))
    print('A 띠', bands(As[W.any((0, 2))], AST))
    for i, L in enumerate(Ls):
        if not W[i].any():
            r = [int(x) for x in np.unique(oo[i]['res'])]; print('L', int(L), 'no WIN, res', r); continue
        aw = As[W[i].any(1)]
        rows = [(int(As[j]), int(Ns[W[i, j]].min()), int(Ns[W[i, j]].max())) for j in range(len(As)) if W[i, j].any()]
        print('L', int(L), 'A', bands(aw, AST), 'N 앞·가운데·뒤', rows[0], rows[len(rows)//2], rows[-1], 'cnt', int(W[i].sum()), 'seal', int((W[i] & seal[i]).sum()))
    return W


if __name__ == '__main__':
    summary(lay_of(sys.argv[1]))
