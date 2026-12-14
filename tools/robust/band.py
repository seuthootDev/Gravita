import sys, json; sys.path.insert(0, '.'); from trylib import *
# band.py stage L a_lo a_hi n_lo n_hi '<variants json list of props dicts>' [map]
# 한 번 밀기 (시작 a × 길이 n) 지도를 배치 후보(props)마다 돌려 "고정 n에서 연속 a"·"고정 a에서 연속 n"의 최대 띠를 W(이김)·S(별)로 보임(T132s Stage 20).
st = sys.argv[1]; L = int(sys.argv[2]); al, ah, nl, nh = map(int, sys.argv[3:7]); vs = json.loads(sys.argv[7]); show = len(sys.argv) > 8
P = f"res://scenes/stages/stage{st}/Stage{st}.tscn"
A = range(al, ah + 1); N = range(nl, nh + 1)
c = []
for pr in vs:
    for a in A:
        for n in N:
            d = {"L": L, "thrust": [a, a + n]}
            if pr: d["props"] = pr
            c.append(d)
r = run(P, c, 1500)
k = 0
def runs(cells):
    b = cur = 0
    for x in cells:
        cur = cur + 1 if x else 0; b = max(b, cur)
    return b
for pr in vs:
    g = {}
    for a in A:
        for n in N:
            x = r[k]; k += 1
            g[(a, n)] = ('S' if x[1] else 'w') if x[0] else '.'
    def best(ok):
        bc = max(((runs([ok(g[(a, n)]) for a in A]), n) for n in N))
        br = max(((runs([ok(g[(a, n)]) for n in N]), a) for a in A))
        return bc, br
    print(json.dumps(pr), "W colA,rowN", best(lambda s: s != '.'), "S", best(lambda s: s == 'S'), "Wonly", best(lambda s: s == 'w'))
    if show:
        print("cols n", nl, "..", nh)
        for a in A: print(f"{a:4d}", ''.join(g[(a, n)] for n in N))
