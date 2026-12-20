# T147a 생성 + 견고 거르기: gen(r) → 위험 없는 L=0 고운 격자(A1 3·N1 2·G 6·N2 2)의 좋은 승리 EDT 깊이(프레임) → 깊이 ≥ DMIN만 evals.
# python t147a_g2.py <seed> <secs> → t147a_g2_<seed>.json  (PER=120 권장, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, numpy as np, sim40, t147a_g as S
from scipy.ndimage import distance_transform_edt
ST = (3, 2, 6, 2)
def fine(l):
    l = copy.deepcopy(l); l['turret'] = []; l['ast'] = []
    tk = int(np.ceil(l['fuel']*60)) + 2
    ax = (np.arange(0, 120, ST[0]), np.arange(0, tk + 1, ST[1]), np.arange(0, 300, ST[2]), np.arange(0, int(tk*0.7) + 2, ST[3]))
    g = np.meshgrid(*ax, indexing='ij'); a1, n1, gg, n2 = (x.ravel() for x in g); sh = tuple(len(x) for x in ax)
    A = a1; B = A + n1; A2 = B + gg; B2 = A2 + n2
    q = sim40.run(l, A, B, A2=A2, B2=B2, L=0, maxf=S.MAXF)
    R = lambda k: np.asarray(q[k]).reshape(sh)
    W = R('res') == 1; good = W & (R('jet_f') > 0) & (R('charge_f') >= 0) & (R('frost_f') > 0) & ~W[:, :, :, :1] & ~W[:, :1]
    good[:, -2:] = False  # 꾹(탱크 끝) 칸은 빼고
    if not good.any(): return 0.0, 0
    d = distance_transform_edt(np.pad(good, 1), sampling=ST); return float(d.max()), int(good.sum())
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; n = 0; m = 0
    DMIN = float(os.environ.get('DMIN', 6))
    while time.time() - t0 < secs:
        l = S.gen(r)
        if not l: continue
        n += 1; d, gc = fine(l); print('fine', d, gc, flush=True)
        if d < DMIN: continue
        m += 1; s = S.evals(l)
        if not s: continue
        s['fd'] = d; s['fg'] = gc; print(s, flush=True)
        best.append((s, l)); best.sort(key=lambda o: -(o[0]['fd'] * (1 if o[0]['Lw'] <= 0.4 else 0.5))); json.dump(best[:12], open(f't147a_g2_{seed}.json', 'w'), default=float)
    print('gen', n, 'deep', m, 'sec', round(time.time() - t0), S.FAIL)
