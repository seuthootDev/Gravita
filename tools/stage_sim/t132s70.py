# T132s Stage 70 여유 폭(기본 A0 2·N1 2f, 별 A0 2·A1 5·N1 1f) 넓히기. 배치 = t116e h1b, Goal = 문(피날레 입구, 피날레는 입력 없이 100%).
#  python t132s70.py chk L A1 N1 A2 N2 [star]   (A1·A2 = 출발 기준 상대 프레임) (sim33)
#  python t132s70.py scan L [star]   A1×N1×A2×N2 표에서 칸마다 (A1 폭, N1 폭, A2 폭, N2 폭) 최상
#  python t132s70.py lw L A1 N1 A2 N2 [star]   L 폭 (A2 ±8 다시 맞춤)
import sys, os, json, numpy as np
import sim33 as S
from t116eg import at_L
LAY = dict(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't116e_c.json')))['h1b'])
if os.environ.get('WI'): LAY['worm'] = [dict(LAY['worm'][0], p=[int(v) for v in os.environ['WI'].split(',')]), LAY['worm'][1]]
STAR = [int(v) for v in os.environ.get("STAR", "912,192").split(",")]
def run_L(L, A, B, A2, B2, star=False, **kw):
    lay = dict(LAY, star=STAR if star else None)
    return S.run(at_L(lay, int(L)), np.asarray(A), np.asarray(B), A2=np.asarray(A2), B2=np.asarray(B2), L=0, maxf=1500, shift=int(L), **kw)
def rng(name, d):
    a, b = map(int, os.environ.get(name, d).split(',')); return np.arange(a, b + 1)
AR = rng('AR', '0,30'); NR = rng('NR', '20,45'); A2R = rng('A2R', '120,185'); N2R = rng('N2R', '1,24')
REL = os.environ.get('REL') == '1'  # A2R = 밀기1 끝 기준
def grid(L, star=False):
    A, N, A2, N2 = (x.ravel() for x in np.meshgrid(AR, NR, A2R, N2R, indexing='ij'))
    if REL: A2 = A + N + A2
    o = run_L(L, A, A + N, A2, A2 + N2, star=star)
    sh = (len(AR), len(NR), len(A2R), len(N2R))
    grid.cap = (o['cap_n'] > 0).reshape(sh)
    W = (o['res'] == 1).reshape(sh)
    if os.environ.get('NEEDCAP'): W &= grid.cap
    G = (o['got'] & (o['res'] == 1)).reshape(sh); U = o['used'].reshape(sh)
    return W, G, U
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
    ks = 0 if REL else 1
    aw = run_(lambda s: at(i + s, j, k + s*ks, m))
    nw = run_(lambda s: at(i, j + s, k + s*ks, m))
    a2w = run_(lambda s: 0 <= k + s < n2a and W[i, j, k + s, m])
    n2w = run_(lambda s: (0 <= m + s < n2n and W[i, j, k, m + s]))
    return aw, nw, a2w, n2w
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'chk':
        L, a, n, a2, n2 = map(int, sys.argv[2:7]); st = len(sys.argv) > 7 and sys.argv[7] == '1'
        o = run_L(L, [a], [a + n], [a2], [a2 + n2], star=st)
        print(int(o['res'][0]), int(o['fr'][0]) + L, bool(o['got'][0]), round(float(o['used'][0]), 3), round(float(o['fuel'][0]), 3))
    if cmd == 'scan':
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
        for r in out[:int(os.environ.get('TOP', 15))]: print(r)
    if cmd == 'lw':
        L, a, n, a2, n2 = map(int, sys.argv[2:7]); st = len(sys.argv) > 7 and sys.argv[7] == '1'
        Ls = np.arange(L - 10, L + 11); D = np.arange(-8, 9)
        LL, DD = (x.ravel() for x in np.meshgrid(Ls, D, indexing='ij'))
        o = run_L(0, [a]*len(LL), [a+n]*len(LL), a2 + DD, a2 + DD + n2, star=st) if False else None
        for l in Ls:
            o = run_L(int(l), [a]*len(D), [a + n]*len(D), a2 + D, a2 + D + n2, star=st)
            ok = (o['res'] == 1) & (o['got'] if st else ~o['got'])
            print(l, ''.join('W' if x else '.' for x in ok))
