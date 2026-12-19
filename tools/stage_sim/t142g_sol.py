# T142g 해법 고르기: 격자(4,6,2,12,3)에서 축별 띠 최소가 큰 칸 → 1f 축 훑기로 띠 가운데 맞춤(2번).
#  기본 = 좋은 승리·별 없음, 별 = 좋은 승리·별, 아이템 = 마그네타 능력 무효로만 이기는 칸.
# python t142g_sol.py <layout.json>  → 해법 [A1, B1, A2, B2] 절대 프레임 출력
import sys, json, copy, numpy as np, sim37, t142g_g as g
l = json.load(open(sys.argv[1])); st = (4, 6, 2, 12, 3)
ax, o = g.lattice(l, st); W = o['res'] == 1; Ws = g.wins(g.variant(l, 'spr_off'), st); G = g.goodmask(o, W, Ws)
lm = g.variant(l, 'mgr_off'); Wm = g.wins(lm, st)
def runlen(M, axis):
    M_ = np.moveaxis(M, axis, -1); out = np.zeros(M_.shape, int)
    for idx in np.ndindex(M_.shape[:-1]):
        row = M_[idx]; x = 0; n = len(row)
        while x < n:
            if row[x]:
                y = x
                while y < n and row[y]: y += 1
                out[idx + (slice(x, y),)] = y - x; x = y
            else: x += 1
    return np.moveaxis(out, -1, axis)
def ok(lay, v, want):  # v = (L, a1, n1, gap, n2)
    L, a1, n1, gg, n2 = v; A = L + a1; B = A + n1; A2 = B + gg
    q = sim37.run(lay, [A], [B], A2=[A2], B2=[A2 + n2], L=L, maxf=L + 1500)
    if q['res'][0] != 1: return False
    if want == 'base': return not q['got'][0] and q['sprite_f'][0] > 0
    if want == 'star': return bool(q['got'][0])
    return True
def band(lay, v, k, want, lim=60):
    lo = 0
    while lo < lim and ok(lay, tuple(x - (lo + 1 if i == k else 0) for i, x in enumerate(v)), want) and v[k] - lo - 1 >= 0: lo += 1
    hi = 0
    while hi < lim and ok(lay, tuple(x + (hi + 1 if i == k else 0) for i, x in enumerate(v)), want): hi += 1
    return lo, hi
def pick(M, lay, want, name):
    R = runlen(M, 0)
    for a_ in range(1, 5): R = np.minimum(R, runlen(M, a_))
    c = np.unravel_index(np.argmax(R), R.shape); v = [int(ax[i][c[i]]) for i in range(5)]
    for _ in range(2):
        for k in range(5):
            lo, hi = band(lay, tuple(v), k, want); v[k] += (hi - lo)//2
    bs = [band(lay, tuple(v), k, want) for k in range(5)]
    L, a1, n1, gg, n2 = v; A = L + a1; B = A + n1; A2 = B + gg
    q = sim37.run(lay, [A], [B], A2=[A2], B2=[A2 + n2], L=L, maxf=L + 1500)
    print(name, 'L', L, 'sol', [A, B, A2, A2 + n2], 'bands(lo,hi) L/a1/N1/gap/N2', bs, 'fr', int(q['fr'][0]), 'fuel_left', round(float(q['fuel'][0]), 3),
          'used', round(float(q['used'][0]), 3), 'got', bool(q['got'][0]), 'spr', int(q['sprite_f'][0]), 'heat', round(float(q['peak_heat'][0]), 2), flush=True)
pick(G & ~o['got'], l, 'base', 'base')
pick(G & o['got'], l, 'star', 'star')
pick(Wm & ~W, lm, 'item', 'item(mgr_off)')
