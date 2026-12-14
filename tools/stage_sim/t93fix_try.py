# INBOX 93 바늘: 태양 S·입구 E 후보로 전체 사슬 평가(출구 X·행성 M·Goal·급유선·봉인탄은 지금 자리)
import sys, time, numpy as np, t132c_lay as T, t93fix_full as F, t93fix_exit as Xs
S = tuple(map(float, sys.argv[1].split(','))); T.SUN = dict(T.SUN, p=S)
for e in sys.argv[2:]:
    E = tuple(map(float, e.split(','))); t0 = time.time()
    P, nN1, k, V, hf = Xs.fam(E)
    sp = np.hypot(V[:, 0], V[:, 1]); ang = np.degrees(np.arctan2(V[:, 1], V[:, 0]))
    n6, mx, best = F.ev(E)
    print(S, E, 'fam', len(k), 'spd', np.round(np.percentile(sp, [10, 50, 90])), 'dir', np.round(np.percentile(ang, [10, 50, 90])), '| full run>=6', n6, 'max', mx, 'cells', len(best), round(time.time()-t0), flush=True)
