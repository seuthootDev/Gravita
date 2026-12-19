# T142g 1f 띠 탐색: 격자 좋은 칸 표본마다 다섯 축(L·a1·N1·gap·N2)을 ±W 1f로 훑어 이어진 띠 길이 → 최소 띠가 큰 칸.
# python t142g_rb.py <layout.json> <base|star|item> <secs> [W=9]
import sys, os, json, time, numpy as np, sim37, t142g_g as g
l = json.load(open(sys.argv[1])); want = sys.argv[2]; secs = float(sys.argv[3]); Wd = int(os.environ.get('W', 9)); t0 = time.time()
st = (4, 6, 2, 12, 3)
lay = g.variant(l, 'mgr_off') if want == 'item' else l
ax, o = g.lattice(lay, st); W = o['res'] == 1
if want == 'item': M = W & ~g.wins(l, st)
else:
    Ws = g.wins(g.variant(l, 'spr_off'), st); M = g.goodmask(o, W, Ws) & (o['got'] if want == 'star' else ~o['got'])
idx = np.argwhere(M); r = np.random.default_rng(int(os.environ.get('SEED', 0))); print('cells', len(idx), flush=True)
def okv(L, a1, n1, gg, n2):
    a1, n1, gg, n2 = np.broadcast_arrays(*(np.atleast_1d(x) for x in (a1, n1, gg, n2))); A = L + a1; B = A + n1; A2 = B + gg
    q = sim37.run(lay, A, B, A2=A2, B2=A2 + n2, L=int(L), maxf=int(L) + 1500)
    w = q['res'] == 1
    if want == 'base': w &= (~q['got']) & (q['sprite_f'] > 0)
    if want == 'star': w &= q['got']
    return w
def run_(arr, c):
    lo = 0
    while c - lo - 1 >= 0 and arr[c - lo - 1]: lo += 1
    hi = 0
    while c + hi + 1 < len(arr) and arr[c + hi + 1]: hi += 1
    return lo, hi
best = []
E = np.arange(-8, 9)
def anyw(L, a1, n1, gg, n2): return okv(L, a1, n1, gg, n2)
for j in r.permutation(len(idx)):
    if time.time() - t0 > secs: break
    v = [int(ax[k][idx[j][k]]) for k in range(5)]; L0, a10, n10, g0, n20 = v
    d = np.arange(-Wd, Wd + 1); dd, ee = (x.ravel() for x in np.meshgrid(d, E, indexing='ij'))
    # A1(= gap) · N1(= n2): 고정
    bg = run_(anyw(L0, a10, n10, np.maximum(g0 + d, 0), n20), Wd); bn2 = run_(anyw(L0, a10, n10, g0, np.maximum(n20 + d, 0)), Wd)
    # A0: a1 + d(뒤 함께), A1 다시 맞춤 = gap + e
    w = anyw(L0, np.maximum(a10 + dd, 0), n10, np.maximum(g0 + ee, 0), n20).reshape(len(d), len(E)).any(axis=1); ba = run_(w, Wd)
    # N0: n1 + d(뒤 함께), A1 다시 맞춤
    w = anyw(L0, a10, np.maximum(n10 + dd, 0), np.maximum(g0 + ee, 0), n20).reshape(len(d), len(E)).any(axis=1); bn = run_(w, Wd)
    if min(sum(bg), sum(bn2), sum(ba), sum(bn)) < 4: continue
    # L: 전부 d, A0 다시 맞춤 = a1 + e
    w = np.array([anyw(int(L0 + x), np.maximum(a10 + E, 0), n10, g0, n20).any() if L0 + x >= 0 else False for x in d]); bl = run_(w, Wd)
    bands = [bl, ba, bn, bg, bn2]
    m = min(a + b + 1 for a, b in bands); best.append((m, v, bands)); best.sort(key=lambda x: -x[0])
    if m >= 6: print(m, v, bands, flush=True)
print('best', best[:5])
json.dump([(int(m), v, b) for m, v, b in best[:20]], open('t142g_rb_%s.json' % want, 'w'))
