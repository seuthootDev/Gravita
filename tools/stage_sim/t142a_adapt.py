# T142a adapt 띠(Robust.gd 식): 조작 k를 d만큼 바꾼 뒤 다음 타이밍 조작(L·A1 → G가 아니라 다음 Ai: L→A1(출발 밀기 아니면), A1→G, N1→G, G→없음, N2→없음)을 ±8 안에서 다시 맞춰 WIN이면 통과.
# PER=240 python t142a_adapt.py <json> L A1 N1 G N2 [star x,y]
import sys, json, numpy as np, sim36, t142a_g as S
l = json.load(open(sys.argv[1])); c0 = np.array(list(map(int, sys.argv[2:7])))
STAR = len(sys.argv) > 7
if STAR: l['star'] = tuple(map(float, sys.argv[7].split(',')))
def ok(c):
    L, A1, N1, G, N2 = map(int, c); a = L + A1; b = a + N1; a2 = b + G
    if min(A1, N1, G, N2) < 0: return False, 1.0
    q = sim36.run(l, [a], [b], A2=[a2], B2=[a2 + N2], L=L % S.PER, maxf=L % S.PER + 1300)
    return (q['res'][0] == 1 and (q['got'][0] or not STAR)), q['fuel'][0]
NEXT = {0: 1, 1: 3, 2: 3}
for k, nm in enumerate(('L', 'A1', 'N1', 'G', 'N2')):
    w = []
    for d in range(-8, 9):
        c = c0.copy(); c[k] += d; good = ok(c)[0]
        if not good and k in NEXT:
            for e in sorted(range(-8, 9), key=abs):
                c2 = c.copy(); c2[NEXT[k]] += e
                if ok(c2)[0]: good = True; break
        w.append(good)
    s = ''.join('#' if x else '.' for x in w); print(nm, s)
