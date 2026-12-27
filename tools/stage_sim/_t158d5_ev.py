# 다섯째 바퀴 후보 평가: 층 1 창·띠 · 층 2 고운 창(L 1f)·격자 띠 최대 · 층 3 고운 창·웜홀 몫·방치·격자 띠 최대
import sys, json, copy, time, numpy as np, t158d_g as g, t158d_g3 as g3
def runlen(G, ax):
    R = np.zeros(G.shape, int); Gm = np.moveaxis(G, ax, 0); Rm = np.moveaxis(R, ax, 0); c = np.zeros(Gm.shape[1:], int)
    for i in range(Gm.shape[0]): c = np.where(Gm[i], c + 1, 0); Rm[i] = c
    for i in range(Gm.shape[0] - 2, -1, -1): Rm[i] = np.where(Gm[i] & Gm[i + 1], Rm[i + 1], Rm[i])
    return R
def ev(l, Am=300):
    w1f = g.sweep(l, Ls=g.L1)['res'] == 17
    G2 = g.grid2(l, sL=1); w2 = float(G2.any(axis=(1, 2)).mean()); S2 = np.minimum(np.minimum(runlen(G2, 0), runlen(G2, 1)*6), runlen(G2, 2)*3)*G2
    id2 = int((g.sweep(l, 2, 1400, Ls=g.L1)['res'] == 17).sum())
    t = g.tk(l, 3); Ls = np.arange(0, g.PER, 2); As = np.arange(0, Am, 5); Ns = np.r_[0, np.arange(3, t + 1, 2)]
    LL, AA, NN = [x.ravel() for x in np.meshgrid(Ls, As, Ns, indexing='ij')]; q = g.go(l, [LL, AA, NN], 3, 1100)
    G3 = (q['res'] == 1).reshape(len(Ls), len(As), len(Ns)); Wp = np.asarray(q['warped']).astype(bool).reshape(G3.shape)
    S3 = np.minimum(np.minimum(runlen(G3, 0)*2, runlen(G3, 1)*5), np.where(NN.reshape(G3.shape) == 0, 99, runlen(G3, 2)*2))*G3
    id3 = int((g.go(l, [g.L1, 0, 0], 3, 1100)['res'] == 1).sum())
    return dict(w1=round(g.window(w1f), 3), b1=g.bands(w1f)[:2], w2=round(w2, 3), S2=int(S2.max()), S2L=int((S2 >= 6).sum()), id2=id2,
                w3=round(float(G3.any(axis=(1, 2)).mean()), 3), n3=int(G3.sum()), ws=round(float(Wp[G3].mean()), 2) if G3.any() else 0, id3=id3, S3=int(S3.max()), S3n=int((S3 >= 6).sum()))
if __name__ == '__main__':
    C = json.load(open(sys.argv[1])); sel = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(len(C))
    for i in sel:
        t0 = time.time(); print(i, ev(C[i], C[i].get('_i', {}).get('Am', 300)), round(time.time() - t0), 's', flush=True)
