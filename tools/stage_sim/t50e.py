# T50 배치 정밀 평가(시뮬 프레임, 출발 0): 첫 추진 (A1 0..120 step 6, N1 Nsat..F-12 step 3) → 튕김 + d(0..200 step 2) 뒤 남은 연료 끝까지 꾹.
#  WIN 수·별·연료·비행, 끔(자기장 → 보통 행성 · 반사판 · 화염 P1 제거 · 자기장 행성 제거 · 화염 능력만 끔(참고)), 한 번 밀기 WIN(A 0..299 × N 0..F), 방치.
#  사용: python t50e.py <t50lays 이름> [Gx Gy]
import sys, numpy as np, sim12 as S
from t50lays import *
MAXF = 2400


def nsat(lay): return int(np.ceil((lay['vmax']-np.hypot(*lay['v0']))/S.TH*60))


def rows(lay, a_step=6, n_step=3, d_step=2, dmax=200):
    F = int(round(lay['fuel']*60)); ns = nsat(lay)
    AA, NN = np.meshgrid(np.arange(0, 121, a_step), np.arange(ns, F-11, n_step), indexing='ij'); A = AA.ravel(); N = NN.ravel()
    bf = S.run(lay, A, A+N, maxf=MAXF)['bounce_f']; ok = bf >= 0
    return np.array([(a, n, b+d, d) for a, n, b in zip(A[ok], N[ok], bf[ok]) for d in range(0, dmax, d_step)]), F, ns


def runrows(lay, R, F, **kw):
    out = {k: np.zeros(len(R)) for k in ('res', 'fr', 'got', 'used', 'heat')}
    for s in range(0, len(R), 20000):
        r = R[s:s+20000]; o = S.run(lay, r[:, 0], r[:, 0]+r[:, 1], A2=r[:, 2], B2=r[:, 2]+(F-r[:, 1]), maxf=MAXF, **kw)
        for k, v in (('res', o['res']), ('fr', o['fr']), ('got', o['got']), ('used', o['used']), ('heat', o['peak_heat'])): out[k][s:s+20000] = v
    return out


def offs(lay):
    P1, M = lay['planets']; Mq = {k: v for k, v in M.items() if k not in ('ab', 'spin')}
    return (('mag->plain', dict(lay, planets=[P1, Mq]), {}), ('refl off', lay, dict(refl_on=False)),
            ('no P1', dict(lay, planets=[M]), {}), ('no M', dict(lay, planets=[P1]), {}), ('fire off(info)', dict(lay, planets=[{k: v for k, v in P1.items() if k != 'ab'}, M]), {}))


if __name__ == '__main__':
    lay = dict(eval(sys.argv[1]))
    if len(sys.argv) > 3: lay['G'] = (int(sys.argv[2]), int(sys.argv[3]))
    R, F, ns = rows(lay); o = runrows(lay, R, F); W = o['res'] == 1
    print('F', F, 'nsat', ns, 'rows', len(R), 'WIN', W.sum(), '(%.0f%%)' % (100*W.mean()), 'flight max s', o['fr'][W].max()/60 if W.any() else 0,
          'used<0.7', (W & (o['used'] < 0.7)).sum(), 'peak heat WIN max', o['heat'][W].max() if W.any() else 0)
    print('res counts', np.bincount(o['res'].astype(int), minlength=9))
    for k, l, kw in offs(lay): print('  %-15s WIN %d' % (k, (runrows(l, R, F, **kw)['res'] == 1).sum()))
    AA, NN = np.meshgrid(np.arange(0, 300), np.arange(0, F+1), indexing='ij'); sg = S.run(lay, AA.ravel(), AA.ravel()+NN.ravel(), maxf=MAXF)
    sw = sg['res'] == 1
    print('one push WIN', sw.sum(), 'of', sw.size, ' N of those', sorted(set(NN.ravel()[sw].tolist()))[:20], 'idle', S.run(lay, [0], [0], maxf=MAXF)['res'])
    for a in np.unique(R[:, 0])[::2]:
        for n in np.unique(R[:, 1])[::3]:
            m = (R[:, 0] == a) & (R[:, 1] == n); d = R[m, 3]; w = W[m]
            runs = []; cur = None
            for dd, ww in zip(d, w):
                if ww: cur = [dd, dd] if cur is None else [cur[0], dd]
                elif cur: runs.append(tuple(cur)); cur = None
            if cur: runs.append(tuple(cur))
            print('A1 %3d N1 %3d  d WIN runs %s' % (a, n, runs[:4]))
