# T152h 구조 입력 찾기: L 0~1000(12 걸음)마다 (a1, N1, a2abs) 격자 × N2 {31, 40} → 세 축 띠 최소가 가장 넓은 칸.
import json, sys, time, numpy as np, t152c_g as g, t152h_g as h, t152h_fast as F
o, l, S = json.load(open('t152h_b7s.json'))[0]; l = dict(l, star=(1036.0, 252.0)); t0 = time.time()
A1 = np.arange(0, 62, 2); N1 = np.arange(4, 32); A2 = np.arange(30, 302, 4)
M = np.stack([x.ravel() for x in np.meshgrid(A1, N1, A2, indexing='ij')], 1); G_ = M[:, 2] - M[:, 0] - M[:, 1]; okg = G_ >= 0; sh = (len(A1), len(N1), len(A2))
def runlen(m, cap=(5, 10, 3)):  # a1·a2 걸음 2·4 → 칸 수로 자름
    out = []
    for ax in range(3):
        mm = np.moveaxis(m, ax, -1); n = mm.shape[-1]; f = np.zeros(mm.shape, int); b = np.zeros(mm.shape, int)
        for i in range(n): f[..., i] = (f[..., i-1] + 1 if i else 1) * mm[..., i]
        for i in range(n-1, -1, -1): b[..., i] = (b[..., i+1] + 1 if i < n-1 else 1) * mm[..., i]
        out.append(np.moveaxis(np.minimum(f, 10) + np.minimum(b, 10) - 1, -1, ax))
    return np.minimum(np.minimum(out[0] * 2, out[1]), out[2] * 4)  # 프레임 단위 근사
res = []
for L in range(int(sys.argv[1]), int(sys.argv[2]), 12):
    for n2 in (31, 40):
        q = F.run(l, L, M[:, 0], M[:, 1], np.maximum(G_, 0), n2, maxf=1000); w = ((q['res'] == 1) & okg).reshape(sh)
        if not w.any(): continue
        rl = runlen(w); k = np.unravel_index(np.argmax(rl), sh); res.append((int(rl[k]), [L, int(A1[k[0]]), int(N1[k[1]]), int(A2[k[2]] - A1[k[0]] - N1[k[1]]), n2], int(w.sum())))
    if res and res[-1][1][0] == L: print(res[-1], round(time.time() - t0), flush=True)
res.sort(key=lambda t: -t[0]); print('top', res[:10])
for m, s, n in res[:6]: print(s, g.bands(l, s))
