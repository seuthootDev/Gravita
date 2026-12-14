# T132s Stage 64 여유 폭(기본 A0 4f · 별 N0 3f, 엔진 A × N 지도 = 놓는 때 A+N 대각 띠 폭 4~5) 넓히기 — Goal·별 자리 옮기기.
#  A = 출발 뒤 밀기 시작(엔진 A − 40), N = 길이(연료 0.5초 = 30f). L = 40 고정(포대 위상 at_L).
#  python t132s64.py chk [gx,gy] [sx,sy]   저장 해법 sim (엔진: 기본 [86,110] WIN, 별 [102,117] 별 WIN)
#  python t132s64.py map [gx,gy] [sx,sy]   A 30~80 × N 10~30 지도 (S = 별 + WIN)
#  python t132s64.py gscan x0,x1,y0,y1,step   궤적에서 Goal 자리마다 (A 폭, N 폭) 최소 최대 칸
#  python t132s64.py sscan x0,x1,y0,y1,step [gx,gy]   별 자리마다 (같은 Goal)
import sys, os, numpy as np
import sim33 as S
from t112g import at_L
LAY = {"fuel": 0.5, "ship": [361, 384], "v0": [78, -184], "planets": [{"cls": 1, "p": [533, 413]}, {"cls": 0, "p": [578, 175], "ab": "mag", "spin": 1}],
       "refl": [{"p": [677, 304], "ang": 1.015, "len": 180.0}],
       "turret": [{"p": [759, 405], "kind": "laser", "aim": -163.8, "reach": 399, "period": 240, "phase": 1.45}], "G": [108, 324], "star": [650, 545]}
L0 = int(os.environ.get('L', 40))
AR = np.arange(0, 91); NR = np.arange(0, 31)
sh = (len(AR), len(NR))
def lay(g, st): return at_L(dict(LAY, G=list(g), star=list(st) if st else None), L0)
def table(g, st, trace=False):
    A, N = (x.ravel() for x in np.meshgrid(AR, NR, indexing='ij'))
    return S.run(lay(g, st), A, A + N, L=0, maxf=1200, shift=L0, trace=trace)
def run_(f, cap=8):
    n = 1
    for sg in (1, -1):
        for s in range(1, cap + 1):
            if f(sg * s): n += 1
            else: break
    return n
def best(M, nlo=10, nhi=30):
    res = []
    for i, k in zip(*np.where(M)):
        if not (nlo <= NR[k] <= nhi): continue
        at = lambda a, b: 0 <= a < M.shape[0] and 0 <= b < M.shape[1] and M[a, b]
        # N 위쪽이 탱크 끝(30)이면 끝까지 누르기 = 통과로 셈(robust 기준)
        nw = run_(lambda s: at(i, k + s) or (k + s > 30 and at(i, 30)))
        res.append((min(run_(lambda s: at(i + s, k)), nw), (run_(lambda s: at(i + s, k)), nw), int(AR[i]) + L0, int(NR[k])))
    res.sort(key=lambda r: (-r[0], -sum(r[1])))
    return res
def P(s): return tuple(int(v) for v in s.split(','))
if __name__ == '__main__':
    cmd = sys.argv[1]
    g = P(sys.argv[2]) if len(sys.argv) > 2 and cmd in ('chk', 'map') else tuple(LAY['G'])
    st = P(sys.argv[3]) if len(sys.argv) > 3 and cmd in ('chk', 'map') else tuple(LAY['star'])
    if cmd == 'chk':
        for a, b in ((46, 70), (62, 77), (0, 0)):
            o = S.run(lay(g, st), np.array([a]), np.array([b]), L=0, maxf=1500, shift=L0)
            print((a + L0, b + L0), int(o['res'][0]), int(o['fr'][0]) + L0, bool(o['got'][0]))
    if cmd == 'map':
        o = table(g, st); W = (o['res'] == 1).reshape(sh); Sg = W & o['got'].reshape(sh)
        print('wins', int(W.sum()), 'stars', int(Sg.sum()))
        for i in range(int(os.environ.get('A0', 30)), int(os.environ.get('A1', 81))):
            print(f'{AR[i]+L0:4d}', ''.join(('S' if Sg[i, k] else 'w') if W[i, k] else '.' for k in range(10, 31)))
        print('base', best(W)[:5]); print('star', best(Sg)[:5])
    if cmd in ('gscan', 'sscan'):
        x0, x1, y0, y1, sp = P(sys.argv[2])
        if cmd == 'gscan':
            # Goal 없이(멀리) 궤적을 따고, 자리마다 처음 닿은 프레임 전 행성·포대·맵 밖으로 안 죽었으면 WIN
            o = table((5000, 5000), None, trace=True); fr = o['fr']; idx = np.arange(fr.size)
        else:
            gg = P(sys.argv[3]) if len(sys.argv) > 3 else tuple(LAY['G'])
            o = table(gg, None, trace=True); fr = o['fr']; idx = np.where(o['res'] == 1)[0]
        X = np.array([t[0][idx] for t in o['tr']]); Y = np.array([t[1][idx] for t in o['tr']])
        alive = np.arange(len(o['tr']))[:, None] < fr[idx][None, :]
        R = float(os.environ.get('R', 26 + S.REACH)) if cmd == 'gscan' else 16 + S.REACH
        out = []
        for x in range(x0, x1 + 1, sp):
            for y in range(y0, y1 + 1, sp):
                hit = (alive & (np.hypot(X - x, Y - y) < R)).any(0)
                M = np.zeros(fr.size, bool); M[idx[hit]] = True; M = M.reshape(sh)
                if not M.any(): continue
                b = best(M)
                if b and not (cmd == 'sscan' and M[tuple(int(v) - o_ for v, o_ in zip(os.environ.get('BASE', '87,20').split(','), (L0, 0)))]): out.append((b[0][0], b[0][1], b[0][2], b[0][3], int(M.sum()), (x, y)))
        out.sort(key=lambda r: (-r[0], -sum(r[1])))
        smax = int(os.environ.get('SMAX', 99999))
        for r in [r for r in out if r[4] <= smax][:30]: print(r)
