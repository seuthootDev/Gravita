# T132s Stage 34 별 해법 여유 폭(별 N1 4f) 넓히기. 출발과 함께 B1 프레임 → A2에 떠나며 N1 프레임 (요정 급유 → 태양 스침).
#  python t132s34.py chk [star x,y]           저장 해법 sim 결과(엔진: 기본 WIN 407, 별 WIN 363 star)
#  python t132s34.py best [x,y] [b1lo,b1hi]   별 해법 후보: 폭(N0 = A2 ±8 다시 맞춤, A1·N1 고정) 큰 순
import sys, numpy as np
import sim23 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 10: 'CORONA', 8: 'HEAT'}
def lay(star=(648, 432)):
    return {"ship": (173, 403), "v0": (-157, -90), "fuel": 0.52, "vmax": 600.0,
            "planets": [{"p": (258, 255), "cls": 2, "ab": "sprite", "fan": 90}],
            "sun": [{"p": (697, 317), "period": 0.0, "on": 1.2, "phase": 0.0}], "G": (840, 216), "star": star}
def one(T, l):
    o = S.run(l, np.array([T[0]]), np.array([T[1]]), A2=np.array([T[2]]), B2=np.array([T[3]]), L=0, maxf=1500)
    return CODE.get(int(o['res'][0]), int(o['res'][0])), int(o['fr'][0]), bool(o['got'][0])
B1R = np.arange(10, 31); A2R = np.arange(100, 241); NR = np.arange(1, 32)
def table(l):
    B, A, N = (x.ravel() for x in np.meshgrid(B1R, A2R, NR, indexing='ij'))
    o = S.run(l, np.zeros(B.size, int), B, A2=A, B2=A + N, L=0, maxf=1500)
    sh = (len(B1R), len(A2R), len(NR))
    return (o['res'] == 1).reshape(sh), ((o['res'] == 1) & o['got']).reshape(sh), o['res'].reshape(sh)
def run_(f, cap=8):
    n = 1
    for sg in (1, -1):
        for s in range(1, cap + 1):
            if f(sg * s): n += 1
            else: break
    return n
def widths(M, i, j, k):
    def at(i2, j2, k2): return 0 <= i2 < M.shape[0] and 0 <= j2 < M.shape[1] and 0 <= k2 < M.shape[2] and M[i2, j2, k2]
    w0 = run_(lambda s: any(at(i + s, j + s + t, k) for t in range(-8, 9)))   # N0(B1): 뒤 밀기 함께 옮긴 뒤 A2 ±8 다시 맞춤(Robust.gd)
    w1 = run_(lambda s: at(i, j + s, k))                                   # A1
    w2 = run_(lambda s: at(i, j, k + s))                                   # N1
    return w0, w1, w2
if __name__ == '__main__':
    cmd = sys.argv[1]
    st = tuple(int(v) for v in sys.argv[2].split(',')) if len(sys.argv) > 2 else (648, 432)
    l = lay(st)
    if cmd == 'chk':
        for T in ([0, 24, 150, 173], [0, 24, 168, 189], [0, 24, 168, 187], [0, 24, 168, 190], [0, 0, 0, 0]): print(T, one(T, l))
    if cmd == 'best':
        import time; t0 = time.time()
        W, St, R = table(l)
        print('wins', int(W.sum()), 'stars', int(St.sum()), 'time', round(time.time() - t0, 1))
        res = []
        for i, j, k in zip(*np.where(St)):
            w = widths(St, i, j, k); res.append((min(w), w, int(B1R[i]), int(A2R[j]), int(NR[k])))
        res.sort(key=lambda r: (-r[0], -sum(r[1])))
        print(len(res), 'star cells; >=6:', sum(r[0] >= 6 for r in res))
        for r in res[:15]: print(r)
        bi = (24 - B1R[0], 150 - A2R[0], 23 - NR[0]); print('base gets star:', bool(St[bi]), 'base widths', widths(W, *bi))
