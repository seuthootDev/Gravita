# T128d 본 맵 1: 주황 블랙홀 자리 탐색. 방치는 코어에 못 닿고, 밀기 N1(하한 ≥ NLO)로 닿는 자리.
# 사용: python t128dh.py <seed> <초>  /  python t128dh.py tab x y
import sys, time, json, numpy as np
import sim33, t128d_lay as Y
F1 = int(round(Y.TESS_FUEL*60)); AS = np.arange(0, 201, 8); NS = np.arange(1, F1+1)
NLO = 8


def table(oh, L=0):
    lay = Y.main1(oh=oh, room_on=False)
    AA, NN = [g.ravel() for g in np.meshgrid(AS, NS, indexing='ij')]
    o = sim33.run(lay, np.r_[0, L+AA], np.r_[0, L+AA+NN], L=L, maxf=L+600)
    r = o['res']; ok = (r == 17) & (o['core_f'] <= L + 300); return 17 if r[0] == 17 else int(r[0]), ok[1:].reshape(len(AS), len(NS)), o


def ok(oh):
    p = np.array(oh)
    if not (80 < p[0] < 1072 and 80 < p[1] < 568): return False
    if np.hypot(*(p-np.array(Y.SHIP))) < 260 or np.hypot(*(p-np.array(Y.PM['p']))) < 150: return False
    if np.hypot(*(p-np.array(Y.REFL['p']))) < 130 or np.hypot(*(p-np.array(Y.G))) < 120: return False
    return True


if __name__ == '__main__':
    if sys.argv[1] == 'tab':
        idle, T, o = table((float(sys.argv[2]), float(sys.argv[3])))
        print('idle', idle)
        for i, a in enumerate(AS): print('A%3d' % a, ''.join('#' if v else '.' for v in T[i]))
        sys.exit()
    rng = np.random.default_rng(int(sys.argv[1])); t0 = time.time(); k = 0
    while time.time() - t0 < float(sys.argv[2]):
        oh = (round(float(rng.uniform(80, 1072)), 1), round(float(rng.uniform(80, 568)), 1))
        if not ok(oh): continue
        k += 1; idle, T, _ = table(oh)
        if idle == 17 or T.sum() < 25: continue
        lo = [NS[t].min() for t in T if t.any()]
        if min(lo) < NLO: continue
        print('HIT', int(T.sum()), 'lo', min(lo), 'rows', sum(1 for t in T if t.any()), 'idle', idle, json.dumps(oh), flush=True)
    print('tried', k)
