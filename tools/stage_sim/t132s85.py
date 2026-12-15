# T132s Stage 85 별 해법 여유 폭(본 맵 2): 별 자리 훑기(sim32, 엔진과 프레임 같음).
# 사용: python t132s85.py scan x0 x1 y0 y1 step  |  sol x y   (별 자리 하나의 가장 넓은 해법)
import sys, numpy as np, sim32, t127e_lay as Y
N0S = np.arange(6, 46); A1S = np.arange(36, 150); N1S = np.arange(6, 46); CAP = 870
P = np.array([(30+n0, a1, a1+n1) for n0 in N0S for a1 in A1S for n1 in N1S]); SH = (len(N0S), len(A1S), len(N1S))
BASE = (54, 102, 123)
def R(lay, P):
    return sim32.run(lay, np.full(len(P), 30), P[:, 0], A2=P[:, 1], B2=P[:, 2], L=30, maxf=30+1500)
o0 = R(Y.main2(1), P); fast = (o0['res'] == 1) & (o0['fr'] <= CAP); idx = np.where(fast)[0]
def runlen(a, axis):
    """각 칸이 속한 연속 True 띠 길이."""
    a = np.moveaxis(a, axis, -1); out = np.zeros(a.shape, int); n = a.shape[-1]
    left = np.zeros(a.shape, int); right = np.zeros(a.shape, int)
    for i in range(n):
        left[..., i] = np.where(a[..., i], (left[..., i-1] if i else 0) + 1, 0)
    for i in range(n-1, -1, -1):
        right[..., i] = np.where(a[..., i], (right[..., i+1] if i < n-1 else 0) + 1, 0)
    out = np.where(a, left + right - 1, 0); return np.moveaxis(out, -1, axis)
def widths(ok):
    wN1 = runlen(ok, 2); wA1 = runlen(ok, 1)
    # N0: n0+d 에서 A1 = a1+d+da(da ±8) 중 하나라도 ok
    sh = np.zeros_like(ok)  # adapt[n0, a1, n1] = any ok[n0, a1+n0off+da, n1] 기준을 a1 = 저장값-n0 좌표로
    # 좌표 변환: b = a1 - n0 (상대 A1). adapt 가능 = any_{da} ok[n0, b+n0+da]
    nA = SH[1]; B = np.zeros((SH[0], nA + SH[0], SH[2]), bool)
    for i in range(SH[0]):
        for da in range(-8, 9):
            lo = max(0, -da); hi = min(nA, nA - da)
            B[i, i+lo:i+hi, :] |= ok[i, lo+da:hi+da, :]
    wB = runlen(B, 0); wN0 = np.zeros(ok.shape, int)
    for i in range(SH[0]): wN0[i] = wB[i, i:i+nA, :]
    return np.where(ok, wN0, 0), wA1, wN1
def cube(x, y):
    o = R(Y.main2(1, star=(x, y)), P[idx]); ok = np.zeros(len(P), bool); ok[idx] = (o['res'] == 1) & o['got']
    return ok.reshape(SH), o
def basegot(x, y):
    o = R(Y.main2(1, star=(x, y)), np.array([BASE])); return bool(o['got'][0])
def best(x, y, show=0):
    ok, o = cube(x, y); w0, wa, w1 = widths(ok); sc = np.minimum(np.minimum(w0, wa), w1)
    ratio = ok.sum() / max(fast.sum(), 1)
    i = np.unravel_index(np.argmax(sc), SH); return sc[i], (N0S[i[0]], A1S[i[1]], N1S[i[2]]), (w0[i], wa[i], w1[i]), ratio, ok, (w0, wa, w1)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'scan':
        x0, x1, y0, y1, st = map(int, a[1:6])
        for x in range(x0, x1+1, st):
            for y in range(y0, y1+1, st):
                if np.hypot(x-Y.PM[0], y-Y.PM[1]) < 80 or np.hypot(x-Y.E[0], y-Y.E[1]) < 60: continue
                if basegot(x, y): continue
                s, sol, w, r, _, _ = best(float(x), float(y))
                if s >= int(__import__("os").environ.get("SMIN","6")) and r <= 0.6: print(x, y, 'min', s, 'sol n0,a1,n1', [int(v) for v in sol], 'w', [int(v) for v in w], 'star/win %.2f' % r, 'baseStar', basegot(x, y), flush=True)
    if a[0] == 'sol':
        x, y = float(a[1]), float(a[2]); s, sol, w, r, ok, W = best(x, y)
        print('best', s, sol, w, 'ratio %.2f' % r, 'baseStar', basegot(x, y))
        sc = np.minimum(np.minimum(W[0], W[1]), W[2])
        for i in zip(*np.where(sc >= int(a[3]) if len(a) > 3 else sc >= 6)):
            n0, a1, n1 = N0S[i[0]], A1S[i[1]], N1S[i[2]]
            oo = R(Y.main2(1, star=(x, y)), np.array([(30+n0, a1, a1+n1)]))
            print(n0, a1, n1, 'w', W[0][i], W[1][i], W[2][i], 'fr', oo['fr'][0], 'used %.2f' % oo['used'][0])
