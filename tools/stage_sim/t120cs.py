# T120c Stage 78 별(t120bs 틀, N은 연료×1.35까지 — 캡슐)(t120as 틀, sim31) 칸 탐색(sim30, t119as 틀): KEY 배치의 WIN 입력(L × A × N) 궤적을 모아 24px 칸마다 별/WIN 비율·별 출발 창, 별 길의 A·N 평균(나머지와 비교).
#  좋음 = 별/WIN SLO~SHI, 별 창 ≥ 20, 행성·포대·Goal·우주선에서 떨어짐.  사용: python t119as.py
import os, sys, json, numpy as np
import sim31 as S
from t111g import circ
D = json.load(open(os.path.join(os.path.dirname(__file__), 't120c_c.json'), encoding='utf-8'))
lay = D[os.environ.get('KEY', 's7_4_0')]
if os.environ.get('FUEL'): lay = dict(lay, fuel=float(os.environ['FUEL']))
nf = int(round(lay['fuel']*60)); PER = 480; Ls = np.arange(0, PER, 10)
As = np.arange(0, 81, 2); Ns = np.arange(0, int(round(nf*1.35)) + 1)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
SLO = float(os.environ.get('SLO', 0.15)); SHI = float(os.environ.get('SHI', 0.4)); C = 24; NX, NY = 48, 27
SR = 16 + S.REACH
C = int(os.environ.get("CG", 24)); NX, NY = 1152//C, 648//C

H = []; RES = []; LL = []; AW = []; NW = []
for L in Ls:
    o = S.run(lay, AA + L, AA + NN + L, L=int(L), maxf=int(L) + 1200)
    w = np.where(o['res'] == 1)[0]
    if len(w) == 0: continue
    o2 = S.run(lay, AA[w] + L, AA[w] + NN[w] + L, L=int(L), maxf=int(L) + 1200, trace=True)
    T = np.array(o2['tr'])[:, :2, :]; fr = o2['fr'] - L
    al = np.arange(T.shape[0])[:, None] < (fr - 1)[None, :]
    gx = np.arange(NX)*C + C//2; gy = np.arange(NY)*C + C//2
    hit = np.zeros((len(w), NY, NX), bool)
    for f in range(T.shape[0]):
        m = al[f]
        if not m.any(): break
        X = T[f, 0, m]; Y = T[f, 1, m]
        dx = np.abs(X[:, None] - gx[None, :]) < SR; dy = np.abs(Y[:, None] - gy[None, :]) < SR
        cand = dy[:, :, None] & dx[:, None, :]
        ii = np.where(m)[0]
        for k in np.where(cand.any((1, 2)))[0]:
            yy, xx = np.where(cand[k]); d = np.hypot(X[k] - gx[xx], Y[k] - gy[yy]) < SR
            hit[ii[k], yy[d], xx[d]] = True
    H.append(hit.reshape(len(w), -1)); RES.append(np.zeros(len(w), bool)); LL.append(np.full(len(w), L)); AW.append(AA[w]); NW.append(NN[w])
H = np.concatenate(H); RES = np.concatenate(RES); LL = np.concatenate(LL); AW = np.concatenate(AW); NW = np.concatenate(NW); nw = (~RES).sum()
print('WIN', len(H), 'nores', int(nw), 'resc', int(RES.sum()))
out = []
rr = H[~RES].sum(0)/max(nw, 1); print("r hist", np.histogram(rr[rr > 0], bins=[0, .02, .05, .1, .2, .4, .7, .9, 1.01])[0])
for c in range(NX*NY):
    x, y = (c % NX)*C + C//2, (c//NX)*C + C//2
    s = H[~RES, c]; r = s.sum()/max(nw, 1)
    if not (SLO <= r <= SHI): continue
    if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 30 for p in lay['planets']): continue
    if any(np.hypot(x - b[0], y - b[1]) < 60 for b in lay.get('bh', [])): continue
    if np.hypot(x - lay['G'][0], y - lay['G'][1]) < 80 or np.hypot(x - lay['ship'][0], y - lay['ship'][1]) < 60: continue
    if any(np.hypot(x - t['p'][0], y - t['p'][1]) < 40 for t in lay['turret']): continue
    if not (30 < x < 1120 and 30 < y < 618): continue
    sw = circ(np.isin(Ls, LL[~RES][s]))*10
    if sw < int(os.environ.get("SW", 20)): continue
    aw = AW[~RES]; nw_ = NW[~RES]
    out.append((round(float(r), 2), sw, 'A', round(float(aw[s].mean()), 1), round(float(aw[~s].mean()), 1), 'N', round(float(nw_[s].mean()), 1), round(float(nw_[~s].mean()), 1), x, y))
out.sort(key=lambda t: -abs(t[6] - t[7]) - abs(t[3] - t[4]))
for t in out[:40]: print(t)
print("cells", len(out))
