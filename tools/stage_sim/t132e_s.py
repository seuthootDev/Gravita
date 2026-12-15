# T132e 퍼즐 격자: 진입 원(FINP)을 Goal로 두고 L × A1 × N1 × A2 × N2. env P(JSON) = 배치 덮어쓰기.
import os, sys, json, time, itertools, numpy as np
import sim33 as S, t132e_lay as T
P = json.loads(os.environ.get('P', '{}'))
def play(**kw):
    p = dict(T.P, **P); l = T.lay(P, fin=False, finale=False, G=p['FINP'], GR=float(kw.pop('GR', 44.0)), **kw); return l
def grid(Ls, A1s, N1s, A2s, N2s, lay=None, two=True):
    lay = lay or play(); rows = []
    for L in Ls:
        A = []; B = []; A2 = []; B2 = []
        for a1, n1, a2, n2 in itertools.product(A1s, N1s, A2s if two else [0], N2s if two else [0]):
            if two and a2 < n1: continue
            A.append(L + a1); B.append(L + a1 + n1)
            A2.append(L + a1 + a2 if two else -1); B2.append(L + a1 + a2 + n2 if two else -1)
        r = S.run(lay, A, B, L=L, A2=A2, B2=B2, maxf=L + 1500)
        rows.append((L, np.array(A) - L, np.array(B) - np.array(A), np.array(A2) - np.array(A), np.array(B2) - np.array(A2), r))
    return rows
if __name__ == '__main__':
    t = time.time(); cmd = sys.argv[1]
    if cmd == 'g':
        Ls = range(0, 300, 20)
        rows = grid(Ls, range(80, 260, 10), range(6, 50, 4), range(20, 400, 15), range(6, 50, 4))
        tot = 0
        for L, a1, n1, a2, n2, r in rows:
            w = r['res'] == 1; tot += w.sum()
            codes = np.bincount(r['res'], minlength=16)
            print(L, 'WIN', w.sum(), '/', len(w), 'charged', (r['charge_f'] >= 0).sum(), 'codes', {i: c for i, c in enumerate(codes) if c})
            if w.any():
                k = np.where(w)[0]; print('   a1', np.unique(a1[k])[:20], 'n1', np.unique(n1[k]), 'a2', np.unique(a2[k])[:20], 'heat', r['peak_heat'][k].max().round(2), 'fuel', r['fuel'][k].min().round(2), r['fuel'][k].max().round(2))
        print('tot', tot, time.time() - t)
