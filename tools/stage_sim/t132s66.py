# T132s Stage 66 별 여유 폭(별 A0 5f · N0 3f — 옛 별 해법 [136,164] L130은 "놓는 때" 대각 띠가 N 3f) 넓히기 — 별 자리 옮기기.
#  엔진 지도(an.py): L 135에서 A 152~163 × 길이 놓는 때 ≈ 210~220 띠(빙결로 멈춘 동안 연료 안 줆 → N 50~70) = A 넓음·N 6~7.
#  python t132s66.py chk L A N [sx,sy]      한 입력 결과 (sim33)
#  python t132s66.py map L [sx,sy]          A L..L+40 × N 20~80 지도 (S = 별 + WIN)
#  python t132s66.py sscan L x0,x1,y0,y1,step   별 자리마다 (A 폭, N 폭) 최상 칸 — 기본 해법(L90 [118,152])이 별을 먹는 자리는 뺌
import sys, os, numpy as np
import sim33 as S
from t116ag import at_L
LAY = {"fuel": 0.75, "ship": [474, 218], "v0": [-60, 126], "planets": [{"cls": 1, "p": [635, 376]}],
       "pulsar": [{"p": [278, 264], "on": 1.0, "off": 3.0, "phase": 3.5667}],
       "turret": [{"p": [462, 465], "kind": "freeze", "aim": -88.4, "reach": 452, "period": 240, "phase": 1.8667}], "G": [1068, 540], "star": [604, 582]}
AR = np.arange(0, 41); NR = np.arange(20, 81); sh = (len(AR), len(NR))
def lay(st, L): return at_L(dict(LAY, star=list(st) if st else None), L)
def table(st, L, trace=False):
    A, N = (x.ravel() for x in np.meshgrid(AR, NR, indexing='ij'))
    return S.run(lay(st, L), A, A + N, L=0, maxf=1500, shift=L, trace=trace)
def run_(f, cap=8):
    n = 1
    for sg in (1, -1):
        for s in range(1, cap + 1):
            if f(sg * s): n += 1
            else: break
    return n
def best(M, L):
    res = []
    for i, k in zip(*np.where(M)):
        at = lambda a, b: 0 <= a < M.shape[0] and 0 <= b < M.shape[1] and M[a, b]
        aw = run_(lambda s: at(i + s, k)); nw = run_(lambda s: at(i, k + s))
        res.append((min(aw, nw), (aw, nw), int(AR[i]) + L, int(NR[k])))
    res.sort(key=lambda r: (-r[0], -sum(r[1])))
    return res
def P(s): return tuple(int(v) for v in s.split(','))
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'chk':
        L, a, n = map(int, sys.argv[2:5]); st = P(sys.argv[5]) if len(sys.argv) > 5 else tuple(LAY['star'])
        o = S.run(lay(st, L), np.array([a - L]), np.array([a - L + n]), L=0, maxf=1500, shift=L)
        print(int(o['res'][0]), int(o['fr'][0]) + L, bool(o['got'][0]), {k: o[k][0] for k in o if k in ('fuel', 'frz_n')})
    if cmd == 'map':
        L = int(sys.argv[2]); st = P(sys.argv[3]) if len(sys.argv) > 3 else tuple(LAY['star'])
        o = table(st, L); W = (o['res'] == 1).reshape(sh); Sg = W & o['got'].reshape(sh)
        print('wins', int(W.sum()), 'stars', int(Sg.sum()), 'cols n', NR[0], '..', NR[-1])
        for i in range(len(AR)): print(f'{AR[i]+L:4d}', ''.join(('S' if Sg[i, k] else 'w') if W[i, k] else '.' for k in range(len(NR))))
        print('base', best(W, L)[:5]); print('star', best(Sg, L)[:5])
    if cmd == 'sscan':
        L = int(sys.argv[2]); x0, x1, y0, y1, sp = P(sys.argv[3])
        o = table(None, L, trace=True); fr = o['fr']; idx = np.where(o['res'] == 1)[0]
        X = np.array([t[0][idx] for t in o['tr']]); Y = np.array([t[1][idx] for t in o['tr']])
        alive = np.arange(len(o['tr']))[:, None] < fr[idx][None, :]
        ob = S.run(lay(None, 90), np.array([28]), np.array([62]), L=0, maxf=1500, shift=90, trace=True)
        bx = np.array([t[0][0] for t in ob['tr']]); by = np.array([t[1][0] for t in ob['tr']]); bfr = int(ob['fr'][0])
        R = 16 + S.REACH; out = []
        for x in range(x0, x1 + 1, sp):
            for y in range(y0, y1 + 1, sp):
                if (np.hypot(bx[:bfr] - x, by[:bfr] - y) < R + 6).any(): continue
                hit = (alive & (np.hypot(X - x, Y - y) < R)).any(0)
                M = np.zeros(fr.size, bool); M[idx[hit]] = True; M = M.reshape(sh)
                if not M.any(): continue
                b = best(M, L); out.append((b[0][0], b[0][1], b[0][2], b[0][3], int(M.sum()), (x, y)))
        out.sort(key=lambda r: (-r[0], -sum(r[1])))
        smax = int(os.environ.get("SMAX", 99999)); [print(r) for r in [r for r in out if r[4] <= smax][:30]]
