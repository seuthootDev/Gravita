# T132s Stage 53 별 해법 여유 폭(별 A0 4f, 해법만으론 최대 5f) 넓히기 — 별 자리 옮기기.
#  A = 출발 뒤 밀기 시작(엔진 A − 120), N = 길이. 엔진은 L에 무관(확인).
#  python t132s53.py chk [x,y]        저장 해법 sim (엔진: 기본 [130,157] WIN, 별 [230,258] 별 WIN)
#  python t132s53.py map [x,y]        A 90~125 × N 18~30 별/WIN 지도
#  python t132s53.py scan x0,x1,y0,y1,step   궤적에서 별 자리마다 (A 폭, N 폭) 최소 최대 칸
import sys, json, numpy as np
import os
if os.environ.get('S23'): sys.modules['sim20'] = __import__('sim23')
from sim20 import run, REACH
LAY = {"fuel":0.5,"ship":[90,198],"v0":[113,0],"planets":[{"cls":0,"p":[401,105],"ab":"magnetar","spin":1,"phase":3.7},{"cls":0,"p":[551,386],"ab":"mag","spin":-1}],"G":[760,320],"star":[462,174]}
AR = np.arange(0, 160); NR = np.arange(0, 31)
from t92g import with_phase
def lay(st): return with_phase(dict(LAY, star=list(st) if st else None), 120)
def table(st, trace=False):
    A, N = (x.ravel() for x in np.meshgrid(AR, NR, indexing='ij'))
    o = run(lay(st), A, A + N, L=0, maxf=900, trace=trace)
    return o
def run_(f, cap=8):
    n = 1
    for sg in (1, -1):
        for s in range(1, cap + 1):
            if f(sg * s): n += 1
            else: break
    return n
def best(St, nlo=21, nhi=28):
    res = []
    for i, k in zip(*np.where(St)):
        if not (nlo <= NR[k] <= nhi): continue
        at = lambda a, b: 0 <= a < St.shape[0] and 0 <= b < St.shape[1] and St[a, b]
        w = (run_(lambda s: at(i + s, k)), run_(lambda s: at(i, k + s)))
        res.append((min(w), w, int(AR[i]), int(NR[k])))
    res.sort(key=lambda r: (-r[0], -sum(r[1])))
    return res
sh = (len(AR), len(NR))
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'chk':
        st = tuple(int(v) for v in sys.argv[2].split(',')) if len(sys.argv) > 2 else (462, 174)
        for a, b in ((10, 37), (110, 138), (0, 0)):
            o = run(lay(st), np.array([a]), np.array([b]), L=0, maxf=900); print((a, b), int(o['res'][0]), int(o['fr'][0]) + 120, bool(o['got'][0]))
    if cmd == 'map':
        st = tuple(int(v) for v in sys.argv[2].split(',')) if len(sys.argv) > 2 else (462, 174)
        o = table(st); W = (o['res'] == 1).reshape(sh); S = W & o['got'].reshape(sh)
        print('wins', int(W.sum()), 'stars', int(S.sum()), 'base star', bool(S[10, 27]))
        for i in range(int(os.environ.get('A0', 90)), int(os.environ.get('A1', 126))): print(f'{AR[i]+120:4d}', ''.join(('S' if S[i, k] else 'w') if W[i, k] else '.' for k in range(14, 31)))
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
                if S[10, 27] or not S.any(): continue
                b = best(S)
                if b: out.append((b[0][0], b[0][1], b[0][2], b[0][3], round(S.sum() / W.sum(), 3), (x, y)))
        out.sort(key=lambda r: (-r[0], -sum(r[1])))
        print('WIN', int(W.sum()))
        rmax = float(os.environ.get('RMAX', 1))
        for r in [r for r in out if r[4] <= rmax][:30]: print(r)
