# T132s Stage 35 별 해법 여유 폭(별 A1 2f · N1 1f) 넓히기. 출발과 함께 B1 → A2에 떠나며 N1 (요정 급유 → 태양 스침 → 웜홀 → 피날레 입구 = 옛 Goal).
#  퍼즐 Goal = 피날레 입구(옛 Goal (1007,71)) — 피날레는 입력 없이 ~97% Goal이라 엔진 robust로 마지막 확인.
#  python t132s35.py chk [x,y]          저장 해법 sim 결과(엔진: 기본 WIN 539, 별 WIN 706 star, 피날레 포함)
#  python t132s35.py best [x,y]         별 해법 후보: 폭(N0 = 뒤 밀기 함께 옮긴 뒤 A2 ±8, A1·N1 고정) 큰 순
#  python t132s35.py scan               별 자리 격자(WIN 궤적 근처) → 자리마다 별 칸 최소 폭 최대
import sys, numpy as np, t96n as K
S = K.S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BH', 8: 'HEAT', 9: 'STORM', 10: 'CORONA'}
def lay(star=(776, 204)):
    l = K.old_lay(); l['star'] = star; return l
def one(T, l):
    o = S.run(l, np.array([T[0]]), np.array([T[1]]), A2=np.array([T[2]]), B2=np.array([T[3]]), maxf=2400)
    return CODE.get(int(o['res'][0]), int(o['res'][0])), int(o['fr'][0]), bool(o['got'][0])
B1R = np.arange(10, 41); A2R = np.arange(100, 241); NR = np.arange(1, 32)
def table(l):
    B, A, N = (x.ravel() for x in np.meshgrid(B1R, A2R, NR, indexing='ij'))
    o = S.run(l, np.zeros(B.size, int), B, A2=A, B2=A + N, maxf=2400)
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
    w0 = run_(lambda s: any(at(i + s, j + s + t, k) for t in range(-8, 9)))
    w1 = run_(lambda s: at(i, j + s, k))
    w2 = run_(lambda s: at(i, j, k + s))
    return w0, w1, w2
def bestcells(St, top=15):
    res = []
    for i, j, k in zip(*np.where(St)):
        w = widths(St, i, j, k); res.append((min(w), w, int(B1R[i]), int(A2R[j]), int(NR[k])))
    res.sort(key=lambda r: (-r[0], -sum(r[1])))
    return res
if __name__ == '__main__':
    cmd = sys.argv[1]
    st = tuple(int(v) for v in sys.argv[2].split(',')) if len(sys.argv) > 2 else (776, 204)
    l = lay(st)
    if cmd == 'chk':
        for T in ([0, 24, 154, 176], [0, 24, 138, 162], [0, 24, 137, 162], [0, 24, 139, 162], [0, 24, 138, 161], [0, 24, 138, 163], [0, 0, 0, 0]): print(T, one(T, l))
    if cmd == 'best':
        import time; t0 = time.time()
        W, St, R = table(l)
        print('wins', int(W.sum()), 'stars', int(St.sum()), 'time', round(time.time() - t0, 1))
        res = bestcells(St)
        print(len(res), 'star cells; >=6:', sum(r[0] >= 6 for r in res))
        for r in res[:15]: print(r)
        bi = (24 - B1R[0], 154 - A2R[0], 22 - NR[0]); print('base gets star:', bool(St[bi]), 'base widths', widths(W, *bi))
    if cmd == 'scan':   # python t132s35.py scan x0,x1,y0,y1,step
        x0, x1, y0, y1, sp = (int(v) for v in sys.argv[2].split(','))
        bi = (24 - B1R[0], 154 - A2R[0], 22 - NR[0])
        for x in range(x0, x1 + 1, sp):
            for y in range(y0, y1 + 1, sp):
                W, St, R = table(lay((x, y)))
                if St.sum() == 0: continue
                res = bestcells(St)
                print((x, y), 'stars', int(St.sum()), 'ratio %.2f' % (St.sum() / W.sum()), 'base_star', bool(St[bi]), 'best', res[0], flush=True)
