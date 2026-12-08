# T62 후보 배치의 아이템 지름길 비교. 같은 격자(t62s.grid)에서 아이템마다 WIN 수, B1별 A2 연속 폭, 꾹 WIN 수.
# python t62i.py <jsonl> <줄번호> <Gx> <Gy>
import sys, json, numpy as np
import t62s
from t62s import grid, arrival, NA, CX, CY


def stats(W, B1, A2, Ln):
    a2s = {}
    for b in np.unique(B1[W]):
        a = np.unique(A2[W & (B1 == b)]); best = cur = 1
        for i in range(1, len(a)):
            cur = cur + 1 if a[i] - a[i - 1] == NA else 1; best = max(best, cur)
        a2s[int(b)] = best * NA
    return dict(nwin=int(W.sum()), a2run=a2s, hold=int((W & (Ln == 999)).sum()),
                lens=sorted(set(int(x) for x in Ln[W])))


if __name__ == '__main__':
    L = [json.loads(l) for l in open(sys.argv[1])]; lay = L[int(sys.argv[2])]['lay']
    c = int(np.nonzero((CX == int(sys.argv[3])) & (CY == int(sys.argv[4])))[0][0])
    F = int(round(lay['fuel'] * 60)); B1, A2, Ln = grid(F)
    sun = lay['sun'][0]; pl = lay['planets'][0]
    V = [('none', lay, ())]
    for it in ('gravity_down', 'gravity_off', 'gravity_invert', 'gravity_up'):
        V.append(('sun ' + it, dict(lay, sun=[dict(sun, item=it)]), ()))
        V.append(('sprite ' + it, dict(lay, planets=[dict(pl, item=it)]), ()))
    V.append(('sprite ability_off', dict(lay, planets=[dict(pl, item='ability_off')]), ()))
    V.append(('fuel_boost', lay, ('fuel_boost',)))
    V.append(('shield', lay, ('shield',)))
    for name, l2, si in V:
        arr, o = arrival(l2, B1, A2, Ln, ship_items=si)
        W = arr[c] < 10 ** 9
        print(name, stats(W, B1, A2, Ln), flush=True)
