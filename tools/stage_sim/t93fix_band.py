# INBOX 93: 고친 배치에서 L(0~294, 6)마다 (n0,a) 칸 n1 띠 ≥ 6 — 가장 많이 겹치는 조작 고르기
import numpy as np, t93fix_lay, t132c_lay as T, t93fix_full as F, collections, time
t0 = time.time(); kw = dict(G=T.G, pm=T.PM)
n6, mx, best = F.ev(T.E, Ls=range(0, 300, 6), lay_kw=kw)
G = np.array([(n0, a) for n0 in (18, 22, 26) for a in range(200, 300, 3)])
cnt = collections.Counter(); Ls = collections.defaultdict(list)
for (L, k), v in best.items():
    if v >= 6: cnt[k] += 1; Ls[k].append((L, v))
print('n6', n6, 'max', mx, 't', round(time.time()-t0))
for k, c in cnt.most_common(10): print(G[k].tolist(), c, Ls[k])
