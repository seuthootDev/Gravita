# T116e 포대 하나 손보기: python t116et.py <turret idx> phase|aim <from> <to> <step>   (env KEY, LST 10, AST 2)
#  값마다 WIN(두 번 밀기, 탱크 넘김)·L 창·한 번 밀기 WIN·그 포대 무효 대비 배수
import os, sys, numpy as np
os.environ.setdefault('LST', '10')
import t116ec as E
from t111g import circ


def win(lay):
    Ls = np.arange(0, 300, E.LST); As = np.arange(0, E.AMAX + 1, E.AST)
    W1, W2 = E.table(lay, Ls, As)
    inn = (np.arange(1, E.nf + 1)[None, None, :, None] + np.arange(1, E.N2MAX + 1)[None, None, None, :]) <= E.nf
    Wv = W2 & ~inn
    return int(Wv.sum()), circ(Wv.any((1, 2, 3)))*E.LST, int(W1.sum() + (W2 & inn).sum())


if __name__ == '__main__':
    k = int(sys.argv[1]); what = sys.argv[2]; a, b, st = (float(x) for x in sys.argv[3:6])
    base = E.LAY; kind = base['turret'][k]['kind']
    off = dict(base, turret=[dict(t, item='ability_off') if i == k else t for i, t in enumerate(base['turret'])])
    w0, l0, _ = win(off); print('무효', w0, 'L창', l0, flush=True)
    for v in np.arange(a, b + 1e-9, st):
        tu = [dict(t) for t in base['turret']]
        if what == 'phase': tu[k]['phase'] = round(float(v)/60, 4)
        else: tu[k]['aim'] = round(float(v), 1)
        w, l, w1 = win(dict(base, turret=tu)); print(what, round(float(v), 1), 'WIN', w, 'L창', l, '한번/탱크안', w1, 'x', round(w/max(w0, 1), 2), flush=True)
