# T132s Stage 80 기본 N0 5f·별 N0 1f 넓히기 — sim33, 배치 = t120e_c.json e27n(퍼즐, Goal = 문), 별 (756,612). t132s79 틀(L env 200, A 절대).
#  python t132s71.py map [gx,gy] [sx,sy]          A 90~140 × N 10~45 지도(S = 별 + WIN) + best(기본/별)
#  python t132s71.py gscan x0,x1,y0,y1,step         Goal 자리마다 (A 폭, N 폭) 최대 칸
#  python t132s71.py sscan x0,x1,y0,y1,step [gx,gy] 별 자리마다(BASE=a,n 기본 해법 칸이 별을 먹으면 뺌)
#  env L(60), A0/A1 지도 행 범위
import sys, os, json, numpy as np
import sim33 as S
LAY = json.load(open(os.path.join(os.path.dirname(__file__), 't120e_c.json'), encoding='utf-8'))['e27n']
LAY = dict(LAY, star=[756, 612])
L0 = int(os.environ.get('L', 200)); NF = int(os.environ.get('NF', 42))
AR = np.arange(L0 + int(os.environ.get('AS', 0)), L0 + int(os.environ.get('AE', 81))); NR = np.arange(0, NF + 1)
sh = (len(AR), len(NR))
def lay(g, st): return dict(LAY, G=list(g), star=list(st) if st else None)
def table(g, st, trace=False):
    A, N = (x.ravel() for x in np.meshgrid(AR, NR, indexing='ij'))
    return S.run(lay(g, st), A, A + N, L=L0, maxf=L0 + 1400, trace=trace)
def run_(f, cap=8):
    n = 1
    for sg in (1, -1):
        for s in range(1, cap + 1):
            if f(sg * s): n += 1
            else: break
    return n
def best(M, nlo=8):
    res = []
    for i, k in zip(*np.where(M)):
        if NR[k] < nlo: continue
        at = lambda a, b: 0 <= a < M.shape[0] and 0 <= b < M.shape[1] and M[a, b]
        nw = run_(lambda s: at(i, k + s) or (k + s > NF and at(i, NF)))
        aw = run_(lambda s: at(i + s, k))
        res.append((min(aw, nw), (aw, nw), int(AR[i]), int(NR[k])))
    res.sort(key=lambda r: (-r[0], -sum(r[1])))
    return res
def P(s): return tuple(float(v) for v in s.split(','))
if __name__ == '__main__':
    cmd = sys.argv[1]
    g = P(sys.argv[2]) if len(sys.argv) > 2 and cmd == 'map' else tuple(LAY['G'])
    st = P(sys.argv[3]) if len(sys.argv) > 3 and cmd == 'map' else tuple(LAY['star'])
    if cmd == 'map':
        o = table(g, st); W = (o['res'] == 1).reshape(sh); Sg = W & o['got'].reshape(sh)
        U = (1 - o['fuel'] / LAY['fuel']).reshape(sh)
        print('wins', int(W.sum()), 'stars', int(Sg.sum()), 'cols N 10..45')
        for i in range(len(AR)):
            if AR[i] < int(os.environ.get('A0', 0)) or AR[i] > int(os.environ.get('A1', 9999)): continue
            print(f'{AR[i]:4d}', ''.join(('S' if Sg[i, k] else 'w') if W[i, k] else '.' for k in range(0, NF + 1)))
        b = best(W); print('base', [(r, round(float(U[np.where(AR == r[2])[0][0], r[3]]), 2)) for r in b[:8]])
        print('star', best(Sg)[:8])
    if cmd in ('gscan', 'sscan'):
        x0, x1, y0, y1, sp = (int(v) for v in sys.argv[2].split(','))
        if cmd == 'gscan':
            o = table((5000, 5000), None, trace=True); fr = o['fr']; idx = np.arange(fr.size)
        else:
            gg = P(sys.argv[3]) if len(sys.argv) > 3 else tuple(LAY['G'])
            o = table(gg, None, trace=True); fr = o['fr']; idx = np.where(o['res'] == 1)[0]
        X = np.array([t[0][idx] for t in o['tr']]); Y = np.array([t[1][idx] for t in o['tr']])
        alive = np.arange(len(o['tr']))[:, None] < (fr[idx][None, :] - L0 if os.environ.get('REL') else fr[idx][None, :])
        R = float(os.environ.get('R', 26 + S.REACH)) if cmd == 'gscan' else 16 + S.REACH
        out = []
        bA, bN = (int(v) for v in os.environ.get('BASE', '260,33').split(','))
        for x in range(x0, x1 + 1, sp):
            for y in range(y0, y1 + 1, sp):
                hit = (alive & (np.hypot(X - x, Y - y) < R)).any(0)
                M = np.zeros(fr.size, bool); M[idx[hit]] = True; M = M.reshape(sh)
                if not M.any(): continue
                if cmd == 'sscan' and M[np.where(AR == bA)[0][0], bN]: continue
                b = best(M)
                if b: out.append((b[0][0], b[0][1], b[0][2], b[0][3], int(M.sum()), (x, y)))
        out.sort(key=lambda r: (-r[0], -sum(r[1])))
        smax = int(os.environ.get("SMAX", 99999))
        for r in [r for r in out if r[4] <= smax][:30]: print(r)
