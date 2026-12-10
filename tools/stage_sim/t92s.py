# T92 배치 묶음 탐색: 블루 고정(출발 직선 옆, 끄면 충돌) + 기준 경로를 따라 마그네타(Small/Medium, 바깥 꺾임 spin)를 놓고
#  t92cov 점수(Goal 칸: 창 60~250, 방치·끔 제외, 바로 밀기(A 0) WIN 0)에서 좋은 A 수(10프레임 칸)가 가장 많은 칸을 보고.
#  사용: python t92s.py <v> <off> <dir> <sy> <MC> <i0> <i1>
import os, sys, json, numpy as np
from sim20 import run
from t92g import with_phase, with_item
C = 12; NX, NY = 96, 54; R = 44.0; k = int(np.ceil(R/C))
DISK = [(dy, dx) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if np.hypot(dx, dy)*C <= R]
LST = 10; Ls = np.arange(0, 300, LST); As = np.arange(0, 131, 10); NST = 4


def cover(lay, Ls, AA, NN):
    M = np.zeros((len(Ls), len(AA), NY*NX), bool)
    for i, L in enumerate(Ls):
        o = run(dict(with_phase(lay, L), G=None, star=None), AA, AA + NN, L=0, maxf=800, trace=True)
        V = np.zeros((len(AA), NY, NX), bool); dead = o['fr']
        for f, (x, y, *_) in enumerate(o['tr']):
            alive = (dead == 0) | (f < dead - 1)
            ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C); idx = np.where(ins)[0]
            V[idx, (y[idx]//C).astype(int), (x[idx]//C).astype(int)] = True
        D = np.zeros_like(V)
        for dy, dx in DISK: D |= np.roll(np.roll(V, dy, 1), dx, 2)
        M[i] = D.reshape(len(AA), -1)
    return M


def score(lay):
    NF = int(round(lay['fuel']*60)); Ns = np.arange(0, NF + 1, NST)
    AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    M = cover(lay, Ls, AA, NN).reshape(len(Ls), len(As), len(Ns), -1)
    OFF = cover(with_item(lay, 0, 'ability_off'), Ls[::5], AA, NN).any((0, 1)) | cover(with_item(lay, 1, 'ability_off'), Ls[::5], AA, NN).any((0, 1))
    idle = M[:, :, 0, :].any((0, 1))
    cur = np.zeros((len(Ls), len(As), M.shape[3]), int); mx = cur.copy()
    for j in range(len(Ns)): cur = np.where(M[:, :, j, :], cur + 1, 0); mx = np.maximum(mx, cur)
    goodLA = (mx*NST >= 28) | M[:, :, -1, :]; goodL = goodLA.any(1)
    g2 = np.concatenate([goodL, goodL]); best = np.zeros(M.shape[3], int); r = np.zeros(M.shape[3], int)
    for i in range(len(g2)): r = np.where(g2[i], r + 1, 0); best = np.maximum(best, r)
    best = np.minimum(best, len(Ls))*LST
    a0 = M[:, 0, 1:, :].any((0, 1)); nA = goodLA.any(0).sum(0)
    out = []
    for c in range(M.shape[3]):
        x, y = (c % NX)*C + 6, (c//NX)*C + 6
        if not (70 < x < 1080 and 70 < y < 470) or (x < 380 and y < 130): continue
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < 120 for p in lay['planets']): continue
        if idle[c] or OFF[c] or a0[c] or not (60 <= best[c] <= 250): continue
        out.append((int(nA[c]), int(best[c]), x, y))
    out.sort(reverse=True)
    return out[:3]


if __name__ == '__main__':
    v, off, dr, sy, MC, i0, i1 = [int(a) for a in sys.argv[1:8]]
    bl = dict(p=(340, sy - off), cls=0, ab='blue', dir=dr)
    base = dict(ship=(100, sy), v0=(v, 0), fuel=1.0, planets=[bl])
    o = run(base, [0], [0], L=0, maxf=600, trace=True); P = np.array([(t[0][0], t[1][0]) for t in o['tr']])
    for i in range(i0, min(i1, len(P) - 5), 8):
        if not (430 < P[i, 0] < 760 and 120 < P[i, 1] < 420): continue
        t = P[i+1] - P[i-1]; t /= np.hypot(*t); nrm = np.array([-t[1], t[0]])*-1
        for dist in ((50, 60, 70) if MC == 0 else (60, 70, 80, 90)):
            mp = P[i] + nrm*dist
            mg = dict(p=(round(mp[0]), round(mp[1])), cls=MC, ab='magnetar', spin=1, phase=0.0)
            lay = dict(base, planets=[mg, bl]); s = score(lay)
            if s: print(s, json.dumps(lay), flush=True)
