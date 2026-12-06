# T39 (가) 같은 L 기준 측정: 1프레임 격자로 좋은 출발 L, 달 A/B 끔 같은 L 실패, 창(최장 연속)을 잰다.
# python t39g.py L0 L1 [shift]   (후보 C, Goal 고정)
import sys, json, numpy as np
from sim9m import run
from t39 import table, good
C = {"ship": [80, 299], "v0": [69, -5], "fuel": 1.7,
     "planets": [{"p": [386, 444], "cls": 1}, {"p": [749, 339], "cls": 0}],
     "moons": [{"c": 0, "cls": 1, "R": 185, "w": 0.286, "ph": 1.9923}, {"c": 1, "cls": 2, "R": 140, "w": 0.252, "ph": 5.7367}],
     "G": [800, 520]}


def shifted(lay, shift):
    lay = json.loads(json.dumps(lay))
    for m in lay['moons']: m['ph'] = round((m['ph'] + m['w']*shift/60) % (2*np.pi), 4)
    return lay


def measure(lay, L0, L1, ns=1, star=False):
    Ls, lens, W, r = table(lay, L0, L1, 1, ns, star=star, maxf=L1+900)
    gl, best, bs = good(Ls, lens, W, ns)
    off = []
    for k in range(2):
        mo = [i != k for i in range(2)]
        _, _, Wk, _ = table(lay, L0, L1, 1, ns, moon_on=mo, maxf=L1+900); off.append(Wk.any(1))
    ok = gl & ~off[0] & ~off[1]
    best2 = cur = 0; s0 = None; bs2 = None
    for i, v in enumerate(ok):
        if v:
            if cur == 0: s0 = Ls[i]
            cur += 1
            if cur > best2: best2 = cur; bs2 = (int(s0), int(Ls[i]))
        else: cur = 0
    return dict(Ls=Ls, lens=lens, W=W, r=r, gl=gl, off=off, ok=ok, win_plain=(best, bs), win=(best2, bs2))

if __name__ == '__main__':
    import time; t = time.time()
    L0, L1 = int(sys.argv[1]), int(sys.argv[2]); sh = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    lay = shifted(C, sh); m = measure(lay, L0, L1)
    print(json.dumps(lay)); print('plain', m['win_plain'], 'same-L', m['win'], 'holdwin', int(m['W'][:, -1].sum()))
    winL = m['Ls'][m['W'].any(1)]; print('winL ranges', winL.min() if len(winL) else None, winL.max() if len(winL) else None, len(winL))
    print('offA wins at', int(m['off'][0].sum()), 'offB wins at', int(m['off'][1].sum()), 'sec', round(time.time()-t, 1))
