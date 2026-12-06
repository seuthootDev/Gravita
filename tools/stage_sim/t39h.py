# T39 후보 D(t39s3 seed301 #2) 1프레임 격자 측정. python t39h.py L0 L1 shift
import sys, json, numpy as np
from t39g import shifted, measure
D = {"ship": [80, 299], "v0": [78, -12], "fuel": 1.1, "planets": [{"p": [386, 444], "cls": 1}, {"p": [749, 339], "cls": 0}],
     "moons": [{"c": 0, "cls": 1, "R": 173, "w": -0.255, "ph": 1.0611}, {"c": 1, "cls": 2, "R": 155, "w": 0.284, "ph": 0.815}], "G": [720, 440]}
def segs(Ls, v):
    out = []; s = None
    for L, x in zip(Ls, v):
        if x and s is None: s = L
        if not x and s is not None: out.append((int(s), int(p))); s = None
        p = L
    if s is not None: out.append((int(s), int(p)))
    return out
if __name__ == '__main__':
    L0, L1, sh = map(int, sys.argv[1:4]); lay = shifted(D, sh); m = measure(lay, L0, L1); Ls = m['Ls']; W = m['W']; lens = m['lens']
    print(json.dumps(lay)); print('same-L', m['win'], 'plain', m['win_plain'])
    print('anyWIN', segs(Ls, W.any(1))); print('good', segs(Ls, m['gl'])); print('hold', segs(Ls, W[:, -1]))
    print('offA', segs(Ls, m['off'][0])); print('offB', segs(Ls, m['off'][1])); print('ok', segs(Ls, m['ok']))
    for L in range(L0, L1, 10):
        i = L-L0; wl = [lens[j] for j in range(len(lens)-1) if W[i, j]]
        if wl: print(L, 'lens', min(wl), max(wl), len(wl), 'hold', bool(W[i, -1]), 'ok', bool(m['ok'][i]))
