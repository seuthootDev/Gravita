# T132s Stage 59 별 해법 여유 폭(별 A0 5f · N0 3f, 엔진 A × N 지도에서 N 폭 최대 4f) 넓히기 — 별 자리 옮기기.
#  A = 출발 뒤 밀기 시작(엔진 A − 100), N = 길이. L = 100 고정(자이언트 위상 트릭 at_L).
#  python t132s59.py chk [x,y]       저장 해법 sim (엔진: 기본 [170,197] WIN, 별 [170,194] 별 WIN)
#  python t132s59.py map [x,y]       A 50~90 × N 12~30 별/WIN 지도
#  python t132s59.py scan x0,x1,y0,y1,step   궤적에서 별 자리마다 (A 폭, N 폭) 최소 최대 칸
import sys, os, numpy as np
from sim23 import run, REACH
LAY = {"fuel":0.5,"ship":[941,374],"v0":[122,128],"planets":[{"cls":1,"p":[278,474]},{"cls":0,"p":[389,185],"ab":"giant","dir":136,"phase":3.53}],"G":[516,420],"star":[465,470],"worm":[{"p":[1030,467],"partner":1,"off":[0,0]},{"p":[179,173],"partner":0,"off":[0,0]}]}
L0 = 100
AR = np.arange(0, 141); NR = np.arange(0, 31)
def at_L(lay, L):
    pl = [dict(p) for p in lay['planets']]
    for p in pl:
        if p.get('ab') == 'giant': p['phase'] = round(p['phase'] + L/60.0, 4)
    return dict(lay, planets=pl)
def lay(st): return at_L(dict(LAY, star=list(st) if st else None), L0)
def table(st, trace=False):
    A, N = (x.ravel() for x in np.meshgrid(AR, NR, indexing='ij'))
    return run(lay(st), A, A + N, L=0, maxf=900, trace=trace)
def run_(f, cap=8):
    n = 1
    for sg in (1, -1):
        for s in range(1, cap + 1):
            if f(sg * s): n += 1
            else: break
    return n
def best(St, nlo=21, nhi=30):
    res = []
    for i, k in zip(*np.where(St)):
        if not (nlo <= NR[k] <= nhi): continue
        at = lambda a, b: 0 <= a < St.shape[0] and 0 <= b < St.shape[1] and St[a, b]
        w = (run_(lambda s: at(i + s, k)), run_(lambda s: at(i, k + s)))
        res.append((min(w), w, int(AR[i]) + L0, int(NR[k])))
    res.sort(key=lambda r: (-r[0], -sum(r[1])))
    return res
sh = (len(AR), len(NR))
if __name__ == '__main__':
    cmd = sys.argv[1]
    st = tuple(int(v) for v in sys.argv[2].split(',')) if cmd in ('chk', 'map') and len(sys.argv) > 2 else (465, 470)
    if cmd == 'chk':
        for a, b in ((70, 97), (70, 94), (0, 0)):
            o = run(lay(st), np.array([a]), np.array([b]), L=0, maxf=900); print((a + L0, b + L0), int(o['res'][0]), int(o['fr'][0]) + L0, bool(o['got'][0]))
    if cmd == 'map':
        o = table(st); W = (o['res'] == 1).reshape(sh); S = W & o['got'].reshape(sh)
        print('wins', int(W.sum()), 'stars', int(S.sum()), 'base star', bool(S[70, 27]))
        for i in range(int(os.environ.get('A0', 50)), int(os.environ.get('A1', 91))): print(f'{AR[i]+L0:4d}', ''.join(('S' if S[i, k] else 'w') if W[i, k] else '.' for k in range(12, 31)))
        for r in best(S)[:8]: print(r)
    if cmd == 'scan':
        x0, x1, y0, y1, sp = (int(v) for v in sys.argv[2].split(','))
        o = table(None, trace=True); W = o['res'] == 1; fr = o['fr']; idx = np.where(W)[0]
        X = np.array([t[0][idx] for t in o['tr']]); Y = np.array([t[1][idx] for t in o['tr']])
        alive = np.arange(len(o['tr']))[:, None] < fr[idx][None, :]
        out = []
        for x in range(x0, x1 + 1, sp):
            for y in range(y0, y1 + 1, sp):
                g = (alive & (np.hypot(X - x, Y - y) < 16 + REACH)).any(0)
                S = np.zeros(W.size, bool); S[idx[g]] = True; S = S.reshape(sh)
                if S[70, 27] or not S.any(): continue
                b = best(S)
                if b: out.append((b[0][0], b[0][1], b[0][2], b[0][3], round(S.sum() / W.sum(), 3), (x, y)))
        out.sort(key=lambda r: (-r[0], -sum(r[1])))
        print('WIN', int(W.sum()))
        rmax = float(os.environ.get('RMAX', 1))
        for r in [r for r in out if r[4] <= rmax][:30]: print(r)
