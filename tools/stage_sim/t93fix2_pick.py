# INBOX 93: 캡슐 필요 칸에서 기준 해법 고르기 — 띠 재고 가운데로 옮기기 2번, 급유선 끔이면 지는지, 점수 = min 띠(L a n1 c n2)
import sys, time, json, numpy as np, t93fix2_win as Wn, t132c_lay as T
src = open('t93fix2_grid.py', encoding='utf-8').read(); exec('def runs' + src.split('def runs')[1].split('R = ')[0])
Wn.setup(); N0 = np.arange(10, 36); A = np.arange(170, 330); N1 = np.arange(4, 64); t0 = time.time(); out = []
VARS = ('L', 'a', 'n1', 'c', 'n2')
def bands(b): return {v: Wn.band(b, v, R=30) for v in VARS}
def tk_need(b):
    tk = T.TANKER; T.TANKER = None; r = Wn.play(**b); T.TANKER = tk; return not ((r['res'][0] == 1) & (r['warped'][0] == 1))
for tag in sys.argv[1:]:
    L, c, n2 = map(int, tag.split('_')); on = np.load(f'_t93g_{tag}.npy'); off = np.load(f'_t93gx_{tag}.npy'); need = on & ~off
    R = [runs(on, ax) for ax in range(3)]; m = np.where(need, np.minimum(R[1], R[2]), 0)
    for f in np.argsort(-m.ravel())[:25]:
        if time.time()-t0 > 250: break
        i, j, k = np.unravel_index(f, m.shape); b = dict(L=L, n0=int(N0[i]), a=int(A[j]), n1=int(N1[k]), c=c, n2=n2)
        for it in range(3):
            bd = bands(b)
            if any(v[0] == 0 for v in bd.values()): break
            sc = min(v[0] for v in bd.values()); need_ = tk_need(b); out.append((sc if need_ else -1, dict(b), {k_: v[0] for k_, v in bd.items()}))
            nb = dict(b)
            for v, (w, lo, hi) in bd.items(): nb[v] = (lo+hi)//2 if v != 'n2' else max(b['n2'], lo+12)
            if nb == b: break
            b = nb
out.sort(key=lambda x: -x[0])
for o in out[:10]: print(o)
print(round(time.time()-t0))
