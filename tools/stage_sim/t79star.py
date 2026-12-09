# T79 Stage 45 별 칸: WIN 계획이 Goal 전에 별 먹는 거리(34) 안으로 지나는 24px 칸 중심마다 별 L 창(그 칸을 지나는 WIN 계획이 있는 L의 원형 연속)과 별/WIN.
#  거름: 별/WIN ≤ 0.5, 별 L 창 ≥ 20, 저장 기본 해법(env SOL="L,N1,N2")이 안 지나는 칸, 행성 몸체·Goal에서 떨어진 칸.
#  사용: python t79star.py   (env T79 = 배치, LS = L 간격)
import os, numpy as np
from t79c import LAY, lay_at, go, grid, circ, BF
from sim18 import run
C = 24; NX, NY = 58, 31


def vis(lay, Ls, P):
    out = []; win = []
    for L in Ls:
        o = go_tr(lay_at(lay, L), P[:, 0], P[:, 1])
        V = np.zeros((len(P), NX*NY), bool); dead = o['fr']
        for k, (x, y, *_) in enumerate(o['tr']):
            alive = (dead == 0) | (k < dead - 1)
            cx0 = np.floor(x / C).astype(int); cy0 = np.floor(y / C).astype(int)
            for dx in range(-2, 3):
                for dy in range(-2, 3):  # 별 먹는 거리 = 16 + Reach 18 = 34 안의 칸 중심
                    cx = cx0 + dx; cy = cy0 + dy
                    ins = alive & (cx >= 0) & (cx < NX) & (cy >= 0) & (cy < NY) & (np.hypot(cx*C + 12 - x, cy*C + 12 - y) < 34)
                    idx = np.where(ins)[0]; V[idx, cy[idx]*NX + cx[idx]] = True
        out.append(V); win.append(o['res'] == 1)
    return np.array(out), np.array(win)


def go_tr(l2, n1, n2):
    A = np.full(len(n1), BF); o1 = run(l2, A, BF + n1, L=0, maxf=1500)
    cf = o1['charge_f']; A2 = np.where(cf >= 0, cf + 1, 10**6)
    return run(l2, A, BF + n1, L=0, A2=A2, B2=A2 + n2, maxf=1500, trace=True)


if __name__ == '__main__':
    LS = int(os.environ.get('LS', 4)); Ls = np.arange(0, 180, LS); P = grid(LAY)
    V, Wn = vis(LAY, Ls, P)
    SW = V & Wn[:, :, None]  # (L, plan, cell) WIN 계획이 지남
    nwin = Wn.sum()
    sl, n1, n2 = map(int, os.environ.get('SOL', '124,30,10').split(','))
    vs, _ = vis(LAY, [sl], np.array([[n1, n2]])); sol_cells = vs[0, 0]
    hold = np.array([[int(LAY['fuel']*60), int(LAY['fuel']*18)]]); vh, _ = vis(LAY, [sl], hold)
    gx, gy = LAY['G']; px, py = LAY['planets'][0]['p']; res = []
    for c in range(NX*NY):
        cx = c % NX*C + 12; cy = c // NX*C + 12
        if sol_cells[c] or vh[0, 0, c] or np.hypot(cx-gx, cy-gy) < 80 or np.hypot(cx-px, cy-py) < 90 or cx < 760: continue
        per = SW[:, :, c].sum(1); tot = per.sum()
        if tot == 0 or tot > 0.5*nwin: continue
        w, span = circ(per >= 1, Ls, LS)
        if w >= 20: res.append((w, round(tot/nwin, 3), cx, cy, span))
    for r in sorted(res, reverse=True)[:15]: print(r)
