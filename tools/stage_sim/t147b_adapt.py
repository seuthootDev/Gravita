# T147b adapt 띠(Robust.gd 식 근사): L·A1·N1을 d만큼 흔들 때 다음 타이밍(L→A1, A1·N1→gap)을 ±8 안에서 다시 맞춰 이기면 통과.
# python t147b_adapt.py <lay.json> c(L,A1,N1,gap,N2) [x,y 별]
import sys, json, numpy as np, t147b_opt as O
l = json.load(open(sys.argv[1])); O.lane(l); c = [int(x) for x in sys.argv[2].split(',')]
star = len(sys.argv) > 3
if star: l['star'] = tuple(map(float, sys.argv[3].split(',')))
def band(k):
    nxt = 1 if k == 0 else 3; P = []
    for d in range(-8, 9):
        for e in range(-8, 9):
            v = list(c); v[k] += d; v[nxt] += e
            if k == 2: v[3] -= 0  # 길이 늘림 = 끝·뒤 밀기 이동(상대 gap 그대로)
            P.append(v)
    q = O.run1(l, P); w = (q['res'] == 1) & (q['geo_f'] > 0)
    if star: w &= q['got'] > 0
    P = np.array(P); ok = np.array([w[i*17:(i+1)*17].any() for i in range(17)])
    if k == 1: ok &= np.array([c[1] + d >= 1 for d in range(-8, 9)])
    if not ok[8]: return 0
    a = b = 8
    while a > 0 and ok[a - 1]: a -= 1
    while b < 16 and ok[b + 1]: b += 1
    return b - a + 1
print('adapt L/A1/N1', [band(k) for k in range(3)], 'fixed', O.bands(l, c) if not star else '-')
