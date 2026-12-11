# T112 Stage 62 후보 확인(sim28): 배치 json + Goal → L×A×N 표 요약.
#  사용: python t112c.py <후보 키>  (CANDS 안), env LST(5)·AST(2)·ROWS(1이면 L마다 A 띠)
#  출력: 방치, L 원형 창(기본·포대 무효·TGF 무효·중력 끔), A 띠, L마다 WIN A 범위(두 잠김 사이가 L 따라 옮겨 가는지), 탄·잠김 맞은 WIN 수.
import os, sys, numpy as np
import sim28 as S
from t111g import with_item, circ, bands
from t112g import at_L
PER = 240

CANDS = {
    'a': ({"fuel": 1.0, "ship": [642, 520], "v0": [105, -201], "planets": [{"cls": 1, "p": [522, 440]}, {"cls": 0, "p": [469, 169], "ab": "tgf", "phase": 2.75}], "turret": [{"p": [629, 207], "kind": "shell", "aim": 84.4, "reach": 438, "period": 240, "phase": 3.0667}]}, (228, 156)),
    'b': ({"fuel": 0.75, "ship": [383, 506], "v0": [108, 100], "planets": [{"cls": 1, "p": [483, 374]}, {"cls": 0, "p": [613, 265], "ab": "tgf", "phase": 1.5}], "turret": [{"p": [628, 554], "kind": "shell", "aim": 188.1, "reach": 313, "period": 240, "phase": 0.7667}]}, (300, 156)),
    'c': ({"fuel": 0.75, "ship": [268, 245], "v0": [43, -198], "planets": [{"cls": 1, "p": [428, 227]}, {"cls": 0, "p": [668, 253], "ab": "tgf", "phase": 2.0333}], "turret": [{"p": [691, 97], "kind": "shell", "aim": 175.4, "reach": 498, "period": 240, "phase": 1.6}]}, (684, 444)),
    'd': ({"fuel": 1.25, "ship": [367, 476], "v0": [208, 77], "planets": [{"cls": 1, "p": [385, 365]}, {"cls": 0, "p": [592, 341], "ab": "tgf", "phase": 2.8}], "turret": [{"p": [565, 262], "kind": "shell", "aim": 117.6, "reach": 391, "period": 240, "phase": 1.8667}]}, (468, 108)),
    'e': ({"fuel": 0.75, "ship": [201, 375], "v0": [84, -123], "planets": [{"cls": 1, "p": [351, 459]}, {"cls": 0, "p": [306, 204], "ab": "tgf", "phase": 0.3833}], "turret": [{"p": [575, 224], "kind": "shell", "aim": 164.4, "reach": 427, "period": 240, "phase": 3.45}]}, (876, 84)),
    'e2': ({"fuel": 0.75, "ship": [201, 375], "v0": [84, -123], "planets": [{"cls": 1, "p": [351, 459]}, {"cls": 0, "p": [306, 204], "ab": "tgf", "phase": 0.3833}], "turret": [{"p": [575, 224], "kind": "shell", "aim": 164.4, "reach": 427, "period": 240, "phase": 3.45}]}, (660, 204)),
    'g': ({"fuel": 1.25, "ship": [935, 378], "v0": [-35, 249], "planets": [{"cls": 1, "p": [797, 372]}, {"cls": 0, "p": [502, 554], "ab": "tgf", "phase": 3.8333}], "turret": [{"p": [468, 473], "kind": "shell", "aim": 1.8, "reach": 361, "period": 240, "phase": 1.9833}]}, (228, 444)),
    'h': ({"fuel": 1.0, "ship": [564, 419], "v0": [-24, -144], "planets": [{"cls": 1, "p": [755, 417]}, {"cls": 0, "p": [615, 162], "ab": "tgf", "phase": 0.7167}], "turret": [{"p": [429, 121], "kind": "shell", "aim": 54.9, "reach": 419, "period": 240, "phase": 1.0833}]}, (804, 84)),
    'i': ({"fuel": 0.75, "ship": [736, 294], "v0": [-78, -233], "planets": [{"cls": 1, "p": [629, 302]}, {"cls": 0, "p": [455, 204], "ab": "tgf", "phase": 0.4833}], "turret": [{"p": [408, 419], "kind": "shell", "aim": -48.1, "reach": 303, "period": 240, "phase": 1.3333}]}, (492, 540)),
    'j': ({"fuel": 0.75, "ship": [353, 212], "v0": [-10, 201], "planets": [{"cls": 1, "p": [466, 200]}, {"cls": 0, "p": [523, 366], "ab": "tgf", "phase": 3.2333}], "turret": [{"p": [583, 208], "kind": "shell", "aim": -214.1, "reach": 227, "period": 240, "phase": 1.8833}]}, (706, 250)),
    'k': ({"fuel": 0.75, "ship": [192, 318], "v0": [79, 146], "planets": [{"cls": 1, "p": [410, 266]}, {"cls": 0, "p": [196, 502], "ab": "tgf", "phase": 3.05}], "turret": [{"p": [461, 387], "kind": "shell", "aim": -176.8, "reach": 404, "period": 240, "phase": 2.55}]}, (342, 450)),
    'm1': ({"fuel": 1.0, "ship": [732, 439], "v0": [-218, 7], "planets": [{"cls": 1, "p": [704, 255]}, {"cls": 0, "p": [390, 285], "ab": "tgf", "phase": 3.9}], "turret": [{"p": [440, 204], "kind": "shell", "aim": 54.3, "reach": 352, "period": 240, "phase": 3.1333}]}, (156, 156)),
    'm2': ({"fuel": 1.0, "ship": [486, 190], "v0": [7, 228], "planets": [{"cls": 1, "p": [307, 182]}, {"cls": 0, "p": [341, 559], "ab": "tgf", "phase": 1.4833}], "turret": [{"p": [272, 414], "kind": "shell", "aim": -15.4, "reach": 294, "period": 240, "phase": 3.6667}]}, (228, 564)),
    'm3': ({"fuel": 1.0, "ship": [487, 72], "v0": [-134, 109], "planets": [{"cls": 1, "p": [543, 291]}, {"cls": 0, "p": [293, 269], "ab": "tgf", "phase": 1.5}], "turret": [{"p": [227, 101], "kind": "shell", "aim": -3.0, "reach": 394, "period": 240, "phase": 1.1833}]}, (300, 540)),
    'm5': ({"fuel": 1.0, "ship": [217, 369], "v0": [66, -161], "planets": [{"cls": 1, "p": [422, 403]}, {"cls": 0, "p": [488, 158], "ab": "tgf", "phase": 1.2167}], "turret": [{"p": [249, 164], "kind": "shell", "aim": 77.0, "reach": 378, "period": 240, "phase": 0.3333}]}, (828, 84)),
    'm7': ({"fuel": 1.0, "ship": [730, 491], "v0": [182, 4], "planets": [{"cls": 1, "p": [737, 302]}, {"cls": 0, "p": [1016, 392], "ab": "tgf", "phase": 0.8833}], "turret": [{"p": [1073, 160], "kind": "shell", "aim": 125.4, "reach": 370, "period": 240, "phase": 1.65}]}, (1044, 228)),
    'n4': ({"fuel": 0.75, "ship": [656, 475], "v0": [51, -139], "planets": [{"cls": 1, "p": [520, 368]}, {"cls": 0, "p": [588, 221], "ab": "tgf", "phase": 2.6167}], "turret": [{"p": [380, 159], "kind": "shell", "aim": 36.1, "reach": 391, "period": 240, "phase": 2.8}]}, (156, 444)),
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
    print('WIN', int(W.sum()), 'idle WIN', int(W[:, :, 0].sum()), 'kkuk A0', int(W[:, 0, -1].sum()))
    o0 = S.run(lay, [0], [0], L=0, maxf=MAXF); print('방치 res', int(o0['res'][0]), 'fr', int(o0['fr'][0]))
    print('L 창', circ(W.any((1, 2)))*LST, '/ L WIN 칸', [int(x) for x in Ls[W.any((1, 2))]])
    seal = np.array([(o['seal_n'] > 0).reshape(len(As), len(Ns)) for o in oo]); lk = np.array([(o['lock_f'] > 0).reshape(len(As), len(Ns)) for o in oo])
    print('WIN 중 탄 맞음', int((W & seal).sum()), '잠김 있음', int((W & lk).sum()))
    for nm, l2, kw in (('포대 무효', with_item(lay, 'turret', 0, 'ability_off'), {}), ('TGF 무효', with_item(lay, 'planets', 1, 'ability_off'), {}),
                       ('중력 끔', lay, dict(grav=False))):
        W2 = table(l2, Ls, As, Ns, **kw); print(nm, 'L 창', circ(W2.any((1, 2)))*LST, 'WIN', int(W2.sum()))
    print('A 띠', bands(As[W.any((0, 2))], AST))
    for i, L in enumerate(Ls):
        if not W[i].any(): continue
        aw = As[W[i].any(1)]
        rows = [(int(As[j]), int(Ns[W[i, j]].min()), int(Ns[W[i, j]].max())) for j in range(len(As)) if W[i, j].any()]
        print('L', int(L), 'A', bands(aw, AST), 'N(min,max) 앞·가운데·뒤', rows[0][1:], rows[len(rows)//2][1:], rows[-1][1:], 'cnt', int(W[i].sum()))
    return W


if __name__ == '__main__':
    summary(lay_of(sys.argv[1]))
