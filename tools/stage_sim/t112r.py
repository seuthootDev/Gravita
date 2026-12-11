# T112 Goal 자리 다듬기(sim28): 후보 배치(t112c CANDS)의 Goal을 ±D px(STEP)로 옮겨 가며 정확한 Goal 판정(26+REACH)으로 표를 다시 잰다.
#  궤적은 Goal 없이 한 번(trace) 돌리고 Goal 후보마다 "죽기 전 처음 닿음"으로 WIN을 셈(별 없음).
#  사용: python t112r.py <키>  → Goal마다 [창, 포대무효창, TGF무효창, WIN, 포대무효WIN, TGF무효WIN, A띠, 방치·꾹·톡 WIN] 상위.
import os, sys, numpy as np
import sim28 as S
from t111g import with_item, circ, bands
from t112g import at_L
from t112c import CANDS
PER = 240; LST = int(os.environ.get('LST', 5)); AST = int(os.environ.get('AST', 4)); NST = int(os.environ.get('NST', 2))
D = int(os.environ.get('D', 32)); STEP = int(os.environ.get('STEP', 8)); MAXF = int(os.environ.get('MAXF', 1000)); AMAX = int(os.environ.get('AMAX', 150))
GR = 26 + S.REACH


def hits(lay, Ls, AA, NN, goals, **kw):
    H = np.zeros((len(goals), len(Ls), len(AA)), bool)
    for i, L in enumerate(Ls):
        o = S.run(at_L(dict(lay, G=None, star=None), int(L)), AA, AA + NN, L=0, maxf=MAXF, trace=True, shift=int(L), **kw)
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); dead = o['fr']
        al = np.arange(len(X))[:, None] < np.where(dead > 0, dead - 1, 10**6)[None, :]
        for g, (gx, gy) in enumerate(goals):
            H[g, i] = (al & (np.hypot(X - gx, Y - gy) < GR)).any(0)
    return H


if __name__ == '__main__':
    lay, G = CANDS[sys.argv[1]]; nf = int(round(lay['fuel']*60))
    Ls = np.arange(0, PER, LST); As = np.arange(0, AMAX + 1, AST); Ns = np.unique(np.r_[np.arange(0, nf + 1, NST), nf])
    AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    goals = [(G[0] + dx, G[1] + dy) for dx in range(-D, D + 1, STEP) for dy in range(-D, D + 1, STEP)]
    H = hits(lay, Ls, AA, NN, goals).reshape(len(goals), len(Ls), len(As), len(Ns))
    Ht = hits(with_item(lay, 'turret', 0, 'ability_off'), Ls, AA, NN, goals).reshape(H.shape)
    Hg = hits(with_item(lay, 'planets', 1, 'ability_off'), Ls, AA, NN, goals).reshape(H.shape)
    rows = []
    for g in range(len(goals)):
        W = H[g]
        if not W.any(): continue
        bad = int(W[:, :, 0].sum() + W[:, 0, -1].sum() + W[:, :, 1].sum())
        wl = circ(W.any((1, 2)))*LST; wt = circ(Ht[g].any((1, 2)))*LST; wg = circ(Hg[g].any((1, 2)))*LST
        b = bands(As[W.any((0, 2))], AST)
        rows.append((wl, wt, wg, int(W.sum()), int(Ht[g].sum()), int(Hg[g].sum()), b, bad, goals[g]))
    rows = [r for r in rows if r[7] == 0 and 60 <= r[0] <= 200 and len(r[6]) == 1]
    rows.sort(key=lambda r: -(min(r[1] - r[0], 80) + min(r[2] - r[0], 80) + min(r[0], 150)/3))
    for r in rows[:15]: print(r)
