# T142c 해법(t142b_sol 틀): 좋은 칸 = 밀기 둘 다 필요, 띠 = 다섯 조작 ±8 연속 WIN 최솟값. python t142c_sol.py <json>[:i] [variant|-] [star x,y]
#  "그 값을 품는 연속 WIN 띠"(Robust.gd fixed 식: 뒤 밀기 함께 이동, 탱크가 빈 뒤 늘린 칸은 멈춤)의 최솟값이 가장 큰 칸.
# PER=240 python t142a_sol.py <json> [variant|-] [star x,y]  → 출력 L A1 N1 G N2 + 밀기 프레임
import sys, os, json, numpy as np, sim36, t142c_g as S
fn, _, ix = sys.argv[1].partition(':'); l = json.load(open(fn))
if ix: l = l[int(ix)][1]
if len(sys.argv) > 2 and sys.argv[2] != '-': l = S.variant(l, sys.argv[2])
STAR = len(sys.argv) > 3
if STAR: l['star'] = tuple(map(float, sys.argv[3].split(',')))
st = tuple(int(x) for x in os.environ.get("ST", "4,6,3,12,3").split(",")); ax, o = S.lattice(l, st); W = o['res'] == 1

good = S.need2(W)
if STAR: good = (W & o['got']) if os.environ.get('ANYW') else (good & o['got'])
good[:, :, ax[2] > int(os.environ.get('NMAX1', 999))] = False
good[ax[0] > int(os.environ.get('LMAX', 999))] = False
good[ax[0] < int(os.environ.get('LMIN', 0))] = False
idx = np.argwhere(good); print('good cells', len(idx), 'star' if STAR else '')
C = np.array([[ax[k][i[k]] for k in range(5)] for i in idx])  # L A1 N1 G N2
D = np.arange(-8, 9)
def runs(P):  # P: (m,5) → res, fuel_left, got
    P = np.asarray(P); L = P[:, 0]; A = L + P[:, 1]; B = A + P[:, 2]; A2 = B + P[:, 3]; B2 = A2 + P[:, 4]
    out = np.zeros(len(P), np.int8); fu = np.zeros(len(P)); gt = np.zeros(len(P), bool)
    for Lv in np.unique(L):
        m = L == Lv; q = sim36.run(l, A[m], B[m], A2=A2[m], B2=B2[m], L=int(Lv), maxf=int(Lv) + 1800)
        out[m] = q['res']; fu[m] = q['fuel']; gt[m] = q['got']
    return out, fu, gt
def band(c):
    w = []
    for k in range(5):
        P = np.repeat(c[None], len(D), 0); P[:, k] += D
        ok = (P >= 0).all(1)
        if k == 0: P[:, 0] %= S.PER(l)
        r_, fu, gt = runs(P); win = (r_ == 1) & ok & (gt if STAR else True)
        if k in (2, 4):  # 탱크가 빈 뒤 늘린 칸은 셈 안 함(멈춤)
            for j in range(9, len(D)):
                if fu[j - 1] <= 1e-9: win[j:] = False; break
        j0 = 8; a = j0; b = j0
        if not win[j0]: w.append(0); continue
        while a > 0 and win[a - 1]: a -= 1
        while b < len(D) - 1 and win[b + 1]: b += 1
        w.append(b - a + 1)
    return w
# 후보: 좋은 칸 중 이웃 좋은 칸 수가 많은 것 위 200
from scipy.ndimage import uniform_filter
dens = uniform_filter(good.astype(float), size=3)
order = np.argsort(-dens[tuple(idx.T)])[:int(os.environ.get('K', 200))]
best = None
for i in order:
    c = C[i].copy(); w = band(c); m = min(w)
    if best is None or (m, sum(w)) > (best[0], sum(best[2])): best = (m, c, w); print('cand', c.tolist(), 'bands L A1 N1 G N2', w, flush=True)
m, c, w = best; L, A1, N1, G, N2 = map(int, c); a = L + A1; b = a + N1; a2 = b + G; b2 = a2 + N2
q = sim36.run(l, [a], [b], A2=[a2], B2=[b2], L=L, maxf=L + 1800)
print('BEST L', L, 'thrust', [a, b, a2, b2], 'bands', w, 'res', q['res'][0], 'fr', q['fr'][0], 'used', round(float(q['used'][0]), 3),
      'fuel_left', round(float(q['fuel'][0]), 3), 'cloud_f', q['cloud_f'][0], 'wind_f', q['wind_f'][0], 'got', q['got'][0])
