# INBOX 93: 입구 E 도착 속도 다발 요약(연료 0.4)
import os, sys, numpy as np, t132c_lay as T, t93fix_exit as Xs
if os.environ.get('SUN'): T.SUN = dict(T.SUN, p=tuple(map(float, os.environ['SUN'].split(','))))
for e in sys.argv[1:]:
    E = tuple(map(float, e.split(','))); P, nN1, k, V, hf = Xs.fam(E, n0s=(18, 22, 26))
    sp = np.hypot(V[:, 0], V[:, 1]); ang = np.degrees(np.arctan2(V[:, 1], V[:, 0]))
    print(E, len(k), 'spd', np.round(np.percentile(sp, [10, 50, 90])), 'dir', np.round(np.percentile(ang, [10, 50, 90])), 'frame', np.percentile(hf, [10, 50, 90]))
