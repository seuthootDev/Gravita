# T132s Stage 69 여유 폭(기본 A0 5·N0 4·N1 3f, 별 A0 3·N0 3·N1 2f) 넓히기. 배치 = t116dc e3.
#  python t132s69.py chk L A1 N1 A2 N2 [star 0/1]   한 입력(출발 기준 상대 프레임) 결과 (sim33)
#  python t132s69.py scan Ls N1s A2rel_lo,A2rel_hi [star]   L×A1×N1×A2(밀기1 끝 기준)×N2 표에서 칸마다 (A1 폭, N1 폭, A2 폭, N2 폭, L 폭)
import sys, os, numpy as np
import sim33 as S
from t116dg import at_L
LAY = {"fuel": 0.75, "ship": [334, 483], "v0": [198, 53], "planets": [{"cls": 1, "p": [350, 383]}, {"cls": 0, "p": [512, 500], "ab": "magnetar", "spin": -1, "phase": 0.2333}],
       "turret": [{"p": [659, 343], "kind": "tanker", "aim": 147.7, "reach": 420, "period": 300, "phase": 4.9833},
                  {"p": [421, 587], "kind": "shell", "aim": -142.0, "reach": 404, "period": 300, "phase": 4.9167}],
       "G": [84, 460], "star": None}
STAR = [int(v) for v in os.environ.get("STAR", "84,372").split(",")]
def run_L(L, A, B, A2, B2, star=False, **kw):
    lay = dict(LAY, star=STAR if star else None)
    return S.run(at_L(lay, int(L)), np.asarray(A), np.asarray(B), A2=np.asarray(A2), B2=np.asarray(B2), L=0, maxf=1500, shift=int(L), **kw)
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'chk':
        L, a, n, a2, n2 = map(int, sys.argv[2:7]); st = len(sys.argv) > 7 and sys.argv[7] == '1'
        o = run_L(L, [a], [a + n], [a2], [a2 + n2], star=st)
        print(int(o['res'][0]), int(o['fr'][0]) + L, bool(o['got'][0]), round(float(o['used'][0]), 3), round(float(o['fuel'][0]), 3), int(o['cap_n'][0]), int(o['seal_n'][0]))
    if cmd == 'p1':  # 한 번 밀기 뒤 캡슐 프레임 지도: L, A1 범위, N1 범위
        import time; t = time.time()
        L = int(sys.argv[2]); a0, a1 = map(int, sys.argv[3].split(',')); n0, n1 = map(int, sys.argv[4].split(','))
        A, N = (x.ravel() for x in np.meshgrid(np.arange(a0, a1 + 1), np.arange(n0, n1 + 1), indexing='ij'))
        o = run_L(L, A, A + N, A * 0 + 5000, A * 0 + 5001, trace=True)
        Fu = np.array([t_[4] for t_ in o['tr']]); inc = np.diff(Fu, axis=0) > 1e-9
        cf = np.where(inc.any(0), inc.argmax(0) + 1, -1)
        M = cf.reshape(a1 - a0 + 1, n1 - n0 + 1)
        print('time', round(time.time() - t, 1), 'cap', (cf >= 0).sum(), '/', len(cf), 'seal', (o['seal_n'] > 0).sum())
        for i in range(M.shape[0]):
            print(f"{a0+i:4d}", ' '.join(f"{v:4d}" if v >= 0 else '   .' for v in M[i]))
AR = np.arange(25, 61); NR = np.arange(20, 46); A2R = np.arange(170, 251); N2R = np.arange(1, 41)
def grid(L, star=False):
    A, N, A2, N2 = (x.ravel() for x in np.meshgrid(AR, NR, A2R, N2R, indexing='ij'))
    o = run_L(L, A, A + N, A2, A2 + N2, star=star)
    sh = (len(AR), len(NR), len(A2R), len(N2R))
    W = (o['res'] == 1).reshape(sh); G = (o['got'] & (o['res'] == 1)).reshape(sh); U = o['used'].reshape(sh); SE = (o['seal_n'] > 0).reshape(sh)
    return W & ~SE, G & ~SE, U
def widths(W, i, j, k, m, cap=8):
    na, nn, n2a, n2n = W.shape
    def at(i_, j_, k_, m_):
        if not (0 <= i_ < na and 0 <= j_ < nn and 0 <= m_ < n2n): return False
        return W[i_, j_, max(0, k_ - 8):min(n2a, k_ + 9), m_].any()
    def run_(f):
        n = 1
        for sg in (1, -1):
            for s in range(1, cap + 1):
                if f(sg * s): n += 1
                else: break
        return n
    aw = run_(lambda s: at(i + s, j, k + s, m))
    nw = run_(lambda s: at(i, j + s, k + s, m) or (j + s >= nn and NR[-1] == 45 and at(i, nn - 1, k + (nn - 1 - j), m)))
    a2w = run_(lambda s: 0 <= k + s < n2a and W[i, j, k + s, m])
    n2w = run_(lambda s: (0 <= m + s < n2n and W[i, j, k, m + s]) or (m + s >= n2n and W[i, j, k, n2n - 1]))
    return aw, nw, a2w, n2w
if __name__ == '__main__' and sys.argv[1] == 'scan':
    import time; t0 = time.time()
    L = int(sys.argv[2]); star = len(sys.argv) > 3 and sys.argv[3] == '1'
    W, G, U = grid(L, star)
    T = (G if star else (W & ~G)) & (((U >= 0.70) & (U <= 0.95)) | bool(os.environ.get('NOFUEL')))
    print('time', round(time.time() - t0, 1), 'wins', W.sum(), 'target', T.sum(), file=sys.stderr)
    out = []
    for (i, j, k, m) in zip(*np.where(T)):
        w = widths(G if star else W, i, j, k, m)
        out.append((min(w), w, int(AR[i]), int(NR[j]), int(A2R[k]), int(N2R[m]), round(float(U[i, j, k, m]), 3)))
    out.sort(key=lambda r: (-r[0], -sum(r[1])))
    for r in out[:20]: print(r)
if __name__ == '__main__' and sys.argv[1] == 'lw':  # L 폭: python t132s69.py lw L A1 N1 A2 N2 [star]
    L, a, n, a2, n2 = map(int, sys.argv[2:7]); st = len(sys.argv) > 7 and sys.argv[7] == '1'
    Ls = np.arange(L - 10, L + 11); D = np.arange(-8, 9)
    LL, DD = (x.ravel() for x in np.meshgrid(Ls, D, indexing='ij'))
    res = []
    for l, d in zip(LL, DD):
        o = run_L(int(l), [a], [a + n], [a2 + d], [a2 + d + n2], star=st)
        ok = o['res'][0] == 1 and o['seal_n'][0] == 0 and (o['got'][0] if st else not o['got'][0])
        res.append(ok)
    M = np.array(res).reshape(len(Ls), len(D))
    for l, row in zip(Ls, M): print(l, ''.join('W' if x else '.' for x in row))
a1r = np.arange(28, 50); n1r = np.arange(34, 46); a2r = np.arange(186, 256); n2r = np.arange(4, 41, 2)

def shift(M, d):  # out[idx] = M[idx + d], 범위 밖 False
    out = np.zeros_like(M); src = []; dst = []
    for ax, v in enumerate(d):
        n = M.shape[ax]
        if v >= 0: src.append(slice(v, n)); dst.append(slice(0, n - v))
        else: src.append(slice(0, n + v)); dst.append(slice(-v, n))
    out[tuple(dst)] = M[tuple(src)]; return out
def vrun(M, B, step, cap=8, top=None):  # B(검사 배열)에서 M 칸마다 step 방향 ±연속 수
    w = M.astype(int)
    for sg in (1, -1):
        cur = M.copy()
        for s in range(1, cap + 1):
            sh_ = shift(B, tuple(sg * s * x for x in step))
            if top is not None and sg == 1: sh_ = sh_ | top(s)
            cur &= sh_; w += cur
    return w
def vbest(M):
    Ad = M.copy()
    for d in range(1, 9): Ad |= shift(M, (0, 0, d, 0)) | shift(M, (0, 0, -d, 0))
    aw = vrun(M, Ad, (1, 0, 1, 0)); nw = vrun(M, Ad, (0, 1, 1, 0)); a2w = vrun(M, M, (0, 0, 1, 0))
    last = M[:, :, :, -1:]
    n2w = vrun(M, M, (0, 0, 0, 1), 4, top=lambda s: np.broadcast_to(last, M.shape) & (np.arange(M.shape[3]) + s >= M.shape[3])[None, None, None, :])
    n2w = n2w * 2 - 1
    sc = np.minimum(np.minimum(aw, nw), np.minimum(a2w, n2w)) * M
    if not sc.any(): return None
    tot = (aw + nw + a2w + n2w) * M
    key = sc * 1000 + tot; i, j, k, m = np.unravel_index(key.argmax(), M.shape)
    return (int(sc[i, j, k, m]), int(aw[i, j, k, m]), int(nw[i, j, k, m]), int(a2w[i, j, k, m]), int(n2w[i, j, k, m]), int(a1r[i]), int(n1r[j]), int(a2r[k]), int(n2r[m]))
if __name__ == '__main__' and sys.argv[1] == 'sscan':  # 별 자리 훑기: python t132s69.py sscan L x0,x1,y0,y1,step  (기본 해법 BASE 길에 닿는 자리 뺌)
    import time; t0 = time.time()
    L = int(sys.argv[2]); x0, x1, y0, y1, sp = map(int, sys.argv[3].split(','))
    BASE = [int(v) for v in os.environ.get('BASE', '35,43,208,22').split(',')]
    A, N, A2, N2 = (x.ravel() for x in np.meshgrid(a1r, n1r, a2r, n2r, indexing='ij'))
    o = run_L(L, A, A + N, A2, A2 + N2)
    ok = (o['res'] == 1) & (o['seal_n'] == 0) & (((o['used'] >= 0.70) & (o['used'] <= 0.95)) | bool(os.environ.get('NOFUEL')))
    idx = np.where(ok)[0]; print('wins', len(idx), round(time.time() - t0, 1), file=sys.stderr)
    o = run_L(L, A[idx], A[idx] + N[idx], A2[idx], A2[idx] + N2[idx], trace=True)
    X = np.array([t_[0] for t_ in o['tr']], np.float32); Y = np.array([t_[1] for t_ in o['tr']], np.float32)
    alive = np.arange(X.shape[0])[:, None] < o['fr'][None, :]
    ob = run_L(L, [BASE[0]], [BASE[0] + BASE[1]], [BASE[2]], [BASE[2] + BASE[3]], trace=True)
    bx = np.array([t_[0][0] for t_ in ob['tr']]); by = np.array([t_[1][0] for t_ in ob['tr']]); bfr = int(ob['fr'][0])
    R = 16 + S.REACH; sh = (len(a1r), len(n1r), len(a2r), len(n2r)); out = []
    print('traced', round(time.time() - t0, 1), file=sys.stderr)
    def run_(f, cap=8):
        n = 1
        for sg in (1, -1):
            for s in range(1, cap + 1):
                if f(sg * s): n += 1
                else: break
        return n
    for x in range(x0, x1 + 1, sp):
        for y in range(y0, y1 + 1, sp):
            if (np.hypot(bx[:bfr] - x, by[:bfr] - y) < R + 8).any(): continue
            hit = (alive & (np.hypot(X - x, Y - y) < R)).any(0)
            if hit.sum() < 20: continue
            M = np.zeros(len(A), bool); M[idx[hit]] = True; M = M.reshape(sh)
            best = vbest(M)
            if best is None: continue
            out.append(best + (int(hit.sum()), round(hit.sum() / len(idx), 2), (x, y)))
    out.sort(key=lambda r: (-r[0], -sum(r[1:5])))
    for r in out[:int(os.environ.get('TOP', 30))]: print(r)
    print('time', round(time.time() - t0, 1))
