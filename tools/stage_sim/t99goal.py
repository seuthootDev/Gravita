# T99 Goal 자리 훑기: 배치 하나(env T99, G 없어도 됨)에서 Goal 후보 격자마다 1프레임 표로 WIN A 띠·화염 끔 띠·꾹·연료 부족 WIN을 센다.
#  사용: python t99goal.py x0 x1 y0 y1 [step]   출력 = 점수순 (점수, G, on 띠, off 띠, WIN, 꾹, 연료<70%)
import sys, os, numpy as np, sim23 as S
LAY = eval(os.environ['T99']); F = int(round(LAY['fuel']*60)); AMAX = int(os.environ.get('AMAX', 180))
def bands(a):
    r = np.unique(a)
    if len(r) == 0: return []
    out = []; s = p = int(r[0])
    for x in r[1:]:
        x = int(x)
        if x > p+2: out.append((s, p)); s = x
        p = x
    out.append((s, p)); return out
x0, x1, y0, y1 = map(int, sys.argv[1:5]); st = int(sys.argv[5]) if len(sys.argv) > 5 else 12
As = np.arange(0, AMAX+1, 2); lens = np.arange(0, F+1, 2); AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
o = S.run(LAY, A, A+N, L=0, maxf=int(os.environ.get('MAXF', 600)), trace=True); of = S.run(LAY, A, A+N, L=0, maxf=int(os.environ.get('MAXF', 600)), ability_on=False, trace=True)
def hits(o, gx, gy):
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    return X, Y
X, Y = hits(o, 0, 0); Xf, Yf = hits(of, 0, 0)
end = np.where(o['fr'] > 0, o['fr'], len(X)); endf = np.where(of['fr'] > 0, of['fr'], len(Xf))
fr_idx = np.arange(len(X))[:, None]
res = []
for gx in range(x0, x1+1, st):
    for gy in range(y0, y1+1, st):
        # 처음 닿는 프레임(Goal r26 + 우주선 판정 근사 REACH) — 그 전에 실패하지 않았어야
        R = 26 + S.REACH
        d = np.hypot(X-gx, Y-gy) < R; d &= fr_idx < end[None, :] - (o['res'][None, :] != 1)
        hit = d.any(0); first = np.where(hit, d.argmax(0), 10**6)
        used = np.minimum(np.clip(first - A, 0, None), N) / F
        W = hit & (used >= 0.7) & (N < F); hold = int((hit & (N >= F)).sum()); low = int((hit & (used < 0.7)).sum())
        df = np.hypot(Xf-gx, Yf-gy) < R; df &= fr_idx < endf[None, :] - (of['res'][None, :] != 1)
        hf = df.any(0); ff = np.where(hf, df.argmax(0), 10**6); uf = np.minimum(np.clip(ff - A, 0, None), N) / F
        Wf = hf & (uf >= 0.7) & (N < F)
        b = bands(A[W]); bf = bands(A[Wf])
        if not b: continue
        a0 = b[0][0]; a1 = b[-1][1]; f1 = max([e for s_, e in bf if s_ <= a1 + 2] or [a1])
        ext = f1 - a1
        sc = min(a1 - a0, 30) + min(ext, 24) - 40*(len(b) > 1) - 40*(a0 < 18) - 10*hold - low//3 - 40*(bool(bf) and bf[0][0] < a0 - 2)
        res.append((sc, (gx, gy), b, bf[:3], int(W.sum()), hold, low))
res.sort(key=lambda r: -r[0])
for r in res[:12]: print(r)
