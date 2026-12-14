# T132s Stage 40 별 해법 여유 폭(별 N0 5f) 넓히기. 출발 L(폭풍 초록) → 길 → 내림 → 행성 한 바퀴 → A(출발 기준)에 N 프레임 밀기.
#  퍼즐 Goal = 피날레 입구(옛 Goal (972,324)) — 피날레는 입력 없이 100% Goal이라 엔진 robust로 마지막 확인.
#  python t132s40.py chk [x,y]          저장 해법 sim 결과(엔진: 기본 WIN 1355, 별 WIN 1358 star)
#  python t132s40.py best [x,y] [L]     별 칸: (A 폭, N 폭) 큰 순 + 별/WIN 비 + 기본이 별 먹는지
#  python t132s40.py scan x0,x1,y0,y1,step [L]   별 자리 격자 → 자리마다 별 칸 최소 폭 최대(N 21~28 = 연료 70~95%)
import sys, numpy as np, sim23
sys.modules['sim26'] = sim23
import t96o as K
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BH'}
def lay(star=(1020, 372)):
    l = K.old_lay(); l['star'] = star; return l
def one(T, l):
    o = K.run(l, np.array([T]), maxf=2400)
    return CODE.get(int(o['res'][0]), int(o['res'][0])), int(o['fr'][0]), bool(o['got'][0])
AR = np.arange(380, 520); NR = np.arange(0, 31)
def table(l, L=200):
    A, N = (x.ravel() for x in np.meshgrid(AR, NR, indexing='ij'))
    R = np.stack([np.full(A.size, L), A, A + N], 1).astype(np.int64)
    o = K.run(l, R, maxf=2400)
    sh = (len(AR), len(NR))
    return (o['res'] == 1).reshape(sh), ((o['res'] == 1) & o['got']).reshape(sh)
def run_(f, cap=8):
    n = 1
    for sg in (1, -1):
        for s in range(1, cap + 1):
            if f(sg * s): n += 1
            else: break
    return n
def widths(M, i, k):
    at = lambda a, b: 0 <= a < M.shape[0] and 0 <= b < M.shape[1] and M[a, b]
    return run_(lambda s: at(i + s, k)), run_(lambda s: at(i, k + s))
def bestcells(St, nlo=21, nhi=28):
    res = []
    for i, k in zip(*np.where(St)):
        if not (nlo <= NR[k] <= nhi): continue
        w = widths(St, i, k); res.append((min(w), w, int(AR[i]), int(NR[k])))
    res.sort(key=lambda r: (-r[0], -sum(r[1])))
    return res
BASE = (425 - AR[0], 22 - NR[0])
if __name__ == '__main__':
    cmd = sys.argv[1]
    st = tuple(int(v) for v in sys.argv[2].split(',')) if len(sys.argv) > 2 and cmd != 'scan' else (1020, 372)
    Lf = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    if cmd == 'chk':
        l = lay(st)
        for T in ((200, 425, 447), (200, 425, 451), (200, 425, 449), (200, 425, 453), (200, 425, 454), (200, 0, 0)): print(T, one(T, l))
    if cmd == 'best':
        import time; t0 = time.time()
        W, St = table(lay(st), Lf)
        print('wins', int(W.sum()), 'stars', int(St.sum()), 'ratio %.2f' % (St.sum() / max(W.sum(), 1)), 'base_star', bool(St[BASE]), 'time', round(time.time() - t0, 1))
        for r in bestcells(St)[:12]: print(r)
        for i in range(0, len(AR), 10):
            s = np.where(St[i])[0]; w = np.where(W[i])[0]
            if len(w): print(f'  A {AR[i]}: WIN N {NR[w].min()}~{NR[w].max()} star N {list(NR[s])}')
    if cmd == 'scan':
        x0, x1, y0, y1, sp = (int(v) for v in sys.argv[2].split(','))
        for x in range(x0, x1 + 1, sp):
            for y in range(y0, y1 + 1, sp):
                W, St = table(lay((x, y)), Lf)
                if St.sum() == 0: continue
                res = bestcells(St)
                if not res: continue
                print((x, y), 'stars', int(St.sum()), 'ratio %.2f' % (St.sum() / W.sum()), 'base_star', bool(St[BASE]), 'best', res[0], flush=True)
