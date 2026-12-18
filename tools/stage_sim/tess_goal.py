# INBOX 2026-12-17 14:40 테서랙트 수용 기준: 아이템 없이 본 맵 1에서 Goal에 닿는 길 = 0 (sim36, tess.goal_on 기본 켬).
# 격자 = 출발 L 0~299 × 밀기 시작 L+A(A 0~150) × 길이 N(0~본 맵 1 탱크), 걸음 STEP(기본 1). 아이템 길은 세지 않는다(사람 결정).
# 사용: STEP=1 python tess_goal.py 81 82 ...   → "<N> main1_goal <수> idle_core <L 수>/<전체> [대표 L A N]"
import sys, os, time, numpy as np
import sim36 as S   # T142d: sim36 = sim35 + 강화판 C(없으면 비트까지 같음)
from tess_items import ST, mod, m1


def check(n, step=1):
    Y = mod(n); l = m1(n, Y); TF = int(round(l['fuel']*60))
    As = np.arange(0, 151, step); Ns = np.arange(0, TF+1, 1)
    AA, NN = [g.ravel() for g in np.meshgrid(As, Ns, indexing='ij')]
    win = 0; core = 0; rep = None; Ls = range(0, 300, step)
    for L in Ls:
        r = S.run(l, L+AA, L+AA+NN, L=int(L), maxf=int(L)+1300)['res']
        w = np.flatnonzero(r == 1); win += len(w); core += int(r[0] == 17)
        if rep is None and len(w): rep = [int(L), int(AA[w[0]]), int(NN[w[0]])]
    return win, core, len(Ls), rep


if __name__ == '__main__':
    st = int(os.environ.get('STEP', 1))
    for a in sys.argv[1:]:
        t = time.time(); w, c, nL, rep = check(int(a), st)
        print('%s main1_goal %d idle_core %d/%d %s %.0fs' % (a, w, c, nL, rep or '', time.time()-t), flush=True)
